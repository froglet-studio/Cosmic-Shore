/* WHAT A NODE SAYS ON THE TREE ITSELF (web/WEBSITE.md "Icons on the tree"). Shombith, 2026-12-13: the information the
   classic page kept in its right bar "should be on the tree itself, like icons, vessel icons, quest icons". Everything
   here is read from the records Garrett's build writes (VIEWS.md); nothing new is invented, only drawn:
   - what it is: its glyph (js/icons.js) and its tier or kind as a small kicker (ERA, ARC, VERB, Vessel ...);
   - its own art first: the vessel's icon, the ability's icon, the artifact, the pilot, the game's card (`vs`);
   - its state: the rim in the map's status colour (`st`, `view.json` status), dashed while it is open or dark;
   - its place in its parent's loop: the step it sits in (`loop.at`), how often a pass repeats it (`loop.reps`), and
     the holes still open inside it (children of kind hole);
   - what moves people through it (`loop.dv`, the drivers) and the elements it is made of (`vs.el`, a combo's `chain`),
     elements told by shape alone (UI_STYLE_GUIDE.md);
   - a loop's steps (`loop.ph`) round its ring, read clockwise and back to the first: Garrett's endless loop.
   forms.js's content() calls these; the engine (layout, sizes, Dynamic) is unchanged. */
(() => {
'use strict';
const { TAU, rgba, mix, clamp } = FA;
const A = FA.A, I = FA.icon;
// the art a node shows as itself, best first; then art that sets the scene behind it
const CREST = ['vessel_icon', 'ability_icon', 'artifact_icon', 'callsign_scene', 'game_icon', 'named_vessel', 'etherion', 'silhouette'];
const SCENE = ['game_card', 'named_game'];
const OPEN = new Set(['open', 'dark', 'missing', 'redo', 'nogame', 'queued', 'planned', 'proposed']);
const FALLBACK = { built: '#4fc1c6', done: '#4fc1c6', signed: '#5bd38a', part: '#f7c948', doing: '#58b4f0', building: '#58b4f0', queued: '#f7c948', open: '#e8452c', dark: '#e8452c', missing: '#e8452c', redo: '#f7c948' };
const ST_WORD = { built: 'Built', done: 'Done', signed: 'Signed off', part: 'In part', doing: 'In progress', building: 'Being built', queued: 'Queued', open: 'Open', dark: 'Not built', missing: 'Missing', redo: 'Redo', nogame: 'No game' };

const memo = new Map(); // one world (forms.js): every map's nodes are drawn together, so one memo, keyed by map and id
const picsOf = (v) => (Array.isArray(v) ? v : [v]).filter((p) => typeof p === 'string' && /\.(png|jpe?g|webp|gif|svg)$/i.test(p));
/* Everything a node shows about itself, worked out once per node. */
function info(vid, id) {
  const key = vid + '\u0003' + id; if (memo.has(key)) return memo.get(key);
  const r = FA.rec(vid, id), v = A.byId[vid], o = { glyph: I.of(vid, r), kicker: '', st: null, stCol: null, open: false, at: null, reps: 0, holes: 0, dv: [], els: [], chain: [], crest: null, scene: null };
  if (r) {
    const l = r.loop || {};
    o.kicker = l.term ? l.term : r.k === 'group' ? (r.kind ? FA.kindLabel(vid, r.kind, true) : '') : r.k && r.k !== 'root' ? FA.kindLabel(vid, r.k) : '';
    if (o.kicker && String(r.n || '').toLowerCase().startsWith(o.kicker.toLowerCase())) o.kicker = ''; // "Time: built" needs no "Time" over it
    if (r.st && typeof r.st === 'string') { const pal = (v && v.vj.status) || {}; o.st = r.st; o.stCol = pal[r.st] || FALLBACK[r.st] || null; o.open = OPEN.has(r.st); }
    const an = FA.analytics && FA.analytics.status(vid, id); // what Froglet Analytics has received (js/analytics.js)
    if (an) { o.st = an.key; o.stCol = an.col; o.open = an.open; o.word = an.word; }
    const p = r.p && FA.rec(vid, r.p);
    if (typeof l.at === 'number' && p && p.loop && Array.isArray(p.loop.ph) && l.at < p.loop.ph.length) o.at = l.at;
    const reps = parseInt(l.reps, 10); if (reps > 1) o.reps = reps;
    o.dv = (l.dv || []).filter((d) => I.DRIVERS.has(d)).slice(0, 4);
    const vs = r.vs || {};
    if (typeof vs.el === 'string' && I.ELEMENTS[vs.el]) o.els = [vs.el];
    if (Array.isArray(vs.chain)) o.chain = vs.chain.filter((e) => I.ELEMENTS[e]).slice(0, 6);
    for (const k of CREST) { const q = picsOf(vs[k]); if (q.length) { o.crest = q[0]; break; } }
    if (!o.crest && r.img) o.crest = r.img;
    for (const k of SCENE) { const q = picsOf(vs[k]); if (q.length) { o.scene = q[0]; break; } }
    const R = A.recs[vid];
    if (R && r.k !== 'group') for (const k of [...(r.c || []), ...(r._k || [])]) { const q = R[k]; if (q && q.k === 'hole' && q.st !== 'built') o.holes++; }
  }
  memo.set(key, o); return o;
}
// a map that has just loaded is worked out again (its records were not there before)
function forget(vid) { const pre = vid + '\u0003'; for (const k of [...memo.keys()]) if (k.startsWith(pre)) memo.delete(k); }
/* The order a node's pictures are tried in: its own icon first, the scene's art last (forms.js ownPics). */
function order(vs) {
  const keys = Object.keys(vs || {}), rank = (k) => { const i = CREST.indexOf(k); if (i >= 0) return i; const j = SCENE.indexOf(k); return j >= 0 ? 50 + j : 20; };
  return keys.sort((a, b) => rank(a) - rank(b));
}

const g = FA.g;
const ink = (T, a) => rgba(T.tx, a);
/* A glass orb: the colour of what it is, lit from the upper left, a darker edge, so the tree reads as objects. */
function orb(cx, cy, r, col, T, leaf) {
  const base = T.light ? mix(col, '#ffffff', 0.5) : mix(col, T.bg, leaf ? 0.42 : 0.6);
  g.fillStyle = base; g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.fill();
  if (r < 9) return;
  const gr = g.createRadialGradient(cx - r * 0.35, cy - r * 0.45, r * 0.05, cx, cy, r);
  gr.addColorStop(0, rgba(T.light ? '#ffffff' : mix(col, '#ffffff', 0.35), T.light ? 0.55 : 0.32));
  gr.addColorStop(0.55, rgba(col, 0));
  gr.addColorStop(1, rgba(T.bg2, T.light ? 0.08 : 0.42));
  g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.fill();
}
/* The rim says the state: the status colour, dashed while it is open. Returns true when it drew one. */
function rim(cx, cy, r, o, portal, T) {
  if (portal || !o.stCol || r < 4) return false;
  g.save(); g.strokeStyle = rgba(o.stCol, 0.95); g.lineWidth = r > 60 ? 2.2 : 1.5;
  if (o.open) g.setLineDash([Math.max(3, r * 0.06), Math.max(3, r * 0.05)]);
  g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.stroke(); g.restore(); return true;
}
/* The glyph in the middle of a node with no art of its own. */
function glyph(o, cx, cy, size, T, bg) { I.draw(g, o.glyph, cx, cy, size, ink(T, 0.9), bg ? { bg: rgba(T.bg2, 0.62), pad: 0.66 } : null); }
/* Small caps over the name: what it is. */
function kicker(o, cx, y, px, maxW, T, align) {
  const t = String(o.kicker || '').toUpperCase(); if (!t || px < 8) return;
  g.save(); g.font = FA.font(px, 600); if (g.letterSpacing !== undefined) g.letterSpacing = (px * 0.16).toFixed(1) + 'px';
  g.fillStyle = rgba(T.tx2, 0.95); g.textAlign = align || 'center'; g.textBaseline = 'middle'; g.fillText(FA.fit(t, maxW), cx, y); g.restore();
}
/* Badges on the rim: the step of the parent's loop (top left), the open holes (top right), the repeats (bottom right),
   the element (bottom left). Sized to the node, never bigger than a fingertip. */
function badges(o, cx, cy, r, T) {
  if (r < 20) return;
  const b = clamp(r * 0.13, 7, 13), at = (deg) => [cx + Math.cos((deg * Math.PI) / 180) * r * 0.86, cy + Math.sin((deg * Math.PI) / 180) * r * 0.86];
  const fs = Math.max(8.5, b * 1.05);
  if (o.at !== null) {
    const [x, y] = at(-135); g.fillStyle = rgba(T.bg2, 0.92); g.beginPath(); g.arc(x, y, b, 0, TAU); g.fill();
    g.strokeStyle = rgba(T.a1, 0.9); g.lineWidth = 1.3; g.stroke();
    g.font = FA.font(fs, 700); g.fillStyle = T.tx; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(o.at + 1), x, y + 0.5);
  }
  if (o.holes) {
    const [x, y] = at(-45), red = '#e8452c';
    g.save(); g.translate(x, y); g.rotate(Math.PI / 4); g.fillStyle = red; g.fillRect(-b * 0.82, -b * 0.82, b * 1.64, b * 1.64); g.restore();
    g.font = FA.font(fs * 0.95, 700); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(o.holes), x, y + 0.5);
  }
  if (o.reps) {
    const [x, y] = at(45), t = '×' + o.reps; g.font = FA.font(fs * 0.9, 600); const w = g.measureText(t).width + b * 0.9;
    g.fillStyle = rgba(T.bg2, 0.9); g.beginPath(); g.roundRect(x - w / 2, y - b * 0.75, w, b * 1.5, 2); g.fill();
    g.strokeStyle = rgba(T.tx2, 0.5); g.lineWidth = 1; g.stroke(); g.fillStyle = T.tx; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, x, y + 0.5);
  }
  if (o.els.length) { const [x, y] = at(135); I.draw(g, I.ELEMENTS[o.els[0]], x, y, b * 1.7, ink(T, 0.95), { bg: rgba(T.bg2, 0.92), pad: 0.62 }); }
}
/* An open node's header line, under its name: what it is, then its step, holes and repeats as small chips. */
function header(o, cx, y, px, maxW, T) {
  if (px < 8) return;
  const parts = [];
  if (o.kicker) parts.push({ t: String(o.kicker).toUpperCase(), c: T.tx2 });
  if (o.st && o.stCol) parts.push({ t: stWord(o).toUpperCase(), c: o.stCol, dot: true });
  if (o.at !== null) parts.push({ t: 'STEP ' + (o.at + 1), c: T.a1 });
  if (o.holes) parts.push({ t: o.holes + (o.holes > 1 ? ' HOLES' : ' HOLE'), c: '#e8452c', dia: true });
  if (o.reps) parts.push({ t: '×' + o.reps + ' A PASS', c: T.tx2 });
  if (!parts.length) return;
  g.save(); g.font = FA.font(px, 600); if (g.letterSpacing !== undefined) g.letterSpacing = (px * 0.14).toFixed(1) + 'px';
  const pad = px * 1.6, mark = px * 0.9, ws = parts.map((q) => g.measureText(q.t).width + (q.dot || q.dia ? mark : 0));
  let w = ws.reduce((a, b) => a + b, 0) + pad * (parts.length - 1);
  while (w > maxW && parts.length > 1) { w -= ws.pop() + pad; parts.pop(); }
  let x = cx - w / 2; g.textBaseline = 'middle'; g.textAlign = 'left';
  parts.forEach((q, i) => {
    if (i) { g.fillStyle = rgba(T.tx2, 0.5); g.beginPath(); g.arc(x - pad / 2, y, px * 0.12, 0, TAU); g.fill(); }
    if (q.dot) { g.fillStyle = q.c; g.beginPath(); g.arc(x + px * 0.3, y, px * 0.3, 0, TAU); g.fill(); x += mark; }
    if (q.dia) { g.save(); g.translate(x + px * 0.3, y); g.rotate(Math.PI / 4); g.fillStyle = q.c; g.fillRect(-px * 0.28, -px * 0.28, px * 0.56, px * 0.56); g.restore(); x += mark; }
    g.fillStyle = q.c; g.fillText(q.t, x, y + 0.5); x += g.measureText(q.t).width + pad;
  });
  g.restore();
}
/* A row of small glyphs: the drivers, or a combo's elements in order with a chevron between them. */
function row(list, cx, y, size, T, chain) {
  if (!list.length || size < 8) return;
  const gap = size * (chain ? 0.55 : 0.35), w = list.length * size + (list.length - 1) * gap; let x = cx - w / 2 + size / 2;
  list.forEach((n, i) => {
    I.draw(g, chain ? I.ELEMENTS[n] : n, x, y, size, ink(T, chain ? 0.92 : 0.72), chain ? null : { lw: 1.5 });
    if (chain && i < list.length - 1) { const c = x + size / 2 + gap / 2; g.strokeStyle = ink(T, 0.45); g.lineWidth = 1.2; g.beginPath(); g.moveTo(c - gap * 0.18, y - size * 0.2); g.lineTo(c + gap * 0.12, y); g.lineTo(c - gap * 0.18, y + size * 0.2); g.stroke(); }
    x += size + gap;
  });
}
/* Text along an arc, centred on angle `am`, upright on both halves of the circle. */
function arcText(text, cx, cy, r, am, px, maxA, col) {
  g.font = FA.font(px, 600); let t = String(text); const sp = px * 0.06;
  const width = (s) => [...s].reduce((q, ch) => q + g.measureText(ch).width + sp, -sp);
  while (t.length > 3 && width(t) / r > maxA) t = t.slice(0, -2).replace(/\s+$/, '') + '…';
  const flip = Math.sin(am) > 0.12, tot = width(t) / r, dir = flip ? -1 : 1; let a = am - (dir * tot) / 2;
  g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const ch of t) { const w = g.measureText(ch).width + sp, m = a + (dir * w) / 2 / r; g.save(); g.translate(cx + Math.cos(m) * r, cy + Math.sin(m) * r); g.rotate(m + (flip ? -Math.PI / 2 : Math.PI / 2)); g.fillText(ch, 0, 0); g.restore(); a += (dir * w) / r; }
}
/* A loop's steps round the inside of its rim, clockwise from the top and back to the first: the endless loop. Each step
   is an arc with its number and name; a diamond marks where one step hands to the next; the arcs point the way round. */
function track(ph, cx, cy, br, T, col) {
  const n = ph.length; if (n < 2 || br < 90) return;
  const R = br * 0.925, px = clamp(br * 0.03, 0, 15), seg = TAU / n, gap = Math.min(0.06, seg * 0.12), lw = Math.max(1, Math.min(2.4, br / 260));
  g.save(); g.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const a0 = -Math.PI / 2 + i * seg + gap, a1 = a0 + seg - 2 * gap;
    g.strokeStyle = rgba(col, 0.55); g.lineWidth = lw; g.beginPath(); g.arc(cx, cy, R, a0, a1); g.stroke();
    // the way round: a chevron at the end of each step's arc
    const ah = Math.max(4, lw * 3.2), ex = cx + Math.cos(a1) * R, ey = cy + Math.sin(a1) * R, tx = -Math.sin(a1), ty = Math.cos(a1), nx = Math.cos(a1), ny = Math.sin(a1);
    g.beginPath(); g.moveTo(ex - tx * ah + nx * ah * 0.6, ey - ty * ah + ny * ah * 0.6); g.lineTo(ex, ey); g.lineTo(ex - tx * ah - nx * ah * 0.6, ey - ty * ah - ny * ah * 0.6); g.stroke();
    // where the step begins: a diamond with its number
    const b = -Math.PI / 2 + i * seg, dx = cx + Math.cos(b) * R, dy = cy + Math.sin(b) * R, d = Math.max(5, px * 0.62);
    g.save(); g.translate(dx, dy); g.rotate(b + Math.PI / 4); g.fillStyle = rgba(T.bg2, 0.95); g.fillRect(-d, -d, 2 * d, 2 * d); g.strokeStyle = rgba(col, 0.95); g.lineWidth = 1.3; g.strokeRect(-d, -d, 2 * d, 2 * d); g.restore();
    if (px >= 8) { g.font = FA.font(px * 0.82, 700); g.fillStyle = T.tx; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(i + 1), dx, dy + 0.5); }
    if (px >= 8.5) arcText(ph[i], cx, cy, R - px * 1.15, -Math.PI / 2 + (i + 0.5) * seg, px, seg - 3 * gap - (d * 2.4) / R, rgba(T.tx, 0.86));
  }
  g.restore();
}
/* A text card's facts, as the classic page's right bar listed them: each field of the record (`f`), label and value,
   wrapped, as many as fit. Returns the height used. */
function facts(r, x, y, w, h, fs, T) {
  const list = (r && r.f || []).filter((q) => Array.isArray(q) && q[1] !== null && q[1] !== undefined && q[1] !== '' && q[1] !== '—');
  if (!list.length || fs < 8.5 || h < fs * 2 || w < 160) return 0;
  const lw = Math.min(150, w * 0.28), vw = w - lw - fs, lh = fs * 1.38; let yy = y;
  g.strokeStyle = rgba(T.tx2, 0.25); g.lineWidth = 1; g.beginPath(); g.moveTo(x, yy); g.lineTo(x + w, yy); g.stroke(); yy += fs * 0.7;
  for (const [k, v] of list) {
    const val = String(Array.isArray(v) ? v.join(', ') : v).replace(/\*\*|`/g, '');
    g.font = FA.font(fs, 400, true); const ws = val.split(/\s+/), lines = []; let line = '';
    for (const wd of ws) { const t = line ? line + ' ' + wd : wd; if (g.measureText(t).width > vw && line) { lines.push(line); line = wd; } else line = t; }
    if (line) lines.push(line);
    const room = Math.floor((y + h - yy) / lh); if (room < 1) break;
    const show = lines.slice(0, Math.min(room, 4)); if (show.length < lines.length) show[show.length - 1] = FA.fit(show[show.length - 1] + ' …', vw);
    g.save(); g.font = FA.font(fs * 0.78, 600); if (g.letterSpacing !== undefined) g.letterSpacing = (fs * 0.1).toFixed(1) + 'px';
    g.fillStyle = rgba(T.tx2, 0.95); g.textAlign = 'left'; g.textBaseline = 'top'; g.fillText(FA.fit(String(k).toUpperCase(), lw - 6), x, yy + fs * 0.18); g.restore();
    g.font = FA.font(fs, 400, true); g.fillStyle = rgba(T.tx, 0.9); g.textAlign = 'left'; g.textBaseline = 'top';
    show.forEach((t, i) => g.fillText(t, x + lw + fs, yy + i * lh));
    yy += show.length * lh + fs * 0.45;
  }
  return yy - y;
}
/* A status word for the grid's text cards. */
const stWord = (o) => o.word || (o.st ? ST_WORD[o.st] || o.st : '');
FA.marks = { info, forget, order, orb, rim, glyph, kicker, header, badges, row, track, facts, stWord, arcText };
})();
