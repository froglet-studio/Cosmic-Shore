// school.js: a swarm of shapeshifters of different sizes that swarms as a mimic of a giant.
// Geometry only. Grid coordinates: x = along the giant (head at +x), y = side, z = up; one unit = one voxel of the giant's grid.
// The one idea: every member reads the giant's solid shape BLURRED AT ITS OWN BODY SIZE (a scale space), so a tadpole
// sees fins and fluke and holds their surface, while a twenty-prism body sees only the trunk and settles along it.
'use strict';
function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// ---------------------------------------------------------------- the giant's field
const SIG = [0.75, 1.5, 3, 6];
function unpackOcc(G) { const [D, H, W] = G.dims, n = D * H * W, K = G.K, s = typeof atob === 'function' ? atob(G.occ) : Buffer.from(G.occ, 'base64').toString('binary'), per = Math.ceil(n / 8), out = [];
  for (let k = 0; k < K; k++) { const o = new Uint8Array(n); for (let i = 0; i < n; i++) o[i] = (s.charCodeAt(k * per + (i >> 3)) >> (7 - (i & 7))) & 1; out.push(o); } return out; }
function blur3(src, D, H, W, sig, tmp, dst) { const R = Math.ceil(sig * 2.5), ker = new Float32Array(2 * R + 1); let sum = 0;
  for (let i = -R; i <= R; i++) { ker[i + R] = Math.exp(-i * i / (2 * sig * sig)); sum += ker[i + R]; } for (let i = 0; i <= 2 * R; i++) ker[i] /= sum;
  const pass = (a, b, n1, st, nOther, idx) => { for (let o = 0; o < nOther; o++) { const base = idx(o); for (let i = 0; i < n1; i++) { let v = 0; const lo = Math.max(0, i - R), hi = Math.min(n1 - 1, i + R);
    for (let j = lo; j <= hi; j++) v += ker[j - i + R] * a[base + j * st]; b[base + i * st] = v; } } };
  pass(src, tmp, W, 1, D * H, (o) => o * W); pass(tmp, dst, H, W, D * W, (o) => ((o / W) | 0) * H * W + (o % W)); pass(dst, tmp, D, H * W, H * W, (o) => o); return tmp; }
// opt.spine (voxels): the fields the members follow also include a tube of that radius along the colony's spine (station to station),
// so a neck that the giant's separate skins leave only a few voxels thick (the whale's tail stock) can still carry a stream both ways.
function makeField(G, opt) { opt = opt || {}; const [D, H, W] = G.dims, n = D * H * W, K = G.K, target = unpackOcc(G), lev = []; let occ = target;
  if (opt.spine > 0) { const R = opt.spine, st = G.stations.slice().sort((a, b) => a.P[0][0] - b.P[0][0]); occ = target.map((o) => o.slice());
    for (let k = 0; k < K; k++) for (let j = 0; j + 1 < st.length; j++) { const a = st[j].P[k], b = st[j + 1].P[k], len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), ns = Math.ceil(len) + 1;
      for (let q = 0; q <= ns; q++) { const f = q / ns, cx = a[0] + (b[0] - a[0]) * f, cy = a[1] + (b[1] - a[1]) * f, cz = a[2] + (b[2] - a[2]) * f;
        for (let z = Math.max(0, Math.floor(cz - R)); z <= Math.min(D - 1, Math.ceil(cz + R)); z++) for (let y = Math.max(0, Math.floor(cy - R)); y <= Math.min(H - 1, Math.ceil(cy + R)); y++) for (let x = Math.max(0, Math.floor(cx - R)); x <= Math.min(W - 1, Math.ceil(cx + R)); x++) if ((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 <= R * R) occ[k][(z * H + y) * W + x] = 1; } } }
  const f = new Float32Array(n), t1 = new Float32Array(n), t2 = new Float32Array(n);
  for (let l = 0; l < SIG.length; l++) { const row = []; for (let k = 0; k < K; k++) { for (let i = 0; i < n; i++) f[i] = occ[k][i]; const b = blur3(f, D, H, W, SIG[l], t1, t2), u = new Uint8Array(n); for (let i = 0; i < n; i++) u[i] = Math.min(255, Math.round(b[i] * 255)); row.push(u); } lev.push(row); }
  // the body's centre and length, for homing and the travel measure
  let cx = 0, cy = 0, cz = 0, m = 0, x0 = W, x1 = 0; for (let d = 0; d < D; d++) for (let h = 0; h < H; h++) for (let w = 0; w < W; w++) if (occ[0][(d * H + h) * W + w]) { cx += w; cy += h; cz += d; m++; if (w < x0) x0 = w; if (w > x1) x1 = w; }
  // THIN-PART FINE FIELD (hypothesis, 12-19): per phase, how near a voxel is to a thin part (solid where the 3-voxel blur stays under 0.45),
  // blurred 1.5 voxels; members there read a finer level (lam scaled by 1 - tfine x thin) so spines pull bodies bigger than they are
  let thinF = null; if (opt.thin) { thinF = []; for (let k = 0; k < K; k++) { const L2 = lev[2][k]; for (let i = 0; i < n; i++) f[i] = target[k][i] && L2[i] < 115 ? 1 : 0; const b = blur3(f, D, H, W, 1.5, t1, t2), u = new Uint8Array(n); let mx = 1e-6; for (let i = 0; i < n; i++) if (b[i] > mx) mx = b[i]; for (let i = 0; i < n; i++) u[i] = Math.min(255, Math.round(b[i] / mx * 255 * 2.5)); thinF.push(u); } }
  // THIN-PART ANCHORS (hypothesis, 12-19): per phase, the connected thin parts (solid voxels whose 3-voxel blur < 80/255, at least 60
  // voxels): centroid, main axis (unit) and half length. Elongated members are given one each and patrol along it (see makeSchool, P.slots)
  let parts = null; if (opt.parts) { parts = []; const lab = new Int32Array(n); for (let k = 0; k < K; k++) { const o = target[k], L = lev[2][k], out = []; lab.fill(-1); let id = 0;
    for (let i = 0; i < n; i++) { if (!o[i] || L[i] >= 80 || lab[i] >= 0) continue; const st = [i], pts = []; lab[i] = id; while (st.length) { const c = st.pop(); pts.push(c); const x = c % W, y = ((c / W) | 0) % H, z = (c / (W * H)) | 0;
        for (let d = 0; d < 6; d++) { const X = x + (d === 0 ? 1 : d === 1 ? -1 : 0), Y = y + (d === 2 ? 1 : d === 3 ? -1 : 0), Z = z + (d === 4 ? 1 : d === 5 ? -1 : 0); if (X < 0 || Y < 0 || Z < 0 || X >= W || Y >= H || Z >= D) continue; const j = (Z * H + Y) * W + X; if (o[j] && L[j] < 80 && lab[j] < 0) { lab[j] = id; st.push(j); } } }
      id++; if (pts.length < 60) continue; let cx = 0, cy = 0, cz = 0; for (const c of pts) { cx += c % W; cy += ((c / W) | 0) % H; cz += (c / (W * H)) | 0; } cx /= pts.length; cy /= pts.length; cz /= pts.length;
      const C = [0, 0, 0, 0, 0, 0]; for (const c of pts) { const a = c % W - cx, b = ((c / W) | 0) % H - cy, e = ((c / (W * H)) | 0) - cz; C[0] += a * a; C[1] += b * b; C[2] += e * e; C[3] += a * b; C[4] += a * e; C[5] += b * e; }
      let v = [0.6, 0.5, 0.62]; for (let it = 0; it < 30; it++) { const w = [C[0] * v[0] + C[3] * v[1] + C[4] * v[2], C[3] * v[0] + C[1] * v[1] + C[5] * v[2], C[4] * v[0] + C[5] * v[1] + C[2] * v[2]], l = Math.hypot(w[0], w[1], w[2]) || 1; v = [w[0] / l, w[1] / l, w[2] / l]; }
      const l1 = (v[0] * (C[0] * v[0] + C[3] * v[1] + C[4] * v[2]) + v[1] * (C[3] * v[0] + C[1] * v[1] + C[5] * v[2]) + v[2] * (C[4] * v[0] + C[5] * v[1] + C[2] * v[2])) / pts.length;
      out.push({ c: [cx, cy, cz], a: v, L: Math.sqrt(3 * l1), n: pts.length }); }
    out.sort((a, b) => b.n - a.n); parts.push(out); } }
  const F = { D, H, W, K, n, occ: target, guide: occ, lev, thinF, parts, c: [cx / m, cy / m, cz / m], x0, x1, len: x1 - x0 + 1, vox: m };
  // value and gradient of one level at one phase (trilinear); out = [s, gx, gy, gz] in 0..1 per voxel
  function tri(a, x, y, z, out) { x = x < 0 ? 0 : x > W - 1.001 ? W - 1.001 : x; y = y < 0 ? 0 : y > H - 1.001 ? H - 1.001 : y; z = z < 0 ? 0 : z > D - 1.001 ? D - 1.001 : z;
    const x0 = x | 0, y0 = y | 0, z0 = z | 0, fx = x - x0, fy = y - y0, fz = z - z0, i = (z0 * H + y0) * W + x0, sy = W, sz = H * W;
    const a000 = a[i], a100 = a[i + 1], a010 = a[i + sy], a110 = a[i + sy + 1], a001 = a[i + sz], a101 = a[i + sz + 1], a011 = a[i + sz + sy], a111 = a[i + sz + sy + 1];
    const c00 = a000 + (a100 - a000) * fx, c10 = a010 + (a110 - a010) * fx, c01 = a001 + (a101 - a001) * fx, c11 = a011 + (a111 - a011) * fx, c0 = c00 + (c10 - c00) * fy, c1 = c01 + (c11 - c01) * fy;
    out[0] = (c0 + (c1 - c0) * fz) / 255;
    out[1] = (((a100 - a000) * (1 - fy) + (a110 - a010) * fy) * (1 - fz) + ((a101 - a001) * (1 - fy) + (a111 - a011) * fy) * fz) / 255;
    out[2] = ((c10 - c00) * (1 - fz) + (c11 - c01) * fz) / 255; out[3] = (c1 - c0) / 255; }
  const A = [0, 0, 0, 0], B = [0, 0, 0, 0], C = [0, 0, 0, 0], E = [0, 0, 0, 0];
  // sample(level 0..3 (fractional), phase 0..K (fractional), x, y, z, out): blends two levels and two phases
  F.sample = function (lam, ph, x, y, z, out) { lam = lam < 0 ? 0 : lam > SIG.length - 1 ? SIG.length - 1 : lam; const l0 = Math.min(SIG.length - 2, lam | 0), fl = lam - l0; ph = ((ph % K) + K) % K; const k0 = ph | 0, fk = ph - k0, k1 = (k0 + 1) % K;
    tri(lev[l0][k0], x, y, z, A); tri(lev[l0][k1], x, y, z, B); if (fl > 1e-3) { tri(lev[l0 + 1][k0], x, y, z, C); tri(lev[l0 + 1][k1], x, y, z, E); } else { C[0] = A[0]; C[1] = A[1]; C[2] = A[2]; C[3] = A[3]; E[0] = B[0]; E[1] = B[1]; E[2] = B[2]; E[3] = B[3]; }
    for (let i = 0; i < 4; i++) { const a = A[i] + (C[i] - A[i]) * fl, b = B[i] + (E[i] - B[i]) * fl; out[i] = a + (b - a) * fk; } };
  // the largest value of a level within two voxels: on a thin part (a fluke, a fin) the blurred shape never reaches 1, so the level a member
  // holds is taken relative to this, and members keep a shell on both faces of the thin part instead of sitting on its middle
  const mxc = {}; F.localMax = function (l, k, x, y, z) { const id = l * 64 + k; let m = mxc[id];
    if (!m) { const a = lev[l][k], t = new Uint8Array(n), u = new Uint8Array(n); m = new Uint8Array(n); const pass = (src, dst, st, lim, pos) => { for (let i = 0; i < n; i++) { const p = pos(i); let v = src[i]; for (let d = 1; d <= 2; d++) { if (p - d >= 0 && src[i - d * st] > v) v = src[i - d * st]; if (p + d < lim && src[i + d * st] > v) v = src[i + d * st]; } dst[i] = v; } };
      pass(a, t, 1, W, (i) => i % W); pass(t, u, W, H, (i) => ((i / W) | 0) % H); pass(u, m, H * W, D, (i) => (i / (H * W)) | 0); mxc[id] = m; }
    const xi = x < 0 ? 0 : x > W - 1 ? W - 1 : Math.round(x), yi = y < 0 ? 0 : y > H - 1 ? H - 1 : Math.round(y), zi = z < 0 ? 0 : z > D - 1 ? D - 1 : Math.round(z); return m[(zi * H + yi) * W + xi] / 255; };
  // the giant's MEDIAL LINE per phase (the conveyor, 2026-12-25): centroid (y, z) of every x slice of its solid, smoothed over 9 slices;
  // t = unit tangent per x, x0 / x1 = the ends. A member's place along the body is (x - x0) / (x1 - x0), tail 0, head 1.
  F.med = []; for (let k = 0; k < K; k++) { const o = target[k], cy = new Float32Array(W), cz = new Float32Array(W), cnt = new Float32Array(W); let m0 = W, m1 = 0;
    for (let d = 0; d < D; d++) for (let h = 0; h < H; h++) for (let w = 0; w < W; w++) if (o[(d * H + h) * W + w]) { cy[w] += h; cz[w] += d; cnt[w]++; }
    for (let w = 0; w < W; w++) if (cnt[w] > 0) { cy[w] /= cnt[w]; cz[w] /= cnt[w]; if (w < m0) m0 = w; if (w > m1) m1 = w; }
    for (let w = 0; w < W; w++) if (!cnt[w]) { let a = w, b = w; while (a > 0 && !cnt[a]) a--; while (b < W - 1 && !cnt[b]) b++; const ya = cnt[a] ? cy[a] : cy[b], yb = cnt[b] ? cy[b] : ya, za = cnt[a] ? cz[a] : cz[b], zb = cnt[b] ? cz[b] : za, f = b > a ? (w - a) / (b - a) : 0; cy[w] = ya + (yb - ya) * f; cz[w] = za + (zb - za) * f; }
    const sy = new Float32Array(W), sz = new Float32Array(W); for (let w = 0; w < W; w++) { let a = 0, b = 0; for (let q = -4; q <= 4; q++) { const u = Math.max(0, Math.min(W - 1, w + q)); a += cy[u]; b += cz[u]; } sy[w] = a / 9; sz[w] = b / 9; }
    const t = new Float32Array(W * 3); for (let w = 0; w < W; w++) { const a = Math.max(0, w - 2), b = Math.min(W - 1, w + 2), dx = b - a, dy = sy[b] - sy[a], dz = sz[b] - sz[a], l = Math.hypot(dx, dy, dz) || 1; t[w * 3] = dx / l; t[w * 3 + 1] = dy / l; t[w * 3 + 2] = dz / l; }
    // cm = share of the solid at or behind each x slice: with cmass on, a member's place is the share of the body's MASS behind
    // it, so turns land inside the bulk and a thin tip (bill, tentacle, tail filament) never holds a turn bodies can't reach
    const cm = new Float32Array(W); let tot = 0; for (let w = 0; w < W; w++) { tot += cnt[w]; cm[w] = tot; } for (let w = 0; w < W; w++) cm[w] /= Math.max(1, tot);
    F.med.push({ x0: m0, x1: m1, t, cm }); }
  return F; }

// ---------------------------------------------------------------- the bodies a swarm is made of
// For each palette form: half length (along its heading), half width, and sample points of its real skin (unit: world units, before element scale)
function makeBodies(LIB, GN, nPts) { const out = {}; nPts = nPts || 64;
  for (const k in LIB.forms) { const f = LIB.forms[k], V = GN.meshOf(GN.gen(k)), nv = V.length / 3, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (let i = 0; i < nv; i++) for (let d = 0; d < 3; d++) { const v = V[i * 3 + d]; if (v < lo[d]) lo[d] = v; if (v > hi[d]) hi[d] = v; }
    const c = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2], e = [(hi[0] - lo[0]) * f.S, (hi[1] - lo[1]) * f.S, (hi[2] - lo[2]) * f.S], pts = new Float32Array(nPts * 3), st = nv / nPts;
    for (let j = 0; j < nPts; j++) { const i = Math.min(nv - 1, Math.floor((j + 0.5) * st)); for (let d = 0; d < 3; d++) pts[j * 3 + d] = (V[i * 3 + d] - c[d]) * f.S; }
    out[k] = { id: +k, name: f.name, kind: f.kind, count: f.count, el: f.el, S: f.S, ctr: c, ext: e, hl: Math.max(e[2], 1e-3) / 2, hw: Math.max(Math.sqrt(Math.max(e[0], 1e-3) * Math.max(e[1], 1e-3)), 0.35 * e[2] * 0 + 1e-3) / 2, pts }; }
  return out; }
// A random composition of `total` prisms. kind: 'tad' (all tadpoles), 'small' (many smaller fauna), 'mixed', 'big' (few bigger fauna), 'rand' (any of them)
const COUNTS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 20];
function compose(LIB, total, kind, rnd, tokens) { if (kind === 'rand') kind = ['small', 'mixed', 'big', 'mixed'][Math.floor(rnd() * 4)];
  const alpha = kind === 'tad' ? 99 : kind === 'small' ? 1.6 + rnd() * 0.8 : kind === 'big' ? -(0.8 + rnd() * 1.2) : -0.3 + rnd() * 1.0, pal = LIB.palette, list = []; let left = total;
  while (left > 0) { let n = 1; if (kind !== 'tad') { let s = 0; const w = COUNTS.map((c) => c <= left ? Math.pow(c, -alpha) : 0); for (const v of w) s += v; let r = rnd() * s; for (let i = 0; i < COUNTS.length; i++) { r -= w[i]; if (r <= 0) { n = COUNTS[i]; break; } } }
    list.push({ form: pal[COUNTS.indexOf(n)], n, el: Math.floor(rnd() * 4), dom: Math.floor(rnd() * 4) }); left -= n; }
  // the giant's recipe (one crystal of a given element and domain per member) must be present in the swarm: the first members carry it
  if (tokens) { const order = list.map((_, i) => i).sort((a, b) => list[b].n - list[a].n); for (let i = 0; i < tokens.length && i < order.length; i++) { list[order[i]].el = tokens[i][0]; list[order[i]].dom = tokens[i][1]; } }
  return list; }

// ---------------------------------------------------------------- the swarm
const DEF = { cmass: 0, theta: 0.8, hold: 0.25, hin: 0.3, rho: 0.9, press: 0.5, circ: 1.0, cs: 0.7, cover: 0.6, visc: 0.15, v0: 0.42, acc: 0.06, turn: 0.22, prec: 0.004, style: 1, blind: -1, vac: 0.6, fit: 0.5, tfull: 0, rel: 0, tfine: 0, roll: 0, rlev: -1, flat: -1, slots: 0, spull: 0.15, spat: 0.4, sinset: 0.6, sl: 1, pa0: 0, tilt: 0, wc: 0, conv: 0, cend: 0.12, eps: 2e-4, cycle: 240, mmin: 0.12, mmax: 1.2 };
function makeSchool(F, G, BODIES, list, Pin, rnd) { const P = Object.assign({}, DEF, Pin || {}), N = list.length;
  // the mimic's scale m (mimic length / the giant's length) from an area rule: the members' footprints cover a share `cover` of the giant's surface
  let foot = 0; for (const it of list) { const b = BODIES[it.form], e = b.el[it.el]; foot += Math.PI * b.hl * b.hw * e * e; }
  // ... and never smaller than lets its widest member fit the giant's trunk (fit = share of the trunk's width the widest member may take, inverted)
  let wide = 0; for (const it of list) { const b = BODIES[it.form]; wide = Math.max(wide, 2 * b.hw * b.el[it.el]); } const trunk = 2 * Math.sqrt(F.vox / (Math.PI * F.len)) * G.h;
  const m = Math.max(P.mmin, Math.min(P.mmax, Math.max(Math.sqrt(foot / (P.cover * G.area)), P.fit * wide / trunk))), u = G.h * m;        // u = world units per voxel in the mimic
  const px = new Float32Array(N), py = new Float32Array(N), pz = new Float32Array(N), vx = new Float32Array(N), vy = new Float32Array(N), vz = new Float32Array(N), hx = new Float32Array(N), hy = new Float32Array(N), hz = new Float32Array(N);
  const hl = new Float32Array(N), hw = new Float32Array(N), rr = new Float32Array(N), lam = new Float32Array(N), vcap = new Float32Array(N), tcap = new Float32Array(N), acap = new Float32Array(N), sc = new Float32Array(N), sv = new Float32Array(N), ax0 = new Float32Array(N);
  const ux = new Float32Array(N), uy = new Float32Array(N), uz = new Float32Array(N), nprism = new Int32Array(N);
  // ROLL TO SHEET (hypothesis, 12-19): each member rolls about its heading so its thinnest axis lines up with the local surface normal,
  // so flat bodies lie IN a fin or spine fan instead of across it. roll[i] radians; thinUp[i] = 1 if the body's up extent < its right extent
  const roll = new Float32Array(N), thinUp = new Uint8Array(N), RB = new Float32Array(9), S3 = [0, 0, 0, 0];
  for (let i = 0; i < N; i++) { const p = BODIES[list[i].form].pts; let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; for (let j = 0; j < p.length; j += 3) { if (p[j] < a0) a0 = p[j]; if (p[j] > a1) a1 = p[j]; if (p[j + 1] < b0) b0 = p[j + 1]; if (p[j + 1] > b1) b1 = p[j + 1]; } thinUp[i] = (b1 - b0) <= (a1 - a0) ? 1 : 0; }
  const R0 = Math.max(F.W, F.H, F.D) * 0.75;
  for (let i = 0; i < N; i++) { const it = list[i], b = BODIES[it.form], e = b.el[it.el]; sc[i] = e / u; hl[i] = b.hl * sc[i]; hw[i] = b.hw * sc[i]; rr[i] = Math.sqrt(hl[i] * hw[i]); nprism[i] = it.n;
    lam[i] = P.blind >= 0 ? P.blind : Math.log2(Math.max(1e-3, P.cs * rr[i] / SIG[0]));
    const sz = Math.log(it.n) / Math.log(20); vcap[i] = P.v0 * (1.2 - 0.5 * sz); tcap[i] = P.turn * (1.0 - 0.6 * sz); acap[i] = P.acc * (1.0 - 0.5 * sz);
    // a loose school arriving from one side
    let a, b2, c; do { a = rnd() * 2 - 1; b2 = rnd() * 2 - 1; c = rnd() * 2 - 1; } while (a * a + b2 * b2 + c * c > 1);
    px[i] = F.c[0] + a * R0; py[i] = F.c[1] + b2 * R0 * 0.8; pz[i] = F.c[2] + c * R0 * 0.8; hx[i] = 1; vx[i] = vcap[i] * 0.5; ax0[i] = px[i]; }
  // FLAT BODIES READ A FINE LEVEL (hypothesis): a body flatter than 0.35 (thin extent / wide extent) lies in a sheet when rolled, so it holds level P.flat
  for (let i = 0; i < N; i++) { const p = BODIES[list[i].form].pts; let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; for (let j = 0; j < p.length; j += 3) { if (p[j] < a0) a0 = p[j]; if (p[j] > a1) a1 = p[j]; if (p[j + 1] < b0) b0 = p[j + 1]; if (p[j + 1] > b1) b1 = p[j + 1]; }
    if (P.flat >= 0 && P.roll > 0 && Math.min(b1 - b0, a1 - a0) < 0.35 * Math.max(b1 - b0, a1 - a0)) lam[i] = Math.min(lam[i], P.flat); }
  // anchors: the round(P.slots x N) most elongated members each patrol one thin part (slot[i] = -1 for the rest); anc = current anchor centroid
  const slot = new Int8Array(N).fill(-1), anc = new Float32Array(N * 3), pdir = new Float32Array(N).fill(1);
  if (P.slots > 0 && F.parts && F.parts[0].length) { const ns = Math.min(F.parts[0].length, Math.round(P.slots * N)), ord = Array.from({ length: N }, (_, i) => i).sort((a, b) => hl[b] / hw[b] - hl[a] / hw[a]);
    for (let q = 0; q < ns; q++) { const i = ord[q], pt = F.parts[0][q]; slot[i] = q; anc[i * 3] = pt.c[0]; anc[i * 3 + 1] = pt.c[1]; anc[i * 3 + 2] = pt.c[2]; } }
  const S = [0, 0, 0, 0], S1 = [0, 0, 0, 0], S2 = [0, 0, 0, 0]; let t = 0;
  // vacancy: where the giant's shape is still empty of members. A coarse grid (cells of 2 voxels) holds the shape minus the members'
  // own bulk, both blurred; every member drifts up its slope, so a bare fluke draws the nearest small members in and the rest close up behind.
  // P.wc weights that shape toward the thin parts (solid at the fine scale, faint at the coarse one): the charge principle applied to the pull
  const cw = Math.ceil(F.W / 2) + 1, ch = Math.ceil(F.H / 2) + 1, cd = Math.ceil(F.D / 2) + 1, cn = cw * ch * cd, Mf = new Float32Array(cn), Mt = new Float32Array(cn), Mb = new Float32Array(cn), Rf = new Float32Array(cn), bulk = new Float32Array(N), Tc = [];
  for (let k = 0; k < F.K; k++) { const a = new Float32Array(cn), L = F.lev[2][k]; let s = 0; for (let z = 0; z < cd; z++) for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) { const ii = (Math.min(F.D - 1, z * 2) * F.H + Math.min(F.H - 1, y * 2)) * F.W + Math.min(F.W - 1, x * 2); let v = L[ii] / 255; if (P.wc > 0) v *= 1 + P.wc * Math.max(0, F.lev[0][k][ii] / 255 - v); a[(z * ch + y) * cw + x] = v; s += v; } a.sum = s; Tc.push(a); }
  { let s = 0; for (let i = 0; i < N; i++) { bulk[i] = hl[i] * hw[i] * hw[i]; s += bulk[i]; } for (let i = 0; i < N; i++) bulk[i] /= s; }
  function dep(x, y, z, w) { x = x / 2; y = y / 2; z = z / 2; x = x < 0 ? 0 : x > cw - 1.001 ? cw - 1.001 : x; y = y < 0 ? 0 : y > ch - 1.001 ? ch - 1.001 : y; z = z < 0 ? 0 : z > cd - 1.001 ? cd - 1.001 : z; const x0 = x | 0, y0 = y | 0, z0 = z | 0, fx = x - x0, fy = y - y0, fz = z - z0, i = (z0 * ch + y0) * cw + x0;
    Mf[i] += w * (1 - fx) * (1 - fy) * (1 - fz); Mf[i + 1] += w * fx * (1 - fy) * (1 - fz); Mf[i + cw] += w * (1 - fx) * fy * (1 - fz); Mf[i + cw + 1] += w * fx * fy * (1 - fz); const j = i + cw * ch; Mf[j] += w * (1 - fx) * (1 - fy) * fz; Mf[j + 1] += w * fx * (1 - fy) * fz; Mf[j + cw] += w * (1 - fx) * fy * fz; Mf[j + cw + 1] += w * fx * fy * fz; }
  const VG = [0, 0, 0];
  function vacGrad(x, y, z) { x = x / 2; y = y / 2; z = z / 2; x = x < 0 ? 0 : x > cw - 1.001 ? cw - 1.001 : x; y = y < 0 ? 0 : y > ch - 1.001 ? ch - 1.001 : y; z = z < 0 ? 0 : z > cd - 1.001 ? cd - 1.001 : z; const x0 = x | 0, y0 = y | 0, z0 = z | 0, fx = x - x0, fy = y - y0, fz = z - z0, i = (z0 * ch + y0) * cw + x0, sy = cw, sz = cw * ch, a = Rf;
    const a000 = a[i], a100 = a[i + 1], a010 = a[i + sy], a110 = a[i + sy + 1], a001 = a[i + sz], a101 = a[i + sz + 1], a011 = a[i + sz + sy], a111 = a[i + sz + sy + 1], c00 = a000 + (a100 - a000) * fx, c10 = a010 + (a110 - a010) * fx, c01 = a001 + (a101 - a001) * fx, c11 = a011 + (a111 - a011) * fx, c0 = c00 + (c10 - c00) * fy, c1 = c01 + (c11 - c01) * fy;
    VG[0] = (((a100 - a000) * (1 - fy) + (a110 - a010) * fy) * (1 - fz) + ((a101 - a001) * (1 - fy) + (a111 - a011) * fy) * fz) / 2; VG[1] = ((c10 - c00) * (1 - fz) + (c11 - c01) * fz) / 2; VG[2] = (c1 - c0) / 2; }
  function vacancy(k) { Mf.fill(0); const T = Tc[k]; for (let i = 0; i < N; i++) { const w = bulk[i] * T.sum / 3, o = hl[i] * 0.55; dep(px[i], py[i], pz[i], w); dep(px[i] + hx[i] * o, py[i] + hy[i] * o, pz[i] + hz[i] * o, w); dep(px[i] - hx[i] * o, py[i] - hy[i] * o, pz[i] - hz[i] * o, w); }
    const b = blur3(Mf, cd, ch, cw, 1.5, Mt, Mb); for (let i = 0; i < cn; i++) Rf[i] = T[i] - b[i]; }

  const far = new Uint8Array(N);
  // CONVEYOR (2026-12-25): each member keeps a direction along the medial line (alternating at the start) and streams that way
  // over the surface until it is within cend of an end, then turns back, so members travel the whole body instead of looping
  // where the side-axis stream carries them. conv blends it with the side-axis stream (0 = as before, 1 = conveyor only).
  const cdir = new Int8Array(N); for (let i = 0; i < N; i++) cdir[i] = i % 2 ? -1 : 1;
  function step() { if (P.vac > 0 && t % 4 === 0) vacancy(Math.round((t % P.cycle) / P.cycle * F.K) % F.K);
    const ph = (t % P.cycle) / P.cycle * F.K, dph = F.K / P.cycle, pa = P.pa0 + t * P.prec, tn = 1 / Math.hypot(1, P.tilt), ay = P.style === 1 ? Math.cos(pa) * tn : 0, az = P.style === 1 ? Math.sin(pa) * tn : 0, axl = P.style === 1 ? P.tilt * tn : 1;
    for (let i = 0; i < N; i++) { const x = px[i], y = py[i], z = pz[i]; let dx = 0, dy = 0, dz = 0;
      let li = lam[i]; if (P.tfine > 0 && F.thinF) { const a = F.thinF[Math.round(ph) % F.K], xi = Math.max(0, Math.min(F.W - 1, Math.round(x))), yi = Math.max(0, Math.min(F.H - 1, Math.round(y))), zi = Math.max(0, Math.min(F.D - 1, Math.round(z))); li *= 1 - P.tfine * a[(zi * F.H + yi) * F.W + xi] / 255; }
      F.sample(li, ph, x, y, z, S); F.sample(li, ph + dph, x, y, z, S1);
      let g2 = S[1] * S[1] + S[2] * S[2] + S[3] * S[3]; far[i] = 0;
      if (S[0] < 0.02 && g2 < 1e-5) { // beyond its own field: follow the coarsest one, then the body's centre
        F.sample(SIG.length - 1, ph, x, y, z, S2); const q2 = S2[1] * S2[1] + S2[2] * S2[2] + S2[3] * S2[3]; far[i] = 1; let ex, ey, ez;
        if (S2[0] > 0.004 && q2 > 1e-7) { const q = Math.sqrt(q2); ex = S2[1] / q; ey = S2[2] / q; ez = S2[3] / q; } else { ex = F.c[0] - x; ey = F.c[1] - y; ez = F.c[2] - z; const q = Math.hypot(ex, ey, ez) || 1; ex /= q; ey /= q; ez /= q; }
        dx = ex * vcap[i]; dy = ey * vcap[i]; dz = ez * vcap[i];
      } else { // hold the level set of its own field as the giant moves, and stream along the body
        let th = P.theta; if (P.rel > 0) { const l0 = Math.max(0, Math.min(SIG.length - 1, Math.round(lam[i]))); th *= Math.max(P.rel, F.localMax(l0, Math.round(ph) % F.K, x, y, z)); }
        const err = th - S[0]; let f = (-(S1[0] - S[0]) + P.hold * (err > 0 ? err : err * P.hin)) / (g2 + P.eps); const g = Math.sqrt(g2) || 1e-9; let nx = S[1] * f, ny = S[2] * f, nz = S[3] * f; const nm = Math.hypot(nx, ny, nz), cap = vcap[i];
        if (nm > cap) { nx *= cap / nm; ny *= cap / nm; nz *= cap / nm; }
        // stream: tangent = (inward normal) x axis. style 1 = lengthwise loops about a slowly turning side axis; style 0 = roll about the long axis
        F.sample(Math.min(SIG.length - 1, lam[i] + P.sl), ph, x, y, z, S2); const q = Math.hypot(S2[1], S2[2], S2[3]); let tx = 0, ty = 0, tz = 0;
        if (q > 1e-4) { const gx = S2[1] / q, gy = S2[2] / q, gz = S2[3] / q; tx = gy * az - gz * ay; ty = gz * axl - gx * az; tz = gx * ay - gy * axl;
          if (P.tfull > 0) { const tl = Math.hypot(tx, ty, tz), k = Math.min(1, tl / P.tfull) / (tl || 1); tx *= k; ty *= k; tz *= k; } }
        if (P.conv > 0 && q > 1e-4) { const M = F.med[Math.round(ph) % F.K], xi = Math.max(0, Math.min(F.W - 1, Math.round(x))), at = P.cmass ? M.cm[xi] : Math.max(0, Math.min(1, (x - M.x0) / Math.max(1, M.x1 - M.x0)));
          if (at > 1 - P.cend) cdir[i] = -1; else if (at < P.cend) cdir[i] = 1;
          const gx = S2[1] / q, gy = S2[2] / q, gz = S2[3] / q, mx = M.t[xi * 3], my = M.t[xi * 3 + 1], mz = M.t[xi * 3 + 2], dn = mx * gx + my * gy + mz * gz;
          let cx = (mx - dn * gx) * cdir[i], cy = (my - dn * gy) * cdir[i], cz = (mz - dn * gz) * cdir[i]; const cl = Math.hypot(cx, cy, cz) || 1;
          tx = tx * (1 - P.conv) + P.conv * cx / cl; ty = ty * (1 - P.conv) + P.conv * cy / cl; tz = tz * (1 - P.conv) + P.conv * cz / cl; }
        const on = Math.min(1, S[0] / 0.1) * Math.min(1, q / 0.004), cv = P.circ * vcap[i] * on; dx = nx + tx * cv; dy = ny + ty * cv; dz = nz + tz * cv; }
      if (slot[i] >= 0) { const PS = F.parts[Math.round(ph) % F.K]; let best = null, bd = 1e9; for (const pt of PS) { const d = (pt.c[0] - anc[i * 3]) ** 2 + (pt.c[1] - anc[i * 3 + 1]) ** 2 + (pt.c[2] - anc[i * 3 + 2]) ** 2; if (d < bd) { bd = d; best = pt; } }
        if (best) { anc[i * 3] = best.c[0]; anc[i * 3 + 1] = best.c[1]; anc[i * 3 + 2] = best.c[2]; const a = best.a, rx = x - best.c[0], ry = y - best.c[1], rz = z - best.c[2], pr = rx * a[0] + ry * a[1] + rz * a[2], Lr = Math.max(0, best.L - hl[i] * P.sinset);
          let sg = pdir[i]; if (pr > Lr) sg = -1; else if (pr < -Lr) sg = 1; pdir[i] = sg; const qx = best.c[0] + a[0] * Math.max(-Lr, Math.min(Lr, pr)) - x, qy = best.c[1] + a[1] * Math.max(-Lr, Math.min(Lr, pr)) - y, qz = best.c[2] + a[2] * Math.max(-Lr, Math.min(Lr, pr)) - z;
          const ql = Math.hypot(qx, qy, qz), pull = Math.min(vcap[i], ql * P.spull) / (ql || 1); dx = qx * pull + a[0] * sg * vcap[i] * P.spat; dy = qy * pull + a[1] * sg * vcap[i] * P.spat; dz = qz * pull + a[2] * sg * vcap[i] * P.spat; } }
      // room: bodies keep room by size (long along their heading), and the smaller gives way
      let ex = 0, ey = 0, ez = 0, mvx = 0, mvy = 0, mvz = 0, mw = 0;
      for (let j = 0; j < N; j++) { if (j === i) continue; const ox = x - px[j], oy = y - py[j], oz = z - pz[j], reach = (hl[i] + hl[j]) * P.rho * 1.6; if (ox > reach || ox < -reach || oy > reach || oy < -reach || oz > reach || oz < -reach) continue;
        const d = Math.hypot(ox, oy, oz) || 1e-6, ix = ox / d, iy = oy / d, iz = oz / d, ci = ix * hx[i] + iy * hy[i] + iz * hz[i], cj = ix * hx[j] + iy * hy[j] + iz * hz[j];
        const ri = Math.sqrt(ci * ci * hl[i] * hl[i] + (1 - ci * ci) * hw[i] * hw[i]), rj = Math.sqrt(cj * cj * hl[j] * hl[j] + (1 - cj * cj) * hw[j] * hw[j]), room = P.rho * (ri + rj);
        if (d < room * 1.6) { const w = rr[j] * rr[j]; mvx += vx[j] * w; mvy += vy[j] * w; mvz += vz[j] * w; mw += w; }
        if (d >= room) continue; const share = rr[j] * rr[j] / (rr[i] * rr[i] + rr[j] * rr[j]), push = P.press * (room - d) * 2 * share; ex += ix * push; ey += iy * push; ez += iz * push; }
      const em = Math.hypot(ex, ey, ez), ecap = vcap[i] * 1.5; if (em > ecap) { ex *= ecap / em; ey *= ecap / em; ez *= ecap / em; }
      dx += ex; dy += ey; dz += ez; if (mw > 0) { dx += P.visc * (mvx / mw - dx); dy += P.visc * (mvy / mw - dy); dz += P.visc * (mvz / mw - dz); }
      if (P.vac > 0 && slot[i] < 0) { vacGrad(x, y, z); const q = Math.hypot(VG[0], VG[1], VG[2]); if (q > 1e-6) { const k = P.vac * vcap[i] * Math.min(1, q / 0.03) / q; dx += VG[0] * k; dy += VG[1] * k; dz += VG[2] * k; } }
      ux[i] = dx; uy[i] = dy; uz[i] = dz; }
    for (let i = 0; i < N; i++) { // acceleration, turning and speed limits by size
      let ax = ux[i] - vx[i], ay2 = uy[i] - vy[i], az2 = uz[i] - vz[i]; const am = Math.hypot(ax, ay2, az2); if (am > acap[i]) { ax *= acap[i] / am; ay2 *= acap[i] / am; az2 *= acap[i] / am; }
      let nx = vx[i] + ax, ny = vy[i] + ay2, nz = vz[i] + az2, sp = Math.hypot(nx, ny, nz);
      if (sp > 1e-4) { let dxn = nx / sp, dyn = ny / sp, dzn = nz / sp; const c = Math.max(-1, Math.min(1, dxn * hx[i] + dyn * hy[i] + dzn * hz[i])), ang = Math.acos(c);
        if (ang > tcap[i]) { // turn only as far as the cap allows, and slow down in the turn
          let qx = dxn - c * hx[i], qy = dyn - c * hy[i], qz = dzn - c * hz[i], ql = Math.hypot(qx, qy, qz); if (ql < 1e-4) { qx = -hy[i]; qy = hx[i]; qz = 0; ql = Math.hypot(qx, qy); if (ql < 1e-4) { qx = 1; qy = 0; ql = 1; } }
          const co = Math.cos(tcap[i]), si = Math.sin(tcap[i]) / ql; dxn = hx[i] * co + qx * si; dyn = hy[i] * co + qy * si; dzn = hz[i] * co + qz * si; const nl = Math.hypot(dxn, dyn, dzn) || 1; dxn /= nl; dyn /= nl; dzn /= nl; sp *= Math.max(0.3, Math.cos(Math.min(1.4, ang - tcap[i]))); }
        if (sp > vcap[i]) sp = vcap[i]; hx[i] = dxn; hy[i] = dyn; hz[i] = dzn; nx = dxn * sp; ny = dyn * sp; nz = dzn * sp; }
      if (P.roll > 0) { F.sample(P.rlev >= 0 ? P.rlev : Math.min(SIG.length - 1, lam[i] + P.sl), ph, px[i], py[i], pz[i], S3); let gx = S3[1], gy = S3[2], gz = S3[3]; const gh = gx * hx[i] + gy * hy[i] + gz * hz[i]; gx -= gh * hx[i]; gy -= gh * hy[i]; gz -= gh * hz[i]; const gl = Math.hypot(gx, gy, gz);
        if (gl > 2e-3) { gx /= gl; gy /= gl; gz /= gl; basisOf(hx[i], hy[i], hz[i], RB, 0); const nr = gx * RB[0] + gy * RB[1] + gz * RB[2], nu = gx * RB[3] + gy * RB[4] + gz * RB[5];
          const tgt = thinUp[i] ? Math.atan2(-nr, nu) : Math.atan2(nu, nr); let d = tgt - roll[i]; d -= Math.PI * Math.round(d / Math.PI); const cap = P.roll * tcap[i]; roll[i] += d > cap ? cap : d < -cap ? -cap : d; } }
      sv[i] = sp; vx[i] = nx; vy[i] = ny; vz[i] = nz; px[i] += nx; py[i] += ny; pz[i] += nz; }
    t++; }
  return { N, P, m, u, list, cdir, vac: { Rf, cw, ch, cd }, px, py, pz, vx, vy, vz, hx, hy, hz, hl, hw, rr, lam, sc, sv, vcap, tcap, far, nprism, roll, slot, step, time: () => t, setTime: (v) => { t = v; }, phase: () => (t % P.cycle) / P.cycle * F.K }; }

// world offsets of a member's skin points in grid units: local z = heading, local y = up, local x = right
function basisOf(hx, hy, hz, out, roll) { let rx = -hy, ry = hx, rz = 0; let l = Math.hypot(rx, ry, rz); if (l < 1e-4) { rx = 1; ry = 0; rz = 0; l = 1; } rx /= l; ry /= l; rz /= l;      // right = up(0,0,1) x heading
  const upx = hy * rz - hz * ry, upy = hz * rx - hx * rz, upz = hx * ry - hy * rx; if (roll) { const c = Math.cos(roll), si = Math.sin(roll); out[0] = c * rx + si * upx; out[1] = c * ry + si * upy; out[2] = c * rz + si * upz; out[3] = -si * rx + c * upx; out[4] = -si * ry + c * upy; out[5] = -si * rz + c * upz; out[6] = hx; out[7] = hy; out[8] = hz; return out; }
  out[0] = rx; out[1] = ry; out[2] = rz; out[3] = upx; out[4] = upy; out[5] = upz; out[6] = hx; out[7] = hy; out[8] = hz; return out; }

if (typeof module !== 'undefined') module.exports = { mulberry, SIG, makeField, makeBodies, compose, makeSchool, basisOf, DEF, COUNTS, unpackOcc };
