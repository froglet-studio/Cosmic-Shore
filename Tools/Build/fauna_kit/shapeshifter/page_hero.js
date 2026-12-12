/* ---------- one shapeshifter: a crystal, its prisms, a skin with no fixed form */
let SEED = 20261212; const rnd = () => ((SEED = (SEED * 16807) % 2147483647) / 2147483647);
const HERO = (() => {
  const tank = makeTank($('tank'), 'zin', 'zout', 120), MAXP = 24;
  const skin = skinMesh(1); tank.scene.add(skin.mesh);
  const prisms = new THREE.InstancedMesh(BOX, prismMat(), MAXP); prisms.instanceMatrix.setUsage(THREE.DynamicDrawUsage); prisms.frustumCulled = false; tank.scene.add(prisms);
  for (let i = 0; i < MAXP; i++) prisms.setColorAt(i, COL_HEALTH);
  const crystal = new THREE.Mesh(OCTA, crystalMat()); crystal.scale.setScalar(SS.heart / 2); tank.scene.add(crystal);
  const H = { x: new Float32Array(DIM), V: new Float32Array(NV * 3), C: [0, 0, 0], S: 1, form: -1, shift: null, P: [], held: false, dwell: 0, mode: 'shifter', wire: null, conv: null,
    plan: [], want: -1, near: -1, match: 0, log: '', T: 0, moves: 0, key: '' };
  const M4 = new THREE.Matrix4(), V3 = new THREE.Vector3(), Q4 = new THREE.Quaternion(), S3 = new THREE.Vector3();
  const live = () => H.P.filter((p) => !p.dying);
  const seatW = (k, out) => { out[0] = H.C[0] + H.S * H.V[k * 3]; out[1] = H.C[1] + H.S * H.V[k * 3 + 1]; out[2] = H.C[2] + H.S * H.V[k * 3 + 2]; return out; };
  const TMP = [0, 0, 0];
  function prismOf(f, k, Vf, Cf, Sf) { const p = f.body.prisms[k], ws = f.ws, s = f.seat[k];
    return { seat: s, off: [p.at[0] * ws - (Cf[0] + Sf * Vf[s * 3]), p.at[1] * ws - (Cf[1] + Sf * Vf[s * 3 + 1]), p.at[2] * ws - (Cf[2] + Sf * Vf[s * 3 + 2])],
      q: new THREE.Quaternion(p.q[0], p.q[1], p.q[2], p.q[3]), sz: new THREE.Vector3(p.size[0] * ws, p.size[1] * ws, p.size[2] * ws), kind: p.kind }; }
  function setForm(i) {             /* be form i now, every prism in its designed place */
    const f = F[i]; H.x.set(gen(i)); H.C = centreW(i); H.S = scaleOf(i); H.form = i; H.shift = null; meshOf(H.x, H.V);
    H.P = f.body.prisms.map((_, k) => { const b = prismOf(f, k, H.V, H.C, H.S), at = seatW(b.seat, [0, 0, 0]);
      return { seatA: b.seat, offA: b.off, seatB: b.seat, offB: b.off.slice(), qa: b.q, qb: b.q.clone(), sa: b.sz, sb: b.sz.clone(), kind: b.kind, kindB: b.kind, dying: null,
        pos: new THREE.Vector3(at[0] + b.off[0], at[1] + b.off[1], at[2] + b.off[2]), q: b.q.clone(), sz: b.sz.clone() }; });
    H.mode = 'shifter'; H.near = i; H.match = 1; H.arrive = -1; H.conv = null; if (H.wire) { tank.scene.remove(H.wire.line); H.wire = null; } skin.mesh.visible = true; skin.mat.opacity = 0.95; H.dwell = H.T + 1.2; H.plan = []; fit(true);
  }
  function fit(now) { const f = Math.max(36, H.S * 1.75); tank.view.fit = f; if (now) tank.view.dist = f * tank.view.zk; }
  function go(j, kind, dur) {       /* start a turning line from the state it is in now to form j; prisms take the seats nearest them on the skin */
    const f = F[j], Vb = formV(j), Cb = centreW(j), Sb = scaleOf(j), m = f.body.prisms.length; while (live().length < m) born();
    const L = live(), n = L.length, N = Math.max(n, m), cost = new Float64Array(N * N);
    for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) { seatW(f.seat[k], TMP); cost[i * N + k] = Math.hypot(L[i].pos.x - TMP[0], L[i].pos.y - TMP[1], L[i].pos.z - TMP[2]); }
    const row = hungarian(cost, N);
    L.forEach((p, i) => { const k = row[i]; p.seatA = p.seatB; seatW(p.seatA, TMP); p.offA = [p.pos.x - TMP[0], p.pos.y - TMP[1], p.pos.z - TMP[2]]; p.qa = p.q.clone(); p.sa = p.sz.clone();
      if (k < m) { const b = prismOf(f, k, Vb, Cb, Sb); p.seatB = b.seat; p.offB = b.off; p.qb = b.q; p.sb = b.sz; p.kindB = b.kind; } else die(p, 0.7); });
    H.shift = { xa: H.x.slice(), xb: gen(j), Ca: H.C.slice(), Cb, Sa: H.S, Sb, t: 0, dur: 0, to: j, kind }; H.shift.dur = reduce ? 0.02 : pace(H.shift, dur); H.moves++;
  }
  /* a line takes as long as its longest stride needs: no skin vertex is asked to cross more than STRIDE of the body's length in a thirtieth of a second */
  const STRIDE = 0.06, PA = new Float32Array(NV * 3), PB = new Float32Array(NV * 3), PX = new Float32Array(DIM);
  function pace(sh, base) { const K = 8; let prev = PA, cur = PB, peak = 0, Sp = sh.Sa;
    for (let k = 0; k <= K; k++) { const t = k / K, S = Math.exp((1 - t) * Math.log(sh.Sa) + t * Math.log(sh.Sb)); shiftVec(sh.xa, sh.xb, t, PX); meshOf(PX, cur);
      for (let i = 0; i < NV * 3; i += 3) for (let d = 0; d < 3; d++) cur[i + d] = (1 - t) * sh.Ca[d] + t * sh.Cb[d] + S * cur[i + d];
      if (k) { let m = 0; for (let i = 0; i < NV * 3; i += 3) { const dx = cur[i] - prev[i], dy = cur[i + 1] - prev[i + 1], dz = cur[i + 2] - prev[i + 2], q = dx * dx + dy * dy + dz * dz; if (q > m) m = q; } peak = Math.max(peak, Math.sqrt(m) * K / Math.min(S, Sp)); }
      Sp = S; const sw = prev; prev = cur; cur = sw; }
    return Math.max(base, peak * 1.5 / (30 * STRIDE)); }
  function die(p, dur) { const l = p.pos.length() || 1; p.dying = { t: 0, dur: reduce ? 0.02 : dur, from: p.pos.clone(), dir: p.pos.clone().multiplyScalar(1 / l), sz: p.sz.clone() }; }
  const busy = () => !!(H.shift && H.shift.kind !== 'side') || H.mode !== 'shifter';
  function kill(pi) {
    if (busy()) return false; const L = live(); if (!L.length) return false;
    const p = pi !== undefined && H.P[pi] && !H.P[pi].dying ? H.P[pi] : L.reduce((a, b) => (b.pos.lengthSq() > a.pos.lengthSq() ? b : a));
    const from = H.near >= 0 ? H.near : H.form; die(p, 0.7);
    if (L.length === 1) { H.mode = 'dead'; H.conv = { t: 0, dur: reduce ? 0.02 : 1.2 }; H.log = 'Its last prism is gone. With no prism the skin has nothing to hold and it comes apart.'; H.plan = []; return true; }
    const r = F[from].down; if (!r) return true;
    H.log = `A prism dies: ${L.length - 1} left. It turns toward the nearest body with ${L.length - 1} prisms, the ${F[r.to].name}${r.viable ? '' : ' (no line to a body of that count passes the bar; this is the nearest)'}.`;
    go(r.to, 'down', 1.6); return true;
  }
  function born() { const d = new THREE.Vector3(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).normalize().multiplyScalar(H.S * 1.4), q = new THREE.Quaternion(), sz = new THREE.Vector3(0.6, 0.6, 0.6);
    H.P.push({ seatA: 0, offA: [0, 0, 0], seatB: 0, offB: [0, 0, 0], qa: q, qb: q.clone(), sa: sz, sb: sz.clone(), kind: 'health', kindB: 'health', dying: null, pos: d, q: q.clone(), sz: sz.clone() }); }
  function feed() {
    if (busy()) return false; const n = live().length, from = H.near >= 0 ? H.near : H.form, r = F[from].up;
    if (!r) { H.log = 'A crystal holds 20 prisms at most. More prisms need more crystals: that is the swarm below.'; return false; }
    born(); H.log = `It takes a prism: ${n + 1} now. It turns toward the nearest body with ${n + 1} prisms, the ${F[r.to].name}.`; go(r.to, 'up', 1.6); return true;
  }
  function convert() {
    if (H.mode !== 'shifter' || (H.shift && H.shift.kind !== 'side') || H.match < MATCH_MIN || H.near < 0) return false;
    H.plan = []; H.log = `Held at ${Math.round(H.match * 100)}% ${F[H.near].name}: the skin sets.`; go(H.near, 'convert', 0.9); return true;
  }
  /* the lines a steered shapeshifter may take: each form's own lines down, up and sideways, either way along them */
  const ADJ = F.map(() => new Set());
  SMALL.forEach((i) => { const f = F[i]; [...(f.adj || []), ...(f.ups || []), ...(f.downs || []), ...(f.side || [])].forEach((j) => { ADJ[i].add(j); ADJ[j].add(i); }); });
  function route(a, b) { const prev = new Int32Array(F.length).fill(-2); prev[a] = -1; const q = [a];
    while (q.length) { const i = q.shift(); if (i === b) break; for (const j of ADJ[i]) if (prev[j] === -2) { prev[j] = i; q.push(j); } }
    if (prev[b] === -2) return null; const path = []; for (let i = b; i !== a; i = prev[i]) path.unshift(i); return path; }
  function steer(to) { if (H.mode !== 'shifter') return false; const from = H.shift ? H.shift.to : (H.near >= 0 ? H.near : H.form), p = route(from, to);
    if (!p) { H.log = `No line that passes the bar leads from here to the ${F[to].name}.`; return false; }
    H.plan = p; H.want = to; H.held = false; H.log = p.length ? `Steering to the ${F[to].name}: ${p.length} change${p.length > 1 ? 's' : ''}, by ${p.map((i) => F[i].name).join(', ')}.` : `It is already in the ${F[to].name}'s state.`; if (!p.length) H.held = true; return true; }
  function advancePlan() {
    if (!H.plan.length || (H.shift && H.shift.kind !== 'side') || H.mode !== 'shifter') return;
    if (H.shift && H.shift.kind === 'side' && H.shift.steered) return;
    const next = H.plan.shift(), n = live().length, d = F[next].count - n;
    if (d > 0) born(); else if (d < 0) { const L = live(); die(L.reduce((a, b) => (b.pos.lengthSq() > a.pos.lengthSq() ? b : a)), 0.7); }
    go(next, d > 0 ? 'up' : d < 0 ? 'down' : 'side', d ? 1.3 : 1.8); if (!d) H.shift.steered = true;
    if (!H.plan.length) H.arrive = next;
  }
  function step(dt) {
    H.T += dt;
    const sh = H.shift;
    if (sh) { if (!(H.held && sh.kind === 'side' && !sh.steered)) sh.t += dt / sh.dur;
      const e = ease(sh.t); shiftVec(sh.xa, sh.xb, e, H.x); for (let d = 0; d < 3; d++) H.C[d] = (1 - e) * sh.Ca[d] + e * sh.Cb[d]; H.S = Math.exp((1 - e) * Math.log(sh.Sa) + e * Math.log(sh.Sb));
      if (sh.t >= 1) { H.x.set(sh.xb); H.C = sh.Cb.slice(); H.S = sh.Sb; H.form = sh.to; H.shift = null; H.dwell = H.T + 1.0; fit(false);
        H.P.forEach((p) => { if (!p.dying) { p.seatA = p.seatB; p.offA = p.offB; p.qa = p.qb; p.sa = p.sb; p.kind = p.kindB; } });
        if (sh.kind === 'convert') { H.wire = wireOf(sh.to); tank.scene.add(H.wire.line); H.mode = 'converting'; H.conv = { t: 0, dur: reduce ? 0.02 : 1.4 }; }
        else if (H.arrive === sh.to && !H.plan.length) { H.arrive = -1; H.held = true; H.log = `It is in the ${F[sh.to].name}'s state and held there. Convert it.`; } } }
    else if (H.mode === 'shifter' && !H.plan.length && !H.held && H.T >= H.dwell) { const side = F[H.form].side || []; if (side.length) go(side[Math.floor(rnd() * side.length)], 'side', 3.2); else H.dwell = H.T + 5; }
    advancePlan();
    meshOf(H.x, H.V);
    const e = H.shift ? ease(H.shift.t) : 1, A = [0, 0, 0], B = [0, 0, 0];
    for (const p of H.P) {
      if (p.dying) { p.dying.t += dt / p.dying.dur; const u = Math.min(1, p.dying.t); p.pos.copy(p.dying.from).addScaledVector(p.dying.dir, 26 * u); p.sz.copy(p.dying.sz).multiplyScalar(1 - u); continue; }
      seatW(p.seatA, A); seatW(p.seatB, B);
      p.pos.set((1 - e) * (A[0] + p.offA[0]) + e * (B[0] + p.offB[0]), (1 - e) * (A[1] + p.offA[1]) + e * (B[1] + p.offB[1]), (1 - e) * (A[2] + p.offA[2]) + e * (B[2] + p.offB[2]));
      p.q.copy(p.qa).slerp(p.qb, e); p.sz.copy(p.sa).lerp(p.sb, e);
    }
    H.P = H.P.filter((p) => !(p.dying && p.dying.t >= 1));
    if (H.conv) { H.conv.t += dt / H.conv.dur; if (H.conv.t >= 1) { if (H.mode === 'converting') { H.mode = 'normal'; H.log = `It is a ${F[H.form].name} now: a normal fauna with one fixed form, as the species was designed. Its ${F[H.form].count} prisms kept their places.`; } H.conv.t = 1; } }
    /* which species it reads as: the nearest among bodies with its prism count */
    const n = live().length, cand = BYCOUNT[n] || []; let best = -1, bd = Infinity;
    if (H.mode === 'shifter') for (const j of cand) { const d = gdist(H.x, j); if (d < bd) { bd = d; best = j; } }
    H.near = H.mode === 'shifter' ? best : H.form; H.match = H.mode === 'shifter' ? (best < 0 ? 0 : Math.max(0, 1 - bd / D_STATE)) : 1;
  }
  const DV = new Float32Array(NV * 3);
  function draw() {
    DV.set(H.V); shimmer(DV, H.T, reduce || H.mode !== 'shifter' ? 0 : 0.3);
    const pos = skin.pos, S = H.S, C = H.C; for (let i = 0; i < NV; i++) { pos[i * 3] = C[0] + S * DV[i * 3]; pos[i * 3 + 1] = C[1] + S * DV[i * 3 + 1]; pos[i * 3 + 2] = C[2] + S * DV[i * 3 + 2]; }
    skin.geo.attributes.position.needsUpdate = true;
    skin.mat.emissive.setHSL(0.74 + 0.1 * Math.sin(H.T * 0.35), 0.8, 0.2);
    const c = H.conv ? H.conv.t : 0;
    if (H.mode === 'converting' || H.mode === 'normal') { skin.mat.opacity = 0.95 * (1 - c); skin.mesh.visible = c < 1; if (H.wire) { H.wire.mat.opacity = 0.9 * c; H.wire.step(H.T); } }
    else if (H.mode === 'dead') { skin.mat.opacity = 0.95 * (1 - c); skin.mesh.visible = c < 1; }
    crystal.visible = H.mode !== 'dead' || c < 1; crystal.scale.setScalar(SS.heart / 2 * (H.mode === 'dead' ? 1 - c : 1)); crystal.rotation.y = H.T * 0.4;
    let k = 0; for (const p of H.P) { if (k >= MAXP) break; M4.compose(p.pos, p.q, S3.set(Math.max(p.sz.x, 1e-4), Math.max(p.sz.y, 1e-4), Math.max(p.sz.z, 1e-4))); prisms.setMatrixAt(k, M4); prisms.setColorAt(k, (H.shift && ease(H.shift.t) > 0.5 ? p.kindB : p.kind) === 'danger' ? COL_DANGER : COL_HEALTH); k++; }
    prisms.count = k; prisms.instanceMatrix.needsUpdate = true; if (prisms.instanceColor) prisms.instanceColor.needsUpdate = true;
    tank.render();
  }
  const ray = new THREE.Raycaster();
  tank.view.onClick = (x, y) => { ray.setFromCamera({ x, y }, tank.cam); prisms.updateMatrixWorld(); const hit = ray.intersectObject(prisms)[0]; if (hit && hit.instanceId !== undefined) { if (kill(hit.instanceId)) paint(true); } };
  function paint(force) {
    const n = live().length, nm = H.near >= 0 ? F[H.near].name : '', pct = Math.round(H.match * 100), ok = H.mode === 'shifter' && H.match >= MATCH_MIN && !(H.shift && H.shift.kind !== 'side');
    const key = [H.mode, n, H.near, pct, ok, H.log, H.held, busy()].join('|'); if (key === H.key && !force) return; H.key = key;
    $('hName').textContent = H.mode === 'normal' ? F[H.form].name : H.mode === 'dead' ? 'Gone' : 'Shapeshifter';
    $('hSub').textContent = H.mode === 'normal' ? `a normal fauna, ${n} prisms` : H.mode === 'dead' ? 'no prisms left' : `${n} prism${n === 1 ? '' : 's'}, reads nearest the ${nm}`;
    $('hBig').textContent = H.mode === 'normal' ? `${F[H.form].name}, fixed` : H.mode === 'dead' ? 'Gone' : H.mode === 'converting' ? 'Setting...' : `${pct}% ${nm}`;
    $('hMatchTxt').textContent = H.mode === 'shifter' ? (ok ? 'In the right state: it can be converted now.' : `The right state is ${Math.round(MATCH_MIN * 100)}% or more of one species, with that species' prism count.`) : H.mode === 'normal' ? 'It no longer shifts. From here it lives and dies as the ladder says.' : '';
    const me = $('hMeter'); me.firstElementChild.style.width = (H.mode === 'shifter' ? pct : H.mode === 'dead' ? 0 : 100) + '%'; me.classList.toggle('ok', ok || H.mode === 'normal' || H.mode === 'converting');
    $('convert').disabled = !ok; $('kill').disabled = busy(); $('feed').disabled = busy(); $('hold').disabled = H.mode !== 'shifter'; $('hold').setAttribute('aria-pressed', String(H.held)); $('hold').textContent = H.held ? 'Let it drift' : 'Hold it still';
    $('steer').disabled = H.mode !== 'shifter'; $('stop').disabled = !H.plan.length;
    $('hLog').textContent = H.log; $('hStat').textContent = H.mode === 'normal' && H.wire ? `the species' own wire, ${H.wire.verts.toLocaleString()} wire points` : `${NV.toLocaleString()} skin vertices, the same ones through every change`;
    let h = ''; for (let c = 1; c <= 20; c++) { const fs = BYCOUNT[c] || [], here = c === n && H.mode !== 'dead', shown = fs.slice().sort((a, b) => (a === H.near ? -1 : b === H.near ? 1 : 0)).slice(0, 3);
      h += `<div class="rung"${here ? ' aria-current="true"' : ''} title="${fs.map((i) => F[i].name).join(', ')}"><b>${c}</b><span>${shown.map((i) => (i === H.near && here ? `<em>${F[i].name}</em>` : F[i].name)).join(', ')}${fs.length > 3 ? ` +${fs.length - 3}` : ''}</span></div>`; }
    $('rail').innerHTML = h;
  }
  $('kill').addEventListener('click', () => { kill(); paint(true); }); $('feed').addEventListener('click', () => { feed(); paint(true); });
  $('hold').addEventListener('click', () => { H.held = !H.held; H.plan = []; H.log = H.held ? 'Held: an artifact stills the skin where it is. It still answers to prisms.' : 'Let go: it drifts between the bodies of its prism count again.'; paint(true); });
  $('convert').addEventListener('click', () => { convert(); paint(true); });
  $('release').addEventListener('click', () => { const pool = SMALL.filter((i) => F[i].count >= 6 && (F[i].side || []).length); setForm(pool[Math.floor(rnd() * pool.length)]); H.held = false; H.log = 'A new shapeshifter. Left alone it drifts between the bodies of its prism count.'; paint(true); });
  $('steer').addEventListener('click', () => { steer(+$('want').value); paint(true); }); $('stop').addEventListener('click', () => { H.plan = []; H.log = 'Stopped steering.'; paint(true); });
  $('want').innerHTML = Object.keys(BYCOUNT).map((c) => `<optgroup label="${c} prism${c === '1' ? '' : 's'}">` + BYCOUNT[c].slice().sort((a, b) => F[a].name.localeCompare(F[b].name)).map((i) => `<option value="${i}">${F[i].name}</option>`).join('') + '</optgroup>').join('');
  const start = formIdx('Shark') >= 0 ? formIdx('Shark') : SMALL[0]; setForm(start); $('want').value = String(formIdx('Seahorse') >= 0 ? formIdx('Seahorse') : start);
  H.log = 'Left alone it drifts between the bodies of its prism count. Kill or feed a prism and it turns toward the nearest body with the new count.';
  return { H, tank, setForm, go, kill, feed, convert, steer, route, step, draw, paint, live, ADJ, skin, prisms };
})();
