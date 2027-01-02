/* wire.js: the kit's grown wire body, rebuilt in JavaScript from a limb's parameters.
   A port of Tools/Build/fauna_kit/organic.py (smooth, centre, sway6, glow2, tube with barbs, sheet) and of the part of
   body.from_spec that hands each limb what its parent is doing where they join. Held to the kit by
   /tmp/ladder/test/parity.js (max vertex difference 1e-3 u). Runs in node (module.exports) and in the page (window.WIRE). */
(function (root) {
  'use strict';
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const norm = (a) => Math.sqrt(dot(a, a));
  const unit = (a) => { const n = norm(a); return n > 1e-12 ? [a[0] / n, a[1] / n, a[2] / n] : [0, 0, 1]; };   /* celestial.unit */
  const pyRound = (x) => { const f = Math.floor(x), d = x - f; return d > 0.5 ? f + 1 : d < 0.5 ? f : (f % 2 === 0 ? f : f + 1); };
  const ZERO6 = [0, 0, 0, 0, 0, 0];

  function smooth(points, n) {       /* n points along a Catmull-Rom curve through `points`, evenly spaced by arc length */
    if (points.length === 2) { const out = []; for (let k = 0; k < n; k++) out.push([0, 1, 2].map((i) => points[0][i] + (points[1][i] - points[0][i]) * k / (n - 1))); return out; }
    const p = [points[0]].concat(points, [points[points.length - 1]]), dense = [];
    for (let i = 1; i < p.length - 2; i++) for (let s = 0; s < 12; s++) { const t = s / 12.0;
      dense.push([0, 1, 2].map((c) => 0.5 * ((2 * p[i][c]) + (-p[i - 1][c] + p[i + 1][c]) * t + (2 * p[i - 1][c] - 5 * p[i][c] + 4 * p[i + 1][c] - p[i + 2][c]) * t * t
        + (-p[i - 1][c] + 3 * p[i][c] - 3 * p[i + 1][c] + p[i + 2][c]) * t * t * t))); }
    dense.push(points[points.length - 1].slice());
    const acc = [0.0]; for (let i = 1; i < dense.length; i++) acc.push(acc[i - 1] + norm(sub(dense[i], dense[i - 1])));
    const out = []; let j = 0;
    for (let k = 0; k < n; k++) { const want = acc[acc.length - 1] * k / (n - 1);
      while (j < acc.length - 2 && acc[j + 1] < want) j++;
      const span = Math.max(acc[j + 1] - acc[j], 1e-9), t = Math.min(1.0, Math.max(0.0, (want - acc[j]) / span));
      out.push([0, 1, 2].map((c) => dense[j][c] + (dense[j + 1][c] - dense[j][c]) * t)); }
    return out;
  }
  const length = (pts) => { let s = 0; for (let i = 1; i < pts.length; i++) s += norm(sub(pts[i], pts[i - 1])); return s; };
  const ringsOf = (sp) => Math.max(6, Math.floor(length(sp.path) / (sp.step || 0.9)) + 1);
  const centre = (sp, n) => smooth(sp.path, n || ringsOf(sp));
  const tangential = (p, fallback) => { const r = [p[0], p[1], 0.0]; return norm(r) > 1e-6 ? unit(cross([0.0, 0.0, 1.0], r)) : fallback; };

  function sway6(sw, p, s, normal, base) {      /* [sine part xyz, cosine part xyz]: offset(t) = S sin t + C cos t */
    const out = (base || ZERO6).slice(); if (!sw) return out;
    let d = sw.dir === undefined ? 'normal' : sw.dir;
    if (d === 'radial') { const r = [p[0], p[1], 0.0]; d = norm(r) > 1e-6 ? unit(r) : normal; }
    else if (d === 'tangent') d = tangential(p, normal);
    else if (d === 'normal') d = normal;
    const amp = sw.amp * Math.pow(s, sw.pow === undefined ? 1.4 : sw.pow), ph = (sw.phase || 0.0) + 2 * Math.PI * (sw.waves === undefined ? 1.0 : sw.waves) * s;
    for (let c = 0; c < 3; c++) { out[c] += d[c] * amp * Math.cos(ph); out[3 + c] -= d[c] * amp * Math.sin(ph); }
    return out;
  }
  function glow2(gl, s) { gl = gl || {}; const b = gl.bright || [1.0, 0.75]; return [b[0] + (b[1] - b[0]) * s, (gl.phase || 0.0) + 2 * Math.PI * (gl.waves === undefined ? 1.0 : gl.waves) * s]; }
  function swayAt(sp, at, base) { const P = centre(sp); let bi = 0, bd = 1e18; for (let k = 0; k < P.length; k++) { const d = norm(sub(P[k], at)); if (d < bd) { bd = d; bi = k; } }
    return sway6(sp.sway, P[bi], bi / (P.length - 1), unit(sp.normal || [0.0, 1.0, 0.0]), base); }

  /* A limb grown along sp.path. Returns flat arrays, and for each vertex the ring it belongs to (a barb: the ring it
     leaves from), which is what a transition moves a vertex by. */
  function tube(sp, base, baseEnd) {
    const full = base || ZERO6, P = centre(sp), n = P.length, g = sp.girth || [0.5, 0.2];
    const strands = sp.strands === undefined ? 3 : sp.strands, twist = sp.twist === undefined ? 1.5 : sp.twist;
    const normal = unit(sp.normal || [0.0, 1.0, 0.0]), ties = sp.ties === undefined ? 3 : sp.ties;
    const verts = [], edges = [], sway = [], glow = [], ring = [], frames = [];
    for (let i = 0; i < n; i++) { const p = P[i], s = i / (n - 1), t = unit(sub(P[Math.min(i + 1, n - 1)], P[Math.max(i - 1, 0)]));
      const ref = Math.abs(dot(t, normal)) < 0.95 ? normal : [1.0, 0.0, 0.0], a1 = unit(cross(ref, t)), a2 = cross(t, a1); frames.push([t, a1, a2]);
      const r = g[0] + (g[1] - g[0]) * s, here = baseEnd ? full.map((v, c) => v + (baseEnd[c] - v) * s) : base;
      const sw = sway6(sp.sway, p, s, normal, here), gl = glow2(sp.glow, s);
      for (let k = 0; k < strands; k++) { const ang = 2 * Math.PI * (k / strands + twist * s);
        verts.push([0, 1, 2].map((c) => p[c] + r * (Math.cos(ang) * a1[c] + Math.sin(ang) * a2[c]))); sway.push(sw); glow.push(gl); ring.push(i);
        if (i > 0) edges.push([(i - 1) * strands + k, i * strands + k]); }
      if (strands > 1 && i % ties === 0) for (let k = 0; k < strands; k++) edges.push([i * strands + k, i * strands + (k + 1) % strands]); }
    const barbs = sp.barbs;
    if (barbs) { const count = barbs.count, sides = barbs.sides === undefined ? 2 : barbs.sides, L = barbs.length || [3.0, 1.0];
      const lean = (barbs.angle === undefined ? 60.0 : barbs.angle) * Math.PI / 180, f0 = barbs.from === undefined ? 0.08 : barbs.from, f1 = barbs.to === undefined ? 0.97 : barbs.to;
      const flut = barbs.flutter === undefined ? 0.25 : barbs.flutter;
      for (let b = 0; b < count; b++) { const s = f0 + (f1 - f0) * b / Math.max(1, count - 1), i = Math.min(n - 1, pyRound(s * (n - 1)));
        const p = P[i], t = frames[i][0], a1 = frames[i][1], bd = barbs.dir;
        let lat0 = bd === 'tangent' ? tangential(p, a1) : (Array.isArray(bd) ? bd.map(Number) : a1);
        lat0 = unit(sub(lat0, t.map((v) => v * dot(lat0, t)))); const other = cross(t, lat0), ln = L[0] + (L[1] - L[0]) * s;
        const sw0 = sway6(sp.sway, p, s, normal, base), gl0 = glow2(sp.glow, s);
        for (let k = 0; k < sides; k++) { const ang = 2 * Math.PI * k / sides, lat = [0, 1, 2].map((c) => Math.cos(ang) * lat0[c] + Math.sin(ang) * other[c]);
          const d = [0, 1, 2].map((c) => Math.sin(lean) * lat[c] + Math.cos(lean) * t[c]), first = verts.length;
          for (let j = 0; j < 4; j++) { const u = j / 3.0, fl = flut * ln * u * u;
            verts.push([0, 1, 2].map((c) => p[c] + d[c] * ln * u + t[c] * ln * 0.18 * u * u));
            sway.push([0, 1, 2, 3, 4, 5].map((c) => c < 3 ? sw0[c] + other[c] * fl * Math.cos(b * 0.7) : sw0[c] - other[c - 3] * fl * Math.sin(b * 0.7)));
            glow.push([gl0[0] * (0.9 - 0.45 * u), gl0[1] + 0.6 * u]); ring.push(i);
            if (j > 0) edges.push([first + j - 1, first + j]); } } } }
    return { verts, edges, sway, glow, ring, P, n, strands };
  }

  function sheet(a, b, across, baseA, baseB, every) {   /* a membrane woven between limb a and limb b */
    across = across === undefined ? 9 : across;
    const n = Math.max((every || 1.3) <= 1.3 ? 8 : 5, Math.floor(Math.max(length(a.path), length(b.path)) / (every || 1.3)) + 1), A = smooth(a.path, n), B = smooth(b.path, n);
    const na = unit(a.normal || [0, 1, 0]), nb = unit(b.normal || [0, 1, 0]), verts = [], edges = [], sway = [], glow = [], tris = [], ring = [], frac = [];
    for (let i = 0; i < n; i++) { const s = i / (n - 1), sa = sway6(a.sway, A[i], s, na, baseA), sb = sway6(b.sway, B[i], s, nb, baseB), ga = glow2(a.glow, s), gb = glow2(b.glow, s);
      for (let j = 0; j < across; j++) { const u = j / (across - 1);
        verts.push([0, 1, 2].map((c) => A[i][c] + (B[i][c] - A[i][c]) * u)); sway.push(sa.map((v, c) => v + (sb[c] - v) * u));
        glow.push([0.55 * (ga[0] + (gb[0] - ga[0]) * u), ga[1] + (gb[1] - ga[1]) * u]); ring.push(i); frac.push(u);
        const v = i * across + j;
        if (j > 0) edges.push([v - 1, v]);
        if (i > 0 && j % 2 === 0) edges.push([v - across, v]);
        if (i > 0 && j > 0) tris.push([v - across - 1, v - across, v], [v - across - 1, v, v - 1]); } }
    return { verts, edges, sway, glow, tris, ring, frac, n, across };
  }

  /* body.from_spec for a grown body: every limb with what its root rides, every membrane. */
  function build(body) {
    const by = {}; body.limbs.forEach((l) => (by[l.name] = l));
    const inherit = {};
    const baseOf = (l) => { if (!(l.name in inherit)) { const par = by[l.parent]; inherit[l.name] = par ? swayAt(par, l.path[0], baseOf(par)) : null; } return inherit[l.name]; };
    const limbs = body.limbs.map((l) => { const end = by[l.to_limb]; const t = tube(l, baseOf(l), end ? swayAt(end, l.path[l.path.length - 1], baseOf(end)) : null); t.name = l.name; t.limb = l; return t; });
    const membranes = (body.membranes || []).map((m) => { const s = sheet(by[m.a], by[m.b], m.across, baseOf(by[m.a]), baseOf(by[m.b]), m.every); s.name = m.name; s.a = m.a; s.b = m.b; return s; });
    return { limbs, membranes };
  }
  const api = { smooth, centre, ringsOf, length, sway6, glow2, swayAt, tube, sheet, build, unit, cross, dot, sub, norm };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.WIRE = api;
})(typeof window !== 'undefined' ? window : globalThis);
