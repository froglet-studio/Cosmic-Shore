/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
// node full_shot.js <page.html> <out.png> [width]   one full-page picture, for looking at
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const w = +(process.argv[4] || 1360);
  const p = await b.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1 }); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.route('**/*', (r) => { const u = r.request().url(); if (u.startsWith('file:')) return r.continue(); if (u.includes('three.min.js')) return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return r.abort(); });
  await p.goto('file://' + process.argv[2]); await p.waitForTimeout(2500); await p.screenshot({ path: process.argv[3], fullPage: true }); console.log('errors', errs.length, errs.slice(0, 3)); await b.close(); })();
