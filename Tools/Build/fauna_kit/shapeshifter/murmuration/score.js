// score.js: the loss, shared by the page and the search. Soft silhouette overlap in three views between the target animation and the swarm
// (every member drawn from its real skin points), the share of the swarm's skin that strays outside the giant, and crowding.
'use strict';
(function (root) { const SC = typeof require === 'function' ? require('./school.js') : root;
function blur2(a, w, h, sig) { const R = Math.ceil(sig * 2.5), k = []; let s = 0; for (let i = -R; i <= R; i++) { k.push(Math.exp(-i * i / (2 * sig * sig))); s += k[k.length - 1]; } const t = new Float32Array(w * h), o = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let v = 0; for (let i = -R; i <= R; i++) { const xx = x + i; if (xx >= 0 && xx < w) v += k[i + R] * a[y * w + xx]; } t[y * w + x] = v / s; }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let v = 0; for (let i = -R; i <= R; i++) { const yy = y + i; if (yy >= 0 && yy < h) v += k[i + R] * t[yy * w + x]; } o[y * w + x] = v / s; } return o; }
function makeScorer(E, pad) { const F = E.F, { D, H, W, K } = F; pad = pad == null ? 6 : pad;
  const views = [[W, H], [W, D], [H, D]].map(([w, h]) => [w + 2 * pad, h + 2 * pad]), tgt = [];
  for (let k = 0; k < K; k++) { const m = views.map(([w, h]) => new Float32Array(w * h)), o = F.occ[k];
    for (let d = 0; d < D; d++) for (let h = 0; h < H; h++) for (let w = 0; w < W; w++) if (o[(d * H + h) * W + w]) { m[0][(h + pad) * views[0][0] + w + pad] = 1; m[1][(d + pad) * views[1][0] + w + pad] = 1; m[2][(d + pad) * views[2][0] + h + pad] = 1; }
    tgt.push(m.map((a, i) => blur2(a, views[i][0], views[i][1], 1))); }
  const Bs = new Float32Array(9), S = [0, 0, 0, 0], thinIdx = [], near = new Uint8Array(F.n);
  // thin parts (fluke, flippers, brow): solid voxels where the shape blurred at 3 voxels stays under 0.45
  const thinOf = (k) => { if (!thinIdx[k]) { const a = [], o = F.occ[k], L2 = F.lev[2][k]; for (let i = 0; i < F.n; i++) if (o[i] && L2[i] < 115) a.push(i); thinIdx[k] = a; } return thinIdx[k]; };
  function score(sch, wantMasks, wantThin) { if (wantThin) near.fill(0); const ph = sch.phase(), k = Math.round(ph) % K, m = views.map(([w, h]) => new Float32Array(w * h)); let stray = 0, tot = 0, crowd = 0;
    for (let i = 0; i < sch.N; i++) { const b = E.BODIES[sch.list[i].form], pts = b.pts, n = pts.length / 3, s = sch.sc[i]; SC.basisOf(sch.hx[i], sch.hy[i], sch.hz[i], Bs); let out = 0;
      for (let j = 0; j < n; j++) { const lx = pts[j * 3] * s, ly = pts[j * 3 + 1] * s, lz = pts[j * 3 + 2] * s, x = sch.px[i] + lx * Bs[0] + ly * Bs[3] + lz * Bs[6], y = sch.py[i] + lx * Bs[1] + ly * Bs[4] + lz * Bs[7], z = sch.pz[i] + lx * Bs[2] + ly * Bs[5] + lz * Bs[8];
        if (x < -pad + 1 || y < -pad + 1 || z < -pad + 1 || x > W + pad - 2 || y > H + pad - 2 || z > D + pad - 2) { out++; continue; }
        F.sample(1, ph, x, y, z, S); if (S[0] < 0.03 || x < 0 || y < 0 || z < 0 || x > W - 1 || y > H - 1 || z > D - 1) out++;
        const xi = Math.round(x) + pad, yi = Math.round(y) + pad, zi = Math.round(z) + pad;
        if (wantThin) for (let c2 = -2; c2 <= 2; c2++) for (let b2 = -2; b2 <= 2; b2++) for (let a2 = -2; a2 <= 2; a2++) { const X = xi - pad + a2, Y = yi - pad + b2, Z = zi - pad + c2; if (X >= 0 && Y >= 0 && Z >= 0 && X < W && Y < H && Z < D) near[(Z * H + Y) * W + X] = 1; }
        for (let a = -1; a <= 1; a++) for (let c = -1; c <= 1; c++) { m[0][(yi + a) * views[0][0] + xi + c] = 1; m[1][(zi + a) * views[1][0] + xi + c] = 1; m[2][(zi + a) * views[2][0] + yi + c] = 1; } }
      stray += out / n * sch.nprism[i]; tot += sch.nprism[i];
      let ov = 0; for (let j = 0; j < sch.N; j++) { if (j === i) continue; const d = Math.hypot(sch.px[i] - sch.px[j], sch.py[i] - sch.py[j], sch.pz[i] - sch.pz[j]), room = 0.6 * (sch.rr[i] + sch.rr[j]); if (d < room) ov += (room - d) / room; } crowd += Math.min(1, ov) * sch.nprism[i]; }
    let iou = 0; const per = [];
    for (let v = 0; v < 3; v++) { const a = blur2(m[v], views[v][0], views[v][1], 1), b = tgt[k][v]; let mn = 0, mx = 0; for (let i = 0; i < a.length; i++) { mn += Math.min(a[i], b[i]); mx += Math.max(a[i], b[i]); } per.push(mn / mx); iou += mn / mx / 3; }
    const r = { iou, per, stray: stray / tot, crowd: crowd / tot }; r.loss = (1 - iou) + 3 * r.stray + 0.5 * r.crowd; if (wantThin) { const t = thinOf(k); let n = 0; for (let i = 0; i < t.length; i++) n += near[t[i]]; r.thin = n / (t.length || 1); } if (wantMasks) { r.masks = m; r.tgt = tgt[k]; r.views = views; } return r; }
  return { score, views, tgt }; }

const api = { blur2, makeScorer }; if (typeof module !== 'undefined') module.exports = api; else Object.assign(root, api); })(typeof window !== 'undefined' ? window : globalThis);
