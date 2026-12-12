/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/page.js [smoke|full] [keys]   headless checks of /tmp/ladder/out/ladder.html
   Bars: no page errors; end bodies exact (a transition's first frame is the old body, its last the new one);
   the moving centreline is never stretched past 1.5x; prisms conserved at every step down and up. */
const { chromium } = require('playwright');
const fs = require('fs');
const THREE_JS = (__THREE);   // the same r128 the page asks cdnjs for; this machine cannot reach cdnjs
const mode = process.argv[2] || 'smoke';
const SH = (__WORK + '/test/shots/');
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1360, height: 900 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
  await page.route('**/*', (route) => {
    const u = route.request().url();
    if (u.startsWith('file:')) return route.continue();
    if (u.includes('three.min.js')) return route.fulfill({ contentType: 'application/javascript', body: fs.readFileSync(THREE_JS) });
    return route.abort();
  });
  await page.goto('file://' + (process.env.PAGE || (__WORK + '/out/ladder.html')) + '');
  await page.waitForTimeout(1500);
  const has = await page.evaluate(() => !!window.__ladder);
  if (!has) { console.log('no __ladder'); console.log(errors.join('\n')); await page.screenshot({ path: SH + 'fail.png' }); await browser.close(); process.exit(1); }
  const shot = async (name, full, wait) => { await page.waitForTimeout(wait || 350); await page.screenshot({ path: SH + name + '.png', fullPage: !!full }); };
  const keys = (process.argv[3] || 'plume,shark,manta,tadpole').split(',').filter(Boolean);
  for (const k of keys) { await page.evaluate((k) => window.__ladder.showBody(k), k); await shot('body_' + k, false, 900); }
  let fail = 0;
  if (mode === 'full') {
    const res = await page.evaluate(() => {
      const L = window.__ladder, st = L.st, out = { exact: [], stretch: 0, steps: 0, prisms: [], bodies: Object.keys(L.LD.bodies).length };
      const chain = []; for (let n = 20; n >= 1; n--) chain.push(L.leadOf(n));
      st.hold = true;
      const snap = (key, t) => { const A = L.makeLayer(key); L.pose(A, t, null, null, 1); return Float32Array.from(A.P); };
      const diff = (a, b) => { let m = 0; for (let i = 0; i < a.length; i++) m = Math.max(m, Math.abs(a[i] - b[i])); return m; };
      const visible = (X) => X.prisms.filter((p) => p.g.visible && p.g.parent).length;
      /* down: 20 -> 1 */
      let kills = 0; L.showBody(chain[0]); const start = st.alive;
      for (let i = 0; i + 1 < chain.length; i++) {
        const a = chain[i], b = chain[i + 1], t = 3.7 + i * 0.41, before = st.alive;
        const pa = snap(a, t), pb = snap(b, t);
        if (!L.killPrism()) { out.exact.push({ step: a + '>' + b, error: 'killPrism refused' }); break; } kills++;
        const T = st.trans; L.stepTransition(t, 0); const d0 = diff(T.A.P, pa); let a0 = 1; for (let k = 0; k < T.A.A.length; k++) a0 = Math.min(a0, T.A.A[k]);
        /* centreline of every bending limb at three points of the bend, against the longer of its two ends */
        let worst = 0;
        T.A.units.forEach((U, ui) => { const r = T.rolesA[ui]; if (!r.o) return; for (const w of [0.25, 0.5, 0.75]) for (let k = 0; k < 32; k++) {
          const seg = (c) => Math.hypot(c[k + 1][0] - c[k][0], c[k + 1][1] - c[k][1], c[k + 1][2] - c[k][2]);
          const m = Math.hypot(...[0, 1, 2].map((c) => (1 - w) * (U.curve[k + 1][c] - U.curve[k][c]) + w * (r.o.curve[k + 1][c] - r.o.curve[k][c])));
          const ref = Math.max(seg(U.curve), seg(r.o.curve)); if (ref > 1e-9) worst = Math.max(worst, m / ref); } });
        out.stretch = Math.max(out.stretch, worst);
        for (const u of [0.2, 0.5, 0.8]) { L.stepTransition(t, u); const seen = T.map.length + T.born.filter((p) => p.g.visible).length; if (T.map.length + T.born.length !== T.B.body.count) out.prisms.push({ step: a + '>' + b, u, error: 'seats', mapped: T.map.length, born: T.born.length }); }
        L.stepTransition(t, 1); const d1 = diff(T.B.P, pb); let a1 = 1; for (let k = 0; k < T.B.A.length; k++) a1 = Math.min(a1, T.B.A[k]); let aOld = 0; for (let k = 0; k < T.A.A.length; k++) aOld = Math.max(aOld, T.A.A[k]);
        const mapped = T.map.length, freedNow = T.freed.length, born = T.born.length;
        L.finishTransition(); out.steps++;
        const ok = before === 1 + mapped + freedNow && st.alive === L.cur.body.count && visible(L.cur) === st.alive && start === st.alive + kills + st.freed;
        out.exact.push({ step: a + '>' + b, first: d0, last: d1, oldAlphaAtEnd: aOld, newAlphaAtEnd: a1, oldAlphaAtStart: a0 });
        out.prisms.push({ step: a + '>' + b, before, killed: 1, mapped, freed: freedNow, born, after: st.alive, ok });
      }
      /* up: 1 -> 20 */
      out.up = [];
      for (let i = chain.length - 1; i > 0; i--) { const before = st.alive; if (!L.feed()) { out.up.push({ at: st.key, error: 'feed refused' }); break; } const T = st.trans, t = 9.1 + i * 0.3, pb = snap(T.B.key, t), pa = snap(T.A.key, t);
        L.stepTransition(t, 0); const d0 = diff(T.A.P, pa); L.stepTransition(t, 1); const d1 = diff(T.B.P, pb); const mapped = T.map.length, born = T.born.length; L.finishTransition();
        out.up.push({ step: T.A.key + '>' + T.B.key, first: d0, last: d1, ok: mapped === before && mapped + born === st.alive && visible(L.cur) === st.alive }); }
      st.hold = false; return out;
    });
    const worstFirst = Math.max(...res.exact.map((e) => e.first || 0)), worstLast = Math.max(...res.exact.map((e) => e.last || 0));
    const upFirst = Math.max(...res.up.map((e) => e.first || 0)), upLast = Math.max(...res.up.map((e) => e.last || 0));
    const errs = res.exact.filter((e) => e.error).concat(res.prisms.filter((e) => e.error || e.ok === false), res.up.filter((e) => e.error || e.ok === false));
    const alphaBad = res.exact.filter((e) => e.oldAlphaAtEnd > 0 || e.newAlphaAtEnd < 1 || e.oldAlphaAtStart < 1);
    const P = (b) => (b ? 'PASS' : 'FAIL');
    console.log(`bodies in the page: ${res.bodies}; steps down: ${res.steps} of 19; steps up: ${res.up.length} of 19`);
    console.log(`end bodies exact, down: first frame differs from the old body by ${worstFirst}, last from the new by ${worstLast} (bar 0): ${P(worstFirst === 0 && worstLast === 0 && res.steps === 19)}`);
    console.log(`end bodies exact, up: first ${upFirst}, last ${upLast} (bar 0): ${P(upFirst === 0 && upLast === 0 && res.up.length === 19)}`);
    console.log(`fade at the ends (old wire fully shown at the start and fully gone at the end, new wire fully shown at the end): ${P(!alphaBad.length)}` + (alphaBad.length ? ' ' + JSON.stringify(alphaBad.slice(0, 3)) : ''));
    console.log(`moving centreline against the longer of its two ends: ${res.stretch.toFixed(4)} (bar 1.5): ${P(res.stretch <= 1.5)}`);
    console.log(`prisms conserved at every step, down and up: ${P(!errs.length)}`); errs.slice(0, 8).forEach((e) => console.log('   ' + JSON.stringify(e)));
    if (worstFirst || worstLast || upFirst || upLast || alphaBad.length || res.stretch > 1.5 || errs.length || res.steps !== 19 || res.up.length !== 19) fail = 1;
    fs.writeFileSync((__WORK + '/test/page_result.json'), JSON.stringify(res, null, 1));
    /* a real-time step, looked at mid-way */
    await page.evaluate(() => { window.__ladder.showBody('plume'); }); await page.waitForTimeout(500);
    await page.evaluate(() => window.__ladder.killPrism()); await shot('mid_20_19_a', false, 700); await shot('mid_20_19_b', false, 500); await shot('mid_20_19_c', false, 1300);
    await page.evaluate(() => { window.__ladder.showBody('hornet'); window.__ladder.killPrism(); }); await shot('mid_11_10', false, 1100);
    await page.evaluate(() => { window.__ladder.showBody('turtle'); window.__ladder.killPrism(); }); await shot('mid_18_17', false, 1100);
    for (const el of ['Charge', 'Mass', 'Space']) { await page.evaluate((el) => { window.__ladder.showBody('nettle'); window.__ladder.setElement(el); }, el); await shot('el_' + el, false, 1200); }
    await page.evaluate(() => { window.__ladder.setElement('Time'); window.__ladder.showBody('ray'); window.__ladder.assassin(); }); await shot('assassin', false, 700);
    /* colonies, when the page was built with colony data: every species at its top, then the whole way down and up */
    const hasCD = await page.evaluate(() => !!(window.__ladder.CD && window.__ladder.CD.species));
    if (hasCD) {
      const sps = await page.evaluate(() => Object.keys(window.__ladder.CD.species).map((k) => ({ k, hi: window.__ladder.CD.species[k].crystals[1], lo: window.__ladder.CD.species[k].crystals[0] })));
      for (const s of sps) { const r = await page.evaluate(async (s) => { const L = window.__ladder; const r = L.drawColony(s.k, s.hi); await new Promise((ok) => setTimeout(ok, 4000)); const i = L.R3.info.render; return { r, fps: +L.fps.v.toFixed(1), cpu_ms: +L.fps.cpu.toFixed(2), calls: i.calls, tris: i.triangles, prisms: L.prismsLeft() }; }, s);
        console.log(`colony ${s.k} at ${s.hi} crystals: ` + JSON.stringify(r)); await shot('colony_' + s.k + '_top', false, 200);
        await page.evaluate((s) => window.__ladder.drawColony(s.k, s.lo), s); await shot('colony_' + s.k + '_low', false, 2500); }
      const big = sps.slice().sort((a, b) => b.hi - a.hi)[0];
      const walk = await page.evaluate((big) => { const L = window.__ladder, st = L.st, C = L.colony, out = { bad: [], down: 0, up: 0, kinds: [] };
        st.hold = true; L.drawColony(big.k, big.hi); const start = L.prismsLeft(); let now = performance.now() / 1000 + 10; let kind = C.sp.name; out.kinds.push(kind + '@' + C.c);
        /* a few single prisms first, then crystal by crystal */
        for (let i = 0; i < 3; i++) L.colonyKill(); if (L.prismsLeft() + C.lost + st.freed !== start) out.bad.push({ at: 'kill', left: L.prismsLeft(), lost: C.lost, freed: st.freed, start });
        let guard = 0; while (C.on && guard++ < 400) { const c = C.c, before = L.prismsLeft(), freed0 = st.freed, name = C.sp.name; if (!L.colonyAssassin(true)) { out.bad.push({ at: c, error: 'refused' }); break; } now += 5; if (C.on) L.stepColony(now); out.down++;
          if (C.on) { if (C.sp.name !== name) { out.kinds.push(C.sp.name + '@' + C.c); } if (C.c !== c - 1 || C.rows.length !== C.c) out.bad.push({ at: c, c: C.c, rows: C.rows.length }); if (C.sp.name === name && L.prismsLeft() + (st.freed - freed0) !== before) out.bad.push({ at: c, error: 'prisms', before, left: L.prismsLeft(), freed: st.freed - freed0 }); } }
        out.small = st.key + ' with ' + st.alive; out.kinds.push(st.key + '@1');
        guard = 0; while (!st.dead && guard++ < 40) { if (!L.killPrism()) break; if (st.trans) L.finishTransition(); } out.deadAtEnd = st.dead;
        /* and up again from shards */
        guard = 0; L.feed(); while (!C.on && guard++ < 40) { if (!L.feed()) break; if (st.trans) L.finishTransition(); } out.enter = C.on ? C.sp.name + '@' + C.c : 'never';
        guard = 0; while (C.on && guard++ < 400) { const c = C.c, name = C.sp.name; if (!L.colonyFeed(true)) break; now += 5; L.stepColony(now); out.up++; if (C.sp.name !== name) out.kinds.push(C.sp.name + '@' + C.c); if (C.c !== c + 1 || C.rows.length !== C.c) out.bad.push({ up: c, c: C.c, rows: C.rows.length }); }
        out.top = C.sp.name + '@' + C.c + ' with ' + L.prismsLeft() + ' prisms, ' + (C.len / L.LD.cell).toFixed(2) + ' cells'; st.hold = false; return out; }, big);
      console.log('colony walk: ' + JSON.stringify(walk)); console.log(`colony walk down to shards and back up, counts and prisms kept at every step: ${walk.bad.length || !walk.deadAtEnd ? 'FAIL' : 'PASS'}`); if (walk.bad.length || !walk.deadAtEnd) fail = 1;
      await shot('colony_walk_top', false, 2500);
    }
    /* the colony draw path: 100 members of one body, instanced */
    const col = await page.evaluate(async () => { const L = window.__ladder; const r = L.demoColony(100, 'ray'); await new Promise((ok) => setTimeout(ok, 3500)); const i = L.R3.info.render; return { r, fps: L.fps.v, cpu: L.fps.cpu, calls: i.calls, tris: i.triangles }; });
    console.log('colony path, 100 instanced members: ' + JSON.stringify(col) + ' (software renderer: the frame rate here says nothing about a real GPU)');
    await shot('colony_100', false, 300);
    await page.evaluate(() => window.__ladder.showBody('plume'));
    await shot('page_full', true, 600);
  }
  const real = errors.filter((e) => !/ERR_FAILED|net::/.test(e));
  console.log('page errors: ' + real.length + ': ' + (real.length ? 'FAIL' : 'PASS')); real.slice(0, 12).forEach((e) => console.log('  ' + e));
  await browser.close();
  process.exit(real.length || fail ? 1 : 0);
})();
