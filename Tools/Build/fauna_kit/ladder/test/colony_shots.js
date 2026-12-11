/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/colony_shots.js [only]   pictures of the colonies in the page's look: every kind, the changes of kind, the swarm */
const { chromium } = require('playwright'); const fs = require('fs'), { execFileSync } = require('child_process');
const PAGE = process.env.PAGE || (__WORK + '/out/ladder.html'), OUT = (__WORK + '/test/shots/'), only = process.argv[2] || '';
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 1 }); const errors = []; page.on('pageerror', (e) => errors.push(e.message));
  await page.route('**/*', (route) => { const u = route.request().url(); if (u.startsWith('file:')) return route.continue(); if (u.includes('three.min.js')) return route.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return route.abort(); });
  await page.goto('file://' + PAGE); await page.waitForTimeout(1200);
  const tank = await page.$('#tank'); await tank.scrollIntoViewIfNeeded();
  const shot = async (name) => { await tank.screenshot({ path: OUT + name + '.png' }); };
  const sps = await page.evaluate(() => window.__ladder.speciesList().map((s) => ({ k: window.__ladder.keyOfSpecies(s), name: s.name, tier: s.tier, hi: s.crystals[1], hurt: s.hurt_to })));
  const setView = (yaw, pitch) => page.evaluate(([y, p]) => { const v = window.__ladder.view; v.spin = false; v.yaw = y; v.pitch = p; }, [yaw, pitch]);
  if (!only || only === 'col') for (const s of sps) { for (const c of [s.hi, s.hurt + 1]) { await page.evaluate(([k, c]) => window.__ladder.drawColony(k, c), [s.k, c]); await setView(1.25, 0.3); await page.waitForTimeout(2600); await shot(`col_${s.k}_${c}`); } }
  const strip = (files, out) => execFileSync('python3', ['-c', `
import sys
from PIL import Image
fs=sys.argv[2:]; ims=[Image.open(f) for f in fs]; w=sum(i.width for i in ims); h=max(i.height for i in ims); o=Image.new('RGB',(w,h))
x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save(sys.argv[1])`, out, ...files]);
  /* a change of kind, held at five moments */
  const kinds0 = [['kraken', 'siphonophore'], ['dragon', 'lionsmane'], ['leviathan', 'siphonophore'], ['siphonophore', 'whale'], ['lionsmane', 'volvox'], ['whale', null], ['volvox', null]];
  const kinds = process.env.KINDS ? kinds0.filter((k) => process.env.KINDS.split(',').includes(k[0])) : kinds0;
  if (!only || only === 'kind') for (const [a, b] of kinds) { const A = sps.find((s) => s.k === a), B = b && sps.find((s) => s.k === b); if (!A || (b && !B)) continue; const c = A.hurt + 1;
    await page.evaluate(([a, b, c]) => { const L = window.__ladder, st = L.st; st.hold = false; st.kindPick = {}; if (b) st.kindPick[L.CD.species[b].tier] = b; L.drawColony(a, c); }, [a, b, c]); await setView(1.25, 0.3); await page.waitForTimeout(2200);
    const K = await page.evaluate(() => { const L = window.__ladder, st = L.st; st.hold = true; st.slowKind = true; L.stepColony(performance.now() / 1000); L.colonyAssassin(); const K = L.colony.kind; return K ? { t0: K.t0, total: K.total, say: st.log } : null; }); if (!K) { console.log('no change of kind for', a, b); continue; }
    const files = []; for (const [i, u] of [0.02, 0.28, 0.5, 0.72, 1.0].entries()) { await page.evaluate(([t]) => { const L = window.__ladder; for (let k = 0; k < 6; k++) L.stepColony(t - (5 - k) * 0.03); }, [K.t0 + K.total * u + (u >= 1 ? 0.05 : 0)]); await page.waitForTimeout(1500); if (u >= 1) await page.waitForTimeout(800); const f = OUT + `kindf_${a}_${i}.png`; if (u >= 1 && !b) await page.evaluate(() => { window.__ladder.st.hold = false; }); if (u >= 1 && !b) await page.waitForTimeout(1200); await tank.screenshot({ path: f }); files.push(f); }
    strip(files, OUT + `kind_${a}_${b || 'small'}.png`); files.forEach((f) => fs.unlinkSync(f)); console.log(`kind_${a}_${b || 'small'}.png: ${K.say}`); await page.evaluate(() => { const st = window.__ladder.st; st.hold = false; st.slowKind = false; st.kindPick = {}; }); }
  /* the swarm, held at six moments */
  if (!only || only === 'swarm') for (const s of sps.filter((x) => x.tier === sps[0].tier)) { await page.evaluate((k) => { const L = window.__ladder; L.st.hold = false; L.startSwarm(k); L.st.hold = true; }, s.k); await setView(1.25, 0.3);
    const W = await page.evaluate(() => { const W = window.__ladder.colony.swarm; return { t0: W.t0, school: W.school, gather: W.gather, tFuse: W.tFuse, total: W.total }; }); const marks = [1.5, W.school + W.gather * 0.45, W.school + W.gather * 0.8, W.tFuse - 0.5, W.tFuse + (W.total - W.tFuse) * 0.5, W.total + 0.3], files = []; let t = W.t0;
    for (const [i, m] of marks.entries()) { await page.evaluate(([t0, t1]) => { const L = window.__ladder; for (let t = t0; t < t1; t += 0.04) L.stepColony(t); L.stepColony(t1); }, [t, W.t0 + m]); t = W.t0 + m; await page.waitForTimeout(1300); const f = OUT + `swarmf_${s.k}_${i}.png`; await tank.screenshot({ path: f }); files.push(f); }
    strip(files, OUT + `swarm_${s.k}.png`); files.forEach((f) => fs.unlinkSync(f)); await page.evaluate(() => { window.__ladder.st.hold = false; }); console.log(`swarm_${s.k}.png`); }
  console.log('page errors: ' + errors.length + (errors.length ? ' ' + errors.slice(0, 3).join(' | ') : '')); await browser.close();
})();
