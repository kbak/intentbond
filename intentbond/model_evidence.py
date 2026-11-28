"""Evidence and JUnit for model checks, implementation replay and mutation checks."""

import json
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from .common import digest, write_json


def finalize_model_check(root, captured, out, result, write_junit):
    """Recheck both input copies before writing the reports and hashing the artifacts."""
    changed = []
    for name, sha in result["inputs"].items():
        try:
            if (
                digest((root / name).read_bytes()) != sha
                or digest((captured / name).read_bytes()) != sha
            ):
                changed.append(name)
        except OSError:
            changed.append(name)
    if changed:
        for case in result["commands"]:
            case.update(
                status="error", outcome="error", error=f"Inputs changed during checking: {changed}"
            )
    statuses = {case["status"] for case in result["commands"]}
    if "error" in statuses:
        result["status"] = "error"
    elif "failed" in statuses:
        result["status"] = "failed"
    else:
        result["status"] = "passed"
    write_junit(result, out / "junit.xml")
    result["artifacts"] = {
        str(p.relative_to(out)): digest(p.read_bytes())
        for p in sorted(out.rglob("*"))
        if p.is_file()
    }
    write_json(out / "result.json", result)
    return result


class ReplayEvidence:
    """Record actual actions; preserve failures even when the pipeline raises."""

    def __init__(self, directory, name="model-replay"):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=False)
        self.name = name
        self.metadata = {}
        self.cases = []

    def __enter__(self):
        return self

    def record(self, name, action, artifact_id=None):
        case = {"name": name, "properties": dict(self.metadata)}
        if artifact_id:
            case["properties"]["oft_id"] = artifact_id
        start = time.monotonic()
        try:
            result = action()
            case["output"] = json.loads(json.dumps(result, default=str))
            return result
        except Exception as exc:
            case["error"] = str(exc)
            raise
        finally:
            case["seconds"] = time.monotonic() - start
            self.cases.append(case)
            self.write()

    def write(self):
        write_json(self.directory / "result.json", {"name": self.name, "cases": self.cases})
        suite = ET.Element(
            "testsuite",
            name=self.name,
            tests=str(len(self.cases)),
            failures="0",
            errors=str(sum("error" in c for c in self.cases)),
            skipped="0",
        )
        for case in self.cases:
            item = ET.SubElement(
                suite, "testcase", classname=self.name, name=case["name"], time=str(case["seconds"])
            )
            properties = ET.SubElement(item, "properties")
            for key, value in case["properties"].items():
                ET.SubElement(properties, "property", name=key, value=str(value))
            if "error" in case:
                ET.SubElement(item, "error", message="Replay execution failed").text = json.dumps(
                    case["error"]
                )
            ET.SubElement(item, "system-out").text = json.dumps(case, sort_keys=True)
        ET.indent(suite)
        ET.ElementTree(suite).write(
            self.directory / "junit.xml", encoding="utf-8", xml_declaration=True
        )

    def __exit__(self, kind, error, traceback):
        if error is not None and not any("error" in case for case in self.cases):
            self.cases.append(
                {
                    "name": "pipeline",
                    "properties": dict(self.metadata),
                    "seconds": 0,
                    "error": str(error),
                }
            )
        self.write()
        return False
