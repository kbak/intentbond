"""Project-facing decision summaries, separate from the private interview log."""

import posixpath
import re
from urllib.parse import quote

from .common import CheckError, relative_path
from .discovery import _section, _status, array, identifier, object_value, text


def _selected(decision):
    return next(a for a in decision["answers"] if a["id"] == decision["answer_id"])


# [impl->req~ib-discovery-reconsider~1]
def _revisit(repo, session, data):
    decision = session["decisions"].get(identifier(data["decision_id"]))
    if decision is None or _status(repo, decision, session["decisions"]) != "settled":
        raise CheckError("Reconsideration requires a current settled decision")
    answer = _selected(decision)
    option = identifier(data["alternative_id"])
    if option not in answer.get("rejected", {}):
        raise CheckError("Only an explicitly rejected option can be reconsidered")
    if not isinstance(data["material"], bool):
        raise CheckError("Expected a materiality judgment")
    reason = answer["rejected"][option]
    label = next(a["label"] for a in decision["alternatives"] if a["id"] == option)
    change = text(data["change"], "what changed")
    impact = text(data["impact"], "why it matters")
    explanation = f"Original reason: {reason}" if reason else "Original reason unknown."
    return {
        "decision_id": decision["id"],
        "answer_id": answer["id"],
        "alternative_id": option,
        "change": change,
        "impact": impact,
        "material": data["material"],
        "original_reason": reason,
        "kind": "question" if data["material"] else "opportunity",
        "summary": f"{label} — {change} {impact} {explanation}",
    }


# [impl->req~ib-discovery-open-items~1]
def update_note(repo, session, operation, data):
    notes = session.setdefault("notes", {})
    key = identifier(data["note_id"])
    if operation == "resolve_note":
        if key not in notes or "resolution" in notes[key]:
            raise CheckError("Expected an open note")
        notes[key]["resolution"] = text(data["resolution"], "resolution")
        return
    if key in notes:
        raise CheckError("Note already exists")
    if "alternative_id" in data:
        item = _revisit(repo, session, data)
    else:
        if data["kind"] not in ("question", "opportunity"):
            raise CheckError("Expected question or opportunity")
        item = {"kind": data["kind"], "summary": text(data["summary"], "summary")}
    item["id"] = key
    if "requirement" in data:
        item["requirement"] = text(data["requirement"], "affected requirement")
    notes[key] = item


# [impl->req~ib-discovery-reconsider~1]
# [impl->req~ib-discovery-open-items~1]
def open_items(session, rows):
    settled = {r["id"]: r["answer_id"] for r in rows if r["status"] == "settled"}
    items = []
    for item in session.get("notes", {}).values():
        if "resolution" in item:
            continue
        item = item.copy()
        if "answer_id" in item and settled.get(item["decision_id"]) != item["answer_id"]:
            item["when"] = "reconcile"
        elif item["kind"] == "opportunity":
            item["when"] = "recap"
        elif "limit" in session and len(rows) >= session["limit"]:
            item["when"] = "next_session"
        else:
            item["when"] = "now"
        items.append(item)
    for row in rows:
        if row["status"] in ("settled", "superseded"):
            continue
        decision = session["decisions"][row["id"]]
        items.append(
            {
                "id": row["id"],
                "decision_id": row["id"],
                "kind": "question",
                "summary": row["question"],
                "status": row["status"],
                "requirements": [
                    s["requirement"] for s in decision["sources"] if "requirement" in s
                ],
                "when": "next_session" if row["status"] == "deferred" else "recap",
            }
        )
    return items


def _inline(value):
    # Keep prose on one line and escape markup outside matched code spans.
    line = " ".join(text(value, "record text").split())
    parts = []
    end = 0
    for span in re.finditer(r"\\.|(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", line):
        if span[1] is None:
            continue
        parts.append(re.sub(r"([\\`*_{}\[\]<>|~#])", r"\\\1", line[end : span.start()]))
        parts.append(span[0])
        end = span.end()
    parts.append(re.sub(r"([\\`*_{}\[\]<>|~#])", r"\\\1", line[end:]))
    return "".join(parts)


# [impl->req~ib-discovery-records~1]
def _alternatives(decision, answer, entry):
    options = {
        a["id"]: a["label"]
        for a in decision["alternatives"]
        if a.get("disposition", "answer") == "answer"
    }
    rejected = answer.get("rejected", {})
    selected = set(answer.get("includes", []))
    if "choice" in answer:
        selected.add(answer["choice"])
    merged = object_value(entry.get("merge", {}), "merge")
    for old, distinct in merged.items():
        if (
            old not in options
            or distinct not in options
            or distinct in merged
            or old in selected
            or old in rejected
            or distinct in rejected
        ):
            raise CheckError(
                "Only unselected variants can merge into a distinct non-rejected option"
            )
    for key, label in options.items():
        if key in selected or key in merged:
            continue
        if key in rejected:
            reason = f" — {_inline(rejected[key])}" if rejected[key] else ""
            yield f"- Explicitly rejected: {_inline(label)}{reason}"
        else:
            yield f"- Considered, unselected: {_inline(label)}"


def _requirement_path(decision, drafts, requirement):
    # Validate against the proposed files, including declarations newly added by this patch.
    candidates = []
    paths = {
        s["path"]
        for s in decision["sources"]
        if "requirement" not in s
        or s["requirement"].rsplit("~", 1)[0] == requirement.rsplit("~", 1)[0]
    }
    for path in paths & drafts.keys():
        try:
            _section(drafts[path], requirement)
        except CheckError:
            continue
        candidates.append(path)
    if len(candidates) != 1:
        raise CheckError(f"Expected one linked draft declaring {requirement}")
    return candidates[0]


# [impl->req~ib-discovery-rationale~1]
# [impl->req~ib-discovery-records~1]
# [impl->req~ib-discovery-open-items~1]
def record_change(session, chosen, records, drafts, items):
    """Build a reviewable Markdown companion using only intentionally public fields."""
    path = relative_path(records["path"])
    if path in drafts or not path.endswith(".md"):
        raise CheckError("Decision records need a separate Markdown path")
    entries = object_value(records["entries"], "decision records")
    if set(entries) != set(chosen):
        raise CheckError("Supply one record per selected decision")
    lines = [
        "# Decision records",
        "",
        "These notes explain decisions. Requirements live in the linked documents.",
    ]
    links = {}
    for key in chosen:
        decision = session["decisions"][key]
        answer = _selected(decision)
        entry = object_value(entries[key], "decision record")
        targets = [
            text(req, "requirement ID") for req in array(entry["requirements"], "requirements")
        ]
        if not targets or len(set(targets)) != len(targets):
            raise CheckError("Each decision needs distinct requirement links")
        links[key] = {req: _requirement_path(decision, drafts, req) for req in targets}
        # The prose prefix keeps a leading code span from becoming an OFT declaration or fence.
        lines.extend(["", f"## {key}", "", f"Choice: {_inline(entry['summary'])}", ""])
        for req, source in links[key].items():
            relative = posixpath.relpath(source, posixpath.dirname(path) or ".")
            lines.append(f"- Requirement: [`{req}`]({quote(relative)})")
        if decision["depends_on"]:
            lines.append("- Depends on: " + ", ".join(decision["depends_on"]))
        if answer["rationale"].strip():
            lines.append(f"- Reason: {_inline(answer['rationale'])}")
        lines.extend(_alternatives(decision, answer, entry))
    for kind, heading in (
        ("question", "Open questions"),
        ("opportunity", "Deferred opportunities"),
    ):
        group = [item for item in items if item["kind"] == kind]
        if group:
            lines.extend(["", f"## {heading}", ""])
            for item in group:
                if item["when"] == "reconcile":
                    raise CheckError("Reconcile the changed rejection before proposing its note")
                targets = (
                    [item["requirement"]] if "requirement" in item else item.get("requirements", [])
                )
                target = f" ({', '.join(map(_inline, targets))})" if targets else ""
                status = f" [{item['status']}]" if "status" in item else ""
                lines.append(f"- {item['id']}{status}{target} — {_inline(item['summary'])}")
    change = {"path": path, "before": records.get("before", ""), "after": "\n".join(lines) + "\n"}
    return change, links
