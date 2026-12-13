/* The colony viewer of the fauna ladder page. build.js inlines this file into page.html's main script at COLONY_JS,
   so it shares that script's scope (THREE, LD, CD, st, colony, paint, emitShard ...). */
/* ---------- colonies: one geometry a part, one instance a member, the sway in the vertex shader */
const PARTGEO = {}, COVER = 0.12;      /* the least light a far wire held at its floor width gives (lineMaterial uCov) */
function partGeometry(body, cacheKey) {
  if (PARTGEO[cacheKey]) return PARTGEO[cacheKey];
  const saved = BODIES[cacheKey]; BODIES['__part__' + cacheKey] = body; const L = makeLayer('__part__' + cacheKey); if (!saved) delete BODIES['__part__' + cacheKey];
  const E = L.E, pos = new Float32Array(E * 12), oth = new Float32Array(E * 12), aS = new Float32Array(E * 12), aC = new Float32Array(E * 12), alp = new Float32Array(E * 4).fill(1);
  for (let e = 0; e < E; e++) { const a = L.edges[e * 2], b = L.edges[e * 2 + 1]; for (let k = 0; k < 4; k++) { const own = k < 2 ? a : b, other = k < 2 ? b : a, o = e * 12 + k * 3; for (let c = 0; c < 3; c++) { pos[o + c] = L.rest[own * 3 + c]; oth[o + c] = L.rest[other * 3 + c]; aS[o + c] = L.S[own * 3 + c]; aC[o + c] = L.C[own * 3 + c]; } } }
  return (PARTGEO[cacheKey] = { skin: L.tris.length ? { pos: L.rest, aS: L.S, aC: L.C, gl: L.G, idx: L.tris, alp: new Float32Array(L.nv).fill(1) } : null, pos, oth, aS, aC, alp, gl: L.geo.attributes.aGlow.array, side: L.geo.attributes.aSide.array, idx: L.geo.index.array, hz: L.hz, radius: L.radius, body, box: (() => { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < L.rest.length; i++) { const c = i % 3; if (L.rest[i] < lo[c]) lo[c] = L.rest[i]; if (L.rest[i] > hi[c]) hi[c] = L.rest[i]; } return [lo, hi]; })() });
}
/* ---------- colonies: a body of more than one crystal is many one-crystal members, each an instance of its part.
   One geometry a part, drawn once for all its members; a member's place, turn and size ride on the instance. A hurt
   colony loses the prisms of its newest member first, then the member, and the rest close up into the plan one count
   down (the same members, by id). */
const colony = { on: false, sp: null, key: null, c: 0, rows: [], g: {}, pH: null, pS: null, lost: 0, anim: null, fade: null, chains: {}, len: 1, centre: [0, 0, 0], want: [0, 0, 0], cells: null, next: 0, groups: [] };
const PARTATTR = {};
function partAttrs(body, cacheKey) { if (PARTATTR[cacheKey]) return PARTATTR[cacheKey]; const pg = partGeometry(body, cacheKey), A = (a, n) => new THREE.BufferAttribute(a, n);
  return (PARTATTR[cacheKey] = { skin: pg.skin ? { position: A(pg.skin.pos, 3), aS: A(pg.skin.aS, 3), aC: A(pg.skin.aC, 3), aGlow: A(pg.skin.gl, 2), aAlpha: A(pg.skin.alp, 1), index: A(pg.skin.idx, 1) } : null, position: A(pg.pos, 3), aOther: A(pg.oth, 3), aS: A(pg.aS, 3), aC: A(pg.aC, 3), aGlow: A(pg.gl, 2), aSide: A(pg.side, 1), aAlpha: A(pg.alp, 1), index: A(pg.idx, 1), hz: pg.hz }); }
function clearColony() { dropKind(); dropSwarm(); for (const k in colony.g) colonyRoot.remove(colony.g[k].mesh); colony.g = {}; colony.groups = []; for (const m of [colony.pH, colony.pS, colony.pC, colony.cells]) if (m) colonyRoot.remove(m); colony.pH = colony.pS = colony.pC = colony.cells = null; colony.rows = []; colony.anim = null; }
function setupSpecies(sp, key) {
  clearColony(); const cap = {}; let maxP = 1;
  for (const c in sp.layouts) { const n = {}; let tot = 0; for (const r of sp.layouts[c]) { n[r.part] = (n[r.part] || 0) + 1; tot += sp.parts[r.part] ? sp.parts[r.part].prisms.length : 0; } for (const k in n) cap[k] = Math.max(cap[k] || 0, n[k]); maxP = Math.max(maxP, tot); }
  for (const part in cap) { if (!sp.parts[part]) continue; const pa = partAttrs(sp.parts[part], key + '/' + part), g = new THREE.InstancedBufferGeometry();
    for (const n of ['position', 'aOther', 'aS', 'aC', 'aGlow', 'aSide', 'aAlpha']) g.setAttribute(n, pa[n]); g.setIndex(pa.index);
    const I = (n) => new THREE.InstancedBufferAttribute(new Float32Array(cap[part] * n), n).setUsage(THREE.DynamicDrawUsage), iPos = I(3), iQuat = I(4), iSP = I(3);
    g.setAttribute('iPos', iPos); g.setAttribute('iQuat', iQuat); g.setAttribute('iSP', iSP); g.instanceCount = 0;
    const mesh = new THREE.Mesh(g, lineMaterial(true)); mesh.frustumCulled = false; mesh.userData.hz = pa.hz; mesh.visible = false; colonyRoot.add(mesh); let skin = null;
    if (pa.skin) { skin = new THREE.InstancedBufferGeometry(); for (const n of ['position', 'aS', 'aC', 'aGlow', 'aAlpha']) skin.setAttribute(n, pa.skin[n]); skin.setIndex(pa.skin.index); skin.setAttribute('iPos', iPos); skin.setAttribute('iQuat', iQuat); skin.setAttribute('iSP', iSP); skin.instanceCount = 0; const sm = new THREE.Mesh(skin, skinMaterial(true, mesh.material)); sm.frustumCulled = false; sm.renderOrder = -1; mesh.add(sm); }
    colony.g[part] = { mesh, g, skin, iPos, iQuat, iSP }; colony.groups.push(mesh); }
  const PM = (col) => { const m = new THREE.InstancedMesh(boxGeo, colonyPrismMaterial(col), maxP); m.renderOrder = 2; m.frustumCulled = false; m.count = 0; colonyRoot.add(m); return m; };
  colony.pH = PM(TINT.health); colony.pS = PM(TINT.sting); colony.sp = sp; colony.key = key; colony.lost = 0; colony.maxC = Math.max(...Object.keys(sp.layouts).map(Number)); colonyCrystals();
}
/* the colony's prisms catch light: the same framed block as a small body's, plus a glint where a face turns to the light */
function colonyPrismMaterial(col) { const m = prismMaterial(col); m.uniforms.uFar = { value: 0 };      /* uFar: 0 close, 1 a kaiju seen whole. Far off a prism is a pixel or two, all edge: it keeps its own colour and gives up the white of its edges and glints */
  m.fragmentShader = `uniform vec3 uColor; uniform float uOp, uFar; varying vec2 vUv; varying vec3 vN; varying vec2 vDim;
void main() { vec2 d = min(vUv, 1.0 - vUv) * vDim; float ew = 0.11 * min(vDim.x, vDim.y) + 0.012 * max(vDim.x, vDim.y);
  float edge = 1.0 - smoothstep(ew * 0.55, ew, min(d.x, d.y)); vec3 n = normalize(vN); float shade = 0.22 + 0.48 * abs(n.z) + 0.3 * max(n.y, 0.0);
  float glint = pow(max(dot(n, normalize(vec3(0.35, 0.62, 0.7))), 0.0), 14.0);
  /* a prism that is only a pixel or two on screen counts as far, wherever the eye is */
  float fr = max(uFar, clamp((max(fwidth(vUv.x), fwidth(vUv.y)) - 0.12) * 3.0, 0.0, 1.0)), near = 1.0 - fr; vec3 c = uColor * (shade * 0.66 * (1.0 - 0.3 * fr) + 0.3 * fr) + mix(uColor, vec3(1.0), 0.45 * near) * edge * (0.95 - 0.8 * fr) + mix(uColor, vec3(1.0), 0.7) * glint * 0.85 * near; gl_FragColor = vec4(c, uOp * (0.82 + 0.18 * max(edge, glint)) * (1.0 - 0.25 * fr)); }`;
  m.extensions = { derivatives: true };
  return m; }
/* a crystal cut in facets, each lit by how squarely it meets the eye, so it flashes as its member turns: never a white ball */
function colonyCrystalMaterial() { return new THREE.ShaderMaterial({ uniforms: { uColor: { value: new THREE.Color(ELTINT[st.el] || 0xe8d4ff) } },
  vertexShader: `varying vec3 vV; void main(){ mat4 m = modelViewMatrix;
#ifdef USE_INSTANCING
  m = modelViewMatrix * instanceMatrix;
#endif
  vec4 mv = m * vec4(position, 1.0); vV = mv.xyz; gl_Position = projectionMatrix * mv; }`,
  fragmentShader: 'uniform vec3 uColor; varying vec3 vV; void main(){ vec3 n = normalize(cross(dFdx(vV), dFdy(vV))); float f = abs(dot(n, normalize(vV))); float g = pow(f, 3.0); gl_FragColor = vec4(uColor * (0.1 + 0.62 * g) + vec3(1.0) * pow(f, 24.0) * 0.3, 0.5); }',
  extensions: { derivatives: true }, transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }); }
/* every member is one crystal: draw them all, in the element's own cut */
function colonyCrystals() { if (colony.pC) { colonyRoot.remove(colony.pC); colony.pC = null; } if (!colony.sp) return; const c = LD.crystals[st.el] || LD.crystals.Time; let geo;
  if (c) { geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(c.v), 3)); geo.setIndex(c.t); } else geo = octGeo;
  const m = new THREE.InstancedMesh(geo, colonyCrystalMaterial(), colony.maxC || 1); m.frustumCulled = false; m.count = 0; colonyRoot.add(m); colony.pC = m; }
function setLayout(c, animate) {
  const sp = colony.sp, lay = sp.layouts[String(c)], prev = {}, counts = {}, now = performance.now() / 1000; colony.rows.forEach((r) => (prev[r.id] = r));
  colony.rows = lay.map((m) => { const part = sp.parts[m.part], full = part ? part.prisms.length : 0, old = prev[m.id], k = counts[m.part] || 0, q = m.q || [0, 0, 0, 1]; counts[m.part] = k + 1;
    return { id: m.id, part: m.part, body: part, p: m.p, Q: new THREE.Quaternion(q[0], q[1], q[2], q[3]), s: m.s || 1, chain: m.chain || 'spine', u: m.u || 0, wither: m.wither || 0, mo: m.a ? { a: m.a, lag: m.lag || 0, tilt: m.tilt || 0, tl: m.tilt_lag === undefined ? (m.lag || 0) : m.tilt_lag, hinge: new THREE.Vector3(...(m.hinge || [1, 0, 0])), sq: m.sq || [1, 1] } : null, full, left: old ? old.left : full, k,
      from: animate && old ? { p: old.P.slice(), s: old.S, Q: old.Qn.clone() } : null, born: animate && !old, P: m.p.slice(), S: m.s || 1, X: 1, Qn: new THREE.Quaternion(q[0], q[1], q[2], q[3]) }; });
  for (const part in colony.g) { const G = colony.g[part]; G.g.instanceCount = counts[part] || 0; if (G.skin) G.skin.instanceCount = counts[part] || 0; G.mesh.visible = !!counts[part]; }
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], ch = {}; let arms = 0;
  for (const r of colony.rows) { const bx = r.body ? partGeometry(r.body, colony.key + '/' + r.part).box : [[-10, -10, -10], [10, 10, 10]];       /* the true reach of every member's wire */
    for (let m = 0; m < 8; m++) { cV.set(bx[m & 1][0], bx[(m >> 1) & 1][1], bx[(m >> 2) & 1][2]).multiplyScalar(r.s).applyQuaternion(r.Q); const w = [r.p[0] + cV.x, r.p[1] + cV.y, r.p[2] + cV.z]; for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], w[k]); hi[k] = Math.max(hi[k], w[k]); } } (ch[r.chain] = ch[r.chain] || []).push(r); }
  colony.chains = {}; for (const name of Object.keys(ch)) { const list = ch[name].slice().sort((a, b) => a.u - b.u), a = list[0].p, b = list[list.length - 1].p, d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], len = Math.hypot(d[0], d[1], d[2]), arm = /^(arm|tent)/.test(name);
    const dir = len > 1e-6 ? d.map((x) => x / len) : [0, 0, -1], mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0], dot = mid[0] * dir[0] + mid[1] * dir[1]; let perp = [mid[0] - dot * dir[0], mid[1] - dot * dir[1], -dot * dir[2]]; const pl = Math.hypot(perp[0], perp[1], perp[2]); perp = pl > 1e-6 ? perp.map((x) => x / pl) : [0, 1, 0];
    colony.chains[name] = { len, perp, arm, i: arm ? arms++ : 0 }; }
  colony.len = Math.max(hi[2] - lo[2], hi[0] - lo[0], hi[1] - lo[1]); colony.span = Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]);
  colony.want = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2]; if (!animate) colony.centre = colony.want.slice();
  view.want = Math.max(90, colony.span / 2 * FIT * 0.8); view.to = [0, 0, 0]; colony.c = c; colony.anim = animate ? { t0: now, dur: reduce ? 0.05 : st.auto ? 0.34 : 0.8 } : null;
  /* a ruler of cells: each pair of rings is one cell of the HyperSea, 2,400 u across, the first starting at the body's front */
  if (colony.cells) { colonyRoot.remove(colony.cells); colony.cells = null; }
  if (colony.len > LD.cell * 0.4) { const n = Math.max(1, Math.ceil(colony.len / LD.cell)), R = LD.cell / 2, pts = []; for (let i = 0; i < n; i++) { const zc = hi[2] - R - i * LD.cell; for (let k = 0; k < 96; k++) { const a0 = k / 96 * 6.2832, a1 = (k + 1) / 96 * 6.2832; pts.push(0, Math.cos(a0) * R, zc + Math.sin(a0) * R, 0, Math.cos(a1) * R, zc + Math.sin(a1) * R, Math.cos(a0) * R, 0, zc + Math.sin(a0) * R, Math.cos(a1) * R, 0, zc + Math.sin(a1) * R); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pts), 3)); colony.cells = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0x5f8fd0, transparent: true, opacity: 0.22, depthWrite: false })); colony.cells.frustumCulled = false; colonyRoot.add(colony.cells); }
}
const frac = (x) => x - Math.floor(x), cM = new THREE.Matrix4(), cV = new THREE.Vector3(), cS = new THREE.Vector3(), cQ = new THREE.Quaternion(), cQ2 = new THREE.Quaternion();
function prismWorld(r, p, out) { out.set(p.at[0] * r.X, p.at[1] * r.X, p.at[2]).multiplyScalar(r.S).applyQuaternion(r.Qn); out.x += r.P[0]; out.y += r.P[1]; out.z += r.P[2]; return out; }
const PN = { h: 0, s: 0 };
function putPrism(sting) { const im = sting ? colony.pS : colony.pH, idx = sting ? PN.s++ : PN.h++; if (idx < im.instanceMatrix.count) { cM.compose(cV, cQ2, cS); cM.toArray(im.instanceMatrix.array, idx * 16); } }
function writeInst(G, o, x, y, z, Q, s, phase, across) { G.iPos.array[o * 3] = x; G.iPos.array[o * 3 + 1] = y; G.iPos.array[o * 3 + 2] = z; G.iQuat.array[o * 4] = Q.x; G.iQuat.array[o * 4 + 1] = Q.y; G.iQuat.array[o * 4 + 2] = Q.z; G.iQuat.array[o * 4 + 3] = Q.w; G.iSP.array[o * 3] = s; G.iSP.array[o * 3 + 1] = phase; G.iSP.array[o * 3 + 2] = across; }
function stepColony(time) {
  if (!colony.on || !colony.pH) return;      /* a change of kind can end the colony (its last member becomes a Small body) */
  const sp = colony.sp, M = sp.motion, A = colony.anim, w = A ? ease((time - A.t0) / A.dur) : 1; if (A && time - A.t0 >= A.dur) colony.anim = null;
  const K = colony.kind, W = colony.swarm;
  let nC = 0; PN.h = 0; PN.s = 0; const danger = st.el === 'Charge', thin = st.el === 'Space', far = clamp01((view.dist - 600) / 5000), gain = Math.max(0.46, Math.min(1, Math.sqrt(420 / view.dist)));      /* far off, wires pile up on a pixel: dim them a little so the body stays wire, not a white blot */
  for (const r of colony.rows) { const a = r.from; let x, y, z, s;
    if (a && w < 1) { x = a.p[0] + (r.p[0] - a.p[0]) * w; y = a.p[1] + (r.p[1] - a.p[1]) * w; z = a.p[2] + (r.p[2] - a.p[2]) * w; s = a.s + (r.s - a.s) * w; r.Qn.copy(a.Q).slerp(r.Q, w); } else { x = r.p[0]; y = r.p[1]; z = r.p[2]; s = r.s * (r.born ? Math.max(0.001, w) : 1); r.Qn.copy(r.Q); }
    let across = 1; const ch = colony.chains[r.chain];
    if (M && !reduce && r.mo) {      /* the colony's own motion, station by station: the kit's one formula (colony.py, MOTION_FORMULA) */
      const mo = r.mo, ph = (M.frequency_hz || 0.5) * time - mo.lag, sw = Math.sin(2 * Math.PI * ph), share = M.squeeze_share || 0.33, xf = frac(ph), pk = xf < share ? xf / share : 1 - (xf - share) / (1 - share);
      x += mo.a[0] * sw; y += mo.a[1] * sw; z += mo.a[2] * sw; if (mo.tilt) { cQ.setFromAxisAngle(mo.hinge, mo.tilt * Math.cos(2 * Math.PI * ((M.frequency_hz || 0.5) * time - mo.tl))); r.Qn.premultiply(cQ); }
      across = mo.sq[0] - (mo.sq[0] - mo.sq[1]) * pk * pk * (3 - 2 * pk); }
    else if (M && !reduce) {
      if (M.kind === 'wave') y += (M.amplitude_tail || 0.1) * colony.len * Math.pow(r.u, M.amplitude_pow || 2) * Math.sin(2 * Math.PI * (r.u / (M.wavelength || 1) - (M.frequency_hz || 0.5) * time));
      else if (M.kind === 'pulse') { const f = M.frequency_hz || 0.2;
        if (M.mantle && r.chain === M.mantle.chain) { const ph = frac(f * time - (M.mantle.lag_cycles_over_chain || 0.25) * r.u), sq = M.mantle.squeeze_share || 0.33, o = M.mantle.radius_open || 1.05, c = M.mantle.radius_squeezed || 0.75; across = ph < sq ? o + (c - o) * ease(ph / sq) : c + (o - c) * ease((ph - sq) / (1 - sq)); }
        else if (M.arms && ch && ch.arm) { const amp = (M.arms.amplitude_tip || 0.1) * ch.len * Math.pow(r.u, M.arms.amplitude_pow || 1.5) * Math.sin(2 * Math.PI * (r.u / (M.arms.wavelength || 1) - f * time - (M.arms.lag_cycles || 0.33) * ch.i)); x += ch.perp[0] * amp; y += ch.perp[1] * amp; z += ch.perp[2] * amp; } } }
    if (M && M.roll_hz && !reduce) {      /* the whole colony turns as one rigid body about its travel axis (the kit's rule: z through the colony's origin) */
      const ang = 2 * Math.PI * M.roll_hz * time, ca = Math.cos(ang), sa = Math.sin(ang), x0 = x; x = x0 * ca - y * sa; y = x0 * sa + y * ca; cQ.set(0, 0, Math.sin(ang / 2), Math.cos(ang / 2)); r.Qn.premultiply(cQ); }
    let wire = s, heart = s, e = 1; const f = K ? r.kf : null;
    if (f) {      /* a change of kind: this member flies from where it was to its place in the new body, its old wire drawing in as its new wire grows */
      const wk = clamp01((time - K.t0 - f.delay) / K.fly); e = ease(wk); f.wk = wk; f.sN = s; f.xN = across;
      if (f.born) { wire = s * ease((wk - 0.25) / 0.75); heart = s * ease(wk / 0.5); if (!f.shot && wk > 0.05) { f.shot = 1; r.P[0] = x; r.P[1] = y; r.P[2] = z; r.S = s; if (!K.quiet) shardsOf(r, 30, s * 30); } }
      else { const arc = Math.sin(Math.PI * e) * f.arc; x = f.P[0] + (x - f.P[0]) * e + f.up[0] * arc; y = f.P[1] + (y - f.P[1]) * e + f.up[1] * arc; z = f.P[2] + (z - f.P[2]) * e + f.up[2] * arc;
        cQ2.copy(f.Q).slerp(r.Qn, e); r.Qn.copy(cQ2); across = f.X + (across - f.X) * e; wire = s * ease((wk - 0.1) / 0.7); s = f.S + (s - f.S) * e; heart = s;      /* the two wires overlap: the new one is half grown while the old is still more than half there, so a member in flight is never a bare crystal */
        const Go = K.old.g[f.old.part]; if (Go) writeInst(Go, f.old.k, x, y, z, r.Qn, f.S * (1 - ease((wk - 0.15) / 0.75)), f.old.u * 9.0 + f.old.k * 0.37, f.X); } }
    if (W) { const h = ease((time - W.t0 - W.tFuse - W.delay[r.id]) / W.fuse); r.wh = h; wire = s * h; heart = s * h; }
    r.P[0] = x; r.P[1] = y; r.P[2] = z; r.S = s; r.X = across;
    if (colony.pC && nC < colony.pC.instanceMatrix.count) { cV.set(x, y, z); cS.setScalar(Math.max(1e-4, heart) * LD.heart * 1.02); cM.compose(cV, r.Qn, cS); cM.toArray(colony.pC.instanceMatrix.array, nC++ * 16); }
    const G = colony.g[r.part]; if (G) writeInst(G, r.k, x, y, z, r.Qn, wire, r.u * 9.0 + r.k * 0.37, across);
    if (W || !r.body) continue;
    if (f && !f.born && f.wk < 1) kindPrisms(r, f, e, danger, time, K);
    else { const dead = r.full - r.left, pop = f && f.born ? ease((f.wk - 0.5) / 0.5) : 1; if (pop > 0.001) for (const p of r.body.prisms) { if (p.rank < dead) continue;
      if (pop < 1) { cV.set(p.at[0] * across, p.at[1] * across, p.at[2]).multiplyScalar(wire).applyQuaternion(r.Qn); cV.x += x; cV.y += y; cV.z += z; } else prismWorld(r, p, cV);
      cQ.set(p.q[0], p.q[1], p.q[2], p.q[3]); cQ2.copy(r.Qn).multiply(cQ); cS.set(p.size[0] * (thin ? 0.4 : 1), p.size[1] * (thin ? 0.4 : 1), p.size[2] * (thin ? 1.25 : 1)).multiplyScalar(s * pop); putPrism(danger || p.role === 'stinger' || p.kind === 'danger'); } } }
  if (K) for (const o of K.old.out) {      /* an old member with no place in the new body: its wire draws in where it is, and it is gone */
    const wk = clamp01((time - K.t0 - o.kdelay) / K.fly), Go = K.old.g[o.part]; if (Go) writeInst(Go, o.k, o.P[0], o.P[1], o.P[2], o.Qn, o.S * (1 - ease(wk / 0.6)), o.u * 9.0 + o.k * 0.37, o.X); if (!o.kshot && wk > 0) { o.kshot = 1; if (!K.quiet) shardsOf(o, 30, o.S * 40); } }
  if (W) stepSwarm(time, W);
  const sets = [colony.g]; if (K) sets.push(K.old.g); if (W) sets.push({ tad: W.G });
  for (const set of sets) for (const part in set) { const G = set[part]; G.iPos.needsUpdate = true; G.iQuat.needsUpdate = true; G.iSP.needsUpdate = true; const u = G.mesh.material.uniforms; u.uT.value = reduce ? 0 : 2 * Math.PI * G.mesh.userData.hz * time; u.uGlowT.value = reduce ? 0 : time * 2.2;      /* reduced motion: the members hold one pose and the glow does not travel */ u.uFade.value = (colony.fade ? ease((time - colony.fade) / 1.1) : 1) * gain; u.uMinPx.value = 1.15 + 0.45 * far; u.uMaxPx.value = 3.2; u.uCov.value = 1 - (1 - COVER) * far; u.uColor.value.setHex(WIRETINT[st.el] || TINT.wire); }
  colony.pH.material.uniforms.uFar.value = colony.pS.material.uniforms.uFar.value = far; colony.pH.count = Math.min(PN.h, colony.pH.instanceMatrix.count); colony.pS.count = Math.min(PN.s, colony.pS.instanceMatrix.count); colony.pH.instanceMatrix.needsUpdate = true; colony.pS.instanceMatrix.needsUpdate = true; if (colony.pC) { colony.pC.count = nC; colony.pC.instanceMatrix.needsUpdate = true; }
  for (let k = 0; k < 3; k++) colony.centre[k] += (colony.want[k] - colony.centre[k]) * 0.08; colonyRoot.position.set(-colony.centre[0], -colony.centre[1], -colony.centre[2]);
  stepShards(time);
  if (K && K.want) view.want = K.want[1] + (K.want[0] - K.want[1]) * (1 - ease(((time - K.t0) / K.total - 0.4) / 0.6));      /* the eye holds both bodies, then closes on the new one */
  if (K && time >= K.t0 + K.total) finishKind();
  if (W && time >= W.t0 + W.total) finishSwarm();
  if (colony.on && st.auto && !colony.anim && !colony.kind && !colony.swarm && time > colony.next) { colony.next = time + (reduce ? 0.02 : 0.08); const ok = st.auto === 'down' ? colonyAssassin(true) : colonyFeed(true); if (!ok) { st.auto = null; paint(); } }
}
const prismsLeft = () => colony.rows.reduce((n, r) => n + r.left, 0);
const witherer = () => colony.rows.reduce((a, r) => (r.left > 0 && (!a || r.wither < a.wither) ? r : a), null);
const speciesList = () => (CD && CD.species ? Object.keys(CD.species).map((k) => CD.species[k]).sort((a, b) => a.crystals[1] - b.crystals[1]) : []);
const keyOfSpecies = (sp) => Object.keys(CD.species).find((k) => CD.species[k] === sp);
function shardsOf(r, n, spread) { const now = performance.now() / 1000, reach = (r.body ? r.body.back || 20 : 20) * r.S; for (let k = 0; k < n; k++) { cV.set((Math.random() - 0.5) * reach * 0.5, (Math.random() - 0.5) * reach * 0.5, -Math.random() * reach).applyQuaternion(r.Qn); const a = [r.P[0] + cV.x, r.P[1] + cV.y, r.P[2] + cV.z], d = [Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5]; emitShard(a, [a[0] + d[0] * spread, a[1] + d[1] * spread, a[2] + d[2] * spread], 0.9 + Math.random() * 0.8, now); } }
function enterColony(key, c, why) {
  const sp = typeof key === 'string' ? CD && CD.species && CD.species[key] : key; if (!sp || !sp.layouts[String(c)]) return null; if (typeof key !== 'string') key = sp.key || '__demo';
  if (st.trans) finishTransition(); st.dying = null; st.dead = false; if (cur) cur.prisms.forEach((pr) => (pr.g.visible = false));
  setupSpecies(sp, key); colony.on = true; colonyRoot.visible = true; root.visible = false; if (crystal) crystal.visible = false; colonyRoot.add(shPoints); shScale = Math.max(1, sp.layouts[String(c)][0].s * 3);
  setLayout(c, false); colony.fade = performance.now() / 1000; view.dist = Math.min(Math.max(view.dist, view.want * 0.6), view.want * 1.6); if (!view.drag && why === undefined) { view.yaw = 1.15; view.pitch = 0.22; } if (why !== undefined) st.log = why; else { st.log = ''; st.freed = 0; } paint();
  return { members: colony.rows.length, span: colony.span, length: colony.len };
}
function leaveColony() { if (!colony.on) return; colony.on = false; colonyRoot.visible = false; root.add(shPoints); shScale = 1; clearColony(); }
function loseMember(r, quiet) {
  const sp = colony.sp, c = colony.c - 1; shardsOf(r, quiet ? 26 : 60, r.S * 40);
  if (c < 1) { leaveColony(); showBody(leadOf(PER) || st.key, true); return die(); }
  if (c === 1) { const last = colony.rows.find((x) => x !== r) || r, n = Math.min(PER, last.left), k = leadOf(n) || leadOf(below(n + 1)), was = sp.name, auto = st.auto; closeUp(c);
    changeKind(smallSpecies(k), '__small:' + k, 1, `${was} is down to one crystal, and one crystal is a Small body: ${BODIES[k].name}, the body of ${BODIES[k].count}.`, { quiet, then: () => handToSmall(k) }); st.auto = auto; paint(); return true; }
  const ch = c <= sp.hurt_to ? chooseKind(sp, c, -1, colony.rows.filter((x) => x !== r)) : null;
  if (ch) { const auto = st.auto; closeUp(c); changeKind(ch.to, keyOfSpecies(ch.to), c, `${sp.name} is down to ${c} crystals, the top of the size below: it becomes ${ch.to.name}${ch.note}.`, { quiet }); st.auto = auto; paint(); return true; }
  setLayout(c, true); st.log = quiet ? st.log : `${sp.name} lost a crystal: ${c} left. The others close up.`; paint(); return true;
}
function colonyKill() { if (!kindGate()) return false; const r = witherer(); if (!r || colony.anim) return false; const dead = r.full - r.left, p = r.body.prisms.find((x) => x.rank === dead) || r.body.prisms[0], now = performance.now() / 1000; prismWorld(r, p, cV); const a = [cV.x, cV.y, cV.z];
  for (let k = 0; k < 30; k++) { const d = [Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5], R = r.S * (6 + Math.random() * 14); emitShard(a, [a[0] + d[0] * R, a[1] + d[1] * R, a[2] + d[2] * R], 0.7 + Math.random() * 0.6, now); }
  r.left--; colony.lost++; st.log = `One prism gone from the newest member (${r.left} of ${r.full} left on it).`; if (r.left === 0) return loseMember(r); paint(); return true; }
function colonyAssassin(quiet) { if (!kindGate()) return false; const r = witherer(); if (!r || colony.anim) return false; st.freed += r.left; const n = r.left; r.left = 0; const was = colony.sp.name; const ok = loseMember(r, quiet); if (!quiet && colony.on && colony.sp.name === was) { st.log = `An assassin takes a crystal: that member decays into shards and its ${n} prisms go free. ${colony.c} crystals left; the others close up.`; paint(); } return ok; }
function colonyFeed(quiet) { if (!kindGate() || colony.anim) return false; const sp = colony.sp, hurt = colony.rows.find((r) => r.left < r.full);
  if (hurt) { hurt.left = hurt.full; st.log = 'Fed: the hurt member regrew its prisms.'; paint(); return true; }
  const c = colony.c + 1; if (sp.layouts[String(c)] && c <= sp.crystals[1]) { setLayout(c, true); const nb = colony.rows.find((r) => r.born); if (nb) { nb.P = nb.p.slice(); nb.S = nb.s; shardsOf(nb, quiet ? 14 : 40, nb.s * 30); } if (!quiet) st.log = `${sp.name} fed and grew a crystal: ${c} now. A new member grows in its place in the plan.`; paint(); return true; }
  const up = chooseKind(sp, c, 1, colony.rows);
  if (up) { const auto = st.auto; changeKind(up.to, keyOfSpecies(up.to), c, `${sp.name} is at its ${sp.crystals[1]} crystals, all its kind grows. With ${c} it becomes ${up.to.name}${up.note}.`, { quiet }); st.auto = auto; paint(); return true; }
  st.log = `${sp.name} holds ${colony.c} crystals: the top of the ladder.`; paint(); return false; }
function drawColony(speciesKey, crystals, prisms) { const out = enterColony(speciesKey, crystals); if (!out) return null; if (prisms !== undefined) { let over = prismsLeft() - prisms; while (over > 0) { const r = witherer(); if (!r || r.left <= 1) break; r.left--; over--; } paint(); } return out; }
function drawMembers(parts, members) { const sp = { name: 'Members', key: '__members', tier: '', crystals: [members.length, members.length], hurt_to: 0, premise: '', parts, layouts: {}, motion: null }; sp.layouts[String(members.length)] = members.map((m, i) => ({ id: 'm' + i, part: m.part, p: m.p, q: m.q, s: m.s || 1, chain: 'spine', u: members.length > 1 ? i / (members.length - 1) : 0, wither: members.length - 1 - i })); return enterColony(sp, members.length); }
function demoColony(n, key) {       /* n copies of a ladder body along a wave: what the draw path costs with no colony data */
  const members = []; for (let i = 0; i < n; i++) { const a = i * 0.35, q = [0, Math.sin(a * 0.2) * 0.2, 0, 1], l = Math.hypot(...q); members.push({ part: key || 'ray', p: [Math.sin(a) * 160, Math.cos(a * 0.6) * 60, -i * 70], q: q.map((v) => v / l), s: 3 }); }
  return drawMembers(BODIES, members);
}
function paintColony() { const sp = colony.sp, c = colony.c, hurt = c < sp.crystals[0];
  const K = colony.kind, W = colony.swarm;
  $('tag').innerHTML = W ? `<b>Tadpoles → ${sp.name}</b>${W.N} tadpoles, one crystal and one prism each, swarming as a ${sp.name.toLowerCase()}` : K ? `<b>${K.old.sp.name} → ${sp.name}</b>changing kind, member by member` : `<b>${sp.name}</b>${sp.tier ? sp.tier + (hurt ? ', hurt' : '') + ': ' : ''}a colony of one-crystal members`; $('big').textContent = `${c} crystal${c === 1 ? '' : 's'}`;
  $('sub').textContent = W ? `${W.N} prisms · ${W.N} crystals becoming ${colony.c}` : `${prismsLeft().toLocaleString()} prisms · ${(colony.len / LD.cell).toFixed(2)} cells long`; $('read').textContent = sp.premise || '';
  $('say').textContent = (st.log || 'Kill prisms, take a crystal, or feed it. Drag to turn it; + moves in close enough to see one member.') + (st.freed ? ` Prisms gone free so far: ${st.freed.toLocaleString()}.` : '');
  $('stat').textContent = `${colony.rows.length} members · ${Math.round(colony.len).toLocaleString()} u long` + (colony.cells ? ' · each pair of rings is one cell, 2,400 u across' : '');
  $('kill').disabled = !!(K || W); $('assassin').disabled = !!(K || W); $('feed').disabled = !!(K || W); $('stop').disabled = !st.auto; $('assassin').textContent = 'Assassin takes a crystal'; $('hurtLab').textContent = 'Hurt it or feed it'; $('elLab').textContent = (ELLAW[st.el] || 'Element') + '. On a colony this page changes the light, the prisms and the crystals, not yet the wire';
  document.querySelectorAll('.rung').forEach((r) => r.setAttribute('aria-current', 'false')); document.querySelectorAll('#tiers button').forEach((b) => b.setAttribute('aria-current', String(b.dataset.sp === colony.key)));
  document.querySelectorAll('#el button').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.k === st.el)));
}

/* ---------- a change of kind, member by member. At a change of size both bodies hold the same crystals, so every
   member has somewhere to go: old members are matched to the new body's places where the whole body travels least,
   each flies there on a shallow arc while its old wire draws in to its crystal and its new wire grows out of it, and
   the change runs as a wave from the front of the body to the back. Prisms ride across seat to seat; an old prism
   with no seat goes free as shards, a new seat with no prism condenses out of shards. */
st.kindPick = st.kindPick || {};
const cQ3 = new THREE.Quaternion(), ZAX = new THREE.Vector3(0, 0, 1), cD = new THREE.Vector3();
const isSting = (p) => p.role === 'stinger' || p.kind === 'danger';
function dropKind() { const K = colony.kind; if (!K) return; for (const k in K.old.g) colonyRoot.remove(K.old.g[k].mesh); colony.kind = null; }
function finishKind() { const K = colony.kind; if (!K) return; dropKind(); if (K.want) view.want = K.want[1]; colony.rows.forEach((r) => { delete r.kf; }); if (K.then) K.then(); else paint(); }
/* a test holds the clock (st.hold) and steps by hand: there a change in flight is finished at once; on the page the buttons wait for it */
function kindGate() { if (colony.swarm) { if (st.hold) finishSwarm(); else return false; } if (colony.kind) { if (st.hold) finishKind(); else return false; } return colony.on; }
function centreOf(ps) { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const p of ps) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[k]); hi[k] = Math.max(hi[k], p[k]); } return ps.length ? [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2] : [0, 0, 0]; }
/* which old member goes to which new place: the two bodies laid centre on centre, travel axes together; least total travel */
function pairUp(rows, lay) { const A = rows.map((r) => r.p), B = lay.map((m) => m.p), mean = (ps) => { const m = [0, 0, 0]; for (const p of ps) for (let k = 0; k < 3; k++) m[k] += p[k] / ps.length; return m; }, sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  if (!A.length || !B.length) return { pairs: [], travel: 0, shift: sub(centreOf(B), centreOf(A)) }; let best = null;
  for (const shift of [sub(centreOf(B), centreOf(A)), sub(mean(B), mean(A))]) {      /* middle on middle, or weight on weight: whichever asks less of the members */
    const cost = A.map((a) => B.map((b) => Math.hypot(a[0] + shift[0] - b[0], a[1] + shift[1] - b[1], a[2] + shift[2] - b[2]))), pairs = assign(cost); let travel = 0; for (const [a, b] of pairs) travel += cost[a][b]; if (!best || travel < best.travel) best = { pairs, travel, shift }; }
  return best; }
function kindCandidates(sp, c, dir) { const all = speciesList().filter((t) => t !== sp && t.layouts[String(c)] && (dir < 0 ? t.crystals[1] < sp.crystals[0] && t.crystals[1] >= c : t.crystals[1] > sp.crystals[1])); if (!all.length) return [];
  const edge = dir < 0 ? Math.max(...all.map((t) => t.crystals[1])) : Math.min(...all.map((t) => t.crystals[1])); return all.filter((t) => t.crystals[1] === edge); }
/* the kind a body becomes: the one picked for that size on its card, else the one its members travel least to reach */
function chooseKind(sp, c, dir, rows) { const cand = kindCandidates(sp, c, dir); if (!cand.length) return null; const n = (x) => Math.round(x).toLocaleString();
  const sc = cand.map((t) => ({ to: t, travel: pairUp(rows, t.layouts[String(c)]).travel })).sort((a, b) => a.travel - b.travel), pick = st.kindPick[cand[0].tier], got = sc.find((x) => keyOfSpecies(x.to) === pick) || sc[0];
  got.note = sc.length < 2 ? '' : pick && keyOfSpecies(got.to) === pick ? ` (the ${got.to.tier} kind picked on its card; its members travel ${n(got.travel)} u in all)` : `, the ${got.to.tier} kind its members travel least to reach (${n(got.travel)} u in all; ${sc.filter((x) => x !== got).map((x) => x.to.name + ' ' + n(x.travel) + ' u').join(', ')})`;
  got.all = sc; return got; }
/* the survivors take their places one count down at once, but stay drawn where they are: the change of kind starts from there */
function closeUp(c) { const prev = {}, cen = colony.centre.slice(); colony.rows.forEach((r) => (prev[r.id] = r)); setLayout(c, false); colony.centre = cen;
  colony.rows.forEach((r) => { const o = prev[r.id]; if (o) { r.P = o.P.slice(); r.S = o.S; r.X = o.X; r.Qn.copy(o.Qn); r.left = o.left; } }); }
function changeKind(to, toKey, c, why, opt) {
  opt = opt || {}; const want0 = view.want, now = performance.now() / 1000, oldRows = colony.rows, old = { g: colony.g, rows: oldRows, sp: colony.sp, key: colony.key, out: [] }, cen = colony.centre.slice(), PU = pairUp(oldRows, to.layouts[String(c)]);
  dropKind(); colony.g = {}; colony.groups = []; colony.rows = [];      /* the old body's wire stays on show (it is no longer in the book clearColony empties) */
  setupSpecies(to, toKey); setLayout(c, false); for (let k = 0; k < 3; k++) colony.centre[k] = cen[k] + PU.shift[k];
  const fast = st.slowKind ? 1 : reduce || st.hold ? 0.02 : st.auto ? 0.5 : 1, fly = 2.6 * fast, stag = (colony.rows.length > 1 ? 2.2 : 0) * fast; let zlo = 1e9, zhi = -1e9; colony.rows.forEach((r) => { zlo = Math.min(zlo, r.p[2]); zhi = Math.max(zhi, r.p[2]); });
  const dz = Math.max(1e-6, zhi - zlo), delayOf = (z) => clamp01((zhi - z) / dz) * stag, byNew = {}, paired = new Set(); let kept = 0, freed = 0, cond = 0;
  for (const [i, j] of PU.pairs) { byNew[j] = oldRows[i]; paired.add(i); }
  colony.rows.forEach((r, j) => { const o = byNew[j]; if (!o) { r.kf = { born: true, delay: delayOf(r.p[2]) }; cond += r.full; return; }
    const P = [o.P[0] + PU.shift[0], o.P[1] + PU.shift[1], o.P[2] + PU.shift[2]], d = [r.p[0] - P[0], r.p[1] - P[1], r.p[2] - P[2]], dist = Math.hypot(d[0], d[1], d[2]), ul = Math.hypot(d[0], d[1]), up = ul > 1e-6 ? [d[1] / ul, -d[0] / ul, 0] : [0, 1, 0];
    const olds = o.body ? o.body.prisms.filter((p) => p.rank >= o.full - o.left).sort((a, b) => b.rank - a.rank) : [], news = r.body ? r.body.prisms.slice().sort((a, b) => b.rank - a.rank) : [], k = Math.min(olds.length, news.length);
    r.kf = { old: o, P, Q: o.Qn.clone(), S: o.S, X: o.X, delay: delayOf(r.p[2]), arc: dist * 0.16, up, kp: olds.slice(0, k).map((p, q) => [p, news[q]]), gone: olds.slice(k), cond: news.slice(k) }; kept += k; freed += olds.length - k; cond += news.length - k; r.left = r.full; });
  oldRows.forEach((o, i) => { if (!paired.has(i)) { o.kdelay = delayOf(o.p[2] + PU.shift[2]); freed += o.left; old.out.push(o); } else o.P = [o.P[0] + PU.shift[0], o.P[1] + PU.shift[1], o.P[2] + PU.shift[2]]; });
  old.out.forEach((o) => { o.P = [o.P[0] + PU.shift[0], o.P[1] + PU.shift[1], o.P[2] + PU.shift[2]]; });
  colony.kind = { t0: now, fly, total: fly + stag, old, kept, freed, cond, members: [oldRows.length, colony.rows.length], pairs: PU.pairs.length, travel: PU.travel, then: opt.then, quiet: !st.slowKind && (!!opt.quiet || !!st.hold), want: [Math.max(want0, view.want), view.want] }; view.want = colony.kind.want[0];
  st.freed += freed; colony.fade = null; colony.lastKind = { from: old.sp.name, to: to.name, c, kept, freed, cond, travel: PU.travel, members: colony.kind.members };
  st.log = (why || '') + ` ${kept.toLocaleString()} prism${kept === 1 ? ' rides' : 's ride'} across with ${PU.pairs.length === 1 ? 'its member' : 'their members'}` + (freed ? `, ${freed.toLocaleString()} go free` : '') + (cond ? `, ${cond.toLocaleString()} condense out of shards` : '') + '.'; paint(); return colony.kind;
}
const kl = (a, b, e) => a + (b - a) * e;
function kindPrisms(r, f, e, danger, time, K) { const sN = f.sN, xN = f.xN, x = r.P[0], y = r.P[1], z = r.P[2];
  if (!f.burst && f.wk > 0) { f.burst = 1; if (!K.quiet) for (const p of f.gone) { cV.set(p.at[0] * f.X, p.at[1] * f.X, p.at[2]).multiplyScalar(f.S).applyQuaternion(r.Qn); const a = [x + cV.x, y + cV.y, z + cV.z]; for (let k = 0; k < 5; k++) { const d = [Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5], R = f.S * (8 + Math.random() * 16); emitShard(a, [a[0] + d[0] * R, a[1] + d[1] * R, a[2] + d[2] * R], 0.8 + Math.random() * 0.8, time); } } }
  /* a prism rides its old wire in as that draws back, waits close round the crystal, and rides the new wire out to its seat */
  const wa = 1 - ease(f.wk / 0.6), wb = ease((f.wk - 0.4) / 0.6), rmin = LD.heart * 0.95 * r.S;
  for (const [po, pn] of f.kp) { cV.set(po.at[0] * f.X * f.S * wa + pn.at[0] * xN * sN * wb, po.at[1] * f.X * f.S * wa + pn.at[1] * xN * sN * wb, po.at[2] * f.S * wa + pn.at[2] * sN * wb); const vl = cV.length(); if (vl < rmin) { if (vl < 1e-6) cV.set(pn.at[0], pn.at[1], pn.at[2]); cV.setLength(rmin); }
    cV.applyQuaternion(r.Qn); cV.x += x; cV.y += y; cV.z += z;
    cQ.set(po.q[0], po.q[1], po.q[2], po.q[3]); cQ3.set(pn.q[0], pn.q[1], pn.q[2], pn.q[3]); cQ.slerp(cQ3, e); cQ2.copy(r.Qn).multiply(cQ); cS.set(kl(po.size[0] * f.S, pn.size[0] * sN, e), kl(po.size[1] * f.S, pn.size[1] * sN, e), kl(po.size[2] * f.S, pn.size[2] * sN, e)); putPrism(danger || isSting(e > 0.5 ? pn : po)); }
  if (!f.cond.length) return; const g = ease((f.wk - 0.72) / 0.28);
  if (!f.shot && f.wk > 0.5) { f.shot = 1; if (!K.quiet) for (const p of f.cond) { prismWorld(r, p, cV); const a = [cV.x, cV.y, cV.z]; for (let k = 0; k < 3; k++) { const d = [Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5], R = sN * (10 + Math.random() * 18); emitShard([a[0] + d[0] * R, a[1] + d[1] * R, a[2] + d[2] * R], a, 0.7 + Math.random() * 0.5, time); } } }
  if (g > 0.001) for (const p of f.cond) { cV.set(p.at[0] * xN, p.at[1] * xN, p.at[2]).multiplyScalar(sN * wb).applyQuaternion(r.Qn); cV.x += x; cV.y += y; cV.z += z; cQ.set(p.q[0], p.q[1], p.q[2], p.q[3]); cQ2.copy(r.Qn).multiply(cQ); cS.set(p.size[0], p.size[1], p.size[2]).multiplyScalar(r.S * g); putPrism(danger || isSting(p)); }
}
/* one crystal is a Small body: the ladder's own body, drawn for a moment as a colony of one so the last member can become it */
function smallSpecies(k) { const b = BODIES[k], parts = {}; parts[k] = b; const sp = { name: b.name, key: '__small:' + k, small: k, tier: 'Small', crystals: [1, 1], hurt_to: 0, premise: b.premise || '', parts, layouts: { 1: [{ id: 'm0', part: k, p: [0, 0, 0], q: [0, 0, 0, 1], s: 1, chain: 'spine', u: 0, wither: 0 }] }, motion: null }; return sp; }
function handToSmall(k) { const cen = colony.centre.slice(), log = st.log, auto = st.auto, freed = st.freed; leaveColony(); showBody(k, true); for (let c = 0; c < 3; c++) view.at[c] = cen[c]; st.log = log; st.auto = auto; st.freed = freed; paint(); if (st.auto) setTimeout(stepAuto, reduce ? 50 : 900); }
function kindFromSmall() { if (!cur || !CD || !CD.species) return null; const ch = chooseKind(smallSpecies(cur.key), 2, 1, [{ p: [0, 0, 0] }]); return ch ? ch.to : null; }
function smallIntoColony(up, why) { const k = cur.key, freed = st.freed; if (!enterColony(smallSpecies(k), 1, why)) return null; st.freed = freed; view.at[0] = view.at[1] = view.at[2] = 0; colony.rows.forEach((r) => { r.left = Math.min(r.full, st.alive || r.full); }); return changeKind(up, keyOfSpecies(up), 2, why); }

/* ---------- tadpoles swarm as a whale, then become one. As many tadpoles as the body has prisms, each one crystal and
   one prism. They school, each takes one prism seat of the body (the body's own motion moves the seats, so the school
   swims as the body), and then they fuse: the members' wire grows in from the front, every tadpole's prism becomes
   the prism at its seat, and the crystals merge twenty to one. No prism is made or lost. */
function dropSwarm() { const W = colony.swarm; if (!W) return; colonyRoot.remove(W.G.mesh); colonyRoot.remove(W.hearts); colony.swarm = null; }
function finishSwarm() { const W = colony.swarm; if (!W) return; const name = colony.sp.name, N = W.N; dropSwarm(); st.log = `${N} tadpoles are now one ${name}: ${N} prisms, every one kept, and ${N} crystals merged into ${colony.c}.`; paint(); }
function startSwarm(key) {
  const sp = CD && CD.species && CD.species[key], tk = leadOf(1), tad = BODIES[tk]; if (!sp || !tad || !tad.prisms.length) return null; st.auto = null; const c = sp.crystals[1]; if (!enterColony(key, c, '')) return null; st.freed = 0;
  const seats = [], now = performance.now() / 1000; let sbar = 0; colony.rows.forEach((r) => { sbar += r.s; if (r.body) for (const p of r.body.prisms) seats.push({ r, p }); }); sbar /= Math.max(1, colony.rows.length); const N = seats.length;
  const pa = partAttrs(tad, '__swarm/' + tk), g = new THREE.InstancedBufferGeometry(); for (const n of ['position', 'aOther', 'aS', 'aC', 'aGlow', 'aSide', 'aAlpha']) g.setAttribute(n, pa[n]); g.setIndex(pa.index);
  const I = (n) => new THREE.InstancedBufferAttribute(new Float32Array(N * n), n).setUsage(THREE.DynamicDrawUsage), iPos = I(3), iQuat = I(4), iSP = I(3); g.setAttribute('iPos', iPos); g.setAttribute('iQuat', iQuat); g.setAttribute('iSP', iSP); g.instanceCount = N;
  const mesh = new THREE.Mesh(g, lineMaterial(true)); mesh.frustumCulled = false; mesh.userData.hz = pa.hz; colonyRoot.add(mesh);
  const cg = colony.pC ? colony.pC.geometry : octGeo, hearts = new THREE.InstancedMesh(cg, colonyCrystalMaterial(), N); hearts.frustumCulled = false; colonyRoot.add(hearts);
  /* a tadpole is as big as the seats allow: its crystal no wider than the usual gap between one prism seat and the next */
  const sx = seats.map((e) => { cV.set(e.p.at[0], e.p.at[1], e.p.at[2]).multiplyScalar(e.r.s); if (e.r.Q) cV.applyQuaternion(e.r.Q); return [cV.x + e.r.p[0], cV.y + e.r.p[1], cV.z + e.r.p[2]]; }), nn = sx.map((a, i) => { let d = 1e18; for (let j = 0; j < N; j++) if (j !== i) d = Math.min(d, (a[0] - sx[j][0]) ** 2 + (a[1] - sx[j][1]) ** 2 + (a[2] - sx[j][2]) ** 2); return Math.sqrt(d); }).sort((x, y) => x - y), gap = nn[N >> 1] || 0;
  const ext = [0, 1, 2].map((k) => Math.max(...sx.map((a) => a[k])) - Math.min(...sx.map((a) => a[k]))).sort((x, y) => y - x), seen = Math.sqrt(0.45 * Math.PI / 4 * ext[0] * Math.max(ext[1], ext[0] * 0.1) / N);      /* and, seen from the side, the school covers under half of the body's outline */
  const tau = Math.max(sbar * 0.12, Math.min(sbar * 0.9, gap * 0.95 / (2 * LD.heart * 1.02), seen / (2 * LD.heart * 1.02))), R = Math.max(60, colony.len * 0.5), v0 = R * 0.55, pos = new Float32Array(N * 3), vel = new Float32Array(N * 3), home = colony.want.slice();
  for (let i = 0; i < N; i++) { let a, b, d; do { a = Math.random() * 2 - 1; b = Math.random() * 2 - 1; d = Math.random() * 2 - 1; } while (a * a + b * b + d * d > 1); pos[i * 3] = home[0] + a * R; pos[i * 3 + 1] = home[1] + b * R; pos[i * 3 + 2] = home[2] + d * R * 1.3; vel[i * 3] = (Math.random() - 0.5) * v0; vel[i * 3 + 1] = (Math.random() - 0.5) * v0; vel[i * 3 + 2] = v0 * (0.6 + Math.random() * 0.4); }
  let zlo = 1e9, zhi = -1e9; colony.rows.forEach((r) => { zlo = Math.min(zlo, r.p[2]); zhi = Math.max(zhi, r.p[2]); }); const delay = {}, school = 3.5, gather = 4.5, hold = 3, stag = 2.4, fuse = 2.2; colony.rows.forEach((r) => (delay[r.id] = clamp01((zhi - r.p[2]) / Math.max(1e-6, zhi - zlo)) * stag));
  colony.swarm = { t0: now, last: now, N, seats, map: null, pos, vel, T: new Float32Array(N * 3), G: { mesh, g, iPos, iQuat, iSP }, hearts, tau, tp: tad.prisms[0], school, gather, gap, tFuse: school + gather + hold, fuse, total: school + gather + hold + stag + fuse + 0.2, delay, R, v0, home, sep: tau * 9, err: -1 };
  st.log = `${N} tadpoles, each one crystal with one prism: as many as a ${sp.name.toLowerCase()} has prisms. They school, take the ${sp.name.toLowerCase()}'s shape, and become it.`; paint(); return { tadpoles: N, prisms: N, crystals: c };
}
function stepSwarm(time, W) {
  const N = W.N, el = time - W.t0, dt = Math.min(0.05, Math.max(0, time - W.last)), g = ease((el - W.school) / W.gather), tp = W.tp, tau = W.tau, off = tp.at[2] * tau, pos = W.pos, vel = W.vel, T = W.T; W.last = time;
  for (let i = 0; i < N; i++) { const s = W.seats[i]; prismWorld(s.r, s.p, cV); T[i * 3] = cV.x; T[i * 3 + 1] = cV.y; T[i * 3 + 2] = cV.z; }
  if (!W.map && el >= W.school) {      /* each tadpole takes one seat: the front of the school takes the front of the body */
    const idx = Array.from({ length: N }, (_, i) => i), a = idx.slice().sort((i, j) => pos[j * 3 + 2] - pos[i * 3 + 2]), b = idx.slice().sort((i, j) => T[j * 3 + 2] - T[i * 3 + 2]); W.map = new Int32Array(N); for (let k = 0; k < N; k++) W.map[a[k]] = b[k]; }
  const map = W.map;
  if (g < 1 && dt > 0) {      /* a plain school: keep together, keep apart, go the same way, and turn round the middle */
    let mx = 0, my = 0, mz = 0; for (let i = 0; i < N; i++) { mx += vel[i * 3]; my += vel[i * 3 + 1]; mz += vel[i * 3 + 2]; } mx /= N; my /= N; mz /= N; const rs = W.sep, H = W.home;
    for (let i = 0; i < N; i++) { const o = i * 3, px = pos[o], py = pos[o + 1], pz = pos[o + 2]; let ax = (H[0] - px) * 0.9 + (mx - vel[o]) * 0.5 - (py - H[1]) * 0.8, ay = (H[1] - py) * 0.9 + (my - vel[o + 1]) * 0.5 + (px - H[0]) * 0.8, az = (H[2] - pz) * 0.5 + (mz - vel[o + 2]) * 0.5;
      for (let j = 0; j < N; j++) { if (j === i) continue; const q = j * 3, dx = px - pos[q], dy = py - pos[q + 1], dz2 = pz - pos[q + 2], d2 = dx * dx + dy * dy + dz2 * dz2; if (d2 < rs * rs && d2 > 1e-6) { const d = Math.sqrt(d2), k = (rs - d) / d * 6; ax += dx * k; ay += dy * k; az += dz2 * k; } }
      if (map) { const m = map[i] * 3; ax += ((T[m] - px) * 4 - vel[o] * 2.5) * g * 3; ay += ((T[m + 1] - py) * 4 - vel[o + 1] * 2.5) * g * 3; az += ((T[m + 2] - off - pz) * 4 - vel[o + 2] * 2.5) * g * 3; }
      vel[o] += ax * dt; vel[o + 1] += ay * dt; vel[o + 2] += az * dt; const sp = Math.hypot(vel[o], vel[o + 1], vel[o + 2]), hi = W.v0 * 1.5; if (sp > hi) { vel[o] *= hi / sp; vel[o + 1] *= hi / sp; vel[o + 2] *= hi / sp; } }
    for (let i = 0; i < N * 3; i++) pos[i] += vel[i] * dt; }
  let err = 0;
  for (let i = 0; i < N; i++) { const o = i * 3, m = map ? map[i] : -1, s = m >= 0 ? W.seats[m] : null, h = s ? s.r.wh || 0 : 0; let x = pos[o], y = pos[o + 1], z = pos[o + 2];
    cD.set(vel[o], vel[o + 1], vel[o + 2]); if (cD.lengthSq() < 1e-9) cD.set(0, 0, 1); cD.normalize();
    if (s) { x += (T[m * 3] - x) * g; y += (T[m * 3 + 1] - y) * g; z += (T[m * 3 + 2] - off - z) * g; cD.multiplyScalar(1 - g); cD.z += g; if (cD.lengthSq() < 1e-9) cD.set(0, 0, 1); cD.normalize(); }
    cQ.setFromUnitVectors(ZAX, cD); writeInst(W.G, i, x, y, z, cQ, tau * Math.max(0, 1 - h), i * 0.61, 1);
    cV.set(s ? kl(x, s.r.P[0], h) : x, s ? kl(y, s.r.P[1], h) : y, s ? kl(z, s.r.P[2], h) : z); cS.setScalar(Math.max(1e-4, tau * LD.heart * 1.02 * (1 - h))); cM.compose(cV, cQ, cS); cM.toArray(W.hearts.instanceMatrix.array, i * 16);
    cV.set(0, 0, off).applyQuaternion(cQ); cV.x += x; cV.y += y; cV.z += z; cQ2.set(tp.q[0], tp.q[1], tp.q[2], tp.q[3]).premultiply(cQ); cS.set(tp.size[0], tp.size[1], tp.size[2]).multiplyScalar(tau);
    if (s) { if (g >= 1) err = Math.max(err, Math.hypot(cV.x - T[m * 3], cV.y - T[m * 3 + 1], cV.z - T[m * 3 + 2]));
      if (h > 0) { const p = s.p; cV.set(kl(cV.x, T[m * 3], h), kl(cV.y, T[m * 3 + 1], h), kl(cV.z, T[m * 3 + 2], h)); cQ.set(p.q[0], p.q[1], p.q[2], p.q[3]); cQ3.copy(s.r.Qn).multiply(cQ); cQ2.slerp(cQ3, h); cS.set(kl(tp.size[0] * tau, p.size[0] * s.r.S, h), kl(tp.size[1] * tau, p.size[1] * s.r.S, h), kl(tp.size[2] * tau, p.size[2] * s.r.S, h)); } }
    putPrism(s && h > 0.5 && (st.el === 'Charge' || isSting(s.p))); }
  W.hearts.count = N; W.hearts.instanceMatrix.needsUpdate = true; if (g >= 1) W.err = err; W.g = g;
}
/* the size cards: which kind a body becomes at each size, and the swarm */
function tierExtras() { const host = $('tiers'); if (!host || !CD || !CD.species) return; const tiers = LD.tiers.filter((t) => t.name !== 'Small'), low = tiers.reduce((a, t) => (!a || t.crystals[0] < a.crystals[0] ? t : a), null);
  host.querySelectorAll('.tier').forEach((card, i) => { const t = tiers[i]; if (!t) return; const keys = Object.keys(CD.species).filter((k) => CD.species[k].tier === t.name); if (!keys.length) return;
    if (keys.length > 1) { const lab = document.createElement('label'); lab.style.cssText = 'display:block;margin-top:8px;font-size:13px'; lab.innerHTML = `A body that changes into this size becomes <select data-tier="${t.name}" aria-label="Which ${t.name} kind a body becomes" style="max-width:100%"><option value="">the kind its members travel least to reach</option>${keys.map((k) => `<option value="${k}">${CD.species[k].name}</option>`).join('')}</select>`; card.appendChild(lab); lab.querySelector('select').addEventListener('change', (e) => { st.kindPick[t.name] = e.target.value; }); }
    if (t === low) { const b = document.createElement('div'); b.className = 'seg'; b.innerHTML = keys.map((k) => `<button type="button" data-swarm="${k}">Tadpoles swarm as a ${CD.species[k].name.toLowerCase()}</button>`).join(''); card.appendChild(b); b.addEventListener('click', (e) => { const x = e.target.closest('button'); if (!x) return; e.stopPropagation(); startSwarm(x.dataset.swarm); }); } }); }
setTimeout(() => { tierExtras(); if (window.__ladder) Object.assign(window.__ladder, { changeKind, chooseKind, finishKind, kindCandidates, pairUp, closeUp, smallSpecies, smallIntoColony, kindFromSmall, startSwarm, stepSwarm, finishSwarm, speciesList, keyOfSpecies, setLayout, loseMember, witherer, colonyView: true }); }, 0);
