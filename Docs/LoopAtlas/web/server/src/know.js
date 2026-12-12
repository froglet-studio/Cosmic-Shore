/* ============================================================================
   FROGLET ATLAS SERVER — THE DICTIONARY (web/KNOW.md).
   The atlas as the studio's lookup: every record of every view by id, a search over all of them, and the glossary,
   read from the files the build writes into the site (Tools/Build/froglet_atlas/know.py):

     know/index.json    [id, name, kind, view, gist, words] per record: searched here, held once per isolate
     know/r/<nn>.json   the whole record, sharded by fnv1a32(id) % shards
     know/terms.json    the glossary

     GET /api/find?q=&kind=&view=&limit=     the records that match, best first
     GET /api/define/<word>                  a glossary word (or the closest records when the glossary has none)
     GET /api/node/<id>                      one record, its relations and children named
     GET /api/know                           what the dictionary holds
   The same three lookups are MCP tools at /mcp (mcp.js), for Claude Code sessions and the Amoebius agent.
   ========================================================================== */

const MAX_LIMIT = 50;
let CACHE = new WeakMap(); // ASSETS → { index, terms, byId, shards: Map } for the life of the isolate (a deploy starts new isolates); the full and the guest-safe dictionary each have their own

export function fnv1a32(s) {
  let h = 0x811c9dc5;
  for (const b of new TextEncoder().encode(String(s))) {
    h ^= b;
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h >>> 0;
}
export const shardOf = (id, shards = 256) => (fnv1a32(id) % shards).toString(16).padStart(2, '0');

async function asset(env, path) {
  if (!env.ASSETS) return null;
  const res = await env.ASSETS.fetch(new Request('https://assets/' + path));
  return res.ok ? res.json() : null;
}

/** The dictionary's files, loaded once. Null when the site was built without them. */
export async function knowOf(env) {
  const hit = env.ASSETS && CACHE.get(env.ASSETS);
  if (hit) return hit;
  const [index, terms] = await Promise.all([asset(env, 'know/index.json'), asset(env, 'know/terms.json')]);
  if (!index) return null;
  const byId = new Map();
  index.rows.forEach((r, i) => byId.set(r[0], i));
  for (const r of index.rows) r.push(r[1].toLowerCase(), (r[4] + ' ' + r[5]).toLowerCase()); // [6] name, [7] the rest
  const know = { env: env.ASSETS, index, terms: (terms && terms.terms) || [], byId, shards: new Map() };
  CACHE.set(env.ASSETS, know);
  return know;
}

export const resetKnow = () => {
  CACHE = new WeakMap();
};

const STOP = new Set('a an the of to in on for and or is are was what who whom which where when how why does do did it its this that with by from at as me my we our us i'.split(' '));
const words = (q) =>
  String(q || '')
    .toLowerCase()
    .split(/[^\p{L}\p{N}_:.#/-]+/u)
    .filter((w) => w && !STOP.has(w))
    .slice(0, 12);
const QUIET = new Set(['group', 'root', 'sec', 'commit', 'day', 'week', 'month']); // containers and history rank under things

/** Score one row against the query: the name counts most, then the id, then the gist and other words. 0 = no match. */
function score(row, q, ws, loose = false) {
  const [id, , , , , , name, rest] = row;
  const lid = id.toLowerCase();
  let s = 0;
  if (name === q || lid === q) s += 1000;
  else if (name.startsWith(q)) s += 300;
  else if (name.includes(q)) s += 120;
  for (const w of ws) {
    let hit = 0;
    if (name.split(/\s+/).includes(w)) hit = 40;
    else if (name.includes(w)) hit = 25;
    else if (lid.includes(w)) hit = 15;
    else if (rest.includes(w)) hit = 6;
    if (!hit && !loose) return 0; // every word must be found somewhere (a loose pass counts the words found)
    s += hit;
  }
  if (!s) return 0;
  return s - Math.min(name.length, 80) / 20 - (QUIET.has(row[2]) ? 20 : 0); // a shorter name is the better answer
}

const shape = (row) => ({ id: row[0], name: row[1], kind: row[2], view: row[3], gist: row[4] });

export function find(know, { q, kind, view, limit } = {}) {
  const lq = String(q || '').trim().toLowerCase();
  const ws = words(lq);
  const n = Math.max(1, Math.min(MAX_LIMIT, Number(limit) || 10));
  if (!ws.length) return { q: lq, total: 0, results: [] };
  const pass = (loose) => {
    const hits = [];
    for (const row of know.index.rows) {
      if (kind && row[2] !== kind) continue;
      if (view && row[3] !== view) continue;
      const s = score(row, lq, ws, loose);
      if (s > (loose ? 20 * Math.max(1, ws.length - 1) : 0)) hits.push([s, row]);
    }
    return hits.sort((a, b) => b[0] - a[0]);
  };
  let hits = pass(false), partial = false;
  if (!hits.length && ws.length > 1) (hits = pass(true)), (partial = true); // nothing has every word: the best partial matches
  return { q: lq, total: hits.length, partial, results: hits.slice(0, n).map(([, r]) => shape(r)) };
}

export function define(know, word) {
  const w = String(word || '').trim().toLowerCase();
  if (!w) return { word: w, terms: [], records: [] };
  const exact = know.terms.filter(
    (t) => t.term.toLowerCase() === w || t.id.toLowerCase() === w || (t.aka || []).some((a) => String(a).toLowerCase() === w),
  );
  const near = exact.length ? [] : know.terms.filter((t) => t.term.toLowerCase().includes(w) || t.is.toLowerCase().includes(w)).slice(0, 5);
  return { word: w, terms: exact.length ? exact : near, exact: exact.length > 0, records: find(know, { q: w, limit: 5 }).results };
}

const named = (know, id) => {
  const i = know.byId.get(id);
  if (i === undefined) return { id };
  const r = know.index.rows[i];
  return { id, name: r[1], kind: r[2] };
};

export async function node(know, env, id) {
  id = String(id || '');
  if (!know.byId.has(id)) return null;
  const s = shardOf(id, know.index.shards || 256);
  let shard = know.shards.get(s);
  if (!shard) {
    shard = (await asset(env, `know/r/${s}.json`)) || {};
    know.shards.set(s, shard);
    if (know.shards.size > 64) know.shards.delete(know.shards.keys().next().value);
  }
  const rec = shard[id];
  if (!rec) return null;
  const rel = {};
  for (const [k, ids] of Object.entries(rec.r || {})) if (Array.isArray(ids)) rel[k] = ids.slice(0, 60).map((x) => named(know, x));
  return {
    id,
    name: rec.n,
    kind: rec.k,
    views: rec.views || [],
    description: rec.d || '',
    body: rec.body || '',
    status: rec.st || null,
    path: rec.path || null,
    url: rec.url || null,
    tags: rec.tg || [],
    fields: rec.f || [],
    when: rec.t || null,
    who: rec.who || [],
    parent: rec.p ? named(know, rec.p) : null,
    children: (rec.c || []).slice(0, 100).map((x) => named(know, x)),
    moreChildren: Math.max(0, (rec.c || []).length - 100) + (rec.cMore || 0),
    relations: rel,
    equivalents: (rec.x || []).map((x) => named(know, x)),
    open: `/?n=${encodeURIComponent(id)}`,
  };
}

export function stats(know) {
  const kinds = {};
  for (const r of know.index.rows) kinds[r[2]] = (kinds[r[2]] || 0) + 1;
  return { built: know.index.built, records: know.index.rows.length, terms: know.terms.length, views: know.index.views, kinds };
}

/** The HTTP side: null when the path is not the dictionary's. */
export async function knowRoute(url, env) {
  const p = url.pathname;
  if (!/^\/api\/(find|define\/|node\/|know$)/.test(p)) return null;
  const know = await knowOf(env);
  if (!know) return [503, { error: 'unavailable', message: 'the site was built without know/ (froglet_atlas know)' }];
  if (p === '/api/know') return [200, stats(know)];
  if (p === '/api/find') {
    const sp = url.searchParams;
    return [200, find(know, { q: sp.get('q'), kind: sp.get('kind'), view: sp.get('view'), limit: sp.get('limit') })];
  }
  const d = p.match(/^\/api\/define\/(.+)$/);
  if (d) return [200, define(know, decodeURIComponent(d[1]))];
  const n = p.match(/^\/api\/node\/(.+)$/);
  if (n) {
    const rec = await node(know, env, decodeURIComponent(n[1]));
    return rec ? [200, rec] : [404, { error: 'not-found', message: 'no record with that id; try /api/find' }];
  }
  return null;
}
