"""Semantic workflow checks with PyYAML (run in the CI 'config' job; skipped
where PyYAML is not installed)."""

import subprocess
import sys
import unittest

from tests.helpers import RepoCase

try:
    import yaml  # noqa: F401
    HAVE_YAML = True
except ImportError:
    HAVE_YAML = False

WF = ".github/workflows/governance.yml"


@unittest.skipUnless(HAVE_YAML, "PyYAML absent : contrôle croisé exécuté en CI (job config)")
class YamlCrossCheckTests(RepoCase):
    def run_cross(self) -> int:
        return subprocess.run([sys.executable, str(self.root / "tools/governance/yaml_crosscheck.py"), str(self.root)],
                              capture_output=True, text=True).returncode

    def test_repository_is_consistent(self):
        self.assertEqual(0, self.run_cross())

    def test_divergent_front_matter(self):
        # 'yes' is a string for the harness but a boolean for YAML 1.1 readers.
        self.replace(".claude/agents/a05-gameplay.md", "effort: high", "effort: high\nbackground: yes")
        self.assertEqual(1, self.run_cross())

    def test_variants_missed_by_line_reading_are_caught(self):
        variants = {
            "quoted key": ("permissions:\n  contents: read\n", "\"permissions\":\n  contents: write\n"),
            "quoted trigger": ("  workflow_dispatch:\n", "  workflow_dispatch:\n  \"pull_request_target\":\n"),
            "flow uses": ("      - name: Tests positifs", "      - {uses: actions/github-script@v7}\n      - name: Tests positifs"),
            "job escalation": ("  checks:\n", "  checks:\n    \"permissions\": {id-token: write}\n"),
        }
        original = self.read(WF)
        for label, (old, new) in variants.items():
            with self.subTest(label):
                self.write(WF, original.replace(old, new, 1))
                self.assertEqual(1, self.run_cross())
        self.write(WF, original)

    def test_duplicate_keys_are_refused(self):
        self.replace(WF, "permissions:\n  contents: read\n", "permissions:\n  contents: write\npermissions:\n  contents: read\n")
        self.assertEqual(1, self.run_cross())

    def test_local_composite_action_must_pin(self):
        self.write(".github/actions/setup/action.yml",
                   "name: s\nruns:\n  using: composite\n  steps:\n    - uses: some-org/some-action@main\n")
        self.assertEqual(1, self.run_cross())
