/* ORBIT: the place you are is a planet and what it holds are its moons, on tilted orbits in 3D (web/WEBSITE.md).
   Drag turns the system; scroll in pulls you into the moon under the pointer (or the nearest one), scroll out lifts you
   to the parent, whose horizon stays along the bottom of the screen. */
(() => {
'use strict';
const { TAU, S, rgba, mix, clamp, ease, RM } = FA;
const O = { path: null, yaw: 0.6, pitch: 0.42, idle: 0, pull: 0, pullAt: 0, anim: null, moons: [], planet: null, horizon: null };

function system(path, W, H) { // the planet and its moons, placed in 3D
  const vid = S.vid, id = path[path.length - 1], L = FA.layout(vid, id);
  const items = L.items.slice(0, 26), maxR = Math.max(...items.map((c) => c.r), 0.01);
  const Rp = Math.min(0.15 * Math.min(W, H), 0.12 * W);
  const rings = items.length <= 6 ? 1 : items.length <= 15 ? 2 : 3;
  const per = Array.from({ length: rings }, (_, k) => items.filter((_, i) => (rings === 1 ? 0 : Math.min(rings - 1, Math.floor((i / items.length) * rings))) === k));
  const tilt = [0.05, 0.16, -0.12], radius = [1.95, 2.75, 3.5].map((x) => x * Rp * (rings === 1 ? 1.12 : 1));
  const moons = [];
  per.forEach((ring, k) => ring.forEach((c, i) => {
    const a = (i / ring.length) * TAU + k * 0.9;
    moons.push({ id: c.id, ring: k, a, rr: radius[k], tilt: tilt[k], size: Rp * clamp(0.1 + 0.34 * Math.sqrt(c.r / maxR), 0.09, 0.44) * clamp(2.4 / Math.sqrt(items.length), 0.42, 1) });
  }));
  return { id, Rp, moons, rings: radius.slice(0, rings).map((r, k) => ({ r, tilt: tilt[k] })), more: Math.max(0, L.items.length - items.length) };
}
function project(x, y, z, cx, cy, Dp) { // y up; yaw about y, then pitch about x; z toward the viewer
  const cyw = Math.cos(O.yaw), syw = Math.sin(O.yaw), cp = Math.cos(O.pitch), sp = Math.sin(O.pitch);
  const x1 = x * cyw + z * syw, z1 = -x * syw + z * cyw;
  const y2 = y * cp - z1 * sp, z2 = y * sp + z1 * cp, k = Dp / (Dp - z2);
  return [cx + x1 * k, cy - y2 * k, z2, k];
}
const orbitPt = (rr, tilt, a) => { const x = Math.cos(a) * rr, z = Math.sin(a) * rr; return [x, -z * Math.sin(tilt), z * Math.cos(tilt)]; };

function sphere(g, x, y, r, col, T, alpha) {
  const gr = g.createRadialGradient(x - r * 0.4, y - r * 0.45, r * 0.05, x, y, r);
  if (T.light) { gr.addColorStop(0, mix(col, '#ffffff', 0.75)); gr.addColorStop(0.55, mix(col, '#ffffff', 0.35)); gr.addColorStop(1, mix(col, '#2a2040', 0.25)); }
  else { gr.addColorStop(0, mix(col, '#ffffff', 0.18)); gr.addColorStop(0.45, mix(col, T.bg, 0.58)); gr.addColorStop(1, mix(col, T.bg2, 0.88)); }
  g.globalAlpha = alpha; g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  g.lineWidth = 1; g.strokeStyle = rgba(col, 0.7); g.stroke(); g.globalAlpha = 1;
}

function drawSystem(g, sys, T, W, H, alpha, xf) {
  const vid = S.vid, cx = W / 2, cy = H * 0.47, Dp = Math.max(W, H) * 1.6;
  g.save(); if (xf) { g.translate(xf.x, xf.y); g.scale(xf.s, xf.s); g.translate(-xf.x, -xf.y); }
  const col = FA.colour(vid, sys.id), out = { moons: [], planet: { x: cx, y: cy, r: sys.Rp } };
  // orbits: back halves under the planet, front halves over it
  const seg = (ring, front) => { g.beginPath(); let on = false; for (let i = 0; i <= 120; i++) { const a = (i / 120) * TAU, p = orbitPt(ring.r, ring.tilt, a), q = project(p[0], p[1], p[2], cx, cy, Dp); if ((q[2] >= 0) === front) { on ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); on = true; } else on = false; } g.stroke(); };
  g.lineWidth = 1; g.strokeStyle = rgba(T.tx2, (T.light ? 0.3 : 0.18) * alpha); g.setLineDash([3, 5]);
  for (const ring of sys.rings) seg(ring, false);
  g.setLineDash([]);
  const placed = sys.moons.map((m) => { const p = orbitPt(m.rr, m.tilt, m.a), q = project(p[0], p[1], p[2], cx, cy, Dp); return { m, x: q[0], y: q[1], z: q[2], r: m.size * q[3] }; }).sort((a, b) => a.z - b.z);
  const moon = (pm) => {
    const c = FA.colour(vid, pm.m.id), fade = clamp(0.55 + pm.z / (sys.Rp * 4), 0.35, 1);
    sphere(g, pm.x, pm.y, pm.r, c, T, alpha * fade);
    const kn = FA.kids(vid, pm.m.id).length;
    if (kn && pm.r > 7) { // its own moons, as a fine ring of dots
      const n = Math.min(14, kn), rr = pm.r * 1.45;
      g.strokeStyle = rgba(c, 0.25 * alpha * fade); g.beginPath(); g.ellipse(pm.x, pm.y, rr, rr * 0.38, -0.2, 0, TAU); g.stroke();
      g.fillStyle = rgba(c, 0.8 * alpha * fade);
      for (let i = 0; i < n; i++) { const a = (i / n) * TAU + pm.m.a; g.beginPath(); g.arc(pm.x + Math.cos(a) * rr * Math.cos(-0.2) - Math.sin(a) * rr * 0.38 * Math.sin(-0.2), pm.y + Math.cos(a) * rr * Math.sin(-0.2) + Math.sin(a) * rr * 0.38 * Math.cos(-0.2), 1.4, 0, TAU); g.fill(); }
    }
    out.moons.push(pm);
  };
  for (const pm of placed) if (pm.z < 0) moon(pm);
  // the planet: lit sphere, a turning graticule, a thin atmosphere
  const R = sys.Rp;
  sphere(g, cx, cy, R, col, T, alpha);
  g.save(); g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.clip();
  g.strokeStyle = rgba(T.light ? '#ffffff' : T.tx, (T.light ? 0.4 : 0.1) * alpha); g.lineWidth = 1;
  const gp = (lat, lon) => { const x = Math.cos(lat) * Math.cos(lon) * R, y = Math.sin(lat) * R, z = Math.cos(lat) * Math.sin(lon) * R; return project(x, y, z, cx, cy, 1e9); };
  for (let lon = 0; lon < Math.PI; lon += Math.PI / 6) { g.beginPath(); let on = false; for (let i = 0; i <= 48; i++) { const q = gp(-Math.PI / 2 + (i / 48) * Math.PI, lon + O.spin); if (q[2] >= 0) { on ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); on = true; } else on = false; } g.stroke(); g.beginPath(); on = false; for (let i = 0; i <= 48; i++) { const q = gp(-Math.PI / 2 + (i / 48) * Math.PI, lon + Math.PI + O.spin); if (q[2] >= 0) { on ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); on = true; } else on = false; } g.stroke(); }
  for (const lat of [-1, -0.5, 0, 0.5, 1]) { g.beginPath(); let on = false; for (let i = 0; i <= 72; i++) { const q = gp(lat, (i / 72) * TAU); if (q[2] >= 0) { on ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); on = true; } else on = false; } g.stroke(); }
  const sh = g.createRadialGradient(cx - R * 0.5, cy - R * 0.55, R * 0.4, cx, cy, R * 1.25); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, T.light ? 'rgba(40,20,70,.28)' : 'rgba(0,0,8,.6)');
  g.fillStyle = sh; g.fillRect(cx - R, cy - R, R * 2, R * 2); g.restore();
  if (!T.light) { g.save(); g.globalCompositeOperation = 'lighter'; const at = g.createRadialGradient(cx, cy, R * 0.96, cx, cy, R * 1.14); at.addColorStop(0, rgba(col, 0.35 * alpha)); at.addColorStop(1, rgba(col, 0)); g.fillStyle = at; g.beginPath(); g.arc(cx, cy, R * 1.14, 0, TAU); g.fill(); g.restore(); }
  g.lineWidth = 1; g.strokeStyle = rgba(T.tx2, (T.light ? 0.45 : 0.32) * alpha); for (const ring of sys.rings) seg(ring, true);
  for (const pm of placed) if (pm.z >= 0) moon(pm);
  // words: the planet's name as the page's heading, each moon's beside it
  const r = FA.rec(vid, sys.id);
  g.restore(); g.save();
  g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round';
  g.font = FA.font(24, 700); FA.track(24); g.fillStyle = rgba(T.tx, alpha);
  g.fillText(FA.fit(String(r.n).toUpperCase(), Math.min(560, W * 0.55)), 26, 96);
  g.font = FA.font(11, 600); FA.track(11); g.fillStyle = rgba(T.tx2, alpha);
  const kn = FA.kids(vid, sys.id).length;
  g.fillText(`${r.k === 'group' ? 'GROUP' : FA.kindLabel(vid, r.k).toUpperCase()}  ·  ${kn} MOON${kn === 1 ? '' : 'S'}${sys.more ? `  ·  ${sys.more} MORE IN DEPTH` : ''}`, 26, 118);
  g.restore(); g.save(); if (xf) { g.translate(xf.x, xf.y); g.scale(xf.s, xf.s); g.translate(-xf.x, -xf.y); }
  g.textBaseline = 'middle'; g.lineJoin = 'round'; g.strokeStyle = rgba(T.light ? '#ffffff' : T.bg2, 0.8 * alpha);
  const boxes = [];
  for (const pm of out.moons.slice().sort((a, b) => b.z - a.z)) {
    if (pm.r < 5 && pm.z < 0) continue;
    const mr = FA.rec(vid, pm.m.id); if (!mr) continue;
    const px = clamp(pm.r * 0.5, 10, 13), front = pm.z >= 0;
    g.font = FA.font(px, 600); if (px >= 12) FA.track(px); else FA.untrack();
    const t = FA.fit(String(mr.n).toUpperCase(), 190), w = g.measureText(t).width, right = pm.x > cx - 10;
    const lx = right ? pm.x + pm.r + 8 : pm.x - pm.r - 8, box = right ? [lx - 2, pm.y - px, lx + w + 2, pm.y + px] : [lx - w - 2, pm.y - px, lx + 2, pm.y + px];
    if (boxes.some((b) => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1])) continue;
    boxes.push(box);
    g.textAlign = right ? 'left' : 'right'; g.lineWidth = 3; g.strokeText(t, lx, pm.y);
    g.fillStyle = rgba(T.tx, (front ? 0.92 : 0.5) * alpha); g.fillText(t, lx, pm.y);
  }
  FA.untrack(); g.restore();
  return out;
}

function horizon(g, T, W, H, alpha) { // the parent, as the curve of a larger world along the bottom
  if (!O.path || O.path.length < 2) return null;
  const vid = S.vid, pid = O.path[O.path.length - 2], col = FA.colour(vid, pid), R = W * 1.6, cx = W / 2, cy = H + R - 46;
  g.save(); g.globalAlpha = alpha;
  const gr = g.createLinearGradient(0, H - 50, 0, H); gr.addColorStop(0, rgba(col, T.light ? 0.25 : 0.2)); gr.addColorStop(1, rgba(col, 0.04));
  g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.fill();
  g.strokeStyle = rgba(col, 0.6); g.lineWidth = 1.2; g.stroke();
  g.font = FA.font(11, 600); FA.track(11); g.textAlign = 'center'; g.fillStyle = rgba(T.tx2, 0.95);
  g.fillText('↑  ' + String(FA.nameOf(vid, pid)).toUpperCase(), cx, H - 22); FA.untrack(); g.restore();
  return { y: H - 46 };
}

function moonAt(x, y) { if (!O.out) return null; for (const pm of O.out.moons.slice().sort((a, b) => b.z - a.z)) if (Math.hypot(x - pm.x, y - pm.y) < Math.max(pm.r + 4, 10)) return pm; return null; }

FA.mode({
  id: 'orbit', name: 'Orbit', blurb: 'A planet and its moons',
  hint: 'Drag to turn  ·  click a moon, or scroll into it, to land there  ·  scroll out or Esc to rise',
  enter(path) { FA.camLive = false; O.path = path.slice(); O.sys = null; O.anim = { kind: 'appear', t0: performance.now() }; FA.setFocus(O.path); },
  go(path) {
    if (!path || O.anim && O.anim.kind !== 'appear') return;
    const cur = O.path, child = path.length === cur.length + 1 && path.slice(0, -1).join('\u0002') === cur.join('\u0002');
    const parent = path.length === cur.length - 1 && cur.slice(0, -1).join('\u0002') === path.join('\u0002');
    const pm = child && O.out && O.out.moons.find((m) => m.m.id === path[path.length - 1]);
    O.anim = RM ? null : { kind: pm ? 'dive' : parent ? 'rise' : 'swap', t0: performance.now(), to: path, pm };
    if (RM) { O.path = path.slice(); O.sys = null; FA.setFocus(O.path); }
    FA.audio && FA.audio.sfx(parent ? 'out' : 'in'); FA.wake();
  },
  wheel(dy, x, y) {
    const now = performance.now(); if (now - O.pullAt > 450) O.pull = 0; O.pullAt = now;
    O.pull += dy; O.idle = now;
    if (O.pull < -220) { O.pull = 0; const pm = moonAt(x, y) || (O.out && O.out.moons.filter((m) => m.z >= 0).sort((a, b) => b.r - a.r)[0]); if (pm && FA.kids(S.vid, pm.m.id).length) { const p = [...O.path, pm.m.id]; FA.select(pm.m.id, p); FA.go(p); } else if (pm) FA.select(pm.m.id, [...O.path, pm.m.id]); }
    if (O.pull > 220) { O.pull = 0; FA.up(); }
  },
  drag(dx, dy) { O.yaw += dx * 0.006; O.pitch = clamp(O.pitch + dy * 0.003, 0.12, 1.05); O.idle = performance.now(); },
  hover(x, y) { const pm = moonAt(x, y); if (pm) return { id: pm.m.id, key: 'm' + pm.m.id }; if (O.out && Math.hypot(x - O.out.planet.x, y - O.out.planet.y) < O.out.planet.r) return { id: O.sys.id, key: 'p' }; if (O.path.length > 1 && y > S.H - 46) return { id: 'up', key: 'up' }; return null; },
  click(x, y) {
    const pm = moonAt(x, y);
    if (pm) { const p = [...O.path, pm.m.id]; FA.select(pm.m.id, p); if (FA.kids(S.vid, pm.m.id).length) FA.go(p); return; }
    if (O.path.length > 1 && y > S.H - 46) { FA.up(); return; }
    FA.select(O.path[O.path.length - 1], O.path);
  },
  key(e) {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return false;
    const ms = O.sys && O.sys.moons; if (!ms || !ms.length) return false;
    let i = ms.findIndex((m) => m.id === S.sel); i = (i + (e.key === 'ArrowLeft' ? -1 : 1) + ms.length) % ms.length;
    FA.select(ms[i].id, [...O.path, ms[i].id]); return true;
  },
  frame(g, t, dt) {
    const T = FA.T(), W = S.W, H = S.H, now = performance.now();
    if (!O.path || O.path[0] !== FA.A.byId[S.vid].vj.root) { O.path = S.focus.length ? S.focus.slice() : [FA.A.byId[S.vid].vj.root]; O.sys = null; }
    if (!O.sys || O.sys.id !== O.path[O.path.length - 1] || O.sys.W !== W || O.sys.H !== H) { O.sys = system(O.path, W, H); O.sys.W = W; O.sys.H = H; }
    O.spin = (O.spin || 0);
    if (!RM && now - O.idle > 3500) O.yaw += dt * 0.025;
    let alpha = 1, xf = null, more = !RM;
    const a = O.anim;
    if (a) {
      const k = (now - a.t0) / (a.kind === 'appear' ? 420 : 620), e = ease(k);
      if (a.kind === 'appear') { alpha = e; xf = { x: W / 2, y: H * 0.47, s: 0.92 + 0.08 * e }; }
      else if (a.kind === 'dive') { const s = 1 + e * (O.sys.Rp / Math.max(4, a.pm.r) - 1); xf = { x: a.pm.x + (W / 2 - a.pm.x) * e * 0, y: a.pm.y, s }; alpha = 1 - e; xf.x = a.pm.x; }
      else if (a.kind === 'rise') { xf = { x: W / 2, y: H * 0.47, s: 1 - 0.4 * e }; alpha = 1 - e; }
      else { alpha = 1 - e; }
      if (k >= 1) {
        if (a.kind === 'appear') O.anim = null;
        else { O.path = a.to.slice(); O.sys = system(O.path, W, H); O.sys.W = W; O.sys.H = H; FA.setFocus(O.path); O.anim = { kind: 'appear', t0: now }; }
      }
      more = true;
    }
    if (a && a.kind === 'dive') { // keep the target moon centred as it grows into the next planet
      const k = ease((now - a.t0) / 620); g.save(); g.translate((W / 2 - a.pm.x) * k, (H * 0.47 - a.pm.y) * k);
      O.out = drawSystem(g, O.sys, T, W, H, alpha, xf); g.restore();
    } else O.out = drawSystem(g, O.sys, T, W, H, alpha, xf);
    horizon(g, T, W, H, a && a.kind === 'appear' ? ease((now - a.t0) / 420) : 1);
    const hv = S.hover && O.out.moons.find((m) => 'm' + m.m.id === S.hover.key);
    if (hv) { g.lineWidth = 2; g.strokeStyle = T.a1; g.beginPath(); g.arc(hv.x, hv.y, hv.r + 4, 0, TAU); g.stroke(); }
    const sel = S.sel && O.out.moons.find((m) => m.m.id === S.sel);
    if (sel && sel !== hv) { g.lineWidth = 1.4; g.strokeStyle = T.a1; g.setLineDash([3, 3]); g.beginPath(); g.arc(sel.x, sel.y, sel.r + 6, 0, TAU); g.stroke(); g.setLineDash([]); }
    if (O.pull < -20 && now - O.pullAt < 450) { const pm = hv || O.out.moons.filter((m) => m.z >= 0).sort((x, y) => y.r - x.r)[0]; if (pm) { g.lineWidth = 2.4; g.strokeStyle = T.cta; g.beginPath(); g.arc(pm.x, pm.y, pm.r + 9, -Math.PI / 2, -Math.PI / 2 + TAU * clamp(-O.pull / 220, 0, 1)); g.stroke(); more = true; } }
    return more;
  },
});
})();
