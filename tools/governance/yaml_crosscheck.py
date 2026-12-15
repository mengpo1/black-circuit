#!/usr/bin/env python3
"""CI-only cross-checks with a real YAML parser (PyYAML):

1. every front matter read by the strict built-in parser is read identically by
   PyYAML, so that Claude Code and the harness see the same profiles and records;
2. every workflow is checked semantically (permissions at every level, triggers,
   pinned actions), which the stdlib line-based check can only approximate.

    python3 tools/governance/yaml_crosscheck.py [ROOT]
"""

import sys
from pathlib import Path

import json
import re

import yaml  # CI dependency, see requirements-ci.txt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bcgov import frontmatter  # noqa: E402


def normalize(value):
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v) for v in value]
    return str(value)


def check_workflows(root: Path) -> int:
    policy = json.loads((root / "tools" / "governance" / "policy.json").read_text(encoding="utf-8"))
    wf = policy["workflows"]
    errors = 0

    def perms_ok(where: str, perms) -> int:
        if perms is None:
            return 0
        if not isinstance(perms, dict):
            print(f"PERMISSIONS {where} : {perms!r} (bloc explicite attendu)")
            return 1
        bad = 0
        for scope, level in perms.items():
            if level != "none" and wf["allowed_permissions"].get(scope) != level:
                print(f"PERMISSIONS {where} : {scope}: {level}")
                bad += 1
        return bad

    def walk_uses(node, where: str) -> int:
        bad = 0
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "uses" and isinstance(value, str):
                    if not value.startswith("./") and not re.search(r"@[0-9a-f]{40}$", value):
                        print(f"NON ÉPINGLÉE {where} : {value}")
                        bad += 1
                else:
                    bad += walk_uses(value, where)
        elif isinstance(node, list):
            for item in node:
                bad += walk_uses(item, where)
        return bad

    for path in sorted((root / wf["dir"]).glob("*.y*ml")):
        where = path.relative_to(root).as_posix()
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        triggers = doc.get("on", doc.get(True, {}))
        names = set(triggers) if isinstance(triggers, dict) else set(triggers if isinstance(triggers, list) else [triggers])
        for trig in sorted(names & set(wf["forbidden_triggers"])):
            print(f"DÉCLENCHEUR {where} : {trig}")
            errors += 1
        if "permissions" not in doc:
            print(f"PERMISSIONS {where} : bloc racine absent")
            errors += 1
        errors += perms_ok(where, doc.get("permissions"))
        for job_id, job in (doc.get("jobs") or {}).items():
            errors += perms_ok(f"{where} job {job_id}", (job or {}).get("permissions"))
        errors += walk_uses(doc, where)
    print(f"workflows : {errors} écart(s)")
    return errors


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2])
    files = sorted((root / ".claude" / "agents").glob("*.md"))
    files += [p for p in sorted((root / "docs").rglob("*.md"))
              if p.read_text(encoding="utf-8").startswith("---\n") and "templates" not in p.parts]
    errors = 0
    for path in files:
        text = path.read_text(encoding="utf-8")
        lines, _ = frontmatter.split(text)
        ours = frontmatter.parse_lines(lines)
        theirs = yaml.safe_load("\n".join(lines)) or {}
        theirs = {k: normalize(v) for k, v in theirs.items()}
        if ours != theirs:
            errors += 1
            print(f"DIVERGENCE {path.relative_to(root).as_posix()}:\n  harnais={ours}\n  yaml   ={theirs}")
    print(f"{len(files)} en-tête(s) comparé(s), {errors} divergence(s)")
    errors += check_workflows(root)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
