# IntentBond

IntentBond connects intent and specifications to code, tests, and verification
evidence. Follow explicit links to find what a change affects and keep the related
artifacts consistent as software changes.

It checks links across Git versions, runs your tests, and saves results tied to
the source checked. Optional Alloy and Z3 checks add formal verification for
selected properties.

An opt-in [bounded repair loop](docs/repair.md) can retain counterexamples,
constrain proposed Python body or opt-in Lean clause edits and recheck preserved
requirements. Callers supply
the adapter and reference checks; ordinary checking stays unchanged.

The optional [Python comparison checker](docs/python-comparison.md) generates
boundary inputs and retains differences from an accepted baseline. Explicit input
domains and preserved output fields let it accept authorized changes while finding
regressions, without a custom generation adapter.

For the motivation and a worked example, see
[Proving the Wrong Thing, Faster](docs/presentations/proving-the-wrong-thing-faster/),
a 12-minute presentation on keeping intent, specifications, code, and evidence
aligned as software evolves.

## How it works

In **Codex or Claude Code**, try “Help me clarify the requirements for resuming
an interrupted review.” IntentBond asks one concrete question at a time,
summarizes what you decided and proposes linked changes for review. You can
answer in your own words, pause, or switch agents in the same checkout.

After installing IntentBond, run `ib install-skill` once to enable
[requirements discovery](docs/discovery.md) for both agents. Open a fresh
conversation in the project. No separate server, account or slash command is
needed for the interview.

IntentBond supports four activities throughout development:

- **Connect:** link intent and requirements to implementation, tests, and evidence.
- **Guide:** use deterministic diagnostics and change-impact information to decide
  what to update, preserve, and recheck.
- **Validate:** agents and reviewers assess behavior and assertions against intent,
  repair mismatches, and seek clarification when requirements are unclear.
- **Refine:** develop selected requirements into precise properties and formal
  models, checked through property tests and optional verification tools.

These activities repeat as the project changes. Automated checks supply evidence;
reviewers remain responsible for judging meaning and acceptance.

Capture user outcomes and rationale in `intent.md`, and concrete requirements and
design in `spec.md`. These are suggested document roles; existing filenames such
as `requirements.md` work too. Give intent and requirements stable IDs, and link
requirements to the intent they refine. IntentBond's own [intent](docs/intent.md)
and [specification](docs/spec.md) demonstrate the full chain.

Keep requirements in Markdown and reference them from code and tests using
[OpenFastTrace (OFT)](https://github.com/itsallcode/openfasttrace) IDs:

```markdown
### Session expiration
`req~session-expiration~1`

Sessions expire after 30 minutes of inactivity.

Needs: impl, utest
```

```python
# [impl->req~session-expiration~1]  # Beside the implementation
# [utest->req~session-expiration~1] # Beside the test assertion
```

`1` is the requirement revision. OFT checks that the required links exist and
reference that revision. IntentBond runs the tests and reports changes against
a Git baseline. Review determines whether the linked code and checks satisfy
the requirement.

Separate files and intermediate design items are optional. See the
[authoring guidance](intentbond/skills/intentbond/references/requirements.md)
for intent links and conversation decisions, the [session example](examples/session)
for a minimal requirement, and [artifact meanings](intentbond/skills/intentbond/references/semantics.md)
for interpreting the chain.

## Install

Requires Python 3.11+, Git, and Java 17+ on Linux or macOS. Install `intentbond`
from this checkout in a Python virtual environment:

```sh
python3 -m pip install .
ib install-oft
```

The OFT installer downloads and checksum-verifies the pinned release. For an
existing JAR, set `INTENTBOND_OFT_JAR` or pass `--oft-jar` to `ib check`.

## Add traceability to an existing project

Start with one feature. Use its documentation, code, and tests to propose
requirements and links. Flag inferred intent and missing tests for review.

Give a coding agent the [existing-project skill](intentbond/skills/recover-baseline/SKILL.md),
or start manually from a clean project checkout:

```sh
ib recover
```

This saves the original source and prepares citation records. Add requirements,
code/test references, and `.intentbond/scope.json` following the [recovery guide](docs/recovery.md),
then run:

```sh
ib recover-check
```

Exit 4 means checks passed and review is pending. Read `recovery-review.md`,
resolve open questions, and commit the accepted requirements, links, and scope.
Recovery creates review records in `.intentbond/recovery/` and keeps full bundles
under local Git metadata. The records need not stay in the working tree after
adoption; the [retention guidance](docs/recovery.md#review-commit-and-continue-development)
explains how to preserve provenance in Git history or artifact storage.

## Check a change

### 1. Configure the project

Create `.intentbond/` at the project root and copy the [example scope](examples/session/.intentbond/scope.json)
to `.intentbond/scope.json`. Adapt its repository-relative paths, coverage rules,
and test command. Commit it with the starting requirements and references.

Existing projects can keep their root `scope.json`. To migrate, upgrade IntentBond
wherever checks run (including CI), then move the existing policy to
`.intentbond/scope.json` and commit the move. Checks against older baselines
continue to use the policy committed at the old path.

Checks use the baseline's scope, so candidate edits cannot change their own
checking rules. A caller can instead supply a trusted external scope with
`--scope`. Tests run on captured source; their dependencies must be available
in the checking environment.

### 2. Validate the starting commit

From the project's checkout:

```sh
ib check --base HEAD --candidate HEAD
```

### 3. Make changes and check them

```sh
ib check
```

By default, this compares your working tree with the branch's merge base against
the default branch, or `HEAD` on the default branch. Use `--base COMMIT` to choose
another baseline. Each run saves results in a fresh temporary directory; use
`--out /path/to/check-1` to choose a new directory outside the project.

See the [command reference](docs/contract.md#check-and-verify-inputs) for defaults
and source-capture details. To check pull requests, copy the
[GitHub Actions workflow](docs/github-actions.md).

## Understand and review the result

Open `summary.md` in the reported evidence directory for changed requirements,
test results, and pending review.

For long checks, use `ib check --progress` to follow the retained test log on
stderr. The final CLI summary separates recorded trace-command and test durations;
it does not include all source-capture overhead or measure agent effort.

| Exit from `ib check` | Meaning |
| --- | --- |
| 0 | Automated checks passed; no selected changes triggered the semantic review gate. |
| 4 | Automated checks passed; selected changes need semantic review. |
| 1, 2, 3 | Validation failed, could not run, or had an empty scope. |

Review the full diff. `review.patch` contains changes selected by specification
paths, test paths, literal `review_paths` and repository-relative `review_globs`.
Passing checks leave human approval to the caller.

Inspect a requirement and its links in saved evidence:

```sh
ib explain 'req~session-expiration~1' --evidence /path/to/check/evidence.json
```

For Python subsystems with sibling subclasses or handler families, optional
read-only `ib peers` surfaces AST structural-peer asymmetries as inspection
cues without modifying or executing source (see the
[command contract](docs/contract.md#inspect-python-structural-peers)).

Match a later commit to the source already checked:

```sh
ib verify --candidate HEAD --evidence /path/to/check/evidence.json
```

Use the original baseline and scope. For exit-4 evidence, `--allow-pending-review`
allows matching while review remains pending. `verify` does not rerun tests.
See [evidence semantics](intentbond/skills/intentbond/references/semantics.md)
for what each result establishes.

## Work with an agent

Give your agent the [development skill](intentbond/skills/intentbond/SKILL.md)
to maintain requirements, code, tests, and links during changes. Configure CI
separately to enforce checks on pull requests.

To adopt formal verification, name the verifier and applicable code in your
project instructions. The same skill follows the
[formal verification workflow](intentbond/skills/intentbond/references/verification.md)
to derive properties, connect proofs to executable behavior, and maintain them
with code changes. The [Rust/Verus worked example](examples/rust-verification)
includes project instructions, a verified production function, caller tests and
deliberate defects that exercise both boundaries.

IntentBond also works manually and in CI. The
[IntentMade integration](https://github.com/kbak/intentmade/blob/main/docs/traceability.md)
is optional.

Optional [assurance assessment](docs/assurance.md) combines existing check evidence,
review, and required decisions without another test or model run. Manual tools,
CI, and factories can use the same contract and optional SDLC process profile.

## Add property tests

Use the [property-testing guide](docs/property-testing.md) to express selected
requirements as assertions over generated inputs. Tests use your existing runner;
examples cover Hypothesis, fast-check, and QuickCheck.

Optional [execution links](intentbond/skills/intentbond/references/execution-links.md)
associate individual test results with requirement coverage and can require
selected tests to run and pass.

## Check selected properties with Alloy or Z3

Formal checks are optional. The [model-checking guide](docs/model-checking.md)
covers authoring models, reviewing assumptions, replaying traces against code,
and retaining results. Committed checks run without an LLM.

Run the Alloy example:

```sh
ib install-alloy
ib alloy-check --root examples/model-checking --manifest checks.json --out /tmp/alloy-check-1
```

Or install Z3 and run the SMT example:

```sh
pip install 'intentbond[smt]'
ib smt-check --root examples/smt-checking --manifest checks.json --out /tmp/smt-check-1
```

`ib chc-check` uses Z3 Spacer to check safety over arbitrary numbers of modeled
transitions. See the [CHC example](examples/chc-checking).

These runners work standalone or alongside tests in `ib check`. Results concern
the model under recorded assumptions and bounds; review and implementation
replay assess its correspondence to real code.

## Inspect requirement evolution

```sh
ib impact --evidence /path/to/check/evidence.json
```

Compare requirement declarations, links, and source changes. The
[granularity guide](docs/requirement-granularity.md) explains how to give
independently changing promises their own IDs.

Impact also shows changed files with no imported artifacts, native coverage and
required execution gaps, and highly connected artifacts. These observations guide
review without establishing completeness. Optional `ib review` worklists preserve
notes and deferred items against the exact checked source. See
[development review](docs/development-review.md) for policy selection and resumable
review.

The optional [change guard](docs/change-guard.md) freezes the caller's accepted
requirement changes, protected paths and retained regression checks. Before
handoff, it flags dropped promises, protected edits and changed or unresolved
checks while allowing implementation refactors that preserve those obligations.

## Documentation and contributing

See the [documentation index](docs/README.md) for guides, examples, and the
[command reference](docs/contract.md). IntentBond's own
[intent](docs/intent.md) and [specification](docs/spec.md) are maintained with its code and tests.
Contributions are welcome; start with
[CONTRIBUTING.md](CONTRIBUTING.md). Report vulnerabilities through
[SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE). Dependencies and optional tools retain their own licenses.
