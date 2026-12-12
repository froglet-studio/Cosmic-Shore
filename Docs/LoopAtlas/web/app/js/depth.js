/* DEPTH: circles inside circles, zoomed without end (web/WEBSITE.md). The camera is core.js's: zoom far enough into a
   circle and it becomes the frame; zoom out and its parent does. Each circle is lit from the upper left like a lens,
   the circle in the middle shows its core and the traces to what it holds, and a leaf drawn large shows its words. */
(() => {
'use strict';
const { TAU, S, rgba, mix } = FA;
let list = [], focus = null;

function hit(x, y) {
  const u = x - S.W / 2, v = y - S.H / 2;
  for (let i = list.length - 1; i >= 0; i--) { const n = list[i]; if (n.r < 4) continue; if ((u - n.u) ** 2 + (v - n.v) ** 2 <= n.r * n.r) return { id: n.id, key: n.id + '@' + n.depth, inst: n }; }
  return null;
}
function reticle(g, x, y, r, col) { // four corner brackets, the froglet.games selection mark
  const k = r + 6, l = Math.min(18, r * 0.35);
  g.strokeStyle = col; g.lineWidth = 1.6; g.beginPath();
  for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { g.moveTo(x + sx * k, y + sy * (k - l)); g.lineTo(x + sx * k, y + sy * k); g.lineTo(x + sx * (k - l), y + sy * k); }
  g.stroke();
}

FA.mode({
  id: 'depth', name: 'Depth', blurb: 'Circles inside circles, zoomed without end',
  hint: 'Scroll to zoom  ·  drag to move  ·  click a circle to go to it  ·  Esc goes up',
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
  hover: hit,
  click(x, y) {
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
    const moving = FA.camStep(dt), T = FA.T(), W = S.W, H = S.H, cx = W / 2, cy = H / 2, vid = S.vid, minD = Math.min(W, H);
    list = FA.walk({ cull: (u, v, r) => u + r > -cx && u - r < cx && v + r > -cy && v - r < cy, minR: 1.2, minParent: 10 });
    focus = list[0];
    for (const n of list) if (n.depth > focus.depth && n.r >= 0.3 * minD && Math.hypot(n.u, n.v) < n.r * 0.92) focus = n;
    if (!FA.cam.fly) FA.setFocus(FA.instPath(focus));
    const fd = focus.depth, light = T.light, hov = S.hover && S.hover.inst, selId = S.sel;
    const fillA = light ? 0.13 : 0.1;

    for (const n of list) {
      const x = cx + n.u, y = cy + n.v, r = n.r, col = FA.colour(vid, n.id), d = n.depth - fd;
      const a = d < 0 ? fillA * 0.7 : fillA;
      if (r > 18 && r < 2.2 * Math.max(W, H)) { // a soft shadow under it, then the lens
        g.fillStyle = light ? 'rgba(40,20,60,.07)' : 'rgba(0,0,8,.32)';
        g.beginPath(); g.arc(x + r * 0.025, y + r * 0.05, r, 0, TAU); g.fill();
        const gr = g.createRadialGradient(x - r * 0.38, y - r * 0.46, r * 0.04, x, y, r);
        gr.addColorStop(0, rgba(mix(col, T.tx, 0.35), a * 1.9)); gr.addColorStop(0.65, rgba(col, a)); gr.addColorStop(1, rgba(mix(col, T.bg2, 0.4), a * 1.5));
        g.fillStyle = gr;
      } else g.fillStyle = rgba(col, a * 1.6);
      g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
      const rim = d < 0 ? 0.28 : d === 0 ? 0.7 : Math.max(0.22, 0.62 - (d - 1) * 0.14);
      g.lineWidth = r > 80 ? 1.3 : 1; g.strokeStyle = rgba(col, rim); g.stroke();
      if (r > 26) { g.lineWidth = 1; g.strokeStyle = rgba(T.light ? '#ffffff' : T.tx, light ? 0.5 : 0.16); g.beginPath(); g.arc(x, y, r - 1.5, Math.PI * 1.08, Math.PI * 1.52); g.stroke(); }
      if (n === focus) drawCore(g, n, x, y, r, col, T);
    }
    // hover and selection on top
    if (hov && hov !== focus && hov.r < Math.max(W, H)) {
      const x = cx + hov.u, y = cy + hov.v, col = FA.colour(vid, hov.id);
      g.save(); g.globalCompositeOperation = light ? 'source-over' : 'lighter';
      const gr = g.createRadialGradient(x, y, hov.r * 0.9, x, y, hov.r * 1.12); gr.addColorStop(0, rgba(col, 0.28)); gr.addColorStop(1, rgba(col, 0));
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, hov.r * 1.12, 0, TAU); g.fill(); g.restore();
      g.lineWidth = 2; g.strokeStyle = rgba(col, 0.95); g.beginPath(); g.arc(x, y, hov.r, 0, TAU); g.stroke();
    }
    const sel = selId && list.find((n) => n.id === selId && n !== list[0] && n.r < Math.max(W, H) * 0.9);
    if (sel) reticle(g, cx + sel.u, cy + sel.v, sel.r, T.a1);
    labels(g, T, cx, cy, fd);
    return moving;
  },
});

function drawCore(g, n, x, y, r, col, T) { // the circuit core: the circle's heart, wired to what it holds
  const L = n.L || FA.layout(S.vid, n.id), c = L.core, kx = x + c.x * r, ky = y + c.y * r, zone = c.r * r, kr = Math.min(9, Math.max(3.5, r * 0.014));
  if (!n.kids || !n.kids.length || r < 60) return;
  g.save();
  g.lineWidth = 1; g.strokeStyle = rgba(T.a1, T.light ? 0.34 : 0.2);
  g.beginPath();
  const ends = [];
  for (const k of n.kids) {
    if (k.r < 6) continue;
    const dx = k.u + S.W / 2 - kx, dy = k.v + S.H / 2 - ky, d = Math.hypot(dx, dy); if (d < kr * 3 + k.r) continue;
    const ux = dx / d, uy = dy / d, ex = kx + ux * (d - k.r), ey = ky + uy * (d - k.r);
    g.moveTo(kx + ux * kr * 2.2, ky + uy * kr * 2.2); g.lineTo(ex, ey); ends.push(ex, ey);
  }
  g.stroke();
  g.fillStyle = rgba(T.a1, T.light ? 0.6 : 0.5);
  for (let i = 0; i < ends.length; i += 2) { g.beginPath(); g.arc(ends[i], ends[i + 1], 1.6, 0, TAU); g.fill(); }
  g.strokeStyle = rgba(T.a1, T.light ? 0.4 : 0.22); g.setLineDash([2, 5]);
  g.beginPath(); g.arc(kx, ky, Math.max(kr * 4, zone * 0.8), 0, TAU); g.stroke(); g.setLineDash([]);
  g.strokeStyle = rgba(T.a1, T.light ? 0.8 : 0.6); g.lineWidth = 1.2;
  g.beginPath(); g.arc(kx, ky, kr * 2.2, 0, TAU); g.stroke();
  if (!T.light) { g.globalCompositeOperation = 'lighter'; const gr = g.createRadialGradient(kx, ky, 0, kx, ky, kr * 3.2); gr.addColorStop(0, rgba(T.a1, 0.35)); gr.addColorStop(1, rgba(T.a1, 0)); g.fillStyle = gr; g.beginPath(); g.arc(kx, ky, kr * 3.2, 0, TAU); g.fill(); g.globalCompositeOperation = 'source-over'; }
  g.fillStyle = T.light ? T.a1 : mix(T.a1, '#ffffff', 0.45); g.beginPath(); g.arc(kx, ky, kr, 0, TAU); g.fill();
  g.restore();
}

function labels(g, T, cx, cy, fd) {
  const vid = S.vid, big = Math.max(S.W, S.H);
  const cand = list.filter((n) => n.r >= 22 && n.r < big * 1.6 && Math.abs(n.u) - n.r < cx && Math.abs(n.v) - n.r < cy).sort((a, b) => b.r - a.r).slice(0, 170);
  g.textBaseline = 'middle';
  const covered = new Set(); // a circle labelled across its middle hides the labels of what is inside it
  for (const n of cand) {
    const r = FA.rec(vid, n.id); if (!r) continue;
    let under = false; for (let a = n.par; a; a = a.par) if (covered.has(a)) { under = true; break; }
    if (under) continue;
    const x = cx + n.u, y = cy + n.v, R = n.r, hasK = FA.kids(vid, n.id).length > 0, d = n.depth - fd;
    if (R < 96 && y < 70) continue; // under the trail and search
    const ink = rgba(T.tx, d < 0 ? 0.5 : 0.92), soft = rgba(T.tx2, d < 0 ? 0.45 : 0.85);
    if (hasK && R >= 96) { // the name around the top of the rim, the way a map labels a region
      g.fillStyle = ink; FA.arcText(r.n, x, y, R - Math.max(11, R * 0.045) * 1.05, Math.min(19, Math.max(10.5, R * 0.042)));
      continue;
    }
    const px = Math.min(16, Math.max(9.5, R * 0.16));
    g.font = FA.font(px, 600); if (px >= 12) FA.track(px); else FA.untrack();
    const name = String(r.n).toUpperCase();
    if (!hasK && R >= 120) { // a leaf drawn large: its title and its words
      const tp = Math.min(24, Math.max(15, R * 0.075)); g.font = FA.font(tp, 600); FA.track(tp);
      g.fillStyle = ink; const top = y - R * 0.42;
      const nl = FA.wrap(name, x, top, R * 1.4, tp * 1.15, 2);
      g.font = FA.font(Math.min(11, tp * 0.55), 600); FA.track(10); g.fillStyle = rgba(T.a1, 0.9);
      g.fillText(r.k === 'group' ? 'GROUP' : FA.kindLabel(vid, r.k).toUpperCase(), x, top - tp * 1.1);
      const text = r.d || r.body || r.hl || ''; FA.untrack();
      if (text) { const bp = Math.min(15, Math.max(12, R * 0.045)); g.font = FA.font(bp, 400, true); g.fillStyle = soft; FA.wrap(String(text).replace(/\*\*|`/g, ''), x, top + nl * tp * 1.15 + bp * 0.9, R * 1.45, bp * 1.45, Math.max(2, Math.floor((R * 1.15) / (bp * 1.45)) - nl)); }
      continue;
    }
    covered.add(n);
    g.fillStyle = ink;
    if (hasK) { g.lineWidth = 3; g.strokeStyle = rgba(T.bg2, 0.7); g.lineJoin = 'round'; }
    const lines = []; { const words = name.split(/\s+/); let l = ''; for (const w of words) { const t2 = l ? l + ' ' + w : w; if (g.measureText(t2).width > R * 1.7 && l) { lines.push(l); l = w; } else l = t2; } lines.push(l); }
    const show = lines.slice(0, R > 40 ? 2 : 1); if (lines.length > show.length) show[show.length - 1] = FA.fit(show[show.length - 1] + ' ' + lines.slice(show.length).join(' '), R * 1.7);
    const y0 = y - ((show.length - 1) * px * 1.1) / 2 - (R >= 56 ? px * 0.35 : 0);
    g.textAlign = 'center';
    show.forEach((l, i) => { const ll = FA.fit(l, R * 1.8); if (hasK) g.strokeText(ll, x, y0 + i * px * 1.1); g.fillText(ll, x, y0 + i * px * 1.1); });
    if (R >= 56) { const kp = Math.max(9, px * 0.6); g.font = FA.font(kp, 500); FA.track(kp); g.fillStyle = soft; const n2 = FA.kids(vid, n.id).length; g.fillText((r.k === 'group' ? 'GROUP' : FA.kindLabel(vid, r.k).toUpperCase()) + (n2 ? `  ·  ${n2}` : ''), x, y0 + show.length * px * 1.1 + kp * 0.4); }
  }
  FA.untrack();
}
})();
