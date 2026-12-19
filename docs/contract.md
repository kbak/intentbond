# Command and evidence reference

IntentBond uses the `ib` command from the `intentbond` package.

Scope schema 1 and evidence schema 2 are provisional and may change.

See [result meanings](../intentbond/skills/intentbond/references/semantics.md)
for how to interpret evidence.

## Commands

Optional `ib assess` consumes existing evidence and review through a separate
[version one assurance contract](assurance.md). It does not change the commands,
scope, or check-evidence semantics below.

| Command | Required arguments | Result |
| --- | --- | --- |
| `ib install-oft` | None; optional `--destination DIRECTORY` | Downloads and checksum-verifies the configured OFT release. |
| `ib check` | None | Traces both versions, runs candidate tests, and writes evidence. |
| `ib verify` | `--evidence` | Matches saved evidence to the selected scope, base, and candidate. |
| `ib explain` | Complete OFT item IDs and `--evidence` | Explains selected items from the retained OFT graph and check evidence. |
| `ib impact` | `--evidence` | Compares retained declarations, links, and source-change categories; see [requirement evolution](requirement-granularity.md). |
| `ib peers` | None; optional relative Python files/directories | Inspects Python AST structural peers and sibling asymmetries without modifying or executing source. |
| `ib guard prepare` | `--base`, `--evidence`, `--declaration`, `--out` | Freezes caller-declared requirement changes, protected paths and retained checks outside source/evidence. |
| `ib guard check` | `--evidence`, `--plan`, `--plan-sha256` | Matches source/policy and checks preservation; retains native failure or pending review. |
| `ib compare-python` | `--policy`, `--policy-sha256`, `--out` | Compares preserved Python outputs with a pinned baseline and retains counterexamples. |
| `ib recover` | None; defaults to current clean repository at HEAD | Saves original source and prepares records for documenting existing requirements. `--isolated` creates a separate draft. No agent or tests run. |
| `ib recover-check` | None for an active in-place recovery; `--recovery` for an isolated bundle | Checks proposed documentation, citations, links, and existing tests; review is still required. |

`recover-check --preflight` validates edits, provenance and the OFT graph without
running tests. An otherwise clean result is `incomplete` (exit 5), and `verify`
rejects it even with `--allow-pending-review`.

The command name `recover` refers to reconstructing requirements from existing
sources. See [add traceability to an existing project](recovery.md) for that
workflow and its record format.

The opt-in [change guard](change-guard.md) defines its declaration/plan schema 1,
caller-held digest and source-bound diagnostics. It consumes existing check
evidence without changing check/verify defaults or granting semantic approval.

The opt-in [Python comparison](python-comparison.md) uses policy/report schema 1
without changing native check/verify or repair semantics. Its exits are 0 for
completed finite no-difference, 1 for a completed regression result, 2 for invalid
inputs and 5 for unresolved execution. It grants no semantic approval.

### Conversational requirement discovery

`ib install-skill [--agent codex|claude|both]` links the packaged discovery
skill into the selected user's agent skill directories (both by default).
It is safe to repeat for the same installation and refuses conflicting entries.
This explicit, local setup operation is separate from discovery and MCP.

The optional [requirement-discovery workflow](discovery.md) uses
`ib discover OP [--repo REPOSITORY] [--state EXTERNAL_DIRECTORY] [--input JSON_FILE]`.
The default repository is the current directory. The default state directory
is under `$XDG_STATE_HOME/intentbond/discovery` (fallback `~/.local/state`
for the state root), keyed by the resolved checkout path. Both agents use
the same directory. Existing explicit directories still work. The CLI-only
`list` operation returns summaries for the checkout without reading stdin.
Each [session operation](../intentbond/skills/discover-requirements/references/session.md)
reads one JSON request (stdin when omitted) and returns a JSON result. `serve`
instead serves the same operations as a stdio MCP tool. Successful requests exit
zero; invalid CLI/session input exits two. MCP operation errors are tool results
with `isError`. The provisional session schema is version 1. Discovery records
are advisory and separate from check evidence and acceptance. The chat skill
uses a checkpoint of five and an explicit limit of seven. Legacy requests without
a limit keep advisory budgets. Structured notes, explicit rejections and
proposal record mappings are optional additions to the same session schema.

### Optional formal commands

| Command | Required arguments | Result |
| --- | --- | --- |
| `ib install-alloy` | None; optional `--destination DIRECTORY` | Downloads and checksum-verifies the configured Alloy release. |
| `ib alloy-check` | `--manifest`, `--out` | Checks Alloy assertions and witnesses; retains native results, bounds, and JUnit. |
| `ib smt-check` | `--manifest`, `--out` | Checks Z3 obligations under explicit assumptions; retains native queries, results, and JUnit. |
| `ib chc-check` | `--manifest`, `--out` | Checks modeled reachability with Z3 Spacer; validates invariants or concrete traces and retains results. |

See [model checking and formal verification](model-checking.md) for authoring,
backend contracts, result meanings, and integration with the core. `ib verify`
matches retained evidence to source; it does not invoke a formal verifier.

### Explain saved evidence

```sh
ib explain 'req~session-expiration~1' --evidence /path/to/check/evidence.json
ib explain 'req~session-expiration~1' --evidence /path/to/check/evidence.json \
  --snapshot base --format json
```

`--snapshot` selects `candidate` (default) or `base`; `--format` selects `text`
(default) or `json`. `--oft-jar` and `--java` work as for `check`. No Git checkout
is required. The command verifies retained artifact hashes and source/scope
bindings, then runs the pinned OFT `trace -o aspec` reporter on the saved item
export. OFT computes coverage and links; ib adds the recorded execution and
review context. It does not run the project's test command or write to the bundle.

The provisional JSON schema 1 exposes `artifact` (description, location, Needs,
OFT shallow/deep coverage, `covers`, `covered_by`), immediate `related` locations,
`source`, `scope`, `recorded_check_status`, `tests`, `review`, and `limitations`.
Follow a related ID with another invocation to traverse a design chain. Coverage
refers to the native OFT graph; the recorded diagnostics also show policy failures.

Both text views show the OFT item status, native shallow/deep coverage and
uncovered types separately. OFT 4.9.0 can label a draft `UNCOVERED` even when
its uncovered-types list is empty. That label is retained as reported; inspect
the trace result and diagnostics for structural defects. Draft status, link
coverage, test outcomes and the external review gate do not imply one another.

Several positional IDs select compact output automatically; `--compact` selects
it for one ID. The command validates the retained bundle and loads OFT's graph
once, then returns each distinct requested ID in first-occurrence order. Any
unknown ID or revision fails the whole request without partial output.

Compact text retains full descriptions, per-item coverage and execution outcomes,
with immediate edges referring to a shared table of distinct path/line locations.
Table labels such as `L1` are local display references, not persistent artifact
IDs. Evidence status, diagnostics and limitations appear once. The compact JSON
shape retains schema version 1 and uses `artifacts`, a list of objects containing
`artifact`, `linked_test_execution`, `linked_tests` and
`execution_link_diagnostics`. Other metadata is shared at the top level;
`related` deduplicates by artifact ID and preserves complete IDs and locations.
Without `--compact`, a single ID retains its existing JSON shape.

Context assembly requires no AI inference, relevance ranking or source checkout.
It describes exactly the selected artifacts and their immediate links; it does
not establish that the selection is complete, traverse all indirect dependencies,
or determine whether a requested behavior change is authorized.

`linked_test_execution` remains `not_established` without the optional
[execution-link profile](../intentbond/skills/intentbond/references/execution-links.md).
With that profile, `linked_tests` retains per-artifact and per-case observations,
and `execution_link_diagnostics` explains invalid or unavailable evidence.
Execution attribution traverses only native OFT `COVERING` relationships.
Stale-revision relationships remain graph diagnostics and cannot attribute a test
result to a revised requirement or design artifact.
Baseline explanations report
`not_recorded_for_baseline` for tests, because this bundle's test run targets the
candidate. `review` is the check's recorded gate, not a later approval. Recovery
origin and caller approval decisions are outside ordinary check bundles.

Exit 0 means successful inspection, including inspection of rejected checks.
Missing IDs/revisions, incomplete exports, changed artifacts, or tool errors
return exit 2. An explanation describes saved evidence; it does not match the
current working tree, authenticate the unsigned producer, or establish program
correctness. Use `ib verify` to match current source.

### Check and verify inputs

The separate opt-in `ib repair run` command is specified in
[Bounded repair](repair.md), including its caller-pinned policy, adapter protocol
and exit codes. It uses ordinary native checks and verification in a new copy.
It does not add repair behavior to `check` or `verify` or clear review gates.

For both `check` and `verify`:

- `--repo` defaults to the repository containing the current directory, including
  when invoked from a subdirectory. An explicit path must name the repository
  root. The repository must have a HEAD commit.
- `--base` defaults to the merge base of HEAD and the default branch. The CLI
  identifies that branch through `origin/HEAD`, preferring its local branch when
  present. Without `origin/HEAD`, it looks for local `main`, then `master`.
  It uses existing refs without fetching. On the default branch itself, or with
  detached HEAD, the baseline is HEAD. If no default branch or unique merge base
  can be found, supply `--base COMMIT` explicitly. For changes based on another
  feature or release branch, also supply the intended starting commit.
- `--candidate` defaults to `worktree`; it also accepts a commit or ref.
- With no `--scope`, read `.intentbond/scope.json` from the resolved baseline
  commit. Only if that path is absent, read the legacy root `scope.json` from
  the same commit. An invalid preferred file fails the check, even if the legacy
  policy is valid. An explicit path is read as-is, relative to the current directory.

`check` creates a fresh `ib-evidence-*/check` directory in system temporary
storage and prints the evidence path. To retain evidence elsewhere, supply
`--out`: it must be a new directory outside the repository. Keep the full output
bundle when moving or retaining evidence. If the system temporary directory is
inside the repository, an explicit output path is required.

The check's text summary retains the `STATUS: /path/to/evidence.json` first line
and prints baseline/source identity, test counts and source stability, review
status, and available review/trace/test artifact paths. It shows up to five
diagnostics (600 characters each) and three reported failing cases (650 detail
characters each). When no failing case is available, it shows a bounded test-log
tail. Excerpts and omitted diagnostics/cases are labeled. Full evidence, reports,
exit codes and validation policy are unchanged; consumers needing structured
results should read evidence.json. `review.patch` covers changes selected for semantic review,
so the caller still reviews the full candidate Git diff, including new files.

The CLI also shows available recorded durations: the sum of OFT import/trace
commands and the configured test command separately. Missing durations stay
absent. These are command timings, not total check time or agent-effort measurements.
`check --progress` follows `tests.log` on stderr while validation runs, including
output from commands that fail or time out. Output may be delayed by the test
program's buffering. The retained log remains complete and unchanged; stdout
keeps the normal final summary. Following is opt-in, and a display failure does
not change validation, its exit code, or the semantic review gate.

For `verify`, use the same baseline and scope as the original check. If the
default baseline has moved, pass its original commit with `--base`.

CI integrations that compare the exact committed policy bytes can use
`intentbond.config.commit_scope_path(repo, commit)` with a resolved commit.
It returns the preferred repository-relative path, or `None` when the commit
contains neither path. Git lookup errors propagate to the caller.

Checks use the JAR selected by `--oft-jar` or `INTENTBOND_OFT_JAR`, falling back to the
user cache. `--java` selects the Java executable. Provision these tools before
running a check.

## Scope

```json
{
  "schema_version": 1,
  "name": "session",
  "inputs": ["requirements.md", "session.py", "tests", "run_tests.py"],
  "specification_paths": ["requirements.md"],
  "test_paths": ["tests", "run_tests.py"],
  "required_coverage": {"req": ["impl", "utest"]},
  "policy": {
    "require_revision_increase": false,
    "allow_skipped_tests": true
  },
  "tests": {
    "format": "junit",
    "command": ["python3", "run_tests.py"],
    "report": "test-results.xml",
    "timeout_seconds": 30
  }
}
```

`inputs` selects files for OFT. Each root must contain files at both versions.
Paths are literal, repository-relative POSIX paths; `.` selects the whole
snapshot. Path escapes and `.git` paths are rejected. Overlapping input roots
are imported once.

OFT import diagnostics stop checking, including warnings from a successful
process. A leading JVM `Picked up JAVA_TOOL_OPTIONS` notice matching the current
environment is configuration information; it stays in the original import log
and does not count as an OFT diagnostic. JVM options remain in effect, and any
additional or unmatched output still stops the import.

JSX/TSX files use OFT 4.9.0's existing JS/TS tag importer through temporary,
byte-identical aliases; retained exports restore original paths and line numbers.
Python files use Python's tokenizer to select actual comment tokens before OFT
import. Strings, docstrings and embedded fixture examples contribute no tags.
The temporary import view preserves original relative paths and physical line
numbers; snapshots and executed source remain unchanged. Tokenization errors
stop the import with a file-specific diagnostic. The interpreter running ib
must understand the selected Python source's lexical syntax.
Lean files use a comment-only temporary `.js` view for OFT's existing tag parser.
The view recognizes line comments, nested block comments and documentation
comments, excluding ordinary/raw strings, character literals and escaped
identifiers. Standard `s!`, `m!` and `f!` interpolation expressions retain their
actual comments. Original `.lean` paths and physical line numbers are restored
in exports. Unterminated lexical boundaries fail with their source location;
ignored valid Lean coverage tags fail before test execution. Source snapshots
and executed files remain unchanged. Parser-directed/custom string syntax is
outside this lexical adapter's contract; no Lean parser or kernel is invoked.
Recovery reuses this reader on both source versions to permit standalone `--`
coverage-comment additions and removals. Theorem statements, proof bodies and
tag-shaped text inside literals remain protected from recovery edits.

The reuse boundary is deliberate: OFT 4.9.0 supplies tag parsing and tracing but
does not select `.lean`; its native extension aliases alone would count strings
as tags. Python's tokenizer cannot read Lean, and requiring a Lean installation
would add a runtime prerequisite to the checker. The small comment reader follows
the core lexical forms described by Lean 4.35.0's `Lean.Parser.Basic` and
`Lean.Parser.StrInterpolation`; it does not copy their implementation or claim to
parse Lean's extensible grammar. Full Lean validation remains the caller's command.

Graph validation consumes the exported OFT graph. Standalone short coverage
comments that were not imported produce a location-specific error before tests,
including on unsupported file extensions. This is an import diagnostic, not a
check of executable behavior or assertion adequacy. Other languages retain
OFT's native annotation recognition. A Lean `proof` annotation is a trace link,
not evidence that the corresponding theorem was checked or matches its requirement.

The `.intentbond/recovery/` namespace is reserved for recovery records and
excluded from OFT import, even under `inputs: ["."]`. Source citations can
quote historical annotations; these must not count as current trace links.
Records present in the checkout still participate in source identities and test
snapshots. Ordinary checks do not require them after adoption; see
[retaining recovery provenance](recovery.md#review-commit-and-continue-development).

`specification_paths` and `test_paths` must lie within inputs and must not
overlap each other. Include test helpers, fixtures, and runner configuration in
test paths to expose their changes for review.

Optional `review_paths` is a nonempty, unique list of literal relative paths
using the same path rules. It selects additional files for semantic review
without adding OFT inputs. For example, `"review_paths": ["examples", "fixtures"]`
can expose edits to illustrative requirements without importing them into the
project's graph. Select narrower `inputs` to exclude those examples: review
selection never subtracts a file already included in `inputs`. This field is
bound to the trusted scope and evidence digest. It does not grant specification
rewrite permission during recovery, create requirements, or satisfy test links.

Optional `review_globs` is a nonempty list of unique, case-sensitive patterns.
Each pattern matches the complete repository-relative POSIX path in either
captured manifest. Within a component, `*` matches zero or more characters and
`?` matches one. A whole `**` component matches zero or more path components.
Wildcards include leading dots. Brackets, embedded double stars, NUL, escapes
and noncanonical paths are rejected. Other characters are literal. There is no
shell expansion, negation or implicit directory recursion.

For example, `"review_globs": ["**/*.rs"]` selects `build.rs`, `tests/api.rs`,
`examples/demo.rs`, `benches/io.rs` and nested Rust files anywhere. Add
`"**/Cargo.toml"` if manifests also require review. Existing literal
`review_paths`, specification paths and test paths all remain additive. A prose
edit can still require review when one of those selections covers it.

The CLI and Python's `intentbond.review.changes(base, candidate, before, after, scope)`
use the same selection. For a commit comparison, resolve both revisions, load
`load_baseline_scope(repo, base_commit)`, and pass that scope and the two
snapshots unchanged. A move contributes its selected old and new paths as a
deletion and addition. Unselected paths still participate in both manifest
identities. Candidate edits to the scope take effect only after baseline adoption.
The resulting record identifies changes requiring review. The caller retains
human acceptance authority.

`required_coverage` selects artifact types and their minimum `Needs`. Selected
artifacts must originate within specification paths. An empty needs list is
valid. To use a design chain, for example, select `{"req": ["dsn"], "dsn":
["impl", "utest"]}`. OFT validates the relationships and revisions throughout
the chain.

The scope can be maintained in the project repository or in separate
configuration. The same approved scope applies to base and candidate.

By default, it comes from the baseline commit; changes to the candidate's copy
do not change the checking rules. A missing or invalid baseline scope fails
without falling back to the working copy. An explicit `--scope` reads the file
as-is, even when it is inside the repository: `--scope .intentbond/scope.json` does not read
the baseline version. Keep that approved copy outside candidate control for
checking and verification. Trust depends on the selected version and who can
change it, not its directory. Changes to the approved scope require authorization
and a fresh check. OFT's `Status: approved` and files written by the candidate
do not grant that authorization.

A controller can retain the accepted baseline commit and the canonical scope
digest from its own accepted check (`predicate.scope.sha256` in `evidence.json`).
Pass that commit with `--base` and the digest with `--scope-sha256` to both
`ib check` and `ib verify`. The digest binds the parsed policy, including the
test command. JSON whitespace and key order may vary. A changed policy fails
before tracing or test execution. Have the controller supply these arguments
independently of the candidate. Record paths outside the accepted tracing
inputs and the reason for any proposed expansion alongside the functional
test result. Only a separately accepted policy gets a new pin.

Unknown fields, duplicate JSON keys, invalid types, and unsupported schema
versions are errors. Both versions must pass tracing and configured coverage
checks. Validate a baseline's tests with base equal to candidate; subsequent
change checks trace the base and run only the candidate's tests.

An empty candidate normally fails. `allow_empty: true` permits status `empty`
(exit 3) when no other check fails. Removed artifacts remain in the review
record; empty scope does not count as successful coverage or test execution.

## Review and revision policy

Specification and test changes are compared against the baseline. The comparison
includes OFT artifact content, revisions, relationships, obligations, and file
content/modes. It covers intermediate design artifacts and prose outside
artifact blocks. `review.json` records the changes and their source/scope
digests; `review.patch` displays the text diff.

`summary.md` labels added, removed and modified items and shows before/after
description excerpts for up to 20 items. Each side includes up to 240 description
characters, with ellipses for omitted text. Excerpts normalize whitespace and
start near the first description difference when possible; they can omit later
differences and metadata changes. Full records remain in review.json/review.patch.
Rendering uses already-collected evidence and does not infer rationale or approval.

When automated checks pass, any specification or test change produces
`review_required`. The caller's review process decides whether the change is
adequate and authorized. Ordinary edits covered by the task proceed to that
review. Conflicts with approved requirements need a decision through the
caller's existing question or review process.

`policy.require_revision_increase` defaults to false. When true, imported
content changes require a higher revision, and revisions may not decrease. When
false, revision changes are left to review. OFT always checks reference
revisions.

Review must assess the meaning of changed requirements and the adequacy of
assertions. Structural references alone cannot establish that a requirement is
satisfied or that its particular test ran.

## Test execution

`tests.command` is an argument array. Shell syntax requires explicitly selecting
a shell, for example `["bash", "-c", "make test"]`. Commands run in the captured
candidate with the invoking account's permissions and inherited environment.
`PROJECT_DIR` points to that snapshot, and Python bytecode writes are disabled.
Set `TMPDIR` to place snapshots on a volume accessible to containerized tests.

`tests.timeout_seconds` must be an integer from 1 to 86400. The runner stops
remaining processes in the command's process group after completion or timeout.
It retains command arguments and output; it does not record environment values.
Use an isolated worker when commands need restricted access to the host.

| Format | Configuration | Passing result |
| --- | --- | --- |
| `junit` (default) | Set `tests.report`, or `tests.reports` for multiple relative file paths. | Exit 0, fresh complete reports, at least one passing case, and no failures or errors. |
| `command` | Omit `tests.report` and `tests.reports`. | Exit 0 from the configured command. No case counts or skip results are recorded. |

For a project with several runners, use one existing aggregate command or an
explicit shell command that invokes them and propagates failures. For example:

```json
{
  "format": "junit",
  "command": ["bash", "-c", "python -m pytest --junitxml=backend-results.xml && npm --prefix frontend test -- --run --reporter=junit --outputFile=results.xml"],
  "reports": ["backend-results.xml", "frontend/results.xml"],
  "timeout_seconds": 900
}
```

Adapt runner flags to the project. All listed reports must be fresh, regular files
in the captured candidate; duplicates, missing reports and stale reports fail.
Originals are retained as `tests-1.xml`, `tests-2.xml`, etc., and merged into
`tests.xml`. Report paths provide enclosing suite names to distinguish identical
case names across runners. Existing testcase properties, including optional OFT
execution links, are retained. This adds no task runner dependency. A suite run
separately outside this command is not included in the check evidence.

When execution stops early or a report is invalid, collection still retains each
available safe original, including malformed bytes for diagnosis. Available
native Verus reports are retained independently too. The test result's
`report_errors` list records collection and validation problems separately from
the command's exit code and any timeout diagnostic. For multiple reports,
`reports` lists the retained originals with their original configured indices;
`tests.xml` and complete suite counts are produced only after all configured
reports have been retained and validated. Partial collections remain nonpassing
and provide no execution-link claims. The CLI shows bounded failure excerpts
from available originals, including captured test output, and paths to the
reports containing those failures.

The JUnit adapter accepts unnamespaced XML and rejects DTDs and entity declarations
regardless of encoding, malformed or inconsistent reports, and reports already
present in the candidate. Entirely skipped or empty suites fail.
`policy.allow_skipped_tests` defaults to true; false also rejects mixed
passing/skipped suites. Suite-level errors fail.

For pytest **9.1.1**, `-p intentbond.pytest_junit --junitxml=results.xml` enables
the packaged subtest producer adapter. Native pytest counts subtests without
emitting a separate testcase for each; the strict completeness check rejects
that report. The adapter feeds each subtest to pytest's JUnit writer with a
distinct ID and closes it as a complete case, preserving outcomes, properties
and output. Parent cases remain present, and pytest's execution and exit status
are unchanged. Runtime exceptions during a subtest remain pytest call failures;
setup/teardown errors remain errors. Counts therefore include parent cases and
reported subtests, not just collected test functions. No report counts are
rewritten and the consumer's completeness checks remain unchanged. Loading the
adapter with a different pytest version and JUnit enabled is an error; revalidate
it when upgrading the pinned producer. It is opt-in and requires pytest in the
test environment; pytest is not an ib runtime dependency.

With the optional [execution-link profile](../intentbond/skills/intentbond/references/execution-links.md),
`tests.execution_links.required_artifacts` can require passing observations for
selected named OFT keys (`type~name`, without revisions). Each key must resolve
to exactly one candidate revision inside the configured types and test paths.
Missing declarations, unobserved/skipped checks, ambiguous or nonpassing outcomes
reject the overall check. `verify` enforces the same rule against retained data.
Omitting this field preserves diagnostic-only execution links. The gate cannot
establish generator adequacy, parameter completeness or requirement satisfaction.
The separate test-result attestation remains a suite result; a passing suite can
coexist with a rejected check when a required artifact was not observed.

## Source identity

The source digest is SHA-256 of canonical JSON containing sorted `{path, mode,
sha256}` entries. JSON uses sorted keys, ASCII escaping, compact separators, and
no trailing newline. Modes are `100644` (regular file), `100755` (executable file), or `120000`
(symlink). The retained manifest
contains those exact bytes.

Commit snapshots read Git blobs, unaffected by archive export attributes.
Worktree snapshots include tracked files as present on disk and untracked
nonignored files, including files outside trace inputs. Deleted tracked files
are absent. Tracing and tests consume the same captured candidate.

Before/after checks detect modifications to captured source and concurrent
changes to the original candidate. They cannot detect a command that changes and
restores source while running. Ignored untracked files, Git metadata, installed
dependencies, environment, and network state are outside source identity.
Snapshots omit `.git` and ignored local environments, reject submodules, and
leave Git LFS pointers unexpanded.

Relative symlinks within captured source retain their Git mode (`120000`) and
target bytes; their digest hashes the target string, not the referent. File and
directory links, link chains and dangling internal links are preserved for tests.
Absolute links, escaping targets, cyclic link chains and links into Git metadata
are rejected. A checkout filesystem must support native symlinks. Ignored targets
are not copied just because a link points to them.

OFT imports actual files once, without following aliases. Select the actual paths
in trace inputs and specification/test review paths, including when selecting a
subtree through a directory alias. Explicit alias inputs report this requirement.
Source identity and before/after checks include link targets and modes even when
they are outside the trace inputs. Review diffs show changed link targets rather
than dereferenced contents.

## Evidence files

### Derived development-review output

`ib impact` additionally reports `inspection`: baseline/candidate OFT artifacts,
changed-file annotation status, native coverage gaps, required execution gaps and
resolved immediate-link hubs. `ib explain` additionally includes `degree` for each
selected artifact. These are additive report fields; check evidence, scope defaults
and exit meanings are unchanged.

`ib impact --compact` changes only text presentation: counts, recorded statuses,
source-classification availability and limitations remain visible, with up to five
examples per native coverage/required execution gap category. Omission counts and
a full-output command make remaining details accessible. Changed-file tracing
categories and linked execution outcomes are summarized; hubs are counted.
The default text remains detailed. JSON remains complete even with `--compact`;
neither view reruns project tests, matches current source or clears review.

`ib review start --repo ROOT --evidence FILE --out NEW_DIRECTORY` freezes a local
worklist. `ib review next|status|record --worklist DIRECTORY` resumes against the
same evidence, source and trusted scope. Record requires an exact task ID and
`--state pending|reviewed|deferred`; reviewed/deferred require `-m NOTE`. All accept
`--format text|json`; matching checkout/bundle/scope locations can be overridden.
Start alone uses OFT; subsequent operations validate retained artifacts and source
without tracing or tests. Start/record exit 0 means command success; next/status
exit 4 means pending/deferred progress, 0 means all frozen items reviewed; errors
exit 2. These results grant no semantic approval and never clear check review.

Plan/progress records use schema version 1 in a fresh directory outside source and
evidence. Progress is bound to the full frozen plan and exact evidence bytes.
Every changed captured file and relevant immediate artifact neighborhood remains
enumerated; omissions/duplicates/reordering are errors. New evidence/source/policy
requires a new queue. Atomic replacement and a writer lock prevent partial writes
and competing updates. Notes are unsigned local records, not trusted assurance
review receipts. See [development review](development-review.md) for state meanings,
scope adoption, relocation and review boundaries.

### Optional execution links

For a JUnit scope, `tests.execution_links` can select format
`junit-properties-v1` and a nonempty `artifact_types` list. JUnit testcase
properties named `oft_id` then identify the exact OFT test artifacts executed.
See the [profile and producer example](../intentbond/skills/intentbond/references/execution-links.md)
for configuration, evidence fields, supported outcomes and limitations.

This adds no runtime dependency or default execution-completeness gate. Unknown
IDs or invalid supplied metadata reject the check; missing observations remain
visible and reject the check when named in `required_artifacts`. With the profile
disabled, existing behavior and bundles remain valid.

### Cargo and Verus producers

The [Rust execution example](../examples/rust-execution/README.md) includes
source-local OFT bindings, the supported invocations and a multi-report scope.
The Cargo producer prints nextest failure output at the end of the run for
retention in `tests.log` and stores failed test output in JUnit. Successful test
output remains suppressed.
For Verus, set `tests.verus_reports` to a nonempty, unique subset of the
configured JUnit report paths. Each selected path requires a fresh sibling
named `<report>.verus.json`. The checker retains the original bytes as
`verus-N.json` using the JUnit report's one-based index. On successful
checks, verification requires the native file, its recorded digest, a
successful whole-crate outcome, and matching individual JUnit function results.
This optional field is available only for JUnit scopes.

To share compilation within one check, set `"cargo_build": {}` inside `tests`
and add `--use-captured-build` to each participating `intentbond.cargo_junit`
invocation. The checker builds a locked workspace archive before starting
`tests.command`. Optional `packages` (a list of package names) and `features`
(a Cargo feature string) select the build once. A producer requesting the
archive rejects its own `--package` or `--features`. Each invocation still
accepts its own bindings, selection, fixture environment and fresh report path.
The fresh-target producer remains the default. See the
[migration and build trust boundary](../examples/rust-execution/README.md#reuse-one-captured-build).

Set `"cargo_build": {"doctests": true}` to also execute
`cargo test --doc --locked` with the same package/feature selection and private
target directory before discarding compilation outputs. This reuses compilation,
not test results. The option defaults to false and must be a boolean. Doctests
share the overall test timeout; a nonpassing command stops preparation and
prevents passing evidence. Source stability checks cover both commands.

The build record's optional `doctests` field retains the command, status, exit
code, duration and `cargo-doctests.log` path. Verification requires the matching
successful record and hashed log when the scope opts in. Cargo's command outcome
does not provide per-case execution links or enforce nonzero doctest discovery.
The CLI shows archive preparation and doctest durations as portions of the
overall test time. Update evidence consumers to this checker version before
adopting the new scope option.

### Bundle contents

| Files | Contents |
| --- | --- |
| `scope.json`, `base-manifest.json`, `candidate-manifest.json` | Checked scope and source identities. |
| `base-items.xml`, `candidate-items.xml`, `*-import.log`, `*-trace.log` | OFT exports and execution logs. |
| `review.json`, `review.patch` | Specification and test changes. |
| `summary.md` | Human-readable results, changed items, and links to detailed records. |
| `tests.log`, optional `tests.xml` | Command output and retained JUnit report. |
| `evidence.json` | Check outcome, identities, tool versions, review state, diagnostics, and artifact hashes. |
| `test-result.json` | Test attestation, emitted only when execution has a confirmed stable source. |

`evidence.json` uses an unsigned [in-toto Statement
v1](https://github.com/in-toto/attestation/blob/main/spec/v1/statement.md). Its
subject is `candidate-manifest.json` and the source digest. The predicate type
is `https://github.com/kbak/intentbond/check/v0.2`. Error statements
may have no subject if source capture failed.

`test-result.json` uses the [in-toto Test Result
predicate](https://github.com/in-toto/attestation/blob/main/spec/predicates/test-result.md),
with the same subject and a digest of the scope file. It omits per-test names.
`tests.source_status` is `matched`, `changed`, or `unchecked`. Changed or
unchecked source suppresses this attestation, even if the subprocess passed; its
outcome remains in the check record for diagnosis. Verification requires
`matched`. Evidence without that field needs a fresh check.

Artifact hashes detect changes relative to the record. Statements are unsigned;
the caller's storage and access controls must establish who produced them.

## Sharing evidence

Treat evidence bundles as private. Test commands inherit the invoking
environment, and their stdout/stderr is retained verbatim in `tests.log`.
JUnit output, patches, source snapshots and local paths can also contain secrets
or private project data. Evidence verification checks integrity, not privacy.

Keep the original bundle intact in private storage. To share publicly, make a
separate copy, remove unnecessary files and redact sensitive content. Run
`gitleaks dir --redact /path/to/share-copy` and manually inspect the remaining
content; pattern matching cannot identify every secret or private detail.
Label the copy as sanitized, not as the original verified bundle: changing files
invalidates their original hashes and may make `ib verify` reject it. Use a
private channel for the intact original when reproducible verification is needed.
Never attach raw logs or a complete bundle to a public issue by default.

## Exit codes and verification

| Check exit | Status | Meaning |
| --- | --- | --- |
| 0 | `passed` | Automated checks passed; no specification or test changes need this review gate. |
| 1 | `rejected` | Trace, policy, test, or source-stability checks failed. |
| 2 | `error` | Invalid input, missing tools, or execution/evidence setup failure. |
| 3 | `empty` | Empty selected scope; no successful coverage or executed-test claim. |
| 4 | `review_required` | Automated checks passed; specification or test changes await review. |

Preserve the current invocation's exit code as well as its bundle. A failed
invocation cannot be replaced with an earlier passing bundle.

`verify` checks retained artifacts and outcomes against the trusted scope, base,
and actual candidate contents. It normally accepts only `passed` evidence.
`--allow-pending-review` also accepts `review_required` and returns `review:
required`; the caller must still complete review before accepting the change.
Caller-required code review also applies to exit-0 checks.

Verification matches contents; it does not rerun tests. A worktree can match a
later exported commit with a different commit ID when the full manifest matches.
Rerun checks after repairs or shared-branch updates that change the candidate.

## Source, tracing and review boundaries

New check evidence and `review.json` include `source_boundaries`: a sorted inventory of changed paths from the complete captured base/candidate manifests. Each path records addition/deletion/modification, membership in `inputs`, and selection by `specification_paths`, `test_paths`, or additional `review_paths` and `review_globs` (reported as `specification`, `test`, or `review`, in that precedence order). Counts are named for those exact meanings. Requirement-change entries and file-change entries in `review.changes` can describe the same path, so their count is not a distinct changed-file count.

A file outside the selected semantic-review roots is still included in full source identity when it belongs to the captured manifest. Editing it after a check invalidates source verification. This inventory does not expand the frozen scope, infer missing requirements, or certify the meaning of excluded files. The ordinary full candidate diff may still require review by the consuming workflow.

Source identity, OFT structural coverage, executed assertions and semantic approval are separate results. `review_required` means the selected changes need external review; it is neither approval nor rejection. `passed` does not turn out-of-selection documents into semantically approved artifacts.

`ib check`, the human summary and `ib explain` expose these boundaries. Verification recomputes new inventories from retained manifests and the trusted scope. Older schema-2 evidence remains readable: `ib explain` derives the inventory from its retained manifests without rewriting historical records.


### Fixture imports and illustrative IDs

Optional `trace_exclude` is a nonempty, unique list of literal relative paths or
directory prefixes within `inputs`. It affects only OFT import. Files remain in
the captured source, available to tests, and selected for review according to
`specification_paths`, `test_paths`, `review_paths` and `review_globs`. For example, import `tests`
and exclude `tests/fixtures` to keep fixture application IDs out of the product
graph while reviewing fixture changes. This is trusted scope policy; editing a
candidate scope does not change the policy used for a check.

Write Markdown declaration IDs on their own lines. For a literal example, prefix
the inline ID with prose such as “Example:”; a line starting with a backtick ID
can be an OFT declaration even when followed by a sentence. IntentBond diagnoses
those imported lines before tests without rewriting OFT's grammar. Historical
recovery inventory still records them for explicit identity reconciliation.

### Issue-scoped Python recovery

For an initial change on a repository without a checking scope, select an existing
behavior that the change interacts with. Give `ib recover-issue` a short
`--name`, a single-line `--claim`, and `--implementation path:line` and
`--test path:line` pointing at UTF-8 Python function or class declarations in
distinct files at committed HEAD. Supply a new `--out` directory and finish with
`--run-tests` followed by the project's test command and arguments. The command
runs against the disposable candidate, with the runner's command-exit checking
and a 120-second timeout. Its dependencies must be available there.

The bundle retains the original snapshot, the citations and the native recovery
review. A successful proposal returns exit 4 and an isolated draft with a
comparison commit identified in `issue-result.json`. Use that draft and commit for
authorized subsequent edits and ordinary checks. The recovered claim remains
inferred until the caller reviews it. Existing uncommitted source changes are
outside this HEAD-based proposal. Use full recovery for broader scopes or
different languages, and ordinary maintenance for an accepted baseline.

### Bend source annotations

Selected `.bend` files use a comment-only import view with original paths and
physical line numbers. The view recognizes `#` comments outside strings and
character literals, including escaped quotes and multiline strings; invalid
UTF-8 and unterminated literals fail closed. Source bytes remain unchanged.
Missing targets, stale revisions and ignored valid tags remain errors. Projects
must run their own Bend verification command: trace tags neither execute proofs
nor establish their soundness. See the [Bend annotation requirement](spec.md#import-bend-annotations-from-comments-with-original-locations).

### Inspect Python structural peers

```sh
ib peers src/pkg --focus Handler.run
ib peers src/a.py src/b.py --format json
ib peers --repo /path/to/project src --compact --max-groups 8
```

`ib peers` is an optional, read-only syntactic cue for Python codebases using
Python's standard-library `ast` module. It does not require Git, Java, OFT or
target test execution, never imports or runs target code, and never modifies the
selected directory.

- `--repo` selects the root directory (default: current directory).
- Positional paths are canonical repository-relative POSIX paths to `.py` files
  or directories (default: `.`). Absolute paths, `..`, `.git`, symlink parents,
  explicit symlink targets and missing paths are rejected. Directory walks
  expand `.py` files in sorted order, skip symlinks without following aliases,
  and ignore `.git`, `.intentbond`, `__pycache__`, `.venv`, `venv`,
  `.pytest_cache`, `.ruff_cache`, `.hypothesis`, `build`, `dist` and
  `*.egg-info`.
- `--focus SYMBOL` may be repeated to restrict peer groups to functions or
  methods matching a class name, method/function name, qualified name
  (`Class.method`) or `path:qualname`. Unmatched focus symbols are reported
  explicitly rather than silently dropped.
- `--max-groups N` bounds the number of reported peer groups (default: `14`;
  must be at least `1`).
- `--format` selects `text` (default) or `json`. `--compact` bounds peer and
  asymmetry excerpts in text output while leaving JSON complete.

Parsed functions and methods are grouped into deterministic structural families:
`dispatch_slot_method_peers` (same method name across classes plus one-hop
top-level delegates), `dispatch_family_peers` (sibling prefix-dispatched
handlers such as `_print_*`, `_eval_*`, `visit_*`, `handle_*`, `do_*`,
`parse_*`), `sibling_subclass_peers` (classes sharing a base class and method
name, incorporating class attributes into `__init__`), `field_family` (methods
referencing a shared `self.<attr>`), and `callers_of` (functions/methods
calling a shared helper). Near-identical groups (subset with Jaccard similarity
at least `0.9`) are deduplicated, and majority-vs-minority sibling asymmetries
are ranked deterministically.

Per-file `SyntaxError` or UTF-8 decoding failures are recorded in
`unparsed_files` so valid sibling files remain inspectable. Exit `0` means
successful inspection. Invalid arguments, unsafe/missing paths, selections with
zero `.py` files, or selections where every `.py` file fails to parse return
exit `2`.

The provisional JSON schema `1` exposes `root`, `inputs`, `files_analyzed`,
`unparsed_files`, `functions_parsed`, `focus_symbols`, `unmatched_focus`,
`peer_groups` (each with `basis`, `root`, `total_family_size`, structured
`peers` with `name`, `path`, `start_line`, `end_line` and `role`, plus
`sibling_asymmetry`), and `limitations`. Results are advisory inspection cues
only: they do not prove defects, establish completeness, or change `ib check`,
`ib verify` or semantic review gates. See the
[Python peer inspection requirement](spec.md#inspect-python-structural-peers-without-modifying-source).
