"""Test helpers: build a disposable copy of the repository, mutate it, run checks."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from bcgov import checks, frontmatter
from bcgov.core import ERROR, Context, load_policy

REPO = Path(__file__).resolve().parents[3]
GIT_ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
    "GIT_COMMITTER_NAME": "test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
}

# ---- registre fictif (ANO-0026) ----------------------------------------
# Contrôles propres sur ce registre. Les documents du dépôt citant toujours les
# fiches retirées, `documents` et `references` ne le sont pas.
FICTIVE_CHECKS = ["registries", "statuses", "traceability", "lock", "reports"]
ANOMALY = "docs/anomalies/ANO-9990-x.md"
_MANDATE = "docs/mandates/LOT-00A-production-harness.md"
_REPORT = "docs/reports/LOT-00A-delivery-report.md"
_REVIEW = "docs/reports/LOT-00A-independent-review.md"
# Les tests modifient ces lignes : statut, date, périmètre, rapport, relecture, fin.
_MANDATE_TEXT = f"""---
id: LOT-00A
title: "Mandat fictif"
status: implementee
date: 2026-12-15
owner_role: propriétaire
decided_by: Jean-François
decision_date: 2026-12-15
refs: []
branch: lot-00a-production-harness
scope_allowed:
  - AGENTS.md
  - docs/*
  - tools/governance/*
scope_forbidden:
  - src/*
  - tools/simulation/*
report: {_REPORT}
review: {_REVIEW}
---

# LOT-00A — Mandat fictif

FIN DU MANDAT
"""
_ANOMALY_TEXT = """---
id: ANO-9990
title: "Anomalie fictive"
status: implementee
date: 2026-12-15
owner_role: A14
decided_by: A01
decision_date: 2026-12-15
severity: majeur
refs: [LOT-00A]
---

# ANO-9990 — Anomalie fictive
"""


def repo_files() -> list[str]:
    try:
        out = subprocess.run(["git", "-C", str(REPO), "ls-files", "--cached", "--others", "--exclude-standard"],
                             capture_output=True, check=True, text=True)
        files = out.stdout.splitlines()
    except (OSError, subprocess.CalledProcessError):
        files = [p.relative_to(REPO).as_posix() for p in REPO.rglob("*")
                 if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts]
    return [f for f in files if (REPO / f).is_file()]


class RepoCase(unittest.TestCase):
    """Each test gets a fresh copy of the repository in a temporary directory."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "repo"
        for rel in repo_files():
            dest = self.root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / rel, dest)
        for d in load_policy(self.root)["required_dirs"]:
            (self.root / d).mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    # ---- file helpers --------------------------------------------------
    def path(self, rel: str) -> Path:
        return self.root / rel

    def read(self, rel: str) -> str:
        return self.path(rel).read_text(encoding="utf-8")

    def write(self, rel: str, text: str) -> None:
        p = self.path(rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def replace(self, rel: str, old: str, new: str) -> None:
        text = self.read(rel)
        self.assertIn(old, text, f"motif absent de {rel}")
        self.write(rel, text.replace(old, new, 1))

    def remove(self, rel: str) -> None:
        p = self.path(rel)
        shutil.rmtree(p) if p.is_dir() else p.unlink()

    def add_record(self, rel: str, text: str) -> str:
        """Dépose une fiche fictive et sa ligne d'index ; retourne cette ligne."""
        meta, _ = frontmatter.parse(text)
        self.assertFalse(self.path(rel).exists(), f"{rel} existe déjà")
        known = Context(self.root, load_policy(self.root)).record_map()
        self.assertNotIn(meta["id"], known, f"{meta['id']} existe déjà")
        self.write(rel, text)
        folder, name = rel.rsplit("/", 1)
        row = f"| [{meta['id']}]({name}) | Test | {meta['status']} |"
        self.write(f"{folder}/README.md", self.read(f"{folder}/README.md") + f"\n{row}\n")
        return row

    def use_fictive_registry(self) -> None:
        """Remplace, dans la copie, les fiches réelles et leurs lignes d'index par
        un registre fictif : LOT-00A livré, avec rapport et relecture, et une
        anomalie. À appeler avant init_git ; vérifie que le départ est propre."""
        policy = load_policy(self.root)
        for reg in policy["registries"].values():
            for fiche in self.path(reg["dir"]).glob("*.md"):
                if fiche.name != "README.md":
                    fiche.unlink()
            index = f"{reg['dir']}/README.md"
            self.write(index, re.sub(r"(?m)^\|\s*\[[A-Z]{3}-[0-9A-Z]+\].*\n?", "", self.read(index)))
        self.add_record(_MANDATE, _MANDATE_TEXT)
        self.add_record(ANOMALY, _ANOMALY_TEXT)
        sections = "".join(f"## {n}. {title}\n\nTexte fictif de LOT-00A.\n\n"
                           for n, title in enumerate(policy["report_required_sections"], 1))
        self.write(_REPORT, f"# LOT-00A — Rapport fictif\n\n{sections}")
        self.write(_REVIEW, "# Relecture fictive\n\n## Synthèse\n\nAucun constat.\n")
        entries = checks.compute_lock(Context(self.root, policy))
        self.write("tools/governance/accepted.lock.json", json.dumps({"version": 1, "entries": entries}))
        self.assertClean(FICTIVE_CHECKS)

    def edit_policy(self, change) -> None:
        """Modifie la politique de la copie ; à appeler avant init_git."""
        policy = load_policy(self.root)
        change(policy)
        self.write("tools/governance/policy.json", json.dumps(policy, ensure_ascii=False, indent=2))

    # ---- git helpers ---------------------------------------------------
    def git(self, *args: str) -> str:
        out = subprocess.run(["git", "-C", str(self.root), *args], capture_output=True,
                             check=True, text=True, env=GIT_ENV)
        return out.stdout

    def init_git(self, branch: str = "lot-00a-production-harness") -> None:
        """Commit the current tree on main, then switch to a work branch."""
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.git("checkout", "-q", "-b", branch)

    def commit(self, message: str = "change") -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    # ---- running checks ------------------------------------------------
    def run_checks(self, only: list[str] | None = None, base: str | None = None,
                   branch: str | None = "lot-00a-production-harness", lot: str | None = None,
                   audit: bool = False):
        ctx = Context(self.root, load_policy(self.root), base=base, branch=branch, lot=lot, audit=audit)
        return checks.run(ctx, only)

    def codes(self, only=None, **kw) -> set[str]:
        return {f.code for f in self.run_checks(only, **kw) if f.severity == ERROR}

    def assertCode(self, code: str, only=None, **kw) -> None:
        found = self.run_checks(only, **kw)
        errors = [f for f in found if f.severity == ERROR]
        self.assertIn(code, {f.code for f in errors},
                      f"{code} attendu ; obtenu : " + "; ".join(f.render() for f in errors))

    def assertClean(self, only=None, **kw) -> None:
        errors = [f for f in self.run_checks(only, **kw) if f.severity == ERROR]
        self.assertEqual([], [f.render() for f in errors])
