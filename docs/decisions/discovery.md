# Requirements discovery decisions

This record explains the choices behind the [discovery requirements](../spec.md#interview-in-the-current-conversation).
The specification defines the accepted behavior.

## Interview in the existing chat

Use the same example-driven interview in Codex and Claude Code. An opening
should make sense to a product owner unfamiliar with the code. A separate
document, account setup and command picker added friction in the solo trial.
Chopin remains an optional adapter. Aim for five focused decisions and allow
up to two consequential follow-ups. Show the limit before asking.

## Decisions and alternatives

| Decision | Outcome and rationale | Alternatives | Requirement |
| --- | --- | --- | --- |
| `missing-rationale` | Invite an optional reason inline. A separate prompt disrupts the interview. | Explicitly rejected a follow-up request for a reason. A generated reason was considered and left unselected. | [Optional reason](../spec.md#capture-a-reason-with-the-original-answer) |
| `alternatives-in-record` | Consolidate equivalent variants. A choice alone does not establish rejection of the others. | Recording only exclusions or keeping every variation were unselected. | [Distinct alternatives](../spec.md#preserve-distinct-alternatives-in-a-decision-record) |
| `revisit-rejection` | Explain what changed. Raise material changes now and flag others in the recap. | Always waiting for an explicit request was unselected. | [Reconsideration](../spec.md#explain-why-a-rejected-option-is-relevant-again) |
| `rejection-without-reason` | Apply the same timing when the original reason is unknown. Acknowledge the gap. | Automatically suppressing or postponing every such case was unselected. | [Reconsideration](../spec.md#explain-why-a-rejected-option-is-relevant-again) |
| `open-questions-in-repo` | Preserve both kinds of open items. Separate deferred ideas to keep the specification focused. | Keeping either category solely in the private session was unselected. | [Open items](../spec.md#keep-open-questions-and-deferred-opportunities-distinct) |

## Open questions

- [Current behavior](../spec.md#interview-in-the-current-conversation) — How should
  conflicting documentation and implementation evidence be presented?
- [Reconsideration](../spec.md#explain-why-a-rejected-option-is-relevant-again) —
  How should equally consequential changes be ordered when one question remains?
