/* ---------- a swarm of tadpoles draws a giant's outline with a learned automaton, then becomes the giant */
const SWARM = (() => {
  const tank = makeTank($('tank2'), 'zin2', 'zout2', 1500); tank.view.pitch = 1.0; tank.view.yaw = 0.5;
  if (!SW) { $('sLog').textContent = 'The swarm automaton is not in this build.'; return { step() {}, draw() { tank.render(); }, S: { state: 'none' } }; }
  const nca = makeSwarmNCA(SW), Hn = SW.h, Wn = SW.w, NCELL = Hn * Wn, CAP = 460, TAD = formIdx('Tadpole'), tf = F[TAD];
  const TG = SW.targets.map((t) => ({ ...t, a: new Uint8Array(b64bytes(t.alpha)) }));
  const S = { state: 'swarm', goal: 0, T: 0, acc: 0, ticks: 0, n: 0, u: TG[0].u_per_cell, ca: TG[0].centre[0], cb: TG[0].centre[1], log: '', key: '', kept: 0, fuse: null, members: [], fused: [], speed: 1, stepsPerSec: 10, K: null };
  const px = new Float32Array(CAP * 3), pv = new Float32Array(CAP * 3), alive = new Uint8Array(CAP), slot = new Int32Array(CAP).fill(-1), ph = new Float32Array(CAP), hy = new Float32Array(CAP), orb = new Float32Array(CAP);
  const owner = new Int32Array(NCELL).fill(-1), cellOn = new Uint8Array(NCELL), edt = new Float32Array(NCELL);
  /* a tadpole: its skin from its genome (every third ring: 460 of them are drawn), its one prism, its crystal */
  const tV = formV(TAD), tC = centreW(TAD), tS = scaleOf(TAD);
  const tgeo = new THREE.BufferGeometry(); { const p = new Float32Array(NV * 3); for (let i = 0; i < NV; i++) for (let d = 0; d < 3; d++) p[i * 3 + d] = tC[d] + tS * tV[i * 3 + d]; tgeo.setAttribute('position', new THREE.BufferAttribute(p, 3)); tgeo.setIndex(trisFor(3)); }
  const tmat = new THREE.MeshStandardMaterial({ color: 0xc9a2ff, emissive: 0x3a1c70, emissiveIntensity: 0.9, roughness: 0.3, metalness: 0.3, side: THREE.DoubleSide, flatShading: true });
  const inst = (geo, mat, n) => { const m = new THREE.InstancedMesh(geo, mat, n); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; tank.scene.add(m); return m; };
  const tSkin = inst(tgeo, tmat, CAP), tCrys = inst(OCTA, crystalMat(), CAP), gPrism = inst(BOX, prismMat(), CAP), mCrys = inst(OCTA, crystalMat(), 16);
  const tp = tf.body.prisms[0], tpM = new THREE.Matrix4().compose(new THREE.Vector3(...tp.at.map((v) => v * tf.ws)), new THREE.Quaternion(...tp.q), new THREE.Vector3(...tp.size.map((v) => v * tf.ws)));
  const HEART = SS.heart / 2;
  /* every tadpole is also a light, so the swarm reads from any distance */
  const gpos = new Float32Array(CAP * 3), gcol = new Float32Array(CAP * 3), ggeo = new THREE.BufferGeometry(); ggeo.setAttribute('position', new THREE.BufferAttribute(gpos, 3)); ggeo.setAttribute('color', new THREE.BufferAttribute(gcol, 3));
  const glow = new THREE.Points(ggeo, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uPx: { value: 1 } },
    vertexShader: 'uniform float uPx; attribute vec3 color; varying vec3 vC; void main(){ vC = color; vec4 mv = modelViewMatrix * vec4(position,1.0); gl_Position = projectionMatrix * mv; gl_PointSize = max(4.0 * uPx, 12500.0 * uPx / -mv.z); }',
    fragmentShader: 'varying vec3 vC; void main(){ vec2 d = gl_PointCoord - 0.5; float r = length(d) * 2.0; float a = smoothstep(1.0, 0.0, r); gl_FragColor = vec4(mix(vC, vec3(1.0), a * a * a * 0.7), a * a * 0.9); }' }));
  glow.frustumCulled = false; tank.scene.add(glow);
  const giant = new THREE.Group(); tank.scene.add(giant);
  const M4 = new THREE.Matrix4(), M4b = new THREE.Matrix4(), P3 = new THREE.Vector3(), Q4 = new THREE.Quaternion(), Q4b = new THREE.Quaternion(), S3 = new THREE.Vector3(), D3 = new THREE.Vector3(), Z = new THREE.Vector3(0, 0, 1);
  function spawn(k) { let made = 0; for (let i = 0; i < CAP && made < k; i++) if (!alive[i] && !S.fused.some((f) => f.ti === i)) { const a = rnd() * 6.283, r = 420 + rnd() * 260;
    alive[i] = 1; slot[i] = -1; px[i * 3] = S.cb + Math.sin(a) * r * 0.6; px[i * 3 + 1] = (rnd() - 0.5) * 120; px[i * 3 + 2] = S.ca + Math.cos(a) * r; pv[i * 3] = pv[i * 3 + 1] = pv[i * 3 + 2] = 0; ph[i] = rnd() * 6.283; hy[i] = rnd() * 2 - 1; orb[i] = a; made++; }
    return made; }
  const count = () => { let n = 0; for (let i = 0; i < CAP; i++) n += alive[i]; return n; };
  const slotted = () => { let n = 0; for (let i = 0; i < CAP; i++) if (alive[i] && slot[i] >= 0) n++; return n; };
  function cellWorld(cell, i, out) { const r = Math.floor(cell / Wn), c = cell - r * Wn; out.set(-(r + 0.5 - Hn / 2) * S.u + S.cb, hy[i] * Math.max(0, edt[cell] - 0.5) * S.u * 0.8, (c + 0.5 - Wn / 2) * S.u + S.ca); return out; }
  function refresh() {             /* which cells hold a tadpole now; free cells call the nearest loose tadpole */
    const th = SW.cell_threshold || 0.5; const st = nca.state;
    for (let p = 0; p < NCELL; p++) { cellOn[p] = st[3 * NCELL + p] > th ? 1 : 0; edt[p] = cellOn[p] ? 99 : 0; }
    for (let r = 0; r < Hn; r++) for (let c = 0; c < Wn; c++) { const p = r * Wn + c; if (!cellOn[p]) continue; edt[p] = Math.min(edt[p], (r ? edt[p - Wn] : 0) + 1, (c ? edt[p - 1] : 0) + 1); }
    for (let r = Hn - 1; r >= 0; r--) for (let c = Wn - 1; c >= 0; c--) { const p = r * Wn + c; if (!cellOn[p]) continue; edt[p] = Math.min(edt[p], (r < Hn - 1 ? edt[p + Wn] : 0) + 1, (c < Wn - 1 ? edt[p + 1] : 0) + 1); }
    for (let p = 0; p < NCELL; p++) { const o = owner[p]; if (o >= 0 && (!cellOn[p] || !alive[o] || slot[o] !== p)) { if (alive[o] && slot[o] === p) slot[o] = -1; owner[p] = -1; } }
    const loose = []; for (let i = 0; i < CAP; i++) if (alive[i] && slot[i] < 0) loose.push(i);
    for (let p = 0; p < NCELL && loose.length; p++) { if (!cellOn[p] || owner[p] >= 0) continue; cellWorld(p, loose[0], P3); let best = 0, bd = Infinity;
      for (let k = 0; k < loose.length; k++) { const i = loose[k], d = (px[i * 3] - P3.x) ** 2 + (px[i * 3 + 2] - P3.z) ** 2; if (d < bd) { bd = d; best = k; } }
      const i = loose.splice(best, 1)[0]; owner[p] = i; slot[i] = p; }
  }
  function bite(r, c) {            /* something takes a piece: the cells die and the tadpoles in them with them */
    if (S.state !== 'swarm') return 0; const on = []; for (let p = 0; p < NCELL; p++) if (cellOn[p]) on.push(p); if (!on.length) return 0;
    if (r === undefined) { const far = on.filter((p) => Math.abs(Math.floor(p / Wn) - SW.seed[0]) + Math.abs((p % Wn) - SW.seed[1]) > 5), p = (far.length ? far : on)[Math.floor(rnd() * (far.length || on.length))]; r = Math.floor(p / Wn); c = p % Wn; }
    let dead = 0; for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) { if (i * i + j * j > 12.5) continue; const rr = r + i, cc = c + j; if (rr < 0 || cc < 0 || rr >= Hn || cc >= Wn) continue; const p = rr * Wn + cc;
      if (rr === SW.seed[0] && cc === SW.seed[1]) continue; nca.kill(rr, cc); const o = owner[p]; if (o >= 0) { alive[o] = 0; slot[o] = -1; owner[p] = -1; dead++; } }
    refresh(); return dead;
  }
  /* the automaton has no sense of place, so a grown body creeps (about a cell in 3,000 steps). When the whole body stands most of a cell off its outline it is moved back one cell, its tadpoles with it */
  const TC = TG.map((t) => { let n = 0, r = 0, c = 0, r0 = Hn, r1 = 0, c0 = Wn, c1 = 0; for (let p = 0; p < NCELL; p++) if (t.a[p] > 127) { const rr = Math.floor(p / Wn), cc = p % Wn; n++; r += rr; c += cc; r0 = Math.min(r0, rr); r1 = Math.max(r1, rr); c0 = Math.min(c0, cc); c1 = Math.max(c1, cc); } return { r: r / n, c: c / n, ext: Math.max(r1 - r0, c1 - c0) + 1 }; });
  const own2 = new Int32Array(NCELL);
  function keepStation() { const st = nca.state, g = TG[S.goal]; let n = 0, sr = 0, sc = 0; for (let p = 0; p < NCELL; p++) if (st[3 * NCELL + p] > 0.5) { n++; sr += Math.floor(p / Wn); sc += p % Wn; }
    if (!n || Math.abs(n - g.cells) > 0.03 * g.cells) return 0; const dr = TC[S.goal].r - sr / n, dc = TC[S.goal].c - sc / n;
    const mr = Math.abs(dr) >= 0.75 && Math.abs(dr) <= 3 ? Math.sign(dr) : 0, mc = Math.abs(dc) >= 0.75 && Math.abs(dc) <= 3 ? Math.sign(dc) : 0; if (!mr && !mc) return 0;
    nca.shift(mr, mc); own2.fill(-1); for (let p = 0; p < NCELL; p++) { const o = owner[p]; if (o < 0) continue; const r = Math.floor(p / Wn) + mr, c = (p % Wn) + mc; if (r < 0 || c < 0 || r >= Hn || c >= Wn) { slot[o] = -1; continue; } own2[r * Wn + c] = o; slot[o] = r * Wn + c; }
    owner.set(own2); S.kept++; return 1; }
  function tick(n) { for (let k = 0; k < n; k++) { nca.step(1); S.ticks++; if (S.ticks % 20 === 0) keepStation(); } refresh(); }
  const colonyOf = (g) => (SS.colonies || {})[SW.goals[g]] || null;
  const need = (K) => K.stations.reduce((a, st) => a + F[st.form].count, 0);
  function ready() { const K = colonyOf(S.goal); if (!K || S.state !== 'swarm') return false; const cells = nca.cells(), n = count(); return n >= need(K) && cells >= 0.9 * TG[S.goal].cells && slotted() >= 0.9 * Math.min(cells, n); }
  function stationPose(st, K, T, out) {   /* colony.MOTION_FORMULA: where a member is at time T */
    const mo = st.mo, f = K.motion.frequency_hz || 0.5, x = f * T - mo.lag, w = reduce ? 0 : Math.sin(2 * Math.PI * x);
    out.p.set(st.p[0] + mo.a[0] * w, st.p[1] + mo.a[1] * w, st.p[2] + mo.a[2] * w); out.q.set(st.q[0], st.q[1], st.q[2], st.q[3]);
    if (mo.tilt && !reduce) { Q4b.setFromAxisAngle(D3.set(mo.hinge[0], mo.hinge[1], mo.hinge[2]), mo.tilt * Math.cos(2 * Math.PI * (mo.tilt_lag === undefined ? x : f * T - mo.tilt_lag))); out.q.premultiply(Q4b); }
    let sq = mo.sq[0]; if (mo.sq[0] !== mo.sq[1] && !reduce) { const share = K.motion.squeeze_share || 0.33, xx = ((x % 1) + 1) % 1, k = xx < share ? xx / share : 1 - (xx - share) / (1 - share); sq = mo.sq[0] - (mo.sq[0] - mo.sq[1]) * k * k * (3 - 2 * k); }
    out.s.set(st.s * sq, st.s * sq, st.s); return out; }
  function fuse() {
    if (!ready()) return false; const K = colonyOf(S.goal); S.K = K; S.state = 'fusing'; S.fuse = { t: 0, dur: reduce ? 0.05 : 4.0 }; S.fused = []; giant.rotation.set(0, 0, 0);
    S.members = K.stations.map((st) => { const sk = skinMesh(1), grp = new THREE.Group(); grp.add(sk.mesh); giant.add(grp); return { st, form: st.form, sk, grp, V: new Float32Array(NV * 3), X: new Float32Array(DIM), pose: { p: new THREE.Vector3(), q: new THREE.Quaternion(), s: new THREE.Vector3() }, wire: null }; });
    const seats = []; S.members.forEach((m, mi) => { stationPose(m.st, K, 0, m.pose); M4.compose(m.pose.p, m.pose.q, m.pose.s); F[m.form].body.prisms.forEach((p, k) => { const w = new THREE.Vector3(p.at[0], p.at[1], p.at[2]).applyMatrix4(M4); seats.push({ mi, k, w }); }); });
    seats.sort((a, b) => b.w.lengthSq() - a.w.lengthSq());
    const pool = []; for (let i = 0; i < CAP; i++) if (alive[i]) pool.push(i);
    for (const s of seats) { let best = -1, bd = Infinity; for (let k = 0; k < pool.length; k++) { const i = pool[k], d = (px[i * 3] - s.w.x) ** 2 + (px[i * 3 + 1] - s.w.y) ** 2 + (px[i * 3 + 2] - s.w.z) ** 2 + (slot[i] < 0 ? 1e7 : 0); if (d < bd) { bd = d; best = k; } }
      const ti = pool.splice(best, 1)[0]; S.fused.push({ ti, mi: s.mi, k: s.k, from: new THREE.Vector3(px[ti * 3], px[ti * 3 + 1], px[ti * 3 + 2]), cell: slot[ti] }); alive[ti] = 0; }
    S.log = `${S.fused.length} tadpoles fuse: each gives its one prism, and their ${S.fused.length} crystals merge into ${S.members.length}. Twenty prisms a crystal.`; return true;
  }
  function unfuse() {
    if (S.state !== 'giant') return false;
    for (const f of S.fused) { const m = S.members[f.mi], p = F[m.form].body.prisms[f.k]; M4.compose(m.pose.p, m.pose.q, m.pose.s); P3.set(p.at[0], p.at[1], p.at[2]).applyMatrix4(M4).applyMatrix4(giant.matrixWorld);
      alive[f.ti] = 1; px[f.ti * 3] = P3.x; px[f.ti * 3 + 1] = P3.y; px[f.ti * 3 + 2] = P3.z; pv[f.ti * 3] = pv[f.ti * 3 + 1] = pv[f.ti * 3 + 2] = 0; slot[f.ti] = f.cell; if (f.cell >= 0) owner[f.cell] = f.ti; }
    const n = S.fused.length; clearGiant(); S.state = 'swarm'; refresh(); S.log = `The giant lets go: ${n} prisms are ${n} tadpoles again, each with its own crystal, and they hold the outline.`; return true;
  }
  function clearGiant() { for (const m of S.members) { giant.remove(m.grp); m.sk.geo.dispose(); m.sk.mat.dispose(); if (m.wire) { m.wire.line.geometry.dispose(); m.wire.mat.dispose(); } } S.members = []; S.fused = []; S.fuse = null; mCrys.count = 0; }
  function convert() { if (S.state !== 'giant') return false; S.state = 'converting'; S.fuse = { t: 0, dur: reduce ? 0.05 : 1.8 };
    for (const m of S.members) { m.wire = wireOf(m.form); m.grp.add(m.wire.line); }
    S.log = `The giant sets: it is a ${S.K.name} now, a normal fauna of ${S.members.length} crystals, as the colony was designed.`; return true; }
  function setGoal(g) { if (S.state !== 'swarm') return false; S.goal = g; nca.setGoal(g); S.log = `The swarm is told to be a ${colonyOf(g) ? colonyOf(g).name : SW.goals[g]}: the same tadpoles re-form.`; return true; }
  function scatter() { if (S.state !== 'swarm') return false; nca.reset(); refresh(); S.log = 'Scattered. One tadpole holds the place of the heart and the outline grows again from it, a cell at a time.'; return true; }
  function step(dt) {
    S.T += dt;
    if (S.state === 'swarm') {
      S.acc += dt * S.stepsPerSec * S.speed; let stepped = false; while (S.acc >= 1) { nca.step(1); S.acc -= 1; S.ticks++; if (S.ticks % 20 === 0) keepStation(); stepped = true; if (S.acc > 12) S.acc = 0; }
      const g = TG[S.goal], k = Math.min(1, dt * 1.5); S.u += (g.u_per_cell - S.u) * k; S.ca += (g.centre[0] - S.ca) * k; S.cb += (g.centre[1] - S.cb) * k;
      if (stepped) refresh();
    }
    if (S.fuse) { S.fuse.t = Math.min(1, S.fuse.t + dt / S.fuse.dur); if (S.fuse.t >= 1) { if (S.state === 'fusing') { S.state = 'giant'; S.fuse = null; for (const m of S.members) { m.X.set(gen(m.form)); m.V.set(formV(m.form)); m.C = centreW(m.form); m.Sc = scaleOf(m.form); } } else if (S.state === 'converting') { S.state = 'normal'; S.fuse = null; } } }
    /* tadpoles: a spring to the cell each holds; loose ones circle the body */
    const kS = 7, cS = 5.2, Rx = Hn * S.u * 0.42, Rz = Wn * S.u * 0.58;
    for (let i = 0; i < CAP; i++) { if (!alive[i]) continue; const o = i * 3;
      if (slot[i] >= 0) cellWorld(slot[i], i, P3); else { orb[i] += dt * (0.12 + 0.05 * hy[i]); P3.set(S.cb + Math.sin(orb[i]) * Rx, hy[i] * 70 + 30 * Math.sin(S.T * 0.5 + ph[i]), S.ca + Math.cos(orb[i]) * Rz); }
      pv[o] += (kS * (P3.x - px[o]) - cS * pv[o]) * dt; pv[o + 1] += (kS * (P3.y - px[o + 1]) - cS * pv[o + 1]) * dt; pv[o + 2] += (kS * (P3.z - px[o + 2]) - cS * pv[o + 2]) * dt;
      px[o] += pv[o] * dt; px[o + 1] += pv[o + 1] * dt; px[o + 2] += pv[o + 2] * dt; }
  }
  let flip = 0;
  function draw() {
    const K = S.K, e = S.fuse && S.state === 'fusing' ? ease(S.fuse.t) : 1; let nt = 0, ng = 0;
    for (let i = 0; i < CAP; i++) { if (!alive[i]) continue; const o = i * 3, sp = Math.hypot(pv[o], pv[o + 1], pv[o + 2]);
      if (sp > 4) D3.set(pv[o] / sp, pv[o + 1] / sp, pv[o + 2] / sp); else D3.set(0, 0, 1);
      Q4.setFromUnitVectors(Z, D3); if (!reduce) Q4.multiply(Q4b.setFromAxisAngle(D3.set(0, 1, 0), 0.3 * Math.sin(S.T * 7 + ph[i])));
      M4.compose(P3.set(px[o], px[o + 1], px[o + 2]), Q4, S3.set(1, 1, 1)); tSkin.setMatrixAt(nt, M4); M4b.multiplyMatrices(M4, tpM); gPrism.setMatrixAt(nt, M4b);
      M4.compose(P3, Q4, S3.set(HEART, HEART, HEART)); tCrys.setMatrixAt(nt, M4); gpos[ng * 3] = px[o]; gpos[ng * 3 + 1] = px[o + 1]; gpos[ng * 3 + 2] = px[o + 2];
      /* a tadpole holding a cell takes the colour the automaton gives that cell: which member of the giant it will become (head warm, tail cool) */
      const sl = slot[i]; if (sl >= 0) { const st = nca.state, al = Math.max(0.35, st[3 * NCELL + sl]); gcol[ng * 3] = Math.min(1, Math.max(0.15, st[sl] / al)); gcol[ng * 3 + 1] = Math.min(1, Math.max(0.15, st[NCELL + sl] / al)); gcol[ng * 3 + 2] = Math.min(1, Math.max(0.15, st[2 * NCELL + sl] / al)); } else { gcol[ng * 3] = 0.5; gcol[ng * 3 + 1] = 0.4; gcol[ng * 3 + 2] = 0.78; }
      ng++; nt++; }
    let np = nt, nc = nt, nm = 0;
    if (S.members.length) {
      if (K.motion.roll_hz && !reduce && S.state !== 'fusing') giant.rotation.z = 2 * Math.PI * K.motion.roll_hz * S.T; giant.updateMatrixWorld();
      const conv = S.state === 'converting' ? S.fuse.t : S.state === 'normal' ? 1 : 0;
      S.members.forEach((m, mi) => { stationPose(m.st, K, S.state === 'fusing' ? 0 : S.T, m.pose); m.grp.position.copy(m.pose.p); m.grp.quaternion.copy(m.pose.q); m.grp.scale.copy(m.pose.s).multiplyScalar(S.state === 'fusing' ? 0.05 + 0.95 * e : 1);
        if (S.state === 'fusing') { if ((mi + flip) % 2 === 0 || S.fuse.t >= 1 || !m.Sc) { shiftVec(gen(TAD), gen(m.form), e, m.X); meshOf(m.X, m.V); const Ca = tC, Cb = centreW(m.form); m.C = [0, 1, 2].map((d) => (1 - e) * Ca[d] + e * Cb[d]); m.Sc = Math.exp((1 - e) * Math.log(tS) + e * Math.log(scaleOf(m.form))); } }
        if (conv < 1) { const pos = m.sk.pos, V = m.V; if (S.state !== 'fusing' && !reduce) { DVm.set(V); shimmer(DVm, S.T + mi, 0.22); for (let i = 0; i < NV * 3; i += 3) { pos[i] = m.C[0] + m.Sc * DVm[i]; pos[i + 1] = m.C[1] + m.Sc * DVm[i + 1]; pos[i + 2] = m.C[2] + m.Sc * DVm[i + 2]; } }
          else for (let i = 0; i < NV * 3; i += 3) { pos[i] = m.C[0] + m.Sc * V[i]; pos[i + 1] = m.C[1] + m.Sc * V[i + 1]; pos[i + 2] = m.C[2] + m.Sc * V[i + 2]; }
          m.sk.geo.attributes.position.needsUpdate = true; }
        m.sk.mat.opacity = 0.95 * (S.state === 'fusing' ? e : 1 - conv); m.sk.mesh.visible = conv < 1; m.sk.mat.emissive.setHSL(0.74 + 0.1 * Math.sin(S.T * 0.35 + mi), 0.8, 0.2);
        if (m.wire) { m.wire.mat.opacity = 0.9 * conv; m.wire.step(S.T); }
        m.grp.updateMatrixWorld(); M4.compose(P3.setFromMatrixPosition(m.grp.matrixWorld), Q4.set(0, 0, 0, 1), S3.setScalar(HEART * (S.state === 'fusing' ? e : 1) * 1.6)); mCrys.setMatrixAt(nm++, M4); });
      flip++;
      for (const f of S.fused) { const m = S.members[f.mi], p = F[m.form].body.prisms[f.k];
        M4.compose(P3.set(p.at[0], p.at[1], p.at[2]), Q4.set(p.q[0], p.q[1], p.q[2], p.q[3]), S3.set(p.size[0], p.size[1], p.size[2])); M4b.multiplyMatrices(m.grp.matrixWorld, M4);
        if (S.state === 'fusing') { M4b.decompose(P3, Q4, S3); const s0 = tp.size[0] * tf.ws; P3.lerp(f.from, 1 - e); S3.lerp(D3.set(s0, s0, s0), 1 - e); M4b.compose(P3, Q4, S3);
          const u = 1 - ease(Math.min(1, S.fuse.t * 1.6)); if (u > 0.01) { M4.compose(P3, Q4b.set(0, 0, 0, 1), D3.set(u, u, u)); tSkin.setMatrixAt(nt++, M4); M4.compose(P3.lerp(m.pose.p, e), Q4b, D3.setScalar(HEART * (1 - e))); tCrys.setMatrixAt(nc++, M4); } }
        gPrism.setMatrixAt(np++, M4b); }
    }
    tSkin.count = nt; tCrys.count = nc; gPrism.count = np; mCrys.count = nm; tSkin.instanceMatrix.needsUpdate = tCrys.instanceMatrix.needsUpdate = gPrism.instanceMatrix.needsUpdate = mCrys.instanceMatrix.needsUpdate = true;
    ggeo.setDrawRange(0, ng); ggeo.attributes.position.needsUpdate = true; ggeo.attributes.color.needsUpdate = true; glow.material.uniforms.uPx.value = tank.R.getPixelRatio();
    { const tc = TC[S.goal], ax = -(tc.r + 0.5 - Hn / 2) * S.u + S.cb, az = (tc.c + 0.5 - Wn / 2) * S.u + S.ca;      /* look at the middle of the outline, from far enough to see it and the loose tadpoles round it */
      tank.view.at[0] += (ax - tank.view.at[0]) * 0.1; tank.view.at[2] += (az - tank.view.at[2]) * 0.1; tank.view.fit = Math.max(tc.ext * S.u * 2.0, Wn * S.u * 1.2); } tank.render();
  }
  const DVm = new Float32Array(NV * 3);
  const nctx = $('nca').getContext('2d'), nimg = nctx.createImageData(Wn, Hn);
  function paint(force) {
    const n = count(), sl = slotted(), K = colonyOf(S.goal), rd = ready(), cells = nca.cells(), gname = K ? K.name : SW.goals[S.goal];
    const st = nca.state; for (let p = 0; p < NCELL; p++) { const a = Math.max(0, Math.min(1, st[3 * NCELL + p])); nimg.data[p * 4] = 30 + 225 * Math.max(0, Math.min(1, st[p])); nimg.data[p * 4 + 1] = 20 + 235 * Math.max(0, Math.min(1, st[NCELL + p])); nimg.data[p * 4 + 2] = 40 + 215 * Math.max(0, Math.min(1, st[2 * NCELL + p])); nimg.data[p * 4 + 3] = a > 0.02 ? 255 : 40; }
    nctx.putImageData(nimg, 0, 0);
    const key = [S.state, n, sl, rd, S.goal, S.log, Math.round(cells / 5)].join('|'); if (key === S.key && !force) return; S.key = key;
    const big = S.state === 'swarm' ? `${n} tadpoles` : S.state === 'fusing' ? 'Fusing...' : S.state === 'normal' || S.state === 'converting' ? `${S.K.name}, fixed` : `${S.K.name} shapeshifter`;
    $('sBig').textContent = big; $('sName').textContent = S.state === 'swarm' ? `Swarm drawing a ${gname}` : big;
    const fp = S.fused.length;
    $('sSub2').textContent = S.state === 'swarm' ? `${sl} hold a cell of the outline, ${n - sl} loose. ${n} prisms in ${n} crystals.` + (K ? ` A ${K.name} needs ${need(K)}.` : '') : `${fp} prisms in ${S.members.length} crystals` + (n ? `; ${n} tadpoles alongside.` : '.');
    $('sSub').textContent = S.state === 'swarm' ? `${cells} cells alive of ${TG[S.goal].cells}` : `${S.members.length} members, ${fp} prisms`;
    $('sStat').textContent = S.state === 'swarm' ? 'each light is one tadpole: one prism, one crystal' : S.state === 'normal' ? "the colony's own wire" : `${(S.members.length * NV).toLocaleString()} skin vertices in ${S.members.length} member skins`;
    $('fuse').disabled = !rd; $('fuse').textContent = `Fuse into the ${gname}`; $('sConvert').disabled = S.state !== 'giant'; $('unfuse').disabled = S.state !== 'giant';
    ['bite', 'more', 'scatter'].forEach((id) => ($(id).disabled = S.state !== 'swarm')); $('goals').querySelectorAll('button').forEach((b) => { b.setAttribute('aria-pressed', String(+b.dataset.k === S.goal)); b.disabled = S.state !== 'swarm'; });
    $('sLog').textContent = S.log || (K ? '' : `The ${gname}'s members have no genome in this build, so this swarm cannot fuse yet.`);
  }
  $('goals').innerHTML = SW.goals.map((g, i) => `<button type="button" data-k="${i}">${colonyOf(i) ? colonyOf(i).name : g[0].toUpperCase() + g.slice(1)}</button>`).join('');
  $('goals').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b && setGoal(+b.dataset.k)) paint(true); });
  $('bite').addEventListener('click', () => { const d = bite(); S.log = `Something bites a piece out: ${d} tadpoles die. Their neighbours' cells regrow the outline and loose tadpoles fill it.`; paint(true); });
  $('more').addEventListener('click', () => { const k = spawn(20); S.log = k ? `${k} more tadpoles join and circle until a cell calls them.` : 'The tank holds no more.'; paint(true); });
  $('scatter').addEventListener('click', () => { scatter(); paint(true); });
  $('fuse').addEventListener('click', () => { fuse(); paint(true); }); $('unfuse').addEventListener('click', () => { unfuse(); paint(true); }); $('sConvert').addEventListener('click', () => { convert(); paint(true); });
  const rayS = new THREE.Raycaster(), plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
  tank.view.onClick = (x, y) => { if (S.state !== 'swarm') return; rayS.setFromCamera({ x, y }, tank.cam); if (!rayS.ray.intersectPlane(plane, P3)) return; const r = Math.round(Hn / 2 - 0.5 - (P3.x - S.cb) / S.u), c = Math.round((P3.z - S.ca) / S.u + Wn / 2 - 0.5);
    if (r < 0 || c < 0 || r >= Hn || c >= Wn) return; const d = bite(r, c); if (d) { S.log = `A bite: ${d} tadpoles die. The outline regrows and loose tadpoles fill it.`; paint(true); } };
  spawn(230); tank.view.fit = Math.max(TC[0].ext * S.u * 2.0, Wn * S.u * 1.2); tank.view.dist = tank.view.fit; tank.view.at = [-(TC[0].r + 0.5 - Hn / 2) * S.u + S.cb, 0, (TC[0].c + 0.5 - Wn / 2) * S.u + S.ca];
  S.log = 'One tadpole holds the place of the heart. Each cell that comes alive calls the nearest loose tadpole.';
  return { S, tank, nca, step, draw, paint, tick, keepStation, spawn, bite, fuse, unfuse, convert, setGoal, scatter, ready, count, slotted, alive, slot, px, need, colonyOf, TG };
})();
