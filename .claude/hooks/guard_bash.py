#!/usr/bin/env python3
"""PreToolUse hook (Bash): refuse merges, pushes to main, forced, implicit or
deleting pushes, skipped verifications and draft PRs marked ready (R03, R12).

The command is read in a single linear pass by a small recursive shell parser:
quotes (single, double, ANSI-C `$'...'`, across lines), backslash escapes,
comments (`#` only at the start of an unquoted word, up to the end of its
line), operators, redirections (their target word is dropped, `>&2` has none),
here-strings, heredocs (body skipped; an unquoted body is still scanned for
substitutions), `${...}`, and command or process substitutions `$(...)`,
`<(...)` and backquotes, parsed by the same parser and judged recursively.
Each simple command is then judged word by word, recursing into `bash -c`,
`sh -c` and `eval`. `HEAD` is resolved in the directory the command targets
(`git -C`, `--git-dir`, `GIT_DIR=`, `cd`, `pushd`, `{ ...; }`; subshells
restore the previous directory), after a `git checkout` or `git switch` seen
earlier in the same command. Nesting deeper than MAX_DEPTH is refused.

Best effort: aliases, functions, scripts, variables (`$GIT`), `$(which git)`
or `git send-pack` can still bypass it. It is a guard rail for honest
mistakes, not a security boundary; branch protection on GitHub is the real
control (ARB-0003). On an internal error the command is let through (exit 0).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys

VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env",
                 "--super-prefix", "--attr-source", "--list-cmds"}
PROTECTED = {"main", "master"}
GRAPHQL = ("mergePullRequest", "enablePullRequestAutoMerge", "markPullRequestReadyForReview")
PROTECTION_MUTATIONS = ("RepositoryRuleset", "BranchProtectionRule")   # create/update/delete...
GH_API_LONG_VALUE = {"--method", "--field", "--raw-field", "--header", "--input", "--jq", "--template",
                     "--hostname", "--cache", "--preview"}
GH_API_SHORT_VALUE = set("XfFHqtp")      # options courtes à valeur ; les autres sont booléennes
GH_API_BODY = {"f", "F", "--field", "--raw-field", "--input"}


def _gh_api_request(rest: list[str]) -> tuple[str, str]:
    """(endpoint, method) of `gh api ...` words after `api`. Short options may be
    grouped as pflag allows (`-iX DELETE`, `-iXDELETE`, `-Xdelete`)."""
    endpoint, method, has_body, k = "", "", False, 0
    while k < len(rest):
        w = rest[k]
        k += 1
        if w.startswith("--"):
            name, eq, value = w.partition("=")
            if name in GH_API_LONG_VALUE and not eq:
                value, k = (rest[k] if k < len(rest) else ""), k + 1
            if name == "--method":
                method = value.upper()
            has_body = has_body or name in GH_API_BODY
            continue
        if w.startswith("-") and len(w) > 1:
            for pos, ch in enumerate(w[1:], 1):
                if ch in GH_API_SHORT_VALUE:
                    value = w[pos + 1:].lstrip("=")
                    if not value:
                        value, k = (rest[k] if k < len(rest) else ""), k + 1
                    if ch == "X":
                        method = value.upper()
                    has_body = has_body or ch in GH_API_BODY
                    break
            continue
        if not endpoint:
            endpoint = w
    return endpoint, method or ("POST" if has_body else "GET")


FORBIDDEN_PUSH = ("--all", "--mirror", "--delete", "--prune", "--no-verify", "--force",
                  "--force-with-lease", "--force-if-includes")
NO_VERIFY_SUBCOMMANDS = ("commit", "merge", "push", "rebase", "cherry-pick", "am")
MAX_DEPTH = 4
ANSI_C = {"n": "\n", "t": "\t", "r": "\r", "a": "\a", "b": "\b", "e": "\x1b", "E": "\x1b",
          "f": "\f", "v": "\v", "\\": "\\", "'": "'", '"': '"', "?": "?"}
_BRANCHES: dict[tuple[str, str | None], str] = {}
_TRACKED: list[tuple[str, str | None]] = []   # directories whose branch changed in this command


class Blocked(Exception):
    pass


# ---------------------------------------------------------------- parser
class Parser:
    """Split a command into simple commands (lists of words). Substitutions
    are parsed by the same parser and judged as soon as they end; a forbidden
    one raises Blocked."""

    def __init__(self, cmd: str, depth: int, cwd: str | None) -> None:
        self.cmd, self.n, self.i = cmd, len(cmd), 0
        self.depth, self.cwd = depth, cwd

    # -- substitutions -----------------------------------------------------
    def _judge_sub(self, segments: list[list[str]], depth: int) -> None:
        found = evaluate(segments, depth, self.cwd)
        if found:
            raise Blocked(found)

    def dollar_paren(self, depth: int) -> None:
        """self.i is just after `$(`, `<(` or `>(`."""
        if depth > MAX_DEPTH:
            raise Blocked("imbrication trop profonde pour être vérifiée")
        self._judge_sub(self.parse(depth, closing=True), depth)

    def backquote(self, depth: int) -> None:
        """self.i is on the opening backquote."""
        j = self.i + 1
        while j < self.n and self.cmd[j] != "`":
            j += 2 if self.cmd[j] == "\\" else 1
        body = self.cmd[self.i + 1:j]
        body = re.sub(r"\\([`$\\])", r"\1", body)
        self.i = j + 1
        if depth > MAX_DEPTH:
            raise Blocked("imbrication trop profonde pour être vérifiée")
        self._judge_sub(Parser(body, depth, self.cwd).parse(depth), depth)

    # -- quoted forms --------------------------------------------------------
    def single(self) -> str:
        j = self.cmd.find("'", self.i + 1)
        j = self.n if j == -1 else j
        text = self.cmd[self.i + 1:j]
        self.i = j + 1
        return text

    def ansi_c(self) -> str:
        """self.i is on the quote of `$'`."""
        j, out = self.i + 1, []
        while j < self.n and self.cmd[j] != "'":
            c = self.cmd[j]
            if c == "\\" and j + 1 < self.n:
                nxt = self.cmd[j + 1]
                if nxt == "x":
                    m = re.match(r"[0-9a-fA-F]{1,2}", self.cmd[j + 2:j + 4])
                    if m:
                        out.append(chr(int(m.group(), 16)))
                        j += 2 + len(m.group())
                        continue
                if nxt in "01234567":
                    m = re.match(r"[0-7]{1,3}", self.cmd[j + 1:j + 4])
                    out.append(chr(int(m.group(), 8)))
                    j += 1 + len(m.group())
                    continue
                out.append(ANSI_C.get(nxt, "\\" + nxt))
                j += 2
                continue
            out.append(c)
            j += 1
        self.i = j + 1
        return "".join(out)

    def double(self, depth: int) -> str:
        """self.i is on the opening double quote."""
        self.i += 1
        out: list[str] = []
        while self.i < self.n and self.cmd[self.i] != '"':
            out.append(self.expansion_or_char(depth, in_double=True))
        self.i += 1
        return "".join(out)

    def param(self, depth: int, in_double: bool) -> str:
        """self.i is just after `${`."""
        while self.i < self.n and self.cmd[self.i] != "}":
            c = self.cmd[self.i]
            if c == "'" and not in_double:
                self.single()
            elif c == '"':
                self.double(depth)
            else:
                self.expansion_or_char(depth, in_double)
        self.i += 1
        return "${}"

    def expansion_or_char(self, depth: int, in_double: bool) -> str:
        """Read one character or expansion; return its literal contribution."""
        cmd, i = self.cmd, self.i
        c = cmd[i]
        if c == "\\":
            nxt = cmd[i + 1:i + 2]
            self.i += 2
            if nxt == "\n":
                return ""
            if in_double and nxt not in '$`"\\':
                return "\\" + nxt
            return nxt
        if cmd.startswith("$(", i):
            self.i += 2
            self.dollar_paren(depth + 1)
            return "$()"
        if cmd.startswith("${", i):
            self.i += 2
            return self.param(depth, in_double)
        if c == "`":
            self.backquote(depth + 1)
            return "$()"
        self.i += 1
        return c

    def heredoc_body(self, delim: str, quoted: bool, strip_tabs: bool, depth: int, in_sub: bool) -> None:
        start = self.i
        while self.i < self.n:
            j = self.cmd.find("\n", self.i)
            end = self.n if j == -1 else j
            line = self.cmd[self.i:end]
            self.i = self.n if j == -1 else j + 1
            text = line.lstrip("\t") if strip_tabs else line
            if text == delim:
                body_end = end - len(line)
                break
            if in_sub and delim and text.startswith(delim) and ")" in text[len(delim):]:
                body_end = end - len(line)            # bash: `EOF)` closes inside $(...)
                self.i = body_end + (len(line) - len(text)) + len(delim)
                break
        else:
            body_end = self.n
        if not quoted:
            Parser(self.cmd[start:body_end], depth, self.cwd).scan_expansions(depth)

    def scan_expansions(self, depth: int) -> None:
        while self.i < self.n:
            self.expansion_or_char(depth, in_double=True)

    # -- main loop -----------------------------------------------------------
    def parse(self, depth: int, closing: bool = False) -> list[list[str]]:
        cmd, n = self.cmd, self.n
        segments: list[list[str]] = [[]]
        word: list[str] = []
        state = {"in_word": False, "quoted": False}
        pending: list = []          # action for the next word: ("redir",) or ("heredoc", strip)
        heredocs: list[tuple[str, bool, bool]] = []
        level = 0

        def end_word() -> None:
            nonlocal word
            if state["in_word"]:
                value = "".join(word)
                if pending and pending[0][0] == "heredoc":
                    heredocs.append((value, state["quoted"], pending[0][1]))
                elif not pending:
                    segments[-1].append(value)
                pending.clear()
            word = []
            state["in_word"] = state["quoted"] = False

        def part(text: str, quoted: bool = False) -> None:
            word.append(text)
            state["in_word"] = True
            state["quoted"] = state["quoted"] or quoted

        while self.i < n:
            c = cmd[self.i]
            if c == "\\":
                if cmd[self.i + 1:self.i + 2] == "\n":
                    self.i += 2
                    continue
                part(cmd[self.i + 1:self.i + 2], quoted=True)
                self.i += 2
                continue
            if c == "'":
                part(self.single(), quoted=True)
                continue
            if cmd.startswith("$'", self.i):
                self.i += 1
                part(self.ansi_c(), quoted=True)
                continue
            if cmd.startswith('$"', self.i):
                self.i += 1
                part(self.double(depth), quoted=True)
                continue
            if c == '"':
                part(self.double(depth), quoted=True)
                continue
            if c == "$" or c == "`":
                part(self.expansion_or_char(depth, in_double=False))
                continue
            if c == "#" and not state["in_word"]:
                j = cmd.find("\n", self.i)
                self.i = n if j == -1 else j
                continue
            if c == "\n":
                end_word()
                pending.clear()
                segments.append([])
                self.i += 1
                for delim, quoted, strip in heredocs:
                    self.heredoc_body(delim, quoted, strip, depth, closing)
                heredocs = []
                continue
            if c in " \t\r":
                end_word()
                self.i += 1
                continue
            if c in "<>":
                if cmd.startswith("(", self.i + 1):         # process substitution
                    self.i += 2
                    self.dollar_paren(depth + 1)
                    part("$()")
                    continue
                if state["in_word"] and not state["quoted"] and "".join(word).isdigit():
                    word, state["in_word"] = [], False     # file descriptor number
                end_word()
                pending.clear()
                if cmd.startswith("<<<", self.i):
                    self.i += 3
                    pending.append(("redir",))
                    continue
                if cmd.startswith("<<", self.i):
                    self.i += 2
                    strip = cmd.startswith("-", self.i)
                    self.i += 1 if strip else 0
                    pending.append(("heredoc", strip))
                    continue
                while self.i < n and cmd[self.i] in "<>|":
                    self.i += 1
                if cmd.startswith("&", self.i):
                    self.i += 1
                    m = re.match(r"[0-9]+-?|-", cmd[self.i:])
                    if m:
                        self.i += len(m.group())
                        continue
                pending.append(("redir",))
                continue
            if c in ";&|()":
                end_word()
                pending.clear()
                self.i += 1
                if c == "&" and cmd.startswith(">", self.i):
                    continue
                if c == ")":
                    if closing and level == 0:
                        return [s for s in segments if s]
                    level -= 1
                elif c == "(":
                    level += 1
                segments.append([c] if c in "()" else [])
                if c in "()":
                    segments.append([])
                continue
            part(c)
            self.i += 1
        end_word()
        return [s for s in segments if s]


# ---------------------------------------------------------------- judging
def _branch(directory: str | None, git_dir: str | None = None) -> str:
    key = (os.path.abspath(directory or "."), git_dir)
    for path, gdir in reversed(_TRACKED):            # a checkout applies to subdirectories too
        if gdir == git_dir and (key[0] == path or key[0].startswith(path.rstrip(os.sep) + os.sep)) \
                and (path, gdir) in _BRANCHES:
            return _BRANCHES[(path, gdir)]
    if key not in _BRANCHES:
        args = ["git"] + (["--git-dir", git_dir] if git_dir else []) + ["rev-parse", "--abbrev-ref", "HEAD"]
        try:
            out = subprocess.run(args, cwd=key[0], capture_output=True, text=True, timeout=5).stdout.strip()
        except (OSError, subprocess.SubprocessError, ValueError):
            out = ""
        _BRANCHES[key] = out or "inconnue"
    return _BRANCHES[key]


def _is_local_branch(directory: str | None, git_dir: str | None, name: str) -> bool:
    args = ["git"] + (["--git-dir", git_dir] if git_dir else []) + \
        ["rev-parse", "--verify", "--quiet", "refs/heads/" + name]
    try:
        return subprocess.run(args, cwd=os.path.abspath(directory or "."), capture_output=True,
                              timeout=5).returncode == 0
    except (OSError, subprocess.SubprocessError, ValueError):
        return False


def _short(ref: str) -> str:
    for prefix in ("refs/heads/", "heads/"):
        if ref.startswith(prefix):
            return ref[len(prefix):]
    return ref


def _abbreviates(opt: str, names: tuple[str, ...], minimum: int = 3) -> str | None:
    """git accepts any unambiguous prefix of a long option."""
    name = opt.split("=", 1)[0]
    if len(name) < minimum or not name.startswith("--"):
        return None
    return next((full for full in names if full.startswith(name)), None)


def _expand_braces(words: list[str]) -> list[str]:
    out: list[str] = []
    for word in words:
        m = re.search(r"\{([^{},]*(?:,[^{},]*)+)\}", word)
        if m and len(word) < 1000:
            out.extend(_expand_braces([word[:m.start()] + alt + word[m.end():] for alt in m.group(1).split(",")]))
        else:
            out.append(word)
    return out


def check_push(args: list[str], cwd: str | None, git_dir: str | None = None) -> str | None:
    options = [a for a in args if a.startswith("-") and a != "--"]
    positional = [a for a in args if not a.startswith("-")]
    for opt in options:
        full = _abbreviates(opt, FORBIDDEN_PUSH)
        if full:
            return f"push '{opt}' ({full}) interdit (R12)"
        if re.fullmatch(r"-[a-zA-Z0-9]+", opt) and re.search(r"[fd]", opt[1:]):
            return f"push '{opt}' (forcé ou suppression) interdit (R12)"
    refspecs = positional[1:]
    if not refspecs:
        return "push sans branche explicite interdit : nommer la branche du lot (R12)"
    for spec in refspecs:
        if spec.startswith("+"):
            return f"push forcé '{spec}' interdit (R12)"
        if spec.startswith(":"):
            return f"suppression de branche distante '{spec}' interdite (R12)"
        dst = spec.split(":", 1)[1] if ":" in spec else spec
        if "*" in dst:
            return f"push par motif '{spec}' interdit (R12)"
        target = _short(dst)
        if target in ("HEAD", "@") or "$()" in target:
            target = _branch(cwd, git_dir)
            if target in ("HEAD", "inconnue"):
                return "push de HEAD sans branche identifiable interdit (R12)"
        if target in PROTECTED:
            return "push vers main interdit (R12)"
    return None


def _resolve(cwd: str | None, path: str) -> str:
    path = os.path.expanduser(path)
    return path if os.path.isabs(path) or not cwd else os.path.join(cwd, path)


# Options courtes de git commit qui prennent une valeur : le reste du groupe
# (ou le mot suivant, si la valeur est obligatoire) est cette valeur, pas
# d'autres options. -S et -u n'acceptent qu'une valeur accolée.
COMMIT_VALUE_SHORT = set("mFCct")
COMMIT_OPTIONAL_SHORT = set("Su")


def _commit_skips_hooks(args: list[str]) -> bool:
    skip = False
    for arg in args:
        if skip:
            skip = False
            continue
        if arg == "--":
            return False
        if arg.startswith("--") or not arg.startswith("-") or arg == "-":
            continue
        for i, ch in enumerate(arg[1:], 1):
            if ch == "n":
                return True
            if ch in COMMIT_VALUE_SHORT:
                skip = i == len(arg) - 1
                break
            if ch in COMMIT_OPTIONAL_SHORT:
                break
    return False


def _shell_command_string(args: list[str]) -> str | None:
    """Return the command string of `bash [options] -c string`, if any."""
    seen_c, k = False, 0
    while k < len(args):
        a = args[k]
        if a == "--":
            k += 1
            break
        if len(a) > 1 and a[0] in "-+":
            if a[1:2] != "-" and "c" in a[1:]:
                seen_c = True
            if a in ("-o", "+o", "-O", "+O", "--rcfile", "--init-file"):
                k += 1
            k += 1
            continue
        break
    return args[k] if seen_c and k < len(args) else None


def _track_checkout(sub: str, args: list[str], cwd: str | None, git_dir: str | None) -> None:
    key = (os.path.abspath(cwd or "."), git_dir)
    _TRACKED.append(key)
    for k, a in enumerate(args):
        if a in ("-b", "-B", "-c", "-C", "--create", "--force-create", "--orphan") and k + 1 < len(args):
            _BRANCHES[key] = args[k + 1]
            return
        if re.match(r"--(create|force-create|orphan)=", a):
            _BRANCHES[key] = a.split("=", 1)[1]
            return
    if "--detach" in args or (sub == "switch" and "-d" in args):
        _BRANCHES[key] = "HEAD"
        return
    if "--" in args:
        if args[args.index("--") + 1:]:
            return                                # restores files, branch unchanged
        args = args[:args.index("--")]
    names = [a for a in args if not a.startswith("-") or a == "-"]
    if not names:
        return
    name = names[0]
    if name == "-":
        _BRANCHES[key] = "inconnue"
    elif _is_local_branch(cwd, git_dir, name):
        _BRANCHES[key] = name
    elif sub == "switch" or not os.path.exists(_resolve(cwd, name)):
        _BRANCHES[key] = "inconnue"


def judge(words: list[str], depth: int, cwd: str | None, git_dir: str | None = None) -> str | None:
    words = _expand_braces(words)
    for i, word in enumerate(words):
        base = word.replace("\\", "/").rsplit("/", 1)[-1]
        if base.lower().endswith(".exe"):
            base = base[:-4]
        if base in ("bash", "sh", "zsh", "dash", "ksh"):
            script = _shell_command_string(words[i + 1:])
            if script is not None:
                return reason(script, depth + 1, cwd)
        if word == "eval":
            return reason(" ".join(words[i + 1:]), depth + 1, cwd)
        if base == "gh":
            rest, skip = [], False
            for w in words[i + 1:]:
                if skip:
                    skip = False
                elif w in ("-R", "--repo"):
                    skip = True
                elif not (w.startswith("--repo=") or (w.startswith("-R") and len(w) > 2)):
                    rest.append(w)
            if rest[:2] == ["pr", "merge"]:
                return "fusion de PR interdite (R12)"
            if rest[:2] == ["pr", "ready"] and not any(w in ("--undo", "--undo=true") for w in rest):
                return "seul le propriétaire sort une PR du brouillon (R03)"
            if rest[:1] == ["api"]:
                joined = " ".join(rest)
                if any(name in joined for name in GRAPHQL):
                    return "fusion ou sortie de brouillon par GraphQL interdite (R03, R12)"
                if re.search(r"/pulls/[^/\s]+/merge\b|/merges\b|\bauto_merge\b|/ready_for_review\b", joined):
                    return "fusion ou sortie de brouillon par l'API interdite (R03, R12)"
                if re.search(r"refs/heads/(main|master)\b|\bbranch=(main|master)\b", joined) or \
                        ("createCommitOnBranch" in joined and re.search(r"\b(main|master)\b", joined)):
                    return "écriture sur main par l'API interdite (R12)"
                endpoint, method = _gh_api_request(rest[1:])
                if (re.search(r"/rulesets\b|/branches/[^/\s]+/protection\b", endpoint) and method != "GET") or \
                        (endpoint == "graphql" and any(m in joined for m in PROTECTION_MUTATIONS)
                         and "mutation" in joined):
                    return "modification des protections de branche réservée au propriétaire (ARB-0003)"
                if "/contents/" in endpoint and method in ("PUT", "DELETE") and \
                        not re.search(r"\bbranch=", joined):
                    return "écriture par l'API sans branche explicite (branche par défaut : main) interdite (R12)"
            return None
        if base == "git":
            rest = words[i + 1:]
            target, gdir = cwd, git_dir
            while rest and rest[0].startswith("-"):
                if rest[0] == "-C" and len(rest) > 1:
                    target = _resolve(target, rest[1])
                if rest[0] == "--git-dir" and len(rest) > 1:
                    gdir = _resolve(target, rest[1])
                if rest[0].startswith("--git-dir="):
                    gdir = _resolve(target, rest[0].split("=", 1)[1])
                rest = rest[2:] if rest[0] in VALUE_OPTIONS else rest[1:]
            if not rest:
                return None
            sub, args = rest[0], rest[1:]
            if sub in NO_VERIFY_SUBCOMMANDS and any(_abbreviates(a, ("--no-verify",), 6) for a in args):
                return "contournement des vérifications interdit"
            if sub in ("commit", "am") and _commit_skips_hooks(args):
                return f"contournement des vérifications interdit (git {sub} -n)"
            if sub == "push":
                return check_push(args, target, gdir)
            if sub == "subtree" and args[:1] == ["push"]:
                values = [a for k, a in enumerate(args[1:]) if not a.startswith("-")
                          and not (k > 0 and args[k] in ("-P", "--prefix", "-m", "--message"))]
                return check_push(["--"] + values, target, gdir)
            if sub in ("checkout", "switch"):
                _track_checkout(sub, args, target, gdir)
            return None
    return None


def evaluate(segments: list[list[str]], depth: int, cwd: str | None) -> str | None:
    stack: list[str | None] = []
    exported_git_dir: str | None = None
    for words in segments:
        if words == ["("]:
            stack.append(cwd)
            continue
        if words == [")"]:
            cwd = stack.pop() if stack else cwd
            continue
        git_dir = exported_git_dir
        if words[0] in ("export", "declare", "typeset") and len(words) > 1:
            for w in words[1:]:
                if w.startswith("GIT_DIR="):
                    exported_git_dir = _resolve(cwd, w.split("=", 1)[1])
            continue
        while words and (words[0] in ("{", "}", "!", "if", "then", "else", "elif", "fi", "do", "done",
                                      "while", "until", "time") or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", words[0], re.S)):
            if words[0].startswith("GIT_DIR="):
                git_dir = _resolve(cwd, words[0].split("=", 1)[1])
            words = words[1:]
        if not words:
            continue
        if words[0] in ("cd", "pushd"):
            args = [w for w in words[1:] if not w.startswith("-")]
            cwd = _resolve(cwd, args[0]) if args else None
            continue
        if words[0] == "popd":
            cwd = None
            continue
        found = judge(words, depth, cwd, git_dir)
        if found:
            return found
    return None


def reason(command: str, depth: int = 0, cwd: str | None = None) -> str | None:
    if depth > MAX_DEPTH:
        return "imbrication trop profonde pour être vérifiée"
    if any(name in command for name in GRAPHQL) and re.search(r"\bgh(\.exe)?\s[^\n]*\bapi\b[^\n]*\bgraphql\b", command):
        return "fusion ou sortie de brouillon par GraphQL interdite (R03, R12)"
    if "mutation" in command and any(m in command for m in PROTECTION_MUTATIONS) and \
            re.search(r"\bgh(\.exe)?\s[^\n]*\bapi\b[^\n]*\bgraphql\b", command):
        return "modification des protections de branche réservée au propriétaire (ARB-0003)"
    try:
        segments = Parser(command, depth, cwd).parse(depth)
    except Blocked as exc:
        return str(exc)
    return evaluate(segments, depth, cwd)


def main() -> int:
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
        found = reason(payload.get("tool_input", {}).get("command", ""), cwd=payload.get("cwd"))
    except Exception as exc:  # noqa: BLE001 - a hook must never break the session
        print(f"guard_bash : contrôle non effectué ({exc})", file=sys.stderr)
        return 0
    if found:
        print(f"Commande refusée : {found}. La fusion et main appartiennent au propriétaire.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
