#!/usr/bin/env python3
"""PreToolUse hook (Bash): refuse merges, pushes to main, forced, implicit or
deleting pushes, and draft PRs marked ready (R03, R12).

Two layers: (1) a few linear regular expressions for `gh` merges and draft
exits; (2) a word-level reading of each command segment (recursing into
`bash -c`, `sh -c`, `eval`, subshells) to judge `git push` refspecs and options
and `--no-verify`. `HEAD` is resolved to the current branch.
Best effort: aliases, scripts or variables can still bypass it. It is a guard
rail for honest mistakes, not a security boundary; branch protection on GitHub
is the real control (ARB-0003). On an internal error the command is let through.
"""

from __future__ import annotations

import json
import re
import shlex
import sys

MAIN_REF = r"(?:refs/heads/|heads/)?(?:main|master)"
GIT = r"(?:[\w./~-]*/)?git\b"
RAW_RULES = [
    (r"\bgh\s+(?:-R\s+\S+\s+)?pr\s+(?:-R\s+\S+\s+)?merge\b", "fusion de PR interdite (R12)"),
    (r"\bgh\s+(?:-R\s+\S+\s+)?pr\s+(?:-R\s+\S+\s+)?ready\b(?![^;&|\n]*--undo(?:\s|$|=true))", "seul le propriétaire sort une PR du brouillon (R03)"),
    (r"\bgh\s+api\b[^\n]*/pulls/[0-9]+/merge\b", "fusion de PR interdite (R12)"),
    (r"\bgh\s+api\b[^\n]*/merges\b", "fusion par l'API interdite (R12)"),
    (r"\bgh\s+api\b[^\n]*\bauto_merge\b", "fusion automatique interdite (R12)"),
    (r"\bgh\s+api\b[^\n]*/ready_for_review\b", "seul le propriétaire sort une PR du brouillon (R03)"),
    (r"\b(?:mergePullRequest|enablePullRequestAutoMerge|markPullRequestReadyForReview)\b", "fusion ou sortie de brouillon par GraphQL interdite (R03, R12)"),
]
VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--config-env"}
PROTECTED = {"main", "master"}
CURRENT_BRANCH: list[str] = []  # filled lazily by _current_branch()


def _current_branch(cwd: str | None) -> str:
    if not CURRENT_BRANCH:
        import subprocess
        try:
            out = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd or None,
                                 capture_output=True, text=True, timeout=5).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            out = ""
        CURRENT_BRANCH.append(out or "inconnue")
    return CURRENT_BRANCH[0]


def _short(ref: str) -> str:
    for prefix in ("refs/heads/", "heads/"):
        if ref.startswith(prefix):
            return ref[len(prefix):]
    return ref


def check_push(args: list[str], cwd: str | None = None) -> str | None:
    options = [a for a in args if a.startswith("-")]
    positional = [a for a in args if not a.startswith("-")]
    for opt in options:
        if opt in ("--all", "--mirror", "--delete", "--prune") or opt.startswith("--force"):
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
            target = _current_branch(cwd)
            if target in ("HEAD", "inconnue"):
                return "push de HEAD sans branche identifiable interdit (R12)"
        if target in PROTECTED:
            return "push vers main interdit (R12)"
    return None


OPERATORS = {";", "&&", "||", "|", "&", "(", ")", ";;", "|&", "\n"}


def _dequote(tok: str) -> str:
    try:
        parts = shlex.split(tok)
    except ValueError:
        return tok.strip("'\"")
    return " ".join(parts)


def _segments(command: str) -> list[list[str]]:
    """Quote-aware split into simple commands, line by line. Quotes are kept by
    the lexer (posix=False) so that only an unquoted token starting with '#' is
    a comment, and it ends its line only. Redirections are dropped."""
    segments: list[list[str]] = [[]]
    for line in command.split("\n"):
        lexer = shlex.shlex(line, posix=False, punctuation_chars=";&|()<>")
        lexer.whitespace_split = True
        lexer.commenters = ""
        try:
            tokens = list(lexer)
        except ValueError:
            tokens = line.split()
        skip_next = False
        for tok in tokens:
            if skip_next:
                skip_next = False
                continue
            if tok.startswith("#"):
                break
            if tok in OPERATORS:
                segments.append([])
            elif set(tok) <= set("<>&"):
                skip_next = tok != "&"
            else:
                segments[-1].append(_dequote(tok))
        segments.append([])
    return [seg for seg in segments if seg]


SUBSTITUTION = re.compile(r"\$\(([^()]*)\)|`([^`]*)`")


def reason(command: str, depth: int = 0, cwd: str | None = None) -> str | None:
    command = command.replace("\\\n", " ")
    for pattern, message in RAW_RULES:
        if re.search(pattern, command):
            return message
    if depth < 3:
        for a, b in SUBSTITUTION.findall(command):  # also inside double quotes
            found = reason(a or b, depth + 1, cwd)
            if found:
                return found
    for words in _segments(command.replace("$(", " ( ").replace("`", " ; ")):
        if len(words) >= 2 and words[0] == "cd":
            cwd = words[1] if words[1].startswith("/") else (f"{cwd}/{words[1]}" if cwd else words[1])
            CURRENT_BRANCH.clear()
            continue
        for i, word in enumerate(words):
            base = word.rsplit("/", 1)[-1]
            if depth < 3 and base in ("bash", "sh", "zsh", "dash"):
                for j in range(i + 1, min(i + 4, len(words) - 1)):
                    if re.fullmatch(r"-[a-z]*c[a-z]*", words[j]):
                        found = reason(words[j + 1], depth + 1, cwd)
                        if found:
                            return found
            if depth < 3 and word == "eval":
                found = reason(" ".join(words[i + 1:]), depth + 1, cwd)
                if found:
                    return found
            if base == "git":
                rest = words[i + 1:]
                git_cwd = cwd
                while rest and rest[0].startswith("-"):
                    takes_value = rest[0] in VALUE_OPTIONS and "=" not in rest[0]
                    if rest[0] == "-C" and len(rest) > 1:
                        git_cwd = rest[1] if rest[1].startswith("/") or not cwd else f"{cwd}/{rest[1]}"
                        CURRENT_BRANCH.clear()
                    rest = rest[2:] if takes_value else rest[1:]
                if rest and rest[0] in ("commit", "push", "merge") and "--no-verify" in rest:
                    return "contournement des vérifications interdit"
                if rest and rest[0] == "push":
                    found = check_push(rest[1:], git_cwd)
                    if found:
                        return found
                break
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
