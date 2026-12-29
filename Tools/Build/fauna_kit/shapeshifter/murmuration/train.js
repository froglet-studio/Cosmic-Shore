// train.js: search for ONE colony's murmuration recipe (fields.py train calls it: node train.js kit.json best.json).
// The loss is the lab's (score.js): 1 - the three views' overlap with the animated colony, plus 3 x the share of skin
// that strays outside it, plus 0.5 x crowding. A separable CMA over the ten numbers the shared recipe learned, started
// from the recipe the colony has. Each candidate flies the same few random swarms, new ones every generation; the
// answer is judged on swarms the search never saw, against the recipe it started from, and only a clear win is kept.
'use strict';
const fs = require('fs'), { fork } = require('child_process');
const S = require('./school.js'), SC = require('./score.js');
const NAMES = { theta: [0.3, 1.2], hold: [0.05, 1.0], hin: [0.05, 0.9], rho: [0.5, 0.99], press: [0.1, 1.2], cs: [0.2, 1.2], cover: [0.15, 1.0], visc: [0.02, 0.4], fit: [0.3, 2.0], vac: [0.0, 1.5] };
const KEYS = Object.keys(NAMES), WIN = 0.97, STEPS = 360, HELD = 12;
const toX = (s) => KEYS.map((k) => { const [a, b] = NAMES[k], v = s[k] == null ? S.DEF && S.DEF[k] != null ? S.DEF[k] : (a + b) / 2 : s[k]; return Math.min(1, Math.max(0, (v - a) / (b - a))); });
const toS = (x, base) => { const s = Object.assign({}, base); KEYS.forEach((k, i) => { const [a, b] = NAMES[k]; s[k] = a + (b - a) * Math.min(1, Math.max(0, x[i])); }); return s; };

function flyer(kit) {
  const G = kit.g, F = S.makeField(G, { spine: G.spine }), E = { F, BODIES: kit.swimmers.bodies }, scorer = SC.makeScorer(E), counts = kit.swimmers.counts;
  return (settings, seed) => {
    const rnd = S.mulberry(seed), n = Math.round(kit.members[0] + rnd() * (kit.members[1] - kit.members[0])), lean = 0.6 + 1.4 * rnd(), list = [];
    for (let i = 0; i < n; i++) { const c = counts[Math.min(counts.length - 1, Math.floor(Math.pow(rnd(), lean) * counts.length))]; list.push({ form: c, n: c, el: 0, dom: 0 }); }
    const sch = S.makeSchool(F, G, E.BODIES, list, settings, rnd); let sum = 0, m = 0;
    for (let t = 1; t <= STEPS; t++) { sch.step(); if (t > 160 && t % 25 === 0) { sum += scorer.score(sch).loss; m++; } }
    return sum / m; };
}

if (process.send) {
  let fly = null;
  process.on('message', (q) => { if (q.kit) { fly = flyer(JSON.parse(fs.readFileSync(q.kit, 'utf8'))); process.send({ ready: 1 }); return; }
    process.send({ id: q.id, loss: q.seeds.map((s) => fly(q.settings, s)) }); });
} else main().catch((e) => { console.error(e); process.exit(1); });

async function main() {
  const [kitPath, outPath] = process.argv.slice(2), kit = JSON.parse(fs.readFileSync(kitPath, 'utf8')), end = Date.now() + kit.minutes * 60000;
  const crew = []; for (let i = 0; i < kit.procs; i++) crew.push(fork(__filename));
  await Promise.all(crew.map((w) => new Promise((ok) => { w.once('message', ok); w.send({ kit: kitPath }); })));
  const run = (jobs) => new Promise((ok) => { const out = new Array(jobs.length); let next = 0, left = jobs.length;
    const give = (w) => { if (next < jobs.length) { const id = next++; w.send(Object.assign({ id }, jobs[id])); } };
    crew.forEach((w) => { w.removeAllListeners('message'); w.on('message', (r) => { out[r.id] = r.loss; if (--left === 0) ok(out); else give(w); }); give(w); }); });
  const mean = (a) => a.reduce((x, y) => x + y, 0) / a.length, base = Object.assign({}, kit.balanced, kit.start), rnd = S.mulberry(20261221), gauss = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(6.283185 * rnd());
  const n = KEYS.length, lamN = 12, mu = 4, w = [0.45, 0.27, 0.17, 0.11]; let x = toX(base), sd = new Array(n).fill(0.15), gen = 0, spent = 0;
  while (Date.now() + spent * 2 < end) {
    const t0 = Date.now(), seeds = [0, 1, 2].map((i) => 1000 + gen * 10 + i), pop = [x.slice()]; while (pop.length < lamN) pop.push(x.map((v, i) => Math.min(1, Math.max(0, v + sd[i] * gauss()))));
    const loss = (await run(pop.map((p) => ({ settings: toS(p, base), seeds })))).map(mean), order = loss.map((_, i) => i).sort((a, b) => loss[a] - loss[b]).slice(0, mu);
    const nx = x.map((_, d) => order.reduce((s, o, j) => s + w[j] * pop[o][d], 0));
    sd = sd.map((v, d) => Math.min(0.3, Math.max(0.02, Math.sqrt(0.7 * v * v + 0.3 * order.reduce((s, o, j) => s + w[j] * (pop[o][d] - x[d]) ** 2, 0)))));
    x = nx; gen++; spent = Date.now() - t0; if (gen % 5 === 0) console.log(`  generation ${gen}: best ${Math.min(...loss).toFixed(3)}, where it started ${loss[0].toFixed(3)}`); }
  const held = Array.from({ length: HELD }, (_, i) => 900000 + i), found = toS(x, base), jobs = [found, base].flatMap((s) => held.map((q) => ({ settings: s, seeds: [q] }))), r = (await run(jobs)).map((a) => a[0]);
  const a = mean(r.slice(0, HELD)), b = mean(r.slice(HELD)); crew.forEach((c) => c.kill());
  fs.writeFileSync(outPath, JSON.stringify({ won: a < WIN * b, new: a, old: b, settings: found, generations: gen })); }
