/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/looks.js   pictures for the eye: element forms, an element change mid-way, colonies, fps */
const { chromium } = require('playwright'); const fs = require('fs');
const THREE_JS = (__THREE), SH = (__WORK + '/test/shots/');
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1360, height: 900 }, deviceScaleFactor: 1 });
  const errors = []; page.on('pageerror', (e) => errors.push(e.message));
  await page.route('**/*', (route) => { const u = route.request().url(); if (u.startsWith('file:')) return route.continue(); if (u.includes('three.min.js')) return route.fulfill({ contentType: 'application/javascript', body: fs.readFileSync(THREE_JS) }); return route.abort(); });
  await page.goto('file://' + (process.env.PAGE || (__WORK + '/out/ladder.html'))); await page.waitForTimeout(1200);
  const tank = await page.$('#tank');
  const key = process.argv[2] || 'ray';
  for (const el of ['Base', 'Time', 'Charge', 'Mass', 'Space']) { await page.evaluate(([k, el]) => { const L = window.__ladder; L.setElement('Base'); L.finishTransition(); L.showBody(k); L.setElement(el); L.finishTransition(); L.view.spin = false; L.view.yaw = 0.95; L.view.pitch = 0.3; }, [key, el]); await page.waitForTimeout(900); await tank.screenshot({ path: SH + `form_${key}_${el}.png` }); }
  /* an element change, half way */
  await page.evaluate((k) => { const L = window.__ladder; L.setElement('Base'); L.finishTransition(); L.showBody(k); L.st.freezeU = 0.5; L.setElement('Mass'); }, key); await page.waitForTimeout(700); await tank.screenshot({ path: SH + `form_${key}_toMass_half.png` });
  const el = await page.evaluate(() => { const L = window.__ladder, T = L.st.trans; const r = { pairs: T.plan.pairs.length, a: T.A.units.length, b: T.B.units.length, same: T.plans.filter((p) => p.same).length, prisms: T.plans.length }; L.st.freezeU = undefined; L.finishTransition(); L.setElement('Base'); L.finishTransition(); return r; });
  console.log('element change ' + key + ' Base > Mass: ' + JSON.stringify(el));
  /* alternates: pick another body for a rung through the page's own control, and walk through it */
  const alt = await page.evaluate(() => { const L = window.__ladder; const sel = document.querySelector('select.alt[data-n="7"]'); if (!sel) return 'no select'; const other = [...sel.options].map((o) => o.value).find((v) => v !== L.leadOf(7)); sel.value = other; sel.dispatchEvent(new Event('change', { bubbles: true })); const lead = L.leadOf(7); L.showBody(L.leadOf(8)); L.killPrism(); const to = L.st.trans.B.key; L.finishTransition(); L.killPrism(); const from = L.st.trans.A.key; L.finishTransition(); return { picked: other, lead, walkedInto: to, walkedOutOf: from, railLabel: document.querySelector('.rung[data-n="7"] span').textContent }; });
  console.log('alternate for rung 7: ' + JSON.stringify(alt));
  await page.screenshot({ path: SH + 'page_top.png' });
  /* fps: a Small body, then each colony at its top */
  const fpsOf = async (fn, arg) => page.evaluate(async ([src, arg]) => { const L = window.__ladder; (new Function('L', 'arg', src))(L, arg); await new Promise((ok) => setTimeout(ok, 4200)); const i = L.R3.info.render; return { fps: +L.fps.v.toFixed(1), cpu_ms: +L.fps.cpu.toFixed(2), calls: i.calls, tris: i.triangles }; }, [fn, arg]);
  console.log('fps, Small body (plume): ' + JSON.stringify(await fpsOf("L.showBody('plume')")));
  const sps = await page.evaluate(() => (window.__ladder.CD && window.__ladder.CD.species ? Object.keys(window.__ladder.CD.species).map((k) => ({ k, hi: window.__ladder.CD.species[k].crystals[1] })) : []));
  for (const s of sps) { console.log(`fps, ${s.k} at ${s.hi}: ` + JSON.stringify(await fpsOf('L.drawColony(arg.k, arg.hi)', s))); await tank.screenshot({ path: SH + `look_colony_${s.k}.png` });
    await page.evaluate(() => { const v = window.__ladder.view; v.want *= 0.16; }); await page.waitForTimeout(2500); await tank.screenshot({ path: SH + `look_colony_${s.k}_close.png` }); }
  console.log('page errors: ' + errors.length); errors.slice(0, 5).forEach((e) => console.log('  ' + e));
  await browser.close();
})();
