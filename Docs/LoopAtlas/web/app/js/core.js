/* THE FROGLET ATLAS WEBSITE: the shared world (web/WEBSITE.md).
   Data (the same views/ files the atlas page reads), the tree each map's records make, one circle layout every view
   draws from, the camera the Depth and Relief views share, and the shell: rail, trail, search, card, themes, first
   run. A view registers with FA.mode({ id, name, icon, hint, enter, frame, wheel, drag, click, hover, go, key }).
   The views people pick are the four in forms.js (Dynamic, Circles, Grid, Branches; web/FORMS.md). */
(() => {
'use strict';
const FA = (window.FA = {});
const BASE = document.querySelector('meta[name=atlas-base]').content || '';
const TAU = Math.PI * 2, RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const md = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\n+/g, '<br>');
const store = { get(k, d) { try { const v = localStorage.getItem('fa2.' + k); return v === null ? d : JSON.parse(v); } catch (_) { return d; } }, set(k, v) { try { localStorage.setItem('fa2.' + k, JSON.stringify(v)); } catch (_) {} } };
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const ease = (x) => 1 - (1 - clamp(x, 0, 1)) ** 3;
const inout = (x) => { x = clamp(x, 0, 1); return x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
Object.assign(FA, { BASE, TAU, RM, $, esc, md, store, clamp, ease, inout });
FA.picURL = (p) => BASE + p; // where a record's picture is fetched from (the claude.ai preview packs them)

/* ------------------------------------------------------------------ themes: the froglet.games HyperSea set */
const THEMES = {
  photic: { name: 'Photic', bg: '#00041F', bg2: '#00010A', tx: '#E6E9FF', tx2: '#A2A8D4', a1: '#00D4FF', a2: '#C04BFF', a3: '#FFAE00', cta: '#99FF80', light: false },
  nocturne: { name: 'Nocturne', bg: '#070A1C', bg2: '#02030B', tx: '#ECEFFF', tx2: '#A9B1DA', a1: '#4BD5D4', a2: '#DF5CE4', a3: '#ECBD44', cta: '#B4E232', light: false },
  octopus: { name: 'Octopus', bg: '#030E14', bg2: '#010608', tx: '#FBF1DA', tx2: '#D3C29A', a1: '#4990F9', a2: '#B049E5', a3: '#F9D373', cta: '#9FD648', light: false },
  nacre: { name: 'Nacre', bg: '#F6F1F4', bg2: '#ECE3EC', tx: '#241B33', tx2: '#5A4E6E', a1: '#127A74', a2: '#9333C2', a3: '#8A6516', cta: '#3E7A1C', light: true },
};
let theme = THEMES[store.get('theme', 'photic')] ? store.get('theme', 'photic') : 'photic';
FA.T = () => THEMES[theme];
const rgbOf = (h) => { const n = parseInt(String(h).slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; };
const rgba = (h, a) => { const c = rgbOf(h); return `rgba(${c[0]},${c[1]},${c[2]},${clamp(a, 0, 1)})`; };
const mix = (a, b, k) => { const x = rgbOf(a), y = rgbOf(b); return '#' + x.map((v, i) => Math.round(v * (1 - k) + y[i] * k).toString(16).padStart(2, '0')).join(''); };
Object.assign(FA, { rgba, mix, rgbOf });
function setTheme(k) {
  theme = k; store.set('theme', k);
  document.documentElement.className = 'th-' + k;
  document.querySelectorAll('#themes button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.k === k));
  wake();
}

/* ------------------------------------------------------------------ data */
const A = { atlas: null, views: [], byId: {}, recs: {}, loading: {}, find: null, kc: {}, w: {}, lay: {}, groups: {} };
FA.A = A;
/* The claude.ai preview has no server, so who you are is picked there ("See it as", studio.js; Shombith, 2026-12-13:
   "I wanna see how it looks with different roles"). A Guest then reads the guest-safe copy (_guest/), exactly what the
   website's server hands a Guest. On the website this is always null and the server decides. */
const PV_ROLE = BASE ? null : (new URLSearchParams(location.hash.slice(1)).get('as') || store.get('pvRole', 'initiate'));
FA.previewRole = PV_ROLE;
const VROOT = PV_ROLE === 'guest' ? 'guest/' : ''; // the build's _guest/ copy, carried as guest/ (claude.ai keeps _ names for itself)
const vpath = (p) => (p.startsWith('views/') ? VROOT : '') + p;
async function getJSON(p) { const r = await fetch(BASE + vpath(p)); if (!r.ok) throw new Error(p + ' ' + r.status); return r.json(); }
async function loadView(vid) {
  if (A.recs[vid]) return A.recs[vid];
  if (!A.loading[vid]) A.loading[vid] = (async () => {
    const v = A.byId[vid];
    const recs = await getJSON(typeof v.vj.records === 'string' ? v.vj.records : `views/${vid}/records.json`);
    for (const [id, r] of Object.entries(recs)) if (r && r.p && recs[r.p] && r.p !== id) (recs[r.p]._k ||= []).push(id);
    A.recs[vid] = recs; FA.onLoaded && FA.onLoaded(vid); return recs; // the one world takes it in (forms.js)
  })();
  return A.loading[vid];
}
const isGroup = (id) => typeof id === 'string' && id.charCodeAt(0) === 1;
function rec(vid, id) { return isGroup(id) ? A.groups[vid] && A.groups[vid].get(id) : A.recs[vid] && A.recs[vid][id]; }
function kindLabel(vid, k, plural) {
  const v = A.byId[vid], kk = v && v.vj.kinds && v.vj.kinds[k];
  const s = (kk && kk.label) || (k ? k[0].toUpperCase() + k.slice(1) : 'Thing');
  return plural && !/s$/.test(s) ? s + 's' : s;
}
function rawKids(vid, id) {
  const R = A.recs[vid], r = R[id]; if (!r) return [];
  const seen = new Set(), out = [];
  for (const k of [...(r.c || []), ...(r._k || [])]) if (k !== id && R[k] && !seen.has(k)) { seen.add(k); out.push(k); }
  return out;
}
const MAXK = 48;
function grouped(vid, id, ks) { // more than MAXK children: one circle per kind, then alphabetical runs
  if (ks.length <= MAXK) return ks;
  const R = A.recs[vid], G = (A.groups[vid] ||= new Map()), name = R[id] ? R[id].n : '';
  const byKind = new Map();
  for (const k of ks) { const kk = R[k].k || 'thing'; if (!byKind.has(kk)) byKind.set(kk, []); byKind.get(kk).push(k); }
  const buckets = byKind.size > 1 && byKind.size <= 14 ? [...byKind].map(([kk, m]) => [kindLabel(vid, kk, true), m, kk]) : [[null, ks, null]];
  const out = [];
  const add = (gid, n, m, kk) => { G.set(gid, { n, k: 'group', kind: kk, members: m, p: id, d: `${m.length} ${n.toLowerCase()} in ${name}.` }); out.push(gid); };
  for (const [label, m, kk] of buckets) {
    if (m.length === 1) { out.push(m[0]); continue; }
    if (m.length <= MAXK && label) { add(`\u0001${id}\u0001${kk}`, label, m, kk); continue; }
    const sorted = [...m].sort((a, b) => String(R[a].n).localeCompare(String(R[b].n)));
    const n = Math.ceil(sorted.length / 36);
    for (let i = 0; i < n; i++) {
      const part = sorted.slice(Math.floor((i * sorted.length) / n), Math.floor(((i + 1) * sorted.length) / n));
      const a = String(R[part[0]].n)[0].toUpperCase(), b = String(R[part[part.length - 1]].n)[0].toUpperCase();
      add(`\u0001${id}\u0001${kk || 'all'}:${i}`, (label ? label + ' ' : '') + (a === b ? a : `${a}–${b}`), part, kk);
    }
  }
  return out;
}
function kids(vid, id) {
  const C = (A.kc[vid] ||= new Map()); if (C.has(id)) return C.get(id);
  const g = isGroup(id) && A.groups[vid] && A.groups[vid].get(id);
  const out = g ? g.members : A.recs[vid] && A.recs[vid][id] ? grouped(vid, id, rawKids(vid, id)) : [];
  C.set(id, out); return out;
}
function weight(vid, id, stack) { // things inside, counted down the tree (shared children counted where they sit)
  const W = (A.w[vid] ||= new Map()); if (W.has(id)) return W.get(id);
  stack ||= new Set(); if (stack.has(id) || stack.size > 14) return 1;
  stack.add(id); let w = 1; for (const k of kids(vid, id)) w += weight(vid, k, stack); stack.delete(id);
  w = Math.min(w, 1e5); W.set(id, w); return w;
}
/* One layout per node: its children packed around an empty core, inside the unit circle. Every view draws it. */
function layout(vid, id) {
  const L = (A.lay[vid] ||= new Map()); if (L.has(id)) return L.get(id);
  const ks = kids(vid, id);
  const items = ks.map((k) => ({ id: k, r: Math.pow(weight(vid, k), 0.42) }));
  items.sort((a, b) => b.r - a.r);
  let core = { x: 0, y: 0, r: 0.12 };
  if (items.length === 1) { items[0].x = 0; items[0].y = 0.08; items[0].r = 0.62; core = { x: 0, y: -0.78, r: 0.05 }; }
  else if (items.length) {
    const ph = { r: items[0].r * 0.62, core: true };
    const all = [ph, ...items].map((c) => ((c.r *= 1.08), c));
    window.d3.packSiblings(all);
    const e = window.d3.packEnclose(all), k = 0.84 / e.r;
    for (const c of all) { c.x = (c.x - e.x) * k; c.y = (c.y - e.y) * k; c.r = (c.r / 1.08) * k; }
    core = { x: ph.x, y: ph.y, r: ph.r * 0.55 };
  }
  const idx = new Map(items.map((c) => [c.id, c]));
  const out = { items, idx, core }; L.set(id, out); return out;
}
function colour(vid, id) {
  const r = rec(vid, id), v = A.byId[vid], k = r && (r.k === 'group' ? r.kind : r.k);
  const kk = v && v.vj.kinds && v.vj.kinds[k];
  const c = (kk && kk.color) || (v && (v.vj.color || v.color)) || FA.T().a1;
  return FA.T().light ? mix(c, '#1a1430', 0.28) : c;
}
const nameOf = (vid, id) => { const r = rec(vid, id); if (r) return r.n; for (const R of Object.values(A.recs)) if (R[id]) return R[id].n; const f = A.find && A.find.find((x) => x.id === id); return f ? f.n : String(id).replace(/^[a-z]+:/i, '').replace(/#.*$/, '').split('/').pop(); };
Object.assign(FA, { loadView, rec, kids, weight, layout, colour, kindLabel, isGroup, nameOf });

function bfsPath(vid, root, id) {
  const par = new Map([[root, null]]), q = [root]; let n = 0;
  while (q.length && n++ < 40000) {
    const a = q.shift(); if (a === id) { const p = []; for (let x = a; x !== null; x = par.get(x)) p.unshift(x); return p; }
    for (const k of kids(vid, a)) if (!par.has(k)) { par.set(k, a); q.push(k); }
  }
  return null;
}
function pathTo(vid, id) { // the root-to-node path, through the group circles a long list is split into
  const R = A.recs[vid], root = A.byId[vid].vj.root;
  if (!R || !R[id]) return null;
  if (id === root) return [root];
  const chain = []; let q = id, guard = 0;
  while (q && R[q] && guard++ < 40) { chain.unshift(q); if (q === root) break; q = R[q].p; }
  if (chain[0] !== root) return bfsPath(vid, root, id) || [root];
  const out = [root];
  for (let i = 1; i < chain.length; i++) {
    const a = out[out.length - 1], b = chain[i], ks = kids(vid, a);
    if (ks.includes(b)) { out.push(b); continue; }
    const g = ks.find((k) => isGroup(k) && kids(vid, k).includes(b));
    if (g) { out.push(g, b); continue; }
    return bfsPath(vid, root, id) || out;
  }
  return out;
}
FA.pathTo = pathTo;

/* ------------------------------------------------------------------ state */
const S = { vid: null, mode: null, focus: [], sel: null, selPath: null, hover: null, W: 0, H: 0, dpr: 1, dirty: true };
FA.S = S;
const cv = $('#cv'), g = cv.getContext('2d');
FA.g = g; FA.cv = cv;
function resize() {
  const st = $('#stage'); S.dpr = Math.min(2, devicePixelRatio || 1); S.W = st.clientWidth; S.H = st.clientHeight;
  cv.width = Math.round(S.W * S.dpr); cv.height = Math.round(S.H * S.dpr);
  if (CAM.fitted) { const k = fitR() / CAM.fitted; CAM.s *= k; CAM.ts *= k; CAM.fitted = fitR(); }
  wake();
}
const fitR = () => 0.42 * Math.min(S.W, S.H - (S.W < 760 ? 120 : 40));
FA.fitR = fitR;

/* ------------------------------------------------------------------ the camera Depth and Relief share
   The anchor is a node on the current path; the camera is a point (x, y) in the anchor's unit circle and a scale s
   (pixels per anchor unit). Zoom far enough into a child and it becomes the anchor; zoom out and its parent does:
   that is the endless zoom. A flight between two places runs in their common ancestor's frame (van Wijk). */
const CAM = { path: [], x: 0, y: 0, s: 1, tx: 0, ty: 0, ts: 1, fly: null, fitted: 0 };
FA.cam = CAM;
const itemOf = (parent, child) => layout(S.vid, parent).idx.get(child);
function camUp() {
  if (CAM.path.length < 2) return false;
  const c = CAM.path[CAM.path.length - 1], p = CAM.path[CAM.path.length - 2], t = itemOf(p, c); if (!t) return false;
  CAM.x = t.x + CAM.x * t.r; CAM.y = t.y + CAM.y * t.r; CAM.s /= t.r;
  CAM.tx = t.x + CAM.tx * t.r; CAM.ty = t.y + CAM.ty * t.r; CAM.ts /= t.r;
  CAM.path.pop(); return true;
}
function camDown(id) {
  const t = itemOf(CAM.path[CAM.path.length - 1], id); if (!t) return false;
  CAM.x = (CAM.x - t.x) / t.r; CAM.y = (CAM.y - t.y) / t.r; CAM.s *= t.r;
  CAM.tx = (CAM.tx - t.x) / t.r; CAM.ty = (CAM.ty - t.y) / t.r; CAM.ts *= t.r;
  CAM.path.push(id); return true;
}
function camSettle() {
  if (CAM.fly) return;
  const big = Math.max(S.W, S.H);
  for (let n = 0; n < 12; n++) {
    if (CAM.path.length > 1 && Math.min(CAM.s, CAM.ts) < 1.0 * big) { camUp(); continue; }
    const L = layout(S.vid, CAM.path[CAM.path.length - 1]);
    const c = L.items.find((t) => Math.hypot(CAM.x - t.x, CAM.y - t.y) < t.r * 0.98 && Math.min(CAM.s, CAM.ts) * t.r > 2.5 * big && kids(S.vid, t.id).length);
    if (c) { camDown(c.id); continue; }
    break;
  }
}
function camJump(path, frac) {
  CAM.path = [path[0]]; CAM.fly = null;
  const L = { x: 0, y: 0, r: 1 };
  for (let i = 1; i < path.length; i++) { const t = itemOf(path[i - 1], path[i]); if (!t) break; L.x += t.x * L.r; L.y += t.y * L.r; L.r *= t.r; }
  CAM.x = CAM.tx = L.x; CAM.y = CAM.ty = L.y; CAM.s = CAM.ts = (frac || 1) * fitR() / L.r; CAM.fitted = fitR();
  camSettle(); wake();
}
function zoomInterp(p0, p1) { // van Wijk and Nuij, as d3-interpolate's interpolateZoom (rho = sqrt 2), asinh for range
  const rho = Math.SQRT2, rho2 = 2, rho4 = 4;
  const [ux0, uy0, w0] = p0, [ux1, uy1, w1] = p1, dx = ux1 - ux0, dy = uy1 - uy0, d2 = dx * dx + dy * dy;
  let i, S2;
  if (d2 < 1e-24) { S2 = Math.log(w1 / w0) / rho; i = (t) => [ux0 + t * dx, uy0 + t * dy, w0 * Math.exp(rho * t * S2)]; }
  else {
    const d1 = Math.sqrt(d2), b0 = (w1 * w1 - w0 * w0 + rho4 * d2) / (2 * w0 * rho2 * d1), b1 = (w1 * w1 - w0 * w0 - rho4 * d2) / (2 * w1 * rho2 * d1);
    const r0 = -Math.asinh(b0), r1 = -Math.asinh(b1); S2 = (r1 - r0) / rho;
    i = (t) => { const s = t * S2, c0 = Math.cosh(r0), u = (w0 / (rho2 * d1)) * (c0 * Math.tanh(rho * s + r0) - Math.sinh(r0)); return [ux0 + u * dx, uy0 + u * dy, (w0 * c0) / Math.cosh(rho * s + r0)]; };
  }
  i.duration = Math.abs(S2) * 1000;
  return i;
}
function camFlyTo(path, frac) {
  if (!path || !path.length) return;
  camSettle();
  let n = 0; while (n < CAM.path.length && n < path.length && CAM.path[n] === path[n]) n++;
  if (n === 0) { camJump(path, frac); return; }
  while (CAM.path.length > n) camUp();
  const T = { x: 0, y: 0, r: 1 };
  for (let i = n; i < path.length; i++) { const t = itemOf(path[i - 1], path[i]); if (!t) break; T.x += t.x * T.r; T.y += t.y * T.r; T.r *= t.r; }
  const sT = ((frac || 1) * fitR()) / T.r;
  if (RM) { CAM.x = CAM.tx = T.x; CAM.y = CAM.ty = T.y; CAM.s = CAM.ts = sT; camSettle(); wake(); return; }
  const it = zoomInterp([CAM.x, CAM.y, S.W / CAM.s], [T.x, T.y, S.W / sT]);
  CAM.fly = { it, t0: performance.now(), dur: clamp(it.duration * 0.75, 420, 1500) };
  CAM.tx = T.x; CAM.ty = T.y; CAM.ts = sT;
  FA.audio && FA.audio.sfx(path.length > S.focus.length ? 'in' : 'out');
  wake();
}
function camStep(dt) {
  if (CAM.fly) {
    const f = CAM.fly, t = (performance.now() - f.t0) / f.dur, [x, y, w] = f.it(inout(Math.min(1, t)));
    CAM.x = x; CAM.y = y; CAM.s = S.W / w;
    if (t >= 1) { CAM.fly = null; CAM.x = CAM.tx; CAM.y = CAM.ty; CAM.s = CAM.ts; camSettle(); }
    return true;
  }
  const k = 1 - Math.exp(-dt * 13);
  const moving = Math.abs(CAM.tx - CAM.x) * CAM.s > 0.2 || Math.abs(CAM.ty - CAM.y) * CAM.s > 0.2 || Math.abs(Math.log(CAM.ts / CAM.s)) > 0.002;
  if (!moving) { CAM.x = CAM.tx; CAM.y = CAM.ty; CAM.s = CAM.ts; return false; }
  CAM.x += (CAM.tx - CAM.x) * k; CAM.y += (CAM.ty - CAM.y) * k; CAM.s = Math.exp(Math.log(CAM.s) + Math.log(CAM.ts / CAM.s) * k);
  camSettle(); return true;
}
function camZoom(f, ux, uy) { // ux, uy: the screen point to zoom about, in pixels from the stage centre
  if (CAM.fly) { CAM.fly = null; CAM.tx = CAM.x; CAM.ty = CAM.y; CAM.ts = CAM.s; }
  const wx = CAM.tx + ux / CAM.ts, wy = CAM.ty + uy / CAM.ts;
  let ns = CAM.ts * f;
  if (CAM.path.length === 1) ns = Math.max(ns, fitR() * 0.35);
  ns = Math.min(ns, Math.max(S.W, S.H) * 12);
  CAM.tx = wx - ux / ns; CAM.ty = wy - uy / ns; CAM.ts = ns; wake();
}
function camPan(dx, dy) {
  if (CAM.fly) { CAM.fly = null; CAM.tx = CAM.x; CAM.ty = CAM.y; CAM.ts = CAM.s; }
  CAM.x -= dx / CAM.s; CAM.y -= dy / CAM.s; CAM.tx -= dx / CAM.ts; CAM.ty -= dy / CAM.ts;
  if (CAM.path.length === 1) { const lim = 1.1; CAM.x = clamp(CAM.x, -lim, lim); CAM.y = clamp(CAM.y, -lim, lim); CAM.tx = clamp(CAM.tx, -lim, lim); CAM.ty = clamp(CAM.ty, -lim, lim); }
  wake();
}
/* How far down you are, continuously: the log of the scale in the map's root frame. */
FA.depthLog = () => { let v = Math.log(CAM.s); for (let i = 1; i < CAM.path.length; i++) { const t = itemOf(CAM.path[i - 1], CAM.path[i]); if (t) v -= Math.log(t.r); } return v; };
FA.layerLog = (path) => { let v = Math.log(fitR()); const out = [v]; for (let i = 1; i < path.length; i++) { const t = itemOf(path[i - 1], path[i]); if (!t) break; v -= Math.log(t.r); out.push(v); } return out; };
Object.assign(FA, { camFlyTo, camJump, camStep, camZoom, camPan, camSettle });

/* The circles on screen, for the camera views. Each instance: { id, par, depth, u, v, r } with u, v the centre in
   pixels from the stage centre. Starts high enough up the path to cover the screen, culls, and stops where circles
   get too small to read. */
function walk(opt) {
  const vid = S.vid, s = CAM.s, out = [], cull = opt.cull, minR = opt.minR || 1.2, minParent = opt.minParent || 9, cap = opt.cap || 7000;
  let X = 0, Y = 0, R = 1, i = CAM.path.length - 1;
  const half = Math.hypot(S.W, S.H) / 2;
  while (i > 0 && opt.climb !== false) { // climb until the circle covers the screen
    const u = (X - CAM.x) * s, v = (Y - CAM.y) * s;
    if (opt.covers ? opt.covers(u, v, R * s) : Math.hypot(u, v) + half < R * s * 0.98) break;
    const t = itemOf(CAM.path[i - 1], CAM.path[i]); if (!t) break;
    R = R / t.r; X -= t.x * R; Y -= t.y * R; i--;
  }
  const pre = CAM.path.slice(0, i + 1);
  const root = { id: CAM.path[i], par: null, depth: i, u: (X - CAM.x) * s, v: (Y - CAM.y) * s, r: R * s, pre };
  out.push(root);
  const stack = [[root, X, Y, R]];
  while (stack.length && out.length < cap) {
    const [inst, x0, y0, r0] = stack.pop();
    if (inst.r < minParent) continue;
    const L = layout(vid, inst.id); inst.L = L;
    const kidsOut = [];
    for (const c of L.items) {
      const R1 = c.r * r0, X1 = x0 + c.x * r0, Y1 = y0 + c.y * r0, u = (X1 - CAM.x) * s, v = (Y1 - CAM.y) * s, r = R1 * s;
      if (r < minR || (cull && !cull(u, v, r))) continue;
      let loop = false; for (let a = inst; a; a = a.par) if (a.id === c.id) { loop = true; break; }
      if (loop) continue;
      const k = { id: c.id, par: inst, depth: inst.depth + 1, u, v, r };
      out.push(k); kidsOut.push([k, X1, Y1, R1]);
    }
    inst.kids = kidsOut.map((a) => a[0]);
    for (let j = kidsOut.length - 1; j >= 0; j--) stack.push(kidsOut[j]);
  }
  return out;
}
function instPath(inst) { const p = []; let a = inst; while (a.par) { p.unshift(a.id); a = a.par; } return [...a.pre.slice(0, -1), a.id, ...p]; }
Object.assign(FA, { walk, instPath });

/* ------------------------------------------------------------------ canvas text */
const DISP = '"Chakra Petch", Inter, system-ui, sans-serif', BODY = 'Inter, system-ui, sans-serif';
FA.font = (px, w = 600, body = false) => `${w} ${Math.round(px * 10) / 10}px ${body ? BODY : DISP}`;
FA.track = (px) => (g.letterSpacing !== undefined ? (g.letterSpacing = `${(px * 0.12).toFixed(1)}px`) : null);
FA.untrack = () => { if (g.letterSpacing !== undefined) g.letterSpacing = '0px'; };
FA.fit = (text, maxW) => { let t = String(text); if (g.measureText(t).width <= maxW) return t; while (t.length > 1 && g.measureText(t + '…').width > maxW) t = t.slice(0, -1); return t + '…'; };
FA.wrap = (text, x, y, maxW, lh, maxLines, align) => {
  const words = String(text).split(/\s+/); let line = '', n = 0; const lines = [];
  for (const w of words) { const t = line ? line + ' ' + w : w; if (g.measureText(t).width > maxW && line) { lines.push(line); line = w; if (lines.length >= maxLines) break; } else line = t; }
  if (lines.length < maxLines && line) lines.push(line);
  else if (line && lines.length >= maxLines) lines[maxLines - 1] = FA.fit(lines[maxLines - 1] + ' ' + line, maxW);
  g.textAlign = align || 'center';
  for (const l of lines) g.fillText(l, x, y + lh * n++);
  return lines.length;
};
FA.arcText = (text, cx, cy, r, px) => { // along the top of a circle, read left to right
  const t = String(text).toUpperCase(); g.font = FA.font(px, 600); FA.untrack();
  const sp = px * 0.16, widths = [...t].map((ch) => g.measureText(ch).width + sp);
  let total = widths.reduce((a, b) => a + b, 0) - sp;
  const maxA = Math.PI * 0.62; let chars = [...t];
  if (total / r > maxA) { while (chars.length > 2 && (total = widths.slice(0, chars.length).reduce((a, b) => a + b, 0)) / r > maxA) chars = chars.slice(0, -1); chars.push('…'); widths[chars.length - 1] = g.measureText('…').width; total = widths.slice(0, chars.length).reduce((a, b) => a + b, 0); }
  let a = -Math.PI / 2 - total / r / 2; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let i = 0; i < chars.length; i++) { const w = widths[i], am = a + w / 2 / r; g.save(); g.translate(cx + Math.cos(am) * r, cy + Math.sin(am) * r); g.rotate(am + Math.PI / 2); g.fillText(chars[i], 0, 0); g.restore(); a += w / r; }
  return total / r; // the angle the words take
};

/* ------------------------------------------------------------------ the loop */
let raf = 0, last = performance.now();
/* The HyperSea behind the map (Shombith, 2026-12-12: onboarding should be an experience, never a bland background).
   Going a layer deeper in the atlas dives a level deeper in the HyperSea: galaxy, arm, sector, neighbourhood, one
   living cell. Within a layer the plate leans in as you zoom; a new layer cross-fades in. It moves only when you do. */
const SEA = { t: -1, z: 0, imgs: null };
function sea() {
  const imgs = SEA.imgs || (SEA.imgs = [...document.querySelectorAll('#bg img')]); if (!imgs.length) return;
  const d = S.depth || 0, t = Math.min(imgs.length - 1, d);
  const within = clamp((FA.seaWithin ? FA.seaWithin() : 0) * 0.16, 0, 0.32), z = 1 + within + Math.max(0, d - t) * 0.06;
  if (t !== SEA.t) { imgs.forEach((im, i) => im.classList.toggle('on', i === t)); if (SEA.t >= 0 && !RM) imgs[t].style.transform = `scale(${t > SEA.t ? 0.94 : 1.3})`; SEA.t = t; SEA.z = 0; }
  if (Math.abs(z - SEA.z) > 0.004) { SEA.z = z; const im = imgs[t]; requestAnimationFrame(() => (im.style.transform = `scale(${RM ? 1 : z.toFixed(3)})`)); }
}
function wake() { if (!raf) raf = requestAnimationFrame(frame); }
FA.wake = wake;
function frame(now) {
  raf = 0; const dt = Math.min(0.05, (now - last) / 1000); last = now;
  g.setTransform(S.dpr, 0, 0, S.dpr, 0, 0); g.clearRect(0, 0, S.W, S.H);
  const m = FA.modes[S.mode]; let more = false;
  if (m && A.views.length) { more = !!m.frame(g, now / 1000, dt); sea(); }
  if (more || S.forceFrames > 0) { S.forceFrames = Math.max(0, (S.forceFrames || 0) - 1); wake(); }
}

/* ------------------------------------------------------------------ views (modes) */
FA.modes = {}; const ORDER = [];
FA.mode = (def) => { FA.modes[def.id] = def; ORDER.push(def.id); };
function setMode(id, quiet) {
  if (!FA.modes[id] || S.mode === id) return;
  const prev = FA.modes[S.mode]; if (prev && prev.leave) prev.leave();
  S.mode = id; store.set('view', id);
  const m = FA.modes[id]; if (A.views.length && m.enter) m.enter(S.focus);
  $('#hint').textContent = m.hint || ''; $('#hint').style.opacity = 1; clearTimeout(S.hintT); S.hintT = setTimeout(() => ($('#hint').style.opacity = 0), 7000);
  if (!quiet) FA.audio && FA.audio.sfx('mode');
  writeHash(); S.forceFrames = 2; wake();
}
FA.setMode = setMode;

/* Where you are, in the one world (forms.js): Froglet and the shelf above you (S.world), the map you are in (S.vid,
   null above the maps) and your path inside it (S.focus). The view tells the shell whenever the place in the middle
   changes. */
S.world = []; S.depth = 0;
FA.setPlace = ({ world, vid, path }) => {
  const key = world.join('\u0002') + '|' + (vid || '') + '|' + path.join('\u0002'); if (key === S.placeKey) return;
  const depth = world.length + path.length - 1;
  if (S.placeKey && depth !== S.depth && FA.audio) FA.audio.sfx('layer', depth + 1);
  S.placeKey = key; S.world = world.slice(); S.depth = depth; S.vid = vid || null; S.focus = vid ? path.slice() : [];
  store.set('last', vid ? { vid, id: path[path.length - 1] } : { w: world[world.length - 1] || 'froglet' });
  FA.shelfFor(vid, world[1]); renderTrail(); writeHash(); hud();
};
function hud() {
  const d = (S.depth || 0) + 1; $('#lay').textContent = d;
  $('#depthbar').innerHTML = Array.from({ length: Math.min(8, Math.max(d, 3)) }, (_, i) => `<i class="${i < d ? 'on' : ''}"></i>`).join('');
}
/* The one way to go somewhere: the view flies there through the one world, from wherever you are. */
FA.go = (path, vid) => { if (!path) return; const m = FA.modes[S.mode]; if (m && m.go) m.go(path, vid || S.vid); };
FA.goWorld = (id) => { const m = FA.modes[S.mode]; if (m && m.goWorld) m.goWorld(id || 'froglet'); };
FA.up = () => { const m = FA.modes[S.mode]; if (m && m.up) m.up(); };

/* Open a map, or a place in it: one flight through the one world from wherever you are (Shombith, 2026-12-13: "the
   left tab is only for ease but everything should stay at one place"). Nothing is swapped out. */
async function openView(vid, id, how) {
  if (!A.byId[vid]) return;
  if (!A.recs[vid]) toast('Loading ' + A.byId[vid].name + '…', 0);
  await loadView(vid); toast(null);
  const root = A.byId[vid].vj.root, path = (id && pathTo(vid, id)) || [root];
  FA.go(path, vid);
  if (how === 'select' || path.length > 1) select(path[path.length - 1], path, vid);
  wake();
}
FA.openView = openView;
async function goTo(id, vidHint) {
  const views = (A.atlas.xref && A.atlas.xref[id]) || [];
  let vid = (S.vid && views.includes(S.vid) && S.vid) || views.find((v) => A.byId[v]) || vidHint;
  if (!vid || !A.byId[vid]) {
    for (const [v, R] of Object.entries(A.recs)) if (R[id]) { vid = v; break; }
  }
  if (!vid || !A.byId[vid]) return toast('Not on the map yet: ' + id);
  const R = await loadView(vid); if (!R[id]) return toast('Not on the map yet');
  openView(vid, id, 'select');
}
FA.goTo = goTo;
function toast(msg, ms = 2200) { const t = $('#toast'); clearTimeout(S.toastT); if (!msg) { t.hidden = true; return; } t.textContent = msg; t.hidden = false; if (ms) S.toastT = setTimeout(() => (t.hidden = true), ms); }
FA.toast = toast;

/* ------------------------------------------------------------------ pointer and keys: generic, the view decides */
const P = { down: null, pts: new Map(), lastClick: 0 };
const local = (e) => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
cv.addEventListener('pointerdown', (e) => {
  cv.setPointerCapture(e.pointerId); const [x, y] = local(e);
  P.pts.set(e.pointerId, { x, y });
  if (P.pts.size === 2) { const [a, b] = [...P.pts.values()]; P.pinch = Math.hypot(a.x - b.x, a.y - b.y); P.down = null; return; }
  P.down = { x, y, lx: x, ly: y, moved: false, t: performance.now() };
});
cv.addEventListener('pointermove', (e) => {
  const [x, y] = local(e), m = FA.modes[S.mode]; if (!m) return;
  if (P.pts.has(e.pointerId)) P.pts.set(e.pointerId, { x, y });
  if (P.pts.size === 2 && P.pinch) {
    const [a, b] = [...P.pts.values()], d = Math.hypot(a.x - b.x, a.y - b.y);
    if (m.wheel) m.wheel(-Math.log(d / P.pinch) / 0.0016, (a.x + b.x) / 2, (a.y + b.y) / 2);
    P.pinch = d; wake(); return;
  }
  S.ptr = P.down ? null : [x, y]; // where the pointer rests, so a view can re-aim its hover as the map moves under it
  if (P.down) {
    const dx = x - P.down.lx, dy = y - P.down.ly;
    if (!P.down.moved && Math.hypot(x - P.down.x, y - P.down.y) > 5) { P.down.moved = true; cv.classList.add('drag'); }
    if (P.down.moved && m.drag) { m.drag(dx, dy, x, y); wake(); }
    P.down.lx = x; P.down.ly = y; return;
  }
  if (m.hover) {
    const h = m.hover(x, y), key = h ? h.key || h.id : null;
    if (key !== (S.hover && (S.hover.key || S.hover.id))) { S.hover = h; cv.classList.toggle('pt', !!h); if (h) FA.audio && FA.audio.sfx('tick'); wake(); }
  }
});
const endPtr = (e) => {
  P.pts.delete(e.pointerId); if (P.pts.size < 2) P.pinch = 0;
  const m = FA.modes[S.mode]; cv.classList.remove('drag');
  if (P.down && !P.down.moved && m && m.click) {
    const [x, y] = local(e), now = performance.now(), dbl = now - P.lastClick < 320; P.lastClick = dbl ? 0 : now;
    m.click(x, y, dbl);
  }
  P.down = null;
};
cv.addEventListener('pointerup', endPtr);
cv.addEventListener('pointercancel', (e) => { P.pts.delete(e.pointerId); P.down = null; cv.classList.remove('drag'); });
cv.addEventListener('pointerleave', () => { S.ptr = null; if (!P.down && S.hover) { S.hover = null; cv.classList.remove('pt'); wake(); } });
cv.addEventListener('wheel', (e) => {
  e.preventDefault(); const m = FA.modes[S.mode]; if (!m || !m.wheel) return;
  const [x, y] = local(e); S.ptr = [x, y]; let dy = e.deltaY * (e.deltaMode === 1 ? 18 : e.deltaMode === 2 ? 300 : 1);
  if (e.ctrlKey) dy *= 3; // a trackpad pinch
  m.wheel(clamp(dy, -240, 240), x, y); wake();
}, { passive: false });
addEventListener('keydown', (e) => {
  const inField = e.target.closest && e.target.closest('input,textarea');
  if ((e.key === '/' && !inField) || (e.key.toLowerCase() === 'k' && (e.metaKey || e.ctrlKey))) { e.preventDefault(); $('#q').focus(); $('#q').select(); return; }
  if (inField || !$('#intro').hidden || document.body.classList.contains('panel-on')) return; // a page is over the map (studio.js)
  const m = FA.modes[S.mode];
  if (m && m.key && m.key(e)) { e.preventDefault(); return; }
  if (e.key === 'Escape') { if (!$('#card').classList.contains('off') && (S.sel || S.selWorld)) closeCard(); else FA.up(); return; }
  if (e.key === 'Enter' && S.selPath) { FA.go(S.selPath, S.selVid); return; }
  if (e.key === 'Backspace') { FA.up(); }
});

/* ------------------------------------------------------------------ the card */
function select(id, path, vid) {
  S.sel = id; S.selPath = path || null; S.selVid = vid || S.vid; S.selWorld = null; showCard(); wake();
  FA.audio && FA.audio.sfx('select');
}
FA.select = select;
function closeCard() { $('#card').classList.add('off'); $('#card').classList.remove('wide'); S.sel = null; S.selPath = null; S.selWorld = null; wake(); }
// Froglet and the shelves: what each part of the studio is, and the places inside it
const SHELF_IS = { froglet: 'Everything Froglet makes and knows: our games, how they are made, what happens next, the people who make them, and where it is all written.' };
function selectWorld(w) {
  const sh = w.startsWith('shelf:') ? SHELVES.find((x) => 'shelf:' + x.id === w) : null; if (w !== 'froglet' && !sh) return;
  S.sel = null; S.selPath = null; S.selVid = null; S.selWorld = w;
  const chips = sh ? sh.views.map((vid) => `<button type="button" data-v="${esc(vid)}">${esc(A.byId[vid].name)}</button>`).join('')
    : SHELVES.map((x) => `<button type="button" data-w="shelf:${esc(x.id)}">${esc(x.name)}</button>`).join('');
  $('#cardbody').innerHTML = `<div class="kind"><i>${FA.icon.svg(sh ? FA.icon.shelf(sh.id) : 'compass')}</i><span class="cap">${sh ? 'Part of the studio' : 'The studio'}</span></div><h2>${esc(sh ? sh.name : 'Froglet')}</h2>`
    + `<p class="lead">${esc(sh ? sh.is || '' : SHELF_IS.froglet)}</p><h3 class="cap">Inside</h3><div class="chips">${chips}</div>`;
  $('#card').classList.remove('off', 'wide'); $('#card').scrollTop = 0; wake(); FA.audio && FA.audio.sfx('select');
}
FA.selectWorld = selectWorld;
function shortText(t, n) { // the first sentence or two, cut where a sentence ends
  t = String(t || '').trim(); if (t.length <= n) return t;
  const cut = t.slice(0, n), end = Math.max(cut.lastIndexOf('. '), cut.lastIndexOf('! '), cut.lastIndexOf('? '));
  if (end > n * 0.45) return cut.slice(0, end + 1);
  return cut.slice(0, Math.max(cut.lastIndexOf(' '), n * 0.6)).replace(/[,;:\s]+$/, '') + '…';
}
const ghUrl = (p) => 'https://github.com/froglet-studio/cosmic-shore/blob/bleeding-edge/' + String(p).split('/').map(encodeURIComponent).join('/');
function showCard() {
  const vid = S.selVid || S.vid, id = S.sel, r = rec(vid, id), v = A.byId[vid]; if (!r) return;
  const col = colour(vid, id), ks = kids(vid, id), here = vid === S.vid && id === S.focus[S.focus.length - 1];
  const path = S.selPath || (vid === S.vid ? S.focus : pathTo(vid, id) || [id]), where = path.slice(0, -1).map((x) => nameOf(vid, x)).join('  /  ');
  const kl = r.k === 'group' ? 'Group' : kindLabel(vid, r.k);
  const mk = FA.marks ? FA.marks.info(vid, id) : null, stw = mk && FA.marks.stWord(mk);
  let h = `<div class="kind"><i style="color:${esc(col)}">${FA.icon.svg(FA.icon.of(vid, r))}</i><span class="cap">${esc(kl)} · ${esc(v.name)}</span>${stw ? `<b class="st" style="--c:${esc(mk.stCol || 'currentColor')}">${esc(stw)}</b>` : ''}</div><h2>${esc(r.n)}</h2>`;
  if (where) h += `<div class="where" title="${esc(where)}">${esc(where)}</div>`;
  // Short by default (Shombith, 2026-12-12: nobody should feel buried): a line or two, then the rest folded away.
  const text = String(r.d || r.body || ''), lead = r.hl ? String(r.hl) : shortText(text, 220);
  if (lead) h += `<p class="lead">${md(lead)}</p>`;
  let more = '';
  if (!r.hl && lead.length < text.length) more += `<p>${md(text.slice(0, 1400))}${text.length > 1400 ? '…' : ''}</p>`;
  else if (r.hl && text) more += `<p>${md(text.slice(0, 1400))}${text.length > 1400 ? '…' : ''}</p>`;
  const fields = (r.f || []).filter((f) => Array.isArray(f) && f[1] !== null && f[1] !== '' && f[1] !== '—').slice(0, 6);
  const clip = (x) => { const t = String(Array.isArray(x) ? x.join(', ') : x); return t.length > 150 ? t.slice(0, 148) + '…' : t; };
  if (fields.length) more += `<dl>${fields.map(([k, val]) => `<dt>${esc(k)}</dt><dd>${esc(clip(val))}</dd>`).join('')}</dl>`;
  if (r.path) more += `<p><code>${esc(r.path)}</code></p>`;
  if (r.k === 'group') more += `<h3 class="cap">Inside</h3><div class="chips">${ks.slice(0, 30).map((k) => `<button type="button" data-in="${esc(k)}">${esc(nameOf(vid, k))}</button>`).join('')}</div>`;
  const rels = Object.entries(r.r || {}).filter(([, ids]) => Array.isArray(ids) && ids.length).slice(0, 4);
  for (const [rel, ids] of rels) more += `<h3 class="cap">${esc((v.vj.rels && v.vj.rels[rel]) || rel.replace(/([A-Z])/g, ' $1'))}</h3><div class="chips">${ids.slice(0, 8).map((x) => `<button type="button" data-jump="${esc(x)}">${esc(nameOf(vid, x))}</button>`).join('')}</div>`;
  const acts = [];
  if (!here && ks.length) acts.push(`<button class="cta" type="button" data-act="in">Go in</button>`);
  else if (!here) acts.push(`<button class="cta" type="button" data-act="in">Go to</button>`);
  if (r.url) acts.push(`<a class="btn" href="${esc(r.url)}" target="_blank" rel="noopener">Open</a>`);
  else if (r.path) acts.push(`<a class="btn" href="${esc(ghUrl(r.path))}" target="_blank" rel="noopener">Source</a>`);
  acts.push(`<button class="btn" type="button" data-act="link">Copy link</button>`);
  h += `<div class="acts">${acts.join('')}</div>`;
  if (more) h += `<details class="more"><summary class="cap">More about it</summary>${more}</details>`;
  $('#cardbody').innerHTML = h; $('#card').classList.remove('off'); $('#card').scrollTop = 0;
  FA.analytics && FA.analytics.card(vid, id, r); // what Froglet Analytics received, and the Live test (analytics.js)
  FA.onCard && FA.onCard(vid, id, r); // sticky notes (studio.js)
  FA.onCardForms && FA.onCardForms(vid, id, r); // why Dynamic chose this node's form, and teach it (forms.js)
}
$('#card').addEventListener('click', async (e) => {
  const b = e.target.closest('button'); if (!b) return;
  FA.audio && FA.audio.sfx('click');
  if (b.id === 'cardx') return closeCard();
  const sv = S.selVid || S.vid;
  if (b.dataset.act === 'in') FA.go(S.selPath || pathTo(sv, S.sel), sv);
  if (b.dataset.in) { const p = [...(S.selPath || pathTo(sv, S.sel)), b.dataset.in]; select(b.dataset.in, p, sv); FA.go(p, sv); }
  if (b.dataset.jump) goTo(b.dataset.jump, sv);
  if (b.dataset.v) { closeCard(); openView(b.dataset.v); }
  if (b.dataset.w) { selectWorld(b.dataset.w); FA.goWorld(b.dataset.w); }
  if (b.dataset.act === 'link') { const u = location.href.split('#')[0] + `#v=${encodeURIComponent(sv)}&n=${encodeURIComponent(S.sel)}`; try { await navigator.clipboard.writeText(u); b.textContent = 'Copied'; } catch (_) { b.textContent = 'Copy failed'; } }
});

/* ------------------------------------------------------------------ the trail */
function renderTrail() {
  const vid = S.vid, v = A.byId[vid], wn = (w) => (w === 'froglet' ? 'Froglet' : (SHELVES.find((x) => 'shelf:' + x.id === w) || {}).name || w);
  const parts = (S.world.length ? S.world : ['froglet']).map((w, i) => `${i ? '<i>/</i>' : ''}<button type="button" data-w="${esc(w)}">${esc(wn(w))}</button>`);
  if (v) { parts.push(`<i>/</i><button type="button" data-i="0">${esc(v.name)}</button>`); S.focus.slice(1).forEach((id, i) => parts.push(`<i>/</i><button type="button" data-i="${i + 1}">${esc(nameOf(vid, id))}</button>`)); }
  $('#trail').innerHTML = parts.join('');
  $('#trail').scrollLeft = 1e6;
}
$('#trail').onclick = (e) => {
  const b = e.target.closest('button'); if (!b) return; FA.audio && FA.audio.sfx('click');
  if (b.dataset.w) { selectWorld(b.dataset.w); FA.goWorld(b.dataset.w); return; }
  const p = S.focus.slice(0, +b.dataset.i + 1); select(p[p.length - 1], p, S.vid); FA.go(p, S.vid);
};
$('#brand').onclick = () => { FA.audio && FA.audio.sfx('click'); FA.goWorld('froglet'); }; // the top of the one world

/* ------------------------------------------------------------------ the rail: tabs on the left, the maps of one shelf beside them
   Shombith, 2026-12-13: "we can have tabs on the left for easier navigation". One tab per shelf (the game, how it is
   made, what happens next, who and when, where it is written), then the studio's pages (studio.js); the drawer beside
   them holds the open shelf's maps, each with its glyph (js/icons.js). Pressing the open shelf again folds the drawer
   away and gives the map the room. */
const SHORT = { game: 'Game', make: 'Made', plan: 'Next', team: 'Team', sources: 'Sources', more: 'More' };
let SHELVES = [], shelf = store.get('shelf', null);
const shelfOf = (vid) => (SHELVES.find((s) => s.views.includes(vid)) || {}).id;
function renderShelf() {
  const s = SHELVES.find((x) => x.id === shelf) || SHELVES[0]; if (!s) return; shelf = s.id;
  const k = Math.max(0, SHELVES.indexOf(s));
  $('#maps').innerHTML = `<section class="shelf"><div class="ban"><img src="assets/scenes/${k % 11}.webp" alt="" loading="lazy"><span class="sh"></span><h4>${FA.icon.svg(FA.icon.shelf(s.id))}${esc(s.name)}</h4></div>${s.views.map((vid) => { const v = A.byId[vid]; return `<button type="button" data-v="${esc(vid)}" title="${esc(v.blurb || '')}" aria-current="${vid === S.vid}"><i style="--c:${esc(v.color || '#888')}">${FA.icon.svg(FA.icon.map(vid))}</i><span>${esc(v.name)}</span></button>`; }).join('')}</section>`;
  document.querySelectorAll('#shelves button').forEach((b) => b.setAttribute('aria-current', b.dataset.s === shelf));
}
function setShelf(id) { shelf = id; store.set('shelf', id); renderShelf(); }
FA.shelfFor = (vid, w) => { const s = vid ? shelfOf(vid) : w && w.startsWith('shelf:') ? w.slice(6) : null; if (s && s !== shelf) setShelf(s); else document.querySelectorAll('#maps button').forEach((b) => b.setAttribute('aria-current', b.dataset.v === vid)); };
FA.shelves = () => SHELVES; // the one world is built from them (forms.js)
function renderRail() {
  SHELVES = (A.atlas.shelves || []).map((s) => ({ ...s, views: s.views.filter((v) => A.byId[v]) })).filter((s) => s.views.length);
  const inShelf = new Set(SHELVES.flatMap((s) => s.views)), rest = A.views.filter((v) => !inShelf.has(v.id)).map((v) => v.id);
  if (rest.length) SHELVES.push({ id: 'more', name: 'More', views: rest });
  $('#shelves').innerHTML = SHELVES.map((s) => `<button class="tab" type="button" data-s="${esc(s.id)}" title="${esc(s.name)}">${FA.icon.svg(FA.icon.shelf(s.id))}<span>${esc(SHORT[s.id] || s.name.split(' ')[0])}</span></button>`).join('');
  $('#shelves').onclick = (e) => {
    const b = e.target.closest('button'); if (!b) return; FA.audio && FA.audio.sfx('click');
    FA.studio && FA.studio.close && FA.studio.close();
    if (b.dataset.s === shelf && !document.body.classList.contains('drawer-off')) { document.body.classList.add('drawer-off'); store.set('drawer', 0); return; }
    document.body.classList.remove('drawer-off'); store.set('drawer', 1); setShelf(b.dataset.s);
    closeCard(); FA.goWorld('shelf:' + b.dataset.s); // a tab only flies you there: the shelf is a place in the one world
  };
  if (!SHELVES.some((s) => s.id === shelf)) shelf = SHELVES[0] && SHELVES[0].id;
  renderShelf();
  if (store.get('drawer', 1) === 0 && innerWidth > 760) document.body.classList.add('drawer-off');
  $('#maps').onclick = (e) => { const b = e.target.closest('button'); if (!b) return; FA.audio && FA.audio.sfx('click'); document.body.classList.remove('rail-on'); closeCard(); openView(b.dataset.v); };
  $('#themes').insertAdjacentHTML('beforeend', Object.entries(THEMES).map(([k, t]) => `<button type="button" data-k="${k}" title="${t.name}" aria-label="${t.name} theme" style="background:linear-gradient(135deg,${t.bg} 0 50%,${t.a1} 50% 75%,${t.cta} 75%)"></button>`).join(''));
  $('#themes').onclick = (e) => { const b = e.target.closest('button'); if (b) { setTheme(b.dataset.k); FA.audio && FA.audio.sfx('click'); } };
}
$('#fold').onclick = () => { const off = document.body.classList.toggle('drawer-off'); store.set('drawer', off ? 0 : 1); FA.audio && FA.audio.sfx('click'); };
$('#railbtn').onclick = () => document.body.classList.toggle('rail-on');
$('#scrim').onclick = () => document.body.classList.remove('rail-on');

/* ------------------------------------------------------------------ search */
async function loadFind() {
  if (A.find) return A.find;
  try {
    const txt = await (await fetch(BASE + vpath('views/find.json.txt'))).text();
    const bin = Uint8Array.from(atob(txt.trim()), (c) => c.charCodeAt(0));
    const j = JSON.parse(await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'))).text());
    let prev = '';
    A.find = j.rows.map((r) => { prev = prev.slice(0, r[2]) + r[3]; return { n: r[0], low: String(r[0]).toLowerCase(), k: j.kinds[r[1]][0], id: prev, v: j.views[r[4]], tags: String(r[5] || '').toLowerCase(), line: r[8] || '' }; });
  } catch (e) { A.find = []; }
  return A.find;
}
let hits = [], hi = 0;
const results = (on) => $('#results').classList.toggle('on', on);
$('#q').addEventListener('input', async () => {
  const q = $('#q').value.trim().toLowerCase(); if (!q) { results(false); return; }
  const rows = await loadFind(), ws = q.split(/\s+/);
  const scored = [];
  for (const r of rows) {
    if (!A.byId[r.v]) continue;
    let s = 0;
    if (r.low === q) s = 100; else if (r.low.startsWith(q)) s = 60; else if (r.low.includes(q)) s = 40;
    else if (ws.every((w) => r.low.includes(w) || r.tags.includes(w))) s = 20; else continue;
    s -= Math.min(10, r.low.length / 12); scored.push([s, r]);
  }
  scored.sort((a, b) => b[0] - a[0]); hits = scored.slice(0, 40).map((x) => x[1]); hi = 0;
  $('#results').innerHTML = hits.length ? hits.map((r, i) => { const v = A.byId[r.v]; return `<button type="button" data-i="${i}" class="${i ? '' : 'hi'}" role="option"><i style="background:${esc(v.color || '#888')}"></i><span><b>${esc(r.n)}</b>${r.line ? `<em>${esc(r.line)}</em>` : ''}</span><small>${esc(v.name)}</small></button>`; }).join('') : `<div class="none">Nothing called that yet.</div>`;
  results(true);
});
$('#q').addEventListener('keydown', (e) => {
  if (e.key === 'Escape') { results(false); $('#q').blur(); return; }
  if (!hits.length) return;
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); hi = (hi + (e.key === 'ArrowDown' ? 1 : -1) + hits.length) % hits.length; $('#results').querySelectorAll('button').forEach((b, i) => b.classList.toggle('hi', i === hi)); $('#results').querySelectorAll('button')[hi].scrollIntoView({ block: 'nearest' }); }
  if (e.key === 'Enter') { e.preventDefault(); pick(hits[hi]); }
});
$('#results').onclick = (e) => { const b = e.target.closest('button'); if (b) pick(hits[+b.dataset.i]); };
function pick(r) { results(false); $('#q').value = ''; $('#q').blur(); FA.audio && FA.audio.sfx('click'); goTo(r.id, r.v); }
document.addEventListener('pointerdown', (e) => { if (!e.target.closest('#findwrap')) results(false); });

/* ------------------------------------------------------------------ the address: #v=<map>&n=<node> */
function writeHash() { if (!S.vid) { const w = S.world[S.world.length - 1]; history.replaceState(null, '', w && w !== 'froglet' ? `#w=${encodeURIComponent(w.replace(/^shelf:/, ''))}${S.mode && S.mode !== 'dynamic' ? '&m=' + S.mode : ''}` : S.mode && S.mode !== 'dynamic' ? `#m=${S.mode}` : '#'); return; } const id = S.focus[S.focus.length - 1]; history.replaceState(null, '', `#v=${encodeURIComponent(S.vid)}${id && !isGroup(id) && S.focus.length > 1 ? '&n=' + encodeURIComponent(id) : ''}${S.mode && S.mode !== 'dynamic' ? '&m=' + S.mode : ''}`); }
function readHash() { const h = new URLSearchParams(location.hash.slice(1)); return { v: h.get('v'), n: h.get('n'), m: h.get('m'), w: h.get('w'), welcome: h.has('welcome') }; }

/* ------------------------------------------------------------------ first run: a welcome, a starting point, four tips */
const PATHS = [
  { b: 'New to the studio', s: 'The game and how we make it, one idea at a time.', v: 'onboarding' },
  { b: 'Game design', s: 'Every gameplay loop, from one input to months of play.', v: 'loops' },
  { b: 'Vessels', s: 'Each vessel, its abilities, elements and games.', v: 'fleet' },
  { b: 'Code and systems', s: 'The systems the game runs on and the tools around them.', v: 'systems' },
  { b: 'The team', s: 'Who works on what, and how to reach them.', v: 'team' },
  { b: "What's new", s: 'What needs people today and what changed since yesterday.', v: 'foryou' },
];
function intro() {
  const box = $('#intro'); box.hidden = false;
  const snd = store.get('sfx', null) !== false;
  box.innerHTML = `<div class="panel"><span class="cap">Froglet Studio</span><h1>Froglet <em>Atlas</em></h1><p>Everything Froglet makes and knows, in one place: our games, how they are made, what happens next, and the people who make them. It is one world. Every loop, system, vessel, person and decision sits inside the one above it, and the links between them are doors. Zoom from the whole studio down to a single document, and dive the HyperSea with it.</p><div class="row"><button class="cta" type="button" id="i1">Start the tour</button><button class="btn" type="button" data-skip>Explore on my own</button><label class="sw"><input type="checkbox" id="isnd" ${snd ? 'checked' : ''}> Sound</label></div></div>`;
  $('#i1').focus();
  const setSnd = () => FA.audio && FA.audio.setSfx($('#isnd').checked);
  $('#i1').onclick = () => {
    setSnd(); FA.audio && FA.audio.unlock();
    box.innerHTML = `<div class="panel"><span class="cap">Step 1 of 2</span><h1 style="font-size:clamp(24px,3.6vw,34px)">Where do you want to start?</h1><p>Pick where to land. It is all one world, so you can zoom out from anywhere and fly anywhere else; the tabs on the left take you there.</p><div class="paths">${PATHS.filter((p) => A.byId[p.v]).map((p) => `<button type="button" data-v="${p.v}"><i style="background:${esc(A.byId[p.v].color || '#888')}"></i><b>${esc(p.b)}</b><span>${esc(p.s)}</span></button>`).join('')}</div><button class="linkish" type="button" data-skip>Skip</button></div>`;
    box.querySelector('.paths button').focus();
  };
  box.onclick = async (e) => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.skip !== undefined) { if ($('#isnd')) setSnd(); box.hidden = true; store.set('seen', 2); return; }
    if (b.dataset.v) { box.hidden = true; store.set('seen', 2); await openView(b.dataset.v); setTimeout(() => coach(0), 600); }
  };
}
const TIPS = [
  { b: 'Tabs on the left', p: 'Everything is one world inside Froglet. Each tab flies you to a part of it: the game, how it is made, what happens next, who and when. Pick a map beside it to fly there. Press the open tab again to fold the list away.', at: () => { const r = $('#rail').getBoundingClientRect(); return r.width && r.right > 0 ? { x: r.right + 12, y: r.top + 90 } : { x: 12, y: 80 }; } },
  { b: 'The studio', p: 'Our games, the chat and the people are in these tabs. The chat and the people are for Tadpoles and up.', at: () => { const r = $('#studio').getBoundingClientRect(); return r.width ? { x: r.right + 12, y: r.top } : { x: 12, y: 80 }; } },
  { b: 'Zoom without end', p: 'Scroll or pinch to zoom. Every circle opens into the next layer, out to all of Froglet and in to a single line. A dashed circle is a door to the same thing somewhere else, in any map; follow it and keep going. Click to read; Escape goes up.', at: () => { const r = $('#stage').getBoundingClientRect(); return { x: r.left + r.width / 2 - 150, y: r.top + r.height * 0.62 }; } },
  { b: 'Search everything', p: 'Press / and type any name: a vessel, a system, a person, a decision. It searches every map at once.', at: () => { const r = $('#findwrap').getBoundingClientRect(); return { x: r.left, y: r.bottom + 10 }; } },
  { b: 'The soundtrack', p: "The game's own music plays here. Add your own tracks with Add music; they stay in this browser.", at: () => { const r = $('#player').getBoundingClientRect(); return r.width ? { x: r.right + 12, y: r.top } : { x: 12, y: 80 }; } },
];
function coach(i) {
  const c = $('#coach'); if (i >= TIPS.length) { c.hidden = true; return; }
  if (c.parentNode !== document.body) document.body.appendChild(c); // over the rail and the map alike (a tip sat under the drawer)
  const t = TIPS[i], at = t.at(), sr = $('#stage').getBoundingClientRect();
  c.innerHTML = `<span class="cap">Tip ${i + 1} of ${TIPS.length}</span><b>${esc(t.b)}</b><p>${esc(t.p)}</p><div class="row"><button class="linkish" type="button" data-end>End tour</button><button class="cta" type="button" style="height:36px">${i + 1 < TIPS.length ? 'Next' : 'Done'}</button></div>`;
  c.hidden = false;
  c.style.position = 'fixed';
  c.style.left = clamp(at.x, 12, innerWidth - 312) + 'px'; c.style.top = clamp(at.y, 12, innerHeight - 210) + 'px';
  c.querySelector('.cta').onclick = () => coach(i + 1);
  c.querySelector('[data-end]').onclick = () => (c.hidden = true);
  void sr;
}
$('#guide').onclick = () => intro();

/* ------------------------------------------------------------------ start */
FA.start = async function start() {
  addEventListener('resize', resize); if (window.ResizeObserver) new ResizeObserver(resize).observe($('#stage')); resize();
  try { A.atlas = await getJSON('views/atlas.json'); } catch (e) { toast('The atlas data is not here (views/atlas.json).', 0); return; }
  const list = A.atlas.views.filter((v) => v.id !== 'code');
  await Promise.all(list.map(async (v) => { try { v.vj = await getJSON(v.file || `views/${v.id}/view.json`); if (v.vj.records && typeof v.vj.records !== 'string') return; A.views.push(v); A.byId[v.id] = v; } catch (_) {} }));
  A.views.sort((a, b) => (a.order || 99) - (b.order || 99));
  renderRail(); setTheme(theme);
  if (BASE) { const c = $('#classic'); c.href = BASE + 'index.html'; c.hidden = false; } // on the site, Garrett's classic page stays one click away
  const h = readHash(), last = store.get('last', null), seen = store.get('seen', 0);
  // the four views are how everything is seen (forms.js, web/FORMS.md); Dynamic first.
  setMode(FA.modes[h.m] ? h.m : FA.modes[store.get('view', 'dynamic')] ? store.get('view', 'dynamic') : 'dynamic', true);
  const w = !h.v && (h.w ? 'shelf:' + h.w : last && last.w);
  if (w) FA.goWorld(w);
  else {
    const vid = h.v && A.byId[h.v] ? h.v : last && A.byId[last.vid] ? last.vid : A.byId.onboarding ? 'onboarding' : A.views[0].id;
    await openView(vid, h.v ? h.n : last && last.vid === vid ? last.id : null);
  }
  if ((seen < 2 || h.welcome) && !h.v) intro();
  FA.audio && FA.audio.init();
};
})();
