#!/usr/bin/env node
// Track Forge: the checks a change to track.js has to keep passing. Run: node Docs/Studios/TrackForge/check.cjs
// No browser and no Unity: this proves the generator's own promises, not how a track flies in the game.
'use strict';
const path = require('path');
const TF = require(path.join(__dirname, 'track.js'));

let failed = 0, ran = 0;
function check(name, ok, detail) {
  ran++;
  if (!ok) { failed++; console.log('FAIL  ' + name + (detail ? '\n      ' + detail : '')); }
}
const VESSELS = Object.keys(TF.VESSELS);
const at = (vessel, I, patch) => Object.assign(TF.defaultRecipe(vessel), { intensity: I }, patch || {});

// how far the line leaves the chord between two lap fractions (from may be below 0)
function offChord(t, from, to) {
  const n = t.n, p = (f) => TF.at(t, f).pos, a = p(from), b = p(to), sub = (x, y) => x.map((v, i) => v - y[i]);
  const d = sub(b, a), l = Math.hypot(d[0], d[1], d[2]); let worst = 0;
  for (let k = 0; k <= 40; k++) {
    const v = sub(p(from + (to - from) * k / 40), a), s = (v[0] * d[0] + v[1] * d[1] + v[2] * d[2]) / l;
    worst = Math.max(worst, Math.sqrt(Math.max(0, v[0] * v[0] + v[1] * v[1] + v[2] * v[2] - s * s)));
  }
  return worst;
}

// 1. the same recipe always gives the same track
VESSELS.forEach((v) => {
  const a = JSON.stringify(TF.exportSpec(at(v, 2))), b = JSON.stringify(TF.exportSpec(at(v, 2)));
  check('deterministic: ' + v, a === b);
});

// 2. every vessel's default track, at every intensity, keeps every promise the page shows as a check
const lines = new Set(), rows = [];
VESSELS.forEach((v) => {
  let lastFloor = Infinity, lastPace = 0;
  for (let I = 1; I <= 4; I++) {
    const t = TF.generate(at(v, I)), s = t.stats, S = t.settings, tag = v + ' I' + I;
    rows.push(tag.padEnd(12) + ' lap ' + String(Math.round(s.lap)).padStart(6) + '  tightest ' + String(Math.round(s.minRadius)).padStart(4) + ' / floor ' + String(Math.round(s.floor)).padStart(4) +
      '  unlike ' + s.asymmetry.toFixed(2) + '  depth ' + s.depth.toFixed(2) + '  clear ' + String(Math.round(s.clearance)).padStart(4) + '  stations ' + t.gates.length);
    check(tag + ': numbers are finite', [s.lap, s.minRadius, s.asymmetry, s.depth, s.parRace, s.clearance].every(Number.isFinite));
    check(tag + ': unlike itself', s.asymmetry >= TF.MIN_ASYMMETRY, 'asymmetry ' + s.asymmetry.toFixed(3) + ', needs ' + TF.MIN_ASYMMETRY);
    check(tag + ': leaves its plane', s.depth >= 0.12, 'depth ' + s.depth.toFixed(3));
    check(tag + ': no corner under the floor', s.minRadius >= s.floor * 0.93, s.minRadius.toFixed(0) + ' against ' + s.floor.toFixed(0));
    check(tag + ': no ripple under the floor over a 48 u piece', s.minRadiusFine >= s.floor * 0.8, s.minRadiusFine.toFixed(0) + ' against ' + s.floor.toFixed(0));
    check(tag + ': inside the shell', s.shellMin >= S.game.shell[0] - 1 && s.shellMax <= S.game.shell[1] + 1, s.shellMin.toFixed(0) + ' to ' + s.shellMax.toFixed(0));
    check(tag + ': strands apart', s.clearance >= S.clear * 0.8, s.clearance.toFixed(0) + ' against ' + (S.clear * 0.8).toFixed(0));
    check(tag + ': built without falling back', !s.fellBack);
    check(tag + ': the floor never widens with intensity', s.floor <= lastFloor + 1e-9, s.floor + ' after ' + lastFloor);
    check(tag + ': the pace asked for rises with intensity', s.pace > lastPace);
    check(tag + ': has stations and a start grid', t.gates.length >= 3 && t.objects.filter((o) => o.kind === 'start').length === 4);
    check(tag + ': every station carries the game\'s mouth', t.gates.every((g) => g.size === S.mouth));
    // the straight runs, the start straight and the held lap (on by default for the Scarab only)
    check(tag + ': no rule on the shared list is broken', TF.faults(t).length === 0, TF.faults(t).join(', '));
    if (s.lapTarget) check(tag + ': the lap is within 15% of today\'s', Math.abs(s.lap / s.lapTarget - 1) <= TF.LAP_BAND, s.lap.toFixed(0) + ' against ' + s.lapTarget.toFixed(0));
    check(tag + ': every straight run asked for is laid', s.runs === s.runsAsked, s.runs + ' of ' + s.runsAsked);
    t.runs.forEach((q, k) => {
      const inset = 30 / s.lap, miss = offChord(t, q.from + inset, q.to - inset);
      check(tag + ': run ' + k + ' is straight', miss < 0.5, 'off its chord by ' + miss.toFixed(2) + ' u');
      if (!q.start) check(tag + ': run ' + k + ' has no station on it', t.stations.every((x) => x <= q.from || x >= q.to));
    });
    if (S.startStraight) { const q = t.runs.find((x) => x.start); check(tag + ': the start straight reaches behind the grid', q && -q.from * s.lap >= S.startStraight[0], q ? (-q.from * s.lap).toFixed(0) : 'none'); }
    lastFloor = s.floor; lastPace = s.pace;
  }
  lines.add(TF.toLine(at(v, 2)));
});
check('the six vessels have six different recipes', lines.size === VESSELS.length);

// 3. the symmetry measure does find symmetry: shapes that map onto themselves score 0
const shape = (fn) => { const P = []; for (let i = 0; i < 720; i++) P.push(fn(i / 720 * Math.PI * 2)); return TF.resampleClosed(P, 720); };
const controls = {
  circle: (t) => [Math.cos(t), 0, Math.sin(t)],
  ellipse: (t) => [2 * Math.cos(t), 0, Math.sin(t)],
  'trefoil (3-fold)': (t) => [Math.sin(t) + 2 * Math.sin(2 * t), Math.cos(t) - 2 * Math.cos(2 * t), -Math.sin(3 * t)],
  'egg (mirror only)': (t) => [Math.cos(t) * (1 + 0.3 * Math.cos(t)), 0, Math.sin(t) * (1 + 0.2 * Math.cos(2 * t))],
  'zigzag ring (8-fold)': (t) => [Math.cos(t) * (1 + 0.2 * Math.sin(8 * t)), 0.2 * Math.cos(8 * t), Math.sin(t) * (1 + 0.2 * Math.sin(8 * t))],
};
Object.keys(controls).forEach((k) => {
  const s = TF.symmetry(shape(controls[k]));
  check('symmetry control: ' + k + ' scores 0', s.asymmetry < 0.02, 'scored ' + s.asymmetry.toFixed(3));
});

// 4. the recipe line round-trips, for the defaults and for seeded random recipes
const rng = TF.mulberry32(20261230);
const samples = VESSELS.map((v) => at(v, 3));
for (let k = 0; k < 40; k++) {
  const r = TF.randomRecipe(VESSELS[k % 6], Math.floor(rng() * 1e6));
  r.intensity = 1 + Math.floor(rng() * 4);
  if (k % 4 === 0) { r.layers = { ruins: { on: false } }; r.adds = [{ kind: 'crystal', at: 0.4, side: 20, lift: -10 }]; r.open = k % 8 === 0; }
  samples.push(TF.normalizeRecipe(r));
}
samples.forEach((r, k) => {
  const line = TF.toLine(r), back = TF.toLine(TF.fromLine(line, TF.defaultRecipe('squirrel')));
  check('recipe line round-trips (' + k + ')', line === back, line + '\n      ' + back);
});

// 5. plain words move the recipe the way they read
const words = (text, v) => TF.fromText(text, at(v || 'manta', 2)).recipe;
check('words: "two hairpins" adds two hairpins', words('two hairpins').pieces.filter((p) => p.type === 'hairpin').length === 2);
check('words: "no loops" removes the loop', words('no loops').pieces.every((p) => p.type !== 'loop'));
check('words: "like Spa" picks the Spa outline', words('something like spa', 'scarab').base === 'spa');
check('words: "figure of eight" picks the crossing outline', words('a figure of eight').base === 'suzuka');
check('words: "flat" lowers the height', words('flat please').height <= 0.25);
check('words: "very tall" raises it to full', words('very tall').height === 1);
check('words: "tight" tightens', words('tight and technical').tight >= 0.8);
check('words: "no ruins" switches ruins off', words('no ruins').layers.ruins && words('no ruins').layers.ruins.on === false);
check('words: "more crystals" raises the crystals', (words('more crystals').layers.timecrystals || {}).amount > 1);
check('words: a vessel name changes the vessel', words('make it for the grizzly').vessel === 'grizzly');
check('words: "intensity 4" changes the rung', words('intensity 4').intensity === 4);
check('words: "more straights" adds straight road', words('more straights').straights >= 0.5);
check('words: "no straights" takes it away', words('no straights', 'scarab').straights === 0);
check('words: "same length" holds the lap', words('same length').fit === true);
check('an old recipe line without the new settings asks for neither', (() => { const r = TF.fromLine('scarab | I2 | monaco | seed 1593', TF.defaultRecipe('scarab')); return r.straights === 0 && r.fit === false; })());
{ // the straight check does find a bend: the same stretch length off a run is not straight
  const t = TF.generate(at('scarab', 2)), q = t.runs.find((x) => !x.start), w = q.to - q.from;
  check('straight control: a stretch beside a run is not straight', offChord(t, q.to, q.to + w) > 3);
}
check('words: nothing recognised changes nothing', TF.toLine(words('qwerty zxcv')) === TF.toLine(at('manta', 2)));

// 6. no recipe a person can dial crashes the generator, and what comes back is a track
let crashes = 0, unfit = 0, total = 120;
for (let k = 0; k < total; k++) {
  const r = TF.randomRecipe(VESSELS[k % 6], Math.floor(rng() * 1e6));
  r.intensity = 1 + Math.floor(rng() * 4);
  if (k % 2 === 0) { ['size', 'corners', 'tight', 'height', 'twist'].forEach((d) => { r[d] = rng(); }); r.windings = 1 + Math.floor(rng() * 4); }
  try {
    const t = TF.generate(r), s = t.stats;
    if (![s.lap, s.minRadius, s.asymmetry, s.depth].every(Number.isFinite) || t.pts.length !== t.n) crashes++;
    else if (s.asymmetry < TF.MIN_ASYMMETRY || s.minRadius < s.floor * 0.93) unfit++;
  } catch (e) { crashes++; console.log('      crash: ' + TF.toLine(r) + ' : ' + e.message); }
}
check('fuzz: ' + total + ' dialled recipes, none crashes', crashes === 0, crashes + ' crashed');

// 7. the export carries what the game needs
const spec = TF.exportSpec(at('dolphin', 3));
check('export: schema, centre line with ups, stations with axis and radius',
  spec.schema === 'trackforge/1' && spec.centerline.length > 100 && spec.centerline.every((c) => c.p.length === 3 && c.up.length === 3) &&
  spec.stations.length >= 3 && spec.stations.every((s) => s.axis.length === 3 && s.radius > 0) && spec.objects.some((o) => o.kind === 'start'));
check('export: an open game stops before the lap closes', spec.open === true && spec.centerline[spec.centerline.length - 1].at <= 0.95);

// 8. the game's own wall rule finds room for every juke-wall pair on the Scarab default (run through the lap exporter)
{
  const out = require('child_process').execFileSync(process.execPath, [path.join(__dirname, '..', '..', '..', 'Tools', 'Build', 'track_forge', 'export_scarab_laps.cjs'), '', '--stats'], { encoding: 'utf8' });
  out.trim().split('\n').forEach((row, k) => { const st = JSON.parse(row.slice(row.indexOf('{'))); check('scarab I' + (k + 1) + ': the game lays every juke-wall pair', st.wallPairs === st.wallPairsWanted, st.wallPairs + ' of ' + st.wallPairsWanted); });
}

console.log(rows.join('\n'));
console.log('\nfuzz: ' + unfit + ' of ' + total + ' dialled recipes fail a check on the page (the page flags them; they are not defaults)');
console.log(failed ? '\n' + failed + ' of ' + ran + ' checks FAILED' : '\nall ' + ran + ' checks passed');
process.exit(failed ? 1 : 0);
