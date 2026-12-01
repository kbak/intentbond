from pathlib import Path

from test_recovery import RecoveryFixture

from intentbond.cli import main
from intentbond.common import CheckError, read_json
from intentbond.issue_recovery import prepare_issue
from intentbond.snapshot import git


class IssueRecoveryTests(RecoveryFixture):
    def issue(self, command):
        def first(name):
            lines = (self.repo / name).read_text().splitlines()
            return next(i for i, line in enumerate(lines, 1) if line.lstrip().startswith("def "))

        return prepare_issue(
            self.repo,
            self.bundle,
            "session-expiration",
            "Inactive sessions expire.",
            f"session.py:{first('session.py')}",
            f"tests/test_session.py:{first('tests/test_session.py')}",
            command,
            self.jar,
            "java",
        )

    def test_checked_checkpoint_contains_only_proposed_baseline(self):
        # [utest->req~ib-issue-recovery~1]
        result = self.issue(["python3", "run_tests.py"])
        self.assertEqual(result["status"], "review_required", result)
        self.assertEqual(self.git("status", "--porcelain"), "")
        draft = Path(result["draft"])
        self.assertEqual(git(draft, "rev-parse", "HEAD").decode().strip(), result["checkpoint"])
        self.assertEqual(git(draft, "status", "--porcelain"), b"")
        claim = read_json(self.bundle / "claims.json")["items"][0]
        self.assertEqual(claim["origin"], "inferred")
        self.assertEqual([s["role"] for s in claim["sources"]], ["implementation", "test"])
        self.assertIn("def ", claim["sources"][0]["quote"])
        self.assertEqual(read_json(self.bundle / "issue-result.json"), result)
        with self.assertRaises(FileExistsError):
            self.issue(["python3", "run_tests.py"])

    def test_failed_test_has_no_checkpoint(self):
        # [utest->req~ib-issue-recovery~1]
        result = self.issue(["python3", "-c", "raise SystemExit(1)"])
        self.assertNotIn("checkpoint", result)
        self.assertNotEqual(result["status"], "review_required")
        self.assertTrue(result["diagnostics"])

    def test_existing_policy_is_preserved(self):
        scope = self.repo / ".intentbond/scope.json"
        scope.parent.mkdir()
        scope.write_text("{}")
        self.commit()
        with self.assertRaisesRegex(CheckError, "Existing"):
            self.issue(["python3", "run_tests.py"])
        self.assertEqual(scope.read_text(), "{}")
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_cli_rejects_missing_test_command_before_preparation(self):
        status = main(
            [
                "recover-issue",
                "--repo",
                str(self.repo),
                "--out",
                str(self.bundle),
                "--name",
                "expiry",
                "--claim",
                "Sessions expire.",
                "--implementation",
                "session.py:1",
                "--test",
                "tests/test_session.py:1",
                "--run-tests",
            ]
        )
        self.assertEqual(status, 2)
        self.assertFalse(self.bundle.exists())
