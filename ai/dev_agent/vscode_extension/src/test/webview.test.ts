import * as assert from "node:assert/strict";
import * as fs from "node:fs";
import * as path from "node:path";
import { test } from "node:test";
import { Env, DONE, PLAN, WRITE, spawned, until } from "./env";
import { canRunBrowser, openChat } from "./page";

test("chat UI in Chromium under the webview CSP: attach, plan, approve, diff, no network, no secrets", { skip: !canRunBrowser }, async () => {
  const env = await Env.create([PLAN(), WRITE, DONE]);
  const diffs: string[][] = [];
  const chat = await openChat(env, { pick: async () => [path.join(env.project, "app/money.py")], openDiff: async (id, rel) => void diffs.push([id, rel]) });
  const { page, posted, problems } = chat;
  try {
    // the page cannot reach the network, not even the real agent server
    const blocked = await page.evaluate((u: string) => fetch(u).then(() => "reached", () => "blocked"), `http://127.0.0.1:${env.client.port}/api/health`);
    assert.equal(blocked, "blocked");

    await page.click("#attach-file");
    await page.waitForSelector("text=money.py");
    await page.fill("#goal", "add more");
    await page.click("#send-btn");
    await page.waitForSelector("[data-act=approve]", { timeout: 30000 });
    await page.click("[data-act=approve]");
    await page.waitForSelector(".final", { timeout: 30000 });
    assert.equal(fs.readFileSync(path.join(env.project, "app/more.py"), "utf8"), "X = 1\n");
    await page.click("[data-act=diff]");
    await until(() => diffs.length > 0, 10000, "diff request");
    assert.equal(diffs[0][1], "app/more.py");

    const token = spawned.at(-1)?.token ?? "";
    assert.ok(token.length >= 32);
    assert.ok(!(await page.content()).includes(token) && !JSON.stringify(posted).includes(token), "no token in the page");
    assert.deepEqual(problems.filter((p) => !/favicon|api\/health/.test(p)), [], "no console errors or CSP violations");
  } catch (error) {
    if (process.env.DEV_AGENT_TRACE) console.error(await page.innerText("body"), JSON.stringify(posted).slice(0, 1500));
    throw error;
  } finally {
    await chat.close();
    await env.close();
  }
});

test("VS Code Provider & model settings save Bedrock options without exposing API keys", { skip: !canRunBrowser }, async () => {
  const env = await Env.create([PLAN()]);
  const requestedKeys: string[] = [];
  const chat = await openChat(env, { setApiKey: async (provider) => void requestedKeys.push(provider) });
  const { page, posted, problems, toPage } = chat;
  try {
    await toPage({ type: "command", name: "providerSettings" });
    await page.waitForSelector("#s-provider");
    assert.equal(await page.locator("#s-key").count(), 0, "the webview must not display an API-key field");

    await page.selectOption("#s-provider", "bedrock");
    await page.fill("#s-model", "amazon.nova-pro-v1:0");
    await page.fill("#s-region", "us-east-1");
    await page.fill("#s-endpoint", "https://bedrock-runtime.us-east-1.amazonaws.com");
    await page.fill("#s-inference", '{"temperature":0.2}');
    await page.fill("#s-extra-fields", '{"top_k":20}');
    await page.check("#s-tools");
    await page.click("button:has-text('Save')");
    await until(async () => (await page.locator('[role="status"]').textContent()) === "Saved.", 5000, "settings saved");

    const saved = JSON.parse(fs.readFileSync(path.join(env.project, "coding_agent", "agent_settings.json"), "utf8"));
    assert.equal(saved.provider, "bedrock");
    assert.equal(saved.model, "amazon.nova-pro-v1:0");
    assert.deepEqual(saved.providers.bedrock, {
      base_url: "https://bedrock-runtime.us-east-1.amazonaws.com",
      region: "us-east-1",
      inference_config: '{"temperature":0.2}',
      additional_model_request_fields: '{"top_k":20}',
      supports_tools: true,
    });
    assert.ok(!JSON.stringify(posted).includes("/api/keys"), "the webview must not read or write credentials");

    await page.click("#s-set-key");
    await until(() => requestedKeys.length === 1, 5000, "secure API-key prompt");
    assert.deepEqual(requestedKeys, ["bedrock"]);
    assert.deepEqual(problems, []);
  } finally {
    await chat.close();
    await env.close();
  }
});
