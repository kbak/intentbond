# Session operations

The optional JSON API works before there is code, a solver, or a specification.
`ib discover OP --repo /checkout --state /persistent/discovery --input request.json`
prints JSON; omit `--input` to read stdin. State must be outside the repository.
Use an installed `ib` or `python -m intentbond`. The stdio MCP tool
`intentbond_discovery` takes `{"operation":"OP","data":{...}}` with the same input.

Every input has `session_id`. Every mutation has a unique `event_id` and, except
`start`, the current session `revision` from the last response/recap. Replaying
the exact same event is safe. Changed event payloads or stale revisions fail
without changing the record. IDs contain letters, digits, dots, underscores or
hyphens and are at most 128 characters. Operations:

| Operation | Fields beyond the common envelope |
| --- | --- |
| `start` | `goal`, `cluster`, optional positive `budget` (default 5), optional `goals`: objects with `id`, `text`, `kind` (`hard_constraint` or `preference`) |
| `put_decision` | `decision` object as below; replaces the definition and reopens it if meaning/source binding changed |
| `answer` | `decision_id`, `actor`, `choice` (alternative ID) or `text`, optional `rationale`, `disposition` (`answer`, `depends`, `unsure`, `defer`) |
| `status` | `decision_id`, `status`, `rationale`; `settled` additionally requires substantive `answer_id` and resolution `actor` |
| `priorities` | `actor`, `context`, `groups`: preference IDs in descending order, each inner list a tie; omitted goals stay unknown |
| `import_chopin` | `decision_id`, `document_id`, `document_revision`, and either verbatim native Questionnaire `source` or public DecisionSnapshot `snapshot`; optional interpretation `disposition` for written answers |
| `recap` | Only `session_id`; returns effective states and the retained session, including history |
| `proposal` | `decision_ids`, `changes`: objects with repository-relative `path`, exact unique `before` text and replacement `after` |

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
`budget_reached` is advisory. The tool does not force silence or prevent extra
decisions. Substantial follow-ups need their own decision IDs to count.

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

Sessions use atomic JSON replacement under a file lock, with revision checks
and retained event inputs. They are optional local workflow records, not an
authenticated approval ledger or a second normative specification. Back up the
external state directory if the discussion needs durable retention.
