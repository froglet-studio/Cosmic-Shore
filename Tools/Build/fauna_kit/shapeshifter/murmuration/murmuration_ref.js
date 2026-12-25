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
console.log('m', sw.m.toFixed(4), 'far after 40:', Array.from(sw.far).reduce((a, b) => a + b, 0), 'of', sw.N);
// SPINE PATROL (thin-spined recipes on 10-16 bodies, 2026-12-25): a spiny fish of its own (a body, three dorsal spines and
// a long tail filament, swaying through six phases), its thin parts at every phase, and every member's place and patrol
// slot after 1, 10, 40 steps. Bar B30 holds the game's patrol to it.
{ const D2 = 26, H2 = 18, W2 = 44, n2 = D2 * H2 * W2, occ2 = [];
  for (let k = 0; k < K; k++) {
    const o = new Uint8Array(n2), ph = 2 * Math.PI * k / K;
    for (let z = 0; z < D2; z++) for (let y = 0; y < H2; y++) for (let x = 0; x < W2; x++) {
      const r = 4.5 * Math.sin(Math.PI * Math.min(1, Math.max(0, (x - 12) / 28))), dy = y - 8.5, dz = z - 9;
      let on = dy * dy + dz * dz * 1.3 <= r * r;
      for (const sx of [20, 27, 34]) { const lean = 2 * Math.sin(ph + sx * 0.3) * (z - 12) / 12; if (z >= 12 && z <= 24 && Math.abs(x - sx - lean) < 1.1 && Math.abs(dy) < 1.6) on = true; }
      const ty = 8.5 + 2.5 * Math.sin(ph - x * 0.4); if (x >= 1 && x <= 13 && Math.abs(y - ty) < 1.6 && Math.abs(dz) < 1.1) on = true;
      if (on) o[(z * H2 + y) * W2 + x] = 1; }
    occ2.push(o); }
  const per2 = Math.ceil(n2 / 8), b2 = Buffer.alloc(per2 * K);
  for (let k = 0; k < K; k++) for (let i = 0; i < n2; i++) if (occ2[k][i]) b2[k * per2 + (i >> 3)] |= 0x80 >> (i & 7);
  let area2 = 0; for (let i = 0; i < n2; i++) area2 += occ2[0][i]; area2 *= h * h * 0.9;
  const G2 = { dims: [D2, H2, W2], K, h, area: area2, occ: b2.toString('base64'), stations: [] };
  const FP = S.makeField(G2, { parts: true }), PP = Object.assign({}, P, { slots: 0.3, spick: 1, sroot: 0.3, sinset: 1, spull: 0.2, spat: 0.5 });
  const ps = S.makeSchool(FP, G2, BODIES, list, PP, S.mulberry(7)), psteps = [];
  const pinit = { px: Array.from(ps.px), py: Array.from(ps.py), pz: Array.from(ps.pz), vx: Array.from(ps.vx), vy: Array.from(ps.vy), vz: Array.from(ps.vz), hx: Array.from(ps.hx), hy: Array.from(ps.hy), hz: Array.from(ps.hz) };
  for (let t = 1; t <= 40; t++) { ps.step(); if (t === 1 || t === 10 || t === 40) psteps.push({ t, px: Array.from(ps.px), py: Array.from(ps.py), pz: Array.from(ps.pz) }); }
  const parts = FP.parts.map((pl) => pl.map((p) => ({ c: p.c, a: p.a, L: p.L, n: p.n })));
  fs.writeFileSync(path.join(__dirname, '../../../shapeshifter_harness/murmuration_patrol_reference.json'),
    JSON.stringify({ dims: [D2, H2, W2], K, h, area: area2, occ: G2.occ, settings: PP, halfLength: hls, halfWidth: hws, prisms: ns,
      m: ps.m, len: FP.len, init: pinit, slot: Array.from(ps.slot), parts, steps: psteps }));
  console.log('patrol: parts per phase', parts.map((p) => p.length).join(','), 'slots', Array.from(ps.slot).join(',')); }
