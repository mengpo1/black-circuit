"""Positive and negative tests for every governance check.

Each negative test applies one targeted mutation to a copy of the real
repository, or of a fictive registry when it needs records in a given state
(ANO-0026), and asserts the exact finding code; the positive tests assert the
unmodified repository is clean, so a check that flags everything or nothing
fails one side or the other.
"""

import json
import unittest

from bcgov.core import Context, load_policy
from tests.helpers import ANOMALY, FICTIVE_CHECKS, RepoCase

OWNER = "Jean-François"
MANDATE = "docs/mandates/LOT-00A-production-harness.md"
A13 = ".claude/agents/a13-relecture-independante.md"
A05 = ".claude/agents/a05-gameplay.md"
LOCK = "tools/governance/accepted.lock.json"
WF = ".github/workflows/governance.yml"


def record(rid: str, status: str, extra: str = "", refs: str = "[LOT-00A]", body: str = "Corps.") -> str:
    return (f"---\nid: {rid}\ntitle: \"Test\"\nstatus: {status}\ndate: 2026-12-15\n"
            f"owner_role: A14\nrefs: {refs}\n{extra}---\n\n# {rid}\n\n{body}\n")


ACCEPTED = f"decided_by: {OWNER}\ndecision_date: 2026-12-15\n"


class RealRepositoryTests(RepoCase):
    def test_repository_is_clean(self):
        self.assertClean()

    def test_repository_is_clean_against_itself_as_base(self):
        self.init_git()
        # Branche valide quel que soit le statut des lots réels.
        self.assertClean(base="main", branch="main")


class FictiveRegistryTests(RepoCase):
    def test_fictive_registry_is_clean(self):
        self.use_fictive_registry()
        records = Context(self.root, load_policy(self.root)).record_map()
        self.assertEqual(["ANO-9990", "LOT-00A"], sorted(records))
        self.assertClean(FICTIVE_CHECKS)
        self.init_git()
        self.assertClean(FICTIVE_CHECKS + ["scope"], base="main")


class DocumentTests(RepoCase):
    def test_missing_required_file(self):
        self.remove("CONTRIBUTING.md")
        self.assertCode("DOC001", ["documents"])

    def test_empty_required_file(self):
        self.write("CHANGELOG.md", "  \n")
        self.assertCode("DOC001", ["documents"])

    def test_missing_required_dir(self):
        self.remove("docs/roadmap")
        self.assertCode("DOC002", ["documents"])

    def test_broken_relative_link(self):
        self.write("docs/architecture/note.md", "# Note\n\n[voir](absent.md)\n")
        self.assertCode("DOC003", ["documents"])

    def test_links_in_code_fences_and_urls_are_ignored(self):
        self.write("docs/architecture/note.md", "# Note\n\n```md\n[x](absent.md)\n```\n[web](https://example.org)\n[ancre](#note)\n")
        self.assertClean(["documents"])


class AgentTests(RepoCase):
    def test_missing_profile(self):
        self.remove(A05)
        self.assertCode("AGT001", ["agents"])

    def test_unknown_profile(self):
        self.write(".claude/agents/a99-intrus.md", self.read(A05).replace("a05-gameplay", "a99-intrus"))
        self.assertCode("AGT002", ["agents"])

    def test_invalid_front_matter(self):
        self.replace(A05, "model: sonnet", "model: sonnet: high")
        self.assertCode("AGT003", ["agents"])

    def test_missing_field(self):
        text = self.read(A05)
        self.write(A05, "\n".join(l for l in text.split("\n") if not l.startswith("description:")))
        self.assertCode("AGT004", ["agents"])

    def test_model_differs_from_roster(self):
        self.replace(A05, "model: sonnet", "model: opus")
        self.assertCode("AGT005", ["agents"])

    def test_unknown_model(self):
        self.replace(A05, "model: sonnet", "model: gpt")
        self.assertCode("AGT005", ["agents"])

    def test_effort_differs_from_roster(self):
        self.replace(A05, "effort: high", "effort: low")
        self.assertCode("AGT006", ["agents"])

    def test_missing_section(self):
        self.replace(A05, "## Escalade", "## Remarques")
        self.assertCode("AGT007", ["agents"])

    def test_readonly_reviewer_with_write_tool(self):
        self.replace(A13, "tools: Read, Grep, Glob, Bash", "tools: Read, Grep, Glob, Bash, Write")
        self.assertCode("AGT008", ["agents"])

    def test_readonly_reviewer_without_denylist(self):
        self.replace(A13, "disallowedTools: Edit, Write, MultiEdit, NotebookEdit\n", "disallowedTools: Edit, Write, NotebookEdit\n")
        self.assertCode("AGT008", ["agents"])

    def test_readonly_reviewer_with_agent_tool(self):
        self.replace(A13, "tools: Read, Grep, Glob, Bash", "tools: Read, Grep, Glob, Bash, Agent")
        self.assertCode("AGT008", ["agents"])

    def test_readonly_reviewer_without_tool_list(self):
        self.replace(A13, "tools: Read, Grep, Glob, Bash\n", "")
        self.assertCode("AGT008", ["agents"])

    def test_duplicate_profile_name(self):
        self.write(".claude/agents/a05-gameplay-bis.md", self.read(A05))
        self.assertCode("AGT010", ["agents"])

    def test_readonly_reviewer_without_plan_mode(self):
        self.replace(A13, "permissionMode: plan\n", "")
        self.assertCode("AGT008", ["agents"])

    def test_file_name_mismatch(self):
        self.write(".claude/agents/autre-nom.md", self.read(A05))
        self.remove(A05)
        self.assertCode("AGT009", ["agents"])

    def test_title_mismatch(self):
        self.replace(A05, "# A05", "# A06")
        self.assertCode("AGT009", ["agents"])


class InstructionTests(RepoCase):
    def test_claude_md_must_import_agents_md(self):
        self.replace("CLAUDE.md", "@AGENTS.md\n", "voir AGENTS.md\n")
        self.assertCode("INS001", ["instructions"])

    def test_unknown_rule_reference(self):
        self.replace("CLAUDE.md", "(R17)", "(R99)")
        self.assertCode("INS002", ["instructions"])

    def test_unknown_rule_reference_in_profile(self):
        self.replace(A05, "(R15)", "(R42)")
        self.assertCode("INS002", ["instructions"])

    def test_rule_missing_from_agents_md(self):
        self.replace("AGENTS.md", "| R09 | Toute hypothèse est signalée |\n", "")
        self.assertCode("INS003", ["instructions"])

    def test_roster_table_mismatch(self):
        self.replace("docs/governance/team.md", "| A12 | Documentation et CI | haiku | medium |", "| A12 | Documentation et CI | sonnet | medium |")
        self.assertCode("INS004", ["instructions"])

    def test_roster_table_missing_agent(self):
        text = self.read("AGENTS.md")
        self.write("AGENTS.md", "\n".join(l for l in text.split("\n") if not l.startswith("| A07 |")))
        self.assertCode("INS004", ["instructions"])

    def test_roster_table_unknown_agent(self):
        self.replace("AGENTS.md", "| A16 |", "| A17 | Intrus | opus | max | `a17` |\n| A16 |")
        self.assertCode("INS004", ["instructions"])

    def test_duplicate_rule(self):
        text = self.read("docs/governance/production-rules.md")
        self.write("docs/governance/production-rules.md", text + "\n### R03 — Doublon\n")
        self.assertCode("INS005", ["instructions"])


class RegistryTests(RepoCase):
    def test_duplicate_identifier(self):
        self.write("docs/decisions/ADR-0001-copie.md", self.read("docs/decisions/ADR-0001-registry-format.md"))
        self.assertCode("REG005", ["registries"])

    def test_reserved_identifier_can_be_deposited_on_a_governance_branch(self):
        # ANO-0017: a reserved identifier is citable, not forbidden as a record.
        # Réservé fictif : un réservé réel finit par avoir sa fiche.
        self.edit_policy(lambda p: p["reserved_ids"].update({"LOT-99Y": "fictif"}))
        self.init_git("gouvernance-lot-00b")
        self.write("docs/mandates/LOT-99Y-x.md", record("LOT-99Y", "proposition",
                   "branch: lot-99y-x\nscope_allowed:\n  - docs/*\nscope_forbidden: []\n"))
        self.replace("docs/mandates/README.md", "| [LOT-00A]", "| [LOT-99Y](LOT-99Y-x.md) | x | proposition |\n| [LOT-00A]")
        self.commit()
        self.assertClean(base="main", branch="gouvernance-lot-00b")

    def test_bad_identifier_format(self):
        self.write("docs/decisions/ADR-12-x.md", record("ADR-12", "proposition"))
        self.assertCode("REG003", ["registries"])

    def test_file_name_must_match_id(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0008", "proposition"))
        self.assertCode("REG004", ["registries"])

    def test_missing_field(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition").replace("owner_role: A14\n", ""))
        self.assertCode("REG002", ["registries"])

    def test_bad_date(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition").replace("2026-12-15", "15/12/2026"))
        self.assertCode("REG002", ["registries"])

    def test_record_in_wrong_registry(self):
        self.write("docs/decisions/RSK-0009-x.md", record("RSK-0009", "proposition", "probability: moyen\nimpact: moyen\n"))
        self.assertCode("REG006", ["registries"])

    def test_unparsable_record(self):
        self.write("docs/decisions/ADR-0009-x.md", "pas d'en-tête\n")
        self.assertCode("REG001", ["registries"])

    def test_index_status_out_of_date(self):
        row = self.add_record("docs/decisions/ADR-9999-x.md", record("ADR-9999", "proposition"))
        self.assertClean(["registries"])
        # Seul le statut recopié dans l'index diverge de la fiche.
        self.replace("docs/decisions/README.md", row, row.replace("| proposition |", "| acceptee |"))
        self.assertCode("REG008", ["registries"])

    def test_index_row_without_record(self):
        self.use_fictive_registry()
        index = "docs/decisions/README.md"
        self.write(index, self.read(index) + "\n| [ADR-0007](ADR-0007-x.md) | Fantôme | proposition |\n")
        found = [f for f in self.run_checks(["registries"]) if f.code == "REG008"]
        self.assertTrue(any("ADR-0007" in f.message for f in found), found)

    def test_record_missing_from_index(self):
        self.use_fictive_registry()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition"))
        self.assertCode("REG008", ["registries"])

    def test_stray_file(self):
        self.write("docs/decisions/notes.txt", "x\n")
        self.assertCode("REG007", ["registries"])


class ReferenceTests(RepoCase):
    def test_unknown_identifier_in_text(self):
        self.assertClean(["references"])
        self.write("docs/roadmap/note.md", "# Note\n\nVoir ADR-0099.\n")
        self.assertCode("REF001", ["references"])

    def test_reserved_identifier_in_text_is_allowed(self):
        self.assertIn("LOT-00B", self.read(MANDATE))
        # Réservé fictif sans fiche : il garde le test probant après le dépôt de LOT-00B.
        self.edit_policy(lambda p: p["reserved_ids"].update({"LOT-99Y": "fictif"}))
        self.write("docs/architecture/note.md", "# Note\n\nVoir LOT-99Y.\n")
        self.assertClean(["references"])

    def test_unknown_identifier_in_refs(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition", refs="[LOT-00A, ARB-0042]"))
        self.assertCode("REF002", ["references"])

    def test_malformed_identifier_in_depends_on(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition", "depends_on: [quelque-chose]\n"))
        self.assertCode("REF002", ["references"])

    def test_self_reference(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition", refs="[ADR-0009]"))
        self.assertCode("REF002", ["references"])

    def test_missing_report_file(self):
        self.use_fictive_registry()
        self.assertNotIn("REF003", self.codes(["references"]))
        self.replace(MANDATE, "report: docs/reports/LOT-00A-delivery-report.md", "report: docs/reports/absent.md")
        self.assertCode("REF003", ["references"])


class StatusTests(RepoCase):
    def test_unknown_status(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "validated"))
        self.assertCode("STA001", ["statuses"])

    def test_status_not_allowed_in_registry(self):
        self.write("docs/mandates/LOT-09Z-x.md", record("LOT-09Z", "etude", "branch: lot-09z-x\nscope_allowed: []\nscope_forbidden: []\n", refs="[]"))
        self.assertCode("STA001", ["statuses"])

    def test_abandon_without_reason(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "abandonnee"))
        self.assertCode("STA002", ["statuses"])

    def test_acceptance_without_decider(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "acceptee"))
        self.assertCode("STA003", ["statuses"])

    def test_acceptance_by_agent_where_owner_required(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "acceptee", "decided_by: A01\ndecision_date: 2026-12-15\n"))
        self.assertCode("STA004", ["statuses"])

    def test_manual_validation_requires_owner(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "validee", ACCEPTED + "verification: ci\nvalidated_by: A13\nvalidation_date: 2026-12-15\n"))
        self.assertCode("STA005", ["statuses"])

    def test_automated_verification_requires_evidence(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "verifiee", ACCEPTED))
        self.assertCode("STA006", ["statuses"])

    def test_decision_cannot_depend_on_proposal(self):
        path = "docs/decisions/ADR-9999-x.md"
        self.add_record("docs/decisions/ADR-9998-x.md", record("ADR-9998", "proposition"))
        self.add_record(path, record("ADR-9999", "proposition", "depends_on: [ADR-9998]\n"))
        self.assertClean(["statuses", "registries", "lock"])
        # La fiche dépendante devient une décision, sa dépendance reste proposée.
        self.replace(path, "status: proposition\n", "status: acceptee\n" + ACCEPTED)
        self.assertCode("STA007", ["statuses"])

    def test_superseded_without_successor(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "remplacee", ACCEPTED))
        self.assertCode("STA010", ["statuses"])

    def test_invalid_severity(self):
        self.write("docs/anomalies/ANO-0009-x.md", record("ANO-0009", "proposition", "severity: critique\n"))
        self.assertCode("STA009", ["statuses"])

    def test_invalid_risk_level(self):
        self.write("docs/governance/risks/RSK-0009-x.md", record("RSK-0009", "proposition", "probability: forte\nimpact: moyen\n"))
        self.assertCode("STA009", ["statuses"])

    def test_well_formed_acceptance_is_clean(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "verifiee", ACCEPTED + "verification: \"run CI 1\"\n"))
        self.assertClean(["statuses", "traceability", "references"])

    def test_status_regression_against_base(self):
        self.use_fictive_registry()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "etude"))
        self.init_git()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition"))
        self.commit()
        self.assertCode("STA008", ["statuses"], base="main")

    def test_terminal_status_change_against_base(self):
        self.use_fictive_registry()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "abandonnee", "reason: test\n"))
        self.init_git()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "etude"))
        self.commit()
        self.assertCode("STA008", ["statuses"], base="main")

    def test_deleted_decided_record_against_base(self):
        self.use_fictive_registry()
        self.init_git()
        self.remove(MANDATE)
        self.commit()
        self.assertCode("STA008", ["statuses"], base="main")

    def test_deferred_record_must_resume_as_proposal(self):
        self.use_fictive_registry()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "reportee", "reason: test\n"))
        self.init_git()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "acceptee", ACCEPTED))
        self.commit()
        self.assertCode("STA008", ["statuses"], base="main")

    def test_deleted_terminal_record_against_base(self):
        self.use_fictive_registry()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "abandonnee", "reason: test\n"))
        self.init_git()
        self.remove("docs/decisions/ADR-0009-x.md")
        self.commit()
        self.assertCode("STA008", ["statuses"], base="main")

    def test_deferring_a_decision_requires_owner_arbitration(self):
        self.use_fictive_registry()
        self.init_git()
        self.replace(MANDATE, "status: implementee", "status: reportee\nreason: test")
        self.commit()
        self.assertCode("STA011", ["statuses"], base="main")

    def test_deferring_a_decision_with_owner_arbitration(self):
        self.use_fictive_registry()
        self.write("docs/governance/arbitrages/ARB-0009-x.md",
                   record("ARB-0009", "acceptee", ACCEPTED + "decision: \"oui\"\nauthorizes: [LOT-00A]\n"))
        self.init_git()
        self.replace(MANDATE, "status: implementee", "status: reportee\nreason: test")
        self.commit()
        self.assertNotIn("STA011", self.codes(["statuses"], base="main"))

    def test_new_decision_is_flagged_for_owner(self):
        self.use_fictive_registry()
        self.init_git()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "acceptee", ACCEPTED))
        self.write("docs/governance/arbitrages/ARB-0009-x.md",
                   record("ARB-0009", "acceptee", ACCEPTED + "decision: \"oui\"\nauthorizes: [LOT-00A]\n"))
        self.commit()
        found = {(f.code, f.path) for f in self.run_checks(["statuses"], base="main") if f.severity == "warning"}
        self.assertIn(("DEC001", "docs/decisions/ADR-0009-x.md"), found)
        self.assertIn(("DEC002", "docs/governance/arbitrages/ARB-0009-x.md"), found)

    def test_deferring_with_arbitration_for_another_record(self):
        self.use_fictive_registry()
        self.write("docs/governance/arbitrages/ARB-0009-x.md",
                   record("ARB-0009", "acceptee", ACCEPTED + "decision: \"oui\"\nauthorizes: [ANO-9990]\n"))
        self.init_git()
        self.replace(MANDATE, "status: implementee", "status: reportee\nreason: test")
        self.commit()
        self.assertCode("STA011", ["statuses"], base="main")

    def test_deferring_with_arbitration_added_in_same_change(self):
        self.use_fictive_registry()
        self.init_git()
        self.write("docs/governance/arbitrages/ARB-0009-x.md",
                   record("ARB-0009", "acceptee", ACCEPTED + "decision: \"oui\"\nauthorizes: [LOT-00A]\n"))
        self.replace(MANDATE, "status: implementee", "status: reportee\nreason: test")
        self.commit()
        self.assertCode("STA011", ["statuses"], base="main")

    def test_unprotected_registry_deferral_needs_no_arbitration(self):
        self.write("docs/anomalies/ANO-0099-x.md", record("ANO-0099", "acceptee", "decided_by: A01\ndecision_date: 2026-12-15\nseverity: mineur\n"))
        self.init_git()
        self.write("docs/anomalies/ANO-0099-x.md", record("ANO-0099", "reportee", "decided_by: A01\ndecision_date: 2026-12-15\nseverity: mineur\nreason: test\n"))
        self.commit()
        self.assertNotIn("STA011", self.codes(["statuses"], base="main"))

    def test_status_change_of_existing_decision_is_flagged(self):
        self.use_fictive_registry()
        self.init_git()
        self.replace(MANDATE, "status: implementee", "status: verifiee\nverification: \"run\"")
        self.commit()
        found = {(f.code, f.path) for f in self.run_checks(["statuses"], base="main")}
        self.assertIn(("DEC001", MANDATE), found)

    def test_owner_only_act_outside_protected_registry_is_flagged(self):
        self.use_fictive_registry()
        self.init_git()
        self.replace(ANOMALY, "status: implementee",
                     f"status: validee\nverification: \"run\"\nvalidated_by: {OWNER}\nvalidation_date: 2026-12-16")
        self.commit()
        found = {f.code for f in self.run_checks(["statuses"], base="main")}
        self.assertIn("DEC001", found)

    def test_side_statuses_are_flagged(self):
        for status, extra in (("reportee", "reason: t\n"), ("abandonnee", "reason: t\n")):
            with self.subTest(status):
                self.setUp()
                self.use_fictive_registry()
                self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition"))
                self.init_git()
                self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", status, extra))
                self.commit()
                found = {(f.code, f.path) for f in self.run_checks(["statuses"], base="main")}
                self.assertIn(("DEC001", "docs/decisions/ADR-0009-x.md"), found)

    def test_decider_switched_to_owner_is_flagged(self):
        self.use_fictive_registry()
        self.init_git("gouvernance-x")
        self.replace(ANOMALY, "decided_by: A01", f"decided_by: {OWNER}")
        self.commit()
        self.assertIn("DEC001", {f.code for f in self.run_checks(["statuses"], base="main")})

    def test_authorizes_change_is_flagged(self):
        self.use_fictive_registry()
        self.write("docs/governance/arbitrages/ARB-0009-x.md", record("ARB-0009", "proposition", "authorizes: []\n"))
        self.init_git()
        self.write("docs/governance/arbitrages/ARB-0009-x.md", record("ARB-0009", "proposition", "authorizes: [LOT-00A]\n"))
        self.commit()
        found = {f.code for f in self.run_checks(["statuses"], base="main")}
        self.assertIn("DEC002", found)

    def test_new_record_created_beyond_acceptance_is_flagged(self):
        self.use_fictive_registry()
        self.init_git()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "implementee", ACCEPTED))
        self.commit()
        found = {(f.code, f.path) for f in self.run_checks(["statuses"], base="main")}
        self.assertIn(("DEC001", "docs/decisions/ADR-0009-x.md"), found)

    def test_forward_transition_is_clean(self):
        self.use_fictive_registry()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition"))
        self.init_git()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "etude"))
        self.commit()
        self.assertClean(["statuses"], base="main")


class TraceabilityTests(RepoCase):
    def test_decision_without_mandate_or_arbitration(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "acceptee", ACCEPTED, refs="[RSK-0001]"))
        self.assertCode("TRC001", ["traceability"])

    def test_mechanic_without_arbitration(self):
        self.write("docs/gameplay/mechanics/MEC-0009-x.md", record("MEC-0009", "acceptee", ACCEPTED))
        self.assertCode("TRC002", ["traceability"])

    def test_anomaly_without_lot(self):
        self.write("docs/anomalies/ANO-0009-x.md", record("ANO-0009", "proposition", "severity: mineur\n", refs="[]"))
        self.assertCode("TRC003", ["traceability"])

    def test_accepted_arbitration_without_decision(self):
        self.write("docs/governance/arbitrages/ARB-0009-x.md", record("ARB-0009", "acceptee", ACCEPTED))
        self.assertCode("TRC004", ["traceability"])


class LockTests(RepoCase):
    ARB = "docs/governance/arbitrages/ARB-0009-x.md"

    def setUp(self) -> None:
        super().setUp()
        self.use_fictive_registry()

    def lock(self, *authorize: str) -> int:
        import contextlib
        import io
        from bcgov import cli
        args = ["--root", str(self.root), "--branch", "lot-00a-production-harness", "lock"]
        for arb in authorize:
            args += ["--authorize", arb]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return cli.main(args)

    def arb(self, status: str = "acceptee", decider: str = OWNER, authorizes: str = "[LOT-00A]",
            rid: str = "ARB-0009", path: str | None = None) -> None:
        extra = f"decided_by: {decider}\ndecision_date: 2026-12-15\ndecision: \"oui\"\n" if status != "proposition" else ""
        self.write(path or self.ARB, record(rid, status, extra + f"authorizes: {authorizes}\n"))

    def amend(self, suffix: str = " (complété)") -> None:
        self.replace(MANDATE, "FIN DU MANDAT", "FIN DU MANDAT" + suffix)

    def forge_lock(self) -> None:
        """Recompute every digest without any authorization (what a bypass would do)."""
        from bcgov import checks
        from bcgov.core import Context, load_policy
        data = json.loads(self.read(LOCK))
        data["entries"] = checks.compute_lock(Context(self.root, load_policy(self.root)), data["entries"])
        self.write(LOCK, json.dumps(data))

    # ---- local view ----------------------------------------------------
    def test_accepted_body_modified(self):
        self.amend()
        self.assertCode("LCK002", ["lock"])

    def test_accepted_frozen_field_modified(self):
        self.replace(MANDATE, "  - tools/governance/*\n", "  - tools/governance/*\n  - src/*\n")
        self.assertCode("LCK002", ["lock"])

    def test_decider_is_frozen(self):
        self.replace(MANDATE, "decision_date: 2026-12-15", "decision_date: 2026-12-16")
        self.assertCode("LCK002", ["lock"])

    def test_lifecycle_field_change_is_allowed(self):
        self.replace(MANDATE, "status: implementee", "status: verifiee\nverification: \"run CI\"")
        self.assertClean(["lock"])

    def test_new_decision_must_be_locked(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "acceptee", ACCEPTED))
        self.assertCode("LCK001", ["lock"])

    def test_lock_entry_without_record(self):
        data = json.loads(self.read(LOCK))
        data["entries"]["ADR-0099"] = {"path": "docs/decisions/ADR-0099-x.md", "sha256": "0" * 64}
        self.write(LOCK, json.dumps(data))
        self.assertCode("LCK004", ["lock"])

    def test_locked_record_stays_locked_when_deferred(self):
        self.replace(MANDATE, "status: implementee", "status: reportee\nreason: test")
        self.assertClean(["lock"])
        self.amend()
        self.assertCode("LCK002", ["lock"])

    def test_invalid_lock(self):
        self.write(LOCK, "{")
        self.assertCode("LCK005", ["lock"])

    # ---- against the base ----------------------------------------------
    def test_relocking_in_same_change_is_detected_against_base(self):
        self.init_git()
        self.amend()
        self.forge_lock()
        self.commit()
        self.assertClean(["lock"])
        self.assertCode("LCK003", ["lock"], base="main")

    def test_authorization_added_in_same_change_is_not_enough(self):
        self.init_git()
        self.arb()
        self.amend()
        self.assertEqual(0, self.lock("ARB-0009"))
        self.commit()
        self.assertCode("LCK003", ["lock"], base="main")

    def test_authorization_merged_on_base_allows_one_change(self):
        self.arb()
        self.init_git()
        self.amend()
        self.assertEqual(0, self.lock("ARB-0009"))
        self.commit()
        self.assertClean(["lock"], base="main")

    def test_authorization_is_consumed(self):
        self.arb()
        self.init_git()
        self.amend()
        self.assertEqual(0, self.lock("ARB-0009"))
        self.commit()
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--ff-only", "lot-00a-production-harness")
        self.git("checkout", "-q", "lot-00a-production-harness")
        self.amend(" encore")
        self.assertEqual(1, self.lock("ARB-0009"))  # the CLI refuses...
        data = json.loads(self.read(LOCK))  # ...and a hand-made entry is caught
        from bcgov import checks
        from bcgov.core import Context, load_policy
        entry = checks.compute_lock(Context(self.root, load_policy(self.root)), data["entries"])["LOT-00A"]
        entry["authorizations"] = data["entries"]["LOT-00A"]["authorizations"] + ["ARB-0009"]
        data["entries"]["LOT-00A"] = entry
        self.write(LOCK, json.dumps(data))
        self.commit()
        self.assertCode("LCK003", ["lock"], base="main")

    def _authorized_change_with(self, **arb) -> None:
        self.arb(**arb)
        self.init_git()
        self.amend()
        data = json.loads(self.read(LOCK))
        self.forge_lock()
        data2 = json.loads(self.read(LOCK))
        data2["entries"]["LOT-00A"]["authorizations"] = ["ARB-0009"]
        self.write(LOCK, json.dumps(data2))
        self.commit()

    def test_proposed_arbitration_does_not_authorize(self):
        self._authorized_change_with(status="proposition")
        self.assertCode("LCK003", ["lock"], base="main")

    def test_arbitration_accepted_by_agent_does_not_authorize(self):
        self._authorized_change_with(decider="A01")
        self.assertCode("LCK003", ["lock"], base="main")

    def test_closed_arbitration_does_not_authorize(self):
        self._authorized_change_with(status="cloturee")
        self.assertCode("LCK003", ["lock"], base="main")

    def test_arbitration_for_another_record_does_not_authorize(self):
        self._authorized_change_with(authorizes="[ANO-9990]")
        self.assertCode("LCK003", ["lock"], base="main")

    def test_well_formed_authorization_in_lock_passes(self):
        self._authorized_change_with()
        self.assertClean(["lock"], base="main")

    def test_unprotecting_a_registry_keeps_the_lock(self):
        self.replace("tools/governance/policy.json", '"label": "Mandat", "protected": true', '"label": "Mandat", "protected": false')
        self.amend()
        self.assertCode("LCK002", ["lock"])

    def test_two_authorizations_at_once_are_refused(self):
        self._authorized_change_with()
        data = json.loads(self.read(LOCK))
        data["entries"]["LOT-00A"]["authorizations"] = ["ARB-0009", "ARB-0009"]
        self.write(LOCK, json.dumps(data))
        self.commit()
        self.assertCode("LCK003", ["lock"], base="main")

    def test_history_rewrite_without_change_is_refused(self):
        self._authorized_change_with()
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--ff-only", "lot-00a-production-harness")
        self.git("checkout", "-q", "lot-00a-production-harness")
        data = json.loads(self.read(LOCK))
        data["entries"]["LOT-00A"]["authorizations"] = []
        self.write(LOCK, json.dumps(data))
        self.commit()
        self.assertCode("LCK003", ["lock"], base="main")

    def test_locking_a_proposal_is_refused(self):
        # Proposition fictive présente dans la base : seul le verrou change ensuite.
        path = "docs/governance/arbitrages/ARB-9999-x.md"
        self.add_record(path, record("ARB-9999", "proposition"))
        self.init_git()
        self.assertClean(["lock"], base="main")
        data = json.loads(self.read(LOCK))
        data["entries"]["ARB-9999"] = {"path": path, "sha256": "0" * 64}
        self.write(LOCK, json.dumps(data))
        self.commit()
        self.assertCode("LCK007", ["lock"], base="main")

    def test_lock_entry_removed_against_base(self):
        self.init_git()
        self.write(LOCK, json.dumps({"version": 1, "entries": {}}))
        self.commit()
        self.assertCode("LCK006", ["lock"], base="main")

    def test_unknown_base_is_an_error(self):
        self.init_git()
        self.assertCode("BAS001", ["lock"], base="mian")
        self.assertCode("BAS001", ["statuses"], base="mian")


class PostMergeAuditTests(RepoCase):
    """LOT-00A-R1, R3 : après un push sur main, la base est le commit précédent
    de main (github.event.before), pas origin/main, qui désigne alors HEAD."""
    amend = LockTests.amend
    forge_lock = LockTests.forge_lock

    def push_on_main(self, change) -> str:
        self.init_git()
        self.git("checkout", "-q", "main")
        before = self.git("rev-parse", "HEAD").strip()
        change()
        self.commit()
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")  # actions/checkout sur push
        return before

    def audit_codes(self, before: str, only=None) -> set[str]:
        return self.codes(only, base=before, branch="main", audit=True)

    def test_origin_main_is_blind_after_push(self):
        # Comportement reproduit avant correction : HEAD comparé à lui-même.
        self.push_on_main(lambda: (self.amend(), self.forge_lock()))
        self.assertNotIn("LCK003", self.codes(["lock"], base="origin/main", branch="main"))

    def test_relocked_decision_is_detected(self):
        before = self.push_on_main(lambda: (self.amend(), self.forge_lock()))
        self.assertIn("LCK003", self.audit_codes(before, ["lock"]))

    def test_frozen_change_is_detected(self):
        before = self.push_on_main(self.amend)
        self.assertIn("LCK002", self.audit_codes(before, ["lock"]))

    def test_harness_change_is_reported(self):
        before = self.push_on_main(lambda: self.replace("tools/governance/policy.json", '"owner"', '"owner" '))
        found = {(f.code, f.path) for f in self.run_checks(["configs"], base=before, branch="main", audit=True)}
        self.assertIn(("HAR001", "tools/governance/policy.json"), found)

    def test_forbidden_game_file_is_detected(self):
        self.edit_policy(lambda p: p["scope"]["always_forbidden"].append("*.fictif"))
        before = self.push_on_main(lambda: self.write("game/A.fictif", "x\n"))
        self.assertIn("SCO002", self.audit_codes(before, ["scope"]))

    def test_regular_merge_is_clean(self):
        before = self.push_on_main(lambda: self.write("docs/roadmap/notes.md", "x\n"))
        self.assertEqual(set(), self.audit_codes(before))
        found = {f.code for f in self.run_checks(["scope"], base=before, branch="main", audit=True)}
        self.assertIn("SCO008", found)
        # sans --audit, la même base signale à juste titre une production directe sur main
        self.assertIn("SCO004", self.codes(["scope"], base=before, branch="main"))

    def test_merge_of_several_commits(self):
        self.init_git()
        before = self.git("rev-parse", "main").strip()
        self.write("docs/roadmap/a.md", "a\n")
        self.commit("a")
        self.amend()
        self.forge_lock()
        self.commit("b")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "fusion", "lot-00a-production-harness")
        self.assertIn("LCK003", self.audit_codes(before, ["lock"]))

    def test_rewritten_history_is_an_error(self):
        self.init_git()
        self.git("checkout", "-q", "main")
        self.write("docs/roadmap/a.md", "a\n")
        self.commit("a")
        before = self.git("rev-parse", "HEAD").strip()
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.write("docs/roadmap/b.md", "b\n")
        self.commit("b")
        self.assertIn("BAS002", self.audit_codes(before, ["lock"]))

    def test_weakened_policy_does_not_hide_forbidden_file(self):
        # A13-87 : le push retire un motif de la politique et ajoute un fichier visé.
        self.edit_policy(lambda p: p["scope"]["always_forbidden"].append("*.fictif"))
        def change():
            pol = json.loads(self.read("tools/governance/policy.json"))
            pol["scope"]["always_forbidden"] = [p for p in pol["scope"]["always_forbidden"] if p != "*.fictif"]
            self.write("tools/governance/policy.json", json.dumps(pol, ensure_ascii=False, indent=2))
            self.write("game/A.fictif", "x\n")
        before = self.push_on_main(change)
        self.assertIn("SCO002", self.audit_codes(before, ["scope"]))

    def test_policy_cannot_exclude_itself_from_har001(self):
        def change():
            pol = json.loads(self.read("tools/governance/policy.json"))
            pol["harness_paths"] = []
            self.write("tools/governance/policy.json", json.dumps(pol, ensure_ascii=False, indent=2))
        before = self.push_on_main(change)
        found = {(f.code, f.path) for f in self.run_checks(["configs"], base=before, branch="main", audit=True)}
        self.assertIn(("HAR001", "tools/governance/policy.json"), found)

    def test_unreachable_base_is_an_error(self):
        self.init_git()
        self.git("checkout", "-q", "main")
        self.assertIn("BAS001", self.audit_codes("0" * 40, ["lock"]))


class WorkflowBaseStepTests(RepoCase):
    """Exécute le script de l'étape « Base des contrôles » du workflow."""

    def step(self, event: str, before: str = "", base_ref: str = "") -> tuple[int, dict, str]:
        import os
        import shutil
        import subprocess
        if shutil.which("bash") is None or os.name == "nt":
            self.skipTest("bash requis")
        lines = self.read(".github/workflows/governance.yml").splitlines()
        start = next(i for i, l in enumerate(lines) if l.strip() == "- name: Base des contrôles")
        run = next(i for i in range(start, len(lines)) if lines[i].strip() == "run: |")
        indent = len(lines[run + 1]) - len(lines[run + 1].lstrip())
        body = []
        for line in lines[run + 1:]:
            if line.strip() and len(line) - len(line.lstrip()) < indent:
                break
            body.append(line[indent:])
        env_file = self.root / "github_env.txt"
        env = dict(os.environ, EVENT=event, BEFORE=before, BASE_REF=base_ref, GITHUB_ENV=str(env_file))
        result = subprocess.run(["bash", "-e", "-c", "\n".join(body)], cwd=self.root, env=env,
                                capture_output=True, text=True)
        values = dict(l.split("=", 1) for l in env_file.read_text().splitlines()) if env_file.exists() else {}
        return result.returncode, values, result.stdout

    def test_pull_request_uses_target_branch(self):
        self.assertEqual((0, {"GOV_BASE": "origin/main", "GOV_AUDIT": ""}), self.step("pull_request", base_ref="main")[:2])

    def test_push_uses_previous_commit_in_audit_mode(self):
        self.init_git()
        before = self.git("rev-parse", "HEAD").strip()
        self.assertEqual((0, {"GOV_BASE": before, "GOV_AUDIT": "--audit"}), self.step("push", before)[:2])

    def test_push_without_previous_commit_fails(self):
        # A13-86 : main existe ; un SHA nul signifie main supprimée puis recréée.
        self.assertEqual(1, self.step("push", "0" * 40)[0])
        self.assertEqual(1, self.step("push", "")[0])

    def test_unreachable_before_fails(self):
        self.init_git()
        self.assertEqual(1, self.step("push", "1" * 40)[0])

    def test_manual_run_uses_origin_main(self):
        self.assertEqual("origin/main", self.step("workflow_dispatch")[1]["GOV_BASE"])


class ReportTests(RepoCase):
    REPORT = "docs/reports/LOT-00A-delivery-report.md"

    def setUp(self) -> None:
        super().setUp()
        self.use_fictive_registry()

    def test_missing_section(self):
        self.replace(self.REPORT, "Limites résiduelles", "Divers")
        self.assertCode("RPT002", ["reports"])

    def test_implemented_lot_without_report_field(self):
        self.replace(MANDATE, "report: docs/reports/LOT-00A-delivery-report.md\n", "")
        self.assertCode("RPT001", ["reports"])

    def test_empty_section(self):
        text = self.read(self.REPORT)
        import re as _re
        self.write(self.REPORT, _re.sub(r"(## 13\. Limites résiduelles\n)(.*?)(\n## )", r"\1\n\3", text, flags=_re.S))
        self.assertCode("RPT002", ["reports"])

    def test_subsections_count_as_content(self):
        import re as _re
        text = self.read(self.REPORT)
        self.write(self.REPORT, _re.sub(r"(## 13\. Limites résiduelles\n)(.*?)(\n## )", r"\1\n### Détail\n\nTexte.\n\3", text, flags=_re.S))
        self.assertIn("### Détail", self.read(self.REPORT))
        self.assertNotIn("RPT002", self.codes(["reports"]))

    def test_citation_in_heading_only_is_not_enough(self):
        text = self.read(self.REPORT)
        lines = [l if l.startswith("#") else l.replace("LOT-00A", "LOT") for l in text.split("\n")]
        self.write(self.REPORT, "\n".join(lines))
        self.assertCode("RPT003", ["reports"])

    def test_lot_without_review(self):
        self.replace(MANDATE, "review: docs/reports/LOT-00A-independent-review.md\n", "")
        self.assertCode("RPT004", ["reports"])

    def test_review_without_synthesis(self):
        self.write("docs/reports/LOT-00A-independent-review.md", "# Relecture\n\n## Constats\n\nRAS\n")
        self.assertCode("RPT004", ["reports"])

    def test_report_must_cite_lot(self):
        self.write(self.REPORT, self.read(self.REPORT).replace("LOT-00A", "LOT"))
        self.assertCode("RPT003", ["reports"])


class ScopeTests(RepoCase):
    def test_without_base_scope_is_skipped(self):
        found = self.run_checks(["scope"])
        self.assertEqual(["SCO000"], [f.code for f in found])

    def test_change_inside_scope_is_clean(self):
        self.use_fictive_registry()
        self.init_git()
        self.write("docs/architecture/note.md", "# Note\n")
        self.commit()
        self.assertClean(["scope"], base="main")

    def test_uncommitted_change_is_seen(self):
        self.init_git()
        self.write("hors-perimetre.txt", "x\n")
        self.assertCode("SCO001", ["scope"], base="main")

    def test_change_outside_allowed_scope(self):
        self.init_git()
        self.write("Makefile", "all:\n")
        self.commit()
        self.assertCode("SCO001", ["scope"], base="main")

    def test_forbidden_game_code(self):
        self.init_git()
        self.write("docs/Car.cs", "class Car {}\n")
        self.commit()
        self.assertCode("SCO002", ["scope"], base="main")

    def test_forbidden_directory(self):
        self.init_git()
        self.write("tools/simulation/run.py", "print()\n")
        self.commit()
        self.assertCode("SCO002", ["scope"], base="main")

    def test_inactive_lot(self):
        self.use_fictive_registry()
        self.init_git()
        self.replace(MANDATE, "status: implementee", "status: cloturee")
        self.commit()
        self.assertCode("SCO003", ["scope"], base="main")

    def test_unknown_lot(self):
        self.init_git("lot-07c-inconnu")
        self.assertCode("SCO003", ["scope"], base="main", branch="lot-07c-inconnu")

    def test_branch_without_lot_is_an_error(self):
        self.init_git("divers")
        self.assertCode("SCO004", ["scope"], base="main", branch="divers")

    def test_main_branch_is_informational(self):
        self.init_git("divers")
        found = self.run_checks(["scope"], base="main", branch="main")
        self.assertEqual([("SCO004", "info")], [(f.code, f.severity) for f in found])

    def test_game_files_are_forbidden_on_any_branch(self):
        self.init_git("divers")
        self.write("game/physics.gd", "extends Node\n")
        self.commit()
        self.assertCode("SCO002", ["scope"], base="main", branch="divers")

    def test_self_declared_mandate_is_refused(self):
        self.use_fictive_registry()
        self.init_git("lot-01a-moteur")
        self.write("docs/mandates/LOT-01A-moteur.md", self.read(MANDATE)
                   .replace("id: LOT-00A", "id: LOT-01A")
                   .replace("branch: lot-00a-production-harness", "branch: lot-01a-moteur")
                   .replace("  - AGENTS.md\n", "  - \"*\"\n"))
        self.write("engine/sim.py", "print()\n")
        self.commit()
        self.assertCode("SCO003", ["scope"], base="main", branch="lot-01a-moteur")

    def test_modified_tracked_file_is_seen(self):
        self.write("hors.txt", "a\n")
        self.init_git()
        self.write("hors.txt", "b\n")
        self.assertCode("SCO001", ["scope"], base="main")

    def test_mandate_proposed_on_base_cannot_be_accepted_in_production_pr(self):
        self.use_fictive_registry()
        self.replace(MANDATE, "status: implementee", "status: proposition")
        self.init_git()
        self.replace(MANDATE, "status: proposition", "status: acceptee")
        self.commit()
        self.assertCode("SCO003", ["scope"], base="main")

    def test_pull_request_from_a_branch_named_main(self):
        self.init_git("autre")
        self.write("Makefile", "all:\n")
        self.commit()
        self.assertCode("SCO004", ["scope"], base="main", branch="main")

    # ---- LOT-00A-R1, R4 : exception d'amorçage -------------------------
    def test_bootstrap_applies_while_base_has_no_mandate(self):
        # Base fictive sans aucun mandat, quels que soient ceux du dépôt réel.
        self.use_fictive_registry()
        text = self.read(MANDATE)
        for mandate in self.path("docs/mandates").glob("LOT-*.md"):
            mandate.unlink()
        self.init_git()
        self.write(MANDATE, text)
        self.commit()
        self.assertNotIn("SCO003", self.codes(["scope"], base="main"))

    def test_bootstrap_is_extinguished_by_another_mandate_on_base(self):
        self.use_fictive_registry()
        text = self.read(MANDATE)
        self.remove(MANDATE)
        self.write("docs/mandates/LOT-00B-x.md", text.replace("id: LOT-00A", "id: LOT-00B")
                   .replace("branch: lot-00a-production-harness", "branch: lot-00b-x"))
        self.init_git()
        self.write(MANDATE, text)
        self.commit()
        self.assertCode("SCO003", ["scope"], base="main")

    def test_bootstrap_is_extinguished_once_mandate_is_on_base(self):
        # LOT-00A est sur la base : sa suppression sur la branche ne rouvre rien,
        # le périmètre reste celui de la base.
        self.init_git()
        self.remove(MANDATE)
        self.write("Makefile", "all:\n")
        self.commit()
        self.assertCode("SCO001", ["scope"], base="main")

    def test_closed_lot_cannot_be_reused(self):
        self.use_fictive_registry()
        self.replace(MANDATE, "status: implementee", "status: cloturee\nclosed_date: 2026-12-16")
        self.init_git()
        self.write("docs/architecture/note.md", "# n\n")
        self.commit()
        self.assertCode("SCO003", ["scope"], base="main")

    def test_governance_branch_may_deposit_a_mandate(self):
        self.init_git("gouvernance-lot-01a")
        self.write("docs/mandates/LOT-01A-x.md", record("LOT-01A", "proposition",
                   "branch: lot-01a-x\nscope_allowed:\n  - docs/*\nscope_forbidden: []\n", refs="[LOT-00A]"))
        self.replace("docs/mandates/README.md", "| [LOT-00A]", "| [LOT-01A](LOT-01A-x.md) | x | proposition |\n| [LOT-00A]")
        self.commit()
        self.assertClean(["scope"], base="main", branch="gouvernance-lot-01a")

    def test_governance_branch_accept_and_lock_is_clean(self):
        import contextlib, io
        from bcgov import cli
        path = "docs/governance/arbitrages/ARB-9999-x.md"
        row = self.add_record(path, record("ARB-9999", "proposition"))
        self.init_git("gouvernance-arb")
        self.assertClean(base="main", branch="gouvernance-arb")
        self.replace(path, "status: proposition",
                     f"status: acceptee\ndecided_by: {OWNER}\ndecision_date: 2026-12-16\ndecision: \"confirmé\"")
        self.replace("docs/governance/arbitrages/README.md", row, row.replace("| proposition |", "| acceptee |"))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(0, cli.main(["--root", str(self.root), "lock"]))
        self.commit()
        found = self.run_checks(base="main", branch="gouvernance-arb")
        self.assertEqual([], [f.render() for f in found if f.severity == "error"])
        self.assertIn("DEC001", {f.code for f in found})

    def test_governance_branch_cannot_touch_other_files(self):
        self.init_git("gouvernance-x")
        self.write("docs/architecture/note.md", "# n\n")
        self.commit()
        self.assertCode("SCO007", ["scope"], base="main", branch="gouvernance-x")

    def test_governance_branch_cannot_change_lock_entries(self):
        self.init_git("gouvernance-x")
        data = json.loads(self.read(LOCK))
        data["entries"]["LOT-00A"]["sha256"] = "0" * 64
        self.write(LOCK, json.dumps(data))
        self.commit()
        self.assertCode("SCO007", ["scope"], base="main", branch="gouvernance-x")

    def test_non_ascii_path_is_seen(self):
        self.edit_policy(lambda p: p["scope"]["always_forbidden"].append("jeu/*"))
        self.init_git()
        self.write("jeu/véhicule.gd", "extends Node\n")
        self.write("docs/research/réglages.md", "# r\n")
        self.commit()
        found = {(f.code, f.path) for f in self.run_checks(["scope"], base="main")}
        self.assertIn(("SCO002", "jeu/véhicule.gd"), found)
        self.assertNotIn(("SCO001", "docs/research/réglages.md"), found)

    def test_scope_is_read_from_base_mandate(self):
        self.init_git()
        self.replace(MANDATE, "  - tools/governance/*\n", "  - tools/governance/*\n  - engine/*\n")
        self.write("engine/sim.py", "print()\n")
        self.commit()
        self.assertCode("SCO001", ["scope"], base="main")

    def test_branch_differs_from_mandate(self):
        self.init_git("lot-00a-autre")
        self.assertCode("SCO005", ["scope"], base="main", branch="lot-00a-autre")

    def test_explicit_lot_overrides_branch(self):
        self.init_git("divers")
        self.write("Makefile", "all:\n")
        self.commit()
        self.assertCode("SCO001", ["scope"], base="main", branch=None, lot="LOT-00A")


class SecretTests(RepoCase):
    # Fake secrets are assembled at run time so that no secret-shaped string
    # is ever stored in the repository.
    def test_github_token(self):
        self.write("docs/architecture/note.md", "jeton " + "ghp_" + "A1b2C3d4" * 5 + "\n")
        self.assertCode("SEC002", ["secrets"])

    def test_private_key(self):
        self.write("docs/architecture/key.txt", "-----BEGIN " + "OPENSSH PRIVATE KEY-----\nabc\n")
        self.assertCode("SEC002", ["secrets"])

    def test_aws_key(self):
        self.write("docs/architecture/note.md", "AKIA" + "Z7Q2" * 4 + "\n")
        self.assertCode("SEC002", ["secrets"])

    def test_anthropic_key(self):
        self.write("tools/governance/x.py", "K = '" + "sk-" + "ant-" + "api03-" + "x9Y8z7W6" * 4 + "'\n")
        self.assertCode("SEC002", ["secrets"])

    def test_url_with_credentials(self):
        self.write("docs/architecture/note.md", "https://" + "user:" + "s3cr3tPass" + "@example.org/x\n")
        self.assertCode("SEC002", ["secrets"])

    def test_high_entropy_assignment(self):
        self.write("tools/governance/x.py", "api_key = \"" + "Zq8#Lm2!Vx9@Tr4$Kp7" + "\"\n")
        self.assertCode("SEC002", ["secrets"])

    def test_prefixed_keywords_and_unquoted_values(self):
        value = "Zq8Lm2Vx9Tr4Kp7Wn3Hb"
        for line in (f'DB_PASSWORD = "{value}"', f'client_secret: "{value}"',
                     f"aws_secret_access_key = {value}", f"API_TOKEN={value}"):
            with self.subTest(line):
                self.write("tools/governance/x.txt", line + "\n")
                self.assertCode("SEC002", ["secrets"])

    def test_token_in_file_with_nul_bytes(self):
        self.path("docs/architecture/blob.bin").write_bytes(b"\0\0" + ("ghp_" + "A1b2C3d4" * 5).encode() + b"\0")
        self.assertCode("SEC002", ["secrets"])

    def test_token_in_utf16_file(self):
        self.path("docs/architecture/out.txt").write_bytes(("jeton ghp_" + "A1b2C3d4" * 5 + "\n").encode("utf-16"))
        self.assertCode("SEC002", ["secrets"])

    def test_large_file_is_reported(self):
        self.path("docs/architecture/big.txt").write_bytes(b"a" * 2_000_001)
        found = {(f.code, f.severity) for f in self.run_checks(["secrets"])}
        self.assertIn(("SEC003", "warning"), found)

    def test_env_variant_file_name(self):
        self.write("config/.env.local", "X=1\n")
        self.assertCode("SEC001", ["secrets"])

    def test_non_ascii_path_is_scanned(self):
        self.init_git()
        self.write("docs/research/note-é.md", "cle = AKIA" + "Z7Q2" * 4 + "\n")
        found = {f.path for f in self.run_checks(["secrets"]) if f.code == "SEC002"}
        self.assertIn("docs/research/note-é.md:1", found)

    def test_realistic_secrets_with_slash_or_dots(self):
        aws = "wJalrXUtnFEMI" + "/K7MDENG/" + "bPxRfiCY" + "EXAMPLEKEY"
        jwt = "eyJhbGciOiJIUzI1NiJ9" + "." + "eyJzdWIiOiIxMjM0NTY3ODkwIn0" + "." + "dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U"
        for line in (f"aws_secret_access_key = {aws}", f"Authorization: Bearer {jwt}", f"session_token = \"{jwt}\""):
            with self.subTest(line[:30]):
                self.write("tools/governance/x.txt", line + "\n")
                self.assertCode("SEC002", ["secrets"])

    def test_each_exclusion_alone(self):
        for line in ("secret_dir = /var/lib/app/k8s2Xq9Zr7", "secret_dir = ./conf/k8s2Xq9Zr7Lm4",
                     "secret_dir = ~/conf/k8s2Xq9Zr7Lm4",
                     "token_cls = auth2.TokenFactory3x", "token_url = https://k8s2Xq9Zr7.example.org"):
            with self.subTest(line):
                self.write("tools/governance/x.txt", line + "\n")
                self.assertClean(["secrets"])

    def test_non_utf8_file_name(self):
        import os
        if os.name == "nt" or __import__("sys").platform == "darwin":
            self.skipTest("noms non UTF-8 impossibles sur ce système de fichiers")
        self.init_git()
        name = os.path.join(os.fsencode(self.root), b"docs", b"research", b"note-\xe9.md")
        with open(name, "wb") as fh:
            fh.write(b"cle\n")
        self.assertCode("SEC004", ["secrets"])
        self.commit()
        found = self.run_checks(base="main")  # must not crash on display
        self.assertIn("SEC004", {f.code for f in found})

    def test_ordinary_identifiers_are_not_secrets(self):
        for line in ("token_url = https://auth.example.org/oauth2/token", 'SecretTrackName = "VallonNoirNocturne"',
                     "secretLevelPath=res://levels/secret_level_03.tscn",
                     "tokenizer = AutoTokenizer.from_pretrained(model)"):
            with self.subTest(line):
                self.write("tools/governance/x.txt", line + "\n")
                self.assertClean(["secrets"])

    def test_low_entropy_placeholder_is_ignored(self):
        self.write("tools/governance/x.py", "password = \"" + "aaaaaaaaaaaaaaaaaaaa" + "\"\n")
        self.assertClean(["secrets"])

    def test_secret_file_name(self):
        self.write("config/.env", "X=1\n")
        self.assertCode("SEC001", ["secrets"])

    def test_untracked_file_in_git_repo_is_scanned(self):
        self.init_git()
        self.write("notes.txt", "ghp_" + "A1b2C3d4" * 5 + "\n")
        self.assertCode("SEC002", ["secrets"])


class ConfigTests(RepoCase):
    def test_invalid_settings_json(self):
        self.write(".claude/settings.json", "{")
        self.assertCode("CFG001", ["configs"])

    def test_missing_hook_script(self):
        self.remove(".claude/hooks/guard_bash.py")
        self.assertCode("CFG005", ["configs"])

    def test_missing_deny_rules(self):
        data = json.loads(self.read(".claude/settings.json"))
        data["permissions"]["deny"] = []
        self.write(".claude/settings.json", json.dumps(data))
        self.assertCode("CFG006", ["configs"])

    def test_write_all_permissions(self):
        self.replace(WF, "permissions:\n  contents: read\n", "permissions: write-all\n")
        self.assertCode("CFG002", ["configs"])

    def test_write_permission_scope(self):
        self.replace(WF, "permissions:\n  contents: read\n", "permissions:\n  contents: write\n")
        self.assertCode("CFG002", ["configs"])

    def test_extra_permission_scope(self):
        self.replace(WF, "permissions:\n  contents: read\n", "permissions:\n  contents: read\n  pull-requests: write\n")
        self.assertCode("CFG002", ["configs"])

    def test_job_level_permission_escalation(self):
        self.replace(WF, "    runs-on: ubuntu-latest\n    timeout-minutes: 5\n    steps:\n      - uses: actions/download",
                     "    runs-on: ubuntu-latest\n    permissions:\n      id-token: write\n    timeout-minutes: 5\n    steps:\n      - uses: actions/download")
        self.assertCode("CFG002", ["configs"])

    def test_missing_top_level_permissions(self):
        self.replace(WF, "permissions:\n  contents: read\n", "")
        self.assertCode("CFG002", ["configs"])

    def test_forbidden_trigger(self):
        self.replace(WF, "  workflow_dispatch:\n", "  workflow_dispatch:\n  pull_request_target:\n")
        self.assertCode("CFG003", ["configs"])

    def test_unpinned_action(self):
        self.replace(WF, "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0", "actions/setup-python@v7")
        self.assertCode("CFG004", ["configs"])

    def test_quoted_permissions_key(self):
        self.replace(WF, "permissions:\n  contents: read\n", "\"permissions\":\n  contents: write\n")
        self.assertCode("CFG002", ["configs"])

    def test_spaced_permissions_key(self):
        self.replace(WF, "  checks:\n", "  checks:\n    permissions :\n      pull-requests: write\n")
        self.assertCode("CFG002", ["configs"])

    def test_flow_permissions(self):
        self.replace(WF, "  checks:\n", "  checks:\n    permissions: {contents: write}\n")
        self.assertCode("CFG002", ["configs"])

    def test_quoted_forbidden_trigger(self):
        self.replace(WF, "  workflow_dispatch:\n", "  workflow_dispatch:\n  \"pull_request_target\":\n")
        self.assertCode("CFG003", ["configs"])

    def test_flow_style_unpinned_action(self):
        self.replace(WF, "      - name: Tests positifs", "      - {uses: actions/github-script@v7}\n      - name: Tests positifs")
        self.assertCode("CFG004", ["configs"])

    def test_required_step_in_a_comment_does_not_count(self):
        text = self.read(WF).replace("BEFORE: ${{ github.event.before }}", "BEFORE: x\n# BEFORE: ${{ github.event.before }}")
        self.write(WF, text)
        self.assertCode("CFG007", ["configs"])

    def test_push_runs_are_never_cancelled(self):
        text = self.read(WF).replace("cancel-in-progress: ${{ github.event_name == 'pull_request' }}", "cancel-in-progress: true")
        self.write(WF, text)
        self.assertCode("CFG007", ["configs"])

    def test_shared_concurrency_group_is_detected(self):
        text = self.read(WF).replace("group: governance-${{ github.event_name }}-${{ github.ref }}-${{ github.event_name == 'push' && github.sha || 'pr' }}",
                                     "group: governance-${{ github.ref }}")
        self.write(WF, text)
        self.assertCode("CFG007", ["configs"])

    def test_main_workflow_must_run_the_checks(self):
        text = self.read(WF).replace("tools/governance/check.py --base", "tools/governance/check.py")
        self.write(WF, text)
        self.assertCode("CFG007", ["configs"])

    def test_renamed_main_workflow_is_detected(self):
        self.write(".github/workflows/ci.yml", "name: ci\non: [push]\npermissions:\n  contents: read\njobs: {}\n")
        self.remove(WF)
        self.assertIn("DOC001", self.codes(["documents"]))
        self.assertCode("CFG007", ["configs"])

    def test_harness_change_is_reported(self):
        self.init_git()
        self.replace("tools/governance/policy.json", '"owner"', '"owner" ')
        self.commit()
        found = {(f.code, f.path) for f in self.run_checks(["configs"], base="main")}
        self.assertIn(("HAR001", "tools/governance/policy.json"), found)

    def test_word_permissions_in_a_script_is_not_a_declaration(self):
        self.replace(WF, "        run: python -m unittest", "        run: echo les permissions restent minimales && python -m unittest")
        self.assertClean(["configs"])

    def test_fallback_on_unrecognized_permissions_key(self):
        self.replace(WF, "  checks:\n", "  checks:\n    extra: {runs-on: x, permissions: write-all}\n")
        self.assertCode("CFG002", ["configs"])

    def test_local_action_outside_github_dir_must_pin(self):
        self.write("tools/governance/ci/action.yml", "runs:\n  using: composite\n  steps:\n    - uses: some-org/x@main\n")
        self.replace(WF, "      - name: Tests positifs", "      - uses: ./tools/governance/ci\n      - name: Tests positifs")
        self.assertCode("CFG004", ["configs"])

    def test_composite_action_must_pin(self):
        self.write(".github/actions/setup/action.yml", "runs:\n  using: composite\n  steps:\n    - uses: some-org/x@main\n")
        self.assertCode("CFG004", ["configs"])

    def test_no_workflow(self):
        self.remove(WF)
        self.assertCode("CFG002", ["configs"])


if __name__ == "__main__":
    unittest.main()
