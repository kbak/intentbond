# Documentation

Start with the [README](../README.md) for installation and a first check.

## Overview

- [Proving the Wrong Thing, Faster](presentations/proving-the-wrong-thing-faster/) —
  a 12-minute presentation on continuous alignment, with a session-expiration
  example and the Connect → Guide → Validate → Refine workflow.
  [Read the slides as a PDF](presentations/proving-the-wrong-thing-faster/exports/proving-the-wrong-thing-faster.pdf).

## Guides

- [Check a pull request with GitHub Actions](github-actions.md) — compare explicit commits and show changes that need semantic review.
- [Assurance assessment](assurance.md) — optional shared contracts for manual, CI, and factory workflows.

- [Recover a baseline](recovery.md) — document an existing project and review the proposal.
- [Property testing](property-testing.md) — connect requirements to generated test cases.
- [Model checking](model-checking.md) — use Alloy and Z3 for selected properties.
- [Requirement granularity](requirement-granularity.md) — choose IDs and inspect change impact.
- [Development review](development-review.md) — select policy, inspect gaps/hubs and resume source-bound review.
- [Change guard](change-guard.md) — preserve requirements, protected files and retained regression checks during edits.
- [Bounded repair](repair.md) — opt-in counterexamples, local repairs and retained regressions.
- [Python validation contracts](validation-contracts.md) — generate finite acceptance tests from caller-reviewed semantics.

## Reference

- [IntentBond intent](intent.md) — user outcomes, rationale, and design direction.
- [IntentBond specification](spec.md) — technical promises linked to intent, code, and tests.
- [Command and evidence contract](contract.md) — CLI, scope, snapshots, results, and verification.
- [Artifact meanings](../intentbond/skills/intentbond/references/semantics.md) — what the evidence establishes.
- [Execution links](../intentbond/skills/intentbond/references/execution-links.md) — associate observed tests with coverage.
- [Security](../SECURITY.md) — execution assumptions, producer trust, and reporting.

## Examples and agent guidance

- [Session expiration](../examples/session) and [pytest session](../examples/pytest-session).
- [Async lifecycle repair](../examples/async-lifecycle) — offline opt-in repair,
  interleaved request regressions and ordinary-plus-retention comparison.
- [Property tests](../examples/property-testing) in Python, TypeScript, and Haskell.
- [Alloy](../examples/model-checking), [SMT](../examples/smt-checking), and [CHC](../examples/chc-checking) checks.
- [Requirements interviews in Codex and Claude Code](discovery.md).
- [Development skill](../intentbond/skills/intentbond/SKILL.md) and
  [existing-project skill](../intentbond/skills/recover-baseline/SKILL.md).

## Contribute

- [Contributing](../CONTRIBUTING.md) — setup and change guidelines.
- [Validation](validation.md) — tests, packaging checks, and language examples.
- [Property test maintenance](property-evaluation.md) — generators and mutation checks.
