"""Exercise the shared interview from installed client entry points through a draft."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from intentbond.common import CheckError
from intentbond.discovery import execute
from intentbond.discovery_client import default_state, install_skill, list_sessions


class ConversationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "project"
        self.repo.mkdir()
        self.state = self.root / "state"
        self.spec = self.repo / "docs.md"
        self.spec.write_text("# Policy\n\nExisting rules.\n")
        self.record = "decisions/return.md"
        self.key = "return"
        self.call("start", goal="Resume later", cluster="Privacy", budget=5, limit=7)

    def call(self, operation, **data):
        if operation == "recap":
            return execute(self.repo, self.state, operation, {"session_id": self.key})
        revision = 0 if operation == "start" else self.call("recap")["recap"]["revision"]
        payload = dict(session_id=self.key, event_id=f"e{revision}", revision=revision, **data)
        return execute(self.repo, self.state, operation, payload)

    def add(self, key="privacy", **fields):
        return self.call(
            "put_decision",
            decision={
                "id": key,
                "question": "How can I resume?",
                "case": "A different laptop needs the same answers.",
                "consequence": "Copying history may expose private conversation.",
                "alternatives": [
                    {"id": "local", "label": "Stay local", "outcome": "Same laptop only."},
                    {"id": "copy", "label": "Upload transcript", "outcome": "All history travels."},
                    {"id": "notes", "label": "Carry notes", "outcome": "Only summaries travel."},
                    {"id": "brief", "label": "Copy notes", "outcome": "Only summaries travel."},
                    {"id": "skip", "label": "Defer", "outcome": "Wait.", "disposition": "defer"},
                ],
                "sources": [{"path": "docs.md"}, {"path": self.record}],
            },
            **fields,
        )

    def answer(self, key="privacy", **fields):
        return self.call("answer", decision_id=key, actor="private-actor", **fields)

    def draft(self, **entry):
        return self.call(
            "proposal",
            decision_ids=["privacy"],
            changes=[
                {
                    "path": "docs.md",
                    "before": "Existing rules.",
                    "after": "### Resume\n`req~resume~1`\n\nResume locally.",
                }
            ],
            records={
                "path": self.record,
                "entries": {
                    "privacy": {
                        "summary": "Resume on this laptop.",
                        "requirements": ["req~resume~1"],
                        "merge": {"brief": "notes"},
                        **entry,
                    }
                },
            },
        )["result"]

    def test_agent_installation_and_shared_cli(self):
        # [utest->req~ib-discovery-conversation~1]
        env = {**os.environ, "HOME": str(self.root), "XDG_STATE_HOME": str(self.root / "private")}

        def run(*args, data=None):
            return subprocess.run(
                [sys.executable, "-m", "intentbond", *args],
                check=True,
                text=True,
                input=json.dumps(data),
                env=env,
                capture_output=True,
            ).stdout

        installed = run("install-skill")
        self.assertEqual(installed, run("install-skill"))
        targets = [self.root / d / "skills/discover-requirements" for d in (".agents", ".claude")]
        self.assertTrue(targets[0].samefile(targets[1]))
        for path in targets:
            self.assertTrue((path / "SKILL.md").is_file())
            self.assertTrue((path / "references/session.md").is_file())
        start = {
            "session_id": "one",
            "event_id": "go",
            "goal": "Why?",
            "cluster": "Session",
            "limit": 7,
        }
        run("discover", "start", "--repo", self.repo, data=start)
        self.assertEqual(
            json.loads(run("discover", "list", "--repo", self.repo))["sessions"][0]["id"], "one"
        )
        value = json.loads(
            run("discover", "recap", "--repo", self.repo, data={"session_id": "one"})
        )
        self.assertEqual(value["recap"]["remaining"], 7)
        other = self.root / "other" / self.repo.name
        other.mkdir(parents=True)
        with patch.dict(os.environ, env):
            self.assertNotEqual(default_state(self.repo), default_state(other))
            self.assertFalse(list_sessions(other, default_state(self.repo))["sessions"])
        self.assertEqual(list(self.repo.iterdir()), [self.spec])

    def test_installation_respects_existing_skills(self):
        # [utest->req~ib-discovery-conversation~1]
        with patch.dict(os.environ, HOME=str(self.root)):
            existing = self.root / ".claude/skills/discover-requirements"
            existing.mkdir(parents=True)
            with self.assertRaisesRegex(CheckError, "already exists"):
                install_skill("both")
            self.assertFalse((self.root / ".agents").exists())
            self.assertFalse(existing.is_symlink())
            self.assertEqual(len(install_skill("codex")), 1)

    def test_five_then_two_material_cases_and_stop(self):
        # [utest->req~ib-discovery-conversation~1]
        for i in range(5):
            self.add(str(i))
            self.answer(str(i), choice="local")
        self.assertEqual(self.call("recap")["recap"]["remaining"], 2)
        with self.assertRaisesRegex(CheckError, "follow_up"):
            self.add("six")
        self.add("six", follow_up="Potential loss on device failure")
        self.answer("six", choice="skip")
        self.add("seven", follow_up="A single report may contain a private note")
        self.answer("seven", text="Sync only after removing those notes")
        with self.assertRaisesRegex(CheckError, "limit reached"):
            self.add("eight", follow_up="Important")
        self.add("seven")  # Re-reading the same definition consumes no additional slot.
        self.call("note", note_id="next", kind="question", summary="Unresolved failure mode")
        recap = self.call("recap")["recap"]
        self.assertEqual((recap["decisions_asked"], recap["remaining"]), (7, 0))
        self.assertEqual(recap["open_items"][0]["when"], "next_session")

    def test_proposal_retains_distinct_options_without_private_history(self):
        # [utest->req~ib-discovery-rationale~1]
        # [utest->req~ib-discovery-records~1]
        # [utest->req~ib-discovery-open-items~1]
        self.add()
        self.answer(choice="local", rejected={"copy": None}, text="private raw reply")
        self.call(
            "note",
            note_id="outage",
            kind="question",
            summary="Offline access?",
            requirement="req~resume~1",
        )
        self.call("note", note_id="idea", kind="opportunity", summary="Tablet support")
        proposal = self.draft()
        self.assertEqual(proposal["requirement_links"], {"privacy": {"req~resume~1": "docs.md"}})
        spec, record = proposal["changes"]
        self.assertNotIn("Tablet support", spec["after"])
        md = record["after"]
        for expected in (
            "Explicitly rejected: Upload transcript",
            "Considered, unselected: Carry notes",
            "## Open questions",
            "Offline access?",
            "## Deferred opportunities",
            "Tablet support",
        ):
            self.assertIn(expected, md)
        for private in (
            "private-actor",
            "private raw reply",
            "Copy notes",
            "Reason:",
            "unselected: Defer",
        ):
            self.assertNotIn(private, md)
        self.assertIn("[`req~resume~1`](../docs.md)", md)
        subprocess.run(
            ["git", "apply", "--check", "-"],
            cwd=self.repo,
            input=proposal["patch"],
            text=True,
            check=True,
        )
        self.assertTrue(proposal["review_required"])
        self.assertFalse((self.repo / self.record).exists())
        self.assertIn("Existing rules.", self.spec.read_text())
        self.call("resolve_note", note_id="idea", resolution="Tracked in a later review")
        self.assertNotIn("Tablet support", self.draft()["patch"])
        self.assertIn("Tablet support", self.call("recap")["session"]["proposals"][0]["patch"])

    def test_deferred_decision_carries_forward_without_copying_the_answer(self):
        # [utest->req~ib-discovery-open-items~1]
        self.add()
        self.answer(choice="local")
        self.add("later")
        with self.assertRaises(CheckError):
            self.answer("later", choice="skip", disposition="answer")
        self.answer("later", choice="skip", text="personal reason to defer")
        proposal = self.draft()
        self.assertEqual(proposal["open_items"][0]["when"], "next_session")
        self.assertIn("later [deferred] — How can I resume?", proposal["changes"][1]["after"])
        self.assertNotIn("personal reason", proposal["patch"])
        self.assertNotIn("How can I resume?", proposal["changes"][0]["after"])
        self.answer("later", choice="notes")
        self.assertFalse(self.draft()["open_items"])

    def test_combined_choice_keeps_the_exclusion_distinct(self):
        # [utest->req~ib-discovery-records~1]
        self.add()
        combined = dict(text="Stay local and carry notes", includes=["local", "notes"])
        with self.assertRaises(CheckError):
            self.answer(**combined, rejected={"notes": None})
        self.answer(**combined, rejected={"copy": None})
        record = self.draft(summary="Stay local and carry notes.")["changes"][1]["after"]
        self.assertIn("Stay local and carry notes.", record)
        self.assertIn("Explicitly rejected: Upload transcript", record)
        self.assertNotIn("unselected", record)
        self.assertNotIn("Copy notes", record)

    def test_unknown_or_conflicting_record_data_is_not_invented(self):
        # [utest->req~ib-discovery-records~1]
        # [utest->req~ib-discovery-rationale~1]
        self.add()
        for invalid in ["local", "skip", "missing"]:
            with self.assertRaises(CheckError):
                self.answer(choice="local", rejected={invalid: None})
        self.answer(choice="local", rationale="Fewer interruptions", rejected={"copy": "Privacy"})
        self.assertIn("Reason: Fewer interruptions", self.draft()["patch"])
        for entry in ({"merge": {"copy": "local"}}, {"requirements": ["req~missing~1"]}):
            with self.assertRaises(CheckError):
                self.draft(**entry)
        self.assertEqual(len(self.call("recap")["session"]["proposals"]), 1)

    def test_reconsideration_records_impact_without_overturning_rejection(self):
        # [utest->req~ib-discovery-reconsider~1]
        self.add()
        self.answer(
            choice="local", rejected={"copy": None, "brief": "No export"}, rationale="Simple"
        )

        def change(key, option, material):
            return self.call(
                "note",
                note_id=key,
                decision_id="privacy",
                alternative_id=option,
                material=material,
                change="A portable export is now available.",
                impact="A lost device no longer prevents resuming.",
            )

        with self.assertRaisesRegex(CheckError, "explicitly rejected"):
            change("invalid", "notes", True)
        change("known", "brief", False)
        recap = change("unknown", "copy", True)["recap"]
        known, unknown = recap["open_items"]
        self.assertEqual([known["when"], unknown["when"]], ["recap", "now"])
        self.assertEqual(known["original_reason"], "No export")
        self.assertIsNone(unknown["original_reason"])
        for fragment in ("Original reason unknown", unknown["change"], unknown["impact"]):
            self.assertIn(fragment, unknown["summary"])
        self.assertEqual(recap["decisions"][0]["status"], "settled")
        self.spec.write_text("Updated practice")
        self.assertEqual(self.call("recap")["recap"]["open_items"][0]["when"], "reconcile")
