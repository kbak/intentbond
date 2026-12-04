"""Recovery permits Lean coverage comments while preserving executable source."""

import unittest
from pathlib import Path

from test_recovery import RecoveryFixture

from intentbond.common import read_json, write_json
from intentbond.oft import import_items
from intentbond.recovery import annotation_changes_only

TAG = "-- [proof->req~example~1]"
SOURCE = "theorem identity (p : Prop) (h : p) : p := by\n  exact h\n"


class LeanRecoveryAnnotationTests(unittest.TestCase):
    def test_standalone_proof_annotations_can_be_added_and_removed(self):
        # [utest->req~ib-recovery-edits~1]
        for newline in ("\n", "\r\n", "\r"):
            before = SOURCE.replace("\n", newline).encode()
            for annotated in (
                TAG + "\n" + SOURCE,
                SOURCE.replace("  exact h", "  " + TAG + "\n  exact h"),
                SOURCE + TAG,
            ):
                with self.subTest(newline=newline, annotated=annotated):
                    after = annotated.replace("\n", newline).encode()
                    self.assertTrue(annotation_changes_only("Example.lean", before, after))
                    self.assertTrue(annotation_changes_only("Example.lean", after, before))

    def test_theorem_statements_and_proof_bodies_cannot_change(self):
        # [utest->req~ib-recovery-edits~1]
        for changed in (
            SOURCE.replace(": p :=", ": True :="),
            SOURCE.replace("exact h", "sorry"),
            SOURCE.replace("  exact h", "    exact h"),
        ):
            with self.subTest(changed=changed):
                self.assertFalse(
                    annotation_changes_only(
                        "Example.lean", SOURCE.encode(), (TAG + "\n" + changed).encode()
                    )
                )

    def test_annotation_text_inside_literals_cannot_change(self):
        # [utest->req~ib-recovery-edits~1]
        for opening, closing in (
            ('"', '"'),
            ('r##"', '"##'),
            ('s!"', '"'),
            ('m!"', '"'),
            ('f!"', '"'),
            ("«", "»"),
        ):
            for newline in ("\n", "\r\n", "\r"):
                with self.subTest(opening=opening, newline=newline):
                    before = f"def text := {opening}\n{closing}\n".replace("\n", newline).encode()
                    after = f"def text := {opening}\n{TAG}\n{closing}\n".replace(
                        "\n", newline
                    ).encode()
                    self.assertFalse(annotation_changes_only("Example.lean", before, after))
                    self.assertFalse(annotation_changes_only("Example.lean", after, before))
                    self.assertFalse(
                        annotation_changes_only("Example.lean", after, after.replace(b"~1", b"~2"))
                    )

    def test_malformed_lexical_boundaries_cannot_hide_annotations(self):
        # [utest->req~ib-recovery-edits~1]
        for source in (b'def text := "\n', b"/- open\n", b"\xff\n"):
            with self.subTest(source=source):
                annotated = TAG.encode() + b"\n" + source
                self.assertFalse(annotation_changes_only("Example.lean", source, annotated))
                self.assertFalse(annotation_changes_only("Example.lean", annotated, source))


class LeanRecoveryTests(RecoveryFixture):
    def test_recovery_imports_added_proof_annotation(self):
        source = "theorem timeout_seconds : 30 * 60 = 1800 := by\n  rfl\n"
        (self.repo / "Timeout.lean").write_text(source)
        self.commit()
        self.draft()
        workspace = Path(self.record["workspace"])
        requirements = workspace / "requirements.md"
        requirements.write_text(
            requirements.read_text().replace("Needs: impl, utest", "Needs: impl, proof, utest")
        )
        scope_path = workspace / ".intentbond/scope.json"
        scope = read_json(scope_path)
        scope["inputs"].append("Timeout.lean")
        write_json(scope_path, scope)
        annotation = "-- [proof->req~session-expiration~1]\n"
        (workspace / "Timeout.lean").write_text(annotation + source)

        result = self.run_check()

        # [utest->req~ib-recovery-edits~1]
        self.assertEqual(result["status"], "review_required", result)
        self.assertEqual(result["proposal_checks"], "passed")
        items = import_items(self.out / "check/candidate-items.xml", workspace)
        proofs = [item for item in items if item["type"] == "proof"]
        self.assertEqual([(item["path"], item["line"]) for item in proofs], [("Timeout.lean", 1)])
        self.assertEqual((self.bundle / "source/Timeout.lean").read_text(), source)


class InPlaceLeanRecoveryTests(LeanRecoveryTests):
    isolated = False
