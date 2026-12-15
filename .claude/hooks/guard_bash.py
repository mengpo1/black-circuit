#!/usr/bin/env python3
"""PreToolUse hook (Bash): refuse merges, pushes to main and history rewrites (R12).

Pattern-based and therefore bypassable (aliases, scripts, variables): it is a
guard rail for honest mistakes, not a security boundary. Branch protection on
GitHub is the real control (ARB-0003).
"""

import json
import re
import sys

RULES = [
    (r"\bgit\b[^;&|]*\bpush\b[^;&|]*(\s|:|/)(main|master)\b", "push vers main interdit (R12)"),
    (r"\bgit\b[^;&|]*\bpush\b[^;&|]*(\s--force\b|\s-f\b|\s--force-with-lease\b|\s\+[^\s]+)", "push forcé interdit (R12)"),
    (r"\bgh\s+pr\s+merge\b", "fusion de PR interdite (R12)"),
    (r"\bgh\s+api\b[^;&|]*/pulls/[0-9]+/merge\b", "fusion de PR interdite (R12)"),
    (r"\bgh\s+api\b[^;&|]*/merges\b", "fusion par l'API interdite (R12)"),
    (r"\bgh\s+api\b[^;&|]*auto_merge\b", "fusion automatique interdite (R12)"),
    (r"\bgit\b[^;&|]*\b(commit|push)\b[^;&|]*--no-verify\b", "contournement des vérifications interdit"),
]


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    command = payload.get("tool_input", {}).get("command", "")
    for pattern, message in RULES:
        if re.search(pattern, command):
            print(f"Commande refusée : {message}. La fusion et main appartiennent au propriétaire.", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
