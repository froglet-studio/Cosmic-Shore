/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
// node /tmp/ladder/test/parity.js : the JS wire builder against the kit's own vertices (bar: 1e-3 u)
const W = require((__LAD + '/wire.js')), P = require((__WORK + '/test/parity.json'));
let worst = 0, bad = 0, bodies = 0, verts = 0;
for (const [k, rec] of Object.entries(P)) { const b = W.build(rec.body); let w = 0, ws = 0, ok = true;
  const mine = {}; b.limbs.forEach((l) => (mine[l.name] = l)); b.membranes.forEach((m) => (mine[m.name] = m));
  for (const kit of rec.wires) { const m = mine[kit.name]; if (!m || m.verts.length !== kit.verts.length || m.edges.length !== kit.edges.length) { ok = false; console.log(`  ${k}/${kit.name}: count differs (${m ? m.verts.length : 'missing'} vs ${kit.verts.length}; edges ${m ? m.edges.length : '-'} vs ${kit.edges.length})`); continue; }
    for (let i = 0; i < kit.verts.length; i++) { for (let c = 0; c < 3; c++) w = Math.max(w, Math.abs(m.verts[i][c] - kit.verts[i][c])); for (let c = 0; c < 6; c++) ws = Math.max(ws, Math.abs(m.sway[i][c] - kit.sway[i][c])); }
    verts += kit.verts.length; }
  bodies++; worst = Math.max(worst, w); if (!ok || w > 1e-3) bad++;
  console.log(`${k.padEnd(12)} vertex ${w.toExponential(2)}  sway ${ws.toExponential(2)}  ${ok && w <= 1e-3 ? 'pass' : 'FAIL'}`); }
console.log(`== ${bodies - bad} of ${bodies} bodies within 1e-3 u (worst ${worst.toExponential(2)}; ${verts} vertices compared)`);
require('fs').writeFileSync((__WORK + '/test/parity_result.json'), JSON.stringify({ worst: +worst.toExponential(2), bodies, pass: bodies - bad, verts }));
process.exit(bad ? 1 : 0);
