"""Positive and negative tests for every governance check.

Each negative test applies one targeted mutation to a copy of the real
repository and asserts the exact finding code; the positive tests assert the
unmodified repository is clean, so a check that flags everything or nothing
fails one side or the other.
"""

import json
import unittest

from tests.helpers import RepoCase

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
        self.assertClean(base="main")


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
        self.replace(A13, "disallowedTools: Edit, Write, NotebookEdit\n", "disallowedTools: Edit\n")
        self.assertCode("AGT008", ["agents"])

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

    def test_duplicate_rule(self):
        text = self.read("docs/governance/production-rules.md")
        self.write("docs/governance/production-rules.md", text + "\n### R03 — Doublon\n")
        self.assertCode("INS005", ["instructions"])


class RegistryTests(RepoCase):
    def test_duplicate_identifier(self):
        self.write("docs/decisions/ADR-0001-copie.md", self.read("docs/decisions/ADR-0001-registry-format.md"))
        self.assertCode("REG005", ["registries"])

    def test_reserved_identifier(self):
        self.write("docs/mandates/LOT-00B-anticipe.md", self.read(MANDATE).replace("id: LOT-00A", "id: LOT-00B"))
        self.assertCode("REG005", ["registries"])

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
        self.replace("docs/decisions/README.md", "| Registres en Markdown, un fichier par enregistrement | proposition |",
                     "| Registres en Markdown, un fichier par enregistrement | acceptee |")
        self.assertCode("REG008", ["registries"])

    def test_record_missing_from_index(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition"))
        self.assertCode("REG008", ["registries"])

    def test_stray_file(self):
        self.write("docs/decisions/notes.txt", "x\n")
        self.assertCode("REG007", ["registries"])


class ReferenceTests(RepoCase):
    def test_unknown_identifier_in_text(self):
        self.replace("docs/roadmap/README.md", "Cette page", "Voir ADR-0099. Cette page")
        self.assertCode("REF001", ["references"])

    def test_reserved_identifier_in_text_is_allowed(self):
        self.assertIn("LOT-00B", self.read(MANDATE))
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
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "acceptee", ACCEPTED + "depends_on: [ADR-0001]\n"))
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
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "etude"))
        self.init_git()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition"))
        self.commit()
        self.assertCode("STA008", ["statuses"], base="main")

    def test_terminal_status_change_against_base(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "abandonnee", "reason: test\n"))
        self.init_git()
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "etude"))
        self.commit()
        self.assertCode("STA008", ["statuses"], base="main")

    def test_deleted_decided_record_against_base(self):
        self.init_git()
        self.remove(MANDATE)
        self.commit()
        self.assertCode("STA008", ["statuses"], base="main")

    def test_forward_transition_is_clean(self):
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
    def test_accepted_body_modified(self):
        self.replace(MANDATE, "FIN DU MANDAT", "FIN DU MANDAT (complété)")
        self.assertCode("LCK002", ["lock"])

    def test_accepted_frozen_field_modified(self):
        self.replace(MANDATE, "  - tools/governance/*\n", "  - tools/governance/*\n  - src/*\n")
        self.assertCode("LCK002", ["lock"])

    def test_lifecycle_field_change_is_allowed(self):
        self.replace(MANDATE, "status: implementee", "status: verifiee\nverification: \"run CI\"")
        self.assertClean(["lock"])

    def test_new_decision_must_be_locked(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "acceptee", ACCEPTED))
        self.assertCode("LCK001", ["lock"])

    def test_stale_lock_entry(self):
        data = json.loads(self.read(LOCK))
        data["entries"]["ADR-0001"] = {"path": "docs/decisions/ADR-0001-registry-format.md", "sha256": "0" * 64}
        self.write(LOCK, json.dumps(data))
        self.assertCode("LCK004", ["lock"])

    def test_invalid_lock(self):
        self.write(LOCK, "{")
        self.assertCode("LCK005", ["lock"])

    def test_relocking_in_same_change_is_detected_against_base(self):
        self.init_git()
        self.replace(MANDATE, "FIN DU MANDAT", "FIN DU MANDAT (complété)")
        data = json.loads(self.read(LOCK))
        from bcgov.core import Context, load_policy
        from bcgov import checks
        data["entries"] = checks.compute_lock(Context(self.root, load_policy(self.root)))
        self.write(LOCK, json.dumps(data))
        self.commit()
        self.assertClean(["lock"])  # local view is consistent...
        self.assertCode("LCK003", ["lock"], base="main")  # ...but the base says otherwise

    def _authorizing_arb(self) -> str:
        return record("ARB-0009", "acceptee", ACCEPTED + "decision: \"oui\"\nauthorizes: [LOT-00A]\n")

    def _relock(self) -> None:
        from bcgov.core import Context, load_policy
        from bcgov import checks
        data = json.loads(self.read(LOCK))
        data["entries"] = checks.compute_lock(Context(self.root, load_policy(self.root)))
        self.write(LOCK, json.dumps(data))

    def test_authorization_added_in_same_change_is_not_enough(self):
        self.init_git()
        self.write("docs/governance/arbitrages/ARB-0009-x.md", self._authorizing_arb())
        self.replace(MANDATE, "FIN DU MANDAT", "FIN DU MANDAT (complété)")
        self._relock()
        self.commit()
        self.assertCode("LCK003", ["lock"], base="main")

    def test_authorization_merged_on_base_allows_change(self):
        self.write("docs/governance/arbitrages/ARB-0009-x.md", self._authorizing_arb())
        self._relock()
        self.init_git()
        self.replace(MANDATE, "FIN DU MANDAT", "FIN DU MANDAT (complété)")
        self._relock()
        self.commit()
        self.assertClean(["lock"], base="main")

    def test_lock_entry_removed_against_base(self):
        self.init_git()
        self.write(LOCK, json.dumps({"version": 1, "entries": {}}))
        self.commit()
        self.assertCode("LCK006", ["lock"], base="main")


class ReportTests(RepoCase):
    REPORT = "docs/reports/LOT-00A-delivery-report.md"

    def test_missing_section(self):
        self.replace(self.REPORT, "Limites résiduelles", "Divers")
        self.assertCode("RPT002", ["reports"])

    def test_implemented_lot_without_report_field(self):
        self.replace(MANDATE, "report: docs/reports/LOT-00A-delivery-report.md\n", "")
        self.assertCode("RPT001", ["reports"])

    def test_report_must_cite_lot(self):
        self.write(self.REPORT, self.read(self.REPORT).replace("LOT-00A", "LOT"))
        self.assertCode("RPT003", ["reports"])


class ScopeTests(RepoCase):
    def test_without_base_scope_is_skipped(self):
        found = self.run_checks(["scope"])
        self.assertEqual(["SCO000"], [f.code for f in found])

    def test_change_inside_scope_is_clean(self):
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
        self.init_git()
        self.replace(MANDATE, "status: implementee", "status: cloturee")
        self.commit()
        self.assertCode("SCO003", ["scope"], base="main")

    def test_unknown_lot(self):
        self.init_git("lot-07c-inconnu")
        self.assertCode("SCO003", ["scope"], base="main", branch="lot-07c-inconnu")

    def test_branch_without_lot_is_a_warning(self):
        self.init_git("divers")
        found = self.run_checks(["scope"], base="main", branch="divers")
        self.assertEqual([("SCO004", "warning")], [(f.code, f.severity) for f in found])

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

    def test_no_workflow(self):
        self.remove(WF)
        self.assertCode("CFG002", ["configs"])


if __name__ == "__main__":
    unittest.main()
