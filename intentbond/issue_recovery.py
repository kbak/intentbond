"""Prepare and check one source-cited proposal in an isolated Python checkout."""

import os
import re
import tempfile
from pathlib import Path

from .common import CheckError, read_json, relative_path, write_json
from .config import DEFAULT_SCOPE_PATH, LEGACY_SCOPE_PATH, validate_scope
from .recovery import annotation_changes_only, check_recovery, commit, prepare
from .snapshot import snapshot, source_path


def anchor(value):
    name, sep, line = value.rpartition(":")
    if not sep or not line.isascii() or not line.isdecimal() or int(line) < 1:
        raise CheckError(f"Expected a path and positive source line: {value}")
    return relative_path(name), int(line)


# [impl->req~ib-issue-recovery~1]
def prepare_issue(repo, out, slug, claim, implementation, test, command, jar, java):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise CheckError("Use a lowercase requirement name with optional hyphens")
    if not claim.strip() or len(claim.splitlines()) != 1:
        raise CheckError("Supply one nonempty line describing the existing behavior")
    impl_name, impl_line = anchor(implementation)
    test_name, test_line = anchor(test)
    if impl_name == test_name or any(not n.endswith(".py") for n in (impl_name, test_name)):
        raise CheckError("Select declarations in distinct Python implementation and test files")
    spec = "intentbond-issue.md"
    req = f"req~{slug}~1"
    scope = {
        "schema_version": 1,
        "name": slug,
        "inputs": [spec, impl_name, test_name],
        "specification_paths": [spec],
        "test_paths": [test_name],
        "required_coverage": {"req": ["impl", "utest"]},
        "tests": {"format": "command", "command": command, "timeout_seconds": 120},
    }
    validate_scope(scope)
    record = prepare(repo, "HEAD", [impl_name, test_name], out, isolated=True)
    draft = Path(record["workspace"])
    for name in (spec, DEFAULT_SCOPE_PATH, LEGACY_SCOPE_PATH):
        if os.path.lexists(source_path(draft, name)):
            raise CheckError(f"Existing {name}; use the project's baseline or full recovery")
    sources = []
    edits = []
    for name, line, role, tag in (
        (impl_name, impl_line, "implementation", "impl"),
        (test_name, test_line, "test", "utest"),
    ):
        path = source_path(draft, name)
        if path.is_symlink() or not path.is_file():
            raise CheckError(f"Select an original regular file: {name}")
        before = path.read_bytes()
        lines = before.splitlines(keepends=True)
        if line > len(lines):
            raise CheckError(f"Line outside {name}: {line}")
        quote = lines[line - 1].decode("utf-8").rstrip("\r\n")
        match = re.match(r"^([ \t]*)(?:async def|def|class)\s+\w+", quote)
        if not match:
            raise CheckError(f"Select a Python def or class declaration at {name}:{line}")
        newline = b"\r\n" if lines[line - 1].endswith(b"\r\n") else b"\n"
        lines.insert(line - 1, f"{match[1]}# [{tag}->{req}]".encode() + newline)
        after = b"".join(lines)
        if not annotation_changes_only(name, before, after):
            raise CheckError(f"Line is not a safe annotation location: {name}:{line}")
        edits.append((path, after))
        sources.append(
            {"path": name, "start_line": line, "end_line": line, "quote": quote, "role": role}
        )
    for path, after in edits:
        path.write_bytes(after)
    (draft / spec).write_text(
        f"# Scoped requirement\n\n`{req}`\n\n{claim.strip()}\n\nNeeds: impl, utest\n"
        "\nOrigin: inferred from existing implementation and tests. Review pending.\n",
        encoding="utf-8",
    )
    scope_path = draft / DEFAULT_SCOPE_PATH
    scope_path.parent.mkdir(exist_ok=True)
    write_json(scope_path, scope)
    claims = read_json(out / "claims.json")
    claims["items"].append({"id": req, "origin": "inferred", "notes": claim, "sources": sources})
    write_json(out / "claims.json", claims)
    result = check_recovery(out, None, None, jar, java)
    receipt = {
        "status": result["status"],
        "diagnostics": result["diagnostics"],
        "draft": str(draft),
        "review": str(Path(result["output"]) / result["summary"]),
    }
    if result["proposal_checks"] == "passed" and result["status"] == "review_required":
        checkpoint = commit(draft, "Proposed issue baseline (review pending)")
        with tempfile.TemporaryDirectory(prefix="ib-issue-checkpoint-") as tmp:
            if (
                snapshot(draft, checkpoint, Path(tmp) / "source").sha256
                != result["candidate"]["sha256"]
            ):
                raise CheckError("Checkpoint differs from the validated draft")
        receipt["checkpoint"] = checkpoint
    write_json(out / "issue-result.json", receipt)
    return receipt
