/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/colony_kind.js [quick]   the colony side of the ladder page: change of kind member by member, picks, the swarm, the walks */
const { chromium } = require('playwright'); const fs = require('fs');
const PAGE = process.env.PAGE || (__WORK + '/out/ladder.html'), quick = process.argv[2] === 'quick';
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1200, height: 800 } }); const errors = []; page.on('pageerror', (e) => errors.push(e.message)); 
  await page.route('**/*', (route) => { const u = route.request().url(); if (u.startsWith('file:')) return route.continue(); if (u.includes('three.min.js')) return route.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return route.abort(); });
  await page.goto('file://' + PAGE); await page.waitForTimeout(1200);
  let fail = 0; const say = (name, ok, detail) => { console.log(`${name}: ${detail}: ${ok ? 'PASS' : 'FAIL'}`); if (!ok) fail = 1; };
  /* ---- KIND: every change of size, both ways, every pair of kinds */
  const kind = await page.evaluate(() => { const L = window.__ladder, st = L.st, C = L.colony, CD = L.CD, out = [];
    const sps = L.speciesList(), tiers = [...new Set(sps.map((s) => s.tier))], byTier = (t) => sps.filter((s) => s.tier === t), full = (sp, c) => sp.layouts[String(c)].reduce((n, m) => n + (sp.parts[m.part] ? sp.parts[m.part].prisms.length : 0), 0);
    const land = (toKey, c, time) => { /* every member against a fresh colony of the new kind at the same moment */ const mine = C.rows.map((r) => ({ id: r.id, P: r.P.slice(), Q: [r.Qn.x, r.Qn.y, r.Qn.z, r.Qn.w] })), left = L.prismsLeft(); const keep = { c: C.c, rows: C.rows.length };
      L.drawColony(toKey, c); L.stepColony(time); const ref = {}; C.rows.forEach((r) => (ref[r.id] = r)); let dp = 0, dq = 0; for (const m of mine) { const r = ref[m.id]; if (!r) { dp = 1e9; continue; } dp = Math.max(dp, Math.hypot(m.P[0] - r.P[0], m.P[1] - r.P[1], m.P[2] - r.P[2])); const sg = m.Q[0] * r.Qn.x + m.Q[1] * r.Qn.y + m.Q[2] * r.Qn.z + m.Q[3] * r.Qn.w < 0 ? -1 : 1, e = Math.hypot(m.Q[0] - sg * r.Qn.x, m.Q[1] - sg * r.Qn.y, m.Q[2] - sg * r.Qn.z, m.Q[3] - sg * r.Qn.w); dq = Math.max(dq, 4 * Math.asin(Math.min(1, e / 2))); } return { dp, dq, left, keep }; };
    st.hold = true; st.slowKind = true;
    for (let ti = tiers.length - 1; ti > 0; ti--) for (const a of byTier(tiers[ti])) for (const b of byTier(tiers[ti - 1])) { const ka = L.keyOfSpecies(a), kb = L.keyOfSpecies(b), c = b.crystals[1];
      /* down: a at c + 1 loses a crystal and becomes b at c */
      st.kindPick[b.tier] = kb; L.drawColony(ka, c + 1); L.stepColony(performance.now() / 1000); const before = L.prismsLeft(), w = L.witherer(), lost = w.left, f0 = st.freed; L.colonyAssassin(true); let K = C.kind;
      if (!K) { out.push({ step: `${a.name} > ${b.name}`, error: 'no change of kind' }); continue; }
      const rec = { step: `${a.name}@${c + 1} > ${b.name}@${c}`, members: K.members, kept: K.kept, freed: K.freed, cond: K.cond, old: before - lost, travel: Math.round(K.travel) }; let mids = 0, bad = 0;
      for (const u of [0.1, 0.3, 0.5, 0.7, 0.9]) { L.stepColony(K.t0 + K.total * u); mids++; for (const r of C.rows) if (![r.P[0], r.P[1], r.P[2], r.S, r.Qn.x].every(isFinite)) bad++; }
      const tEnd = K.t0 + K.total + 0.01; L.stepColony(tEnd); rec.done = !C.kind; rec.sp = C.sp.name; rec.nan = bad; const g = land(kb, c, tEnd); Object.assign(rec, { place: +g.dp.toFixed(4), turn: +g.dq.toFixed(5), after: g.left, want: full(b, c), rows: g.keep.rows });
      rec.ok = rec.done && !bad && rec.members[0] === rec.members[1] && rec.rows === c && rec.place <= 1 && rec.turn <= 0.01 && rec.after === rec.want && rec.kept + rec.freed === rec.old; out.push(rec);
      /* up: b at its top, full, is fed and becomes a at c + 1 */
      st.kindPick[a.tier] = ka; L.drawColony(kb, c); L.stepColony(performance.now() / 1000); const before2 = L.prismsLeft(); L.colonyFeed(true); K = C.kind;
      if (!K) { out.push({ step: `${b.name} > ${a.name}`, error: 'no change of kind' }); continue; }
      const up = { step: `${b.name}@${c} > ${a.name}@${c + 1} (fed)`, members: K.members, kept: K.kept, freed: K.freed, cond: K.cond, old: before2, travel: Math.round(K.travel) }; for (const u of [0.2, 0.5, 0.8]) L.stepColony(K.t0 + K.total * u);
      const tE = K.t0 + K.total + 0.01; L.stepColony(tE); up.done = !C.kind; const g2 = land(ka, c + 1, tE); Object.assign(up, { place: +g2.dp.toFixed(4), turn: +g2.dq.toFixed(5), after: g2.left, want: full(a, c + 1), rows: g2.keep.rows });
      up.ok = up.done && up.members[0] + 1 === up.members[1] && up.rows === c + 1 && up.place <= 1 && up.turn <= 0.01 && up.after === up.want && up.kept + up.freed === up.old; out.push(up); }
    /* Big to Small and back */
    for (const b of byTier(tiers[0])) { const kb = L.keyOfSpecies(b); st.kindPick = {}; L.drawColony(kb, 2); L.stepColony(performance.now() / 1000); const last = C.rows.find((r) => r !== L.witherer()), n = Math.min(L.LD.per_crystal, last.left); L.colonyAssassin(true); const K = C.kind;
      const rec = { step: `${b.name}@2 > Small`, members: K ? K.members : null, kept: K ? K.kept : null, freed: K ? K.freed : null, old: n }; if (K) { L.stepColony(K.t0 + K.total * 0.5); L.stepColony(K.t0 + K.total + 0.01); } rec.small = st.key + ' with ' + st.alive; rec.ok = !!K && !C.on && st.alive === n && rec.kept + rec.freed === n && L.root.visible; out.push(rec);
      st.kindPick[b.tier] = kb; L.showBody(L.leadOf(L.LD.per_crystal)); const had = st.alive; L.feed(); const K2 = C.kind, up = { step: `Small@${had} prisms > ${b.name}@2 (fed)`, on: C.on, sp: C.on ? C.sp.name : '', members: K2 ? K2.members : null, kept: K2 ? K2.kept : null, freed: K2 ? K2.freed : null, cond: K2 ? K2.cond : null }; if (K2) { L.stepColony(K2.t0 + K2.total * 0.5); L.stepColony(K2.t0 + K2.total + 0.01); }
      up.after = C.on ? L.prismsLeft() : -1; up.want = full(b, 2); up.ok = !!K2 && C.on && C.sp === b && C.c === 2 && C.rows.length === 2 && up.after === up.want && up.kept + up.freed === had; out.push(up); }
    st.hold = false; st.slowKind = false; st.kindPick = {}; return out; });
  let okN = 0; for (const r of kind) { if (r.ok) okN++; else console.log('  KIND FAIL ' + JSON.stringify(r)); }
  for (const r of kind) console.log('  ' + r.step + ': ' + (r.error || `members ${r.members ? r.members.join(' to ') : '-'}, kept ${r.kept}, freed ${r.freed === undefined ? '-' : r.freed}, condensed ${r.cond === undefined ? '-' : r.cond}` + (r.place !== undefined ? `, lands within ${r.place} u and ${r.turn} rad, prisms after ${r.after} (the new body holds ${r.want})` : r.small ? `, became ${r.small}` : `, prisms after ${r.after} (wants ${r.want})`) + (r.travel !== undefined ? `, travel ${r.travel} u` : '')));
  say('KIND, every change of size both ways, every pair of kinds', okN === kind.length, `${okN} of ${kind.length}`);
  /* ---- the default pick is the least travel, and a card's pick is obeyed */
  const pick = await page.evaluate(() => { const L = window.__ladder, st = L.st, C = L.colony, out = []; st.hold = true; const sps = L.speciesList(), tiers = [...new Set(sps.map((s) => s.tier))];
    for (let ti = tiers.length - 1; ti > 0; ti--) for (const a of sps.filter((s) => s.tier === tiers[ti])) { const c = a.hurt_to; st.kindPick = {}; L.drawColony(L.keyOfSpecies(a), c + 1); const rows = C.rows.filter((r) => r !== L.witherer()), ch = L.chooseKind(a, c, -1, rows); if (!ch) continue; const least = ch.all[0].to.name; L.colonyAssassin(true); const got = C.sp.name; if (C.kind) L.finishKind();
      let other = null, got2 = null; if (ch.all.length > 1) { other = ch.all[ch.all.length - 1].to; st.kindPick[other.tier] = L.keyOfSpecies(other); L.drawColony(L.keyOfSpecies(a), c + 1); L.colonyAssassin(true); got2 = C.sp.name; if (C.kind) L.finishKind(); }
      out.push({ from: a.name, least, got, travel: ch.all.map((x) => x.to.name + ' ' + Math.round(x.travel)), picked: other && other.name, got2, ok: got === least && (!other || got2 === other.name) }); }
    st.kindPick = {}; st.hold = false; return out; });
  for (const p of pick) console.log('  ' + JSON.stringify(p)); say('WHICH KIND, least travel by default and the card pick obeyed', pick.every((p) => p.ok), `${pick.filter((p) => p.ok).length} of ${pick.length}`);
  /* ---- SWARM */
  const swarm = await page.evaluate(() => { const L = window.__ladder, st = L.st, C = L.colony, out = []; st.hold = true;
    for (const b of L.speciesList().filter((s) => s.tier === L.speciesList()[0].tier)) { const k = L.keyOfSpecies(b), r = L.startSwarm(k); if (!r) { out.push({ k, error: 'did not start' }); continue; } const W = C.swarm, rec = { k, tadpoles: W.N, seats: W.seats.length, crystals: [W.N, C.c] }; let t = W.t0, drawn = 1e9, holdErr = -1, bad = 0;
      while (C.swarm) { t += 0.04; L.stepColony(t); if (C.swarm) { const n = C.pH.count + C.pS.count; drawn = Math.min(drawn, n); if (W.g >= 1 && t - W.t0 < W.tFuse) holdErr = Math.max(holdErr, W.err); for (let i = 0; i < W.N * 3; i++) if (!isFinite(W.pos[i])) { bad++; break; } } if (t - W.t0 > 60) break; }
      rec.distinct = W.map ? new Set(W.map).size : 0; rec.holdErr = +holdErr.toFixed(4); rec.drawnMin = drawn; rec.nan = bad; rec.after = L.prismsLeft(); rec.members = C.rows.length; rec.ok = !C.swarm && rec.tadpoles === rec.seats && rec.distinct === W.N && holdErr >= 0 && holdErr <= 1 && drawn === W.N && rec.after === W.N && !bad; out.push(rec); }
    st.hold = false; return out; });
  for (const s of swarm) console.log('  ' + JSON.stringify(s)); say('SWARM, tadpoles = prisms, every tadpole on its own seat within 1 u, prisms kept', swarm.length > 0 && swarm.every((s) => s.ok), `${swarm.filter((s) => s.ok).length} of ${swarm.length}`);
  /* ---- WALK: each Kaiju all the way down to shards and back up, by the default chain and by another pick */
  const walks = await page.evaluate(() => { const L = window.__ladder, st = L.st, C = L.colony, res = []; const sps = L.speciesList(), top = sps[sps.length - 1].tier, tiers = [...new Set(sps.map((s) => s.tier))];
    const walk = (key, picks, label) => { const out = { label, bad: [], down: 0, up: 0, kinds: [] }; st.hold = true; st.kindPick = Object.assign({}, picks); L.drawColony(key, L.CD.species[key].crystals[1]); const start = L.prismsLeft(); let now = performance.now() / 1000 + 10; out.kinds.push(C.sp.name + '@' + C.c);
      for (let i = 0; i < 3; i++) L.colonyKill(); if (L.prismsLeft() + C.lost + st.freed !== start) out.bad.push({ at: 'kill' });
      let guard = 0; while (C.on && guard++ < 400) { const c = C.c, before = L.prismsLeft(), freed0 = st.freed, name = C.sp.name; if (!L.colonyAssassin(true)) { out.bad.push({ at: c, error: 'refused' }); break; } now += 5; if (C.on) L.stepColony(now); out.down++;
        if (C.on) { if (C.sp.name !== name) out.kinds.push(C.sp.name + '@' + C.c); if (C.c !== c - 1 || C.rows.length !== C.c) out.bad.push({ at: c, c: C.c, rows: C.rows.length }); if (C.sp.name === name && L.prismsLeft() + (st.freed - freed0) !== before) out.bad.push({ at: c, error: 'prisms' }); } }
      out.kinds.push(st.key + '@1 crystal, ' + st.alive + ' prisms'); guard = 0; while (!st.dead && guard++ < 40) { if (!L.killPrism()) break; if (st.trans) L.finishTransition(); } out.dead = st.dead;
      guard = 0; L.feed(); while (!C.on && guard++ < 40) { if (!L.feed()) break; if (st.trans) L.finishTransition(); } out.kinds.push(C.on ? C.sp.name + '@' + C.c : 'never');
      guard = 0; while (C.on && guard++ < 400) { const c = C.c, name = C.sp.name; if (!L.colonyFeed(true)) break; now += 5; L.stepColony(now); out.up++; if (C.sp.name !== name) out.kinds.push(C.sp.name + '@' + C.c); if (C.c !== c + 1 || C.rows.length !== C.c) out.bad.push({ up: c, c: C.c, rows: C.rows.length }); }
      out.top = C.on ? C.sp.name + '@' + C.c + ' with ' + L.prismsLeft() + ' prisms' : 'not a colony'; out.ok = !out.bad.length && out.dead && C.on && C.c === C.sp.crystals[1]; st.hold = false; return out; };
    for (const a of sps.filter((s) => s.tier === top)) { const ka = L.keyOfSpecies(a), first = walk(ka, { [top]: ka }, a.name + ', kinds by least travel'); res.push(first);
      const other = {}, seen = first.kinds.join(' '); for (const t of tiers) { const list = sps.filter((s) => s.tier === t), alt = list.find((s) => !seen.includes(s.name + '@')) || list[0]; other[t] = L.keyOfSpecies(alt); } other[top] = ka; res.push(walk(ka, other, a.name + ', picks ' + Object.values(other).join(' / '))); }
    st.kindPick = {}; return res; });
  for (const w of walks) console.log('  ' + w.label + ': ' + w.kinds.join(' → ') + `; ${w.down} down, ${w.up} up; top ${w.top}` + (w.bad.length ? ' BAD ' + JSON.stringify(w.bad.slice(0, 3)) : ''));
  say('WALK, each Kaiju down to shards and back up, counts kept at every step', walks.length > 0 && walks.every((w) => w.ok), `${walks.filter((w) => w.ok).length} of ${walks.length}`);
  if (!quick) { /* ---- frame rates (software renderer) */
    const tops = await page.evaluate(() => window.__ladder.speciesList().filter((s, i, a) => s.tier === a[a.length - 1].tier).map((s) => ({ k: window.__ladder.keyOfSpecies(s), c: s.crystals[1] })));
    for (const s of tops) { const r = await page.evaluate(async (s) => { const L = window.__ladder; L.drawColony(s.k, s.c); await new Promise((ok) => setTimeout(ok, 3500)); return { fps: +L.fps.v.toFixed(1), cpu_ms: +L.fps.cpu.toFixed(2), tris: L.R3.info.render.triangles }; }, s); console.log(`  fps ${s.k} at ${s.c}: ` + JSON.stringify(r)); }
    const big = await page.evaluate(() => window.__ladder.speciesList().filter((s, i, a) => s.tier === a[0].tier).map((s) => window.__ladder.keyOfSpecies(s)));
    for (const k of big) { const r = await page.evaluate(async (k) => { const L = window.__ladder; L.startSwarm(k); await new Promise((ok) => setTimeout(ok, 3200)); const a = { fps: +L.fps.v.toFixed(1), cpu_ms: +L.fps.cpu.toFixed(2), n: L.colony.swarm ? L.colony.swarm.N : 0 }; return a; }, k); console.log(`  fps swarm ${k}: ` + JSON.stringify(r) + ' (software renderer; no GPU was measured)'); } }
  say('page errors', errors.length === 0, String(errors.length) + (errors.length ? ' ' + errors.slice(0, 3).join(' | ') : ''));
  await browser.close(); process.exit(fail);
})();
