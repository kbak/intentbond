"""Optional, source-bound requirement discovery records; never approval evidence."""

import copy
import difflib
import fcntl
import json
import os
import re
import tempfile
from pathlib import Path

from .common import CheckError, canonical, digest, read_json, relative_path

OPERATIONS = (
    "start",
    "put_decision",
    "answer",
    "status",
    "priorities",
    "note",
    "resolve_note",
    "import_chopin",
    "recap",
    "proposal",
)
STATES = {"proposed", "unresolved", "settled", "deferred", "superseded", "reopened"}
DISPOSITIONS = {"answer", "unsure", "depends", "defer"}


def text(value, name):
    if not isinstance(value, str) or not value.strip() or len(value) > 100_000:
        raise CheckError(f"{name} must be nonempty text (at most 100000 characters)")
    return value


def identifier(value, name="id"):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", value):
        raise CheckError(f"{name} must be a simple identifier")
    return value


def object_value(value, name):
    if not isinstance(value, dict):
        raise CheckError(f"{name} must be an object")
    return value


def array(value, name):
    if not isinstance(value, list):
        raise CheckError(f"{name} must be a list")
    return value


def integer(value, name):
    if type(value) is not int or value < 0:
        raise CheckError(f"{name} must be a nonnegative integer")
    return value


def unique_ids(items, name):
    ids = [identifier(object_value(item, name).get("id")) for item in array(items, name)]
    if len(ids) != len(set(ids)):
        raise CheckError(f"Duplicate {name} id")
    return ids


def _file(repo, path):
    path = relative_path(path)
    file = repo / path
    if any(part.is_symlink() for part in [file, *file.parents] if part != repo.parent):
        raise CheckError("Discovery source paths must not traverse symlinks")
    if not file.resolve().is_relative_to(repo):
        raise CheckError("Source is outside the repository")
    return file


def _section(content, requirement):
    """Select one Markdown declaration and its heading section, without running OFT."""
    if not isinstance(requirement, str) or not re.fullmatch(r"req~[^~\s]+~[0-9]+", requirement):
        raise CheckError("Expected a complete requirement ID")
    lines = content.splitlines(keepends=True)
    visible = []
    fence = None
    for i, line in enumerate(lines):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if (
                marker
                and marker[1][0] == fence[0]
                and len(marker[1]) >= len(fence)
                and not marker[2].strip()
            ):
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        visible.append((i, line))
    matches = [i for i, line in visible if line.strip().strip(chr(96)) == requirement]
    if len(matches) != 1:
        raise CheckError(f"Expected one declaration of {requirement}")
    start = matches[0]
    headings = [
        (i, len(match[1]))
        for i, line in visible
        if i < start
        if (match := re.match(r"^(#{1,6}) ", line))
    ]
    if not headings:
        raise CheckError(f"{requirement} needs a Markdown heading")
    start, level = headings[-1]
    end = next(
        (
            i
            for i, line in visible
            if i > matches[0]
            if (m := re.match(r"^(#{1,6}) ", line)) and len(m[1]) <= level
        ),
        len(lines),
    )
    return "".join(lines[start:end])


# [impl->req~ib-discovery-reconcile~1]
def bind_source(repo, reference):
    reference = object_value(reference, "source")
    path = relative_path(reference["path"])
    file = _file(repo, path)
    requirement = reference.get("requirement")
    content = file.read_bytes().decode("utf-8") if file.exists() else None
    if requirement:
        if content is None:
            raise CheckError(f"Missing requirement source: {path}")
        content = _section(content, requirement)
    return {
        "path": path,
        **({"requirement": requirement} if requirement else {}),
        "sha256": None if content is None else digest(content.encode()),
    }


def stale_sources(repo, decision):
    stale = []
    for ref in decision["sources"]:
        try:
            current = bind_source(repo, ref)
            changed = current["sha256"] != ref["sha256"]
        except (CheckError, OSError, UnicodeError):
            changed = True
        if changed:
            stale.append(ref)
    return stale


def _status(repo, decision, decisions=None):
    if stale_sources(repo, decision) and decision["status"] != "superseded":
        return "reopened"
    if (
        decisions
        and decision["status"] == "settled"
        and any(
            _status(repo, decisions[dep], decisions) != "settled"
            or decision.get("dependency_bindings", {}).get(dep)
            != settlement_identity(decisions[dep])
            for dep in decision["depends_on"]
        )
    ):
        return "reopened"
    return decision["status"]


def settlement_identity(decision):
    return digest(
        canonical(
            {
                "answer_id": decision.get("answer_id"),
                "status": decision["status"],
                "question": decision["question"],
                "case": decision["case"],
                "sources": decision["sources"],
                "resolution": decision.get("resolution"),
            }
        )
    )


def bind_dependencies(session, decision):
    if decision["status"] == "settled":
        decision["dependency_bindings"] = {
            dep: settlement_identity(session["decisions"][dep]) for dep in decision["depends_on"]
        }


# [impl->req~ib-discovery-conversation~1]
def recap(repo, session):
    from .discovery_records import open_items

    rows = []
    for key, decision in session["decisions"].items():
        state = _status(repo, decision, session["decisions"])
        blocked = [
            dep
            for dep in decision["depends_on"]
            if _status(repo, session["decisions"][dep], session["decisions"]) != "settled"
        ]
        rows.append(
            {
                "id": key,
                "question": decision["question"],
                "status": state,
                "recorded_status": decision["status"],
                "stale_sources": stale_sources(repo, decision),
                "blocked_by": blocked,
                "answer_id": decision.get("answer_id"),
                "conflict": decision.get("conflict", False),
            }
        )
    limit = session.get("limit")
    return {
        "session_id": session["id"],
        "revision": session["revision"],
        "goal": session["goal"],
        "cluster": session["cluster"],
        "budget": session["budget"],
        "decisions_asked": len(rows),
        "budget_reached": len(rows) >= session["budget"],
        "limit": limit,
        "remaining": None if limit is None else max(0, limit - len(rows)),
        "open_items": open_items(session, rows),
        "decisions": rows,
        "next": next(
            (
                r["id"]
                for r in rows
                if r["status"] in {"proposed", "unresolved", "reopened"} and not r["blocked_by"]
            ),
            None,
        ),
        "review_required": True,
    }


def _check_dependencies(decisions):
    def visit(key, active):
        if key in active:
            raise CheckError("Decision dependencies contain a cycle")
        for dep in decisions[key]["depends_on"]:
            if dep not in decisions:
                raise CheckError(f"Unknown dependency: {dep}")
            visit(dep, active | {key})

    for key in decisions:
        visit(key, set())


# [impl->req~ib-discovery-conversation~1]
# [impl->req~ib-discovery-state~1]
def put_decision(repo, session, data):
    raw = object_value(data["decision"], "decision")
    key = identifier(raw["id"])
    previous = session["decisions"].get(key)
    if not previous and "limit" in session:
        count = len(session["decisions"])
        if count >= session["limit"]:
            raise CheckError("Interview limit reached. Record open items and recap.")
        if count >= session["budget"]:
            text(data.get("follow_up"), "follow_up explaining what could change")
    alternatives = copy.deepcopy(array(raw.get("alternatives", []), "alternatives"))
    unique_ids(alternatives, "alternative")
    labels = []
    for option in alternatives:
        labels.append(text(option["label"], "alternative label"))
        text(option["outcome"], "alternative outcome")
        if option.get("disposition", "answer") not in DISPOSITIONS:
            raise CheckError("Unknown alternative disposition")
    if len(labels) != len(set(labels)):
        raise CheckError("Alternative labels must be distinct")
    goals = array(raw.get("goals", []), "decision goals")
    if any(goal not in {g["id"] for g in session["goals"]} for goal in goals):
        raise CheckError("Unknown goal")
    sources = [bind_source(repo, ref) for ref in array(raw.get("sources", []), "sources")]
    decision = {
        "id": key,
        "question": text(raw["question"], "question"),
        "case": text(raw["case"], "distinguishing case"),
        "consequence": text(raw["consequence"], "consequence"),
        "kind": raw.get("kind", "behavior"),
        "basis": raw.get("basis", "inferred_intent"),
        "modality": raw.get("modality", "undecided"),
        "assumptions": copy.deepcopy(array(raw.get("assumptions", []), "assumptions")),
        "goals": goals,
        "alternatives": alternatives,
        "depends_on": array(raw.get("depends_on", []), "depends_on"),
        "sources": sources,
    }
    if decision["kind"] not in {"behavior", "hard_constraint", "preference"}:
        raise CheckError("Unknown decision kind")
    if decision["basis"] not in {"observed_behavior", "inferred_intent", "accepted_promise"}:
        raise CheckError("Unknown evidence basis")
    if decision["modality"] not in {"must", "may", "must_not", "preference", "undecided"}:
        raise CheckError("Unknown requirement modality")
    for assumption in decision["assumptions"]:
        text(assumption, "assumption")
    for dep in decision["depends_on"]:
        identifier(dep, "dependency")
    if previous and all(previous.get(k) == v for k, v in decision.items()):
        return
    # A changed question, case, dependency or source binding cannot inherit settlement.
    decision.update(status="reopened" if previous else "proposed", answers=[], conflict=False)
    if previous:
        decision["history"] = previous.get("history", []) + [
            {k: v for k, v in previous.items() if k != "history"}
        ]
        decision["invalidated_snapshots"] = previous.get("invalidated_snapshots", []) + [
            entry["snapshot_sha256"]
            for entry in [*previous.get("chopin_history", []), previous.get("chopin")]
            if entry and entry["snapshot"]["status"] == "answered"
        ]
        decision["invalidated_answers"] = previous.get("invalidated_answers", []) + [
            digest(
                canonical({"id": entry["snapshot"]["id"], "settled": entry["snapshot"]["settled"]})
            )
            for entry in [*previous.get("chopin_history", []), previous.get("chopin")]
            if entry and entry["snapshot"].get("settled")
        ]
    else:
        decision["history"] = []
    session["decisions"][key] = decision
    _check_dependencies(session["decisions"])


def _decision(session, data):
    key = identifier(data["decision_id"], "decision_id")
    if key not in session["decisions"]:
        raise CheckError(f"Unknown decision: {key}")
    return session["decisions"][key]


def _answer(decision, answer):
    decision["answers"].append(answer)
    substantive = [a for a in decision["answers"] if a["disposition"] == "answer"]
    meanings = {a.get("choice") or a["text"] for a in substantive}
    decision["conflict"] = len(meanings) > 1
    decision.pop("answer_id", None)
    if answer["disposition"] == "defer":
        decision["status"] = "deferred"
    elif answer["disposition"] != "answer" or decision["conflict"]:
        decision["status"] = "unresolved"
    else:
        decision["status"] = "settled"
        decision["answer_id"] = answer["id"]


# [impl->req~ib-discovery-rationale~1]
# [impl->req~ib-discovery-records~1]
def record_answer(repo, session, data):
    decision = _decision(session, data)
    if stale_sources(repo, decision):
        raise CheckError("Source changed; revise/rebind the decision before answering")
    if decision["status"] == "superseded":
        raise CheckError("Cannot answer a superseded decision")
    choice = data.get("choice")
    option = next((a for a in decision["alternatives"] if a["id"] == choice), None)
    if choice is not None and option is None:
        raise CheckError("Unknown alternative")
    default = option.get("disposition", "answer") if option else "answer"
    disposition = data.get("disposition", default)
    if disposition not in DISPOSITIONS:
        raise CheckError("Unknown answer disposition")
    if default != "answer" and disposition == "answer":
        raise CheckError("An uncertain or deferred choice cannot settle a decision")
    answer = {
        "id": data["event_id"],
        "actor": text(data["actor"], "actor"),
        "text": text(data.get("text", option["label"] if option else None), "answer"),
        "disposition": disposition,
        "rationale": data.get("rationale", ""),
        "provenance": {"channel": "reported", "independent_human_input": "not_established"},
    }
    if not isinstance(answer["rationale"], str):
        raise CheckError("rationale must be text")
    if choice:
        answer["choice"] = choice
    eligible = {
        a["id"]
        for a in decision["alternatives"]
        if a.get("disposition", "answer") == "answer" and a["id"] != choice
    }
    if "includes" in data:
        included = array(data["includes"], "includes")
        if (
            choice
            or disposition != "answer"
            or not included
            or len(set(included)) != len(included)
            or not set(included) <= eligible
        ):
            raise CheckError("A combined answer must identify distinct substantive options")
        answer["includes"] = included.copy()
        eligible.difference_update(included)
    if "rejected" in data:
        rejected = object_value(data["rejected"], "rejected")
        if disposition != "answer" or not rejected.keys() <= eligible:
            raise CheckError("Rejections must name distinct, unchosen substantive alternatives")
        for reason in rejected.values():
            if reason is not None:
                text(reason, "rejection reason")
        answer["rejected"] = copy.deepcopy(rejected)
    _answer(decision, answer)
    bind_dependencies(session, decision)


def set_status(repo, session, data):
    decision = _decision(session, data)
    state = data["status"]
    if state not in STATES:
        raise CheckError("Unknown decision status")
    reason = text(data["rationale"], "status rationale")
    if state == "settled":
        if stale_sources(repo, decision):
            raise CheckError("Source changed; revise/rebind the decision first")
        selected = next((a for a in decision["answers"] if a["id"] == data.get("answer_id")), None)
        if not selected or selected["disposition"] != "answer":
            raise CheckError("Settlement requires an explicit substantive answer")
        decision["answer_id"] = selected["id"]
        decision["resolution"] = {
            "actor": text(data["actor"], "resolution actor"),
            "rationale": reason,
        }
        decision["conflict"] = False
    else:
        decision.pop("answer_id", None)
    decision["status"] = state
    decision["status_rationale"] = reason
    bind_dependencies(session, decision)


def priorities(session, data):
    actor = text(data["actor"], "priority actor")
    groups = array(data["groups"], "priority groups")
    known = {g["id"] for g in session["goals"] if g["kind"] == "preference"}
    seen = set()
    for group in groups:
        if not array(group, "tied priority group"):
            raise CheckError("Empty priority group")
        for key in group:
            if not isinstance(key, str) or key not in known or key in seen:
                raise CheckError(
                    "Priorities need distinct preference IDs; constraints are separate"
                )
            seen.add(key)
    session["priorities"][actor] = {
        "groups": groups,
        "context": text(data["context"], "priority context"),
        "unknown": sorted(known - seen),
    }


# [impl->req~ib-discovery-proposal~1]
def proposal(repo, session, data):
    from .discovery_records import record_change

    chosen = array(data["decision_ids"], "decision_ids")
    if not chosen or len(chosen) != len(set(chosen)):
        raise CheckError("Select distinct settled decisions")
    refs = []
    for key in chosen:
        decision = _decision(session, {"decision_id": key})
        if _status(repo, decision, session["decisions"]) != "settled":
            raise CheckError(f"Decision is unsettled or stale: {key}")
        if any(_status(repo, session["decisions"][d]) != "settled" for d in decision["depends_on"]):
            raise CheckError(f"Unsettled dependency: {key}")
        refs.extend(decision["sources"])
    changes = list(array(data["changes"], "changes"))
    if not changes:
        raise CheckError("Proposal needs a textual change")
    drafts = {}
    links = {}
    patches, bindings = [], []
    items = recap(repo, session)["open_items"]

    def add_change(change, *, record=False):
        path = relative_path(change["path"])
        if path in drafts:
            raise CheckError("Use one proposal change per file")
        allowed = [r for r in refs if r["path"] == path]
        file = _file(repo, path)
        before = change["before"]
        after = text(change["after"], "proposed requirement text")
        if not isinstance(before, str):
            raise CheckError("before must be text")
        if record:
            if (file.exists() or before) and not any("requirement" not in r for r in allowed):
                raise CheckError("Link the decision record as a separate whole-file source")
        elif not allowed:
            raise CheckError(f"Proposal path is not linked to the selected decisions: {path}")
        before_file = file.read_bytes().decode("utf-8") if file.exists() else ""
        if not before:
            if file.exists():
                raise CheckError("Empty before is only for a new, linked document")
            after_file = after
        else:
            if before_file.count(before) != 1:
                raise CheckError("Proposal before must match exactly once")
            # A section-bound decision cannot rewrite an unrelated part of that file.
            if not any(
                not r.get("requirement") or before in _section(before_file, r["requirement"])
                for r in allowed
            ):
                raise CheckError("Proposed change is outside the linked requirement section")
            after_file = before_file.replace(before, after, 1)
        if before_file == after_file:
            raise CheckError("Proposal has no change")
        drafts[path] = after_file
        for line in difflib.unified_diff(
            before_file.splitlines(keepends=True),
            after_file.splitlines(keepends=True),
            fromfile=f"a/{path}" if file.exists() else "/dev/null",
            tofile=f"b/{path}",
        ):
            patches.append(
                line if line.endswith("\n") else line + "\n\\ No newline at end of file\n"
            )
        bindings.append(
            {"path": path, "sha256": digest(before_file.encode()) if file.exists() else None}
        )

    for change in changes:
        add_change(change)
    if "records" in data:
        records = object_value(data["records"], "records")
        record, links = record_change(session, chosen, records, drafts, items)
        add_change(record, record=True)
        changes.append(record)
    result = {
        "id": data["event_id"],
        "decision_ids": chosen,
        "requirement_links": links,
        "open_items": items,
        "sources": bindings,
        "session_revision": session["revision"],
        "review_required": True,
        "patch": "".join(patches),
        "changes": changes,
        "answers_sha256": digest(canonical({k: session["decisions"][k] for k in chosen})),
    }
    session["proposals"].append(result)
    return result


def _new(repo, data):
    goals = copy.deepcopy(array(data.get("goals", []), "goals"))
    unique_ids(goals, "goal")
    for goal in goals:
        text(goal["text"], "goal text")
        if goal["kind"] not in {"hard_constraint", "preference"}:
            raise CheckError("Goals distinguish hard_constraint from preference")
    budget = integer(data.get("budget", 5), "budget")
    if budget < 1:
        raise CheckError("Budget must be positive")
    if "limit" in data and not budget <= integer(data["limit"], "limit") <= budget + 2:
        raise CheckError("Interview limit must be the budget plus zero to two follow-ups")
    return {
        "schema_version": 1,
        "id": identifier(data["session_id"], "session_id"),
        "repo": str(repo),
        "revision": 0,
        "goal": text(data["goal"], "goal"),
        "cluster": text(data["cluster"], "cluster"),
        "budget": budget,
        **({"limit": data["limit"]} if "limit" in data else {}),
        "goals": goals,
        "priorities": {},
        "decisions": {},
        "events": [],
        "proposals": [],
    }


def _save(path, value):
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".discovery-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, ensure_ascii=True, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


# [impl->req~ib-discovery-state~1]
def execute(repo, directory, operation, data):
    """One locked, idempotent transaction. All output is advisory, never acceptance."""
    if operation not in OPERATIONS:
        raise CheckError("Unknown discovery operation")
    object_value(data, "discovery input")
    repo = Path(repo).resolve(strict=True)
    directory = Path(directory).resolve()
    if not repo.is_dir() or directory.is_relative_to(repo):
        raise CheckError("Discovery state must be outside the source repository")
    key = identifier(data["session_id"], "session_id")
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = directory / f"{key}.json"
    lock = directory / f"{key}.lock"
    if path.is_symlink() or lock.is_symlink():
        raise CheckError("Discovery state must not be a symlink")
    with lock.open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        session = read_json(path) if path.exists() else None
        if session and (session.get("schema_version") != 1 or session.get("repo") != str(repo)):
            raise CheckError("Session belongs to another repository or schema")
        if operation == "recap":
            if not session:
                raise CheckError("Unknown session")
            return {"recap": recap(repo, session), "session": session}
        event_id = identifier(data["event_id"], "event_id")
        fingerprint = digest(canonical({"operation": operation, "data": data}))
        if session:
            event = next((e for e in session["events"] if e["id"] == event_id), None)
            if event:
                if event["sha256"] != fingerprint:
                    raise CheckError("Event id reused with different input")
                return {"replayed": True, "recap": recap(repo, session), "result": event["result"]}
        if operation == "start":
            if session:
                raise CheckError("Session already exists")
            session = _new(repo, data)
            result = None
        else:
            if not session:
                raise CheckError("Unknown session")
            if integer(data["revision"], "revision") != session["revision"]:
                raise CheckError("Stale session revision; read recap and reconcile")
            if operation == "put_decision":
                result = put_decision(repo, session, data)
            elif operation == "answer":
                result = record_answer(repo, session, data)
            elif operation == "status":
                result = set_status(repo, session, data)
            elif operation == "priorities":
                result = priorities(session, data)
            elif operation in ("note", "resolve_note"):
                from .discovery_records import update_note

                result = update_note(repo, session, operation, data)
            elif operation == "import_chopin":
                from .discovery_chopin import import_decision

                result = import_decision(repo, session, data)
            else:
                result = proposal(repo, session, data)
        session["revision"] += 1
        session["events"].append(
            {
                "id": event_id,
                "operation": operation,
                "sha256": fingerprint,
                "input": copy.deepcopy(data),
                "result": result,
            }
        )
        _save(path, session)
        return {"replayed": False, "recap": recap(repo, session), "result": result}
