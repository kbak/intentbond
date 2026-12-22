# Discover requirements in Codex or Claude Code

After installing IntentBond in a persistent environment on your PATH, run
`ib install-skill` once. This links the same
[interview skill](../intentbond/skills/discover-requirements/SKILL.md) into
[Codex](https://developers.openai.com/codex/skills/) (`~/.agents/skills`) and
[Claude Code](https://code.claude.com/docs/en/skills) (`~/.claude/skills`).
Use `--agent codex` or `--agent claude` for just one. The links follow upgrades
in place. If you move the installation, remove only the old skill links you
own before reinstalling. Existing independent skills are never overwritten.

Open a new conversation in the checkout and describe a problem in your own
words. For example, “Help me decide what should happen when the email service
doesn't confirm sending a receipt.” No document title, special command, GitHub
App, separate model credentials, browser or solver is required. You can also
point an agent at the packaged skill directly.

## What to expect

The agent checks the project and previous decisions. It focuses on one goal
and tells you the limit up front. A typical opening might look like this.

> **Decision 1 of up to 7 · Missing confirmation**
>
> The buyer paid and the receipt may already have arrived. Today the shop
> tries once more. How should it handle uncertain delivery?
>
> | Choice | Effect |
> | --- | --- |
> | A · Send again | The buyer might get two receipts. |
> | B · Wait | The buyer might get none. |
>
> *Pick a letter or describe another rule. You can include a reason, say
> you're unsure, or defer.*

**One reply is enough.** A reply such as “Retry only if the email provider
can suppress duplicates” is a conditional decision. The next relevant case
could be a provider without that guarantee. The agent checks cross-rule
interactions, unresolved objections, hidden assumptions and the consequences
of different answers.
It prioritizes constraints and harm, then changes to the preferred design,
dependencies and your effort. It never treats silence as acceptance.

The agent can finish early. At five it wraps up unless a new case could
materially change a rule. It can use two more decisions without another
permission prompt, then recaps. Pause sooner at any time. An unresolved
material question holds up only the affected proposal.

## Resume and review

Ask either agent to continue a requirements interview in the same checkout.
`ib discover list` finds local sessions. Both agents use the same per-checkout
state by default. If a previous session used an explicit external directory,
use that directory again with `--state`. A separate clone can use reviewed
records from Git. Private session history stays on the original machine.
If local persistence is unavailable, the agent gives a chat handoff and
discloses that limitation.

A recap distinguishes decisions, unanswered questions about current rules,
and deferred opportunities. A relevant source change can reopen a settled
decision and its dependents. Reconsidering a previously rejected alternative
requires an explanation of what changed. The agent judges relevance and
meaning. The CLI checks bindings, revisions, the declared interview limit and
the structure of the handoff.

The agent proposes a patch to the existing specification with acceptance
examples and a separate Markdown decision record. A new record path can be chosen
when drafting; revising an existing record requires binding it before settling
the affected decision. See [this project's
example](decisions/discovery.md). Check the proposed summaries, reasons and
alternatives for accuracy and privacy. Never commit the private session JSON.
A proposal remains local and review-only until someone applies it through
the project's normal process. The discovery commands never modify the checkout.

See the [session API](../intentbond/skills/discover-requirements/references/session.md)
for CLI and stdio MCP payloads. The [Chopin adapter](../intentbond/skills/discover-requirements/references/chopin.md)
remains available for existing installations and optional browser workflows.
