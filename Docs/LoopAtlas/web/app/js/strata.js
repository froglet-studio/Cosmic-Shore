/* STRATA: the circles of Depth pulled apart into floors, an exploded drawing (web/WEBSITE.md). The place you are is
   the top floor; what it holds sits on the floor below, where it sits in Depth; their contents on the floor below
   that. Scroll spreads the floors or presses them together; drag turns the stack; click a disc to put it on top. */
(() => {
'use strict';
const { TAU, S, rgba, mix, clamp, ease, RM } = FA;
const ST = { path: null, yaw: -0.35, pitch: 0.6, spread: 1, tSpread: 1, anim: null, drawn: [] };

function build(path) { // floors: the node, its children, theirs (and one more when it stays small), in unit coords
  const vid = S.vid, id = path[path.length - 1], floors = [[{ id, x: 0, z: 0, r: 1, par: null }]];
  for (let k = 1; k <= 3; k++) {
    const next = [];
    for (const p of floors[k - 1]) {
      if (p.r < 0.012) continue;
      const L = FA.layout(vid, p.id);
      for (const c of L.items) next.push({ id: c.id, x: p.x + c.x * p.r, z: p.z + c.y * p.r, r: c.r * p.r, par: p });
    }
    if (!next.length || (k === 3 && next.length > 700) || next.length > 2600) break;
    floors.push(next);
  }
  return { id, floors };
}

FA.mode({
  id: 'strata', name: 'Strata', blurb: 'The layers pulled apart, an exploded drawing',
  hint: 'Scroll to spread the floors  ·  drag to turn  ·  click a disc to put it on top  ·  Esc goes up',
  enter(path) { FA.camLive = false; ST.path = path.slice(); ST.m = build(ST.path); ST.anim = { kind: 'in', t0: performance.now() }; FA.setFocus(ST.path); },
  go(path) {
    if (!path) return;
    if (RM) { ST.path = path.slice(); ST.m = build(ST.path); FA.setFocus(ST.path); FA.wake(); return; }
    ST.anim = { kind: 'out', t0: performance.now(), to: path.slice(), up: path.length < ST.path.length };
    FA.audio && FA.audio.sfx(path.length < ST.path.length ? 'out' : 'in'); FA.wake();
  },
  wheel(dy) { ST.tSpread = clamp(ST.tSpread * Math.exp(dy * 0.0015), 0.25, 2.4); },
  drag(dx, dy) { ST.yaw += dx * 0.006; ST.pitch = clamp(ST.pitch - dy * 0.003, 0.3, 1.2); },
  hover(x, y) { const d = pick(x, y); return d ? { id: d.n.id, key: d.k + ':' + d.n.id, d } : null; },
  click(x, y) {
    const d = pick(x, y); if (!d) return;
    const chain = []; for (let a = d.n; a; a = a.par) chain.unshift(a.id);
    const p = [...ST.path.slice(0, -1), ...chain];
    FA.select(d.n.id, p); if (d.k > 0 && FA.kids(S.vid, d.n.id).length) FA.go(p);
  },
  frame(g, t, dt) {
    const T = FA.T(), W = S.W, H = S.H, vid = S.vid, now = performance.now();
    if (!ST.path || ST.path[0] !== FA.A.byId[S.vid].vj.root) { ST.path = S.focus.length ? S.focus.slice() : [FA.A.byId[S.vid].vj.root]; ST.m = build(ST.path); }
    let more = Math.abs(ST.tSpread - ST.spread) > 0.002; ST.spread += (ST.tSpread - ST.spread) * (1 - Math.exp(-dt * 10));
    let alpha = 1, lift = 0;
    const a = ST.anim;
    if (a) {
      const k = (now - a.t0) / 340, e = ease(k); more = true;
      if (a.kind === 'in') { alpha = e; lift = (1 - e) * 26; if (k >= 1) ST.anim = null; }
      else { alpha = 1 - e; lift = (a.up ? 1 : -1) * e * 26; if (k >= 1) { ST.path = a.to; ST.m = build(ST.path); FA.setFocus(ST.path); ST.anim = { kind: 'in', t0: now }; } }
    }
    const floors = ST.m.floors, nF = floors.length;
    const sp = Math.sin(ST.pitch), cp = Math.cos(ST.pitch), R0 = Math.min(W * 0.28, (H - 170) / (2.1 * sp + (nF - 1) * 0.64 * cp * Math.max(1, ST.spread))), gap = R0 * 0.64 * ST.spread;
    const cyw = Math.cos(ST.yaw), syw = Math.sin(ST.yaw);
    const cx = W / 2, cy = H / 2 + lift - ((nF - 1) * gap * cp) / 2 + R0 * 0.05;
    const P = (x, z, k) => { const X = (x * cyw - z * syw) * R0, Z = (x * syw + z * cyw) * R0; return [cx + X, cy + Z * sp + k * gap * cp, Z]; };
    ST.drawn = [];
    g.save(); g.globalAlpha = alpha;
    const sel = S.sel, hov = S.hover && S.hover.d;
    for (let k = nF - 1; k >= 0; k--) {
      // the floor itself: its outline, its name on the left
      const [fx, fy] = P(0, 0, k);
      g.lineWidth = 1; g.strokeStyle = rgba(T.tx2, T.light ? 0.4 : 0.22); g.setLineDash(k ? [4, 6] : []);
      g.beginPath(); g.ellipse(fx, fy, R0 * 1.06, R0 * 1.06 * sp, 0, 0, TAU); g.stroke(); g.setLineDash([]);
      if (k) {
        g.fillStyle = rgba(T.a1, T.light ? 0.04 : 0.035); g.fill();
        g.font = FA.font(10.5, 600); FA.track(10.5); g.textAlign = 'right'; g.textBaseline = 'middle'; g.fillStyle = rgba(T.tx2, 0.9);
        g.fillText(`FLOOR ${k + 1}  ·  ${floors[k].length}`, fx - R0 * 1.1, fy); FA.untrack();
      }
      // the threads from the floor above to this one
      if (k > 0) {
        g.lineWidth = 1; g.strokeStyle = rgba(T.a1, (T.light ? 0.3 : 0.16) * (k > 1 ? 0.7 : 1)); g.beginPath();
        for (const n of floors[k]) { if (n.r * R0 < 2.5) continue; const [x1, y1] = P(n.x, n.z, k), [x0, y0] = P(n.par.x, n.par.z, k - 1); g.moveTo(x0, y0); g.lineTo(x1, y1); }
        g.stroke();
      }
      const ds = floors[k].map((n) => { const [x, y, z] = P(n.x, n.z, k); return { n, k, x, y, z, r: n.r * R0 }; }).filter((d) => d.r > 0.8).sort((p, q) => p.z - q.z);
      for (const d of ds) {
        const col = FA.colour(vid, d.n.id), rx = d.r, ry = d.r * sp;
        if (k === 0) {
          const gr = g.createRadialGradient(d.x - rx * 0.3, d.y - ry * 0.6, 0, d.x, d.y, rx);
          gr.addColorStop(0, rgba(mix(col, T.light ? '#ffffff' : T.tx, 0.25), T.light ? 0.26 : 0.26)); gr.addColorStop(1, rgba(col, T.light ? 0.08 : 0.08));
          g.fillStyle = gr;
        } else g.fillStyle = rgba(T.light ? mix(col, '#ffffff', 0.35) : mix(col, T.bg, 0.35), k === 1 ? 0.92 : 0.8);
        g.beginPath(); g.ellipse(d.x, d.y, rx, ry, 0, 0, TAU); g.fill();
        g.lineWidth = d.n.id === sel || d === hov ? 2 : 1; g.strokeStyle = d.n.id === sel ? T.a1 : rgba(col, k === 0 ? 0.8 : 0.85); g.stroke();
        if (k > 0 && rx > 6) { g.strokeStyle = rgba(T.light ? '#ffffff' : T.tx, T.light ? 0.6 : 0.18); g.beginPath(); g.ellipse(d.x, d.y, rx - 1.2, ry - 1.2, 0, Math.PI * 1.05, Math.PI * 1.6); g.stroke(); }
        ST.drawn.push(d);
      }
    }
    // words: the top floor's name, then the biggest discs on the floors below
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
    const top = ST.drawn.find((d) => d.k === 0), r0 = FA.rec(vid, top.n.id);
    g.font = FA.font(18, 700); FA.track(18); g.lineWidth = 4; g.strokeStyle = rgba(T.light ? '#ffffff' : T.bg2, 0.8); g.fillStyle = T.tx;
    const ty = top.y - top.r * sp - 18, nm = FA.fit(String(r0.n).toUpperCase(), W * 0.6); g.strokeText(nm, top.x, ty); g.fillText(nm, top.x, ty);
    const boxes = [[top.x - 220, ty - 14, top.x + 220, ty + 14]];
    const cand = ST.drawn.filter((d) => d.k > 0 && d.r >= (d.k === 1 ? 13 : 24)).sort((p, q) => p.k - q.k || q.r - p.r).slice(0, 90);
    for (const d of cand) {
      const rr = FA.rec(vid, d.n.id); if (!rr) continue;
      const px = clamp(d.r * 0.24, 9.5, 13); g.font = FA.font(px, 600); if (px >= 12) FA.track(px); else FA.untrack();
      const txt = FA.fit(String(rr.n).toUpperCase(), Math.max(60, d.r * 2.2)), w = g.measureText(txt).width;
      const box = [d.x - w / 2 - 2, d.y - px * 0.7, d.x + w / 2 + 2, d.y + px * 0.7];
      if (boxes.some((b) => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1])) continue;
      boxes.push(box); g.lineWidth = 3; g.strokeText(txt, d.x, d.y); g.fillStyle = rgba(T.tx, d.k === 1 ? 0.95 : 0.7); g.fillText(txt, d.x, d.y);
    }
    FA.untrack(); g.restore();
    return more;
  },
});
function pick(x, y) {
  for (let i = ST.drawn.length - 1; i >= 0; i--) { const d = ST.drawn[i], sp = Math.sin(ST.pitch); if (d.r < 3) continue; const dx = (x - d.x) / d.r, dy = (y - d.y) / (d.r * sp); if (dx * dx + dy * dy <= 1) return d; }
  return null;
}
})();
