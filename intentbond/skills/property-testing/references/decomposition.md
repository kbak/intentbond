# Decompose a selected property

Consider decomposition when a guarantee spans several stages or intermediate
states are expensive to reach through the parent test. Use the shared translation
guidance to preserve the legal domain and permitted behavior. A direct check may
already be sufficient; decomposition has no established general detection or
cost advantage.

## Derive obligations at actual boundaries

Work backward from the specified guarantee and its observation point. What must
hold before a return, branch, loop iteration or dependency call for that guarantee
to follow? Include failure paths. For each useful obligation, record beside the
parent requirement:

- The predicate, inputs/prior state, observation point and assumptions.
- The actual code boundary and the producer and consumer of its state.
- A violating example, permitted example, generator and independent oracle.
- Its connection to the parent and whether that connection is assumed, sampled,
  reasoned about or machine-checked within stated bounds.

Use existing callable seams or observation hooks. If internal state is inaccessible,
check the enclosing callable and retain that observation gap. Avoid refactoring
production code solely to obtain a decomposition. An implementation invariant
sufficient for a guarantee is not automatically a new public requirement.

## Check the connections

Check that each producer establishes its consumer's preconditions, relevant paths
invoke the stages, and callers preserve and use their results. For a cycle, identify
initialization and preservation obligations for an inductive invariant. Try to
construct a parent violation while every local property holds: omitted calls,
discarded results, representation mismatches and changes between stages can break
the connection.

Exercise actual code with independently justified oracles and retain a parent or
caller integration test. Distinguish upstream-reachable states from extra helper
robustness checks. Passing samples and a prose composition argument do not prove
the parent; even a verified implication still needs its premises established.

## Check premise activation where needed

For a conditional `A => G` at risk of vacuity or guard masking, construct a feasible
witness and assert the relevant input/prior-state facts independently of `G`.
When testing one rejecting guard, let the other relevant guards permit progress;
retain required success and meaningful guard interactions too.

Use fixed witnesses or asserted coverage observations for selected premises.
Listing a category in a generator or logging events does not establish that the
search reached it. Input assertions alone do not prove internal reachability;
record inaccessible or infeasible premises as gaps. A failed activation assertion
may identify a harness problem rather than a production defect. Do not discard it
with `assume` or weaken the parent domain to obtain a pass. Keep witnesses within
the existing budget; avoid exhaustive tables or extra warm-up searches hidden in
a property. Activation establishes only the exercised premises, not adequacy of
the assertion or its composition.

## Example: report completion

For `junit_counts` → `merge_reports` → `counts_pass`, check that parsing preserves
outcomes and rejects incomplete reports, merging preserves every input's evidence,
and policy accepts permitted success while rejecting failures and strict-policy
skips. Keep a composed XML-to-policy check. A passing case alongside a suite error
isolates the suite-error guard; a passing case alongside a skipped case isolates
strict skip policy.

**Unproven connections:** the producer must truthfully report execution, inputs
must remain stable during reads, and callers must supply all reports and enforce
command success. All helper checks can pass while a caller ignores a failed command.
The test generators also need not represent every supported report dialect.

Source: [Catching bugs with fractional proofs](https://theorem.dev/blog/catching-bugs-with-fractional-proofs/).
The article motivates proof-guided decomposition; it does not establish a general
automatic decomposition algorithm or universal complexity guarantee.
