"""Import native Chopin decision snapshots without impersonating their browser saver."""

import copy
from datetime import datetime
from xml.etree import ElementTree

from .common import CheckError, canonical, digest
from .discovery import (
    DISPOSITIONS,
    _answer,
    _decision,
    array,
    bind_dependencies,
    integer,
    object_value,
    stale_sources,
    text,
)


def projected_snapshot(source):
    """Read one verbatim native read_plan Questionnaire, not arbitrary MDX or JSX."""
    source = text(source, "native Questionnaire source")
    if "<!" in source or "<?" in source:
        raise CheckError("Expected canonical Questionnaire markup without declarations")
    try:
        card = ElementTree.fromstring(source)
    except ElementTree.ParseError as exc:
        raise CheckError("Expected one complete canonical Questionnaire from read_plan") from exc
    if card.tag != "Questionnaire" or len(card) != 1 or card[0].tag != "Question":
        raise CheckError("Use one native Questionnaire with one Question per decision")
    question = card[0]
    if any(node.tag not in {"Option", "Answer", "Previous"} or len(node) for node in question):
        raise CheckError("Unsupported questionnaire content; use a simple single-choice card")
    status = card.get("status", "open")
    statuses = {
        "open": "open",
        "reopened": "reopened",
        "decided": "answered",
        "discarded": "discarded",
        "cancelled": "cancelled",
        "expired": "expired",
    }
    if status not in statuses or question.get("multiple") not in {"false", None}:
        raise CheckError("Unsupported native card status or multiple-choice question")
    answers = question.findall("Answer")
    if len(answers) != (1 if status == "decided" else 0):
        raise CheckError("Native card status and saved answer disagree")
    qid = text(question.get("id"), "native question id")
    snapshot = {
        "id": text(card.get("id"), "native card id"),
        "status": statuses[status],
        "questions": [
            {
                "id": qid,
                "question": question.get("prompt"),
                "multiple": False,
                "options": [dict(option.attrib) for option in question.findall("Option")],
            }
        ],
        # Retain the exact projection, including Previous and rendered case/option descriptions.
        "source": source,
    }
    if answers:
        try:
            when = datetime.fromisoformat(
                text(card.get("at"), "native answer time").replace("Z", "+00:00")
            )
            if when.tzinfo is None:
                raise ValueError("Missing time zone")
            at = int(when.timestamp() * 1000)
        except ValueError as exc:
            raise CheckError("Invalid native answer time") from exc
        snapshot["settled"] = {
            "by": card.get("by"),
            "at": at,
            "answers": {qid: answers[0].get("value")},
            "optionIds": answers[0].get("choices", "").split(),
        }
    return snapshot


# [impl->req~ib-discovery-chopin~1]
def import_decision(repo, session, data):
    decision = _decision(session, data)
    if ("source" in data) == ("snapshot" in data):
        raise CheckError("Supply either native Questionnaire source or a structured snapshot")
    snapshot = (
        projected_snapshot(data["source"])
        if "source" in data
        else copy.deepcopy(object_value(data["snapshot"], "Chopin decision snapshot"))
    )
    document = text(data["document_id"], "Chopin document id")
    revision = integer(data["document_revision"], "Chopin document revision")
    card = text(snapshot["id"], "Chopin card id")
    fingerprint = digest(canonical(snapshot))
    answer_identity = digest(canonical({"id": card, "settled": snapshot.get("settled")}))
    if fingerprint in decision.get("invalidated_snapshots", []) or answer_identity in decision.get(
        "invalidated_answers", []
    ):
        raise CheckError(
            "This answer predates the changed decision; reopen and obtain a new answer"
        )
    binding = decision.get("chopin")
    if binding:
        if (binding["document_id"], binding["decision_id"]) != (document, card):
            raise CheckError("Decision is already bound to another Chopin card")
        if revision < binding["document_revision"]:
            raise CheckError("Older Chopin document snapshot")
        if revision == binding["document_revision"] and fingerprint != binding["snapshot_sha256"]:
            raise CheckError("Conflicting Chopin snapshot at the same document revision")
        if fingerprint == binding["snapshot_sha256"]:
            # Redelivery must not add an answer, or clear a locally deferred/reopened state.
            binding["document_revision"] = revision
            return {"imported": False}
    questions = array(snapshot["questions"], "Chopin questions")
    if len(questions) != 1:
        raise CheckError("Use one native card per IntentBond decision")
    question = object_value(questions[0], "Chopin question")
    if question.get("question") != decision["question"]:
        raise CheckError("Chopin question changed; revise the IntentBond decision first")
    qid = text(question["id"], "Chopin question id")
    if question.get("multiple", False):
        raise CheckError("Use a single-choice or written card for this decision")
    status = snapshot["status"]
    if status not in {"open", "reopened", "answered", "discarded", "cancelled", "expired"}:
        raise CheckError("Unknown Chopin decision status")
    old = copy.deepcopy(binding)
    decision["chopin"] = {
        "document_id": document,
        "decision_id": card,
        "document_revision": revision,
        "snapshot_sha256": fingerprint,
        "snapshot": snapshot,
    }
    if old:
        decision.setdefault("chopin_history", []).append(old)
    if status == "answered":
        if stale_sources(repo, decision):
            raise CheckError(
                "Source changed; revise/rebind the decision before importing an answer"
            )
        if snapshot.get("draftInProgress") or snapshot.get("paused"):
            raise CheckError("Cannot import a draft or paused answer")
        settled = object_value(snapshot["settled"], "settled answer")
        answer_text = text(object_value(settled["answers"], "answers").get(qid), "saved answer")
        option_ids = array(settled["optionIds"], "selected option IDs")
        if len(option_ids) > 1:
            raise CheckError("Expected at most one selected option")
        selected = None
        if option_ids:
            native = next(
                (o for o in array(question["options"], "options") if o["id"] == option_ids[0]),
                None,
            )
            if not native or native["label"] != answer_text:
                raise CheckError("Saved option and answer disagree")
            selected = next(
                (o for o in decision["alternatives"] if o["label"] == answer_text), None
            )
            # Chopin lets people add an alternative in the browser. Retain that
            # answer as text, with the same uncertainty default as a written reply.
        # Custom text needs an explicit interpretation; uncertainty is never inferred as agreement.
        disposition = (
            selected.get("disposition", "answer") if selected else data.get("disposition", "unsure")
        )
        if disposition not in DISPOSITIONS:
            raise CheckError("Unknown answer disposition")
        answer = {
            "id": data["event_id"],
            "actor": text(settled["by"], "Chopin attributed account"),
            "text": answer_text,
            "rationale": settled.get("why", ""),
            "disposition": disposition,
            "provenance": {
                "channel": "chopin_projection" if "source" in data else "chopin_snapshot",
                "document_id": document,
                "decision_id": card,
                "snapshot_sha256": fingerprint,
                "at": integer(settled["at"], "settlement time"),
                "independent_human_input": "not_established",
            },
        }
        if selected:
            answer["choice"] = selected["id"]
        # A native reopening/re-answering starts a new round; retain old answers in history.
        if old and old["snapshot"]["status"] in {"reopened", "open"}:
            decision["answers"] = []
        _answer(decision, answer)
        bind_dependencies(session, decision)
    else:
        decision.pop("answer_id", None)
        decision["status"] = {
            "open": "unresolved",
            "reopened": "reopened",
            "discarded": "superseded",
            "cancelled": "deferred",
            "expired": "unresolved",
        }[status]
    return {"imported": True, "status": decision["status"]}
