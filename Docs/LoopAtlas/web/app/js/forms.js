/* THE FOUR VIEWS: Circles, Grid, Branches and Dynamic, the atlas's fundamental way of viewing (web/FORMS.md).
   Garrett, 2026-12-12, from the view lab (https://claude.ai/artifact/CXcLVmhk5K2eZW5kkWCZcf): "the four views all have
   a purpose. circles are best when analyzing meaning and graphical assets, grid is best for gaining some familiar
   tabular structure for holding text boxes, etc., branches shine when navigating large graphs with lots of loops,
   dynamic understands their different benefits and limitations. it adapts to the landscape using the best of the three
   and beyond when none of them are best for the job. dynamic is always learning and updating based on how people use
   the atlas and give feedback."

   The engine is the lab's, run on the atlas's real records (core.js's data, tree and groups):
   - ONE world, no rotation, ever. Every node owns a frame (a disc, or a card in Grid) and always draws the same view
     inside it, wherever it appears, so a node deep inside another is a small copy of its own view.
   - The camera lives in the frame of an ANCHOR, the deepest node whose frame covers the whole screen. Zooming in until a
     smaller frame covers the screen moves the anchor into it; the pixels are identical, so nothing jumps. Zooming out
     always goes to the HOME parent. A node reached through a link is a portal: out first fills the screen with it (the
     world becomes its home off screen), then goes to its home parent.
   - Zoom only, no panels. Nodes are content containers; the semantic zoom picks the most worthy content for the space:
     colour at a glance, then picture and name, then words. Containers roll up their leaves' colours and pictures, so a
     high-level view is never drab.
   - A parent whose edge is already drawn (the home parent, which the stem or the frame already shows) is never repeated
     inside a node; a node with no other parents and no children is just its leaf.
   Sizes, the graphic/text bias and Dynamic's learning are specified in web/FORMS.md; the numbers live in K below. */
(() => {
'use strict';
const { TAU, S, RM, rgba, mix, store, clamp } = FA;
const A = FA.A;

/* ------------------------------------------------------------------ the numbers (web/FORMS.md section 2-4) */
const K = {
  reveal: 150,         // a container starts to open at half this many px across, fully open at this many
  body: 34,            // Branches: the body's share of a node's radius, %
  rank: 0.5,           // Branches: decay by rank along an arc (log)
  gap: 6,              // Branches: degrees between the two arcs
  cols: 4,             // Grid: columns, the same at every level (rigid)
  gridMax: 1.5,        // Grid: tallest card, height / width; taller content shrinks its cells, never its columns
  maxLinks: 8,         // other parents drawn for one node
  load: 260,           // px across: a map's records load when one of its places is drawn this big (one world)
  dwell: 5000,         // ms on a node in one form = a small vote for that form (Dynamic learns)
  halfLife: 45,        // days: older votes count half
  learn: 0.8,          // a form's learned bonus = learn x log2(1 + votes): first votes count most
  teach: 3,            // one press of Reads best as
  use: 0.25,           // one dwell
  // graphic vs text: how much one picture and one paragraph (300 characters) weigh in "Content inside", by form.
  // Circles weights pictures, Grid weights words, Branches holds both in proportion (Garrett, 2026-12-12).
  bias: { circles: { pic: 3, text: 0.5 }, grid: { pic: 0.5, text: 2 }, branch: { pic: 1, text: 1 } },
};
const FORMS = [['circles', 'Circles'], ['grid', 'Grid'], ['branch', 'Branches']];
// Dynamic's toolkit beyond the three: forms the atlas already had, never picked by hand (Garrett, 2026-12-12: "great
// spiral views etc. that are not selectable options but should be preserved as part of the dynamic view's toolkit").
const TOOLKIT = [['timeline', 'Timeline'], ['spiral', 'Spiral'], ['orbit', 'Orbit'], ['ladder', 'Ladder'], ['rows', 'Rows']];
const FORM_NAME = Object.fromEntries([...FORMS, ...TOOLKIT]);
const P = Object.assign({ metric: 'content' }, store.get('forms', {}));
const saveP = () => store.set('forms', P);

/* ------------------------------------------------------------------ ONE WORLD: every map is a place inside Froglet
   Shombith, 2026-12-13: "Need it to be exactly like garretts endless zoom every place should be connected the left tab
   is only for ease but everything should stay at one place its froglet atlas not cosmic shore atlas". So the engine's
   world is no longer one map. Its root is Froglet; the shelves (the game, how it is made, what happens next, who and
   when, where it is written) sit inside it; each map's root sits inside its shelf, and the map's own tree goes on down
   from there, exactly as Garrett's engine draws it. A node is addressed as `<map>\u0003<id>` (`world\u0003<id>` for
   Froglet and the shelves), so any record can be followed into any map.
   - A map's records load when you come close to it (K.load) or fly to it; until then it is a closed orb. Its size and
     shape in its shelf never depend on whether it has loaded (its record count sets the size, and a map's root and the
     world's nodes keep their frame in every view), so nothing jumps when it arrives.
   - Links into other maps are portals like any other: a relation's target that lives in another map, and the same
     thing's other appearances (atlas.json xref). Every place connects, and Garrett's loops (↺) unravel across maps.
   - The tabs on the left only fly the camera through this one world; nothing is swapped out. */
const SEP = '\u0003', WV = 'world';
const gk = (vid, id) => vid + SEP + id;
const SPL = new Map();
const sp = (g) => { let q = SPL.get(g); if (!q) { const i = g.indexOf(SEP); q = i < 0 ? [WV, g] : [g.slice(0, i), g.slice(i + 1)]; SPL.set(g, q); } return q; };
const vidOf = (g) => sp(g)[0], idOf = (g) => sp(g)[1];
const WORLD = { recs: null, home: new Map(), mapKey: new Map(), size: new Map() };
const ROOT = () => gk(WV, 'froglet');
const isWorld = (g) => vidOf(g) === WV;
const isMapRoot = (g) => WORLD.home.has(g);
const fixed = (g) => isWorld(g) || isMapRoot(g); // sized and shaped by the world, never by what has loaded
const isGroupG = (g) => FA.isGroup(idOf(g));
function buildWorld() {
  const shelves = FA.shelves ? FA.shelves() : [], W = {};
  W.froglet = { n: 'Froglet', k: 'world', d: 'Everything Froglet makes and knows: our games, how they are made, what happens next, the people who make them, and where it is all written.', c: [] };
  shelves.forEach((s, i) => {
    const sid = 'shelf:' + s.id, maps = s.views.filter((v) => A.byId[v]); let tot = 0;
    W[sid] = { n: s.name, k: 'shelf', d: s.is || '', img: `assets/scenes/${i % 11}.webp`, shelf: s.id, c: [] };
    for (const v of maps) {
      const mk = gk(v, A.byId[v].vj.root), sz = 6 + Math.sqrt(A.byId[v].count || 1);
      W[sid].c.push(mk); WORLD.home.set(mk, gk(WV, sid)); WORLD.mapKey.set(v, mk); WORLD.size.set(mk, sz); tot += sz;
    }
    WORLD.size.set(gk(WV, sid), tot); W.froglet.c.push(gk(WV, sid));
  });
  WORLD.recs = W;
}
const R = (g) => { const [vid, id] = sp(g); return vid === WV ? WORLD.recs && WORLD.recs[id] : FA.rec(vid, id); };
const loaded = (vid) => vid === WV || !!A.recs[vid];
const KC = new Map(), NONE = []; // what each node holds, as world keys; a map's entries go when it loads (it had none)
function kidsOf(g) {
  let out = KC.get(g); if (out) return out;
  const [vid, id] = sp(g);
  if (vid === WV) out = (WORLD.recs && WORLD.recs[id] && WORLD.recs[id].c) || NONE;
  else if (A.recs[vid]) out = FA.kids(vid, id).map((k) => gk(vid, k));
  else return NONE;
  KC.set(g, out); return out;
}
let C = null; // caches for the open view (Dynamic, Circles, Grid or Branches); dropped when it changes
function fresh() { C = { view: S.mode, hp: new Map(), lk: new Map(), roll: new Map(), lay: new Map(), form: new Map(), gs: new Map(), met: new Map() }; }
const cache = () => { if (!C || C.view !== S.mode) fresh(); return C; };
// A map comes in when you come close to it (or fly to it). What was worked out while it was closed is dropped; frames
// outside it stay exactly as they were.
const WANT = new Set();
function want(vid) {
  if (!vid || vid === WV || A.recs[vid] || WANT.has(vid) || !A.byId[vid]) return;
  WANT.add(vid);
  FA.loadView(vid).catch(() => WANT.delete(vid));
}
// core.js's loadView tells us when any map arrives, however it was asked for (a tab, search, a link, coming close)
FA.onLoaded = (vid) => arrived(vid);
function arrived(vid) {
  const pre = vid + SEP, wpre = WV + SEP, drop = (m, f) => { for (const k of [...m.keys()]) if (f(k)) m.delete(k); };
  drop(KC, (k) => k.startsWith(pre));
  if (C) {
    for (const m of [C.hp, C.lk, C.lay, C.form, C.gs]) drop(m, (k) => k.startsWith(pre));
    drop(C.roll, (k) => k.startsWith(pre) || k.startsWith(wpre));
    drop(C.met, (k) => k.includes('|' + pre) || k.includes('|' + wpre));
  }
  METRICS.delete(vid); FA.marks.forget(vid); FA.wake();
}
function homeParent(g) {
  const c = cache(); if (c.hp.has(g)) return c.hp.get(g);
  const [vid, id] = sp(g); let out = null;
  if (vid === WV) out = id === 'froglet' ? null : ROOT();
  else if (WORLD.home.has(g)) out = WORLD.home.get(g);
  else if (!A.recs[vid]) return WORLD.mapKey.get(vid) || null; // not loaded yet: its map, for now (not kept)
  else {
    let p = null;
    if (FA.isGroup(id)) p = ((A.groups[vid] && A.groups[vid].get(id)) || {}).p || null;
    else { const r = FA.rec(vid, id), q = r && r.p; if (q && FA.rec(vid, q)) { const ks = FA.kids(vid, q); p = ks.includes(id) ? q : ks.find((k) => FA.isGroup(k) && FA.kids(vid, k).includes(id)) || q; } }
    out = p ? gk(vid, p) : WORLD.mapKey.get(vid) || null; // a record outside its map's tree still lives in that map
  }
  c.hp.set(g, out); return out;
}
const homeChain = (id) => { const out = []; for (let q = id, n = 0; q && n < 80; q = homeParent(q), n++) out.unshift(q); return out; };
// how deep a node sits inside its own map (its map's root is 0), for the size of a portal to it
const mapDepth = (g) => Math.max(0, homeChain(g).length - 3);
// Other parents: what else this node belongs to or meets. The relations a reader follows first come first; the ones
// that only say "similar" or "read about" never make a parent. Each is a portal to that node's home. A target in
// another map is a portal into that map, and the same thing's other appearances come first (one world).
const REL_FIRST = ['in', 'home', 'laneOf', 'game', 'owner', 'worksOn', 'visits', 'feeds', 'fedBy', 'uses', 'usedBy', 'decides', 'decidedBy', 'governedBy', 'needs', 'neededBy', 'flags', 'about', 'docs', 'by', 'did'];
const REL_NEVER = new Set(['near', 'read', 'shapes', 'same', 'when', 'during']);
const XREF = () => (A.atlas && A.atlas.xref) || {};
const homeVid = (t, pref) => { if (A.recs[pref] && A.recs[pref][t]) return pref; for (const v of XREF()[t] || []) if (A.byId[v]) return v; return null; };
// Dynamic scores a node by its links inside its own map, as Garrett tuned it: doors into other maps are drawn, but they
// never change the form a node takes (the Loops map keeps its orbit, the fleet its circles)
const near = (g) => links(g).filter((t) => vidOf(t) === vidOf(g)).length;
function links(g) {
  const c = cache(); if (c.lk.has(g)) return c.lk.get(g);
  const [vid, id] = sp(g), r = R(g), out = [];
  if (vid !== WV && r && !FA.isGroup(id)) {
    const hp = homeParent(g), ks = new Set(kidsOf(g)), seen = new Set([g]);
    const add = (t) => { if (out.length >= K.maxLinks || t === hp || ks.has(t) || seen.has(t)) return; seen.add(t); out.push(t); };
    for (const v of XREF()[id] || []) if (v !== vid && A.byId[v]) add(gk(v, id));
    if (r.r) {
      const rels = Object.keys(r.r).filter((k) => !REL_NEVER.has(k)).sort((a, b) => (REL_FIRST.indexOf(a) + 1 || 99) - (REL_FIRST.indexOf(b) + 1 || 99));
      for (const rel of rels) for (const t of r.r[rel] || []) { if (out.length >= K.maxLinks) break; if (t === id) continue; const v = homeVid(t, vid); if (v) add(gk(v, t)); }
    }
  }
  c.lk.set(g, out); return out;
}
const parentsOf = (id) => links(id).map((t) => ({ id: t, portal: true }));
const kidsList = (id) => kidsOf(id).map((k) => ({ id: k, portal: false }));

/* ------------------------------------------------------------------ content: what a node holds, rolled up its leaves */
const PIC = /\.(png|jpe?g|webp|gif|svg)$/i;
function ownPics(r) {
  if (!r) return [];
  const out = []; if (r.img) out.push(r.img);
  // its own icon first (the vessel's, the ability's, the pilot), the scene's art last (marks.js)
  for (const k of FA.marks.order(r.vs)) { const v = r.vs[k]; for (const p of Array.isArray(v) ? v : [v]) if (typeof p === 'string' && PIC.test(p) && !out.includes(p)) out.push(p); }
  return out;
}
// a node's colour: its kind's in its map; a shelf takes its first map's, Froglet the theme's
function colourOf(g) {
  const [vid, id] = sp(g);
  if (vid !== WV) return FA.colour(vid, id);
  const w = WORLD.recs && WORLD.recs[id], first = w && w.c && w.c[0];
  return first && id !== 'froglet' ? colourOf(first) : FA.T().a1;
}
const textOf = (r) => (r ? [r.hl, r.d, r.body].filter(Boolean).join(' ') : '');
const dayMs = 86400000, NOW = Date.now();
// One walk per node, memoised: things inside, words, pictures, relations, every measure (sum), the latest date, the
// colours of its leaves (by kind) and its best pictures (its own first, then its biggest children's).
function roll(id, stack) {
  const c = cache(); if (c.roll.has(id)) return c.roll.get(id);
  stack ||= new Set();
  const r = R(id), own = ownPics(r), t = textOf(r);
  const o = { n: 1, text: t.length, pics: own.length, rel: 0, m: {}, last: 0, col: new Map(), best: own.slice(0, 3), leaf: !kidsOf(id).length };
  if (r && r.r) for (const [k, v] of Object.entries(r.r)) if (!REL_NEVER.has(k) && Array.isArray(v)) o.rel += v.length;
  if (r && r.m) for (const [k, v] of Object.entries(r.m)) if (typeof v === 'number' && isFinite(v)) o.m[k] = v;
  if (r && r.t && r.t[1]) { const d = Date.parse(r.t[1]); if (d) o.last = d; }
  if (o.leaf) o.col.set(colourOf(id), 1);
  if (!stack.has(id) && stack.size < 40) {
    stack.add(id);
    const ks = kidsOf(id).map((k) => [k, roll(k, stack)]).sort((a, b) => b[1].n - a[1].n);
    for (const [, q] of ks) {
      o.n += q.n; o.text += q.text; o.pics += q.pics; o.rel += q.rel; o.last = Math.max(o.last, q.last);
      for (const [k, v] of Object.entries(q.m)) if (!(r && r.m && k in r.m)) o.m[k] = (o.m[k] || 0) + v; // a container's own total wins over the sum
      for (const [col, v] of q.col) o.col.set(col, (o.col.get(col) || 0) + v);
    }
    for (const [, q] of ks) { if (o.best.length >= 4) break; for (const p of q.best) if (o.best.length < 4 && !o.best.includes(p)) o.best.push(p); }
    stack.delete(id);
  }
  o.cols = [...o.col.entries()].sort((a, b) => b[1] - a[1]).slice(0, 6);
  c.roll.set(id, o); return o;
}
// The share of a node's content that is graphic, for a Branches body and for Dynamic: pictures against paragraphs.
const picShare = (id) => { const q = roll(id); return clamp((q.pics * 3) / (q.pics * 3 + q.text / 300 + 0.5), 0.12, 0.88); };

/* ------------------------------------------------------------------ size by: the metric of interest (FORMS.md section 2) */
const BASE_METRICS = [
  ['content', 'Content inside', 'Things, words and pictures inside, weighted by the form: pictures count more in Circles, words in Grid'],
  ['things', 'Things inside', 'How many things it holds, all the way down'],
  ['words', 'Words', 'How much there is to read inside'],
  ['pictures', 'Pictures', 'How many pictures of the game are inside'],
  ['links', 'Connections', 'How many relations it and what it holds have'],
  ['recent', 'Recent', 'How recently anything inside happened or changed'],
  ['equal', 'Equal', 'Every thing the same size'],
];
const METRICS = new Map();
function metricsFor(vid) { // the fixed ones, then every measure this map's records carry (the `m` keys), most common first
  if (!vid || !A.recs[vid]) return BASE_METRICS;
  let out = METRICS.get(vid); if (out) return out;
  const n = new Map(); for (const r of Object.values(A.recs[vid])) for (const k of Object.keys(r.m || {})) n.set(k, (n.get(k) || 0) + 1);
  const ms = [...n.entries()].filter(([, v]) => v >= 3).sort((a, b) => b[1] - a[1]).slice(0, 10).map(([k]) => ['m:' + k, k[0].toUpperCase() + k.slice(1), `The measure "${k}" summed over what it holds`]);
  out = [...BASE_METRICS, ...ms]; METRICS.set(vid, out); return out;
}
const metricsHere = () => metricsFor(S.vid);
// Size by is per map: a measure one map carries and another does not falls back to Content inside there only
const metricKey = (vid) => (metricsFor(vid === undefined ? S.vid : vid).some((m) => m[0] === P.metric) ? P.metric : 'content');
function metricOf(id, form) {
  const c = cache(), mk = metricKey(vidOf(id)), key = mk + '|' + (form || '') + '|' + id; if (c.met.has(key)) return c.met.get(key);
  // the world's own places (Froglet, the shelves, each map's root) are sized by the world, so a map arriving never moves them
  if (fixed(id)) { const v = mk === 'equal' ? 1 : WORLD.size.get(id) || 1; c.met.set(key, v); return v; }
  const q = roll(id), b = K.bias[form] || K.bias.branch; let v;
  switch (mk) {
    case 'content': v = q.n + b.text * (q.text / 300) + b.pic * q.pics; break;
    case 'things': v = q.n; break;
    case 'words': v = 1 + q.text / 300; break;
    case 'pictures': v = 0.3 + q.pics; break;
    case 'links': v = 1 + q.rel; break;
    case 'recent': v = q.last ? 1 + 9 * Math.exp(-Math.max(0, NOW - q.last) / dayMs / 60) : 1; break;
    case 'equal': v = 1; break;
    default: v = q.m[mk.slice(2)] || 0;
  }
  v = Math.max(0, v || 0); c.met.set(key, v); return v;
}
// biggest (most relevant) first; ties keep the generator's order
const byMetric = (list, form) => list.map((k, i) => [k, i, metricOf(k.id, form)]).sort((a, b) => b[2] - a[2] || a[1] - b[1]).map((q) => q[0]);

/* ------------------------------------------------------------------ Dynamic: scores, toolkit, learning (FORMS.md section 4) */
// A node's situation, which is what Dynamic learns about: the map, the kind, and the shape of what it holds.
function situation(id) {
  const r = R(id), ks = kidsOf(id), kind = isGroupG(id) ? 'group' : (r && r.k) || 'thing';
  const lk = near(id) > 0 || ks.some((k) => near(k) > 1), ps = picShare(id);
  const size = ks.length === 0 ? 'leaf' : ks.length <= 6 ? 'few' : ks.length <= 26 ? 'some' : 'many';
  return `${vidOf(id)}|${kind}|${size}|${lk ? 'linked' : 'plain'}|${ps > 0.5 ? 'pictures' : 'words'}`;
}
const dated = (id) => { const r = R(id); return !!(r && r.t && r.t[0]); };
function scores(id) {
  const r = R(id), ks = kidsOf(id), n = ks.length, leaves = ks.filter((k) => !kidsOf(k).length).length, lk = near(id);
  const ms = ks.map((k) => metricOf(k, 'circles')), mean = ms.reduce((a, x) => a + x, 0) / (n || 1);
  const sd = Math.sqrt(ms.reduce((a, x) => a + (x - mean) ** 2, 0) / (n || 1)), ps = picShare(id), ts = 1 - ps;
  const kidLinks = n ? ks.filter((k) => near(k)).length / n : 0;
  const base = {
    branch: (lk ? 0.9 + 0.15 * Math.min(lk, 6) : 0.05) + 0.6 * kidLinks,                    // crossroads and loops
    grid: (n ? (0.75 + 0.4 * ts) * leaves / n + (n > 5 ? 0.35 : 0) : 0.55 + 0.4 * ts) - 0.2 * ps, // rows of text boxes
    circles: 0.3 + (mean ? Math.min(0.6, (1.2 * sd) / mean) : 0) + 0.6 * ps + (n ? 0.35 * (1 - leaves / n) : 0), // meaning in size, pictures, containers of containers
  };
  // beyond the three, where none of them is best for the job
  const form = r && r.form, dn = ks.filter(dated).length, ordered = n ? ks.filter((k) => { const q = R(k); return q && q.m && typeof q.m.order === 'number'; }).length / n : 0;
  if (form === 'ladder' || (r && r.quiz && ks.some((k) => (R(k) || {}).quiz))) base.ladder = 2;
  if (r && r.loop && r.loop.ph && n >= 2) base.orbit = 1.6; else if (form === 'orbit' && n >= 2 && n <= 18) base.orbit = 1.4;
  if (n >= 4 && n <= 48 && dn >= 0.75 * n) { const ds = ks.filter(dated).map((k) => String(R(k).t[0]).slice(0, 10)).sort(); if (ds[0] !== ds[ds.length - 1]) base.timeline = 1.35; }
  if (n >= 4 && ordered >= 0.75) base.spiral = 1.3;
  if (form === 'rows' && n >= 2) base.rows = 1.2;
  const L = learned(situation(id)), out = {};
  for (const f of Object.keys(base)) { const l = K.learn * Math.log2(1 + (L[f] || 0)); out[f] = { base: base[f], learned: l, total: base[f] + l }; }
  return out;
}
function formOf(id) {
  if (S.mode !== 'dynamic') return S.mode;
  const c = cache(); if (c.form.has(id)) return c.form.get(id);
  let f;
  // one world: Froglet and the shelves are Circles, and a map's root is always a disc (closed, a circle), so its frame
  // in its shelf is the same before and after it loads
  if (isWorld(id) || !loaded(vidOf(id))) f = 'circles';
  else { const sc = scores(id); f = Object.keys(sc).filter((k) => !isMapRoot(id) || k !== 'grid').sort((a, b) => sc[b].total - sc[a].total)[0] || 'circles'; }
  c.form.set(id, f); return f;
}
// Votes. Kept in this browser at once; for Tadpoles and up also in the atlas database (atlas/viewvotes/<you>), and
// everyone's are summed, so Dynamic learns from the whole team. Each vote decays with a half-life of K.halfLife days.
const LEARN = { mine: store.get('formvotes', {}), team: {}, me: null, dirty: false, t: 0 };
const decay = (w, at) => w * Math.pow(0.5, Math.max(0, (NOW / dayMs) - (at || 0)) / K.halfLife);
function learned(sit) {
  const out = {}, add = (v) => { for (const [f, [w, at]] of Object.entries(v || {})) out[f] = (out[f] || 0) + decay(w, at); };
  add(LEARN.mine[sit]); for (const [who, v] of Object.entries(LEARN.team)) if (who !== LEARN.me) add(v[sit]);
  return out;
}
function vote(id, form, amount) {
  const sit = situation(id), today = Math.floor(NOW / dayMs), v = (LEARN.mine[sit] ||= {}), old = v[form] || [0, today];
  v[form] = [Math.round((decay(old[0], old[1]) + amount) * 1000) / 1000, today];
  const keys = Object.keys(LEARN.mine); if (keys.length > 400) delete LEARN.mine[keys[0]]; // bounded: the oldest situation goes
  store.set('formvotes', LEARN.mine); LEARN.dirty = true; clearTimeout(LEARN.t); LEARN.t = setTimeout(push, 4000);
  if (C) C.form.clear(), C.lay.clear(), C.gs.clear();
}
const api = async (p, opt) => { const r = await fetch(FA.BASE + p, { credentials: 'same-origin', ...(opt || {}), headers: { 'content-type': 'application/json' } }); if (!r.ok) throw new Error(r.status); return r.json(); };
async function pull() {
  if (!FA.BASE) return; // the claude.ai preview has no database: this browser's votes only
  try {
    const me = await api('api/me'); if (!me || !me.member || !me.userId) return; LEARN.me = me.userId;
    const list = await api('api/db/viewvotes');
    for (const d of (list && list.docs) || []) if (d && d.data && d.data.v) LEARN.team[d.id] = d.data.v;
    if (C) C.form.clear(), C.lay.clear(), C.gs.clear(); FA.wake();
  } catch (_) {}
}
async function push() {
  if (!LEARN.dirty || !LEARN.me) return; LEARN.dirty = false;
  try { await api('api/db/viewvotes/' + encodeURIComponent(LEARN.me), { method: 'PUT', body: JSON.stringify({ data: { v: LEARN.mine } }) }); } catch (_) {}
}
FA.forms = { scores, situation, learned, vote, K, metricsHere, metricOf, roll, links, homeChain, formOf, LEARN, picShare, gk, sp, WORLD, kidsOf, want };

/* ------------------------------------------------------------------ layouts: a node's slots in its own unit frame */
const isDisc = (id) => formOf(id) !== 'grid';
const A_LEAF = 0.42, G_HEAD = 0.07, G_PAD = 0.03, G_GAP = 0.025, G_LAB = 0.045, G_PH = 0.11;
function gridShape(id) {
  const c = cache(); if (c.gs.has(id)) return c.gs.get(id);
  const ks = kidsOf(id), ls = links(id), Cn = K.cols, cw0 = (1 - 2 * G_PAD - (Cn - 1) * G_GAP) / Cn;
  if (formOf(id) !== 'grid') { const o = { a: 0.62, cw: cw0, rows: [], ls: [] }; c.gs.set(id, o); return o; }
  c.gs.set(id, { a: 0.62, cw: cw0, rows: [], ls: [] }); // a loop through grid cards stops here
  let rows = [], body, sc = 1; const fx = fixed(id), gmax = fx ? 1 : K.gridMax; // the world's places keep one shape
  if (ks.length) {
    for (let i = 0; i < ks.length; i += Cn) { const r = ks.slice(i, i + Cn), h = Math.max(...r.map((k) => cw0 * aspectOf(k))); rows.push({ ks: r, h }); }
    body = G_HEAD + rows.reduce((q, r) => q + r.h, 0) + (rows.length - 1) * G_GAP;
  } else body = A_LEAF; // a text card: wide and short, like a row in a table
  const per = Math.max(1, Math.floor((1 - 2 * G_PAD + G_GAP) / (G_PH / 0.62 + G_GAP))), prow = ls.length ? Math.ceil(ls.length / per) : 0;
  const band = prow ? G_GAP + G_LAB + prow * G_PH + (prow - 1) * G_GAP : 0;
  // rigid columns, bounded height: content taller than K.gridMax shrinks its cells (centred), never its column count
  if (body + band + G_PAD > gmax && rows.length) { sc = (gmax - band - G_PAD - G_HEAD) / (body - G_HEAD); body = G_HEAD + (body - G_HEAD) * sc; }
  const o = { a: fx ? 1 : body + band + G_PAD, cw: cw0 * sc, x0: G_PAD + (1 - 2 * G_PAD) * (1 - sc) / 2, sc, rows: rows.map((r) => ({ ks: r.ks, h: r.h * sc })), ls, py: prow ? body + G_GAP : null, pw: G_PH / 0.62, per };
  c.gs.set(id, o); return o;
}
const aspectOf = (id) => (formOf(id) === 'grid' ? gridShape(id).a : 1);
const inDisc = (id, x, y, t) => { if (isDisc(id)) return [x - t, y - t, 2 * t, 2 * t]; const a = aspectOf(id), w = (2 * t) / Math.sqrt(1 + a * a); return [x - w / 2, y - (a * w) / 2, w, a * w]; };
const inRect = (id, x, y, w, h) => { const a = aspectOf(id), w2 = Math.min(w, h / a); return [x + (w - w2) / 2, y + (h - a * w2) / 2, w2, a * w2]; };
// Branches: a chain of circles along the inside of the rim from angle a0 to a1, each touching the rim and the next,
// shrinking gently by rank, scaled so the chain fills the arc; with few items the decay flattens so the arc still fills.
function chainArc(items, T, r, a0, a1) {
  const n = items.length; if (!n) return [];
  const w0 = items.map((k, i) => 1 / (1 + K.rank * Math.log(1 + i))), cap = ((T - r) / 2) * 0.999, span = Math.abs(a1 - a0), sg = Math.sign(a1 - a0) || 1;
  let w = w0, wmax = Math.max(...w);
  const angles = (sc) => { const t = w.map((x) => x * sc), rho = t.map((x) => T - x), half = t.map((x, i) => Math.asin(Math.min(1, x / rho[i]))), d = [];
    for (let i = 0; i + 1 < n; i++) d.push(Math.acos(clamp((rho[i] ** 2 + rho[i + 1] ** 2 - (t[i] + t[i + 1]) ** 2) / (2 * rho[i] * rho[i + 1]), -1, 1)));
    return { t, rho, half, d, total: half[0] + d.reduce((q, x) => q + x, 0) + half[n - 1] }; };
  let lo = 0, hi = cap / wmax, Q = angles(hi);
  if (Q.total > span) { for (let it = 0; it < 50; it++) { const m = (lo + hi) / 2; if (angles(m).total > span) hi = m; else lo = m; } Q = angles(lo); }
  else { const flat = (gm) => { w = w0.map((x) => x ** gm); wmax = Math.max(...w); return angles(cap / wmax); };
    let g0 = 0, g1 = 1; if (flat(0).total >= span) { for (let it = 0; it < 40; it++) { const m = (g0 + g1) / 2; if (flat(m).total >= span) g0 = m; else g1 = m; } Q = flat(g0); } else Q = flat(0); }
  let th = a0 + sg * Q.half[0]; const out = [];
  for (let i = 0; i < n; i++) { if (i) th += sg * Q.d[i - 1]; out.push({ ...items[i], x: 0.5 + Q.rho[i] * Math.cos(th), y: 0.5 + Q.rho[i] * Math.sin(th), T: Q.t[i] }); }
  return out;
}
// the toolkit's disc layouts, in the unit circle (centre 0, radius 1) the classic page used, then into the frame
const unit = (x, y, r) => [0.5 + x * 0.5, 0.5 + y * 0.5, r * 0.5];
function toolkit(id, f, items) {
  const n = items.length, out = [];
  if (f === 'timeline') {
    const d = items.filter((k) => dated(k.id)).sort((a, b) => String(R(a.id).t[0]).localeCompare(String(R(b.id).t[0]))), rest = items.filter((k) => !dated(k.id));
    const W = 0.72, step = d.length > 1 ? (2 * W) / (d.length - 1) : 0, r = Math.min(0.13, Math.max(0.02, step * 0.95));
    d.forEach((k, i) => out.push([k, ...unit(d.length > 1 ? -W + i * step : 0, 0.08 + (i % 2 ? 1 : -1) * (r + 0.07), r)]));
    const rr = Math.min(0.09, 1.2 / Math.max(1, rest.length) / 2); rest.forEach((k, i) => out.push([k, ...unit((i - (rest.length - 1) / 2) * rr * 2.2, -0.56, rr)]));
    return { slots: out, deco: { kind: 'timeline', y: 0.5 + 0.04, x0: 0.5 - W * 0.5 - 0.02, x1: 0.5 + W * 0.5 + 0.02 } };
  }
  if (f === 'spiral') { // a queue: next up in the centre, winding outward in order
    const ord = [...items].sort((a, b) => ((R(a.id) || {}).m || {}).order - ((R(b.id) || {}).m || {}).order || 0);
    for (let r = 0.22; r > 0.006; r *= 0.92) {
      const pts = []; let th = 0; const gap = (2.35 * r) / TAU, r0 = n < 6 ? 0 : 1.1 * r;
      for (let i = 0; i < n; i++) { const rad = r0 + gap * th; pts.push([rad * Math.cos(th - Math.PI / 2), 0.04 + rad * Math.sin(th - Math.PI / 2)]); th += (2.25 * r) / Math.max(rad, 1.2 * r); }
      if (pts.every(([x, y]) => Math.hypot(x, y) + r <= 0.84 && y - r > -0.74)) { ord.forEach((k, i) => out.push([k, ...unit(pts[i][0], pts[i][1], r * 0.95)])); return { slots: out, deco: { kind: 'spiral', pts: pts.map(([x, y]) => [0.5 + x * 0.5, 0.5 + y * 0.5]) } }; }
    }
  }
  if (f === 'orbit') { // the steps on a ring, in order, the rest packed in the middle
    const l = (R(id) || {}).loop, isStep = (k) => { const q = R(k.id) || {}; return !!(q.loop || /^(loop|place|hub|verb|ability|step)$/.test(q.k || '')); };
    let ring = items.filter(isStep), rest = items.filter((k) => !ring.includes(k));
    if (ring.length < 2 || ring.length > 18) { ring = items.slice(0, 18); rest = items.slice(18); }
    // round the ring in the order of the loop's steps (`loop.at`), so each sits under its step on the track (marks.js)
    const atOf = (k) => { const q = (R(k.id) || {}).loop; return q && typeof q.at === 'number' ? q.at : 99; };
    ring = ring.map((k, i) => [k, i]).sort((a, b) => atOf(a[0]) - atOf(b[0]) || a[1] - b[1]).map((q) => q[0]);
    const m = ring.length, s = Math.sin(Math.PI / m), rr = Math.min((0.9 * s * 0.84) / (1 + 0.9 * s), 0.3), rho = 0.84 - rr, th0 = -Math.PI / 2 + Math.PI / m;
    ring.forEach((k, i) => { const th = th0 + (TAU * i) / m; out.push([k, ...unit(Math.cos(th) * rho, Math.sin(th) * rho, rr * 0.96)]); });
    if (rest.length) { const inner = Math.max(0.12, rho - rr - 0.04); pack(rest, 'circles').forEach(([k, x, y, r]) => out.push([k, ...unit((x - 0.5) * 2 * inner / 0.75, (y - 0.5) * 2 * inner / 0.75, r * 2 * inner / 0.75)])); }
    return { slots: out, deco: { kind: 'orbit', rho: rho * 0.5, steps: !!(l && l.ph) } };
  }
  if (f === 'ladder' || f === 'rows') { // rows of equal discs: the ladder by quiz row from the bottom up, rows in the generator's order
    const rowOf = (k) => (f === 'ladder' ? ((R(k.id) || {}).quiz || {}).row || 0 : 0);
    const by = new Map(); for (const k of items) { const i = rowOf(k); if (!by.has(i)) by.set(i, []); by.get(i).push(k); }
    let rows = [...by.keys()].sort((a, b) => a - b).map((i) => by.get(i));
    if (f === 'rows') { const per = Math.ceil(Math.sqrt(n * 1.4)); rows = []; for (let i = 0; i < n; i += per) rows.push(items.slice(i, i + per)); rows.reverse(); }
    const LIM = 0.86, bot = 0.68, top = -0.6, gap = rows.length > 1 ? (bot - top) / (rows.length - 1) : 0, yOf = (i) => (rows.length > 1 ? bot - i * gap : 0.05);
    let rr = Math.min(0.15, gap ? gap * 0.4 : 0.15);
    rows.forEach((row, i) => { const y = yOf(i), half = Math.sqrt(Math.max(0.01, LIM * LIM - y * y)); rr = Math.min(rr, ((half * 2) / row.length) * 0.44); });
    rows.forEach((row, i) => { const y = yOf(i), half = Math.sqrt(Math.max(0.01, LIM * LIM - y * y)) - rr * 1.1; row.forEach((k, j) => out.push([k, ...unit(row.length === 1 ? 0 : -half + (2 * half * j) / (row.length - 1), y, rr)])); });
    return { slots: out, deco: { kind: f } };
  }
  return null;
}
// Circles: packed by the metric (area), biggest first, inside the top of the disc
function pack(items, form) {
  if (!items.length) return [];
  const raw = items.map((k) => metricOf(k.id, form)), mx = Math.max(...raw, 1e-9);
  const cs = items.map((k, i) => ({ k, r: Math.sqrt(Math.max(raw[i], mx * 0.004)) }));
  cs.sort((a, b) => b.r - a.r); window.d3.packSiblings(cs); const e = window.d3.packEnclose(cs), s = 0.375 / e.r;
  return cs.map((c) => [c.k, 0.5 + (c.x - e.x) * s, 0.52 + (c.y - e.y) * s, c.r * s * 0.94]);
}
function layout(id) {
  const c = cache(); if (c.lay.has(id)) return c.lay.get(id);
  c.lay.set(id, { slots: [] }); // a loop through layouts stops here
  const f = formOf(id), slots = [], items = kidsList(id); let deco = null;
  const add = (k, role, fr) => slots.push({ id: k.id, portal: k.portal, role, fr });
  if (f === 'branch') {
    const r = (0.5 * K.body) / 100, gap = (K.gap * Math.PI) / 180;
    // parents right to left round the bottom (the home parent is never repeated: its stem already shows it), children
    // left to right over the top; the biggest of each first, the two arcs the same chain turned half a turn
    for (const q of chainArc(byMetric(parentsOf(id), 'branch'), 0.5, r, gap / 2, Math.PI - gap / 2)) add(q, 'parent', inDisc(q.id, q.x, q.y, q.T));
    for (const q of chainArc(byMetric(items, 'branch'), 0.5, r, Math.PI + gap / 2, TAU - gap / 2)) add(q, 'kid', inDisc(q.id, q.x, q.y, q.T));
  } else if (f === 'grid') { // rigid: fixed columns, the generator's order, from the top left; other parents in their own band
    const gs = gridShape(id); let y = G_HEAD;
    for (const r of gs.rows) { r.ks.forEach((k, i) => { const x = gs.x0 + i * (gs.cw + G_GAP * gs.sc); add({ id: k, portal: false }, 'kid', isDisc(k) ? inRect(k, x, y, gs.cw, r.h) : [x, y, gs.cw, gs.cw * aspectOf(k)]); }); y += r.h + G_GAP * gs.sc; }
    gs.ls.forEach((t, i) => { const cI = i % gs.per, rw = Math.floor(i / gs.per); add({ id: t, portal: true }, 'parent', inRect(t, G_PAD + cI * (gs.pw + G_GAP), gs.py + G_LAB + rw * (G_PH + G_GAP), gs.pw, G_PH)); });
  } else {
    const tk = f !== 'circles' && items.length ? toolkit(id, f, items) : null;
    if (tk) { for (const [k, x, y, t] of tk.slots) add(k, 'kid', inDisc(k.id, x, y, t)); deco = tk.deco; }
    else for (const [k, x, y, t] of pack(items, 'circles')) add(k, 'kid', inDisc(k.id, x, y, t));
    // other parents: small circles along the inside bottom, sized by their zoom depth (shallower is bigger), not content
    const ls = parentsOf(id).sort((a, b) => mapDepth(a.id) - mapDepth(b.id)), ds = ls.map((k) => [0.07, 0.06, 0.052, 0.045, 0.04][mapDepth(k.id)] || 0.04);
    const rho = ds.map((d) => 0.5 - 0.03 - d / 2), tot = ds.reduce((q, d, i) => q + (d + 0.012) / rho[i], 0); let a = Math.PI / 2 + tot / 2;
    ls.forEach((k, i) => { const da = (ds[i] + 0.012) / rho[i]; a -= da / 2; add(k, 'parent', inDisc(k.id, 0.5 + rho[i] * Math.cos(a), 0.5 + rho[i] * Math.sin(a), ds[i] / 2)); a -= da / 2; });
  }
  const out = { slots, deco }; c.lay.set(id, out); return out;
}
function absFrame(id) {
  let f = [0, 0, 1, aspectOf(ROOT())]; const ch = homeChain(id);
  for (let i = 1; i < ch.length; i++) { const s = layout(ch[i - 1]).slots.find((q) => q.id === ch[i] && q.role === 'kid'); if (!s) break; f = [f[0] + s.fr[0] * f[2], f[1] + s.fr[1] * f[2], s.fr[2] * f[2], s.fr[3] * f[2]]; }
  return f;
}
const homeFrame = (id) => { const a = absFrame(E.anchor), f = absFrame(id); return [(f[0] - a[0]) / a[2], (f[1] - a[1]) / a[2], f[2] / a[2], f[3] / a[2]]; };

/* ------------------------------------------------------------------ the camera: anchor moves are exact and invisible */
const E = { anchor: null, cam: null, anim: null, drawn: [], focus: null, focusIt: null, hover: null, dwell: { id: null, t: 0, form: null } };
const region = () => [0, 0, S.W, S.H];
function covers(id, fr, v) {
  const [x, y, w, h] = fr;
  if (isDisc(id)) { const cx = x + w / 2, cy = y + h / 2, r = w / 2; return [[v[0], v[1]], [v[0] + v[2], v[1]], [v[0], v[1] + v[3]], [v[0] + v[2], v[1] + v[3]]].every(([px, py]) => (px - cx) ** 2 + (py - cy) ** 2 <= r * r); }
  return v[0] >= x && v[1] >= y && v[0] + v[2] <= x + w && v[1] + v[3] <= y + h;
}
const camUp = (c, fr) => c && { ...c, x: fr[0] + c.x * fr[2], y: fr[1] + c.y * fr[2], k: c.k / fr[2] };
const camDown = (c, fr) => c && { ...c, x: (c.x - fr[0]) / fr[2], y: (c.y - fr[1]) / fr[2], k: c.k * fr[2] };
function normalize() {
  const Rg = region();
  for (let guard = 0; guard < 60; guard++) {
    const v = [E.cam.x, E.cam.y, Rg[2] / E.cam.k, Rg[3] / E.cam.k], hp = homeParent(E.anchor);
    if (hp && !covers(E.anchor, [0, 0, 1, aspectOf(E.anchor)], v)) {
      const s = layout(hp).slots.find((q) => q.id === E.anchor && q.role === 'kid'); if (!s) break;
      E.cam = camUp(E.cam, s.fr); if (E.anim) { E.anim.from = camUp(E.anim.from, s.fr); E.anim.to = camUp(E.anim.to, s.fr); } E.anchor = hp; continue;
    }
    const s = layout(E.anchor).slots.find((q) => covers(q.id, q.fr, v));
    if (s) { E.cam = camDown(E.cam, s.fr); if (E.anim) { E.anim.from = camDown(E.anim.from, s.fr); E.anim.to = camDown(E.anim.to, s.fr); } E.anchor = s.id; continue; }
    break;
  }
  // the top of the world: Froglet never drifts off screen; zoomed out until it fits, it stays in the middle
  if (E.anchor === ROOT() && !E.anim) { const fr = [0, 0, 1, aspectOf(E.anchor)], fk = fitK(fr); if (E.cam.k <= fk) { const k = Math.max(E.cam.k, fk * 0.75); E.cam = { x: fr[2] / 2 - S.W / 2 / k, y: fr[3] / 2 - (S.H + topInset() * 0.6) / 2 / k, k }; } }
}
FA.seaWithin = () => (E.cam ? Math.max(0, Math.log(E.cam.k / fitK([0, 0, 1, aspectOf(E.anchor)]))) : 0);
const topInset = () => (S.W < 760 ? 120 : 70);
const fitK = (fr) => Math.min(S.W / fr[2], (S.H - topInset()) / fr[3]) * 0.9;
const camFit = (fr) => { const k = fitK(fr); return { x: fr[0] + fr[2] / 2 - S.W / 2 / k, y: fr[1] + fr[3] / 2 - (S.H + topInset() * 0.6) / 2 / k, k }; };
const camCover = (id, fr) => { const k = isDisc(id) ? (Math.hypot(S.W, S.H) / fr[2]) * 1.04 : Math.max(S.W / fr[2], S.H / fr[3]) * 1.04; return { x: fr[0] + fr[2] / 2 - S.W / 2 / k, y: fr[1] + fr[3] / 2 - S.H / 2 / k, k }; };
function fly(to, done) {
  const T = RM ? 1 : Math.min(950, 320 + 150 * Math.abs(Math.log(to.k / E.cam.k)) + 0.35 * Math.hypot((to.x - E.cam.x) * E.cam.k, (to.y - E.cam.y) * E.cam.k));
  E.anim = { from: { ...E.cam }, to, t0: performance.now(), T, done }; FA.wake();
}
function step() { // one smooth zoom about the point that stays still (no swerve), eased; never a rotation
  const a = E.anim; if (!a) return false;
  const t = Math.min(1, (performance.now() - a.t0) / a.T), e = FA.inout(t), hx = S.W / 2, hy = S.H / 2;
  const kA = a.from.k, kB = a.to.k, cA = [a.from.x + hx / kA, a.from.y + hy / kA], cB = [a.to.x + hx / kB, a.to.y + hy / kB]; let k, c;
  if (Math.abs(Math.log(kB / kA)) < 0.03) { k = kA + (kB - kA) * e; c = [cA[0] + (cB[0] - cA[0]) * e, cA[1] + (cB[1] - cA[1]) * e]; }
  else { k = Math.exp(Math.log(kA) + (Math.log(kB) - Math.log(kA)) * e); const p = [0, 1].map((i) => (cA[i] * kA - cB[i] * kB) / (kA - kB)); c = p.map((pi, i) => pi - ((pi - cA[i]) * kA) / k); }
  E.cam = { x: c[0] - hx / k, y: c[1] - hy / k, k };
  if (t >= 1) { E.anim = null; if (a.done) setTimeout(a.done, 0); }
  return true;
}
// go to a node's HOME place: out to the shared ancestor, then in (one continuous zoom when one contains the other)
function goId(id) {
  if (!E.cam) return;
  const v = [E.cam.x, E.cam.y, S.W / E.cam.k, S.H / E.cam.k], fr = homeFrame(id);
  const contains = (a, b) => a[0] <= b[0] && a[1] <= b[1] && a[0] + a[2] >= b[0] + b[2] && a[1] + a[3] >= b[1] + b[3];
  if (contains(v, fr) || contains(fr, v) || (Math.abs(Math.log(fitK(fr) / E.cam.k)) < 0.7 && Math.hypot(fr[0] + fr[2] / 2 - v[0] - v[2] / 2, fr[1] + fr[3] / 2 - v[1] - v[3] / 2) < Math.max(v[2], v[3]))) return fly(camFit(fr));
  const a = homeChain(id), b = homeChain(E.focusIt && E.focusIt.homeLine ? E.focus : E.anchor); let lca = ROOT();
  for (let i = 0; i < Math.min(a.length, b.length) && a[i] === b[i]; i++) lca = a[i];
  fly(camFit(homeFrame(lca)), () => fly(camFit(homeFrame(id))));
}
// Out: the home parent. If the focus was reached through a link, first fill the screen with it (the world quietly
// becomes its home, off screen), then out.
function outOne() {
  const hp = homeParent(E.focus); if (!hp) return;
  if (!E.focusIt || E.focusIt.homeLine || E.focus === E.anchor) return fly(camFit(homeFrame(hp)));
  const f = E.focusIt; fly(camCover(f.id, f.fr0), () => { normalize(); fly(camFit(homeFrame(hp))); });
}
function refit(id) { const c = cache(); c.lay.clear(); c.gs.clear(); c.form.clear(); c.met.clear(); E.anim = null; E.anchor = ROOT(); E.cam = camFit(absFrame(id || ROOT())); }
function begin() { if (!WORLD.recs) buildWorld(); if (!E.cam) { refit(ROOT()); renderBar(); FA.forms.preload(); } }

/* ------------------------------------------------------------------ drawing */
const IMG = new Map();
function pic(path) {
  let im = IMG.get(path); if (im) return im.complete && im.naturalWidth ? im : null;
  im = new Image(); im.decoding = 'async'; im.onload = () => FA.wake(); im.src = /^assets\//.test(path) ? path : FA.picURL(path); IMG.set(path, im); return null;
}
const g = FA.g;
function words(text, x, y, w, h, fs, col, align) {
  if (!text || fs < 8.5 || h < fs * 1.2 || w < 30) return 0;
  g.font = FA.font(fs, 400, true); g.fillStyle = col; g.textAlign = align || 'left'; g.textBaseline = 'top';
  const ws = String(text).replace(/\*\*|`/g, '').split(/\s+/), lh = fs * 1.35, max = Math.floor(h / lh); let line = '', n = 0;
  for (let i = 0; i < ws.length && n < max; i++) { const t = line ? line + ' ' + ws[i] : ws[i]; if (g.measureText(t).width > w && line) { const ax = align === 'center' ? x + w / 2 : x; g.fillText(n === max - 1 ? line.replace(/\W*$/, '') + '…' : line, ax, y + n * lh); n++; line = ws[i]; } else line = t; }
  if (n < max && line) { g.fillText(line, align === 'center' ? x + w / 2 : x, y + n * lh); n++; }
  return n * lh;
}
function name(text, x, y, maxW, fs, col, align) { if (fs < 9) return; g.font = FA.font(fs, 600); g.textAlign = align || 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(FA.fit(text, maxW), x, y); }
function pill(text, x, y, fs, maxW, T) {
  if (fs < 9) return; g.font = FA.font(fs, 600); const t = FA.fit(text, maxW - fs), w = Math.min(maxW, g.measureText(t).width + fs * 0.9);
  g.fillStyle = rgba(T.bg2, 0.78); g.beginPath(); g.roundRect(x - w / 2, y - fs * 0.72, w, fs * 1.44, fs * 0.72); g.fill();
  g.fillStyle = T.tx; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, x, y + 1);
}
function pie(cx, cy, Rr, id, r0) { // the leaves' colours, rolled up
  const cs = roll(id).cols, tot = cs.reduce((q, x) => q + x[1], 0) || 1; let a = -Math.PI / 2;
  for (const [c, k] of cs) { const da = (TAU * k) / tot; g.fillStyle = c; g.beginPath(); if (r0) { g.arc(cx, cy, Rr, a, a + da); g.arc(cx, cy, r0, a + da, a, true); } else { g.moveTo(cx, cy); g.arc(cx, cy, Rr, a, a + da); } g.closePath(); g.fill(); a += da; }
}
function stripe(x, y, w, h, id, vertical) { const cs = roll(id).cols, tot = cs.reduce((q, v) => q + v[1], 0) || 1; let o = 0; for (const [c, k] of cs) { const d = ((vertical ? h : w) * k) / tot; g.fillStyle = c; if (vertical) g.fillRect(x, y + o, w, d + 0.5); else g.fillRect(x + o, y, d + 0.5, h); o += d; } }
function discPic(path, cx, cy, r, alpha) { const im = pic(path); if (!im) return false; g.save(); g.globalAlpha *= alpha ?? 1; g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.clip(); const s = Math.max((2 * r) / im.naturalWidth, (2 * r) / im.naturalHeight) * (im.naturalWidth > 300 ? 1 : 0.86); g.drawImage(im, cx - (im.naturalWidth * s) / 2, cy - (im.naturalHeight * s) / 2, im.naturalWidth * s, im.naturalHeight * s); g.restore(); return true; }
function rectPic(path, x, y, w, h) { const im = pic(path); if (!im) return false; const s = Math.min(w / im.naturalWidth, h / im.naturalHeight); g.drawImage(im, x + (w - im.naturalWidth * s) / 2, y + (h - im.naturalHeight * s) / 2, im.naturalWidth * s, im.naturalHeight * s); return true; }
function mosaic(id, cx, cy, r) { // up to four of the best pictures inside, as a rosette
  const b = roll(id).best; if (!b.length) return false;
  if (b.length === 1 || r < 40) return discPic(b[0], cx, cy, r * 0.9);
  const n = Math.min(4, b.length), rr = r * (n === 2 ? 0.48 : 0.44), d = r - rr - r * 0.06; let any = false;
  for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + (TAU * i) / n + (n === 2 ? Math.PI / 2 : n === 4 ? Math.PI / 4 : 0); any = discPic(b[i], cx + Math.cos(a) * d, cy + Math.sin(a) * d, rr) || any; }
  return any;
}
// a map's root is named as the map (Loops, Fleet, Docs), the world's places by their own names
function label(g) { const [vid, id] = sp(g); if (vid === WV) return (WORLD.recs[id] || {}).n || id; if (isMapRoot(g)) return A.byId[vid].name; return FA.nameOf(vid, id); }
// what a node says about itself (marks.js); a map's root shows its map's glyph, Froglet and a shelf their own
function infoOf(g) {
  const [vid, id] = sp(g);
  if (vid === WV) { const w = WORLD.recs[id] || {}; return { ...FA.marks.info(null, null), glyph: id === 'froglet' ? 'compass' : FA.icon.shelf(w.shelf) }; }
  const o = FA.marks.info(vid, id); return isMapRoot(g) ? { ...o, glyph: FA.icon.map(vid), kicker: '' } : o;
}
function content(id, f, b, open, nm, k0, T) {
  const r = R(id), leaf = !kidsOf(id).length, { sx, sy, sw, sh, cx, cy, br } = b, size = Math.min(sw, sh), col = colourOf(id), light = T.light;
  // what the node says about itself on the tree: its glyph, kicker, status, step, holes, drivers, elements (marks.js)
  const M = FA.marks, o = infoOf(id), I = FA.icon;
  const rimC = k0.portal ? T.a2 : rgba(col, 0.7);
  const rim = () => { g.strokeStyle = rimC; g.lineWidth = k0.portal ? 2 : 1; g.setLineDash(k0.portal ? [5, 4] : []); g.stroke(); g.setLineDash([]); };
  const text = textOf(r), own = ownPics(r), ink = T.tx, soft = T.tx2;
  if (f === 'grid') { // words first: a frosted card, its colours as a strip, what it is, its name, then as much of its text as fits
    g.fillStyle = rgba(light ? '#ffffff' : T.bg2, leaf ? 0.82 : 0.55); g.beginPath(); g.roundRect(sx, sy, sw, sh, Math.min(8, size / 10)); g.fill();
    if (!open) { g.fillStyle = rgba(col, light ? 0.16 : 0.2); g.fill(); } if (size > 4) rim();
    if (open) {
      stripe(sx + 6, sy + 3, sw - 12, Math.max(1.5, sw * 0.008), id); const hd = sw * G_HEAD, fs = Math.min(18, hd * 0.5), gz = fs >= 9 ? fs * 1.2 : 0;
      if (gz) I.draw(g, o.glyph, sx + 12 + gz / 2, sy + hd / 2 + 2, gz, ink);
      let right = 0;
      if (fs >= 11 && (o.kicker || o.st)) { // what it is and its state, at the right of the header
        const t = [String(o.kicker || '').toUpperCase(), M.stWord(o)].filter(Boolean).join('  ·  ');
        g.save(); g.font = FA.font(fs * 0.62, 600); if (g.letterSpacing !== undefined) g.letterSpacing = (fs * 0.08).toFixed(1) + 'px';
        right = Math.min(sw * 0.4, g.measureText(t).width + 16); g.fillStyle = o.stCol ? rgba(o.stCol, 0.95) : soft; g.textAlign = 'right'; g.textBaseline = 'middle'; g.fillText(FA.fit(t, sw * 0.4), sx + sw - 12, sy + hd / 2 + 2); g.restore();
      }
      name(nm, sx + 12 + (gz ? gz + 8 : 0), sy + hd / 2 + 2, sw - 24 - (gz ? gz + 8 : 0) - right, fs, ink, 'left');
      const gs = gridShape(id);
      if (gs.py != null) { const by = sy + gs.py * sw; g.fillStyle = rgba(T.bg, 0.5); g.beginPath(); g.roundRect(sx + 4, by, sw - 8, sy + sh - by - 4, 6); g.fill();
        const lf = Math.min(13, sw * G_LAB * 0.55); if (lf >= 8.5) { I.draw(g, 'portal', sx + 10 + lf / 2, by + (sw * G_LAB) / 2 + 1, lf, soft); g.font = FA.font(lf, 600, true); g.fillStyle = soft; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('Also in', sx + 16 + lf, by + (sw * G_LAB) / 2 + 1); } }
      return;
    }
    g.save(); g.beginPath(); g.roundRect(sx, sy, sw, sh, Math.min(8, size / 10)); g.clip(); stripe(sx, sy, Math.max(2, Math.min(10, sw * 0.035)), sh, id, true); g.restore();
    if (o.stCol && size > 10) { g.strokeStyle = rgba(o.stCol, 0.9); g.lineWidth = 1.4; g.setLineDash(o.open ? [4, 3] : []); g.beginPath(); g.roundRect(sx + 0.5, sy + 0.5, sw - 1, sh - 1, Math.min(8, size / 10)); g.stroke(); g.setLineDash([]); }
    if (sw < 26) return;
    const st = Math.max(2, Math.min(10, sw * 0.035)), pic0 = o.crest || own[0], thumb = pic0 && sh > 34 ? Math.min(sh - 8, sw * 0.28) : 0;
    const fs = Math.min(18, sh / 4.2, (sw - thumb) / Math.max(5, nm.length * 0.62));
    if (thumb) rectPic(pic0, sx + sw - thumb - 4, sy + 4, thumb, sh - 8);
    const x0 = sx + st + 6, w0 = sw - st - 12 - thumb, kick = fs >= 9 && sh > fs * 3.4;
    let y = sy + fs * 0.95, xn = x0;
    if (kick) { // a line over the name: its glyph, what it is, its state
      const kf = Math.max(8.5, fs * 0.6); I.draw(g, o.glyph, x0 + kf * 0.6, y - fs * 0.12, kf * 1.25, soft);
      const t = String(o.kicker || '').toUpperCase(); g.save(); g.font = FA.font(kf, 600); if (g.letterSpacing !== undefined) g.letterSpacing = (kf * 0.14).toFixed(1) + 'px';
      g.fillStyle = soft; g.textAlign = 'left'; g.textBaseline = 'middle'; const tw = t ? g.measureText(t).width : 0; if (t) g.fillText(FA.fit(t, w0 * 0.6), x0 + kf * 1.6, y - fs * 0.1);
      const sw2 = M.stWord(o); if (sw2 && o.stCol) { const sx2 = x0 + kf * 1.6 + Math.min(tw, w0 * 0.6) + kf * 0.9; g.fillStyle = o.stCol; g.beginPath(); g.arc(sx2, y - fs * 0.1, kf * 0.28, 0, TAU); g.fill(); g.fillText(FA.fit(sw2.toUpperCase(), Math.max(0, x0 + w0 - sx2 - kf)), sx2 + kf * 0.6, y - fs * 0.1); }
      g.restore(); y += fs * 1.15;
    } else if (fs >= 9) { I.draw(g, o.glyph, x0 + fs * 0.55, y, fs * 1.05, soft); xn = x0 + fs * 1.4; }
    name(nm, xn, y, x0 + w0 - xn, fs, ink, 'left');
    const foot = (o.chain.length || o.dv.length) && sh > fs * 5 ? Math.max(10, fs * 0.8) : 0;
    // the words, then, on a card with room, the record's facts (what the classic page's right bar held)
    const wfs = Math.min(14, Math.max(8.5, fs * 0.62)), body = sh - (y - sy) - fs * 1.25 - (foot ? foot * 1.6 : 0), hasF = r && r.f && r.f.length && body > wfs * 8 && w0 > 200;
    const used = words(r && r.hl && !leaf ? r.hl : text, x0, y + fs * 0.85, w0, hasF ? Math.max(wfs * 4, body * 0.35) : body, wfs, soft);
    if (hasF) M.facts(r, x0, y + fs * 0.85 + used + wfs * 0.9, w0, body - used - wfs * 0.9, wfs, T);
    if (foot) { const list = o.chain.length ? o.chain : o.dv, n = list.length, wrow = n * foot + (n - 1) * foot * 0.5; M.row(list, x0 + wrow / 2, sy + sh - foot, foot, T, !!o.chain.length); }
    return;
  }
  if (f !== 'branch') { // circles and the toolkit: the picture first; words only when big and nothing deeper is drawn
    if (open) {
      g.fillStyle = rgba(col, light ? 0.08 : 0.1); g.beginPath(); g.arc(cx, cy, br, 0, TAU); g.fill();
      pie(cx, cy, br, id, br * (1 - Math.max(0.012, 3 / br))); g.beginPath(); g.arc(cx, cy, br, 0, TAU); if (size > 4) rim();
      M.rim(cx, cy, br, o, k0.portal, T);
      const ph = r && r.loop && Array.isArray(r.loop.ph) ? r.loop.ph : null;
      if (ph) M.track(ph, cx, cy, br, T, col);
      if (br > 90) { // its crest on the upper left, inside the rim: its own art, or its glyph
        const cr = Math.min(br * 0.075, 30), qx = cx - br * (ph ? 0.56 : 0.66), qy = cy - br * (ph ? 0.56 : 0.66);
        g.fillStyle = rgba(T.bg2, 0.55); g.beginPath(); g.arc(qx, qy, cr + 3, 0, TAU); g.fill(); g.strokeStyle = rgba(col, 0.7); g.lineWidth = 1; g.stroke();
        if (!(o.crest && discPic(o.crest, qx, qy, cr))) I.draw(g, o.glyph, qx, qy, cr * 1.15, ink);
      }
      if (size > 100) { const fs = clamp(size * 0.045, 10, 22), ny = ph ? cy - br * 0.79 : sy + size * 0.075; name(nm.toUpperCase(), cx, ny, ph ? br * 0.62 : size * 0.56, fs, ink); M.header(o, cx, ny + fs * 1.05, Math.max(8.5, fs * 0.48), ph ? br * 0.9 : br * 1.2, T); if (o.dv.length && br > 200) M.row(o.dv, cx, ny + fs * 2.05, Math.min(16, fs * 0.75), T); }
      else M.badges(o, cx, cy, br, T);
      return;
    }
    M.orb(cx, cy, br, col, T, leaf);
    const big = br > 70, hasPic = leaf ? (own[0] ? discPic(own[0], cx, cy - (big ? br * 0.28 : 0), br * (big ? 0.5 : 0.86)) : false) : mosaic(id, cx, cy, br);
    if (!hasPic && !leaf) { g.save(); g.globalAlpha *= 0.55; pie(cx, cy, br, id); g.restore(); M.orb(cx, cy, br * 0.72, col, T, true); }
    // no art of its own: its glyph says what it is
    if (!hasPic && br > 7) I.draw(g, o.glyph, cx, cy - (big ? br * 0.3 : br > 24 && size > 30 ? br * 0.22 : 0), big ? br * 0.42 : br > 24 ? br * 0.62 : br * 1.1, rgba(ink, 0.92));
    g.beginPath(); g.arc(cx, cy, br, 0, TAU); if (size > 4) rim();
    M.rim(cx, cy, br, o, k0.portal, T);
    const pf = Math.min(20, size / 6), py = leaf && big ? cy + br * (hasPic ? 0.32 : 0.1) : cy + (hasPic && !leaf ? br * 0.62 : br > 24 ? br * 0.3 : 0);
    if (size > 30) { pill(nm, cx, py, pf, size * 0.86, T); if (br > 46 && !(leaf && hasPic)) kicker(o, cx, py - pf * 1.25, Math.max(8.5, pf * 0.5), br * 1.2, T); }
    if (!leaf && br > 55 && (r && r.hl || roll(id).n > 1)) { const hl = (r && r.hl) || `${kidsOf(id).length} inside`; g.font = FA.font(Math.min(13, br * 0.11), 500, true); g.fillStyle = soft; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(FA.fit(hl, br * 1.5), cx, py + pf * 1.25); }
    if (leaf && big) words(r && r.hl ? r.hl : text, cx - br * 0.62, cy + br * (hasPic ? 0.46 : 0.28), br * 1.24, br * (hasPic ? 0.3 : 0.4), Math.min(13, br * 0.085), ink, 'center');
    if (br > 40) { const list = o.chain.length ? o.chain : o.dv, sz = clamp(br * 0.13, 9, 16); if (list.length) M.row(list, cx, cy + br * 0.8 - sz * 0.5, sz, T, !!o.chain.length); }
    M.badges(o, cx, cy, br, T);
    return;
  }
  // branch: the body mixes both in proportion to what the node holds: pictures and colours on a ring, words inside
  const ps = picShare(id), ring = br * (0.1 + 0.35 * ps);
  M.orb(cx, cy, br, col, T, leaf);
  if (!leaf) { g.save(); g.globalAlpha *= 0.7; pie(cx, cy, br, id, br - ring); g.restore(); g.fillStyle = light ? mix(col, '#ffffff', 0.82) : mix(col, T.bg2, 0.7); g.beginPath(); g.arc(cx, cy, br - ring, 0, TAU); g.fill(); }
  g.beginPath(); g.arc(cx, cy, br, 0, TAU); if (br > 2) rim();
  M.rim(cx, cy, br, o, k0.portal, T);
  const inner = leaf ? br * 0.86 : br - ring; if (inner < 9) return;
  const bp = own[0] || (!leaf && roll(id).best[0]);
  const drew = bp && inner > 22 && discPic(bp, cx, cy - (inner > 50 ? inner * 0.45 : 0), inner * (inner > 50 ? 0.3 : 0.6), inner > 50 ? 1 : 0.55);
  if (!drew && inner > 14) I.draw(g, o.glyph, cx, cy - (inner > 50 ? inner * 0.45 : inner * 0.3), inner > 50 ? inner * 0.42 : inner * 0.5, rgba(ink, 0.85));
  const fs = Math.min(26, inner * (inner > 50 ? 0.2 : 0.4)); name(nm, cx, cy - (inner > 50 ? inner * 0.06 : inner * -0.25), inner * 1.8, fs, ink);
  if (inner > 50) { kicker(o, cx, cy - inner * 0.06 - fs * 0.95, Math.max(8.5, fs * 0.45), inner * 1.2, T); const w = inner * 1.35; words(r && r.hl && !leaf ? r.hl : text, cx - w / 2, cy + inner * 0.1, w, inner * 0.5, Math.min(14, Math.max(9, inner * 0.08)), soft, 'center'); }
  if (inner > 60) { const list = o.chain.length ? o.chain : o.dv; if (list.length) M.row(list, cx, cy + inner * 0.72, clamp(inner * 0.1, 9, 15), T, !!o.chain.length); }
  M.badges(o, cx, cy, br, T);
}
const kicker = (o, x, y, px, maxW, T) => FA.marks.kicker(o, x, y, px, maxW, T);
function decorate(d, fr, toS, T) { // the toolkit's own marks: an axis, a winding path, a ring
  if (!d) return; const [x, y, w] = toS(fr); g.save(); g.strokeStyle = rgba(T.tx2, 0.45); g.lineWidth = Math.max(1, Math.min(3, w / 400));
  if (d.kind === 'timeline') { g.beginPath(); g.moveTo(x + d.x0 * w, y + d.y * w); g.lineTo(x + d.x1 * w, y + d.y * w); g.stroke(); }
  if (d.kind === 'spiral' && d.pts.length > 1) { g.setLineDash([3, 5]); g.beginPath(); d.pts.forEach(([px, py], i) => (i ? g.lineTo : g.moveTo).call(g, x + px * w, y + py * w)); g.stroke(); }
  if (d.kind === 'orbit') { g.setLineDash(d.steps ? [] : [2, 6]); g.beginPath(); g.arc(x + w / 2, y + w / 2, d.rho * w, 0, TAU); g.stroke(); }
  g.restore();
}
function render(T) {
  const k = E.cam.k, toS = (fr) => [(fr[0] - E.cam.x) * k, (fr[1] - E.cam.y) * k, fr[2] * k, fr[3] * k];
  const above = new Set(homeChain(E.anchor)), lo = K.reveal * 0.5; let count = 0;
  const rec = (k0, fr, depth, pth, homeLine, grounded) => {
    const id = k0.id, [sx, sy, sw, sh] = toS(fr), size = Math.min(sw, sh);
    if (size < 1.2 || sx > S.W || sy > S.H || sx + sw < 0 || sy + sh < 0 || count > 5000) return;
    count++;
    if (size >= K.load && !loaded(vidOf(id))) want(vidOf(id)); // come close to a map and it loads
    const f = formOf(id), disc = f !== 'grid', loop = k0.portal && (pth.includes(id) || above.has(id)), L = layout(id);
    const cx = sx + sw / 2, cy = sy + sh / 2, br = f === 'branch' && L.slots.length ? ((sw / 2) * K.body) / 100 : sw / 2;
    // a branch node paints its own ground and the rim of its world, so what shows behind it never depends on where it is
    if (f === 'branch' && sw > 6 && !grounded) { g.fillStyle = rgba(T.bg2, 0.55); g.beginPath(); g.arc(cx, cy, sw / 2, 0, TAU); g.fill(); }
    if (f === 'branch' && sw > 14 && L.slots.length) { g.strokeStyle = rgba(T.tx2, 0.25); g.lineWidth = 1; g.beginPath(); g.arc(cx, cy, sw / 2 - 0.5, 0, TAU); g.stroke(); }
    const it = { id, loop, portal: k0.portal, role: k0.role, kind: disc ? 'disc' : 'rect', sx, sy, sw, sh, cx, cy, br, fr0: fr, pth, homeLine, depth, f };
    E.drawn.push(it);
    const open = size >= lo && L.slots.length > 0, fade = clamp((size - lo) / lo, 0, 1);
    const nm = label(id) + (k0.portal ? ' ↗' : '') + (loop ? ' ↺' : '');
    content(id, f, { sx, sy, sw, sh, cx, cy, br }, open, nm, k0, T);
    if (!open || fade <= 0) return;
    g.save(); g.globalAlpha *= fade;
    decorate(L.deco, fr, toS, T);
    const p2 = pth.concat(id), kids = L.slots.map((s) => [s, [fr[0] + s.fr[0] * fr[2], fr[1] + s.fr[1] * fr[2], s.fr[2] * fr[2], s.fr[3] * fr[2]]]);
    const ground = (q) => formOf(q.id) === 'branch';
    for (const [s, cf] of kids) if (ground(s)) { const [qx, qy, qw] = toS(cf); if (qw > 6) { g.fillStyle = rgba(T.bg2, 0.55); g.beginPath(); g.arc(qx + qw / 2, qy + qw / 2, qw / 2, 0, TAU); g.fill(); } }
    if (f === 'branch') for (const [s, cf] of kids) if (s.role === 'kid') stem(s, cf, cx, cy, br, toS, T);
    for (const [s, cf] of kids) rec(s, cf, depth + 1, p2, homeLine && s.role === 'kid' && !s.portal, ground(s));
    g.restore();
  };
  rec({ id: E.anchor, portal: false, role: 'kid' }, [0, 0, 1, aspectOf(E.anchor)], 0, [], true, false);
}
function stem(s, cf, cx, cy, br, toS, T) { // from the parent's body to the child's rim, along the line between centres
  const [sx, sy, sw, sh] = toS(cf), ccx = sx + sw / 2, ccy = sy + sh / 2, a = Math.atan2(ccy - cy, ccx - cx);
  const end = isDisc(s.id) ? [ccx - Math.cos(a) * sw / 2, ccy - Math.sin(a) * sw / 2] : edge(cx, cy, [sx, sy, sw, sh]);
  g.strokeStyle = rgba(T.tx2, 0.5); g.lineCap = 'round'; g.lineWidth = Math.max(0.6, Math.min(5, sw * 0.02));
  g.beginPath(); g.moveTo(cx + Math.cos(a) * br, cy + Math.sin(a) * br); g.lineTo(end[0], end[1]); g.stroke();
}
function edge(fx, fy, b) { const cx = b[0] + b[2] / 2, cy = b[1] + b[3] / 2, a = Math.atan2(fy - cy, fx - cx), tx = Math.abs(Math.cos(a)) > 1e-9 ? b[2] / 2 / Math.abs(Math.cos(a)) : 1e9, ty = Math.abs(Math.sin(a)) > 1e-9 ? b[3] / 2 / Math.abs(Math.sin(a)) : 1e9, d = Math.min(tx, ty); return [cx + Math.cos(a) * d, cy + Math.sin(a) * d]; }
function pickFocus() {
  const cx = S.W / 2, cy = S.H / 2 + topInset() * 0.3, min = Math.min(S.W, S.H); let best = null;
  for (const d of E.drawn) { const inside = d.kind === 'disc' ? Math.hypot(cx - d.cx, cy - d.cy) <= d.sw / 2 : cx >= d.sx && cy >= d.sy && cx <= d.sx + d.sw && cy <= d.sy + d.sh;
    if (inside && Math.min(d.sw, d.sh) >= min * 0.42 && (!best || d.sw < best.sw)) best = d; }
  const nf = best ? best.id : E.anchor;
  if (nf !== E.focus || E.dwell.form !== S.mode) { // a node held for K.dwell in Circles, Grid or Branches is a small vote for that form
    const now = performance.now(), d = E.dwell;
    if (d.id && d.form && d.form !== 'dynamic' && now - d.t > K.dwell) vote(d.id, d.form, K.use);
    E.dwell = { id: nf, t: now, form: S.mode };
  }
  E.focusIt = best; E.focus = nf;
  if (!E.anim) tellPlace(nf);
}
// Where you are, told to the shell (core.js): the world's places above you, the map you are in and your path inside it.
let placeVid;
function tellPlace(g) {
  const ch = homeChain(g), i = ch.findIndex((q) => !isWorld(q)), vid = i < 0 ? null : vidOf(ch[i]);
  const world = (i < 0 ? ch : ch.slice(0, i)).map(idOf), path = i < 0 ? [] : ch.slice(i).filter((q) => vidOf(q) === vid).map(idOf);
  FA.setPlace({ world, vid, path });
  if (vid !== placeVid) { placeVid = vid; renderBar(); }
  if (isWorld(g) && g !== ROOT()) for (const k of kidsOf(g)) want(vidOf(k)); // in a shelf, all its maps come in
}
// the card for a node anywhere in the world
function selectKey(g) {
  const [vid, id] = sp(g);
  if (vid === WV) return FA.selectWorld(id);
  const go = () => FA.select(id, homeChain(g).filter((q) => vidOf(q) === vid).map(idOf), vid);
  if (A.recs[vid]) go(); else { want(vid); FA.loadView(vid).then(go, () => {}); }
}
function hitAt(px, py) { for (let i = E.drawn.length - 1; i >= 0; i--) { const d = E.drawn[i]; if (d.sw < 6) continue; if (d.kind === 'disc' ? Math.hypot(px - d.cx, py - d.cy) <= Math.max(6, d.br) : px >= d.sx && py >= d.sy && px <= d.sx + d.sw && py <= d.sy + d.sh) return d; } return null; }

/* ------------------------------------------------------------------ the four modes */
function frame(gg, t, dt) {
  const T = FA.T(), moving = step();
  if (!E.cam) begin();
  normalize(); E.drawn = []; render(T); pickFocus();
  const h = E.hover && E.drawn.find((q) => q.id === E.hover.id && Math.abs(q.cx - E.hover.cx) < 2 && Math.abs(q.cy - E.hover.cy) < 2);
  if (h && h.sw < Math.max(S.W, S.H)) { gg.strokeStyle = T.a1; gg.lineWidth = 2.5; gg.beginPath(); if (h.kind === 'disc') gg.arc(h.cx, h.cy, h.br + 3, 0, TAU); else gg.roundRect(h.sx - 2, h.sy - 2, h.sw + 4, h.sh + 4, 8); gg.stroke(); }
  const selG = S.sel && S.selVid ? gk(S.selVid, S.sel) : S.selWorld ? gk(WV, S.selWorld) : null;
  const sel = selG && E.drawn.find((q) => q.id === selG && q.sw < Math.max(S.W, S.H) * 0.9);
  if (sel) { gg.strokeStyle = T.cta; gg.lineWidth = 2; gg.setLineDash([6, 4]); gg.beginPath(); if (sel.kind === 'disc') gg.arc(sel.cx, sel.cy, sel.br + 6, 0, TAU); else gg.roundRect(sel.sx - 5, sel.sy - 5, sel.sw + 10, sel.sh + 10, 10); gg.stroke(); gg.setLineDash([]); }
  return moving;
}
const MODE = {
  enter() { fresh(); if (!E.cam) return; refit(E.focus || ROOT()); renderBar(); },
  leave() { const d = E.dwell; if (d.id && d.form && d.form !== 'dynamic' && performance.now() - d.t > K.dwell) vote(d.id, d.form, K.use); E.dwell = { id: null, t: 0, form: null }; },
  // the shell's one way to go somewhere: a path inside a map (core.js openView, the card, the trail), flown to through
  // the one world from wherever you are
  go(path, vid) { vid = vid || S.vid; if (!vid || !path || !path.length) return; begin(); goId(gk(vid, path[path.length - 1])); },
  goWorld(id) { begin(); goId(gk(WV, id)); },
  up() { begin(); outOne(); },
  frame,
  wheel(dy, x, y) { if (!E.cam) return; E.anim = null; const f = Math.exp(-dy * 0.0018), wx = E.cam.x + x / E.cam.k, wy = E.cam.y + y / E.cam.k; E.cam.k *= f; E.cam.x = wx - x / E.cam.k; E.cam.y = wy - y / E.cam.k; },
  drag(dx, dy) { if (!E.cam) return; E.anim = null; E.cam.x -= dx / E.cam.k; E.cam.y -= dy / E.cam.k; },
  hover(x, y) { const h = hitAt(x, y); E.hover = h; return h ? { id: h.id, key: h.id + '@' + Math.round(h.cx) + ',' + Math.round(h.cy) } : null; },
  click(x, y) {
    const h = hitAt(x, y); if (!h) return;
    selectKey(h.id);
    fly(camFit(h.fr0)); // a portal too: zoom into this appearance (a loop unravels); Esc then goes to its home
  },
  key(e) {
    const selG = S.sel && S.selVid ? gk(S.selVid, S.sel) : S.selWorld ? gk(WV, S.selWorld) : null;
    if (e.key === 'Escape' && !(selG && selG !== E.focus && !document.querySelector('#card').classList.contains('off'))) { outOne(); return true; }
    if (e.key === '+' || e.key === '=') { MODE.wheel(-180, S.W / 2, S.H / 2); FA.wake(); return true; }
    if (e.key === '-') { MODE.wheel(180, S.W / 2, S.H / 2); FA.wake(); return true; }
    if ((e.key === 'ArrowLeft' || e.key === 'ArrowRight') && homeParent(E.focus)) { const s = kidsOf(homeParent(E.focus)), i = s.indexOf(E.focus), j = (i + (e.key === 'ArrowLeft' ? -1 : 1) + s.length) % s.length; goId(s[j]); selectKey(s[j]); return true; }
    if (e.key === 'ArrowUp' && kidsOf(E.focus).length) { const k = kidsOf(E.focus)[0]; goId(k); return true; }
    if (e.key === 'ArrowDown') { outOne(); return true; }
    return false;
  },
};
const HINT = {
  circles: 'Circles: meaning and pictures. Size shows the measure you pick.',
  grid: 'Grid: a rigid table of text cards. Other parents sit in each card’s “Also in” band.',
  branch: 'Branches: children over the top, other parents round the bottom. Follow a link and loops unravel.',
  dynamic: 'Dynamic: each node takes the form that reads best, and learns from how the team uses it.',
};
FA.mode({ id: 'dynamic', name: 'Dynamic', blurb: 'Each node takes the form that suits it', hint: HINT.dynamic, ...MODE });
FA.mode({ id: 'circles', name: 'Circles', blurb: 'Meaning and pictures, sized by a measure', hint: HINT.circles, ...MODE });
FA.mode({ id: 'grid', name: 'Grid', blurb: 'A rigid table of text cards', hint: HINT.grid, ...MODE });
FA.mode({ id: 'branch', name: 'Branches', blurb: 'Big graphs with many links and loops', hint: HINT.branch, ...MODE });

/* ------------------------------------------------------------------ the bar: the view, and what sizes the circles */
const VIEWS = [['dynamic', 'Dynamic'], ['circles', 'Circles'], ['grid', 'Grid'], ['branch', 'Branches']];
function renderBar() {
  const bar = document.querySelector('#forms'); if (!bar) return;
  const ms = metricsFor(S.vid), mk = S.vid && A.recs[S.vid] ? metricKey(S.vid) : P.metric;
  bar.innerHTML = `<div class="seg" role="group" aria-label="View">${VIEWS.map(([v, l]) => `<button type="button" data-f="${v}" aria-pressed="${S.mode === v}" title="${FA.esc(HINT[v])}">${FA.icon.svg(v === 'branch' ? 'branches' : v)}<span>${l}</span></button>`).join('')}</div>`
    + `<label class="sizeby"><span class="cap">Size by</span><select id="sizeby" aria-label="Size by">${ms.map(([v, l, d]) => `<option value="${FA.esc(v)}" title="${FA.esc(d)}" ${v === mk ? 'selected' : ''}>${FA.esc(l)}</option>`).join('')}</select></label>`;
}
document.addEventListener('click', (e) => {
  const b = e.target.closest && e.target.closest('#forms [data-f]'); if (!b) return;
  FA.setMode(b.dataset.f); renderBar(); FA.audio && FA.audio.sfx('click');
});
document.addEventListener('change', (e) => {
  if (!e.target || e.target.id !== 'sizeby') return;
  P.metric = e.target.value; saveP(); const id = E.focus; refit(id); renderBar(); FA.wake();
});

/* ------------------------------------------------------------------ the card: why Dynamic chose this form, and teach it */
FA.onCardForms = (vid, lid) => {
  const id = gk(vid, lid);
  const box = document.querySelector('#cardbody'); if (!box || !A.recs[vid]) return;
  const old = box.querySelector('.formsbox'); if (old) old.remove();
  if (S.mode !== 'dynamic' || isGroupG(id) && !kidsOf(id).length) return;
  const sc = scores(id), f = formOf(id), rows = Object.entries(sc).sort((a, b) => b[1].total - a[1].total);
  const el = document.createElement('details'); el.className = 'more formsbox';
  el.innerHTML = `<summary class="cap">Shown as ${FA.esc(FORM_NAME[f] || f)}</summary><p>Dynamic picks the form that reads best for a node like this (${FA.esc(situation(id).split('|').slice(1).join(', '))}), and learns from how the team uses the atlas.</p>`
    + `<dl>${rows.map(([k, v]) => `<dt>${FA.esc(FORM_NAME[k] || k)}</dt><dd>${v.base.toFixed(2)}${v.learned ? ` + ${v.learned.toFixed(2)} learned` : ''}</dd>`).join('')}</dl>`
    + `<p class="cap">Reads best as</p><div class="chips">${[...FORMS, ...TOOLKIT.filter(([k]) => sc[k])].map(([k, l]) => `<button type="button" data-teach="${k}" aria-pressed="${k === f}">${l}</button>`).join('')}</div>`;
  el.addEventListener('click', (e) => { const b = e.target.closest('[data-teach]'); if (!b) return; vote(id, b.dataset.teach, K.teach); FA.toast('Thanks. Dynamic will show nodes like this as ' + (FORM_NAME[b.dataset.teach] || b.dataset.teach) + ' more often.'); refit(E.focus); FA.wake(); FA.onCardForms(vid, lid); });
  box.appendChild(el);
};
// Once you have landed, the smaller maps come in quietly one at a time, so the world around you fills in; the big ones
// (Docs, People, Time, Figma ...) load when you come close to them.
let preT = 0;
function preload() {
  clearTimeout(preT);
  const next = A.views.filter((v) => !A.recs[v.id] && !WANT.has(v.id) && (v.count || 0) <= 1700).sort((a, b) => (a.count || 0) - (b.count || 0))[0];
  if (next) { want(next.id); preT = setTimeout(preload, 700); }
}
FA.forms.preload = () => { clearTimeout(preT); preT = setTimeout(preload, 2500); };
addEventListener('pagehide', () => { MODE.leave(); push(); });
pull();
})();
