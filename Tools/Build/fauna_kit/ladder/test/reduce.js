/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/reduce.js   the page under prefers-reduced-motion: a body at rest holds still, a change still lands on the right body and keeps
   its prisms, "All the way down" and "All the way up" finish, a colony holds still and walks down a size; 0 page errors. */
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1360, height: 900 }, reducedMotion: 'reduce' }), p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.route('**/*', (r) => { const u = r.request().url(); if (u.startsWith('file:')) return r.continue(); if (u.includes('three.min.js')) return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return r.abort(); });
  await p.goto('file://' + (process.env.PAGE || (__WORK + '/out/ladder.html'))); await p.waitForTimeout(1500);
  const P = (ok) => (ok ? 'PASS' : 'FAIL'); let all = true; const say = (t, ok) => { all = all && ok; console.log(t + ': ' + P(ok)); };
  const still = async () => { const f = () => p.evaluate(() => { const L = window.__ladder, c = L.cur; return { P: Array.from(c.P.slice(0, 600)), yaw: L.view.yaw, cry: L.scene.children.filter((x) => x.type === 'Group').map((g) => g.rotation.y) }; }); const a = await f(); await p.waitForTimeout(700); const z = await f(); let d = 0; for (let i = 0; i < a.P.length; i++) d = Math.max(d, Math.abs(a.P[i] - z.P[i])); return { d, yaw: Math.abs(a.yaw - z.yaw), cry: Math.max(0, ...a.cry.map((v, i) => Math.abs(v - z.cry[i]))) }; };
  const open = await p.evaluate(() => ({ key: window.__ladder.st.key, reduce: matchMedia('(prefers-reduced-motion: reduce)').matches })); const s0 = await still();
  say(`opens on ${open.key}; reduced motion seen by the page: ${open.reduce}; at rest over 0.7 s the wire moves ${s0.d.toFixed(4)} u, the eye turns ${s0.yaw.toFixed(4)} rad, the crystal turns ${s0.cry.toFixed(4)} rad (bars 0)`, open.reduce && s0.d === 0 && s0.yaw === 0 && s0.cry === 0);
  const k0 = await p.evaluate(() => ({ key: window.__ladder.st.key, n: window.__ladder.st.alive })); await p.locator('#kill').click(); await p.waitForTimeout(500);
  const k1 = await p.evaluate(() => { const L = window.__ladder; return { key: L.st.key, n: L.st.alive, trans: !!L.st.trans, lead: L.leadOf(L.st.alive), shown: L.cur.prisms.filter((x) => x.alive && x.g.visible).length }; });
  say(`kill a prism: ${k0.key} (${k0.n}) to ${k1.key} (${k1.n}) with ${k1.shown} prisms shown, the change over within 0.5 s`, k1.n === k0.n - 1 && k1.key === k1.lead && !k1.trans && k1.shown === k1.n);
  await p.locator('#feed').click(); await p.waitForTimeout(500); const k2 = await p.evaluate(() => { const L = window.__ladder; return { key: L.st.key, n: L.st.alive, trans: !!L.st.trans }; }); say(`feed it: back to ${k2.key} (${k2.n})`, k2.n === k0.n && k2.key === k0.key && !k2.trans);
  await p.locator('#down').click(); await p.waitForFunction(() => !window.__ladder.st.auto, null, { timeout: 60000 }); const d1 = await p.evaluate(() => { const L = window.__ladder; return { colony: L.colony.on, key: L.st.key, n: L.st.alive, dead: !!L.st.dead }; });
  say(`"All the way down" ends (${d1.colony ? 'in a colony' : d1.key + ', ' + d1.n + ' prisms' + (d1.dead ? ', decayed' : '')})`, !d1.colony && (d1.n <= 1 || d1.dead));
  await p.locator('#up').click(); await p.waitForFunction(() => !window.__ladder.st.auto, null, { timeout: 120000 }); const u1 = await p.evaluate(() => { const L = window.__ladder; return { colony: L.colony.on, c: L.colony.c, sp: L.colony.sp && L.colony.sp.name, key: L.st.key, n: L.st.alive }; });
  say(`"All the way up" ends (${u1.colony ? u1.sp + ' at ' + u1.c + ' crystals' : u1.key + ', ' + u1.n + ' prisms'})`, u1.colony ? u1.c >= 50 : u1.n === 20);
  if (u1.colony) { const f = () => p.evaluate(() => { const C = window.__ladder.colony, o = { pos: [], uT: [] }; for (const k in C.g) { const G = C.g[k]; o.pos.push(...Array.from(G.iPos.array.slice(0, 300))); o.uT.push(G.mesh.material.uniforms.uT.value, G.mesh.material.uniforms.uGlowT.value); } return o; }); const a = await f(); await p.waitForTimeout(700); const z = await f(); let d = 0, c = 0; for (let i = 0; i < a.pos.length; i++) d = Math.max(d, Math.abs(a.pos[i] - z.pos[i])); for (let i = 0; i < a.uT.length; i++) c = Math.max(c, Math.abs(a.uT[i] - z.uT[i]));
    say(`a colony at rest (${u1.sp}): over 0.7 s its members move ${d.toFixed(4)} u (${a.pos.length / 3} places read) and their wire clocks move ${c.toFixed(4)} (bars 0)`, a.pos.length > 0 && d === 0 && c === 0); }
  await p.screenshot({ path: (__WORK + '/test/shots/reduce_end.png') });
  say(`page errors: ${errs.length}` + (errs.length ? ' ' + errs.slice(0, 3).join(' | ') : ''), errs.length === 0);
  await b.close(); process.exit(all ? 0 : 1); })();
