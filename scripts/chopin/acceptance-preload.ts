// Deterministic inference; real Atomic, MCP, native tools, browser and persistence.
// Copied beside upstream e2e fixtures by check_chopin_discovery.py; no production patch.
import { readFileSync, writeFileSync } from "node:fs";
import { harnesses } from "../apps/server/src/harness/harnesses";
import { createAtomicAdapter } from "../apps/server/src/harness/atomic/adapter";
import { startStubModelServer } from "../apps/server/src/harness/atomic/model-stub";
import { withModelOutput } from "../apps/server/src/harness/model-output";
import { readingOutput } from "../apps/server/src/agent/reading-output";

const root = process.env.IB_ACCEPTANCE_ROOT!;
const state = `${root}/sessions/acceptance.json`;
const question = "Does saving a discovery answer approve a specification change?";
const decision = {
  id: "review", question,
  case: "A teammate saves a requirement answer; the proposed specification patch has not been reviewed.",
  consequence: "Treating that save as approval would skip semantic review of the changed promise.",
  kind: "hard_constraint", basis: "accepted_promise", modality: "must",
  alternatives: [
    { id: "separate", label: "Separate review", outcome: "Review the specification patch." },
    { id: "save", label: "Save is approval", outcome: "The save accepts the new wording." },
    { id: "unsure", label: "Unsure", outcome: "Keep this open.", disposition: "unsure" },
    { id: "defer", label: "Defer", outcome: "Resume later.", disposition: "defer" },
  ],
  sources: [{ path: "docs/spec.md", requirement: "req~ib-change-review~1" }],
};
let counters = new Map<string, number>();
let lastRead = "";
let observedSkill = false;
function native(name: string, args: unknown = {}) {
  return { kind: "tool" as const, name, arguments: JSON.stringify(args) };
}
function mcp(operation: string, data: Record<string, unknown>, event: string) {
  const revision = operation === "start" ? undefined : JSON.parse(readFileSync(state, "utf8")).revision;
  return native("codemode", { code: `return await tools.mcp__intentbond__intentbond_discovery(${JSON.stringify({
    operation, data: { session_id: "acceptance", event_id: event, revision, ...data },
  })});` });
}
const stub = startStubModelServer(prompt => {
  const request = stub.requests.at(-1)!;
  observedSkill ||= request.system.includes("discover-requirements");
  writeFileSync(`${root}/model-observation.json`, JSON.stringify({ observedSkill, requests: stub.requests }));
  if (prompt.startsWith("[Background job: decision-followup]")) {
    if (!request.toolResults.length) return native("read_decision_scope");
    if (request.toolResults.length === 1) {
      const scope = JSON.parse(request.toolResults[0]);
      return native("write_decision_scope", { id: scope.id, revision: scope.revision,
        answersHash: scope.answersHash,
        source: "A teammate saves a requirement answer before the specification patch is reviewed. The goal is to preserve semantic review under req~ib-change-review~1. Saving the answer leaves the specification change pending separate review.",
      });
    }
    return { kind: "text", text: "" };
  }
  const trigger = [...prompt.matchAll(/IB-(START|IMPORT|REBIND|RESAVE)/g)].at(-1)?.[1];
  if (!trigger) return { kind: "text", text: "Ready for the next decision." };
  const step = counters.get(trigger) ?? 0;
  counters.set(trigger, step + 1);
  if (trigger === "START") {
    if (step === 0) return native("read", { path: `${process.env.ATOMIC_CODING_AGENT_DIR}/skills/discover-requirements/SKILL.md` });
    if (step === 1) return mcp("start", { goal: "Preserve semantic review", cluster: "Discovery and approval" }, "start");
    if (step === 2) return mcp("put_decision", { decision }, "define");
    if (step === 3) return native("read_plan");
    if (step === 4) {
      const read = request.toolResults.at(-1)!;
      const block = /^(\d+) paragraph L\d+-\d+ (\S+)$/m.exec(read)!;
      return native("open_decisions", {
        revision: Number(/^revision: (\d+)$/m.exec(read)![1]),
        questions: [{ key: "ib-review", header: "Review", question, multiple: false,
          description: `${decision.case} Goal: preserve semantic review.`,
          blocks: [{ index: Number(block[1]), digest: block[2] }],
          options: decision.alternatives.map(a => ({ label: a.label, description: a.outcome,
            preview: `| Saved card, unreviewed patch | Outcome |\n| --- | --- |\n| ${a.label} | ${a.outcome} |\n\n[Requirement](https://github.com/kbak/intentbond/blob/main/docs/spec.md#keep-selected-semantic-changes-pending-review)`,
          })) }],
      });
    }
    return { kind: "text", text: "Decision ready. Choose an outcome in the card." };
  }
  if (trigger === "REBIND") {
    if (step === 0) return mcp("put_decision", { decision }, "rebind");
    if (step === 1) return native("read_plan");
  } else if (step === 0) return native("read_plan");
  const importStep = trigger === "REBIND" ? 2 : 1;
  if (step === importStep) {
    lastRead = request.toolResults.at(-1)!;
    const source = /<Questionnaire\b[\s\S]*?<\/Questionnaire>/.exec(lastRead)![0];
    return mcp("import_chopin", {
      decision_id: "review", document_id: /^document: (.+)$/m.exec(lastRead)![1],
      document_revision: Number(/^revision: (\d+)$/m.exec(lastRead)![1]), source,
    }, `${trigger.toLowerCase()}-import`);
  }
  if (step === importStep + 1 && trigger !== "REBIND") {
    const before = "Passing tests and --allow-pending-review do not clear that review requirement.";
    return mcp("proposal", { decision_ids: ["review"], changes: [{ path: "docs/spec.md",
      before, after: `${before}\nSaving a discovery answer does not approve a specification change.\nFor example, an answered card with an unreviewed specification patch leaves review pending.`,
    }] }, `${trigger.toLowerCase()}-proposal`);
  }
  return { kind: "text", text: trigger === "REBIND" ? "Reopened decision recorded." : "Recap: separate review is required. The requirement patch is ready for review." };
});
(harnesses as Record<string, unknown>).atomic = () => withModelOutput(createAtomicAdapter({
  auth: "ai-gateway", model: "stub/model", providers: { stub: {
    baseUrl: stub.baseUrl, apiKey: "stub", api: "openai-completions",
    models: [{ id: "model", name: "Model", reasoning: false, input: ["text"],
      cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 }, contextWindow: 128000, maxTokens: 4096 }],
  } },
}), readingOutput);
