---
name: recover-baseline
description: Document an existing project's requirements, link them to code and tests with OpenFastTrace, and identify missing checks for review.
---

Document the promised behavior of an existing project using its documentation,
code, and tests. Propose requirements and links, preserve the original behavior,
and flag inferred intent and missing checks. The command and skill names call
this *baseline recovery*: reconstructing requirements from existing sources.

Use the shared [concepts and result meanings](../intentbond/references/semantics.md)
when interpreting recovered claims, identity mappings, and check results. Read
it from the matching tool checkout or package; recovery bundles and injected
agent contexts include the reference so no separate lookup is needed there.

Use this for an existing project, including one whose structured requirements
need reconciliation. A request such as "Document this feature's requirements and
link them to the existing code and tests" is enough to start, including when the
caller supplies only this skill's GitHub link.
Guide the caller through the process; do not require a prepared bundle, installed
tooling, CLI arguments, or knowledge of the artifact schema.

## Set up the tools

Retain the target project's absolute path for the recovery command. Reuse the
matching local checkout, package or factory runtime, preserving local changes.
If the tooling is missing, clone the supplied repository into a new directory
outside the target and check out the requested ref. Use HTTPS for a public
checkout. With only an unversioned skill copy, use
`https://github.com/kbak/intentbond.git` at `main`.

Read this skill and the [setup and record format](references/recovery.md) from
the same revision, using the inline reference when supplied. Follow its setup
procedure for prerequisites, isolated installation and recording the tool
revision. If repository, shell or download access blocks setup, request the
specific access needed.

## Choose the scope and preserve the original

If no bundle was supplied, identify the repository from the workspace and inspect
its documentation, source layout, test setup, and Git status. Ask for the repository
only if it cannot be identified. Honor any scope already requested. Otherwise,
recommend a scope around the next intended change, including dependencies and
boundary cases; ask only about unresolved choices. A small project may fit one
pass; defer unrelated areas. A clean
checkout uses in-place recovery by default. If local work exists, offer isolated
recovery and ask whether that work should be included when the intent is unclear.
Combine unresolved choices into a short exchange and continue independent
inspection while waiting. Do not ask callers to choose flags or output paths.

Check prerequisites and run `ib recover`; it preserves the original snapshot
and chooses tool-managed storage. Use `--isolated` when a separate draft was
requested or existing work must be preserved. Do not stash or discard user work.
Resolve routine setup within the task's permissions. Read the returned
recovery.json for the mode, workspace and claims locations, then read its
inventory and original source. Reuse supplied scope/source decisions;
an automated caller that already provided them needs no intake conversation.
The caller decides which recovered promises to adopt. Recovery does not grant
approval or replace an established baseline.

Aim for a useful first review in one focused session, roughly 30–60 minutes when
setup and tests permit, unless the caller requests more depth. Recover the main
promises, then make one short omissions pass through relevant regression tests
and public entry points. Honor a supplied time limit. Stop with a cited partial
proposal when further progress needs product decisions, new tests, lengthy setup
or broader investigation. Do not expand scope or keep iterating toward perfect
coverage. Rerun costly checks only after a relevant change or resolved blocker.
If setup or tests would overrun the session, retain the draft and mark those
checks unrun with a concrete resumption step instead of repeatedly repairing the
environment. The caller can request a deeper pass later.

The original snapshot is required in both modes. Preserve it throughout recovery,
including when using temporary files for drafting. In-place mode writes proposed
changes to the recorded checkout for normal Git review; isolated mode writes to
the bundle's draft repository. Leave the current branch and HEAD unchanged and
leave edits uncommitted. A working-tree diff is still a proposal, not acceptance.

## Write requirements and identify missing checks

Before drafting, skim developer-supplied resources, public entry points and
relevant tests within scope. Start a small feature table in the proposed Markdown,
with one row per user or system outcome. Recover one row at a time. Follow its
entry point through implementation and assertions, then draft its intent,
requirements, exceptions and gaps before starting the next row. Update the table
as boundaries emerge and link shared rules once across the affected rows.

Follow OFT's reverse-specification evidence order: user-facing documentation,
existing specifications/design, tests, public entry points, then internal code
and configuration. Extract meaningful observable behavior and constraints.
Add design items when they explain decisions; use existing OFT conventions and
avoid redundant layers. Reuse existing IDs for surviving obligations; start new
ones at revision 1. Preserve useful existing structure. Restructure where it
clarifies scattered evidence, not merely to shorten already clear requirements.

Use `intent.md` for outcomes and rationale and `spec.md` for requirements and
property analysis, or maintain the project's established equivalents. Keep shared
definitions, interface/outcome contracts, assumptions, evidence links and open
verification work as sections of the specification. Preserve tool-managed claims
and provenance records; they support recovery without replacing the authored
contract. A separate verification document hierarchy or property catalog is not
required.

Mark rows documented (IDs), deferred (reason/next step), or outside scope.
In the omissions pass,
look especially for boundary/negative cases, retry and lifecycle behavior, and
contradictions with the first pass. Relevant regression assertions can reveal
promises missing from the docs. Record remaining uncertainty instead of estimating
a percentage recovered.

In that same pass, inspect existing invariants and executable properties for the
selected capabilities. Reuse their identities, assertions and generators; record
what they actually check and their domain/assumptions. Identify a few useful
missing properties from the requirements, prioritizing critical logic and known
gaps. Keep these in the existing feature table or claim notes, with linked
requirement IDs, documented/inferred origin, available checks, and the next action.
Keep unresolved product meanings visible in the specification and record uncertain
intent in open_issues. A candidate property is a proposal;
current code or a passing test cannot establish that it is an accepted promise.

When a conflict or missing rationale would change a promise, show the evidence
and ask the developer the question that would settle it. If feedback arrives,
attribute it in the review notes and distinguish a clarification of existing
intent from a requested change. Only inventoried original files can supply
checked citations. Leave unanswered decisions open and continue the draft.
When an inferred condition would exclude a plausible case, state the supported
promise and leave that case open if the available evidence does not settle it.

Check informal notes, inline comments and earlier stakeholder remarks in
developer-supplied documents for unresolved questions or dissenting objections:
verify whether later code or decisions actually settled each one rather than
assuming later specs superseded it, and surface unsettled items in open_issues
or as a question. Likewise, treat any precondition or "must" statement in code
comments, docstrings or dependency interfaces that is not enforced in code as
an unverified premise, not an established fact. Identify who is expected to
enforce it (caller, this component, or an external system or protocol); when
enforcement is delegated to an external system or lower-trust caller and cannot
be verified from available evidence, record it as an explicit assumption or open
question rather than silently inheriting it as a guarantee.

Use the [property-testing workflow](../property-testing/SKILL.md), or its inline
copy, for this discovery and handoff. During recovery, preserve executable tests,
generators, dependencies and runner configuration. Do not install a new testing
library or generate tests as part of the recovery proposal. The shared workflow's
authoring steps apply during authorized implementation, as described below.
Its discovery pass checks producer/consumer outcomes, evidence for completion,
assumptions retained across callbacks or retries, and concrete violating/permitted
traces. Apply it within the selected scope and session budget; record remaining
in-scope obligations rather than shrinking a promise or claiming completeness.

Within that same short pass, try to disprove a few broad or uncertain requirements:
what option, input, platform or interaction could make the sentence false? Do not
stop auditing an operation's unchecked inputs or external-system premises after
finding a single local implementation defect; check input-validation and
trust-boundary assumptions independently of arithmetic or control-flow bugs. Use
existing evidence first; a small temporary probe may resolve uncertainty without
adding project tests or extending the session. For example, "dotenv values round-trip
unchanged" may overstate evidence that escaping preserves text: subsequent
interpolation can change the loaded value. If the original docs promise the broader
behavior, cite the contradiction in open_issues rather than silently narrowing it.
For an inferred claim, state only the supported conditions and retain uncertainty.

When recovering a Python subsystem with sibling subclasses, dispatch slots or
prefix-dispatched handler families (such as `_print_*`, `_eval_*`, `visit_*` or
`handle_*`), you may run the optional read-only `ib peers` command on the
scoped files (with `--focus` for key symbols) to surface structural peer groups
and sibling implementation asymmetries. Treat any peer-specific check, omission
or exemption as a falsifiable assumption rather than an automatic defect or
accepted rule: verify reachability, callee infallibility and documented intent
before claiming a defect or narrowing a promise. When sibling peers diverge
without documented rationale, record the discrepancy in `open_issues` with a
concrete contrasting case rather than silently generalizing one peer's behavior.

Split clauses when their origin, implementation or verification differs materially.
A linked happy-path test must not hide an untested limit or another channel's
behavior. Keep partial evidence in claim notes and unresolved obligations in
open_issues. Choose verification types appropriate to the promise: provider
operations and device setup may need manual evidence rather than unit tests.
Never invent a manual-verification marker without the corresponding artifact.

## Record citations and requirement changes

Read the bundle's original `source/` files for citations. Within selected Markdown
specification paths, add native OFT IDs and `Needs:` metadata, reorganize or rewrite
documents, and move or consolidate content when useful. Keep original paths in
specification_paths when moving/deleting documents so their IDs remain accounted
for; select a containing input directory if an old file disappears.
Record substantive edits in claims.json's document_changes with original citations,
a summary, and whether meaning is preserved, changed or uncertain. Preserve
exceptions, thresholds, negative requirements and must/should distinctions.
Do not resolve ambiguity by inventing intent or silently dropping an obligation.

Account for each original OFT ID. The checker matches unchanged identity/content
automatically, including moves. For rewrites, revisions, splits, merges or removals,
provide requirement_mappings with target IDs and reasons. A proposed removal uses
an empty target list. These explanations are pending review, not authorization to
weaken a promise. Record contradictions and possible meaning changes visibly;
never label a recovered or inferred requirement as newly approved.

Add or retarget standalone coverage comments beside the code and test assertions
that support them. Preserve all non-annotation source/test lines and existing file
modes. Capture unimplemented promises, undocumented behavior and disagreements in
claims.json. Documentation that is itself executable or used as a test fixture
must retain that behavior; keep it outside the editable specification scope.
Test names and copied documentation alone do not establish behavioral coverage.

For each selected OFT requirement/design item, record whether intent was
documented or inferred, exact original source citations, and relevant uncertainty.
Never label inferred current behavior as historically approved intent. Agreement
between generated docs, code and tests may reflect one shared mistaken assumption.
Avoid numerical confidence claims without a calibrated basis.

Prepare the proposed `.intentbond/scope.json` using the existing IntentBond
scope format, including the project's real test command. The evidence inventory
is broader context; the scope selects the actual bounded trace and test policy.
Before finalizing it, identify which source documents remain maintained descriptions
of recovered behavior. Include those living documents (for example, the README)
in specification_paths and inputs even without OFT IDs, so later edits receive
specification review. Historical evidence such as old changelog entries can remain
citations without becoming maintained specifications. Keep executable docs under
the behavioral protections above.
Follow relevant implementation dependencies far enough to include the mechanisms
behind recovered promises, or record the boundary; avoid selecting only files
already annotated. Include the runners needed for linked tests across stacks.
Use existing aggregate commands or tests.reports for multiple JUnit outputs;
record suites left unexecuted. Recovery does not add new test runners or tests.
When execution traceability is requested, read the matching package's
[execution-link reference](../intentbond/references/execution-links.md) before
reporting a gap. `tests.execution_links` already joins explicit JUnit `oft_id`
metadata and can require named artifacts to pass. Inspect existing producers and
configuration; distinguish an unconfigured integration from an absent tool feature.
If a producer or test edit is needed, record it as follow-up development rather
than altering historical test evidence during recovery.
For missing behavior/tests, preserve the gap and report it. Bug repairs and new
characterization tests are separate tasks, not recovery shortcuts.

## Check and review the proposal

Use `ib recover-check --preflight` after drafting to check edits, citations and
OFT import/links before expensive tests. Exit 5 means preflight was otherwise clean
but tests were not run; it is not passing validation. Fix inexpensive authoring
mistakes; retain genuine evidence gaps. Prefer the default durable storage; use
temporary locations for tooling/drafting, not the sole retained snapshot/results.

Run `ib recover-check` in an active in-place workspace, or supply `--recovery`
with the bundle path. The tool chooses a fresh result directory each time.
Inspect the current invocation's result, OFT/test logs and proposal.patch. Exit 4
means automation passed but the entire proposal still needs review, including
open issues and citation meaning. Other nonzero exits cannot establish a valid
baseline. Repair draft mistakes within scope; report missing prerequisites and
unresolved contradictions without removing obligations just to obtain a pass.

In the final diff review, check each added or retargeted marker against its nearby
function, branch or assertion. For example, a link for "empty values are accepted"
beside the double-quoted-value branch does not establish empty-value handling;
place it beside the actual empty-value path or assertion, or record missing support.
Review the inserted comments, not the whole repository again; keep this within the
same omissions/review pass and session budget.

Present the result in plain language: the features documented and the scope,
documents added, rewritten, moved or removed, implementation/test files receiving coverage
comments, and checks that passed or failed. Explain that behavior and test
assertions are preserved; missing tests and bug fixes are follow-up work.
Highlight inferred or disputed intent, changes in meaning, removed/split/merged
obligations and unresolved gaps that need decisions. Walk through
documentation-review.json alongside the diff. Accounting for existing IDs does
not prove that every obligation in unstructured prose was recovered; state the
remaining completeness uncertainty instead of claiming exhaustive extraction.
Point to working-tree changes in in-place mode and the proposed patch in isolated
mode. Start with the generated recovery-review.md, then link the feature table,
requirements, provenance and validation results so the
caller can inspect them without navigating JSON unaided. A partial recovery
should still explain what was found and what prevents a validated baseline.
The report distinguishes proposal checks from tracing/tests. A useful partial
proposal can finish this recovery task while still failing the development gate;
review acceptance does not waive missing evidence. Retain the complete bundle
and result directories with the review handoff; Git metadata is local, not pushed.

## Review and continue authorized work

Use the caller's existing commit/merge/review workflow. In-place edits already
exist; do not reapply proposal.patch. For an isolated proposal, transfer selected
changes to the matching original source within the task's authorization.
Follow the [retention procedure](references/recovery.md#bundle-and-proposed-edits)
for provenance, source and check results. Keep unresolved questions in maintained
documentation or the issue tracker, and validate source again after any cleanup.

If implementation is already authorized, preserve recovery evidence and a
pre-implementation snapshot for comparison, then continue on the working branch.
Use ordinary `ib check` against that snapshot with the caller-authorized scope,
and review the combined change through the existing workflow. A checkpoint commit
alone does not establish acceptance. Ask only about unresolved intent or scope.
Use the property-testing workflow for selected test improvements; never cite new
tests as historical recovery evidence. A recovery-only task ends with its proposal
and findings. Passing checks do not establish adoption.

This workflow is informed by OpenFastTrace's reverse-specification procedure at
4.9.0; the source and intentional differences are documented in the reference.
