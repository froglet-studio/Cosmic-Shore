// Scarab Rally's Track Forge laps, as numbers: runs the Track Forge generator (Docs/Studios/TrackForge/track.js) on one
// recipe line at I1-I4 and cuts each centre line into the game's lap samples (ScarabRallyCircuit.Step, 12 u).
// Called by Tools/Build/author_scarab_rally_track_forge_assets.py, which writes what the game loads; prints JSON.
//
//   node Tools/Build/track_forge/export_scarab_laps.cjs "<recipe line>"            the laps as JSON
//   node Tools/Build/track_forge/export_scarab_laps.cjs "<recipe line>" --stats    one line of measurements per intensity
// An empty line means TrackForge.defaultRecipe('scarab'). The line's own intensity is ignored: one recipe makes all four.
'use strict';
const path = require('path');
const TF = require(path.join(__dirname, '..', '..', '..', 'Docs', 'Studios', 'TrackForge', 'track.js'));

const STEP = 12;            // ScarabRallyCircuit.Step
const FINE = 8;             // spline points between two samples of the tool's line
const RINGS = [8, 10, 14, 13], HALF = [84, 64, 50, 40], FLOOR = [260, 170, 95, 64];   // ScarabRallyCircuit.cs, track.js GAMES.scarabrally
const INNER = 480, OUTER = 1080;   // RaceCourseSource.DefaultInnerRadiusFallback, DefaultOuterRadius

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = (a) => Math.sqrt(dot(a, a));
const norm = (a) => mul(a, 1 / (len(a) || 1));
const round = (x, d) => { const m = Math.pow(10, d); return Math.round(x * m) / m; };

function lapOf(line, intensity) {
  const recipe = TF.fromLine(line, TF.defaultRecipe('scarab'));
  if (recipe.vessel !== 'scarab') throw new Error('the recipe line is for "' + recipe.vessel + '", not the scarab');
  recipe.intensity = intensity;
  const spec = TF.exportSpec(recipe, { step: 1 });
  if (spec.open) throw new Error('Scarab Rally races a closed lap; the recipe is open');
  const C = spec.centerline, N = C.length, I = intensity - 1;
  if (spec.stations.length !== RINGS[I]) throw new Error('I' + intensity + ': ' + spec.stations.length + ' stations, the game races ' + RINGS[I] + ' rings a lap');

  // A closed Catmull-Rom spline through the tool's samples, cut fine, with the tool's own parameter kept per point.
  const fine = [], param = [];
  for (let i = 0; i < N; i++) {
    const p0 = C[(i + N - 1) % N].p, p1 = C[i].p, p2 = C[(i + 1) % N].p, p3 = C[(i + 2) % N].p;
    for (let k = 0; k < FINE; k++) {
      const t = k / FINE, t2 = t * t, t3 = t2 * t, q = [0, 0, 0];
      for (let a = 0; a < 3; a++)
        q[a] = 0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t2 + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t3);
      fine.push(q); param.push(i + t);
    }
  }
  const M = fine.length, along = new Float64Array(M + 1);
  for (let i = 0; i < M; i++) along[i + 1] = along[i] + len(sub(fine[(i + 1) % M], fine[i]));
  const length = along[M], n = Math.max(24, Math.round(length / STEP)), spacing = length / n;

  const pts = [], ups = [];
  let seg = 0;
  for (let i = 0; i < n; i++) {
    const s = i * spacing;
    while (seg < M - 1 && along[seg + 1] < s) seg++;
    const f = (s - along[seg]) / Math.max(1e-9, along[seg + 1] - along[seg]);
    const a = fine[seg], b = fine[(seg + 1) % M];
    pts.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]);
    const u = param[seg] + f / FINE, i0 = Math.floor(u) % N, i1 = (i0 + 1) % N, w = u - Math.floor(u);
    ups.push(norm(add(mul(C[i0].up, 1 - w), mul(C[i1].up, w))));
  }
  // What the game reads is the rounded numbers, so everything below is measured on them.
  const P = pts.map((p) => p.map((x) => round(x, 2)));
  const U = ups.map((u) => u.map((x) => round(x, 4)));

  // The rings: each station of the tool, on the lap sample nearest its place along the line.
  const arcAt = (u) => { const x = ((u % N) + N) % N * FINE, i = Math.floor(x); return along[i] + (along[i + 1] - along[i]) * (x - i); };
  const rings = spec.stations.map((st) => Math.round(arcAt(st.at * N) / spacing) % n);
  for (let r = 1; r < rings.length; r++) if (rings[r] <= rings[r - 1]) throw new Error('I' + intensity + ': two rings on one sample, or out of order');
  if (rings[0] !== 0) throw new Error('I' + intensity + ': the start ring is not on sample 0');

  // The frame and the bends, exactly as ScarabRallyTrackForge.Build and ScarabRallyCircuit.MeasureBends make them.
  const T = P.map((_, i) => norm(sub(P[(i + 1) % n], P[(i + n - 1) % n])));
  const Up = U.map((u, i) => norm(sub(u, mul(T[i], dot(u, T[i])))));
  const Side = Up.map((u, i) => cross(u, T[i]));
  let tight = Infinity, straight = 0, vertical = 0, bent = 0, rMin = Infinity, rMax = 0, lean = 1;
  for (let i = 0; i < n; i++) {
    const bend = mul(sub(T[(i + 2) % n], T[(i + n - 2) % n]), 1 / (4 * spacing)), k = len(bend), r = k < 1e-6 ? 1e6 : 1 / k;
    tight = Math.min(tight, r);
    if (r > 1500) straight++;
    else { bent++; if (Math.abs(dot(bend, Up[i])) > Math.abs(dot(bend, Side[i]))) vertical++; }
    const rr = len(P[i]); rMin = Math.min(rMin, rr); rMax = Math.max(rMax, rr);
    lean = Math.min(lean, dot(U[i], Up[i]));
  }
  let behind = 0;   // how far the road runs wider than 1500 u behind the start ring
  for (let i = 0; i < n; i++) {
    const j = (n - i) % n, bend = mul(sub(T[(j + 2) % n], T[(j + n - 2) % n]), 1 / (4 * spacing));
    if (len(bend) > 1 / 1500) break;
    behind += spacing;
  }
  // The juke-wall pairs the game will find room for: ScarabRallyRoad.LayWalls, on these numbers.
  const isStraight = P.map((_, i) => len(mul(sub(T[(i + 2) % n], T[(i + n - 2) % n]), 1 / (4 * spacing))) < 1 / 1500);
  const wantPairs = [0, 2, 4, 6][I], gap = Math.max(2, Math.round([0, 264, 144, 120][I] / spacing));
  const up = (u) => Math.ceil(u / spacing), wrap = (i) => ((i % n) + n) % n, ahead = (a, b) => wrap(b - a);
  const free = P.map((_, i) => {
    for (let k = -up(36); k <= gap + up(36); k++) if (!isStraight[wrap(i + k)]) return false;
    return rings.every((ring, r) => ahead(i - up(90), ring) > gap + 2 * up(90) && (r || ahead(i - up(150), ring) > gap + up(150) + up(440)));
  });
  const chosen = [];
  for (let k = 0; k < wantPairs; k++) {
    const place = Math.round((k + 0.5) * n / wantPairs);
    let pick = -1;
    for (let step = 0; step < n / 2 && pick < 0; step++) for (const sign of [-1, 1]) {
      const at = wrap(place + sign * step);
      if (pick < 0 && free[at] && chosen.every((o) => Math.min(ahead(o, at), ahead(at, o)) >= gap + up(240))) pick = at;
    }
    if (pick >= 0) chosen.push(pick);
  }
  const st = spec.stats;
  return {
    intensity: intensity, line: spec.line, length: round(length, 1), spacing: spacing, count: n, halfWidth: HALF[I], floor: FLOOR[I],
    points: P, ups: U, rings: rings,
    stats: {
      toolLap: st.lap, toolTightest: st.tightest, toolFloor: st.cornerFloor, asymmetry: st.asymmetry, repeat: st.repeat, depth: st.depth,
      clearance: st.clearance, corners: st.corners, parLap: st.parLap,
      tightest: round(tight, 1), radiusMin: round(rMin, 1), radiusMax: round(rMax, 1),
      roadInside: round(rMin - HALF[I] - INNER, 1), roadOutside: round(OUTER - rMax - HALF[I], 1),
      straightShare: round(straight / n, 3), verticalBendShare: round(vertical / Math.max(1, bent), 3), straightBehindStart: round(behind, 0), wallPairs: chosen.length, wallPairsWanted: wantPairs,
      worstUpLean: round(Math.acos(Math.min(1, lean)) * 180 / Math.PI, 1),
    },
  };
}

const line = process.argv[2] || TF.toLine(TF.defaultRecipe('scarab'));
const laps = [1, 2, 3, 4].map((i) => lapOf(line, i));
if (process.argv[3] === '--stats') laps.forEach((l) => console.log('I' + l.intensity, l.count, l.length, JSON.stringify(l.rings), JSON.stringify(l.stats)));
else process.stdout.write(JSON.stringify({ line: line, laps: laps }));
