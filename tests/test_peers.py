"""Read-only Python AST structural-peer inspection cues and boundary protections."""

from __future__ import annotations

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from intentbond.cli import main
from intentbond.common import CheckError
from intentbond.peers import analyze_peers, render_peers


def _snapshot_tree(root: Path) -> dict[str, bytes]:
    state: dict[str, bytes] = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            state[rel] = os.readlink(path).encode("utf-8")
        elif path.is_file():
            state[rel] = path.read_bytes()
    return state


class PeerInspectionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, rel: str, content: str | bytes) -> Path:
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return path

    def run_cli(self, *args: str) -> tuple[int, str, str]:
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(list(args))
        return code, out.getvalue(), err.getvalue()

    # [utest->req~ib-python-peer-inspection~1]
    def test_dispatch_slot_and_one_hop_delegate_asymmetry(self):
        self.write(
            "matrices/base.py",
            """
def _rref(mat):
    _validate_domain(mat)
    return mat

class DenseMatrix:
    def rref(self):
        return _rref(self)

class DomainMatrix:
    def rref(self):
        _validate_domain(self)
        return self
""",
        )
        self.write(
            "matrices/sparse.py",
            """
class SparseMatrix:
    def rref(self):
        return self
""",
        )
        report = analyze_peers(self.repo, ["matrices"], focus=["SparseMatrix.rref"])
        self.assertEqual(report["schema_version"], 1)
        self.assertEqual(report["files_analyzed"], ["matrices/base.py", "matrices/sparse.py"])
        self.assertEqual(report["unparsed_files"], [])
        self.assertEqual(report["unmatched_focus"], [])

        slot_groups = [
            g for g in report["peer_groups"] if g["basis"] == "dispatch_slot_method_peers"
        ]
        self.assertEqual(len(slot_groups), 1)
        group = slot_groups[0]
        self.assertEqual(group["root"], "*.rref")
        roles = {p["name"]: p["role"] for p in group["peers"]}
        self.assertEqual(
            roles,
            {
                "DenseMatrix.rref": "peer",
                "DomainMatrix.rref": "peer",
                "SparseMatrix.rref": "peer",
                "_rref": "delegate",
            },
        )
        by_feat = {a["feature"]: a for a in group["sibling_asymmetry"]}
        self.assertIn("_validate_domain()", by_feat)
        self.assertEqual(
            by_feat["_validate_domain()"]["present_in"], ["DomainMatrix.rref", "_rref"]
        )
        self.assertEqual(
            by_feat["_validate_domain()"]["absent_in"],
            ["DenseMatrix.rref", "SparseMatrix.rref"],
        )

    # [utest->req~ib-python-peer-inspection~1]
    def test_dispatch_family_prefix_handlers(self):
        self.write(
            "printer.py",
            """
class Printer:
    def _print_Add(self, expr):
        return self._wrap(expr)

    def _print_Mul(self, expr):
        return self._wrap(expr)

    def _print_Symbol(self, expr):
        return self._wrap(expr)

    def _print_Pow(self, expr):
        return expr
""",
        )
        report = analyze_peers(self.repo, ["printer.py"], focus=["_print_Pow"])
        families = [g for g in report["peer_groups"] if g["basis"] == "dispatch_family_peers"]
        self.assertEqual(len(families), 1)
        group = families[0]
        self.assertEqual(group["root"], "printer.py:Printer :: _print_*")
        self.assertEqual(group["total_family_size"], 4)
        self.assertEqual(group["sibling_asymmetry"][0]["feature"], "self._wrap()")
        self.assertEqual(group["sibling_asymmetry"][0]["absent_in"], ["Printer._print_Pow"])

    # [utest->req~ib-python-peer-inspection~1]
    def test_sibling_subclass_init_class_attributes_and_minority_ranking(self):
        self.write(
            "codeprinters.py",
            """
class CPrinter(CodePrinter):
    reserved_words = {"for", "if"}
    def __init__(self):
        self.mode = "c"

class RustPrinter(CodePrinter):
    reserved_words = {"fn", "let"}
    def __init__(self):
        self.mode = "rs"

class GoPrinter(CodePrinter):
    reserved_words = {"func"}
    def __init__(self):
        self.mode = "go"

class PythonPrinter(CodePrinter):
    type_aliases: dict = {}
    def __init__(self):
        self.mode = "py"
""",
        )
        report = analyze_peers(self.repo, ["codeprinters.py"], focus=["PythonPrinter"])
        sub_groups = [g for g in report["peer_groups"] if g["basis"] == "sibling_subclass_peers"]
        self.assertEqual(len(sub_groups), 1)
        self.assertEqual(sub_groups[0]["root"], "subclasses(CodePrinter).__init__")
        asym = sub_groups[0]["sibling_asymmetry"]
        self.assertGreaterEqual(len(asym), 2)
        self.assertEqual(asym[0]["feature"], "self.reserved_words")
        self.assertEqual(asym[0]["absent_in"], ["PythonPrinter.__init__"])
        self.assertEqual(asym[1]["feature"], "self.type_aliases")
        self.assertEqual(asym[1]["present_in"], ["PythonPrinter.__init__"])

    # [utest->req~ib-python-peer-inspection~1]
    def test_field_family_callers_of_and_jaccard_deduplication(self):
        self.write(
            "service.py",
            """
class Session:
    def open(self):
        acquire(self)
        self._audit()
        self.state = "open"

    def renew(self):
        acquire(self)
        self._audit()
        self.state = "renewed"

    def close(self):
        acquire(self)
        self.state = "closed"

    def inspect(self):
        return self.state
""",
        )
        report = analyze_peers(self.repo, ["service.py"], focus=["Session.close"])
        bases = {g["basis"]: g for g in report["peer_groups"]}
        self.assertIn("callers_of", bases)
        self.assertIn("field_family", bases)
        callers = bases["callers_of"]
        self.assertEqual(callers["root"], "acquire")
        # Root feature itself is excluded from its own asymmetry list.
        caller_feats = [a["feature"] for a in callers["sibling_asymmetry"]]
        self.assertNotIn("acquire()", caller_feats)
        self.assertEqual(caller_feats[0], "self._audit()")
        self.assertEqual(callers["sibling_asymmetry"][0]["absent_in"], ["Session.close"])

        # Add a duplicate-set helper call: Jaccard == 1.0 must deduplicate it against acquire.
        self.write(
            "dup.py",
            """
def f1():
    step_a()
    step_b()

def f2():
    step_a()
    step_b()
""",
        )
        dup_report = analyze_peers(self.repo, ["dup.py"], focus=["f1"])
        caller_groups = [g for g in dup_report["peer_groups"] if g["basis"] == "callers_of"]
        self.assertEqual(len(caller_groups), 1)

    # [utest->req~ib-python-peer-inspection~1]
    def test_unfocused_scan_disambiguates_duplicate_qualnames_and_reports_unmatched_focus(self):
        self.write(
            "a.py",
            """
class Handler:
    def run(self):
        check_auth()
        return 1
""",
        )
        self.write(
            "b.py",
            """
class Handler:
    def run(self):
        return 2
""",
        )
        report = analyze_peers(self.repo)
        self.assertEqual(report["inputs"], ["."])
        self.assertEqual(report["focus_symbols"], [])
        self.assertEqual(report["unmatched_focus"], [])
        self.assertEqual(len(report["peer_groups"]), 1)
        group = report["peer_groups"][0]
        self.assertEqual(
            [p["name"] for p in group["peers"]], ["a.py:Handler.run", "b.py:Handler.run"]
        )
        self.assertEqual(group["sibling_asymmetry"][0]["present_in"], ["a.py:Handler.run"])
        self.assertEqual(group["sibling_asymmetry"][0]["absent_in"], ["b.py:Handler.run"])

        typo = analyze_peers(self.repo, ["a.py", "b.py"], focus=["Handler.run", "MissingSymbol"])
        self.assertEqual(typo["unmatched_focus"], ["MissingSymbol"])
        self.assertIn("Unmatched focus symbols: MissingSymbol", render_peers(typo))

    # [utest->req~ib-python-peer-inspection~1]
    def test_directory_walk_skips_ignored_dirs_non_python_and_symlinks(self):
        outside = self.root / "outside.py"
        outside.write_text(
            "class Outside:\n    def run(self):\n        secret()\n", encoding="utf-8"
        )
        outside_dir = self.root / "outside_dir"
        outside_dir.mkdir()
        (outside_dir / "leak.py").write_text("def leak():\n    pass\n", encoding="utf-8")

        self.write("pkg/a.py", "class A:\n    def run(self):\n        guard()\n")
        self.write("pkg/b.py", "class B:\n    def run(self):\n        return 1\n")
        self.write("pkg/notes.md", "# docs\n")
        self.write("pkg/native.c", "int main(void) { return 0; }\n")
        for ignored in (
            ".git/ignored.py",
            ".intentbond/ignored.py",
            "__pycache__/ignored.py",
            ".venv/ignored.py",
            "venv/ignored.py",
            "build/ignored.py",
            "dist/ignored.py",
            "demo.egg-info/ignored.py",
        ):
            self.write(ignored, "class Ignored:\n    def run(self):\n        pass\n")
        (self.repo / "pkg/link_file.py").symlink_to(outside)
        (self.repo / "pkg/link_dir").symlink_to(outside_dir)

        report = analyze_peers(self.repo)
        self.assertEqual(report["files_analyzed"], ["pkg/a.py", "pkg/b.py"])
        peer_names = [p["name"] for g in report["peer_groups"] for p in g["peers"]]
        self.assertNotIn("Outside.run", peer_names)
        self.assertNotIn("Ignored.run", peer_names)

    # [utest->req~ib-python-peer-inspection~1]
    def test_syntax_and_utf8_errors_recorded_or_rejected_when_all_fail(self):
        self.write("good_a.py", "class A:\n    def f(self):\n        guard()\n")
        self.write("good_b.py", "class B:\n    def f(self):\n        return 0\n")
        self.write("broken_syntax.py", "def bad(:\n    pass\n")
        self.write("broken_utf8.py", b"\xff\xfe\x00invalid")

        report = analyze_peers(self.repo)
        self.assertEqual(report["files_analyzed"], ["good_a.py", "good_b.py"])
        unparsed = {item["path"]: item["error"] for item in report["unparsed_files"]}
        self.assertIn("broken_syntax.py", unparsed)
        self.assertIn("SyntaxError", unparsed["broken_syntax.py"])
        self.assertIn("broken_utf8.py", unparsed)
        self.assertIn("Invalid UTF-8", unparsed["broken_utf8.py"])
        rendered = render_peers(report)
        self.assertIn("Unparsed files: 2", rendered)
        self.assertIn("broken_syntax.py", rendered)

        with self.assertRaisesRegex(CheckError, "could be parsed"):
            analyze_peers(self.repo, ["broken_syntax.py", "broken_utf8.py"])

    # [utest->req~ib-python-peer-inspection~1]
    def test_boundary_rejections_and_invalid_inputs(self):
        outside = self.root / "outside.py"
        outside.write_text("def ext():\n    pass\n", encoding="utf-8")
        self.write("pkg/ok.py", "def ok():\n    pass\n")
        self.write("pkg/readme.md", "text\n")
        self.write("docs_only/file.c", "int x = 1;\n")
        (self.repo / "link.py").symlink_to(outside)
        (self.repo / "link_parent").symlink_to(self.repo / "pkg")

        bad_calls = [
            (["../outside.py"], None, 14),
            ([str(outside)], None, 14),
            ([".git/config"], None, 14),
            (["./pkg/ok.py"], None, 14),
            (["missing.py"], None, 14),
            (["pkg/readme.md"], None, 14),
            (["docs_only"], None, 14),
            (["link.py"], None, 14),
            (["link_parent/ok.py"], None, 14),
            (["pkg/ok.py"], [""], 14),
            (["pkg/ok.py"], None, 0),
            (["pkg/ok.py"], None, True),
        ]
        for paths, focus, max_groups in bad_calls:
            with self.subTest(paths=paths, focus=focus, max_groups=max_groups):
                with self.assertRaises(CheckError):
                    analyze_peers(self.repo, paths, focus=focus, max_groups=max_groups)

        with self.assertRaises(CheckError):
            analyze_peers(self.root / "does-not-exist")
        with self.assertRaises(CheckError):
            analyze_peers(self.repo / "pkg/ok.py")

    # [utest->req~ib-python-peer-inspection~1]
    def test_cli_text_compact_json_determinism_and_read_only_no_execution(self):
        sentinel = self.root / "must_not_be_created.txt"
        self.write(
            "handlers.py",
            f"""
from pathlib import Path
Path({str(sentinel)!r}).write_text("side effect")
raise RuntimeError("target code must never execute")

class Router:
    def handle_a(self):
        self._auth()
        self._log()
        self._metric()
        self._audit()

    def handle_b(self):
        self._auth()
        self._log()
        self._metric()

    def handle_c(self):
        self._auth()
        self._log()

    def handle_d(self):
        self._auth()

    def handle_e(self):
        pass

    def handle_f(self):
        pass
""",
        )
        before = _snapshot_tree(self.repo)

        code1, json_out1, err1 = self.run_cli(
            "peers", "--repo", str(self.repo), "handlers.py", "--format", "json"
        )
        code2, json_out2, err2 = self.run_cli(
            "peers", "--repo", str(self.repo), "handlers.py", "--format", "json", "--compact"
        )
        self.assertEqual(code1, 0, err1)
        self.assertEqual(code2, 0, err2)
        self.assertEqual(json_out1, json_out2)
        parsed = json.loads(json_out1)
        self.assertEqual(parsed["schema_version"], 1)
        self.assertEqual(parsed["peer_groups"][0]["basis"], "dispatch_family_peers")
        self.assertEqual(len(parsed["peer_groups"][0]["peers"]), 6)
        self.assertTrue(any("syntactic inspection cue" in line for line in parsed["limitations"]))

        code_lim, json_lim, err_lim = self.run_cli(
            "peers",
            "--repo",
            str(self.repo),
            "handlers.py",
            "--max-groups",
            "1",
            "--format",
            "json",
        )
        self.assertEqual(code_lim, 0, err_lim)
        self.assertEqual(len(json.loads(json_lim)["peer_groups"]), 1)

        code_txt, text_full, err_txt = self.run_cli(
            "peers", "--repo", str(self.repo), "handlers.py"
        )
        code_cmp, text_compact, err_cmp = self.run_cli(
            "peers", "--repo", str(self.repo), "handlers.py", "--compact"
        )
        self.assertEqual(code_txt, 0, err_txt)
        self.assertEqual(code_cmp, 0, err_cmp)
        self.assertIn("Router.handle_f", text_full)
        self.assertIn("(+1 more)", text_compact)
        self.assertIn("more asymmetries", text_compact)
        self.assertIn("read-only and advisory", text_compact)

        # Target code was never executed and repository bytes are completely untouched.
        self.assertFalse(sentinel.exists())
        self.assertEqual(_snapshot_tree(self.repo), before)

        # CLI error returns exit code 2 with diagnostic on stderr.
        code_bad, out_bad, err_bad = self.run_cli("peers", "--repo", str(self.repo), "../escape.py")
        self.assertEqual(code_bad, 2)
        self.assertEqual(out_bad, "")
        self.assertIn("error:", err_bad)


if __name__ == "__main__":
    unittest.main()
