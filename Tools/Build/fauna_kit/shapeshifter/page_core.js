/* ---------- shared: data, genome -> mesh, the turning line, tanks */
const $ = (id) => document.getElementById(id);
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
function b64bytes(s) { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u.buffer; }
function f16(b64) {
  const h = new Uint16Array(b64bytes(b64)), out = new Float32Array(h.length);
  for (let i = 0; i < h.length; i++) { const x = h[i], e = (x >> 10) & 31, m = x & 1023, sg = x & 32768 ? -1 : 1;
    out[i] = e === 0 ? sg * m * 5.960464477539063e-8 : e === 31 ? (m ? NaN : sg * Infinity) : sg * Math.pow(2, e - 15) * (1 + m / 1024); }
  return out;
}
const NS = SS.ns, NC = SS.nc, RINGS = SS.rings, SIDES = SS.sides, DIM = SS.dim, ROLL_W = SS.roll_w, WIDTH_W = SS.width_w, U_W = SS.u_w, TRUNK = SS.trunk, PARENT = SS.parent;
const F = SS.forms, GM = f16(SS.genomes), D_STATE = SS.state.D, MATCH_MIN = SS.state.match_min;
const gen = (i) => GM.subarray(i * DIM, (i + 1) * DIM);
const formIdx = (name) => F.findIndex((f) => f.name === name);
const SMALL = F.map((f, i) => (f.kind === 'small' ? i : -1)).filter((i) => i >= 0);
const BYCOUNT = {}; SMALL.forEach((i) => (BYCOUNT[F[i].count] = BYCOUNT[F[i].count] || []).push(i));
const OT = 0, OU = NC * 3, OO = OU + NS, OW = OO + NS * (NC - 1) * 3, OR = OW + NS * NC, OL = OR + NS * NC;

/* genome -> mesh: the same sweep as genome.py (copied from the mesh genomes page) */
function bspline(nc, no) {
  const k = 3, kn = []; for (let i = 0; i < k; i++) kn.push(0); for (let i = 0; i <= nc - k; i++) kn.push(i / (nc - k)); for (let i = 0; i < k; i++) kn.push(1);
  const N_ = (i, p, x) => { if (p === 0) return kn[i] <= x && x < kn[i + 1] ? 1 : 0;
    const a = kn[i + p] > kn[i] ? (x - kn[i]) / (kn[i + p] - kn[i]) : 0, b = kn[i + p + 1] > kn[i + 1] ? (kn[i + p + 1] - x) / (kn[i + p + 1] - kn[i + 1]) : 0;
    return a * N_(i, p - 1, x) + b * N_(i + 1, p - 1, x); };
  const B = []; for (let r = 0; r < no; r++) { let u = r / (no - 1); if (r === no - 1) u -= 1e-9; const row = []; for (let c = 0; c < nc; c++) row.push(N_(c, k, u)); B.push(row); }
  return B;
}
const BM = bspline(NC, RINGS);
const NV = RINGS * SIDES.reduce((a, b) => a + b, 0);
const VBASE = (() => { const o = []; let b = 0; for (let s = 0; s < NS; s++) { o.push(b); b += RINGS * SIDES[s]; } return o; })();
function trisFor(ringStep) {      /* triangles over every ringStep-th ring (1: the whole template) */
  const T = []; for (let s = 0; s < NS; s++) { const k = SIDES[s], base = VBASE[s];
    for (let j = 0; j + ringStep < RINGS; j += ringStep) for (let c = 0; c < (k > 2 ? k : 1); c++) { const a0 = base + j * k + c, a1 = base + j * k + (c + 1) % k, b0 = base + (j + ringStep) * k + c, b1 = base + (j + ringStep) * k + (c + 1) % k; T.push(a0, a1, b1, a0, b1, b0); } }
  return T; }
const TRI = trisFor(1);
function centreOf(ctrl, r) { const p = [0, 0, 0]; for (let c = 0; c < NC; c++) { const b = BM[r][c]; if (!b) continue; p[0] += b * ctrl[c * 3]; p[1] += b * ctrl[c * 3 + 1]; p[2] += b * ctrl[c * 3 + 2]; } return p; }
function alongOf(ctrl, u) { const x = Math.max(0, Math.min(1, u)) * (RINGS - 1), i0 = Math.min(RINGS - 2, Math.floor(x)), f = x - i0, a = centreOf(ctrl, i0), b = centreOf(ctrl, i0 + 1); return [a[0] * (1 - f) + b[0] * f, a[1] * (1 - f) + b[1] * f, a[2] * (1 - f) + b[2] * f]; }
function body(x) {
  let i = 0; const take = (n) => { const a = x.subarray(i, i + n); i += n; return a; };
  const trunk = take(NC * 3), u = take(NS), off = take(NS * (NC - 1) * 3), width = take(NS * NC), roll = take(NS * NC), L = Math.exp(x[i] / 0.3);
  const ctrl = new Float32Array(NS * NC * 3); ctrl.set(trunk, TRUNK * NC * 3);
  const place = (s) => { const par = ctrl.subarray(PARENT[s] * NC * 3, (PARENT[s] + 1) * NC * 3), a = alongOf(par, u[s] / U_W), o = s * NC * 3;
    ctrl[o] = a[0]; ctrl[o + 1] = a[1]; ctrl[o + 2] = a[2];
    for (let c = 1; c < NC; c++) for (let d = 0; d < 3; d++) ctrl[o + c * 3 + d] = a[d] + off[(s * (NC - 1) + c - 1) * 3 + d]; };
  for (let s = 0; s < NS; s++) if (PARENT[s] === TRUNK) place(s);
  for (let s = 0; s < NS; s++) if (PARENT[s] >= 0 && PARENT[s] !== TRUNK) place(s);
  return { ctrl, width, roll, L };
}
const vnorm = (v) => Math.hypot(v[0], v[1], v[2]) || 1e-9;
const vcross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
function meshOf(x, out) {         /* normalized vertices (the body's own frame, length 1) */
  const g = body(x), V = out || new Float32Array(NV * 3); let vi = 0;
  for (let s = 0; s < NS; s++) {
    const P = [], Wd = [], A = [];
    for (let r = 0; r < RINGS; r++) { const p = [0, 0, 0]; let w = 0, a = 0;
      for (let c = 0; c < NC; c++) { const b = BM[r][c]; if (!b) continue; const o = (s * NC + c) * 3; p[0] += b * g.ctrl[o]; p[1] += b * g.ctrl[o + 1]; p[2] += b * g.ctrl[o + 2];
        w += b * Math.max(1e-4, g.width[s * NC + c] / WIDTH_W); a += b * g.roll[s * NC + c] / ROLL_W; }
      P.push(p); Wd.push(w); A.push(a); }
    const T = P.map((p, r) => { const a = P[Math.max(0, r - 1)], b = P[Math.min(RINGS - 1, r + 1)], d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = vnorm(d); return [d[0] / l, d[1] / l, d[2] / l]; });
    let ref = Math.abs(T[0][1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], n = vcross(ref, T[0]); let l = vnorm(n); n = [n[0] / l, n[1] / l, n[2] / l];
    const k = SIDES[s];
    for (let r = 0; r < RINGS; r++) {
      if (r > 0) { const t = T[r], dt = n[0] * t[0] + n[1] * t[1] + n[2] * t[2]; n = [n[0] - dt * t[0], n[1] - dt * t[1], n[2] - dt * t[2]]; l = vnorm(n); n = [n[0] / l, n[1] / l, n[2] / l]; }
      const n2 = vcross(T[r], n);
      for (let c = 0; c < k; c++) { const ang = A[r] + c * 2 * Math.PI / k, co = Math.cos(ang), si = Math.sin(ang);
        for (let d = 0; d < 3; d++) V[vi++] = P[r][d] + Wd[r] * (co * n[d] + si * n2[d]); }
    }
  }
  return V;
}

/* the turning line (shapeshifter.shift): every strand is its segments; a segment's length changes evenly and its
   direction turns the short way round. Everything else goes straight. */
const SEG = [0, 0, 0];
function turnSeg(ax, ay, az, bx, by, bz, t) {
  const l0 = Math.hypot(ax, ay, az), l1 = Math.hypot(bx, by, bz);
  let px, py, pz, qx, qy, qz;
  if (l0 > 1e-9) { px = ax / l0; py = ay / l0; pz = az / l0; } else if (l1 > 1e-9) { px = bx / l1; py = by / l1; pz = bz / l1; } else { px = 0; py = 0; pz = 1; }
  if (l1 > 1e-9) { qx = bx / l1; qy = by / l1; qz = bz / l1; } else { qx = px; qy = py; qz = pz; }
  const c = Math.max(-1, Math.min(1, px * qx + py * qy + pz * qz)), th = Math.acos(c), len = (1 - t) * l0 + t * l1; let x, y, z;
  if (th < 1e-4) { x = px; y = py; z = pz; }
  else if (th > Math.PI - 1e-3) { const rx = Math.abs(py) > 0.9 ? 1 : 0, ry = Math.abs(py) > 0.9 ? 0 : 1;      /* opposite: a half turn about a fixed side */
    let ux = py * 0 - pz * ry, uy = pz * rx - px * 0, uz = px * ry - py * rx; const ul = Math.max(Math.hypot(ux, uy, uz), 1e-12); ux /= ul; uy /= ul; uz /= ul;
    const co = Math.cos(t * Math.PI), si = Math.sin(t * Math.PI);
    x = px * co + (uy * pz - uz * py) * si; y = py * co + (uz * px - ux * pz) * si; z = pz * co + (ux * py - uy * px) * si; }
  else { const s = Math.max(Math.sin(th), 1e-9), w0 = Math.sin((1 - t) * th) / s, w1 = Math.sin(t * th) / s; x = w0 * px + w1 * qx; y = w0 * py + w1 * qy; z = w0 * pz + w1 * qz; }
  SEG[0] = x * len; SEG[1] = y * len; SEG[2] = z * len;
}
function shiftVec(xa, xb, t, out) {
  for (let i = OU; i < OO; i++) out[i] = (1 - t) * xa[i] + t * xb[i];
  for (let i = OW; i < DIM; i++) out[i] = (1 - t) * xa[i] + t * xb[i];
  for (let d = 0; d < 3; d++) out[OT + d] = (1 - t) * xa[OT + d] + t * xb[OT + d];
  for (let c = 1; c < NC; c++) { const o = OT + c * 3;
    turnSeg(xa[o] - xa[o - 3], xa[o + 1] - xa[o - 2], xa[o + 2] - xa[o - 1], xb[o] - xb[o - 3], xb[o + 1] - xb[o - 2], xb[o + 2] - xb[o - 1], t);
    out[o] = out[o - 3] + SEG[0]; out[o + 1] = out[o - 2] + SEG[1]; out[o + 2] = out[o - 1] + SEG[2]; }
  for (let s = 0; s < NS; s++) { const b = OO + s * (NC - 1) * 3;
    for (let c = 0; c < NC - 1; c++) { const o = b + c * 3;
      if (c === 0) turnSeg(xa[o], xa[o + 1], xa[o + 2], xb[o], xb[o + 1], xb[o + 2], t);
      else turnSeg(xa[o] - xa[o - 3], xa[o + 1] - xa[o - 2], xa[o + 2] - xa[o - 1], xb[o] - xb[o - 3], xb[o + 1] - xb[o - 2], xb[o + 2] - xb[o - 1], t);
      out[o] = (c ? out[o - 3] : 0) + SEG[0]; out[o + 1] = (c ? out[o - 2] : 0) + SEG[1]; out[o + 2] = (c ? out[o - 1] : 0) + SEG[2]; } }
  return out;
}
const gdist = (x, j) => { let d = 0; const o = j * DIM; for (let k = 0; k < DIM; k++) { const e = x[k] - GM[o + k]; d += e * e; } return Math.sqrt(d); };
const scaleOf = (i) => F[i].ws * Math.exp(GM[i * DIM + OL] / 0.3);          /* a form's skin: world = ws * centre + scaleOf * V */
const centreW = (i) => F[i].centre.map((v) => v * F[i].ws);
const VCACHE = {};
const formV = (i) => VCACHE[i] || (VCACHE[i] = meshOf(gen(i)));
const ease = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
function shimmer(V, T, amp) {      /* a bulge runs down every strand: the skin never rests (bonkers on purpose). In place. */
  if (!amp) return;
  for (let s = 0; s < NS; s++) { const k = SIDES[s], base = VBASE[s];
    for (let r = 0; r < RINGS; r++) { const f = 1 + amp * Math.sin(2 * Math.PI * (r / RINGS * 2 - T * 0.7) + s * 1.7), o = (base + r * k) * 3; let cx = 0, cy = 0, cz = 0;
      for (let c = 0; c < k; c++) { cx += V[o + c * 3] / k; cy += V[o + c * 3 + 1] / k; cz += V[o + c * 3 + 2] / k; }
      for (let c = 0; c < k; c++) { V[o + c * 3] = cx + (V[o + c * 3] - cx) * f; V[o + c * 3 + 1] = cy + (V[o + c * 3 + 1] - cy) * f; V[o + c * 3 + 2] = cz + (V[o + c * 3 + 2] - cz) * f; } } }
}
function hungarian(cost, n) {      /* rows to columns at least total cost (n x n, row-major) */
  const u = new Float64Array(n + 1), v = new Float64Array(n + 1), p = new Int32Array(n + 1), way = new Int32Array(n + 1);
  for (let i = 1; i <= n; i++) { p[0] = i; let j0 = 0; const minv = new Float64Array(n + 1).fill(Infinity), used = new Uint8Array(n + 1);
    do { used[j0] = 1; const i0 = p[j0]; let delta = Infinity, j1 = 0;
      for (let j = 1; j <= n; j++) if (!used[j]) { const cur = cost[(i0 - 1) * n + j - 1] - u[i0] - v[j]; if (cur < minv[j]) { minv[j] = cur; way[j] = j0; } if (minv[j] < delta) { delta = minv[j]; j1 = j; } }
      for (let j = 0; j <= n; j++) if (used[j]) { u[p[j]] += delta; v[j] -= delta; } else minv[j] -= delta;
      j0 = j1; } while (p[j0] !== 0);
    do { const j1 = way[j0]; p[j0] = p[j1]; j0 = j1; } while (j0); }
  const row = new Int32Array(n); for (let j = 1; j <= n; j++) row[p[j] - 1] = j - 1; return row;
}

/* ---------- a tank: one renderer, an orbit camera */
function makeTank(el, zin, zout, dist) {
  const R = new THREE.WebGLRenderer({ antialias: true, alpha: true }); R.setPixelRatio(Math.min(2, devicePixelRatio || 1)); el.appendChild(R.domElement);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, 4 / 3, 0.1, 20000);
  scene.add(new THREE.HemisphereLight(0x9fdcff, 0x0a1020, 0.85));
  const kl = new THREE.DirectionalLight(0xffffff, 0.9); kl.position.set(3, 5, 4); scene.add(kl);
  const rl = new THREE.DirectionalLight(0xb48cff, 0.6); rl.position.set(-4, -1, -5); scene.add(rl);
  const view = { yaw: 0.9, pitch: 0.3, dist, fit: dist, zk: 1, at: [0, 0, 0], drag: null, moved: 0, seen: true, onClick: null };
  el.addEventListener('pointerdown', (e) => { if (e.target.closest('button')) return; view.drag = [e.clientX, e.clientY, view.yaw, view.pitch]; view.moved = 0; el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', (e) => { if (!view.drag) return; const dx = e.clientX - view.drag[0], dy = e.clientY - view.drag[1]; view.moved = Math.max(view.moved, Math.abs(dx) + Math.abs(dy));
    view.yaw = view.drag[2] - dx * 0.01; view.pitch = Math.max(-1.45, Math.min(1.45, view.drag[3] + dy * 0.01)); });
  el.addEventListener('pointerup', (e) => { const was = view.drag; view.drag = null; if (was && view.moved < 6 && view.onClick) { const r = el.getBoundingClientRect(); view.onClick((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height * 2 - 1)); } });
  el.addEventListener('wheel', (e) => { if (!e.ctrlKey && !e.shiftKey) return; e.preventDefault(); view.zk *= e.deltaY > 0 ? 1.12 : 0.89; }, { passive: false });
  el.addEventListener('keydown', (e) => { if (e.key === 'ArrowLeft') view.yaw += 0.12; else if (e.key === 'ArrowRight') view.yaw -= 0.12; else if (e.key === 'ArrowUp') view.pitch = Math.min(1.45, view.pitch + 0.1); else if (e.key === 'ArrowDown') view.pitch = Math.max(-1.45, view.pitch - 0.1); else if (e.key === '+' || e.key === '=') view.zk *= 0.85; else if (e.key === '-') view.zk *= 1.18; else return; e.preventDefault(); });
  $(zin).addEventListener('click', () => (view.zk *= 0.8)); $(zout).addEventListener('click', () => (view.zk *= 1.25));
  if ('IntersectionObserver' in window) new IntersectionObserver((es) => (view.seen = es[0].isIntersecting)).observe(el);
  function render() {
    const w = el.clientWidth, h = el.clientHeight; if (!w || !h) return;
    if (R.domElement.width !== Math.round(w * R.getPixelRatio()) || R.domElement.height !== Math.round(h * R.getPixelRatio())) { R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
    view.dist += (view.fit * view.zk - view.dist) * (reduce ? 1 : 0.12);
    const cp = Math.cos(view.pitch); cam.position.set(view.at[0] + view.dist * cp * Math.sin(view.yaw), view.at[1] + view.dist * Math.sin(view.pitch), view.at[2] + view.dist * cp * Math.cos(view.yaw));
    cam.lookAt(view.at[0], view.at[1], view.at[2]); R.render(scene, cam);
  }
  return { R, scene, cam, view, render, el };
}
function skinMesh(ringStep) {      /* a skin: the genome template as one mesh, coloured along every strand */
  const geo = new THREE.BufferGeometry(), pos = new Float32Array(NV * 3), col = new Float32Array(NV * 3);
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setIndex(ringStep > 1 ? trisFor(ringStep) : TRI);
  const c0 = new THREE.Color(0xc9a2ff), c1 = new THREE.Color(0x5fe3ff), c2 = new THREE.Color(0xff9ad1); let vi = 0;
  for (let s = 0; s < NS; s++) for (let r = 0; r < RINGS; r++) for (let c = 0; c < SIDES[s]; c++) { const u = r / (RINGS - 1), cc = c0.clone().lerp(s % 2 ? c1 : c2, u * 0.85); col[vi++] = cc.r; col[vi++] = cc.g; col[vi++] = cc.b; }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.25, metalness: 0.35, side: THREE.DoubleSide, emissive: 0x2a1250, emissiveIntensity: 0.9, transparent: true, opacity: 0.95, flatShading: true });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; return { mesh, geo, pos, mat };
}
function wireOf(i) {               /* the designed body of form i as glowing wire: what a shapeshifter converts into */
  const b = F[i].body, P = [], SW6 = [], hz = b.sway_hz || 0.5;
  const add = (verts, edges, sway) => { for (const e of edges) for (const k of e) { const v = verts[k]; P.push(v[0], v[1], v[2]); const s = sway ? sway[k] : null; for (let c = 0; c < 6; c++) SW6.push(s ? s[c] : 0); } };
  if (b.limbs && b.limbs.length) { const W = WIRE.build(b); W.limbs.forEach((t) => add(t.verts, t.edges, t.sway)); W.membranes.forEach((m) => add(m.verts, m.edges, m.sway)); }
  (b.meshes || []).forEach((m) => { const V = new Float32Array(b64bytes(m.v)), E = new Uint32Array(b64bytes(m.e)); for (let k = 0; k < E.length; k++) { P.push(V[E[k] * 3], V[E[k] * 3 + 1], V[E[k] * 3 + 2]); for (let c = 0; c < 6; c++) SW6.push(0); } });
  const base = new Float32Array(P), pos = new Float32Array(P), geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.LineBasicMaterial({ color: 0x7fe9ff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
  const line = new THREE.LineSegments(geo, mat); line.frustumCulled = false; line.scale.setScalar(F[i].ws);
  const sway = new Float32Array(SW6), moving = sway.some((v) => v !== 0);
  return { line, mat, verts: base.length / 3, step(T) { if (!moving || reduce) return; const a = 2 * Math.PI * hz * T, si = Math.sin(a), co = Math.cos(a); for (let k = 0, n = base.length / 3; k < n; k++) for (let c = 0; c < 3; c++) pos[k * 3 + c] = base[k * 3 + c] + sway[k * 6 + c] * si + sway[k * 6 + 3 + c] * co; geo.attributes.position.needsUpdate = true; } };
}
const BOX = new THREE.BoxGeometry(1, 1, 1), OCTA = new THREE.OctahedronGeometry(1, 0);
const prismMat = () => new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.2, metalness: 0.1, emissive: 0x24506a, emissiveIntensity: 0.8, flatShading: true });
const crystalMat = () => new THREE.MeshStandardMaterial({ color: 0xe8d4ff, emissive: 0xb48cff, emissiveIntensity: 0.9, roughness: 0.1, metalness: 0.2, flatShading: true });
const COL_HEALTH = new THREE.Color(0xdff6ff), COL_DANGER = new THREE.Color(0xff7a8a);
