#!/usr/bin/env python3
"""PreToolUse hook (Bash): refuse merges, pushes to main, forced, implicit or
deleting pushes, skipped verifications and draft PRs marked ready (R03, R12).

The command is read in a single linear pass by a small shell tokenizer that
follows quotes (single, double, across lines), backslash escapes, comments
(`#` only at the start of an unquoted word, up to the end of its line),
operators, redirections, quoted heredocs, and command substitutions `$(...)`
and backquotes (inspected recursively, except inside single quotes and quoted
heredocs). Each simple command is then judged word by word, recursing into
`bash -c`, `sh -c` and `eval`. `HEAD` is resolved in the directory the command
targets (`git -C`, `cd`, subshells restore the previous directory).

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

VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--config-env"}
PROTECTED = {"main", "master"}
GRAPHQL = ("mergePullRequest", "enablePullRequestAutoMerge", "markPullRequestReadyForReview")
OPERATOR_CHARS = ";&|()"
_BRANCHES: dict[str, str] = {}


class Blocked(Exception):
    pass


# ---------------------------------------------------------------- tokenizer
def tokenize(cmd: str, depth: int, cwd: str | None) -> list[list[str]]:
    """Split into simple commands (lists of words). Substitutions are checked
    recursively as they are met; a forbidden one raises Blocked."""
    segments: list[list[str]] = [[]]
    word: list[str] = []
    in_word = False
    i, n = 0, len(cmd)
    pending_heredocs: list[tuple[str, bool]] = []

    def end_word() -> None:
        nonlocal word, in_word
        if in_word:
            segments[-1].append("".join(word))
        word, in_word = [], False

    def substitution(start: int, closer: str) -> int:
        """Read $( ... ) or ` ... ` starting after the opener; return index after it."""
        j, level = start, 1
        quote = ""
        while j < n:
            c = cmd[j]
            if quote:
                if c == "\\" and quote == '"':
                    j += 2
                    continue
                if c == quote:
                    quote = ""
            elif c == "\\":
                j += 2
                continue
            elif c in "'\"":
                quote = c
            elif closer == ")" and c == "(":
                level += 1
            elif c == closer:
                level -= 1
                if level == 0:
                    break
            j += 1
        if depth < 4:
            found = reason(cmd[start:j], depth + 1, cwd)
            if found:
                raise Blocked(found)
        return j + 1

    while i < n:
        c = cmd[i]
        if c == "\\":
            if i + 1 < n and cmd[i + 1] == "\n":
                i += 2
                continue
            word.append(cmd[i + 1:i + 2])
            in_word = True
            i += 2
            continue
        if c == "'":
            j = cmd.find("'", i + 1)
            j = n if j == -1 else j
            word.append(cmd[i + 1:j])
            in_word = True
            i = j + 1
            continue
        if c == '"':
            j = i + 1
            buf = []
            while j < n and cmd[j] != '"':
                if cmd[j] == "\\" and j + 1 < n:
                    buf.append(cmd[j + 1])
                    j += 2
                    continue
                if cmd.startswith("$(", j):
                    j = substitution(j + 2, ")")
                    buf.append("$()")
                    continue
                if cmd[j] == "`":
                    j = substitution(j + 1, "`")
                    continue
                buf.append(cmd[j])
                j += 1
            word.append("".join(buf))
            in_word = True
            i = j + 1
            continue
        if cmd.startswith("$(", i):
            i = substitution(i + 2, ")")
            word.append("$()")
            in_word = True
            continue
        if c == "`":
            i = substitution(i + 1, "`")
            continue
        if c == "#" and not in_word:
            j = cmd.find("\n", i)
            i = n if j == -1 else j
            continue
        if c == "\n":
            end_word()
            segments.append([])
            i += 1
            # skip heredoc bodies announced on the previous line
            for delim, _quoted in pending_heredocs:
                while i < n:
                    j = cmd.find("\n", i)
                    line = cmd[i:n if j == -1 else j]
                    i = n if j == -1 else j + 1
                    if line.strip() == delim:
                        break
            pending_heredocs = []
            continue
        if c in " \t":
            end_word()
            i += 1
            continue
        if c in "<>":
            end_word()
            if cmd.startswith("<<", i):
                i += 2
                if i < n and cmd[i] in "-~":
                    i += 1
                while i < n and cmd[i] in " \t":
                    i += 1
                j = i
                while j < n and cmd[j] not in " \t\n;&|()<>":
                    j += 1
                raw = cmd[i:j]
                pending_heredocs.append((raw.strip("'\""), raw[:1] in "'\""))
                i = j
                continue
            # redirection: skip operator and its target word
            while i < n and cmd[i] in "<>&0123456789":
                i += 1
            while i < n and cmd[i] in " \t":
                i += 1
            while i < n and cmd[i] not in " \t\n;&|()":
                i += 1
            continue
        if c in OPERATOR_CHARS:
            end_word()
            if c == "&" and i + 1 < n and cmd[i + 1] == ">":
                i += 1
                continue
            segments.append([c] if c in "()" else [])
            if c in "()":
                segments.append([])
            i += 1
            continue
        word.append(c)
        in_word = True
        i += 1
    end_word()
    return [s for s in segments if s]


# ---------------------------------------------------------------- judging
def _branch(directory: str | None) -> str:
    key = os.path.abspath(directory or ".")
    if key not in _BRANCHES:
        try:
            out = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=key,
                                 capture_output=True, text=True, timeout=5).stdout.strip()
        except (OSError, subprocess.SubprocessError, ValueError):
            out = ""
        _BRANCHES[key] = out or "inconnue"
    return _BRANCHES[key]


def _short(ref: str) -> str:
    for prefix in ("refs/heads/", "heads/"):
        if ref.startswith(prefix):
            return ref[len(prefix):]
    return ref


def check_push(args: list[str], cwd: str | None) -> str | None:
    options = [a for a in args if a.startswith("-")]
    positional = [a for a in args if not a.startswith("-")]
    for opt in options:
        if opt in ("--all", "--mirror", "--delete", "--prune", "--no-verify") or opt.startswith("--force"):
            return f"push '{opt}' interdit (R12)"
        if re.fullmatch(r"-[a-zA-Z]+", opt) and re.search(r"[fd]", opt[1:]):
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
        if target in ("HEAD", "@"):
            target = _branch(cwd)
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


def judge(words: list[str], depth: int, cwd: str | None) -> str | None:
    for i, word in enumerate(words):
        base = word.rsplit("/", 1)[-1]
        if base in ("bash", "sh", "zsh", "dash") and depth < 4:
            for j in range(i + 1, min(i + 4, len(words) - 1)):
                if re.fullmatch(r"-[a-z]*c[a-z]*", words[j]):
                    return reason(words[j + 1], depth + 1, cwd)
        if word == "eval" and depth < 4:
            return reason(" ".join(words[i + 1:]), depth + 1, cwd)
        if base == "gh":
            rest = [w for k, w in enumerate(words[i + 1:]) if not (w in ("-R", "--repo") or
                    (k > 0 and words[i + k] in ("-R", "--repo")) or w.startswith("--repo="))]
            if rest[:2] == ["pr", "merge"]:
                return "fusion de PR interdite (R12)"
            if rest[:2] == ["pr", "ready"] and not any(w in ("--undo", "--undo=true") for w in rest):
                return "seul le propriétaire sort une PR du brouillon (R03)"
            if rest[:1] == ["api"]:
                joined = " ".join(rest)
                if re.search(r"/pulls/[0-9]+/merge\b|/merges\b|\bauto_merge\b|/ready_for_review\b", joined):
                    return "fusion ou sortie de brouillon par l'API interdite (R03, R12)"
            return None
        if base == "git":
            rest = words[i + 1:]
            target = cwd
            while rest and rest[0].startswith("-"):
                if rest[0] == "-C" and len(rest) > 1:
                    target = _resolve(target, rest[1])
                takes_value = rest[0] in VALUE_OPTIONS
                rest = rest[2:] if takes_value else rest[1:]
            if not rest:
                return None
            sub, args = rest[0], rest[1:]
            if sub in ("commit", "merge", "push", "rebase", "cherry-pick") and "--no-verify" in args:
                return "contournement des vérifications interdit"
            if sub == "commit" and _commit_skips_hooks(args):
                return "contournement des vérifications interdit (git commit -n)"
            if sub == "push":
                return check_push(args, target)
            return None
    return None


def reason(command: str, depth: int = 0, cwd: str | None = None) -> str | None:
    if any(name in command for name in GRAPHQL):
        return "fusion ou sortie de brouillon par GraphQL interdite (R03, R12)"
    try:
        segments = tokenize(command, depth, cwd)
    except Blocked as exc:
        return str(exc)
    stack: list[str | None] = []
    for words in segments:
        if words == ["("]:
            stack.append(cwd)
            continue
        if words == [")"]:
            cwd = stack.pop() if stack else cwd
            continue
        if words[0] == "cd":
            cwd = _resolve(cwd, words[1]) if len(words) > 1 and words[1] != "-" else None
            continue
        found = judge(words, depth, cwd)
        if found:
            return found
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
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
