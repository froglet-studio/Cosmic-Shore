/* RELIEF: the same map and the same camera as Depth, laid on a tilted table and lit (web/WEBSITE.md). Every circle is
   a plate standing on its parent, so the layers of the studio read as terraces; zooming in walks you down into them
   without end. Projection: the camera looks down at TILT from vertical, from D pixels away. */
(() => {
'use strict';
const { TAU, S, rgba, mix, clamp } = FA;
const TILT = 0.94, sn = Math.sin(TILT), cs = Math.cos(TILT);
let D = 1500, cx = 0, cy0 = 0, list = [], drawn = [], focus = null, B = null;

const P = (u, v, h) => { const k = D / (D - (v * sn + h * cs)); return [cx + u * k, cy0 + (v * cs - h * sn) * k, k]; };
function unproj(sx, sy, h = 0) {
  const X = sx - cx, Y = sy - cy0, den = D * cs + Y * sn;
  if (den <= 1) return [X * 8, -1e6];
  const v = (Y * (D - h * cs) + D * h * sn) / den; return [(X * (D - v * sn - h * cs)) / D, v];
}
const vClip = (h) => (0.9 * D - h * cs) / sn;
function ring(u, v, r, h, seg) { // the circle at height h, clipped in front of the near plane, projected
  const vc = vClip(h), pts = [];
  let prev = null;
  for (let i = 0; i <= seg; i++) {
    const a = (i / seg) * TAU, p = [u + Math.cos(a) * r, v + Math.sin(a) * r];
    if (prev) {
      const ip = prev[1] <= vc, ic = p[1] <= vc;
      if (ip !== ic) { const t = (vc - prev[1]) / (p[1] - prev[1]); pts.push([prev[0] + (p[0] - prev[0]) * t, vc]); }
    }
    if (p[1] <= vc && i < seg) pts.push(p);
    prev = p;
  }
  return { pts: pts.map(([a, b]) => P(a, b, h)), clipped: v + r > vc };
}
function hull(points) { // Andrew's monotone chain
  const p = points.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (let i = p.length - 1; i >= 0; i--) { const q = p[i]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  return lo.slice(0, -1).concat(up.slice(0, -1));
}
function poly(g, pts) { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); }
function inPoly(x, y, pts) { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const a = pts[i], b = pts[j]; if ((a[1] > y) !== (b[1] > y) && x < ((b[0] - a[0]) * (y - a[1])) / (b[1] - a[1]) + a[0]) c = !c; } return c; }
function hit(x, y) {
  for (let i = drawn.length - 1; i >= 0; i--) { const d = drawn[i]; if (d.cover ? true : d.top.length > 2 && inPoly(x, y, d.top)) return d.n === focus && d.cover ? null : { id: d.n.id, key: d.n.id + '@' + d.n.depth, inst: d.n }; }
  return null;
}

FA.mode({
  id: 'relief', name: 'Relief', blurb: 'The same map as lit terraces on a table',
  hint: 'Scroll to zoom  ·  drag to move  ·  click a plate to go to it  ·  Esc goes up',
  enter(path) { if (!FA.camLive) FA.camJump(path); FA.camLive = true; },
  go(path) { const leaf = !FA.kids(S.vid, path[path.length - 1]).length; FA.camFlyTo(path, leaf ? 0.7 : 0.95); },
  wheel(dy, x, y) {
    const [u, v] = unproj(x, y, 0); let f = Math.exp(-dy * 0.0016);
    if (f > 1) {
      const h = hit(x, y), k = FA.cam.ts / FA.cam.s, big = Math.max(S.W, S.H);
      const leaf = h && !FA.kids(S.vid, h.id).length;
      const inKid = h && h.inst.kids && h.inst.kids.some((c) => (u - c.u) ** 2 + (v - c.v) ** 2 < c.r * c.r);
      const cap = !h ? FA.fitR() : leaf ? 0.7 * Math.min(S.W, S.H) : inKid ? Infinity : 3 * big;
      if (cap !== Infinity) { const r = (h ? h.inst.r : list[0].r) * k; f = Math.min(f, Math.max(1, cap / r)); }
    }
    FA.camZoom(f, clamp(u, -S.W * 2, S.W * 2), clamp(v, -S.H * 3, S.H * 2));
  },
  drag(dx, dy, x, y) { const [u1, v1] = unproj(x - dx, y - dy, 0), [u2, v2] = unproj(x, y, 0); FA.camPan(clamp(u2 - u1, -400, 400), clamp(v2 - v1, -600, 600)); },
  hover: hit,
  click(x, y) {
    const h = hit(x, y);
    if (!h) { FA.select(S.focus[S.focus.length - 1], S.focus); return; }
    const p = FA.instPath(h.inst); FA.select(h.id, p); if (h.inst !== focus) FA.go(p);
  },
  key(e) {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return false;
    const ks = (focus && focus.kids) || []; if (!ks.length) return false;
    const sorted = [...ks].sort((a, b) => a.u - b.u || a.v - b.v);
    let i = sorted.findIndex((k) => k.id === S.sel); i = (i + (e.key === 'ArrowLeft' ? -1 : 1) + sorted.length) % sorted.length;
    FA.select(sorted[i].id, FA.instPath(sorted[i])); return true;
  },
  frame(g, t, dt) {
    const moving = FA.camStep(dt), T = FA.T(), W = S.W, H = S.H, vid = S.vid, minD = Math.min(W, H);
    cx = W / 2; cy0 = H * 0.54; D = 1.35 * Math.max(W, H);
    const cs4 = [[0, 0], [W, 0], [0, H], [W, H]].map(([x, y]) => unproj(x, y, 0));
    B = { u0: Math.min(...cs4.map((c) => c[0])), u1: Math.max(...cs4.map((c) => c[0])), v0: Math.max(-6 * D, Math.min(...cs4.map((c) => c[1]))), v1: Math.max(...cs4.map((c) => c[1])) };
    const mu = (B.u1 - B.u0) * 0.12, mv = (B.v1 - B.v0) * 0.12;
    list = FA.walk({ covers: (u, v, r) => [[B.u0, B.v0], [B.u1, B.v0], [B.u0, B.v1], [B.u1, B.v1]].every(([a, b]) => (a - u) ** 2 + (b - v) ** 2 < r * r * 0.96), cull: (u, v, r) => u + r > B.u0 - mu && u - r < B.u1 + mu && v + r > B.v0 - mv && v - r < B.v1 + mv * 3, minR: 2, minParent: 16, cap: 2600 });
    focus = list[0];
    for (const n of list) if (n.depth > focus.depth && n.r >= 0.3 * minD && Math.hypot(n.u, n.v) < n.r * 0.92) focus = n;
    if (!FA.cam.fly) FA.setFocus(FA.instPath(focus));
    for (const n of list) { n.th = clamp(n.r * 0.055, 1.2, 24); n.base = n.par ? n.par.top : 0; n.top = n.base + n.th; }
    const off = focus.base; for (const n of list) { n.base -= off; n.top -= off; }

    // the air above the table
    const sky = g.createLinearGradient(0, 0, 0, H * 0.45); sky.addColorStop(0, rgba(T.a1, T.light ? 0.06 : 0.07)); sky.addColorStop(1, rgba(T.a1, 0));
    g.fillStyle = sky; g.fillRect(0, 0, W, H * 0.45);
    drawn = [];
    const fd = focus.depth;
    const corners = [[B.u0, B.v0], [B.u1, B.v0], [B.u0, B.v1], [B.u1, B.v1]];
    let grounded = false;
    const walkDraw = (n) => {
      const covers = corners.every(([u, v]) => (u - n.u) ** 2 + (v - n.v) ** 2 < n.r * n.r * 0.98);
      const col = FA.colour(vid, n.id), d = n.depth - fd;
      const base = T.light ? mix('#ffffff', col, d < 0 ? 0.1 : 0.2 + 0.05 * Math.min(3, d)) : mix(T.bg, col, d < 0 ? 0.1 : 0.2 + 0.06 * Math.min(3, d));
      if (covers) {
        g.fillStyle = base; g.fillRect(0, 0, W, H); drawn.push({ n, cover: true, top: [] });
        grid(g, T, n.top); grounded = true;
      } else {
        const pr = n.r * P(n.u, n.v, n.top)[2], seg = clamp(Math.round(pr / 3), 14, 84);
        const top = ring(n.u, n.v, n.r, n.top, seg), fog = clamp((1 - P(n.u, n.v, n.top)[2]) * 0.55, 0, 0.5);
        const topCol = mix(base, T.light ? T.bg : T.bg2, fog);
        if (top.pts.length < 3) return;
        if (!top.clipped && pr > 1.5) {
          const bot = ring(n.u, n.v, n.r, n.base, seg);
          if (n.par) { // its shadow on the plate below, cast toward the front right
            const sh = ring(n.u + n.th * 0.5 + 1.5, n.v + n.th * 0.9 + 1.5, n.r, n.base, Math.max(10, seg >> 1));
            if (sh.pts.length > 2) { g.fillStyle = T.light ? 'rgba(50,30,80,.12)' : 'rgba(0,0,6,.38)'; poly(g, sh.pts); g.fill(); }
          }
          const side = hull(top.pts.concat(bot.pts));
          const sg = g.createLinearGradient(0, Math.min(...top.pts.map((p) => p[1])), 0, Math.max(...bot.pts.map((p) => p[1])));
          sg.addColorStop(0, mix(topCol, '#000000', T.light ? 0.25 : 0.35)); sg.addColorStop(1, mix(topCol, '#000000', T.light ? 0.42 : 0.62));
          g.fillStyle = sg; poly(g, side); g.fill();
        }
        if (pr > 26) {
          const xs = top.pts.map((p) => p[0]), ys = top.pts.map((p) => p[1]);
          const lg = g.createLinearGradient(Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys));
          lg.addColorStop(0, mix(topCol, T.light ? '#ffffff' : T.tx, T.light ? 0.4 : 0.1)); lg.addColorStop(0.6, topCol); lg.addColorStop(1, mix(topCol, '#000000', 0.12));
          g.fillStyle = lg;
        } else g.fillStyle = topCol;
        poly(g, top.pts); g.fill();
        g.lineWidth = pr > 60 ? 1.2 : 0.9; g.strokeStyle = rgba(col, (d < 0 ? 0.35 : 0.75) * (1 - fog)); g.stroke();
        drawn.push({ n, top: top.pts, pr, clipped: top.clipped });
      }
      if (n.kids && n.kids.length) for (const k of n.kids.slice().sort((a, b) => a.v - b.v)) walkDraw(k);
    };
    if (!grounded && !corners.every(([u, v]) => (u - list[0].u) ** 2 + (v - list[0].v) ** 2 < list[0].r ** 2)) grid(g, T, list[0].base);
    walkDraw(list[0]);

    const hov = S.hover && drawn.find((d) => d.n === S.hover.inst && !d.cover);
    if (hov) { g.save(); g.lineWidth = 2; g.strokeStyle = FA.colour(vid, hov.n.id); g.shadowColor = g.strokeStyle; g.shadowBlur = T.light ? 0 : 12; poly(g, hov.top); g.stroke(); g.restore(); }
    const sel = S.sel && drawn.find((d) => d.n.id === S.sel && !d.cover && d.n !== list[0]);
    if (sel) { g.save(); g.lineWidth = 1.6; g.strokeStyle = T.a1; g.setLineDash([6, 4]); poly(g, sel.top); g.stroke(); g.restore(); }
    labels(g, T, fd);
    return moving;
  },
});

function grid(g, T, h) { // a map table: a world-fixed grid on the ground, fading into the distance
  const s = FA.cam.s, w = Math.pow(2, Math.round(Math.log2(110 / s))), vc = Math.min(B.v1 + 200, vClip(h) - 1);
  const X0 = FA.cam.x + B.u0 / s, X1 = FA.cam.x + B.u1 / s, Y0 = FA.cam.y + B.v0 / s, Y1 = FA.cam.y + vc / s;
  const n = (X1 - X0) / w + (Y1 - Y0) / w; if (!(n < 400)) return;
  const grd = g.createLinearGradient(0, 0, 0, S.H); grd.addColorStop(0, rgba(T.tx2, 0)); grd.addColorStop(0.5, rgba(T.tx2, T.light ? 0.1 : 0.06)); grd.addColorStop(1, rgba(T.tx2, T.light ? 0.16 : 0.1));
  g.strokeStyle = grd; g.lineWidth = 1; g.beginPath();
  for (let X = Math.ceil(X0 / w) * w; X <= X1; X += w) { const u = (X - FA.cam.x) * s, a = P(u, B.v0, h), b = P(u, vc, h); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); }
  for (let Y = Math.ceil(Y0 / w) * w; Y <= Y1; Y += w) { const v = (Y - FA.cam.y) * s, a = P(B.u0 * 1.2, v, h), b = P(B.u1 * 1.2, v, h); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); }
  g.stroke();
}

function labels(g, T, fd) {
  const vid = S.vid, boxes = [];
  const cand = drawn.filter((d) => !d.cover && !d.clipped && d.pr >= 24).sort((a, b) => b.pr - a.pr).slice(0, 150);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  for (const d of cand) {
    const n = d.n, r = FA.rec(vid, n.id); if (!r) continue;
    const hasK = FA.kids(vid, n.id).length > 0, rim = hasK && d.pr >= 80;
    const [x, y] = rim ? P(n.u, n.v - n.r * 0.84, n.top) : P(n.u, n.v, n.top);
    if (y < 70) continue; // under the trail and search
    const px = rim ? clamp(d.pr * 0.055, 10.5, 15) : clamp(d.pr * 0.14, 9.5, 14.5);
    g.font = FA.font(px, 600); if (px >= 12) FA.track(px); else FA.untrack();
    const txt = FA.fit(String(r.n).toUpperCase(), rim ? d.pr * 1.2 : d.pr * 1.7), w = g.measureText(txt).width;
    const box = [x - w / 2 - 3, y - px * 0.7, x + w / 2 + 3, y + px * 0.7];
    if (boxes.some((b) => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1])) continue;
    boxes.push(box);
    g.lineWidth = 3.2; g.strokeStyle = rgba(T.light ? '#ffffff' : T.bg2, 0.75); g.strokeText(txt, x, y);
    g.fillStyle = rgba(T.tx, n.depth < fd ? 0.55 : 0.94); g.fillText(txt, x, y);
  }
  FA.untrack();
}
})();
