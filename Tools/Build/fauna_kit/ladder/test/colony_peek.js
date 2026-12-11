/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node colony_peek.js <key> <t> <distScale> <out>   one held swarm frame, optionally closer */
const { chromium } = require('playwright'); const fs = require('fs');
const PAGE = process.env.PAGE || (__WORK + '/out/ladder.html'), [key, tt, ds, out] = process.argv.slice(2);
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 1 }); const errors = []; page.on('pageerror', (e) => errors.push(e.message));
  await page.route('**/*', (route) => { const u = route.request().url(); if (u.startsWith('file:')) return route.continue(); if (u.includes('three.min.js')) return route.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return route.abort(); });
  await page.goto('file://' + PAGE); await page.waitForTimeout(1200);
  const tank = await page.$('#tank'); await tank.scrollIntoViewIfNeeded();
  const info = await page.evaluate(([k, tt, ds]) => { const L = window.__ladder; L.st.hold = false; L.startSwarm(k); L.st.hold = true; const v = L.view; v.spin = false; v.yaw = 1.25; v.pitch = 0.3; const W = L.colony.swarm; for (let t = W.t0; t < W.t0 + tt; t += 0.04) L.stepColony(t); L.stepColony(W.t0 + tt); if (ds !== 1) { v.want = v.want * ds; } return { gap: W.gap, tau: W.tau, N: W.N, R: W.R, heart: L.LD.heart, want: v.want, dist: v.dist, len: L.colony.len, keys: Object.keys(v) }; }, [key, +tt, +ds]);
  console.log(JSON.stringify(info)); await page.waitForTimeout(2500); await tank.screenshot({ path: out }); console.log('errors', errors.length, errors.slice(0, 2).join('|')); await browser.close();
})();
