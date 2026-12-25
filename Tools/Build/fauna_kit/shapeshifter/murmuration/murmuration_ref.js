// Writes Tools/Build/shapeshifter_harness/murmuration_reference.json: a small synthetic colony field (a fish whose tail
// beats through K phases), a swarm of mixed sizes, and where school.js (the lab's mimic murmuration, copied beside this
// file) puts every member after 1, 10 and 40 steps. Bar B21 holds ShapeshifterMurmuration.cs to it.
//   node Tools/Build/fauna_kit/shapeshifter/murmuration/murmuration_ref.js
const fs = require('fs'), path = require('path');
const S = require('./school.js');
const D = 14, H = 16, W = 36, K = 6, h = 2.0;
const occ = [], st = [];
for (let k = 0; k < K; k++) {
  const o = new Uint8Array(D * H * W), ph = 2 * Math.PI * k / K;
  const mid = (x) => 7.5 + 4 * Math.sin(ph - x * 0.25) * Math.pow(1 - x / W, 2);
  for (let z = 0; z < D; z++) for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const r = 5 * Math.sin(Math.PI * Math.min(1, Math.max(0, (x - 2) / 31)));
    const dy = y - mid(x), dz = z - 6.5;
    let on = dy * dy + dz * dz * 1.4 <= r * r;
    if (x >= 2 && x <= 7 && Math.abs(dy) < 0.6 && Math.abs(dz) < 6.4) on = true;   // a thin fluke
    if (on) o[(z * H + y) * W + x] = 1; }
  occ.push(o);
}
const stations = []; for (let j = 0; j < 5; j++) { const P = []; for (let k = 0; k < K; k++) { const x = 4 + j * 7, ph = 2 * Math.PI * k / K; P.push([x, 7.5 + 4 * Math.sin(ph - x * 0.25) * Math.pow(1 - x / W, 2), 6.5]); } stations.push({ P }); }
// pack the way export_page.py does (bit per voxel, most significant bit first, phase after phase, base64)
const n = D * H * W, per = Math.ceil(n / 8), bytes = Buffer.alloc(per * K);
for (let k = 0; k < K; k++) for (let i = 0; i < n; i++) if (occ[k][i]) bytes[k * per + (i >> 3)] |= 0x80 >> (i & 7);
let area = 0; for (let i = 0; i < n; i++) area += occ[0][i]; area *= h * h * 0.9;
const G = { dims: [D, H, W], K, h, area, occ: bytes.toString('base64'), stations };
const back = S.unpackOcc(G); for (let i = 0; i < n; i++) if (back[0][i] !== occ[0][i]) throw new Error('packing does not match unpackOcc');
const F = S.makeField(G, { spine: 5 });
const P = JSON.parse(fs.readFileSync(path.join(__dirname, 'recipe_balanced.json'), 'utf8'));
const hls = [0.4, 0.5, 0.6, 0.8, 1.0, 1.4, 2.0, 2.6, 0.45, 0.7, 1.1, 3.2], hws = [0.15, 0.2, 0.2, 0.3, 0.4, 0.5, 0.8, 1.0, 0.18, 0.25, 0.4, 1.2], ns = [1, 1, 2, 3, 4, 6, 9, 12, 1, 2, 5, 20];
const BODIES = {}, list = []; for (let i = 0; i < hls.length; i++) { BODIES[i] = { hl: hls[i], hw: hws[i], el: [1, 1, 1, 1], pts: [-hws[i], -hws[i] * (i % 2 ? 0.4 : 1.6), 0, hws[i], hws[i] * (i % 2 ? 0.4 : 1.6), 0] }; list.push({ form: i, n: ns[i], el: 0 }); }
const sw = S.makeSchool(F, G, BODIES, list, P, S.mulberry(7));
const snap = () => ({ px: Array.from(sw.px), py: Array.from(sw.py), pz: Array.from(sw.pz), vx: Array.from(sw.vx), vy: Array.from(sw.vy), vz: Array.from(sw.vz), hx: Array.from(sw.hx), hy: Array.from(sw.hy), hz: Array.from(sw.hz) });
const init = snap(), out = { steps: [] };
const probe = []; for (const p of [[18, 8, 6.5, 1.3, 0.5], [5, 7.5, 6.5, 0.2, 3.7], [30, 3, 2, 2.6, 5.2]]) { const o = [0, 0, 0, 0]; F.sample(p[3], p[4], p[0], p[1], p[2], o); probe.push({ at: p, s: o }); }
for (let t = 1; t <= 40; t++) { sw.step(); if (t === 1 || t === 10 || t === 40) out.steps.push(Object.assign({ t }, snap())); }
const ref = { dims: [D, H, W], K, h, area, occ: G.occ, spine: stations.map((s) => s.P), spineRadius: 5, settings: P, halfLength: hls, halfWidth: hws, prisms: ns,
  m: sw.m, centre: F.c, len: F.len, vox: F.vox, probe, init, steps: out.steps };
fs.writeFileSync(path.join(__dirname, '../../../shapeshifter_harness/murmuration_reference.json'), JSON.stringify(ref));
// the same swarm with ROLL TO SHEET on (thin-spined recipes, 2026-12-19): every member's roll and place after 1, 10, 40
// steps; each body's thin axis alternates (up, then side) so both branches run. Bar B27 holds the game's roll to it.
{ const PR = Object.assign({}, P, { roll: 1 }), rs = S.makeSchool(F, G, BODIES, list, PR, S.mulberry(7)), rsteps = [];
  const thinUp = list.map((it, i) => (i % 2 ? 1 : 0));
  for (let t = 1; t <= 40; t++) { rs.step(); if (t === 1 || t === 10 || t === 40) rsteps.push({ t, roll: Array.from(rs.roll), px: Array.from(rs.px), py: Array.from(rs.py), pz: Array.from(rs.pz) }); }
  fs.writeFileSync(path.join(__dirname, '../../../shapeshifter_harness/murmuration_roll_reference.json'), JSON.stringify({ thinUp, steps: rsteps })); }
// the same swarm with the CONVEYOR on (whole-body travel, 2026-12-25): every member's place after 1, 10, 40, 120 steps and
// the medial line at two phases. Bar B30 holds the game's conveyor to it.
{ const PC = Object.assign({}, P, { conv: 1, cend: 0.15 }), cs = S.makeSchool(F, G, BODIES, list, PC, S.mulberry(7)), csteps = [];
  for (let t = 1; t <= 120; t++) { cs.step(); if (t === 1 || t === 10 || t === 40 || t === 120) csteps.push({ t, px: Array.from(cs.px), py: Array.from(cs.py), pz: Array.from(cs.pz), cdir: Array.from(cs.cdir) }); }
  const med = [0, 3].map((k) => ({ k, x0: F.med[k].x0, x1: F.med[k].x1, t: Array.from(F.med[k].t) }));
  fs.writeFileSync(path.join(__dirname, '../../../shapeshifter_harness/murmuration_conveyor_reference.json'), JSON.stringify({ conv: 1, cend: 0.15, med, steps: csteps })); }
// the conveyor turning by body MASS (cmass 1): same swarm, places after 1, 10, 40, 120 steps and the mass share line at two phases
{ const PC = Object.assign({}, P, { conv: 1, cend: 0.12, cmass: 1 }), cs = S.makeSchool(F, G, BODIES, list, PC, S.mulberry(7)), csteps = [];
  for (let t = 1; t <= 120; t++) { cs.step(); if (t === 1 || t === 10 || t === 40 || t === 120) csteps.push({ t, px: Array.from(cs.px), py: Array.from(cs.py), pz: Array.from(cs.pz), cdir: Array.from(cs.cdir) }); }
  const med = [0, 3].map((k) => ({ k, x0: F.med[k].x0, x1: F.med[k].x1, t: Array.from(F.med[k].t), cm: Array.from(F.med[k].cm) }));
  fs.writeFileSync(path.join(__dirname, '../../../shapeshifter_harness/murmuration_conveyor_mass_reference.json'), JSON.stringify({ conv: 1, cend: 0.12, cmass: 1, med, steps: csteps })); }
console.log('m', sw.m.toFixed(4), 'far after 40:', Array.from(sw.far).reduce((a, b) => a + b, 0), 'of', sw.N);
