#!/usr/bin/env python3
"""PreToolUse hook (Bash): refuse merges, pushes to main, forced or implicit
pushes, and draft PRs marked ready (R03, R12).

Parsing is best effort (segments split on ; && || | and newlines, then shlex):
aliases, scripts or variables can bypass it. It is a guard rail for honest
mistakes, not a security boundary; branch protection on GitHub is the real
control (ARB-0003). On an internal error the command is let through (exit 0).
"""

from __future__ import annotations

import json
import re
import shlex
import sys

PROTECTED = {"main", "master", "refs/heads/main", "refs/heads/master", "HEAD:main", "HEAD:master"}
SIMPLE_RULES = [
    (r"\bgh\s+pr\s+merge\b", "fusion de PR interdite (R12)"),
    (r"\bgh\s+pr\s+ready\b", "seul le propriétaire sort une PR du brouillon (R03)"),
    (r"\bgh\s+api\b.*/pulls/[0-9]+/merge\b", "fusion de PR interdite (R12)"),
    (r"\bgh\s+api\b.*/merges\b", "fusion par l'API interdite (R12)"),
    (r"\bgh\s+api\b.*\bauto_merge\b", "fusion automatique interdite (R12)"),
    (r"\bgh\s+api\b.*/ready_for_review\b", "seul le propriétaire sort une PR du brouillon (R03)"),
    (r"--no-verify\b", "contournement des vérifications interdit"),
]


def check_push(args: list[str]) -> str | None:
    """args: the words after 'push'."""
    options = [a for a in args if a.startswith("-")]
    positional = [a for a in args if not a.startswith("-")]
    for opt in options:
        if opt in ("--all", "--mirror", "--force", "--force-with-lease", "--delete") or opt.startswith("--force"):
            return f"push '{opt}' interdit (R12)"
        if re.fullmatch(r"-[a-zA-Z]+", opt) and ("f" in opt[1:] or "d" in opt[1:]):
            return f"push '{opt}' (forcé ou suppression) interdit (R12)"
    refspecs = positional[1:]
    if not refspecs:
        return "push sans branche explicite interdit : nommer la branche du lot (R12)"
    for spec in refspecs:
        if spec.startswith("+"):
            return f"push forcé '{spec}' interdit (R12)"
        dst = spec.split(":", 1)[1] if ":" in spec else spec
        if dst in PROTECTED or spec in PROTECTED:
            return "push vers main interdit (R12)"
    return None


def reason(command: str) -> str | None:
    for pattern, message in SIMPLE_RULES:
        if re.search(pattern, command):
            return message
    for segment in re.split(r"&&|\|\||[;|\n]", command):
        try:
            words = shlex.split(segment)
        except ValueError:
            words = segment.split()
        if "git" not in words:
            continue
        rest = words[words.index("git") + 1:]
        # skip global options such as -C dir, -c key=value
        while rest and rest[0].startswith("-"):
            rest = rest[2:] if rest[0] in ("-C", "-c") else rest[1:]
        if rest and rest[0] == "push":
            found = check_push(rest[1:])
            if found:
                return found
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        command = payload.get("tool_input", {}).get("command", "")
        found = reason(command)
    except Exception as exc:  # noqa: BLE001 - a hook must never break the session
        print(f"guard_bash : contrôle non effectué ({exc})", file=sys.stderr)
        return 0
    if found:
        print(f"Commande refusée : {found}. La fusion et main appartiennent au propriétaire.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
