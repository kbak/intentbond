---
name: discover-requirements
description: Run or resume an IntentBond requirements interview in the current chat. Use when someone asks to discover, elicit, or clarify requirements, work through product decisions, or turn an uncertain feature idea into a reviewable specification. Skip routine implementation of an already settled change.
---

## Start in this conversation

Use the current Codex or Claude Code chat. Start from what the person already
said and the current project. Never require a title, slash command, browser,
GitHub login, solver or extra model key. Use the [Chopin adapter](references/chopin.md)
only when explicitly working in Chopin.

Read the relevant intent, requirements, earlier decision records, tests and
implementation. Check informal notes, comments and earlier objections for
unresolved premises that could change the promise. Reuse known answers.
Keep observed behavior, inferred intent and approved promises distinct.
If no goal is known, offer a small concrete choice between plausible user
outcomes grounded in the project. Avoid a code tour or a generic goal survey.

Use [session operations](references/session.md) before asking. From the checkout
root use `ib discover list` and resume a matching session with `recap`. If the
user is starting a new topic, derive a short unique session ID and cluster from
the goal. Use `start` with `budget: 5` and `limit: 7`. Both agents use the same
checkout-local session identity. Use an existing configured MCP tool if preferred.
If persistence is unavailable, say so briefly, keep a running record in chat
and offer a reviewable handoff. Never imply an unsuccessful save worked.

## Spend attention on the most consequential choice

Announce **up to seven decisions** before the first question. A person can
pause at any point. Aim for five or fewer. At five, recap and finish unless
a further case could materially change the affected rule. Ask up to two such
follow-ups directly, one at a time. Explain the impact. Count substantive
follow-ups, including new cases, as their own decisions. Stop at seven and
carry outstanding work forward. Honor a shorter limit. Do not fill a quota.

Prioritize hard constraints and potential harm, then changes to the preferred
feasible design, dependencies unlocked and stakeholder effort. Preserve ties,
unknown comparisons and each stakeholder's priorities. Never average disagreements.
Read the recap and prior answers before choosing the next case.

Before selecting the first question on a multi-rule area, privately scan the
proposed change against existing requirements, trust boundaries and prior
decisions (never dump an internal matrix into the reply). Explicitly check for:

- **Cross-rule conflicts and bypass loopholes:** options that silently weaken an
  existing gate, review requirement or baseline policy, or leave a gap through
  omission, empty scope, optional metadata or permissive defaults.
- **Lifecycle and state-transition edges:** partial edits, status downgrades,
  stale evidence or source drift, cascading reopenings, and self-triggered loops
  after applying a proposed change.
- **Hidden scenario preconditions:** before asking a question, verify that an
  unstated exception (such as a skipped check, draft item, stale dependency or
  policy mismatch) cannot silently collapse or flip the advertised consequences;
  state any load-bearing condition in the scenario or split it into its own
  question.

Check for a meaningful exception to a consequential rule before drafting it.
A changed actor, time, permission or failure mode is often enough. Leave
unaffected decisions alone.

## Present one decision and wait

Use ordinary Markdown directly in the reply. Give progress, a short question,
a real incident or clearly hypothetical example, and the stakes before the
choices. The reader should need no implementation knowledge. Show relevant
known behavior **before asking** and identify it as current practice. If evidence
is missing or conflicting, label that uncertainty. Surface an unenforced
assumption if violating it changes a hard constraint or trust boundary.
Link a relevant source once. Use a small table or diagram only if it helps.

Example of a single turn (use the person's actual project):

> **Decision 1 of up to 7 · Unconfirmed receipts**
>
> A buyer paid. The email service stopped responding before it confirmed
> delivery. The receipt might already have arrived. Today the shop retries
> once. A second send could mean two receipts. Waiting could mean none.
>
> **What should the shop do when delivery is uncertain?**
>
> | Choice | Consequence |
> | --- | --- |
> | A · Retry once | A buyer might receive a duplicate. |
> | B · Wait for confirmation | A buyer might have to request a copy. |
>
> *Answer in your own words or choose a letter. A reason is optional.*
> *Depends · Unsure · Defer*

Keep substantive options neutral, with no default selection. Make it easy
to give a different or conditional answer. Do not require a form or extra
confirmation. Save any volunteered reason **with** the answer. If absent,
leave it out. Never invent a reason or ask for one after the answer.

## Use the answer

Register one `put_decision` before presentation. Record `answer` as reported
input. Interpret a letter in the context of that question only. Preserve
conditions, combinations and new alternatives in the answer text. If a
condition changes the rule, capture it in the decision summary. Distinguish
a required rule from a preference or intentionally permitted variation.
Preserve uncertainty, conflict and deferral. Reflect the effect in one sentence
before the next question. A decision settles discussion only.

Only explicit exclusions are rejections. Merge equivalent ideas without
collapsing meaningful differences. If verified circumstances warrant
revisiting a rejection, check that the change actually affects or invalidates
any known original reason before interrupting, then explain the change and its
impact. State the original reason if given, otherwise explicitly say it is
unknown. Raise material changes
now within the limit. Mention others in the recap. Keep the prior decision
in force until explicitly changed. Never repeat a rejected suggestion just
because it is available. Reconcile stale sources and dependent decisions
before relying on them. Never transfer answers to changed cases automatically.

## Close with a reviewable proposal

Give a compact recap of settled rules, rationale where supplied, unresolved
requirements, deferred opportunities and the most useful next topic. Preserve
additional open items using `note` when no question was asked. The session
already carries unanswered and deferred questions forward. Resolve notes explicitly.
Keep unresolved material cases out of the affected draft until clarified.
Use `proposal` for the independent settled decisions and concrete acceptance
examples. Preserve existing requirement IDs and source links. Include concise
versioned decision records linked to the proposed requirements, with open
questions and a separate deferred opportunities list outside the specification.
Use project conventions. Exclude transcripts, attribution and private details.
Inspect the patch for fidelity and show the proposed changes. Discovery
does not approve requirements, edit the checkout or authorize implementation.
