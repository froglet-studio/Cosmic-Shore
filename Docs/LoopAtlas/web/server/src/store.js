/* ============================================================================
   FROGLET ATLAS SERVER — THE ATLAS DATABASE (D1).
   The same documents the claude.ai map keeps in its artifact database (notes, requests, decisions, runs, tasks, ...),
   at the same paths, checked by ../../atlas-rules.js under the `atlas/` prefix:

     GET    /api/db/<doc path>                    → { exists, data }
     PUT    /api/db/<doc path>       { data }     → { ok, data }      a whole document (set)
     PATCH  /api/db/<doc path>       { data }     → { ok, data }      merged into it (update; it must exist)
     DELETE /api/db/<doc path>                    → { ok }
     GET    /api/db/<collection>?q=<query JSON>   → { docs: [{ id, data }] }
            query: { where: [[field, op, value], ...], orderBy: [field, 'asc'|'desc'], limit }

   The storage is an interface ({ get, put, del, list }), D1 in the Worker and a Map in the tests, so every rule is
   tested without Cloudflare (as Tumult's server/src/store.js does).
   ========================================================================== */
export class Refusal extends Error {
  constructor(status, code, message) {
    super(message || code);
    this.status = status;
    this.code = code;
  }
}
export const refuse = (status, code, message) => {
  throw new Refusal(status, code, message);
};

const parentOf = (path) => path.split('/').slice(0, -1).join('/');

/** The store over D1 (binding DB, table docs from migrations/0001_atlas.sql). */
export function d1Docs(db) {
  return {
    async get(path) {
      const row = await db.prepare('SELECT data FROM docs WHERE path = ?').bind(path).first();
      return row ? JSON.parse(row.data) : null;
    },
    async put(path, owner, data) {
      await db
        .prepare(
          'INSERT INTO docs (path, parent, owner, data, updated_at) VALUES (?, ?, ?, ?, ?) ' +
            'ON CONFLICT(path) DO UPDATE SET data = excluded.data, owner = excluded.owner, updated_at = excluded.updated_at',
        )
        .bind(path, parentOf(path), owner, JSON.stringify(data), Date.now())
        .run();
    },
    async del(path) {
      await db.prepare('DELETE FROM docs WHERE path = ?').bind(path).run();
    },
    async list(parent) {
      const { results } = await db.prepare('SELECT path, data FROM docs WHERE parent = ? ORDER BY path').bind(parent).all();
      return (results || []).map((r) => ({ path: r.path, data: JSON.parse(r.data) }));
    },
  };
}

/** The same interface in memory (tests, and `wrangler dev` without a database). */
export function memoryDocs() {
  const m = new Map();
  return {
    m,
    async get(path) {
      return m.has(path) ? structuredClone(m.get(path).data) : null;
    },
    async put(path, owner, data) {
      m.set(path, { owner, data: structuredClone(data) });
    },
    async del(path) {
      m.delete(path);
    },
    async list(parent) {
      return [...m]
        .filter(([p]) => parentOf(p) === parent)
        .sort((a, b) => (a[0] < b[0] ? -1 : 1))
        .map(([path, v]) => ({ path, data: structuredClone(v.data) }));
    },
  };
}

/* ───────────── queries: the same operators as the artifact database ───────────── */
const OPS = {
  '==': (a, b) => a === b,
  '!=': (a, b) => a !== b,
  '<': (a, b) => a < b,
  '<=': (a, b) => a <= b,
  '>': (a, b) => a > b,
  '>=': (a, b) => a >= b,
  in: (a, b) => Array.isArray(b) && b.includes(a),
  'not-in': (a, b) => Array.isArray(b) && !b.includes(a),
  'array-contains': (a, b) => Array.isArray(a) && a.includes(b),
};
export function runQuery(docs, q) {
  let out = docs;
  for (const w of (q && q.where) || []) {
    const [f, op, v] = w;
    if (!OPS[op]) refuse(400, 'invalid-argument', `unknown operator ${String(op).slice(0, 12)}`);
    out = out.filter((d) => d.data && OPS[op](d.data[f], v));
  }
  if (q && q.orderBy) {
    const [f, dir] = q.orderBy;
    const s = dir === 'desc' ? -1 : 1;
    out = [...out].sort((a, b) => {
      const x = a.data && a.data[f], y = b.data && b.data[f];
      if (x === undefined && y === undefined) return 0;
      if (x === undefined) return 1; // missing sorts last, either way
      if (y === undefined) return -1;
      return x < y ? -s : x > y ? s : 0;
    });
  }
  if (q && q.limit) out = out.slice(0, Math.max(1, Math.min(1000, q.limit | 0)));
  return out;
}

/* ───────────── the operations, with the rules ───────────── */
const deny = (user) => refuse(user ? 403 : 401, user ? 'permission-denied' : 'unauthenticated');
const full = (path) => 'atlas/' + path;

export async function getDoc(docs, rules, path, user, env) {
  const r = rules.ruleFor(full(path), 'doc', user, env);
  if (!r.read) return { exists: false, data: null }; // a document you may not see reads as missing, as on claude.ai
  const data = await docs.get(full(path));
  return { exists: data != null, data };
}

function merge(a, b) {
  const out = { ...(a || {}) };
  for (const [k, v] of Object.entries(b || {}))
    out[k] = v && typeof v === 'object' && !Array.isArray(v) && out[k] && typeof out[k] === 'object' && !Array.isArray(out[k]) ? merge(out[k], v) : v;
  return out;
}

export async function setDoc(docs, rules, path, data, user, env, { patch = false } = {}) {
  const r = rules.ruleFor(full(path), 'doc', user, env);
  if (!r.write) deny(user);
  const before = await docs.get(full(path));
  if (patch && before == null) refuse(400, 'invalid-argument', 'update needs the document to exist');
  const body = patch ? merge(before, data) : data;
  if (JSON.stringify(body || {}).length > r.max) refuse(413, 'too-large', `at most ${r.max} bytes here`);
  if (r.writeIf && !r.writeIf(before)) refuse(403, 'permission-denied', "that is someone else's");
  const kept = r.validate(body, before);
  if (r.allow) r.allow(before, kept);
  await docs.put(full(path), r.owner, kept);
  return kept;
}

export async function deleteDoc(docs, rules, path, user, env) {
  const r = rules.ruleFor(full(path), 'doc', user, env);
  if (r.deleteIf) {
    if (!r.deleteIf(await docs.get(full(path)))) refuse(403, 'permission-denied', "that is someone else's");
  } else if (!r.write) deny(user);
  await docs.del(full(path));
}

export async function listDocs(docs, rules, path, user, env, q) {
  const r = rules.ruleFor(full(path), 'list', user, env);
  if (!r.read) return [];
  const all = (await docs.list(full(path))).map((d) => ({ id: d.path.split('/').pop(), data: d.data }));
  // a document the reader may not see is left out, as on claude.ai (prefs and other per-person paths)
  const seen = all.filter((d) => rules.ruleFor(full(path) + '/' + d.id, 'doc', user, env).read);
  return runQuery(seen, q);
}

/** The steward's import of the claude.ai map's database (tools/import-artifact-db.mjs): kept exactly as exported. */
export async function importDocs(docs, rows) {
  let n = 0;
  for (const { path, data } of rows) {
    if (typeof path !== 'string' || !/^[A-Za-z0-9_-]+(\/[A-Za-z0-9_.:@+~-]+)+$/.test(path) || path.split('/').length % 2) continue;
    await docs.put(full(path), (data && data.by) || null, data || {});
    n++;
  }
  return n;
}
