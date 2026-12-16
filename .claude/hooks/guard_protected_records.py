#!/usr/bin/env python3
"""PreToolUse hook (Edit|Write|MultiEdit|NotebookEdit): refuse edits that change
the frozen content of decided records in protected registries, and any direct
edit of the decision lock (R06). Edits limited to life-cycle fields (status,
verification, ...) are allowed.

Reads the hook payload on stdin. Exit 2 blocks the tool call and shows stderr
to Claude. Any internal error lets the call through (exit 0) with a warning:
the CI check `lock` remains the authority.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def _apply(tool: str, tool_input: dict, text: str) -> str | None:
    """Text of the file after the edit, or None when it cannot be predicted."""
    if tool == "Write":
        return tool_input.get("content")
    edits = tool_input.get("edits") if tool == "MultiEdit" else [tool_input] if tool == "Edit" else None
    if not edits:
        return None
    for edit in edits:
        old, new = edit.get("old_string", ""), edit.get("new_string", "")
        if not old or old not in text:
            return None
        text = text.replace(old, new) if edit.get("replace_all") else text.replace(old, new, 1)
    return text


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        target = payload.get("tool_input", {}).get("file_path") or payload.get("tool_input", {}).get("notebook_path")
        if not target:
            return 0
        root = Path(__file__).resolve().parents[2]
        sys.path.insert(0, str(root / "tools" / "governance"))
        from bcgov import frontmatter  # noqa: E402
        from bcgov.core import frozen_digest, load_policy  # noqa: E402

        path = Path(target)
        if not path.is_absolute():
            path = Path(payload.get("cwd") or root) / path
        try:
            rel = path.resolve().relative_to(root).as_posix()
        except ValueError:
            return 0
        if rel == "tools/governance/accepted.lock.json":
            print("R06 : le verrou des décisions ne se modifie pas à la main. "
                  "Utiliser `python3 tools/governance/check.py lock` (avec --authorize ARB-XXXX si nécessaire).",
                  file=sys.stderr)
            return 2
        policy = load_policy(root)
        decided = set(policy["statuses"]["decided"]) | {"remplacee"}
        try:
            locked = set(json.loads((root / "tools/governance/accepted.lock.json").read_text(encoding="utf-8"))["entries"])
        except (OSError, ValueError, KeyError):
            locked = set()
        for prefix, reg in policy["registries"].items():
            if Path(rel).parent.as_posix() != reg["dir"] or not path.is_file():
                continue
            old_text = path.read_text(encoding="utf-8")
            meta, body = frontmatter.parse(old_text)
            if meta.get("id") in locked or (reg.get("protected") and meta.get("status") in decided):
                new_text = _apply(payload.get("tool_name", ""), payload.get("tool_input", {}), old_text)
                if new_text is not None:
                    try:
                        new_meta, new_body = frontmatter.parse(new_text)
                    except frontmatter.FrontMatterError:
                        new_meta, new_body = None, None
                    if new_meta is not None and frozen_digest(new_meta, new_body) == frozen_digest(meta, body):
                        return 0
                print(f"R06 : {meta.get('id')} est au statut '{meta.get('status')}'. "
                      "Une décision acceptée ne se modifie qu'après un arbitrage ARB accepté et fusionné sur main "
                      "(voir docs/governance/lifecycle.md). Seuls les champs de cycle de vie évoluent : "
                      "demander l'accord du propriétaire avant toute modification.",
                      file=sys.stderr)
                return 2
        return 0
    except Exception as exc:  # noqa: BLE001 - a hook must never break the session
        print(f"guard_protected_records : contrôle non effectué ({exc})", file=sys.stderr)
        return 0


if __name__ == "__main__":
    sys.exit(main())
