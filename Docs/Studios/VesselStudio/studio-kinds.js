/* studio-kinds.js - the MOVEMENT KINDS a vessel recipe can pick (/vessel-studio D40, the vision's B3). Each kind is one
 * way of moving through the HyperSea, written once: its physics step, what a hull contact means to it, how its AI uses it
 * through the sticks and triggers (input-only, D4), its two HUD meters, its hull, its stage visuals and its hub preview.
 * studio-vessel.js runs whichever kind the recipe names; the recipe's `params` are the kind's numbers (every one lab-only,
 * a proposal) and its `elements` say which parameter each of the four elements scales.
 *
 * The ten kinds of the concept fleet (Docs/Studios/CONCEPT_FLEET.md), each a movement players are loving right now:
 *   swing      (round 1)  tether to any prism, pendulum round it, reel in, fling; the Gibbon's round-1 kind, kept for the record
 *   tether     (round 2.1) TIME mode auto-tethers (the Tether prototype) / SPACE mode two tethers; superseded by `web`, kept for the record
 *   web        Gibbon     no engine: elastic webs from both hands, latch on anything, swing and zip like Spider-Man without gravity
 *   ricochet   Flea       bounce off mass; a press inside the window banks momentum (pinball + perfect-landing timing)
 *   soar       Albatross  no engine: dive for speed, spread for lift, ride the updraft over mass (glider / dynamic soaring)
 *   slipstream Remora     fast only in a rival's wake; latch on, get towed, sling past (racing draft)
 *   hover      Dragonfly  omnidirectional thrust, instant strafes, a three-pip dash with i-frames (arena movement)
 *   burrow     Mole       slow in the open, fast INSIDE mass; dig tunnels others can follow (the obstacle is the road)
 *   momentum   Marlin     velocity decoupled from the nose: thrust, retro, flip-and-burn (3D drift / Newtonian)
 *   body       Eel        a segmented body that IS your trail; coil to turn, whip to cut, shed to speed up (snake)
 *   pulse      (round 1)  inhale to charge, release to jet; the Octopus's round-1 kind, kept for the record (the fleet review: a piece of a kit, not a vessel)
 *   tentacle   Octopus    Doctor Octopus: tentacles carry the hull through terrain in reach; prisms passed feed power, LT spends it on a dense tunnel, out of power the Tether's few-prism tether
 *   surface    Gecko      stick to any mass and run along it faster, hop between surfaces (wall-run)
 *   breath     Moon Jelly breathe in (hold), pulse out; slow steady breaths glide further and glow wider; a long breath is a Moonrise (the calm three)
 *   tide       Sea Turtle the course line is a current: tuck in to ride it fast, spread to turn; thread the Rapids clean for a burst (the calm three)
 *   tend       Seahorse   curl the tail round a plant: it grows and calls your crystal in; let go to dart, puff to fend off a rival (the calm three)
 *
 * No THREE at the top level: the hub loads this file for the previews without three.js. ASCII only (served without a
 * charset). Functions receive `ctx` from the engine: THREE, V, Q, lerp, clamp, DEG, axes, steer, move, moveVel, near,
 * nearest, layPrism, removePrism, event, rivals, aimAt, l5, BASE, FLIGHT.
 */
(function () {
  'use strict';
  if (window.VesselStudioKinds) return;
  const K = {};
  const lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const edge = (P, key, v) => { const was = !!P.K[key]; P.K[key] = !!v; return !!v && !was; };   // a press this frame
  const fall = (P, key, v) => { const was = !!P.K[key]; P.K[key] = !!v; return !v && was; };   // a release this frame
  function mat(ctx, color, extra) { return new ctx.THREE.MeshStandardMaterial(Object.assign({ color, roughness: 0.4, metalness: 0.2, emissive: new ctx.THREE.Color(color).multiplyScalar(0.18) }, extra || {})); }
  function box(ctx, m, x, y, z, px, py, pz) { const b = new ctx.THREE.Mesh(new ctx.THREE.BoxGeometry(x, y, z), m); b.position.set(px || 0, py || 0, pz || 0); return b; }
  function line(ctx, color, n) { const g = new ctx.THREE.BufferGeometry().setFromPoints(Array.from({ length: n || 2 }, () => new ctx.V())); const l = new ctx.THREE.Line(g, new ctx.THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.9 })); l.frustumCulled = false; return l; }
  function setLine(l, pts) { const a = l.geometry.attributes.position; for (let i = 0; i < pts.length && i < a.count; i++) a.setXYZ(i, pts[i].x, pts[i].y, pts[i].z); a.needsUpdate = true; l.geometry.setDrawRange(0, Math.min(pts.length, a.count)); }
  // what counts as mass to a mechanic; the engine's Scene Config can take the course ribbon out (K._ribbonIsMass = false, lab-only)
  const isMass = (p) => !p.dead && ((p.kind === 'track' && K._ribbonIsMass !== false) || p.kind === 'mass' || p.kind === 'rail' || p.kind === 'tunnel' || p.kind === 'shed' || p.kind === 'laid');
  // 2D preview helpers (the hub's card canvas)
  function bg(g, w, h) { g.fillStyle = '#05060c'; g.fillRect(0, 0, w, h); }
  function blocks(g, color, list, s) { g.fillStyle = color; for (const [x, y] of list) g.fillRect(x - (s || 7) / 2, y - (s || 7) / 2, s || 7, s || 7); }
  function dart(g, color, x, y, a, s) { s = s || 1; g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = color; g.beginPath(); g.moveTo(14 * s, 0); g.lineTo(-8 * s, -7 * s); g.lineTo(-3 * s, 0); g.lineTo(-8 * s, 7 * s); g.closePath(); g.fill(); g.restore(); }

  // ================= swing: the Gibbon =================
  K.swing = {
    mechanicName: 'swinging', aiRule: 'It tethers when its crystal is more than 35 deg off the nose and a prism sits on the inside of that turn within reach, reels at 60% through the arc, and lets go when the nose points within 12 deg of the crystal or after 160 deg of swing.',
    defaults: { reach: 150, minRope: 22, reelRate: 45, kick: 1.3, kickAngle: 70, topSpeed: 170, keep: 0.25, cone: 60 },
    spec: [['reach', 60, 300, 5, 'Tether reach', 'How far the tether can reach for a prism (u)'], ['minRope', 10, 60, 1, 'Shortest rope', 'The rope cannot be reeled shorter than this (u)'], ['reelRate', 10, 120, 5, 'Reel rate', 'How fast LT reels the rope in (u/s at full pull); shortening the rope speeds you up'],
      ['kick', 1, 1.8, 0.05, 'Release kick', 'Speed multiplier on a release after a full swing'], ['kickAngle', 20, 180, 5, 'Swing for the kick', 'Degrees of arc a swing needs before its release pays the kick'], ['topSpeed', 80, 300, 5, 'Top speed', 'Speed cap on the rope and after a fling (u/s)'], ['keep', 0.05, 1.5, 0.05, 'Momentum fade', 'How fast a fling fades back to cruise (per second)'], ['cone', 20, 120, 5, 'Tether cone', 'Half-angle round the nose a prism must be in to be tethered (deg)']],
    init(P) { P.K = { anchor: null, L: 0, swept: 0, active: false, mem: null, memT: -9, lastR: null, converted: 0 }; },
    candidate(W, P, ctx) {
      const { fwd, right } = ctx.axes(P), m = P.m; let best = null, bs = -1;
      for (const p of ctx.near(W, P.pos, m.reach)) {
        if (!isMass(p) || p.owner === P.i) continue; const d = p.pos.clone().sub(P.pos), dist = d.length(); if (dist < m.minRope || dist > m.reach) continue; d.divideScalar(dist);
        const f = d.dot(fwd); if (f < Math.cos(m.cone * ctx.DEG)) continue;
        const s = f * 0.6 + Math.abs(d.dot(right)) * 0.5 + (1 - dist / m.reach) * 0.2; if (s > bs) { bs = s; best = p; }
      }
      return best;
    },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K, { fwd } = ctx.axes(P);
      ctx.steer(P, inp, dt, Kk.active ? 0.45 : 1);
      const c = K.swing.candidate(W, P, ctx); if (c) { Kk.mem = c; Kk.memT = W.t; } Kk.memFresh = !!c;   // target memory: a press just after passing one still fires (Echo Point Nova's rule)
      if (!Kk.active) {
        const target = P.F.cruise * Math.max(0.35, P.throttle) * P.boost;
        ctx.move(P, dt, target, P.F.grip, P.speed > target ? m.keep : P.F.accel);
        if (edge(P, 'rtWas', inp.rt > 0.5)) { const a = c || (W.t - Kk.memT < 0.5 ? Kk.mem : null); if (a && !a.dead) { Kk.anchor = a; Kk.L = Math.max(m.minRope, a.pos.distanceTo(P.pos)); Kk.swept = 0; Kk.active = true; Kk.lastR = P.pos.clone().sub(a.pos).normalize(); a.flash = 1; W.dirty = true; P.stats.uses++; ctx.event(W, P, 'Tethered'); } }
        return;
      }
      // on the rope: a pendulum with no gravity, so the arc is the rope; reeling trades rope for speed
      const a = Kk.anchor, r = P.pos.clone().sub(a.pos); let dist = r.length(); const rhat = r.clone().divideScalar(Math.max(1e-3, dist));
      if (inp.lt > 0.05) { const L0 = Kk.L; Kk.L = Math.max(m.minRope, Kk.L - inp.lt * m.reelRate * dt); P.speed = Math.min(m.topSpeed, P.speed * (L0 / Kk.L)); }
      const vel = P.course.clone().multiplyScalar(P.speed);
      if (dist > Kk.L) { P.pos.copy(a.pos).addScaledVector(rhat, Kk.L); dist = Kk.L; const vr = vel.dot(rhat); if (vr > 0) vel.addScaledVector(rhat, -vr); }
      P.speed = Math.min(m.topSpeed, Math.max(P.speed, vel.length())); if (vel.lengthSq() > 1e-4) P.course.copy(vel).normalize();
      P.pos.addScaledVector(P.course, P.speed * dt); P.vel.copy(P.course).multiplyScalar(P.speed);
      // the nose follows the arc (the camera and the pilot see the swing), the sticks only lean it
      const look = new ctx.Q().setFromRotationMatrix(new ctx.THREE.Matrix4().lookAt(new ctx.V(), P.course.clone().negate(), rhat)); P.quat.slerp(look, 1 - Math.exp(-5 * dt));
      const nr = P.pos.clone().sub(a.pos).normalize(); Kk.swept += Math.acos(clamp(nr.dot(Kk.lastR), -1, 1)) / ctx.DEG; Kk.lastR = nr;
      P.K.rtWas = inp.rt > 0.5;
      if (inp.rt <= 0.5 || a.dead || dist < m.minRope * 0.8 || Kk.swept > 200) {   // release: the fling
        const earned = Kk.swept >= m.kickAngle; P.speed = Math.min(m.topSpeed, P.speed * (earned ? m.kick : 1));
        if (ctx.l5(P, 'mass') && a.owner !== P.i && a.kind !== 'track') { a.domain = P.domain.key; a.owner = P.i; Kk.converted++; P.stolen++; W.dirty = true; }
        ctx.event(W, P, earned ? 'Fling! ' + Math.round(Kk.swept) + ' deg, x' + m.kick.toFixed(2) : 'Let go at ' + Math.round(Kk.swept) + ' deg (no kick)');
        Kk.active = false; Kk.anchor = null;
      }
    },
    onContact(W, P, p) { return P.K.active && p === P.K.anchor; },
    ai(W, P, aim, base, ctx) {
      const Kk = P.K, m = P.m;
      if (Kk.active) {   // let go when the VELOCITY (not the lagging nose) points at the aim, with one frame of look-ahead at this swing's rate
        const toAim = aim.clone().sub(P.pos).normalize(), vErr = Math.acos(clamp(P.course.dot(toAim), -1, 1)) / ctx.DEG, rate = P.speed / Math.max(1, Kk.L) / ctx.DEG;
        const done = (vErr < Math.max(16, rate / 30 * 0.8) && Kk.swept >= Math.min(30, m.kickAngle * 0.5)) || Kk.swept > 170;
        if (done) Kk.releaseT = W.t; return { rt: done ? 0 : 1, lt: 0.5 };
      }
      // a swing is its speed source: tether whenever a prism is in reach and it is either off line or slow, not straight after a fling
      if (W.t - (Kk.releaseT || -9) < 1 || P.aimWhy === 'turn back') return {};
      const c = K.swing.candidate(W, P, ctx); if (!c) return {};
      const { right } = ctx.axes(P), toC = c.pos.clone().sub(P.pos), dist = toC.length(), side = toC.dot(right), toAim = aim.clone().sub(P.pos).normalize();
      const arc = Math.abs(side) / dist >= 0.3;   // a prism well off the nose makes an arc; one dead ahead only snaps the rope when it goes past
      if (!arc) return {};
      // a turn: swing round a prism on the inside of it. (Swinging on a straight for the reel's speed was tried: on I1 every
      // straight swing was a detour and the Hard pilot came in 15% behind the no-mechanic control, so the AI swings for turns.)
      if (base.err > 25) return (Math.sign(side) === Math.sign(base.yawErr)) ? { rt: 1 } : {};
      return {};
    },
    hud(P) { const m = P.m, Kk = P.K; return [['Rope', Kk.active ? Math.round(Kk.L) + ' u' : (Kk.memFresh ? 'target in reach' : 'no target'), Kk.active ? Kk.L / m.reach : 0, !Kk.active && Kk.memFresh ? '#9dff5a' : ''], ['Swing', Kk.active ? Math.round(Kk.swept) + '\u00b0' : 'RT to tether', Kk.active ? Kk.swept / m.kickAngle : 0, Kk.active && Kk.swept >= m.kickAngle ? '#9dff5a' : '']]; },
    abilityStates(P) { const m = P.m; return { charge: 'kick \u00d7' + m.kick.toFixed(2), mass: P.K.converted + ' taken', space: Math.round(m.reach) + ' u reach', time: Math.round(m.reelRate) + ' u/s reel' }; },
    hull(ctx, color) { const g = new ctx.THREE.Group(), m = mat(ctx, color); g.add(box(ctx, m, 3, 2.2, 6)); g.add(box(ctx, m, 1, 0.8, 9, -2.6, 0, -1.5)); g.add(box(ctx, m, 1, 0.8, 9, 2.6, 0, -1.5)); g.add(box(ctx, m, 5, 0.5, 2, 0, 1.2, 2.5)); return g; },
    mount(ctx, scene, P) { const l = line(ctx, P.domain.color, 2); scene.add(l); const ring = new ctx.THREE.Mesh(new ctx.THREE.TorusGeometry(5, 0.4, 6, 24), new ctx.THREE.MeshBasicMaterial({ color: P.domain.color, transparent: true, opacity: 0.7 })); scene.add(ring); return { l, ring, dispose() { scene.remove(l); scene.remove(ring); } }; },
    draw(W, P, o, t, ctx) { const Kk = P.K; const a = Kk.active ? Kk.anchor : ((!P.spec.ai || P.i === W.watch) && W.t - Kk.memT < 0.2 ? Kk.mem : null); o.l.visible = Kk.active; o.ring.visible = !!a && !a.dead; if (Kk.active) setLine(o.l, [P.pos, Kk.anchor.pos]); if (a && !a.dead) { o.ring.position.copy(a.pos); o.ring.lookAt(P.pos); o.ring.material.opacity = Kk.active ? 0.9 : 0.35 + 0.25 * Math.sin(t * 6); } },
    preview(g, w, h, t, accent) { bg(g, w, h); const ax = w * 0.55, ay = h * 0.28; blocks(g, '#3a4380', [[ax, ay], [ax + 9, ay + 4], [ax - 8, ay + 6], [w * 0.2, h * 0.3], [w * 0.88, h * 0.25]], 8); const ph = (t * 1.1) % 3; let x, y, a; if (ph < 2) { const th = -2.2 + ph * 1.1 * 1.6, r = 70 - ph * 12; x = ax + Math.sin(th) * r; y = ay + Math.cos(th) * r; a = th + Math.PI; g.strokeStyle = accent + 'aa'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(ax, ay); g.lineTo(x, y); g.stroke(); } else { const u = ph - 2; x = ax + Math.sin(1.32) * 46 + u * 140; y = ay + Math.cos(1.32) * 46 - u * 30; a = -0.2; for (let i = 1; i < 6; i++) { g.globalAlpha = 0.4 - i * 0.06; dart(g, accent, x - i * 10, y + i * 2, a, 0.8); } g.globalAlpha = 1; } dart(g, accent, x, y, a); },
  };

  // ================= tether: the Gibbon, round 2 (Garrett's review 2026-10-17, CONCEPT_FLEET.md sections 8.1 and 9) =================
  // TWO MODES. TIME mode feels like flying and is the Tether prototype's auto-tethers (cece/loving-feynman-hlgf18,
  // AutoTetherRig + TetherMath, ported function for function below): it plants its own anchor prisms ahead, alternating
  // sides, and yanks itself along them on short elastic lines. SPACE mode is the slicing mode: each trigger owns one tether
  // and its stick owns that tether's aim (unhooked) or its reel (hooked). The movement follows how many are attached:
  // one = a rigid swing round its anchor, two = a bolas round the line between the anchors, none = the fling, ballistic,
  // until time mode takes back the sticks. Every live tether, short or long, is a light sword that cuts hostile prisms.
  // Numbers: TetherConfig.asset's where it has the knob (D1), the rest lab-only.
  const TT = {
    // TetherMath.AnchorPoint: lead x speed ahead, angle off the nose WITHIN the search plane (forward x right)
    anchorPoint(ctx, P, fwd, right, m, side) { const a = m.anchorAngle * ctx.DEG; return P.pos.clone().addScaledVector(fwd.clone().multiplyScalar(Math.cos(a)).addScaledVector(right, side * Math.sin(a)), Math.max(0, P.speed) * m.anchorLead); },
    // TetherMath.ElasticPull: spring past rest only; damping resists STRETCHING only (the hull's closing speed is its own flight)
    pull(ctx, P, line, m, dt) {
      const d = line.anchor.pos.clone().sub(P.pos), len = d.length(); line.tension = 0; if (len < 1e-3) return new ctx.V();
      const stretch = len - line.rest; if (stretch <= 0) return new ctx.V();
      const dir = d.divideScalar(len); line.tension = clamp(stretch / line.span, 0, 1);
      const dv = dir.clone().multiplyScalar(m.autoStiffness * stretch * dt), closing = P.vel.dot(dir);
      if (closing < 0) dv.addScaledVector(dir, -closing * (1 - Math.exp(-m.autoDamping * dt)));
      return dv;
    },
    // TetherMath.LimitSpeedGain: the pulls may not lift the speed past the cap, and never brake a hull already faster
    limitGain(vel, dv, cap) { const next = vel.clone().add(dv), before = vel.length(), after = next.length(); if (after <= cap || after <= before || after < 1e-3) return dv; return next.multiplyScalar(Math.max(before, cap) / after).sub(vel); },
    // TetherMath.ReelLength: stick up reels (plus the auto-reel), down pays out; a floor stops a reel, never pays the line out
    reel(L, speed, input, m, maxLen, dt) {
      const i = clamp(input, -1, 1), rate = i >= 0 ? -(m.autoReel + i * m.reelRate) : -i * m.reelRate - m.autoReel; let next = L + rate * dt;
      if (next < L) { const w = m.maxSpin * Math.PI * 2; let floor = Math.max(m.minLength, w > 0 ? Math.sqrt(Math.max(0, speed * L) / w) : 0); if (m.maxSpeed > 0) floor = Math.max(floor, speed * L / m.maxSpeed); next = Math.max(next, Math.min(L, floor)); }
      else if (next > L) next = Math.min(next, Math.max(L, maxLen));
      return next;
    },
    // TetherMath.ReleaseSpeed: past a half turn, +releaseBoost, shrinking as 1 - (v/cap)^2
    release(speed, swept, m) { const capped = Math.min(speed, m.maxSpeed); if (swept < 180 || m.releaseBoost <= 0) return capped; const head = 1 - (speed / m.maxSpeed) * (speed / m.maxSpeed); return Math.min(m.maxSpeed, speed * (1 + m.releaseBoost * clamp(head, 0, 1))); },
    // the Tether's throttle (Tether.prefab): DefaultMinimumSpeed 20 + throttle x DefaultThrottleScaler 120, so 80 at neutral sticks
    cruise(P) { return P.F.cruise * (0.25 + 1.5 * P.throttle) * P.boost; },
    window(P, m) { return 1 + m.windowGrowth * (P.speed / Math.max(1, m.cruiseSpeed) - 1); },
    // the stick's aim: neutral points ahead-and-out on its own side; the stick tilts it across, up and down (lab-only, the studio's proposal)
    aimDir(ctx, fwd, right, up, side, s) { return fwd.clone().addScaledVector(right, side * 0.75 + (s ? s.x : 0) * 0.9).addScaledVector(up, (s ? s.y : 0) * 0.9).normalize(); },
    stick(inp, side) { const s = side < 0 ? inp.L : inp.R; return s || { x: 0, y: 0 }; },
    // TetherMath.TryScoreHook, the studio's form: inside the window, inside the aim cone, near the window's middle; any mass but
    // this hull's own LIVE anchors (they are its propulsion) and an anchor the other tether holds
    target(W, P, ctx, dir, m, other) {
      const ws = Math.max(0.5, TT.window(P, m)), hi = m.range * ws, lo = m.minHook * ws, cone = Math.cos(m.aimCone * ctx.DEG); let best = null, bs = -1e9;
      for (const p of ctx.near(W, P.pos, hi)) {
        if (!isMass(p) || (p.liveAnchor && p.owner === P.i) || p === other) continue;
        const d = p.pos.clone().sub(P.pos), dist = d.length(); if (dist < lo || dist > hi) continue; const c = d.divideScalar(dist).dot(dir); if (c < cone) continue;
        const s = c * 1.0 - Math.abs((dist - lo) / (hi - lo) - 0.5) * 0.5; if (s > bs) { bs = s; best = p; }
      }
      return best;
    },
    hostile(P, p) { return isMass(p) && p.kind !== 'track' && p.owner !== P.i && p.domain !== P.domain.key && !p.hookedBy; },
    // TetherExecutor.CutAlong, the studio's form: the quad a beam swept this frame (anchor fixed, hull end from last frame's
    // position to this frame's), sampled; a shield pops and the prism survives that contact, anything else is cut
    cut(W, P, ctx, a, h0, h1, m) {
      const mid = a.clone().add(h1).multiplyScalar(0.5), r = a.distanceTo(h1) / 2 + m.cutRadius + 6, seg = [h0, h0.clone().lerp(h1, 0.5), h1];
      for (const p of ctx.near(W, mid, r)) {
        if (p.dead || !TT.hostile(P, p) || (p.cutCool && p.cutCool > W.t)) continue;
        const reach = m.cutRadius + (p.scale ? p.scale[0] * 0.5 : 1.5); let hit = false;
        for (const h of seg) { const ab = h.clone().sub(a), t = clamp(p.pos.clone().sub(a).dot(ab) / Math.max(1e-6, ab.lengthSq()), 0, 1); if (a.clone().addScaledVector(ab, t).distanceTo(p.pos) < reach) { hit = true; break; } }
        if (!hit) continue;
        if (p.shield && !ctx.l5(P, 'charge')) { p.shield = false; p.cutCool = W.t + 0.4; p.flash = 1; W.dirty = true; ctx.event(W, P, 'Shield popped'); continue; }
        ctx.removePrism(W, p); P.K.cuts++; P.K.sparkT = W.t;
      }
    },
    hookedCount(Kk) { return (Kk.rope[-1] ? 1 : 0) + (Kk.rope[1] ? 1 : 0); },
    toSpace(W, P, ctx) { const Kk = P.K; if (Kk.mode === 'space') return; for (const l of Kk.lines) if (l.anchor) l.anchor.liveAnchor = false; Kk.lines.length = 0; Kk.mode = 'space'; ctx.event(W, P, 'SPACE mode'); },
    hook(W, P, ctx, side, p) {
      const Kk = P.K, r = P.pos.clone().sub(p.pos), len = r.length(), rh = r.clone().divideScalar(Math.max(1e-3, len));
      // TetherMath.HookVelocity: the same speed, redirected onto the tangent: hooking never costs speed
      const sp = P.vel.length(), t = P.vel.clone().addScaledVector(rh, -P.vel.dot(rh)); if (t.lengthSq() > 1e-4) P.vel.copy(t.normalize().multiplyScalar(sp));
      Kk.rope[side] = { anchor: p, len, swept: 0, last: rh }; p.hookedBy = (p.hookedBy || 0) + 1; p.flash = 1; W.dirty = true; Kk.swings++; Kk.hookT = W.t; P.stats.uses++;
      ctx.event(W, P, (side < 0 ? 'Left' : 'Right') + ' tether');
    },
    unhook(W, P, ctx, side, fling) {
      const Kk = P.K, R = Kk.rope[side]; if (!R) return; R.anchor.hookedBy = Math.max(0, (R.anchor.hookedBy || 1) - 1); Kk.rope[side] = null;
      if (ctx.l5(P, 'mass') && R.anchor.owner !== P.i && R.anchor.kind !== 'track') { R.anchor.owner = P.i; R.anchor.domain = P.domain.key; Kk.taken++; P.stolen++; W.dirty = true; }
      if (!fling) return;
      const sp = TT.release(P.vel.length(), R.swept, P.m); P.vel.setLength(sp); P.speed = sp; Kk.lastSwept = R.swept; Kk.flingT = 0;
      if (R.swept >= 180) Kk.halfTurns++;
      ctx.event(W, P, R.swept >= 180 ? 'Fling! ' + Math.round(R.swept) + '\u00b0 +' + Math.round(P.m.releaseBoost * 100) + '%' : 'Let go at ' + Math.round(R.swept) + '\u00b0');
    },
  };
  K.tether = {
    mechanicName: 'space mode', keyLayout: 'fly',
    aiRule: 'Time mode is automatic (the auto-tethers fly it). On a turn sharper than 35 deg with a target on the inside of it, from time mode with the sticks back and under 1.8x cruise, the AI presses that side\'s trigger, reels at half stick, and lets go when its velocity points within 12 deg (plus 0.08 s of the swing\'s turn rate) of its aim, or after 170 deg. It never holds two tethers yet: the bolas is for a human to judge first.',
    defaults: {
      cruiseSpeed: 80, anchorLead: 0.8, anchorAngle: 20, anchorPeriod: 0.35, anchorScale: 3, autoSpeedTarget: 1.15, autoStiffness: 0.8, autoDamping: 4, autoRestFraction: 0.5, autoNoseGrip: 6,
      range: 93, minHook: 27, windowGrowth: 0.5, aimCone: 35, reelRate: 40, autoReel: 7.4, minLength: 19, maxSpin: 0.6, maxSpeed: 358, releaseBoost: 0.2, glide: 1.6, glideDecayFactor: 0.15,
      cutRadius: 2.5, overspeedDecay: 0.6, handBack: 0.5, anchorCap: 150,
    },
    spec: [
      ['anchorPeriod', 0.15, 1, 0.01, 'The beat', 'TetherConfig.anchorPeriod: seconds between auto-anchors in time mode (the top playtest question)'],
      ['anchorLead', 0.3, 1.6, 0.05, 'Anchor lead', 'TetherConfig.anchorLead: how far ahead an anchor is planted, as seconds of flight'],
      ['anchorAngle', 5, 45, 1, 'Anchor angle', 'TetherConfig.anchorAngle: degrees off the nose, alternating sides, in the search plane (roll tilts it)'],
      ['autoStiffness', 0.1, 3, 0.05, 'Surge strength', 'TetherConfig.autoStiffness: the auto-tether spring (per s squared)'],
      ['autoSpeedTarget', 1, 1.6, 0.01, 'Auto speed cap', 'TetherConfig.autoSpeedTarget: the auto-tethers never pull past this x cruise'],
      ['autoNoseGrip', 0, 20, 0.5, 'Sway', 'TetherConfig.autoNoseGrip: how fast momentum re-aligns with the nose while a line is taut (low = more sway)'],
      ['range', 40, 250, 1, 'Tether reach', 'TetherConfig.range: the hook window\'s far edge at cruise (u); it moves out with speed'],
      ['minHook', 5, 80, 1, 'Closest hook', 'TetherConfig.minHook: the window\'s near edge at cruise (u)'],
      ['aimCone', 10, 70, 1, 'Aim cone', 'Lab-only: how far off a stick\'s aim a target may sit (deg)'],
      ['reelRate', 10, 120, 1, 'Reel rate', 'TetherConfig.reelRate: stick up reels this fast (u/s); a shorter rope spins you faster (v x L is kept)'],
      ['autoReel', 0, 30, 0.1, 'Auto reel', 'TetherConfig.autoReel: a hooked line always reels this much (u/s)'],
      ['minLength', 5, 60, 1, 'Shortest rope', 'TetherConfig.minLength (u)'],
      ['maxSpin', 0.2, 1.5, 0.05, 'Spin limit', 'TetherConfig.maxSpin: the reel stops at this many turns per second'],
      ['maxSpeed', 150, 600, 5, 'Top speed', 'TetherConfig.maxSpeed (u/s)'],
      ['releaseBoost', 0, 0.6, 0.01, 'Half-turn boost', 'TetherConfig.releaseBoost: the kick for letting go past a half turn'],
      ['glide', 0.3, 4, 0.1, 'Fling time', 'TetherConfig.glide: seconds of fling after the last tether lets go, before time mode takes back the sticks'],
      ['glideDecayFactor', 0, 1, 0.05, 'Fling carry', 'TetherConfig.glideDecayFactor: overspeed fades this much slower while flinging'],
      ['cutRadius', 0.5, 8, 0.1, 'Blade', 'TetherConfig.cutRadius: the beam\'s cutting capsule (u)'],
      ['handBack', 0, 2, 0.05, 'Hand-back', 'Lab-only: seconds over which time mode eases the sticks back to steering after a fling (0 = a snap)'],
      ['overspeedDecay', 0.1, 3, 0.05, 'Overspeed fade', 'Lab-only: how fast speed above cruise fades in time mode (the flight model\'s decay)'],
    ],
    init(P) { P.K = { mode: 'time', lines: [], cadence: Infinity, nextSide: 1, planted: [], rope: { '-1': null, '1': null }, ghost: { '-1': null, '1': null }, flingT: 9, hand: 1, cuts: 0, swings: 0, halfTurns: 0, taken: 0, lastSwept: 0, active: false, prevPos: null }; P.vel.copy(P.course).multiplyScalar(P.F.cruise); P.speed = P.F.cruise; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K, prev = P.pos.clone();
      const trig = { '-1': W.mech && inp.lt > 0.5, '1': W.mech && inp.rt > 0.5 };
      const { fwd, right, up } = ctx.axes(P);
      // ---- the aims (both sides, every frame): the ghost rings show what a press would hook. In time mode a tether aims
      // ahead-and-out on its own side whatever the sticks do (they are steering); in space mode and the fling its stick aims it ----
      const ghosts = () => { for (const side of [-1, 1]) Kk.ghost[side] = W.mech && !Kk.rope[side] ? TT.target(W, P, ctx, TT.aimDir(ctx, fwd, right, up, side, Kk.mode === 'time' ? null : TT.stick(inp, side)), m, Kk.rope[-side] && Kk.rope[-side].anchor) : null; };
      ghosts();
      // ---- the mode switch: a trigger is the door into space mode, and the press hooks what its ring showed; releasing the
      // last tether flings ----
      for (const side of [-1, 1]) {
        const held = trig[side], was = !!Kk['held' + side]; Kk['held' + side] = held;
        if (held && !was) { const g = Kk.ghost[side]; TT.toSpace(W, P, ctx); if (g && !g.dead) TT.hook(W, P, ctx, side, g); }
        if (!held && was && Kk.rope[side]) TT.unhook(W, P, ctx, side, !trig[-side] || !Kk.rope[-side]);
      }
      if (Kk.mode === 'space' && !trig[-1] && !trig[1]) { Kk.mode = 'fling'; if (Kk.flingT > 0.05) Kk.flingT = 0; }
      // a held trigger with nothing hooked aims with its stick, and hooks the moment something is in reach (the Tether's rule)
      if (Kk.mode === 'space') { ghosts(); for (const side of [-1, 1]) if (trig[side] && !Kk.rope[side] && Kk.ghost[side]) TT.hook(W, P, ctx, side, Kk.ghost[side]); }
      const n = TT.hookedCount(Kk);
      if (n > 0) {
        // ---- SPACE: the ropes fly the hull; the sticks reel. One rope = a swing round it, two = a bolas round the line between them ----
        const ropes = [-1, 1].filter((s) => Kk.rope[s]).map((s) => Kk.rope[s]);
        for (const R of ropes) if (R.anchor.dead) { const s = Kk.rope[-1] === R ? -1 : 1; TT.unhook(W, P, ctx, s, false); }
        const live = [-1, 1].filter((s) => Kk.rope[s]);
        if (live.length) {
          let sp = P.vel.length();
          if (live.length === 1) {
            // one rope: TetherMath's swing. Reel (v x L kept, the spin limit stops a reel's gain), fly the chord of the arc
            // (ArcVelocity), put the hull back on the rigid rope (ConstrainToRope)
            const R = Kk.rope[live[0]], L0 = R.len; R.len = TT.reel(R.len, sp, TT.stick(inp, live[0]).y, m, m.range * 2, dt); if (R.len < L0) sp = Math.min(m.maxSpeed, sp * L0 / R.len);
            const rv = P.pos.clone().sub(R.anchor.pos), rl = rv.length();
            if (rl > 1e-3 && sp > 1e-3) { const rad = rv.divideScalar(rl), tan = P.vel.clone().addScaledVector(rad, -P.vel.dot(rad)); if (tan.lengthSq() > 1e-6) { tan.normalize(); const half = 0.5 * sp * dt / Math.max(R.len, 1e-3); P.vel.copy(tan.multiplyScalar(Math.cos(half)).addScaledVector(rad, -Math.sin(half)).multiplyScalar(sp)); } }
            P.pos.addScaledVector(P.vel, P.slow * dt);
            const rv2 = P.pos.clone().sub(R.anchor.pos), rl2 = rv2.length(); if (rl2 > 1e-3) { const rad = rv2.divideScalar(rl2); P.pos.copy(R.anchor.pos).addScaledVector(rad, R.len); P.vel.addScaledVector(rad, -P.vel.dot(rad)); if (P.vel.lengthSq() > 1e-6) P.vel.setLength(sp); }
            const nr = P.pos.clone().sub(R.anchor.pos).normalize(); R.swept += Math.acos(clamp(nr.dot(R.last), -1, 1)) / ctx.DEG; R.last = nr;
          } else {
            // two ropes, both rigid: the hull can only turn about the line A-B. Its circle: x along the axis from A, radius r.
            // Reeling moves the circle (angular momentum about the axis is kept); the motion is an exact rotation about the axis.
            const A = Kk.rope[-1].anchor.pos, B = Kk.rope[1].anchor.pos, u = B.clone().sub(A), d = Math.max(1e-3, u.length()); u.divideScalar(d);
            const circle = () => { const la = Kk.rope[-1].len, lb = Kk.rope[1].len, x = (la * la - lb * lb + d * d) / (2 * d); return { x, r: Math.sqrt(Math.max(1, la * la - x * x)) }; };
            if (Kk.rope[-1].len + Kk.rope[1].len < d + 2) { const k = (d + 2) / (Kk.rope[-1].len + Kk.rope[1].len); Kk.rope[-1].len *= k; Kk.rope[1].len *= k; }
            const r0 = circle().r; for (const sd of [-1, 1]) { const R = Kk.rope[sd]; R.len = TT.reel(R.len, sp, TT.stick(inp, sd).y, m, m.range * 2, dt); }
            const c1 = circle(), r1 = c1.r; let sp2 = sp * r0 / r1; if (sp2 > sp) sp2 = Math.min(sp2, Math.max(sp, m.maxSpin * Math.PI * 2 * r1)); sp = Math.min(m.maxSpeed, sp2);
            const centre = A.clone().addScaledVector(u, c1.x); let q = P.pos.clone().sub(A); q.addScaledVector(u, -q.dot(u)); if (q.lengthSq() < 1e-6) q = up.clone().addScaledVector(u, -up.dot(u)); q.normalize();
            // the sense of turning: the one the velocity already has (hooking never costs speed); a hull flying straight at the axis turns over its own top
            const t0 = new ctx.V().crossVectors(u, q); let sense = Math.sign(P.vel.dot(t0)); if (Math.abs(P.vel.dot(t0)) < 0.05 * sp) sense = Math.sign(up.dot(t0)) || 1; Kk.bolasSense = sense;
            const ang = sense * sp * dt * P.slow / Math.max(1, r1); q.applyAxisAngle(u, ang);
            P.pos.copy(centre).addScaledVector(q, r1); P.vel.copy(new ctx.V().crossVectors(u, q).multiplyScalar(sense * sp));
            for (const sd of [-1, 1]) { const R = Kk.rope[sd]; R.swept += Math.abs(ang) / ctx.DEG; R.last = P.pos.clone().sub(R.anchor.pos).normalize(); }
          }
          P.speed = sp; if (sp > 1e-3) P.course.copy(P.vel).divideScalar(sp);
          // the nose follows the swing's tangent with its head toward the pivot (a swinger looks at where it is going)
          const pivot = live.length === 1 ? Kk.rope[live[0]].anchor.pos : Kk.rope[-1].anchor.pos.clone().add(Kk.rope[1].anchor.pos).multiplyScalar(0.5), upv = pivot.clone().sub(P.pos).normalize();
          P.quat.slerp(new ctx.Q().setFromRotationMatrix(new ctx.THREE.Matrix4().lookAt(new ctx.V(), P.course.clone().negate(), upv)), 1 - Math.exp(-10 * dt));
          Kk.hand = 0;
        }
      }
      if (TT.hookedCount(Kk) === 0 && Kk.mode !== 'time') {
        // ---- the FLING (and space mode with a trigger held but nothing hooked yet): ballistic; the sticks only aim ----
        Kk.flingT += dt; const target = P.F.cruise * P.boost, sp = P.vel.length();   // the fling fades toward neutral cruise
        if (sp > target) P.vel.setLength(target + (sp - target) * Math.exp(-m.overspeedDecay * m.glideDecayFactor * dt));
        P.quat.slerp(new ctx.Q().setFromRotationMatrix(new ctx.THREE.Matrix4().lookAt(new ctx.V(), P.vel.clone().normalize().negate(), up)), 1 - Math.exp(-8 * dt));
        ctx.moveVel(P, dt); Kk.hand = 0;
        if (Kk.mode === 'fling' && Kk.flingT >= m.glide) { Kk.mode = 'time'; Kk.cadence = Infinity; ctx.event(W, P, 'TIME mode'); }
      } else if (Kk.mode === 'time') {
        // ---- TIME: flight, with the sticks handed back over `handBack` s after a fling, and the auto-tethers pulling ----
        Kk.hand = m.handBack > 0 ? Math.min(1, Kk.hand + dt / m.handBack) : 1;
        ctx.steer(P, inp, dt, Kk.hand);
        const a = ctx.axes(P), target = TT.cruise(P), taut = Kk.lines.some((l) => l.tension > 0);
        P.vel.lerp(a.fwd.clone().multiplyScalar(P.vel.length()), 1 - Math.exp(-(taut ? m.autoNoseGrip : P.F.grip) * Kk.hand * dt));
        let sp = P.vel.length(); sp = sp < target ? sp + (target - sp) * (1 - Math.exp(-P.F.accel * dt)) : target + (sp - target) * Math.exp(-m.overspeedDecay * dt);
        P.vel.copy(sp > 1e-3 && P.vel.lengthSq() > 1e-6 ? P.vel.setLength(sp) : a.fwd.clone().multiplyScalar(sp));
        if (W.mech) {
          // AutoTetherRig: the plant cadence (owed time beyond one period is dropped, never paid as a burst), attach, abeam release, force
          let due = false; if (Kk.cadence === Infinity) { Kk.cadence = 0; due = true; } else { Kk.cadence += dt; if (Kk.cadence >= m.anchorPeriod) { Kk.cadence = Math.min(Kk.cadence - m.anchorPeriod, m.anchorPeriod); due = true; } }
          if (due && P.speed > 3) {
            const at = TT.anchorPoint(ctx, P, a.fwd, a.right, m, Kk.nextSide), s = m.anchorScale, p = ctx.layPrism(W, P, at, P.quat, [s, s, s], { anchor: true });
            p.liveAnchor = true; Kk.planted.push(p); if (Kk.planted.length > m.anchorCap) { const old = Kk.planted.shift(); if (!old.liveAnchor && !old.hookedBy) ctx.removePrism(W, old); }
            const len = at.distanceTo(P.pos), rest = len * clamp(m.autoRestFraction, 0, 1); Kk.lines.push({ anchor: p, rest, span: Math.max(1e-3, len - rest), side: Kk.nextSide, tension: 1, born: W.t });
            if (Kk.lines.length > 8) { const o = Kk.lines.shift(); o.anchor.liveAnchor = false; }
            Kk.nextSide = -Kk.nextSide; P.K.plants = (P.K.plants || 0) + 1;
          }
          for (let i = Kk.lines.length - 1; i >= 0; i--) { const l = Kk.lines[i]; if (l.anchor.dead || l.anchor.pos.clone().sub(P.pos).dot(a.fwd) <= 0) { l.anchor.liveAnchor = false; Kk.lines.splice(i, 1); } }
          let dv = new ctx.V(); for (const l of Kk.lines) dv.add(TT.pull(ctx, P, l, m, dt));
          P.vel.add(TT.limitGain(P.vel, dv, m.autoSpeedTarget * target));
        }
        ctx.moveVel(P, dt);
      }
      // ---- the light swords: every live beam cuts what it swept this frame ----
      if (W.mech) { for (const l of Kk.lines) TT.cut(W, P, ctx, l.anchor.pos, prev, P.pos, m); for (const s of [-1, 1]) if (Kk.rope[s]) TT.cut(W, P, ctx, Kk.rope[s].anchor.pos, prev, P.pos, m); }
      Kk.active = Kk.mode !== 'time'; Kk.sparkOn = Kk.sparkT != null && W.t - Kk.sparkT < 0.3;
    },
    onContact(W, P, p) { const Kk = P.K; return (Kk.rope[-1] && Kk.rope[-1].anchor === p) || (Kk.rope[1] && Kk.rope[1].anchor === p) || (p.liveAnchor && p.owner === P.i); },
    // the AI's sticks in space mode: the hooked side reels at half stick, the other stays neutral (input-only, D4)
    aiSticks(W, P, aim, base) { const Kk = P.K; if (Kk.mode === 'time') return null; return { L: { x: 0, y: Kk.rope[-1] ? 0.5 : 0 }, R: { x: 0, y: Kk.rope[1] ? 0.5 : 0 } }; },
    ai(W, P, aim, base, ctx) {
      const Kk = P.K;
      for (const side of [-1, 1]) {
        const R = Kk.rope[side]; if (!R) continue;
        // let go a little early: the velocity turns at the swing's rate, so lead the release by ~0.08 s of it
        const toAim = aim.clone().sub(P.pos).normalize(), vErr = Math.acos(clamp(P.course.dot(toAim), -1, 1)) / ctx.DEG, rate = P.speed / Math.max(1, P.pos.distanceTo(R.anchor.pos)) / ctx.DEG, done = (vErr < 12 + rate * 0.08 && R.swept >= 20) || R.swept > 170;
        if (done) { Kk.aiReleaseT = W.t; return {}; }
        return side < 0 ? { lt: 1 } : { rt: 1 };
      }
      // a swing only from time mode with the sticks fully handed back, only on a sharp turn, and not at fling speed: a fling cannot
      // steer, and at the cap it carries the hull 500 u past the turn it was meant to take (the first rule hooked on every 25 deg
      // turn and spent 96% of I1 in space mode, DNF)
      if (Kk.mode !== 'time' || Kk.hand < 1 || W.t - (Kk.aiReleaseT || -9) < 1 || P.aimWhy === 'turn back' || base.err <= 35 || P.speed > 1.8 * P.m.cruiseSpeed) return {};
      const side = Math.sign(base.yawErr) || 1, g = Kk.ghost[side]; if (!g) return {};
      return side < 0 ? { lt: 1 } : { rt: 1 };
    },
    hud(P) {
      const m = P.m, Kk = P.K, n = TT.hookedCount(Kk), sw = Math.max(Kk.rope[-1] ? Kk.rope[-1].swept : 0, Kk.rope[1] ? Kk.rope[1].swept : 0);
      const mode = Kk.mode === 'time' ? ['Mode', 'TIME \u00b7 auto-tethers', Kk.lines.reduce((a, l) => Math.max(a, l.tension), 0), '']
        : n ? ['Mode', 'SPACE \u00b7 ' + (n === 2 ? 'two tethers (bolas)' : 'one tether (swing)'), clamp(P.speed / m.maxSpeed, 0, 1), '#7fd7ff']
        : Kk.mode === 'space' ? ['Mode', 'SPACE \u00b7 armed, nothing in reach', 0, '#7fd7ff'] : ['Mode', 'FLING \u00b7 ' + Math.max(0, m.glide - Kk.flingT).toFixed(1) + ' s', clamp(1 - Kk.flingT / m.glide, 0, 1), '#ffc640'];
      const second = n ? ['Swing', Math.round(sw) + '\u00b0' + (sw >= 180 ? ' \u00b7 boost ready' : ''), clamp(sw / 180, 0, 1), sw >= 180 ? '#ffc640' : ''] : ['Sliced', Kk.cuts + ' prisms', clamp(Kk.cuts / 40, 0, 1), Kk.sparkOn ? '#ff6a6a' : ''];
      return [mode, second];
    },
    abilityStates(P) { const m = P.m; return { charge: 'blade ' + m.cutRadius.toFixed(1) + ' u', mass: 'anchor ' + m.anchorScale.toFixed(1) + ' u', space: Math.round(m.range) + ' u reach', time: Math.round(m.reelRate) + ' u/s reel' }; },
    hull(ctx, color) { return K.swing.hull(ctx, color); },
    mount(ctx, scene, P) {
      const autos = [0, 1, 2, 3].map(() => { const l = line(ctx, P.domain.color, 2); l.material.opacity = 0.5; scene.add(l); return l; });
      const beam = () => { const mm = new ctx.THREE.Mesh(new ctx.THREE.CylinderGeometry(1, 1, 1, 6, 1, true), new ctx.THREE.MeshBasicMaterial({ color: P.domain.color, transparent: true, opacity: 0.85 })); scene.add(mm); return mm; };
      const ring = () => { const r = new ctx.THREE.Mesh(new ctx.THREE.TorusGeometry(4, 0.35, 6, 24), new ctx.THREE.MeshBasicMaterial({ color: P.domain.color, transparent: true, opacity: 0.5 })); scene.add(r); return r; };
      const o = { autos, ropes: { '-1': beam(), '1': beam() }, rings: { '-1': ring(), '1': ring() } };
      o.dispose = () => { for (const x of autos.concat([o.ropes[-1], o.ropes[1], o.rings[-1], o.rings[1]])) scene.remove(x); };
      return o;
    },
    draw(W, P, o, t, ctx) {
      const Kk = P.K, mine = !P.spec.ai || P.i === W.watch;
      o.autos.forEach((l, i) => { const L = Kk.lines[Kk.lines.length - 1 - i]; l.visible = !!L; if (L) { setLine(l, [P.pos, L.anchor.pos]); l.material.opacity = 0.25 + 0.6 * L.tension; } });
      for (const s of [-1, 1]) {
        const R = Kk.rope[s], b = o.ropes[s]; b.visible = !!R;
        if (R) { const a = R.anchor.pos, d = P.pos.clone().sub(a), L = d.length(); b.position.copy(a).addScaledVector(d, 0.5); b.quaternion.setFromUnitVectors(new ctx.V(0, 1, 0), d.normalize()); const w = 0.25 + 0.5 * clamp(P.speed / P.m.maxSpeed, 0, 1); b.scale.set(w, L, w); b.material.color.set(R.swept >= 180 ? 0xffc640 : P.domain.color); }
        const g = Kk.ghost[s], r = o.rings[s]; r.visible = mine && !!g && !R; if (r.visible) { r.position.copy(g.pos); r.lookAt(P.pos); r.material.opacity = (Kk.mode === 'time' ? 0.25 : 0.55) + 0.2 * Math.sin(t * 6 + s); }
      }
    },
    preview(g, w, h, t, accent) {
      bg(g, w, h); const u = (t * 0.5) % 2;
      if (u < 1) { const x = w * (0.1 + u * 0.6), y = h * 0.55 + Math.sin(u * 18) * 4; const k = Math.floor(u * 6); blocks(g, '#3a4380', [0, 1, 2, 3, 4, 5, 6].map((i) => [w * (0.18 + i * 0.1), h * (i % 2 ? 0.38 : 0.72)]), 6); g.strokeStyle = accent + 'aa'; g.lineWidth = 1; const ax = w * (0.18 + (k + 1) * 0.1), ay = h * (k % 2 ? 0.72 : 0.38); g.beginPath(); g.moveTo(x, y); g.lineTo(ax, ay); g.stroke(); dart(g, accent, x, y, 0); g.fillStyle = '#9fb0d0'; g.font = '10px sans-serif'; g.fillText('TIME', 8, 14); }
      else { const v = u - 1, ax = w * 0.5, ay = h * 0.2, th = -1.9 + v * 3.6, x = ax + Math.sin(th) * 62, y = ay + Math.cos(th) * 62; blocks(g, '#3a4380', [[ax, ay], [w * 0.15, h * 0.2]], 8); g.strokeStyle = accent; g.lineWidth = 2.5; g.beginPath(); g.moveTo(ax, ay); g.lineTo(x, y); g.stroke(); dart(g, accent, x, y, th + Math.PI); g.fillStyle = '#7fd7ff'; g.font = '10px sans-serif'; g.fillText('SPACE', 8, 14); }
    },
  };

  // ================= web: the Gibbon, round 2 session 2 (Yash 2026-10-18: "like Spider-Man", CONCEPT_FLEET.md section 8.3) =================
  // NO ENGINE. The Gibbon starts at rest and never moves on its own: no throttle, no auto-tethers, no rigid swing. It moves
  // only by its webs. The sticks turn it (they aim); LT shoots the left hand's web, RT the right's, at whatever lies near the
  // crosshair: any prism, a crystal. A web flies out (it takes time), latches, and is an ELASTIC spring: it pulls only past its
  // rest length, the rest length reels in while the trigger is held, and the damping is light, so the hull overshoots and
  // bounces like a body on a bungee. A spring is a CENTRAL force, so a hull that latches off its line of travel swings round the
  // anchor and spins up as the web shortens (angular momentum kept) with no scripted swing; two webs pull against each other.
  // Let go and the momentum carries; a little space drag (lab-only) lets a hull come to rest. Hull contact bounces, never resets.
  const WB = {
    hand(ctx, P, side) { const { right, up } = ctx.axes(P); return P.pos.clone().addScaledVector(right, side * 1.8).addScaledVector(up, 0.6); },
    // every latchable thing near the crosshair: prisms (any kind, any owner), crystals; each hand prefers its own side of it
    target(W, P, ctx, side, m, other) {
      const { fwd, right } = ctx.axes(P), cone = Math.cos(m.aimCone * ctx.DEG); let best = null, bs = -1e9;
      const consider = (o, isCrystal) => {
        if (o === other) return; const d = o.pos.clone().sub(P.pos), dist = d.length(); if (dist < m.minWeb || dist > m.webRange) return;
        d.divideScalar(dist); const c = d.dot(fwd); if (c < cone) return;
        const s = c * 1.0 + (dist / m.webRange) * m.farBias + (Math.sign(d.dot(right)) === side ? 0.15 : 0) + (isCrystal ? 0.3 : 0);
        if (s > bs) { bs = s; best = o; }
      };
      for (const p of ctx.near(W, P.pos, m.webRange)) if (!p.dead) consider(p, false);
      for (const X of W.pilots) if (X.crystal) { X.crystal.isCrystal = true; consider(X.crystal, true); }
      return best;
    },
    alive(W, a) { return a.isCrystal ? W.pilots.some((X) => X.crystal === a) : !a.dead; },
    fire(W, P, ctx, side) {
      const Kk = P.K, m = P.m, t = WB.target(W, P, ctx, side, m, Kk.web[-side] && Kk.web[-side].anchor), from = WB.hand(ctx, P, side);
      const to = t ? t.pos.clone() : from.clone().addScaledVector(ctx.axes(P).fwd, m.webRange);
      Kk.web[side] = { state: 'shoot', anchor: t, tip: from.clone(), to, rest: 0, len0: 0, tension: 0, t0: W.t, phase: Kk.shots * 1.7 };
      P.stats.uses++; Kk.shots++;
    },
    latch(W, P, ctx, side) {
      const Kk = P.K, w = Kk.web[side], m = P.m, d = w.anchor.pos.distanceTo(P.pos);
      w.state = 'held'; w.len0 = d; w.rest = Math.max(m.minRest, d * m.restFraction); w.tip.copy(w.anchor.pos);
      if (w.anchor.flash !== undefined) { w.anchor.flash = 1; W.dirty = true; }
      Kk.latches++; ctx.event(W, P, (side < 0 ? 'Left' : 'Right') + ' web ' + Math.round(d) + ' u');
    },
    let(W, P, side) { const w = P.K.web[side]; if (!w) return; P.K.web[side] = { state: 'retract', tip: w.tip.clone(), t0: W.t, from: w.tip.clone(), phase: w.phase || 0 }; },
  };
  K.web = {
    mechanicName: 'webbing', keyLayout: 'fly', trail: true,
    aiRule: 'It turns to its aim and shoots the web on the side it is not already using at the farthest thing near the crosshair (the course ribbon, mass, its crystal). It lets go of a web once the anchor is within 30 u or falls behind its motion, and shoots the next one: hand over hand. Input-only: the sticks and the two triggers.',
    defaults: { webRange: 220, minWeb: 15, aimCone: 22, farBias: 0.6, webSpeed: 900, stiffness: 4.5, damping: 0.35, restFraction: 0.75, reelRate: 70, minRest: 10, topSpeed: 260, drag: 0.12, bounce: 0.55, perch: 3, perchLead: 0.15, pad: 0.5, look: 1 },
    spec: [
      ['webRange', 60, 400, 5, 'Web range', 'How far a web reaches (u)'],
      ['aimCone', 5, 60, 1, 'Aim cone', 'How far off the crosshair a web will still latch (deg): Spider-Man aims for you inside it'],
      ['farBias', 0, 2, 0.05, 'Prefer far', 'How much a web prefers the farthest anchor in the cone over the one nearest the crosshair (long webs, big arcs)'],
      ['webSpeed', 200, 3000, 50, 'Web speed', 'How fast a web flies out before it latches (u/s)'],
      ['stiffness', 0.5, 15, 0.1, 'Springiness', 'The web\'s spring: pull per unit of stretch (per s squared). High = a snappy yank, low = a soft bungee'],
      ['damping', 0, 3, 0.05, 'Bounce damping', 'How fast the bungee stops bouncing (per s). Low = springy, high = dead'],
      ['restFraction', 0.2, 1, 0.01, 'Latch slack', 'The web\'s rest length at latch, as a share of the distance: below 1 it is born stretched and yanks at once'],
      ['reelRate', 0, 200, 5, 'Pull', 'How fast a held web shortens its rest length (u/s): the zip. Shortening a web you swing on spins you up'],
      ['minRest', 2, 40, 1, 'Shortest web', 'A web never reels shorter than this (u), so the pull never slams you into the anchor'],
      ['perch', 0, 20, 0.5, 'Perch', 'How hard a zip brakes as it reaches its anchor (per s, from Perch lead out)'],
      ['pad', 0, 0.95, 0.05, 'Landing bounce', 'How much of its speed a zip keeps when it lands on its anchor and bounces back (a restitution): 0 = a dead stop, the web then pulls it back in for the next bob'],
      ['perchLead', 0, 0.5, 0.01, 'Perch lead', 'How early a zip starts braking for its anchor (s of closing speed)'],
      ['topSpeed', 80, 500, 5, 'Top speed', 'Speed cap (u/s)'],
      ['drag', 0, 1, 0.01, 'Space drag', 'Lab-only: how fast a coasting hull slows (per s). 0 = true space, it never stops'],
      ['bounce', 0, 1, 0.05, 'Hull bounce', 'How much speed a hull keeps when it bounces off a prism (it never resets)'],
    ],
    init(P) { P.K = { web: { '-1': null, '1': null }, ghost: { '-1': null, '1': null }, shots: 0, latches: 0, bounces: 0, active: false, nextHand: 1 }; P.vel.set(0, 0, 0); P.speed = 0; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K;
      // the sticks only turn the hull (aim); nothing here pushes it
      ctx.steer(P, inp, dt, m.look);
      const trig = { '-1': W.mech && inp.lt > 0.5, '1': W.mech && inp.rt > 0.5 };
      for (const side of [-1, 1]) {
        const held = trig[side], was = !!Kk['held' + side]; Kk['held' + side] = held;
        const w = Kk.web[side];
        if (held && !was) WB.fire(W, P, ctx, side);
        else if (!held && was && w && w.state !== 'retract') WB.let(W, P, side);
      }
      const acc = new ctx.V();
      for (const side of [-1, 1]) {
        const w = Kk.web[side]; if (!w) continue;
        if (w.state === 'shoot') {
          if (w.anchor && !WB.alive(W, w.anchor)) { WB.let(W, P, side); continue; }
          if (w.anchor) w.to.copy(w.anchor.pos);
          const d = w.to.clone().sub(w.tip), L = d.length(), step = m.webSpeed * dt;
          if (L <= step) { w.tip.copy(w.to); if (w.anchor) WB.latch(W, P, ctx, side); else WB.let(W, P, side); } else w.tip.addScaledVector(d, step / L);
          continue;
        }
        if (w.state === 'retract') { const k = (W.t - w.t0) / 0.18; if (k >= 1) Kk.web[side] = null; else w.tip.copy(w.from).lerp(WB.hand(ctx, P, side), k); continue; }
        // held: the elastic web. Reel the rest length while the trigger is held, pull past it, damp only lightly
        if (!WB.alive(W, w.anchor)) { WB.let(W, P, side); continue; }
        w.rest = Math.max(m.minRest, w.rest - m.reelRate * dt);
        const d = w.anchor.pos.clone().sub(P.pos), L = d.length(); if (L < 1e-3) continue;
        const dir = d.divideScalar(L), stretch = L - w.rest; w.tension = stretch > 0 ? clamp(stretch / Math.max(1, w.len0), 0, 1) : 0;
        // damping resists STRETCHING only (TetherMath.ElasticPull's rule): damping the closing speed would brake the zip itself
        if (stretch > 0) { acc.addScaledVector(dir, m.stiffness * stretch); const vr = P.vel.dot(dir); if (vr < 0) acc.addScaledVector(dir, -vr * m.damping * 2); }
        // the perch: close to the anchor the closing speed bleeds off, so a head-on zip lands on what it zipped to and bobs,
        // instead of flying through it (a spring pulled dead-on has nothing to stop it there)
        { const vc = P.vel.dot(dir); if (vc > 0 && L - m.minRest < Math.max(m.minRest * 0.5, vc * m.perchLead)) acc.addScaledVector(dir, -vc * m.perch); }   // braking starts ~0.3 s out
        // the landing: at the shortest web the closing speed REFLECTS at `pad` (a restitution), the web pulls the hull back in, and
        // each bob is that share of the last, a bungee at the end of its drop. (A pad SPRING was tried: stopping 150 u/s inside
        // 10 u needs ~1100 u/s^2, so every setting punched through the anchor.)
        if (L < m.minRest) { const vc = P.vel.dot(dir); if (vc > 0) P.vel.addScaledVector(dir, -(1 + m.pad) * vc); P.pos.copy(w.anchor.pos).addScaledVector(dir, -m.minRest); }
        w.tip.copy(w.anchor.pos);
      }
      P.vel.addScaledVector(acc, dt);
      const held = (Kk.web[-1] && Kk.web[-1].state === 'held') || (Kk.web[1] && Kk.web[1].state === 'held');
      if (!held) P.vel.multiplyScalar(Math.exp(-m.drag * dt));
      const sp = P.vel.length(); if (sp > m.topSpeed) P.vel.multiplyScalar(m.topSpeed / sp);
      ctx.moveVel(P, dt);
      Kk.active = !!held;
      for (const side of [-1, 1]) Kk.ghost[side] = W.mech && !Kk.web[side] ? WB.target(W, P, ctx, side, m, Kk.web[-side] && Kk.web[-side].anchor) : null;
    },
    // a hull that meets a prism bounces off it (a web-slinger kicks off walls); it never resets
    onContact(W, P, p, ctx) {
      const Kk = P.K; for (const s of [-1, 1]) if (Kk.web[s] && Kk.web[s].anchor === p && Kk.web[s].state === 'held') return true;
      const n = P.pos.clone().sub(p.pos); if (n.lengthSq() < 1e-6) n.copy(ctx.axes(P).up); n.normalize();
      const vn = P.vel.dot(n); if (vn < 0) P.vel.addScaledVector(n, -(1 + P.m.bounce) * vn); P.pos.addScaledVector(n, 1.5);
      Kk.bounces++; return true;
    },
    // the AI: hand over hand toward its aim (input-only: it turns with the sticks and squeezes the triggers)
    ai(W, P, aim, base, ctx) {
      const Kk = P.K, out = {}, toAim = aim.clone().sub(P.pos), distAim = toAim.length(); toAim.normalize();
      let holding = 0;
      for (const side of [-1, 1]) {
        const w = Kk.web[side]; if (!w || w.state === 'retract') continue;
        if (w.state === 'held') {
          const d = w.anchor.pos.clone().sub(P.pos), L = d.length(), behind = P.speed > 20 && d.dot(P.vel) < 0;
          // a web that stops bringing the hull closer is an ORBIT (a spring is a central pull: a hull flying past its anchor keeps its
          // sideways speed and circles); the first rule held its crystal web and circled it for 23 s
          // (only while the motion is mostly SIDEWAYS to the web: a hull flying away from its anchor is being braked, not orbiting)
          const sideways = Math.abs(P.vel.dot(d) / Math.max(1e-3, L)) < 0.35 * P.speed;
          if (w.aiL != null && L >= w.aiL - 0.02 && sideways) w.aiStall = (w.aiStall || 0) + (W.t - w.aiT); else w.aiStall = 0; w.aiL = L; w.aiT = W.t;
          if (L > 30 && w.aiStall > 0.35) continue;
          // let go once the anchor is close or behind the motion, unless it is the crystal itself
          if ((L < 30 || behind) && !w.anchor.isCrystal) continue;
          holding++;
        }
        if (side < 0) out.lt = 1; else out.rt = 1;
      }
      // shoot the next web when nothing is pulling, the nose is on the aim, and a target sits in the cone
      if (!holding && !(Kk.web[-1] && Kk.web[-1].state === 'shoot') && !(Kk.web[1] && Kk.web[1].state === 'shoot') && base.err < P.m.aimCone * 0.8) {
        const side = Kk.nextHand; if (Kk.ghost[side] && !Kk.web[side]) { if (side < 0) out.lt = 1; else out.rt = 1; Kk.nextHand = -side; }
      }
      return out;
    },
    // the AI aims at what it would web to: its crystal when it is in range, else the course line far ahead
    // ...else the course line FAR ahead (three quarters of a web), where the next anchor is: the generic pilot looks ~24 u ahead,
    // which suits a hull that flies itself, and webbed whatever was nearest (447 webs, 35 u/s, DNF on I1)
    aiAim(W, P, aim, why, ctx) {
      // the crystal only when the hull is slow or already heading roughly at it (else a web on it is an orbit, see ai)
      if (P.crystal && P.crystal.pos.distanceTo(P.pos) < P.m.webRange * 0.9 && (P.speed < 120 || P.crystal.pos.clone().sub(P.pos).normalize().dot(P.course) > 0.8)) return { aim: P.crystal.pos.clone(), why: 'crystal' };
      if (why === 'turn back') return null;
      // the farthest course point still inside a web's reach (aiming past reach found nothing to web, and a hull with no engine
      // that coasts out of reach of everything is stranded: it drifted 700 u off I1); off the course, the nearest thing at all
      const L = W.track.line, n = L.length, R = P.m.webRange * 0.85; let best = null;
      for (let k = 1; k <= 40; k++) { const q = L[(P.hint + k) % n]; if (q.distanceTo(P.pos) < R) best = q; }
      if (best) return { aim: best.clone(), why: 'web ahead' };
      // ("the nearest thing" was first its own trail, 11 u beside it, inside the shortest web: it never fired again)
      const home = L[P.hint]; let back = null, bd = Infinity;
      for (const p of ctx.near(W, P.pos, P.m.webRange)) { if (p.dead || p.owner === P.i || p.pos.distanceTo(P.pos) < P.m.minWeb * 2) continue; const dh = p.pos.distanceTo(home); if (dh < bd) { bd = dh; back = p; } }
      return back ? { aim: back.pos.clone(), why: 'web back' } : { aim: home.clone(), why: 'stranded' };
    },
    hud(P) {
      const Kk = P.K, row = (side, name) => { const w = Kk.web[side]; if (!w) return [name, Kk.ghost[side] ? 'ready: target in sight' : 'no target in sight', 0, Kk.ghost[side] ? '#9dff5a' : '']; if (w.state === 'shoot') return [name, 'shooting', 0.3, '#7fd7ff']; if (w.state === 'retract') return [name, 'let go', 0, '']; return [name, 'latched \u00b7 ' + Math.round(w.anchor.pos.distanceTo(P.pos)) + ' u', w.tension, '#ffc640']; };
      return [row(-1, 'Left web'), row(1, 'Right web')];
    },
    abilityStates(P) { const m = P.m; return { charge: 'spring ' + m.stiffness.toFixed(1), mass: Math.round(m.topSpeed) + ' u/s cap', space: Math.round(m.webRange) + ' u webs', time: Math.round(m.reelRate) + ' u/s pull' }; },
    hull(ctx, color) { return K.swing.hull(ctx, color); },
    // the web: a twisted two-strand line like a spindle's stem, wavy while it flies or hangs slack, pulled straight as it tightens
    mount(ctx, scene, P) {
      const N = 32, strand = () => { const l = line(ctx, 0xf4f6ff, N); l.material.opacity = 0.95; scene.add(l); return l; };
      const ring = () => { const r = new ctx.THREE.Mesh(new ctx.THREE.TorusGeometry(3.5, 0.3, 6, 24), new ctx.THREE.MeshBasicMaterial({ color: P.domain.color, transparent: true, opacity: 0.5 })); scene.add(r); return r; };
      const o = { N, webs: { '-1': [strand(), strand()], '1': [strand(), strand()] }, rings: { '-1': ring(), '1': ring() } };
      o.dispose = () => { for (const s of [-1, 1]) { scene.remove(o.webs[s][0]); scene.remove(o.webs[s][1]); scene.remove(o.rings[s]); } };
      return o;
    },
    draw(W, P, o, t, ctx) {
      const Kk = P.K, mine = !P.spec.ai || P.i === W.watch, { up, right } = ctx.axes(P);
      for (const s of [-1, 1]) {
        const w = Kk.web[s], st = o.webs[s];
        if (!w) { st[0].visible = st[1].visible = false; } else {
          const a = WB.hand(ctx, P, s), b = w.tip, d = b.clone().sub(a), L = Math.max(1e-3, d.length()), dir = d.clone().divideScalar(L);
          let u = new ctx.V().crossVectors(dir, up); if (u.lengthSq() < 1e-4) u = new ctx.V().crossVectors(dir, right); u.normalize(); const v = new ctx.V().crossVectors(dir, u);
          // amplitude: big and travelling while it flies, a slack wave when held loose, nearly straight taut
          const slack = w.state === 'held' ? 1 - w.tension : 1, amp = Math.min(3.2, 0.6 + L * 0.03) * (0.15 + 0.85 * slack) * (w.state === 'retract' ? 0.6 : 1), turns = Math.max(2, L / 18), speed = w.state === 'shoot' ? 18 : 7;
          for (let k = 0; k < 2; k++) {
            const pts = []; for (let i = 0; i < o.N; i++) { const f = i / (o.N - 1), env = Math.sin(Math.PI * f), ph = f * turns * Math.PI * 2 - t * speed + w.phase + k * Math.PI; pts.push(a.clone().addScaledVector(d, f).addScaledVector(u, Math.cos(ph) * amp * env).addScaledVector(v, Math.sin(ph) * amp * env)); }
            setLine(st[k], pts); st[k].visible = true; st[k].material.color.set(w.state === 'held' ? (w.tension > 0.05 ? 0xffe6a0 : 0xf4f6ff) : 0xcfe9ff);
          }
        }
        const g = Kk.ghost[s], r = o.rings[s]; r.visible = mine && !!g; if (r.visible) { r.position.copy(g.pos); r.lookAt(P.pos); r.material.opacity = 0.35 + 0.25 * Math.sin(t * 6 + s); r.scale.setScalar(s < 0 ? 0.9 : 1.1); }
      }
    },
    preview(g, w, h, t, accent) {
      bg(g, w, h); const u = (t * 0.45) % 1, ax = w * 0.62, ay = h * 0.22; blocks(g, '#3a4380', [[ax, ay], [w * 0.2, h * 0.3], [w * 0.9, h * 0.75]], 8);
      const th = -2.4 + u * 3.2, r = 90 - u * 40, x = ax + Math.sin(th) * r * 1.4, y = ay + Math.cos(th) * r;
      g.strokeStyle = '#f4f6ff'; g.lineWidth = 1.2; for (const k of [0, 1]) { g.beginPath(); for (let i = 0; i <= 24; i++) { const f = i / 24, wv = Math.sin(f * 14 - t * 8 + k * Math.PI) * 4 * Math.sin(Math.PI * f); g.lineTo(lerp(x, ax, f) + wv, lerp(y, ay, f) + wv * 0.5); } g.stroke(); }
      dart(g, accent, x, y, th + Math.PI * 0.5 + 0.3);
    },
  };

  // ================= ricochet: the Flea =================
  K.ricochet = {
    mechanicName: 'bouncing', hullReach: 4.5, aiRule: 'It aims at a prism that lies between it and its crystal, presses RT just before the predicted contact (inside 40% of the window), and crouches to hop when it has crawled below 70% of cruise with no mass near.',
    defaults: { crawl: 50, window: 0.18, perfectGain: 1.35, dullLoss: 0.85, topSpeed: 260, grip: 2.2, drag: 0.25, hopCharge: 0.6, hopMin: 60, hopMax: 160, tellRange: 160 },
    spec: [['crawl', 15, 80, 1, 'Crawl speed', 'Speed it settles to between bounces (u/s)'], ['window', 0.06, 0.5, 0.01, 'Perfect window', 'Press RT within this many seconds of a contact for a perfect bounce'], ['perfectGain', 1.05, 1.8, 0.05, 'Perfect gain', 'Speed multiplier on a perfect bounce'], ['dullLoss', 0.5, 1, 0.05, 'Dull bounce', 'Speed multiplier on a bounce with no press'],
      ['topSpeed', 100, 400, 10, 'Top speed', 'Speed cap (u/s)'], ['grip', 0.3, 6, 0.1, 'Velocity grip', 'How fast the velocity turns toward the nose between bounces (per second): low = ballistic'], ['drag', 0.05, 1.5, 0.05, 'Momentum fade', 'How fast speed above crawl fades (per second)'], ['hopCharge', 0.2, 1.5, 0.05, 'Hop charge time', 'Seconds of LT crouch for a full hop'], ['hopMax', 60, 260, 5, 'Full hop', 'Speed of a fully charged hop (u/s)'], ['tellRange', 60, 300, 10, 'Tell range', 'How far ahead the bounce tell looks (u)']],
    init(P) { P.K = { pressT: -9, bounceT: -9, dullAt: -9, chain: 0, charge: 0, crouch: false, next: null, nextT: 9, active: false, perfects: 0 }; },
    predict(W, P, ctx) { const m = P.m; let best = null, bt = 9; for (const p of ctx.near(W, P.pos, m.tellRange)) { if (!isMass(p)) continue; const d = p.pos.clone().sub(P.pos), along = d.dot(P.course); if (along < 2) continue; const off = Math.sqrt(Math.max(0, d.lengthSq() - along * along)); if (off > 6.5) continue; const t = along / Math.max(1, P.speed); if (t < bt) { bt = t; best = p; } } P.K.next = best; P.K.nextT = bt; return best; },
    // the bounce surface: a prism is a long box, so the normal is the hull's offset from the prism's AXIS (hit the ribbon at a
    // shallow angle and you skip along it, keeping your along-track speed), falling back to the centre when the hull is on the axis
    normal(P, p, ctx) { const axis = new ctx.V(0, 0, 1).applyQuaternion(p.quat), d = P.pos.clone().sub(p.pos), n = d.clone().addScaledVector(axis, -d.dot(axis)); if (n.lengthSq() < 0.25) n.copy(new ctx.V(0, 1, 0).applyQuaternion(P.quat)); return n.normalize(); },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K, { fwd } = ctx.axes(P);
      ctx.steer(P, inp, dt, 1);
      if (edge(P, 'rtWas', inp.rt > 0.5)) { Kk.pressT = W.t; if (W.t - Kk.dullAt <= m.window / 2) { P.speed = Math.min(m.topSpeed, P.speed * (m.perfectGain / m.dullLoss)); Kk.chain++; Kk.perfects++; P.stats.uses++; Kk.dullAt = -9; ctx.event(W, P, 'Late but perfect! chain ' + Kk.chain); } }
      Kk.crouch = inp.lt > 0.3;
      if (Kk.crouch) { P.K.ltWas = true; Kk.charge = Math.min(1, Kk.charge + dt / m.hopCharge); P.speed += (15 - P.speed) * (1 - Math.exp(-4 * dt)); }
      else if (fall(P, 'ltWas', inp.lt > 0.3) && Kk.charge > 0.05) { P.speed = Math.max(P.speed, lerp(m.hopMin, m.hopMax, Kk.charge)); P.course.copy(fwd); Kk.charge = 0; ctx.event(W, P, 'Hop'); }
      else { P.K.ltWas = false; const k = P.speed > m.crawl ? m.drag : 2.0; P.speed += (m.crawl * P.boost - P.speed) * (1 - Math.exp(-k * dt)); }
      P.course.lerp(fwd, 1 - Math.exp(-m.grip * dt)).normalize();
      P.vel.copy(P.course).multiplyScalar(P.speed); P.pos.addScaledVector(P.course, P.speed * P.slow * dt);
      K.ricochet.predict(W, P, ctx);
      if (W.t - Kk.bounceT > 4) Kk.chain = 0;   // a chain that is not kept up is lost
      Kk.active = (Kk.chain > 0 && W.t - Kk.bounceT < 2.5) || Kk.crouch;
    },
    onContact(W, P, p, ctx) {
      const m = P.m, Kk = P.K, n = K.ricochet.normal(P, p, ctx), vel = P.course.clone().multiplyScalar(P.speed), vn = vel.dot(n);
      if (vn < 0) vel.addScaledVector(n, -2 * vn); P.pos.addScaledVector(n, 2.5);
      const perfect = W.t - Kk.pressT >= 0 && W.t - Kk.pressT <= m.window / 2;
      P.speed = Math.min(m.topSpeed, vel.length() * (perfect ? m.perfectGain : m.dullLoss)); if (vel.lengthSq() > 1e-4) P.course.copy(vel).normalize();
      P.quat.slerp(new ctx.Q().setFromRotationMatrix(new ctx.THREE.Matrix4().lookAt(new ctx.V(), P.course.clone().negate(), new ctx.V(0, 1, 0))), 0.8);
      Kk.bounceT = W.t; p.flash = 1; W.dirty = true;
      if (perfect) { Kk.chain++; Kk.perfects++; P.stats.uses++; ctx.event(W, P, 'Perfect bounce! chain ' + Kk.chain + ' \u00b7 ' + Math.round(P.speed) + ' u/s'); } else { Kk.chain = 0; Kk.dullAt = W.t; ctx.event(W, P, 'Dull bounce'); }
      return true;
    },
    aiAim(W, P, aim, why, ctx) {
      const m = P.m; if (why === 'turn back') return null;
      if (why === 'line') return { aim: aim.clone().add(new ctx.V(0, -8, 0)), why: 'skip' };   // fly AT the ribbon, not above it: every contact is a skip
      const dir = aim.clone().sub(P.pos), dist = dir.length(); dir.normalize(); let best = null, bs = 0;
      for (const p of ctx.near(W, P.pos, Math.min(m.tellRange, dist))) { if (!isMass(p)) continue; const d = p.pos.clone().sub(P.pos), l = d.length(); if (l < 25) continue; const c = d.divideScalar(l).dot(dir); if (c > 0.85 && c > bs) { bs = c; best = p; } }
      return best ? { aim: best.pos.clone(), why: 'bounce' } : null;
    },
    ai(W, P, aim, base, ctx) { const m = P.m, Kk = P.K; const out = {}; if (Kk.next && Kk.nextT < m.window * 0.4) out.rt = 1; if (!Kk.next && P.speed < m.crawl * 0.7 && base.err < 20) out.lt = Kk.charge < 1 ? 1 : 0; return out; },
    hud(P) { const m = P.m, Kk = P.K, t = Kk.nextT; return [['Bounce in', Kk.next ? t.toFixed(2) + ' s' : (Kk.crouch ? 'hop ' + Math.round(Kk.charge * 100) + '%' : 'no mass ahead'), Kk.next ? 1 - clamp(t / 1.5, 0, 1) : Kk.charge, Kk.next && t <= m.window ? '#9dff5a' : ''], ['Chain', '\u00d7' + Kk.chain, clamp(Kk.chain / 6, 0, 1)]]; },
    abilityStates(P) { const m = P.m; return { charge: '\u00d7' + m.perfectGain.toFixed(2) + ' perfect', mass: Math.round(m.topSpeed) + ' u/s cap', space: Math.round(m.hopMax) + ' u/s hop', time: (m.window * 1000).toFixed(0) + ' ms window' }; },
    hull(ctx, color) { const g = new ctx.THREE.Group(), m = mat(ctx, color); const b = new ctx.THREE.Mesh(new ctx.THREE.SphereGeometry(2.6, 10, 8), m); b.scale.set(1, 0.8, 1.3); g.add(b); g.add(box(ctx, m, 0.8, 3.5, 1, -2.4, -1, 1.5)); g.add(box(ctx, m, 0.8, 3.5, 1, 2.4, -1, 1.5)); return g; },
    poseHull(h, P) { h.scale.setScalar(1 + 0.4 * Math.exp(-(P.K.tSince || 9))); },   // the hull puffs on a bounce
    draw(W, P) { P.K.tSince = (W.t - P.K.bounceT) * 6; },
    preview(g, w, h, t, accent) { bg(g, w, h); blocks(g, '#3a4380', [[w * 0.2, h * 0.8], [w * 0.5, h * 0.18], [w * 0.8, h * 0.78], [w * 0.95, h * 0.3]], 9); const pts = [[w * 0.05, h * 0.5], [w * 0.2, h * 0.75], [w * 0.5, h * 0.23], [w * 0.8, h * 0.73], [w * 0.95, h * 0.35]]; const u = (((t * 0.6) % 4) + 4) % 4 || 0, i = Math.min(3, Math.floor(u)), f = u - i, a = pts[i], b = pts[i + 1]; const x = lerp(a[0], b[0], f), y = lerp(a[1], b[1], f); g.strokeStyle = accent + '55'; g.lineWidth = 1; g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (const p of pts) g.lineTo(p[0], p[1]); g.stroke(); if (f < 0.15) { g.strokeStyle = '#9dff5a'; g.lineWidth = 2; g.beginPath(); g.arc(a[0], a[1], 12 + f * 60, 0, Math.PI * 2); g.stroke(); } g.fillStyle = accent; g.beginPath(); g.arc(x, y, 6, 0, Math.PI * 2); g.fill(); },
  };

  // ================= soar: the Albatross =================
  K.soar = {
    mechanicName: 'soaring', aiRule: 'Below 90 u/s it folds (RT) and noses down until it has 150 again; high above the line and slowing it folds to come back down; in an updraft with speed to spare it spreads (LT) and climbs. The line pilot points the nose; gravity does the rest.',
    defaults: { g: 25, liftK: 0.0065, dragK: 0.00008, spreadLift: 1.8, spreadDrag: 2.2, foldLift: 0.3, foldDrag: 0.45, thermal: 15, thermalR: 70, thermalH: 350, topSpeed: 300, stall: 30, grip: 4, maxLift: 120 },
    spec: [['g', 0, 40, 0.5, 'Ballast', 'The Albatross\'s own gravity (u/s squared): nothing else in the HyperSea falls. Heavy on purpose: at 10 a dive for 60 u/s took 16 s and 1,100 u of height; at 25 it is a 3 s plunge the pilot can pay back'], ['liftK', 0.0005, 0.03, 0.0005, 'Wing lift', 'Lift per speed squared at neutral wings and a quarter angle of attack (level at about 125 u/s; it was 60, a third of the racers, and the AI could never pay a crystal dive back)'], ['dragK', 0.00002, 0.003, 0.00002, 'Drag', 'Drag per speed squared at neutral wings: a glide ratio of about 8 at 125 u/s (at 0.0004 it was 1.6, a brick, and a dive bought no speed)'], ['spreadLift', 1, 3, 0.1, 'Spread lift', 'Lift multiplier with wings spread (LT)'], ['spreadDrag', 1, 4, 0.1, 'Spread drag', 'Drag multiplier with wings spread'],
      ['foldLift', 0.05, 1, 0.05, 'Fold lift', 'Lift multiplier with wings folded (RT)'], ['foldDrag', 0.1, 1, 0.05, 'Fold drag', 'Drag multiplier folded'], ['maxLift', 15, 120, 5, 'Wing limit', 'The most lift the wings can carry (u/s squared): past it a dive is a dive'], ['thermal', 0, 60, 1, 'Updraft', 'Upward acceleration in the column above mass (u/s squared, at neutral wings): below the ballast at neutral, above it only with the wings spread, so soaring is a choice (at 22 the whole ribbon was an elevator and no dive could get down through it)'], ['thermalR', 20, 200, 5, 'Updraft radius', 'How far from a prism its updraft reaches sideways (u)'], ['thermalH', 50, 800, 10, 'Updraft height', 'How high above mass the updraft reaches (u)'], ['topSpeed', 100, 500, 10, 'Top speed', 'Speed cap (u/s)'], ['stall', 10, 60, 1, 'Stall speed', 'Below it the nose barely answers (u/s)']],
    init(P) { P.K = { spread: 0, fold: 0, up: 0, active: false, thermals: 0, wasUp: false, column: null }; P.vel.set(0, 0, 0).addScaledVector(P.course, 130); P.speed = 130; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K; Kk.spread = W.mech ? inp.lt : 0; Kk.fold = W.mech ? inp.rt : 0;   // the control: neutral wings, no updraft
      const auth = clamp(P.speed / (m.stall * 1.6), 0.25, 1);
      ctx.steer(P, inp, dt, auth, { pitchYaw: 95, roll: 140 });
      const { fwd, up } = ctx.axes(P), v = P.vel.length();
      const liftMul = lerp(lerp(1, m.spreadLift, Kk.spread), m.foldLift, Kk.fold), dragMul = lerp(lerp(1, m.spreadDrag, Kk.spread), m.foldDrag, Kk.fold);
      const acc = new ctx.V(0, -m.g, 0);
      // lift follows the angle of attack, as a wing's does: a nose above the flight path pulls, a nose below it pushes down, so the
      // pilot's pitch is the lift control (an always-on lift along hull-up looped the hull at any speed). Capped at maxLift.
      // It acts PERPENDICULAR to the flight path (hull-up with its along-track part removed), as a wing's does, so lift never
      // does work: only gravity and drag change the speed, and a dive buys exactly the speed a climb spends. Lift along hull-up
      // itself put ~90 u/s^2 against the velocity in a hard pull-up and bled 127 u/s to 54 in two seconds.
      const velDir = v > 1e-3 ? P.vel.clone().divideScalar(v) : fwd.clone(), aoaF = clamp(0.25 + 3 * -velDir.dot(up), -0.5, 2.5);
      const liftDir = up.clone().addScaledVector(velDir, -up.dot(velDir)); if (liftDir.lengthSq() > 1e-6) liftDir.normalize(); else liftDir.copy(up);
      acc.addScaledVector(liftDir, clamp(m.liftK * v * v * liftMul * aoaF, -m.maxLift, m.maxLift));
      if (v > 1e-3) acc.addScaledVector(P.vel, -m.dragK * v * dragMul);
      // the updraft: a column above every prism within thermalR sideways, up to thermalH above it
      let col = null; for (const p of ctx.near(W, new ctx.V(P.pos.x, P.pos.y - m.thermalH / 2 + 30, P.pos.z), Math.max(m.thermalR, m.thermalH / 2 + 30) + 20)) { if (!isMass(p)) continue; const dy = P.pos.y - p.pos.y; if (dy < -60 || dy > m.thermalH) continue; if (Math.hypot(P.pos.x - p.pos.x, P.pos.z - p.pos.z) > m.thermalR) continue; col = p; break; }
      if (!W.mech) col = null;
      Kk.up = col ? m.thermal * liftMul : 0; Kk.column = col; if (col) acc.y += Kk.up;
      if (col && !Kk.wasUp) { Kk.thermals++; P.stats.uses++; ctx.event(W, P, 'Updraft'); } Kk.wasUp = !!col;
      P.vel.addScaledVector(acc, dt);
      const sp = P.vel.length(); if (sp > 1e-3) { const dir = P.vel.clone().divideScalar(sp); dir.lerp(fwd, 1 - Math.exp(-m.grip * dt * auth)).normalize(); P.vel.copy(dir).multiplyScalar(Math.min(m.topSpeed, sp)); }
      ctx.moveVel(P, dt);
      Kk.active = !!col || Kk.fold > 0.5;
    },
    aiAim(W, P, aim, why, ctx) { return why === 'line' ? { aim: aim.clone().add(new ctx.V(0, 120, 0)), why } : null; },   // fly HIGH in the ribbon's updraft (it reaches 350 u up): a dive needs room below it, and the hull stays clear of the mass
    // a glider brushing mass skips off it, never reset: the velocity into the prism is reflected (taking it away instead left
    // the hull lying on the ribbon under its own ballast at 20 u/s)
    onContact(W, P, p, ctx) { const n = P.pos.clone().sub(p.pos).normalize(), vn = P.vel.dot(n); if (vn < 0) P.vel.addScaledVector(n, -2 * vn * 0.9); P.pos.addScaledVector(n, 2); return true; },
    // slow and OUT of an updraft: nose down and dive for speed (harder when it has fallen below the line). Slow IN an updraft it
    // spreads and climbs instead (below), so it never dives into the ribbon it is riding.
    // the energy cycle a soaring pilot flies: below 90 u/s it DIVES (fold, nose down) until it has 150, then it flies the line nose-up,
    // trading the speed back for height, spreading in a column to take the free lift. Hysteresis, so it never dithers at the edge.
    // A dive is an ATTITUDE, the nose held about 40 degrees below the horizon by the aim controller, never a held stick: a pitch
    // push added to the base aim (120 u above the line) never beat a full stick-up, and a held stick is a pitch RATE, which looped
    // the hull 400 degrees in eight seconds under the line, bleeding 90 u/s to 56 and never reaching the 150 that ends the dive.
    aiSticks(W, P, aim, base, ctx) {
      const Kk = P.K; if (P.speed < 90) Kk.diving = true; else if (P.speed > 150 || P.pos.y < aim.y - 200) Kk.diving = false; if (!Kk.diving) return null;   // a dive ends with the speed, or 200 u under the line
      const { fwd } = ctx.axes(P), flat = new ctx.V(fwd.x, 0, fwd.z); if (flat.lengthSq() < 1e-4) flat.set(P.course.x, 0, P.course.z); flat.normalize();
      const d = ctx.aimAt(P, P.pos.clone().addScaledVector(flat, 120).add(new ctx.V(0, -100, 0))); return { L: d.L, R: d.R };
    },
    ai(W, P, aim) {
      const Kk = P.K, above = P.pos.y - aim.y, out = {};
      if (Kk.diving) { out.rt = 1; return out; }
      if (above > 60 && P.speed < 130) { out.rt = 1; return out; }  // high and slowing: dive back to the line
      if (Kk.column && P.speed > 110) out.lt = 1;                  // in lift with speed to spare: spread and climb
      return out;
    },
    hud(P) { const m = P.m, Kk = P.K; return [['Updraft', Kk.column ? '+' + Kk.up.toFixed(0) + ' u/s\u00b2' : 'none here', Kk.up / Math.max(1, m.thermal * m.spreadLift), Kk.column ? '#9dff5a' : ''], ['Wings', Kk.fold > 0.5 ? 'folded (dive)' : Kk.spread > 0.5 ? 'spread (lift)' : 'glide', Kk.fold > 0.5 ? Kk.fold : Kk.spread]]; },
    abilityStates(P) { const m = P.m; return { charge: '+' + m.thermal.toFixed(0) + ' updraft', mass: 'g ' + m.g.toFixed(1), space: 'lift ' + (m.liftK * 1000).toFixed(2), time: 'drag ' + (m.dragK * 1000).toFixed(2) }; },
    hull(ctx, color) { const g = new ctx.THREE.Group(), m = mat(ctx, color); g.add(box(ctx, m, 1.6, 1.4, 8)); const wl = box(ctx, m, 14, 0.3, 2.4, -7.5, 0, 0.5), wr = box(ctx, m, 14, 0.3, 2.4, 7.5, 0, 0.5); wl.name = 'wl'; wr.name = 'wr'; g.add(wl); g.add(wr); g.add(box(ctx, m, 4, 0.3, 1.5, 0, 0.3, 3.8)); return g; },
    poseHull(h, P) { const s = lerp(lerp(1, 1.3, P.K.spread), 0.45, P.K.fold); for (const n of ['wl', 'wr']) { const w = h.getObjectByName(n); if (w) { w.scale.x = s; w.position.x = Math.sign(w.position.x) * 7.5 * s; } } },
    mount(ctx, scene, P) { const c = new ctx.THREE.Mesh(new ctx.THREE.CylinderGeometry(1, 1, 1, 16, 1, true), new ctx.THREE.MeshBasicMaterial({ color: 0x9dff5a, transparent: true, opacity: 0.08, side: ctx.THREE.DoubleSide, depthWrite: false })); scene.add(c); return { c, dispose() { scene.remove(c); } }; },
    draw(W, P, o, t) { const m = P.m, col = P.K.column; o.c.visible = !!col; if (col) { o.c.position.set(col.pos.x, col.pos.y + m.thermalH / 2, col.pos.z); o.c.scale.set(m.thermalR, m.thermalH, m.thermalR); o.c.material.opacity = 0.06 + 0.03 * Math.sin(t * 2); } },
    preview(g, w, h, t, accent) { bg(g, w, h); blocks(g, '#3a4380', [[w * 0.3, h * 0.85], [w * 0.34, h * 0.86], [w * 0.75, h * 0.86], [w * 0.79, h * 0.84]], 9); g.strokeStyle = '#9dff5a33'; g.lineWidth = 8; for (const x of [w * 0.32, w * 0.77]) { g.beginPath(); g.moveTo(x, h * 0.8); g.lineTo(x, h * 0.15); g.stroke(); } const u = (t * 0.25) % 1, x = u * w, y = h * 0.45 + Math.sin(u * Math.PI * 2 * 2) * h * 0.25, a = Math.atan2(Math.cos(u * Math.PI * 4) * h * 0.25 * 4 * Math.PI / w, 1) * 0.5; g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = accent; g.fillRect(-18, -1.5, 36, 3); g.fillRect(-4, -2.5, 10, 5); g.restore(); },
  };

  // ================= slipstream: the Remora =================
  K.slipstream = {
    mechanicName: 'drafting', aiRule: 'It heads for the wake of the nearest rival ahead (within 300 u) unless its crystal is within 150 u, latches (LT) when within reach behind it, and slings when the crystal comes within 180 u, after 4 s of tow, or when the rival is slower than its own cruise.',
    defaults: { aloneCap: 55, draftCap: 1.3, draftR: 14, railDraft: 1.15, latchReach: 60, towGap: 16, slingMult: 1.7, slingBonus: 40, slingTime: 2.5, topSpeed: 240, petalRate: 0 },
    spec: [['aloneCap', 20, 120, 1, 'Alone cap', 'Top speed with nothing to draft (u/s)'], ['draftCap', 1, 1.8, 0.05, 'Draft cap', 'In a rival\'s wake your cap is their speed times this'], ['draftR', 5, 40, 1, 'Wake width', 'How far from a rival\'s path its wake still drafts you (u)'], ['railDraft', 1, 1.6, 0.05, 'Rail draft', 'Cap multiplier beside a rival\'s laid rail'],
      ['latchReach', 20, 150, 5, 'Latch reach', 'How close behind a rival LT can latch (u)'], ['towGap', 8, 40, 1, 'Tow gap', 'Where the latched hull rides behind the rival (u)'], ['slingMult', 1, 2.5, 0.05, 'Sling', 'Release speed as a multiple of the rival\'s'], ['slingBonus', 0, 120, 5, 'Draft bonus', 'Extra sling speed from a full draft meter (u/s)'], ['slingTime', 0.5, 6, 0.1, 'Sling fade', 'Seconds a sling takes to fade'], ['topSpeed', 100, 400, 10, 'Top speed', 'Speed cap (u/s)'], ['petalRate', 0, 2, 0.1, 'Leech', 'Petals taken per second while latched (PvP is petals only)']],
    init(P) { P.K = { drafting: null, latched: null, latchT: 0, draft: 0, slingUntil: -9, slingSpeed: 0, active: false, slings: 0 }; },
    wakeOf(P, R, m) { let best = null, bd = m.draftR * m.draftR; for (const s of R.wake) { const d = s.pos.distanceToSquared(P.pos); if (d < bd) { bd = d; best = s; } } return best; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K, { fwd } = ctx.axes(P);
      if (Kk.latched && (Kk.latched.finishT != null || Kk.latched.pos.distanceTo(P.pos) > m.latchReach * 2.5)) Kk.latched = null;
      if (Kk.latched) {
        const R = Kk.latched; if (inp.lt <= 0.5 || inp.rt > 0.5) { K.slipstream.sling(W, P, R, ctx); }
        else {
          ctx.steer(P, inp, dt, 0.3);
          const want = R.pos.clone().addScaledVector(R.course, -m.towGap); P.pos.lerp(want, 1 - Math.exp(-8 * dt)); P.course.copy(R.course); P.speed = R.speed; P.vel.copy(P.course).multiplyScalar(P.speed);
          P.quat.slerp(R.quat, 1 - Math.exp(-6 * dt)); Kk.draft = Math.min(1, Kk.draft + dt / 2); Kk.latchT += dt;
          if (m.petalRate > 0) { P.petals += m.petalRate * dt; }
          Kk.active = true; return;
        }
      }
      ctx.steer(P, inp, dt, 1);
      let cap = m.aloneCap, drafting = null;
      for (const R of ctx.rivals(W, P)) { if (R.pos.distanceTo(P.pos) > 260) continue; const s = K.slipstream.wakeOf(P, R, m); if (s && R.pos.clone().sub(P.pos).dot(fwd) > -10) { const c = Math.max(m.aloneCap, R.speed * m.draftCap); if (c > cap) { cap = c; drafting = R; } } }
      if (!drafting) { const rail = ctx.nearest(W, P.pos, m.draftR, (p) => p.kind === 'rail' && p.owner !== P.i); if (rail) cap = m.aloneCap * m.railDraft; }
      if (!W.mech) { cap = m.aloneCap; drafting = null; }   // the control: no draft at all
      Kk.drafting = drafting; if (drafting) Kk.draft = Math.min(1, Kk.draft + dt / 4);
      if (W.t < Kk.slingUntil) cap = Math.max(cap, Kk.slingSpeed * (Kk.slingUntil - W.t) / m.slingTime + m.aloneCap * (1 - (Kk.slingUntil - W.t) / m.slingTime));
      const target = Math.min(m.topSpeed, cap * Math.max(0.5, P.throttle) * P.boost);
      ctx.move(P, dt, target, P.F.grip, P.speed > target ? 0.8 : P.F.accel);
      if (edge(P, 'ltWas', inp.lt > 0.5)) { let best = null, bd = m.latchReach; for (const R of ctx.rivals(W, P)) { const d = R.pos.clone().sub(P.pos), l = d.length(); if (l < bd && d.dot(fwd) > l * 0.3) { bd = l; best = R; } } if (best) { Kk.latched = best; Kk.latchT = 0; ctx.event(W, P, 'Latched onto ' + best.domain.name); P.stats.uses++; } }
      Kk.active = !!drafting || W.t < Kk.slingUntil;
    },
    sling(W, P, R, ctx) { const m = P.m, Kk = P.K; Kk.slingSpeed = Math.min(m.topSpeed, R.speed * m.slingMult + m.slingBonus * Kk.draft); Kk.slingUntil = W.t + m.slingTime; P.speed = Kk.slingSpeed; P.vel.copy(P.course).multiplyScalar(P.speed); Kk.slings++; Kk.latched = null; Kk.draft = 0; ctx.event(W, P, 'Sling! ' + Math.round(Kk.slingSpeed) + ' u/s'); },
    aiAim(W, P, aim, why, ctx) { if (why === 'turn back' || P.K.latched) return null; const m = P.m; if (P.crystal && P.crystal.pos.distanceTo(P.pos) < 150) return null; const { fwd } = ctx.axes(P); let best = null, bd = 300; for (const R of ctx.rivals(W, P)) { const d = R.pos.clone().sub(P.pos), l = d.length(); if (l < bd && d.dot(fwd) > 0) { bd = l; best = R; } } return best ? { aim: best.pos.clone().addScaledVector(best.course, -(m.towGap + 10)), why: 'draft' } : null; },
    ai(W, P, aim, base, ctx) { const m = P.m, Kk = P.K; if (Kk.latched) { const R = Kk.latched, near = P.crystal && P.crystal.pos.distanceTo(P.pos) < 180; return { lt: (near || Kk.latchT > 4 || R.speed < m.aloneCap) ? 0 : 1 }; } const { fwd } = ctx.axes(P); for (const R of ctx.rivals(W, P)) { const d = R.pos.clone().sub(P.pos), l = d.length(); if (l < m.latchReach * 0.8 && d.dot(fwd) > l * 0.5 && !(P.crystal && P.crystal.pos.distanceTo(P.pos) < 150)) return { lt: 1 }; } return {}; },
    hud(P) { const m = P.m, Kk = P.K, t = Math.max(0, Kk.slingUntil - (P.K._t || 0)); return [['Draft', Kk.latched ? 'towed by ' + Kk.latched.domain.name : Kk.drafting ? 'in ' + Kk.drafting.domain.name + '\'s wake' : 'alone (cap ' + Math.round(m.aloneCap) + ')', Kk.draft, Kk.latched || Kk.drafting ? '#9dff5a' : ''], ['Sling', Kk.latched ? 'release to sling' : Kk.slings + ' slings', Kk.latched ? 1 : 0]]; },
    draw(W, P, o, t, ctx) { P.K._t = W.t; const rs = ctx.rivals(W, P); for (let i = 0; i < o.lines.length; i++) { const R = rs[i], l = o.lines[i]; l.visible = !!R && R.wake.length > 1 && (P.i === W.watch); if (l.visible) { setLine(l, R.wake.map((s) => s.pos)); l.material.color.set(R.domain.color); } } },
    mount(ctx, scene, P) { const lines = [0, 1, 2].map(() => { const l = line(ctx, 0xffffff, 40); l.material.opacity = 0.35; scene.add(l); return l; }); return { lines, dispose() { for (const l of lines) scene.remove(l); } }; },
    abilityStates(P) { const m = P.m; return { charge: '\u00d7' + m.slingMult.toFixed(2) + ' sling', mass: m.petalRate ? m.petalRate.toFixed(1) + ' petals/s' : 'no leech', space: Math.round(m.latchReach) + ' u latch', time: '\u00d7' + m.draftCap.toFixed(2) + ' draft' }; },
    hull(ctx, color) { const g = new ctx.THREE.Group(), m = mat(ctx, color); g.add(box(ctx, m, 2.4, 1.2, 8)); const disc = new ctx.THREE.Mesh(new ctx.THREE.CylinderGeometry(1.6, 1.6, 0.4, 12), m); disc.position.set(0, 0.8, -1.5); g.add(disc); g.add(box(ctx, m, 0.4, 2.2, 1.6, 0, -0.5, 3.6)); return g; },
    preview(g, w, h, t, accent, DOM) { bg(g, w, h); const rx = ((t * 120) % (w + 120)) - 60, ry = h * 0.45; g.strokeStyle = DOM('ruby') + '66'; g.lineWidth = 12; g.beginPath(); g.moveTo(rx - 300, ry); g.lineTo(rx - 14, ry); g.stroke(); dart(g, DOM('ruby'), rx, ry, 0, 1.2); const ph = Math.sin(t * 1.3); const fx = rx - 40 + (ph > 0.6 ? (ph - 0.6) * 220 : 0), fy = ry + (ph > 0.6 ? -(ph - 0.6) * 60 : 0); dart(g, accent, fx, fy, 0, 0.8); if (ph > 0.6) { for (let i = 1; i < 5; i++) { g.globalAlpha = 0.4 - i * 0.08; dart(g, accent, fx - i * 14, fy + i * 3, 0, 0.7); } g.globalAlpha = 1; } },
  };

  // ================= hover: the Dragonfly =================
  K.hover = {
    mechanicName: 'dashing', keyLayout: 'omni', aiRule: 'It turns to face its crystal and thrusts straight at it, strafing out any sideways drift; it dashes when the crystal is more than 150 u away with two or more pips, and brakes when it would overshoot.',
    defaults: { accel: 180, maxSpeed: 75, drag: 2.4, brakeDrag: 8, dashSpeed: 190, dashTime: 0.25, dashPips: 3, dashRegen: 1.2, turn: 150, climb: 90 },
    spec: [['accel', 30, 250, 5, 'Thrust', 'Acceleration from the left stick (u/s squared)'], ['maxSpeed', 30, 160, 5, 'Hover speed', 'Top speed without a dash (u/s)'], ['drag', 0.5, 6, 0.1, 'Drag', 'How fast it stops when the stick is released (per second)'], ['brakeDrag', 2, 20, 0.5, 'Brake', 'Drag with LT held'], ['dashSpeed', 80, 400, 10, 'Dash speed', 'Speed of a dash (u/s)'], ['dashTime', 0.1, 0.8, 0.05, 'Dash time', 'Seconds a dash lasts (hull contacts are ignored meanwhile)'],
      ['dashPips', 1, 5, 1, 'Dash pips', 'How many dashes are banked'], ['dashRegen', 0.3, 4, 0.1, 'Pip regen', 'Seconds to regain one pip'], ['turn', 40, 300, 5, 'Turn rate', 'How fast the right stick turns the nose (deg/s)'], ['climb', 0, 150, 5, 'Climb thrust', 'Acceleration from A (up) / B (down) (u/s squared)']],
    init(P) { P.K = { pips: 3, regenT: 0, dashUntil: -9, active: false, dashes: 0 }; P.vel.set(0, 0, 0); P.speed = 0; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K; Kk.pips = Math.min(Kk.pips, m.dashPips);
      // the right stick turns the nose; roll levels itself
      const dq = new ctx.Q(); dq.setFromAxisAngle(new ctx.V(0, 1, 0), -inp.R.x * m.turn * ctx.DEG * dt); P.quat.multiply(dq); dq.setFromAxisAngle(new ctx.V(1, 0, 0), inp.R.y * m.turn * 0.7 * ctx.DEG * dt); P.quat.multiply(dq);
      { const ax = ctx.axes(P), roll = Math.atan2(ax.right.y, ax.up.y); dq.setFromAxisAngle(new ctx.V(0, 0, 1), -roll * (1 - Math.exp(-3 * dt))); P.quat.multiply(dq); P.quat.normalize(); }
      const { fwd, right, up } = ctx.axes(P);
      const dashing = W.t < Kk.dashUntil;
      if (!dashing) {
        const acc = new ctx.V().addScaledVector(right, inp.L.x * m.accel).addScaledVector(fwd, inp.L.y * m.accel).addScaledVector(up, ((inp.a ? 1 : 0) - (inp.b ? 1 : 0)) * m.climb);
        P.vel.addScaledVector(acc, dt); P.vel.multiplyScalar(Math.exp(-(inp.lt > 0.3 ? m.brakeDrag : m.drag) * dt));
        const sp = P.vel.length(); if (sp > m.maxSpeed * P.boost) P.vel.multiplyScalar((m.maxSpeed * P.boost) / sp);
        if (Kk.pips >= 1 && edge(P, 'rtWas', inp.rt > 0.5)) { const d = new ctx.V().addScaledVector(right, inp.L.x).addScaledVector(fwd, inp.L.y); if (d.lengthSq() < 0.04) d.copy(fwd); d.normalize(); P.vel.copy(d).multiplyScalar(m.dashSpeed); Kk.dashUntil = W.t + m.dashTime; Kk.pips--; Kk.dashes++; P.stats.uses++; ctx.event(W, P, 'Dash'); }
      }
      if (Kk.pips < m.dashPips) { Kk.regenT += dt; if (Kk.regenT >= m.dashRegen) { Kk.regenT = 0; Kk.pips++; } }
      ctx.moveVel(P, dt); if (P.speed < 1) P.course.copy(fwd);
      Kk.active = dashing;
    },
    onContact(W, P) { return W.t < P.K.dashUntil; },
    aiSticks(W, P, aim, base, ctx) {
      const m = P.m, { fwd, right } = ctx.axes(P), to = aim.clone().sub(P.pos), dist = to.length(); to.divideScalar(Math.max(1e-3, dist));
      const desired = to.clone().multiplyScalar(Math.min(m.maxSpeed, 20 + dist * 1.5)), dv = desired.clone().sub(P.vel);
      const R = { x: clamp(base.yawErr * 2, -1, 1), y: clamp(base.pitchErr * 2, -1, 1) };
      const L = { x: clamp(dv.dot(right) / 30, -1, 1), y: clamp(dv.dot(fwd) / 30, -1, 1) };
      P.K._dvUp = dv.y; return { L, R };
    },
    ai(W, P, aim, base) { const m = P.m, Kk = P.K, dist = aim.distanceTo(P.pos); const out = {}; if (Kk._dvUp > 12) out.a = true; else if (Kk._dvUp < -12) out.b = true; if (Kk.pips >= 2 && base.err < 12 && P.speed < m.maxSpeed * 1.1 && P.aimWhy === 'line') out.rt = 1; if (P.aimWhy !== 'line' && P.speed > dist * 1.5 + 10) out.lt = 1; return out; },
    hud(P) { const m = P.m, Kk = P.K; return [['Dash', Kk.pips + ' / ' + m.dashPips + (Kk.pips < m.dashPips ? ' \u00b7 ' + (m.dashRegen - Kk.regenT).toFixed(1) + ' s' : ''), Kk.pips / m.dashPips, Kk.pips >= 1 ? '#9dff5a' : ''], ['Hover', Math.round(P.speed) + ' / ' + Math.round(m.maxSpeed) + ' u/s', clamp(P.speed / m.maxSpeed, 0, 1)]]; },
    abilityStates(P) { const m = P.m; return { charge: Math.round(m.accel) + ' thrust', mass: 'brake ' + m.brakeDrag.toFixed(1), space: Math.round(m.dashSpeed * m.dashTime) + ' u dash', time: m.dashRegen.toFixed(1) + ' s regen' }; },
    hull(ctx, color) { const g = new ctx.THREE.Group(), m = mat(ctx, color); g.add(box(ctx, m, 1.2, 1.2, 9)); for (const [x, z, n] of [[-5, -1, 'w0'], [5, -1, 'w1'], [-4.5, 1.6, 'w2'], [4.5, 1.6, 'w3']]) { const w = box(ctx, m, 8, 0.15, 1.6, x, 0.4, z); w.name = n; g.add(w); } return g; },
    poseHull(h, P, t) { for (let i = 0; i < 4; i++) { const w = h.getObjectByName('w' + i); if (w) w.rotation.z = Math.sin(t * 40 + i) * 0.35 * (i < 2 ? 1 : -1); } },
    preview(g, w, h, t, accent) { bg(g, w, h); blocks(g, '#3a4380', [[w * 0.3, h * 0.3], [w * 0.3, h * 0.7], [w * 0.65, h * 0.5], [w * 0.9, h * 0.25]], 10); const u = (t * 0.7) % 3; let x = w * 0.15, y = h * 0.5; if (u < 1) { x = w * 0.15 + u * w * 0.25; y = h * 0.5; } else if (u < 1.5) { x = w * 0.4; y = h * 0.5 - (u - 1) * 2 * h * 0.3; } else { x = w * 0.4 + (u - 1.5) * w * 0.4; y = h * 0.2; if (u > 1.6 && u < 1.85) { g.strokeStyle = accent + '88'; g.lineWidth = 3; g.beginPath(); g.moveTo(x - 60, y); g.lineTo(x, y); g.stroke(); } } g.fillStyle = accent; g.fillRect(x - 10, y - 2, 20, 4); g.fillStyle = accent + 'aa'; g.fillRect(x - 6, y - 12 + Math.sin(t * 30) * 2, 12, 2); g.fillRect(x - 6, y + 10 - Math.sin(t * 30) * 2, 12, 2); },
  };

  // ================= burrow: the Mole =================
  K.burrow = {
    mechanicName: 'burrowing', aiRule: 'In the open it aims at the nearest mass within 300 u that lies within 50 deg of its crystal, and digs (LT) when no mass is within 80 u ahead, leaving a tunnel for the next lap; inside mass it follows the line, and presses RT as the mass runs out.',
    defaults: { openCruise: 40, openTurn: 90, inRadius: 16, inCap: 150, inTurn: 220, inRamp: 1.5, exitDecay: 2.5, breachWindow: 0.25, breachKick: 1.4, digMult: 1.6, tunnelEvery: 6, tunnelScale: 2.4, topSpeed: 220, grace: 1.5 },
    spec: [['openCruise', 15, 80, 1, 'Open cruise', 'Speed in open space (u/s)'], ['openTurn', 30, 180, 5, 'Open turn', 'Turn rate in open space (deg/s)'], ['inRadius', 6, 40, 1, 'In-mass reach', 'Within this distance of a prism you are inside mass (u)'], ['inCap', 60, 300, 5, 'Mass speed', 'Top speed inside mass (u/s)'], ['inTurn', 60, 400, 10, 'Mass turn', 'Turn rate inside mass (deg/s)'], ['inRamp', 0.3, 4, 0.1, 'Spool up', 'Rate speed climbs inside mass (per second)'],
      ['exitDecay', 0.5, 6, 0.1, 'Momentum keep', 'Seconds the mass speed fades after leaving it'], ['breachWindow', 0.05, 0.6, 0.05, 'Breach window', 'RT within this many seconds of leaving mass pays the kick'], ['breachKick', 1, 1.8, 0.05, 'Breach kick', 'Speed multiplier for a timed breach'], ['digMult', 1, 3, 0.1, 'Dig speed', 'Open cruise multiplier while digging (LT)'], ['tunnelEvery', 3, 15, 1, 'Tunnel spacing', 'A tunnel prism every this many units (u)'], ['tunnelScale', 1, 5, 0.2, 'Tunnel prism', 'Size of a tunnel prism (u)'], ['topSpeed', 100, 400, 10, 'Top speed', 'Speed cap (u/s)']],
    init(P) { P.K = { inMass: false, exitT: -9, exitSpeed: 0, digAcc: 0, active: false, breaches: 0, lastDig: null }; },
    inMass(W, P, ctx, pos) { const m = P.m; for (const p of ctx.near(W, pos || P.pos, m.inRadius + 4)) { if (!isMass(p)) continue; if (p.owner === P.i && W.t - (p.born || 0) < m.grace) continue; if (p.pos.distanceTo(pos || P.pos) <= m.inRadius) return true; } return false; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K, was = Kk.inMass; Kk.inMass = W.mech && K.burrow.inMass(W, P, ctx);   // the control: mass is never a road
      ctx.steer(P, inp, dt, 1, { pitchYaw: Kk.inMass ? m.inTurn : m.openTurn, roll: 130 });
      const dig = inp.lt > 0.5 && !Kk.inMass;
      let target, rate = P.F.accel;
      if (Kk.inMass) { target = Math.min(m.topSpeed, m.inCap * Math.max(0.5, P.throttle) * P.boost); rate = m.inRamp; if (!was) { P.stats.uses++; ctx.event(W, P, 'Into mass'); } }
      else {
        if (was) { Kk.exitT = W.t; Kk.exitSpeed = P.speed; }
        const since = W.t - Kk.exitT, keep = since < m.exitDecay ? lerp(Kk.exitSpeed, m.openCruise, since / m.exitDecay) : 0;
        target = Math.max(keep, m.openCruise * (dig ? m.digMult : 1) * Math.max(0.5, P.throttle) * P.boost); rate = since < m.exitDecay ? 3 : P.F.accel;
        if (edge(P, 'rtWas', inp.rt > 0.5) && since <= m.breachWindow) { P.speed = Math.min(m.topSpeed, P.speed * m.breachKick); Kk.exitSpeed = P.speed; Kk.breaches++; ctx.event(W, P, 'Breach! \u00d7' + m.breachKick.toFixed(2)); }
      }
      if (Kk.inMass) P.K.rtWas = inp.rt > 0.5;
      ctx.move(P, dt, target, P.F.grip, rate);
      if (dig) { Kk.digAcc += P.speed * dt; while (Kk.digAcc >= m.tunnelEvery) { Kk.digAcc -= m.tunnelEvery; ctx.layPrism(W, P, P.pos, P.quat, [m.tunnelScale, m.tunnelScale, m.tunnelEvery * 1.1], { kind: 'tunnel' }); } }
      Kk.active = Kk.inMass;
    },
    onContact() { return true; },   // the Mole passes through mass: contact is its road, never a reset
    aiAim(W, P, aim, why, ctx) { if (P.K.inMass || why === 'turn back') return null; const dir = aim.clone().sub(P.pos).normalize(); let best = null, bs = 0; for (const p of ctx.near(W, P.pos, 300)) { if (!isMass(p) || (p.owner === P.i && W.t - (p.born || 0) < 3)) continue; const d = p.pos.clone().sub(P.pos), l = d.length(); if (l < 20) continue; const c = d.divideScalar(l).dot(dir); if (c > Math.cos(50 * ctx.DEG)) { const s = c - l / 600; if (s > bs) { bs = s; best = p; } } } return best ? { aim: best.pos.clone(), why: 'to mass' } : null; },
    ai(W, P, aim, base, ctx) { const m = P.m, Kk = P.K, out = {}; if (!Kk.inMass) { const ahead = P.pos.clone().addScaledVector(P.course, 50); if (!ctx.nearest(W, ahead, 80, (p) => isMass(p) && p.owner !== P.i)) out.lt = 1; } else { if (!K.burrow.inMass(W, P, ctx, P.pos.clone().addScaledVector(P.course, Math.max(20, P.speed * 0.2)))) out.rt = 1; } return out; },
    hud(P) { const m = P.m, Kk = P.K; return [['Mass', Kk.inMass ? 'inside \u00b7 cap ' + Math.round(m.inCap) : 'open \u00b7 cap ' + Math.round(m.openCruise), clamp(P.speed / m.inCap, 0, 1), Kk.inMass ? '#9dff5a' : ''], ['Breach', Kk.breaches + ' timed', 0]]; },
    abilityStates(P) { const m = P.m; return { charge: '\u00d7' + m.breachKick.toFixed(2) + ' breach', mass: m.tunnelScale.toFixed(1) + ' u tunnel', space: Math.round(m.inRadius) + ' u reach', time: Math.round(m.inCap) + ' u/s in mass' }; },
    hull(ctx, color) { const g = new ctx.THREE.Group(), m = mat(ctx, color); const b = new ctx.THREE.Mesh(new ctx.THREE.ConeGeometry(2.6, 8, 8), m); b.rotation.x = -Math.PI / 2; g.add(b); g.add(box(ctx, m, 1.2, 0.6, 3, -2.4, -1, -1)); g.add(box(ctx, m, 1.2, 0.6, 3, 2.4, -1, -1)); return g; },
    mount(ctx, scene, P) { const s = new ctx.THREE.Mesh(new ctx.THREE.SphereGeometry(1, 14, 10), new ctx.THREE.MeshBasicMaterial({ color: P.domain.color, transparent: true, opacity: 0.12, depthWrite: false })); scene.add(s); return { s, dispose() { scene.remove(s); } }; },
    draw(W, P, o, t) { o.s.visible = P.K.inMass; o.s.position.copy(P.pos); o.s.scale.setScalar(P.m.inRadius * (1 + 0.05 * Math.sin(t * 8))); },
    preview(g, w, h, t, accent) { bg(g, w, h); const band = []; for (let i = 0; i < 26; i++) band.push([w * 0.25 + i * 14, h * 0.5 + Math.sin(i * 0.6) * 14 + ((i % 2) ? 9 : -9)]); blocks(g, '#3a4380', band, 11); const u = (t * 0.4) % 1; let x, s; if (u < 0.3) { x = u / 0.3 * w * 0.25; s = 0.7; } else { x = w * 0.25 + (u - 0.3) / 0.7 * w * 0.72; s = 1.2; } const y = x > w * 0.25 ? h * 0.5 + Math.sin((x - w * 0.25) / 14 * 0.6) * 14 : h * 0.5; if (s > 1) { g.fillStyle = accent + '33'; g.beginPath(); g.arc(x, y, 22, 0, Math.PI * 2); g.fill(); } dart(g, accent, x, y, 0, s); },
  };

  // ================= momentum: the Marlin =================
  K.momentum = {
    mechanicName: 'burning', aiRule: 'It wants a velocity toward its crystal (up to 80% of top speed, less as it closes), points the nose along the difference between that and its velocity, thrusts (RT) when the nose is within 25 deg of it, flips (B) when the correction is behind it, and brakes (LT) when it would overshoot.',
    defaults: { thrust: 70, retro: 45, turn: 180, topSpeed: 220, assist: 1.2, flipTime: 0.3, drag: 0.1, kick: 0 },
    spec: [['thrust', 20, 200, 5, 'Main thrust', 'Acceleration along the nose with RT (u/s squared)'], ['retro', 0, 150, 5, 'Retro thrust', 'Braking acceleration against the velocity with LT (u/s squared)'], ['turn', 60, 360, 10, 'Turn rate', 'How fast the nose turns, free of the velocity (deg/s)'], ['topSpeed', 80, 400, 10, 'Top speed', 'Speed cap (u/s)'],
      ['assist', 0, 4, 0.1, 'Drift assist', 'Lateral damping that bends the velocity toward the nose (per second); 0 = pure Newtonian'], ['flipTime', 0.1, 1, 0.05, 'Flip time', 'Seconds B takes to turn the nose 180 deg'], ['drag', 0, 1, 0.02, 'Space drag', 'A small drag, so it is not forever (per second)']],
    init(P) { P.K = { flipUntil: -9, flipTo: null, active: false, burns: 0, slip: 0 }; P.vel.copy(P.course).multiplyScalar(40); P.speed = 40; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K;
      if (W.t < Kk.flipUntil && Kk.flipTo) P.quat.slerp(Kk.flipTo, 1 - Math.exp(-(6 / m.flipTime) * dt));
      else ctx.steer(P, inp, dt, 1, { pitchYaw: m.turn, roll: 140 });
      if (edge(P, 'bWas', inp.b)) { const { up } = ctx.axes(P); Kk.flipTo = P.quat.clone().premultiply(new ctx.Q().setFromAxisAngle(up, Math.PI)); Kk.flipUntil = W.t + m.flipTime; ctx.event(W, P, 'Flip'); }
      const { fwd } = ctx.axes(P), acc = new ctx.V();
      if (inp.rt > 0.05) { acc.addScaledVector(fwd, m.thrust * inp.rt); if (edge(P, 'rtOn', true)) { Kk.burns++; P.stats.uses++; } } else P.K.rtOn = false;
      const sp = P.vel.length();
      if (inp.lt > 0.05 && sp > 1) acc.addScaledVector(P.vel.clone().divideScalar(sp), -Math.min(m.retro * inp.lt, sp / dt));
      const vLat = P.vel.clone().addScaledVector(fwd, -P.vel.dot(fwd)); acc.addScaledVector(vLat, -m.assist);
      acc.addScaledVector(P.vel, -m.drag);
      P.vel.addScaledVector(acc, dt); const s2 = P.vel.length(); if (s2 > m.topSpeed * P.boost) P.vel.multiplyScalar((m.topSpeed * P.boost) / s2);
      ctx.moveVel(P, dt); if (P.speed < 1) P.course.copy(fwd);
      Kk.slip = Math.acos(clamp(P.course.dot(fwd), -1, 1)) / ctx.DEG;
      Kk.active = inp.rt > 0.3 || W.t < Kk.flipUntil;
    },
    aiSticks(W, P, aim, base, ctx) {
      const m = P.m, to = aim.clone().sub(P.pos), dist = to.length(); to.divideScalar(Math.max(1e-3, dist));
      const want = m.topSpeed * 0.85 * clamp(1 - base.err / 110, 0.3, 1);   // fast when lined up, slower through a turn
      const desired = to.clone().multiplyScalar(Math.min(want, 30 + dist * 1.2)), a = desired.clone().sub(P.vel); P.K._a = a; P.K._dist = dist;
      if (a.length() < 6) return null;
      const point = P.pos.clone().addScaledVector(a.clone().normalize(), 100), s = ctx.aimAt(P, point); P.K._aErr = s.err; return { L: s.L, R: s.R };
    },
    ai(W, P, aim, base, ctx) { const m = P.m, Kk = P.K, a = Kk._a || new ctx.V(), out = {}; const { fwd } = ctx.axes(P); const al = a.length(); if (al > 6 && (Kk._aErr || 0) < 35) out.rt = clamp(al / m.thrust * 1.2, 0.3, 1); if (al > 30 && a.clone().normalize().dot(fwd) < -0.5 && W.t > Kk.flipUntil + 0.5) out.b = true; const closing = P.vel.dot(aim.clone().sub(P.pos).normalize()); if (P.aimWhy !== 'line' && closing > (Kk._dist || 0) * 1.5 + 20) out.lt = 1; return out; },
    hud(P) { const m = P.m, Kk = P.K; return [['Thrust', P.lastInp ? Math.round((P.lastInp.rt || 0) * 100) + '%' : '0%', P.lastInp ? P.lastInp.rt || 0 : 0], ['Drift', Math.round(Kk.slip) + '\u00b0 slip', clamp(Kk.slip / 90, 0, 1), Kk.slip > 30 ? '#c48bff' : '']]; },
    abilityStates(P) { const m = P.m; return { charge: Math.round(m.thrust) + ' thrust', mass: Math.round(m.topSpeed) + ' u/s cap', space: Math.round(m.retro) + ' retro', time: Math.round(m.turn) + '\u00b0/s turn' }; },
    hull(ctx, color) { const g = new ctx.THREE.Group(), m = mat(ctx, color); g.add(box(ctx, m, 1.8, 1.8, 7)); const spear = new ctx.THREE.Mesh(new ctx.THREE.ConeGeometry(0.5, 6, 6), m); spear.rotation.x = -Math.PI / 2; spear.position.z = -6; g.add(spear); g.add(box(ctx, m, 0.3, 3.2, 2.2, 0, 1.2, 2.6)); g.add(box(ctx, m, 5, 0.3, 1.6, 0, 0, 1)); return g; },
    mount(ctx, scene, P) { const l = line(ctx, P.domain.color, 2); l.material.opacity = 0.6; scene.add(l); return { l, dispose() { scene.remove(l); } }; },
    draw(W, P, o) { o.l.visible = P.speed > 5; setLine(o.l, [P.pos, P.pos.clone().addScaledVector(P.vel, 0.8)]); },
    preview(g, w, h, t, accent) { bg(g, w, h); blocks(g, '#3a4380', [[w * 0.5, h * 0.2], [w * 0.55, h * 0.8], [w * 0.9, h * 0.5]], 9); const u = (t * 0.5) % 1, x = u * w, y = h * 0.5 + Math.sin(u * Math.PI) * h * 0.2, a = -0.9 + u * 1.8; g.strokeStyle = accent + '55'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 50, y - Math.cos(u * Math.PI) * 30); g.stroke(); g.fillStyle = '#ffb347'; g.beginPath(); g.moveTo(x - Math.cos(a) * 10, y - Math.sin(a) * 10); g.lineTo(x - Math.cos(a) * 30 + Math.sin(a) * 4, y - Math.sin(a) * 30 - Math.cos(a) * 4); g.lineTo(x - Math.cos(a) * 30 - Math.sin(a) * 4, y - Math.sin(a) * 30 + Math.cos(a) * 4); g.closePath(); g.fill(); dart(g, accent, x, y, a, 1.1); },
  };

  // ================= body: the Eel =================
  K.body = {
    mechanicName: 'coiling', trail: false, aiRule: 'It coils (LT) when its crystal is more than 50 deg off the nose and releases the whip as it comes round; it sheds five segments (RT) on a straight when its body is longer than 16, trading length for speed.',
    defaults: { startLen: 8, maxLen: 30, segGap: 6, cruiseShort: 72, cruiseLong: 45, shedCount: 5, shedKick: 1.25, coilTurn: 2.2, coilGap: 3, whipReach: 10, growPerCrystal: 2, growPerSkims: 10, segScale: 2.2 },
    spec: [['startLen', 2, 20, 1, 'Starting body', 'Segments at the start of a race'], ['maxLen', 10, 60, 1, 'Longest body', 'Segment cap'], ['segGap', 3, 12, 0.5, 'Segment gap', 'Distance between segments (u)'], ['cruiseShort', 30, 150, 1, 'Short cruise', 'Cruise speed at the starting length (u/s)'], ['cruiseLong', 20, 120, 1, 'Long cruise', 'Cruise speed at the longest body (u/s)'],
      ['shedCount', 1, 12, 1, 'Shed', 'Segments RT drops as standing prisms'], ['shedKick', 1, 1.8, 0.05, 'Shed kick', 'Speed multiplier on a shed'], ['coilTurn', 1, 4, 0.1, 'Coil turn', 'Turn multiplier while coiled (LT)'], ['coilGap', 1, 6, 0.5, 'Coil gap', 'Segment gap while coiled: the body bunches (u)'], ['whipReach', 3, 30, 1, 'Whip reach', 'How far from each segment the whip cuts on release (u)'], ['segScale', 1, 5, 0.1, 'Segment size', 'Size of a body segment (u)']],
    init(P) { P.K = { path: [P.pos.clone()], body: [], len: P.m.startLen, coil: 0, whips: 0, sheds: 0, skimAcc: 0, active: false }; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K;
      const coiling = inp.lt > 0.5; Kk.coil += ((coiling ? 1 : 0) - Kk.coil) * (1 - Math.exp(-5 * dt));
      ctx.steer(P, inp, dt, 1 + (m.coilTurn - 1) * Kk.coil);
      const cruise = lerp(m.cruiseShort, m.cruiseLong, clamp((Kk.len - m.startLen) / Math.max(1, m.maxLen - m.startLen), 0, 1));
      ctx.move(P, dt, cruise * Math.max(0.35, P.throttle) * P.boost, P.F.grip, P.F.accel);
      // the path the body follows: a point every unit of travel, trimmed to what the body needs
      const last = Kk.path[Kk.path.length - 1]; if (last.distanceTo(P.pos) >= 1) Kk.path.push(P.pos.clone());
      const need = Math.ceil(Kk.len * m.segGap) + 40; if (Kk.path.length > need) Kk.path.splice(0, Kk.path.length - need);
      const gap = lerp(m.segGap, m.coilGap, Kk.coil), body = Kk.body; body.length = 0; let acc = 0, i = Kk.path.length - 1;
      while (body.length < Kk.len && i > 0) { acc += Kk.path[i].distanceTo(Kk.path[i - 1]); if (acc >= gap) { acc -= gap; body.push(Kk.path[i - 1]); } i--; }
      if (fall(P, 'ltWas', coiling) && Kk.coil > 0.3) {   // the whip: the bunched body snaps straight; rival and neutral mass within reach of any segment is cut
        let cut = 0; for (const seg of body) for (const p of ctx.near(W, seg, m.whipReach + 4)) { if (isMass(p) && p.owner !== P.i && p.kind !== 'track' && seg.distanceTo(p.pos) <= m.whipReach) { ctx.removePrism(W, p); cut++; } }
        Kk.whips++; P.stats.uses++; ctx.event(W, P, 'Whip! ' + cut + ' prisms cut');
      }
      if (edge(P, 'rtWas', inp.rt > 0.5) && Kk.len > Math.max(2, m.startLen)) {
        // the shed segments flick off to the sides of the line, alternating, so the Eel is not laying a wall across its own next lap
        const n = Math.min(m.shedCount, Kk.len - 2), dropped = body.slice(body.length - n), { right } = ctx.axes(P);
        dropped.forEach((seg, i) => ctx.layPrism(W, P, seg.clone().addScaledVector(right, (i % 2 ? 1 : -1) * 9), P.quat, [m.segScale, m.segScale, m.segScale * 1.6], { kind: 'shed', shield: true }));
        Kk.len -= n; P.speed = Math.min(m.cruiseShort * 1.8, P.speed * m.shedKick); Kk.sheds++; Kk.shedT = W.t; P.stats.uses++; ctx.event(W, P, 'Shed ' + n + ' segments \u00b7 \u00d7' + m.shedKick.toFixed(2));
      }
      Kk.active = Kk.coil > 0.3 || W.t - (Kk.shedT || -9) < 1.5;
    },
    onCrystal(W, P) { P.K.len = Math.min(P.m.maxLen, P.K.len + P.m.growPerCrystal); },
    onSkim(W, P) { P.K.skimAcc++; if (P.K.skimAcc >= P.m.growPerSkims) { P.K.skimAcc = 0; P.K.len = Math.min(P.m.maxLen, P.K.len + 1); } },
    stepWorld(W, dt, ctx) {   // a rival's hull in your body = their reset (the body is shielded mass)
      for (const P of W.pilots) { if (!P.K.body) continue; for (const R of W.pilots) { if (R === P || R.finishT != null || (R.K._bodyCool || 0) > W.t) continue; for (const seg of P.K.body) { if (seg.distanceToSquared(R.pos) < (P.m.segScale + 1.6) ** 2) { R.boost = 1; R.slow = Math.min(R.slow, 0.85); R.resets++; R.K._bodyCool = W.t + 0.8; ctx.event(W, R, 'Hit ' + P.domain.name + '\'s body'); break; } } } }
    },
    ai(W, P, aim, base) { const Kk = P.K, out = {}; if (base.err > 50) out.lt = 1; else if (Kk.coil > 0.3 && base.err < 25) out.lt = 0; if (Kk.len > 16 && base.err < 10) out.rt = 1; return out; },
    hud(P) { const m = P.m, Kk = P.K; return [['Body', Kk.len + ' segments', Kk.len / m.maxLen], ['Coil', Math.round(Kk.coil * 100) + '%', Kk.coil, Kk.coil > 0.3 ? '#c48bff' : '']]; },
    abilityStates(P) { const m = P.m; return { charge: '\u00d7' + m.shedKick.toFixed(2) + ' shed', mass: m.segScale.toFixed(1) + ' u segments', space: Math.round(m.whipReach) + ' u whip', time: '\u00d7' + m.coilTurn.toFixed(1) + ' coil turn' }; },
    hull(ctx, color) { const g = new ctx.THREE.Group(), m = mat(ctx, color); const head = new ctx.THREE.Mesh(new ctx.THREE.SphereGeometry(2.4, 10, 8), m); head.scale.set(1, 0.8, 1.4); g.add(head); g.add(box(ctx, m, 0.3, 2.4, 1.6, 0, 1.4, 0.5)); return g; },
    mount(ctx, scene, P) { const n = 64, im = new ctx.THREE.InstancedMesh(new ctx.THREE.BoxGeometry(1, 1, 1), mat(ctx, P.domain.color, { roughness: 0.5 }), n); im.instanceMatrix.setUsage(ctx.THREE.DynamicDrawUsage); im.frustumCulled = false; scene.add(im); return { im, dispose() { scene.remove(im); } }; },
    draw(W, P, o, t, ctx) { const b = P.K.body || [], m4 = new ctx.THREE.Matrix4(), q = new ctx.Q(), s = new ctx.V(), up = new ctx.V(0, 1, 0); let n = 0; for (let i = 0; i < b.length && n < 64; i++) { const a = b[i], nx = b[i + 1] || P.pos, d = nx.clone().sub(a); if (d.lengthSq() > 1e-4) q.setFromRotationMatrix(new ctx.THREE.Matrix4().lookAt(new ctx.V(), d.negate(), up)); const sc = P.m.segScale * (1 - i / (b.length + 2) * 0.5); s.set(sc, sc * 0.8, sc * 1.6); m4.compose(a, q, s); o.im.setMatrixAt(n++, m4); } o.im.count = n; o.im.instanceMatrix.needsUpdate = true; },
    preview(g, w, h, t, accent) { bg(g, w, h); const pts = []; for (let i = 0; i < 18; i++) { const u = t * 0.5 - i * 0.07; pts.push([w * 0.5 + Math.cos(u) * w * 0.3, h * 0.5 + Math.sin(u * 2) * h * 0.3]); } for (let i = pts.length - 1; i >= 1; i--) { const s = 9 - i * 0.35; g.fillStyle = accent; g.globalAlpha = 1 - i * 0.04; g.fillRect(pts[i][0] - s / 2, pts[i][1] - s / 2, s, s); } g.globalAlpha = 1; const a = Math.atan2(pts[0][1] - pts[1][1], pts[0][0] - pts[1][0]); dart(g, accent, pts[0][0], pts[0][1], a, 1.1); blocks(g, '#3a4380', [[w * 0.12, h * 0.2], [w * 0.88, h * 0.82]], 9); },
  };

  // ================= pulse: the Octopus =================
  K.pulse = {
    mechanicName: 'pulsing', aiRule: 'It breathes on a fixed tempo: inhale (LT) for 0.72 s of every second, release; Hard keeps the beat exactly, Easy and Medium press late and lose the chain. It inks (RT) when a rival is within 50 u behind it.',
    defaults: { idle: 20, drag: 0.8, inhaleTime: 0.7, jetMin: 55, jetMax: 205, inhaleDrag: 2.5, beatWindow: 0.15, chainStep: 0.1, chainCap: 1.8, inkCount: 10, inkScale: 2.2, topSpeed: 260, aiTempo: 1.15 },
    spec: [['idle', 5, 60, 1, 'Idle drift', 'Speed it sinks to between pulses (u/s)'], ['drag', 0.1, 3, 0.05, 'Pulse fade', 'How fast a jet fades (per second)'], ['inhaleTime', 0.2, 2, 0.05, 'Inhale time', 'Seconds of LT for a full charge'], ['jetMin', 20, 120, 5, 'Weak jet', 'Jet speed from an empty charge (u/s)'], ['jetMax', 80, 350, 5, 'Full jet', 'Jet speed from a full charge (u/s)'], ['inhaleDrag', 0.5, 6, 0.1, 'Inhale brake', 'Drag while inhaling'],
      ['beatWindow', 0.03, 0.4, 0.01, 'Beat window', 'A release within this fraction of your last interval keeps the chain'], ['chainStep', 0, 0.3, 0.01, 'Chain step', 'Jet multiplier gained per chained pulse'], ['chainCap', 1, 3, 0.1, 'Chain cap', 'Highest jet multiplier'], ['inkCount', 0, 24, 1, 'Ink cloud', 'Danger prisms RT lays behind (costs one pulse of charge)'], ['inkScale', 1, 5, 0.2, 'Ink prism', 'Size of an ink prism (u)'], ['topSpeed', 100, 400, 10, 'Top speed', 'Speed cap (u/s)']],
    init(P) { P.K = { charge: 0, inhaling: false, lastPulseT: -9, interval: 0, chain: 0, mult: 1, ink: 1, pulses: 0, active: false, aiT: -1 }; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K, { fwd } = ctx.axes(P);
      Kk.inhaling = inp.lt > 0.3;
      ctx.steer(P, inp, dt, Kk.inhaling ? 0.7 : 1);
      if (Kk.inhaling) Kk.charge = Math.min(1, Kk.charge + dt / m.inhaleTime);
      if (fall(P, 'ltWas', Kk.inhaling)) {   // the jet; a release on your own beat chains
        const since = W.t - Kk.lastPulseT; let onBeat = false;
        if (Kk.interval > 0 && Kk.lastPulseT > 0) onBeat = Math.abs(since - Kk.interval) <= m.beatWindow * Kk.interval;
        Kk.chain = onBeat ? Kk.chain + 1 : 0; Kk.mult = Math.min(m.chainCap, 1 + m.chainStep * Kk.chain); Kk.interval = since; Kk.lastPulseT = W.t;
        P.speed = Math.min(m.topSpeed, Math.max(P.speed, lerp(m.jetMin, m.jetMax, Kk.charge) * Kk.mult)); P.course.lerp(fwd, 0.7).normalize();
        Kk.ink = Math.min(1, Kk.ink + 0.5); Kk.charge = 0; Kk.pulses++; P.stats.uses++; ctx.event(W, P, (onBeat ? 'On the beat! chain ' + Kk.chain + ' \u00d7' + Kk.mult.toFixed(2) : 'Pulse') + ' \u00b7 ' + Math.round(P.speed) + ' u/s');
      }
      ctx.move(P, dt, m.idle * P.boost, P.F.grip, Kk.inhaling ? m.inhaleDrag : m.drag);
      if (edge(P, 'rtWas', inp.rt > 0.5) && Kk.ink >= 1 && m.inkCount > 0) { const c = P.pos.clone().addScaledVector(P.course, -14), r = W.rand; for (let i = 0; i < m.inkCount; i++) ctx.layPrism(W, P, c.clone().add(new ctx.V(r() * 2 - 1, r() * 2 - 1, r() * 2 - 1).multiplyScalar(9)), P.quat, [m.inkScale, m.inkScale, m.inkScale], { kind: 'ink', danger: true }); Kk.ink = 0; ctx.event(W, P, 'Ink'); }
      Kk.active = Kk.inhaling || W.t - Kk.lastPulseT < 0.6;
    },
    ai(W, P, aim, base, ctx) { const m = P.m, Kk = P.K, out = {}; if (Kk.aiT < 0) Kk.aiT = W.t; const phase = ((W.t - Kk.aiT) % m.aiTempo) / m.aiTempo; out.lt = phase < 0.72 ? 1 : 0; if (Kk.ink >= 1) for (const R of ctx.rivals(W, P)) { const d = R.pos.clone().sub(P.pos); if (d.length() < 50 && d.dot(P.course) < -0.5 * d.length()) { out.rt = 1; break; } } return out; },
    hud(P) { const m = P.m, Kk = P.K, t = Kk._t || 0, ph = Kk.interval > 0 ? ((t - Kk.lastPulseT) / Kk.interval) % 1 : 0, inWin = Kk.interval > 0 && Math.abs((t - Kk.lastPulseT) - Kk.interval) <= m.beatWindow * Kk.interval; return [['Beat', Kk.inhaling ? 'charge ' + Math.round(Kk.charge * 100) + '%' : Kk.interval > 0 ? 'tempo ' + Kk.interval.toFixed(2) + ' s \u00b7 chain ' + Kk.chain + ' \u00d7' + Kk.mult.toFixed(2) : 'hold LT, release', Kk.inhaling ? Kk.charge : ph, inWin ? '#9dff5a' : ''], ['Ink', Kk.ink >= 1 ? 'ready' : Math.round(Kk.ink * 100) + '%', Kk.ink]]; },
    draw(W, P) { P.K._t = W.t; },
    abilityStates(P) { const m = P.m; return { charge: Math.round(m.jetMax) + ' u/s jet', mass: m.inkCount + ' ink prisms', space: Math.round(m.beatWindow * 100) + '% beat window', time: m.inhaleTime.toFixed(2) + ' s inhale' }; },
    hull(ctx, color) { const g = new ctx.THREE.Group(), m = mat(ctx, color); const bulb = new ctx.THREE.Mesh(new ctx.THREE.SphereGeometry(2.8, 12, 10), m); bulb.name = 'bulb'; bulb.scale.set(1, 0.9, 1.3); g.add(bulb); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, c = new ctx.THREE.Mesh(new ctx.THREE.ConeGeometry(0.45, 6, 5), m); c.name = 't' + i; c.position.set(Math.cos(a) * 1.6, Math.sin(a) * 1.6, 4.5); c.rotation.x = Math.PI / 2; g.add(c); } return g; },
    poseHull(h, P, t) { const b = h.getObjectByName('bulb'); if (b) { const k = 1 + 0.45 * P.K.charge; b.scale.set(k, k * 0.9, 1.3 * (1 - 0.2 * P.K.charge)); } const spread = clamp(P.speed / 150, 0, 1); for (let i = 0; i < 8; i++) { const c = h.getObjectByName('t' + i); if (c) { const a = i / 8 * Math.PI * 2, r = 1.6 + 1.8 * (1 - spread) + 0.3 * Math.sin(t * 6 + i); c.position.set(Math.cos(a) * r, Math.sin(a) * r, 4.5); } } },
    preview(g, w, h, t, accent) { bg(g, w, h); const beat = (t * 1.2) % 1, x = w * 0.2 + ((t * 70) % (w * 0.7)), y = h * 0.5; for (let i = 1; i < 4; i++) { g.fillStyle = '#14101c'; g.globalAlpha = 0.9; g.beginPath(); g.arc(x - 40 - i * 26 + ((t * 70) % 1), y + Math.sin(i * 2.1) * 8, 9, 0, Math.PI * 2); g.fill(); } g.globalAlpha = 1; const r = 12 * (1 + 0.5 * (beat < 0.7 ? beat / 0.7 : 0)); g.fillStyle = accent; g.beginPath(); g.ellipse(x, y, r, r * 0.8, 0, 0, Math.PI * 2); g.fill(); for (let i = 0; i < 6; i++) { g.strokeStyle = accent + 'aa'; g.lineWidth = 2; g.beginPath(); g.moveTo(x - r, y - 6 + i * 2.4); g.lineTo(x - r - 18 - (beat > 0.7 ? 14 : 0), y - 10 + i * 4); g.stroke(); } if (beat > 0.7) { g.strokeStyle = '#9dff5a'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, r + 8 + (beat - 0.7) * 60, 0, Math.PI * 2); g.stroke(); } },
  };

  // ================= tentacle: the Octopus, round 2 (Garrett 2026-12-09: the Tether turned into the octopus) =================
  // "have it navigate around the environment like doctor octopus, smoothly moving as tentacles move the player about through
  // terrain in range. power builds as the player is moving through existing prisms. the player can make a dense tunnel of
  // prisms to move through expending power. then makes the current tethers few prisms when it runs out of power."
  // NO ENGINE of its own: the hull goes where its held tentacles carry it. Each arm reaches for any prism in range (the
  // course ribbon, flora mass, trails, its own tunnel), latches, carries, and lets go once the anchor falls behind; a new
  // reach starts every `gait` seconds, so the carry passes from arm to arm and never snaps. Moving THROUGH prisms is its
  // road (no hull reset) and its fuel: each prism it passes within `feedR` adds power, more where they are dense. LT spends
  // power on rings of tunnel prisms round its path (terrain for the next lap, so the loop feeds itself); with no power, or
  // with nothing in reach, it falls back to the Tether's few-prism tether: one anchor prism ahead, alternating sides, every
  // `anchorPeriod`, which the arms then grab (the Tether's AutoTetherRig plant, TT.anchorPoint). RT is a lunge: every held
  // arm contracts at once and lets go. Its own fresh prisms feed nothing for `tunnelGrace` s, so a tunnel pays on the next pass.
  const OC = {
    // grip: the share of full carry the held arms give; one arm carries, two carry well, three carry fully
    grip(n) { return n <= 0 ? 0 : n === 1 ? 0.6 : n === 2 ? 0.88 : 1; },
    arms(P) { return Math.round(P.m.arms + (P.m.l5 && P.m.l5.space ? 2 : 0)); },
    quick(P) { return P.m.l5 && P.m.l5.time ? 0.6 : 1; },
    shoulder(ctx, P, i, n) { const { fwd, right, up } = ctx.axes(P), a = (i + 0.5) / n * Math.PI * 2; return P.pos.clone().addScaledVector(right, Math.cos(a) * 1.6).addScaledVector(up, Math.sin(a) * 1.3).addScaledVector(fwd, 0.6); },
    held(Kk) { let n = 0; for (const A of Kk.arm) if (A.state === 'held') n++; return n; },
    grabbable(p) { return !p.dead && (isMass(p) || p.kind === 'ink'); },
    // the best prism for arm i: ahead of the nose, far toward the edge of reach (it holds longer), on the arm's own side,
    // never one another arm holds or is reaching for, never a fresh prism of its own that sits under the hull
    pick(W, P, ctx, i, n) {
      const m = P.m, Kk = P.K, { fwd, right, up } = ctx.axes(P), a = (i + 0.5) / n * Math.PI * 2, side = right.clone().multiplyScalar(Math.cos(a)).addScaledVector(up, Math.sin(a));
      const taken = Kk.arm.filter((A) => A.anchor && A.state !== 'idle').map((A) => A.anchor); let best = null, bs = -1e9;
      for (const p of ctx.near(W, P.pos, m.reach)) {
        if (!OC.grabbable(p) || taken.includes(p)) continue;
        const d = p.pos.clone().sub(P.pos), dist = d.length(); if (dist < 8 || dist > m.reach) continue; d.divideScalar(dist);
        const ahead = d.dot(fwd); if (ahead < 0.15) continue;
        let spread = 0; for (const q of taken) if (q.pos.distanceToSquared(p.pos) < 100) spread -= 0.5;
        const s = ahead * 1.2 + (dist / m.reach) * 0.7 + d.dot(side) * 0.35 + spread;
        if (s > bs) { bs = s; best = p; }
      }
      return best;
    },
    // the Tether's few-prism tether: one anchor ahead, alternating sides, inside reach
    plant(W, P, ctx) {
      const m = P.m, Kk = P.K, a = ctx.axes(P), lead = clamp(Math.max(28, P.speed * m.anchorLead), 20, m.reach * 0.85);
      const ang = m.anchorAngle * ctx.DEG, at = P.pos.clone().addScaledVector(a.fwd.clone().multiplyScalar(Math.cos(ang)).addScaledVector(a.right, Kk.nextSide * Math.sin(ang)), lead);
      const p = ctx.layPrism(W, P, at, P.quat, [m.anchorScale, m.anchorScale, m.anchorScale], { anchor: true });
      Kk.planted.push(p); if (Kk.planted.length > 60) ctx.removePrism(W, Kk.planted.shift());
      Kk.nextSide = -Kk.nextSide; Kk.anchors++; return p;
    },
    // one ring of the dense tunnel round the path, its phase turned half a gap each ring so the rings weave
    ring(W, P, ctx) {
      const m = P.m, Kk = P.K, c = P.course.clone(), s = new ctx.V().crossVectors(c, new ctx.V(0, 1, 0)); if (s.lengthSq() < 1e-4) s.set(1, 0, 0); s.normalize();
      const u = new ctx.V().crossVectors(s, c).normalize(), N = Math.max(3, Math.round(m.tunnelRing)), ph = (Kk.rings % 2) * Math.PI / N, sc = m.tunnelScale;
      for (let k = 0; k < N; k++) {
        const a = ph + k / N * Math.PI * 2, at = P.pos.clone().addScaledVector(s, Math.cos(a) * m.tunnelR).addScaledVector(u, Math.sin(a) * m.tunnelR);
        const p = ctx.layPrism(W, P, at, P.quat, [sc, sc, m.tunnelEvery * 0.85], { kind: 'tunnel', shield: !!(P.m.l5 && P.m.l5.mass) });
        Kk.tunnel.push(p);
      }
      while (Kk.tunnel.length > m.tunnelCap) ctx.removePrism(W, Kk.tunnel.shift());
      Kk.rings++; Kk.spent += N * m.tunnelCost; Kk.power = Math.max(0, Kk.power - N * m.tunnelCost);
    },
  };
  K.tentacle = {
    mechanicName: 'carried', keyLayout: 'fly', skim: false, trail: false,
    aiRule: 'The arms are automatic for every pilot (they reach for whatever lies ahead in range). The AI steers the course line; while its power is under 35% it bends toward the densest mass within 220 u that lies within 45 deg of its aim, to feed. It holds LT (lays tunnel) on the course line from 60% power down to 20%, so its next lap runs through dense prisms, and lunges (RT) on a straight (nose within 5 deg of the line, two or more arms holding), as often as the cooldown allows.',
    defaults: {
      arms: 4, reach: 70, reachTime: 0.16, gait: 0.15, carry: 110, carryAccel: 2.2, turnGrip: 10, drift: 22, driftFade: 0.7, denseBoost: 0.6,
      feedR: 12, gainPer: 0.6, densityRef: 6, densityBonus: 1.5, powerMax: 100, tunnelGrace: 1.5,
      tunnelEvery: 10, tunnelRing: 5, tunnelR: 6, tunnelScale: 2.2, tunnelCost: 0.5, tunnelCap: 1200,
      anchorPeriod: 0.35, anchorLead: 0.5, anchorAngle: 25, anchorScale: 3, autoTether: 1,
      lungeKick: 1.5, lungeKeep: 1.2, lungeCool: 1.5, topSpeed: 230,
    },
    spec: [
      ['arms', 2, 8, 1, 'Arms', 'Lab-only: how many tentacles carry it (Space level 5 adds two)'],
      ['reach', 30, 160, 1, 'Reach', 'How far a tentacle reaches for a prism (u); Space scales it'],
      ['reachTime', 0.05, 0.6, 0.01, 'Reach time', 'Seconds a tentacle takes to cross its full reach before it latches'],
      ['gait', 0.05, 0.6, 0.01, 'Gait', 'Seconds between one arm reaching and the next: short = many arms holding, a smooth carry'],
      ['carry', 40, 200, 1, 'Carry speed', 'Speed with three or more arms holding (u/s); one arm carries 60%, two 88%; Time scales it'],
      ['carryAccel', 0.5, 6, 0.1, 'Carry ease', 'How fast the carry speed eases toward its target (per s): low = smooth hand-offs'],
      ['turnGrip', 1, 15, 0.5, 'Turn grip', 'How fast the carried course follows the nose (per s)'],
      ['denseBoost', 0, 1.5, 0.05, 'Dense carry', 'Extra carry inside dense prisms: x(1 + this) when they are densest, so a tunnel is fast'],
      ['drift', 0, 60, 1, 'Drift', 'Speed it fades to with no arm holding (u/s)'],
      ['feedR', 3, 25, 0.5, 'Feed radius', 'A prism passed within this distance feeds power (u); 12 = the game\'s skim radius'],
      ['gainPer', 0.05, 3, 0.05, 'Power per prism', 'Power from each prism passed, before density; Mass scales it'],
      ['densityRef', 1, 20, 1, 'Dense at', 'This many prisms round the hull at once counts as fully dense'],
      ['densityBonus', 0, 4, 0.1, 'Density bonus', 'A prism passed in fully dense prisms pays x(1 + this)'],
      ['powerMax', 20, 300, 5, 'Power store', 'The most power it holds; Charge scales it'],
      ['tunnelGrace', 0, 5, 0.1, 'Tunnel grace', 'Seconds before its own new prisms feed it (so a tunnel pays on the next pass, not while it is laid)'],
      ['tunnelEvery', 4, 30, 1, 'Ring spacing', 'A tunnel ring every this many units travelled (u)'],
      ['tunnelRing', 3, 10, 1, 'Ring prisms', 'Prisms in one tunnel ring'],
      ['tunnelR', 3, 16, 0.5, 'Tunnel radius', 'Distance from the path to the ring\'s prisms (u)'],
      ['tunnelCost', 0.05, 3, 0.05, 'Tunnel cost', 'Power each tunnel prism costs'],
      ['anchorPeriod', 0.1, 1.2, 0.01, 'Tether beat', 'Out of power: seconds between the few-prism tether\'s anchors (the Tether\'s anchorPeriod)'],
      ['anchorLead', 0.2, 1.2, 0.05, 'Tether lead', 'How far ahead an anchor is planted, as seconds of flight (kept inside reach)'],
      ['anchorAngle', 5, 50, 1, 'Tether angle', 'Degrees off the nose, alternating sides'],
      ['autoTether', 0, 1, 1, 'Auto tether', '1 = with nothing in reach the few-prism tether plants anchors by itself (the arms never hang empty); 0 = only while LT is held'],
      ['lungeKick', 1, 2.5, 0.05, 'Lunge kick', 'RT: every held arm contracts at once: speed x this, then the arms let go'],
      ['lungeKeep', 0.2, 4, 0.1, 'Lunge carry', 'Seconds the lunge speed takes to fade back to the carry'],
      ['lungeCool', 0.2, 5, 0.1, 'Lunge cooldown', 'Seconds between lunges'],
      ['topSpeed', 100, 400, 5, 'Top speed', 'Speed cap (u/s)'],
    ],
    init(P) {
      P.K = { arm: Array.from({ length: 8 }, (_, i) => ({ i, state: 'idle', anchor: null, t0: 0, tip: null, from: null, dur: 0.1 })), lastReach: -9, power: 0, gained: 0, spent: 0, dens: 0, denseNow: 0,
        tunnel: [], planted: [], rings: 0, anchors: 0, ringAcc: 0, plantT: 9, nextSide: 1, empty: 0, laying: false, mode: 'drift', lungeT: -9, lungeSpeed: 0, lunges: 0, handoffs: 0, active: false };
    },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K;
      if (!W.mech) {   // the control: an ordinary hull, no arms, no power; prisms are obstacles
        ctx.steer(P, inp, dt, 1); ctx.move(P, dt, P.F.cruise * Math.max(0.35, P.throttle) * P.boost); Kk.active = false; Kk.mode = 'control'; return;
      }
      ctx.steer(P, inp, dt, 1);
      const n = OC.arms(P), q = OC.quick(P), { fwd } = ctx.axes(P);
      // ---- the arms: release what fell behind, finish reaches, start the next reach on the gait ----
      for (let i = 0; i < Kk.arm.length; i++) {
        const A = Kk.arm[i];
        if (i >= n) { A.state = 'idle'; A.anchor = null; continue; }
        if (A.state === 'reach' || A.state === 'held') {
          const a = A.anchor, d = a ? a.pos.clone().sub(P.pos) : null;
          const lost = !a || a.dead || d.length() > m.reach * 1.2 || d.dot(fwd) < -0.12 * m.reach;
          if (lost) { if (A.state === 'held') Kk.handoffs++; A.state = 'retract'; A.t0 = W.t; A.dur = m.reachTime * q * 0.8; A.from = A.tip ? A.tip.clone() : P.pos.clone(); A.anchor = null; continue; }
          if (A.state === 'reach' && W.t - A.t0 >= A.dur) { A.state = 'held'; a.flash = 1; W.dirty = true; }
        } else if (A.state === 'retract' && W.t - A.t0 >= A.dur) A.state = 'idle';
      }
      // the gait: one new reach every `gait` s; an Octopus with no arm holding (after a lunge, in open space) reaches at once
      if (W.t - Kk.lastReach >= m.gait * q || (OC.held(Kk) === 0 && W.t >= Kk.lastReach)) {
        // the arm to move: a free one first, else the held arm whose anchor is furthest behind (it lets go and reaches again)
        let A = Kk.arm.slice(0, n).find((x) => x.state === 'idle');
        if (!A) { let worst = null, wd = 0.25 * m.reach; for (const x of Kk.arm.slice(0, n)) if (x.state === 'held') { const ahead = x.anchor.pos.clone().sub(P.pos).dot(fwd); if (ahead < wd) { wd = ahead; worst = x; } } A = worst; }
        if (A) {
          const p = OC.pick(W, P, ctx, A.i, n);
          if (p) { if (A.state === 'held') Kk.handoffs++; const sh = OC.shoulder(ctx, P, A.i, n); A.from = A.state === 'held' && A.anchor ? A.anchor.pos.clone() : sh; A.anchor = p; A.state = 'reach'; A.t0 = W.t; A.dur = m.reachTime * q * clamp(p.pos.distanceTo(P.pos) / m.reach, 0.3, 1); Kk.lastReach = W.t; }
        }
      }
      for (const A of Kk.arm) {   // tip positions (the physics needs only the states; the tips feed the view and the gate)
        const sh = OC.shoulder(ctx, P, A.i, n);
        if (A.state === 'held') A.tip = A.anchor.pos.clone();
        else if (A.state === 'reach') A.tip = A.from.clone().lerp(A.anchor.pos, clamp((W.t - A.t0) / A.dur, 0, 1));
        else if (A.state === 'retract') A.tip = A.from.clone().lerp(sh, clamp((W.t - A.t0) / A.dur, 0, 1));
        else A.tip = sh;
      }
      const held = OC.held(Kk);
      // ---- feeding: each prism passed within feedR pays once per pilot (4 s), more where they are dense ----
      let dense = 0, fed = 0;
      for (const p of ctx.near(W, P.pos, m.feedR)) {
        if (!OC.grabbable(p) || p.pos.distanceTo(P.pos) > m.feedR) continue;
        if (p.owner === P.i && W.t - (p.born || 0) < m.tunnelGrace) continue;
        dense++;
        p.fed = p.fed || []; if ((p.fed[P.i] || 0) > W.t) continue; p.fed[P.i] = W.t + 4; fed++;
      }
      const d01 = clamp((dense - 1) / Math.max(1, m.densityRef - 1), 0, 1);
      if (fed) { const g = fed * m.gainPer * (1 + m.densityBonus * d01); Kk.power = Math.min(m.powerMax, Kk.power + g); Kk.gained += g; }
      Kk.denseNow = dense; Kk.dens += (clamp(dense / m.densityRef, 0, 1) - Kk.dens) * (1 - Math.exp(-4 * dt));
      // ---- the carry: speed eases toward what the held arms give (smooth hand-offs), the course follows the nose ----
      const carry = m.carry * OC.grip(held) * (1 + m.denseBoost * Kk.dens) * (0.5 + 0.5 * P.throttle) * P.boost;
      const since = W.t - Kk.lungeT, lunge = since < m.lungeKeep ? lerp(Kk.lungeSpeed, 0, since / m.lungeKeep) : 0;
      const target = Math.min(m.topSpeed, Math.max(held ? carry : m.drift, lunge));
      const rate = held ? m.carryAccel : (lunge > 0 ? 3 : m.driftFade);
      ctx.move(P, dt, target, m.turnGrip, rate);
      if (P.speed > m.topSpeed) { P.speed = m.topSpeed; ctx.syncVel(P); }
      // ---- RT: the lunge ----
      if (edge(P, 'rtWas', inp.rt > 0.5) && held > 0 && since >= m.lungeCool) {
        Kk.lungeSpeed = Math.min(m.topSpeed, Math.max(P.speed, carry) * m.lungeKick); P.speed = Kk.lungeSpeed; P.course.copy(fwd); ctx.syncVel(P); Kk.lungeT = W.t; Kk.lunges++; P.stats.uses++;
        for (const A of Kk.arm) if (A.state === 'held' || A.state === 'reach') { A.state = 'retract'; A.t0 = W.t; A.dur = m.reachTime * 0.5; A.from = A.tip ? A.tip.clone() : P.pos.clone(); A.anchor = null; }
        Kk.lastReach = W.t + 0.15; ctx.event(W, P, 'Lunge! ' + Math.round(P.speed) + ' u/s');
      }
      // ---- laying: LT spends power on the dense tunnel; out of power (or nothing in reach) the few-prism tether ----
      const anyInReach = held > 0 || Kk.arm.some((A) => A.state === 'reach') || !!OC.pick(W, P, ctx, 0, 1);
      Kk.empty = anyInReach ? 0 : Kk.empty + dt;
      const overflow = P.m.l5 && P.m.l5.charge && Kk.power >= m.powerMax - 1e-6;
      const lay = inp.lt > 0.5 || overflow, ringCost = Math.max(3, Math.round(m.tunnelRing)) * m.tunnelCost;
      Kk.laying = lay && Kk.power >= ringCost;
      if (Kk.laying) { Kk.ringAcc += P.speed * dt; while (Kk.ringAcc >= m.tunnelEvery && Kk.power >= ringCost) { Kk.ringAcc -= m.tunnelEvery; OC.ring(W, P, ctx); } }
      else Kk.ringAcc = Math.min(Kk.ringAcc, m.tunnelEvery);
      const tether = (lay && !Kk.laying) || (m.autoTether >= 0.5 && Kk.empty > 0.25);
      if (tether) { Kk.plantT += dt; if (Kk.plantT >= m.anchorPeriod) { Kk.plantT = 0; OC.plant(W, P, ctx); } } else Kk.plantT = m.anchorPeriod;
      if (edge(P, 'ltWas', inp.lt > 0.5)) P.stats.uses++;
      Kk.mode = Kk.laying ? 'tunnel' : tether ? 'tether' : held ? 'carry' : 'drift';
      Kk.active = held > 0;
    },
    onContact(W) { return W.mech; },   // through prisms is its road and its fuel; the control pays for contact like any hull
    aiAim(W, P, aim, why, ctx) {
      const m = P.m, Kk = P.K; if (!W.mech || why === 'turn back' || Kk.power > 0.35 * m.powerMax) return null;
      const dir = aim.clone().sub(P.pos).normalize(); let best = null, bs = 0;
      for (const p of ctx.near(W, P.pos, 220)) { if (p.kind !== 'mass' && p.kind !== 'tunnel') continue; if (p.owner === P.i && W.t - (p.born || 0) < 3) continue; const d = p.pos.clone().sub(P.pos), l = d.length(); if (l < 15) continue; const c = d.divideScalar(l).dot(dir); if (c > Math.cos(45 * ctx.DEG)) { const s = c - l / 500; if (s > bs) { bs = s; best = p; } } }
      return best ? { aim: best.pos.clone(), why: 'to feed' } : null;
    },
    ai(W, P, aim, base) {
      const m = P.m, Kk = P.K, out = {}, frac = Kk.power / m.powerMax;
      if (Kk.aiLay ? frac < 0.2 : frac >= 0.6) Kk.aiLay = !Kk.aiLay;
      if (Kk.aiLay && P.aimWhy === 'line') out.lt = 1;
      if (base.err < 5 && OC.held(Kk) >= 2 && W.t - Kk.lungeT >= m.lungeCool && P.aimWhy === 'line') out.rt = 1;   // only on a straight
      return out;
    },
    hud(P) {
      const m = P.m, Kk = P.K, held = OC.held(Kk), n = OC.arms(P), frac = Kk.power / m.powerMax;
      const mode = Kk.mode === 'tunnel' ? ' \u00b7 laying tunnel' : Kk.mode === 'tether' ? ' \u00b7 tether (few prisms)' : '';
      return [['Power', Math.round(Kk.power) + ' / ' + Math.round(m.powerMax) + mode, frac, Kk.mode === 'tunnel' ? '#d98bff' : Kk.mode === 'tether' ? '#ffc640' : (Kk.denseNow > 2 ? '#9dff5a' : '')],
        ['Arms', held + ' of ' + n + ' holding \u00b7 ' + Math.round(P.speed) + ' u/s', held / n, held >= 2 ? '#9dff5a' : held ? '' : '#ff6a6a']];
    },
    abilityStates(P) { const m = P.m; return { charge: Math.round(m.powerMax) + ' power', mass: m.gainPer.toFixed(2) + ' per prism', space: Math.round(m.reach) + ' u reach', time: Math.round(m.carry) + ' u/s carry' }; },
    hull(ctx, color) {
      const T = ctx.THREE, g = new T.Group(), m = mat(ctx, color);
      const mantle = new T.Mesh(new T.SphereGeometry(2.4, 14, 10), m); mantle.scale.set(1, 0.95, 1.6); mantle.position.set(0, 0.6, 2.2); mantle.name = 'mantle'; g.add(mantle);
      const head = new T.Mesh(new T.SphereGeometry(2, 12, 10), m); head.position.set(0, 0, -0.6); g.add(head);
      const eyeM = new T.MeshStandardMaterial({ color: 0xfff3b0, emissive: 0x806a20 });
      for (const s of [-1, 1]) { const e = new T.Mesh(new T.SphereGeometry(0.55, 8, 6), eyeM); e.position.set(s * 1.3, 0.9, -1.6); g.add(e); }
      return g;
    },
    poseHull(h, P, t) { const b = h.getObjectByName('mantle'); if (b) { const k = 1 + 0.06 * Math.sin(t * 5) + 0.12 * (P.K.lungeT != null && t - P.K.lungeT < 0.3 ? 1 : 0); b.scale.set(k, 0.95 * k, 1.6 / k); } },
    // the tentacles: a chain of spheres per arm along a bowed curve from the shoulder to the tip, tapering
    mount(ctx, scene, P) {
      const T = ctx.THREE, SEG = 11, mesh = new T.InstancedMesh(new T.SphereGeometry(1, 8, 6), new T.MeshStandardMaterial({ color: P.domain.color, roughness: 0.5, emissive: new T.Color(P.domain.color).multiplyScalar(0.25) }), 8 * SEG);
      mesh.instanceMatrix.setUsage(T.DynamicDrawUsage); mesh.frustumCulled = false; scene.add(mesh);
      return { mesh, SEG, m4: new T.Matrix4(), q: new T.Quaternion(), s: new T.Vector3(), dispose() { scene.remove(mesh); } };
    },
    draw(W, P, o, t, ctx) {
      const Kk = P.K, n = W.mech ? OC.arms(P) : 0, { fwd, right, up } = ctx.axes(P); let k = 0;
      for (let i = 0; i < n; i++) {
        const A = Kk.arm[i], sh = OC.shoulder(ctx, P, i, n), a = (i + 0.5) / n * Math.PI * 2, out = right.clone().multiplyScalar(Math.cos(a)).addScaledVector(up, Math.sin(a));
        let tip = A.tip;
        if (!tip || A.state === 'idle') tip = sh.clone().addScaledVector(fwd, -7).addScaledVector(out, 3 + Math.sin(t * 4 + i) * 1.2);   // a resting arm trails and curls
        const len = tip.distanceTo(sh), ctrl = sh.clone().lerp(tip, 0.5).addScaledVector(out, len * 0.22 + 1.5).addScaledVector(fwd, -len * 0.08 * Math.sin(t * 3 + i * 1.3));
        for (let j = 0; j < o.SEG; j++) {
          const u = j / (o.SEG - 1), v = 1 - u, x = sh.x * v * v + ctrl.x * 2 * u * v + tip.x * u * u, y = sh.y * v * v + ctrl.y * 2 * u * v + tip.y * u * u, z = sh.z * v * v + ctrl.z * 2 * u * v + tip.z * u * u;
          const r = lerp(0.95, 0.28, u) * (A.state === 'held' && j === o.SEG - 1 ? 1.6 : 1);
          o.s.set(r, r, r); o.m4.compose(new ctx.V(x, y, z), o.q, o.s); o.mesh.setMatrixAt(k++, o.m4);
        }
      }
      o.mesh.count = k; o.mesh.instanceMatrix.needsUpdate = true;
    },
    preview(g, w, h, t, accent) {
      bg(g, w, h); const u = (t * 0.18) % 1, x = w * (0.08 + 0.84 * u), y = h * 0.5 + Math.sin(t * 1.3) * 6;
      const pts = []; for (let i = 0; i < 16; i++) pts.push([w * (0.05 + i * 0.065), h * (0.2 + 0.6 * ((i * 37) % 10) / 10)]);
      blocks(g, '#3a4380', pts, 7);
      g.globalAlpha = 0.85; for (let i = 0; i < 18; i++) { const tx = w * 0.08 + i * 9; if (tx > x - 12) break; for (const s of [-1, 1]) { g.fillStyle = accent; g.fillRect(tx - 2, y + s * 10 - 2, 4, 4); } } g.globalAlpha = 1;
      const near = pts.filter(([px]) => px > x - 10 && px < x + 80).slice(0, 4);
      g.strokeStyle = accent; g.lineWidth = 2.5; near.forEach(([px, py], i) => { g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo((x + px) / 2 + (i % 2 ? 10 : -10), (y + py) / 2 - 12, px, py); g.stroke(); });
      g.fillStyle = accent; g.beginPath(); g.ellipse(x, y, 9, 7, 0, 0, Math.PI * 2); g.fill();
      const pw = 0.5 + 0.5 * Math.sin(t * 0.9); g.fillStyle = '#ffffff22'; g.fillRect(w * 0.08, h - 10, w * 0.84, 4); g.fillStyle = accent; g.fillRect(w * 0.08, h - 10, w * 0.84 * pw, 4);
    },
  };

  // ================= surface: the Gecko =================
  K.surface = {
    mechanicName: 'running', aiRule: 'It sticks (LT) to a prism chain within reach whose direction is within 55 deg of its crystal, runs it, and hops off (release) when the chain bends more than 50 deg away or the crystal is within 120 u and off the chain.',
    defaults: { cruise: 50, stickReach: 10, runCap: 130, runRamp: 25, hopKick: 1.4, hopKeep: 3, chainLook: 24, clear: 4.5, topSpeed: 200, turnStuck: 0.4, convertScale: 1 },
    spec: [['cruise', 20, 100, 1, 'Free cruise', 'Speed off the wall (u/s)'], ['stickReach', 4, 30, 1, 'Stick reach', 'How far from a prism LT can grab it (u)'], ['runCap', 60, 300, 5, 'Run speed', 'Top speed on a surface (u/s)'], ['runRamp', 5, 80, 1, 'Run ramp', 'Acceleration along the surface (u/s squared)'], ['hopKick', 1, 1.8, 0.05, 'Hop kick', 'Speed multiplier on a hop off'], ['hopKeep', 0.5, 6, 0.1, 'Hop momentum', 'Seconds a hop\'s speed fades back to cruise'],
      ['chainLook', 8, 60, 1, 'Chain look', 'How far along the structure it looks for the next prism (u)'], ['clear', 2, 10, 0.5, 'Clearance', 'How far off the surface it runs (u)'], ['topSpeed', 100, 400, 10, 'Top speed', 'Speed cap (u/s)'], ['turnStuck', 0.1, 1, 0.05, 'Stuck steering', 'Stick authority while running (the surface guides)'], ['convertScale', 1, 2.5, 0.1, 'Convert growth', 'A rival rail it runs grows by this']],
    init(P) { P.K = { stuck: null, next: null, hopUntil: -9, hopSpeed: 0, releaseT: -9, active: false, hops: 0, converted: 0 }; },
    // the next prism along the structure: ahead of the run (never the one it just left, never one behind), else the structure ends here
    nextOnChain(W, P, cur, ctx) { const m = P.m; let best = null, bs = 0.1; for (const p of ctx.near(W, cur.pos, m.chainLook)) { if (!isMass(p) || p === cur || p === P.K.prev) continue; const d = p.pos.clone().sub(cur.pos), l = d.length(); if (l < 1 || l > m.chainLook) continue; const c = d.divideScalar(l).dot(P.course); if (c < 0.3) continue; const s = c - l / (m.chainLook * 4); if (s > bs) { bs = s; best = p; } } return best; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K;
      if (Kk.stuck && (Kk.stuck.dead)) Kk.stuck = null;
      if (!Kk.stuck) {
        ctx.steer(P, inp, dt, 1);
        const since = W.t - Kk.releaseT, keep = since < m.hopKeep ? lerp(Kk.hopSpeed, m.cruise, since / m.hopKeep) : 0;
        ctx.move(P, dt, Math.max(keep, m.cruise * Math.max(0.4, P.throttle) * P.boost), P.F.grip, since < m.hopKeep ? 3 : P.F.accel);
        if (inp.lt > 0.5) { const p = ctx.nearest(W, P.pos, m.stickReach + 4, (x) => isMass(x) && x.pos.distanceTo(P.pos) <= m.stickReach + 3); if (p) { Kk.prev = null; Kk.stuck = p; Kk.next = K.surface.nextOnChain(W, P, p, ctx); P.stats.uses++; ctx.event(W, P, 'Stuck on'); } }
        P.K.ltWas = inp.lt > 0.5; P.K.rtWas = inp.rt > 0.5; Kk.active = false; return;
      }
      // running the surface: the chain's direction guides the course, the clearance keeps the hull off the mass
      ctx.steer(P, inp, dt, m.turnStuck);
      const cur = Kk.stuck; if (!Kk.next || Kk.next.dead) Kk.next = K.surface.nextOnChain(W, P, cur, ctx);
      const dir = Kk.next ? Kk.next.pos.clone().sub(cur.pos).normalize() : P.course.clone();
      P.course.lerp(dir, 1 - Math.exp(-8 * dt)).normalize();
      P.speed = Math.min(m.runCap * P.boost, P.speed + m.runRamp * dt);
      const seg = Kk.next ? Kk.next.pos.clone().sub(cur.pos) : P.course.clone(), tt = Kk.next ? clamp(P.pos.clone().sub(cur.pos).dot(seg) / Math.max(1e-3, seg.lengthSq()), 0, 1) : 0;
      const closest = cur.pos.clone().addScaledVector(seg, tt), nrm = P.pos.clone().sub(closest); if (nrm.lengthSq() < 1e-3) nrm.set(0, 1, 0); nrm.normalize();
      const want = closest.addScaledVector(nrm, m.clear + 1.5); P.pos.lerp(want, 1 - Math.exp(-10 * dt)); P.pos.addScaledVector(P.course, P.speed * dt); P.vel.copy(P.course).multiplyScalar(P.speed);
      const look = new ctx.Q().setFromRotationMatrix(new ctx.THREE.Matrix4().lookAt(new ctx.V(), P.course.clone().negate(), nrm)); P.quat.slerp(look, 1 - Math.exp(-6 * dt));
      if (cur.kind === 'rail' && cur.owner !== P.i && cur.owner >= 0) { cur.domain = P.domain.key; cur.owner = P.i; cur.scale = [cur.scale[0] * m.convertScale, cur.scale[1] * m.convertScale, cur.scale[2]]; Kk.converted++; P.stolen++; W.dirty = true; }
      // step to the next prism when the hull reaches it OR has run past the segment's end (it used to hover 20 u past the end, pulled back by the clearance)
      if (Kk.next && (P.pos.distanceTo(Kk.next.pos) < m.clear + 4 || tt >= 0.98)) { Kk.prev = Kk.stuck; Kk.stuck = Kk.next; Kk.next = K.surface.nextOnChain(W, P, Kk.stuck, ctx); }
      const hop = inp.lt <= 0.5 || edge(P, 'rtWas', inp.rt > 0.5) || !Kk.next;
      if (hop) { const { fwd } = ctx.axes(P); P.course.copy(fwd).addScaledVector(nrm, 0.35).normalize(); Kk.hopSpeed = Math.min(m.topSpeed, P.speed * m.hopKick); P.speed = Kk.hopSpeed; Kk.releaseT = W.t; Kk.hopUntil = W.t + m.hopKeep; Kk.hops++; ctx.event(W, P, 'Hop! ' + Math.round(P.speed) + ' u/s'); Kk.stuck = null; Kk.next = null; }
      P.K.ltWas = inp.lt > 0.5; Kk.active = !!Kk.stuck;
    },
    onContact(W, P) { return !!P.K.stuck || W.t - P.K.releaseT < 0.35; },
    ai(W, P, aim, base, ctx) {
      const m = P.m, Kk = P.K, dir = aim.clone().sub(P.pos).normalize(), out = {}, forCrystal = P.aimWhy !== 'line' && P.aimWhy !== 'skip';
      if (Kk.stuck) { const nx = Kk.next; const chain = nx ? nx.pos.clone().sub(Kk.stuck.pos).normalize() : P.course; const bend = Math.acos(clamp(chain.dot(dir), -1, 1)) / ctx.DEG; const off = forCrystal && bend > 25; out.lt = (bend > 50 || off) ? 0 : 1; if (!out.lt) Kk.noStickUntil = W.t + (off ? 2.5 : 0.8); return out; }
      if (W.t < (Kk.noStickUntil || 0)) return out;   // it just hopped off for its crystal: fly to it before grabbing the next wall
      const p = ctx.nearest(W, P.pos, m.stickReach * 1.5, (x) => isMass(x)); if (p) { const nx = K.surface.nextOnChain(W, P, p, ctx); if (nx) { const chain = nx.pos.clone().sub(p.pos).normalize(); if (Math.acos(clamp(chain.dot(dir), -1, 1)) / ctx.DEG < (forCrystal ? 25 : 55)) out.lt = 1; } }
      return out;
    },
    hud(P) { const m = P.m, Kk = P.K, t = Kk._t || 0; return [['Surface', Kk.stuck ? 'running \u00b7 ' + Math.round(P.speed) + ' u/s' : 'free', clamp(P.speed / m.runCap, 0, 1), Kk.stuck ? '#9dff5a' : ''], ['Hop', t - Kk.releaseT < m.hopKeep ? 'momentum ' + Math.round((1 - (t - Kk.releaseT) / m.hopKeep) * 100) + '%' : Kk.hops + ' hops', t - Kk.releaseT < m.hopKeep ? 1 - (t - Kk.releaseT) / m.hopKeep : 0]]; },
    abilityStates(P) { const m = P.m; return { charge: '\u00d7' + m.hopKick.toFixed(2) + ' hop', mass: '\u00d7' + m.convertScale.toFixed(1) + ' converted', space: Math.round(m.stickReach) + ' u reach', time: Math.round(m.runCap) + ' u/s run' }; },
    hull(ctx, color) { const g = new ctx.THREE.Group(), m = mat(ctx, color); g.add(box(ctx, m, 2.6, 1, 6)); g.add(box(ctx, m, 1.2, 0.6, 4, 0, 0, 5)); for (const [x, z] of [[-2, -1.8], [2, -1.8], [-2, 1.8], [2, 1.8]]) g.add(box(ctx, m, 1.6, 0.4, 0.8, x, -0.5, z)); return g; },
    mount(ctx, scene, P) { const l = line(ctx, P.domain.color, 2); scene.add(l); return { l, dispose() { scene.remove(l); } }; },
    draw(W, P, o) { P.K._t = W.t; o.l.visible = !!P.K.stuck; if (P.K.stuck) setLine(o.l, [P.pos, P.K.stuck.pos]); },
    preview(g, w, h, t, accent) { bg(g, w, h); const rowA = [], rowB = []; for (let i = 0; i < 14; i++) { rowA.push([w * 0.08 + i * 16, h * 0.7 + Math.sin(i * 0.5) * 6]); rowB.push([w * 0.45 + i * 16, h * 0.3 - Math.sin(i * 0.5) * 6]); } blocks(g, '#3a4380', rowA.concat(rowB), 10); const u = (t * 0.45) % 1; let x, y; if (u < 0.45) { const i = u / 0.45 * 13; x = w * 0.08 + i * 16; y = h * 0.7 + Math.sin(i * 0.5) * 6 - 11; } else if (u < 0.6) { const f = (u - 0.45) / 0.15; x = lerp(w * 0.08 + 13 * 16, w * 0.45 + 2 * 16, f); y = lerp(h * 0.7 - 11, h * 0.3 + 11, f) - Math.sin(f * Math.PI) * 30; } else { const i = 2 + (u - 0.6) / 0.4 * 11; x = w * 0.45 + i * 16; y = h * 0.3 - Math.sin(i * 0.5) * 6 + 11; } g.fillStyle = accent; g.fillRect(x - 9, y - 3, 18, 6); g.fillRect(x - 11, y - 5, 4, 2); g.fillRect(x + 7, y - 5, 4, 2); g.fillRect(x - 11, y + 3, 4, 2); g.fillRect(x + 7, y + 3, 4, 2); },
  };

  // ================= the calm three (Level 1: one stick, one button; a calm loop with one intense moment) =================
  // Yash, 2026-10-27: vessels for relaxed players, about 20 minutes a day, a balance of focus and rest. Each kind marks its
  // intense moment as K.active, so the scorecard's mechanic share is the share of time spent intense; the rest is calm.

  // ================= breath: the Moon Jelly =================
  K.breath = {
    mechanicName: 'Moonrise',
    aiRule: 'It breathes slowly on a fixed tempo: in (LT held) for the inhale time of every breath, then out, so every breath is a calm one. With the moon full and its crystal beyond its glow but within a Moonrise, it holds one long breath and lets go into the Moonrise.',
    defaults: { drift: 20, drag: 0.3, inhaleTime: 2.5, inhaleDrag: 1.2, pulseMin: 50, pulseMax: 150, calmMin: 3, beatWindow: 0.25, calmStep: 0.06, calmCap: 6, glow: 1.6, glowStep: 0.1, moonPerBreath: 0.25, moonHold: 3.2, moonReach: 4, moonSeconds: 3, moonPull: 60, topSpeed: 220, aiTempo: 4.5 },
    spec: [['drift', 5, 60, 1, 'Drift', 'Speed it sinks to between breaths (u/s)'], ['drag', 0.05, 1.5, 0.05, 'Glide fade', 'How fast a pulse fades (per second); lower glides longer'],
      ['inhaleTime', 0.5, 5, 0.1, 'Breath in', 'Seconds of LT for a full breath'], ['inhaleDrag', 0.2, 4, 0.1, 'Breath-in brake', 'How fast it slows while breathing in'],
      ['pulseMin', 10, 120, 5, 'Small pulse', 'Pulse speed from a short breath (u/s)'], ['pulseMax', 60, 300, 5, 'Full pulse', 'Pulse speed from a full breath (u/s)'],
      ['calmMin', 1, 8, 0.25, 'Calm pace', 'Seconds a breath must last, at least, to count as calm; faster is rushing and breaks the calm'],
      ['beatWindow', 0.05, 0.6, 0.01, 'Steady', 'A breath within this fraction of the last one is steady'], ['calmStep', 0, 0.2, 0.01, 'Calm pulse', 'Extra pulse per calm breath in the chain'],
      ['calmCap', 1, 12, 1, 'Calm cap', 'The longest calm chain'], ['glow', 1, 4, 0.05, 'Glow', 'Its reach for a crystal, times the fleet\'s capture reach (25.5 u)'], ['glowStep', 0, 0.3, 0.01, 'Calm glow', 'Extra glow per calm breath in the chain'],
      ['moonPerBreath', 0.05, 1, 0.05, 'Moon per breath', 'How much each calm breath fills the moon'], ['moonHold', 1, 10, 0.25, 'Long breath', 'Seconds of one breath, with the moon full, for a Moonrise'],
      ['moonReach', 1, 8, 0.25, 'Moonrise', 'A Moonrise multiplies the glow by this'], ['moonSeconds', 0.5, 5, 0.1, 'Moonrise time', 'How long a Moonrise shines (s)'], ['moonPull', 0, 200, 5, 'Moonlight pull', 'During a Moonrise its crystal, woken, swims toward the light at this (u/s)'],
      ['topSpeed', 80, 400, 10, 'Top speed', 'Speed cap (u/s)'], ['aiTempo', 2, 10, 0.25, 'AI tempo', 'AI: seconds per breath']],
    init(P) { P.K = { charge: 0, inhaling: false, holdT: 0, lastPulseT: null, interval: 0, calm: 0, moon: 0, moonT: 0, breaths: 0, calmBreaths: 0, moonrises: 0, active: false, aiT: null, aiLong: false }; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K, { fwd } = ctx.axes(P);
      Kk.inhaling = inp.lt > 0.3;
      ctx.steer(P, inp, dt, Kk.inhaling ? 0.8 : 1);
      if (Kk.inhaling) { Kk.charge = Math.min(1, Kk.charge + dt / m.inhaleTime); Kk.holdT += dt; }
      if (fall(P, 'ltWas', Kk.inhaling)) {   // the breath out: a pulse; a slow, steady breath is a calm one
        const since = Kk.lastPulseT == null ? 0 : W.t - Kk.lastPulseT;
        const steady = Kk.lastPulseT != null && since >= m.calmMin && Kk.interval > 0 && Math.abs(since - Kk.interval) <= m.beatWindow * Kk.interval;
        if (Kk.lastPulseT != null && since < m.calmMin) Kk.calm = 0;
        else if (steady) { Kk.calm = Math.min(m.calmCap, Kk.calm + 1); Kk.moon = Math.min(1, Kk.moon + m.moonPerBreath); Kk.calmBreaths++; }
        else Kk.calm = Math.max(0, Kk.calm - 1);
        if (Kk.moon >= 1 && Kk.holdT >= m.moonHold) { Kk.moonT = m.moonSeconds; Kk.moon = 0; Kk.moonrises++; P.stats.uses++; ctx.event(W, P, 'Moonrise!'); }
        P.speed = Math.min(m.topSpeed, Math.max(P.speed, lerp(m.pulseMin, m.pulseMax, Kk.charge) * (1 + m.calmStep * Kk.calm))); P.course.lerp(fwd, 0.7).normalize();
        Kk.interval = since; Kk.lastPulseT = W.t; Kk.charge = 0; Kk.holdT = 0; Kk.breaths++;
        ctx.event(W, P, (steady ? 'Calm breath ' + Kk.calm : 'Breath') + ' \u00b7 ' + Math.round(P.speed) + ' u/s');
      }
      if (Kk.moonT > 0) { Kk.moonT -= dt; const c = P.crystal; if (c) { const d = P.pos.clone().sub(c.pos), L = d.length(); if (L > 1) c.pos.addScaledVector(d, Math.min(1, m.moonPull * dt / L)); } }   // the woken crystal swims to the light
      ctx.move(P, dt, m.drift * P.boost, P.F.grip, Kk.inhaling ? m.inhaleDrag : m.drag * (1 - 0.06 * Kk.calm));
      m.captureMult = m.glow * (1 + m.glowStep * Kk.calm) * (Kk.moonT > 0 ? m.moonReach : 1);   // the glow IS its reach for a crystal
      Kk.active = Kk.moonT > 0;
    },
    ai(W, P, aim, base, ctx) {
      const m = P.m, Kk = P.K, out = {}; if (Kk.aiT == null) Kk.aiT = W.t;
      const reach = ctx.BASE.captureReach * m.glow * (1 + m.glowStep * Kk.calm), c = P.crystal, d = c ? c.pos.distanceTo(P.pos) : Infinity;
      if (Kk.aiLong) { out.lt = Kk.holdT < m.moonHold ? 1 : 0; if (!out.lt) { Kk.aiLong = false; Kk.aiT = W.t - m.inhaleTime; } return out; }   // after the long breath, breathe out first: the next breath in at the tempo, or it is rushed and the calm breaks
      out.lt = (W.t - Kk.aiT) % m.aiTempo < m.inhaleTime ? 1 : 0;
      if (out.lt && !Kk.inhaling && Kk.moon >= 1 && d > reach + 40 && d < reach * m.moonReach + 120) Kk.aiLong = true;
      return out;
    },
    hud(P) { const m = P.m, Kk = P.K; return [['Breath', Kk.inhaling ? 'in ' + Math.round(Kk.charge * 100) + '%' + (Kk.moon >= 1 ? ' \u00b7 hold ' + Math.max(0, m.moonHold - Kk.holdT).toFixed(1) + ' s more for a Moonrise' : '') : 'calm ' + Kk.calm + ' / ' + m.calmCap + ' \u00b7 hold LT to breathe in', Kk.inhaling ? Kk.charge : Kk.calm / m.calmCap, Kk.calm >= m.calmCap ? '#9dff5a' : ''], ['Moon', Kk.moonT > 0 ? 'MOONRISE' : Kk.moon >= 1 ? 'full: one long breath' : Math.round(Kk.moon * 100) + '%', Kk.moonT > 0 ? 1 : Kk.moon, Kk.moon >= 1 ? '#fff3b0' : '']]; },
    abilityStates(P) { const m = P.m; return { charge: 'Moonrise x' + m.moonReach.toFixed(1), mass: Math.round(m.pulseMax) + ' u/s pulse', space: 'glow x' + m.glow.toFixed(2), time: 'glide fade ' + m.drag.toFixed(2) }; },
    hull(ctx, color) {
      const T = ctx.THREE, g = new T.Group();
      const bell = new T.Mesh(new T.SphereGeometry(3.6, 16, 10, 0, Math.PI * 2, 0, Math.PI * 0.55), new T.MeshStandardMaterial({ color, emissive: new T.Color(color).multiplyScalar(0.35), transparent: true, opacity: 0.7, side: T.DoubleSide, roughness: 0.3, flatShading: true }));
      bell.rotation.x = -Math.PI / 2; bell.name = 'bell'; g.add(bell);
      const core = new T.Mesh(new T.SphereGeometry(1.4, 10, 8), new T.MeshBasicMaterial({ color: 0xeaf6ff, transparent: true, opacity: 0.9 })); core.name = 'core'; core.position.z = 0.6; g.add(core);
      const tm = new T.MeshStandardMaterial({ color, emissive: new T.Color(color).multiplyScalar(0.25), transparent: true, opacity: 0.6, flatShading: true });
      for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, c = new T.Mesh(new T.CylinderGeometry(0.12, 0.04, 9, 4), tm); c.name = 't' + i; c.rotation.x = Math.PI / 2; c.position.set(Math.cos(a) * 2.4, Math.sin(a) * 2.4, 5); g.add(c); }
      return g;
    },
    poseHull(h, P, t) {
      const Kk = P.K, b = h.getObjectByName('bell'), core = h.getObjectByName('core'), k = Kk.inhaling ? Kk.charge : 0;
      if (b) b.scale.set(1 + 0.35 * k, 1 + 0.35 * k, 1 - 0.25 * k);   // the bell swells as it breathes in
      if (core) { core.scale.setScalar(0.8 + 0.1 * Kk.calm + (Kk.moonT > 0 ? 1.2 : 0)); core.material.color.set(Kk.moonT > 0 ? 0xfff3b0 : 0xeaf6ff); }
      for (let i = 0; i < 8; i++) { const c = h.getObjectByName('t' + i); if (c) { const a = i / 8 * Math.PI * 2, r = 2.4 - 1.2 * k + 0.25 * Math.sin(t * 1.5 + i); c.position.set(Math.cos(a) * r, Math.sin(a) * r, 5 + 0.6 * Math.sin(t * 1.2 + i * 0.7)); } }
    },
    mount(ctx, scene, P) { const s = new ctx.THREE.Mesh(new ctx.THREE.SphereGeometry(1, 20, 14), new ctx.THREE.MeshStandardMaterial({ color: 0xcfe8ff, emissive: 0x3a5a7a, transparent: true, opacity: 0.06, side: ctx.THREE.BackSide, depthWrite: false })); scene.add(s); return { s, dispose() { scene.remove(s); } }; },
    draw(W, P, o, t, ctx) { const r = ctx.BASE.captureReach * (P.m.captureMult || 1); o.s.position.copy(P.pos); o.s.scale.setScalar(r); o.s.material.opacity = P.K.moonT > 0 ? 0.16 : 0.05 + 0.01 * P.K.calm; o.s.visible = P.finishT == null; },   // the glow, drawn at its true reach
    preview(g, w, h, t, accent) {
      bg(g, w, h); const cyc = (t % 4.5) / 4.5, inh = cyc < 0.55, k = inh ? cyc / 0.55 : 0, x = w * 0.15 + ((t * 32) % (w * 0.7)), y = h * 0.5 + Math.sin(t * 0.7) * 10, glow = 46 + 6 * Math.sin(t);
      g.fillStyle = 'rgba(207,232,255,0.08)'; g.beginPath(); g.arc(x, y, glow, 0, Math.PI * 2); g.fill();
      for (let i = 0; i < 6; i++) { const cx = (i * 97 + 40) % w, cy = h * (0.25 + 0.5 * ((i * 37) % 10) / 10), lit = Math.hypot(cx - x, cy - y) < glow; g.fillStyle = lit ? '#ffffff' : '#2b3550'; g.beginPath(); g.moveTo(cx, cy - 6); g.lineTo(cx + 5, cy); g.lineTo(cx, cy + 6); g.lineTo(cx - 5, cy); g.fill(); }
      const r = 13 * (1 + 0.35 * k); g.fillStyle = accent; g.globalAlpha = 0.85; g.beginPath(); g.ellipse(x, y, r * 0.8, r, 0, Math.PI * 0.5, Math.PI * 1.5); g.fill(); g.globalAlpha = 1;
      g.strokeStyle = accent + '99'; g.lineWidth = 1.5; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(x, y - 8 + i * 4); g.quadraticCurveTo(x - 20, y - 8 + i * 4 + Math.sin(t * 2 + i) * 5, x - 34 - (inh ? 0 : 6), y - 10 + i * 5); g.stroke(); }
      g.fillStyle = '#eaf6ff'; g.beginPath(); g.arc(x - 2, y, 3.5, 0, Math.PI * 2); g.fill();
    },
  };

  // ================= tide: the Sea Turtle =================
  K.tide = {
    mechanicName: 'the Rapids',
    aiRule: 'It follows the tide (the course line) and leans out for its crystal. It tucks (LT held) when its nose is within 15 deg of the line and its crystal is more than 150 u away, and spreads to turn or to reach the crystal. It keeps tucked through the Rapids while aligned.',
    defaults: { tideR: 60, tideLift: 16, tideSpeed: 60, crawl: 25, tuck: 1.5, spread: 0.75, tuckTurn: 0.5, spreadTurn: 1.25, push: 0.25, rapidsR: 38, rapidsPull: 30, rapidsBoost: 1.35, rapidsLen: 30, burst: 1.4, shell: 0.9, topSpeed: 240 },
    spec: [['tideR', 20, 160, 5, 'Tide width', 'How far from the course line the tide still carries you (u)'], ['tideSpeed', 30, 200, 5, 'Tide', 'The tide\'s speed on the line (u/s)'],
      ['tideLift', 0, 40, 1, 'Tide height', 'The tide flows this far above the course ribbon, so riding it does not scrape the blocks (u)'], ['crawl', 5, 80, 1, 'Crawl', 'Its own speed with no tide (u/s)'], ['tuck', 1, 2.5, 0.05, 'Tuck', 'Tucked in (LT held), the tide carries it this much faster'], ['spread', 0.3, 1, 0.05, 'Spread', 'Flippers out, the tide carries it this much'],
      ['tuckTurn', 0.2, 1, 0.05, 'Tucked turn', 'Turn rate tucked in'], ['spreadTurn', 0.8, 2, 0.05, 'Spread turn', 'Turn rate with flippers out'], ['push', 0, 1, 0.05, 'Current push', 'How much of the tide pushes it along the line whatever its nose does'],
      ['rapidsR', 8, 80, 1, 'Rapids', 'Mass within this of it, in the tide, makes the Rapids (u)'], ['rapidsPull', 0, 80, 1, 'Undertow', 'In the Rapids the water pulls it toward the nearest block at up to this (u/s): steer away to stay clean'], ['rapidsBoost', 1, 2, 0.05, 'Rapids speed', 'The tide is this much faster in the Rapids'],
      ['rapidsLen', 5, 120, 1, 'Clean run', 'Distance through the Rapids without touching a rock for the burst (u)'], ['burst', 1, 2, 0.05, 'Burst', 'Boost after a clean run through the Rapids'],
      ['shell', 0.5, 1, 0.01, 'Shell', 'A hull contact slows it only to this (the shell takes the knock)'], ['topSpeed', 80, 400, 10, 'Top speed', 'Speed cap (u/s)']],
    init(P) { P.K = { tucked: false, f: 0, rapids: false, rapT: 0, clean: true, bursts: 0, active: false }; },
    tideAt(W, P) { const i = P.hint || 0, L = W.track.line[i].clone(), tan = W.track.tan[i]; L.y += P.m.tideLift; return { f: clamp(1 - L.distanceTo(P.pos) / P.m.tideR, 0, 1), tan }; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K, { fwd } = ctx.axes(P);
      Kk.tucked = inp.lt > 0.3;
      ctx.steer(P, inp, dt, Kk.tucked ? m.tuckTurn : m.spreadTurn);
      const td = K.tide.tideAt(W, P); Kk.f = td.f;
      let rapids = false, rock = null, rd = m.rapidsR; if (td.f > 0.2) for (const p of ctx.near(W, P.pos, m.rapidsR)) { if (p.kind !== 'mass' || p.dead) continue; const d = p.pos.distanceTo(P.pos); if (d < rd) { rd = d; rock = p; rapids = true; } }
      Kk.rock = rock;
      if (rapids && !Kk.rapids) { Kk.rapT = 0; Kk.rapD = 0; Kk.clean = true; ctx.event(W, P, 'The Rapids'); }
      if (!rapids && Kk.rapids && Kk.clean && Kk.rapD >= m.rapidsLen) { P.boost = Math.max(P.boost, m.burst); Kk.bursts++; P.stats.uses++; ctx.event(W, P, 'Clean through the Rapids: burst x' + m.burst.toFixed(2)); }
      Kk.rapids = rapids; if (rapids) { Kk.rapT += dt; Kk.rapD = (Kk.rapD || 0) + P.speed * dt; }
      const along = Math.max(0, fwd.dot(td.tan)), carry = m.tideSpeed * td.f * (Kk.tucked ? m.tuck : m.spread) * (rapids ? m.rapidsBoost : 1);
      ctx.move(P, dt, Math.min(m.topSpeed, (m.crawl + carry * along) * P.boost), P.F.grip, 1.2);
      P.pos.addScaledVector(td.tan, m.tideSpeed * td.f * m.push * dt);   // the current carries it along the line whatever its nose does
      if (rock) { const pull = rock.pos.clone().sub(P.pos); pull.addScaledVector(td.tan, -pull.dot(td.tan)); const L = pull.length(); if (L > 1) P.pos.addScaledVector(pull, m.rapidsPull * (1 - rd / m.rapidsR) * dt / L); }   // the undertow: the Rapids pull it toward the rocks
      Kk.active = rapids;
    },
    onContact(W, P, p, ctx) { P.boost = Math.max(1, P.boost * 0.8); P.slow = Math.min(P.slow, P.m.shell); if (p.kind === 'mass') P.K.clean = false; P.resets++; ctx.event(W, P, 'Bump (the shell takes it)'); return true; },
    aiAim(W, P, aim, why, ctx) { const lift = aim.clone(); if (why === 'line') lift.y += P.m.tideLift - 11; const r = P.K.rock; if (!W.mech || !r || r.dead) return why === 'line' ? { aim: lift, why: 'riding the tide' } : null; const away = P.pos.clone().sub(r.pos); away.y *= 0.5; return { aim: lift.addScaledVector(away.normalize(), 30), why: 'the Rapids: away from the rocks' }; },   // the tide runs above the ribbon: ride it there
    ai(W, P, aim, base, ctx) { const c = P.crystal, d = c ? c.pos.distanceTo(P.pos) : Infinity, r = P.K.rock, close = r && !r.dead && r.pos.distanceTo(P.pos) < P.m.rapidsR * 0.6; return { lt: base.err < 15 && d > 150 && !close ? 1 : 0 }; },   // tucked is fast but stiff: flippers out near a rock, to steer clear
    hud(P) { const m = P.m, Kk = P.K; return [['Tide', Kk.f > 0 ? (Kk.tucked ? 'tucked in' : 'flippers out') + ' \u00b7 current ' + Math.round(m.tideSpeed * Kk.f) + ' u/s' : 'out of the tide \u00b7 crawling', Kk.f, Kk.tucked && Kk.f > 0 ? '#9dff5a' : ''], ['Rapids', Kk.rapids ? 'RAPIDS ' + Kk.rapT.toFixed(1) + ' s' + (Kk.clean ? '' : ' (bumped)') : P.boost > 1.05 ? 'burst x' + P.boost.toFixed(2) : 'calm water', Kk.rapids ? clamp((Kk.rapD || 0) / m.rapidsLen, 0, 1) : clamp((P.boost - 1) / (m.burst - 1 || 1), 0, 1), Kk.rapids ? (Kk.clean ? '#9dff5a' : '#ff8a5c') : '']]; },
    abilityStates(P) { const m = P.m; return { charge: 'burst x' + m.burst.toFixed(2), mass: 'shell ' + Math.round(m.shell * 100) + '%', space: Math.round(m.tideR) + ' u tide', time: 'tuck x' + m.tuck.toFixed(2) }; },
    hull(ctx, color) {
      const T = ctx.THREE, g = new T.Group(), m = mat(ctx, color), dark = mat(ctx, 0x5b6b4a);
      const shell = new T.Mesh(new T.SphereGeometry(3.4, 12, 8), m); shell.scale.set(1, 0.45, 1.3); shell.name = 'shell'; g.add(shell);
      const plate = new T.Mesh(new T.SphereGeometry(3.1, 6, 4), dark); plate.scale.set(0.95, 0.42, 1.2); plate.position.y = 0.15; g.add(plate);
      const head = new T.Mesh(new T.SphereGeometry(1.1, 8, 6), dark); head.position.set(0, 0.2, -4.6); head.name = 'head'; g.add(head);
      for (const [nm, x, z, l] of [['fl', -1, -1.6, 4], ['fr', 1, -1.6, 4], ['bl', -1, 2.6, 2.4], ['br', 1, 2.6, 2.4]]) { const f = new T.Mesh(new T.BoxGeometry(l, 0.25, 1.2), dark); f.geometry.translate(x * l / 2, 0, 0); f.position.set(x * 2.6, -0.2, z); f.name = nm; g.add(f); }
      return g;
    },
    poseHull(h, P, t) { const Kk = P.K; for (const [nm, x, back] of [['fl', -1, 0], ['fr', 1, 0], ['bl', -1, 1], ['br', 1, 1]]) { const f = h.getObjectByName(nm); if (!f) continue; const tuck = Kk.tucked ? 1 : 0; f.rotation.y = x * (back ? 0.3 : (tuck ? 1.1 : 0.15)); f.rotation.z = x * (tuck ? 0 : 0.35 * Math.sin(t * 2.2 + back)); } const hd = h.getObjectByName('head'); if (hd) hd.position.z = Kk.tucked ? -4.1 : -4.6; },
    mount(ctx, scene, P) { const T = ctx.THREE, cones = []; for (let i = 0; i < 10; i++) { const c = new T.Mesh(new T.ConeGeometry(0.8, 3, 5), new T.MeshStandardMaterial({ color: 0x8fe3ff, emissive: 0x2a6f8a, transparent: true, opacity: 0.45, flatShading: true })); scene.add(c); cones.push(c); } return { cones, dispose() { for (const c of cones) scene.remove(c); } }; },
    draw(W, P, o, t, ctx) {   // the tide, shown in the world: lit darts flowing along the line ahead of the turtle at the tide's speed
      const L = W.track.line, n = L.length, i0 = P.hint || 0, sp = P.m.tideSpeed, show = P.finishT == null && (!P.spec.ai || P.i === W.watch);
      o.cones.forEach((c, k) => { c.visible = show; if (!show) return; const ph = (t * sp / 12 + k * 1.7) % 18, i = (i0 + Math.floor(ph) + n) % n, j = (i + 1) % n, f = ph % 1; c.position.copy(L[i]).lerp(L[j], f).add(new ctx.V(Math.sin(k * 2.3) * 14, Math.cos(k * 1.7) * 10 + 4, 0)); c.quaternion.setFromUnitVectors(new ctx.V(0, 1, 0), W.track.tan[i]); c.material.opacity = 0.15 + 0.35 * Math.sin(Math.PI * ph / 18); });
    },
    preview(g, w, h, t, accent) {
      bg(g, w, h); g.strokeStyle = 'rgba(143,227,255,0.25)'; g.lineWidth = 26; g.beginPath(); for (let i = 0; i <= 20; i++) { const x = i / 20 * w, y = h * 0.55 + Math.sin(i * 0.5) * 22; if (i) g.lineTo(x, y); else g.moveTo(x, y); } g.stroke();
      g.fillStyle = '#8fe3ff'; for (let k = 0; k < 9; k++) { const x = ((t * 60 + k * 70) % (w + 40)) - 20, y = h * 0.55 + Math.sin(x / w * 10) * 22 + Math.sin(k) * 8; g.globalAlpha = 0.5; g.beginPath(); g.moveTo(x + 6, y); g.lineTo(x - 4, y - 3); g.lineTo(x - 4, y + 3); g.fill(); } g.globalAlpha = 1;
      blocks(g, '#3a4380', [[w * 0.62, h * 0.32], [w * 0.66, h * 0.36], [w * 0.64, h * 0.78], [w * 0.69, h * 0.74]], 9);
      const x = w * 0.2 + ((t * 40) % (w * 0.6)), y = h * 0.55 + Math.sin(x / w * 10) * 22; g.fillStyle = accent; g.beginPath(); g.ellipse(x, y, 15, 9, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = '#5b6b4a'; g.beginPath(); g.arc(x + 17, y, 4, 0, Math.PI * 2); g.fill();
    },
  };

  // ================= tend: the Seahorse =================
  K.tend = {
    mechanicName: 'dart and puff',
    aiRule: 'It looks for a plant (a mass prism) within 120 u ahead whose crystal call reaches its crystal, flies to it and holds on (LT) while the plant calls the crystal in; it lets go (a dart) once the crystal is in or out of the call. It puffs (RT) when a rival comes within its puff while it holds a plant.',
    defaults: { cruise: 48, anchorReach: 30, callRange: 220, callSpeed: 80, growEvery: 1.2, gardenCap: 40, gardenWorth: 2, dart: 2.2, dartTime: 1, puffR: 45, puffTime: 2, puffCool: 10, puffSlow: 0.6, topSpeed: 160 },
    spec: [['cruise', 10, 120, 1, 'Swim', 'Its own speed (u/s)'], ['anchorReach', 5, 60, 1, 'Tail reach', 'How close to a plant LT can curl the tail round it (u)'],
      ['callRange', 40, 500, 10, 'Garden reach', 'Holding a plant, a crystal within this of the plant is called in (u)'], ['callSpeed', 5, 120, 1, 'Growth', 'How fast a held plant calls the crystal in (u/s)'],
      ['growEvery', 0.2, 5, 0.1, 'Garden', 'Seconds between new garden prisms round a held plant'], ['gardenWorth', 1, 3, 1, 'Garden crystal', 'A crystal a held plant calls in has grown in the garden: it counts this many'], ['gardenCap', 0, 200, 5, 'Garden size', 'Garden prisms it keeps; the oldest goes first'],
      ['dart', 1, 4, 0.05, 'Dart', 'Letting go of a plant darts it at its swim times this'], ['dartTime', 0.2, 3, 0.1, 'Dart time', 'How long a dart lasts (s)'],
      ['puffR', 10, 120, 1, 'Puff', 'RT puffs it up: a rival within this is slowed and the garden near it is shielded (u)'], ['puffTime', 0.5, 5, 0.1, 'Puff time', 'How long a puff lasts (s)'],
      ['puffCool', 1, 20, 0.5, 'Puff rest', 'Seconds before it can puff again'], ['puffSlow', 0.2, 1, 0.05, 'Puff slow', 'A rival in the puff flies at this share of its speed'], ['topSpeed', 60, 300, 10, 'Top speed', 'Speed cap (u/s)']],
    init(P) { P.K = { anchor: null, holdT: 0, growT: 0, garden: [], dartT: 0, puffT: 0, puffCool: 0, called: 0, darts: 0, puffs: 0, converted: 0, active: false, plant: null }; },
    step(W, P, inp, dt, ctx) {
      const m = P.m, Kk = P.K, lt = inp.lt > 0.3;
      Kk.puffCool = Math.max(0, Kk.puffCool - dt); if (Kk.dartT > 0) Kk.dartT -= dt; if (Kk.puffT > 0) Kk.puffT -= dt;
      if (lt && !Kk.anchor) { const a = ctx.nearest(W, P.pos, m.anchorReach, (p) => p.kind === 'mass' || (p.kind === 'laid' && p.owner === P.i)); if (a && edge(P, 'ltWas', true)) { Kk.anchor = a; Kk.holdT = 0; ctx.event(W, P, 'Holding on'); } }
      if (!lt) edge(P, 'ltWas', false);
      if (Kk.anchor && (!lt || Kk.anchor.dead)) {   // letting go: a dart along the nose
        Kk.anchor = null; Kk.dartT = m.dartTime; Kk.darts++; P.stats.uses++; P.speed = Math.max(P.speed, m.cruise * m.dart); P.course.copy(ctx.axes(P).fwd); ctx.event(W, P, 'Dart');
      }
      if (Kk.anchor) {   // holding on: still, the plant grows, a crystal within its reach is called in
        const a = Kk.anchor; ctx.steer(P, inp, dt, 0.4); Kk.holdT += dt; P.speed *= Math.exp(-6 * dt); P.pos.lerp(a.pos.clone().add(P.pos.clone().sub(a.pos).normalize().multiplyScalar(6)), 1 - Math.exp(-3 * dt));
        const c = P.crystal; if (c && c.pos.distanceTo(a.pos) < m.callRange) { const d = P.pos.clone().sub(c.pos), L = d.length(); if (L > 1) c.pos.addScaledVector(d, Math.min(1, m.callSpeed * dt / L)); Kk.called += m.callSpeed * dt; c.called = true; }
        Kk.growT += dt; if (Kk.growT >= m.growEvery && m.gardenCap > 0) { Kk.growT = 0; const r = W.rand, at = a.pos.clone().add(new ctx.V(r() * 2 - 1, r() * 2 - 1, r() * 2 - 1).multiplyScalar(10)); Kk.garden.push(ctx.layPrism(W, P, at, a.quat, [2, 2, 4], { kind: 'laid' })); if (Kk.garden.length > m.gardenCap) ctx.removePrism(W, Kk.garden.shift()); }
        for (const p of ctx.near(W, a.pos, 14)) { if (p.kind === 'mass' && p.domain === 'mass' && !p.dead) { p.domain = P.domain.key; p.owner = P.i; p.flash = 1; W.dirty = true; Kk.converted++; } }   // a gentle steal: neutral mass by a held plant becomes the garden's
        P.vel.copy(P.course).multiplyScalar(P.speed);
      } else { ctx.steer(P, inp, dt, 1); ctx.move(P, dt, Math.min(m.topSpeed, m.cruise * P.boost), P.F.grip, Kk.dartT > 0 ? 0.4 : 1.5); }
      if (edge(P, 'rtWas', inp.rt > 0.5) && Kk.puffCool <= 0) {   // the puff: rivals near are slowed, the garden near is shielded
        Kk.puffT = m.puffTime; Kk.puffCool = m.puffCool; Kk.puffs++; Kk.puffAt = W.t; P.stats.uses++; ctx.event(W, P, 'Puff!');
        for (const p of Kk.garden) if (!p.dead && p.pos.distanceTo(P.pos) < m.puffR) { p.shield = true; p.flash = 1; } W.dirty = true;
      }
      if (Kk.puffT > 0) for (const R of ctx.rivals(W, P)) if (R.pos.distanceTo(P.pos) < m.puffR) R.slow = Math.min(R.slow, m.puffSlow);
      Kk.active = Kk.puffT > 0 || (Kk.dartT > 0 && W.t - (Kk.puffAt == null ? -99 : Kk.puffAt) < 3);   // the tense moment: a rival came, a puff, a dart away
    },
    onCrystal(W, P, ctx) { const Kk = P.K; if (Kk.anchor && P.crystal && P.crystal.called) { const extra = Math.max(0, Math.round(P.m.gardenWorth) - 1); P.crystals += extra; Kk.grown = (Kk.grown || 0) + 1; ctx.event(W, P, 'A garden crystal: worth ' + (1 + extra)); } },   // grown in the garden, it counts double
    plantFor(W, P, ctx) {   // a plant worth holding: ahead, within 120 u, its call reaching the crystal, the crystal not already close
      const c = P.crystal; if (!c || c.pos.distanceTo(P.pos) < 140) return null; const { fwd } = ctx.axes(P); let best = null, bs = -Infinity;
      const toC = c.pos.clone().sub(P.pos).normalize();
      for (const p of ctx.near(W, P.pos, 120)) { if (p.kind !== 'mass' || p.dead) continue; const d = p.pos.clone().sub(P.pos), L = d.length(); if (L < 1 || d.dot(fwd) < 0.3 * L) continue; const cd = p.pos.distanceTo(c.pos); if (cd > P.m.callRange * 0.9) continue; const off = Math.sqrt(Math.max(0, L * L - Math.pow(d.dot(toC), 2))); const s = -cd * 0.3 - L * 0.5 - off * 2; if (s > bs) { bs = s; best = p; } }   // a plant near the way to the crystal
      return best;
    },
    aiAim(W, P, aim, why, ctx) { const Kk = P.K; if (!W.mech) return null; if (Kk.anchor) return { aim: Kk.anchor.pos, why: 'holding a plant' }; if (!Kk.plant || Kk.plant.dead || (P.crystal && P.crystal.pos.distanceTo(P.pos) < 140)) Kk.plant = K.tend.plantFor(W, P, ctx); return Kk.plant ? { aim: Kk.plant.pos, why: 'to a plant' } : null; },
    ai(W, P, aim, base, ctx) {
      const m = P.m, Kk = P.K, out = {}, c = P.crystal;
      if (Kk.anchor) { const reach = c && c.pos.distanceTo(Kk.anchor.pos) < m.callRange; out.lt = reach && Kk.holdT < 30 ? 1 : 0; if (!out.lt) Kk.plant = null; }
      else if (Kk.plant && c && c.pos.distanceTo(P.pos) > 140) { const near = ctx.nearest(W, P.pos, m.anchorReach * 0.9, (p) => p.kind === 'mass'); if (near && near.pos.distanceTo(c.pos) < m.callRange * 0.9) out.lt = 1; }   // any block of the clump within the tail's reach will do
      if (Kk.anchor) for (const R of ctx.rivals(W, P)) if (R.pos.distanceTo(P.pos) < m.puffR * 0.9 && Kk.puffCool <= 0) { out.rt = 1; break; }   // it puffs to defend the plant it holds
      return out;
    },
    hud(P) { const m = P.m, Kk = P.K; return [['Garden', Kk.anchor ? 'holding on \u00b7 the plant calls your crystal' : Kk.dartT > 0 ? 'DART' : 'swim to a plant, hold LT', Kk.anchor ? clamp(Kk.holdT / 10, 0, 1) : Kk.dartT > 0 ? Kk.dartT / m.dartTime : 0, Kk.anchor ? '#9dff5a' : ''], ['Puff', Kk.puffT > 0 ? 'PUFFED' : Kk.puffCool > 0 ? 'rest ' + Kk.puffCool.toFixed(1) + ' s' : 'ready (RT)', Kk.puffT > 0 ? 1 : 1 - Kk.puffCool / m.puffCool, Kk.puffT > 0 ? '#fff3b0' : '']]; },
    abilityStates(P) { const m = P.m; return { charge: Math.round(m.puffR) + ' u puff', mass: Math.round(m.callSpeed) + ' u/s growth', space: Math.round(m.callRange) + ' u garden', time: 'dart x' + m.dart.toFixed(2) }; },
    hull(ctx, color) {
      const T = ctx.THREE, g = new T.Group(), m = mat(ctx, color);
      for (let i = 0; i < 6; i++) { const s = new T.Mesh(new T.SphereGeometry(1.25 - i * 0.12, 8, 6), m); s.position.set(0, 3 - i * 1.25, Math.sin(i * 0.7) * 1.1); g.add(s); }
      const head = new T.Mesh(new T.SphereGeometry(1.3, 8, 6), m); head.position.set(0, 4.3, -0.3); g.add(head);
      const snout = new T.Mesh(new T.CylinderGeometry(0.3, 0.45, 2.6, 6), m); snout.rotation.x = Math.PI / 2; snout.position.set(0, 4.2, -2); g.add(snout);
      const fin = new T.Mesh(new T.ConeGeometry(0.9, 2, 4), mat(ctx, 0xfff3b0)); fin.rotation.x = Math.PI / 2; fin.position.set(0, 1.2, 1.6); fin.name = 'fin'; g.add(fin);
      const tail = new T.Mesh(new T.TorusGeometry(1.4, 0.35, 6, 14, Math.PI * 1.4), m); tail.position.set(0, -4.6, 0.6); tail.rotation.y = Math.PI / 2; tail.name = 'tail'; g.add(tail);
      return g;
    },
    poseHull(h, P, t) { const Kk = P.K, tail = h.getObjectByName('tail'), fin = h.getObjectByName('fin'); if (tail) tail.scale.setScalar(Kk.anchor ? 0.75 : 1); if (fin) fin.rotation.z = Math.sin(t * 12) * 0.5; h.scale.setScalar(Kk.puffT > 0 ? 1.35 : 1); },
    mount(ctx, scene, P) { const T = ctx.THREE, l = line(ctx, 0xa3ff8f, 2); scene.add(l); const s = new T.Mesh(new T.SphereGeometry(1, 16, 12), new T.MeshStandardMaterial({ color: 0xfff3b0, emissive: 0x6a5a20, transparent: true, opacity: 0.12, side: T.BackSide, depthWrite: false, flatShading: true })); scene.add(s); return { l, s, dispose() { scene.remove(l); scene.remove(s); } }; },
    draw(W, P, o, t, ctx) { const Kk = P.K; o.l.visible = !!Kk.anchor; if (Kk.anchor) setLine(o.l, [P.pos, Kk.anchor.pos]); o.s.visible = Kk.puffT > 0; if (o.s.visible) { o.s.position.copy(P.pos); o.s.scale.setScalar(P.m.puffR); } },
    preview(g, w, h, t, accent) {
      bg(g, w, h); const px = w * 0.42, py = h * 0.62; g.strokeStyle = '#3f8f4a'; g.lineWidth = 3; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(px - 30 + i * 18, h); g.quadraticCurveTo(px - 30 + i * 18 + Math.sin(t + i) * 10, py, px - 26 + i * 18, py - 40 - i * 6); g.stroke(); }
      const k = (t * 0.25) % 1, cx = lerp(w * 0.9, px + 26, k), cy = lerp(h * 0.25, py - 30, k); g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(cx, cy - 6); g.lineTo(cx + 5, cy); g.lineTo(cx, cy + 6); g.lineTo(cx - 5, cy); g.fill();
      g.strokeStyle = accent; g.lineWidth = 5; g.beginPath(); g.moveTo(px + 20, py - 50); g.quadraticCurveTo(px + 34, py - 30, px + 22, py - 14); g.quadraticCurveTo(px + 12, py - 2, px + 2, py - 18); g.stroke();
      g.fillStyle = accent; g.beginPath(); g.arc(px + 20, py - 54, 6, 0, Math.PI * 2); g.fill(); g.fillRect(px + 22, py - 57, 10, 4);
    },
  };

  window.VesselStudioKinds = K;
})();
