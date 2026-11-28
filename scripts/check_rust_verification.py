"""Qualify the formal verification example using native Cargo and Verus results."""

import argparse
import json
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from intentbond.oft import default_jar
from intentbond.runner import check, verify

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "rust-verification"
PROOF = "proof~cursor-admission~1"
BOUNDARIES = "utest~cursor-boundaries~1"
CALLER = "utest~page-filter~1"


# [utest->req~ib-verus-evidence~1]
def qualify(out):
    out.mkdir(parents=True, exist_ok=False)
    repo = out / "project"
    shutil.copytree(EXAMPLE, repo)
    git = ["git", "-C", str(repo)]
    subprocess.run([*git, "init", "-qb", "main"], check=True)
    subprocess.run([*git, "add", "."], check=True)
    subprocess.run(
        [
            *git,
            "-c",
            "user.name=Example",
            "-c",
            "user.email=example@example.invalid",
            "commit",
            "-qm",
            "Adopt cursor requirements and verification policy",
        ],
        check=True,
    )
    base = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    outcomes = []

    def run(label, expected, statuses):
        evidence = out / label
        result = check(repo, None, base, "worktree", evidence, default_jar())
        assert result["status"] == expected, result
        links = {
            item["id"]: item["status"] for item in result["tests"]["execution_links"]["artifacts"]
        }
        for identity, status in statuses.items():
            assert links.get(identity) == status, (identity, links)
        # Require successful test discovery and verification analysis. Syntax errors,
        # crashes and unrelated runner failures cannot stand in for the intended fault.
        native = json.loads((evidence / "verus-2.json").read_text())
        summary = native["verification-results"]
        assert summary["encountered-vir-error"] is False, native
        assert summary["verified"] + summary["errors"] > 0, native
        cargo = ET.parse(evidence / "tests-1.xml")
        assert len(cargo.findall(".//testcase")) == 2
        assert not cargo.findall(".//testcase/error")
        for failure in cargo.findall(".//testcase/failure"):
            assert "assertion" in (failure.text or ""), ET.tostring(failure)
        if statuses.get(PROOF) == "failed":
            assert "postcondition not satisfied" in (evidence / "tests.log").read_text()
        if expected == "passed":
            verify(repo, None, base, "worktree", evidence / "evidence.json")
        outcomes.append({"case": label, "status": result["status"], "obligations": links})
        print(f"{label}: {result['status']}", flush=True)

    passing = {PROOF: "passed", BOUNDARIES: "passed", CALLER: "passed"}
    run("passing", "passed", passing)
    source = repo / "src/cursor.rs"
    original = source.read_text()
    assert original.count("cursor < row_id") == 1
    try:
        source.write_text(original.replace("cursor < row_id", "cursor <= row_id"))
        run(
            "inclusive-cursor",
            "rejected",
            {PROOF: "failed", BOUNDARIES: "failed", CALLER: "failed"},
        )
    finally:
        source.write_text(original)

    caller = repo / "src/lib.rs"
    original_caller = caller.read_text()
    call = "| cursor::admitted("
    assert original_caller.count(call) == 1
    try:
        caller.write_text(original_caller.replace(call, "| !cursor::admitted("))
        run(
            "inverted-caller", "rejected", {PROOF: "passed", BOUNDARIES: "passed", CALLER: "failed"}
        )
    finally:
        caller.write_text(original_caller)

    binding = "// [proof~cursor-admission~1->req~cursor-admission~1] ib-verus cursor::admitted\n"
    assert original.count(binding) == 1
    try:
        source.write_text(original.replace(binding, ""))
        run(
            "missing-proof-binding",
            "rejected",
            {PROOF: None, BOUNDARIES: "passed", CALLER: "passed"},
        )
    finally:
        source.write_text(original)
    run("restored", "passed", passing)
    (out / "summary.json").write_text(json.dumps(outcomes, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    qualify(parser.parse_args().out.resolve())
