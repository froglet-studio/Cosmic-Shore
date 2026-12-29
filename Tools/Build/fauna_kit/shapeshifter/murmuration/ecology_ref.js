// Writes Tools/Build/shapeshifter_harness/ecology_reference.json: a trace of the lab's shapeshifter ecology (eco.js, the
// tuned controller) on its "meadow" scene, then "shock" (flora painted half way), step by step: what was eaten, the
// flora's regrowth, stock and capacity, the demand's floor, and what the controller made of it (rho, its two counts,
// the split size). Bar B23 holds ShapeshifterEcology.cs to it.
//   ECO=/mnt/project-files/shapeshifter-eco/code node Tools/Build/fauna_kit/shapeshifter/murmuration/ecology_ref.js
const fs = require('fs'), path = require('path');
const ECO = process.env.ECO || '/mnt/project-files/shapeshifter-eco/code';
const { run } = require(path.join(ECO, 'run.js'));
const out = { scenes: [] };
for (const [sc, steps] of [['meadow', 2500], ['shock', 2500]]) {
  // run() steps the whole scene; replay it with a hook on every step instead
  const rows = [];
  const { eco } = run('full', 1, 0, sc);
  const P = eco.P;
  for (let s = 1; s <= steps; s++) {
    if (sc === 'shock' && s === Math.floor(steps / 2)) eco.paintFlora(200, 150, 90, 1);
    eco.step();
    const S = eco.S, K = S.K, Ys = P.r * P.target * K * (1 - P.target);
    rows.push([S.intake, S.regrow, S.B, K, 0.1 * Ys, S.rho, S.hi, S.lo, eco.splitSize()]);
  }
  out.scenes.push({ name: sc, settings: { target: P.target, tauD: P.tauD, ema: P.ema, band: P.band, holdMerge: P.holdMerge, holdBreak: P.holdBreak, sLo: P.sLo, sMid: P.sMid, sHi: P.sHi, gateAt: P.gateAt }, rows });
  console.log(sc, 'merges', eco.S.merges, 'breaks', eco.S.breaks, 'rho', eco.S.rho.toFixed(3));
}
fs.writeFileSync(path.join(__dirname, '../../../shapeshifter_harness/ecology_reference.json'), JSON.stringify(out, (k, v) => typeof v === 'number' ? +v.toPrecision(9) : v));
