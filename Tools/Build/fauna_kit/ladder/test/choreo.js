/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/choreo.js [alts]   the choreography bars, measured on the built page at t = 0.1 ... 0.9 of all 19 steps, down and up
   (with "alts": also every alternate picked for its rung, into and out of it, down and up):
   FLOAT  every prism within 3 u of a drawn wire vertex, or inside the cocoon round the crystal, or no further from wire than its own seat is at rest
   ROOTED every drawn limb's root within 1.5 u of drawn wire it grows from (or no further than it sits at rest in either body): a limb of its own
          line of parents in the body it is drawn in, or, for a paired limb, of its partner's line in the other body; or within 3.2 u of the crystal.
          (A wire whose first ring stands off the start of its own centreline at rest, a flared root, is allowed that much more.)
   PAIRED limbs that have a partner >= 0.9 x the smaller body's limb count (shipped mesh bodies have no limbs to pair)
   LIVE   wire drawn at every moment >= 0.6 x the smaller body's wire (steps with a shipped mesh body are listed, not counted)
   ARC    each paired limb's drawn wire, against the blend of that wire at rest and that wire laid on its partner's line at rest (as long as
          the partner's own wire is against its line at that moment, waving): within [0.8, 1.2]
   MESH-LIVE on a step with a shipped mesh body: the length of every limb or part drawn (a pair once, by its brightness) >= 0.5 x the smaller body's
          (a limb that folds onto a mesh part's line keeps its own length and has no partner: it is counted in ROOTED and MESH-LIVE, not in ARC)
   PLAN   the page's matching of limbs is the kit's (morph.py), step by step, on the base bodies */
const { chromium } = require('playwright');
const fs = require('fs');
const THREE_JS = (__THREE), ALTS = process.argv[2] === 'alts';
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1360, height: 900 }, deviceScaleFactor: 1 });
  const errors = []; page.on('pageerror', (e) => errors.push(e.message));
  await page.route('**/*', (route) => { const u = route.request().url(); if (u.startsWith('file:')) return route.continue(); if (u.includes('three.min.js')) return route.fulfill({ contentType: 'application/javascript', body: fs.readFileSync(THREE_JS) }); return route.abort(); });
  await page.goto('file://' + (process.env.PAGE || (__WORK + '/out/ladder.html'))); await page.waitForTimeout(1200);
  const res = await page.evaluate((ALTS) => {
    const L = window.__ladder, st = L.st, out = { float: { n: 0, ok: 0, worst: 0, wire: 0, cocoon: 0, seat: 0, bad: [] }, rooted: { n: 0, ok: 0, worst: 0, bad: [] }, plan: { n: 0, same: 0, diff: [] },
      paired: { n: 0, ok: 0, bad: [], none: [] }, live: { n: 0, ok: 0, worst: 9, bad: [], skipped: [] }, meshlive: { n: 0, ok: 0, worst: 9, bad: [], steps: [] }, arc: { n: 0, ok: 0, lo: 9, hi: 0, bad: [] }, steps: 0, altSteps: 0 };
    st.hold = true;
    const seg = (p, a, b) => { const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2], t = l2 > 1e-12 ? Math.max(0, Math.min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1] + (p[2] - a[2]) * d[2]) / l2)) : 0; return Math.hypot(a[0] + d[0] * t - p[0], a[1] + d[1] * t - p[1], a[2] + d[2] * t - p[2]); };
    /* the centreline a limb is DRAWN on, from the vertices themselves: the middle of each ring of strands that is shown (in the tank's space) */
    const rings = (X, ui) => { const U = X.units[ui], o = []; if (!U.rings) return null; for (let r = 0; r < U.rings; r++) { let x = 0, y = 0, z = 0, a = 0; for (let k = 0; k < U.strands; k++) { const v = U.v0 + r * U.strands + k; x += X.P[v * 3]; y += X.P[v * 3 + 1]; z += X.P[v * 3 + 2]; a = Math.max(a, X.A[v]); } o.push({ p: [x / U.strands + X.shift[0], y / U.strands + X.shift[1], z / U.strands + X.shift[2]], a }); } return o; };
    const plen = (rs, shownOnly) => { let s = 0; for (let k = 0; k + 1 < rs.length; k++) if (!shownOnly || (rs[k].a > 0 && rs[k + 1].a > 0)) s += Math.hypot(rs[k + 1].p[0] - rs[k].p[0], rs[k + 1].p[1] - rs[k].p[1], rs[k + 1].p[2] - rs[k].p[2]); return s; };
    /* how long this limb's wire is when it lies on its partner's line: its own rings, at their own shares, on the partner's centreline at rest */
    const onLine = (X, U, UO) => { let s = 0, q = null; for (let r = 0; r < U.rings; r++) { const x = Math.max(0, Math.min(1, X.sv[U.v0 + r * U.strands])) * 32, i = Math.min(31, Math.floor(x)), f = x - i, a = UO.curve[i], b = UO.curve[i + 1], p = [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]; if (q) s += Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]); q = p; } return s; };
    const toLine = (p, rs) => { const shown = rs.filter((r) => r.a > 0); if (!shown.length) return 1e9; let d = 1e18; if (shown.length === 1) d = Math.hypot(...[0, 1, 2].map((c) => shown[0].p[c] - p[c])); for (let k = 0; k + 1 < shown.length; k++) d = Math.min(d, seg(p, shown[k].p, shown[k + 1].p)); return d; };
    /* the drawn line of a unit that has no rings (a static mesh part): the page's own centreline for it, as far as it is drawn */
    const lineOf = (X, roles, ui) => { const rg = rings(X, ui); if (rg) return rg; const r = roles ? roles[ui] : null, open = r && r.gone !== undefined ? r.gone : 1, o = []; for (let k = 0; k <= 32; k++) { const q = L.drawnCentre(X, roles, ui, k / 32, undefined, undefined, [0, 0, 0]); o.push({ p: [q[0] + X.shift[0], q[1] + X.shift[1], q[2] + X.shift[2]], a: k / 32 <= open + 1e-6 && open > 0.001 ? 1 : 0 }); } return o; };
    const lineGap = (X, roles, ui, p) => { let d = 1e9, a = X.units[ui].par, g = 0; while (a >= 0 && g++ < 40) { d = Math.min(d, toLine(p, lineOf(X, roles, a))); a = X.units[a].par; } return d; };
    const restOf = (X, t) => { L.pose(X, t, null, null, 1); const g = {}, len = {}, own = {}, th = 2 * Math.PI * X.hz * t; let total = 0; X.units.forEach((U, i) => { const rg = rings(X, i); len[i] = rg ? plen(rg) : U.len; if (rg) total += len[i];
      /* how far the first ring of its wire stands from the start of its own centreline, at rest: a flared root. It keeps that when it moves. */
      if (rg) { const q = L.drawnCentre(X, null, i, 0, Math.sin(th), Math.cos(th), [0, 0, 0]); own[i] = Math.hypot(rg[0].p[0] - X.shift[0] - q[0], rg[0].p[1] - X.shift[1] - q[1], rg[0].p[2] - X.shift[2] - q[2]); } else own[i] = 0;
      g[i] = U.par >= 0 ? (rg ? lineGap(X, null, i, rg[0].p) : U.rootGap) : Math.hypot(...[0, 1, 2].map((c) => (rg ? rg[0].p[c] - X.shift[c] : U.curve[0][c]) - X.heart[c])); }); return { g, len, own, total }; };
    const check = (T, t, tag, o) => { const A = T.A, B = T.B, rA = restOf(A, t), rB = restOf(B, t), gA = rA.g, gB = rB.g, shipped = A.units.some((U) => U.whole) || B.units.some((U) => U.whole) || !rA.total || !rB.total;
      const pb = T.plan.bars; if (!pb.least) o.paired.none.push(tag); else { o.paired.n++; if (pb.pairs >= 0.9 * pb.least) o.paired.ok++; else o.paired.bad.push({ tag, pairs: pb.pairs, least: pb.least }); }
      if (shipped) o.live.skipped.push(tag);
      /* MESH-LIVE: on a step with a shipped mesh body, what is drawn (the length of every limb or part shown, a pair counted once on its one moving line, each by how bright it is) against the smaller body's own length */
      const whole = A.units.some((U) => U.whole) || B.units.some((U) => U.whole), sumLen = (X, r) => X.units.reduce((s, U, i) => s + r.len[i], 0), smaller = Math.min(sumLen(A, rA), sumLen(B, rB));
      const alphaU = (X, i) => { const U = X.units[i]; let a = 0; for (let v = U.v0; v < U.v0 + U.vn; v++) if (X.A[v] > a) a = X.A[v]; return a; };
      const lineLen = (X, roles, i) => { let s = 0, q = null; for (let k = 0; k <= 32; k++) { const c = L.drawnCentre(X, roles, i, k / 32, undefined, undefined, [0, 0, 0]), p = [c[0], c[1], c[2]]; if (q) s += Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]); q = p; } return s; };
      if (whole) o.meshlive.steps.push(tag);
      for (let k = 1; k <= 9; k++) { const u = k / 10; L.stepTransition(t, u); const w = u * u * (3 - 2 * u), H = [0, 1, 2].map((c) => A.heart[c] * (1 - w) + B.heart[c] * w);
        const V = []; for (const X of [A, B]) for (let v = 0; v < X.nv; v++) if (X.A[v] > 0) V.push(X.P[v * 3] + X.shift[0], X.P[v * 3 + 1] + X.shift[1], X.P[v * 3 + 2] + X.shift[2]);
        for (const p of T.plans) { const g = (p.a || p.b).g.position; let d = 1e18; for (let i = 0; i < V.length; i += 3) { const q = (V[i] - g.x) ** 2 + (V[i + 1] - g.y) ** 2 + (V[i + 2] - g.z) ** 2; if (q < d) d = q; } d = Math.sqrt(d);
          const inC = Math.hypot(g.x - H[0], g.y - H[1], g.z - H[2]) <= L.ZONE, seat = Math.max(p.a ? p.a.restGap : 0, p.b.restGap) + 0.5; o.float.n++;
          if (d <= 3) { o.float.ok++; o.float.wire++; } else if (inC) { o.float.ok++; o.float.cocoon++; } else if (d <= seat) { o.float.ok++; o.float.seat++; } else { o.float.worst = Math.max(o.float.worst, +d.toFixed(2)); if (o.float.bad.length < 12) o.float.bad.push({ tag, u, prism: (p.a || p.b).p.name, d: +d.toFixed(2), same: p.same, wc: +(p.wc || 0).toFixed(2) }); } }
        let drawn = 0;
        for (const [X, roles, gX, O, rolesO, gO, lenX, ownX, first] of [[A, T.rolesA, gA, B, T.rolesB, gB, rA.len, rA.own, true], [B, T.rolesB, gB, A, T.rolesA, gA, rB.len, rB.own, false]]) X.units.forEach((U, i) => { const me = rings(X, i); if (!me || !me.some((r) => r.a > 0)) return; const r = roles[i], UO = r.o ? O.units[r.oi] : null; o.rooted.n++;
          if (first || !r.o) drawn += plen(me, true);
          if (r.o && first && !r.fold) { const want = (1 - r.k) * lenX[i] + r.k * onLine(X, U, UO) * rB.len[r.oi] / Math.max(UO.len, 1e-9), got = plen(me), q = want > 1e-6 ? got / want : 1; o.arc.n++; o.arc.lo = Math.min(o.arc.lo, q); o.arc.hi = Math.max(o.arc.hi, q); if (q >= 0.8 && q <= 1.2) o.arc.ok++; else if (o.arc.bad.length < 12) o.arc.bad.push({ tag, u, limb: U.name, to: UO.name, ratio: +q.toFixed(3) }); }
          const p = me[0].p, wire = Math.min(lineGap(X, roles, i, p), r.o ? lineGap(O, rolesO, r.oi, p) : 1e9), heart = Math.hypot(p[0] - H[0], p[1] - H[1], p[2] - H[2]);
          const barW = Math.max(1.5, U.par >= 0 ? gX[i] || 0 : 0, UO && UO.par >= 0 ? gO[r.oi] || 0 : 0) + (ownX[i] || 0) + 0.25, barH = Math.max(3.2, U.par < 0 ? gX[i] || 0 : 0, UO && UO.par < 0 ? gO[r.oi] || 0 : 0) + (ownX[i] || 0) + 0.25;
          if (wire <= barW || heart <= barH) o.rooted.ok++; else { const over = Math.min(wire - barW, heart - barH); o.rooted.worst = Math.max(o.rooted.worst, +over.toFixed(2)); if (o.rooted.bad.length < 12) o.rooted.bad.push({ tag, u, limb: U.name, wire: +wire.toFixed(2), barW: +barW.toFixed(2), heart: +heart.toFixed(2), paired: !!r.o, cons: r.cons }); } });
        if (whole) { let got = 0;
          A.units.forEach((U, i) => { const r = T.rolesA[i], a = alphaU(A, i); if (r.o) got += lineLen(A, T.rolesA, i) * (r.fold ? a : Math.min(1, a + alphaU(B, r.oi))); else if (a > 0) { const rg = rings(A, i); got += rg ? plen(rg, true) : U.len * (r.infl !== undefined ? r.infl : 1); } });
          B.units.forEach((U, i) => { const r = T.rolesB[i], a = alphaU(B, i); if (r.o && r.fold) got += lineLen(B, T.rolesB, i) * a; else if (!r.o && a > 0) { const rg = rings(B, i); got += rg ? plen(rg, true) : U.len * (r.infl !== undefined ? r.infl : 1); } });
          const q = got / Math.max(smaller, 1e-9); o.meshlive.n++; o.meshlive.worst = Math.min(o.meshlive.worst, q); if (q >= 0.5) o.meshlive.ok++; else if (o.meshlive.bad.length < 12) o.meshlive.bad.push({ tag, u, share: +q.toFixed(3) }); }
        if (!shipped) { const q = drawn / Math.min(rA.total, rB.total); o.live.n++; o.live.worst = Math.min(o.live.worst, q); if (q >= 0.6) o.live.ok++; else if (o.live.bad.length < 12) o.live.bad.push({ tag, u, share: +q.toFixed(3) }); } } };
    const chain = []; for (let n = 20; n >= 1; n--) chain.push(L.leadOf(n));
    L.showBody(chain[0]);
    for (let i = 0; i + 1 < chain.length; i++) { if (!L.killPrism()) break; check(st.trans, 3.3 + i * 0.37, chain[i] + '>' + chain[i + 1], out); L.finishTransition(); out.steps++; }
    for (let i = chain.length - 1; i > 0; i--) { if (!L.feed()) break; check(st.trans, 7.9 + i * 0.29, st.trans.A.key + '>' + st.trans.B.key, out); L.finishTransition(); out.steps++; }
    /* the page's plan against the kit's, on the base bodies (no element form) */
    for (let i = 0; i + 1 < chain.length; i++) { const a = chain[i], b = chain[i + 1], kit = (L.LD.transitions || {})[a + '>' + b]; if (!kit) continue; const pj = L.planJS(L.makeLayer(a, 'none'), L.makeLayer(b, 'none')), mine = pj.ids.map((p) => p.join('>')).sort().join(' '), theirs = kit.pairs.map((p) => p.join('>')).sort().join(' '); out.plan.n++;
      /* a body that is the same N times round its axis has matchings that cost exactly the same: the same pairs, or as many at the same cost */
      if (mine === theirs || (pj.pairs.length === kit.pairs.length && Math.abs(pj.cost - kit.cost) < 2e-3)) out.plan.same++; else out.plan.diff.push({ step: a + '>' + b, page: pj.pairs.length, kit: kit.pairs.length, pageCost: pj.cost, kitCost: kit.cost }); }
    /* every alternate, picked for its rung: into it and out of it, down and up */
    if (ALTS) { const alt = JSON.parse(JSON.stringify(out)); alt.float = { n: 0, ok: 0, worst: 0, wire: 0, cocoon: 0, seat: 0, bad: [] }; alt.rooted = { n: 0, ok: 0, worst: 0, bad: [] }; alt.paired = { n: 0, ok: 0, bad: [], none: [] }; alt.live = { n: 0, ok: 0, worst: 9, bad: [], skipped: [] }; alt.meshlive = { n: 0, ok: 0, worst: 9, bad: [], steps: [] }; alt.arc = { n: 0, ok: 0, lo: 9, hi: 0, bad: [] }; alt.steps = 0;
      for (let n = 1; n <= 20; n++) for (const k of (L.RUNGS[String(n)] || []).slice(1)) { st.pick[n] = k; const up = n < 20 ? L.leadOf(n + 1) : null, tt = 2.1 + n * 0.31;
        const go = (fn) => { if (!fn()) return false; check(st.trans, tt + alt.steps * 0.07, st.trans.A.key + '>' + st.trans.B.key, alt); L.finishTransition(); alt.steps++; return true; };
        if (up) { L.showBody(up); go(L.killPrism); } else L.showBody(k);
        if (n > 1) { go(L.killPrism); go(L.feed); }
        if (up) go(L.feed);
        delete st.pick[n]; }
      out.alt = alt; }
    st.hold = false; return out; }, ALTS);
  const P = (b) => (b ? 'PASS' : 'FAIL');
  const show = (o, label, want) => { const f = o.float, r = o.rooted, pr = o.paired, lv = o.live, ar = o.arc, ml = o.meshlive;
    console.log(`${label}: ${o.steps} steps measured${want ? ' of ' + want : ''}, nine moments each`);
    console.log(`FLOAT  prisms on wire or in the cocoon: ${f.ok} of ${f.n} (${f.wire} within 3 u of wire, ${f.cocoon} in the cocoon, ${f.seat} no further than their own seat at rest); worst ${f.worst} u (floor 100%): ${P(f.ok === f.n && (!want || o.steps === want))}`); f.bad.forEach((b) => console.log('   ' + JSON.stringify(b)));
    console.log(`ROOTED limbs on live wire of their line, or at the crystal: ${r.ok} of ${r.n}; worst ${r.worst} u over (floor 100%): ${P(r.ok === r.n)}`); r.bad.forEach((b) => console.log('   ' + JSON.stringify(b)));
    console.log(`PAIRED limbs with a partner >= 0.9 x the smaller body's limbs: ${pr.ok} of ${pr.n} steps: ${P(pr.ok === pr.n)}; steps with no limbs to pair: ${[...new Set(pr.none)].join(', ') || 'none'}`); pr.bad.forEach((b) => console.log('   ' + JSON.stringify(b)));
    console.log(`LIVE   wire drawn >= 0.6 x the smaller body's: ${lv.ok} of ${lv.n} moments, least ${lv.worst === 9 ? '-' : lv.worst.toFixed(3)}: ${P(lv.ok === lv.n)}; not counted (a shipped mesh body): ${[...new Set(lv.skipped)].length} steps`); lv.bad.forEach((b) => console.log('   ' + JSON.stringify(b)));
    console.log(`MESH-LIVE body drawn >= 0.5 x the smaller body's, on steps with a shipped mesh body: ${ml.ok} of ${ml.n} moments over ${[...new Set(ml.steps)].length} steps, least ${ml.worst === 9 ? '-' : ml.worst.toFixed(3)}: ${P(ml.ok === ml.n)}`); ml.bad.forEach((b) => console.log('   ' + JSON.stringify(b)));
    console.log(`ARC    paired limbs' drawn length against the blend of their two lengths: ${ar.ok} of ${ar.n} within [0.8, 1.2]; range ${ar.lo === 9 ? '-' : ar.lo.toFixed(3)} to ${ar.hi.toFixed(3)}: ${P(ar.ok === ar.n)}`); ar.bad.forEach((b) => console.log('   ' + JSON.stringify(b)));
    return f.ok === f.n && r.ok === r.n && pr.ok === pr.n && lv.ok === lv.n && ar.ok === ar.n && ml.ok === ml.n; };
  let ok = show(res, 'flagships', 38);
  console.log(`PLAN   the page's matching against the kit's: ${res.plan.same} of ${res.plan.n} steps the same pairs (or as many pairs at the same cost): ${P(res.plan.same === res.plan.n)}`); res.plan.diff.forEach((b) => console.log('   ' + JSON.stringify(b)));
  if (res.alt) ok = show(res.alt, 'alternates', 0) && ok;
  console.log('page errors: ' + errors.length); errors.slice(0, 5).forEach((e) => console.log('  ' + e));
  const brief = (o) => ({ float: { n: o.float.n, ok: o.float.ok, worst: o.float.worst }, rooted: { n: o.rooted.n, ok: o.rooted.ok, worst: o.rooted.worst }, paired: { n: o.paired.n, ok: o.paired.ok }, live: { n: o.live.n, ok: o.live.ok, worst: o.live.worst, skipped: [...new Set(o.live.skipped)].length }, meshlive: { n: o.meshlive.n, ok: o.meshlive.ok, worst: o.meshlive.worst, steps: [...new Set(o.meshlive.steps)].length }, arc: { n: o.arc.n, ok: o.arc.ok, lo: o.arc.lo, hi: o.arc.hi }, steps: o.steps });
  const prev = fs.existsSync((__WORK + '/test/choreo_result.json')) ? JSON.parse(fs.readFileSync((__WORK + '/test/choreo_result.json'), 'utf8')) : {};
  const outJ = Object.assign(brief(res), { plan: { n: res.plan.n, same: res.plan.same } }); outJ.alt = res.alt ? brief(res.alt) : prev.alt;
  fs.writeFileSync((__WORK + '/test/choreo_result.json'), JSON.stringify(outJ));
  fs.writeFileSync((__WORK + '/test/choreo_detail') + (ALTS ? '_alts' : '') + '.json', JSON.stringify(res, null, 1));
  await browser.close(); process.exit(ok && res.plan.same === res.plan.n && !errors.length ? 0 : 1);
})();
