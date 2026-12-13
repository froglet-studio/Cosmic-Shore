/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/colony_motion.js   the page's colony motion against the kit's (colony.posed): every member's place, turn and squeeze */
const { chromium } = require('playwright'); const fs = require('fs'), { execFileSync } = require('child_process');
console.log(execFileSync('python3', [(__dirname + '/colony_motion.py')], { encoding: 'utf8' }).trim());
const REF = JSON.parse(fs.readFileSync((__WORK + '/test/colony_motion.json'), 'utf8'));
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1000, height: 700 } }); const errors = []; page.on('pageerror', (e) => errors.push(e.message));
  await page.route('**/*', (route) => { const u = route.request().url(); if (u.startsWith('file:')) return route.continue(); if (u.includes('three.min.js')) return route.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return route.abort(); });
  await page.goto('file://' + (process.env.PAGE || (__WORK + '/out/ladder.html'))); await page.waitForTimeout(1000);
  const res = await page.evaluate((REF) => { const L = window.__ladder, out = {}; L.st.hold = true;
    for (const name in REF) { const R = REF[name], key = R.key || name, mo = L.CD.species[key].motion, had = mo.roll_hz; if (R.roll !== undefined) mo.roll_hz = R.roll; const rows = L.CD.species[key].layouts[String(R.c)]; if (R.tilt_lag) rows.forEach((m) => { if (m.id in R.tilt_lag) m.tilt_lag = R.tilt_lag[m.id]; }); L.drawColony(key, R.c); let dp = 0, dq = 0, dx = 0, n = 0, scale = 0;
      for (const fr of R.frames) { L.stepColony(fr.t); const by = {}; L.colony.rows.forEach((r) => (by[r.id] = r));
        for (const s of fr.st) { const r = by[s.id]; if (!r) { dp = 1e9; continue; } n++; dp = Math.max(dp, Math.hypot(r.P[0] - s.p[0], r.P[1] - s.p[1], r.P[2] - s.p[2])); scale = Math.max(scale, Math.hypot(...s.p));
          const sg = r.Qn.x * s.q[0] + r.Qn.y * s.q[1] + r.Qn.z * s.q[2] + r.Qn.w * s.q[3] < 0 ? -1 : 1, ql = Math.hypot(...s.q) || 1, e = Math.hypot(r.Qn.x - sg * s.q[0] / ql, r.Qn.y - sg * s.q[1] / ql, r.Qn.z - sg * s.q[2] / ql, r.Qn.w - sg * s.q[3] / ql); dq = Math.max(dq, 4 * Math.asin(Math.min(1, e / 2))); dx = Math.max(dx, Math.abs(r.X - s.x)); } }
      if (R.roll !== undefined) { if (had === undefined) delete mo.roll_hz; else mo.roll_hz = had; } if (R.tilt_lag) rows.forEach((m) => { delete m.tilt_lag; }); out[name] = { members: n / R.frames.length, place_u: +dp.toFixed(4), of_u: +scale.toFixed(0), turn_rad: +dq.toFixed(5), squeeze: +dx.toFixed(5) }; }
    L.st.hold = false; return out; }, REF);
  let fail = 0; for (const k in res) { const r = res[k], ok = r.place_u <= 0.01 * Math.max(1, r.of_u / 1000) && r.turn_rad <= 1e-3 && r.squeeze <= 1e-3; if (!ok) fail = 1; console.log(`colony motion, ${k}: place within ${r.place_u} u (body ${r.of_u} u), turn within ${r.turn_rad} rad, squeeze within ${r.squeeze} (bars 0.01 u a 1,000 u of body, 0.001, 0.001): ${ok ? 'PASS' : 'FAIL'}`); }
  console.log('page errors: ' + errors.length); await browser.close(); process.exit(fail || errors.length ? 1 : 0);
})();
