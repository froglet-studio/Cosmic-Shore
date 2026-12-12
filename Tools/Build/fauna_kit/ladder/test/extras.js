/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/extras.js   the round-3 extras on the built page: rungs marked new from the data, the watch toggle, a click on a prism kills that prism */
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await b.newPage({ viewport: { width: 1360, height: 900 } }); const errs = []; page.on('pageerror', (e) => errs.push(e.message));
  await page.route('**/*', (r) => { const u = r.request().url(); if (u.startsWith('file:')) return r.continue(); if (u.includes('three.min.js')) return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return r.abort(); });
  await page.goto(('file://' + __WORK + '/out/ladder.html')); await page.waitForTimeout(1500);
  const news = await page.evaluate(() => ({ rungs: [...document.querySelectorAll('.rung.new')].map((x) => x.dataset.k), data: Object.keys(window.__ladder.BODIES).filter((k) => window.__ladder.BODIES[k].new) }));
  console.log('rungs marked new: ' + news.rungs.join(', ') + ' | bodies flagged in the data: ' + news.data.length);
  await page.evaluate(() => { const L = window.__ladder; L.view.spin = false; L.showBody('squid'); }); await page.waitForTimeout(300);
  await page.click('#watch'); await page.click('#kill'); const d1 = await page.evaluate(() => window.__ladder.st.trans && window.__ladder.st.trans.dur); await page.click('#watch'); const d2 = await page.evaluate(() => window.__ladder.st.trans && window.__ladder.st.trans.dur);
  console.log(`watch: a change takes ${d1} s with it on, ${d2 && +d2.toFixed(2)} s after turning it off mid-change, pressed=${await page.getAttribute('#watch', 'aria-pressed')}: ${d1 > 7.7 && d1 < 7.9 && Math.abs(d2 - 2.6) < 0.01 ? 'PASS' : 'FAIL'}`);
  await page.evaluate(() => { const L = window.__ladder; L.finishTransition(); L.showBody('turtle'); L.view.spin = false; }); await page.waitForTimeout(900);
  let ok = 0, tried = 0; const notes = [];
  for (let n = 0; n < 6 && ok < 2; n++) { const pick = await page.evaluate((n) => { const L = window.__ladder, T = window.THREE, live = L.cur.prisms.map((p, i) => ({ p, i })).filter((x) => x.p.alive), low = live.reduce((a, b) => (a.p.p.rank <= b.p.p.rank ? a : b)), x = live[live.length - 1 - n]; if (!x || x.i === low.i) return null; const v = new T.Vector3(); x.p.fill.getWorldPosition(v); v.project(L.cam); const r = document.getElementById('tank').getBoundingClientRect(); return { i: x.i, name: x.p.p.name, x: r.left + (v.x + 1) / 2 * r.width, y: r.top + (1 - v.y) / 2 * r.height, key: L.cur.key }; }, n);
    if (!pick) continue; tried++; await page.mouse.move(pick.x, pick.y); await page.mouse.down(); await page.mouse.up(); await page.waitForTimeout(60);
    const got = await page.evaluate(() => { const L = window.__ladder, T = L.st.trans; if (!T) return null; const k = T.killed, r = { name: k && k.p ? k.p.name : null, to: T.B.key }; L.finishTransition(); L.showBody('turtle'); L.view.spin = false; return r; }); await page.waitForTimeout(500);
    if (got && got.name === pick.name) ok++; notes.push(`${pick.name}:${got ? got.name : 'no change'}`); }
  console.log(`click a prism: ${ok} of ${tried} clicks killed the prism under the pointer (${notes.join(', ')}; another prism in front takes the click): ${ok >= 1 ? 'PASS' : 'FAIL'}`);
  console.log('page errors: ' + errs.length); errs.slice(0, 3).forEach((e) => console.log('  ' + e)); await b.close(); })();
