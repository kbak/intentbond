import { defineConfig } from "@playwright/test";
import { GITHUB_APP_ENV } from "./github-app";

const root = process.env.IB_ACCEPTANCE_ROOT!;
export default defineConfig({
  testDir: ".", testMatch: "intentbond-acceptance.e2e.ts", workers: 1, retries: 0,
  outputDir: `${root}/browser-results`, reporter: "list", expect: { timeout: 10000 },
  use: { baseURL: "http://127.0.0.1:8792", trace: "retain-on-failure", launchOptions: {
    ...(process.env.IB_CHROMIUM ? { executablePath: process.env.IB_CHROMIUM } : {}),
  } },
  webServer: {
    command: "bun --preload ./e2e/github.ts --preload ./e2e/jev.ts --preload ./e2e/intentbond-acceptance-preload.ts apps/server/src/main.ts",
    cwd: process.cwd(), url: "http://127.0.0.1:8792", timeout: 60000,
    env: {
      PORT: "8792", SERVER_HOST: "127.0.0.1", APP_ORIGIN: "http://127.0.0.1:8792",
      AGENT: "on", HARNESS: "atomic", HARNESS_AUTH: "ai-gateway", MODEL: "stub/model",
      BACKGROUND_JOBS: "off", WEB_RESEARCH: "off", CONVERSATION_PLAN: "off",
      JEV_API_KEY: "e2e-only", DECISIONS_MODEL: "typesafe/jev-latest",
      GITHUB_APP_SLUG: "chopin-e2e", GITHUB_APP_CLIENT_ID: "e2e", GITHUB_APP_CLIENT_SECRET: "e2e",
      ...GITHUB_APP_ENV, GITHUB_ALLOWED_USERS: "", GITHUB_ALLOWED_ORGANIZATIONS: "githubnext",
      STORAGE_DRIVER: "postgres", DATABASE_URL: process.env.E2E_DATABASE_URL_2!,
      SESSION_ENCRYPTION_KEY: "a".repeat(64), DEV_QUESTIONS: "", DEV_COMMENTS: "",
      ATOMIC_CODING_AGENT_DIR: `${root}/agent`,
    },
  },
});
