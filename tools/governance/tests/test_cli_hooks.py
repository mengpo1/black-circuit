"""Command line behaviour, reproducibility, and the Claude Code hooks."""

import json
import subprocess
import sys

from tests.helpers import RepoCase
from tests.test_checks import ACCEPTED, MANDATE, record


class CliTests(RepoCase):
    def cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.root / "tools/governance/check.py"),
                               "--root", str(self.root), "--branch", "lot-00a-production-harness", *args],
                              capture_output=True, text=True)

    def test_exit_code_zero_when_clean(self):
        self.assertEqual(0, self.cli().returncode)

    def test_exit_code_one_on_error(self):
        self.remove("CONTRIBUTING.md")
        result = self.cli()
        self.assertEqual(1, result.returncode)
        self.assertIn("DOC001", result.stdout)

    def test_exit_code_two_on_unknown_check(self):
        self.assertEqual(2, self.cli("check", "--only", "inexistant").returncode)

    def test_json_output_is_reproducible(self):
        self.remove("CONTRIBUTING.md")
        first, second = self.cli("--json"), self.cli("--json")
        self.assertEqual(first.stdout, second.stdout)
        payload = json.loads(first.stdout)
        self.assertGreater(payload["errors"], 0)
        self.assertEqual(sorted(payload["findings"], key=lambda f: (f["code"], f["path"], f["message"])),
                         payload["findings"])

    def test_output_bytes_are_utf8_with_lf(self):
        # Guards ANO-0001: Windows would otherwise write cp1252 and CRLF.
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "proposition", refs="[LOT-00A, ARB-0042]"))
        raw = subprocess.run([sys.executable, str(self.root / "tools/governance/check.py"), "--root", str(self.root),
                              "--branch", "lot-00a-production-harness"], capture_output=True).stdout
        self.assertNotIn(b"\r\n", raw)
        self.assertIn("contrôles".encode("utf-8"), raw)

    def test_lock_adds_new_decisions(self):
        self.write("docs/decisions/ADR-0009-x.md", record("ADR-0009", "acceptee", ACCEPTED))
        self.assertEqual(0, self.cli("lock").returncode)
        self.assertIn("ADR-0009", json.loads(self.read("tools/governance/accepted.lock.json"))["entries"])

    def test_lock_refuses_to_rewrite_without_authorization(self):
        before = self.read("tools/governance/accepted.lock.json")
        self.replace(MANDATE, "FIN DU MANDAT", "FIN")
        self.assertEqual(1, self.cli("lock").returncode)
        self.assertEqual(json.loads(before)["entries"]["LOT-00A"],
                         json.loads(self.read("tools/governance/accepted.lock.json"))["entries"]["LOT-00A"])

    def test_lock_refuses_unaccepted_authorization(self):
        self.write("docs/governance/arbitrages/ARB-0009-x.md", record("ARB-0009", "proposition", "authorizes: [LOT-00A]\n"))
        self.replace(MANDATE, "FIN DU MANDAT", "FIN")
        self.assertEqual(2, self.cli("lock", "--authorize", "ARB-0009").returncode)

    def test_lock_accepts_owner_authorization(self):
        self.write("docs/governance/arbitrages/ARB-0009-x.md",
                   record("ARB-0009", "acceptee", ACCEPTED + "decision: \"oui\"\nauthorizes: [LOT-00A]\n"))
        self.replace(MANDATE, "FIN DU MANDAT", "FIN")
        self.assertEqual(0, self.cli("lock", "--authorize", "ARB-0009").returncode)
        self.assertEqual(0, self.cli("check", "--only", "lock").returncode)


    def test_non_utf8_harness_file_name_with_base(self):
        # A13-52 : un nom non UTF-8 sous tools/governance passe par HAR001 (chemin --base).
        import os
        if os.name == "nt" or sys.platform == "darwin":
            self.skipTest("noms non UTF-8 impossibles sur ce système de fichiers")
        self.init_git()
        name = os.path.join(os.fsencode(self.root), b"tools", b"governance", b"note-\xe9.txt")
        with open(name, "wb") as fh:
            fh.write(b"x\n")
        self.commit()
        for extra in ((), ("--json",)):
            with self.subTest(extra):
                result = self.cli("--base", "main", "check", *extra)
                self.assertNotIn("Traceback", result.stderr)
                self.assertIn(result.returncode, (0, 1))
                self.assertIn("HAR001", result.stdout)

class HookTests(RepoCase):
    def hook(self, name: str, payload: dict) -> int:
        return subprocess.run([sys.executable, str(self.root / ".claude/hooks" / name)],
                              input=json.dumps(payload), capture_output=True, text=True).returncode

    def bash(self, command: str) -> int:
        return self.hook("guard_bash.py", {"tool_name": "Bash", "tool_input": {"command": command}})

    def edit(self, rel: str, old: str, new: str) -> int:
        return self.hook("guard_protected_records.py", {
            "tool_name": "Edit", "cwd": str(self.root),
            "tool_input": {"file_path": rel, "old_string": old, "new_string": new}})

    def test_bash_guard_blocks(self):
        for command in ("git push origin main", "git push -u origin HEAD:main", "git push --force origin lot-00a-x",
                        "git push origin +lot-00a-x", "gh pr merge 3 --squash",
                        "gh api -X PUT repos/o/r/pulls/3/merge", "git commit --no-verify -m x",
                        "git push --all origin", "git push --mirror origin", "git push origin", "git push",
                        "git checkout main && git merge x && git push", "git push -uf origin lot-00a-x",
                        "gh pr ready 3", "git -C repo push origin refs/heads/main",
                        "git push origin lot-00a-x:main", "git push origin --delete lot-00a-x",
                        "bash -c 'git push origin main'", "sh -c \"git push origin main\"",
                        "eval 'git push origin main'", "(cd . && git push origin main)",
                        "git push origin \\\nmain", "git push origin main>/dev/null", "/usr/bin/git push origin main",
                        "git --git-dir .git push origin main", "git push origin HEAD:heads/main",
                        "git push origin :lot-00a-x",
                        "gh api graphql -f query='mutation { mergePullRequest(input: {}) { clientMutationId } }'",
                        "git push origin 'refs/heads/*:refs/heads/*'", "bash -lc 'git push origin main'",
                        "gh pr -R o/r merge 3", "gh pr ready 3 --undo=false", "git push --prune origin lot-00a-x",
                        "git push origin lot-00a-x -o \"x #y\" main", "sh -c 'git push'",
                        "eval 'git push --force origin x'",
                        "# pousser\ngit push origin main", "cd /tmp # aller\ngit push --force origin x",
                        "# commit\ngit commit --no-verify -m x", "[ $# -eq 0 ] && git push origin main",
                        "curl https://example.org/#x; git push origin main",
                        "bash -c 'echo ok # c\ngit push origin main'", "out=\"$(git push origin main 2>&1)\"",
                        "echo \"`git push origin main`\"", "/bin/bash -c 'git push origin main'",
                        "git push --no-verify origin lot-00a-x"):
            with self.subTest(command):
                self.assertEqual(2, self.bash(command))

    def test_bash_guard_allows(self):
        for command in ("git push -u origin lot-00a-production-harness", "git status",
                        "python3 tools/governance/check.py", "git log main..HEAD",
                        "git push origin feature/main-menu", "git fetch origin main",
                        "git -c push.negotiate=true push -u origin lot-00a-x",
                        "grep -- --no-verify docs/governance/production-rules.md", "gh pr ready 3 --undo",
                        "git push origin lot-00a-x # pas main",
                        "grep -rn \"git push origin main\" docs/", "git commit -m \"interdire le push direct sur main\"",
                        "git stash push -m \"avant rebase sur main\"", "git log --grep=push main",
                        "gh pr create --draft --body \"Aucun git push vers main (R12)\""):
            with self.subTest(command):
                self.assertEqual(0, self.bash(command))

    def test_bash_guard_blocks_quoting_tricks(self):
        # A13-47 à A13-51 et A13-53 : le reste de la commande ne doit jamais être masqué.
        for command in ('TITLE="LOT-00A #3" && git push origin main',
                        'git commit -m "fix: hook\n\nRefs #12" && git push --force origin lot-00a-x',
                        'git commit -m "titre\n#12 suite\n" && git push origin main',
                        'echo "pas fermé\nsuite" ; git push origin main',
                        'echo "a \\" # b" && git push origin main',
                        "echo 'a # b' && git push origin main",
                        'git push origin "ma"in', "git push origin ma\\in", 'git push "--for"ce origin x',
                        "git push origin 'mai''n'", "git commit -n -m x", "git commit -anm x",
                        "git commit -S -n -m x", "git commit -am x -n",
                        'echo "$(echo "$(git push origin main)")"',
                        "echo $(bash -c 'git push --force origin x')",
                        "cat <<EOF\ntexte\nEOF\ngit push origin main"):
            with self.subTest(command):
                self.assertEqual(2, self.bash(command))

    def test_bash_guard_allows_quoted_text(self):
        for command in ("git commit -m \"$(cat <<'EOF'\nfix: hook\n\n- refuse git push --force\nEOF\n)\"",
                        'gh pr create --body="Ne jamais lancer git push --force"',
                        "git commit -m 'interdit : `git push origin main`'",
                        "echo 'bash -c \"git push origin main\"'",
                        "cat <<'EOF' > note.md\ngit push --force origin main\nEOF",
                        "git commit -m x -- notes.md", "git commit -mnope", "git commit -m \"-n\"",
                        "git commit -m x -- -n"):
            with self.subTest(command):
                self.assertEqual(0, self.bash(command))

    def test_bash_guard_subshell_cd_does_not_leak(self):
        self.init_git()
        other = self.root.parent / "autre"
        import subprocess as sp
        from tests.helpers import GIT_ENV
        sp.run(["git", "clone", "-q", "--branch", "main", str(self.root), str(other)], check=True, env=GIT_ENV, capture_output=True)
        cases = ((f"(cd {other}) && git push origin HEAD", 0),
                 (f"(cd {other} && git status) ; git push origin HEAD", 0),
                 (f"git push origin HEAD && cd {other} && git push origin HEAD", 2))
        for command, expected in cases:
            with self.subTest(command):
                payload = {"tool_name": "Bash", "cwd": str(self.root), "tool_input": {"command": command}}
                self.assertEqual(expected, self.hook("guard_bash.py", payload))

    def test_bash_guard_resolves_head(self):
        self.init_git()  # current branch: lot-00a-production-harness
        payload = {"tool_name": "Bash", "cwd": str(self.root), "tool_input": {"command": "git push -u origin HEAD"}}
        self.assertEqual(0, self.hook("guard_bash.py", payload))
        self.git("checkout", "-q", "main")
        self.assertEqual(2, self.hook("guard_bash.py", payload))

    def test_bash_guard_resolves_head_in_target_directory(self):
        self.init_git()
        other = self.root.parent / "autre"
        import subprocess as sp
        from tests.helpers import GIT_ENV
        sp.run(["git", "clone", "-q", "--branch", "main", str(self.root), str(other)], check=True, env=GIT_ENV, capture_output=True)
        for command in (f"git -C {other} push origin HEAD", f"cd {other} && git push origin HEAD"):
            with self.subTest(command):
                payload = {"tool_name": "Bash", "cwd": str(self.root), "tool_input": {"command": command}}
                self.assertEqual(2, self.hook("guard_bash.py", payload))

    def test_bash_guard_is_linear(self):
        import time
        start = time.monotonic()
        self.assertEqual(0, self.bash("echo " + "a1" * 50_000))
        self.assertEqual(0, self.bash("git push " * 1000 + "origin lot-00a-x"))
        self.assertLess(time.monotonic() - start, 5)

    def test_record_guard_blocks_frozen_change(self):
        self.assertEqual(2, self.edit(MANDATE, "FIN DU MANDAT", "FIN"))

    def test_record_guard_allows_lifecycle_change(self):
        self.assertEqual(0, self.edit(MANDATE, "status: implementee", "status: verifiee"))

    def test_record_guard_blocks_lock_file(self):
        self.assertEqual(2, self.edit("tools/governance/accepted.lock.json", "{", "{ "))

    def test_record_guard_protects_any_locked_record(self):
        self.replace(MANDATE, "status: implementee", "status: reportee\nreason: test")
        self.assertEqual(2, self.edit(MANDATE, "FIN DU MANDAT", "FIN"))

    def test_record_guard_allows_proposals(self):
        self.assertEqual(0, self.edit("docs/decisions/ADR-0001-registry-format.md", "Option 2.", "Option 2 !"))

    def test_record_guard_blocks_full_rewrite(self):
        self.assertEqual(2, self.hook("guard_protected_records.py", {
            "tool_name": "Write", "cwd": str(self.root),
            "tool_input": {"file_path": MANDATE, "content": "---\nid: LOT-00A\nstatus: proposition\n---\n"}}))

    def test_record_guard_fails_open_on_garbage(self):
        self.assertEqual(0, subprocess.run([sys.executable, str(self.root / ".claude/hooks/guard_protected_records.py")],
                                           input="pas du json", capture_output=True, text=True).returncode)
