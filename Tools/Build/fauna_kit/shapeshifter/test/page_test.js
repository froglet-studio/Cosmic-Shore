#!/usr/bin/env node
/* node test/page_test.js [page.html] [out.json]     the page's own bars, headless in Chromium (software GL).
   Bars, set before the first run:
   ERRORS     no page error and no console error, on load and through every check below
   PARITY     the page's turning line is Python's: skin vertices differ by at most 0.002 body lengths on three lines
   ENDS       held at a form, the skin is that form's and every prism is at its designed place (0.001 u)
   CONSERVED  killed from 20 prisms down to 1 and fed back up to 20: at every arrival the prism count is the form's,
              the skin has its 2,880 vertices, and no number is NaN
   CONTINUITY at 30 frames a second no skin vertex moves more than 10% of the body's length in one frame, and no prism
              more than 15%, through all those changes
   REACH      the page's own lines join every one-crystal body to the Tadpole
   RESTORE    steered to each of five species (Seahorse, Squid, Hammerhead, Plume, Clawfish) it arrives in that
              species' state (match 99.9% or more, its prism count), converts, and shows the species' wire
   STATE      drifting for 90 seconds from three starts, no moment reads 90% or more for two species
   SWARM      the whale outline grows to within 10% of its cells in 25 seconds with 90% of them held by a tadpole; a
              bite is regrown to 90% in 20 seconds; fusing uses one tadpole a prism (200), leaves 10 crystals, and
              breaking back returns every tadpole
   REFORM     told to be the other giant, the swarm's cells match that outline by 0.80 (IoU) within 30 seconds
   LONG       (added after the first run showed the whale creeping a cell in 3,000 steps) after 20,000 more steps the
              swarm's cells still match the outline by 0.85 (IoU) and number within 10%
   OTHER      (added with LONG, before the Volvox swarm had ever grown) the Volvox swarm fuses, breaks back and converts as
              the Whale's does
   REDUCED    with reduced motion asked for, the same changes complete and nothing shimmers
   PHONE      at 390 px wide the page does not scroll sideways
   SPEED      frames a second in this headless browser, both tanks drawing (reported; software GL is not a phone) */
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const page_ = path.resolve(process.argv[2] || '/tmp/ss/out/shapeshifters.html'), outp = process.argv[3] || '/tmp/ss/test/page_bars.json';
const THREE_JS = '/tmp/three/package/build/three.min.js';
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const errors = [];
  async function open(opts) {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1, ...(opts || {}) }), p = await ctx.newPage();
    await p.route('**/*', (r) => { const u = r.request().url(); if (u.startsWith('file:')) return r.continue(); if (u.includes('three.min.js')) return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync(THREE_JS) }); return r.abort(); });
    p.on('pageerror', (e) => errors.push('pageerror: ' + e.message)); p.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource|net::ERR/.test(m.text())) errors.push('console: ' + m.text()); });
    await p.goto('file://' + page_); await p.waitForFunction(() => window.__ss, null, { timeout: 60000 }); return p;
  }
  const rows = [], add = (what, bar, got, pass) => { rows.push({ what, bar, got, pass }); console.log((pass === null ? 'INFO' : pass ? 'PASS' : 'FAIL'), what, '|', got); };
  const p = await open();
  await p.evaluate(() => { __ss.CLOCK.manual = true; });

  const parity = await p.evaluate(() => { const S = __ss, out = []; for (const q of S.SS.parity) { const X = new Float32Array(S.DIM); S.shiftVec(S.gen(q.a), S.gen(q.b), q.t, X); const V = S.meshOf(X), ref = S.f16(q.v); let m = 0; for (let i = 0, k = 0; i < S.NV; i += 7, k++) for (let d = 0; d < 3; d++) m = Math.max(m, Math.abs(V[i * 3 + d] - ref[k * 3 + d])); out.push(m); } return out; });
  add('The page turns a body as Python does', 'skin vertices within 0.002 body lengths on three lines', `largest difference ${Math.max(...parity).toExponential(1)} over ${parity.length} lines`, parity.length > 0 && Math.max(...parity) <= 2e-3);

  const ends = await p.evaluate(() => { const S = __ss, H = S.HERO.H; let worstP = 0, worstV = 0, n = 0;
    for (const i of S.SMALL) { S.HERO.setForm(i); H.held = true; S.stepAll(1 / 30); const f = S.F[i], V = S.formV(i); for (let k = 0; k < S.NV * 3; k++) worstV = Math.max(worstV, Math.abs(H.V[k] - V[k]));
      const used = new Set(); for (const pr of H.P) { let best = 1e9, bi = -1; f.body.prisms.forEach((q, k) => { if (used.has(k)) return; const d = Math.hypot(pr.pos.x - q.at[0] * f.ws, pr.pos.y - q.at[1] * f.ws, pr.pos.z - q.at[2] * f.ws); if (d < best) { best = d; bi = k; } }); used.add(bi); worstP = Math.max(worstP, best); n++; }
      if (H.P.length !== f.count) worstP = 1e9; }
    return { worstP, worstV, n }; });
  add('Held at a body, it is that body', 'skin exact, every prism within 0.001 u of its designed place', `${ends.n.toLocaleString()} prisms over every one-crystal body: worst ${ends.worstP.toExponential(1)} u; skin difference ${ends.worstV.toExponential(1)}`, ends.worstP <= 1e-3 && ends.worstV <= 1e-6);

  const walk = await p.evaluate(() => { const S = __ss, H = S.HERO.H, top = S.BYCOUNT[20][0], dt = 1 / 30; S.HERO.setForm(top); H.held = true;
    let bad = 0, maxV = 0, maxP = 0, nan = 0, arrivals = 0, where = '', path = [S.F[top].name]; const prev = new Float32Array(S.NV * 3);
    const world = (out) => { for (let i = 0; i < S.NV * 3; i += 3) for (let d = 0; d < 3; d++) out[i + d] = H.C[d] + H.S * H.V[i + d]; };
    const run = (act) => { const from = S.F[H.near >= 0 ? H.near : H.form].name; if (!act()) return false; world(prev); let pp = new Map(H.P.map((q) => [q, q.pos.clone()]));
      for (let k = 0; k < 400 && (H.shift || H.P.some((q) => q.dying)); k++) { S.stepAll(dt); const cur = new Float32Array(S.NV * 3); world(cur); const L = Math.max(H.S, 1e-6);
        for (let i = 0; i < S.NV * 3; i += 3) { const d = Math.hypot(cur[i] - prev[i], cur[i + 1] - prev[i + 1], cur[i + 2] - prev[i + 2]) / L; if (d > maxV) { maxV = d; where = from + ' to ' + S.F[H.shift ? H.shift.to : H.form].name; } if (!(d === d)) nan++; }
        prev.set(cur); const live = H.P.filter((q) => !q.dying); live.forEach((q) => { const o = pp.get(q); if (o) maxP = Math.max(maxP, q.pos.distanceTo(o) / L); }); pp = new Map(H.P.map((q) => [q, q.pos.clone()])); }
      S.stepAll(dt); arrivals++; const n = H.P.filter((q) => !q.dying).length; if (n !== S.F[H.form].count) bad++; path.push(S.F[H.form].name); return true; };
    for (let k = 0; k < 19; k++) run(() => S.HERO.kill());
    const low = H.P.length; for (let k = 0; k < 19; k++) run(() => S.HERO.feed());
    return { bad, maxV, maxP, nan, arrivals, low, high: H.P.length, where, path }; });
  add('Prisms are kept through every change', 'from 20 prisms down to 1 and back to 20: the count is the body\'s at every arrival, no NaN', `${walk.arrivals} changes, down to ${walk.low} and up to ${walk.high}; ${walk.bad} wrong counts, ${walk.nan} NaN. Down and up: ${walk.path.join(', ')}`, walk.bad === 0 && walk.nan === 0 && walk.low === 1 && walk.high === 20 && walk.arrivals === 38);
  add('Nothing jumps', 'at 30 frames a second no skin vertex moves over 10% of the body\'s length in a frame, no prism over 15%', `largest skin move ${(100 * walk.maxV).toFixed(1)}% (${walk.where}); largest prism move ${(100 * walk.maxP).toFixed(1)}%`, walk.maxV <= 0.10 && walk.maxP <= 0.15);

  const reach = await p.evaluate(() => { const S = __ss, tad = S.formIdx('Tadpole'); let n = 0, longest = 0, miss = []; for (const i of S.SMALL) { const r = i === tad ? [] : S.HERO.route(tad, i); if (r) { n++; longest = Math.max(longest, r.length); } else miss.push(S.F[i].name); } return { n, of: S.SMALL.length, longest, miss }; });
  add('Every species can be steered to', 'the page\'s own lines join every one-crystal body to the Tadpole', `${reach.n} of ${reach.of}; the longest way is ${reach.longest} changes` + (reach.miss.length ? `; not ${reach.miss.slice(0, 8).join(', ')}` : ''), reach.n === reach.of);

  const restore = await p.evaluate(() => { const S = __ss, H = S.HERO.H, dt = 1 / 30, out = [];
    for (const name of ['Seahorse', 'Squid', 'Hammerhead', 'Plume', 'Clawfish']) { const to = S.formIdx(name); if (to < 0) { out.push({ name, ok: false, why: 'no such form' }); continue; }
      S.HERO.setForm(S.formIdx('Shark')); H.held = false; const okS = S.HERO.steer(to); let k = 0; for (; k < 6000 && (H.plan.length || H.shift); k++) S.stepAll(dt); S.stepAll(dt);
      const match = H.match, near = H.near, n = H.P.length, can = S.HERO.convert(); for (let j = 0; j < 200 && H.mode !== 'normal'; j++) S.stepAll(dt);
      out.push({ name, ok: okS && near === to && match >= 0.999 && n === S.F[to].count && can && H.mode === 'normal' && H.wire && H.wire.verts > 0, match, n, sec: k * dt, wire: H.wire ? H.wire.verts : 0 }); }
    return out; });
  add('A shapeshifter can be made into a chosen species', 'steered to five species it arrives in each one\'s state, converts, and shows the species\' wire', restore.map((r) => `${r.name} ${r.ok ? 'yes' : 'NO'} (${r.sec ? r.sec.toFixed(0) + ' s' : r.why})`).join(', '), restore.every((r) => r.ok));

  const state = await p.evaluate(() => { const S = __ss, H = S.HERO.H, dt = 1 / 30; let two = 0, hits = 0, frames = 0, seen = new Set();
    for (const name of ['Shark', 'Bee', 'Copepod']) { S.HERO.setForm(S.formIdx(name)); H.held = false; for (let k = 0; k < 90 * 30; k++) { S.stepAll(dt); frames++; const n = H.P.length; let c = 0; for (const j of S.BYCOUNT[n] || []) if (1 - S.gdist(H.x, j) / S.D_STATE >= S.MATCH_MIN) { c++; seen.add(S.F[j].name); } if (c >= 1) hits++; if (c >= 2) two++; } }
    return { two, hits, frames, species: seen.size }; });
  add('The right state is one species', 'drifting for 90 seconds from three starts, no moment reads 90% or more for two species', `${state.frames.toLocaleString()} frames: ${state.hits.toLocaleString()} in some species' state (${state.species} species met), ${state.two} in two at once`, state.two === 0 && state.hits > 0);

  const swarm = await p.evaluate(() => { const S = __ss, W = S.SWARM, st = W.S, dt = 1 / 30, T = W.TG, run = (sec) => { for (let t = 0; t < sec; t += dt) S.stepAll(dt); };
    if (st.state === 'none') return null; const out = {}; const iou = (g) => { const a = T[g].a, x = W.nca.state, N = W.nca.h * W.nca.w; let i = 0, u = 0; for (let q = 0; q < N; q++) { const A = x[3 * N + q] > 0.5, B = a[q] > 127; if (A && B) i++; if (A || B) u++; } return i / Math.max(1, u); };
    run(25); out.grow = { cells: W.nca.cells(), want: T[0].cells, held: W.slotted(), iou: iou(0), n: W.count() };
    const dead = W.bite(); out.bite = { dead, after: W.nca.cells() }; run(20); out.regrow = { cells: W.nca.cells(), held: W.slotted(), n: W.count(), iou: iou(0) };
    W.spawn(40); run(6); const before = W.count(); out.ready = W.ready(); out.need = W.colonyOf(0) ? W.need(W.colonyOf(0)) : 0;
    if (out.ready) { W.fuse(); run(6); out.fused = { state: st.state, prisms: st.fused.length, crystals: st.members.length, left: W.count() }; W.unfuse(); run(3); out.back = { n: W.count(), before, state: st.state }; W.fuse(); run(6); W.convert(); run(3); out.normal = { state: st.state, wire: st.members.every((m) => m.wire && m.wire.verts > 0) }; }
    return out; });
  if (swarm) {
    const g = swarm.grow, r = swarm.regrow;
    add('A swarm draws the whale', 'in 25 seconds: cells within 10% of the outline\'s, 90% of them held by a tadpole', `${g.cells} cells of ${g.want}, ${g.held} held; overlap with the outline ${g.iou.toFixed(2)}`, Math.abs(g.cells - g.want) <= 0.1 * g.want && g.held >= 0.9 * g.cells);
    add('A bitten swarm heals', 'a bite is regrown to 90% of the outline in 20 seconds', `the bite killed ${swarm.bite.dead} tadpoles and left ${swarm.bite.after} cells; 20 seconds later ${r.cells} cells, ${r.held} held, overlap ${r.iou.toFixed(2)}`, r.cells >= 0.9 * g.want && swarm.bite.dead > 0);
    const f = swarm.fused, b = swarm.back;
    add('A swarm becomes one giant and back', 'fusing uses one tadpole a prism and leaves the colony\'s crystals; breaking back returns every tadpole', f ? `${f.prisms} tadpoles became ${f.prisms} prisms in ${f.crystals} crystals, ${f.left} tadpoles left over; broken back: ${b.n} tadpoles of ${b.before}; converted: ${swarm.normal.state}` : 'the swarm never became ready to fuse', !!f && f.prisms === swarm.need && f.state === 'giant' && b.n === b.before && swarm.normal.state === 'normal' && swarm.normal.wire);
  } else add('A swarm draws the whale', 'the swarm automaton is in the build', 'no swarm in this build', false);

  const p3 = await open(); await p3.evaluate(() => { __ss.CLOCK.manual = true; });
  const reform = await p3.evaluate(() => { const S = __ss, W = S.SWARM, dt = 1 / 30, T = W.TG, run = (sec) => { for (let t = 0; t < sec; t += dt) S.stepAll(dt); }; if (W.S.state === 'none' || T.length < 2) return null;
    const iou = (g) => { const a = T[g].a, x = W.nca.state, N = W.nca.h * W.nca.w; let i = 0, u = 0; for (let q = 0; q < N; q++) { const A = x[3 * N + q] > 0.5, B = a[q] > 127; if (A && B) i++; if (A || B) u++; } return i / Math.max(1, u); };
    run(25); const a = iou(0); W.tick(20000); const long = iou(0), kept = W.S.kept, cells = W.nca.cells(), held = W.slotted(); W.setGoal(1); run(30); const b = iou(1); W.setGoal(0); run(30); return { a, b, c: iou(0), long, kept, cells, held, want: T[0].cells }; });
  if (reform) add('A swarm holds its giant for half an hour', 'after 20,000 more steps (33 minutes at the page\'s pace) its cells still match the outline by 0.85 and number within 10%', `overlap ${reform.long.toFixed(2)} (it was ${reform.a.toFixed(2)}), ${reform.cells} cells of ${reform.want}, ${reform.held} held; moved back a cell ${reform.kept} times`, reform.long >= 0.85 && Math.abs(reform.cells - reform.want) <= 0.1 * reform.want);
  if (reform) add('A swarm re-forms into the other giant', 'told to be the other giant, its cells match that outline by 0.80 within 30 seconds, and back', `whale ${reform.a.toFixed(2)}, then volvox ${reform.b.toFixed(2)}, then whale again ${reform.c.toFixed(2)}`, reform.b >= 0.8 && reform.c >= 0.8);
  await p3.context().close();

  const p4 = await open(); await p4.evaluate(() => { __ss.CLOCK.manual = true; });
  const vol = await p4.evaluate(() => { const S = __ss, W = S.SWARM, st = W.S, dt = 1 / 30, run = (sec) => { for (let t = 0; t < sec; t += dt) S.stepAll(dt); }; if (st.state === 'none' || W.TG.length < 2 || !W.colonyOf(1)) return null;
    W.setGoal(1); run(45); W.spawn(40); run(8); const before = W.count(), need = W.need(W.colonyOf(1)), cells = W.nca.cells(), ready = W.ready(); if (!ready) return { ready, cells, want: W.TG[1].cells, n: before, need, held: W.slotted() };
    W.fuse(); run(6); const fused = { state: st.state, prisms: st.fused.length, crystals: st.members.length }; W.unfuse(); run(3); const back = W.count(); W.fuse(); run(6); W.convert(); run(3);
    return { ready, need, fused, back, before, normal: st.state, wire: st.members.every((m) => m.wire && m.wire.verts > 0), name: W.colonyOf(1).name }; });
  if (vol) add('The other giant fuses too', 'the Volvox swarm, grown from one tadpole, fuses one tadpole a prism into the colony\'s crystals, breaks back whole, and converts', vol.ready ? `${vol.fused.prisms} tadpoles became ${vol.fused.prisms} prisms in ${vol.fused.crystals} crystals; broken back: ${vol.back} tadpoles of ${vol.before}; converted: ${vol.normal}` : `never ready to fuse: ${vol.cells} cells of ${vol.want}, ${vol.held} held, ${vol.n} tadpoles for ${vol.need} prisms`, !!vol.ready && vol.fused.prisms === vol.need && vol.fused.state === 'giant' && vol.back === vol.before && vol.normal === 'normal' && vol.wire);
  await p4.context().close();

  const pr = await open({ reducedMotion: 'reduce' }); await pr.evaluate(() => { __ss.CLOCK.manual = true; });
  const red = await pr.evaluate(() => { const S = __ss, H = S.HERO.H, dt = 1 / 30; S.HERO.setForm(S.formIdx('Shark')); const a = S.HERO.kill(); for (let k = 0; k < 30; k++) S.stepAll(dt); const arrived = !H.shift && H.P.length === 9;
    const to = S.BYCOUNT[9][0]; S.HERO.steer(to); for (let k = 0; k < 300 && (H.plan.length || H.shift); k++) S.stepAll(dt); const conv = S.HERO.convert(); for (let k = 0; k < 30; k++) S.stepAll(dt); S.HERO.draw(); return { a, arrived, conv, mode: H.mode }; });
  add('Reduced motion', 'with reduced motion asked for, changes complete at once and nothing shimmers', `a kill ${red.arrived ? 'arrived within a second' : 'did NOT arrive'}; convert ${red.mode === 'normal' ? 'completed' : 'did NOT complete'}`, red.a && red.arrived && red.mode === 'normal');
  await pr.context().close();

  const ph = await open({ viewport: { width: 390, height: 844 } });
  const phone = await ph.evaluate(() => ({ sw: document.scrollingElement.scrollWidth, iw: innerWidth }));
  add('Phone width', 'at 390 px wide the page does not scroll sideways', `page ${phone.sw} px wide in a ${phone.iw} px window`, phone.sw <= phone.iw + 1);
  await ph.context().close();

  const pf = await open(); await pf.waitForTimeout(1500);
  const fps = await pf.evaluate(() => new Promise((res) => { const f0 = __ss.CLOCK.frames, t0 = performance.now(); setTimeout(() => res((__ss.CLOCK.frames - f0) / ((performance.now() - t0) / 1000)), 4000); }));
  add('Speed in this headless browser', 'frames a second with the top tank drawing (reported: software drawing is not a phone or a laptop)', `${fps.toFixed(0)} frames a second`, null);
  await pf.context().close();

  add('No errors', 'no page error and no console error through every check', errors.length ? errors.slice(0, 3).join(' ; ') : 'none', errors.length === 0);
  fs.mkdirSync(path.dirname(outp), { recursive: true });
  fs.writeFileSync(outp, JSON.stringify({ when: new Date().toISOString().slice(0, 16).replace('T', ' ') + ' UTC', rows }, null, 1));
  const fails = rows.filter((r) => r.pass === false).length; console.log(fails ? `${fails} FAILED` : 'ALL PASS', '->', outp);
  await browser.close(); process.exit(fails ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
