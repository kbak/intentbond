# Diagnose a targeted mutation

Use this procedure for an authorized experiment asking whether a selected check
detects a realistic fault. A surviving mutant is an observation to investigate;
it does not identify the weak link by itself.

## Establish the comparison

Run the unmodified selected checks successfully in the same environment and at
the same source state used for the mutant. Record the target requirement/test,
patch, predicted violating behavior, runner configuration and replay details.
Inject one plausible implementation mistake in a disposable source copy; keep
the original tests and oracle unchanged. Never publish or merge the mutant.
Keep time/attempt limits explicit and proportionate to the existing task budget.

Confirm that the runner loaded the altered implementation. Where attribution is
uncertain, add a narrow diagnostic at the point where the changed behavior
diverges, separate from the bug and the assertion. A marker at function entry
only proves entry. Instrumentation must not create the violation or perform the
missing check on the implementation's behalf.

## Locate the broken connection

| Observation | Diagnosis and next step |
| --- | --- |
| Unmodified baseline fails | The comparison is uninterpretable. Resolve or isolate that failure first. |
| Build, import, collection or setup fails; timeout, skip or missing result | No sensitivity result. Repair the experiment; do not count this as detection or survival. |
| Altered implementation was not loaded | Harness/build mismatch. Correct source selection before judging the check. |
| Mutated behavior was never exercised | Reach is unestablished. Inspect the generator and its prerequisites; one unsuccessful search does not prove impossibility. |
| Changed behavior executes but is overwritten or cannot violate the promise | Ineffective or equivalent mutant. Choose a better fault; do not weaken the oracle. |
| Violation reaches the observation point but the assertion accepts it | Oracle gap. Repair the assertion against the requirement, then rerun the unmodified baseline and mutation. |
| Intended assertion fails because of the changed behavior | Detected for this fault and search. Preserve the counterexample and causal evidence. |
| Another assertion fails, or the mechanism differs from the prediction | Investigate attribution. A generic failure or a separate pre-existing defect does not validate the targeted assertion. |

For acceptance, connect the divergent behavior and target failure in the same
execution trace. A marker somewhere in a multi-run log and an assertion failure
elsewhere do not establish causality. Require the intended test and diagnostic;
an arbitrary `AssertionError` is insufficient. Separate an unknown result from
a completed run that passed despite an exercised fault.

Do not simplify a realistic mutant into a crash, narrow the workload, or change
the expected result merely to obtain detection. If the property itself needs
refinement, use normal requirement review and report sensitivity after that
refinement separately. Rerun the affected baseline and mutants after real fixes;
old results no longer establish sensitivity of the changed tests or source.

Keep patches, logs and detailed results in the existing local evidence flow.
Summarize the target, diagnosis, result and remaining limits in the task handoff.
One detected mutation establishes sensitivity to that fault under those conditions,
not general adequacy, a mutation score for the project or correctness of the code.

Source inspiration: Antithesis Skills [mutation design](https://github.com/antithesishq/antithesis-skills/blob/1fd8470d36a9629a75bda4619a5589d679a40d7c/antithesis-mutation-testing/references/mutant-design.md)
and [survivor diagnosis](https://github.com/antithesishq/antithesis-skills/blob/1fd8470d36a9629a75bda4619a5589d679a40d7c/antithesis-mutation-testing/references/sweep-and-verdicts.md).
Use the project's runner; no hosted service is required.
