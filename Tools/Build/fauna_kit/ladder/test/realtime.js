/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/realtime.js : the buttons a person presses, in real time. From the Kraken at 100 crystals,
   "All the way down" to shards, then "All the way up" back to 100, by clicking the page's own buttons. */
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1360, height: 900 }, deviceScaleFactor: 1 }); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.route('**/*', (r) => { const u = r.request().url(); if (u.startsWith('file:')) return r.continue(); if (u.includes('three.min.js')) return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return r.abort(); });
  await p.goto(('file://' + __WORK + '/out/ladder.html')); await p.waitForTimeout(1500);
  await p.click('#tiers button[data-sp="kraken"]'); await p.waitForTimeout(1500);
  const state = () => p.evaluate(() => { const L = window.__ladder; return { colony: L.colony.on ? L.colony.sp.name + '@' + L.colony.c : null, key: L.st.key, alive: L.st.alive, dead: L.st.dead, auto: L.st.auto, say: document.getElementById('say').textContent.slice(0, 110) }; });
  console.log('start', JSON.stringify(await state()));
  let t0 = Date.now(); await p.click('#down'); let seen = [], last = '';
  for (;;) { await p.waitForTimeout(1000); const s = await state(), tag = s.colony ? s.colony.split('@')[0] : s.dead ? 'shards' : 'small'; if (tag !== last) { seen.push(tag + ' at ' + ((Date.now() - t0) / 1000).toFixed(0) + ' s'); last = tag; if (tag === 'small') await p.screenshot({ path: (__WORK + '/test/shots/rt_small.png') }); } if ((s.dead && !s.auto) || Date.now() - t0 > 240000) { console.log('down ended', JSON.stringify(s)); break; } }
  console.log('down:', seen.join(', ')); const downOk = (await state()).dead;
  t0 = Date.now(); await p.click('#up'); seen = []; last = '';
  for (;;) { await p.waitForTimeout(1000); const s = await state(), tag = s.colony ? s.colony.split('@')[0] : s.dead ? 'shards' : 'small'; if (tag !== last) { seen.push(tag + ' at ' + ((Date.now() - t0) / 1000).toFixed(0) + ' s'); last = tag; } if ((s.colony === 'Kraken@100' && !s.auto) || Date.now() - t0 > 240000) { console.log('up ended', JSON.stringify(s)); break; } }
  console.log('up:', seen.join(', ')); const upOk = (await state()).colony === 'Kraken@100';
  /* move in close on the kaiju: one member should read as wire and prisms */
  await p.click('#zin'); await p.click('#zin'); await p.click('#zin'); await p.click('#zin'); await p.click('#zin'); await p.click('#zin'); await p.waitForTimeout(2500); await p.screenshot({ path: (__WORK + '/test/shots/rt_kraken_close.png') });
  for (let i = 0; i < 12; i++) await p.click('#kill'); await p.waitForTimeout(600); await p.screenshot({ path: (__WORK + '/test/shots/rt_kraken_hurt.png') });
  console.log('real-time run down to shards: ' + (downOk ? 'PASS' : 'FAIL') + '; back up to the Kraken at 100: ' + (upOk ? 'PASS' : 'FAIL') + '; page errors: ' + errs.length, errs.slice(0, 4));
  await b.close(); process.exit(downOk && upOk && !errs.length ? 0 : 1); })();
