// Runs the Worker against an in-memory bucket: node --test test/
import { test } from "node:test";
import assert from "node:assert/strict";
import worker, { sha256Hex } from "../src/index.js";

class FakeBucket {
  constructor() {
    this.objects = new Map();
    this.uploads = new Map();
    this.n = 0;
  }
  async head(key) {
    const o = this.objects.get(key);
    return o ? { key, size: o.bytes.length, etag: "e", customMetadata: o.meta, uploaded: o.uploaded } : null;
  }
  async get(key) {
    const o = this.objects.get(key);
    if (!o) return null;
    return {
      key,
      size: o.bytes.length,
      etag: "e",
      body: o.bytes,
      text: async () => new TextDecoder().decode(o.bytes),
      writeHttpMetadata: (h) => h.set("content-type", o.type),
    };
  }
  async put(key, body, opts) {
    const bytes = new Uint8Array(await new Response(body).arrayBuffer());
    this.objects.set(key, { bytes, meta: opts.customMetadata, type: opts.httpMetadata.contentType, uploaded: new Date() });
    return { size: bytes.length, etag: "e" };
  }
  async list({ prefix }) {
    const objects = [...this.objects.entries()]
      .filter(([k]) => k.startsWith(prefix))
      .map(([key, o]) => ({ key, size: o.bytes.length, uploaded: o.uploaded, customMetadata: o.meta }));
    return { objects, truncated: false };
  }
  async createMultipartUpload(key, opts) {
    const uploadId = `u${++this.n}`;
    this.uploads.set(uploadId, { key, opts, parts: new Map() });
    return { uploadId };
  }
  resumeMultipartUpload(key, uploadId) {
    const u = this.uploads.get(uploadId);
    const bucket = this;
    return {
      async uploadPart(partNumber, body) {
        u.parts.set(partNumber, new Uint8Array(await new Response(body).arrayBuffer()));
        return { partNumber, etag: `p${partNumber}` };
      },
      async complete(parts) {
        const chunks = parts.map((p) => u.parts.get(p.partNumber));
        const bytes = new Uint8Array(chunks.reduce((n, c) => n + c.length, 0));
        let at = 0;
        for (const c of chunks) {
          bytes.set(c, at);
          at += c.length;
        }
        bucket.objects.set(key, { bytes, meta: u.opts.customMetadata, type: u.opts.httpMetadata.contentType, uploaded: new Date() });
        return { size: bytes.length, etag: "m" };
      },
      async abort() {
        bucket.uploads.delete(uploadId);
      },
    };
  }
}

const UPLOAD = "csr_upload_test";
const APP = "csr_app_test";
async function env() {
  return {
    BUCKET: new FakeBucket(),
    REPLAY_KEYS: JSON.stringify({
      [await sha256Hex(UPLOAD)]: { id: "dev_test", role: "upload" },
      [await sha256Hex(APP)]: { id: "replay_app", role: "app" },
    }),
  };
}
const H = "a".repeat(64);
const H2 = "b".repeat(64);
function call(e, method, path, { key = UPLOAD, body, headers = {} } = {}) {
  const init = { method, headers: { authorization: `Bearer ${key}`, ...headers } };
  if (body !== undefined) {
    init.body = typeof body === "string" || body instanceof Uint8Array ? body : JSON.stringify(body);
    if (body instanceof Uint8Array) init.headers["content-length"] = String(body.length);
  }
  return worker.fetch(new Request(`https://x.test${path}`, init), e);
}

test("refuses a missing or unknown key", async () => {
  const e = await env();
  assert.equal((await call(e, "GET", "/v1/whoami", { key: "nope" })).status, 401);
  assert.equal((await worker.fetch(new Request("https://x.test/v1/whoami"), e)).status, 401);
  assert.equal((await worker.fetch(new Request("https://x.test/v1/health"), e)).status, 200);
});

test("a single upload, then the same file is skipped and a different one refused", async () => {
  const e = await env();
  const put = await call(e, "PUT", `/v1/objects/raw-replays/r1/match.cstheater?sha256=${H}`, { body: new Uint8Array([1, 2, 3]) });
  assert.equal(put.status, 200);
  const again = await (await call(e, "PUT", `/v1/objects/raw-replays/r1/match.cstheater?sha256=${H}`, { body: new Uint8Array([1, 2, 3]) })).json();
  assert.equal(again.skipped, true);
  const other = await call(e, "PUT", `/v1/objects/raw-replays/r1/match.cstheater?sha256=${H2}`, { body: new Uint8Array([9]) });
  assert.equal(other.status, 409);
  const check = await (await call(e, "POST", "/v1/objects/check", { body: { key: "raw-replays/r1/match.cstheater", sha256: H } })).json();
  assert.equal(check.exists, true);
});

test("metadata may be rewritten", async () => {
  const e = await env();
  await call(e, "PUT", `/v1/objects/metadata/r1.json?sha256=${H}`, { body: '{"replayId":"r1"}' });
  const res = await call(e, "PUT", `/v1/objects/metadata/r1.json?sha256=${H2}`, { body: '{"replayId":"r1","recordedAt":"2026-12-15T00:00:00Z"}' });
  assert.equal(res.status, 200);
});

test("an upload key cannot write the app's folders or read videos", async () => {
  const e = await env();
  assert.equal((await call(e, "PUT", `/v1/objects/generated-trailers/t.mp4?sha256=${H}`, { body: new Uint8Array([1]) })).status, 403);
  assert.equal((await call(e, "GET", "/v1/objects/original-videos/r1.mp4")).status, 403);
  assert.equal((await call(e, "PUT", `/v1/objects/metadata%2F..%2Fx?sha256=${H}`, { body: new Uint8Array([1]) })).status, 400);
});

test("multipart upload joins its parts, and the app lists, reads and ranges it", async () => {
  const e = await env();
  const create = await (await call(e, "POST", "/v1/multipart/create", { body: { key: "original-videos/r1.mp4", sha256: H } })).json();
  assert.ok(create.uploadId);
  const q = `key=original-videos/r1.mp4&uploadId=${create.uploadId}`;
  const p2 = await (await call(e, "PUT", `/v1/multipart/part?${q}&part=2`, { body: new Uint8Array([4, 5]) })).json();
  const p1 = await (await call(e, "PUT", `/v1/multipart/part?${q}&part=1`, { body: new Uint8Array([1, 2, 3]) })).json();
  const done = await (await call(e, "POST", "/v1/multipart/complete", { body: { key: "original-videos/r1.mp4", uploadId: create.uploadId, parts: [p2, p1] } })).json();
  assert.equal(done.size, 5);
  const again = await (await call(e, "POST", "/v1/multipart/create", { body: { key: "original-videos/r1.mp4", sha256: H } })).json();
  assert.equal(again.skipped, true);

  await call(e, "PUT", `/v1/objects/metadata/r1.json?sha256=${H}`, { body: JSON.stringify({ replayId: "r1", recordedAt: "2026-12-15T17:40:12Z" }) });
  const list = await (await call(e, "GET", "/v1/replays", { key: APP })).json();
  assert.deepEqual(list.replays.map((r) => r.replayId), ["r1"]);
  const one = await (await call(e, "GET", "/v1/replays/r1", { key: APP })).json();
  assert.equal(one.replayId, "r1");
  const video = await call(e, "GET", "/v1/objects/original-videos/r1.mp4?download=1", { key: APP });
  assert.equal(video.status, 200);
  assert.match(video.headers.get("content-disposition"), /r1\.mp4/);
  assert.deepEqual([...new Uint8Array(await video.arrayBuffer())], [1, 2, 3, 4, 5]);
  assert.equal((await call(e, "PUT", `/v1/objects/generated-trailers/t.mp4?sha256=${H}`, { key: APP, body: new Uint8Array([1]) })).status, 200);
  assert.equal((await call(e, "PUT", `/v1/objects/original-videos/r2.mp4?sha256=${H}`, { key: APP, body: new Uint8Array([1]) })).status, 403);
});

test("there is no way to delete", async () => {
  const e = await env();
  assert.equal((await call(e, "DELETE", "/v1/objects/metadata/r1.json")).status, 404);
});
