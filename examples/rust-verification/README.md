# Verify an executable Rust decision

This project applies IntentBond's generic formal verification workflow to exclusive
cursor filtering. Its [project instructions](AGENTS.md) select Verus and its
[requirements](requirements.md) state the property and examples. The
[function](src/cursor.rs) carries a contract that checks every allowed and rejected
input. The [caller](src/lib.rs) uses the same executable function under Cargo.
Caller tests exercise filtering, ordering and duplicate preservation.

## Run the example

Use the pinned tool setup in the [Rust execution example](../rust-execution/README.md#toolchain-and-installation)
and install the current IntentBond package. Set `VERUS` to that release's executable
and keep Cargo, rustc and cargo-nextest on PATH. The example needs no service or
Cargo dependencies. Verus uses the solver bundled with its pinned release.

From the IntentBond source distribution or checkout, run the qualification in a
fresh directory outside the repository:

```sh
python scripts/check_rust_verification.py --out ../cursor-qualification
```

It copies the project, adopts its scope as a baseline and checks each candidate
through IntentBond. Native Verus and Cargo evidence is retained for each case.
To develop the example separately, copy this directory into a Git repository,
commit the baseline, and use the normal `ib check` workflow. Its scope runs
`run.py` to collect named Cargo tests and native Verus outcomes.

## What the qualification establishes

The unmodified example must pass, and its evidence must verify against the source.
Changing the strict cursor comparison to allow equality must fail the executable
function's proof and its boundary test. A caller that inverts the verified decision
must fail its integration test while the function proof still passes. Removing the
proof binding must leave required execution evidence missing. Restoring the source
must pass again. Compilation and tool errors cannot count as detected mutations.

The universal proof covers the cursor decision over `u64` values. Tests supply
sampled evidence for the iterator caller. The qualification measures sensitivity
to these concrete faults. Effectiveness on other codebases requires further use.
