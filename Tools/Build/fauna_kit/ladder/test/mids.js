/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
// node mids.js : three pictures of each of a few steps (early, middle, late), for looking at
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1360, height: 900 }, deviceScaleFactor: 1 }); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.route('**/*', (r) => { const u = r.request().url(); if (u.startsWith('file:')) return r.continue(); if (u.includes('three.min.js')) return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return r.abort(); });
  await p.goto(('file://' + __WORK + '/out/ladder.html')); await p.waitForTimeout(1500);
  for (const [key, act] of [['shark', 'kill'], ['phage', 'kill'], ['tadpole', 'feed'], ['squid', 'kill'], ['nettle', 'feed']]) {
    await p.evaluate((k) => { const L = window.__ladder; L.view.spin = false; L.view.yaw = 0.9; L.showBody(k); }, key); await p.waitForTimeout(1200);
    await p.evaluate((a) => { const L = window.__ladder; L.st.hold = true; a === 'kill' ? L.killPrism() : L.feed(); }, act);
    for (const u of [0.3, 0.5, 0.75]) { await p.evaluate((u) => { const L = window.__ladder; L.stepTransition(performance.now() / 1000, u); }, u); await p.waitForTimeout(250); await p.screenshot({ path: (__WORK + `/test/shots/m_${key}_${act}_${u}.png`), clip: { x: 60, y: 240, width: 757, height: 567 } }); }
    await p.evaluate(() => { const L = window.__ladder; L.finishTransition(); L.st.hold = false; }); }
  console.log('errors', errs.length, errs.slice(0, 3)); await b.close(); })();
