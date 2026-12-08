import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from importlib.resources import files
from pathlib import Path

from intentbond.common import CheckError
from intentbond.discovery import execute
from intentbond.discovery_mcp import serve

SPEC = (
    "# Specification\n\n### Timeout\n"
    + chr(96)
    + "req~timeout~1"
    + chr(96)
    + """

A session expires after 30 minutes of inactivity.

### Independent
An unrelated promise.
"""
)


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.state = self.root / "sessions"
        (self.repo / "spec.md").write_text(SPEC)
        self.serial = 0
        self.call(
            "start",
            goal="End abandoned sessions",
            cluster="Inactivity",
            goals=[
                {"id": "safe", "text": "No indefinite sessions", "kind": "hard_constraint"},
                {"id": "fast", "text": "Fast interaction", "kind": "preference"},
                {"id": "easy", "text": "Few interruptions", "kind": "preference"},
                {"id": "cheap", "text": "Low running cost", "kind": "preference"},
            ],
        )

    def read(self):
        return execute(self.repo, self.state, "recap", {"session_id": "timeout"})

    def call(self, operation, **data):
        self.serial += 1
        payload = {"session_id": "timeout", "event_id": f"event-{self.serial}", **data}
        if operation != "start":
            payload.setdefault("revision", self.read()["recap"]["revision"])
        return execute(self.repo, self.state, operation, payload)

    def decision(self, key="polling", **changes):
        return {
            "id": key,
            "question": "Should background polling keep a session alive?",
            "case": "A page polls every minute after the person leaves for the weekend.",
            "consequence": "Counting polls allows abandoned sessions to remain active.",
            "kind": "hard_constraint",
            "goals": ["safe"],
            "alternatives": [
                {
                    "id": "no",
                    "label": "Only user activity",
                    "outcome": "Polling does not reset the timer.",
                },
                {"id": "yes", "label": "Any request", "outcome": "Polling resets the timer."},
                {
                    "id": "later",
                    "label": "Defer",
                    "outcome": "Leave the rule open.",
                    "disposition": "defer",
                },
            ],
            "sources": [{"path": "spec.md", "requirement": "req~timeout~1"}],
            **changes,
        }

    def add(self, key="polling", **changes):
        return self.call("put_decision", decision=self.decision(key, **changes))

    def snapshot(self, status="answered", label="Only user activity", revision=1):
        return {
            "id": "card-1",
            "status": status,
            "revision": revision,
            "origin": "planner",
            "draftInProgress": False,
            "paused": False,
            "questions": [
                {
                    "id": "question-1",
                    "question": self.decision()["question"],
                    "multiple": False,
                    "options": [{"id": "opt-1", "label": label}],
                }
            ],
            **(
                {
                    "settled": {
                        "by": "alice",
                        "at": 1000,
                        "answers": {"question-1": label},
                        "optionIds": ["opt-1"],
                    }
                }
                if status == "answered"
                else {}
            ),
        }

    def import_card(self, snapshot=None, document_revision=4, **data):
        return self.call(
            "import_chopin",
            decision_id="polling",
            document_id="doc-1",
            document_revision=document_revision,
            snapshot=snapshot or self.snapshot(),
            **data,
        )

    def propose(self):
        return self.call(
            "proposal",
            decision_ids=["polling"],
            changes=[
                {
                    "path": "spec.md",
                    "before": "A session expires after 30 minutes of inactivity.\n",
                    "after": "A session expires after 30 minutes without user activity. Polling does not reset the timer.\n",
                }
            ],
        )

    def test_session_answer_patch_resume_and_stale_requirement(self):
        # [utest->req~ib-discovery-state~1]
        # [utest->req~ib-discovery-reconcile~1]
        # [utest->req~ib-discovery-proposal~1]
        self.add()
        self.call(
            "answer",
            decision_id="polling",
            choice="no",
            actor="alice",
            rationale="Abandoned access",
        )
        result = self.propose()["result"]
        self.assertIn("+A session expires", result["patch"])
        self.assertTrue(result["review_required"])
        self.assertEqual((self.repo / "spec.md").read_text(), SPEC)
        self.assertIsNone(self.read()["recap"]["next"])
        # Unrelated requirement edits do not reopen the settled choice.
        (self.repo / "spec.md").write_text(SPEC.replace("unrelated promise", "independent promise"))
        self.assertEqual(self.read()["recap"]["decisions"][0]["status"], "settled")
        (self.repo / "spec.md").write_text(SPEC.replace("30 minutes", "45 minutes"))
        self.assertEqual(self.read()["recap"]["decisions"][0]["status"], "reopened")
        with self.assertRaisesRegex(CheckError, "unsettled or stale"):
            self.propose()
        self.add()
        current = self.read()["session"]["decisions"]["polling"]
        self.assertEqual(current["status"], "reopened")
        self.assertEqual(current["history"][0]["answers"][0]["actor"], "alice")

    def test_conflicting_stakeholders_require_explicit_resolution(self):
        # [utest->req~ib-discovery-state~1]
        self.add()
        first = self.call("answer", decision_id="polling", choice="no", actor="alice")
        self.call("answer", decision_id="polling", choice="yes", actor="bob")
        row = self.read()["recap"]["decisions"][0]
        self.assertTrue(row["conflict"])
        self.assertEqual(row["status"], "unresolved")
        with self.assertRaises(CheckError):
            self.propose()
        answer = first["recap"]["decisions"][0]["answer_id"]
        self.call(
            "status",
            decision_id="polling",
            status="settled",
            answer_id=answer,
            actor="team",
            rationale="Choose inactivity safety; retain Bob's objection.",
        )
        self.assertEqual(len(self.read()["session"]["decisions"]["polling"]["answers"]), 2)
        self.assertTrue(self.propose()["result"]["review_required"])

    def test_ties_unknown_preferences_and_constraints_remain_separate(self):
        # [utest->req~ib-discovery-state~1]
        self.call("priorities", actor="alice", groups=[["fast", "easy"]], context="Interactive use")
        self.call("priorities", actor="bob", groups=[["easy"], ["fast"]], context="Support team")
        ranks = self.read()["session"]["priorities"]
        self.assertEqual(ranks["alice"]["groups"], [["fast", "easy"]])
        self.assertEqual(ranks["alice"]["unknown"], ["cheap"])
        self.assertIn("bob", ranks)
        with self.assertRaises(CheckError):
            self.call(
                "priorities", actor="alice", groups=[["safe"]], context="Cannot trade safety away"
            )

    def test_retry_stale_revision_and_failed_mutation_preserve_state(self):
        # [utest->req~ib-discovery-state~1]
        payload = {
            "session_id": "timeout",
            "event_id": "fixed",
            "revision": 1,
            "decision": self.decision(),
        }
        execute(self.repo, self.state, "put_decision", payload)
        before = (self.state / "timeout.json").read_bytes()
        self.assertTrue(execute(self.repo, self.state, "put_decision", payload)["replayed"])
        with self.assertRaisesRegex(CheckError, "Event id"):
            execute(
                self.repo,
                self.state,
                "put_decision",
                {**payload, "decision": self.decision("other")},
            )
        with self.assertRaisesRegex(CheckError, "Stale"):
            execute(self.repo, self.state, "put_decision", {**payload, "event_id": "another"})
        self.assertEqual((self.state / "timeout.json").read_bytes(), before)

    def test_native_snapshot_defer_reopen_redelivery_and_old_answer_rejected(self):
        # [utest->req~ib-discovery-chopin~1]
        self.add()
        self.import_card()
        answer = self.read()["session"]["decisions"]["polling"]["answers"][0]
        self.assertEqual(answer["provenance"]["independent_human_input"], "not_established")
        self.import_card(document_revision=5)
        self.assertEqual(len(self.read()["session"]["decisions"]["polling"]["answers"]), 1)
        self.import_card(self.snapshot("reopened"), document_revision=6)
        self.assertEqual(self.read()["recap"]["decisions"][0]["status"], "reopened")
        self.import_card(self.snapshot(label="Defer", revision=2), document_revision=7)
        self.assertEqual(self.read()["recap"]["decisions"][0]["status"], "deferred")
        with self.assertRaisesRegex(CheckError, "Older"):
            self.import_card(document_revision=3)
        (self.repo / "spec.md").write_text(SPEC.replace("30 minutes", "45 minutes"))
        self.add()
        with self.assertRaisesRegex(CheckError, "predates"):
            self.import_card(document_revision=9)
        with self.assertRaisesRegex(CheckError, "predates"):
            self.import_card(self.snapshot(revision=999), document_revision=10)

    def test_native_question_identity_and_custom_text_uncertainty(self):
        # [utest->req~ib-discovery-chopin~1]
        self.add()
        wrong = self.snapshot()
        wrong["questions"][0]["question"] = "Should every request reset the timer?"
        with self.assertRaisesRegex(CheckError, "question changed"):
            self.import_card(wrong)
        unknown = self.snapshot(label="It depends on the user.")
        unknown["settled"]["optionIds"] = []
        self.import_card(unknown)
        self.assertEqual(self.read()["recap"]["decisions"][0]["status"], "unresolved")
        different = self.snapshot()
        with self.assertRaisesRegex(CheckError, "Conflicting"):
            self.import_card(different)
        added = self.snapshot(label="User activity except trusted background jobs")
        self.import_card(added, document_revision=5)
        self.assertEqual(self.read()["recap"]["decisions"][0]["status"], "unresolved")
        self.assertIn(
            "trusted background jobs",
            self.read()["session"]["decisions"]["polling"]["answers"][-1]["text"],
        )

    def test_draft_and_cancelled_cards_do_not_settle_or_overwrite_state(self):
        # [utest->req~ib-discovery-chopin~1]
        self.add()
        before = (self.state / "timeout.json").read_bytes()
        for flag in ("draftInProgress", "paused"):
            snapshot = self.snapshot()
            snapshot[flag] = True
            with self.assertRaisesRegex(CheckError, "draft or paused"):
                self.import_card(snapshot)
            self.assertEqual((self.state / "timeout.json").read_bytes(), before)
        self.import_card(self.snapshot("cancelled"))
        self.assertEqual(self.read()["recap"]["decisions"][0]["status"], "deferred")
        self.assertEqual(self.read()["session"]["decisions"]["polling"]["answers"], [])

    def test_source_sections_ignore_example_headings_and_preserve_line_endings(self):
        # [utest->req~ib-discovery-reconcile~1]
        content = SPEC.replace("A session", "```sh\n# A command comment\n```\n\nA session")
        (self.repo / "spec.md").write_bytes(content.replace("\n", "\r\n").encode())
        self.add()
        self.call("answer", decision_id="polling", choice="no", actor="alice")
        result = self.call(
            "proposal",
            decision_ids=["polling"],
            changes=[
                {
                    "path": "spec.md",
                    "before": "30 minutes",
                    "after": "45 minutes",
                }
            ],
        )["result"]
        self.assertIn("+A session expires after 45 minutes of inactivity.\r\n", result["patch"])
        (self.repo / "spec.md").write_bytes(content.replace("30 minutes", "45 minutes").encode())
        self.assertEqual(self.read()["recap"]["decisions"][0]["status"], "reopened")

    def test_dependency_changes_propagate_without_reopening_independent_choices(self):
        # [utest->req~ib-discovery-reconcile~1]
        self.add("a")
        self.add("b", depends_on=["a"], sources=[])
        self.add("c", depends_on=["b"], sources=[])
        self.add("d", sources=[])
        for key in "abcd":
            self.call("answer", decision_id=key, choice="no", actor="alice")
        self.add("a", case="A different boundary changes the question.")
        rows = {r["id"]: r["status"] for r in self.read()["recap"]["decisions"]}
        self.assertEqual(rows, {"a": "reopened", "b": "reopened", "c": "reopened", "d": "settled"})
        self.call("answer", decision_id="a", choice="no", actor="alice")
        rows = {r["id"]: r["status"] for r in self.read()["recap"]["decisions"]}
        self.assertEqual(rows, {"a": "settled", "b": "reopened", "c": "reopened", "d": "settled"})
        self.call("answer", decision_id="b", choice="no", actor="alice")
        self.assertEqual(self.read()["recap"]["decisions"][2]["status"], "reopened")
        with self.assertRaisesRegex(CheckError, "cycle"):
            self.add("a", depends_on=["c"])

    def test_new_project_and_proposal_boundaries(self):
        # [utest->req~ib-discovery-proposal~1]
        self.add(sources=[{"path": "new.md"}])
        self.call("answer", decision_id="polling", choice="no", actor="alice")
        result = self.call(
            "proposal",
            decision_ids=["polling"],
            changes=[
                {
                    "path": "new.md",
                    "before": "",
                    "after": "# Inactivity\n\nPolling does not reset the timer.\n",
                }
            ],
        )
        self.assertIn("--- /dev/null", result["result"]["patch"])
        self.assertFalse((self.repo / "new.md").exists())
        for path in ("../outside.md", "/absolute.md", ".git/config"):
            with self.assertRaises(CheckError):
                self.add(sources=[{"path": path}])
        self.add()
        self.call("answer", decision_id="polling", choice="no", actor="alice")
        with self.assertRaisesRegex(CheckError, "outside the linked"):
            self.call(
                "proposal",
                decision_ids=["polling"],
                changes=[
                    {
                        "path": "spec.md",
                        "before": "An unrelated promise.",
                        "after": "Changed.",
                    }
                ],
            )

    def test_stdio_cli_and_mcp_share_the_persisted_session(self):
        # [utest->req~ib-discovery-interface~1]
        self.add()
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "intentbond_discovery",
                "arguments": {"operation": "recap", "data": {"session_id": "timeout"}},
            },
        }
        incoming = io.StringIO(json.dumps(request) + "\n")
        outgoing = io.StringIO()
        serve(self.repo, self.state, incoming, outgoing)
        value = json.loads(outgoing.getvalue())["result"]["structuredContent"]
        self.assertEqual(value["recap"], self.read()["recap"])
        process = subprocess.run(
            [
                sys.executable,
                "-m",
                "intentbond",
                "discover",
                "recap",
                "--repo",
                str(self.repo),
                "--state",
                str(self.state),
            ],
            input='{"session_id":"timeout"}',
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(json.loads(process.stdout)["recap"], value["recap"])
        mutated = copy.deepcopy(request)
        mutated["params"]["arguments"] = {
            "operation": "answer",
            "data": {
                "session_id": "timeout",
                "revision": 0,
                "event_id": "bad",
                "decision_id": "polling",
                "choice": "yes",
                "actor": "agent",
            },
        }
        outgoing = io.StringIO()
        serve(self.repo, self.state, io.StringIO(json.dumps(mutated) + "\n"), outgoing)
        self.assertTrue(json.loads(outgoing.getvalue())["result"]["isError"])

    # [utest->req~ib-discovery-chopin~1]
    # [utest->req~ib-discovery-interface~1]
    def test_native_plan_projection_and_packaged_skill(self):
        self.add()
        source = """<Questionnaire id="native-card" status="decided" by="alice" at="2026-12-08T10:00:00Z">
<Question id="q" header="Inactivity" prompt="Should background polling keep a session alive?" multiple="false">
<Option id="a" label="Only user activity" />
<Answer value="Only user activity" choices="a" />
</Question>
</Questionnaire>"""

        def imported(value, revision=4):
            return self.call(
                "import_chopin",
                decision_id="polling",
                document_id="native-plan",
                document_revision=revision,
                source=value,
            )

        imported(source)
        decision = self.read()["session"]["decisions"]["polling"]
        self.assertEqual(decision["status"], "settled")
        self.assertEqual(decision["answers"][0]["provenance"]["channel"], "chopin_projection")
        self.assertEqual(decision["chopin"]["snapshot"]["source"], source)
        imported(source, 5)
        self.assertEqual(len(self.read()["session"]["decisions"]["polling"]["answers"]), 1)
        for invalid in [
            source.replace("decided", "reopened"),
            source.replace('multiple="false"', 'multiple="true"'),
            "<!DOCTYPE x>" + source,
            source.replace('Only user activity" choices', 'Any request" choices'),
        ]:
            with self.assertRaises(CheckError):
                imported(invalid, 6)
        directory = files("intentbond") / "skills/discover-requirements"
        for relative in ["SKILL.md", "references/session.md", "references/chopin.md"]:
            self.assertTrue((directory / relative).read_text().strip())


if __name__ == "__main__":
    unittest.main()
