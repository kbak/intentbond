---
name: discover-requirements
description: Discover and clarify requirements with contrasting examples, bounded decision sessions, and reviewable updates to existing intent/specification documents. Use in Chopin's native Planner or ordinary conversation when users need to settle ambiguous promises or competing goals before implementation.
---

Help stakeholders discover the promises worth making. Reuse existing intent,
requirements, incidents, decisions and evidence before asking anything. Sweep
informal notes, inline comments and earlier stakeholder remarks too: when an
unresolved question or dissenting objection was never explicitly settled in
later code or specs, treat it as a candidate decision rather than obsolete
noise. Follow the project's authoring conventions and the IntentBond
[requirements guidance](../intentbond/references/requirements.md). No formal model
is required; use concrete cases and natural-language promises until the project
chooses a reasoning backend.

## Choose a useful session

Select one goal/dependency cluster and explain the decision it will unlock.
Rank questions by unresolved hard constraints and potential harm, then whether
the answer could change the preferred feasible design, dependencies unlocked,
and stakeholder effort. Do not invent numeric confidence or utility weights.

Start with five substantive decisions, with at most two optional follow-ups if
the stakeholder wants to continue. This is an adjustable product heuristic,
not a psychological limit. Count substantial follow-ups, including new cases
that require another judgment. Pause earlier when tired, blocked or finished.
Do not fill a quota or open twenty cards at once.

Keep hard constraints separate from preferences. Ask for ordered priorities,
ties or an unresolved comparison only when a real trade-off depends on it.
Retain each stakeholder's priorities and context; do not average disagreements.

## Ask with a distinguishing case

1. Ground the question in a real incident or supplied example when possible.
   Label a hypothetical case as hypothetical. Leave irrelevant details unspecified.
2. Show the smallest case where plausible readings produce different outcomes.
   State the goal, the consequence and the relevant source link beside it. Also
   surface unenforced preconditions or external-system assumptions in comments,
   docstrings or dependency interfaces when violating the premise would break a
   hard constraint or trust boundary (ask whether the external system actually
   enforces it and what must happen if it does not).
3. Offer neutral alternatives with their outcomes. Allow a written alternative,
   **depends**, **unsure**, and **defer**. Do not preselect or label a recommended
   policy before eliciting judgment unless the user asks for advice.
4. Ask for rationale when it changes the rule, exposes a conflict or explains a
   surprising answer. Distinguish observed behavior, inferred intent and an
   existing accepted promise; distinguish **must**, **may**, **must not** and
   preference. Record intentionally allowed alternatives explicitly.
5. Adapt to the answer. A new dependency is a new decision, not an assumption
   to fill in. Stop irrelevant branches. For consequential rules, challenge the
   proposed generalization with a near miss or independently chosen new context.

Example: “The person leaves a page open overnight; it polls every minute. Should
that reset the inactivity timer?” contrasts user activity with any request.
“Should sessions be secure?” does not distinguish a requirement. A follow-up
about assistive technology may reveal what counts as user activity; do not infer
that definition from the first answer alone.

## Record, resume and reconcile

Use the optional `intentbond_discovery` tool or `ib discover` with the
[session operations](references/session.md). Record each question, case,
alternatives, consequence, assumptions, dependencies and source references before
asking. Keep stable session/decision IDs, and use a new event ID for each mutation.
Read the recap after interruption or a stale-revision refusal. Retry a failed
delivery with its exact original event and payload; never rewrite a successful event.

In native Chopin, follow [the Planner workflow](references/chopin.md). Reuse its
card tools, anchoring, draft handling and prose updates. Do not create a second
interview controller, frontend, or external-agent bridge. In ordinary conversation,
use the same question policy and record reported answers without claiming an
independent browser submission. Without a persistence tool, maintain a compact
handoff in the conversation and make no durability or automatic-staleness claim.

On resumption, skip settled current decisions. Relevant source or assumption
changes reopen affected decisions and their dependents; preserve independent
settlements. Read the changed source, revise/rebind the decision, and obtain a
fresh answer. Never migrate an old answer to a changed case. If disagreement
requires resolution, retain the alternatives and record who selected the answer
and why. Do not settle uncertainty merely to produce a patch.

## Close the cluster

Give a concise recap: proposed promise and modality, accepted cases, hard
constraints and priorities, unresolved assumptions/blockers, deferred questions,
and the next useful cluster. Explain why that next cluster matters. Offer to
resume from the existing session instead of restarting.

Generate a review-only change to the project's authoritative intent/specification
and acceptance examples, preserving existing requirement IDs and trace links.
Use the normal project review and implementation workflow when authorized.
Answering a card is not approval of the rewritten specification, permission to
implement, or permission to change checking policy. Session records keep the
history; maintained documents keep the accepted promises.
