/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/nca_band.js [page.html] [reduce]   the learned-ladder band on the built page: every rung selectable, kill and feed move the
   goal and the living picture changes, a cut regrows, the table shows the file's own bars; 0 page errors. With "reduce": the same under prefers-reduced-motion. */
const { chromium } = require('playwright'); const fs = require('fs');
const PAGE = process.argv[2] || (__WORK + '/out/ladder.html'), REDUCE = process.argv[3] === 'reduce', SH = (__WORK + '/test/shots/');
(async () => { const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1360, height: 900 }, reducedMotion: REDUCE ? 'reduce' : 'no-preference' }), p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.route('**/*', (r) => { const u = r.request().url(); if (u.startsWith('file:')) return r.continue(); if (u.includes('three.min.js')) return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return r.abort(); });
  await p.goto('file://' + PAGE); await p.waitForTimeout(1500);
  const P = (ok) => (ok ? 'PASS' : 'FAIL'); let all = true; const say = (t, ok) => { all = all && ok; console.log(t + ': ' + P(ok)); };
  const hasBand = await p.evaluate(() => !document.getElementById('ncaBand').hidden);
  if (!hasBand) { const nd = await p.evaluate(() => typeof ND !== 'undefined' && ND !== null); say(`no learned ladder in this build: the band is hidden (data present: ${nd}), page errors ${errs.length}`, !nd && errs.length === 0); await b.close(); process.exit(all ? 0 : 1); }
  await p.locator('#ncaBand').scrollIntoViewIfNeeded(); await p.waitForTimeout(600);
  const n = await p.locator('#ncaPick button').count(), goals = await p.evaluate(() => ND.goals.length);
  /* every rung selectable: click each, the goal is that count and the taught picture is its own */
  let okPick = 0; const srcs = new Set(); for (let i = 0; i < n; i++) { await p.locator('#ncaPick button').nth(i).click(); const r = await p.evaluate(() => ({ g: window.__ncaBand.goal, pressed: [...document.querySelectorAll('#ncaPick button[aria-pressed=true]')].map((x) => +x.dataset.g), src: document.getElementById('ncaTg').src.length, say: document.getElementById('ncaSay').textContent })); srcs.add(await p.evaluate(() => document.getElementById('ncaTg').src)); if (r.g === i + 1 && r.pressed.length === 1 && r.pressed[0] === i + 1 && r.src > 100) okPick++; }
  say(`every rung selectable: ${okPick} of ${goals} picks set the goal and show their own taught picture (${srcs.size} different pictures)`, okPick === goals && n === goals && srcs.size === goals);
  const snap = () => p.evaluate(() => ({ a: window.__nca.aliveCount(), s: Array.from(window.__nca.state.slice(0, 4 * ND.size * ND.size)), g: window.__ncaBand.goal, since: window.__ncaBand.since }));
  const diff = (x, y) => { let d = 0; for (let i = 0; i < x.s.length; i++) d += Math.abs(x.s[i] - y.s[i]); return d / x.s.length; };
  const settle = REDUCE ? 400 : 5500;
  await p.locator('#ncaPick button').nth(8).click(); await p.locator('#ncaAgain').click(); await p.waitForTimeout(settle); const g9 = await snap();
  say(`grown at 9 from one cell: ${g9.a} living cells after ${g9.since} steps`, g9.a > 40);
  await p.locator('#ncaBand').screenshot({ path: SH + (REDUCE ? 'nca_band_reduce.png' : 'nca_band.png') });
  await p.locator('#ncaKill').click(); await p.waitForTimeout(settle); const g8 = await snap();
  say(`kill a prism: the goal goes 9 to ${g8.g}, and the living picture changes (mean change a cell ${diff(g9, g8).toFixed(4)})`, g8.g === 8 && diff(g9, g8) > 0.002);
  await p.locator('#ncaFeed').click(); await p.locator('#ncaFeed').click(); await p.waitForTimeout(settle); const g10 = await snap();
  say(`feed twice: the goal goes to ${g10.g}, and the living picture changes (${diff(g8, g10).toFixed(4)})`, g10.g === 10 && diff(g8, g10) > 0.002);
  const before = g10.a; await p.locator('#ncaCut').click(); const cut = REDUCE ? null : await snap(); await p.waitForTimeout(settle); const back = await snap();
  say(`cut a hole: ${before} living cells` + (cut ? `, ${cut.a} just after the cut` : '') + `, ${back.a} once regrown (bar: back to 0.85 of before)`, (cut ? cut.a < before : true) && back.a >= 0.85 * before);
  await p.locator('#ncaCv').click({ position: { x: 190, y: 190 } }); await p.waitForTimeout(200); const c2 = await p.evaluate(() => document.getElementById('ncaSay').textContent); /* a cut through the crystal can kill the picture; the page then says so and starts it again from one cell: either is what the band promises */
  say(`a click on the picture cuts too ("${c2.slice(c2.indexOf('steps since'))}")`, /the cut|died out/.test(c2));
  const tb = await p.evaluate(() => ({ rows: document.querySelectorAll('#ncaBars tr[data-g]').length, bars: ND.bars.length, pass: document.querySelectorAll('#ncaBars td.pass').length, fail: document.querySelectorAll('#ncaBars td.fail').length, verdict: document.getElementById('ncaVerdict').textContent, note: document.getElementById('ncaNote').textContent, now: document.getElementById('ncaNow').textContent, last: document.querySelector('#ncaBars tr:last-child').textContent }));
  /* the table against the file, cell by cell */
  const chk = await p.evaluate(() => { let n = 0, ok = 0; const cols = ['grown', 'held', 'morph_down', 'morph_up', 'regrow']; document.querySelectorAll('#ncaBars tr[data-g]').forEach((tr) => { const r = ND.bars.find((x) => x.count === +tr.dataset.g), td = tr.querySelectorAll('td'); cols.forEach((c, i) => { n++; const v = r[c], t = td[2 + i].textContent; if (v === null || v === undefined ? t === 'none' : t === (+v).toFixed(3)) ok++; }); }); return { n, ok }; });
  say(`the table shows the file's own numbers: ${tb.rows} rungs of ${tb.bars}, ${chk.ok} of ${chk.n} cells equal to nca.json (${tb.pass} cells pass, ${tb.fail} fail)`, tb.rows === tb.bars && chk.ok === chk.n);
  console.log('   totals row: ' + tb.last); console.log('   verdict: ' + tb.verdict); console.log('   note: ' + tb.note); console.log('   at this rung: ' + tb.now);
  const d0 = await p.evaluate(() => window.__ncaBand.died); await p.waitForTimeout(settle); const d1 = await p.evaluate(() => [window.__ncaBand.died, window.__nca.aliveCount()]); console.log(`   deaths before the centre cut ${d0}, after it ${d1[0]} (living cells now ${d1[1]})`);
  /* the walk a person makes: from 20 down to 1 and back up, one prism at a time; how often the picture dies out and has to be restarted */
  await p.locator('#ncaPick button').nth(19).click(); await p.locator('#ncaAgain').click(); await p.waitForTimeout(settle); const dw0 = await p.evaluate(() => window.__ncaBand.died); const low = [];
  for (let g = 19; g >= 1; g--) { await p.locator('#ncaKill').click(); await p.waitForTimeout(REDUCE ? 120 : 1500); const a = await p.evaluate(() => window.__nca.aliveCount()); if (a < 8) low.push(g); }
  for (let g = 2; g <= 20; g++) { await p.locator('#ncaFeed').click(); await p.waitForTimeout(REDUCE ? 120 : 1500); }
  const dw1 = await p.evaluate(() => [window.__ncaBand.died, window.__ncaBand.goal, window.__nca.aliveCount()]); console.log(`   walk 20 down to 1 and back to 20, one prism at a time: died out ${dw1[0] - dw0} times; ends told ${dw1[1]} with ${dw1[2]} living cells; counts with under 8 living cells on the way down: ${low.join(', ') || 'none'}`); say('the walk down and up ends on 20 with a living picture', dw1[1] === 20 && dw1[2] > 20);
  await p.locator('#ncaFollow').click(); const fo = await p.evaluate(() => { window.__ladder.showBody(window.__ladder.leadOf(15)); return 1; }); await p.waitForTimeout(400); const g15 = await p.evaluate(() => window.__ncaBand.goal); say(`follow the tank: with the tank on rung 15 the automaton is told ${g15}`, g15 === 15);
  await p.locator('#ncaBand').screenshot({ path: SH + (REDUCE ? 'nca_band_reduce_end.png' : 'nca_band_end.png') });
  say(`page errors: ${errs.length}` + (errs.length ? ' ' + errs.slice(0, 3).join(' | ') : ''), errs.length === 0);
  await b.close(); process.exit(all ? 0 : 1); })();
