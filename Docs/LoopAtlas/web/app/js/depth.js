/* DEPTH: circles inside circles, zoomed without end (web/WEBSITE.md). The camera is core.js's: zoom far enough into a
   circle and it becomes the frame; zoom out and its parent does. A circle that holds things is glass, lit at its rim; a
   thing with nothing inside is a solid gem. The circle you are in wears a dial and shows its core (design 8, the circuit
   mandala) wired to what it holds. Stars stream past only while you zoom, and a gauge on the left shows how deep you are.
   Calm by rule (Shombith, 2026-12-12: no information overload): only the circle you are in and what it holds are named;
   deeper names appear as you zoom to them. Nothing moves for show: the core's outer ring turns slowly, and stops under
   reduced motion. */
(() => {
'use strict';
const { TAU, S, rgba, mix, RM } = FA;
let list = [], focus = null, gauge = [];
const hash = (s) => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
const STARS = Array.from({ length: 150 }, (_, i) => ({ a: (hash('a' + i) % 6283) / 1000, z: (hash('z' + i) % 1000) / 1000, s: 0.5 + (hash('s' + i) % 100) / 90 }));

function hit(x, y) {
  const u = x - S.W / 2, v = y - S.H / 2;
  for (let i = list.length - 1; i >= 0; i--) { const n = list[i]; if (n.r < 4) continue; if ((u - n.u) ** 2 + (v - n.v) ** 2 <= n.r * n.r) return { id: n.id, key: n.id + '@' + n.depth, inst: n }; }
  return null;
}

FA.mode({
  id: 'depth', name: 'Depth', blurb: 'Circles inside circles, zoomed without end',
  hint: 'Scroll to zoom  ·  click a circle to go in  ·  Esc goes back up',
  enter(path) { if (!FA.camLive) FA.camJump(path); FA.camLive = true; },
  go(path) { const leaf = !FA.kids(S.vid, path[path.length - 1]).length; FA.camFlyTo(path, leaf ? 0.78 : 1); },
  wheel(dy, x, y) {
    let f = Math.exp(-dy * 0.0016);
    if (f > 1) { // zooming in: a leaf stops at reading size, a gap at three screens; a circle with things inside never stops
      const h = hit(x, y), big = Math.max(S.W, S.H), k = FA.cam.ts / FA.cam.s;
      const inKid = h && h.inst.kids && h.inst.kids.some((c) => (x - S.W / 2 - c.u) ** 2 + (y - S.H / 2 - c.v) ** 2 < c.r * c.r);
      const leaf = h && !FA.kids(S.vid, h.id).length;
      const cap = !h ? FA.fitR() : leaf ? 0.8 * Math.min(S.W, S.H) : inKid ? Infinity : 3 * big;
      if (h || cap !== Infinity) { const r = (h ? h.inst.r : list[0].r) * k; f = Math.min(f, Math.max(1, cap / r)); }
    }
    FA.camZoom(f, x - S.W / 2, y - S.H / 2);
  },
  drag(dx, dy) { FA.camPan(dx, dy); },
  hover(x, y) { const m = gaugeAt(x, y); if (m) return { id: m.id, key: 'g' + m.i, gauge: m }; return hit(x, y); },
  click(x, y) {
    const m = gaugeAt(x, y); if (m) { const p = S.focus.slice(0, m.i + 1); FA.select(p[p.length - 1], p); FA.go(p); return; }
    const h = hit(x, y);
    if (!h) { FA.select(S.focus[S.focus.length - 1], S.focus); return; }
    const p = FA.instPath(h.inst); FA.select(h.id, p);
    if (h.inst !== focus) FA.go(p);
  },
  key(e) {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft' && e.key !== 'Tab') return false;
    const ks = (focus && focus.kids) || []; if (!ks.length) return false;
    const sorted = [...ks].sort((a, b) => Math.atan2(a.v - focus.v, a.u - focus.u) - Math.atan2(b.v - focus.v, b.u - focus.u));
    let i = sorted.findIndex((k) => k.id === S.sel); i = (i + ((e.key === 'ArrowLeft' || e.shiftKey) ? -1 : 1) + sorted.length) % sorted.length;
    FA.select(sorted[i].id, FA.instPath(sorted[i])); return true;
  },
  frame(g, t, dt) {
    const moving = FA.camStep(dt), T = FA.T(), W = S.W, H = S.H, cx = W / 2, cy = H / 2, vid = S.vid, minD = Math.min(W, H), big = Math.max(W, H);
    const dl = FA.depthLog();
    stars(g, T, cx, cy, dl);
    list = FA.walk({ cull: (u, v, r) => u + r > -cx && u - r < cx && v + r > -cy && v - r < cy, minR: 1.2, minParent: 10 });
    focus = list[0];
    for (const n of list) if (n.depth > focus.depth && n.r >= 0.3 * minD && Math.hypot(n.u, n.v) < n.r * 0.92) focus = n;
    if (!FA.cam.fly) FA.setFocus(FA.instPath(focus));
    if (S.ptr && !(S.hover && S.hover.gauge)) S.hover = hit(S.ptr[0], S.ptr[1]); // the map moved under a still pointer
    const fd = focus.depth, light = T.light, hov = S.hover && S.hover.inst;

    for (const n of list) {
      const x = cx + n.u, y = cy + n.v, r = n.r, d = n.depth - fd;
      if (r < 1.2) continue;
      const col = FA.colour(vid, n.id);
      if (FA.kids(vid, n.id).length) glass(g, T, x, y, r, col, d, big); else gem(g, T, x, y, r, col, d);
      if (n === focus) { dial(g, T, x, y, r, col, big); core(g, T, n, x, y, r, t); }
    }
    if (hov && hov !== focus && hov.r < big) { // a hover lights the rim from inside, and names the circle if it was not
      const x = cx + hov.u, y = cy + hov.v, col = FA.colour(vid, hov.id);
      g.save(); g.globalCompositeOperation = light ? 'source-over' : 'lighter';
      const gr = g.createRadialGradient(x, y, hov.r * 0.86, x, y, hov.r * 1.14); gr.addColorStop(0, rgba(col, 0)); gr.addColorStop(0.55, rgba(col, light ? 0.22 : 0.3)); gr.addColorStop(1, rgba(col, 0));
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, hov.r * 1.14, 0, TAU); g.fill(); g.restore();
      g.lineWidth = 1.8; g.strokeStyle = rgba(mix(col, T.light ? '#000000' : '#ffffff', 0.25), 0.95); g.beginPath(); g.arc(x, y, hov.r, 0, TAU); g.stroke();
    }
    const sel = S.sel && list.find((n) => n.id === S.sel && n !== list[0] && n !== focus && n.r < big * 0.9);
    if (sel) reticle(g, cx + sel.u, cy + sel.v, sel.r, T.a1);
    labels(g, T, cx, cy, fd, hov);
    drawGauge(g, T, dl);
    return moving || (!RM && focus && focus.kids && focus.kids.length > 0 && focus.r > 60 && focus.r < big * 1.6);
  },
});

/* ------------------------------------------------------------------ the circles */
function glass(g, T, x, y, r, col, d, big) { // a container: clear in the middle, coloured toward the rim, lit at the top left
  const light = T.light, a = (light ? 0.13 : 0.11) * (d < 0 ? 0.65 : 1);
  if (r > 18 && r < 2.2 * big) { g.fillStyle = light ? 'rgba(40,20,60,.06)' : 'rgba(0,0,10,.34)'; g.beginPath(); g.arc(x + r * 0.02, y + r * 0.045, r, 0, TAU); g.fill(); }
  if (r > 12) {
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, rgba(col, a * 0.45)); gr.addColorStop(0.7, rgba(col, a * 0.8)); gr.addColorStop(0.93, rgba(col, a * 2.1)); gr.addColorStop(1, rgba(col, a * 1.1));
    g.fillStyle = gr;
  } else g.fillStyle = rgba(col, a * 1.5);
  g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  const rim = d < 0 ? 0.3 : d === 0 ? 0.78 : Math.max(0.24, 0.66 - (d - 1) * 0.14);
  g.lineWidth = r > 80 ? 1.3 : 1; g.strokeStyle = rgba(col, rim); g.stroke();
  if (r > 26 && r < 2.2 * big) { // specular: a short bright arc on the upper left, and a fainter inner line
    const sp = g.createLinearGradient(x - r, y - r, x, y); sp.addColorStop(0, rgba(light ? '#ffffff' : T.tx, light ? 0.8 : 0.34)); sp.addColorStop(1, rgba(light ? '#ffffff' : T.tx, 0));
    g.strokeStyle = sp; g.lineWidth = Math.min(2.2, 0.8 + r * 0.006); g.beginPath(); g.arc(x, y, r - 2, Math.PI * 1.02, Math.PI * 1.6); g.stroke();
    if (r > 50) { g.lineWidth = 1; g.strokeStyle = rgba(col, rim * 0.28); g.beginPath(); g.arc(x, y, r * 0.965, 0, TAU); g.stroke(); }
  }
}
function gem(g, T, x, y, r, col, d) { // a thing with nothing inside: a small solid world, lit from the upper left
  const light = T.light, al = d < 0 ? 0.5 : 0.9, big = Math.min(1, Math.max(0, (r - 60) / 90)); // big: up close it calms into a lit panel you can read on
  if (r > 6) {
    const gr = g.createRadialGradient(x - r * 0.38 * (1 - big * 0.6), y - r * 0.42 * (1 - big * 0.6), r * 0.06, x, y, r);
    if (light) { gr.addColorStop(0, rgba(mix(col, '#ffffff', 0.75 + big * 0.12), al)); gr.addColorStop(0.6, rgba(mix(col, '#ffffff', 0.35 + big * 0.4), al)); gr.addColorStop(1, rgba(mix(col, '#2a2040', 0.2 - big * 0.1), al)); }
    else { gr.addColorStop(0, rgba(mix(col, '#ffffff', 0.3 - big * 0.18), al)); gr.addColorStop(0.5, rgba(mix(col, T.bg, 0.5 + big * 0.2), al)); gr.addColorStop(1, rgba(mix(col, T.bg2, 0.82), al)); }
    g.fillStyle = gr;
  } else g.fillStyle = rgba(light ? mix(col, '#ffffff', 0.3) : mix(col, T.bg, 0.3), al);
  g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  g.lineWidth = 1; g.strokeStyle = rgba(col, d < 0 ? 0.35 : 0.75); g.stroke();
  if (big > 0) { g.lineWidth = 1; g.strokeStyle = rgba(col, 0.22 * big); g.beginPath(); g.arc(x, y, r - 6, 0, TAU); g.stroke(); }
  if (r > 14 && !light && big < 1) { g.fillStyle = rgba('#ffffff', 0.22 * (1 - big)); g.beginPath(); g.ellipse(x - r * 0.36, y - r * 0.44, r * 0.2, r * 0.11, -0.7, 0, TAU); g.fill(); }
}
function dial(g, T, x, y, r, col, big) { // the circle you are in wears a bezel of fine ticks, like an instrument
  if (r > big * 1.25 || r < 80) return;
  const k = r + 9, light = T.light;
  g.save(); g.lineWidth = 1;
  g.strokeStyle = rgba(T.tx2, light ? 0.4 : 0.26); g.beginPath();
  for (let i = 0; i < 72; i++) { const a = (i / 72) * TAU, l = i % 18 === 0 ? 8 : i % 6 === 0 ? 4.5 : 2.2; g.moveTo(x + Math.cos(a) * k, y + Math.sin(a) * k); g.lineTo(x + Math.cos(a) * (k + l), y + Math.sin(a) * (k + l)); }
  g.stroke();
  g.strokeStyle = rgba(col, light ? 0.3 : 0.18); g.beginPath(); g.arc(x, y, k + 13, 0, TAU); g.stroke();
  g.restore();
}
function core(g, T, n, x, y, r, t) { // the circuit mandala: rings at the heart, traces routed out to what it holds
  const L = n.L || FA.layout(S.vid, n.id), c = L.core, kx = x + c.x * r, ky = y + c.y * r, kr = Math.min(10, Math.max(4, r * 0.015));
  if (!n.kids || !n.kids.length || r < 60) return;
  const light = T.light, hovId = S.hover && S.hover.inst && S.hover.inst.par === n ? S.hover.inst : null;
  const cx2 = (k) => k.u + S.W / 2, cy2 = (k) => k.v + S.H / 2;
  const route = (k) => { // out along the nearest 45-degree line, then straight to the rim: a printed-circuit trace
    const tx = cx2(k), ty = cy2(k), dx = tx - kx, dy = ty - ky, d = Math.hypot(dx, dy); if (d < kr * 4 + k.r) return null;
    const q = Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) * (Math.PI / 4), l1 = Math.min(d * 0.42, kr * 3.4 + d * 0.18);
    const bx = kx + Math.cos(q) * l1, by = ky + Math.sin(q) * l1, bl = Math.hypot(tx - bx, ty - by); if (bl < k.r + 2) return null;
    return [kx + Math.cos(q) * kr * 3, ky + Math.sin(q) * kr * 3, bx, by, tx - (k.r * (tx - bx)) / bl, ty - (k.r * (ty - by)) / bl];
  };
  const routes = n.kids.filter((k) => k.r >= 5).map((k) => [k, route(k)]).filter((a) => a[1]);
  g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
  g.lineWidth = 1.1; g.strokeStyle = rgba(T.a1, light ? 0.36 : 0.24); g.beginPath();
  for (const [, p] of routes) { g.moveTo(p[0], p[1]); g.lineTo(p[2], p[3]); g.lineTo(p[4], p[5]); }
  g.stroke();
  g.fillStyle = rgba(T.a1, light ? 0.6 : 0.5);
  for (const [, p] of routes) { g.beginPath(); g.arc(p[2], p[3], 1.3, 0, TAU); g.fill(); g.beginPath(); g.arc(p[4], p[5], 1.9, 0, TAU); g.fill(); }
  const hr = hovId && routes.find((a) => a[0] === hovId);
  if (hr) { const p = hr[1]; g.save(); if (!light) { g.globalCompositeOperation = 'lighter'; g.shadowColor = T.a1; g.shadowBlur = 8; } g.lineWidth = 1.8; g.strokeStyle = rgba(T.a1, 0.9); g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(p[2], p[3]); g.lineTo(p[4], p[5]); g.stroke(); g.restore(); }
  // the rings: a segmented outer ring that turns slowly, a fine ring with eight spokes, and the lit heart
  const spin = RM ? 0 : t * 0.08, R3 = kr * 3.2;
  g.lineWidth = 1.6; g.strokeStyle = rgba(T.a1, light ? 0.7 : 0.55);
  for (let i = 0; i < 12; i++) { const a0 = spin + (i / 12) * TAU; g.beginPath(); g.arc(kx, ky, R3, a0 + 0.06, a0 + TAU / 12 - 0.06 - (i % 3 === 0 ? 0.18 : 0)); g.stroke(); }
  g.lineWidth = 1; g.strokeStyle = rgba(T.a1, light ? 0.5 : 0.35); g.beginPath(); g.arc(kx, ky, kr * 2.1, 0, TAU); g.stroke();
  g.beginPath(); for (let i = 0; i < 8; i++) { const a = (i / 8) * TAU; g.moveTo(kx + Math.cos(a) * kr * 1.35, ky + Math.sin(a) * kr * 1.35); g.lineTo(kx + Math.cos(a) * kr * 2.1, ky + Math.sin(a) * kr * 2.1); } g.stroke();
  if (!light) { g.globalCompositeOperation = 'lighter'; const gr = g.createRadialGradient(kx, ky, 0, kx, ky, kr * 4); gr.addColorStop(0, rgba(T.a1, 0.4)); gr.addColorStop(1, rgba(T.a1, 0)); g.fillStyle = gr; g.beginPath(); g.arc(kx, ky, kr * 4, 0, TAU); g.fill(); g.globalCompositeOperation = 'source-over'; }
  g.fillStyle = light ? T.a1 : mix(T.a1, '#ffffff', 0.5); g.beginPath(); g.arc(kx, ky, kr, 0, TAU); g.fill();
  g.restore();
}
function reticle(g, x, y, r, col) { // four corner brackets, the froglet.games selection mark
  const k = r + 6, l = Math.min(18, r * 0.35);
  g.strokeStyle = col; g.lineWidth = 1.6; g.beginPath();
  for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { g.moveTo(x + sx * k, y + sy * (k - l)); g.lineTo(x + sx * k, y + sy * k); g.lineTo(x + sx * (k - l), y + sy * k); }
  g.stroke();
}

/* ------------------------------------------------------------------ depth you can feel */
function stars(g, T, cx, cy, dl) { // still while you are still; streaming outward as you zoom in, inward as you zoom out
  const R = Math.hypot(cx, cy), col = T.light ? T.tx2 : T.tx;
  for (const s of STARS) {
    const p = (((s.z + dl * 0.32) % 1) + 1) % 1, rr = R * 0.04 * Math.exp(p * 3.4), a = Math.sin(p * Math.PI) * (T.light ? 0.25 : 0.45);
    if (rr > R * 1.1) continue;
    g.fillStyle = rgba(col, a); g.beginPath(); g.arc(cx + Math.cos(s.a) * rr, cy + Math.sin(s.a) * rr, s.s * (0.5 + p * 0.8), 0, TAU); g.fill();
  }
}
function drawGauge(g, T, dl) { // a scale down the left that scrolls as you zoom; one mark per layer, named on hover
  const H = S.H, x0 = 22, mid = H / 2, ppu = 46, top = 110, bot = H - 110;
  gauge = []; if (S.W < 760) return;
  const marks = FA.layerLog(S.focus);
  g.save(); g.lineWidth = 1;
  g.strokeStyle = rgba(T.tx2, T.light ? 0.3 : 0.18); g.beginPath(); g.moveTo(x0, top); g.lineTo(x0, bot); g.stroke();
  g.beginPath();
  for (let v = Math.ceil((dl - (mid - top) / ppu) * 2) / 2; v <= dl + (bot - mid) / ppu; v += 0.5) { const y = mid + (v - dl) * ppu; g.moveTo(x0, y); g.lineTo(x0 + 3.5, y); }
  g.stroke();
  g.textAlign = 'left'; g.textBaseline = 'middle';
  marks.forEach((v, i) => {
    const y = mid + (v - dl) * ppu; if (y < top - 2 || y > bot + 2) return;
    const on = i === marks.length - 1, hv = S.hover && S.hover.gauge && S.hover.gauge.i === i;
    g.fillStyle = on ? T.a1 : rgba(T.tx2, hv ? 1 : 0.7); g.beginPath(); g.arc(x0, y, on ? 3.4 : 2.4, 0, TAU); g.fill();
    let w = 14;
    if (hv) { g.font = FA.font(10.5, 600); FA.track(10.5); const name = FA.fit(String(FA.nameOf(S.vid, S.focus[i])).toUpperCase(), 180); g.fillStyle = rgba(T.tx, 0.95); g.fillText(name, x0 + 12, y); w = g.measureText(name).width + 16; FA.untrack(); }
    gauge.push({ i, id: S.focus[i], y, w });
  });
  g.fillStyle = T.a1; g.beginPath(); g.moveTo(x0 - 4, mid); g.lineTo(x0 - 11, mid - 4.5); g.lineTo(x0 - 11, mid + 4.5); g.closePath(); g.fill();
  g.restore();
}
function gaugeAt(x, y) { for (const m of gauge) if (x > 8 && x < 22 + Math.max(16, m.w) && Math.abs(y - m.y) < 9) return m; return null; }

/* ------------------------------------------------------------------ words: the circle you are in, and what it holds */
function labels(g, T, cx, cy, fd, hov) {
  const vid = S.vid, big = Math.max(S.W, S.H);
  // named: the circle you are in, what it holds, the context around you if it is large, deeper circles only once big
  const named = (n) => { const d = n.depth - fd; return d === 0 || d === 1 ? true : d < 0 ? n.r >= 70 : n.r >= 64; };
  const cand = list.filter((n) => n.r >= 24 && n.r < big * 1.6 && Math.abs(n.u) - n.r < cx && Math.abs(n.v) - n.r < cy && (named(n) || n === hov)).sort((a, b) => b.r - a.r).slice(0, 48);
  g.textBaseline = 'middle';
  const covered = new Set(), done = new Set(); // a circle labelled across its middle hides the labels of what is inside it
  for (const n of cand) {
    const r = FA.rec(vid, n.id); if (!r) continue;
    let under = false; for (let a = n.par; a; a = a.par) if (covered.has(a)) { under = true; break; }
    if (under && n !== hov) continue;
    const x = cx + n.u, y = cy + n.v, R = n.r, hasK = FA.kids(vid, n.id).length > 0, d = n.depth - fd;
    if (R < 96 && y < 70) continue; // under the trail and search
    const ink = rgba(T.tx, d < 0 ? 0.5 : 0.94), soft = rgba(T.tx2, d < 0 ? 0.45 : 0.85);
    if (hasK && R >= 96) { // the region's name around the top of its rim, with hairlines either side, the way a map does
      const px = Math.min(19, Math.max(10.5, R * 0.042)), rr = R - px * 1.15;
      g.fillStyle = ink; const span = FA.arcText(r.n, x, y, rr, px) || 0;
      g.strokeStyle = rgba(T.tx2, d < 0 ? 0.2 : 0.45); g.lineWidth = 1;
      const a0 = -Math.PI / 2 - span / 2 - 0.035, a1 = -Math.PI / 2 + span / 2 + 0.035, L = Math.min(0.32, 60 / rr);
      g.beginPath(); g.arc(x, y, rr, a0 - L, a0); g.stroke(); g.beginPath(); g.arc(x, y, rr, a1, a1 + L); g.stroke();
      done.add(n); continue;
    }
    const px = Math.min(16, Math.max(10, R * 0.16));
    g.font = FA.font(px, 600); if (px >= 12) FA.track(px); else FA.untrack();
    const name = String(r.n).toUpperCase();
    if (!hasK && R >= 120) { // a leaf drawn large: its title and its words
      const tp = Math.min(24, Math.max(15, R * 0.075)); g.font = FA.font(tp, 600); FA.track(tp);
      g.fillStyle = ink; const top = y - R * 0.4;
      const nl = FA.wrap(name, x, top, R * 1.4, tp * 1.15, 2);
      const text = r.d || r.body || r.hl || ''; FA.untrack();
      if (text) { const bp = Math.min(15, Math.max(12, R * 0.045)); g.font = FA.font(bp, 400, true); g.fillStyle = soft; FA.wrap(String(text).replace(/\*\*|`/g, ''), x, top + nl * tp * 1.15 + bp * 0.9, R * 1.45, bp * 1.45, Math.max(2, Math.min(9, Math.floor((R * 1.1) / (bp * 1.45)) - nl))); }
      covered.add(n); done.add(n); continue;
    }
    covered.add(n); done.add(n);
    g.fillStyle = ink;
    g.lineWidth = 3; g.strokeStyle = rgba(T.light ? '#ffffff' : T.bg2, hasK ? 0.7 : 0.45); g.lineJoin = 'round';
    const lines = []; { const words = name.split(/\s+/); let l = ''; for (const w of words) { const t2 = l ? l + ' ' + w : w; if (g.measureText(t2).width > R * 1.7 && l) { lines.push(l); l = w; } else l = t2; } lines.push(l); }
    const show = lines.slice(0, R > 40 ? 2 : 1); if (lines.length > show.length) show[show.length - 1] = FA.fit(show[show.length - 1] + ' ' + lines.slice(show.length).join(' '), R * 1.7);
    const y0 = y - ((show.length - 1) * px * 1.1) / 2;
    g.textAlign = 'center';
    show.forEach((l, i) => { const ll = FA.fit(l, R * 1.8); g.strokeText(ll, x, y0 + i * px * 1.1); g.fillText(ll, x, y0 + i * px * 1.1); });
  }
  if (hov && !done.has(hov)) tag(g, T, hov, cx, cy);
  FA.untrack();
}
function tag(g, T, n, cx, cy) { // a small circle you point at says its name in a quiet tag beside it
  const r = FA.rec(S.vid, n.id); if (!r) return;
  g.font = FA.font(11, 600); FA.track(11);
  const name = FA.fit(String(r.n).toUpperCase(), 260), w = g.measureText(name).width + 18, h = 24;
  let x = cx + n.u + n.r + 10; const y = cy + n.v;
  if (x + w > S.W - 12) x = cx + n.u - n.r - 10 - w;
  g.fillStyle = rgba(T.light ? '#ffffff' : T.bg2, 0.9); g.strokeStyle = rgba(T.a1, 0.55); g.lineWidth = 1;
  g.beginPath(); g.moveTo(x + 6, y - h / 2); g.lineTo(x + w, y - h / 2); g.lineTo(x + w, y + h / 2 - 6); g.lineTo(x + w - 6, y + h / 2); g.lineTo(x, y + h / 2); g.lineTo(x, y - h / 2 + 6); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = rgba(T.tx, 0.96); g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(name, x + 9, y + 0.5);
  FA.untrack();
}
})();
