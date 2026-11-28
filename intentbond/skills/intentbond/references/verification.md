# Formalize and verify affected behavior

Use this workflow when the task requests formal verification or the project's
instructions require it for affected code. Read the selected requirement, its
callers and existing proofs together. Project instructions supply the verifier,
applicable paths or behaviors, pinned tools and normal checking command. Respect
those choices, including different tools for different parts of a project. If a
choice is missing, use the established project tooling or resolve the choice when
it blocks execution. Continue property discovery while that decision is open.

An instruction such as “Use Verus for new or changed Rust in this crate, and
deliver the relevant contracts, proofs and boundary tests with the change” is
enough to adopt the workflow. Projects can name another verifier and its native
artifacts in the same instruction. Use existing project documentation and checking
configuration to retain this choice.

## Derive the obligation

Express the affected guarantee beside its existing requirement. Reuse its identity
and follow the project's revision policy when its meaning changes. Identify inputs,
prior state, permitted outcomes, failure behavior
and assumptions. Use the shared [translation guidance](../../property-testing/references/formalization.md)
to preserve the clauses and challenge both missing obligations and extra
restrictions. Use the [discovery pass](../../property-testing/SKILL.md#discover-and-review-properties)
when the properties themselves need investigation.

Include a permitted example and a behavior the property must reject when these
clarify the obligation. Derive them from the accepted requirement or an independent
source. Proceed when the accepted meaning determines the property. Bring unresolved
meaning or a proposed change to that meaning through the project's normal review.

## Connect the proof to the implementation

Identify the exact object being checked and the native assertion that constrains
it. For a verifier checking executable code, put the contract on the function or
contract the application uses and inspect its callers. For generated code, track
the specification, generated implementation and checked obligations together.
For extraction, translation or a separate model, record the source-to-model
mapping and the evidence supporting it. Attribute the result to production behavior
only over the domain covered by that correspondence. Sampled differential agreement
supports the exercised cases.

Account for machine arithmetic, failure and observation semantics in the selected
tool. Keep external calls, dependency contracts, trusted bodies, axioms and model
bounds visible beside the requirement. Check that callers establish preconditions
and preserve the verified result. Exercise relevant I/O, transaction, scheduling
and integration boundaries with tests when the proof leaves them open. A local
decision proof can leave a system-level obligation needing further work.

## Implement, challenge and replay

Maintain the native specification, implementation, proof and relevant tests in the
same change. Reuse existing proofs when they still constrain the affected behavior.
Use the chosen tool's documentation and existing project commands for syntax,
supported constructs and diagnostics.

Run the verifier on the changed source, inspect named obligation results and repair
in-scope failures. Distinguish a code defect, incorrect formalization, tool limitation
and exhausted verification budget before choosing a repair. Keep the promised
domain and guarantees intact during proof search. Changes to preconditions, trusted
code, exclusions or guarantees need the project's existing semantic review.

Check the actual proof dependencies and verification settings against the project's
trust policy. Use native audit facilities where available, inspect the relevant
declarations and flags, and retain the limits of that inspection. Include admitted
lemmas or axioms, proof placeholders, unchecked bodies and disabled checks. A tool
may successfully check a theorem that relies on an unproved assumption. Keep an
obligation unresolved when its dependency audit fails or required audit evidence
is missing. Retain accepted assumptions with the result and review changes to them.

Challenge adequacy with meaningful success witnesses and independent failure cases.
Use native vacuity checks where available. A targeted implementation mutation can
test whether the assertion detects a plausible defect. Confirm it builds and fails
the intended obligation; a parse error, unrelated failure or timeout supplies no
such evidence. Counterexamples from a model may require replay against real code.
Preserve useful cases as regressions. Apply these checks in proportion to the
semantic change and available tooling.

Replay affected proofs with pinned tools through the existing CI/check command.
Retain source identity, native obligation identity, tool versions, assumptions and
results using the project's evidence flow. Required obligations that are missing,
skipped, unsupported, timed out or unknown remain unresolved. An aggregate successful
process exit cannot establish that each required property was checked.

Review changes to assumptions and source correspondence alongside proof changes.
Describe each remaining gap, its affected property, narrower evidence and what would
resolve it. Use the caller's established review policy for accepting deferrals or
weaker claims, continuing independent authorized work while a decision is pending.

## Rust/Verus worked example

The [exclusive-cursor example](https://github.com/kbak/intentbond/tree/main/examples/rust-verification)
declares its tool choice in `AGENTS.md`. Cargo and Verus consume the same Rust
function. A caller uses that decision to filter rows, with integration tests for
the returned sequence. The qualification checks a cursor-equality defect, a caller
that discards the decision, a missing proof observation and successful restoration.

For Verus evidence integration, follow [Cargo and Verus execution links](execution-links.md#cargo-and-verus).
The generic workflow also applies to native rules, generated obligations and
model theorems produced by other project-selected tools.
