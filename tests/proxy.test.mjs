import assert from "node:assert/strict";
import { randomBytes } from "node:crypto";
import { once } from "node:events";
import { createServer } from "node:http";
import { after, before, test } from "node:test";

const token = () => randomBytes(32).toString("hex");
const seen = [];
const api = createServer((req, res) => {
  seen.push({ path: req.url, method: req.method, headers: req.headers });
  res.writeHead(200, { "Content-Type": "application/json" });
  res.end("[]");
});
const web = createServer();
let app;
let origin;

async function listen(server) {
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  return "http://127.0.0.1:" + server.address().port;
}

before(async () => {
  process.env.NODE_ENV = "production";
  process.env.NEXT_TELEMETRY_DISABLED = "1";
  process.env.COPILOTKIT_TELEMETRY_DISABLED = "true";
  process.env.AGENT_SERVICE_TOKEN = token();
  process.env.AUTH_SECRET = token();
  process.env.AGENT_SERVICE_URL = await listen(api);
  origin = process.env.APP_ORIGIN = await listen(web);
  const { default: next } = await import("next");
  app = next({ dev: false, hostname: "127.0.0.1", port: web.address().port });
  await app.prepare();
  web.on("request", app.getRequestHandler());
});

after(async () => {
  web.close();
  api.close();
  await app?.close();
});

test("the built homepage and the document agent are available", async () => {
  const page = await fetch(origin);
  assert.equal(page.status, 200);
  assert.match(await page.text(), /Find evidence in your PDFs/);
  const info = await fetch(origin + "/api/copilotkit/info");
  assert.equal(info.status, 200);
  const body = await info.text();
  assert.match(body, /document_ai/);
  assert.ok(!body.includes(process.env.AGENT_SERVICE_TOKEN));
});

test("the proxy supplies the service credential and preserves the browser session", async () => {
  const url = origin + "/api/service/documents";
  const res = await fetch(url);
  assert.deepEqual(await res.json(), []);
  const first = seen.at(-1);
  assert.equal(first.path, "/documents");
  assert.equal(first.headers.authorization, "Bearer " + process.env.AGENT_SERVICE_TOKEN);
  const owner = first.headers["x-documentai-owner"];
  assert.match(owner, /^session:/);
  const raw = res.headers.get("set-cookie");
  assert.match(raw, /HttpOnly/i);
  const cookie = raw.split(";")[0];
  await fetch(url, { headers: { cookie } });
  assert.equal(seen.at(-1).headers["x-documentai-owner"], owner);
  await fetch(url);
  assert.notEqual(seen.at(-1).headers["x-documentai-owner"], owner);
});

test("an incorrect origin stops writes before forwarding", async () => {
  const count = seen.length;
  const url = origin + "/api/service/search";
  const write = { method: "POST", body: "{}" };
  const rejected = await fetch(url, { ...write, headers: { origin: "https://example.invalid" } });
  assert.ok(rejected.status >= 400);
  assert.equal(seen.length, count);
  const accepted = await fetch(url, { ...write, headers: { origin } });
  assert.equal(accepted.status, 200);
  assert.equal(seen.at(-1).path, "/search");
  assert.equal(seen.at(-1).method, "POST");
});
