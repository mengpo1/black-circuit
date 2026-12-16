#!/usr/bin/env python3
"""Black Circuit governance checks. Standard library only; Python >= 3.10.

    python3 tools/governance/check.py                 # all checks
    python3 tools/governance/check.py --base origin/main check --json
    python3 tools/governance/check.py lock            # lock newly accepted records
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bcgov.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
