// The Scarab's moving parts: two wing cases, six legs, the horn, two antennae and two nozzles, each on its own springs.
//   SHIP  what Unity ships: ScarabAnimation (Scarab.prefab's numbers) on AngularSpring, ported line for line.
//   DASH  what every part does during a dash, so the flip and the roll are a creature's move and not one rigid turn (Garrett's ask,
//         through Yash, 2027-01-01). Decided here, in Unity since that day (ScarabDashPose.cs). `amount` 0 is the Scarab before it.
// Pure: no three.js, no randomness. Angles are degrees in UNITY's hull frame (x right, y up, z to the nose; pitch + = nose down,
// yaw + = nose right, roll + = right side up), so the numbers carry over to C# unchanged. The page mirrors them when it draws.
(function (root) {
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const SHIP = { elytraFlare: 40, cruiseFlare: 14, sweep: 16, horn: 34, legHang: 42, legTuck: 30, legRow: 26, tuckAt: 0.8, antenna: 16, slipFull: 25, brake: 24, paddle: 22,
    ripple: 10, scan: 18, breathe: 7, idleHz: 0.25, kick: { elytra: 320, leg: 260, antenna: 520 },
    spring: { horn: [30, 1], wing: [20, 0.95], leg: [12, 0.6], antenna: [22, 0.4], jet: [30, 0.8] } };   // jet: ScarabAnimation.jetSpring, for the dash only
  const PARTS = ['wing.L', 'wing.R', 'horn', 'antenna.L', 'antenna.R', 'leg.1.L', 'leg.2.L', 'leg.3.L', 'leg.1.R', 'leg.2.R', 'leg.3.R', 'jet.L', 'jet.R'], kindOf = (n) => n.split('.')[0];

  // AngularSpring.Step: the closed-form damped spring (zeta <= 1 here), exact at any dt
  function spring(s, target, w, z, dt) {
    if (dt <= 0) return; const x = s.p - target, v = s.v;
    if (z < 0.999) { const wz = w * z, wd = w * Math.sqrt(1 - z * z), e = Math.exp(-wz * dt), c = Math.cos(wd * dt), n = Math.sin(wd * dt); s.p = target + e * (x * (c + wz / wd * n) + v * (n / wd)); s.v = e * (v * (c - wz / wd * n) - x * (w * w / wd) * n); }
    else { const e = Math.exp(-w * dt); s.p = target + e * (x * (1 + w * dt) + v * dt); s.v = e * (v * (1 - w * dt) - x * (w * w * dt)); }
  }
  function make() { const S = { phase: 0, dash: null, dashT: 0, part: {} }; for (const n of PARTS) S.part[n] = [0, 1, 2].map(() => ({ p: 0, v: 0 })); return S; }

  // ---- the dash: three beats. GATHER (0 to 15%), TURN (to 60%), THROW OPEN and settle (from 55%). q is the dash's own clock, 0..1 ----
  const DASH = { legCurl: 100, legReach: 38, legThrow: 50, legDrag: 42, wingOpen: 38, wingLift: 34, wingSpread: 16, wingAileron: 42, hornLead: 42, antennaDrag: 60, antennaSpread: 24, nozzle: 28, stiff: { leg: 32, wing: 34 } };
  function dash(j, amount) {
    const o = {}; for (const n of PARTS) o[n] = [0, 0, 0]; if (!j || !amount) return o;
    const q = clamp(j.t / 0.5, 0, 1), l = Math.hypot(j.x, j.y) || 1, x = j.x / l, y = j.y / l, k = amount * (j.commit ? 1 : 0.5 * j.s), D = DASH;
    const roll = x * x * k, flip = y * y * k, sx = Math.sign(x), sy = Math.sign(y), w = (a, b, c, d) => smooth(a, b, q) * (1 - smooth(c, d, q)), add = (n, p, yw, r) => { o[n][0] += p; o[n][1] += yw; o[n][2] += r; };
    for (const s of ['L', 'R']) {
      const m = s === 'L' ? 1 : -1;
      // wing cases. Flip up: open early, like a beetle taking off. Flip down: stay shut through the dive, then open to brake.
      const open = (y >= 0 ? w(0.06, 0.28, 0.62, 0.9) : w(0.3, 0.52, 0.8, 1)) * flip;
      // Roll: the case on the rising side lifts first and drives the roll; the other opens to stop it.
      const drive = s === (sx > 0 ? 'L' : 'R') ? w(0.02, 0.2, 0.42, 0.62) : w(0.5, 0.68, 0.84, 1);
      // Opening lifts the tail of the case as well as splitting the seam, so it clears the legs and shows from behind.
      const wide = open + drive * roll; add('wing.' + s, D.wingLift * wide, m * D.wingSpread * wide, m * (D.wingOpen * open + D.wingAileron * drive * roll));
      for (let i = 1; i <= 3; i++) {   // leg 3 is the front pair: the front moves first and the rest follow in a wave
        const lag = (3 - i) * 0.055, curl = w(lag, 0.14 + lag, 0.48 + lag, 0.64 + lag), out = w(0.56 + lag, 0.7 + lag, 0.84, 1);
        // Flip: curl under the belly into a ball, front legs reaching back and rear legs forward, then throw wide to land.
        add('leg.' + i + '.' + s, (i - 2) * D.legReach * curl * flip, 0, m * (D.legCurl * curl - D.legThrow * out) * flip);
        // Roll: the legs drag behind the turn, then swing past it.
        add('leg.' + i + '.' + s, 0, 0, sx * D.legDrag * (curl - 0.7 * out) * roll);
      }
      // antennae: dragged back by the turn, then whipped over, spread apart so both read
      const drag = w(0, 0.12, 0.42, 0.58), whip = w(0.56, 0.7, 0.86, 1);
      add('antenna.' + s, sy * D.antennaDrag * (drag - whip) * flip, -m * D.antennaSpread * (drag + whip) * flip, sx * D.antennaDrag * (drag - 0.8 * whip) * roll);
      // nozzles: swivel to push the turn round, then swivel back to stop it
      const push = w(0, 0.1, 0.4, 0.55) - 0.7 * w(0.6, 0.74, 0.88, 1);
      add('jet.' + s, sy * D.nozzle * push * flip + m * sx * D.nozzle * push * roll, 0, 0);
    }
    // the horn leads: it points where the hull is about to go, then looks back to level
    const lead = w(0, 0.1, 0.36, 0.52) - 0.5 * w(0.6, 0.74, 0.88, 1); add('horn', -sy * D.hornLead * lead * flip, sx * D.hornLead * 0.8 * lead * roll, 0);
    return o;
  }

  // ScarabAnimation.DrivePose. f = { speed, top, throttle, slip (signed degrees), stick: { x, y }, juke }
  function step(S, f, dt, amount) {
    const A = SHIP, sp = clamp(f.speed / Math.max(1, f.top * A.tuckAt), 0, 1), thr = Math.max(f.throttle, sp), drift = clamp(Math.abs(f.slip) / A.slipFull, 0, 1), side = f.slip < 0 ? -1 : 1, j = f.juke, t = {};
    S.phase += dt * A.idleHz * Math.PI * 2; const idle = clamp(1 - sp * 2, 0, 1) * 0.6, base = A.cruiseFlare * sp, breathe = Math.sin(S.phase) * A.breathe * idle;
    // HandleJukeRollStarted: every dash kicks the limbs, by its strength
    if (j && (j !== S.dash || j.t < S.dashT)) { const K = A.kick, kick = (n, c, v) => { S.part[n][c].v += v * j.s; }; kick('wing.R', 2, -K.elytra); kick('wing.L', 2, K.elytra); kick('horn', 0, -K.antenna * 0.3); for (const s of ['L', 'R']) { kick('antenna.' + s, 0, -K.antenna); for (let i = 1; i <= 3; i++) kick('leg.' + i + '.' + s, 2, (s === 'L' ? 1 : -1) * K.leg); } }
    S.dash = j || null; S.dashT = j ? j.t : 0;
    const fr = base + A.elytraFlare * Math.max(0, f.stick.x) + A.brake * drift * Math.max(0, -side) + breathe, fl = base + A.elytraFlare * Math.max(0, -f.stick.x) + A.brake * drift * Math.max(0, side) + breathe;
    t['wing.R'] = [0, -A.sweep * thr, -fr]; t['wing.L'] = [0, A.sweep * thr, fl]; t.horn = [-f.stick.y * A.horn, f.stick.x * A.horn * 0.5, 0];
    const scan = Math.sin(S.phase * 0.7 + 1.3) * A.scan * idle; t['antenna.L'] = t['antenna.R'] = [-f.stick.y * A.antenna + scan, -f.stick.x * A.antenna * 0.5, 0];
    const leg = lerp(A.legHang, -A.legTuck, sp), row = A.legRow * f.stick.y, pad = A.paddle * drift * side;
    for (let i = 0; i < 3; i++) { const g = i === 1 ? 0.65 : 1, ph = i === 1 ? -1 : 1, rip = Math.sin(S.phase * 2 + i * 1.05) * A.ripple * idle; t['leg.' + (i + 1) + '.L'] = [row * ph + pad, 0, leg * g + rip]; t['leg.' + (i + 1) + '.R'] = [row * ph - pad, 0, -(leg * g + rip)]; }
    t['jet.L'] = t['jet.R'] = [0, 0, 0];
    const d = dash(j, amount), firm = j ? smooth(0, 0.06, j.t / 0.5) * (1 - smooth(0.86, 1, j.t / 0.5)) * Math.min(1, amount) * (j.commit ? 1 : j.s) : 0;
    for (const n of PARTS) { const kd = kindOf(n), [w0, z] = A.spring[kd], w = DASH.stiff[kd] ? lerp(w0, DASH.stiff[kd], firm) : w0; for (let c = 0; c < 3; c++) spring(S.part[n][c], t[n][c] + d[n][c], w, z, dt); }
  }
  root.ScarabParts = { SHIP, DASH, PARTS, make, step, dash, spring };
})(typeof window !== 'undefined' ? window : globalThis);
