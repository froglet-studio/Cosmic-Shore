/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/sheets.js [rungs|mids|all]   review sheets from the built page, in its own look:
   shots/rungs.png (every rung's body), shots/mids_down.png and mids_up.png (each step at t = 0, 0.25, 0.5, 0.75, 1) */
const { chromium } = require('playwright');
const fs = require('fs'), { execFileSync } = require('child_process');
const THREE_JS = (__THREE), SH = (__WORK + '/test/shots/'), TMP = (__WORK + '/test/shots/tiles/');
const what = process.argv[2] || 'all';
(async () => {
  fs.mkdirSync(TMP, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1360, height: 900 }, deviceScaleFactor: 1 });
  const errors = []; page.on('pageerror', (e) => errors.push(e.message));
  await page.route('**/*', (route) => { const u = route.request().url(); if (u.startsWith('file:')) return route.continue(); if (u.includes('three.min.js')) return route.fulfill({ contentType: 'application/javascript', body: fs.readFileSync(THREE_JS) }); return route.abort(); });
  await page.goto('file://' + (process.env.PAGE || (__WORK + '/out/ladder.html'))); await page.waitForTimeout(1200);
  await page.addStyleTag({ content: '.zoom,.key,.stat{display:none!important}' });
  const tank = await page.$('#tank'), snap = async (name) => { await tank.screenshot({ path: TMP + name + '.png' }); };
  const settle = () => page.evaluate(() => { const v = window.__ladder.view; v.spin = false; v.yaw = 0.95; v.pitch = 0.3; v.dist = v.want; for (let c = 0; c < 3; c++) v.at[c] = v.to[c]; });
  const chain = await page.evaluate(() => { const L = window.__ladder, o = []; for (let n = 1; n <= 20; n++) o.push({ n, k: L.leadOf(n), name: L.BODIES[L.leadOf(n)].name, alts: (L.RUNGS[String(n)] || []).slice(1) }); return o; });
  const manifest = { rungs: [], alts: [], down: [], up: [] };
  if (what === 'rungs' || what === 'all') {
    for (const c of chain) { await page.evaluate((k) => window.__ladder.showBody(k), c.k); await page.waitForTimeout(250); await settle(); await page.waitForTimeout(450); await snap('rung_' + c.n); manifest.rungs.push({ f: 'rung_' + c.n, label: c.n + '  ' + c.name }); }
    for (const c of chain) for (const k of c.alts) { await page.evaluate((k) => window.__ladder.showBody(k), k); await page.waitForTimeout(250); await settle(); await page.waitForTimeout(450); await snap('alt_' + k); manifest.alts.push({ f: 'alt_' + k, label: c.n + '  ' + k }); }
  }
  if (what === 'mids' || what === 'all') {
    const US = [0, 0.25, 0.5, 0.75, 1];
    const run = async (dir) => { const list = dir === 'down' ? chain.slice().reverse() : chain; await page.evaluate((k) => { const L = window.__ladder; L.st.freezeU = undefined; L.showBody(k); }, list[0].k);
      for (let i = 0; i + 1 < list.length; i++) { const row = []; await page.evaluate((dir) => { const L = window.__ladder; L.st.freezeU = 0; dir === 'down' ? L.killPrism() : L.feed(); }, dir);
        for (const u of US) { await page.evaluate((u) => { window.__ladder.st.freezeU = u; }, u); await page.waitForTimeout(160); await settle(); await page.waitForTimeout(260); const f = `${dir}_${list[i].n}_${Math.round(u * 100)}`; await snap(f); row.push(f); }
        manifest[dir].push({ label: `${list[i].n} ${list[i].name} > ${list[i + 1].n} ${list[i + 1].name}`, tiles: row });
        await page.evaluate(() => { const L = window.__ladder; L.st.freezeU = undefined; L.finishTransition(); }); await page.waitForTimeout(120); } };
    await run('down'); await run('up');
  }
  fs.writeFileSync(TMP + 'manifest.json', JSON.stringify(manifest));
  await browser.close();
  console.log(execFileSync('python3', [(__dirname + '/sheets_compose.py')], { encoding: 'utf8' }));
  console.log('page errors: ' + errors.length); errors.slice(0, 5).forEach((e) => console.log('  ' + e));
})();
