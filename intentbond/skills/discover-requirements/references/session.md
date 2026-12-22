# Session operations

The optional JSON API works before there is code, a solver, or a specification.
`ib discover OP` reads one JSON request from stdin and prints JSON. Run from
the repository root or set `--repo`. Both agents default to private per-checkout
state under the user's state directory. Use `--state` for an existing external
session directory and `--input` for a file. Keep state outside the repository.
Use an installed `ib` or `python -m intentbond`. The stdio MCP tool
`intentbond_discovery` takes `{"operation":"OP","data":{...}}` with the same input.

The CLI-only `ib discover list` takes no input. It shows IDs, goals, clusters
and revisions for this checkout. Do not display internal bookkeeping to the
stakeholder. Use the most relevant existing session when resuming.

Every JSON input has `session_id`. Every mutation has a unique `event_id` and, except
`start`, the current session `revision` from the last response/recap. Replaying
the exact same event is safe. Changed event payloads or stale revisions fail
without changing the record. IDs contain letters, digits, dots, underscores or
hyphens and are at most 128 characters. Operations:

| Operation | Fields beyond the common envelope |
| --- | --- |
| `start` | `goal`, `cluster`, `budget` (checkpoint, default 5), `limit` (use 7 in chat), optional `goals` with `id`, `text`, `kind` (`hard_constraint` or `preference`) |
| `put_decision` | `decision` as below. After the checkpoint include top-level `follow_up` explaining the material change. A changed definition reopens the decision. |
| `answer` | `decision_id`, `actor` (use `stakeholder` for reported chat), `choice` (option ID) or `text`, optional `includes`, `rationale`, `rejected`, `disposition` (`answer`, `depends`, `unsure`, `defer`) |
| `note` | `note_id`, `kind` (`question` or `opportunity`), `summary` and optional `requirement`. For changed rejections see below. |
| `resolve_note` | `note_id`, `resolution` |
| `status` | `decision_id`, `status`, `rationale`; `settled` additionally requires substantive `answer_id` and resolution `actor` |
| `priorities` | `actor`, `context`, `groups`: preference IDs in descending order, each inner list a tie; omitted goals stay unknown |
| `import_chopin` | `decision_id`, `document_id`, `document_revision`, and either verbatim native Questionnaire `source` or public DecisionSnapshot `snapshot`; optional interpretation `disposition` for written answers |
| `recap` | Only `session_id`; returns effective states and the retained session, including history |
| `proposal` | `decision_ids`, `changes` with repository-relative `path`, exact unique `before` text and replacement `after`. Include `records` for the versioned handoff below. |

Example decision (inside `put_decision`'s `decision`):

```json
{
  "id": "polling", "question": "Should background polling keep a session alive?",
  "case": "Hypothetical: the person leaves overnight; the page polls every minute.",
  "consequence": "Counting polls can keep an abandoned session alive indefinitely.",
  "kind": "hard_constraint", "basis": "inferred_intent", "modality": "undecided",
  "goals": ["session-safety"], "assumptions": [], "depends_on": [],
  "alternatives": [
    {"id": "user", "label": "Only user activity", "outcome": "Polling does not reset the timer."},
    {"id": "request", "label": "Any request", "outcome": "Polling resets the timer."},
    {"id": "depends", "label": "Depends", "outcome": "Identify the missing condition.", "disposition": "depends"},
    {"id": "unsure", "label": "Unsure", "outcome": "Keep the question open.", "disposition": "unsure"},
    {"id": "later", "label": "Defer", "outcome": "Leave this for another session.", "disposition": "defer"}
  ],
  "sources": [{"path": "docs/spec.md", "requirement": "req~session-timeout~1"}]
}
```

`kind` is `behavior`, `hard_constraint`, or `preference`. `basis` distinguishes
`observed_behavior`, `inferred_intent` (default), and a reported `accepted_promise`;
it is a caller assertion, never evidence of approval. `modality` is `must`, `may`,
`must_not`, `preference`, or `undecided`. Changing any of these, the case,
assumptions, alternatives, dependencies or bound source invalidates settlement.
Dependencies must refer to existing decisions and form an acyclic graph.

A source binds either a whole UTF-8 file or a Markdown requirement section:
one literal complete requirement ID on its own line (optionally backticked),
under an ATX heading, through the next same/higher heading. Use a whole-file
reference for other formats. A missing file without a requirement ID is a valid
binding for a new project; creating it later changes that binding.

The recap's `next` is the first eligible unresolved decision in insertion order;
the skill chooses the consequential question, not a numeric ranking algorithm.
`budget_reached` is advisory for older callers that omit `limit`. For chat start
with `{"session_id":"inactivity","event_id":"start","goal":"Prevent unattended access","cluster":"Timeouts","budget":5,"limit":7}`.
Use the returned `recap.revision` on each next mutation. Each mutation already returns a recap;
reuse it during an active interview instead of making another `recap` call after
every answer. Omit optional decision fields when their defaults fit. The limit
allows zero to two extensions beyond the checkpoint. Each substantive follow-up
gets a new ID. A note needs no card and consumes no decision. End the round at zero
remaining. A later round can start from the prior recap and open items.

Only supply `rejected` for an explicit exclusion. It maps alternative IDs to
stated rejection reasons, or JSON null for unknown. For example, an answer
may include `{"choice":"user","rejected":{"request":null}}`. An ordinary
choice leaves all other substantive options unselected. For a custom answer,
use `text` without `choice`. For a combination, list adopted option IDs in
`includes` and state the full rule in the summary. Keep the raw answer private. Only put stated,
publishable reasons in `rationale` and `rejected`. Preserve conditions in the
summary. Read `recap` before resuming and retry only identical events.

For a verified change affecting an explicitly rejected option, use `note`
with `note_id`, `decision_id`, `alternative_id`, `change`, `impact` and a boolean
`material` in place of kind and summary. Check `recap.open_items` for timing.
Explain the returned summary. A material item at the cap carries forward.
Unsettled decisions appear automatically as questions in the recap and
proposed record. Keep their wording suitable for review. Use `note` for
additional questions or opportunities. Answer or update a decision to close
its question. Resolve a note once addressed. If its underlying answer changed, reconcile the
note first. A rejection known only from repository history can be recorded as
an ordinary note with the change and known or unknown reason.

Different substantive answers remain a conflict until explicit resolution.
`unsure`/`depends` stay unresolved; `defer` stays deferred. `status` also supports
`proposed`, `unresolved`, `reopened`, `superseded`. Settled means settled *within
this discussion*. All outputs remain review-required. Attribution is reported,
including native account/time; the API cannot prove who supplied its input.

Proposals require selected decisions and dependencies to be current and settled.
Each file appears once. The `before` text must match exactly once inside a linked
section (or linked whole file); empty `before` is only for a new file. Include
the stable requirement ID and acceptance examples in the replacement when
appropriate. The output retains a unified patch, exact source bindings and
decision snapshot identity, and never writes the repository. The tool checks
text/source consistency, not whether the patch faithfully expresses the answer.
Regenerate a proposal against current sources before normal review/application;
old stored patches are historical and are not automatically refreshed.

## Reviewable records

Choose a separate new Markdown record path when preparing the proposal; it needs
no earlier source binding and does not reopen settled decisions. Leave
`records.before` empty or omit it for a new file. To revise an existing record,
bind its path as a whole-file source on a selected decision before settling that
decision. Include this field alongside the specification changes (example for a
single decision):

```json
{
  "records": {
    "path": "docs/decisions/inactivity.md",
    "entries": {
      "polling": {
        "summary": "Only user activity resets the timer.",
        "requirements": ["req~session-timeout~1"]
      }
    }
  }
}
```

Each selected decision needs a public summary and one or more requirement
IDs declared in its linked proposed files. Use a fresh path per topic or
provide the exact prior record text as `records.before` when revising it.
An existing empty file is still an existing record; empty prior text cannot
replace it. The new-path exception applies only to generated decision records;
requirement changes still need linked sources.
An optional entry field `merge` maps redundant unselected option IDs to
their representative ID. Never merge an explicit exclusion into a selection.
The proposal includes a separate Markdown change and `requirement_links`.
Review summaries, option labels, reasons and notes for private details before
sharing. Matched backtick spans retain inline code formatting without introducing
headings, raw HTML or requirement declarations from the supplied text. Do not
publish the session JSON. For an informal project without requirement IDs, draft
linked prose in the project's format for review.

Sessions use atomic JSON replacement under a file lock, with revision checks
and retained event inputs. They are optional local workflow records, not an
authenticated approval ledger or a second normative specification. Back up the
external state directory if the discussion needs durable retention.
