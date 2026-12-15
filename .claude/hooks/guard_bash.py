#!/usr/bin/env python3
"""PreToolUse hook (Bash): refuse merges, pushes to main, forced, implicit or
deleting pushes, and draft PRs marked ready (R03, R12).

Two layers: (1) regular expressions on the raw command (line continuations
joined), which also see commands nested in `bash -c`, `eval`, subshells;
(2) a word-level reading of each `git ... push` to judge refspecs and options.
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
    (rf"{GIT}[^;&|()\n]*\bpush\b[^;&|()\n]*[\s:+]{MAIN_REF}(?=$|[\s;&|)<>'\"])", "push vers main interdit (R12)"),
    (r"\bgh\s+pr\s+merge\b", "fusion de PR interdite (R12)"),
    (r"\bgh\s+pr\s+ready\b(?![^;&|\n]*--undo)", "seul le propriétaire sort une PR du brouillon (R03)"),
    (r"\bgh\s+api\b.*/pulls/[0-9]+/merge\b", "fusion de PR interdite (R12)"),
    (r"\bgh\s+api\b.*/merges\b", "fusion par l'API interdite (R12)"),
    (r"\bgh\s+api\b.*\bauto_merge\b", "fusion automatique interdite (R12)"),
    (r"\bgh\s+api\b.*/ready_for_review\b", "seul le propriétaire sort une PR du brouillon (R03)"),
    (r"\b(?:mergePullRequest|enablePullRequestAutoMerge|markPullRequestReadyForReview)\b", "fusion ou sortie de brouillon par GraphQL interdite (R03, R12)"),
    (rf"{GIT}[^;&|\n]*\b(?:commit|push|merge)\b[^;&|\n]*\s--no-verify\b", "contournement des vérifications interdit"),
]
VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--config-env"}
PROTECTED = {"main", "master", "HEAD"}


def _short(ref: str) -> str:
    for prefix in ("refs/heads/", "heads/"):
        if ref.startswith(prefix):
            return ref[len(prefix):]
    return ref


def check_push(args: list[str]) -> str | None:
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
        if _short(dst) in PROTECTED:
            return "push vers main interdit (R12)"
    return None


def _words(segment: str) -> list[str]:
    segment = re.sub(r"\d*[<>]+&?\S*", " ", segment)  # drop redirections
    try:
        return shlex.split(segment)
    except ValueError:
        return segment.split()


def reason(command: str, depth: int = 0) -> str | None:
    command = command.replace("\\\n", " ")
    command = re.sub(r"(^|\s)#[^\n]*", r"\1", command)  # shell comments
    for pattern, message in RAW_RULES:
        if re.search(pattern, command):
            return message
    for segment in re.split(r"&&|\|\||[;|\n()`]|\$\(", command):
        words = _words(segment)
        for i, word in enumerate(words):
            if depth < 3 and word in ("bash", "sh", "zsh") and "-c" in words[i + 1:i + 3]:
                inner = words[words.index("-c", i) + 1] if words.index("-c", i) + 1 < len(words) else ""
                found = reason(inner, depth + 1)
                if found:
                    return found
            if depth < 3 and word == "eval":
                found = reason(" ".join(words[i + 1:]), depth + 1)
                if found:
                    return found
            if word == "git" or word.endswith("/git"):
                rest = words[i + 1:]
                while rest and rest[0].startswith("-"):
                    takes_value = rest[0] in VALUE_OPTIONS and "=" not in rest[0]
                    rest = rest[2:] if takes_value else rest[1:]
                if rest and rest[0] == "push":
                    found = check_push(rest[1:])
                    if found:
                        return found
                break
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        found = reason(payload.get("tool_input", {}).get("command", ""))
    except Exception as exc:  # noqa: BLE001 - a hook must never break the session
        print(f"guard_bash : contrôle non effectué ({exc})", file=sys.stderr)
        return 0
    if found:
        print(f"Commande refusée : {found}. La fusion et main appartiennent au propriétaire.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
