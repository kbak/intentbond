# Review generator reach

Use this review when broadening a property test or when a passing workload may
never reach the behavior its assertion checks. Keep findings beside the selected
requirement or in the existing review. No additional catalog is needed.

## Identify what the workload can reach

Start from a meaningful state or transition required to challenge the promise.
For a publication retry, distinguish a request that failed before acceptance from
one accepted by the server whose response was lost. Both may raise a timeout;
only the latter challenges receipt reconciliation.

Follow the workload's operations, initial state and generated data to that state.
Inspect these limits where they matter:

- Fixed operation order, weights or action sets. Opposing operations can keep
  canceling each other, preventing accumulated state or repeated failures.
- Small constant pools, comfortable numeric ranges, absent boundary values and
  always-complete records. Check related fields both consistently and, where
  required, inconsistently; independent generation can miss valid combinations.
- Preconditions, filters and resets that exclude required refusal paths or erase
  the state needed by the next operation. Separate a physical harness constraint
  from a behavior the application must handle.
- Constant sequence length, starting state, resource configuration or concurrency.
  Sequential operation generation does not explore concurrent schedules.

Describe a concrete unreachable scenario and its source location. A fixed bound
is not automatically a defect: relate it to the selected promise and execution
budget. Explain uncertainty when the legal domain is unknown.

## Vary the scenario as well as individual inputs

Where useful, generate an action subset, bias, initial population or sequence
length per example. A retry-heavy scenario can explore different states from a
balanced mix of retries and resets. Retain required success and refusal witnesses
alongside broader generation; do not replace the domain with one path tuned to
kill a known mutant. Use the existing library and replay mechanism. A small,
seeded sequence generator can also fit a unittest suite without a new dependency.

Check reach with observations independent of the property outcome. Record server
acceptance before simulating a lost response, then observe a retry reading that
receipt. A generated action name, an outer function call or line coverage alone
does not establish that transition. Assert selected witnesses within the existing
budget; keep missing observations visible rather than filtering them away.
Use the [premise guidance](decomposition.md#check-premise-activation-where-needed)
when another guard can mask the selected behavior.

Retain the executed sequence/seed, initial state and relevant observations on
failure. For a bounded deterministic corpus, repeating the same corpus adds no
new exploration. Broader configurations are explicit test changes, not implicit
changes to the requirement's domain.

Reach evidence says that a selected state occurred. It does not show that the
assertion would detect incorrect behavior there; use a targeted mutation when
that question warrants an experiment.

Source inspiration: Antithesis Skills [input-generation review](https://github.com/antithesishq/antithesis-skills/blob/1fd8470d36a9629a75bda4619a5589d679a40d7c/antithesis-review-inputs/references/anti-patterns.md).
This guidance applies the ideas to ordinary project runners without requiring
Antithesis or its SDK.
