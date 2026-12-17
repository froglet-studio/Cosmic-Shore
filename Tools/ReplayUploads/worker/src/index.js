// Cosmic Shore replay uploads: the one door into the private R2 bucket `cosmic-shore-replays`
// (Tools/ReplayUploads/README.md). Unity's Editor-only Replay Uploader sends files here with a personal
// upload key; the replay app reads them with its own key. The bucket is reached only through the R2
// binding, so no R2 credential exists anywhere but Cloudflare, and nothing here ever deletes an object.

const PART_MAX_BYTES = 95 * 1024 * 1024; // a Worker request body may be 100 MB on every plan
const SHA256_RE = /^[0-9a-f]{64}$/;

// Who may write where. Originals are write-once: a second upload of the same key with a different hash is
// refused, so a recording is never replaced. Metadata may be rewritten (its upload status changes).
export const PREFIXES = {
  upload: { write: ["raw-replays/", "original-videos/", "thumbnails/", "metadata/"], read: ["metadata/"] },
  app: {
    write: ["rendered-videos/", "reference-trailers/", "generated-trailers/", "archived-videos/", "analysis/"],
    read: [""],
  },
  admin: { write: [""], read: [""] },
};
const REWRITABLE = ["metadata/", "analysis/"];

export default {
  async fetch(request, env) {
    try {
      return await route(request, env);
    } catch (err) {
      if (err instanceof HttpError) return json({ error: err.message }, err.status);
      console.error("replay-api", err && err.stack ? err.stack : err);
      return json({ error: "internal error" }, 500);
    }
  },
};

export class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

async function route(request, env) {
  const url = new URL(request.url);
  const path = url.pathname.replace(/\/+$/, "") || "/";
  const method = request.method;

  if (method === "GET" && path === "/v1/health") return json({ ok: true, bucket: env.BUCKET_NAME || "cosmic-shore-replays" });

  const who = await authenticate(request, env);

  if (method === "GET" && path === "/v1/whoami") return json({ id: who.id, role: who.role });

  // ---- writing --------------------------------------------------------------------------------------
  if (method === "POST" && path === "/v1/objects/check") {
    const body = await readJson(request);
    const key = checkKey(body.key);
    allow(who, "write", key);
    return json(await existing(env, key, body.sha256));
  }
  if (method === "PUT" && path.startsWith("/v1/objects/")) {
    const key = checkKey(decodeURIComponent(path.slice("/v1/objects/".length)));
    allow(who, "write", key);
    const sha256 = (url.searchParams.get("sha256") || "").toLowerCase();
    if (!SHA256_RE.test(sha256)) throw new HttpError(400, "sha256 (hex) is required");
    const size = Number(request.headers.get("content-length") || "0");
    if (size > PART_MAX_BYTES) throw new HttpError(413, "too large for one request: use /v1/multipart");
    const found = await existing(env, key, sha256);
    if (found.exists) return json({ ...found, skipped: true });
    if (found.conflict && !rewritable(key)) throw new HttpError(409, "a different file already has this key; originals are never replaced");
    const obj = await env.BUCKET.put(key, request.body, {
      httpMetadata: { contentType: request.headers.get("content-type") || guessType(key) },
      customMetadata: { sha256, uploader: who.id, uploadedAt: new Date().toISOString() },
    });
    return json({ ok: true, key, size: obj.size, etag: obj.etag });
  }
  if (method === "POST" && path === "/v1/multipart/create") {
    const body = await readJson(request);
    const key = checkKey(body.key);
    allow(who, "write", key);
    const sha256 = String(body.sha256 || "").toLowerCase();
    if (!SHA256_RE.test(sha256)) throw new HttpError(400, "sha256 (hex) is required");
    const found = await existing(env, key, sha256);
    if (found.exists) return json({ ...found, skipped: true });
    if (found.conflict && !rewritable(key)) throw new HttpError(409, "a different file already has this key; originals are never replaced");
    const upload = await env.BUCKET.createMultipartUpload(key, {
      httpMetadata: { contentType: body.contentType || guessType(key) },
      customMetadata: { sha256, uploader: who.id, uploadedAt: new Date().toISOString() },
    });
    return json({ key, uploadId: upload.uploadId, maxPartBytes: PART_MAX_BYTES });
  }
  if (method === "PUT" && path === "/v1/multipart/part") {
    const key = checkKey(url.searchParams.get("key"));
    allow(who, "write", key);
    const uploadId = url.searchParams.get("uploadId") || "";
    const partNumber = Number(url.searchParams.get("part"));
    if (!uploadId) throw new HttpError(400, "uploadId is required");
    if (!Number.isInteger(partNumber) || partNumber < 1 || partNumber > 10000) throw new HttpError(400, "part must be 1-10000");
    const size = Number(request.headers.get("content-length") || "0");
    if (size > PART_MAX_BYTES) throw new HttpError(413, "part too large");
    const upload = env.BUCKET.resumeMultipartUpload(key, uploadId);
    const part = await upload.uploadPart(partNumber, request.body);
    return json({ partNumber: part.partNumber, etag: part.etag });
  }
  if (method === "POST" && path === "/v1/multipart/complete") {
    const body = await readJson(request);
    const key = checkKey(body.key);
    allow(who, "write", key);
    if (!body.uploadId || !Array.isArray(body.parts) || body.parts.length === 0) throw new HttpError(400, "uploadId and parts are required");
    const parts = body.parts
      .map((p) => ({ partNumber: Number(p.partNumber), etag: String(p.etag) }))
      .sort((a, b) => a.partNumber - b.partNumber);
    const upload = env.BUCKET.resumeMultipartUpload(key, body.uploadId);
    const obj = await upload.complete(parts);
    return json({ ok: true, key, size: obj.size, etag: obj.etag });
  }
  if (method === "POST" && path === "/v1/multipart/abort") {
    // Abandons an unfinished upload's parts only; a finished object is never touched.
    const body = await readJson(request);
    const key = checkKey(body.key);
    allow(who, "write", key);
    if (!body.uploadId) throw new HttpError(400, "uploadId is required");
    await env.BUCKET.resumeMultipartUpload(key, body.uploadId).abort();
    return json({ ok: true });
  }

  // ---- reading ---------------------------------------------------------------------------------------
  if (method === "GET" && path === "/v1/replays") {
    allow(who, "read", "metadata/");
    return json(await listReplays(env, url));
  }
  if (method === "GET" && path.startsWith("/v1/replays/")) {
    const id = decodeURIComponent(path.slice("/v1/replays/".length));
    if (!/^[A-Za-z0-9_-]{1,80}$/.test(id)) throw new HttpError(400, "bad replay id");
    allow(who, "read", "metadata/");
    const obj = await env.BUCKET.get(`metadata/${id}.json`);
    if (!obj) throw new HttpError(404, "no such replay");
    return new Response(obj.body, { headers: { "content-type": "application/json" } });
  }
  if ((method === "GET" || method === "HEAD") && path.startsWith("/v1/objects/")) {
    const key = checkKey(decodeURIComponent(path.slice("/v1/objects/".length)));
    allow(who, "read", key);
    return serveObject(env, request, key, url.searchParams.get("download") === "1");
  }
  if (method === "GET" && path === "/v1/objects") {
    const prefix = url.searchParams.get("prefix") || "";
    allow(who, "read", prefix);
    const listed = await env.BUCKET.list({ prefix, cursor: url.searchParams.get("cursor") || undefined, limit: 1000 });
    return json({
      objects: listed.objects.map((o) => ({ key: o.key, size: o.size, uploaded: o.uploaded, sha256: o.customMetadata?.sha256 || null })),
      cursor: listed.truncated ? listed.cursor : null,
    });
  }

  throw new HttpError(404, "no such route");
}

// ---- auth --------------------------------------------------------------------------------------------

// REPLAY_KEYS (a Worker secret) is JSON: { "<sha256 hex of the key>": { "id": "dev_ab12", "role": "upload" } }.
// Only key hashes are stored, so the secret itself never holds a usable key (make_key.mjs makes both).
export async function authenticate(request, env) {
  const header = request.headers.get("authorization") || "";
  const match = /^Bearer\s+(\S+)$/i.exec(header);
  if (!match) throw new HttpError(401, "missing bearer key");
  let keys;
  try {
    keys = JSON.parse(env.REPLAY_KEYS || "{}");
  } catch {
    throw new HttpError(500, "REPLAY_KEYS is not valid JSON");
  }
  const entry = keys[await sha256Hex(match[1])];
  if (!entry || !PREFIXES[entry.role]) throw new HttpError(401, "unknown key");
  return { id: String(entry.id || "unknown"), role: entry.role };
}

function allow(who, kind, key) {
  const prefixes = PREFIXES[who.role][kind];
  if (!prefixes.some((p) => key.startsWith(p))) throw new HttpError(403, `role ${who.role} may not ${kind} ${key || "this"}`);
}

export function checkKey(key) {
  if (typeof key !== "string" || key.length === 0 || key.length > 512) throw new HttpError(400, "key is required");
  if (key.startsWith("/") || key.includes("..") || key.includes("\\") || /[\u0000-\u001f]/.test(key)) throw new HttpError(400, "bad key");
  return key;
}

function rewritable(key) {
  return REWRITABLE.some((p) => key.startsWith(p));
}

// ---- helpers -----------------------------------------------------------------------------------------

async function existing(env, key, sha256) {
  const head = await env.BUCKET.head(key);
  if (!head) return { exists: false, key };
  const same = !!sha256 && head.customMetadata?.sha256 === String(sha256).toLowerCase();
  return same ? { exists: true, key, size: head.size } : { exists: false, conflict: true, key };
}

async function listReplays(env, url) {
  const since = url.searchParams.get("since");
  const sinceMs = since ? Date.parse(since) : 0;
  const limit = Math.min(Math.max(Number(url.searchParams.get("limit")) || 100, 1), 500);
  const out = [];
  let cursor = url.searchParams.get("cursor") || undefined;
  let next = null;
  do {
    const listed = await env.BUCKET.list({ prefix: "metadata/", cursor, limit: 1000 });
    for (const o of listed.objects) {
      if (sinceMs && new Date(o.uploaded).getTime() <= sinceMs) continue;
      const obj = await env.BUCKET.get(o.key);
      if (!obj) continue;
      try {
        out.push(JSON.parse(await obj.text()));
      } catch {
        // A metadata file that is not JSON is skipped; the raw object stays readable through /v1/objects.
      }
      if (out.length >= limit) break;
    }
    cursor = listed.truncated ? listed.cursor : undefined;
    if (out.length >= limit) {
      next = cursor || null;
      break;
    }
  } while (cursor);
  out.sort((a, b) => String(b.recordedAt || "").localeCompare(String(a.recordedAt || "")));
  return { replays: out, cursor: next };
}

async function serveObject(env, request, key, download) {
  const range = request.headers.get("range");
  const obj = request.method === "HEAD" ? await env.BUCKET.head(key) : await env.BUCKET.get(key, range ? { range: request.headers } : undefined);
  if (!obj) throw new HttpError(404, "no such object");
  const headers = new Headers();
  obj.writeHttpMetadata?.(headers);
  headers.set("etag", obj.httpEtag || obj.etag);
  headers.set("accept-ranges", "bytes");
  headers.set("cache-control", "private, no-store");
  if (download) headers.set("content-disposition", `attachment; filename="${key.split("/").pop().replace(/"/g, "")}"`);
  if (request.method === "HEAD") {
    headers.set("content-length", String(obj.size));
    return new Response(null, { headers });
  }
  if (range && obj.range) {
    const start = obj.range.offset ?? 0;
    const length = obj.range.length ?? obj.size - start;
    headers.set("content-range", `bytes ${start}-${start + length - 1}/${obj.size}`);
    headers.set("content-length", String(length));
    return new Response(obj.body, { status: 206, headers });
  }
  headers.set("content-length", String(obj.size));
  return new Response(obj.body, { headers });
}

async function readJson(request) {
  try {
    return await request.json();
  } catch {
    throw new HttpError(400, "body must be JSON");
  }
}

function guessType(key) {
  if (key.endsWith(".mp4")) return "video/mp4";
  if (key.endsWith(".jpg") || key.endsWith(".jpeg")) return "image/jpeg";
  if (key.endsWith(".png")) return "image/png";
  if (key.endsWith(".json")) return "application/json";
  return "application/octet-stream";
}

export async function sha256Hex(text) {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function json(value, status = 200) {
  return new Response(JSON.stringify(value), { status, headers: { "content-type": "application/json" } });
}
