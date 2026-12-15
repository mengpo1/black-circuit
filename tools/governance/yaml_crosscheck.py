#!/usr/bin/env python3
"""CI-only cross-check: every front matter read by the strict built-in parser
must be read identically by a real YAML parser (PyYAML), so that Claude Code
and the harness see the same agent profiles and records.

    python3 tools/governance/yaml_crosscheck.py [ROOT]
"""

import sys
from pathlib import Path

import yaml  # CI dependency, see requirements-ci.txt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bcgov import frontmatter  # noqa: E402


def normalize(value):
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v) for v in value]
    return str(value)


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
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
