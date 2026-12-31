/* scarab-sim.js - the Scarab as a pure simulation: no drawing, no device, no Math.random. The Scarab page (scarab.html)
 * flies it, its scorecard races it headless and node can run it, so all three measure the same vessel (vessel-studio D3).
 *
 * TWO things live here and they are kept apart:
 *   SHIP   the Scarab as Unity ships it today. Every number names its asset or script.
 *   KNOBS  the Tumble (RT rolls the hull forward, LT rolls it backward): a DESIGN, lab-only, nothing of it is in Unity.
 *
 * Frame: three.js (nose -Z, up +Y, right +X). One step is always STEP seconds. ASCII only.
 */
(function (root) {
  'use strict';
  const THREE = root.THREE || (typeof require === 'function' ? require('three') : null);
  const V = THREE.Vector3, Q = THREE.Quaternion;
  const DEG = Math.PI / 180, TAU = Math.PI * 2, STEP = 1 / 120;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), lerp = (a, b, t) => a + (b - a) * t;

  // ================= what ships =================
  const SHIP = {
    accel: 120, coastDrag: 120, topSpeed: 216, topAtTime0: 0.95, accelAtTime10: 2, floor: 0.5, deadzone: 0.05,   // ScarabVesselTransformer.cs (the prefab overrides none); ThrottleScalerMultiplier 0.95 -> 1 over Time
    turn: 120, bank: 30, turnBySpeed: 0.1,                                                                     // Scarab.prefab PitchScaler, YawScaler, RollScaler, RotationThrottleScaler
    noseFollowPad: 1.5, noseFollowKeys: 12, noseFollowTouch: 9,                                                                    // GamepadFlightConfig and TouchControlProfiles noseFollowPerSecond; the keyboard has next to no lag
    drift: { mul: [1, 1.4, 1.8], grip: [1, 0.5, 0.25] },                                                       // Scarab.prefab drift (LT x 2 = the trigger sum 0..2)
    shiftCap: 100,                                                                                             // VesselTransformer velocity-shift ceiling
    juke: { speed: 80, seconds: 0.5, engage: 0.35, release: 0.175, commit: 0.97 },                             // ScarabJukeController (Scarab.prefab)
    plate: { radius: 45, atCharge10: 1.5, length: 1.2, cooldown: 4.25, atTime10: 0.5, kick: 257, debuff: 5, debuffSeconds: 4 }, // ScarabCavitationBlast (10 x the 4.5 hull; -0.5 = five levels)
    dash: { tap: 0.3, speed: 500, seconds: 0.4, cooldown: 5 },                                                 // Snap Dash, Time 5 (ScarabVesselTransformer.cs)
    sw: { ahead: 150, radius: 24, recharge: 60, daisAtMass10: 2.5 },                                           // PlaceSwitchAction.asset
    seed: { every: 14, max: 3, sizeAtSpace10: 4 },                                                             // Nucleus Seeding (Scarab.prefab)
    ball: { max: 300, bounce: 1, drag: 0.35, boost: 2.5, bias: 0.45, minHit: 5, cooldown: 0.12, wall: 0.72 },  // AstroLeagueSettings.asset
    danger: { levels: 1, seconds: 4, cooldown: 1 },                                                            // VesselElementalDebuffByDangerPrismEffect.asset (its tuned -0.1 read as one level)
    hull: 4.5, trail: { size: [2, 2, 5], every: 7, back: 4 },                                                  // Scarab.prefab (VesselPrismController BaseScale, wavelength, offset)
  };
  // ================= the Tumble: in Unity since 2026-12-31 (ScarabTumble.cs), every number still a proposal to tune =================
  // The Tumble's numbers, once: Tools/Build/studio_to_unity.py writes them into ScarabTumbleConfig.asset
  const SHIPPED = {
    rollTime: 0.5, push: 60, glide: 35, links: 5, linkGain: 0.06, early: 0.14,
    late: 0.1, tighten: 0.5, chainHold: 0.6, heldRolls: 4, brake: 90, store: 0.8,
    windCap: 150, windFade: 1.4, backNose: 7, reverse: 108, flipKeep: 0.7, ballPower: 1.3,
    launchTime: 0.15, overDrag: 60, hardMax: 290, flipTime: 0.55, flipPress: 0.12, linkKick: 1.25,
    jukeClean: 0.3,
  };
  const KNOBS = [
    { key: 'rollTime', group: 'Roll', label: 'One roll takes', min: 0.3, max: 0.9, step: 0.01, v: SHIPPED.rollTime, unit: 's', tip: 'Seconds for one 360 degree somersault, forward or backward. Shorter = a faster beat and more taps.' },
    { key: 'push', group: 'Roll', label: 'Push per forward roll', min: 30, max: 120, step: 1, v: SHIPPED.push, unit: 'u/s', tip: 'Speed one full forward roll adds along the nose. 60 u/s every 0.5 s is exactly the 120 u/s2 engine Unity ships, so holding RT reaches top speed in the same time.' },
    { key: 'glide', group: 'Roll', label: 'Glide drag (no trigger)', min: 0, max: 120, step: 5, v: SHIPPED.glide, unit: 'u/s2', tip: 'How fast speed bleeds off when neither trigger is pressed. Unity ships 120; softer here, so letting go to time the next tap costs little.' },
    { key: 'links', group: 'Chain', label: 'Links at most', min: 0, max: 10, step: 1, v: SHIPPED.links, unit: '', tip: 'How many clean landings can stack. 0 turns the chain off.' },
    { key: 'linkGain', group: 'Chain', label: 'Top speed per link', min: 0, max: 0.15, step: 0.01, v: SHIPPED.linkGain, unit: 'x', tip: 'Each link raises the top speed by this share of 216 u/s. Five links at 0.06 = 281 u/s.' },
    { key: 'early', group: 'Chain', label: 'Landing window: before', min: 0.02, max: 0.3, step: 0.01, v: SHIPPED.early, unit: 's', tip: 'Tapping this long before the hull lands still counts as clean (the next roll waits for the landing). The wing cases crack open when the window opens.' },
    { key: 'late', group: 'Chain', label: 'Landing window: after', min: 0, max: 0.3, step: 0.01, v: SHIPPED.late, unit: 's', tip: 'Tapping this long after the landing still counts as clean.' },
    { key: 'tighten', group: 'Chain', label: 'Window at a full chain', min: 0.2, max: 1, step: 0.05, v: SHIPPED.tighten, unit: 'x', tip: 'The landing window shrinks as the chain grows, down to this share of it at a full chain. The first link is easy; keeping five is the skill you keep getting better at.' },
    { key: 'chainHold', group: 'Chain', label: 'Chain survives a pause of', min: 0.2, max: 2, step: 0.05, v: SHIPPED.chainHold, unit: 's', tip: 'Coast longer than this with no roll and the chain is gone.' },
    { key: 'heldRolls', group: 'Chain', label: 'Held rolls per lost link', min: 1, max: 12, step: 1, v: SHIPPED.heldRolls, unit: '', tip: 'Just holding RT keeps rolling, but every this many held rolls costs one link. So a chain needs one clean tap now and then, not mashing.' },
    { key: 'brake', group: 'Back roll', label: 'Speed shed per back roll', min: 30, max: 200, step: 5, v: SHIPPED.brake, unit: 'u/s', tip: 'What one full backward roll takes off your speed.' },
    { key: 'store', group: 'Back roll', label: 'Share kept as wind', min: 0, max: 1, step: 0.05, v: SHIPPED.store, unit: 'x', tip: 'How much of the shed speed is stored. The next forward roll releases it along the NEW nose. 0 turns the launch off.' },
    { key: 'windCap', group: 'Back roll', label: 'Wind holds at most', min: 40, max: 240, step: 10, v: SHIPPED.windCap, unit: 'u/s', tip: 'The most speed the coil can hold.' },
    { key: 'windFade', group: 'Back roll', label: 'Wind fades over', min: 0.3, max: 4, step: 0.1, v: SHIPPED.windFade, unit: 's', tip: 'After you let go of LT a full coil is empty again after this long. Launch before it is gone.' },
    { key: 'backNose', group: 'Back roll', label: 'Nose follow while rolling back', min: 1.5, max: 15, step: 0.5, v: SHIPPED.backNose, unit: '/s', tip: 'How fast the hull catches up with your stick during a back roll. Unity ships 1.5 /s on a pad, a soft lag; the back roll is where you want to aim sharply.' },
    { key: 'reverse', group: 'Back roll', label: 'Backward top speed', min: 0, max: 216, step: 4, v: SHIPPED.reverse, unit: 'u/s', tip: 'Hold LT past a standstill and the hull keeps rolling backward up to this speed.' },
    { key: 'flipKeep', group: 'Turnaround', label: 'Speed kept in a half roll', min: 0.2, max: 1, step: 0.05, v: SHIPPED.flipKeep, unit: 'x', tip: 'Press LT and RT together: the hull turns round and keeps this share of its speed.' },
    { key: 'ballPower', group: 'Ball', label: 'Power shot', min: 1, max: 2.5, step: 0.05, v: SHIPPED.ballPower, unit: 'x', tip: 'Hitting a ball during a forward roll launches it this much harder and straighter along your nose. During a back roll it goes over your head, behind you.' },
  ];
  const knobDefaults = () => { const o = { flip: true }; for (const k of KNOBS) o[k.key] = k.v; return o; };
  const LAB = { launchTime: SHIPPED.launchTime, overDrag: SHIPPED.overDrag, hardMax: SHIPPED.hardMax, flipTime: SHIPPED.flipTime, flipPress: SHIPPED.flipPress, linkKick: SHIPPED.linkKick, jukeClean: SHIPPED.jukeClean, limit: 260, start: 300 };   // lab-only: a launch's release time, the bleed over the top speed, the absolute top, the race limit, the start line

  const MODES = { unity: 'Unity today', plain: 'Tumble, plain', tumble: 'Tumble, full' };
  // the AI: nose follow by level is the game's (aiScarabNoseFollowByIntensity); notice and misjudge are the Skim Race levels
  // (SkimRaceDifficulty.asset, D24); sigma is how badly it times a landing (lab-only: the Tumble is a design)
  const LEVELS = {
    Easy: { nose: 3.5, late: 0.5, mis: 0.099, sigma: 0.13 }, Medium: { nose: 5, late: 0.25, mis: 0.045, sigma: 0.08 }, Hard: { nose: 8, late: 0, mis: 0, sigma: 0.03 },
  };
  const ELEMENTS = ['charge', 'mass', 'space', 'time'];

  function rng(seed) { let s = (seed >>> 0) || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
  const ease = (x) => { const c = Math.cos(clamp(x, -2, 2) * Math.PI / 4) - 1; return x < 0 ? c : -c; };   // InputController
  const easeInv = (y) => Math.sign(y) * Math.acos(1 - Math.min(1, Math.abs(y))) * 2 / Math.PI;               // the stick that gives ease(2x) = y
  const fwdOf = (q) => new V(0, 0, -1).applyQuaternion(q), upOf = (q) => new V(0, 1, 0).applyQuaternion(q), rightOf = (q) => new V(1, 0, 0).applyQuaternion(q);
  function basis(n) { const s = new V().crossVectors(n, Math.abs(n.y) < 0.95 ? new V(0, 1, 0) : new V(1, 0, 0)).normalize(); return { s, u: new V().crossVectors(s, n).normalize() }; }
  function lookQuat(fwd) { const b = basis(fwd); return new Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(b.s, b.u, fwd.clone().negate())); }
  function slerpDir(a, b, t) {   // unit directions
    const d = clamp(a.dot(b), -1, 1); if (d > 0.9999 || t >= 1) return b.clone(); if (t <= 0) return a.clone();
    if (d < -0.9999) return a.clone().addScaledVector(basis(a).s, 0.02).normalize();
    const o = Math.acos(d), s = Math.sin(o); return a.clone().multiplyScalar(Math.sin((1 - t) * o) / s).addScaledVector(b, Math.sin(t * o) / s).normalize();
  }
  function mults(lv) {
    const f = (k) => clamp(lv[k] / 10, 0, 1);
    return {
      accel: Math.max(SHIP.floor, lerp(1, SHIP.accelAtTime10, f('time'))), top: SHIP.topSpeed * lerp(SHIP.topAtTime0, 1, f('time')),
      plateR: SHIP.plate.radius * lerp(1, SHIP.plate.atCharge10, f('charge')), plateCd: SHIP.plate.cooldown * lerp(1, SHIP.plate.atTime10, f('time')),
      backdraft: lv.charge >= 5, dash: lv.time >= 5, dais: lerp(1, SHIP.sw.daisAtMass10, f('mass')), sunCores: lv.mass >= 5,
      ball: Math.cbrt(lerp(1, SHIP.seed.sizeAtSpace10, f('space'))), core: lv.space >= 5,
    };
  }

  // ================= the world =================
  const CELL = 48;
  const hkey = (x, y, z) => (x + 512) * 1048576 + (y + 512) * 1024 + (z + 512);
  function addPrism(W, pos, quat, size, kind, domain) {
    const p = { pos, quat, inv: quat.clone().conjugate(), h: [size[0] / 2, size[1] / 2, size[2] / 2], kind, domain, dead: false, i: W.prisms.length };
    W.prisms.push(p); W.dirty = true;
    const r = Math.hypot(p.h[0], p.h[1], p.h[2]) + SHIP.hull;
    for (let x = Math.floor((pos.x - r) / CELL); x <= Math.floor((pos.x + r) / CELL); x++)
      for (let y = Math.floor((pos.y - r) / CELL); y <= Math.floor((pos.y + r) / CELL); y++)
        for (let z = Math.floor((pos.z - r) / CELL); z <= Math.floor((pos.z + r) / CELL); z++) { const k = hkey(x, y, z), a = W.grid.get(k); if (a) a.push(p); else W.grid.set(k, [p]); }
    return p;
  }
  const HUES = ['blue', 'jade', 'ruby', 'gold'];   // the export's domain index
  function killPrism(W, p) { if (p.dead) return; p.dead = true; W.dirty = true; W.killed.push(p); }
  const cellAt = (W, v) => W.grid.get(hkey(Math.floor(v.x / CELL), Math.floor(v.y / CELL), Math.floor(v.z / CELL)));

  const makeMind = (level, seed, brain) => ({ L: LEVELS[level], rng: rng(seed), seen: -1, seenAt: 0, off: null, pressAt: 0, rollN: -1, corner: false, aim: new V(), think: 'ring', brain: Object.assign({ tap: true, brake: true }, brain) });
  /* the AI holds a hull nobody is flying (D31), and hands it back with every button let go */
  function hold(P, on, seed) { P.ai = on ? makeMind('Hard', seed || 7) : null; P.noseK = on ? LEVELS.Hard.nose : null; P.want = 0; P.rt.on = P.lt.on = true; }
  /* swap how a hull flies, in flight */
  function setMode(P, mode) { P.mode = mode; P.chain = 0; P.wind = 0; P.roll = null; P.launch = null; P.flip = null; P.spin = P.prevSpin = 0; P.want = 0; P.rev = false; }
  /* o = { scene: 'rally' | 'yard', intensity 1..4, specs: [{ ai, domain, style, lv, mode, brain }], seed, knobs } */
  function makeWorld(o) {
    const W = { o, scene: o.scene, t: 0, n: 0, rand: rng(o.seed * 7919 + 13), knobs: o.knobs || knobDefaults(), prisms: [], grid: new Map(), dirty: true, killed: [], events: [], gates: [], walls: [], balls: [], switches: [], plates: [], crystals: [], goals: [], pilots: [], over: false, limit: LAB.limit, score: 0 };
    let start, dir;
    if (o.scene === 'rally') {
      const data = root.ScarabRallyCourses.courses[o.intensity], C = data[(o.course || 0) % data.length];
      W.laps = C.laps; W.perLap = C.rings.length;
      for (let lap = 0; lap < C.laps; lap++) C.rings.forEach((g, i) => W.gates.push({ c: new V(g[0], g[1], g[2]), n: new V(g[3], g[4], g[5]).normalize(), r: g[6], ring: i, lap }));
      W.walls = C.walls.map((w) => ({ c: new V(w[0], w[1], w[2]), axis: new V(w[3], w[4], w[5]), up: new V(w[6], w[7], w[8]), side: new V(w[9], w[10], w[11]), overlap: w[12], outer: w[13], half: w[14] }));
      for (let i = 0, p = C.prisms, n = root.ScarabRallyCourses.stride; i < p.length; i += n) addPrism(W, new V(p[i], p[i + 1], p[i + 2]), new Q(p[i + 3], p[i + 4], p[i + 5], p[i + 6]).normalize(), [p[i + 7], p[i + 8], p[i + 9]], p[i + 10], HUES[p[i + 11] % 10]).painted = p[i + 11] >= 10;
      dir = W.gates[0].n.clone(); start = W.gates[0].c.clone().addScaledVector(dir, -LAB.start);
    } else buildYard(W), dir = new V(0, 0, -1), start = new V(0, 0, 260);
    const b = basis(dir), q0 = lookQuat(dir);
    o.specs.forEach((sp, i) => {
      const lv = Object.assign({ charge: 0, mass: 0, space: 0, time: 0 }, sp.lv), L = sp.ai ? LEVELS[sp.ai] : null, off = (i - (o.specs.length - 1) / 2) * 26;
      W.pilots.push({
        i, spec: sp, mode: sp.mode || 'tumble', domain: sp.domain, style: sp.style, lv, m: mults(lv), debuffed: 0, debuffUntil: -1, dangerCd: 0,
        pos: start.clone().addScaledVector(b.s, off), prev: new V(), nav: q0.clone(), quat: q0.clone(), prevQ: q0.clone(), prevSpin: 0, stick: { x: 0, y: 0 }, vel: new V(), speed: 0, course: dir.clone(), rev: false, trig: 0,
        mods: [], juke: null, jukeArmed: true, plateAt: 0, dashAt: 0, lastTap: -9, charge: 1, aWas: false, liveSwitch: null,
        rt: { on: false, at: -9 }, lt: { on: false, at: -9 },
        roll: null, spin: 0, landT: -9, cleanUntil: -9, chain: 0, held: 0, wind: 0, launch: null, flip: null, lastTouch: 0, want: 0,
        gate: 0, finishT: null, passT: 0, splits: [], hits: 0, danger: 0, jukes: 0, rolls: 0, cleans: 0, scuffs: 0, launches: 0, flips: 0, goals: 0, top: 0, dist: 0, best: 0,
        ai: L ? makeMind(sp.ai, o.seed * 131 + i * 17 + 5, sp.brain) : null, noseK: sp.nose || (L ? L.nose : null),
      });
    });
    for (const P of W.pilots) P.prev.copy(P.pos);
    return W;
  }
  function buildYard(W) {   // the Ball yard: lab-only free practice for the ball, the plate, the switch and the rolls
    const r = W.rand; W.radius = 460; W.nucleus = 60; W.limit = Infinity; W.seedAt = 2;
    for (const [x, y, z] of [[-330, 40, -120], [330, -40, -120], [0, 150, -340]]) { const c = new V(x, y, z); W.goals.push({ c, n: c.clone().normalize(), r: 46, hits: 0 }); }
    for (let k = 0; k < 6; k++) {
      const a = k / 6 * TAU + 0.4, c = new V(Math.cos(a) * 250, (k % 2 ? 90 : -90), Math.sin(a) * 250), q = lookQuat(c.clone().normalize());
      for (let i = -3; i <= 3; i++) for (let j = -2; j <= 2; j++) addPrism(W, c.clone().add(new V(i * 13, j * 13, 0).applyQuaternion(q)), q.clone(), [11, 11, 7], 0, null);
    }
    for (let k = 0; k < 5; k++) addBall(W, new V((r() - 0.5) * 360, (r() - 0.5) * 160, (r() - 0.5) * 260 + 20), 12, null);
    for (let k = 0; k < 4; k++) W.crystals.push({ pos: new V((r() - 0.5) * 560, (r() - 0.5) * 300, (r() - 0.5) * 560), alive: true, at: 0 });
  }
  function addBall(W, pos, r, owner) { const b = { pos, home: pos.clone(), prev: pos.clone(), vel: new V(), r, owner, stuck: false, cd: 0, spin: new V(), dead: false }; W.balls.push(b); return b; }
  function tell(W, P, kind, text) { W.events.push({ i: P.i, kind, text, t: W.t, chain: P.chain }); }

  // ================= one pilot, one step =================
  const AX = new V(1, 0, 0), AY = new V(0, 1, 0), AZ = new V(0, 0, 1), dq = new Q();
  function edge(W, b, x) { if (!b.on && x > 0.35) { b.on = true; b.at = W.t; return true; } if (b.on && x < 0.15) b.on = false; return false; }

  const windowOf = (W, P) => { const K = W.knobs, k = lerp(1, K.tighten, K.links ? P.chain / K.links : 0); return { early: K.early * k, late: K.late * k }; };
  function startRoll(W, P, dir, clean, depth, auto) {
    const K = W.knobs, full = P.mode === 'tumble';
    P.rolls++;
    if (full && dir > 0) {
      if (clean) { P.held = 0; P.cleans++; if (P.chain < K.links) P.chain++; P.best = Math.max(P.best, P.chain); tell(W, P, 'link', P.chain >= K.links ? 'Clean landing: full chain' : 'Clean landing: ' + P.chain + ' link' + (P.chain > 1 ? 's' : '')); }
      else if (auto && ++P.held >= K.heldRolls) { P.held = 0; if (P.chain) { P.chain--; tell(W, P, 'fade', 'Holding: a link faded'); } }
      if (P.wind > 8) {
        const w = P.wind; P.launch = { left: w, rate: w / LAB.launchTime }; P.launches++; P.wind = 0;
        if (P.m.dash && w > K.windCap * 0.85 && W.t >= P.dashAt) { P.dashAt = W.t + SHIP.dash.cooldown; P.mods.push({ dir: fwdOf(P.quat), v: SHIP.dash.speed, dur: SHIP.dash.seconds, t: 0, dash: true }); tell(W, P, 'dash', 'Full wind: Snap Dash'); }
        else tell(W, P, 'launch', 'Launch: +' + Math.round(w) + ' u/s');
      }
    }
    // the hull keeps the angle it has and rolls on to the next whole turn, never less than two thirds of one
    let to = dir > 0 ? Math.floor(P.spin / TAU + 1e-6) * TAU - (Math.abs(P.spin / TAU - Math.round(P.spin / TAU)) < 1e-3 ? TAU : 0) : Math.ceil(P.spin / TAU - 1e-6) * TAU + (Math.abs(P.spin / TAU - Math.round(P.spin / TAU)) < 1e-3 ? TAU : 0);
    if (Math.abs(to - P.spin) < TAU * 0.66) to -= dir * TAU;
    P.roll = { dir, p: 0, depth, clean: !!clean, from: P.spin, to, next: null, opened: false };
    tell(W, P, dir > 0 ? 'roll' : 'back', '');
  }
  function press(W, P, dir, depth) {
    const K = W.knobs, full = P.mode === 'tumble', R = P.roll, win = windowOf(W, P);
    if (P.flip) return;   // a half roll finishes first: a trigger still held then rolls on
    if (full && K.flip && Math.abs(P.rt.at - P.lt.at) < LAB.flipPress && P.rt.on && P.lt.on) {   // both triggers together
      P.flip = { s: 0, v0: P.vel.clone() }; P.roll = null; P.spin = Math.round(P.spin / TAU) * TAU; P.launch = null; P.flips++; P.wind = 0; tell(W, P, 'flip', 'Half roll: turned round'); return;
    }
    if (!R) { startRoll(W, P, dir, full && (W.t - P.landT <= win.late || W.t < P.cleanUntil), depth); return; }
    const left = (1 - R.p) * K.rollTime;
    if (R.dir !== dir) { startRoll(W, P, dir, full && left <= win.early, depth); return; }   // changing direction never waits: brake, aim, launch
    if (!full) { R.next = { dir, clean: false, depth }; return; }
    if (left <= win.early || W.t < P.cleanUntil) { R.next = { dir, clean: true, depth }; return; }
    if (R.p < 0.12) return;   // the same press
    P.scuffs++; if (dir > 0 && P.chain) { P.chain--; tell(W, P, 'scuff', 'Too early: a link lost'); } else tell(W, P, 'scuff', 'Too early'); R.next = { dir, clean: false, depth };
  }

  function stepPilot(W, P, inp, dt) {
    const K = W.knobs, tumbling = P.mode !== 'unity', full = P.mode === 'tumble';
    P.prev.copy(P.pos); P.prevQ.copy(P.quat); P.prevSpin = P.spin; P.stick.x = inp.L.x; P.stick.y = inp.L.y;
    if (P.debuffed && W.t >= P.debuffUntil) { P.debuffed = 0; P.m = mults(P.lv); }
    const rt = P.flip ? 0 : clamp(inp.rt || 0, 0, 1), lt = P.flip ? 0 : clamp(inp.lt || 0, 0, 1);
    const rtE = edge(W, P.rt, inp.rt || 0), ltE = edge(W, P.lt, inp.lt || 0);
    let nose = fwdOf(P.quat);

    // ---- the triggers ----
    let thrust = 0, brake = 0, trig = 0, drag = 0, top = P.m.top;
    if (!tumbling) {
      thrust = rt * SHIP.accel * P.m.accel; trig = lt * 2;
      if (rt <= SHIP.deadzone) drag = SHIP.coastDrag;
      if (rtE) { if (P.m.dash && W.t - P.lastTap < SHIP.dash.tap && W.t >= P.dashAt) { P.dashAt = W.t + SHIP.dash.cooldown; P.lastTap = -9; P.mods.push({ dir: P.course.clone(), v: SHIP.dash.speed, dur: SHIP.dash.seconds, t: 0, dash: true }); tell(W, P, 'dash', 'Snap Dash'); } else P.lastTap = W.t; }
    } else {
      if (rtE) { P.want = 1; press(W, P, 1, Math.max(rt, 0.35)); }
      if (ltE) { P.want = -1; press(W, P, -1, Math.max(lt, 0.35)); }
      if (P.want > 0 && !P.rt.on) P.want = P.lt.on ? -1 : 0;
      if (P.want < 0 && !P.lt.on) P.want = P.rt.on ? 1 : 0;
      if (!P.roll && P.want && !P.flip && W.t > P.landT + 1e-6) startRoll(W, P, P.want, false, P.want > 0 ? rt : lt, true);
      let R = P.roll;
      if (R) {
        R.depth = Math.max(R.depth, R.dir > 0 ? rt : lt);
        const pulse = Math.PI / 2 * Math.sin(Math.PI * Math.min(1, R.p));   // the push swells and fades with the turn; its mean is 1
        if (R.dir > 0) thrust = K.push / K.rollTime * P.m.accel * R.depth * pulse * (R.clean ? LAB.linkKick : 1);
        else brake = K.brake / K.rollTime * R.depth * pulse;
        R.p += dt / K.rollTime;
        const q = clamp(R.p, 0, 1), sm = q * q * (3 - 2 * q); P.spin = lerp(R.from, R.to, lerp(q, sm, 0.35));
        if (!R.opened && (1 - R.p) * K.rollTime <= windowOf(W, P).early) { R.opened = true; if (full) tell(W, P, 'open', ''); }
        if (R.p >= 1) {
          P.spin = P.prevSpin = 0; P.landT = W.t; P.roll = null;
          if (R.next && !P.flip) startRoll(W, P, R.next.dir, R.next.clean, R.next.depth);
          else if (P.want && !P.flip) startRoll(W, P, P.want, false, P.want > 0 ? rt : lt, true);
        }
      } else drag = full ? K.glide : SHIP.coastDrag;
      if (full) {
        trig = lt * 2;   // the shipped drift rides inside the back roll
        if (!P.roll && P.chain && W.t - Math.max(P.landT, P.cleanUntil) > K.chainHold && !P.flip) { P.chain = 0; tell(W, P, 'lost', 'Chain lost'); }
        if (!(P.roll && P.roll.dir < 0) && P.wind > 0) P.wind = Math.max(0, P.wind - K.windCap / K.windFade * dt);
        top *= 1 + K.linkGain * P.chain;
      }
    }
    P.trig = trig;

    // ---- the left stick turns, the nose follows ----
    const deep = clamp(trig - 1, 0, 1), shallow = clamp(trig, 0, 1), D = SHIP.drift;
    const turnMul = trig <= 1 ? lerp(D.mul[0], D.mul[1], shallow) : lerp(D.mul[1], D.mul[2], deep);
    const grip = trig <= 1 ? lerp(D.grip[0], D.grip[1], shallow) : lerp(D.grip[1], D.grip[2], deep);
    const ex = ease(2 * inp.L.x), ey = ease(2 * inp.L.y), rate = (SHIP.turn + SHIP.turnBySpeed * P.speed) * turnMul * DEG * dt;
    if (P.flip) {
      const f = P.flip, s0 = f.s; f.s += dt / LAB.flipTime; if (f.s > 1 - 1e-6) f.s = 1; const e = (s) => s * s * (3 - 2 * s), da = Math.PI * (e(f.s) - e(s0));
      dq.setFromAxisAngle(AY, da); P.nav.multiply(dq); P.quat.multiply(dq); P.vel.copy(f.v0).multiplyScalar(1 - (1 + K.flipKeep) * e(f.s)); P.rev = false;
      if (f.s >= 1) { P.flip = null; P.landT = W.t; nose = fwdOf(P.quat); P.vel.copy(nose).multiplyScalar(f.v0.length() * K.flipKeep); }
    } else {
      if (!(P.juke && P.juke.commit)) { dq.setFromAxisAngle(AZ, -ex * (SHIP.bank + SHIP.turnBySpeed * P.speed) * DEG * dt); P.nav.multiply(dq); }
      dq.setFromAxisAngle(AY, -ex * rate); P.nav.multiply(dq); dq.setFromAxisAngle(AX, ey * rate); P.nav.multiply(dq); P.nav.normalize();
      let k = P.noseK != null ? P.noseK : inp.nose || SHIP.noseFollowPad;
      if (full && P.roll && P.roll.dir < 0) k = Math.max(k, lerp(k, K.backNose, lt));
      P.quat.slerp(P.nav, 1 - Math.exp(-k * dt)).normalize();
      nose = fwdOf(P.quat);

      // ---- the course: how much of the velocity the nose takes ----
      let v = P.vel.length();
      const heading = P.rev ? nose.clone().negate() : nose;
      if (v > 1e-3) {
        const conv = trig > 0 ? lerp(1, 1 - Math.exp(-grip * dt), clamp(trig, 0, 1)) : 1;   // the shipped drift, at 60 frames a second
        P.vel.copy(slerpDir(P.vel.clone().divideScalar(v), heading, trig > 0 && trig < 1 ? 1 - Math.pow(1 - conv, dt * 60) : conv)).multiplyScalar(v);
      }
      const v0 = v;
      if (P.launch) { const d = Math.min(P.launch.left, P.launch.rate * dt); P.vel.addScaledVector(nose, d); P.launch.left -= d; if (P.launch.left <= 0) P.launch = null; }
      if (thrust) P.vel.addScaledVector(nose, thrust * dt);
      if (P.rev && P.vel.dot(nose) > 0) P.rev = false;
      v = P.vel.length();
      if (brake) {
        if (!P.rev) {
          const cut = Math.min(v, brake * dt); if (full) P.wind = Math.min(K.windCap, P.wind + cut * K.store);
          v -= cut; if (v <= 0.5) { P.rev = K.reverse > 0; v = 0; } P.vel.setLength(v);
          if (v === 0) P.vel.set(0, 0, 0);
        } else { v = Math.min(K.reverse, v + brake * dt); P.vel.copy(nose).multiplyScalar(-v); }
      } else if (drag && v > 0) { v = Math.max(0, v - drag * dt); P.vel.setLength(v); if (v === 0) { P.vel.set(0, 0, 0); P.rev = false; } }
      const lim = P.rev ? Math.max(K.reverse, 1) : tumbling ? Math.max(top, Math.min(Math.max(v0, P.launch || thrust ? 0 : v0) , LAB.hardMax)) : top;
      if (P.launch && !P.rev) { if (v > LAB.hardMax) P.vel.setLength(LAB.hardMax); }
      else if (v > lim) P.vel.setLength(lim);
      v = P.vel.length(); if (tumbling && !P.launch && v > top && !P.rev) P.vel.setLength(Math.max(top, v - LAB.overDrag * dt));
    }
    P.speed = P.vel.length(); if (P.speed > 1) P.course.copy(P.vel).divideScalar(P.speed); else P.course.copy(nose);
    P.top = Math.max(P.top, P.speed);

    stepJuke(W, P, inp, dt);
    // ---- displacement: the juke, the Snap Dash (cosine envelope 1.5x -> 0.5x, mean 1) ----
    const shift = new V(); let cap = SHIP.shiftCap;
    for (const m of P.mods) { m.t += dt; shift.addScaledVector(m.dir, m.v * (Math.cos(Math.min(1, m.t / m.dur) * Math.PI) / 2 + 1) * (m.scale == null ? 1 : m.scale)); if (m.dash) cap = SHIP.dash.speed; }
    P.mods = P.mods.filter((m) => m.t < m.dur); if (shift.length() > cap) shift.setLength(cap);
    P.shift = shift; P.pos.addScaledVector(P.vel, dt).addScaledVector(shift, dt); P.dist += P.pos.distanceTo(P.prev);
    if (P.finishT != null) return;

    // ---- the switch (A): one ring 150 u ahead; a hull through it raises a dais ----
    P.charge = Math.min(1, P.charge + dt / SHIP.sw.recharge);
    if (inp.a && !P.aWas && P.charge >= 1 && !P.liveSwitch) { const s = { c: P.pos.clone().addScaledVector(nose, SHIP.sw.ahead), n: nose.clone(), r: SHIP.sw.radius, owner: P.i, dead: false }; W.switches.push(s); P.liveSwitch = s; P.charge = 0; tell(W, P, 'switch', 'Switch placed: fly through it'); }
    P.aWas = !!inp.a;
    for (const s of W.switches) if (!s.dead && crosses(P.prev, P.pos, s, true)) { s.dead = true; const O = W.pilots[s.owner]; O.liveSwitch = null; O.charge = 1; raiseDais(W, s, O); tell(W, P, 'dais', 'Switch threaded: a dais rises'); }

    // ---- prisms: a hull breaks one and keeps its speed; a danger prism debuffs ----
    const near = cellAt(W, P.pos);
    if (near) for (const p of near) {
      if (p.dead) continue; const l = P.pos.clone().sub(p.pos).applyQuaternion(p.inv), h = SHIP.hull * 0.85;
      if (Math.abs(l.x) > p.h[0] + h || Math.abs(l.y) > p.h[1] + h || Math.abs(l.z) > p.h[2] + h) continue;
      if (p.domain && p.domain === P.domain) continue;
      killPrism(W, p); P.hits++; tell(W, P, 'break', '');
      if (p.kind === 1 && W.t >= P.dangerCd) { P.danger++; P.dangerCd = W.t + SHIP.danger.cooldown; debuff(W, P, SHIP.danger.levels, SHIP.danger.seconds); if (full && P.chain) { P.chain = 0; tell(W, P, 'lost', 'Danger prism: chain lost'); } else tell(W, P, 'danger', 'Danger prism: elements down'); }
    }
    // ---- the ring ----
    if (W.scene === 'rally') {
      const g = W.gates[P.gate];
      if (g && crosses(P.prev, P.pos, g, false)) {
        P.gate++; P.passT = W.t; P.splits.push(+W.t.toFixed(2)); tell(W, P, 'ring', '');
        if (P.gate >= W.gates.length) { P.finishT = W.t; tell(W, P, 'finish', 'Finished in ' + W.t.toFixed(1) + ' s'); }
      }
    } else if (P.pos.length() > W.radius) { const n = P.pos.clone().normalize(); P.pos.addScaledVector(n, (W.radius - P.pos.length()) * Math.min(1, dt * 6)); }
  }
  function crosses(a, b, g, both) {
    const d0 = a.clone().sub(g.c).dot(g.n), d1 = b.clone().sub(g.c).dot(g.n);
    if (!(d0 < 0 && d1 >= 0) && !(both && d0 >= 0 && d1 < 0)) return false;
    return a.clone().lerp(b, d0 / (d0 - d1)).distanceTo(g.c) <= g.r;
  }
  function debuff(W, P, levels, seconds) { P.debuffed = levels; P.debuffUntil = W.t + seconds; const lv = {}; for (const e of ELEMENTS) lv[e] = Math.max(0, P.lv[e] - levels); P.m = mults(lv); }

  // ---- the right stick: one push is one juke; to the rim commits it, spins the hull and throws the plate ----
  function stepJuke(W, P, inp, dt) {
    const J = SHIP.juke, x = inp.R.x, y = inp.R.y, mag = Math.min(1, Math.hypot(x, y));
    if (P.juke) { P.juke.t += dt; if (P.juke.t >= J.seconds) P.juke = null; }
    if (mag < J.release) { P.jukeArmed = true; P.gesture = null; return; }
    const dirOf = () => { const d = rightOf(P.quat).multiplyScalar(x).addScaledVector(upOf(P.quat), y); d.addScaledVector(P.course, -d.dot(P.course)); return d.lengthSq() > 1e-6 ? d.normalize() : rightOf(P.quat); };
    const go = (s) => { const m = { dir: dirOf(), v: J.speed, dur: J.seconds, t: 0, scale: s }; P.mods.push(m); P.juke = { t: 0, x: x / mag, y: y / mag, s, commit: s >= 1 }; P.gesture = { m, s }; };
    if (P.jukeArmed && mag >= J.engage) { P.jukeArmed = false; go(mag >= J.commit ? 1 : mag); if (mag >= J.commit) commit(W, P); return; }
    const G = P.gesture; if (!G || G.s >= 1) return;
    if (mag >= J.commit) { G.m.t = G.m.dur; go(1); commit(W, P); }
    else if (mag > G.s) { G.s = G.m.scale = mag; if (P.juke) P.juke.s = mag; }
  }
  function commit(W, P) {
    P.jukes++; tell(W, P, 'juke', '');
    if (P.mode === 'tumble') P.cleanUntil = W.t + LAB.jukeClean;   // a dash is a landing: the next tap links
    if (W.t < P.plateAt) return;
    P.plateAt = W.t + P.m.plateCd;
    const n = P.mods[P.mods.length - 1].dir.clone(), R = P.m.plateR, L = R * SHIP.plate.length, back = P.m.backdraft ? -L : -SHIP.hull;
    W.plates.push({ c: P.pos.clone(), n, r: R, len: L, t: W.t, domain: P.domain, back: P.m.backdraft }); if (W.plates.length > 6) W.plates.shift();
    const inside = (p, extra) => { const d = p.clone().sub(P.pos), a = d.dot(n); return a >= back - extra && a <= L + extra && d.addScaledVector(n, -a).length() <= R + extra; };
    let got = 0; for (const p of W.prisms) if (!p.dead && inside(p.pos, 0)) { killPrism(W, p); got++; }
    for (const b of W.balls) if (!b.dead && inside(b.pos, b.r)) { b.stuck = false; b.vel.addScaledVector(n, SHIP.plate.kick); b.owner = P.domain; capBall(b); }
    for (const X of W.pilots) if (X !== P && X.domain !== P.domain && inside(X.pos, SHIP.hull)) { debuff(W, X, SHIP.plate.debuff, SHIP.plate.debuffSeconds); X.chain = 0; tell(W, X, 'lost', 'Shoved: elements down'); }
    tell(W, P, 'plate', got ? 'Shove: ' + got + ' prisms' : 'Shove');
  }
  function raiseDais(W, s, P) {   // simplified: the shipped rosette's five wing pairs as a dished disc of prisms
    const q = lookQuat(s.n), k = P.m.dais, R = s.r * k * 1.6;
    for (let w = 0; w < 10; w++) for (let j = 1; j <= 6; j++) { const a = w / 10 * TAU + j * 0.06, r = R * (0.28 + 0.12 * j), p = new V(Math.cos(a) * r, Math.sin(a) * r, -0.10 * r * j / 3); addPrism(W, p.applyQuaternion(q).add(s.c), q.clone().multiply(new Q().setFromAxisAngle(AZ, a)), [r * 0.13 + 2, r * 0.3, 1.6], P.m.sunCores && j === 1 ? 2 : 0, P.domain); }
  }

  // ================= balls =================
  const capBall = (b) => { if (b.vel.length() > SHIP.ball.max) b.vel.setLength(SHIP.ball.max); };
  function strike(W, P, b) {
    const B = SHIP.ball, K = W.knobs, sv = P.vel.clone().add(P.shift || new V()), sp = sv.length(), n = b.pos.clone().sub(P.pos); if (n.lengthSq() < 1e-6) n.copy(P.course); n.normalize();
    b.cd = W.t + B.cooldown; b.stuck = false; b.owner = P.domain;
    const nose = fwdOf(P.quat), R = P.mode === 'tumble' ? P.roll : null;
    if (R && R.dir < 0) {   // over the head: the back roll scoops the ball up and behind
      b.vel.copy(nose).multiplyScalar(-0.8).addScaledVector(upOf(P.quat), 0.6).normalize().multiplyScalar(Math.max(120, sp * B.boost * 0.8) * K.ballPower); b.pos.copy(P.pos).addScaledVector(upOf(P.quat), b.r + SHIP.hull + 2); tell(W, P, 'kick', 'Overhead kick');
    } else {
      const rel = b.vel.clone().sub(sv), ap = rel.dot(n); b.vel.copy(rel.addScaledVector(n, -(1 + B.bounce) * Math.min(0, ap))).add(sv);
      if (sp > B.minHit) { const aim = slerpDir(n, sv.clone().divideScalar(sp), R ? 0.85 : B.bias); b.vel.addScaledVector(aim, sp * (B.boost - 1) * (R ? K.ballPower : 1)); if (R) { const v = b.vel.length(); b.vel.copy(slerpDir(b.vel.clone().normalize(), nose, 0.6)).multiplyScalar(v); } }
      tell(W, P, 'kick', R ? 'Power shot' : '');
    }
    capBall(b); b.spin.set(b.vel.y, b.vel.z, b.vel.x).multiplyScalar(0.02);
  }
  function stepBalls(W, dt) {
    for (const b of W.balls) {
      if (b.dead) continue;
      for (const P of W.pilots) if (W.t >= b.cd && P.pos.distanceTo(b.pos) < b.r + SHIP.hull) { if (b.stuck || P.vel.clone().add(P.shift || new V()).sub(b.vel).dot(b.pos.clone().sub(P.pos)) > 0) strike(W, P, b); }
      if (b.stuck) continue;
      b.prev.copy(b.pos); b.vel.multiplyScalar(Math.exp(-SHIP.ball.drag * dt)); b.pos.addScaledVector(b.vel, dt);
      const d = b.pos.length(); if (W.radius && d > W.radius - b.r) { const n = b.pos.clone().divideScalar(d), a = b.vel.dot(n); if (a > 0) b.vel.addScaledVector(n, -(1 + SHIP.ball.wall) * a); b.pos.setLength(W.radius - b.r); }
      if (W.nucleus && d < W.nucleus + b.r) { const n = b.pos.clone().normalize(), a = b.vel.dot(n); if (a < 0) b.vel.addScaledVector(n, -(1 + SHIP.ball.wall) * a); b.pos.setLength(W.nucleus + b.r); }
      const near = cellAt(W, b.pos); if (near) for (const p of near) if (!p.dead && p.pos.distanceTo(b.pos) < b.r + 6) killPrism(W, p);
      for (const g of W.goals) if (crosses(b.prev, b.pos, g, true)) {
        g.hits++; const P = W.pilots.find((x) => x.domain === b.owner); if (P) { P.goals++; tell(W, P, 'goal', 'Ball through the ring: ' + P.goals); }
        const r = W.rand; b.pos.set((r() - 0.5) * 300, (r() - 0.5) * 140, (r() - 0.5) * 220 + 30); b.vel.set(0, 0, 0); b.owner = null; break;
      }
    }
    if (W.scene !== 'yard') return;
    if (W.t >= W.seedAt) {   // Nucleus Seeding: a ball studs the nucleus every 14 s, three a domain at most
      W.seedAt = W.t + SHIP.seed.every;
      for (const P of W.pilots) { if (W.balls.filter((b) => b.stuck && b.owner === P.domain).length >= SHIP.seed.max) continue; const r = W.rand, d = new V(r() - 0.5, r() - 0.5, r() - 0.5).normalize(), rad = 9 * P.m.ball, b = addBall(W, d.multiplyScalar(W.nucleus + rad), rad, P.domain); b.stuck = true; }
      W.balls = W.balls.filter((b, i) => b.stuck || i >= W.balls.length - 24);
    }
    for (const c of W.crystals) {
      if (!c.alive) { if (W.t >= c.at) { const r = W.rand; c.pos.set((r() - 0.5) * 560, (r() - 0.5) * 300, (r() - 0.5) * 560); c.alive = true; } continue; }
      for (const P of W.pilots) if (c.alive && P.pos.distanceTo(c.pos) < 22) { c.alive = false; c.at = W.t + 8; const rad = 15 * P.m.ball, b = addBall(W, P.pos.clone().addScaledVector(P.course, rad + SHIP.hull + 14), rad, P.domain); b.vel.copy(P.vel).multiplyScalar(1.15); b.cd = W.t + 0.4; tell(W, P, 'forge', 'Crystal forged into a ball'); }
    }
  }

  function stepWorld(W, inputs) {
    W.t = ++W.n * STEP;
    W.pilots.forEach((P, i) => stepPilot(W, P, inputs[i], STEP));
    if (W.balls.length || W.scene === 'yard') stepBalls(W, STEP);
    if (W.switches.length > 8) W.switches = W.switches.filter((s) => !s.dead);
    if (W.scene === 'rally' && (W.pilots.every((P) => P.finishT != null) || W.t >= W.limit)) W.over = true;
  }

  // ================= the AI: it writes the same sticks and triggers a pad does =================
  const gauss = (r) => (r() + r() + r() + r() - 2) * 1.73;   // four rolls: a spread of 1
  function aimAt(W, P, A) {
    if (W.scene === 'yard') {   // get behind the nearest loose ball, on the line to the nearest ring, and hit it
      let ball = null, bd = 1e9; for (const b of W.balls) if (!b.dead) { const d = b.pos.distanceTo(P.pos); if (d < bd) { bd = d; ball = b; } }
      if (!ball) return new V(); let goal = W.goals[0]; for (const g of W.goals) if (g.c.distanceTo(ball.pos) < goal.c.distanceTo(ball.pos)) goal = g;
      const line = goal.c.clone().sub(ball.pos).normalize(), to = ball.pos.clone().sub(P.pos).normalize(); A.think = 'work';
      return to.dot(line) > 0.8 ? ball.pos.clone() : ball.pos.clone().addScaledVector(line, -Math.min(140, bd * 0.8));
    }
    const g = W.gates[Math.min(P.gate, W.gates.length - 1)], nx = W.gates[Math.min(P.gate + 1, W.gates.length - 1)];
    if (P.finishT != null) return g.c.clone().addScaledVector(g.n, 2000);
    if (A.seen !== P.gate) { A.seen = P.gate; A.misses = 0; A.missed = false; A.seenAt = W.t + (P.gate ? A.L.late * (0.5 + A.rng()) : 0); const b = basis(g.n), a = A.rng() * TAU; A.off = A.rng() < A.L.mis ? b.s.multiplyScalar(Math.cos(a)).addScaledVector(b.u, Math.sin(a)).multiplyScalar(g.r * 1.35) : null; }
    if (W.t < A.seenAt && P.gate) { const o = W.gates[P.gate - 1]; A.think = 'late'; return o.c.clone().addScaledVector(o.n, 400); }
    A.think = A.off ? 'wrong' : 'ring';
    const c = g.c.clone(); if (A.off) c.add(A.off);
    const rel = P.pos.clone().sub(c), along = rel.dot(g.n), side = rel.clone().addScaledVector(g.n, -along), lat = side.length();
    if (along > -8) {   // past it without threading it: swing round to the front
      A.off = null; if (!A.missed) { A.missed = true; A.misses = (A.misses || 0) + 1; } if (lat < 1) side.copy(basis(g.n).s); side.normalize();
      return g.c.clone().addScaledVector(g.n, -230 - 90 * Math.min(3, A.misses - 1)).addScaledVector(side, clamp(190 - along * 0.2, 60, 190));
    }
    if (rel.length() > 200) A.missed = false;
    const lean = nx.c.clone().sub(g.c); lean.addScaledVector(g.n, -lean.dot(g.n)); if (lean.lengthSq() > 1) lean.normalize().multiplyScalar(g.r * 0.3); c.add(lean);   // leave on the side the next ring is on
    const d = rel.length(), back = clamp((d - 90) / 260, 0, 1) * Math.min(0.5 * d, 220);
    if (lat < g.r * 0.6 && -along < 260) return c.addScaledVector(g.n, 40);
    return c.addScaledVector(g.n, -back);
  }
  const toStick = (P, d) => { const x = d.dot(rightOf(P.quat)), y = d.dot(upOf(P.quat)), k = Math.hypot(x, y) || 1; return { x: x / k, y: y / k }; };
  /* ScarabRallyRoad.DodgeShove: a live wall that this hull meets 0.3 to 0.9 s from now, with an 8 u margin; the way clear of it */
  function dodgeWall(W, P) {
    for (const w of W.walls) {
      const cl = P.vel.dot(w.axis); if (cl < 1) continue;
      const t = w.c.clone().sub(P.pos).dot(w.axis) / cl; if (t < 0.3 || t > 0.9) continue;
      const off = P.pos.clone().addScaledVector(P.vel, t).sub(w.c), across = off.dot(w.side);
      if (Math.abs(off.dot(w.up)) < w.half + 8 && across > -w.overlap - 8 && across < w.outer + 8) return w.side.clone().negate();
    }
    return null;
  }
  function aiInput(W, P) {
    const A = P.ai, K = W.knobs, out = { L: { x: 0, y: 0 }, R: { x: 0, y: 0 }, lt: 0, rt: 0, a: false };
    if (W.n % 2 === 0 || !A.last) {   // decides 60 times a second
      A.aim.copy(aimAt(W, P, A));
      const to = A.aim.clone().sub(P.pos), dist = to.length(); to.normalize(); const l = to.clone().applyQuaternion(P.nav.clone().conjugate());
      let yaw = Math.atan2(l.x, -l.z), pit = Math.atan2(l.y, Math.hypot(l.x, l.z)); if (l.z > 0 && Math.abs(l.y) > Math.abs(l.x)) { yaw = 0; pit = Math.sign(l.y) * (Math.PI - Math.abs(pit)); }
      const rate = (SHIP.turn + SHIP.turnBySpeed * P.speed) * DEG, cmd = (e) => easeInv(clamp(e * 7 / rate, -1, 1));
      A.L0 = { x: cmd(yaw), y: cmd(pit) };
      const m = Math.hypot(A.L0.x, A.L0.y); if (m > 1) { A.L0.x /= m; A.L0.y /= m; }
      const ang = Math.acos(clamp(fwdOf(P.quat).dot(to), -1, 1)) / DEG;
      if (A.brain.brake) { if (!A.corner && ang > (P.mode === 'unity' ? 40 : 60) && P.speed > 110) A.corner = true; if (A.corner && (ang < (P.mode === 'unity' ? 12 : 26) || (P.mode !== 'unity' && P.speed < 70))) A.corner = false; }
      A.last = true; A.dist = dist;
    }
    out.L = A.L0;
    if (A.misses > 2) { out.rt = P.speed < 120 ? 1 : 0; A.corner = false; A.pressAt = 0; }   // three misses on one ring: slow down and thread it, as a person would, in every flight mode
    else if (P.mode === 'unity') { out.rt = 1; out.lt = A.corner ? 1 : 0; }
    else if (P.mode === 'plain') { out.lt = A.corner ? 1 : 0; out.rt = A.corner ? 0 : 1; }
    else if (A.corner) { out.lt = 1; A.pressAt = 0; }
    else if (!A.brain.tap || !K.links || A.misses > 1) out.rt = 1;   // after two misses it only holds: slower, tighter
    else {   // tap in the landing window, as well as this level can time it
      const R = P.roll;
      if (!R || R.dir < 0) out.rt = P.rt.on && !R ? 0 : 1;
      else {
        if (A.rollN !== P.rolls) { A.rollN = P.rolls; A.pressAt = W.t + (1 - R.p) * K.rollTime + (windowOf(W, P).late - windowOf(W, P).early) / 2 + gauss(A.rng) * A.L.sigma; }
        out.rt = R.p < 0.3 || W.t >= A.pressAt ? 1 : 0;
      }
    }
    // the juke the game's AI is told to press: a ring 0.6 to 1.4 s ahead that it will miss by a juke or less (ScarabRallyCourse.JukeShove)
    if (W.scene === 'rally' && P.finishT == null && W.t >= A.seenAt && !A.off) {
      if (A.push && W.t < A.push.until) out.R = A.push;
      else if (P.jukeArmed && W.t > (A.jukeAt || 0)) {
        const wall = dodgeWall(W, P);   // a juke wall first: it is nearer than the ring
        if (wall) { A.push = Object.assign(toStick(P, wall), { until: W.t + 0.12 }); A.jukeAt = W.t + 0.5; out.R = A.push; return out; }
        const g = W.gates[P.gate], cl = P.vel.dot(g.n), al = g.c.clone().sub(P.pos).dot(g.n), s = cl > 20 ? al / cl : -1;
        if (s > 0.6 && s < 1.4) { const miss = P.pos.clone().addScaledVector(P.vel, s).sub(g.c); miss.addScaledVector(g.n, -miss.dot(g.n)); const over = miss.length() - (g.r - 6); if (over > 0 && miss.length() < 40 + g.r * 0.4 + 6) { A.push = Object.assign(toStick(P, miss.normalize().negate()), { until: W.t + 0.12 }); A.jukeAt = W.t + 0.8; out.R = A.push; } }
      }
    }
    return out;
  }

  /* a whole race with no drawing: the scorecard and the tests */
  function raceHeadless(o) {
    const W = makeWorld(Object.assign({ scene: 'rally', course: 0, seed: 1 }, o));
    while (!W.over) { stepWorld(W, W.pilots.map((P) => aiInput(W, P))); W.events.length = 0; W.killed.length = 0; }
    return W.pilots.map((P) => ({ mode: P.mode, level: P.spec.ai, style: P.style, t: P.finishT, gate: P.gate, avg: P.dist / (P.finishT || W.t), top: P.top, hits: P.hits, danger: P.danger, jukes: P.jukes, rolls: P.rolls, cleans: P.cleans, scuffs: P.scuffs, launches: P.launches, best: P.best }));
  }
  root.ScarabSim = { SHIP, KNOBS, LAB, LEVELS, MODES, ELEMENTS, STEP, knobDefaults, mults, makeWorld, stepWorld, aiInput, raceHeadless, fwdOf, upOf, rightOf, lookQuat, rng, windowOf, hold, setMode };
})(typeof window !== 'undefined' ? window : globalThis);
