/* Track Forge: the track model. No drawing, no device, no Math.random: a pure function of the recipe.
 *
 * The page (index.html) and the check (check.cjs) run this same file.
 *
 * The model grows the game's own unused generator, SpawnableRaceTrack.cs (a closed parametric loop: an ellipse plus
 * seeded harmonics, chicanes, a corkscrew, sized from lap time x ship speed). What is added here:
 *   - the base loop can be an outline drawn after a real circuit, or today's corner profile, as well as the ellipse;
 *   - the loop is lifted off its plane (height harmonics, windings at different heights, the cell's shell);
 *   - a symmetry score that the track has to pass (no rotation, mirror or repeat of itself);
 *   - each corner is fitted to the vessel that flies it (corner floor, par time from the vessel's turn rate);
 *   - everything a Time game lays on or round its track is placed by lap fraction.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.TrackForge = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  // ------------------------------------------------------------------ small maths
  const TAU = Math.PI * 2;
  const DEG = Math.PI / 180;
  const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
  const lerp = (a, b, t) => a + (b - a) * t;
  const frac = (x) => x - Math.floor(x);
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const len = (a) => Math.hypot(a[0], a[1], a[2]);
  const norm = (a) => { const l = len(a); return l > 1e-9 ? [a[0] / l, a[1] / l, a[2] / l] : [0, 1, 0]; };
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const mix3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
  const round = (x, d) => { const m = Math.pow(10, d || 0); return Math.round(x * m) / m; };

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function hashStr(s) {
    let h = 2166136261;
    for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }

  // ------------------------------------------------------------------ SHIPPED: read from the game, never decided here
  // Every number names the file it was read from (2026-12-30, branch Ys-work). "lab" marks a number this tool proposes.
  const VESSELS = {
    squirrel: {
      name: 'Squirrel', game: 'skimrace',
      cruise: 60,            // Squirrel.prefab:919 ThrottleScaler
      top: 300,              // 60 x maxBoost 5 (Squirrel.prefab:907, SKIMRACE.md:912)
      turn: 120, turnPerSpeed: 0, // Squirrel.prefab:928-931 pitch/yaw 120, speed term 0
      abilityTurn: 216,      // drift: rotation x1.8 (SQUIRREL_DRIFT.md:21)
      reach: 7.5,            // skimmer scale 15 (Squirrel.prefab:3565)
      move: 'Skims the ribbon for boost and drifts through corners.',
      wants: 'One unbroken ribbon to skim, a surface that rolls, apexes tight enough to need the drift.',
    },
    stoat: {
      name: 'Stoat', game: 'slingshot',
      cruise: 42,            // Stoat.prefab:752
      top: 116,              // a straight pass between two holes (STOAT.md:121-122, 215)
      turn: 48, turnPerSpeed: 0, // Stoat.prefab:759-762
      abilityTurn: 180,      // the swing round a hole, at most 180 deg/s (STOAT.md:195-198)
      reach: 35,             // a hole is laid up to 35 u to the side (STOAT.md:80)
      move: 'Lays a black hole and swings round it; two holes make a straight warp.',
      wants: 'Sharp corners with something to swing round on the inside, then a long run to carry the speed.',
    },
    dolphin: {
      name: 'Dolphin', game: 'switchback',
      cruise: 68,            // Dolphin.prefab:1437
      top: 347,              // the pace the offline simulator flies (SWITCHBACK.md:121); the prefab formula reaches 781
      turn: 110, turnPerSpeed: 0, // Dolphin.prefab:1444-1447
      abilityTurn: 165,      // drift: rotation x1.5 (DolphinDriftAction.asset:15)
      reach: 10,             // energy skimmer scale 20 (Dolphin.prefab:869)
      move: 'Holds a drift to fill the boost, lets go for a burst that fades in 2.5 s.',
      wants: 'A hairpin to charge in, then a straight long enough to spend the burst, over and over.',
    },
    manta: {
      name: 'Manta', game: 'redline',
      cruise: 180,           // Manta.prefab:1907
      top: 720,              // Soar x4 (Manta.prefab:1879)
      turn: 30, turnPerSpeed: 0.2, // yaw 30 + 0.2 per u/s (Manta.prefab:1924-1927); pitch is 50 + 0.2
      abilityTurn: 0,        // Yawstery is a pivot of about 82 u (REDLINE.md:143), not a rate
      reach: 20,             // skimmer scale 20 to 40 (MANTA_STING_KABLOOM.md:17)
      move: 'Soars at four times cruise, pitches better than it yaws, pivots flat with Yawstery.',
      wants: 'Wide sweeps that climb and dive, nothing tighter than about 160 u.',
    },
    scarab: {
      name: 'Scarab', game: 'scarabrally',
      cruise: 120,           // lab: a held half throttle; the hull rests at 0 (ScarabVesselTransformer.cs:47, 60)
      top: 205,              // ScarabVesselTransformer.cs:62-71 (216 at Time 10)
      turn: 120, turnPerSpeed: 0.1, // Scarab.prefab:428-431
      abilityTurn: 216,      // sharp drift: rotation x1.8 (SCARABRALLY.md:22-23)
      reach: 15,             // skimmer scale 30 (Scarab.prefab:783)
      move: 'Throttle is the only brake; drifts at full speed, jukes 40 u sideways, dashes at Time 5. Its full-throttle circle is about 87 u.',
      wants: 'Corners cut against the 87 u circle: a lift, a drift or a perfect line. Walls on the straights to juke round.',
    },
    grizzly: {
      name: 'Grizzly', game: 'grizzlytime',
      cruise: 50,            // Grizzly.prefab:734
      top: 180,              // sustained on bombs, limited by powder (GRIZZLYTIME.md:177, 194); one blast peaks at 350
      turn: 90, turnPerSpeed: 0.1, // Grizzly.prefab:741-744
      abilityTurn: 0,
      reach: 30,             // skimmer scale 60 (Grizzly.prefab:1673)
      move: 'Slow and tight; throws itself about 300 u with its own bomb, Rush rams through prisms.',
      wants: 'Pivot corners joined by straight lanes about one throw long.',
    },
  };

  // The six Time games. feed = what the game's course is made from today.
  const GAMES = {
    skimrace: {
      name: 'Skim Race', mode: 'SkimRace', feed: 'waypoints', open: false,
      shell: [480, 1300],          // lab: the track is authored, not shell-bound (I1 is a flat octagon of r 700)
      laps: [3, 3, 1, 1],          // MinigameSkimRace.unity:793 lapsPerIntensity
      stations: [8, 10, 14, 26],   // crystals per lap (CrystalManager anchors)
      mouth: [24, 20, 16, 12],     // ring mouth radius
      floor: [300, 260, 220, 200], // lab, from the I4 track's own assert: turn radius >= 200 u (author_skimrace_relativity_track.py)
      floorLab: true,
      leg: 0, race: [12924, 16182, 9755, 12340],   // shipped lap x laps, u
      today: 'Four hand-authored waypoint loops: a flat octagon, a tilted loop, a mirror-symmetric dumbbell and the 3D "Relativity" track.',
    },
    slingshot: {
      name: 'Slingshot', mode: 'Slingshot', feed: 'gates', open: false,
      shell: [480, 1080],          // RaceCourseSource.cs:90-92
      laps: [2, 2, 2, 2],
      stations: [8, 8, 8, 8],      // SlingshotCourse.cs:73
      mouth: [48, 40, 32, 26],
      floor: [358, 286, 233, 215], // corner floor per intensity (SlingshotCourse.cs)
      profile: [[90, 72, 58, 48, 38, 28, 16, 10], [110, 90, 60, 40, 25, 18, 12, 5], [150, 135, 60, 6, 4, 3, 2, 1], [140, 135, 70, 6, 4, 3, 2, 1]],
      leg: 460, race: [7400, 7400, 7400, 7400],      // legs about 460 u, lap about 3.7k u
      today: 'An 8-gate ring in one random plane (HeadlongCircuit), 600 u out, flown twice.',
    },
    switchback: {
      name: 'Switchback', mode: 'Switchback', feed: 'gates', open: true,
      shell: [480, 1080],
      laps: [1, 1, 1, 1],
      stations: [26, 26, 26, 26],  // SwitchbackCourse.cs:77
      mouth: [72, 48, 32, 20],
      floor: [240, 200, 170, 140], // lab: the walk has no floor; legs are 360-720 u with turns up to 40-55 deg
      floorLab: true,
      leg: 520, race: [13000, 13000, 13000, 13000],  // 26 legs of 360-720 u
      today: 'An open chain of 26 gates from a 3D random walk with hairpins every second corner (SwitchbackCourse).',
    },
    redline: {
      name: 'Redline', mode: 'Redline', feed: 'gates', open: false,
      shell: [480, 1080],
      laps: [8, 8, 8, 8],
      stations: [8, 8, 8, 8],      // RedlineCourse.cs:290-341
      mouth: [110, 88, 72, 44],
      floor: [178, 205, 175, 160],
      profile: [[90, 72, 58, 48, 38, 28, 16, 10], [118, 92, 66, 40, 22, 12, 6, 4], [135, 112, 78, 22, 7, 3, 2, 1], [125, 120, 115, 0, 0, 0, 0, 0]],
      leg: 630, race: [40000, 40000, 40000, 40000],  // legs about 630 u, lap about 5k u
      today: 'An 8-gate ring in one random plane, 820 u out, flown eight times. I4 is close to a symmetric triangle.',
    },
    scarabrally: {
      name: 'Scarab Rally', mode: 'ScarabRally', feed: 'lap', open: false,   // closed circuits since 2026-12-29 (ScarabRallyCircuit.cs)
      shell: [480, 1080],
      laps: [3, 3, 2, 2],          // ScarabRallyCircuit.cs:61
      stations: [8, 10, 14, 13],   // rings a lap (ScarabRallyCircuit.cs:57)
      mouth: [64, 46, 32, 22],     // ScarabRallyCourse.cs:101
      floor: [260, 170, 95, 64],   // tight corners 170 / 95 / 64 u (ScarabRallyCircuit.cs:69); I1 is one circle of r 820, so 260 is lab
      floorLab: true,
      halfWidth: [84, 64, 50, 40], // the road, each side (ScarabRallyCircuit.cs:65)
      startStraight: [280, 60],    // u behind and ahead of ring 0: the grid stands 220 u behind it, as on the circuits
      // straight runs a lap for the juke walls: count, and the u of straight one pair needs (ScarabRallyRoad.LayWalls:
      // gap 264/144/120 + 2 x 36, and no ring from 90 u before the pair to 90 u after it)
      // each length has 24 u and the ring keep 24 u more than the rule, which counts in whole 12 u samples and rounds up
      runs: { count: [0, 2, 4, 6], len: [0, 360, 240, 216], ringKeep: 78, apart: 170, startKeep: [440, 150], gap: [0, 264, 144, 120] },
      leg: 0, race: [15441, 16038, 10094, 12382],   // lap 5147 / 5346 / 5047 / 6191 u x laps (SCARABRALLY.md:57)
      today: 'Four closed circuits on a road of prisms: a flat circle, a tilted five-cornered loop, a three-lobed circuit and a five-lobed knot of hairpins. Every one maps onto itself.',
    },
    grizzlytime: {
      name: 'Grizzly Time', mode: 'GrizzlyTime', feed: 'gates', open: false,
      shell: [480, 1080],
      laps: [2, 2, 2, 2],
      stations: [8, 8, 8, 8],      // GrizzlyTimeCourse.cs:174
      mouth: [96, 84, 74, 66],
      floor: [169, 106, 95, 89],
      profile: [[125, 90, 60, 40, 25, 12, 5, 3], [110, 90, 60, 40, 25, 18, 12, 5], [150, 135, 60, 6, 4, 3, 2, 1], [140, 135, 70, 6, 4, 3, 2, 1]],
      leg: 540, race: [9800, 9800, 9800, 9800],      // legs 475-610 u
      today: 'An 8-gate ring in one random plane, 800 u out, flown twice, with a powder keg inside each corner.',
    },
  };

  // What each game lays on or round its track today, as layers. on/count are per intensity I1..I4.
  // rule: gates | apexInside | apexOutside | anchors | legs | along | scatter | start
  const L = (id, label, kind, rule, on, count, opt) => Object.assign({ id, label, kind, rule, on, count }, opt || {});
  const ENV = [
    L('flora', 'Plants', 'flora', 'scatter', [0, 0, 0, 0], [8, 12, 16, 20], { side: [90, 260], lab: true, note: 'lab: environment objects any game can switch on' }),
    L('fauna', 'Creatures', 'fauna', 'scatter', [0, 0, 0, 0], [2, 3, 4, 6], { side: [120, 320], lab: true, note: 'lab' }),
  ];
  const LAYERS = {
    skimrace: [
      L('ribbon', 'Prism ribbon', 'ribbon', 'ribbon', [1, 1, 1, 1], [0, 0, 0, 0], { every: 12, plate: [10, 1, 3], note: 'plates of 10 x 1 x 3 every 12 u (SkimRaceWaypointTrack.prefab:477)' }),
      L('rings', 'Ring crystals', 'ring', 'anchors', [1, 1, 1, 1], [8, 10, 14, 26], { note: 'one hops along the anchors for each pilot; mouth 24/20/16/12 u' }),
      L('hoops', 'Boost hoops', 'hoop', 'anchors', [1, 1, 1, 1], [8, 10, 14, 26], { sideBy: [4, 4, 8, 10], along: 30, note: 'on the skim line, up to 30 u from an anchor (SkimRaceHoops.cs:33)' }),
      L('setpieces', 'Set pieces', 'setpiece', 'along', [1, 1, 1, 1], [200, 170, 150, 150], { sideBy: [110, 50, 34, 12], note: 'arch, canopy, rib tunnel, vines, slalom, fence, jaws; one slot every 200/170/150 u (SkimRaceSetPieces.cs:172)' }),
      L('ruins', 'Garden ruins', 'ruin', 'legs', [0, 0, 0, 1], [0, 0, 0, 7], { side: [60, 60], note: '7 a lap at I4' }),
      L('flora', 'Plant sites', 'flora', 'scatter', [1, 1, 1, 1], [8, 22, 39, 48], { side: [60, 220], note: 'planting sites 8/22/39/48' }),
      L('fauna', 'Creatures', 'fauna', 'scatter', [1, 1, 1, 1], [2, 3, 4, 6], { side: [120, 320], lab: true, note: 'lab count; the game reads its cell config' }),
    ],
    slingshot: [
      L('gates', 'Gate rings', 'gate', 'gates', [1, 1, 1, 1], [8, 8, 8, 8], { note: 'mouth 48/40/32/26 u' }),
      L('moons', 'Moons', 'moon', 'apexInside', [1, 1, 1, 1], [0, 0, 0, 0], { minTurn: 15, inset: 60, note: 'a moon inside every corner of 15 deg or more, just clear of the ring (SlingshotOrrery.cs:68)' }),
      L('belts', 'Belts', 'belt', 'apexInside', [0, 1, 1, 1], [0, 0, 0, 0], { minTurn: 15, inset: 60, note: 'from I2: 1 to 3 rows with a gap of 70/52/40 deg' }),
      L('tails', 'Comet tails', 'tube', 'legs', [0, 0, 1, 1], [0, 0, 1, 1], { side: [0, 0], note: 'from I3: a tube over the middle of a leg, r 58/46 u' }),
      L('shepherds', 'Shepherd movers', 'mover', 'apexInside', [0, 0, 0, 1], [0, 0, 0, 0], { minTurn: 15, inset: 95, note: 'I4: two movers round each moon, 9 s period' }),
      L('ruins', 'Garden ruins', 'ruin', 'legs', [0, 0, 0, 1], [0, 0, 0, 1], { side: [150, 150], note: 'I4, lane 150 u' }),
    ].concat(ENV),
    switchback: [
      L('gates', 'Gate rings', 'gate', 'gates', [1, 1, 1, 1], [26, 26, 26, 26], { note: 'mouth 72/48/32/20 u' }),
      L('doors', 'Doors', 'door', 'gates', [1, 1, 1, 1], [0, 0, 0, 0], { everyNth: [3, 2, 1, 1], back: 8, note: 'a door 8 u behind every 3rd / 2nd / every ring (SwitchbackBlastRun.cs:355)' }),
      L('keys', 'Key crystals', 'crystal', 'gates', [1, 1, 1, 1], [0, 0, 0, 0], { everyNth: [3, 2, 1, 1], backLeg: 0.62, note: 'the key sits 0.62 of the leg before its door' }),
      L('blocks', 'Block fields', 'blocks', 'gates', [1, 1, 1, 1], [0, 0, 0, 0], { everyNth: [3, 2, 1, 1], back: 60, note: 'a 24 u grid of blocks before a door: half width 3/3/4/5 cells, depth 5/6/9/12' }),
      L('movers', 'Sliders and rotors', 'mover', 'legs', [0, 1, 1, 1], [0, 1, 1, 2], { side: [40, 40], note: 'sliders from I2, rotors from I3, pairs at I4' }),
      L('timecrystals', 'Time crystals', 'crystal', 'apexOutside', [0, 0, 1, 1], [0, 0, 0, 0], { minTurn: 80, inset: 50, note: 'I3-4: on the sling line of a hairpin' }),
      L('ruins', 'Garden ruins', 'ruin', 'legs', [0, 0, 0, 1], [0, 0, 0, 1], { side: [60, 60], cap: 6, note: 'I4, at most 6' }),
    ].concat(ENV),
    redline: [
      L('gates', 'Gate rings', 'gate', 'gates', [1, 1, 1, 1], [8, 8, 8, 8], { note: 'mouth 110/88/72/44 u' }),
      L('timecrystals', 'Time crystals', 'crystal', 'apexInside', [0, 1, 1, 1], [0, 1, 2, 3], { tightest: true, inset: 70, note: '0/1/2/3 a lap at the tightest corners (RedlineTimeCrystals.cs:31)' }),
      L('ruins', 'Garden ruins', 'ruin', 'legs', [1, 1, 1, 1], [1, 1, 1, 1], { sideBy: [110, 88, 72, 60], note: 'every rung; 3/5/6/7 kinds' }),
    ].concat(ENV),
    scarabrally: [
      L('gates', 'Gate rings', 'gate', 'gates', [1, 1, 1, 1], [8, 10, 14, 13], { note: '8/10/14/13 rings a lap, mouth 64/46/32/22 u' }),
      L('road', 'Road and kerbs', 'ribbon', 'ribbon', [1, 1, 1, 1], [0, 0, 0, 0], { every: 12, plate: null, halfWidth: [84, 64, 50, 40], note: 'a road of prisms 84/64/50/40 u to each side, sampled every 12 u, a kerb every 3rd sample (ScarabRallyRoad.cs)' }),
      L('walls', 'Juke walls', 'obstacle', 'runs', [0, 1, 1, 1], [0, 1, 1, 1], { sideBy: [0, 32, 25, 20], note: '0/2/4/6 pairs a lap on the straights, 264/144/120 u apart; one juke (40 u) clears a wall (ScarabRallyRoad.cs:123)' }),
      L('berms', 'Berms', 'setpiece', 'apexOutside', [0, 1, 1, 1], [0, 0, 0, 0], { minTurn: 30, inset: 70, note: '4/5/6 banked rows outside every bend tighter than 320 u (ScarabRallyRoad.cs:102)' }),
      L('scenery', 'Blue scenery', 'ruin', 'along', [1, 1, 1, 1], [640, 260, 160, 230], { sideBy: [124, 86, 64, 50], note: '7/20/32/22 sculptures a lap, 40/22/14/10 u clear of the road (ScarabRallyScenery.cs)' }),
      L('ruins', 'Garden ruins', 'ruin', 'legs', [0, 0, 0, 1], [0, 0, 0, 1], { side: [110, 110], cap: 7, note: 'I4, at most 7, kept off the road' }),
    ].concat(ENV),
    grizzlytime: [
      L('gates', 'Gate rings', 'gate', 'gates', [1, 1, 1, 1], [8, 8, 8, 8], { note: 'mouth 96/84/74/66 u' }),
      L('kegs', 'Powder kegs', 'keg', 'gateInside', [1, 1, 1, 1], [0, 0, 0, 0], { inset: 140, note: 'one a gate, 140 u toward the inside of the corner (GrizzlyTimeKegs.cs:38)' }),
      L('chalk', 'Chalk rails', 'chalk', 'gateExit', [0, 1, 1, 1], [0, 0, 0, 0], { from: 120, to: 260, note: 'from I2: six dots 120 to 260 u down the exit line' }),
      L('ruins', 'Garden ruins', 'ruin', 'legs', [0, 0, 0, 1], [0, 0, 0, 1], { side: [60, 60], note: 'I4, cut clear of the throw lanes' }),
    ].concat(ENV),
  };

  // Kinds a person can add by hand at a point of the lap.
  const ADD_KINDS = ['crystal', 'hoop', 'obstacle', 'setpiece', 'ruin', 'flora', 'fauna', 'moon', 'keg', 'mover', 'blocks'];

  // ------------------------------------------------------------------ the ladder (lab): what an intensity does to one recipe
  const LADDER = [
    { corners: 0.60, height: 0.75, twist: 0.45, pieces: 0.60, pace: 0.60, label: 'intro' },
    { corners: 0.80, height: 0.88, twist: 0.70, pieces: 0.80, pace: 0.72, label: 'fun' },
    { corners: 1.00, height: 1.00, twist: 1.00, pieces: 1.00, pace: 0.84, label: 'challenging' },
    { corners: 1.20, height: 1.12, twist: 1.25, pieces: 1.15, pace: 0.94, label: 'very hard' },
  ];

  // ------------------------------------------------------------------ base outlines
  // Drawn by hand after real circuits, as rough plan views (x, z). They are starting shapes only: every one is then
  // lifted off its plane and perturbed, so no track in the game is a copy of a circuit.
  const OUTLINES = {
    monza: { name: 'Long straights', after: 'Monza', says: 'Three long runs, two chicanes, one big closing bend.',
      pts: [[1.0, -0.55], [0.2, -0.6], [-0.7, -0.62], [-0.82, -0.52], [-0.9, -0.58], [-1.0, -0.48], [-1.15, -0.15], [-1.0, 0.25], [-0.7, 0.45], [-0.55, 0.4], [-0.48, 0.52], [-0.2, 0.62], [0.0, 0.5], [0.05, 0.2], [0.25, -0.05], [0.38, -0.02], [0.48, -0.14], [0.6, -0.08], [0.95, 0.0], [1.3, -0.05], [1.42, -0.3], [1.28, -0.52]] },
    spa: { name: 'Fast sweepers', after: 'Spa-Francorchamps', says: 'A hairpin, a climb through esses, long fast bends.',
      pts: [[0.55, 0.8], [0.8, 0.95], [0.88, 0.8], [0.6, 0.45], [0.5, 0.25], [0.58, 0.12], [0.5, 0.0], [0.2, -0.45], [-0.1, -0.9], [-0.05, -1.05], [-0.22, -1.1], [-0.25, -0.95], [-0.45, -0.85], [-0.55, -0.6], [-0.4, -0.45], [-0.6, -0.2], [-0.9, -0.1], [-1.05, 0.15], [-0.85, 0.35], [-0.95, 0.55], [-0.7, 0.7], [-0.3, 0.55], [0.05, 0.6], [0.25, 0.72], [0.32, 0.62], [0.42, 0.7]] },
    suzuka: { name: 'Figure of eight', after: 'Suzuka', says: 'Esses, a hairpin, and the track crosses over itself.',
      pts: [[0.2, -0.55], [1.0, -0.55], [1.3, -0.45], [1.38, -0.2], [1.2, 0.0], [1.0, 0.1], [0.85, 0.0], [0.68, 0.14], [0.52, 0.04], [0.3, 0.2], [0.1, 0.45], [-0.15, 0.55], [-0.32, 0.42], [-0.3, 0.1], [-0.3, -0.2], [-0.4, -0.42], [-0.6, -0.45], [-0.62, -0.3], [-0.95, -0.25], [-1.3, -0.35], [-1.5, -0.25], [-1.55, -0.05], [-1.38, 0.05], [-0.3, -0.05], [-0.1, -0.25], [0.0, -0.45]] },
    monaco: { name: 'Tight streets', after: 'Monaco', says: 'Short runs, a hairpin, kinks all the way round.',
      pts: [[-0.3, -0.28], [0.45, -0.25], [0.68, -0.22], [0.8, -0.02], [1.0, 0.3], [1.08, 0.55], [1.02, 0.7], [1.16, 0.8], [1.36, 0.72], [1.46, 0.54], [1.63, 0.52], [1.67, 0.38], [1.53, 0.35], [1.5, 0.2], [1.63, 0.06], [1.5, -0.25], [1.15, -0.48], [0.95, -0.44], [0.88, -0.52], [0.55, -0.5], [0.36, -0.42], [0.2, -0.48], [0.08, -0.4], [-0.05, -0.47], [-0.4, -0.44], [-0.54, -0.46], [-0.56, -0.34], [-0.46, -0.28]] },
    laguna: { name: 'Corkscrew hill', after: 'Laguna Seca', says: 'A hairpin, a climb, then a blind drop through a left-right.',
      pts: [[0.0, -0.7], [0.6, -0.68], [0.95, -0.6], [1.05, -0.4], [0.9, -0.25], [0.55, -0.3], [0.4, -0.15], [0.45, 0.1], [0.3, 0.3], [0.0, 0.35], [-0.25, 0.5], [-0.55, 0.55], [-0.8, 0.75], [-1.05, 0.8], [-1.12, 0.68], [-1.0, 0.58], [-1.06, 0.45], [-1.0, 0.2], [-0.8, 0.0], [-0.75, -0.25], [-0.55, -0.4], [-0.6, -0.6], [-0.45, -0.72]] },
    bathurst: { name: 'Mountain', after: 'Mount Panorama', says: 'A long climb, a wriggle across the top, a plunge, a very long straight.',
      pts: [[0.3, -0.9], [-0.5, -0.9], [-0.75, -0.85], [-0.8, -0.65], [-0.85, 0.0], [-0.9, 0.45], [-0.8, 0.65], [-0.6, 0.7], [-0.5, 0.85], [-0.3, 0.82], [-0.2, 0.95], [0.0, 0.9], [0.15, 1.0], [0.35, 0.92], [0.45, 0.78], [0.38, 0.66], [0.5, 0.56], [0.44, 0.44], [0.6, 0.32], [0.78, 0.4], [0.95, 0.1], [1.0, -0.3], [0.92, -0.45], [1.02, -0.55], [0.98, -0.7], [0.8, -0.88]] },
    interlagos: { name: 'Stadium', after: 'Interlagos', says: 'An S that drops away at the start, a twisting infield, one long arc home.',
      pts: [[0.2, -0.8], [-0.4, -0.75], [-0.65, -0.65], [-0.6, -0.45], [-0.75, -0.3], [-0.95, 0.0], [-1.0, 0.5], [-0.85, 0.75], [-0.6, 0.7], [-0.5, 0.4], [-0.3, 0.3], [-0.15, 0.55], [0.1, 0.6], [0.2, 0.35], [0.05, 0.15], [0.2, -0.05], [0.45, 0.1], [0.5, 0.4], [0.7, 0.5], [0.9, 0.3], [0.85, 0.0], [0.95, -0.35], [0.7, -0.7]] },
    silverstone: { name: 'Airfield', after: 'Silverstone', says: 'Very fast, with one run of quick left-rights.',
      pts: [[0.0, -0.85], [0.5, -0.8], [0.8, -0.7], [0.95, -0.45], [0.85, -0.2], [0.95, -0.05], [0.8, 0.05], [0.5, -0.1], [0.1, -0.2], [-0.15, -0.1], [-0.2, 0.15], [0.0, 0.3], [0.3, 0.35], [0.75, 0.45], [1.05, 0.6], [1.2, 0.85], [1.1, 0.95], [0.95, 0.88], [0.82, 1.0], [0.65, 0.92], [0.1, 0.8], [-0.6, 0.6], [-0.9, 0.45], [-1.0, 0.2], [-0.85, -0.1], [-0.95, -0.4], [-0.8, -0.55], [-0.5, -0.8]] },
    classic: { name: 'Old generator', after: 'SpawnableRaceTrack.cs', says: 'The game\'s own unused generator: an ellipse with seeded harmonics.', generated: true },
    ring: { name: 'Today\'s ring', after: 'HeadlongCircuit', says: 'A polygon with the shipped corner angles of this game and intensity.', generated: true },
    knot: { name: 'Wild knot', after: 'no circuit', says: 'A seeded loop that wraps the cell with no plan view at all.', generated: true },
  };
  const BASES = Object.keys(OUTLINES);

  // ------------------------------------------------------------------ pieces (signature sections)
  const PIECES = {
    chicane: { name: 'Chicane', says: 'A quick left-right.' },
    hairpin: { name: 'Hairpin', says: 'Out and back round a tight bend.' },
    switchback: { name: 'Switchbacks', says: 'Three hairpins, each wider than the last.' },
    corkscrew: { name: 'Corkscrew', says: 'The track spirals round its own line, widening as it goes.' },
    loop: { name: 'Loop', says: 'Up, over and round.' },
    climb: { name: 'Climb', says: 'A hill to fly over.' },
    dive: { name: 'Dive', says: 'A drop to fly through.' },
    roll: { name: 'Barrel roll', says: 'The ribbon turns once round the line.' },
  };
  const PIECE_KINDS = Object.keys(PIECES);

  // ------------------------------------------------------------------ default recipe for each vessel (lab)
  // The dials are 0..1. The same recipe makes all four intensities through LADDER.
  const DEFAULTS = {
    squirrel: { base: 'suzuka', seed: 4127, windings: 1, size: 0.75, corners: 0.45, tight: 0.5, height: 0.75, twist: 0.75,
      pieces: [{ type: 'roll', at: 0.18, size: 0.5 }, { type: 'corkscrew', at: 0.62, size: 0.5 }] },
    stoat: { base: 'monza', seed: 2204, windings: 1, size: 0.85, corners: 0.3, tight: 0.6, height: 0.9, twist: 0.2,
      pieces: [{ type: 'hairpin', at: 0.3, size: 0.6 }, { type: 'hairpin', at: 0.74, size: 0.45 }] },
    dolphin: { base: 'laguna', seed: 8851, windings: 2, size: 0.6, corners: 0.4, tight: 0.5, height: 0.7, twist: 0.3,
      pieces: [{ type: 'switchback', at: 0.22, size: 0.6 }, { type: 'dive', at: 0.47, size: 0.6 }, { type: 'hairpin', at: 0.78, size: 0.55 }] },
    manta: { base: 'spa', seed: 6310, windings: 1, size: 0.8, corners: 0.2, tight: 0.5, height: 0.9, twist: 0.5,
      pieces: [{ type: 'loop', at: 0.35, size: 0.8 }, { type: 'dive', at: 0.7, size: 0.8 }] },
    scarab: { base: 'monaco', seed: 1593, windings: 1, size: 0.7, corners: 0.6, tight: 0.6, height: 0.7, twist: 0.25, straights: 0.5, fit: true,
      pieces: [{ type: 'hairpin', at: 0.15, size: 0.5 }, { type: 'chicane', at: 0.4, size: 0.5 }, { type: 'switchback', at: 0.68, size: 0.5 }] },
    grizzly: { base: 'ring', seed: 7702, windings: 1, size: 0.65, corners: 0.15, tight: 0.5, height: 0.75, twist: 0.15,
      pieces: [{ type: 'climb', at: 0.3, size: 0.6 }, { type: 'dive', at: 0.72, size: 0.5 }] },
  };

  // lab: straight runs for a game that does not dress its straights yet
  const RUNS = { count: [2, 2, 3, 3], len: [320, 300, 280, 260], ringKeep: 40, apart: 170, startKeep: [300, 100], gap: [0, 0, 0, 0] };
  const LAP_BAND = 0.15;   // a lap held to today's length may miss it by this share

  function defaultRecipe(vessel) {
    const d = DEFAULTS[vessel] || DEFAULTS.squirrel;
    return normalizeRecipe({ vessel: vessel, intensity: 2, base: d.base, seed: d.seed, windings: d.windings, size: d.size,
      corners: d.corners, tight: d.tight, height: d.height, twist: d.twist, straights: d.straights, fit: d.fit,
      pieces: d.pieces.map((p) => Object.assign({}, p)), layers: {}, adds: [] });
  }

  function normalizeRecipe(r) {
    const vessel = VESSELS[r.vessel] ? r.vessel : 'squirrel';
    const d = DEFAULTS[vessel];
    const num = (v, def, lo, hi) => (typeof v === 'number' && isFinite(v) ? clamp(v, lo, hi) : def);
    const out = {
      v: 1,
      vessel: vessel,
      intensity: Math.round(num(r.intensity, 2, 1, 4)),
      base: OUTLINES[r.base] ? r.base : d.base,
      seed: Math.round(num(r.seed, d.seed, 0, 999999)),
      windings: Math.round(num(r.windings, d.windings, 1, 4)),
      size: num(r.size, d.size, 0, 1),
      corners: num(r.corners, d.corners, 0, 1),
      tight: num(r.tight, d.tight, 0, 1),
      height: num(r.height, d.height, 0, 1),
      twist: num(r.twist, d.twist, 0, 1),
      straights: num(r.straights, d.straights || 0, 0, 1),       // 0.5 = as many runs as the game dresses, 1 = twice that
      fit: r.fit === true || r.fit === false ? r.fit : !!d.fit,  // hold the lap to today's length
      open: r.open === true || r.open === false ? r.open : null,
      pieces: [], layers: {}, adds: [],
    };
    (Array.isArray(r.pieces) ? r.pieces : []).slice(0, 12).forEach((p) => {
      if (p && PIECES[p.type]) out.pieces.push({ type: p.type, at: frac(num(p.at, 0.5, -10, 10)), size: num(p.size, 0.5, 0, 1) });
    });
    const defs = LAYERS[GAMES[VESSELS[vessel].game] ? VESSELS[vessel].game : 'skimrace'];
    if (r.layers && typeof r.layers === 'object') {
      defs.forEach((def) => {
        const o = r.layers[def.id];
        if (!o || typeof o !== 'object') return;
        const e = {};
        if (o.on === true || o.on === false) e.on = o.on;
        if (typeof o.amount === 'number' && isFinite(o.amount)) e.amount = clamp(o.amount, 0, 3);
        if (Object.keys(e).length) out.layers[def.id] = e;
      });
    }
    (Array.isArray(r.adds) ? r.adds : []).slice(0, 200).forEach((a) => {
      if (a && ADD_KINDS.indexOf(a.kind) >= 0) out.adds.push({ kind: a.kind, at: frac(num(a.at, 0, -10, 10)), side: num(a.side, 0, -400, 400), lift: num(a.lift, 0, -400, 400) });
    });
    return out;
  }

  // ------------------------------------------------------------------ closed curve helpers
  function catmullClosed(pts, perSeg) {
    const n = pts.length, out = [];
    for (let i = 0; i < n; i++) {
      const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
      for (let j = 0; j < perSeg; j++) {
        const t = j / perSeg, t2 = t * t, t3 = t2 * t;
        const q = [];
        for (let k = 0; k < p1.length; k++) {
          q.push(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3));
        }
        out.push(q);
      }
    }
    return out;
  }

  function lengthClosed(P) {
    let s = 0;
    for (let i = 0; i < P.length; i++) s += dist(P[i], P[(i + 1) % P.length]);
    return s;
  }

  // n points evenly spaced by arc length round a closed polyline
  function resampleClosed(P, n) {
    const m = P.length, cum = new Float64Array(m + 1);
    for (let i = 0; i < m; i++) cum[i + 1] = cum[i] + dist(P[i], P[(i + 1) % m]);
    const total = cum[m], out = new Array(n);
    let j = 0;
    for (let i = 0; i < n; i++) {
      const s = (i / n) * total;
      while (j < m - 1 && cum[j + 1] <= s) j++;
      const seg = cum[j + 1] - cum[j];
      out[i] = mix3(P[j], P[(j + 1) % m], seg > 1e-9 ? (s - cum[j]) / seg : 0);
    }
    return out;
  }

  function outline2D(base, rng, game, intensity) {
    let pts;
    if (base === 'classic') {
      // SpawnableRaceTrack.cs: x = a sin t, z = b cos t, plus harmonics from frequency 2 with amplitude halving
      const a = lerp(0.6, 1.0, rng()), b = 0.6 * lerp(0.6, 1.0, rng());
      const hx = [], hz = [];
      for (let i = 0; i < 6; i++) {
        const amp = 0.5 * Math.pow(0.5, i);
        hx.push([i + 2, lerp(-amp, amp, rng()) * 0.4, rng() * TAU]);
        hz.push([i + 2, lerp(-amp, amp, rng()) * 0.24, rng() * TAU]);
      }
      pts = [];
      for (let i = 0; i < 360; i++) {
        const t = (i / 360) * TAU;
        let x = a * Math.sin(t), z = b * Math.cos(t);
        hx.forEach((h) => { x += h[1] * Math.sin(t * h[0] + h[2]); });
        hz.forEach((h) => { z += h[1] * Math.sin(t * h[0] + h[2]); });
        pts.push([x, z]);
      }
      return center2D(pts.map((p) => [p[0], 0, p[1]]));
    }
    if (base === 'ring') {
      // a closed polygon whose corners turn by the shipped corner profile, in a seeded order
      const prof = (game.profile ? game.profile[intensity - 1] : [110, 90, 60, 40, 25, 18, 12, 5]).slice();
      for (let i = prof.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); const t = prof[i]; prof[i] = prof[j]; prof[j] = t; }
      const sum = prof.reduce((x, y) => x + y, 0), turns = prof.map((d) => (d / sum) * TAU);
      const dirs = []; let ang = 0;
      for (let i = 0; i < turns.length; i++) { dirs.push([Math.cos(ang), Math.sin(ang)]); ang += turns[i]; }
      // edge lengths near 1 that close the polygon (least change from 1)
      let sx = 0, sy = 0, cxx = 0, cxy = 0, cyy = 0;
      dirs.forEach((d) => { sx += d[0]; sy += d[1]; cxx += d[0] * d[0]; cxy += d[0] * d[1]; cyy += d[1] * d[1]; });
      const det = cxx * cyy - cxy * cxy || 1;
      const lx = (sx * cyy - sy * cxy) / det, ly = (sy * cxx - sx * cxy) / det;
      const edges = dirs.map((d) => Math.max(0.25, 1 - (lx * d[0] + ly * d[1])));
      const verts = []; let x = 0, z = 0;
      for (let i = 0; i < dirs.length; i++) { verts.push([x, z]); x += dirs[i][0] * edges[i]; z += dirs[i][1] * edges[i]; }
      // straight legs with a short rounded corner: put two points near each vertex
      pts = [];
      for (let i = 0; i < verts.length; i++) {
        const a = verts[i], b = verts[(i + 1) % verts.length];
        pts.push([lerp(a[0], b[0], 0.12), lerp(a[1], b[1], 0.12)], [lerp(a[0], b[0], 0.5), lerp(a[1], b[1], 0.5)], [lerp(a[0], b[0], 0.88), lerp(a[1], b[1], 0.88)]);
      }
      return center2D(catmullClosed(pts, 14).map((p) => [p[0], 0, p[1]]));
    }
    if (base === 'knot') {
      // no plan view: a low loop with strong second and third harmonics
      pts = [];
      const a2 = lerp(0.25, 0.45, rng()), p2 = rng() * TAU, a3 = lerp(0.12, 0.25, rng()), p3 = rng() * TAU, e = lerp(0.7, 1.0, rng());
      for (let i = 0; i < 360; i++) {
        const t = (i / 360) * TAU;
        const r = 1 + a2 * Math.sin(2 * t + p2) + a3 * Math.sin(3 * t + p3);
        pts.push([r * Math.cos(t), 0, e * r * Math.sin(t)]);
      }
      return center2D(pts);
    }
    return center2D(catmullClosed(OUTLINES[base].pts, 16).map((p) => [p[0], 0, p[1]]));
  }

  // centre on the origin and scale to a mean radius of 1
  function center2D(P) {
    const R = resampleClosed(P, 720);
    let cx = 0, cz = 0;
    R.forEach((p) => { cx += p[0]; cz += p[2]; });
    cx /= R.length; cz /= R.length;
    let mr = 0;
    R.forEach((p) => { p[0] -= cx; p[2] -= cz; mr += Math.hypot(p[0], p[2]); });
    mr /= R.length;
    R.forEach((p) => { p[0] /= mr; p[2] /= mr; });
    return R;
  }

  function tangents(P) {
    const n = P.length, T = new Array(n);
    for (let i = 0; i < n; i++) T[i] = norm(sub(P[(i + 1) % n], P[(i - 1 + n) % n]));
    return T;
  }

  // curvature at each point from the circle through three points `m` samples apart
  function curvatures(P, m) {
    const n = P.length, K = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const a = P[(i - m + n) % n], b = P[i], c = P[(i + m) % n];
      const ab = dist(a, b), bc = dist(b, c), ca = dist(c, a);
      const area2 = len(cross(sub(b, a), sub(c, a)));
      K[i] = ab * bc * ca > 1e-9 ? (2 * area2) / (ab * bc * ca) : 0;
    }
    return K;
  }

  const FINE_SPAN = 24;   // lab: half of the 48 u a Scarab Rally road piece spans (ScarabRallyRoad), the shortest thing laid on a line

  // round off only the corners tighter than `floor`, leaving the rest alone
  // `span` (optional) is the half chord the bend is measured over; left out, it is 0.3 of the floor. The short span
  // (FINE_SPAN) is the second pass that takes out ripples the long one cannot see: a road is laid in 48 u pieces
  function relaxToFloor(P, floor, maxIter, span) {
    const n = P.length;
    const kMax = 1 / floor;
    let Q = P;
    for (let it = 0; it < maxIter; it++) {
      const ds = lengthClosed(Q) / n;
      if (!(ds > 0.5)) break;                                   // a loop that has folded up cannot be rounded off
      const m = clamp(Math.round((span || floor * 0.3) / ds), 1, Math.floor(n / 8));
      const K = curvatures(Q, m);
      let worst = 0;
      const w = new Float64Array(n);
      for (let i = 0; i < n; i++) {
        if (K[i] > kMax * 1.01) {
          const over = Math.min(1, K[i] / kMax - 1);
          if (K[i] / kMax > worst) worst = K[i] / kMax;
          for (let d = -2 * m; d <= 2 * m; d++) {
            const j = (i + d + n) % n, f = 1 - Math.abs(d) / (2 * m + 1);
            if ((0.3 + over) * f > w[j]) w[j] = Math.min(1, (0.3 + over) * f);
          }
        }
      }
      if (worst <= 1.03) break;
      // the coarse step moves a point toward the middle of the chord the curvature was measured on
      let next = new Array(n);
      for (let i = 0; i < n; i++) {
        if (w[i] <= 0) { next[i] = Q[i]; continue; }
        const a = Q[(i - m + n) % n], b = Q[(i + m) % n];
        next[i] = mix3(Q[i], [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], 0.3 * w[i]);
      }
      // the fine step takes out the ripple the coarse one leaves
      for (let sweep = 0; sweep < 2; sweep++) {
        const fine = new Array(n);
        for (let i = 0; i < n; i++) {
          if (w[i] <= 0) { fine[i] = next[i]; continue; }
          const a = next[(i - 1 + n) % n], b = next[(i + 1) % n];
          fine[i] = mix3(next[i], [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], 0.5);
        }
        next = fine;
      }
      Q = it % 4 === 3 ? resampleClosed(next, n) : next;
    }
    return resampleClosed(Q, n);
  }

  // keep every point inside the shell [lo, hi] round the cell's centre, bending rather than cutting
  function clampToShell(P, lo, hi) {
    const k = 40;
    return P.map((p) => {
      const r = len(p);
      if (r < 1e-6) return [lo, 0, 0];
      let q = r;
      if (r < lo + 3 * k) q = lo + k * Math.log(1 + Math.exp((r - lo) / k));
      if (q > hi - 3 * k) q = hi - k * Math.log(1 + Math.exp((hi - q) / k));
      return mul(p, q / r);
    });
  }

  // push two strands of the track apart wherever they come closer than `clear`
  function weave(P, clear, open) {
    const n = P.length;
    const ds = lengthClosed(P) / n;
    const skip = Math.max(8, Math.ceil((clear * 3.2) / ds));
    const sigma = Math.max(6, Math.round((clear * 2.2) / ds));
    let Q = P.map((p) => p.slice());
    for (let pass = 0; pass < 28; pass++) {
      let best = clear, bi = -1, bj = -1;
      for (let i = 0; i < n; i += 2) {
        for (let j = i + skip; j < n; j += 2) {
          if (!open && n - j + i < skip) break;
          const d = dist(Q[i], Q[j]);
          if (d < best) { best = d; bi = i; bj = j; }
        }
      }
      if (bi < 0) break;
      let dir = sub(Q[bi], Q[bj]);
      if (len(dir) < clear * 0.15) dir = norm(Q[bi]);   // a true crossing: one strand goes outward, one inward
      dir = norm(dir);
      const push = (clear - best) * 0.6 + 4;
      for (let d = -3 * sigma; d <= 3 * sigma; d++) {
        const g = Math.exp(-(d * d) / (2 * sigma * sigma)) * push;
        const a = (bi + d + n) % n, b = (bj + d + n) % n;
        Q[a] = add(Q[a], mul(dir, g));
        Q[b] = add(Q[b], mul(dir, -g));
      }
    }
    return Q;
  }

  // rotation-minimising frame round a closed curve, closed by spreading the leftover twist evenly
  function frames(P, T) {
    const n = P.length, U = new Array(n);
    let u = Math.abs(T[0][1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
    u = norm(sub(u, mul(T[0], dot(u, T[0]))));
    U[0] = u;
    for (let i = 0; i < n - 1; i++) {
      const v1 = sub(P[i + 1], P[i]), c1 = dot(v1, v1) || 1;
      const rl = sub(U[i], mul(v1, (2 / c1) * dot(v1, U[i])));
      const tl = sub(T[i], mul(v1, (2 / c1) * dot(v1, T[i])));
      const v2 = sub(T[i + 1], tl), c2 = dot(v2, v2);
      U[i + 1] = c2 > 1e-12 ? norm(sub(rl, mul(v2, (2 / c2) * dot(v2, rl)))) : norm(rl);
    }
    // transport once more to the start and measure the gap
    const v1 = sub(P[0], P[n - 1]), c1 = dot(v1, v1) || 1;
    const rl = sub(U[n - 1], mul(v1, (2 / c1) * dot(v1, U[n - 1])));
    const tl = sub(T[n - 1], mul(v1, (2 / c1) * dot(v1, T[n - 1])));
    const v2 = sub(T[0], tl), c2 = dot(v2, v2);
    const back = c2 > 1e-12 ? norm(sub(rl, mul(v2, (2 / c2) * dot(v2, rl)))) : norm(rl);
    const gap = Math.atan2(dot(cross(back, U[0]), T[0]), dot(back, U[0]));
    for (let i = 0; i < n; i++) U[i] = rotateAbout(U[i], T[i], gap * (i / n));
    return U;
  }
  function rotateAbout(v, axis, ang) {
    const c = Math.cos(ang), s = Math.sin(ang);
    return add(add(mul(v, c), mul(cross(axis, v), s)), mul(axis, dot(axis, v) * (1 - c)));
  }

  // ------------------------------------------------------------------ the generator
  const N = 720;

  function settings(recipe) {
    const r = normalizeRecipe(recipe);
    const vessel = VESSELS[r.vessel], game = GAMES[vessel.game], I = r.intensity - 1, lad = LADDER[I];
    const shippedFloor = game.floor[I];
    // lab: a higher intensity never gets a wider corner floor than a lower one (Redline ships 178 / 205 / 175 / 160)
    const ladderFloor = Math.min.apply(null, game.floor.slice(0, I + 1));
    const open = r.open === null ? game.open : r.open, R = game.runs || RUNS;
    const edge = Math.max(30, game.halfWidth ? game.halfWidth[I] + 6 : 0);   // a road's kerbs stay inside the shell too
    return {
      r: r, vessel: vessel, game: game, gameId: vessel.game, I: I, lad: lad,
      runs: { count: Math.round(R.count[I] * r.straights * 2), len: R.len[I], ringKeep: R.ringKeep, apart: R.apart, startKeep: R.startKeep, gap: R.gap[I] },
      startStraight: game.startStraight || null,
      lapTarget: r.fit ? game.race[I] / (open ? 0.94 : game.laps[I]) : 0,
      wiggle: 1, shrink: 1, calm: 1,
      open: open,
      floor: ladderFloor * lerp(1.6, 0.6, r.tight),
      ladderFloor: ladderFloor,
      shippedFloor: shippedFloor,
      lo: game.shell[0] + edge, hi: game.shell[1] - edge,
      mouth: game.mouth[I],
      clear: Math.max(100, game.mouth[I] * 2.4),   // strand clearance; the I4 Skim Race track asserts >= 100 u
    };
  }

  function turnRate(vessel, speed) { return (vessel.turn + vessel.turnPerSpeed * speed) * DEG; }
  function turnRadius(vessel, speed) { return speed / turnRate(vessel, speed); }

  // A track has to be unlike itself: if the first try still maps onto itself too well, it is rebuilt more lopsided.
  const MIN_ASYMMETRY = 0.15;
  const solved = (S) => !!(S.lapTarget || S.runs.count || S.startStraight);
  // The rules a finished track breaks, by name. The page's checks, check.cjs and the retries all read this one list.
  function faults(t) {
    const s = t.stats, S = t.settings, out = [], bad = (is, name) => { if (is) out.push(name); };
    bad(!(s.asymmetry >= MIN_ASYMMETRY), 'asymmetry');
    bad(!(s.depth >= 0.12), 'depth');
    bad(!(s.minRadius >= s.floor * 0.93), 'floor');
    bad(!(s.minRadiusFine >= s.floor * 0.8), 'ripple');
    bad(s.shellMin < S.game.shell[0] - 1 || s.shellMax > S.game.shell[1] + 1, 'shell');
    bad(!(s.clearance >= S.clear * 0.8), 'clearance');
    bad(s.runs < s.runsAsked, 'runs');
    bad(s.lapTarget > 0 && Math.abs(s.lap / s.lapTarget - 1) > LAP_BAND, 'lap');
    bad(!!s.fellBack, 'fellBack');
    return out;
  }
  function generate(recipe) {
    const S = settings(recipe);
    let best = null;
    // later tries of a solved line also calm its small wriggle, which is what a wide corner floor cannot fit
    const tries = solved(S) ? [[0, 1], [1, 1], [1, 0.6], [2, 0.6], [2, 0.3], [3, 0.3], [3, 0.1], [4, 0.1]] : [[0, 1], [1, 1], [2, 1], [3, 1]];
    for (let k = 0; k < tries.length; k++) {
      const boost = tries[k][0];
      let t = null;
      try { t = build(Object.assign({}, S, { calm: tries[k][1] }), boost); } catch (e) { t = null; }
      // a build that folded up on itself (shorter than the shell's own girth, or not a number) is not a track
      if (!t || !(t.stats.lap > 5 * S.lo) || !isFinite(t.stats.asymmetry) || !isFinite(t.stats.minRadius)) continue;
      t.stats.rebuilt = k;
      if (solved(S)) {   // a solved line is tried again for any broken rule, and the try with the fewest is kept
        t.bad = faults(t).length;
        if (!best || t.bad < best.bad || (t.bad === best.bad && t.stats.asymmetry > best.stats.asymmetry && t.stats.asymmetry < MIN_ASYMMETRY)) best = t;
        if (!t.bad) break;
        continue;
      }
      if (!best || t.stats.asymmetry > best.stats.asymmetry) best = t;
      if (t.stats.asymmetry >= MIN_ASYMMETRY) break;
    }
    if (!best) {   // nothing held: fall back to the vessel's own default shape at this intensity, which is checked
      const d = defaultRecipe(S.r.vessel); d.intensity = S.r.intensity;
      best = build(settings(d), 0); best.stats.rebuilt = 0; best.stats.fellBack = true;
    }
    return best;
  }

  // Straight runs, a start straight and a held lap length pull against the corner floor and the shell, so they are
  // solved together (rope, below) instead of one after another. A recipe that asks for none of them skips it.
  function build(S, boost) {
    if (!solved(S)) { const s = shape(S, boost); return finish(s.P, S, s.rolls, []); }
    // a first line already near the length asked for: q shrinks the plan and its wriggle together
    let best = null, near = Infinity, lo = 0.1, hi = 1.6;
    for (let k = 0; k < (S.lapTarget ? 5 : 1); k++) {
      const q = k === 0 ? 1 : (lo + hi) / 2;
      const s = shape(Object.assign({}, S, { soft: true, wiggle: q, shrink: Math.min(1.12, 0.55 + 0.45 * q) }), boost);
      const L = lengthClosed(s.P), d = S.lapTarget ? Math.abs(L / S.lapTarget - 1) : 0;
      if (d < near) { near = d; best = s; }
      if (d < 0.06) break;
      if (L > S.lapTarget) hi = q; else lo = q;
    }
    const laid = rope(best.P, S, S.lapTarget || lengthClosed(best.P));
    return finish(laid.P, S, best.rolls, laid.runs);
  }

  // Where the straight runs go: the start straight round index 0, then the straightest stretches of the line that leave
  // room for the rest. In samples of P.
  function pickRuns(P, S, ds) {
    const n = P.length, SS = S.startStraight, R = S.runs, runs = [], slack = 30;
    const w = (i) => ((i % n) + n) % n;
    if (SS) runs.push({ a: -Math.ceil((SS[0] + slack) / ds), b: Math.ceil((SS[1] + slack) / ds), start: true });
    const L = Math.ceil((R.len + 2 * slack) / ds), apart = Math.ceil(R.apart / ds), slot = L + apart;
    const k0 = Math.ceil((SS ? R.startKeep[1] : 100) / ds), k1 = n - Math.ceil(R.startKeep[0] / ds) - (S.open ? Math.round(0.06 * n) : 0);
    const cost = [];
    for (let a = k0; a + L <= k1; a++) {
      const p = P[w(a)], d = norm(sub(P[w(a + L)], p)); let far = 0;
      for (let k = 1; k < L; k++) { const v = sub(P[w(a + k)], p); far = Math.max(far, len(sub(v, mul(d, dot(v, d))))); }
      cost.push([far, a]);
    }
    cost.sort((x, y) => x[0] - y[0]);
    const taken = [];
    cost.forEach((c) => {
      if (taken.length >= R.count || taken.some((q) => Math.abs(q - c[1]) < slot)) return;
      const all = taken.concat([c[1]]).sort((x, y) => x - y);
      let room = 0, from = k0;
      all.concat([k1 + apart]).forEach((a) => { room += Math.max(0, Math.floor((a - from) / slot)); from = a + slot; });
      if (room < R.count - all.length) return;             // a pick must not make the rest impossible
      taken.push(c[1]);
    });
    taken.sort((x, y) => x - y).forEach((a) => runs.push({ a: a, b: a + L, start: false }));
    return runs;
  }

  // The line as a rope of one fixed length: beads `ds` apart that keep their spacing, bend no tighter than the floor,
  // lie straight along the runs, stay inside the shell and keep strands apart. Swept a fixed number of times, so a recipe
  // always gives the same line; the page's checks say what a hard recipe could not meet. Flat arrays: this is the inner loop.
  const SWEEPS = 1000;
  function rope(P0, S, length) {
    const n = Math.round(clamp(length / clamp(S.floor * 0.16, 12, 20), 180, 600)), ds = length / n, B = resampleClosed(P0, n);
    const runs = pickRuns(B, S, ds), w = (i) => ((i % n) + n) % n;
    const X = new Float64Array(3 * n), F = new Float64Array(3 * n), free = new Uint8Array(n).fill(1);
    B.forEach((p, i) => { X[3 * i] = p[0]; X[3 * i + 1] = p[1]; X[3 * i + 2] = p[2]; });
    const floor = S.floor * 1.1;
    const spans = [1, 2, 4, 7, 11].filter((m) => m * ds < floor * 1.1).map((m) => [m, floor * (1 - Math.cos(m * ds / floor))]);
    const skip = Math.max(5, Math.ceil((S.clear * 3.2) / ds)), clear = S.clear;
    const push = (i, x, y, z, k) => { if (free[i]) { X[3 * i] += x * k; X[3 * i + 1] += y * k; X[3 * i + 2] += z * k; } };
    const hold = (on) => runs.forEach((q) => { for (let k = q.a; k <= q.b; k++) free[w(k)] = on ? 0 : 1; });
    // a run on its own best line, evenly: turned and moved as one piece
    const straighten = (q) => {
      const m = q.b - q.a; let cx = 0, cy = 0, cz = 0, lx = 0, ly = 0, lz = 0;
      for (let k = 0; k <= m; k++) {
        const i = 3 * w(q.a + k), t = k - m / 2;
        cx += X[i]; cy += X[i + 1]; cz += X[i + 2]; lx += X[i] * t; ly += X[i + 1] * t; lz += X[i + 2] * t;
      }
      cx /= m + 1; cy /= m + 1; cz /= m + 1;
      const l = Math.sqrt(lx * lx + ly * ly + lz * lz) || 1; lx /= l; ly /= l; lz /= l;
      const along = cx * lx + cy * ly + cz * lz, fx = cx - lx * along, fy = cy - ly * along, fz = cz - lz * along;
      const f = Math.sqrt(fx * fx + fy * fy + fz * fz);
      if (f < S.lo && f > 1e-6) { const g = (S.lo - f) / f; cx += fx * g; cy += fy * g; cz += fz * g; }   // clear of the nucleus all along
      for (let k = 0; k <= m; k++) { const i = 3 * w(q.a + k), t = (k - m / 2) * ds; X[i] = cx + lx * t; X[i + 1] = cy + ly * t; X[i + 2] = cz + lz * t; }
    };
    // a bead may stand off the middle of its neighbours by no more than the floor's own sagitta, at every span
    const bends = (back) => {
      for (let q = 0; q < spans.length; q++) {
        const m = spans[q][0], sag = spans[q][1];
        for (let k = 0; k < n; k++) {
          const i = back ? n - 1 - k : k, a = i - m < 0 ? i - m + n : i - m, b = i + m >= n ? i + m - n : i + m;
          const x = X[3 * i] - (X[3 * a] + X[3 * b]) / 2, y = X[3 * i + 1] - (X[3 * a + 1] + X[3 * b + 1]) / 2, z = X[3 * i + 2] - (X[3 * a + 2] + X[3 * b + 2]) / 2;
          const h2 = x * x + y * y + z * z;
          if (h2 <= sag * sag) continue;
          const mass = free[i] + (free[a] + free[b]) / 4;
          if (!mass) continue;
          const g = (1 - sag / Math.sqrt(h2)) * 0.8 / mass;
          push(i, x, y, z, -g); push(a, x, y, z, g / 2); push(b, x, y, z, g / 2);
        }
      }
    };
    let near = [];
    for (let it = 0; it < SWEEPS; it++) {
      const settle = clamp((it / SWEEPS - 0.7) / 0.3, 0, 1);   // at the end the bends have the last word
      // strands apart: the close pairs are looked up now and then, and pushed every sweep
      if (it % 25 === 0) {
        near = []; const lim = clear * clear * 1.7;
        for (let i = 0; i < n; i++) for (let j = i + skip; j < n && n - j + i >= skip; j++) {
          const x = X[3 * i] - X[3 * j], y = X[3 * i + 1] - X[3 * j + 1], z = X[3 * i + 2] - X[3 * j + 2];
          if (x * x + y * y + z * z < lim) near.push(i, j);
        }
      }
      for (let k = 0; k < near.length; k += 2) {
        const i = near[k], j = near[k + 1], x = X[3 * i] - X[3 * j], y = X[3 * i + 1] - X[3 * j + 1], z = X[3 * i + 2] - X[3 * j + 2], d = Math.sqrt(x * x + y * y + z * z);
        if (d < clear && d > 1e-6) { const g = (clear - d) / d * 0.15; push(i, x, y, z, g); push(j, x, y, z, -g); }
      }
      // ripples: a fourth-order fairing, which takes out a wriggle of a few beads and leaves a real bend alone
      if (settle < 1) {
        for (let i = 0; i < n; i++) {
          const a = 3 * w(i - 2), b = 3 * w(i - 1), c = 3 * w(i + 1), d = 3 * w(i + 2);
          for (let x = 0; x < 3; x++) F[3 * i + x] = X[a + x] - 4 * X[b + x] + 6 * X[3 * i + x] - 4 * X[c + x] + X[d + x];
        }
        for (let i = 0; i < n; i++) push(i, F[3 * i], F[3 * i + 1], F[3 * i + 2], -0.08 * (1 - settle));
      }
      // spacing
      for (let k = 0; k < n; k++) {
        const i = it % 2 ? n - 1 - k : k, j = i + 1 === n ? 0 : i + 1;
        const x = X[3 * j] - X[3 * i], y = X[3 * j + 1] - X[3 * i + 1], z = X[3 * j + 2] - X[3 * i + 2], d = Math.sqrt(x * x + y * y + z * z) || 1e-6;
        const g = (d - ds) / d / Math.max(1, free[i] + free[j]) * (1 - 0.95 * settle);
        push(i, x, y, z, g); push(j, x, y, z, -g);
      }
      // the shell
      for (let i = 0; i < n; i++) {
        const x = X[3 * i], y = X[3 * i + 1], z = X[3 * i + 2], r = Math.sqrt(x * x + y * y + z * z) || 1;
        if (r < S.lo) push(i, x, y, z, (S.lo - r) / r); else if (r > S.hi) push(i, x, y, z, (S.hi - r) / r);
      }
      // the runs are put on their lines, then held still while the line beside them takes the correction: a run put back
      // after the bends would leave a kink at each end
      const held = it >= SWEEPS * 0.92;
      if (!held) runs.forEach(straighten);
      bends(it % 2 === 1);
      if (it > SWEEPS * 0.3) {
        if (!held) { runs.forEach(straighten); hold(true); }
        bends(it % 2 === 0); bends(it % 2 === 1);
        if (it + 1 < SWEEPS * 0.92) hold(false);
      }
    }
    // back to the generator's own sampling, bead 0 still index 0; the runs keep their place along the lap
    const P = []; for (let i = 0; i < n; i++) P.push([X[3 * i], X[3 * i + 1], X[3 * i + 2]]);
    return { P: resampleClosed(catmullClosed(P, 6), N), runs: runs.map((q) => ({ from: q.a / n, to: q.b / n, start: q.start })) };
  }

  // A plain smoothing over about `width` u of line. It cannot fold a loop up the way rounding off corners one by one can.
  function soften(P, width, inPlace) {
    const n = P.length, h = Math.max(1, Math.round(width / (lengthClosed(P) / n) / 2));
    let Q = P;
    for (let pass = 0; pass < 3; pass++) {
      const R = new Array(n); let c = [0, 0, 0];
      for (let k = -h; k <= h; k++) c = add(c, Q[(k + n) % n]);
      for (let i = 0; i < n; i++) { R[i] = mul(c, 1 / (2 * h + 1)); c = add(sub(c, Q[(i - h + n) % n]), Q[(i + h + 1) % n]); }
      Q = R;
    }
    return inPlace ? Q : resampleClosed(Q, n);
  }

  // Smooth only where the line bends harder than the floor, over a wider and wider stretch until it does not: the first
  // line of the rope. A hairpin too sharp for the vessel opens into a wide one, and the rest of the line keeps its shape.
  function unbend(P0, floor) {
    const whole = lengthClosed(P0);
    let P = P0;
    for (let step = 0, width = floor * 0.35; step < 26; step++, width *= 1.09) {
      const n = P.length, ds = lengthClosed(P) / n, m = Math.max(1, Math.round(floor * 0.3 / ds));
      const K = curvatures(P, m), reach = Math.max(2, Math.round(width * 1.2 / ds)), W = new Float64Array(n);
      let over = false;
      for (let i = 0; i < n; i++) if (K[i] * floor > 1.02) {
        over = true;
        for (let d = -reach; d <= reach; d++) { const j = (i + d + n) % n, u = 1 - Math.abs(d) / (reach + 1), g = u * u * (3 - 2 * u); if (g > W[j]) W[j] = g; }
      }
      if (!over) break;
      const soft = soften(P, width, true);
      const next = resampleClosed(P.map((p, i) => mix3(p, soft[i], W[i])), n);
      if (lengthClosed(next) < whole * 0.65) break;        // a loop can slip off the nucleus and shrink to nothing: stop first
      P = next;
    }
    return P;
  }

  function shape(S, boost) {
    const rounded = (P, iters) => (S.soft ? unbend(P, S.floor) : relaxToFloor(P, S.floor, iters));
    const r = S.r, lad = S.lad;
    const rng = mulberry32((r.seed * 2654435761) ^ hashStr(r.base));
    const base = outline2D(r.base, rng, S.game, r.intensity);
    const B = base.length;
    const baseT = tangents(base);
    const w = r.windings;

    // seeded harmonics. Frequencies are chosen so no two windings and no two halves of a lap get the same shape.
    const cornerAmp = (0.2 + 0.05 * boost) * r.corners * lad.corners * S.wiggle * S.calm + 0.03 * boost * S.calm;
    const heightAmp = 72 * DEG * r.height * lad.height * lerp(0.75, 1, Math.min(1, S.wiggle));   // height is latitude on the cell's shell: at 1 the track swings 72 deg off its plane
    const H = [], C = [], W = [];
    // the first harmonic only tilts the loop, so the second and third carry the height: they are what takes a track off its plane
    const HW = [0.4, 1.0, 0.85, 0.5, 0.35, 0.25, 0.18];
    for (let k = 1; k <= 7; k++) H.push([k, (0.45 + 0.55 * rng()) * HW[k - 1] * (k > 3 ? S.calm : 1), rng() * TAU]);
    const hNorm = 1 / (0.62 * H.reduce((x, h) => x + h[1], 0));
    for (let k = 0; k < 6; k++) C.push([w * 2 + 1 + k * 2 + (k % 2), (0.4 + 0.6 * rng()) / (1 + k * 0.35), rng() * TAU]);
    for (let j = 1; j < Math.max(2, w + 1); j++) W.push([j, 0.5 + 0.5 * rng(), rng() * TAU, rng() * TAU]);
    const tiltAx = rng() * TAU, tilt = (0.25 + 0.5 * rng()) * r.height;   // the whole plan leans, so no axis of the cell is "up"

    const planR = lerp(S.lo + 60, S.hi - 40, 0.2 + 0.6 * r.size) / (w > 1 ? 1.08 : 1.0) * S.shrink;
    // the loop is always lopsided: an egg (1), an oval (2) and a three-cornered term (3) at unrelated phases share no symmetry
    const lop = 0.17 + 0.07 * boost, lopPh = rng() * TAU, lopPh2 = rng() * TAU, lopPh3 = rng() * TAU;
    let P = new Array(N);
    for (let i = 0; i < N; i++) {
      const t = i / N, u = frac(w * t) * B, i0 = Math.floor(u) % B, f = u - Math.floor(u);
      const b = mix3(base[i0], base[(i0 + 1) % B], f), bt = baseT[i0];
      const nrm = [bt[2], 0, -bt[0]];                       // in-plane normal of the base outline
      let lat = 0, y = 0, breathe = clamp(1 + lop * (0.5 * Math.sin(TAU * t + lopPh) + 0.7 * Math.sin(2 * TAU * t + lopPh2) + 0.55 * Math.sin(3 * TAU * t + lopPh3)), 0.5, 1.6);
      C.forEach((c) => { lat += c[1] * Math.sin(TAU * c[0] * t + c[2]); });
      H.forEach((h) => { y += hNorm * h[1] * Math.sin(TAU * h[0] * t + h[2]); });
      if (w > 1) W.forEach((m) => { breathe += 0.16 * m[1] * Math.sin(TAU * m[0] * t + m[2]); y += (0.5 / w) * (0.5 + r.height) * m[1] * Math.sin(TAU * m[0] * t + m[3]); });
      const qx = (b[0] + nrm[0] * lat * cornerAmp) * breathe, qz = (b[2] + nrm[2] * lat * cornerAmp) * breathe;
      const la = clamp(y * heightAmp, -80 * DEG, 80 * DEG), rho = Math.hypot(qx, qz);
      let p = [qx * Math.cos(la), rho * Math.sin(la), qz * Math.cos(la)];
      p = rotateAbout(p, [Math.cos(tiltAx), 0, Math.sin(tiltAx)], tilt);
      P[i] = mul(p, planR);
    }
    if (S.calm < 1) P = soften(resampleClosed(P, N), S.floor * (1 - S.calm));
    P = resampleClosed(clampToShell(P, S.lo, S.hi), N);
    P = rounded(P, 60);

    // the start line goes on the straightest stretch of the bare loop
    const ds0 = lengthClosed(P) / N;
    const K0 = curvatures(P, Math.max(2, Math.round(40 / ds0)));
    const win = Math.round(N * 0.035);
    let bestI = 0, bestV = Infinity, run = 0;
    for (let i = -win; i <= win; i++) run += K0[(i + N) % N];
    for (let i = 0; i < N; i++) {
      if (run < bestV) { bestV = run; bestI = i; }
      run += K0[(i + win + 1) % N] - K0[(i - win + N) % N];
    }
    P = P.slice(bestI).concat(P.slice(0, bestI));

    // pieces: a displacement in the track's own frame over a window of the lap
    const T1 = tangents(P), U1 = frames(P, T1);
    const lap0 = lengthClosed(P), rolls = [];
    const D = P.map(() => [0, 0, 0]);
    r.pieces.forEach((pc, pi) => {
      const prng = mulberry32(r.seed * 31 + pi * 977 + hashStr(pc.type));
      const size = clamp(pc.size * lad.pieces * S.wiggle * lerp(0.4, 1, S.calm), 0.05, 1.2);
      const span = clamp(lerp(260, 900, size) * (pc.type === 'switchback' ? 1.5 : pc.type === 'hairpin' ? 0.75 : 1), 200, lap0 * 0.2);
      const half = Math.max(4, Math.round((span / lap0) * N * 0.5));
      const c = Math.round(pc.at * N);
      const sign = prng() < 0.5 ? -1 : 1, ph = prng() * TAU;
      if (pc.type === 'roll') { rolls.push({ c: c, half: half, turns: sign }); return; }
      for (let d = -half; d <= half; d++) {
        const i = (c + d + N) % N, u = (d + half) / (2 * half);            // 0..1 across the window
        const win2 = Math.sin(Math.PI * u) * Math.sin(Math.PI * u);
        const Tn = T1[i], Up = U1[i], Rt = cross(Tn, Up);
        let side = 0, up = 0, fwd = 0;
        if (pc.type === 'chicane') side = sign * win2 * span * 0.11 * Math.sin(TAU * 1.5 * Math.pow(u, 1.15));
        else if (pc.type === 'hairpin') side = sign * Math.pow(Math.sin(Math.PI * u), 4) * span * 0.42;
        else if (pc.type === 'switchback') side = sign * win2 * span * lerp(0.08, 0.2, u) * Math.sin(TAU * 1.5 * Math.pow(u, 0.85) + 0.3);
        else if (pc.type === 'climb') up = win2 * span * 0.28;
        else if (pc.type === 'dive') up = -win2 * span * 0.28;
        else if (pc.type === 'corkscrew') {
          const turns = 2.25, rad = span * lerp(0.05, 0.13, u) * Math.sin(Math.PI * u);   // a widening spiral: no two turns alike
          const a = TAU * turns * Math.pow(u, 1.2) + ph;
          side = Math.cos(a) * rad; up = Math.sin(a) * rad * sign;
        } else if (pc.type === 'loop') {
          const rad = span * 0.26, a = TAU * u;
          up = rad * (1 - Math.cos(a)); fwd = rad * Math.sin(a) * 1.05; side = sign * span * 0.1 * (u - 0.5) * Math.sin(Math.PI * u);
        }
        D[i] = add(D[i], add(add(mul(Rt, side), mul(Up, up)), mul(Tn, fwd)));
      }
    });
    P = P.map((p, i) => add(p, D[i]));

    // settle: inside the shell, strands apart, no corner under the floor
    for (let round = 0; round < 3; round++) {
      P = clampToShell(P, S.lo, S.hi);
      P = weave(resampleClosed(P, N), S.clear, false);
      P = rounded(P, round === 2 ? 160 : 60);
      if (S.soft) break;                          // the rope settles the rest
      if (S.floor * 0.3 > FINE_SPAN * 1.5) P = relaxToFloor(P, S.floor, round === 2 ? 120 : 40, FINE_SPAN);
    }
    // the pieces moved arc length about, so bring index 0 back to where the start was
    P = resampleClosed(P, N);
    return { P: P, rolls: rolls };
  }

  // frames, bank, measures
  function finish(P, S, rolls, runs) {
    const r = S.r, lad = S.lad, vessel = S.vessel;
    const T = tangents(P);
    const U0 = frames(P, T);
    const lap = lengthClosed(P), ds = lap / N;
    const m = Math.max(2, Math.round((S.floor * 0.3) / ds));
    const K = curvatures(P, m);
    // curvature vector (toward the inside of the bend), for banking and for "inside of the corner"
    const KV = new Array(N);
    for (let i = 0; i < N; i++) {
      const a = P[(i - m + N) % N], c = P[(i + m) % N];
      const mid = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2];
      let v = sub(mid, P[i]);
      v = sub(v, mul(T[i], dot(v, T[i])));
      KV[i] = len(v) > 1e-9 ? mul(norm(v), K[i]) : [0, 0, 0];
    }
    const twist = clamp(r.twist * lad.twist, 0, 1.4);
    const rollH = [];
    const trng = mulberry32(r.seed * 7 + 13);
    for (let k = 1; k <= 3; k++) rollH.push([k + 1, (0.5 + 0.5 * trng()) / k, trng() * TAU]);
    const U = new Array(N), bank = new Float64Array(N);
    for (let i = 0; i < N; i++) {
      // lean into the bend, then add the seeded roll and any barrel rolls
      let up = norm(add(U0[i], mul(KV[i], S.floor * 1.1 * twist)));
      let ang = 0;
      rollH.forEach((h) => { ang += h[1] * Math.sin(TAU * h[0] * (i / N) + h[2]); });
      ang *= twist * 0.55;
      rolls.forEach((ro) => {
        let d = i - ro.c; if (d > N / 2) d -= N; if (d < -N / 2) d += N;
        const u = clamp((d + ro.half) / (2 * ro.half), 0, 1);
        ang += ro.turns * TAU * (u * u * (3 - 2 * u));
      });
      up = rotateAbout(up, T[i], ang);
      up = norm(sub(up, mul(T[i], dot(up, T[i]))));
      U[i] = up;
      bank[i] = Math.atan2(dot(cross(U0[i], up), T[i]), dot(U0[i], up));
    }

    // turn and climb as the pilot feels them: curvature split along the ribbon's right and up
    const turn = new Float64Array(N), climb = new Float64Array(N);
    // right = up x forward: Unity's left-handed axes, so a positive turn is a turn to the pilot's right in the game
    for (let i = 0; i < N; i++) { const R = cross(U[i], T[i]); turn[i] = dot(KV[i], R); climb[i] = dot(KV[i], U[i]); }

    // par speed: as fast as the turn rate allows through each point, with the hull's 1.5/s speed easing as accel
    const speedOf = (cap) => {
      const v = new Float64Array(N);
      for (let i = 0; i < N; i++) {
        let lim = cap;
        if (K[i] > 1e-6) {
          // v = w(v) / k  with  w = turn + turnPerSpeed v   =>   v = turn / (k - turnPerSpeed)
          const k = K[i], den = k - vessel.turnPerSpeed * DEG;
          if (den > 1e-6) lim = Math.min(cap, (vessel.turn * DEG) / den);
        }
        v[i] = Math.max(vessel.cruise * 0.5, lim);
      }
      const acc = cap * 0.75;   // lab: speed eases at 1.5/s (VesselTransformer LERP_AMOUNT), about half the top in a second
      for (let pass = 0; pass < 2; pass++) {
        for (let i = 0; i < N; i++) { const j = (i + 1) % N; v[j] = Math.min(v[j], Math.sqrt(v[i] * v[i] + 2 * acc * ds)); }
        for (let i = N - 1; i >= 0; i--) { const j = (i + 1) % N; v[i] = Math.min(v[i], Math.sqrt(v[j] * v[j] + 2 * acc * 1.6 * ds)); }
      }
      let time = 0;
      for (let i = 0; i < N; i++) time += ds / v[i];
      return { v: v, time: time };
    };
    const fast = speedOf(vessel.top), slow = speedOf(vessel.cruise);
    const parLap = fast.time / lad.pace;   // lab: the bar is a share of the vessel flown flat out, and the share rises with intensity

    // corners: runs of the lap that bend harder than a gentle sweep
    const corners = [];
    const kGate = 1 / (S.floor * 3.2);
    let i0 = -1;
    const startScan = (() => { for (let i = 0; i < N; i++) if (K[i] < kGate) return i; return 0; })();
    for (let q = 0; q <= N; q++) {
      const i = (startScan + q) % N, on = K[i] >= kGate && q < N;
      if (on && i0 < 0) i0 = q;
      if (!on && i0 >= 0) {
        let peak = 0, pi = i0, ang = 0;
        for (let k = i0; k < q; k++) { const j = (startScan + k) % N; ang += K[j] * ds; if (K[j] > peak) { peak = K[j]; pi = j; } }
        if (ang / DEG >= 12) corners.push({ i: pi, at: pi / N, turn: ang / DEG, radius: 1 / peak, inside: norm(KV[pi]) });
        i0 = -1;
      }
    }
    corners.sort((a, b) => a.i - b.i);

    let minR = Infinity, rMin = Infinity, rMax = 0;
    // the short scale too: a ripple is a bend. At 2 to 3 samples this measure carries about a tenth of noise from resampling
    const Kf = curvatures(P, Math.max(1, Math.round(FINE_SPAN / ds)));
    let minRFine = Infinity;
    for (let i = 0; i < N; i++) if (Kf[i] > 1e-9) minRFine = Math.min(minRFine, 1 / Kf[i]);
    for (let i = 0; i < N; i++) { if (K[i] > 1e-9) minR = Math.min(minR, 1 / K[i]); const rr = len(P[i]); rMin = Math.min(rMin, rr); rMax = Math.max(rMax, rr); }

    const openGap = S.open ? 0.06 : 0;
    const laps = S.open ? 1 : S.game.laps[S.I];
    const lapsForShipped = S.open ? 1 : clamp(Math.round(S.game.race[S.I] / lap), 1, 12);   // lab: laps that would keep today's race length
    const track = {
      n: N, pts: P, tan: T, up: U, lap: lap, ds: ds, K: K, turn: turn, climb: climb, bank: bank,
      speed: fast.v, corners: corners, open: S.open, endAt: 1 - openGap,
      settings: S, runs: runs || [],
      stats: {
        lapTarget: S.lapTarget, runs: (runs || []).filter((q) => !q.start).length, runsAsked: S.runs.count,
        straightShare: (() => { let c = 0; for (let i = 0; i < N; i++) if (Kf[i] < 1 / 1500) c++; return c / N; })(),
        lap: lap, laps: laps, lapsForShipped: lapsForShipped,
        raceLength: lap * (1 - openGap) * laps, shippedRace: S.game.race[S.I],
        floor: S.floor, shippedFloor: S.shippedFloor, minRadius: minR, minRadiusFine: minRFine,
        corners: corners.length,
        longestBend: corners.reduce((a, c) => Math.max(a, c.turn), 0),
        parLap: parLap, parRace: parLap * (1 - openGap) * laps,
        fastLap: fast.time, cruiseLap: slow.time, pace: lad.pace,
        needSpeed: lap / parLap,
        shellMin: rMin, shellMax: rMax,
        cruiseCircle: turnRadius(vessel, vessel.cruise), topCircle: turnRadius(vessel, vessel.top),
      },
    };
    Object.assign(track.stats, symmetry(P), depth(P), { clearance: clearance(P, S.clear) });
    track.stats.climbTotal = (() => { let c = 0; for (let i = 0; i < N; i++) c += Math.abs(len(P[(i + 1) % N]) - len(P[i])); return c; })();
    track.objects = placeObjects(track);
    track.gates = track.objects.filter((o) => o.kind === 'gate' || o.kind === 'ring');
    return track;
  }

  // ------------------------------------------------------------------ measures
  // Symmetry. Lay the track over itself every way a symmetry could: started somewhere else along the lap (a rotation),
  // flown backward, or mirrored, each time turned to the best fit. The miss is how far apart the two copies stay, on
  // average, as a share of the track's own radius. 0 = the track maps onto itself exactly. A second pass does the same
  // for every pair of stretches of the lap, to catch a stretch that repeats.
  function bestFitMiss(A, Bm, n, energy) {
    // A and Bm are centred point lists; returns the rms miss after the best proper rotation, and after the best mirror
    const m = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
    for (let i = 0; i < n; i++) { const a = A[i], b = Bm[i]; for (let x = 0; x < 3; x++) for (let y = 0; y < 3; y++) m[x][y] += a[x] * b[y]; }
    const mtm = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
    for (let x = 0; x < 3; x++) for (let y = 0; y < 3; y++) for (let k = 0; k < 3; k++) mtm[x][y] += m[k][x] * m[k][y];
    const ev = eig3(mtm).map((e) => Math.sqrt(Math.max(0, e)));
    const det = m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]);
    const sg = det >= 0 ? 1 : -1;
    const proper = Math.sqrt(Math.max(0, energy - 2 * (ev[0] + ev[1] + sg * ev[2])) / n);
    const mirror = Math.sqrt(Math.max(0, energy - 2 * (ev[0] + ev[1] - sg * ev[2])) / n);
    return [proper, mirror];
  }
  function symmetry(P) {
    const M = 120, Q = resampleClosed(P, M);
    let c = [0, 0, 0];
    Q.forEach((p) => { c = add(c, p); }); c = mul(c, 1 / M);
    const A = Q.map((p) => sub(p, c));
    let e = 0; A.forEach((p) => { e += dot(p, p); });
    const rms = Math.sqrt(e / M) || 1;
    let rot = Infinity, mir = Infinity;
    const Bf = new Array(M), Br = new Array(M);
    for (let lag = 0; lag < M; lag++) {
      for (let i = 0; i < M; i++) { Bf[i] = A[(i + lag) % M]; Br[i] = A[((lag - i) % M + M) % M]; }
      const f = bestFitMiss(A, Bf, M, 2 * e), rv = bestFitMiss(A, Br, M, 2 * e);
      if (lag >= M * 0.06 && lag <= M * 0.94) rot = Math.min(rot, f[0]);   // the same way round, turned
      rot = Math.min(rot, rv[0]);                                           // flown backward, turned
      mir = Math.min(mir, f[1], rv[1]);                                     // mirrored
    }
    // repeats: two stretches of 14% of the lap that are the same shape (straight stretches do not count)
    const Wn = Math.round(M * 0.14), wins = [];
    for (let i = 0; i < M; i += 2) {
      const pts = []; let wc = [0, 0, 0];
      for (let k = 0; k < Wn; k++) { pts.push(Q[(i + k) % M]); wc = add(wc, pts[k]); }
      wc = mul(wc, 1 / Wn);
      const ctr = pts.map((p) => sub(p, wc));
      let en = 0; const cov = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
      ctr.forEach((p) => { en += dot(p, p); for (let x = 0; x < 3; x++) for (let y = 0; y < 3; y++) cov[x][y] += p[x] * p[y]; });
      const ev = eig3(cov);
      wins.push({ i: i, ctr: ctr, rev: ctr.slice().reverse(), en: en, bend: Math.sqrt(Math.max(0, ev[1] + ev[2]) / Wn), span: Math.sqrt(Math.max(0, ev[0]) / Wn) });
    }
    let rep = Infinity;
    for (let a = 0; a < wins.length; a++) for (let b = a + 1; b < wins.length; b++) {
      const wa = wins[a], wb = wins[b], gap = Math.min(wb.i - wa.i, M - (wb.i - wa.i));
      if (gap < Wn) continue;
      if (wa.bend < wa.span * 0.12 || wb.bend < wb.span * 0.12) continue;
      const f = bestFitMiss(wa.ctr, wb.ctr, Wn, wa.en + wb.en)[0], rv = bestFitMiss(wa.ctr, wb.rev, Wn, wa.en + wb.en)[0];
      rep = Math.min(rep, Math.min(f, rv) / ((wa.bend + wb.bend) / 2));
    }
    if (!isFinite(rep)) rep = 1;
    if (!isFinite(rot)) rot = 0;
    return { symRotate: rot / rms, symMirror: mir / rms, symRepeat: Math.min(1, rep), asymmetry: Math.min(rot, mir) / rms };
  }

  // Depth: how far the track is from lying in one plane. 0 = flat, 1 = as deep as it is wide.
  function depth(P) {
    const n = P.length; let c = [0, 0, 0];
    P.forEach((p) => { c = add(c, p); }); c = mul(c, 1 / n);
    const m = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
    P.forEach((p) => { const d = sub(p, c); for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) m[a][b] += d[a] * d[b] / n; });
    const ev = eig3(m);
    return { depth: Math.sqrt(Math.max(0, ev[2]) / Math.max(1e-9, ev[0])), spread: Math.sqrt(Math.max(0, ev[1]) / Math.max(1e-9, ev[0])) };
  }
  function eig3(m) {   // eigenvalues of a symmetric 3x3, largest first
    const p1 = m[0][1] * m[0][1] + m[0][2] * m[0][2] + m[1][2] * m[1][2];
    const q = (m[0][0] + m[1][1] + m[2][2]) / 3;
    const p2 = Math.pow(m[0][0] - q, 2) + Math.pow(m[1][1] - q, 2) + Math.pow(m[2][2] - q, 2) + 2 * p1;
    const p = Math.sqrt(p2 / 6) || 1e-12;
    const b = m.map((row, i) => row.map((v, j) => (v - (i === j ? q : 0)) / p));
    const detB = b[0][0] * (b[1][1] * b[2][2] - b[1][2] * b[2][1]) - b[0][1] * (b[1][0] * b[2][2] - b[1][2] * b[2][0]) + b[0][2] * (b[1][0] * b[2][1] - b[1][1] * b[2][0]);
    const phi = Math.acos(clamp(detB / 2, -1, 1)) / 3;
    const e1 = q + 2 * p * Math.cos(phi), e3 = q + 2 * p * Math.cos(phi + TAU / 3);
    return [e1, 3 * q - e1 - e3, e3];
  }

  // the closest two strands of the track come to each other
  function clearance(P, clear) {
    const n = P.length, ds = lengthClosed(P) / n, skip = Math.max(8, Math.ceil((clear * 3.2) / ds));
    let best = Infinity;
    for (let i = 0; i < n; i += 2) for (let j = i + skip; j < n; j += 2) {
      if (n - j + i < skip) break;
      const d = dist(P[i], P[j]); if (d < best) best = d;
    }
    return best;
  }

  // ------------------------------------------------------------------ objects
  function at(track, f) {   // position and frame at a lap fraction
    const x = frac(f) * track.n, i = Math.floor(x) % track.n, j = (i + 1) % track.n, t = x - Math.floor(x);
    const pos = mix3(track.pts[i], track.pts[j], t), fwd = norm(mix3(track.tan[i], track.tan[j], t));
    let up = norm(mix3(track.up[i], track.up[j], t)); up = norm(sub(up, mul(fwd, dot(up, fwd))));
    return { pos: pos, fwd: fwd, up: up, right: cross(up, fwd), i: i };
  }

  function layerState(S, def) {
    const o = S.r.layers[def.id] || {};
    return { on: o.on === undefined ? !!def.on[S.I] : o.on, amount: o.amount === undefined ? 1 : o.amount };
  }

  function placeObjects(track) {
    const S = track.settings, I = S.I, r = S.r, out = [];
    const end = track.endAt, lap = track.lap;
    const put = (layer, kind, f, side, lift, size, extra) => {
      const a = at(track, f);
      const pos = add(add(a.pos, mul(a.right, side || 0)), mul(a.up, lift || 0));
      out.push(Object.assign({ layer: layer, kind: kind, at: frac(f), side: side || 0, lift: lift || 0, pos: pos, fwd: a.fwd, up: a.up, size: size }, extra || {}));
    };
    const insideOf = (f) => {   // unit vector toward the inside of the bend at f, in the ribbon's side/up terms
      const a = at(track, f), kv = [track.turn[a.i], track.climb[a.i]], l = Math.hypot(kv[0], kv[1]);
      return l > 1e-7 ? [kv[0] / l, kv[1] / l] : [1, 0];
    };

    // stations: where the gates (or the Skim Race anchors) go. Corners first, then the long gaps between them.
    const defs = LAYERS[S.gameId];
    const stationDef = defs.find((d) => d.rule === 'gates' && d.kind === 'gate') || defs.find((d) => d.rule === 'anchors');
    const amt = stationDef ? layerState(S, stationDef).amount : 1;
    const want = Math.max(3, Math.round((S.game.leg ? (lap * end) / S.game.leg : S.game.stations[I]) * amt));
    let stations = [];
    if (S.gameId !== 'skimrace') {
      const minLeg = Math.min(380, lap * end / (want + 1)) / lap;
      // no station on a straight run or within the game's keep of it: the run is there to be dressed
      const keep = (S.runs.ringKeep + 14) / lap, dressed = track.runs.filter((q) => !q.start).map((q) => [q.from + 30 / lap - keep, q.to - 30 / lap + keep]);
      const clearOf = (x) => dressed.every((q) => x <= q[0] || x >= q[1]);
      track.corners.slice().sort((a, b) => b.turn - a.turn).forEach((c) => {
        if (stations.length >= want || c.at > end - 0.01 || c.at < 0.02 || !clearOf(c.at)) return;
        if (stations.every((s) => Math.min(Math.abs(s - c.at), 1 - Math.abs(s - c.at)) >= minLeg)) stations.push(c.at);
      });
      stations.push(0);
      if (track.open) stations.push(end);
      let guard = 0;
      while (stations.length < want + (track.open ? 1 : 0) && guard++ < 200) {   // fill the longest gap
        stations.sort((a, b) => a - b);
        // the place farthest from every station, off the runs; with no runs that is the middle of the longest gap
        let bestAt = -1, g = 0;
        for (let i = 0; i < stations.length; i++) {
          const from = stations[i], nxt = i + 1 < stations.length ? stations[i + 1] : (track.open ? from : stations[0] + 1), mid = (from + nxt) / 2;
          if (!dressed.length) { if (nxt - from > g) { g = nxt - from; bestAt = from + g / 2; } continue; }
          [mid].concat(dressed.reduce((x, q) => x.concat(q), [])).forEach((x) => {
            const d = Math.min(x - from, nxt - x);
            if (d > g + 1e-9 && clearOf(x)) { g = d; bestAt = x; }
          });
        }
        if (g * lap < (dressed.length ? 80 : 2 * 180)) break;
        stations.push(frac(bestAt));
      }
      stations.sort((a, b) => a - b);
    } else {
      for (let k = 0; k < want; k++) stations.push((k + 0.5) / want * end);
    }
    track.stations = stations;
    const legs = stations.map((s, k) => {
      const nxt = k + 1 < stations.length ? stations[k + 1] : (track.open ? null : stations[0] + 1);
      return nxt === null ? null : { from: s, to: nxt, k: k };
    }).filter(Boolean);

    defs.forEach((def) => {
      const st = layerState(S, def);
      if (!st.on) return;
      const rng = mulberry32(r.seed * 131 + hashStr(def.id) + I * 17);
      const count = Math.round((def.count[I] || 0) * st.amount);
      const sideOf = (k) => (def.sideBy ? def.sideBy[I] : def.side ? lerp(def.side[0], def.side[1], rng()) : 0);
      if (def.rule === 'ribbon') { out.push({ layer: def.id, kind: 'ribbon', at: 0, every: def.every, plate: def.plate, halfWidth: def.halfWidth ? def.halfWidth[I] : null }); return; }
      if (def.rule === 'gates' && def.kind === 'gate') { stations.forEach((s, k) => put(def.id, 'gate', s, 0, 0, S.mouth, { index: k })); return; }
      if (def.rule === 'anchors') {
        stations.forEach((s, k) => {
          if (def.kind === 'ring') put(def.id, 'ring', s, 0, track.settings.vessel.reach, S.mouth, { index: k });
          else put(def.id, def.kind, s + (lerp(-def.along, def.along, rng()) / lap), (k % 2 ? -1 : 1) * sideOf(k), track.settings.vessel.reach, S.mouth * 0.8);
        });
        return;
      }
      if (def.rule === 'gates') {   // doors, keys, block fields: tied to every nth gate
        const nth = Math.max(1, Math.round((def.everyNth ? def.everyNth[I] : 1) / Math.max(0.34, st.amount)));
        stations.forEach((s, k) => {
          if (k === 0 || k % nth !== nth - 1 && nth > 1) return;
          const prev = stations[k - 1], leg = (s - prev) * lap;
          const back = def.backLeg ? leg * def.backLeg : def.back || 0;
          put(def.id, def.kind, s - back / lap, 0, 0, S.mouth, { gate: k });
        });
        return;
      }
      if (def.rule === 'gateInside' || def.rule === 'gateExit') {
        stations.forEach((s, k) => {
          if (def.rule === 'gateInside') { const ins = insideOf(s); put(def.id, def.kind, s, ins[0] * def.inset, ins[1] * def.inset, 16, { gate: k }); }
          else for (let d = 0; d < Math.round(6 * st.amount); d++) put(def.id, def.kind, s + lerp(def.from, def.to, d / 5) / lap, 0, 0, 3, { gate: k });
        });
        return;
      }
      if (def.rule === 'apexInside' || def.rule === 'apexOutside') {
        let cs = track.corners.filter((c) => c.turn >= (def.minTurn || 0) && c.at < end);
        if (def.tightest) cs = cs.slice().sort((a, b) => a.radius - b.radius).slice(0, count);
        cs.forEach((c, k) => {
          const ins = insideOf(c.at), sgn = def.rule === 'apexInside' ? 1 : -1;
          put(def.id, def.kind, c.at, ins[0] * def.inset * sgn, ins[1] * def.inset * sgn, def.kind === 'moon' ? 11 : 8, { corner: k, turn: round(c.turn, 0) });
        });
        return;
      }
      if (def.rule === 'runs') {   // a pair on each straight run, one slab to each side
        track.runs.filter((q) => !q.start).forEach((q, k) => [-1, 1].forEach((e) => put(def.id, def.kind, (q.from + q.to) / 2 + e * S.runs.gap / 2 / lap, (k % 2 ? -e : e) * def.sideBy[I], 0, 20, { run: k })));
        return;
      }
      if (def.rule === 'legs') {
        let n = 0;
        const cap = Array.isArray(def.cap) ? def.cap[I] : def.cap;
        legs.forEach((lg) => {
          if (cap && n >= cap) return;
          if ((lg.to - lg.from) * lap < 300) return;
          const per = Math.max(1, count);
          for (let q = 0; q < per; q++) {
            const f = lerp(lg.from, lg.to, (q + 1) / (per + 1));
            let side = sideOf(q);
            if (def.outside) { const ins = insideOf(f); side = -Math.sign(ins[0] || 1) * side; } else side *= (lg.k + q) % 2 ? -1 : 1;
            put(def.id, def.kind, f, side, 0, def.kind === 'tube' ? [58, 58, 58, 46][I] : 20, { leg: lg.k, form: ['arch', 'fan', 'slalom'][(lg.k + q) % 3] });
            n++;
          }
        });
        return;
      }
      if (def.rule === 'along') {   // one every `count` units, alternating sides
        const every = Math.max(60, (def.count[I] || 200) / Math.max(0.2, st.amount));
        const n = Math.floor(lap * end / every);
        for (let k = 0; k < n; k++) if (k % 2 === 0) put(def.id, def.kind, (k + 0.5) * every / lap, (k % 4 ? -1 : 1) * sideOf(k), 0, 24);
        return;
      }
      if (def.rule === 'scatter') {
        for (let k = 0; k < count; k++) {
          const f = rng() * end, a = rng() * TAU, d = sideOf(k);
          put(def.id, def.kind, f, Math.cos(a) * d, Math.sin(a) * d, 14);
        }
      }
    });

    // the start grid: 220 u behind the first station, seats 50 u apart (RaceStartGrid)
    for (let seat = 0; seat < 4; seat++) put('start', 'start', -220 / lap, (seat - 1.5) * 50, 0, 6, { seat: seat });
    r.adds.forEach((a, k) => put('added', a.kind, a.at, a.side, a.lift, 16, { added: k }));
    return out;
  }

  // ------------------------------------------------------------------ export: what a session needs to build it in the game
  function exportSpec(recipe, opts) {
    const track = generate(recipe), S = track.settings, st = track.stats;
    const step = (opts && opts.step) || 3;
    const v3 = (a) => [round(a[0], 2), round(a[1], 2), round(a[2], 2)];
    const center = [];
    for (let i = 0; i < track.n; i += step) {
      if (track.open && i / track.n > track.endAt) break;
      center.push({ at: round(i / track.n, 4), p: v3(track.pts[i]), up: [round(track.up[i][0], 3), round(track.up[i][1], 3), round(track.up[i][2], 3)], r: round(track.K[i] > 1e-9 ? 1 / track.K[i] : 99999, 0) });
    }
    return {
      schema: 'trackforge/1',
      vessel: S.r.vessel, game: S.game.mode, intensity: S.r.intensity, feed: S.game.feed,
      recipe: S.r, line: toLine(S.r),
      open: track.open, laps: st.laps,
      units: 'Unity units, cell centre at the origin, y up',
      stats: {
        lap: round(st.lap, 0), raceLength: round(st.raceLength, 0), parLap: round(st.parLap, 1), parRace: round(st.parRace, 1),
        cornerFloor: round(st.floor, 0), tightest: round(st.minRadius, 0), corners: st.corners,
        lapTarget: round(st.lapTarget, 0), runs: st.runs, runsAsked: st.runsAsked, broken: faults(track),
        asymmetry: round(st.asymmetry, 3), repeat: round(st.symRepeat, 3), depth: round(st.depth, 3), clearance: round(st.clearance, 0),
        shell: [round(st.shellMin, 0), round(st.shellMax, 0)],
      },
      centerline: center,
      stations: track.gates.map((g) => ({ at: round(g.at, 4), p: v3(g.pos), axis: [round(g.fwd[0], 3), round(g.fwd[1], 3), round(g.fwd[2], 3)], radius: g.size })),
      objects: track.objects.filter((o) => o.kind !== 'gate' && o.kind !== 'ring' && o.kind !== 'ribbon').map((o) => {
        const e = { layer: o.layer, kind: o.kind, at: round(o.at, 4), p: v3(o.pos), side: round(o.side, 1), lift: round(o.lift, 1) };
        if (o.form) e.form = o.form; if (o.gate !== undefined) e.gate = o.gate; if (o.seat !== undefined) e.seat = o.seat;
        return e;
      }),
      ribbon: track.objects.filter((o) => o.kind === 'ribbon').map((o) => ({ every: o.every, plate: o.plate, halfWidth: o.halfWidth }))[0] || null,
    };
  }

  // ------------------------------------------------------------------ the recipe as one line of text
  function toLine(recipe) {
    const r = normalizeRecipe(recipe), p2 = (x) => String(round(x, 2));
    const parts = [r.vessel, 'I' + r.intensity, r.base, 'seed ' + r.seed, 'windings ' + r.windings, 'size ' + p2(r.size), 'corners ' + p2(r.corners),
      'tight ' + p2(r.tight), 'height ' + p2(r.height), 'twist ' + p2(r.twist)];
    if (r.straights > 0) parts.push('straights ' + p2(r.straights));
    if (r.fit) parts.push('lap today');
    if (r.open !== null) parts.push(r.open ? 'open' : 'closed');
    r.pieces.forEach((p) => parts.push(p.type + '@' + p2(p.at) + 'x' + p2(p.size)));
    Object.keys(r.layers).forEach((id) => { const o = r.layers[id]; if (o.on !== undefined) parts.push((o.on ? '+' : '-') + id); if (o.amount !== undefined) parts.push(id + '*' + p2(o.amount)); });
    r.adds.forEach((a) => parts.push('add ' + a.kind + '@' + round(a.at, 3) + (a.side || a.lift ? ':' + round(a.side, 0) + ':' + round(a.lift, 0) : '')));
    return parts.join(' | ');
  }

  function fromLine(line, fallback) {
    const r = normalizeRecipe(fallback || defaultRecipe('squirrel'));
    const parts = String(line).split('|').map((s) => s.trim()).filter(Boolean);
    let started = false;
    parts.forEach((part) => {
      const low = part.toLowerCase();
      let m;
      if (VESSELS[low]) { Object.assign(r, defaultRecipe(low), { intensity: r.intensity }); r.pieces = []; r.layers = {}; r.adds = []; r.straights = 0; r.fit = false; started = true; return; }
      if ((m = /^i([1-4])$/.exec(low))) { r.intensity = +m[1]; return; }
      if (OUTLINES[low]) { r.base = low; return; }
      if (low === 'lap today') { r.fit = true; return; }
      if (low === 'open') { r.open = true; return; }
      if (low === 'closed') { r.open = false; return; }
      if ((m = /^(seed|windings|size|corners|tight|height|twist|straights)\s+(-?[\d.]+)$/.exec(low))) { r[m[1]] = parseFloat(m[2]); return; }
      if ((m = /^([a-z]+)@([\d.]+)x([\d.]+)$/.exec(low)) && PIECES[m[1]]) { r.pieces.push({ type: m[1], at: parseFloat(m[2]), size: parseFloat(m[3]) }); return; }
      if ((m = /^([+-])([a-z]+)$/.exec(low))) { r.layers[m[2]] = Object.assign(r.layers[m[2]] || {}, { on: m[1] === '+' }); return; }
      if ((m = /^([a-z]+)\*([\d.]+)$/.exec(low))) { r.layers[m[1]] = Object.assign(r.layers[m[1]] || {}, { amount: parseFloat(m[2]) }); return; }
      if ((m = /^add\s+([a-z]+)@([\d.]+)(?::(-?[\d.]+):(-?[\d.]+))?$/.exec(low))) { r.adds.push({ kind: m[1], at: parseFloat(m[2]), side: parseFloat(m[3] || 0), lift: parseFloat(m[4] || 0) }); return; }
    });
    void started;
    return normalizeRecipe(r);
  }

  // ------------------------------------------------------------------ plain words to a recipe
  // "a long fast track with two hairpins and a corkscrew, lots of height, like Spa, more crystals, no ruins"
  const WORDS = [
    [/\b(flat|level|gentle hills?)\b/, (r) => { r.height = Math.min(r.height, 0.25); }, 'flatter'],
    [/\b(hilly|rolling|height|tall|vertical|climbs?|3d|three[- ]dimensional)\b/, (r) => { r.height = Math.max(r.height, 0.8); }, 'more height'],
    [/\b(very|really|extremely) (tall|high|vertical|3d)\b/, (r) => { r.height = 1; }, 'full height'],
    [/\b(tight|technical|twisty|tricky|hard corners?)\b/, (r) => { r.tight = Math.max(r.tight, 0.8); r.corners = Math.max(r.corners, 0.65); }, 'tighter and busier'],
    [/\b(flowing|fast|open|sweeping|smooth|easy corners?)\b/, (r) => { r.tight = Math.min(r.tight, 0.3); r.corners = Math.min(r.corners, 0.3); }, 'wider corners'],
    [/\b(busy|many corners|lots of corners|wiggly)\b/, (r) => { r.corners = Math.max(r.corners, 0.8); }, 'more corners'],
    [/\b(simple|few corners|clean)\b/, (r) => { r.corners = Math.min(r.corners, 0.15); }, 'fewer corners'],
    [/\b(long|longer|epic|endurance)\b/, (r) => { r.windings = Math.min(4, r.windings + 1); }, 'one more winding'],
    [/\b(short|shorter|sprint|quick lap)\b/, (r) => { r.windings = 1; }, 'one winding'],
    [/\b(no straights?|never straight)\b/, (r) => { r.straights = 0; }, 'no straight runs'],
    [/\b((more|long|longer|some) straights?)\b/, (r) => { r.straights = Math.max(r.straights + 0.25, 0.5); }, 'more straight road'],
    [/\b(same length|today'?s length|same lap)\b/, (r) => { r.fit = true; }, 'lap held to today\'s length'],
    [/\b(big|huge|wide|large)\b/, (r) => { r.size = Math.max(r.size, 0.9); }, 'fills the shell'],
    [/\b(small|compact|close)\b/, (r) => { r.size = Math.min(r.size, 0.25); }, 'hugs the nucleus'],
    [/\b(banked|banking|twist(ed|ing|y)?|rolling ribbon|spiral)\b/, (r) => { r.twist = Math.max(r.twist, 0.85); }, 'more twist'],
    [/\b(no (twist|banking|roll)|upright)\b/, (r) => { r.twist = 0.05; }, 'no twist'],
    [/\b(point[- ]to[- ]point|open[- ]ended|one[- ]way|rally stage)\b/, (r) => { r.open = true; }, 'open ended'],
    [/\b(loop(ed)? back|closed|circuit|laps?)\b/, (r) => { r.open = false; }, 'closed loop'],
    [/\b(random|surprise|anything|new shape|reroll|re-roll)\b/, (r, rng) => { r.seed = Math.floor(rng() * 999999); }, 'new seed'],
  ];
  const NUMBER_WORDS = { a: 1, an: 1, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, couple: 2, few: 3, some: 2, several: 4 };
  const PIECE_WORDS = { chicane: 'chicane', chicanes: 'chicane', esses: 'chicane', hairpin: 'hairpin', hairpins: 'hairpin', 'u-turn': 'hairpin', switchback: 'switchback', switchbacks: 'switchback', zigzag: 'switchback',
    corkscrew: 'corkscrew', corkscrews: 'corkscrew', helix: 'corkscrew', loop: 'loop', loops: 'loop', 'loop-the-loop': 'loop', climb: 'climb', hill: 'climb', hills: 'climb', crest: 'climb',
    dive: 'dive', dives: 'dive', drop: 'dive', plunge: 'dive', roll: 'roll', rolls: 'roll', 'barrel': 'roll' };
  const LAYER_WORDS = { crystals: ['timecrystals', 'keys', 'rings'], crystal: ['timecrystals', 'keys', 'rings'], rings: ['rings', 'gates'], gates: ['gates'], hoops: ['hoops'], obstacles: ['obstacles', 'walls', 'blocks'], walls: ['walls'], berms: ['berms'], stones: ['obstacles'], blocks: ['blocks'],
    doors: ['doors'], ruins: ['ruins'], plants: ['flora'], flora: ['flora'], creatures: ['fauna'], fauna: ['fauna'], animals: ['fauna'], moons: ['moons'], holes: ['moons'], kegs: ['kegs'], movers: ['movers', 'shepherds'], 'set pieces': ['setpieces'], scenery: ['setpieces', 'scenery', 'ruins', 'flora'] };

  function fromText(text, current) {
    const r = normalizeRecipe(current), low = ' ' + String(text).toLowerCase().replace(/[.,;!]/g, ' ') + ' ', notes = [];
    const rng = mulberry32(hashStr(low) ^ r.seed);
    Object.keys(VESSELS).forEach((v) => { if (low.indexOf(' ' + v + ' ') >= 0 && v !== r.vessel) { const i = r.intensity; Object.assign(r, defaultRecipe(v)); r.intensity = i; notes.push('vessel ' + VESSELS[v].name); } });
    Object.keys(GAMES).forEach((g) => { if (low.indexOf(GAMES[g].name.toLowerCase()) >= 0) { const v = Object.keys(VESSELS).find((k) => VESSELS[k].game === g); if (v !== r.vessel) { const i = r.intensity; Object.assign(r, defaultRecipe(v)); r.intensity = i; notes.push('game ' + GAMES[g].name); } } });
    let m;
    if ((m = /\b(?:intensity|rung|level|i)\s*([1-4])\b/.exec(low))) { r.intensity = +m[1]; notes.push('intensity ' + m[1]); }
    if ((m = /\bseed\s*(\d{1,6})\b/.exec(low))) { r.seed = +m[1]; notes.push('seed ' + m[1]); }
    BASES.forEach((b) => {
      const o = OUTLINES[b], names = [b, o.after.toLowerCase(), o.name.toLowerCase()];
      // the outline's own key is matched as a whole word (so "spa" works); its longer names anywhere in the text
      if (low.indexOf(' ' + b + ' ') >= 0 || names.slice(1).some((nm) => nm.length > 3 && low.indexOf(nm) >= 0)) { r.base = b; notes.push('base ' + o.name); }
    });
    if (/\bfigure[- ](of[- ])?(eight|8)\b|\bcross(es|ing|over)\b/.test(low)) { r.base = 'suzuka'; notes.push('base Figure of eight'); }
    WORDS.forEach((wd) => { if (wd[0].test(low)) { wd[1](r, rng); notes.push(wd[2]); } });
    // pieces: "two hairpins", "a corkscrew", "no loops"
    const tokens = low.trim().split(/\s+/);
    tokens.forEach((tok, i) => {
      const type = PIECE_WORDS[tok];
      if (!type) return;
      const prev = tokens[i - 1] || '', prev2 = tokens[i - 2] || '';
      if (prev === 'no' || prev === 'without' || prev2 === 'no') { const before = r.pieces.length; r.pieces = r.pieces.filter((p) => p.type !== type); if (before !== r.pieces.length) notes.push('no ' + PIECES[type].name.toLowerCase()); return; }
      const n = NUMBER_WORDS[prev] || (/^\d$/.test(prev) ? +prev : 1);
      const big = /\b(big|huge|giant|long)\b/.test(prev + ' ' + prev2), small = /\b(small|little|short|tight)\b/.test(prev + ' ' + prev2);
      for (let k = 0; k < n && r.pieces.length < 12; k++) r.pieces.push({ type: type, at: frac(0.12 + rng() * 0.8), size: big ? 0.85 : small ? 0.3 : 0.4 + rng() * 0.3 });
      notes.push(n + ' ' + PIECES[type].name.toLowerCase());
    });
    // layers: "more crystals", "no ruins", "add plants"
    const defs = LAYERS[VESSELS[r.vessel].game];
    Object.keys(LAYER_WORDS).forEach((word) => {
      const re = new RegExp('\\b(no|without|remove|fewer|less|more|extra|lots of|many|add|with)\\s+(?:the\\s+)?' + word.replace(' ', '\\s+') + '\\b');
      const mm = re.exec(low);
      if (!mm) return;
      const id = LAYER_WORDS[word].find((x) => defs.some((d) => d.id === x));
      if (!id) { notes.push(GAMES[VESSELS[r.vessel].game].name + ' has no ' + word); return; }
      const cur = r.layers[id] || {};
      if (/no|without|remove/.test(mm[1])) cur.on = false;
      else if (/fewer|less/.test(mm[1])) { cur.on = true; cur.amount = Math.max(0.25, (cur.amount === undefined ? 1 : cur.amount) * 0.5); }
      else if (/more|extra|lots|many/.test(mm[1])) { cur.on = true; cur.amount = Math.min(3, (cur.amount === undefined ? 1 : cur.amount) * 1.75); }
      else cur.on = true;
      r.layers[id] = cur;
      notes.push(mm[1] + ' ' + word);
    });
    return { recipe: normalizeRecipe(r), notes: notes };
  }

  // a seeded roll of everything a person would otherwise choose, kept to what suits the vessel
  function randomRecipe(vessel, seed) {
    const rng = mulberry32(seed >>> 0), d = DEFAULTS[vessel] || DEFAULTS.squirrel;
    const near = (x, spread) => clamp(x + (rng() - 0.5) * 2 * spread, 0, 1);
    const pool = PIECE_KINDS.filter((k) => !(vessel !== 'squirrel' && k === 'roll'));
    const pieces = [], np = 1 + Math.floor(rng() * 3);
    for (let i = 0; i < np; i++) pieces.push({ type: pool[Math.floor(rng() * pool.length)], at: frac((i + 0.3 + rng() * 0.5) / np), size: 0.35 + rng() * 0.5 });
    return normalizeRecipe({ vessel: vessel, intensity: 2, base: BASES[Math.floor(rng() * BASES.length)], seed: Math.floor(rng() * 999999),
      windings: clamp(d.windings + (rng() < 0.25 ? 1 : 0), 1, 4), size: near(d.size, 0.2), corners: near(d.corners, 0.2), tight: near(d.tight, 0.15),
      height: clamp(near(d.height, 0.25), 0.35, 1), twist: near(d.twist, 0.2), straights: d.straights || 0, fit: !!d.fit, pieces: pieces, layers: {}, adds: [] });
  }

  // the closed sum of sines nearest to the finished centreline: the parametric equation with one time parameter t
  function harmonics(track, count) {
    const n = track.n, K = count || 12, out = [];
    const mean = [0, 0, 0];
    track.pts.forEach((p) => { mean[0] += p[0] / n; mean[1] += p[1] / n; mean[2] += p[2] / n; });
    for (let k = 1; k <= K; k++) {
      const a = [0, 0, 0], b = [0, 0, 0];
      for (let i = 0; i < n; i++) { const c = Math.cos(TAU * k * i / n), s = Math.sin(TAU * k * i / n); for (let d = 0; d < 3; d++) { a[d] += track.pts[i][d] * c * 2 / n; b[d] += track.pts[i][d] * s * 2 / n; } }
      out.push({ k: k, a: a, b: b });
    }
    let err = 0;
    for (let i = 0; i < n; i += 4) {
      const p = mean.slice();
      out.forEach((h) => { const c = Math.cos(TAU * h.k * i / n), s = Math.sin(TAU * h.k * i / n); for (let d = 0; d < 3; d++) p[d] += h.a[d] * c + h.b[d] * s; });
      err = Math.max(err, dist(p, track.pts[i]));
    }
    return { mean: mean, terms: out, worstMiss: err };
  }

  return {
    VESSELS: VESSELS, GAMES: GAMES, LAYERS: LAYERS, LADDER: LADDER, OUTLINES: OUTLINES, BASES: BASES, PIECES: PIECES, PIECE_KINDS: PIECE_KINDS, ADD_KINDS: ADD_KINDS, DEFAULTS: DEFAULTS, LAP_BAND: LAP_BAND, faults: faults,
    defaultRecipe: defaultRecipe, normalizeRecipe: normalizeRecipe, generate: generate, exportSpec: exportSpec, toLine: toLine, fromLine: fromLine, fromText: fromText,
    randomRecipe: randomRecipe, harmonics: harmonics, at: at, layerState: layerState, settings: settings, turnRadius: turnRadius,
    symmetry: symmetry, depth: depth, MIN_ASYMMETRY: MIN_ASYMMETRY, outline2D: outline2D, mulberry32: mulberry32, resampleClosed: resampleClosed, lengthClosed: lengthClosed,
  };
});
