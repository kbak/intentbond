# Native Chopin Planner

Use the existing native Planner to elicit requirements in its browser interface.
The supported slice targets Chopin revision
[`33c8508`](https://github.com/githubnext/chopin/commit/33c8508f75065afed2ae4b439c8f504b815331c8).
It needs a self-hosted Chopin service (Bun, built React frontend, PostgreSQL,
GitHub App authentication), an enabled Planner and its model credentials. The
initial audience is repository collaborators with write access. No runner pool,
new renderer or Codex/Claude protocol bridge is needed.

## Operator setup

Use Chopin's full Atomic Planner (`AGENT=on`, `HARNESS=atomic`) so it can load
skills and MCP servers. Install IntentBond in the same environment and give it
the target repository checkout plus a persistent state directory outside that
checkout. For a container deployment, mount all three paths inside the container.
The MCP command's configured repository is fixed: use a separate server entry
per repository and select the matching one for the current document.

Copy the packaged skills directory, preserving sibling links, into the operator's
Atomic skills directory (by default `~/.atomic/agent/skills/`). Its location is
available as `importlib.resources.files("intentbond") / "skills"` in Python.
Set `ATOMIC_CODING_AGENT_DIR` when using a dedicated operator directory. In its
`mcp.json`, merge this entry, substituting actual absolute paths:

```json
{
  "mcpServers": {
    "intentbond": {
      "command": "/opt/intentbond/bin/ib",
      "args": ["discover", "serve", "--repo", "/work/project", "--state", "/data/discovery"],
      "cwd": "/work/project",
      "exposure": "codemode"
    }
  }
}
```

Restart the Planner after changing configuration. Atomic's codemode can call
`tools.mcp__intentbond__intentbond_discovery({operation, data})`. This tool only
reads repository sources and writes discovery records outside the checkout;
it does not enable repository edits in the Planner. Use the server's trusted
operator configuration rather than letting project content change the binding.

Start a planning conversation with: “Use discover-requirements to clarify
[goal] for [repository]. Work on one cluster, starting with five decisions.”

## One native round trip

1. Read the repository's maintained intent and relevant requirement. Start or
   resume the matching discovery session and register its decision definition.
2. Use native `read_plan`, then `edit_plan` to put the distinguishing case,
   consequences, goal and requirement link into a short provisional passage.
   Use a table or existing diagram support only when it helps the choice.
3. Open a native card with `open_decisions` or `ask`, anchored to that passage
   with the current block digest/revision. Use a stable key derived from the
   IntentBond decision ID. One question per card, single choice plus written
   alternative. Copy the registered question/labels exactly and include the
   uncertainty/deferral alternatives. Keep the question within 100 characters and
   its description within 140. Put the concise case/goal in the description and
   consequences in option descriptions (160 characters each). Use option previews
   for a small comparison table and source links; these accept Markdown and stay
   visible in the Decisions view. Keep fuller context in the anchored passage.
   Follow Chopin's tool schemas and coaching; do not silently truncate meaning.
4. Let the stakeholder save their answer in the browser. Read the current plan.
   Pass its document ID, document revision, and the complete verbatim
   `<Questionnaire ...>...</Questionnaire>` block to `import_chopin` as `source`.
   Do not manufacture a structured snapshot from abbreviated metadata. Import
   open/reopened states too so interruption and resumption retain the round.
   The parser accepts canonical simple question markup, not arbitrary MDX.
5. A saved predefined choice uses its registered disposition. Written answers
   and newly added browser alternatives default to `unsure`; only send
   `disposition: "answer"` after establishing the intended interpretation. If an
   uncertain answer was already imported, record the subsequent clarification
   through `answer`, retaining the original native source. Resolve new dependencies
   before proposing a rule.
6. Show the recap in Chopin. Generate the review-only requirement patch and hand
   it to the repository's normal review workflow. Keep the session ID and native
   document/card links in that handoff; do not copy the whole interview into the
   normative specification.

Use supported native reopen behavior after a relevant source change; inspect
the existing card and any draft first. The discovery tool detects staleness but
does not push browser changes or overwrite a human draft. Rebind the updated
source/definition, then import the reopened card and fresh answer. If a question
definition changes, open a fresh native card and preserve the old one as history.
Do not reuse the old saved answer. Unrelated requirement-section edits preserve
the independent decisions.

The native source projection carries saved answers and prior answers, not unsaved
draft contents. The API also accepts Chopin's public structured DecisionSnapshot
when one is available, refusing answered snapshots marked paused/draft-in-progress.
Neither format proves independent human input: the account name is attribution,
not approval. Never answer cards on a stakeholder's behalf to finish the session.

## Reused behavior and boundaries

Chopin's existing
[Planner coaching](https://github.com/githubnext/chopin/blob/33c8508f75065afed2ae4b439c8f504b815331c8/apps/server/src/agent/coaching.ts)
already covers grounded questions, anchored cards, written responses, dependent
follow-ups and absence of consent from silence. This skill adds IntentBond's
case policy, smaller default session budget and requirement reconciliation.
Its upstream `creating-chopin-plans` skill transfers an already settled plan;
it does not replace this requirement-discovery procedure.

The [Microsoft PDD article](https://www.microsoft.com/en-us/research/blog/formally-verifying-agent-written-full-stack-web-apps-with-pdd-kit/)
motivates the planning/verification separation. This integration does not depend
on PDD source, Verus, or an unverified reusable PDD skill. A separate requirement-
linked mutation-testing capability is tracked in IntentBond issue #38.

The automated acceptance uses the real upstream browser, server, native tools
and PostgreSQL with scripted inference and test authentication. It checks the
software path; it does not measure interview quality or qualify a production
OAuth/model deployment. External Codex/Claude session attachment is optional
future work, not a prerequisite for this native workflow.
