# IntentBond specification

This is the maintained technical product contract. The user outcomes and design
direction are recorded in [intent.md](intent.md). Each requirement below links
to the intent it supports through OFT `Covers`, and to its implementation and
tests. These links express refinement, and review assesses
whether the technical promise serves the intended outcome.

The [repository scope](../.intentbond/scope.json) selects the
checking policy, including `examples/` as additional review paths outside the
product trace graph.

## Checking scope

The repository scope imports runtime code, all Python tests, maintained guides,
packaged skills and build/test configuration. `examples/` is selected through
`review_paths`; its files are captured and used by existing tests, while its
illustrative requirements stay outside the product graph.
The implementation root is also selected through `review_paths`, so implementation-only
edits require review. Revision increases remain an optional project policy;
this repository leaves them to review while OFT checks exact reference revisions.
The command runs the existing Python suite with the committed opt-in pytest 9.1.1
adapter and a fresh JUnit report. The scope governs ordinary `ib check` runs;
CI automation is configured separately in [.github/workflows/ci.yml](../.github/workflows/ci.yml).
CI and secret scanning run on pull requests, pushes to `main`, and manual dispatch;
new PR updates cancel older runs of the same workflow for that PR. See
[validation](validation.md) for the Python matrix and separate example jobs.

The separate [secret scan](../.github/workflows/secrets.yml) scans fetched Git
history with upstream rules and a synthetic detection self-check. Package builds
start from clean source; local build caches are not release inputs. These release
checks do not sanitize the test logs, patches or source included in evidence.
See [sharing evidence](contract.md#sharing-evidence) for that separate review.

IntentBond checks its own requirements and tests. Results identify the exact
source checked and the tests run; they do not provide independent certification.
Coverage comments connect requirements to implementation and assertions. Review
assesses whether those links and assertions adequately support each promise.

## Maintaining the specification

For each commit, keep affected promises, reference documentation, implementation,
and test assertions consistent through the [development workflow](../CONTRIBUTING.md#make-a-change).
Update this contract as behavior evolves, following its links back to intent when
the desired outcome or rationale changes. A document move or added intent link
does not change an existing behavioral promise or its identity. Keep current
limitations and follow-ups in this contract.

Keep IDs stable for continuing promises, including document moves. Several clauses
can describe the outcomes or exceptions of one operation. Consider a split when
one promise needs to evolve independently, following the
[granularity guide](requirement-granularity.md).

The packaged authoring, recovery, property-testing and model-checking guidance
keeps authored property analysis in the existing intent/specification documents.
Properties refine their requirements in place; shared definitions, interface
contracts, assumptions and remaining obligations use referenced sections. Native
tests, models, proofs and generated results remain linked artifacts. The
[discovery pass](../intentbond/skills/property-testing/SKILL.md#discover-and-review-properties)
examines positive evidence, retained assumptions, nonvacuity and composition while
preserving proposal status and source/evidence limits. Shared
[translation guidance](../intentbond/skills/property-testing/references/formalization.md)
accounts for selected behavioral clauses, missing and extra restrictions, local
ambiguity, observation semantics and preserved obligations during evolution.
Optional [decomposition](../intentbond/skills/property-testing/references/decomposition.md)
maps selected intermediate obligations to actual code boundaries, retaining caller
checks and explicit composition assumptions. Premise witnesses can address concrete
vacuity or masking concerns; neither technique establishes general test adequacy.
Optional [generator reach review](../intentbond/skills/property-testing/references/generator-reach.md)
examines structural exploration limits and observed state witnesses.
[Mutation diagnosis](../intentbond/skills/property-testing/references/mutation-diagnosis.md)
separates missing execution, ineffective mutations and oracle gaps, attributing
detection to the targeted fault in the same trace. These procedures use the
existing runner, requirement identities and evidence flow.
This is authoring guidance,
not a new runtime schema or an automated guarantee of property adequacy.

The packaged [formal verification workflow](../intentbond/skills/intentbond/references/verification.md)
applies when requested or adopted through project instructions. Those instructions
select the verifier and affected scope. Agents derive obligations from maintained
requirements, identify the checked implementation or model and its correspondence,
maintain proofs and boundary tests with code, and replay native checks. They check
actual proof dependencies and verification settings against the project's trust
policy, retaining unresolved outcomes for failed or missing required audits. Missing
obligations and changes to assumptions or guarantees remain visible for normal
semantic review. The [Rust/Verus worked example](../examples/rust-verification)
checks an executable cursor decision and tests its caller. Its qualification
demonstrates detection of implementation and caller defects with distinct proof
and test outcomes.

## Feature map

Each mapped requirement has supporting implementation and test links. The map
also identifies deferred areas and evidence limits. All IDs use
`req~ib-…~1`.

| Capability | Requirements | Boundary or review focus |
| --- | --- | --- |
| Requirement discovery | discovery-state, discovery-conversation, discovery-rationale, discovery-records, discovery-reconsider, discovery-open-items, discovery-reconcile, discovery-proposal, discovery-chopin, discovery-interface | Conversational elicitation, decision records and review-only patches. Optional Chopin import. |
| Baseline and policy | policy-source, baseline-selection | External-policy trust; further ambiguous-merge-base and schema cases. |
| Tracing and revisions | coverage, revision-policy, empty-scope, python-annotations, lean-annotations | Python and Lean comment views preserve source locations; other languages keep OFT recognition. |
| Source capture | source-identity, safe-symlinks, source-stability | Preserve exclusions and the change-then-restore observation limit. |
| Test results | junit-completion, fresh-reports, report-merge, command-results, pytest-subtests, check-progress | Parent/subtest counts are separate; pin and plugin compatibility remain explicit. |
| Individual execution | execution-associations, required-execution | The scope does not require individual execution metadata. |
| Evidence and review | evidence-verification, change-review, boundary-report, review-selection | Review fixtures without importing their illustrative requirements; producer trust remains external. |
| Inspection and impact | explain-context, impact-report, draft-reporting | Draft/coverage/trace/review states stay separate; no review-time benefit measured. |
| Python peer inspection | python-peer-inspection | Optional read-only Python AST cues for sibling methods, handlers, fields and callers; syntactic only, neither proof nor check gate. |
| Development review | review-observations, review-worklist | Derived gaps and hubs, source-bound local progress; no additional approval authority. |
| Change preservation | change-guard-policy, change-guard-preservation, change-guard-checks | Optional caller-pinned declaration; retained checks and protected paths, without semantic approval. |
| Python behavioral comparison | python-comparison-policy, python-comparison-observations, python-comparison-retention | Optional preserved-output comparison against an accepted baseline; finite domains and trusted pure functions. |
| Python validation test generation | validation-contract-generation, validation-contract-execution | Opt-in finite acceptance tests from caller-reviewed contracts; unsupported semantics refused, no automatic requirement inference or approval. |
| Validation-contract repair adapter | validation-repair-preparation, validation-repair-execution | Explicitly frozen contract cases feed bounded repair and retained regressions; caller-selected actor and unchanged native limits. |
| Recovery | recovery-preservation, recovery-clean-start, recovery-citations, recovery-edits, recovery-lineage, recovery-draft-status, recovery-preflight | Citation validity does not prove faithful or complete extraction. |
| Alloy | alloy-assertions, alloy-witness | Native bounds; remaining manifest/input-binding/error contracts need decomposition. |
| SMT | smt-assumptions, smt-outcomes | Results concern the encoding, not automatic equivalence to application behavior. |
| CHC/Spacer | chc-certificates | Invariant/trace obligations do not establish liveness or application equivalence. |
| Packaging, installation and platforms | Deferred | Existing CI jobs are not replaced by this local Python check. |
| Agent extraction and semantic review | Packaged guidance; semantic enforcement deferred | Review independent guarantees, boundary outcomes, retained assumptions and composition. Preserve unresolved definitions and evidence limits in the specification; automation does not certify the resulting statements. |
| Example applications / external IntentMade integration | Outside product requirement graph | Examples remain captured and selected for review; external integration is a separate project. |

## Existing properties and follow-ups

These checks cover selected behaviors and input domains. The follow-ups identify
ways to strengthen their coverage.

| Requirement(s) | Existing checks and domain | Potential follow-up |
| --- | --- | --- |
| source-identity | Snapshot properties: 1–4 selected paths, bytes up to 32, executable modes; 30 examples per property. | Medium: broader path/link combinations while retaining deterministic symlink cases. |
| junit-completion, report-merge, pytest-subtests | Generated merges: 1–4 reports, 1–12 final outcomes each; 100 examples. New serial producer regressions cover repeated contexts, failures, skips and setup/teardown errors. | Medium: decide supported parallel/retry/plugin combinations before extending producer guarantees; preserve omission rejection. |
| revision-policy, change-review, review-selection | Generated revisions and bounded lifecycle edits; review-only fixture selection and trusted-policy mismatch regressions. | Medium: assess mixed policy changes and file moves; keep trust and review scope explicit. |
| python-annotations, recovery-edits | Comment/string, physical-line, encoding, malformed-input and source-preservation regressions. | Medium: review additional supported Python lexical forms and executable-document boundaries before broadening guarantees. |
| draft-reporting | Native OFT checks cover linked drafts with no uncovered types and drafts with a genuinely missing test link. | Review whether wording makes the distinction clear to maintainers; no user-study result is claimed. |
| recovery-citations, recovery-lineage | Exact citation and original-ID accounting regressions. | High: inspect the map for omitted exceptions, combined clauses and unjustified links; automation cannot perform this semantic review. |

## Requirements

### Preserve optional discovery sessions
`req~ib-discovery-state~1`

An optional external JSON session must retain a goal/cluster, advisory decision
budget, stable decision IDs, distinguishing cases, alternatives and consequences,
assumptions, dependencies, source references, answers, rationale and reported
provenance. Keep observed behavior, inferred intent and reported accepted promises
distinct; retain modality and per-stakeholder preference order, ties and unknown
comparisons separately from hard constraints. Preserve conflicting answers until
explicit resolution. Support proposed, unresolved, settled, deferred, superseded
and reopened states, and retain definition/answer/event history across resumption.
Mutations must reject stale revisions and conflicting event reuse; exact replay
must not duplicate an answer. Failed operations must leave stored state intact.

Covers:
- `intent~ib-discover-promises~1`

Needs: impl, utest

Implementation: [discovery.py](../intentbond/discovery.py).
Assertions: [test_discovery.py](../tests/test_discovery.py).
Documentation: [discovery](discovery.md) and [elicitation skill](../intentbond/skills/discover-requirements/SKILL.md).

### Interview in the current conversation
`req~ib-discovery-conversation~1`

Use the same conversational skill by default in Codex and Claude Code.
Provide explicit installation for either or both agents without replacing
other skills. A user can start in ordinary language without a document title,
special command or hosted service. Reuse existing answers in the checkout.
Keep local sessions outside the repository and list them by checkout.

Show the decision limit up front and ask one neutral question at a time.
Before asking, present a small case, known current behavior and consequences
in language the stakeholder can understand without reading code. Distinguish
observations from promises. Allow a custom or conditional answer, uncertainty,
deferral and an early stop. Prioritize risk, likely effect on the preferred
design, dependencies and effort. Clarify material exceptions before drafting
the affected rule. Leave unresolved work visible in the recap.

In a default interview, aim for five or fewer decisions. At five, ask up to
two additional material questions without a separate permission step. Require
an explanation of what could change for each additional decision. At seven,
recap and carry remaining cases forward. A new note or a replay consumes no
additional slot. Older sessions without an explicit limit keep advisory budgets.

Example: A receipt may already have arrived. Explain the current retry policy
and the risks of duplicates and missing receipts before asking. If the fifth
answer exposes a case where the buyer could be charged twice, raise that case
now. After the seventh, record it for the next round.

Covers:
- `intent~ib-discover-promises~1`

Needs: impl, utest

Implementation: [agent setup](../intentbond/discovery_client.py) and
[session handling](../intentbond/discovery.py).
Guidance: [interview skill](../intentbond/skills/discover-requirements/SKILL.md).
Assertions: [conversation tests](../tests/test_discovery_conversation.py).

### Capture a reason with the original answer
`req~ib-discovery-rationale~1`

Invite an optional reason alongside the decision. A choice alone completes
the answer. If the stakeholder gives no reason, leave it absent. Never
infer one from the selected option or ask a separate question to obtain it.

Example: “B” records the choice alone. “B because a second prompt interrupts
the interview” also records the reason. Both answers advance immediately.

Covers:
- `intent~ib-discover-promises~1`

Needs: impl, utest

Implementation: [decision records](../intentbond/discovery_records.py).
Assertions: [conversation tests](../tests/test_discovery_conversation.py).
Decision record: [discovery decisions](decisions/discovery.md).

### Preserve distinct alternatives in a decision record
`req~ib-discovery-records~1`

Propose a concise versioned decision record for review with the project
documents. Link each decision to the requirement or requirements it informs.
Include the choice and any stated reason. Keep raw conversations and personal
attribution outside this record. Consolidate equivalent alternatives while
preserving differences in meaning. Mark an alternative as rejected only when
the stakeholder explicitly ruled it out. Preserve the scope of the rejection.
Preserve inline code in public prose without introducing headings, raw HTML or
requirement declarations from the supplied text.

Example: A stakeholder combines two options and rules out a separate prompt.
Record the combined choice and the explicit exclusion. The suggestion to
generate reasons automatically remains unselected unless explicitly rejected.
The proposal confers no approval.

Covers:
- `intent~ib-discover-promises~1`

Needs: impl, utest

Implementation: [decision records](../intentbond/discovery_records.py).
Assertions: [conversation tests](../tests/test_discovery_conversation.py).
Decision record: [discovery decisions](decisions/discovery.md).

### Explain why a rejected option is relevant again
`req~ib-discovery-reconsider~1`

When a verified change gives a reason to revisit an explicit rejection,
explain what changed since the rejection and why it matters. If the original
reason is missing, say so without guessing. Raise the option during the
interview if it could materially affect the decision at hand and a slot
remains. At the limit, carry it forward to the next round. For other changes,
include it in the recap. Raising an option leaves the rejection in force
until explicitly changed.

Example: A previous limitation no longer applies. If it affects the choice
being made, explain the change now, even if nobody recorded the original
reason. If it concerns a different feature, flag it in the recap.

Covers:
- `intent~ib-discover-promises~1`

Needs: impl, utest

Implementation: [decision records](../intentbond/discovery_records.py).
Assertions: [conversation tests](../tests/test_discovery_conversation.py).
Decision record: [discovery decisions](decisions/discovery.md).

### Keep open questions and deferred opportunities distinct
`req~ib-discovery-open-items~1`

Include both kinds of open items in the proposed versioned project records.
Link unresolved questions to the requirements whose meaning they could
change. Keep deferred opportunities in a separate list outside the
specification. Preserve their context for later review. Neither kind of
item establishes an accepted requirement.

Example: A fresh checkout after review shows an unanswered policy question
alongside a link to the affected rule. A future improvement appears in the
separate opportunities list and introduces no obligation in the specification.

Covers:
- `intent~ib-discover-promises~1`

Needs: impl, utest

Implementation: [decision records](../intentbond/discovery_records.py).
Assertions: [conversation tests](../tests/test_discovery_conversation.py).
Decision record: [discovery decisions](decisions/discovery.md).

### Reconcile decisions against current sources
`req~ib-discovery-reconcile~1`

Bind a decision to whole UTF-8 files or declared Markdown requirement sections
and their contents; allow missing files for projects without documents. Reading
a session must expose changed bindings and reopen affected decisions and settled
dependents, preserving independently bound settlements. Editing the case,
assumptions, alternatives or dependencies must not inherit settlement. Rebinding
requires a fresh answer; a previously imported saved snapshot cannot establish
settlement of the changed definition. This is read-time detection, not a watcher.

Covers:
- `intent~ib-discover-promises~1`
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

Implementation: [discovery.py](../intentbond/discovery.py), [discovery_chopin.py](../intentbond/discovery_chopin.py).
Assertions: [test_discovery.py](../tests/test_discovery.py).
Documentation: [session operations](../intentbond/skills/discover-requirements/references/session.md).

### Propose requirement changes without granting acceptance
`req~ib-discovery-proposal~1`

For selected current settled decisions whose dependencies are also settled,
generate a review-only patch replacing exact unique text within linked source
sections/files, or creating a linked missing document. Retain the source and
decision bindings with the proposal. A separate new Markdown decision record may
be chosen at proposal time with empty prior text, without binding it to a decision
or reopening settlement. Revising an existing record requires a whole-file source
binding on a selected decision and exact unique nonempty prior text. An existing
empty file does not qualify as a new record. Never write repository sources or grant
approval through discovery operations. A recap must expose effective status,
stale sources, conflicts, blocked dependencies, budget and the next eligible
decision. These records are advisory; maintained project documents retain
authoritative promises. Semantic fidelity of proposed text requires review.

Covers:
- `intent~ib-discover-promises~1`
- `intent~ib-review-decisions~1`

Needs: impl, utest

Implementation: [discovery.py](../intentbond/discovery.py).
Assertions: [test_discovery.py](../tests/test_discovery.py),
[conversation tests](../tests/test_discovery_conversation.py).
Documentation: [discovery](discovery.md).

### Reuse native Chopin decisions
`req~ib-discovery-chopin~1`

Import one native single-question card from canonical read_plan Questionnaire
markup or a structured DecisionSnapshot, binding document/card identity and
document revision to an IntentBond decision. Require the registered question
and selected alternative to agree; preserve the imported source and attribution.
Reject stale/conflicting revisions, mismatched identity and structured answered
snapshots marked paused or draft-in-progress. Repeated snapshots must not duplicate
answers or undo local deferral. Preserve reopening history; uncertainty, written
answers without explicit interpretation and cancellation must not become agreement.
Account attribution must not be represented as independently verified human input.
Native UI lifecycle and draft handling remain Chopin's responsibility; importing
does not edit cards or accept specification changes.

Covers:
- `intent~ib-discover-promises~1`
- `intent~ib-review-decisions~1`

Needs: impl, utest

Implementation: [discovery_chopin.py](../intentbond/discovery_chopin.py).
Assertions: [test_discovery.py](../tests/test_discovery.py).
Documentation: [native Planner workflow](../intentbond/skills/discover-requirements/references/chopin.md).

### Expose discovery through CLI and native Planner tooling
`req~ib-discovery-interface~1`

Expose the same optional session operations through `ib discover` with JSON
input/output and a newline-delimited stdio MCP tool configured for a fixed
repository and external state directory. Provide initialization, tool discovery,
structured results and recoverable tool errors. No solver or browser is required
for the CLI. The packaged elicitation skill must be available with its session
and native Chopin references. This interface does not attach external coding
agents to Chopin or provide a new UI.

Covers:
- `intent~ib-discover-promises~1`

Needs: impl, utest

Implementation: [cli.py](../intentbond/cli.py), [discovery_mcp.py](../intentbond/discovery_mcp.py).
Assertions: [test_discovery.py](../tests/test_discovery.py).
Documentation: [discovery](discovery.md).

### Expose review observations without inferring completeness
`req~ib-review-observations~1`

Impact must expose exact imported artifacts in changed files, native OFT coverage
gaps, required execution gaps, and resolved immediate-link degrees and neighbors.
Distinguish trace exclusions, files outside tracing, deleted files and selected
files without imported artifacts. Explain must expose the selected item's degree
and retain existing execution outcomes. Counts are observations, not correctness,
missing-requirement judgments or additional approval gates. Retained execution
associations must be validated against their original JUnit/OFT artifacts.

Covers:
- `intent~ib-understand-change~1`
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Implementation: [inspection.py](../intentbond/inspection.py), [impact.py](../intentbond/impact.py),
[explain.py](../intentbond/explain.py). Assertions: [test_review_observations.py](../tests/test_review_observations.py).
Documentation: [development review](development-review.md).

### Freeze and resume source-bound review progress
`req~ib-review-worklist~1`

Optional review worklists must enumerate changed captured files, artifacts on
those files or in changed declarations, and their immediate graph neighbors.
Retain baseline context for changed/removed artifacts and show identical unchanged
neighbors once. Bind progress to the frozen plan, exact evidence bytes, source
manifests and trusted checking scope. Resume and recording must match the current
worktree and original baseline/policy without rerunning tests, models or OFT.
Refuse different evidence or source; a new context starts pending with no inherited
completion. Preserve reviewed/deferred notes and explicit reopening. Detect omitted,
duplicated or reordered progress entries; deferred work remains incomplete. Writes
must be atomic and concurrent writers refused. Files stay outside the source and
evidence bundle. Progress is local and unsigned, not a trusted assurance review,
acceptance decision or proof of exhaustive impact review.

Covers:
- `intent~ib-resume-review~1`
- `intent~ib-review-decisions~1`

Needs: impl, utest

Implementation: [worklist.py](../intentbond/worklist.py). Assertions: [test_worklist.py](../tests/test_worklist.py).
Documentation: [development review](development-review.md).

### Bind the optional change guard to caller intent and source
`req~ib-change-guard-policy~1`

Prepare an optional per-change declaration from the caller's explicit starting
commit, trusted checking scope and retained OFT evidence. Reference existing
requirement IDs/revisions and selected execution artifacts rather than copying
requirement prose into another catalog. Freeze all selected baseline requirements
as preserved except explicit changes/removals; omission cannot remove an obligation.
Reject unknown references, overlapping actions and protected/support paths that
select no captured baseline source. Store the plan outside source and evidence;
checking requires its SHA-256 retained separately by the caller. Candidate edits
cannot supply a replacement plan digest or adopt their own checking policy.

Match the plan's baseline and policy, retained evidence and actual candidate
source on each check. Diagnose changed baseline, changed policy and stale evidence
separately. Reject altered plans and invalid evidence. Native passing evidence must
still pass existing verification, and native rejection or pending review cannot
be cleared by the guard. Ordinary check/verify remain unchanged without opt-in.

Covers:
- `intent~ib-review-decisions~1`
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Implementation: [change_guard.py](../intentbond/change_guard.py).
Assertions: [test_change_guard.py](../tests/test_change_guard.py).
Documentation: [change guard](change-guard.md).

Evidence limit: The caller must control the expected digest and policy. Local
unsigned records do not authenticate a producer or prevent a caller from choosing
a different declaration. Matching snapshots cannot detect transient edits restored
between observations; environment and uncaptured dependencies remain outside them.

### Preserve declared requirements and protected edit boundaries
`req~ib-change-guard-preservation~1`

Compare existing OFT declarations and complete captured file inventories against
the frozen change declaration. A missing preserved or changed requirement is a
failure; an explicitly authorized removal is reported separately. A preserved
declaration's changed text, revision, Needs or links requires reassessment, without
claiming its meaning is wrong. Pure location changes are permitted. Authorized
additions must match their declared IDs/revisions; undeclared additions and unapplied
removals remain review observations. Content, mode, deletion and new-child changes
inside explicit protected paths fail preservation. Source refactoring elsewhere
can pass when the retained checks pass and no other obligation is unresolved.

Covers:
- `intent~ib-preserve-purpose~1`
- `intent~ib-understand-change~1`

Needs: impl, utest

Implementation: [change_guard.py](../intentbond/change_guard.py).
Assertions: [test_change_guard.py](../tests/test_change_guard.py) pairs protected
API edits and dropped declarations with allowed label changes, equivalent
implementation refactoring and authorized requirement changes/removal.
Documentation: [change guard](change-guard.md).

Evidence limit: Protected paths are explicit literal files/directory prefixes,
not an inferred semantic boundary. Uncaptured requirements and behavior outside
selected assertions are not automatically discovered.

### Retain regression obligations through candidate changes
`req~ib-change-guard-checks~1`

Each selected baseline execution artifact retains its exact identity/revision
and must have passing source-bound execution observations in the candidate.
Missing, skipped, unobserved, mixed, failed or ambiguous outcomes cannot pass the
guard. A preserved requirement without a current execution link to a selected
retained check is explicitly unchecked. A passing suite alone cannot fill this gap.
Changes to a selected check's baseline/candidate source file or declared support
paths require assertion reassessment even when the modified check passes. Reuse
native OFT relationships and execution evidence; do not rerun tests in the guard
or claim automatic assertion equivalence. Retain distinct requirement, path and
check diagnostics with the plan, source, policy and evidence identities.

Covers:
- `intent~ib-trust-evidence~1`
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

Implementation: [change_guard.py](../intentbond/change_guard.py).
Assertions: [test_change_guard.py](../tests/test_change_guard.py) includes an
off-by-one expiry regression, a weakened boundary assertion that passes, skipped
and removed checks, missing associations and a changed test producer.
Documentation: [change guard](change-guard.md).

Evidence limit: Whole selected files are checked conservatively; harmless edits
to these files still need reassessment. Support paths are caller-selected, not
an exhaustive dependency analysis. Passing observations establish neither complete
case enumeration nor semantic adequacy.

### Bind optional assurance to a change and trusted policy
`req~ib-assurance-context~1`

Optional assessment must bind versioned context, evidence observations, review,
and decisions to exact source, policy, and invocation identities. Reject unknown
contract versions/fields and policy mismatch. Preserve separate satisfied,
failed, incomplete, and decision-pending obligations; passing execution cannot
satisfy a missing required decision. Assessment grants no acceptance authority.
Existing check/verify behavior and evidence formats remain compatible.

Covers:
- `intent~ib-trust-evidence~1`
- `intent~ib-review-decisions~1`

Needs: impl, utest

Implementation: [assurance_contract.py](../intentbond/assurance_contract.py),
[assurance.py](../intentbond/assurance.py). Assertions: [test_assurance.py](../tests/test_assurance.py).

### Reuse semantic review accounting across workflows
`req~ib-assurance-review~1`

Portable assessment must require exact scoped repository/path accounting,
resolve cited requirement IDs/revisions against the supplied source index, and
retain missing/uncertain traceability and intent conflicts. A satisfied review
label cannot erase these outcomes. Apply caller-trusted reviewer restrictions
and preserve unknown independence. Structural validation does not establish
semantic relevance, producer authentication, or approval authority.

Covers:
- `intent~ib-review-decisions~1`

Needs: impl, utest

Implementation: [assurance_review.py](../intentbond/assurance_review.py),
[assurance.py](../intentbond/assurance.py). Assertions: [test_assurance.py](../tests/test_assurance.py).

### Offer optional declarative process profiles
`req~ib-assurance-profile~1`

Lightweight and AI-native SDLC profiles must require no new document roles by
default. For supplied task artifacts, the SDLC profile protects accepted intent,
specification, and acceptance contents while allowing current plans to evolve.
Custom named profiles may require/protect selected roles. Profiles must be
versioned trusted policy data, never candidate-selected executable plugins.

Covers:
- `intent~ib-adopt-existing-project~1`
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

Implementation: [assurance.py](../intentbond/assurance.py). Assertions: [test_assurance.py](../tests/test_assurance.py).

### Assess existing evidence at a standalone source boundary
`req~ib-assurance-source~1`

Standalone assessment must validate baseline/candidate contents, declared regular
artifacts, complete selected changed paths, and applicable designated check
evidence using existing verification without rerunning tests or OFT. Reject
another invocation's bundle, invented retained requirement indexes, and changed
source/policy. Preserve pending specification/test review. Without OFT evidence,
execution and traceability remain unestablished; source assessment needs no Java
or factory. Caller-selected accepted hashes and unsigned producer records remain
external trust assumptions.

Covers:
- `intent~ib-trust-evidence~1`
- `intent~ib-adopt-existing-project~1`

Needs: impl, utest

Implementation: [assurance.py](../intentbond/assurance.py).
Assertions: [manual boundary](../tests/test_assurance.py),
[real check evidence](../tests/test_assurance_evidence.py).

`Needs: impl, utest` requires structural links to implementation and tests; it
does not mean one assertion proves the whole statement.

### Use the selected baseline policy
`req~ib-policy-source~2`

Ordinary checks and verification read `.intentbond/scope.json` from the resolved baseline commit.
Recovery checks read the proposed policy from the recovery workspace. In each case,
use the legacy root `scope.json` only when the namespaced path is absent. An invalid
selected policy is an error. Candidate policy edits cannot change the baseline rules.
An explicit `--scope` selects the supplied file as-is. For check and verify, a caller may pin the accepted canonical scope digest. A mismatch is an error before the check runs tracing or tests, or verification accepts evidence.

Covers:
- `intent~ib-review-decisions~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/config.py](../intentbond/config.py), [intentbond/runner.py](../intentbond/runner.py), [intentbond/recovery.py](../intentbond/recovery.py).

Existing assertions: [test_cli_default_scope_cannot_be_weakened_by_candidate_edits](../tests/test_workflow.py); [test_cli_missing_baseline_scope_does_not_fall_back_to_worktree](../tests/test_workflow.py); [test_cli_invalid_baseline_scope_does_not_fall_back_to_valid_worktree_file](../tests/test_workflow.py).

Evidence limit: Trust in the caller-selected external policy remains an assumption, not a filesystem-location guarantee.

### Resolve the default comparison baseline
`req~ib-baseline-selection~1`

Without --base, use existing refs to select the unique merge base of HEAD and the default branch, preferring its local tip when available. On that branch or detached HEAD use HEAD. Require an explicit baseline when the default branch or a unique merge base cannot be determined; do not fetch refs.

Covers:
- `intent~ib-understand-change~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/cli.py](../intentbond/cli.py).

Existing assertions: [test_cli_branch_default_includes_commits_and_edits_using_original_scope](../tests/test_workflow.py); [test_cli_remote_default_branch_uses_local_tip_when_available](../tests/test_workflow.py); [test_cli_unknown_default_branch_requires_explicit_base](../tests/test_workflow.py); [test_cli_detached_head_defaults_to_checked_out_commit](../tests/test_workflow.py).

Evidence limit: The documented main/master fallback and ambiguous-merge-base cases still need a dedicated evidence review.

### Validate both graphs and the required coverage
`req~ib-coverage~1`

Both selected versions must pass OFT tracing and the configured coverage floors. Missing implementation/test links and stale requirement revisions remain defects; a candidate cannot waive required Needs by editing its scope.

Covers:
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/runner.py](../intentbond/runner.py), [intentbond/oft.py](../intentbond/oft.py).

Existing assertions: [test_missing_implementation_reference](../tests/test_workflow.py); [test_missing_test_reference](../tests/test_workflow.py); [test_stale_revision_reference](../tests/test_workflow.py); [test_removed_needs_cannot_turn_green_by_editing_candidate_policy](../tests/test_workflow.py); [test_inherited_baseline_defect_is_not_silently_absorbed](../tests/test_workflow.py); [test_java_configuration_notice_preserves_oft_checks_and_logs](../tests/test_workflow.py); [test_java_notice_does_not_hide_oft_import_warning](../tests/test_workflow.py); [test_unmatched_java_notice_remains_an_import_error](../tests/test_workflow.py).

Evidence limit: The Python comment-token importer isolates fixture text; structural links still do not establish assertion adequacy.

### Enforce the optional revision policy
`req~ib-revision-policy~1`

When require_revision_increase is true, changed imported requirement content needs a higher revision and revisions must not decrease. When false, revision changes are left to review; OFT reference revisions are still checked.

Covers:
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/review.py](../intentbond/review.py).

Existing assertions: [test_changed_promise_remains_reviewable_and_needs_higher_revision](../tests/test_revision_properties.py); [test_prose_change_is_pending_review_without_mandatory_revision_bump](../tests/test_workflow.py).

### Keep selected semantic changes pending review
`req~ib-change-review~1`

If automated checks pass, changes selected by specification paths, test paths, additional review_paths or review_globs require external review, including prose and file changes beyond requirement metadata. Passing tests and --allow-pending-review do not clear that review requirement.

Covers:
- `intent~ib-review-decisions~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/review.py](../intentbond/review.py), [intentbond/runner.py](../intentbond/runner.py).

Existing assertions: [test_passing_test_edit_stays_reviewable_without_an_approval_file](../tests/test_workflow.py); [test_pending_review_cannot_be_relabelled_as_success](../tests/test_workflow.py); [test_review_only_fixtures_trigger_bound_review_without_importing_examples](../tests/test_boundaries.py).

### Never report empty scope as successful coverage
`req~ib-empty-scope~1`

An empty selected candidate normally fails. With allow_empty enabled it may report empty (exit 3) only when no other check fails; it does not establish successful coverage or test execution.

Covers:
- `intent~ib-understand-change~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/runner.py](../intentbond/runner.py).

Existing assertions: [test_empty_scope_requires_explicit_non_success](../tests/test_workflow.py).

### Bind checks to captured paths, modes and bytes
`req~ib-source-identity~1`

Capture commit source from Git blobs and working-tree source from tracked files plus nonignored untracked files, including files outside trace inputs. Identify the sorted path/mode/content manifest with the documented canonical SHA-256 digest. Tracing and tests consume the captured candidate; ignored untracked files, Git metadata and external environment inputs are excluded.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/snapshot.py](../intentbond/snapshot.py).

Existing assertions: [test_git_and_archive_agree_before_and_after_staging](../tests/test_snapshot_properties.py); [test_path_bytes_and_mode_each_change_identity_and_restore_exactly](../tests/test_snapshot_properties.py); [test_ignored_noise_is_excluded_but_tracked_ignored_source_is_retained](../tests/test_snapshot_properties.py); [test_git_export_ignore_does_not_omit_source](../tests/test_workflow.py).

Evidence limit: Existing generated cases use 1–4 selected paths and byte strings of at most 32 bytes. Symlinks and concurrent writers are outside that generator.

### Preserve internal symlinks and reject unsafe targets
`req~ib-safe-symlinks~1`

Preserve relative internal symlink target bytes and mode 120000, including dangling internal links. Reject absolute, escaping, cyclic and Git-metadata targets. OFT must import actual files without following aliases; explicitly selected aliases require selection of their actual source paths.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/snapshot.py](../intentbond/snapshot.py), [intentbond/oft.py](../intentbond/oft.py).

Existing assertions: [test_snapshots_preserve_link_bytes_and_modes_including_dangling_links](../tests/test_symlinks.py); [test_unsafe_and_cyclic_links_fail_in_commit_and_worktree_snapshots](../tests/test_symlinks.py); [test_checks_run_with_links_but_trace_each_actual_file_once](../tests/test_symlinks.py); [test_explicit_alias_input_requests_the_actual_path](../tests/test_symlinks.py).

### Reject detected source changes during checking
`req~ib-source-stability~1`

Check captured source and the original candidate around execution. Detected mutations reject the check, and changed or unchecked source suppresses the test attestation. A mutation restored before the final observation is outside this guarantee.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/runner.py](../intentbond/runner.py).

Existing assertions: [test_test_command_repair_cannot_attest_original_broken_candidate_passed](../tests/test_workflow.py); [test_unchecked_source_cannot_produce_a_test_attestation](../tests/test_workflow.py); [test_original_candidate_changes_during_validation](../tests/test_workflow.py).

### Require complete passing JUnit execution
`req~ib-junit-completion~1`

JUnit success requires command exit 0, at least one passing case, and no failures or errors, including suite-level failures. Empty and entirely skipped suites fail. Mixed skips are allowed by default and rejected when allow_skipped_tests is false. Inconsistent reports cannot supply missing execution evidence. Reject XML DTDs and entity declarations regardless of encoding.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/testing.py](../intentbond/testing.py).

Existing assertions: [test_merge_preserves_outcomes_and_completion_policy](../tests/test_report_properties.py); [test_suite_failure_survives_passing_cases_and_merge](../tests/test_report_properties.py); [test_missing_reported_cases_are_rejected](../tests/test_report_properties.py); [test_zero_discovered_tests](../tests/test_workflow.py); [test_skipped_test](../tests/test_workflow.py); [test_doctype_is_rejected_in_supported_xml_encodings](../tests/test_reports.py); [test_supported_xml_encodings_and_predefined_entities_remain_valid](../tests/test_reports.py).

Evidence limit: The generated merge domain is 1–4 reports with 0–12 final outcomes each; it does not cover arbitrary XML or every producer dialect. Producer truthfulness, stable inputs during reads, and caller enforcement of command success remain separate obligations; sampled helper and pipeline checks do not prove their composition.

### Require fresh reports inside the captured candidate
`req~ib-fresh-reports~1`

Every configured JUnit report must be a fresh regular file within the captured candidate. A pre-existing report or a missing output cannot establish a successful run, even if the command exits zero.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/testing.py](../intentbond/testing.py).

Existing assertions: [test_stale_report_is_rejected](../tests/test_workflow.py); [test_missing_report_even_when_command_returns_zero](../tests/test_workflow.py); [test_missing_or_stale_report_is_rejected](../tests/test_mixed_reports.py).

### Retain and combine all configured reports
`req~ib-report-merge~1`

Retain each available fresh regular JUnit original inside the captured candidate,
even when the command fails or another configured JUnit or native Verus report
is missing, unsafe or invalid. Report collection continues after individual
report errors and preserves the command's exit code and timeout diagnostic.
Expose failures from available originals in CLI excerpts. Partial collections
remain nonpassing and cannot establish complete suite counts or execution links.
For multiple outputs, combine reports only after all configured reports have
been retained and validated, preserving failures and completion information.
Verification must reject a missing retained report or a combined report
inconsistent with its retained originals.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/testing.py](../intentbond/testing.py), [intentbond/runner.py](../intentbond/runner.py), [intentbond/check_output.py](../intentbond/check_output.py).

Existing assertions: [test_reports_are_retained_combined_and_verified](../tests/test_mixed_reports.py); [test_failure_or_incomplete_second_report_cannot_hide_behind_first](../tests/test_mixed_reports.py); [test_failed_command_retains_junit_when_downstream_verus_never_runs](../tests/test_mixed_reports.py); [partial report regressions](../tests/test_partial_reports.py); [qualify_early_failure](../scripts/check_rust_example.py).

### Distinguish command success from counted test execution
`req~ib-command-results~1`

Command-format checks record the configured command outcome and logs. Exit zero may satisfy command-format completion, but must not invent case counts or individual skip results.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/testing.py](../intentbond/testing.py).

Existing assertions: [test_command_adapter_uses_real_execution_without_claiming_case_counts](../tests/test_workflow.py); [test_command_results_do_not_gain_test_counts](../tests/test_explain.py).

### Show check timings and optional live output
`req~ib-check-progress~1`

The check CLI displays available recorded OFT import/trace-command and test-command
durations separately, without inventing missing timings or claiming total check
time. Optional `--progress` follows retained test output on stderr during execution.
Default stdout retains the final status/evidence first line. Following must not
rerun commands, modify retained logs, or change timeout behavior, check exit codes
or pending semantic review; display failures cannot replace the validation result.

Covers:
- `intent~ib-understand-change~1`
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [check output](contract.md#check-and-verify-inputs).

Implementation: [check_output.py](../intentbond/check_output.py), [cli.py](../intentbond/cli.py).

Existing assertions: [live output and timing regressions](../tests/test_check_output.py).

### Keep linked execution distinct from suite success
`req~ib-execution-associations~1`

With the optional JUnit execution-link profile, associate observations with exact OFT test-artifact revisions and reject invalid supplied identities. Missing observations stay visible; a passing suite alone does not establish that a linked test ran.
Attribute execution through only native OFT relationships that resolve to the exact
artifact revision. Stale-revision diagnostic relationships must not supply linked
execution for a revised requirement or design artifact.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/execution.py](../intentbond/execution.py).

Existing assertions: [test_unknown_stale_requirement_and_out_of_scope_ids_are_invalid](../tests/test_execution.py); [test_passing_suite_cannot_hide_a_missing_linked_test](../tests/test_execution.py).

Evidence limit: The self-recovery scope does not add execution metadata to existing tests: its added links are structural, while JUnit evidence describes the suite.

### Enforce required linked test observations
`req~ib-required-execution~1`

Each configured required execution key must resolve to exactly one selected candidate test-artifact revision and have a passing observation. Missing, skipped, ambiguous or nonpassing observations reject the check; verification enforces the retained rule as well.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/execution.py](../intentbond/execution.py), [intentbond/runner.py](../intentbond/runner.py).

Existing assertions: [test_required_execution_rejects_nonpassing_observations](../tests/test_execution.py); [test_required_identity_follows_one_revision_but_rejects_missing_or_multiple](../tests/test_execution.py); [test_verify_rechecks_required_execution_after_top_level_outcome_is_forged](../tests/test_execution.py).

### Match retained evidence to policy and source
`req~ib-evidence-verification~1`

Verification checks retained artifacts and outcomes against the selected trusted scope, baseline and candidate contents without rerunning tests. Changed artifacts, policy or source invalidate the match. Matching hashes do not authenticate the unsigned producer.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/runner.py](../intentbond/runner.py).

Existing assertions: [test_evidence_detects_dependency_scope_base_and_artifact_changes](../tests/test_workflow.py); [test_valid_dirty_candidate_can_match_later_exported_commit](../tests/test_workflow.py); [identity_and_evidence_follow_contents](../tests/test_lifecycle_properties.py).

Evidence limit: This exercise uses the same project lineage for checker and subject, so agreement is not independent validation. Producer trust remains external.

### Explain retained graph context without rerunning the project
`req~ib-explain-context~1`

Explain validates retained source/scope bindings and asks pinned OFT for graph relationships. It reports exact requested IDs, immediate links and recorded result context without requiring the source checkout or rerunning project tests. Coverage and suite success must remain distinct from individual execution.

Covers:
- `intent~ib-understand-change~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/explain.py](../intentbond/explain.py).

Existing assertions: [test_cli_uses_relocated_bundle_without_repo_or_test_execution](../tests/test_explain.py); [test_oft_reports_both_directions_and_keeps_execution_separate](../tests/test_explain.py); [test_base_selection_does_not_attribute_candidate_tests_to_old_requirement](../tests/test_explain.py).

### Report structural change without claiming adequacy or saved effort
`req~ib-impact-report~1`

Impact compares retained declarations and exact edges, distinguishing normative text changes from link/revision-only changes. Recorded source classifications distinguish recognized annotation-only edits from implementation or test-body edits. These counts do not establish assertion adequacy or reduced human review effort.

Optional `--compact` text retains change counts, recorded check/trace/review states,
source-classification availability and evidence limits. It summarizes changed-file
tracing categories, linked execution observations and hubs, and reports total native
coverage/required execution gaps with at most five examples of each. Omitted details
must be explicit with a command for full inspection. Default text and JSON retain
their complete existing detail; `--compact --format json` does not filter the report.

Covers:
- `intent~ib-understand-change~1`

Needs: impl, utest

Documentation: [docs/requirement-granularity.md](requirement-granularity.md).

Implementation: [intentbond/impact.py](../intentbond/impact.py).

Existing assertions: [test_policy_change_affects_only_cap_promise_and_consumers](../tests/test_impact.py); [test_revision_only_annotations_are_distinct_and_do_not_establish_adequacy](../tests/test_impact.py); [test_test_body_edit_cannot_be_hidden_by_relinking](../tests/test_impact.py).

### Expose source paths outside selected review boundaries
`req~ib-boundary-report~1`

Report changed captured paths and their membership in tracing and selected review roots. A captured file outside those roots still contributes to source identity; editing it invalidates matching evidence without implying its meaning was reviewed.

Covers:
- `intent~ib-review-decisions~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/boundaries.py](../intentbond/boundaries.py).

Existing assertions: [test_outside_docs_are_counted_hashed_and_reject_stale_evidence](../tests/test_boundaries.py).

### Preserve the original and leave recovery uncommitted
`req~ib-recovery-preservation~1`

Recovery retains original source and inventory for citations. In-place preparation leaves HEAD and branch unchanged, saves review records and leaves changes uncommitted. Isolated mode prepares a separate draft. Preparation does not execute project tests.

In-place records use `.intentbond/recovery/`, which stays outside the live trace
graph. Records are required during recovery checks and review, but ordinary
checks and verification after adoption do not require them in the current tree.
Retain provenance in Git history or durable artifact storage before cleanup.

Covers:
- `intent~ib-adopt-existing-project~1`

Needs: impl, utest

Documentation: [intentbond/skills/recover-baseline/references/recovery.md](../intentbond/skills/recover-baseline/references/recovery.md).

Implementation: [intentbond/recovery.py](../intentbond/recovery.py).

Existing assertions: [test_default_preparation_preserves_snapshot_and_leaves_git_review_records](../tests/test_recovery_in_place.py); [test_prepare_preserves_source_and_records_inventory_without_tests](../tests/test_recovery.py); [test_recovery_records_can_be_archived_outside_the_adopted_tree](../tests/test_recovery_in_place.py); [test_historical_quoted_annotations_cannot_supply_live_coverage](../tests/test_recovery_in_place.py).

### Require a clean HEAD checkout for in-place recovery
`req~ib-recovery-clean-start~1`

In-place recovery requires a clean index and working tree, including untracked files, with source matching HEAD. Existing local changes are preserved on rejection; another source version requires isolated recovery.

Covers:
- `intent~ib-adopt-existing-project~1`

Needs: impl, utest

Documentation: [intentbond/skills/recover-baseline/references/recovery.md](../intentbond/skills/recover-baseline/references/recovery.md), [intentbond/skills/recover-baseline/SKILL.md](../intentbond/skills/recover-baseline/SKILL.md).

Implementation: [intentbond/recovery.py](../intentbond/recovery.py).

Existing assertions: [test_dirty_checkouts_fail_before_writing_recovery_files](../tests/test_recovery_in_place.py); [test_other_source_version_requires_isolation](../tests/test_recovery_in_place.py).

### Validate claims against original source quotations
`req~ib-recovery-citations~1`

Every selected recovered item requires provenance. A documented claim requires an intent citation; each citation identifies inventoried original text with matching complete line quotations. Generated wording cannot be its own historical source. Citation validation does not establish semantic support or approval.

The recovery review lists each validated open issue with its recorded affected
item IDs and original source locations when supplied.

Covers:
- `intent~ib-adopt-existing-project~1`

Needs: impl, utest

Documentation: [intentbond/skills/recover-baseline/references/recovery.md](../intentbond/skills/recover-baseline/references/recovery.md).

Implementation: [claim validation](../intentbond/recovery.py) and [review rendering](../intentbond/recovery_report.py).

Existing assertions: [test_citations_cannot_be_invented_or_self_supporting](../tests/test_recovery.py); [test_missing_provenance_and_duplicate_claims_fail](../tests/test_recovery.py); [test_partial_proposal_reports_valid_integrity_and_failed_graph_separately](../tests/test_recovery_feedback.py).

### Preserve executable source and existing tests during recovery
`req~ib-recovery-edits~1`

Outside selected editable specification documents, recovery permits only standalone coverage-comment changes and preserves existing files and modes. It rejects added executable tests as historical evidence. Specification rewrites require cited document-change records.

For Python and Lean, removed and added annotation lines must be actual comments
in their respective source versions. Lean permits adding or removing standalone
`--` coverage comments, including `proof` links, while preserving theorem
statements, proof bodies and annotation-looking text inside literals.

Covers:
- `intent~ib-adopt-existing-project~1`

Needs: impl, utest

Documentation: [intentbond/skills/recover-baseline/references/recovery.md](../intentbond/skills/recover-baseline/references/recovery.md).

Implementation: [intentbond/recovery.py](../intentbond/recovery.py).

Existing assertions: [test_logic_or_document_changes_are_not_hidden_by_recovery](../tests/test_recovery.py); [test_new_tests_cannot_manufacture_existing_evidence](../tests/test_recovery.py); [test_unstructured_readme_can_be_rewritten_with_original_citations](../tests/test_recovery_documents.py); [test_recovery_rejects_changed_string_contents_but_accepts_comment_changes](../tests/test_python_annotations.py); [Lean annotation edits and both recovery modes](../tests/test_lean_recovery.py); [test_review_only_markdown_does_not_grant_recovery_rewrite_permission](../tests/test_annotation_diagnostics.py).

Evidence limit: Python and Lean annotation-looking string contents remain protected. Lean uses the same lexical boundary as its import adapter, not an extensible parser or proof checker. Review-only Markdown does not gain specification rewrite permission. Other languages and executable Markdown still need contextual review; comment edits can change source line numbers.

### Account for changed original requirement identities
`req~ib-recovery-lineage~1`

Account for original authored OFT IDs within inventoried specification documents. Unchanged identity/content may map automatically; rewrites, revisions, splits, merges and removals require valid explicit mappings and reasons. A mapping does not grant semantic acceptance.

Covers:
- `intent~ib-adopt-existing-project~1`

Needs: impl, utest

Documentation: [intentbond/skills/recover-baseline/references/recovery.md](../intentbond/skills/recover-baseline/references/recovery.md).

Implementation: [intentbond/recovery.py](../intentbond/recovery.py).

Existing assertions: [test_reworded_requirement_needs_explicit_accounting_even_with_same_id](../tests/test_recovery_documents.py); [test_split_requires_complete_valid_targets](../tests/test_recovery_documents.py); [test_removed_original_design_id_cannot_disappear_through_coverage_policy](../tests/test_recovery_documents.py).

### Keep optional item status separate from recovery review
`req~ib-recovery-draft-status~1`

Requirement status is optional; explicit statuses and full coverage obligations are preserved during validation. Successful recovery remains review_required; neither a documented origin nor passing checks approves the recovered promise or adopts the baseline.

Covers:
- `intent~ib-adopt-existing-project~1`

Needs: impl, utest

Documentation: [intentbond/skills/recover-baseline/references/recovery.md](../intentbond/skills/recover-baseline/references/recovery.md).

Implementation: [intentbond/recovery.py](../intentbond/recovery.py).

Existing assertions: [test_documented_and_inferred_drafts_remain_pending_review_after_checks](../tests/test_recovery_status.py); [test_draft_status_does_not_hide_missing_test_coverage](../tests/test_recovery_status.py).

### Keep preflight distinct from passing validation
`req~ib-recovery-preflight~1`

Recovery preflight checks edits, citations and tracing without running tests. An otherwise clean preflight is incomplete (exit 5), produces no passing test attestation and cannot be verified as successful evidence even with pending review allowed.

Covers:
- `intent~ib-adopt-existing-project~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/runner.py](../intentbond/runner.py).

Existing assertions: [test_preflight_validates_provenance_without_tests_or_passing_evidence](../tests/test_recovery_feedback.py).

### Interpret Alloy assertion results under native bounds
`req~ib-alloy-assertions~1`

For an Alloy assertion check, a satisfiable result is a counterexample and fails even when the analyzer process exits zero. An unsatisfiable result means no counterexample within the recorded native bounds, not an unbounded proof about application code.

Covers:
- `intent~ib-check-critical-rules~1`

Needs: impl, utest

Documentation: [docs/model-checking.md](model-checking.md).

Implementation: [intentbond/alloy.py](../intentbond/alloy.py).

Existing assertions: [test_counterexample_is_a_failure_even_when_alloy_exits_zero](../tests/test_alloy.py); [test_completed_checks_and_self_contained_junit](../tests/test_alloy.py).

### Reject unsatisfiable required Alloy witnesses
`req~ib-alloy-witness~1`

A selected Alloy witness run must be satisfiable. An impossible witness fails even when assertion checks find no counterexample; witnesses alone do not establish model adequacy.

Covers:
- `intent~ib-check-critical-rules~1`

Needs: impl, utest

Documentation: [docs/model-checking.md](model-checking.md).

Implementation: [intentbond/alloy.py](../intentbond/alloy.py).

Existing assertions: [test_impossible_witness_is_not_vacuous_success](../tests/test_alloy.py).

### Require satisfiable SMT assumptions
`req~ib-smt-assumptions~1`

Before treating an SMT obligation as established, require satisfiable assumptions. Unsatisfiable preconditions must fail instead of yielding a vacuous proof.

Covers:
- `intent~ib-check-critical-rules~1`

Needs: impl, utest

Documentation: [docs/model-checking.md](model-checking.md).

Implementation: [intentbond/smt.py](../intentbond/smt.py).

Existing assertions: [test_unsatisfiable_preconditions_cannot_prove_anything](../tests/test_smt.py).

### Distinguish SMT proof, counterexample, witness and unknown
`req~ib-smt-outcomes~1`

Under satisfiable assumptions, UNSAT for a negated check goal establishes the goal under its encoding; SAT is a failing counterexample. Required witness queries need SAT. An unknown result is inconclusive and an error, with native query/result evidence retained.

Covers:
- `intent~ib-check-critical-rules~1`

Needs: impl, utest

Documentation: [docs/model-checking.md](model-checking.md).

Implementation: [intentbond/smt.py](../intentbond/smt.py).

Existing assertions: [test_real_proof_witness_and_retained_queries](../tests/test_smt.py); [test_counterexample_is_failure_even_when_worker_succeeds](../tests/test_smt.py); [test_unsatisfiable_witness_fails_without_rejecting_valid_proof](../tests/test_smt.py); [test_unknown_is_inconclusive_with_reason_retained](../tests/test_smt.py); [test_model_supports_dataclasses_with_postponed_annotations](../tests/test_smt.py); [test_command_names_do_not_collide_with_evidence_directories](../tests/test_smt.py).

### Validate Spacer certificates and reconstructed traces
`req~ib-chc-certificates~1`

A safe CHC result requires an SMT-validated invariant for initialization, every transition and target exclusion. A reachable result requires a validated concrete trace. Vacuous initial states, unknown outcomes and invalid or incomplete certificates cannot pass. Model-level safety does not establish application equivalence or liveness.

Covers:
- `intent~ib-check-critical-rules~1`

Needs: impl, utest

Documentation: [docs/model-checking.md](model-checking.md).

Implementation: [intentbond/chc.py](../intentbond/chc.py).

Existing assertions: [test_safety_certificate_trace_and_portable_polarity](../tests/test_chc.py); [test_bad_certificate_and_infeasible_trace_are_rejected](../tests/test_chc.py); [test_no_initial_states_is_not_a_proof](../tests/test_chc.py); [test_incomplete_evidence_cannot_pass](../tests/test_chc.py); [test_unknown_from_unsupported_theory_is_not_a_pass](../tests/test_chc.py); [test_model_supports_dataclasses_with_postponed_annotations](../tests/test_chc.py); [test_command_names_do_not_collide_with_evidence_directories](../tests/test_chc.py).

### Import Python annotations only from actual comments
`req~ib-python-annotations~1`

For selected Python files, import trace tags only from actual comment tokens; strings, docstrings and embedded fixture examples must not contribute tags. Preserve original relative paths and physical line numbers in the import view without changing captured or executed source. Tokenization errors stop import with a file-specific diagnostic.

Covers:
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/python_comments.py](../intentbond/python_comments.py), [intentbond/oft.py](../intentbond/oft.py).

Existing assertions: [test_strings_are_absent_and_comment_locations_are_preserved](../tests/test_python_annotations.py); [test_encodings_and_physical_newlines](../tests/test_python_annotations.py); [test_unterminated_string_cannot_hide_annotations](../tests/test_python_annotations.py); [test_real_oft_ignores_examples_retains_comments_and_source_bytes](../tests/test_python_annotations.py); [test_comment_link_to_missing_requirement_still_fails](../tests/test_python_annotations.py).

Evidence limit: The interpreter running the checker must understand the Python source lexical syntax. Lean has its separate contract below; other languages retain native OFT recognition.

### Import Lean annotations from comments with original locations
`req~ib-lean-annotations~1`

For selected UTF-8 Lean files, import OFT tags from `--` line comments and nested
`/- ... -/` block comments, including `/--` and `/-!` documentation comments.
Ordinary and raw strings, character literals and escaped identifiers must not
contribute tags. Recognize the standard `s!`, `m!` and `f!` interpolation forms,
including nested expressions and their actual comments. Preserve original relative
paths and physical line numbers in exported artifacts without changing captured
or executed source. Reject unterminated lexical boundaries with a source location.
Valid coverage tags omitted by the importer must produce a diagnostic before tests.
Missing targets and stale revisions remain errors under OFT's existing graph rules.
Trace exclusions and symlink handling apply to the Lean import view too.

Covers:
- `intent~ib-preserve-purpose~1`
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [command and evidence contract](contract.md).

Implementation: [Lean comment view](../intentbond/lean_comments.py),
[OFT adapter](../intentbond/oft.py).

Existing assertions: [Lean annotation tests](../tests/test_lean_annotations.py)
exercise real OFT imports, missing/stale links, removal of sole coverage, ignored
tags, exclusions, source preservation, lexical failures and line locations.
A deterministic Hypothesis search varies nesting depth 1–20, line padding 0–12
and raw-string delimiters 0–8 over at most 50 examples; this is bounded testing.

Evidence limit: This is a lexical adapter for these core forms, not an extensible
Lean parser or a theorem checker. Parser-directed/custom string syntax is outside
this contract. A `proof` tag records a declared relationship; the caller still
builds and kernel-checks Lean and reviews the theorem statement. Recovery's
annotation-only edit authorization is unchanged.

### Retain complete subtest cases with the pinned opt-in producer
`req~ib-pytest-subtests~1`

When explicitly enabled with pytest 9.1.1 and JUnit output, the subtest producer adapter emits a distinct complete case for each reported subtest while retaining parent cases, native outcomes, properties and output. Execution and exit status remain pytest results, and the consumer completeness check is unchanged. With JUnit enabled, an unsupported pytest version is rejected.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/pytest_junit.py](../intentbond/pytest_junit.py).

Existing assertions: [test_unittest_subtests_are_separate_cases_with_stable_names](../tests/test_pytest_junit.py); [test_mixed_subtest_outcomes_and_setup_teardown_errors_survive](../tests/test_pytest_junit.py); [test_unsupported_producer_version_stops_before_writing_junit](../tests/test_pytest_junit.py); [test_skips_still_obey_policy_and_deleted_cases_are_rejected](../tests/test_pytest_junit.py); [test_collection_errors_remain_errors](../tests/test_pytest_junit.py); [test_unittest_failures_skips_and_exceptions_are_retained](../tests/test_pytest_junit.py).

Evidence limit: The adapter uses pinned producer internals. The existing tests cover serial pytest/unittest subtests, not every third-party plugin or parallel/retry interaction. Parent cases and subcases are counted separately.

### Select extra review paths independently of tracing
`req~ib-review-selection~1`

Optional review_paths selects literal repository-relative roots. Optional review_globs selects complete repository-relative paths, including root and nested files. Both selections apply to the union of base and candidate manifests under the trusted scope in the CLI and review API. Each selected side of a move requires review. Source and scope identities cover the full comparison. Specification and test selections retain their containment rules, and tracing inputs stay independent of additional review selection.

Covers:
- `intent~ib-review-decisions~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/config.py](../intentbond/config.py), [intentbond/review.py](../intentbond/review.py), [intentbond/boundaries.py](../intentbond/boundaries.py).

Existing assertions: [test_review_only_fixtures_trigger_bound_review_without_importing_examples](../tests/test_boundaries.py); [test_review_paths_use_existing_literal_path_validation](../tests/test_boundaries.py).

Evidence limit: The accepted scope selects the implementation root, examples/ and AGENTS.md for additional review. This selection does not adopt the example applications as product requirements. Candidate scope edits cannot authorize their own policy. Recovery rewrite restrictions are linked separately.

### Present draft status, coverage and review separately
`req~ib-draft-reporting~1`

Both single-item and compact explanations expose the native OFT item status, shallow/deep coverage and uncovered types separately, alongside trace and recorded review results. Retain a draft UNCOVERED label even when the uncovered-types list is empty and explain that draft status is not approval; do not convert that label into either a missing-link claim or acceptance.

Covers:
- `intent~ib-review-decisions~1`

Needs: impl, utest

Documentation: [docs/contract.md](contract.md).

Implementation: [intentbond/explain.py](../intentbond/explain.py).

Existing assertions: [test_draft_status_and_native_coverage_are_distinct_in_both_views](../tests/test_explain.py); [test_native_oft_uncovered_status_is_preserved](../tests/test_explain.py).

Evidence limit: This presents native/report metadata. Requirement approval records the maintainer's review; the displayed metadata does not establish semantic correctness or independent review.


### Stdlib unittest execution evidence
`req~ib-unittest-evidence~1`

The optional unittest producer emits one JUnit result per collected test method
with explicitly configured named OFT identities, including skipped and unexecuted
methods. Subtest failures/errors/skips affect their parent result. Fixture errors,
expected failures, unexpected successes and interrupted executions cannot become
passing suite evidence. Zero discovery and invalid mappings fail. Existing
reports are never overwritten.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

### Exclude fixture annotations without losing source or review
`req~ib-trace-exclusions~1`

Trusted scope may select literal paths or directory prefixes in `trace_exclude`
inside its inputs. These paths are excluded only from OFT import, including import
diagnostics and JSX aliases. Source capture, source identity, test access and
specification/test/review path selection retain them. Candidate policy cannot
suppress baseline obligations by adding an exclusion.

Covers:
- `intent~ib-understand-change~1`

Needs: impl, utest

### Diagnose prose accidentally imported as a declaration
`req~ib-markdown-declarations~1`

When OFT imports a Markdown declaration whose leading backtick-delimited ID is
followed by prose on the same line, checking fails with its path, line and an
explicit authoring remedy. Native OFT parsing is unchanged. Historical recovery
inventory remains readable so accidental original declarations can be mapped or
removed with review.

Covers:
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

### Declare optional Python preservation comparisons
`req~ib-python-comparison-policy~1`

Only an explicit Python comparison invocation enables behavioral comparison.
Require a caller-pinned external policy selecting an immutable accepted baseline,
Python functions, enum or bounded integer input domains, and maintained requirement
references with preserved output projections. Generate the Cartesian product of
documented boundary samples; reject invalid domains, ambiguous policy fields and
oversized products rather than omit cases. Keep evidence outside source and
ordinary check, verify, guard and repair defaults unchanged. A policy does not
infer or approve maintained requirements.

Covers:
- `intent~ib-preserve-purpose~1`
- `intent~ib-check-critical-rules~1`

Needs: impl, utest

### Compare reproducible preserved Python observations
`req~ib-python-comparison-observations~1`

For every scheduled input, observe both captured versions twice in fresh processes
and compare only explicitly preserved projections with exact, type-sensitive JSON
equality. Accept refactors and unselected changes when those projections agree.
Attribute stable differences, missing candidate fields and candidate exceptions
to selected observations without claiming causal blame. Baseline exceptions or
missing fields, unsupported/unstable outcomes, source/policy drift and exhausted
execution deadlines remain unresolved. No empty or partial run establishes no
difference. Preserve original source, bind results to captured source and remove
temporary execution copies even on failure.

Assumptions: the caller accepts the baseline and domain; selected functions are
synchronous, pure and deterministic. Fresh trusted processes are not a security
sandbox, and repetition does not prove these assumptions. The result establishes
neither new-request completion nor universal preservation or semantic approval.

Covers:
- `intent~ib-trust-evidence~1`
- `intent~ib-review-decisions~1`

Needs: impl, utest

### Retain and reduce Python regression counterexamples
`req~ib-python-comparison-retention~1`

Save discovered failing inputs before reduction. Under shared time and step limits,
attempt smaller inputs and retain reductions only after reproducing the original
implicated differences; make no global-minimality claim. Keep diagnostic cases if
later execution is unresolved. Explicit replay requires caller-pinned cases and
the same policy/baseline, validates domains and rechecks expectations against that
baseline. Replay adds no generation/reduction and keeps retained cases even when
the candidate passes. Empty, changed or stale replay evidence cannot establish
successful comparison. Reports do not authorize automatic repair.

Covers:
- `intent~ib-trust-evidence~1`
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

Implementation: [comparison](../intentbond/python_compare.py) and its
[fresh-process observer](../intentbond/python_observer.py).
Assertions: [comparison tests](../tests/test_python_compare.py), including expiry
boundary regressions, legitimate refactors, authorized label changes, missing
outputs, replay, reduction, unstable observations and integrity loss.
Domain and limits: [Python comparison](python-comparison.md).

### Generate finite tests from reviewed validation contracts
`req~ib-validation-contract-generation~1`

Only explicit library invocation generates Python validation tests. Require a
caller-pinned contract declaring a maintained requirement reference, null semantics,
normalized output, ValueError rejection and input-preservation policy. Support
bounded integers and strings, booleans, closed objects, maps and optional defaults.
Generate deterministic, reviewable type, boundary, omission, nesting and null-mix
cases without importing candidate code or learning expectations from its output.
Reject unknown or ambiguous semantics, invalid defaults, changed contract bytes
and exhausted size/depth/node/traversal/case limits; return no truncated suite.
Keep ordinary check, comparison, guard and repair defaults unchanged.

Assumptions: callers review the translation from requirements and supply the
accepted digest separately. A digest binds bytes, not approval. Finite generated
cases neither prove correctness nor establish complete requirement extraction.

Covers:
- `intent~ib-check-critical-rules~1`
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

### Execute declared validation observations without expanding authority
`req~ib-validation-contract-execution~1`

Render runnable unittest source with requirement links and expected observations.
For accepted inputs, compare the normalized result with exact, type-sensitive
equality; for rejected inputs, require ValueError. When declared, verify deep
input preservation on acceptance and rejection. Accept permitted implementation
alternatives including dictionary order, output aliasing and exception wording.
Unexpected errors and asynchronous results cannot pass. Generation and execution
do not grant semantic approval or repair authority, increase runner budgets or
promote incomplete execution to success.

Assumptions: targets are trusted synchronous functions taking a JSON-valued
argument. The caller supplies execution limits; generated tests are not a sandbox.

Covers:
- `intent~ib-trust-evidence~1`
- `intent~ib-check-critical-rules~1`

Needs: impl, utest

Implementation: [contract generator](../intentbond/validation_contract.py).
Assertions: [contract tests](../tests/test_validation_contract.py).
Format, bounds and review responsibilities: [validation contracts](validation-contracts.md).

### Freeze reviewed validation cases for optional repair
`req~ib-validation-repair-preparation~1`

Only explicit adapter preparation connects the validation-contract generator to
repair. Require the caller-reviewed contract digest, one maintained requirement,
a module-level target function, a separately pinned proposal command and a fresh
external directory. Generate once without importing the candidate or invoking
the actor. Use the caller's existing case allowance, at most the native repair
ceiling; refuse insufficient capacity rather than truncate. Freeze every case,
its expectation, the target and proposer configuration, and dependency pins in
the external adapter configuration. Changed contract/configuration/proposer
inputs cannot silently become accepted inputs.

Return an adapter policy for the existing repair API, not an invocation, wider
edit authority or semantic approval. Ordinary generation, check, guard and repair
defaults stay unchanged. Contract review and preparation remain caller work.

Covers:
- `intent~ib-preserve-purpose~1`
- `intent~ib-review-decisions~1`

Needs: impl, utest

### Use frozen validation cases in bounded repair
`req~ib-validation-repair-execution~1`

The opt-in adapter supplies the frozen cases through the existing repair
protocol. Attribute them to the selected contract requirement and pinned
contract; retain positive controls. Reserve one frozen rejection case for the
native second generation stage, without duplicate cases or adaptive-search
claims. Refuse altered, missing or unexpected retained batches. Completion
requires all generated cases, including that reserved boundary, in the native
retained regression data and execution checks.

Observe the selected function from the candidate worktree in a fresh adapter
process. Compare acceptance, strict JSON normalized output and declared input
preservation against contract-derived expectations. ValueError is the declared
rejection; other exceptions and non-JSON outputs cannot pass. Asynchronous
results remain unresolved. Report the concrete input, expected/observed outcome
and requirement to the caller's pinned proposer through the existing failure
handoff. Missing responses, unknown observations and timeouts cannot authorize
successful completion.

Delegate proposals only when the native loop requests them for recognized
failures; keep the same process group and enclosing deadline without retries or
allowance resets. Native edit boundaries, protected inputs, retained old checks,
source identity and pending semantic review remain mandatory. An accepted
baseline is not the oracle for newly requested behavior. The generated scaffold
rechecks every retained case after repair and catches later reintroductions.

Domain: one synchronous Python validation function, one contract requirement and
one named native regression check with sibling test/data files. Trusted candidate
code runs in the caller's environment; OS isolation and provider accounting stay
with the existing runner. Finite cases do not prove full coverage or correct
translation of intent, and passing tests do not authorize applying a repair.

Covers:
- `intent~ib-preserve-purpose~1`
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Implementation: [validation adapter](../intentbond/validation_repair.py).
Assertions: [adapter and native-loop tests](../tests/test_validation_repair.py).
Configuration and limits: [validation contracts](validation-contracts.md#use-generated-cases-in-bounded-repair).

### Pin optional repair authority to accepted requirements
`req~ib-repair-policy~1`

Only an explicit repair invocation enables repair. Require caller-pinned external
guard and repair policies, the same trusted scope and baseline, preserved
requirement references and selected retained checks. Bind declared adapter and
reference inputs by digest and recheck policy/source agreement between phases.
Reject undeclared authority. Ordinary check and verify behavior remains unchanged.

Covers:
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

### Constrain local repair writes
`req~ib-repair-boundaries~1`

Apply proposals only in a new copy, to declared boundaries associated with failed
requirements. The default boundary selects Python function bodies and preserves
signatures, decorators and all bytes outside those bodies. Reject accepted
specification, old-test, protected-file and undeclared-path
edits. Keep the original source unchanged. Legal body refactors remain eligible;
syntactic locality does not establish semantic noninterference.

Covers:
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

### Opt in to structured Lean clause repair
`req~ib-repair-lean-clauses~1`

Only an explicit `lean-clauses-v1` boundary permits editing a JSON candidate's
clause expressions. Select clauses by maintained requirement reference and allow
changes only for the proposal's implicated targets within that selection. Require
unique clause identities and nonempty expressions with unambiguous JSON fields. Preserve imports,
helpers, clause identities/order and every other expression; JSON object key
order and whitespace may vary. Preserve the ordinary path protections: accepted
requirements, tests and protected inputs cannot become editable candidates.
Rendering, signatures, Lean validation and independent acceptance/rejection
checks remain caller-pinned adapter inputs. A local expression change is not a
Lean proof or semantic approval. Missing/invalid candidates cannot pass repair;
uncertain labels and unavailable checks retain the existing unresolved handling.
No Lean installation or adapter is selected by default.

Covers:
- `intent~ib-preserve-purpose~1`

Needs: impl, utest

### Keep counterexample interpretation explicit
`req~ib-repair-cases~1`

Require nonempty attributed cases, coverage of selected requirements and positive
controls. Each case records confirmed labels, pinned reference provenance and one
or more accepted JSON outcomes. Duplicate IDs, unknown/conflicting labels,
unavailable checks and incomplete observations cannot pass. Candidate exceptions
are failures. Normalization and reference correctness remain caller obligations;
finite cases do not prove the maintained requirement.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

### Retain regressions and preservation checks across repairs
`req~ib-repair-regressions~1`

Retain every initial and adversarial case in the candidate's new regression data.
Install one caller-supplied scaffold with additive execution links and keep it
immutable across repair rounds. Recheck all cases and selected old checks after
each proposal. Completion requires passing native execution evidence for every
declared new regression identity. Existing tests and requirements are preserved.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

### Bound repair and preserve native review decisions
`req~ib-repair-loop~1`

Allow at most two repairs and one adversarial generation pass, with a shared
command time budget of at most 600 seconds and at most 1000 cases. Unknowns and
timeouts remain unresolved; exhausted repairs and preservation violations reject.
Completion requires native checks and source/evidence agreement while retaining
any pending semantic review. Save proposals, cases, logs, partial/final source
and native evidence outside the original repository; grant no approval or proof.

Covers:
- `intent~ib-review-decisions~1`

Needs: impl, utest

### Check requested-change completion separately from preservation
`req~ib-repair-completion~1`

An optional caller-pinned completion policy supplies an external request and
checker. Recheck their complete pinned contents at command boundaries and bind
each result to the exact candidate, request and checker policy. Missing, stale,
malformed, failed-command or timed-out evidence cannot establish completion.
A valid negative result supplies request-specific feedback to the existing local
repair path under its unchanged time, attempt, preservation and edit limits.
Recheck completion after source changes; acceptance also requires all native
preservation, regression and source/evidence checks. Record task completion
separately from native status and pending semantic review. Omission preserves
existing repair behavior and result fields. Checker correctness and the mapping
from request to checker are caller obligations; this is not natural-language
understanding or semantic approval.

Covers:
- `intent~ib-preserve-purpose~1`
- `intent~ib-trust-evidence~1`

Needs: impl, utest

The [completion regressions](../tests/test_completion.py) exercise behaviorally
correct no-op rejection and local repair, disabled behavior, source/request/checker
binding, bad evidence and protected edits. The
[portable maintenance checker](../examples/request_completion.py) covers the
two explicitly selected reservation-staging and async-settlement requests;
their existing behavioral suites remain required.

### Carry structured checker failures into bounded repair
`req~ib-repair-feedback~1`

Only an explicit completion `counterexamples-v1` format enables structured
feedback. Require source/request/checker-bound completed results with consistent
status, diagnostics and failure lists. Each failure names selected maintained
requirements, an input, expected behavior and its observation; reject ambiguous,
duplicate, unmapped or nonfinite entries. Forward concrete failures and the
caller's preservation constraints through the existing proposal path. A passing
check requests no repair; unresolved evidence cannot trigger a proposal or pass.
Keep attempt/time limits, edit boundaries, retained checks, final source matching
and semantic review intact. Omitting the format preserves the legacy protocol.

Provide a conversion helper for trusted Python comparison results. Require
complete observations, successful cleanup and caller-retained source/policy
identity; reject partial, unknown or inconsistent results. Preserve type-sensitive
expected/observed values and requirement attribution. The helper neither
authenticates saved reports nor establishes new behavior from baseline agreement.
Request acceptance still needs a caller-qualified checker. Structured diagnostics
are not new reference labels or a replacement for retained regression checks.

Covers:
- `intent~ib-preserve-purpose~1`
- `intent~ib-trust-evidence~1`
- `intent~ib-review-decisions~1`

Needs: impl, utest

Implementation: [feedback conversion](../intentbond/repair_feedback.py) and the
[repair session](../intentbond/repair.py). Assertions:
[structured feedback tests](../tests/test_repair_feedback.py) and
[caller-agent transport](../tests/test_agent_adapter_example.py).

Design and observable boundary details: [Bounded repair](repair.md).
Assertions: [repair tests](../tests/test_repair.py), including legitimate alternative
implementations, a second-round adversarial failure, stale authority, unknown
labels, collateral writes and exhausted budgets;
[body-boundary regressions](../tests/test_repair_boundaries.py) retain a real
commented reservation proposal and check permitted body comments against protected
signature, decorator, enclosing-comment and other-function bytes across sync/async
functions, methods, multiline headers, Unicode, tabs and physical newline forms.
Adapter correctness and OS isolation are caller assumptions, not properties
established by the loop.

The [portable async lifecycle example](../examples/async-lifecycle) exercises these
unchanged promises with retained interleaved-request failures, a legal alternative
implementation, rejected edits and unresolved evidence. Its bounded reference
qualification is checked by [example tests](../tests/test_async_lifecycle_example.py);
CI runs the full offline API demonstration from the source distribution against
the installed wheel. The example's application contract is scoped to its fixture,
not a new default product profile or a generic claim about async programs.

Its optional caller-command bridge replaces only proposal production. It retains
the complete agent source delta for boundary evaluation, rejects unrepresentable
deletions/mode/link changes as unresolved, and requires a completed, source-matched
command result. Wall time is bounded by the remaining repair budget; provider
token/tool limits and OS isolation remain caller obligations. The
[agent bridge regressions](../tests/test_agent_adapter_example.py) exercise copy
isolation, unfiltered unwanted edits, input pins, failed/partial/stale responses
and timeouts. See the [example command contract](../examples/async-lifecycle#use-a-coding-agent).

The [shared bridge](../examples/agent_bridge.py) also carries the
[reservation profile](../examples/reservation). Profile instructions, reference
phases, edit boundaries and operational report exclusions remain trusted inputs;
the transport contains no application-specific requirements. These profiles pin
the shared implementation and forward unwanted edits for native evaluation.
[Reservation regressions](../tests/test_reservation_example.py) preserve D4's
case outcomes, reject rollback/history loss and accept two legal implementations.
The [CLI ordering profile](../examples/cli-ordering) also uses this bridge with
D3's insertion reference and separate grouping/invariant checks. Its
[regressions](../tests/test_cli_ordering_example.py) retain 280 cases, expose the
stable-order defect missed by five original tests, and accept legitimate JSON
formatting. The standalone offline demo checks local repair, a second adversarial
round, protected edits and incomplete responses. This is reuse across three
qualified fixtures, not automatic oracle construction or a measured accuracy
advantage over an ordinary agent.

### Link Cargo workspace test results
`req~ib-cargo-evidence~1`

The opt-in nextest producer reconciles the selected package-qualified binary and
full test identities with discovery from the same build. Exact selection of
ignored tests requires a unique discovered ignored case. Ordinary runs retain
in-scope ignores. Duplicate identities, interrupted or incomplete runs, build
errors and failed tests cannot produce passing suite evidence. Explicit source
bindings supply revision-qualified OFT IDs to fresh JUnit reports.
Failed test output is retained in both command output and JUnit, including
failure details used by CLI excerpts.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

### Reuse Cargo compilation inside a capture
`req~ib-cargo-build-reuse~1`

The trusted scope may prepare a locked Cargo build for one captured candidate
and build configuration. Participating producers consume only the matching
private archive during that check. Each discovers and executes its requested
tests anew and reconciles its own fresh report. Fixture settings may vary
between executions. Without opt-in each producer uses a fresh target.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

### Reuse captured compilation for fresh doctests
`req~ib-cargo-doctests~1`

The trusted Cargo build scope may opt into doctests. Run them afresh against the
captured candidate with the same package selection, features, build environment
and private compilation directory as archive preparation, within the existing
execution timeout. Retain the command outcome, log and duration. A failed,
interrupted or timed-out doctest command cannot produce passing evidence.
Verification requires the requested doctest outcome and retained log; missing,
altered or differently configured evidence cannot pass. The private compilation
directory is discarded before fixture producers execute. Existing scopes without
the option retain their execution behavior.

This is Cargo command evidence: zero discovered doctests and ignored doctests
retain Cargo's ordinary success semantics and remain visible in the log. It does
not add per-doctest OFT links or claim that every documentation example ran.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

### Retain Verus function verification evidence
`req~ib-verus-evidence~1`

The opt-in Verus producer projects named function outcomes from a supported
whole-crate native report onto JUnit. Failed runs retain command failure,
missing functions stay unobserved, and malformed or ambiguous results cannot
pass. A scope selecting native Verus retention binds the original JSON and its
JUnit projection to the same captured candidate. Verification checks both
against retained evidence. A passing observation concerns the function under
the assumptions used by Verus.

Covers:
- `intent~ib-trust-evidence~1`

Needs: impl, utest

### Prepare a scoped first change in a Python repository
`req~ib-issue-recovery~1`

From a committed unadopted source, the caller supplies an inferred behavior, distinct implementation and test declarations, and a test command. IntentBond prepares an isolated draft, source citations, scope and native coverage links. A comparison checkpoint must match the validated candidate and requires successful recovery checks. The proposal remains pending semantic review. Failures retain diagnostics and do not yield a usable checkpoint.

Covers:
- `intent~ib-adopt-existing-project~1`

Needs: impl, utest

### Import Bend annotations from comments with original locations
`req~ib-bend-annotations~1`

For selected UTF-8 Bend 2 files, import OFT coverage tags from actual `#` line
comments, excluding double-quoted strings and single-quoted character literals.
Respect escaped delimiters and multiline strings. Preserve original relative
`.bend` paths, LF/CRLF physical line numbers and source bytes. Reject invalid
UTF-8 and unterminated quoted boundaries with source locations; diagnose valid
comment tags omitted by the importer before tests. Existing missing/stale-link,
trace-exclusion and symlink rules still apply. This adapter does not run Bend,
validate its grammar, or establish that a `proof` tag denotes a checked theorem.
Recovery annotation editing is outside this contract.

Covers:
- `intent~ib-preserve-purpose~1`
- `intent~ib-trust-evidence~1`

Needs: impl, utest

Implementation: [Bend comment view](../intentbond/bend_comments.py) and
[OFT adapter](../intentbond/oft.py). Assertions: [Bend annotation tests](../tests/test_bend_annotations.py).
The lexical boundary follows Bend 2's `parse_skip`, `parse_char` and quoted
`parse_term_base` cases at
[bendlang/bend 7ac3ae5](https://github.com/bendlang/bend/blob/7ac3ae514b9b3f7caf9ba579e3a3fab012072554/bend2/bend.ts).
This independent scanner does not copy the upstream implementation.

### Inspect Python structural peers without modifying source
`req~ib-python-peer-inspection~1`

Provide an optional read-only `ib peers` command that inspects selected UTF-8
Python files and directories using Python's standard-library `ast` module
without executing target code, modifying source, or adding runtime dependencies.
Require canonical relative POSIX paths confined to the selected root; reject
missing paths, path traversal, symlink parents, explicit symlink targets,
invalid group bounds and selections with no Python files. During directory
traversal, ignore `.git`, `.intentbond`, caches, virtual environments and build
directories and skip symlinks without following aliases. Record per-file syntax
or UTF-8 decoding errors in `unparsed_files` while analyzing valid sibling
files; fail when every selected Python file fails to parse.

Deterministically group parsed functions and methods into structural peer
families (shared method slots with one-hop top-level delegates, prefix-dispatched
handler families, sibling subclass overrides including class attributes on
`__init__`, shared `self` field families and shared call targets), deduplicate
near-identical peer sets, compute majority-vs-minority sibling asymmetries, and
optionally filter to requested `--focus` symbols while reporting unmatched focus
names. Emit deterministic text (including `--compact` summaries) and schema-1
JSON outputs that retain explicit syntactic limits. Ordinary `ib check`,
`ib verify`, recovery and review gates remain unchanged.

Covers:
- `intent~ib-understand-change~1`
- `intent~ib-adopt-existing-project~1`

Needs: impl, utest

Implementation: [Python peer analyzer](../intentbond/peers.py) and
[CLI](../intentbond/cli.py). Assertions: [Python peer tests](../tests/test_peers.py).
Documentation: [command contract](contract.md#inspect-python-structural-peers),
[recovery guide](recovery.md#identify-properties-and-missing-tests), and
[property-testing guide](property-testing.md#discover-properties-in-the-maintained-specification).

Evidence limit: AST peer groups and sibling asymmetries are syntactic inspection
cues, not sound static analysis, complete call/type resolution, or proof of a
defect. Dynamic dispatch, metaclass generation, runtime monkey-patching and
definitions outside selected files are not resolved; callers must verify
reachability, callee behavior and documented intent before acting on a cue.
