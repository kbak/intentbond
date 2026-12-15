# Discover requirements with examples

Use the packaged
[discover-requirements skill](../intentbond/skills/discover-requirements/SKILL.md)
to settle ambiguous promises, unenforced external-system premises, and unsettled
stakeholder objections from informal notes before implementation. It selects
consequential questions, uses a small contrasting case, keeps hard constraints
separate from preferences, and ends a bounded session with a recap and a
reviewable proposal. The default is five substantive decisions in one cluster;
this is adjustable, not a universal cognitive limit. No solver or chosen formal
language is required.

For the browser workflow, use the
[native Chopin setup and round trip](../intentbond/skills/discover-requirements/references/chopin.md).
Chopin provides the UI, card lifecycle and planning conversation. IntentBond
provides source-bound session records and proposed changes to existing documents.
The same [session operations](../intentbond/skills/discover-requirements/references/session.md)
work through `ib discover` in ordinary conversation or a stdio MCP server.

Decisions have stable IDs, cases, alternatives, consequences, assumptions,
requirement/file references, dependencies, answers and history. Priorities are
per stakeholder, with ordered groups, ties and unknown comparisons. Conflicting
answers remain visible. Relevant edits reopen affected decisions; independent
sections remain settled. Source binding detects edits when the session is read,
not through a background watcher.

Settled discussion is distinct from accepting a specification change. Proposals
contain a patch and source/answer bindings and never edit the checkout. Review
the candidate wording, cases, preserved alternatives and trace links through
the project's normal process. Accepted requirements remain authoritative in the
maintained intent/specification documents; optional external session JSON retains
history. Existing manual Markdown workflows are unchanged.

Current limits: one repository per configured MCP server, simple single-question
native cards, Markdown section or whole-file source binding, no push synchronization
to Chopin, no solver, no authenticated proof of who supplied an imported answer,
and no automatic semantic validation/application of proposed patches. See the
skill references for setup, payloads, replay/conflict behavior and acceptance scope.

## Native acceptance check

`scripts/check_chopin_discovery.py` runs a short browser scenario against the
pinned upstream checkout, with its built web client and installed dependencies.
Install the upstream Playwright Chromium browser and provide a disposable migrated
PostgreSQL database. With Bun on PATH and IntentBond installed in the active Python
environment:

```sh
python scripts/check_chopin_discovery.py --chopin /path/to/chopin \
  --database "$CHOPIN_TEST_DATABASE_URL" --out /path/to/new-acceptance-output
```

The check loads the packaged skill and MCP server in the real Atomic Planner,
opens an anchored card for `req~ib-change-review~1`, saves in Chromium, imports
the native read_plan projection, and produces a patch while the source stays
unchanged. It then changes a disposable copy of the requirement, reopens the
card through the browser, reloads the session and records a fresh answer while
retaining the prior one. It uses scripted model responses and upstream test
authentication; live model behavior and production OAuth are not covered.
The runner temporarily stages its fixtures into upstream's e2e directory and
restores any prior files afterward. Its output must be outside this repository.
