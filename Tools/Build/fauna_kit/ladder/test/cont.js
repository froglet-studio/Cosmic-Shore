/* paths: three.js r128 is read from $THREE_JS (the page asks a CDN for it); the page is argv[2] or
   $LADDER_WORK/out/ladder.html (default /tmp/ladder). See README.md. A MEASUREMENT, not a bar: it prints and exits 0. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
// node cont.js [page.html] : largest jump of any drawn vertex between u and u+0.004, over some steps (a pop shows as a spike)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 900, height: 700 } }); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.route('**/*', (r) => { const u = r.request().url(); if (u.startsWith('file:')) return r.continue(); if (u.includes('three.min.js')) return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync(__THREE) }); return r.abort(); });
  await p.goto('file://' + (process.argv[2] || (__WORK + '/out/ladder.html'))); await p.waitForTimeout(1200);
  for (const [from, how] of [['rhamphorhynchus', 'killPrism'], ['seahorse', 'killPrism'], ['eurypterid', 'feed'], ['squid', 'killPrism'], ['nettle', 'killPrism'], ['mola', 'feed'], ['crab', 'killPrism'], ['octopus', 'killPrism']]) {
    const o = await p.evaluate(([from, how]) => { const L = window.__ladder; L.st.freezeU = undefined; L.finishTransition && L.st.trans && L.finishTransition(); L.showBody(from); L.st.freezeU = 0; L.st.hold = true; L[how](); const T = L.st.trans, A = T.A, B = T.B; let worst = 0, at = 0, prevA = null, prevB = null, sum = 0, n = 0; const N = 250;
      for (let i = 0; i <= N; i++) { const u = i / N; L.stepTransition(0, u); const a = Float32Array.from(A.P.subarray(0, A.nv * 3)), bb = Float32Array.from(B.P.subarray(0, B.nv * 3));
        if (prevA) { for (const [X, c, pr] of [[A, a, prevA], [B, bb, prevB]]) for (let v = 0; v < X.nv; v++) { if (X.A[v] <= 0.02) continue; const d = Math.hypot(c[v * 3] - pr[v * 3], c[v * 3 + 1] - pr[v * 3 + 1], c[v * 3 + 2] - pr[v * 3 + 2]); if (d > worst) { worst = d; at = u; } sum += d; n++; } } prevA = a; prevB = bb; }
      const tag = A.key + '>' + B.key; L.st.freezeU = undefined; L.finishTransition(); return { tag, stag: !!T.stag, worst: +worst.toFixed(2), at, mean: +(sum / n).toFixed(3) }; }, [from, how]); console.log(JSON.stringify(o)); }
  console.log('errors', errs.length); await b.close(); })();
