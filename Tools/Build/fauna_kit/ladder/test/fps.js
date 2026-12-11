/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/fps.js   frame rate and script time per frame for Small bodies at rest and through a change (software renderer here) */
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await b.newPage({ viewport: { width: 1360, height: 900 } }); const errs = []; page.on('pageerror', (e) => errs.push(e.message));
  await page.route('**/*', (r) => { const u = r.request().url(); if (u.startsWith('file:')) return r.continue(); if (u.includes('three.min.js')) return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return r.abort(); });
  await page.goto(('file://' + __WORK + '/out/ladder.html')); await page.waitForTimeout(1500);
  for (const k of ['plume', 'nettle', 'tern']) { await page.evaluate((k) => window.__ladder.showBody(k), k); await page.waitForTimeout(3200); const rest = await page.evaluate(() => ({ fps: +window.__ladder.fps.v.toFixed(1), cpu: +(window.__ladder.fps.cpu || 0).toFixed(2) }));
    await page.evaluate(() => { const L = window.__ladder; L.st.slow = true; L.killPrism(); }); await page.waitForTimeout(3200); const mid = await page.evaluate(() => ({ fps: +window.__ladder.fps.v.toFixed(1), cpu: +(window.__ladder.fps.cpu || 0).toFixed(2), changing: !!window.__ladder.st.trans })); await page.evaluate(() => { const L = window.__ladder; L.st.slow = false; if (L.st.trans) L.finishTransition(); });
    console.log(`${k}: at rest ${rest.fps} fps, ${rest.cpu} ms of script a frame; changing (${mid.changing ? 'mid-change' : 'change over'}) ${mid.fps} fps, ${mid.cpu} ms of script a frame`); }
  console.log('page errors: ' + errs.length); await b.close(); })();
