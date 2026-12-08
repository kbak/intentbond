import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { test, expect } from "./room";
import { chatInput } from "./chat-input";

test("native Planner card → saved answer → requirement proposal → relevant edit → reopen", async ({ seed, join }) => {
  test.setTimeout(120000);
  const root = process.env.IB_ACCEPTANCE_ROOT!;
  const spec = `${root}/repo/docs/spec.md`;
  const original = readFileSync(spec, "utf8");
  const record = () => JSON.parse(readFileSync(`${root}/sessions/acceptance.json`, "utf8"));
  await seed("A teammate saves a requirement answer before the specification patch is reviewed. The goal is to preserve semantic review under req~ib-change-review~1.\n");
  const page = await join("ana");
  const say = async (message: string) => {
    await chatInput(page).fill(`@chopin ${message}`);
    await chatInput(page).press("Enter");
  };
  await say("IB-START Use discover-requirements for this review decision.");
  await expect(page.getByText("Decision ready. Choose an outcome in the card.", { exact: true })).toBeVisible({ timeout: 60000 });
  await page.getByRole("button", { name: /^Decisions/ }).click();
  let card = page.getByRole("article", { name: "Decision", exact: true });
  await expect(card).toContainText("Does saving a discovery answer approve a specification change?");
  await expect(card).toContainText("A teammate saves a requirement answer");
  await expect(card.getByRole("link", { name: "Requirement" }).first()).toBeVisible();
  await expect(card).toContainText("Unsure");
  await expect(card).toContainText("Defer");
  await card.getByRole("radio", { name: /^Separate review/ }).click();
  await card.getByRole("button", { name: "Save", exact: true }).click();
  await expect(card.getByRole("button", { name: /Reopen/i })).toBeVisible();
  await say("IB-IMPORT Read the saved answer and produce the review-only requirement patch.");
  await expect.poll(() => record().proposals.length, { timeout: 60000 }).toBe(1);
  expect(record().decisions.review.answers[0].actor).toBe("ana");
  expect(record().decisions.review.answers[0].provenance.channel).toBe("chopin_projection");
  expect(record().proposals[0].patch).toContain("Saving a discovery answer does not approve");
  expect(readFileSync(spec, "utf8")).toBe(original);
  await page.screenshot({ path: `${root}/native-chopin.png`, fullPage: true });

  // The real maintained requirement is copied to a disposable checkout; only that copy changes.
  writeFileSync(spec, original.replace("Passing tests and --allow-pending-review do not clear that review requirement.",
    "Passing tests and --allow-pending-review do not clear that review requirement. Review applies to discovery too."));
  const recap = JSON.parse(execFileSync(process.env.IB_PYTHON!, ["-m", "intentbond", "discover", "recap",
    "--repo", `${root}/repo`, "--state", `${root}/sessions`], { input: '{"session_id":"acceptance"}', encoding: "utf8" }));
  expect(recap.recap.decisions[0].status).toBe("reopened");
  await page.reload();
  await page.getByRole("button", { name: /^Decisions/ }).click();
  // Use the actual browser's reopening control and preserve the previous saved answer.
  await page.getByRole("button", { name: /Reopen/i }).click();
  await expect(card).toContainText("Separate review");
  await say("IB-REBIND Rebind the changed requirement and record the reopened card.");
  await expect.poll(() => record().decisions.review.chopin?.snapshot.status, { timeout: 60000 }).toBe("reopened");
  expect(record().decisions.review.history[0].answers[0].actor).toBe("ana");
  card = page.getByRole("article", { name: "Decision", exact: true });
  await card.getByRole("radio", { name: /^Separate review/ }).click();
  await card.getByRole("button", { name: "Save", exact: true }).click();
  await expect(card.getByRole("button", { name: /Reopen/i })).toBeVisible();
  await say("IB-RESAVE Read the fresh answer and regenerate the proposal.");
  await expect.poll(() => record().proposals.length, { timeout: 60000 }).toBe(2);
  expect(record().decisions.review.status).toBe("settled");
  expect(JSON.parse(readFileSync(`${root}/model-observation.json`, "utf8")).observedSkill).toBe(true);
});
