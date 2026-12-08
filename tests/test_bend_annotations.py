"""Bend lexical boundaries and actual OFT imports without a Bend runtime."""

from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from test_workflow import WorkflowFixture

from intentbond.bend_comments import comment_lines
from intentbond.common import CheckError
from intentbond.oft import annotation_diagnostics, import_items

TAG = "[impl->req~session-expiration~1]"
FAKE = "[impl->req~not-a-requirement~1]"


class BendCommentTests(TestCase):
    def test_strings_characters_escapes_and_multiline_strings(self):
        source = (
            f'def text() -> String:\n  "# {FAKE} \\" still quoted\\"\n# {FAKE}"\n'
            "def hash() -> Char:\n  '#'\n"
            "def quote() -> Char:\n  '\\''\n"
            "def slash() -> Char:\n  '\\\\'\n"
            "def unicode() -> Char:\n  '\\u{1F600}'\n"
            f"# {TAG}\n"
            f"def n() -> Nat: 0n # {TAG}\n"
        )
        view, comments = comment_lines(source.encode(), "main.bend")
        # [utest->req~ib-bend-annotations~1]
        self.assertNotIn(FAKE.encode(), view)
        self.assertEqual(view.count(TAG.encode()), 2)
        self.assertEqual(comments, {12, 13})
        self.assertEqual(view.count(b"\n"), source.count("\n"))

    def test_newlines_unicode_and_comment_quotes(self):
        source = f'# " an unclosed quote is a comment\r\n# λ {TAG}\r\n'
        view, comments = comment_lines(source.encode(), "main.bend")
        # [utest->req~ib-bend-annotations~1]
        self.assertEqual(comments, {1, 2})
        self.assertIn(TAG.encode(), view.split(b"\n")[1])
        self.assertEqual(view.count(b"\n"), 2)

    def test_unterminated_boundaries_and_encoding_fail(self):
        # [utest->req~ib-bend-annotations~1]
        for text in ('"open', "'x", '"escaped\\"', "'\\"):
            with self.subTest(text=text), self.assertRaisesRegex(CheckError, "broken.bend:2"):
                comment_lines(("\n" + text).encode(), "broken.bend")
        with self.assertRaisesRegex(CheckError, "broken.bend"):
            comment_lines(b"\xff", "broken.bend")


class BendImportTests(WorkflowFixture):
    def bend_source(self, source):
        path = self.repo / "source with spaces.bend"
        path.write_text(source)
        self.configure(lambda scope: scope["inputs"].append(path.name))
        self.commit()
        self.base = self.git("rev-parse", "HEAD").strip()
        return path

    def test_real_oft_preserves_paths_lines_and_source(self):
        self.replace("requirements.md", "Needs: impl, utest", "Needs: impl, proof, utest")
        source = f'def text() -> String: "# {FAKE}"\n# {TAG}\n# [proof->req~session-expiration~1]\n'
        path = self.bend_source(source)
        result = self.run_check()
        # [utest->req~ib-bend-annotations~1]
        self.assertEqual(result["status"], "passed", result)
        items = import_items(self.out / "candidate-items.xml", self.repo)
        actual = [(i["type"], i["line"]) for i in items if i["path"] == path.name]
        self.assertCountEqual(actual, [("impl", 2), ("proof", 3)])
        self.assertEqual(path.read_text(), source)
        self.assertEqual(
            (self.out / "base-items.xml").read_bytes(),
            (self.out / "candidate-items.xml").read_bytes(),
        )

    def test_missing_stale_and_removed_sole_coverage_fail(self):
        self.replace("session.py", "# " + TAG, "# Covered by Bend.")
        path = self.bend_source("# " + TAG + "\n")
        # [utest->req~ib-bend-annotations~1]
        self.assertEqual(self.run_check()["status"], "passed")
        for tag in (FAKE, TAG.replace("~1]", "~2]"), "removed"):
            path.write_text("# " + tag + "\n")
            result = self.run_check()
            self.assertEqual(result["status"], "rejected", result)
            self.assertNotEqual(result["trace"]["candidate"]["status"], "passed")

    def test_ignored_named_inline_tags_are_diagnosed(self):
        path = self.bend_source(f'def text() -> String: "{FAKE}"\n0n # {TAG}\n')
        snap = SimpleNamespace(root=self.repo, manifest=[{"path": path.name}])
        # [utest->req~ib-bend-annotations~1]
        self.assertEqual(annotation_diagnostics(snap, ["."], []), [f"{path.name}:2"])
        self.assertEqual(
            annotation_diagnostics(snap, ["."], [{"path": path.name, "line": 2, "type": "impl"}]),
            [],
        )
        with patch("intentbond.oft.import_items", return_value=[]):
            result = self.run_check()
        self.assert_problem(result, "OFT ignored standalone coverage comments")
        self.assertEqual(result["tests"]["status"], "not_run")
        path.write_text("# [impl~bend-session~1->req~session-expiration~1]\n")
        self.assertEqual(self.run_check()["status"], "passed")
        self.assertTrue(
            any(
                i["id"] == "impl~bend-session~1"
                for i in import_items(self.out / "candidate-items.xml", self.repo)
            )
        )

    def test_exclusions_and_symlinks_do_not_duplicate_tags(self):
        path = self.bend_source("# " + FAKE + "\n")
        self.configure(lambda scope: scope.update(trace_exclude=[path.name]))
        # [utest->req~ib-bend-annotations~1]
        self.assertEqual(self.run_check()["status"], "passed")
        self.assertFalse(
            any(
                Path(i["path"]).suffix == ".bend"
                for i in import_items(self.out / "candidate-items.xml", self.repo)
            )
        )

    def test_explicit_symlink_source_is_rejected(self):
        path = self.bend_source("# " + TAG + "\n")
        (self.repo / "alias.bend").symlink_to(path.name)
        self.commit()
        self.base = self.git("rev-parse", "HEAD").strip()
        self.configure(lambda scope: scope["inputs"].append("alias.bend"))
        # [utest->req~ib-bend-annotations~1]
        self.assert_problem(self.run_check(), "select the actual source path")
