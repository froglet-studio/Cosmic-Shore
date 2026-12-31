// Grizzly Bomb Lab: the pure simulation. No drawing, no device, no random draws.
// The page (index.html) and the Node check (check.cjs) run this same step.
// Every SHIP number names the asset it was read from on 2026-12-30. LAB numbers are proposals, not shipped.
(function (root) {
  'use strict';

  const SHIP = {
    cruise: 50,            // Grizzly.prefab DefaultThrottleScaler
    turnDeg: 95,           // 50 x RotationThrottleScaler 0.1 + Pitch/Yaw scaler 90
    bombSpeed: 180,        // GrizzlyTriggerBombConfig.asset projectileSpeed (added to the hull's velocity)
    sideYawDeg: 3,         // GrizzlyTriggerBombConfig.asset sideYawDegrees (LT left, RT right)
    blastRadius: 40,       // maxBlastScale 80 / 2 (a full squeeze; keys and mouse always fire full)
    blastSeconds: 1.2,     // ExplosionDuration
    launchImpulse: 750,    // 80 / 1.2 x selfLaunchMultiplier 11.25
    launchCeiling: 300,    // selfLaunchCeiling
    launchSeconds: 1,      // selfLaunchSeconds
    edgeStrength: 0.5,     // selfLaunchEdgeStrength (full at the bomb, half at the blast's edge)
    ammoStart: 1, ammoCost: 0.35, ammoGain: 0.15,   // Grizzly.prefab Ammo; maxAmmoCost
    energyStart: 0, energyGain: 0.05,               // Grizzly.prefab Energy
    rushSpeed: 80, rushSeconds: 1, rushCost: 0.25,  // GrizzlyRushAction.asset magnitude, duration, energyCost
    rushCooldown: 2, rushCharges: 3, rushRefill: 6, rushRam: 16, // cooldownSeconds, maxCharges, refillSeconds (Time 0), ramRadius
    gatesPerLap: 8, baseRadius: 800,                // GrizzlyTimeCourse
    mouth: [96, 84, 74, 66],                        // GrizzlyTimeCourse.ForIntensity RingRadius
    lateral: [120, 170, 215, 260],                  // LateralPerturbation
    profile: [                                      // CornerProfile (degrees a lap's eight corners turn)
      [125, 90, 60, 40, 25, 12, 5, 3],
      [110, 90, 60, 40, 25, 18, 12, 5],
      [150, 135, 60, 6, 4, 3, 2, 1],
      [140, 135, 70, 6, 4, 3, 2, 1]],
    kegOffset: 140,                                 // GrizzlyTimeKegs.KegOffset
    credit: [160, 140, 120, 100],                   // GrizzlyTimeKegs credit radius, I1 to I4
    regrow: [3, 3, 2.5, 2],                         // seconds an open keg stays open
    shielded: [false, false, true, true],           // I3 and I4 kegs need two blasts or one Rush
    reshield: 2.5,
    aiFreezeDistance: 4.6, aiDetonateBehind: 14,    // GrizzlyTriggerBombConfig.asset (the game's autopilot)
    judgeSeconds: [70, 72, 82, 83],                 // GRIZZLYTIME.md: the game's AI over two laps, I1 to I4
  };

  // Lab-only numbers: proposals to feel, none of them in the game.
  const LAB = {
    plantAhead: 6,        // a planted bomb sits this far ahead of the nose (u)
    tapSeconds: 0.2,      // a pull let go inside this is a tap (plant); longer is a throw
    cleanRadius: 15,      // a pop with the bomb this close behind you is a clean pop
    cleanRefund: 0.2,     // ammo a clean pop gives back (of the 0.35 it cost)
    rushGrace: 0.15,      // a Rush that ended this recently still aims the throw (grizzly-v4's number)
    kegCore: 10,          // a blast reaches a keg's core out to blast radius + this
    kegEnergy: 0.25,      // "kegs give powder": energy an opened keg hands over (one Rush)
  };

  const OPTIONS = {
    today: { key: 'today', name: 'A. Today', gesture: 'shipped', rushAims: false, cleanPop: false },
    rush:  { key: 'rush',  name: 'B. Rush the blast', gesture: 'shipped', rushAims: true, cleanPop: false },
    plant: { key: 'plant', name: 'C. Plant and pop', gesture: 'plant', rushAims: true, cleanPop: true },
  };

  // ---- vectors ([x, y, z]; +y is up, heading 0 looks down +z) ------------------------------------
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const len = a => Math.hypot(a[0], a[1], a[2]);
  const norm = (a, fallback) => { const l = len(a); return l > 1e-6 ? mul(a, 1 / l) : (fallback || [0, 0, 1]); };
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
  const forward = (yaw, pitch) => [Math.cos(pitch) * Math.sin(yaw), Math.sin(pitch), Math.cos(pitch) * Math.cos(yaw)];
  const RAD = Math.PI / 180;

  // ---- the course: a lab approximation of GrizzlyTimeCourse (its corner profile, mouths and keg rule;
  // the game's own course solver is not reproduced) ------------------------------------------------
  function buildCourse(intensity) {
    const i = clamp(intensity | 0, 1, 4) - 1, n = SHIP.gatesPerLap;
    // The two biggest corners sit half a lap apart (GrizzlyTimeCourse's note on level 3).
    const seat = [0, 4, 2, 6, 1, 5, 3, 7], turn = new Array(n);
    SHIP.profile[i].forEach((deg, k) => { turn[seat[k]] = deg * RAD; });
    // Leg k leaves gate k on heading h[k]; lengths as equal as a closed loop allows.
    const h = []; let acc = 0;
    for (let k = 0; k < n; k++) { acc += turn[k]; h.push(acc); }
    const cx = h.map(Math.sin), cz = h.map(Math.cos);
    let sxx = 0, sxz = 0, szz = 0, bx = 0, bz = 0;
    for (let k = 0; k < n; k++) { sxx += cx[k] * cx[k]; sxz += cx[k] * cz[k]; szz += cz[k] * cz[k]; bx += cx[k]; bz += cz[k]; }
    const det = sxx * szz - sxz * sxz, lx = (szz * bx - sxz * bz) / det, lz = (sxx * bz - sxz * bx) / det;
    let L = h.map((_, k) => Math.max(0.35, 1 - (cx[k] * lx + cz[k] * lz)));
    const per = 2 * Math.PI * SHIP.baseRadius, sum = L.reduce((a, b) => a + b, 0);
    L = L.map(v => v * per / sum);
    const pts = [[0, 0, 0]];
    for (let k = 0; k < n - 1; k++) pts.push(add(pts[k], [cx[k] * L[k], 0, cz[k] * L[k]]));
    const mid = mul(pts.reduce(add, [0, 0, 0]), 1 / n);
    const gates = pts.map((p, k) => {
      const q = sub(p, mid);
      q[1] = SHIP.lateral[i] * 0.35 * Math.sin(1.7 * k + 0.6);
      return { pos: q, radius: SHIP.mouth[i] };
    });
    const kegs = [];
    for (let k = 0; k < n; k++) {
      const g = gates[k], prev = gates[(k + n - 1) % n], next = gates[(k + 1) % n];
      const dIn = norm(sub(g.pos, prev.pos)), dOut = norm(sub(next.pos, g.pos));
      g.axis = norm(add(dIn, dOut), dOut);
      let inside = sub(dOut, dIn);
      if (len(inside) < 2 * Math.sin(5 * RAD)) {            // a corner under 10 degrees picks a side by the ring
        inside = mul([g.axis[2], 0, -g.axis[0]], k % 2 ? 1 : -1);
      }
      inside = norm(sub(inside, mul(g.axis, dot(inside, g.axis))), [1, 0, 0]);
      const centre = add(g.pos, mul(inside, SHIP.kegOffset));
      kegs.push({ centre, exitDir: norm(sub(next.pos, centre)), open: false, openT: 0,
        shield: SHIP.shielded[i], shieldT: 0 });
    }
    return { intensity: i + 1, gates, kegs, credit: SHIP.credit[i], regrow: SHIP.regrow[i], perimeter: per };
  }

  // ---- the world -------------------------------------------------------------------------------
  function makeWorld(cfg) {
    const option = OPTIONS[cfg.option] || OPTIONS.today;
    const course = buildCourse(cfg.intensity || 1);
    const g0 = course.gates[0];
    const start = sub(g0.pos, mul(g0.axis, 320));
    const slot = () => ({ state: 'idle', bomb: null, downAt: 0, held: false });
    return {
      cfg: {
        option: option.key, gesture: option.gesture,
        rushAims: cfg.rushAims != null ? !!cfg.rushAims : option.rushAims,
        cleanPop: cfg.cleanPop != null ? !!cfg.cleanPop : option.cleanPop,
        kegsGivePowder: !!cfg.kegsGivePowder,
        laps: cfg.laps || 1, intensity: course.intensity,
      },
      course, t: 0, started: false, finished: false, gate: 0, total: (cfg.laps || 1) * SHIP.gatesPerLap,
      hull: { pos: start, yaw: Math.atan2(g0.axis[0], g0.axis[2]), pitch: Math.asin(clamp(g0.axis[1], -1, 1)), vel: [0, 0, 0], speed: 0 },
      launch: null,
      rush: { t: 0, dir: [0, 0, 1], endedAt: -9, lastPress: -9, charges: SHIP.rushCharges, refill: 0, held: false },
      ammo: SHIP.ammoStart, energy: SHIP.energyStart,
      slots: { lt: slot(), rt: slot() },
      bombs: [], blasts: [], events: [],
      stats: { throws: 0, clean: 0, back: 0, aimed: 0, kegs: 0, bank: 0, rushes: 0, presses: 0, ammoHeld: 0, dry: 0 },
    };
  }

  const hullForward = w => forward(w.hull.yaw, w.hull.pitch);
  const launchSpeed = l => {
    if (!l || l.age >= SHIP.launchSeconds) return 0;
    const weight = Math.cos(l.age * Math.PI / SHIP.launchSeconds) * 0.5 + 1;   // GrizzlyTimeCourse.ImpulseWeight
    return Math.min(SHIP.launchCeiling, l.impulse * weight);
  };
  const say = (w, kind, text) => w.events.push({ kind, text, t: w.t });

  function fire(w, s, side, planted) {
    if (w.ammo < SHIP.ammoCost) { w.stats.dry++; say(w, 'dry', 'No powder'); s.state = 'idle'; return; }
    w.ammo -= SHIP.ammoCost;
    // Heading grows toward +x, which is the pilot's LEFT (right-handed axes, nose down +z): LT yaws left, RT right.
    const f = hullForward(w), yaw = w.hull.yaw + (side === 'lt' ? 1 : -1) * SHIP.sideYawDeg * RAD;
    const dir = forward(yaw, w.hull.pitch);
    const bomb = planted
      ? { pos: add(w.hull.pos, mul(f, LAB.plantAhead)), vel: [0, 0, 0], frozen: true, side, born: w.t }
      : { pos: add(w.hull.pos, mul(f, 4)), vel: add(w.hull.vel, mul(dir, SHIP.bombSpeed)), frozen: false, side, born: w.t };
    w.bombs.push(bomb);
    s.bomb = bomb;
    s.state = planted ? 'planted' : 'flying';
  }

  function openKeg(w, keg, index, how) {
    keg.open = true; keg.openT = w.t; w.stats.kegs++;
    if (w.cfg.kegsGivePowder) { w.ammo = 1; w.energy = Math.min(1, w.energy + LAB.kegEnergy); }
    say(w, 'keg', how === 'ram' ? 'Keg rammed open' : 'Keg open');
    return index;
  }

  function detonate(w, s) {
    const bomb = s.bomb; s.bomb = null; s.state = 'idle';
    if (!bomb) return;
    w.bombs.splice(w.bombs.indexOf(bomb), 1);
    w.blasts.push({ pos: bomb.pos, age: 0 });
    const f = hullForward(w), away = sub(w.hull.pos, bomb.pos), d = len(away);
    let thrown = null;
    if (d <= SHIP.blastRadius) {
      const falloff = 1 + (SHIP.edgeStrength - 1) * (d / SHIP.blastRadius);
      let dir = d > 0.5 ? norm(away) : f;                       // sitting on it, the nose stands in for "away"
      const rushing = w.rush.t > 0 || w.t - w.rush.endedAt <= LAB.rushGrace;
      const aimed = w.cfg.rushAims && rushing;
      if (aimed) { dir = f; w.stats.aimed++; }
      w.launch = { dir, impulse: SHIP.launchImpulse * falloff, age: 0 };
      w.stats.throws++;
      thrown = dir;
      const along = dot(dir, f);
      if (along < -0.2) { w.stats.back++; say(w, 'back', 'Thrown back: the bomb was ahead of you'); }
      else if (aimed) say(w, 'aim', 'Rush throw: along your nose');
      if (w.cfg.cleanPop && d <= LAB.cleanRadius && along > 0.5) {
        w.ammo = Math.min(1, w.ammo + LAB.cleanRefund); w.stats.clean++; say(w, 'clean', 'Clean pop');
      }
    }
    w.course.kegs.forEach((keg, k) => {
      if (keg.open || len(sub(keg.centre, bomb.pos)) > SHIP.blastRadius + LAB.kegCore) return;
      if (keg.shield) { keg.shield = false; keg.shieldT = w.t; say(w, 'keg', 'Shield stripped'); return; }
      openKeg(w, keg, k, 'blast');
      if (thrown && dot(thrown, keg.exitDir) > Math.cos(30 * RAD)) { w.stats.bank++; say(w, 'bank', 'Bank shot'); }
    });
  }

  function trigger(w, side, held) {
    const s = w.slots[side], down = held && !s.held, up = !held && s.held;
    s.held = held;
    if (down) w.stats.presses++;
    if (s.state === 'idle') { if (down) { s.state = 'armed'; s.downAt = w.t; } }
    else if (s.state === 'armed') {
      if (up) fire(w, s, side, w.cfg.gesture === 'plant' && w.t - s.downAt <= LAB.tapSeconds);
    }
    else if (s.state === 'flying') { if (down) { s.bomb.frozen = true; s.bomb.vel = [0, 0, 0]; s.state = 'frozen'; } }
    else if (s.state === 'frozen') { if (up) detonate(w, s); }
    else if (s.state === 'planted') { if (down) detonate(w, s); }
  }

  // One step. inp: { yaw, pitch in -1..1, lt, rt, rush booleans }.
  function step(w, inp, dt) {
    if (w.finished) return;
    if (!w.started) { w.started = true; }
    const h = w.hull, turn = SHIP.turnDeg * RAD;
    h.yaw = wrap(h.yaw + clamp(inp.yaw || 0, -1, 1) * turn * dt);
    h.pitch = clamp(h.pitch + clamp(inp.pitch || 0, -1, 1) * turn * dt, -85 * RAD, 85 * RAD);
    const f = hullForward(w);

    // Rush: fire and forget, on the press.
    const r = w.rush;
    if (inp.rush && !r.held && w.t - r.lastPress >= SHIP.rushCooldown && r.charges > 0 && w.energy >= SHIP.rushCost) {
      r.lastPress = w.t; r.charges--; w.energy -= SHIP.rushCost; r.t = SHIP.rushSeconds; r.dir = f; w.stats.rushes++;
    }
    r.held = !!inp.rush;
    if (r.charges < SHIP.rushCharges) { r.refill += dt; if (r.refill >= SHIP.rushRefill) { r.refill = 0; r.charges++; } }

    trigger(w, 'lt', !!inp.lt);
    trigger(w, 'rt', !!inp.rt);

    // Velocity: thrust along the nose, the throw in the direction it was given, the Rush where it was pressed.
    let vel = mul(f, SHIP.cruise);
    if (w.launch) { vel = add(vel, mul(w.launch.dir, launchSpeed(w.launch))); w.launch.age += dt; if (w.launch.age >= SHIP.launchSeconds) w.launch = null; }
    if (r.t > 0) { vel = add(vel, mul(r.dir, SHIP.rushSpeed)); r.t -= dt; if (r.t <= 0) { r.t = 0; r.endedAt = w.t; } }
    const before = h.pos;
    h.vel = vel; h.speed = len(vel);
    h.pos = add(h.pos, mul(vel, dt));

    for (let b = w.bombs.length - 1; b >= 0; b--) {
      const bomb = w.bombs[b];
      if (!bomb.frozen) bomb.pos = add(bomb.pos, mul(bomb.vel, dt));
      if (len(sub(bomb.pos, h.pos)) > 2500) {                    // lab housekeeping: a bomb lost in the distance
        w.bombs.splice(b, 1);
        for (const k of ['lt', 'rt']) if (w.slots[k].bomb === bomb) { w.slots[k].bomb = null; w.slots[k].state = 'idle'; }
      }
    }
    for (let b = w.blasts.length - 1; b >= 0; b--) { w.blasts[b].age += dt; if (w.blasts[b].age > SHIP.blastSeconds) w.blasts.splice(b, 1); }

    w.ammo = Math.min(1, w.ammo + SHIP.ammoGain * dt);
    w.energy = Math.min(1, w.energy + SHIP.energyGain * dt);
    w.stats.ammoHeld += w.ammo * dt;

    // Kegs: a Rush through the core opens one; an open one closes again; a stripped shield comes back.
    const n = SHIP.gatesPerLap;
    w.course.kegs.forEach((keg, k) => {
      if (keg.open) { if (w.t - keg.openT >= w.course.regrow) { keg.open = false; keg.shield = SHIP.shielded[w.course.intensity - 1]; } return; }
      if (SHIP.shielded[w.course.intensity - 1] && !keg.shield && w.t - keg.shieldT >= SHIP.reshield) keg.shield = true;
      if (r.t > 0 && len(sub(keg.centre, h.pos)) <= SHIP.rushRam) openKeg(w, keg, k, 'ram');
    });

    // The gate: through the mouth (either way), or inside the credit radius of its OPEN keg.
    const gi = w.gate % n, g = w.course.gates[gi], keg = w.course.kegs[gi];
    const s0 = dot(sub(before, g.pos), g.axis), s1 = dot(sub(h.pos, g.pos), g.axis);
    let cleared = false, by = '';
    if (s0 !== s1 && (s0 <= 0) !== (s1 <= 0)) {
      const p = add(before, mul(sub(h.pos, before), s0 / (s0 - s1)));
      if (len(sub(p, g.pos)) <= g.radius) { cleared = true; by = 'mouth'; }
    }
    if (!cleared && keg.open && len(sub(keg.centre, h.pos)) <= w.course.credit) { cleared = true; by = 'keg'; }
    w.t += dt;
    if (cleared) {
      w.gate++;
      say(w, 'gate', by === 'keg' ? 'Gate cleared by the keg' : 'Gate cleared');
      if (w.gate >= w.total) { w.finished = true; say(w, 'finish', 'Finished'); }
    }
  }

  // ---- the lab's pace pilot: input only, the mouth line, one bomb jump at a time ------------------
  // fingers = seconds between two presses or releases of one trigger (0: a machine; 0.12: fast human hands).
  function makePilot(opts) {
    const fingers = (opts && opts.fingers) || 0;
    const st = { held: false, lastEdge: -9 };
    return function pilot(w) {
      const n = SHIP.gatesPerLap, g = w.course.gates[w.gate % n], h = w.hull;
      const to = sub(g.pos, h.pos), dist = len(to), f = hullForward(w);
      const yawErr = wrap(Math.atan2(to[0], to[2]) - h.yaw), pitchErr = Math.asin(clamp(to[1] / Math.max(dist, 1e-3), -1, 1)) - h.pitch;
      const gain = 1 / (10 * RAD);
      const inp = { yaw: clamp(yawErr * gain, -1, 1), pitch: clamp(pitchErr * gain, -1, 1), lt: false, rt: st.held, rush: false };
      const nose = Math.acos(clamp(dot(f, norm(to)), -1, 1)) / RAD;
      const s = w.slots.rt, canEdge = w.t - st.lastEdge >= fingers;
      const edge = v => { st.held = v; st.lastEdge = w.t; inp.rt = v; };
      const behind = s.bomb ? -dot(sub(s.bomb.pos, h.pos), f) : 0, away = s.bomb ? len(sub(s.bomb.pos, h.pos)) : 0;
      const want = nose < 5 && dist > 170 && !w.launch && w.ammo >= SHIP.ammoCost;
      if (canEdge) {
        if (s.state === 'idle') { if (st.held) edge(false); else if (want) edge(true); }
        else if (s.state === 'armed') { if (st.held) edge(false); }
        else if (s.state === 'flying') { if (!st.held && away >= SHIP.aiFreezeDistance) edge(true); }
        else if (s.state === 'frozen') { if (st.held && (behind >= SHIP.aiDetonateBehind || away > 36)) edge(false); }
        else if (s.state === 'planted') { if (!st.held && (behind >= 8 || away > 36)) edge(true); }
      }
      // Rush on a lined-up straight, as the game's AI does (GrizzlyTimeController.AI.cs).
      inp.rush = nose < 6 && dist > 220 && w.energy >= SHIP.rushCost && w.rush.t <= 0 && Math.floor(w.t * 20) % 2 === 0;
      return inp;
    };
  }

  function runHeadless(cfg, pilotOpts, limit) {
    const w = makeWorld(cfg), pilot = makePilot(pilotOpts), dt = 1 / 120;
    const max = limit || 600;
    while (!w.finished && w.t < max) { step(w, pilot(w), dt); w.events.length = 0; }
    return { finished: w.finished, time: w.t, stats: w.stats, meanAmmo: w.stats.ammoHeld / Math.max(w.t, 1e-6), gates: w.gate };
  }

  const api = { SHIP, LAB, OPTIONS, buildCourse, makeWorld, step, makePilot, runHeadless, hullForward, launchSpeed,
    v: { add, sub, mul, dot, len, norm, forward, clamp, wrap } };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.GrizzlySim = api;
})(typeof window !== 'undefined' ? window : globalThis);
