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
        self.use_fictive_registry()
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
        self.use_fictive_registry()
        self.write("docs/governance/arbitrages/ARB-0009-x.md", record("ARB-0009", "proposition", "authorizes: [LOT-00A]\n"))
        self.replace(MANDATE, "FIN DU MANDAT", "FIN")
        self.assertEqual(2, self.cli("lock", "--authorize", "ARB-0009").returncode)

    def test_lock_accepts_owner_authorization(self):
        self.use_fictive_registry()
        self.write("docs/governance/arbitrages/ARB-0009-x.md",
                   record("ARB-0009", "acceptee", ACCEPTED + "decision: \"oui\"\nauthorizes: [LOT-00A]\n"))
        self.replace(MANDATE, "FIN DU MANDAT", "FIN")
        self.assertEqual(0, self.cli("lock", "--authorize", "ARB-0009").returncode)
        self.assertEqual(0, self.cli("check", "--only", "lock").returncode)


    def test_audit_mode_through_the_cli(self):
        # A13-88 (M3) : --audit est bien transmis par la ligne de commande.
        self.init_git()
        self.git("checkout", "-q", "main")
        before = self.git("rev-parse", "HEAD").strip()
        self.write("docs/roadmap/x.md", "x\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")
        result = self.cli("--branch", "main", "--base", before, "--audit", "check")
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("SCO008", result.stdout)
        self.assertEqual(1, self.cli("--branch", "main", "--base", before, "check").returncode)

    def test_empty_base_or_audit_without_base_is_refused(self):
        self.assertEqual(2, self.cli("--base", "", "check").returncode)
        self.assertEqual(2, self.cli("--audit", "check").returncode)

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

    def test_bash_guard_counter_verification_forms(self):
        # A13-55 à A13-66 : heredocs dans une substitution, here-strings,
        # redirections, $'...', accolades, options abrégées, gh -R accolé...
        for command in (
                        'git commit -m "$(cat <<\'EOF\'\nfix: l\'analyse lexicale\nEOF\n)" && git push origin main',
                        'git commit -m "$(cat <<\'EOF\'\nfix: l\'analyse\nEOF\n)"; git push --force origin lot-00a-x',
                        'git commit -m "$(cat <<\'EOF\'\nfix: refuse "git push\nEOF\n)" && git push origin main',
                        'git commit -m "$(cat <<\'EOF\'\nfix: hook (suite\nEOF\n)" && git push origin main',
                        'gh pr create --draft --title t --body "$(cat <<\'EOF\'\nCorrige l\'analyse\nEOF\n)" && gh pr merge 3 --squash',
                        'x="$(git rev-parse HEAD # c\'est le commit\n)" && git push origin main',
                        'cat <<< "a b" > /dev/null && git push origin main',
                        'read -r a b <<< "$line"\ngit push origin main',
                        'cat <<\\EOF > note.txt\ntexte\nEOF\ngit push origin main',
                        'cat <<E"O"F\nx\nEOF\ngit push origin main',
                        'git push origin lot-00a-x 2>&1 main',
                        'git push origin lot-00a-x >&2 main',
                        'git push origin lot-00a-x <&0 main',
                        'echo note > "mon fichier.md" && git push origin main',
                        'git status 2> "$(mktemp)" ; git push origin main',
                        "git commit -m $'fix: l\\'analyse' && git push origin main",
                        "git push origin $'main'",
                        "git push $'--force' origin lot-00a-x",
                        'git push origin $"main"',
                        "git commit $'-n' -m x",
                        "gh pr $'merge' 3",
                        'git push origin "ma\\\nin"',
                        'git push "--for\\\nce" origin lot-00a-x',
                        'echo "${MSG:-"l\'analyse"}" && git push origin main',
                        'echo `date +%s`# ; git push origin main',
                        'git push origin {main,lot-00a-x}',
                        'git push --{force,} origin lot-00a-x',
                        'cat <<EOF\n$(git push origin main)\nEOF',
                        'git commit -m "$(cat <<EOF\nfix: refuse `git push --force`\nEOF\n)"',
                        'git push -4f origin lot-00a-x',
                        'git push -6d origin tmp-b',
                        'git push --del origin tmp-a',
                        'git push --no-verif origin lot-00a-x',
                        'git commit --allow-empty --no-veri -m b',
                        'git merge --no-verif x',
                        'git --attr-source HEAD push origin main',
                        'git am --no-verify x.patch',
                        'git am -n x.patch',
                        'gh pr -Ro/r merge 3',
                        'gh api graphql -f query=\'mutation { merge\'\'PullRequest(input: {pullRequestId: "x"}) { clientMutationId } }\'',
                        "bash -e -u -x -c 'git push origin main'",
                        "bash -c -- 'git push origin main'",
                        'echo $(echo $(echo $(echo $(echo $(git push origin main)))))',
                        'echo `echo \\`git push origin main\\``',
                        'git subtree push --prefix=docs origin main',
                        'gh api -X PATCH repos/o/r/git/refs/heads/main -f sha=0123 -F force=true',
                        'gh api -X PUT repos/o/r/contents/README.md -f branch=main -f message=x',
                        'git.exe push origin main',
                        'gh.exe pr merge 3',
                        'diff <(git push origin main) x',
                        ):
            with self.subTest(command):
                self.assertEqual(2, self.bash(command))

    def test_bash_guard_counter_verification_allows(self):
        for command in (
                        'echo fin >&2 # ne jamais faire git push origin main',
                        'cat <<EOF > notes.md\n  EOF\ngit push origin main\nEOF',
                        'git commit -m "$(cat <<\'EOF\'\nfix: l\'analyse\n\n- refuse git push --force\nEOF\n)"',
                        'git commit -m "$(cat <<\'EOF\'\nfix: l\'analyse\nEOF\n)" && git push -u origin lot-00a-x',
                        'git push -u origin lot-00a-x 2>&1 | tail -1',
                        'echo $((1+2)) && git status',
                        'gh pr create --draft --body-file /tmp/x.md',
                        ):
            with self.subTest(command):
                self.assertEqual(0, self.bash(command))

    def test_bash_guard_tracks_branch_changes(self):
        self.init_git()
        other = self.root.parent / "autre"
        import subprocess as sp
        from tests.helpers import GIT_ENV
        sp.run(["git", "clone", "-q", "--branch", "main", str(self.root), str(other)], check=True, env=GIT_ENV, capture_output=True)
        cases = (("git checkout -q main && git push origin HEAD", 2),
                 ("git switch main && git push origin HEAD", 2),
                 ("git checkout -b lot-00a-y && git push -u origin HEAD", 0),
                 (f"{{ cd {other}; }} && git push origin HEAD", 2),
                 (f"pushd {other} >/dev/null && git push origin HEAD", 2),
                 (f"git --git-dir={other}/.git push origin HEAD", 2),
                 (f"GIT_DIR={other}/.git git push origin HEAD", 2),
                 (f"export GIT_DIR={other}/.git; git push origin HEAD", 2),
                 (f"if cd {other}; then git push origin HEAD; fi", 2),
                 (f"git checkout -q main && git push -u origin \"$(git branch --show-current)\"", 2),
                 ("git push -u origin \"$(git branch --show-current)\"", 0),
                 ("git checkout main -- README.md && git push -u origin HEAD", 0),
                 ("git checkout -q main -- && git push -q origin HEAD", 2),
                 ("git checkout -q main && cd tools && git push -q origin HEAD", 2),
                 ("cd tools && git push -u origin HEAD", 0),
                 ("git switch -q - && git push -q origin HEAD", 2),
                 ("git checkout - && git push origin HEAD", 2))
        for command, expected in cases:
            with self.subTest(command):
                payload = {"tool_name": "Bash", "cwd": str(self.root), "tool_input": {"command": command}}
                self.assertEqual(expected, self.hook("guard_bash.py", payload))

    def test_bash_guard_reads_utf8_stdin(self):
        # A13-64 : stdin lu en UTF-8 quel que soit l'encodage de la console.
        env = dict(__import__("os").environ, PYTHONIOENCODING="cp1252")
        payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "git commit -m \"❌ refus\" && git push origin main"}},
                             ensure_ascii=False).encode("utf-8")
        result = subprocess.run([sys.executable, str(self.root / ".claude/hooks/guard_bash.py")],
                                input=payload, capture_output=True, env=env)
        self.assertEqual(2, result.returncode)

    def test_bash_guard_last_verification_forms(self):
        # A13-68 à A13-74 : terminateur « EOF) », refspec calculé, gh api.
        for command in (
                        'git commit --allow-empty -m "$(cat <<\'EOF\'\nfix: l\'analyse\nEOF)" && git push origin main',
                        'git commit -m "$(cat <<\'EOF\'\nfix\nEOF )" && git push origin main',
                        'gh pr create --draft --title t --body "$(cat <<\'EOF\'\nRésumé\nEOF)" && gh pr merge 3 --squash',
                        'gh api -X PUT "repos/o/r/pulls/$PR/merge" -f merge_method=squash',
                        'gh api -X PUT repos/o/r/contents/README.md -f message=m -f content=eA==',
                        "gh api graphql -f query='mutation { merge''PullRequest(input: {}) { x } }'",
                        ):
            with self.subTest(command):
                self.assertEqual(2, self.bash(command))
        for command in (
                        'grep -rn "mergePullRequest" .claude/hooks/',
                        'git commit -m "$(cat <<\'EOF\'\nfix(hook): refuser markPullRequestReadyForReview\nEOF\n)"',
                        'gh api -X PUT repos/o/r/contents/README.md -f branch=lot-00a-x -f message=m',
                        'cat <<EOF\nEOFX)\nEOF\ngit status',
                        ):
            with self.subTest(command):
                self.assertEqual(0, self.bash(command))

    def test_bash_guard_heredoc_terminator_and_graphql(self):
        # A13-75 à A13-82 : « EOF) » seulement dans $(...), <<- avec tabulations,
        # mutation GraphQL passée par heredoc, -XPUT accolé.
        for command in (
                        "cat > /tmp/notes.txt <<'EOF'\nEOF)\nc'est noté\nEOF\ngit push -q origin HEAD:main",
                        'gh api graphql -f query="$(cat <<\'EOF\'\nmutation { mergePullRequest(input: {pullRequestId: \\"x\\"}) { clientMutationId } }\nEOF\n)"',
                        'gh api graphql --input - <<\'EOF\'\n{"query": "mutation { markPullRequestReadyForReview(input: {}) { x } }"}\nEOF',
                        'git commit --allow-empty -q -m "$(cat <<\'EOF\'\nl\'analyse\nEOF -)" && git push -q origin HEAD:main',
                        'gh api -XPUT repos/o/r/contents/README.md -f message=m -f content=eA==',
                        'git commit -m "$(cat <<-\'EOF\'\n\tx\'y\n\t\tEOF)" && git push origin main',
                        ):
            with self.subTest(command):
                self.assertEqual(2, self.bash(command))
        for command in (
                        'gh pr create --draft --body "$(cat <<\'EOF\'\nRefuse mergePullRequest et git push origin main\nEOF\n)"',
                        'git commit -m "$(cat <<\'EOF\'\nfix\nEOF)" && git push -u origin lot-00a-x',
                        ):
            with self.subTest(command):
                self.assertEqual(0, self.bash(command))

    def test_bash_guard_protects_branch_rules(self):
        # A13-85, A13-97 : l'identité partagée a les droits d'administration.
        for command in (
                        'gh api -X delete repos/o/r/rulesets/42',
                        'gh api -X POST repos/o/r/rulesets --input r.json',
                        'gh api --method=DELETE repos/o/r/rulesets/42',
                        'gh api --method PUT repos/o/r/rulesets/42 -f enforcement=disabled',
                        'gh api -X DELETE repos/o/r/branches/main/protection',
                        'gh api repos/o/r/rulesets -f name=x',
                        'gh api -XPATCH repos/o/r/rulesets/4',
                        'gh api graphql -f query=\'mutation { deleteRepositoryRuleset(input:{repositoryRulesetId:"x"}) { clientMutationId } }\'',
                        "gh api graphql -f query='mutation { updateRepositoryRuleset(input:{enforcement: DISABLED}) { x } }'",
                        'gh api graphql --input - <<\'EOF\'\n{"query":"mutation { deleteBranchProtectionRule(input:{}) { x } }"}\nEOF',
                        ):
            with self.subTest(command):
                self.assertEqual(2, self.bash(command))
        for command in (
                        'gh api repos/o/r/rulesets',
                        'gh api -X GET repos/o/r/rulesets -f includes_parents=false',
                        'gh api --paginate -X GET repos/o/r/rulesets -F per_page=100',
                        "gh api repos/o/r/issues/1/comments -f body='Vérifier : gh api repos/o/r/rulesets'",
                        'gh api repos/o/r/branches/main/protection',
                        'gh api graphql -f query=\'query { repository(owner:"o",name:"r") { rulesets(first:5) { nodes { name } } } }\'',
                        ):
            with self.subTest(command):
                self.assertEqual(0, self.bash(command))

    def test_bash_guard_reads_grouped_gh_api_options(self):
        # A13-102 à A13-104, A13-108 : options groupées, méthode en minuscules,
        # corps par --input, forme GraphQL sur deux lignes.
        for command in (
                        'gh api -iX DELETE repos/o/r/rulesets/42',
                        'gh api -iXDELETE repos/o/r/rulesets/42',
                        'gh api repos/o/r/rulesets/42 -iX DELETE',
                        "gh api -iH 'Accept: application/json' -X DELETE repos/o/r/rulesets/42",
                        'gh api -iX PUT repos/o/r/branches/main/protection --input p.json',
                        'gh api repos/o/r/rulesets --input r.json',
                        'gh api -X put repos/o/r/contents/README.md -f message=m -f content=eA==',
                        'gh api -Xdelete repos/o/r/rulesets/42',
                        'gh api -X delete repos/o/r/rulesets/42',
                        'gh api --method=delete repos/o/r/rulesets/42',
                        'gh api repos/o/r/rulesets -f name=x',
                        'gh api -X PUT repos/o/r/contents/README.md -f message=m',
                        "gh api \\\ngraphql -f query='mutation { deleteRepositoryRuleset(input:{}) { x } }'",
                        ):
            with self.subTest(command):
                self.assertEqual(2, self.bash(command))
        for command in (
                        'gh api repos/o/r/rulesets',
                        'gh api -i repos/o/r/rulesets',
                        'gh api -X GET repos/o/r/rulesets -f includes_parents=false',
                        'gh api --paginate -X GET repos/o/r/rulesets -F per_page=100',
                        "gh api repos/o/r/issues/1/comments -f body='Vérifier : gh api repos/o/r/rulesets'",
                        'gh api -X PUT repos/o/r/contents/README.md -f branch=lot-00a-x -f message=m',
                        "gh api -H 'Accept: x' repos/o/r/rulesets",
                        ):
            with self.subTest(command):
                self.assertEqual(0, self.bash(command))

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
        self.use_fictive_registry()
        self.assertEqual(0, self.edit(MANDATE, "status: implementee", "status: verifiee"))

    def test_record_guard_blocks_lock_file(self):
        self.assertEqual(2, self.edit("tools/governance/accepted.lock.json", "{", "{ "))

    def test_record_guard_protects_any_locked_record(self):
        self.use_fictive_registry()
        self.replace(MANDATE, "status: implementee", "status: reportee\nreason: test")
        self.assertEqual(2, self.edit(MANDATE, "FIN DU MANDAT", "FIN"))

    def test_record_guard_allows_proposals(self):
        path = "docs/decisions/ADR-9999-x.md"
        self.add_record(path, record("ADR-9999", "proposition", body="Option 2."))
        # Le hook laisse passer en cas d'erreur interne : la fiche doit être valide.
        self.assertClean(["registries", "lock"])
        self.assertEqual(0, self.edit(path, "Option 2.", "Option 2 !"))

    def test_record_guard_blocks_full_rewrite(self):
        self.assertEqual(2, self.hook("guard_protected_records.py", {
            "tool_name": "Write", "cwd": str(self.root),
            "tool_input": {"file_path": MANDATE, "content": "---\nid: LOT-00A\nstatus: proposition\n---\n"}}))

    def test_record_guard_fails_open_on_garbage(self):
        self.assertEqual(0, subprocess.run([sys.executable, str(self.root / ".claude/hooks/guard_protected_records.py")],
                                           input="pas du json", capture_output=True, text=True).returncode)
