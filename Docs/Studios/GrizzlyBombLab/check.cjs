// Node check for the Grizzly Bomb Lab's simulation: node Docs/Studios/GrizzlyBombLab/check.cjs
// Asserts the shipped launch sums, the course's shape, the three options' rules, and prints the pace table.
'use strict';
const S = require('./sim.js');
const { SHIP, LAB, v } = S;
let failed = 0;
const ok = (cond, what) => { if (!cond) { failed++; console.log('FAIL ' + what); } else console.log('ok   ' + what); };
const near = (a, b, tol) => Math.abs(a - b) <= tol;

// 1. The launch: a full throw sits on its ceiling and carries the hull about 300 u (GrizzlyTimeCourse.CarryAfterLaunch).
{
  let carry = 0; const l = { impulse: SHIP.launchImpulse, age: 0 }, dt = 1 / 2000;
  for (; l.age < SHIP.launchSeconds; l.age += dt) carry += S.launchSpeed(l) * dt;
  ok(near(carry, 300, 1), 'a full throw carries 300 u (got ' + carry.toFixed(1) + ')');
  let edge = 0; const e = { impulse: SHIP.launchImpulse * SHIP.edgeStrength, age: 0 };
  for (; e.age < SHIP.launchSeconds; e.age += dt) edge += S.launchSpeed(e) * dt;
  ok(edge > 250 && edge < 300, 'a throw from the blast edge still carries ' + edge.toFixed(0) + ' u: closeness barely matters today');
}

// 2. The course closes, legs are flyable, kegs stand 140 u off their ring in its plane.
for (let i = 1; i <= 4; i++) {
  const c = S.buildCourse(i); let shortest = 1e9, total = 0;
  c.gates.forEach((g, k) => {
    const d = v.len(v.sub(c.gates[(k + 1) % 8].pos, g.pos)); shortest = Math.min(shortest, d); total += d;
    const off = v.sub(c.kegs[k].centre, g.pos);
    if (!near(v.len(off), SHIP.kegOffset, 0.01) || Math.abs(v.dot(off, g.axis)) > 0.01) failed++;
  });
  ok(shortest > 250, 'I' + i + ' shortest leg ' + shortest.toFixed(0) + ' u, lap ' + total.toFixed(0) + ' u');
}

// 3. Rules, by hand-driven inputs.
const drive = (w, inp, seconds) => { for (let t = 0; t < seconds; t += 1 / 120) S.step(w, inp, 1 / 120); };
const idle = { yaw: 0, pitch: 0, lt: false, rt: false, rush: false };
{
  // Today's gesture: pull, release (fire), pull (freeze), fly past, release (blow) = thrown forward.
  const w = S.makeWorld({ option: 'today', intensity: 1 });
  drive(w, { ...idle, rt: true }, 0.05); drive(w, idle, 0.03);
  ok(w.slots.rt.state === 'flying', 'today: pull and release fires');
  drive(w, { ...idle, rt: true }, 0.6);
  ok(w.slots.rt.state === 'frozen', 'today: the second pull freezes');
  drive(w, idle, 0.02);
  ok(w.stats.throws === 1 && v.dot(w.launch.dir, S.hullForward(w)) > 0.9, 'today: blown behind you, thrown forward');
  ok(w.stats.presses === 2 && w.stats.clean === 0, 'today: two pulls and two releases a throw, no clean pop');
}
{
  // A bomb blown while it is still ahead throws you back.
  const w = S.makeWorld({ option: 'plant', intensity: 1 });
  drive(w, { ...idle, rt: true }, 0.02); drive(w, idle, 0.02); drive(w, { ...idle, rt: true }, 0.02);
  ok(w.stats.back === 1, 'plant: popped too early (bomb still ahead) throws you back');
}
{
  // Plant and pop: tap, pass it, tap. Clean inside 15 u gives powder back.
  const w = S.makeWorld({ option: 'plant', intensity: 1 });
  drive(w, { ...idle, rt: true }, 0.05); drive(w, idle, 0.25);
  ok(w.slots.rt.state === 'planted', 'plant: a tap plants a frozen bomb');
  const before = w.ammo;
  drive(w, { ...idle, rt: true }, 0.02);
  ok(w.stats.clean === 1 && w.ammo > before + 0.15, 'plant: a pop just past it is clean and gives powder back');
  ok(v.dot(w.launch.dir, S.hullForward(w)) > 0.9, 'plant: thrown away from the bomb, which is forward');
  // A long hold still throws the bomb as today.
  const w2 = S.makeWorld({ option: 'plant', intensity: 1 });
  drive(w2, { ...idle, rt: true }, LAB.tapSeconds + 0.1); drive(w2, idle, 0.02);
  ok(w2.slots.rt.state === 'flying', 'plant: a held pull still throws the bomb down range');
}
{
  // Rush the blast: a bomb blown beside you throws you sideways today, along the nose while Rushing.
  const side = opt => {
    const w = S.makeWorld({ option: opt, intensity: 1 });
    w.energy = 1;
    drive(w, { ...idle, rt: true }, 0.05); drive(w, idle, 0.03); drive(w, { ...idle, rt: true }, 0.02);
    drive(w, { ...idle, rt: true, yaw: 1 }, 0.9);                 // turn away so the bomb sits off to the side
    drive(w, { ...idle, rt: true, rush: true }, 0.02); drive(w, { ...idle, rush: true }, 0.02);
    return w.launch ? v.dot(w.launch.dir, S.hullForward(w)) : null;
  };
  const a = side('today'), b = side('rush');
  ok(a !== null && a < 0.9, 'today: a bomb off to the side throws you off your nose (' + (a === null ? 'out of reach' : a.toFixed(2)) + ')');
  ok(b !== null && b > 0.999, 'rush the blast: the same pop while Rushing throws you along your nose');
}
{
  // Kegs: a blast at the keg opens it and clears its gate; I3 needs the shield stripped first.
  const w = S.makeWorld({ option: 'plant', intensity: 3 });
  const keg = w.course.kegs[0];
  w.hull.pos = v.add(keg.centre, v.mul(keg.exitDir, -20));
  w.hull.yaw = Math.atan2(keg.exitDir[0], keg.exitDir[2]); w.hull.pitch = Math.asin(keg.exitDir[1]);
  const tapPop = () => { drive(w, { ...idle, rt: true }, 0.05); drive(w, idle, 0.2); drive(w, { ...idle, rt: true }, 0.02); drive(w, idle, 0.05); };
  tapPop();
  ok(!keg.open && !keg.shield, 'I3: the first blast strips the shield');
  w.ammo = 1; w.hull.pos = v.add(keg.centre, v.mul(keg.exitDir, -20)); w.launch = null;
  tapPop();
  ok(keg.open && w.gate === 1, 'I3: the second blast opens the keg and the gate clears by the keg');
}

// 4. The pace table: the lab pilot on the mouth line, one lap, machine hands and human hands.
console.log('\nLab pilot, one lap, mouth line (seconds; mean powder held 0..1; throws)');
const rows = [];
for (const fingers of [0, 0.12]) for (const option of ['today', 'rush', 'plant']) {
  const cells = [];
  for (let i = 1; i <= 4; i++) {
    const r = S.runHeadless({ option, intensity: i, laps: 1 }, { fingers }, 400);
    cells.push((r.finished ? r.time.toFixed(1) : 'DNF') + ' / ' + r.meanAmmo.toFixed(2) + ' / ' + r.stats.throws);
    rows.push({ option, fingers, i, r });
  }
  console.log((fingers ? 'human  ' : 'machine') + ' ' + option.padEnd(6) + ' ' + cells.join('   '));
}
ok(rows.every(x => x.r.finished), 'the lab pilot finishes every option on every rung');
const t = (o, f, i) => rows.find(x => x.option === o && x.fingers === f && x.i === i).r.time;
ok([1, 2, 3, 4].every(i => t('plant', 0.12, i) < t('today', 0.12, i)), 'with human hands, plant and pop is faster than today on every rung');

console.log(failed ? '\n' + failed + ' FAILED' : '\nall passed');
process.exit(failed ? 1 : 0);
