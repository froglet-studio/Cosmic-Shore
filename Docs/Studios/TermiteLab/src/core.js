// Termite Lab core: the queen, her pheromone lanes, her castes, the three core games.
// Pure model: never draws, never reads a device. The page, the verifier and Node all step it.
// Rounds are DATA (ROUNDS below): a round is the deck + the rules that round tested.
'use strict';
const TermiteCore = (function () {

  // ---------------------------------------------------------------------------------------
  // The shipped numbers. Each names the asset or field it was copied from. "lab" = no game
  // field yet (a proposal), "old" = the 2026-09 Termite (cece branch claude/project-thread-iu9brp,
  // deleted 2026-11-20; tag archive/project-thread-iu9brp-2026-11-20 if pinned).
  // ---------------------------------------------------------------------------------------
  const SHIPPED = {
    maxPheromone: 10,      // old TermitePheromoneActionSO.maxPheromone
    startPheromone: 5,     // old TermitePheromoneActionSO.startPheromone
    regen: 0.357,          // old TermitePheromoneActionSO.regenPerSecond.Value (Clash Royale: 1 per 2.8 s)
    regenAt10: 0.714,      // old regenPerSecond.Max (Time 10)
    cruise: 70,            // old TermiteCommandTransformer.commandCruiseSpeed (Time 0)
    cruiseAt10: 112,       // old commandCruiseSpeed at Time 10
    turnRate: 2.4,         // lab: rad/s at cruise (the commander's arrival braking is not modelled)
    maxDrones: 36,         // old TermiteDeckExecutor.maxLiveDrones
    maxMounds: 3,          // old TermiteDeckExecutor.maxMounds
    autothysisReach: 260,  // old TermiteDeckExecutor.autothysisReach
    blastDiam: 60,         // old Autothysis blast diameter at Charge 0 (120 at Charge 10)
    escortRadius: 70,      // old Queen Drones: destroy opposing mass within 70 u of the queen
    teleportReach: 220,    // old Teleport reach (440 at Space 10)
    moundSeed: 24,         // old New Mound seed prisms (48 at Space 10)
    pherLife: 20,          // lab: seconds a lane point stays fresh (R2+)
    laneSnap: 80,          // lab: a card played within this of a fresh lane point marches it
    trailGap: 22,          // lab: one trail prism every N u flown (all hulls lay trail)
    trailCap: 220,         // lab: a vessel keeps its newest N trail prisms (fauna grazing not modelled)
    hitSilencePerPetal: 1, // SILENCE.md: 1 s a petal
    silenceCap: 8,         // SILENCE.md: capped at 8 s
    latch: 2.0,            // BROADSIDE.md: one attacker scores a victim at most once per latch window (the mode's real dial); lab picks 2 s
    broodEvery: 30,        // BroodRushController: BaseFaunaSpawnTime 30 s
    broodTarget: 3,        // EndConditionOverrides: Brood Rush wave target 3
    broodMin: 10,          // lab: a "genuine nucleus claim" needs at least this many prisms inside
    nucleusR: 240,         // lab: nucleus radius
    arenaR: 1000,          // lab: cell radius
  };

  // ---------------------------------------------------------------------------------------
  // Cards. `el` is the four-icon slot; each slot holds a PAIR that flips on play (the old
  // design, kept: it fits the LOCKED four-icon row and gives Clash Royale's 8-card cycle).
  // ---------------------------------------------------------------------------------------
  const CARDS = {
    // ---- the 2026-09 deck (round 1) ----
    autothysis:  { name: 'Autothysis', el: 'Charge', cost: 3, kind: 'blast' },
    teamCrystal: { name: 'Team Crystal', el: 'Charge', cost: 2, kind: 'crystal' },
    queenDrones: { name: 'Queen Drones', el: 'Mass', cost: 3, kind: 'unit', unit: 'escort', n: 6, nAt10: 12 },
    moundDrones: { name: 'Mound Drones', el: 'Mass', cost: 4, kind: 'unit', unit: 'worker', n: 5, nAt10: 8, needsMound: true },
    teleport:    { name: 'Teleport', el: 'Space', cost: 2, kind: 'teleport' },
    newMound:    { name: 'New Mound', el: 'Space', cost: 5, kind: 'mound' },
    // ---- the lane deck (round 2 on) ----
    alates:      { name: 'Alates', el: 'Time', cost: 2, kind: 'unit', unit: 'alate', n: 5, nAt10: 8 },
    surge:       { name: 'Surge', el: 'Time', cost: 1, kind: 'surge' },
    soldiers:    { name: 'Soldiers', el: 'Charge', cost: 3, kind: 'unit', unit: 'soldier', n: 4, nAt10: 6 },
    workers:     { name: 'Workers', el: 'Mass', cost: 2, kind: 'unit', unit: 'worker', n: 4, nAt10: 7 },
    mound:       { name: 'Mound', el: 'Mass', cost: 4, kind: 'mound' },
    sappers:     { name: 'Sappers', el: 'Space', cost: 3, kind: 'unit', unit: 'sapper', n: 3, nAt10: 5 },
    tunnel:      { name: 'Tunnel', el: 'Space', cost: 2, kind: 'tunnel' },
  };

  // Caste stats. hp in "bites"; dps against drones; spd u/s.
  const CASTES = {
    escort:  { spd: 95,  hp: 3, dps: 1.2, aggro: 90,  bite: false, prism: 'destroy', label: 'soldier (escort)' },
    soldier: { spd: 62,  hp: 4, dps: 1.6, aggro: 110, bite: true,  prism: 'none',    label: 'soldier' },
    worker:  { spd: 58,  hp: 2, dps: 0.3, aggro: 0,   bite: false, prism: 'graze',   label: 'worker' },
    sapper:  { spd: 46,  hp: 7, dps: 0.0, aggro: 0,   bite: false, prism: 'sap',     label: 'sapper' },
    alate:   { spd: 150, hp: 1, dps: 1.0, aggro: 120, bite: true,  prism: 'nibble',  label: 'alate' },
  };

  // ---------------------------------------------------------------------------------------
  // Rounds. Each is what that round of the loop tested; the write-up (TERMITE_LAB.md) holds
  // the measured reason for every change. Superseded rounds stay selectable (the Archive).
  // ---------------------------------------------------------------------------------------
  const ROUNDS = {
    r1: { name: 'R1: the 2026-09 deck', deck: { Time: null, Charge: ['autothysis', 'teamCrystal'], Mass: ['queenDrones', 'moundDrones'], Space: ['teleport', 'newMound'] },
          lanes: false, moundSpawns: 0, omniPher: 0, counters: false, comeback: false, guardOffLane: false },
    r2: { name: 'R2: lanes + the caste deck', deck: { Time: ['alates', 'surge'], Charge: ['soldiers', 'autothysis'], Mass: ['workers', 'mound'], Space: ['sappers', 'tunnel'] },
          lanes: true, moundSpawns: 0, omniPher: 0, counters: false, comeback: false, guardOffLane: true },
    r3: { name: 'R3: counters + living mounds', deck: { Time: ['alates', 'surge'], Charge: ['soldiers', 'autothysis'], Mass: ['workers', 'mound'], Space: ['sappers', 'tunnel'] },
          lanes: true, moundSpawns: 7, omniPher: 0, counters: true, comeback: false, guardOffLane: true, leash: true, burrow: true, raceWorkers: true },
    r4: { name: 'R4: element purity, turn-over, crystal tempo', deck: { Time: ['alates', 'surge'], Charge: ['soldiers', 'autothysis'], Mass: ['workers', 'mound'], Space: ['sappers', 'tunnel'] },
          lanes: true, moundSpawns: 7, omniPher: 2, counters: true, comeback: true, guardOffLane: true, leash: true, burrow: true, raceWorkers: true, purity: true, turnOver: 1 },
    // R5: a swarm needs an answer the queen FLIES. Alates are winged reproductives: they break on rival mass (the
    // alate and the prism both go), so a queen drags a chasing swarm through her own wake. Surge costs 2.
    r5: { name: 'R5: the wake breaks the swarm', deck: { Time: ['alates', 'surge'], Charge: ['soldiers', 'autothysis'], Mass: ['workers', 'mound'], Space: ['sappers', 'tunnel'] },
          lanes: true, moundSpawns: 7, omniPher: 2, counters: true, comeback: true, guardOffLane: true, leash: true, burrow: true, raceWorkers: true, purity: true, turnOver: 1,
          wake: true, costs: { surge: 2 } },
    // R6: a push lands. Soldiers that reach their lane's end press on to a rival vessel within `press` u (Clash's
    // "a push that crosses the bridge hits the tower"); the queen is the tower, and a well-laid lane is the bridge.
    r6: { name: 'R6: a push lands (soldiers press)', deck: { Time: ['alates', 'surge'], Charge: ['soldiers', 'autothysis'], Mass: ['workers', 'mound'], Space: ['sappers', 'tunnel'] },
          lanes: true, moundSpawns: 7, omniPher: 2, counters: true, comeback: true, guardOffLane: true, leash: true, burrow: true, raceWorkers: true, purity: true, turnOver: 1,
          wake: true, costs: { surge: 2 }, press: 320 },
  };
  const ROUND_ORDER = ['r1', 'r2', 'r3', 'r4', 'r5', 'r6'];
  // A card's price this round (a round may re-price a card; the CARDS table keeps the base).
  function cost(w, id) { const o = w.round.costs; return o && o[id] != null ? o[id] : CARDS[id].cost; }

  // Counter table (round 3 on): multiplier on damage A deals to B. Rock-paper-scissors:
  // soldiers > workers & sappers, alates > soldiers (fly over the mandibles), autothysis splash > alates,
  // sappers > mounds. Below round 3 every caste deals plain damage (the measured reason is in the doc).
  const COUNTER = {
    soldier: { worker: 2.0, sapper: 2.0, alate: 0.5, escort: 1 },
    alate:   { soldier: 2.0, escort: 2.0, sapper: 1.5, worker: 1 },
    escort:  { worker: 1.5, sapper: 1.5 },
    worker:  {},
    sapper:  {},
  };

  const ELS = ['Time', 'Charge', 'Mass', 'Space'];
  const lerp = (a, b, t) => a + (b - a) * t;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  function mulberry32(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  // ---------------------------------------------------------------------------------------
  // A uniform grid for prisms (the only population big enough to need one).
  // ---------------------------------------------------------------------------------------
  const CELL = 100;
  function Grid() { this.m = new Map(); }
  Grid.prototype.key = (x, y) => ((Math.floor(x / CELL) + 64) << 8) | (Math.floor(y / CELL) + 64);
  Grid.prototype.add = function (p) { const k = this.key(p.x, p.y); let b = this.m.get(k); if (!b) { b = []; this.m.set(k, b); } p.gk = k; p.gi = b.length; b.push(p); };
  Grid.prototype.remove = function (p) { const b = this.m.get(p.gk); if (!b) return; const last = b.pop(); if (last !== p) { b[p.gi] = last; last.gi = p.gi; } };
  Grid.prototype.each = function (x, y, r, fn) {
    const x0 = Math.floor((x - r) / CELL), x1 = Math.floor((x + r) / CELL), y0 = Math.floor((y - r) / CELL), y1 = Math.floor((y + r) / CELL), r2 = r * r;
    for (let i = x0; i <= x1; i++) for (let j = y0; j <= y1; j++) {
      const b = this.m.get(((i + 64) << 8) | (j + 64)); if (!b) continue;
      for (let n = 0; n < b.length; n++) { const p = b[n], dx = p.x - x, dy = p.y - y; if (dx * dx + dy * dy <= r2 && fn(p) === false) return; }
    }
  };
  Grid.prototype.nearest = function (x, y, rMax, pred) {
    let best = null, bd = rMax * rMax;
    this.each(x, y, rMax, (p) => { if (!pred(p)) return; const d = (p.x - x) ** 2 + (p.y - y) ** 2; if (d < bd) { bd = d; best = p; } });
    return best;
  };

  // ---------------------------------------------------------------------------------------
  // World
  // ---------------------------------------------------------------------------------------
  const GAMES = {
    race:  { name: 'Nuptial Flight', el: 'Time', kind: 'race', blurb: 'Time game (Regatta training): thread every switch, three laps. Wild plugs seal the switches from I2; spend pheromone to clear them before you arrive.' },
    duel:  { name: 'Mandibles', el: 'Charge', kind: 'duel', blurb: 'Charge game (Broadside training): two queens and their escorts; scored petal hits, 120 s.' },
    brood: { name: 'Termitarium', el: 'Mass-Space', kind: 'brood', blurb: 'Mass-Space game (Brood Rush rule): hold the nucleus with mass; every 30 s the claim hatches a brood; first to 3.' },
  };
  const GAME_ORDER = ['race', 'duel', 'brood'];

  // Intensity ladders (I1 intro, I2 fun, I3 challenging, I4 very hard). Data, never vessel changes.
  const LADDER = {
    race:  [{ switchR: 90, plug: 0, shielded: 0, raiders: 0 }, { switchR: 75, plug: 6, shielded: 0, raiders: 0 }, { switchR: 60, plug: 8, shielded: 0, raiders: 1 }, { switchR: 50, plug: 10, shielded: 0.5, raiders: 2 }],
    duel:  [{ raiders: 0, rival: 'rookie' }, { raiders: 0, rival: 'bank' }, { raiders: 1, rival: 'expert' }, { raiders: 2, rival: 'expert' }],
    brood: [{ builders: 0, raiders: 0, rival: 'rookie' }, { builders: 0, raiders: 0, rival: 'bank' }, { builders: 1, raiders: 1, rival: 'expert' }, { builders: 1, raiders: 2, rival: 'expert' }],
  };

  function makeWorld(opts) {
    const P = Object.assign({}, SHIPPED, opts.P || {});
    const round = ROUNDS[opts.round || 'r6'];
    const w = {
      P, round, roundId: opts.round || 'r6', game: opts.game || 'brood', I: clamp(opts.intensity || 2, 1, 4), seed: opts.seed >>> 0,
      rnd: mulberry32((opts.seed >>> 0) * 9781 + 17), t: 0, dt: 0, over: false, winner: -1,
      vessels: [], drones: [], mounds: [], crystals: [], tunnels: [], blasts: [], switches: [], events: [],
      grid: new Grid(), prismCount: [0, 0, 0], nextId: 1, broods: [0, 0], nextBrood: SHIPPED.broodEvery, laps: [0, 0], log: [],
      stats: [newStats(), newStats()],
    };
    w.lad = LADDER[w.game][w.I - 1];
    setupGame(w, opts);
    return w;
  }
  function newStats() { return { plays: 0, choicePlays: 0, capT: 0, brokeT: 0, hitsDealt: 0, hitsTaken: 0, fights: 0, unitsAlive: 0, unitSamples: 0, playsByCard: {}, laneUnits: 0, offLaneUnits: 0, leadSamples: [], silencedT: 0, idleT: 0, queenHits: 0 }; }

  function addVessel(w, v) {
    const base = { id: w.nextId++, x: 0, y: 0, hd: 0, sp: 0, petals: 10, silence: 0, input: { tx: null, ty: null, play: -1, turn: -1 }, slowT: 0, surgeT: 0,
      el: { Time: 0, Charge: 0, Mass: 0, Space: 0 }, ph: w.P.startPheromone, reserved: 0, flips: { Time: 0, Charge: 0, Mass: 0, Space: 0 },
      lane: [], lastLay: { x: 0, y: 0 }, trailPrisms: [], lastCmd: null, nextSwitch: 0, threaded: 0, finished: -1 };
    Object.assign(base, v); base.lastLay = { x: base.x, y: base.y };
    w.vessels.push(base); return base;
  }

  function setupGame(w, opts) {
    const R = w.P.arenaR, styles = opts.styles || ['expert', w.lad.rival || 'expert'];
    if (w.game === 'race') {
      // Two solo racers on one course is two worlds: a race world holds ONE queen; the batch races two worlds.
      const n = 7, rr = 620, rnd = w.rnd;
      for (let i = 0; i < n; i++) {
        const a = i / n * Math.PI * 2 + (rnd() - 0.5) * 0.5, rad = rr * (0.75 + rnd() * 0.45);
        w.switches.push({ i, x: Math.cos(a) * rad, y: Math.sin(a) * rad, r: w.lad.switchR, threadedLap: -1 });
      }
      const s0 = w.switches[0];
      addVessel(w, { dom: 0, kind: 'queen', x: s0.x * 0.55, y: s0.y * 0.55 - 120, hd: 0, style: styles[0] });
      for (let k = 0; k < w.lad.raiders; k++) addVessel(w, { dom: 2, kind: 'raider', x: -s0.x, y: -s0.y + k * 80, hd: Math.PI });
      plugSwitches(w);
      return;
    }
    addVessel(w, { dom: 0, kind: 'queen', x: -0.7 * R, y: 0, hd: 0, style: styles[0] });
    addVessel(w, { dom: 1, kind: 'queen', x: 0.7 * R, y: 0, hd: Math.PI, style: styles[1] });
    const raiders = w.lad.raiders || 0, builders = w.lad.builders || 0;
    for (let d = 0; d < 2; d++) {
      const sx = d === 0 ? -1 : 1;
      for (let k = 0; k < raiders; k++) addVessel(w, { dom: d, kind: 'raider', x: sx * 0.6 * R, y: (k + 1) * 140 * (k % 2 ? 1 : -1), hd: d ? Math.PI : 0 });
      for (let k = 0; k < builders; k++) addVessel(w, { dom: d, kind: 'builder', x: sx * 0.75 * R, y: 200 * (k % 2 ? 1 : -1), hd: d ? Math.PI : 0 });
    }
    for (let k = 0; k < 6; k++) spawnCrystal(w, ELS[k % 4]);
    spawnCrystal(w, 'Omni');
    // Wild mass: scattered grazing (what workers eat and Team Crystal is planted among).
    for (let k = 0; k < 160; k++) { const a = w.rnd() * 6.283, r = 300 + w.rnd() * (R - 360); addPrism(w, Math.cos(a) * r, Math.sin(a) * r, 2, 0, null); }
  }

  function plugSwitches(w) {
    if (!w.lad.plug) return;
    for (const s of w.switches) {
      if (s.plugIds) for (const p of s.plugIds) if (!p.dead) removePrism(w, p);
      s.plugIds = [];
      for (let k = 0; k < w.lad.plug; k++) {
        const a = w.rnd() * 6.283, r = w.rnd() * s.r * 0.8;
        s.plugIds.push(addPrism(w, s.x + Math.cos(a) * r, s.y + Math.sin(a) * r, 2, w.rnd() < w.lad.shielded ? 1 : 0, null));
      }
    }
  }

  function spawnCrystal(w, el) {
    const R = w.P.arenaR, a = w.rnd() * 6.283, r = 150 + w.rnd() * (R - 250);
    w.crystals.push({ x: Math.cos(a) * r, y: Math.sin(a) * r, el, owner: -1, wait: 0 });
  }

  function addPrism(w, x, y, dom, sh, tag) {
    const p = { id: w.nextId++, x, y, dom, sh: sh || 0, tag: tag || null, dead: false };
    w.grid.add(p); w.prismCount[dom]++; return p;
  }
  function removePrism(w, p) { if (p.dead) return; p.dead = true; w.grid.remove(p); w.prismCount[p.dom]--; if (p.tag && p.tag.prisms) p.tag.alive--; }

  // ---------------------------------------------------------------------------------------
  // Element scaling
  // ---------------------------------------------------------------------------------------
  const lv = (v, el) => clamp(v.el[el], 0, 10) / 10;
  function regen(w, v) { return lerp(w.P.regen, w.P.regenAt10, lv(v, 'Time')); }
  function cruise(w, v) {
    if (v.kind === 'raider') return 105;
    if (v.kind === 'builder') return 80;
    return lerp(w.P.cruise, w.P.cruiseAt10, lv(v, 'Time')) * (v.surgeT > 0 ? 1.6 : 1) * (v.slowT > 0 ? 0.45 : 1);
  }

  // ---------------------------------------------------------------------------------------
  // The hand: what is face-up in each slot, what it costs, can it be played
  // ---------------------------------------------------------------------------------------
  function faceUp(w, v, el) { const pair = w.round.deck[el]; return pair ? pair[v.flips[el] & 1] : null; }
  function nextUp(w, v, el) { const pair = w.round.deck[el]; return pair ? pair[(v.flips[el] + 1) & 1] : null; }
  function liveDrones(w, v) { let n = 0; for (const d of w.drones) if (d.owner === v && !d.dead) n++; return n; }
  function liveMounds(w, v) { let n = 0; for (const m of w.mounds) if (m.owner === v && m.alive > 0) n++; return n; }
  function canPlay(w, v, el) {
    const id = faceUp(w, v, el); if (!id) return false;
    const c = CARDS[id];
    if (v.ph - v.reserved < cost(w, id) - 1e-9) return false;
    if (c.kind === 'unit' && liveDrones(w, v) >= w.P.maxDrones) return false;
    if (c.needsMound && liveMounds(w, v) === 0) return false;
    if (c.kind === 'mound' && liveMounds(w, v) >= w.P.maxMounds) return false;
    if (c.kind === 'blast' && w.roundId === 'r1') return true;
    return true;
  }
  function hand(w, v) {
    return ELS.map((el) => { const id = faceUp(w, v, el); return { el, id, card: id ? CARDS[id] : null, next: nextUp(w, v, el), ok: canPlay(w, v, el) }; });
  }

  // ---------------------------------------------------------------------------------------
  // Playing a card (the owner gate: refuse or pay, then act)
  // ---------------------------------------------------------------------------------------
  function play(w, v, el) {
    if (!canPlay(w, v, el)) { w.events.push({ t: w.t, k: 'deny', v: v.id }); return false; }
    const id = faceUp(w, v, el), c = CARDS[id], st = w.stats[v.dom];
    // Was this a choice? (two or more different cards affordable at the press)
    let affordable = 0; for (const e of ELS) if (canPlay(w, v, e)) affordable++;
    st.plays++; if (affordable >= 2) st.choicePlays++;
    st.playsByCard[id] = (st.playsByCard[id] || 0) + 1;
    v.ph -= cost(w, id); v.flips[el]++;
    let px = v.x, py = v.y;
    const tun = w.tunnels.find((t) => t.owner === v && t.life > 0);
    if (tun && c.kind === 'unit') { px = tun.x; py = tun.y; tun.life = 0; }
    if (v.randPlace) { const a = w.rnd() * 6.283, r = w.rnd() * w.P.arenaR * 0.9; px = Math.cos(a) * r; py = Math.sin(a) * r; }
    const silenced = v.silence > 0;
    switch (c.kind) {
      case 'unit': spawnUnits(w, v, c, px, py); break;
      case 'blast': autothysis(w, v, silenced); break;
      case 'surge': v.surgeT = 4 + 4 * lv(v, 'Time'); for (const d of w.drones) if (d.owner === v) d.surgeT = v.surgeT; break;
      case 'mound': foundMound(w, v, px, py); break;
      case 'tunnel': {
        const reach = lerp(250, 500, lv(v, 'Space'));
        let tx = v.x + Math.cos(v.hd) * reach, ty = v.y + Math.sin(v.hd) * reach; const rr = Math.hypot(tx, ty), lim = w.P.arenaR * 0.95;
        if (rr > lim) { tx *= lim / rr; ty *= lim / rr; }
        if (w.round.burrow) { w.tunnels.push({ owner: v, x: v.x, y: v.y, life: 10 + 8 * lv(v, 'Space') }); v.x = tx; v.y = ty; v.lastLay = { x: tx, y: ty }; }
        else w.tunnels.push({ owner: v, x: tx, y: ty, life: 10 + 8 * lv(v, 'Space') });
        break;
      }
      case 'teleport': {
        const reach = lerp(w.P.teleportReach, w.P.teleportReach * 2, lv(v, 'Space'));
        let tx, ty;
        if (v.lastCmd) { tx = v.lastCmd.x; ty = v.lastCmd.y; } else { tx = v.x + Math.cos(v.hd) * reach; ty = v.y + Math.sin(v.hd) * reach; }
        const dx = tx - v.x, dy = ty - v.y, d = Math.hypot(dx, dy); if (d > reach) { tx = v.x + dx / d * reach; ty = v.y + dy / d * reach; }
        v.x = tx; v.y = ty; v.lastLay = { x: tx, y: ty }; v.lane.length = 0;
        break;
      }
      case 'crystal': {
        const a = v.hd, d = 120; w.crystals.push({ x: v.x + Math.cos(a) * d, y: v.y + Math.sin(a) * d, el: ELS[(w.rnd() * 4) | 0], owner: v.dom, wait: 0, team: true });
        break;
      }
    }
    w.events.push({ t: w.t, k: 'play', v: v.id, card: id, x: px, y: py });
    return true;
  }

  // Turn a slot's card over without playing it (round 4 on): Clash Royale's cycle, priced in pheromone.
  function turnOver(w, v, el) {
    const cost = w.round.turnOver; if (!cost || !w.round.deck[el] || v.ph < cost) return false;
    v.ph -= cost; v.flips[el]++; w.stats[v.dom].turns = (w.stats[v.dom].turns || 0) + 1; w.events.push({ t: w.t, k: 'turn', v: v.id, el }); return true;
  }

  function freshLaneIndex(w, v, x, y) {
    if (!w.round.lanes) return -1;
    let best = -1, bd = w.P.laneSnap * w.P.laneSnap;
    for (let i = v.lane.length - 1; i >= 0; i--) {
      const p = v.lane[i]; if (w.t - p.t > w.P.pherLife) break;
      const d = (p.x - x) ** 2 + (p.y - y) ** 2; if (d < bd) { bd = d; best = i; }
    }
    return best;
  }

  function spawnUnits(w, v, c, x, y) {
    const ca = CASTES[c.unit], scaleEl = c.el === 'Time' ? 'Time' : c.el, n = Math.round(lerp(c.n, c.nAt10, lv(v, scaleEl)));
    const room = w.P.maxDrones - liveDrones(w, v), k = Math.min(n, room);
    const li = freshLaneIndex(w, v, x, y);
    const st = w.stats[v.dom];
    if (li >= 0) st.laneUnits += k; else st.offLaneUnits += k;
    for (let i = 0; i < k; i++) {
      const a = i / Math.max(1, k) * 6.283;
      w.drones.push({ id: w.nextId++, type: c.unit, dom: v.dom, owner: v, x: x + Math.cos(a) * 9, y: y + Math.sin(a) * 9, hp: ca.hp, dead: false,
        laneI: li >= 0 ? li : -1, homeX: x, homeY: y, tgt: null, carry: 0, cd: w.rnd() * 0.5, retarget: 0, surgeT: v.surgeT, born: w.t,
        cap: c.unit === 'worker' ? Math.round(lerp(2, 4, lv(v, 'Mass'))) : 0 });
    }
  }

  function autothysis(w, v, silenced) {
    const r = lerp(w.P.blastDiam, w.P.blastDiam * 2, lv(v, 'Charge')) / 2 * (w.round.counters ? 1.6 : 1);
    const bursts = [];
    if (w.roundId === 'r1') {
      // Old rule: every soldier within reach ruptures (<=12); none near: the queen bursts herself at 0.7x.
      for (const d of w.drones) if (d.owner === v && !d.dead && d.type === 'escort' && (d.x - v.x) ** 2 + (d.y - v.y) ** 2 < w.P.autothysisReach ** 2 && bursts.length < 12) { bursts.push({ x: d.x, y: d.y, r }); d.dead = true; }
      if (!bursts.length) bursts.push({ x: v.x, y: v.y, r: r * 0.7 });
    } else {
      // Lane deck: the blast is at the queen (a spell), plus every soldier of hers within reach ruptures with it.
      bursts.push({ x: v.x, y: v.y, r: r * 1.4 });
      for (const d of w.drones) if (d.owner === v && !d.dead && d.type === 'soldier' && (!w.round.purity || (d.foe && !d.foe.dead)) && (d.x - v.x) ** 2 + (d.y - v.y) ** 2 < w.P.autothysisReach ** 2 && bursts.length < 6) { bursts.push({ x: d.x, y: d.y, r }); d.dead = true; }
    }
    for (const b of bursts) {
      w.blasts.push({ x: b.x, y: b.y, r: b.r, t: w.t, dom: v.dom });
      if (silenced) continue;
      for (const d of w.drones) if (!d.dead && d.dom !== v.dom && (d.x - b.x) ** 2 + (d.y - b.y) ** 2 < b.r * b.r) { d.hp -= 4 * (w.round.counters && d.type === 'alate' ? 2 : 1); if (d.hp <= 0) killDrone(w, d, v); }
      if (!w.round.purity) { const hit = []; w.grid.each(b.x, b.y, b.r, (p) => { if (p.dom !== v.dom) hit.push(p); }); for (const p of hit) { if (p.sh) p.sh = 0; else removePrism(w, p); } }
      for (const o of w.vessels) if (o.dom !== v.dom && o.dom !== 2 && (o.x - b.x) ** 2 + (o.y - b.y) ** 2 < b.r * b.r) scoredHit(w, v, o, 2);
    }
  }

  function foundMound(w, v, x, y) {
    const n = Math.round(lerp(w.P.moundSeed, w.P.moundSeed * 2, lv(v, w.roundId === 'r1' ? 'Space' : 'Mass')));
    const m = { owner: v, dom: v.dom, x, y, alive: 0, prisms: true, spawnT: w.round.moundSpawns || 0, kids: 0 };
    if (w.roundId === 'r1') { m.x = x - Math.cos(v.hd) * 28; m.y = y - Math.sin(v.hd) * 28; }
    for (let i = 0; i < n; i++) { const a = i * 2.39996, r = 6 + 2.6 * Math.sqrt(i); addPrism(w, m.x + Math.cos(a) * r, m.y + Math.sin(a) * r, v.dom, 0, m); m.alive++; }
    w.mounds.push(m);
  }

  function scoredHit(w, from, to, petals) {
    if (from.silence > 0 || to.dom === 2) return false;
    to.latch = to.latch || {}; if ((to.latch[from.id] || -1e9) > w.t - w.P.latch) return false; to.latch[from.id] = w.t;
    const moved = Math.min(petals, to.petals); to.petals -= moved; from.petals += moved;
    to.silence = Math.max(to.silence, Math.min(w.P.silenceCap, petals * w.P.hitSilencePerPetal));
    w.stats[from.dom] && (w.stats[from.dom].hitsDealt += petals);
    if (from.kind === 'queen' && w.stats[from.dom]) w.stats[from.dom].queenHits += petals;
    w.stats[to.dom] && (w.stats[to.dom].hitsTaken += petals);
    w.events.push({ t: w.t, k: 'hit', from: from.id, to: to.id, petals });
    return true;
  }

  function killDrone(w, d, by) { d.dead = true; if (d.carry > 0) { for (let i = 0; i < d.carry; i++) addPrism(w, d.x + (i - 1) * 4, d.y, 2, 0, null); d.carry = 0; } }

  // ---------------------------------------------------------------------------------------
  // The step
  // ---------------------------------------------------------------------------------------
  function step(w, dt) {
    if (w.over) return;
    w.dt = dt; w.t += dt;
    for (const v of w.vessels) stepVessel(w, v, dt);
    for (const d of w.drones) if (!d.dead) stepDrone(w, d, dt);
    stepMounds(w, dt); stepCrystals(w, dt); stepTunnels(w, dt);
    if ((w.t * 4 | 0) !== ((w.t - dt) * 4 | 0)) { w.drones = w.drones.filter((d) => !d.dead); w.blasts = w.blasts.filter((b) => w.t - b.t < 0.6); }
    stepGame(w, dt);
    sampleStats(w, dt);
  }

  function steerTo(v, tx, ty, dt, turnRate) {
    const want = Math.atan2(ty - v.y, tx - v.x); let d = want - v.hd;
    while (d > Math.PI) d -= 6.2832; while (d < -Math.PI) d += 6.2832;
    v.hd += clamp(d, -turnRate * dt, turnRate * dt);
  }

  function stepVessel(w, v, dt) {
    v.silence = Math.max(0, v.silence - dt); v.slowT = Math.max(0, v.slowT - dt); v.surgeT = Math.max(0, v.surgeT - dt);
    if (v.kind === 'queen') {
      const regenNow = regen(w, v) * (w.round.comeback && v.dom < 2 && behind(w, v.dom) ? 1.25 : 1);
      v.ph = Math.min(w.P.maxPheromone, v.ph + regenNow * dt);
      const st = w.stats[v.dom]; if (v.ph >= w.P.maxPheromone - 1e-6) st.capT += dt;
      let any = false; for (const e of ELS) if (canPlay(w, v, e)) { any = true; break; } if (!any) st.brokeT += dt;
      if (v.silence > 0) st.silencedT += dt;
    }
    const inp = v.input; let tx = inp.tx, ty = inp.ty;
    if (tx == null) { tx = v.x + Math.cos(v.hd) * 100; ty = v.y + Math.sin(v.hd) * 100; }
    else if (v.kind === 'queen') v.lastCmd = { x: tx, y: ty };
    const near = Math.hypot(tx - v.x, ty - v.y);
    steerTo(v, tx, ty, dt, w.P.turnRate);
    v.sp = cruise(w, v) * (near < 30 && v.kind === 'queen' && inp.hold ? near / 30 : 1);
    v.x += Math.cos(v.hd) * v.sp * dt; v.y += Math.sin(v.hd) * v.sp * dt;
    const r = Math.hypot(v.x, v.y), lim = w.P.arenaR - 10; if (r > lim) { v.x *= lim / r; v.y *= lim / r; v.hd += Math.PI * 0.5 * dt * 4; }
    // Trail: every hull lays prisms (mass); the queen also lays pheromone lane points.
    if ((v.x - v.lastLay.x) ** 2 + (v.y - v.lastLay.y) ** 2 > w.P.trailGap ** 2) {
      v.lastLay = { x: v.x, y: v.y };
      if (w.game !== 'race') {
        const p = addPrism(w, v.x, v.y, v.dom === 2 ? 2 : v.dom, 0, null); v.trailPrisms.push(p);
        if (v.trailPrisms.length > w.P.trailCap) removePrism(w, v.trailPrisms.shift());
      }
      if (v.kind === 'queen') { v.lane.push({ x: v.x, y: v.y, t: w.t }); if (v.lane.length > 400) v.lane.splice(0, v.lane.length - 400); }
    }
    // Flying into rival or wild mass: the prism slow, and the prism breaks (race plugs, walls).
    if (v.kind === 'queen' && v.surgeT <= 0) {
      const hit = []; w.grid.each(v.x, v.y, 9, (p) => { if (p.dom !== v.dom) hit.push(p); });
      for (const p of hit) { v.slowT = Math.max(v.slowT, p.sh ? 1.2 : 0.7); if (!p.sh) removePrism(w, p); }
    }
    if (inp.play >= 0 && v.kind === 'queen') { play(w, v, ELS[inp.play]); inp.play = -1; }
    if (inp.turn >= 0 && v.kind === 'queen') { turnOver(w, v, ELS[inp.turn]); inp.turn = -1; }
    if (v.kind === 'raider') stepRaider(w, v, dt);
    if (v.kind === 'builder') stepBuilder(w, v, dt);
  }

  function behind(w, dom) {
    if (w.game === 'brood') return w.broods[dom] < w.broods[1 - dom];
    if (w.game === 'duel') return w.stats[dom].hitsDealt < w.stats[1 - dom].hitsDealt - 2;
    return false;
  }

  // Raiders: a fleet hull (a Sparrow-like gunner). They hunt the nearest rival queen and shoot drones in reach.
  function stepRaider(w, v, dt) {
    v.cd = (v.cd || 0) - dt;
    let tgt = null, bd = 1e12;
    for (const o of w.vessels) if (o.kind === 'queen' && o.dom !== v.dom) { const d = (o.x - v.x) ** 2 + (o.y - v.y) ** 2; if (d < bd) { bd = d; tgt = o; } }
    if (w.game === 'race' && tgt) { v.input.tx = tgt.x; v.input.ty = tgt.y; }
    else if (tgt) { const ph = (w.t * 0.25 + v.id * 0.37) % 1; const far = ph < 0.5; v.input.tx = far ? tgt.x + Math.cos(v.id) * 600 : tgt.x; v.input.ty = far ? tgt.y + Math.sin(v.id) * 600 : tgt.y; }
    if (v.cd > 0 || v.silence > 0) return;
    if (tgt && bd < 170 * 170 && Math.cos(Math.atan2(tgt.y - v.y, tgt.x - v.x) - v.hd) > 0.8) { scoredHit(w, v, tgt, 1); v.cd = 3.0; return; }
    for (const d of w.drones) if (!d.dead && d.dom !== v.dom && (d.x - v.x) ** 2 + (d.y - v.y) ** 2 < 150 * 150) { d.hp -= 2; if (d.hp <= 0) killDrone(w, d, v); v.cd = 0.8; return; }
  }

  // Builders: a fleet hull that loops through the nucleus laying its team's mass.
  function stepBuilder(w, v, dt) {
    const a = w.t * 0.35 + v.id, r = w.P.nucleusR * 0.6;
    v.input.tx = Math.cos(a) * r; v.input.ty = Math.sin(a) * r;
  }

  function nearestEnemyDrone(w, d, r) {
    let best = null, bd = r * r;
    for (const o of w.drones) if (!o.dead && o.dom !== d.dom) { const q = (o.x - d.x) ** 2 + (o.y - d.y) ** 2; if (q < bd) { bd = q; best = o; } }
    return best;
  }
  function nearestEnemyVessel(w, d, r) {
    let best = null, bd = r * r;
    for (const o of w.vessels) if (o.dom !== d.dom && o.dom !== 2) { const q = (o.x - d.x) ** 2 + (o.y - d.y) ** 2; if (q < bd) { bd = q; best = o; } }
    return best;
  }
  function moveTo(d, tx, ty, spd, dt) {
    const dx = tx - d.x, dy = ty - d.y, dist = Math.hypot(dx, dy); if (dist < 1e-6) return 0;
    const s = Math.min(dist, spd * dt); d.x += dx / dist * s; d.y += dy / dist * s; return dist;
  }

  function stepDrone(w, d, dt) {
    const ca = CASTES[d.type], owner = d.owner, harmless = owner.silence > 0;
    d.cd -= dt; d.surgeT = Math.max(0, (d.surgeT || 0) - dt); d.retarget -= dt;
    const spd = ca.spd * (d.surgeT > 0 ? 1.8 : 1);
    // 0. The wake (round 5): an alate that touches rival mass breaks on it, and takes the prism with it.
    if (d.type === 'alate' && w.round.wake) {
      const p = w.grid.nearest(d.x, d.y, 10, (q) => q.dom !== d.dom && q.dom !== 2);
      if (p) { removePrism(w, p); w.stats[d.dom].wakeLost = (w.stats[d.dom].wakeLost || 0) + 1; killDrone(w, d, null); return; }
    }
    // 1. Fight a drone in aggro range (castes with aggro).
    const aggro = ca.aggro * (d.type === 'alate' && w.round.leash ? 1.6 : 1);
    if (ca.aggro > 0) {
      if (d.retarget <= 0) { d.foe = nearestEnemyDrone(w, d, aggro); d.retarget = 0.4; }
      if (d.foe && !d.foe.dead) {
        const dist = moveTo(d, d.foe.x, d.foe.y, spd, dt);
        if (dist < 14 && !harmless) {
          const mult = w.round.counters ? ((COUNTER[d.type] || {})[d.foe.type] || 1) : 1;
          d.foe.hp -= ca.dps * mult * dt; w.stats[d.dom].fights += dt;
          if (d.foe.hp <= 0) killDrone(w, d.foe, owner);
        }
        return;
      }
      // 2. Bite a rival vessel in reach (a scored hit; silence applies).
      if (ca.bite) {
        const o = nearestEnemyVessel(w, d, aggro);
        if (o) { const dist = moveTo(d, o.x, o.y, spd, dt); if (dist < 16 && d.cd <= 0 && !harmless) { scoredHit(w, owner, o, 1); d.cd = d.type === 'alate' ? 2.5 : 1.8; } return; }
      }
    }
    // 3. March the lane (retrace the queen's path toward its oldest fresh point).
    if (d.laneI >= 0) {
      const lane = owner.lane, first = firstFresh(w, owner);
      if (d.laneI >= lane.length) d.laneI = lane.length - 1;
      if (d.laneI < first || d.laneI < 0) d.laneI = -1;
      else {
        const p = lane[d.laneI], dist = moveTo(d, p.x, p.y, spd, dt);
        if (dist < 8) d.laneI--;
        if (d.laneI < first) { d.laneI = -1; d.homeX = d.x; d.homeY = d.y; }
        if (d.type !== 'worker') return;
      }
    }
    // 4. The caste's own objective.
    switch (d.type) {
      case 'escort': {
        // Old Queen Drones: orbit the queen, destroy opposing mass within 70 u of her.
        const a = w.t * 1.4 + d.id, ox = owner.x + Math.cos(a) * 40, oy = owner.y + Math.sin(a) * 40; moveTo(d, ox, oy, spd, dt);
        if (d.cd <= 0 && !harmless) { const p = w.grid.nearest(owner.x, owner.y, w.P.escortRadius, (q) => q.dom !== d.dom && !q.sh); if (p) { removePrism(w, p); d.cd = 0.6; } }
        break;
      }
      case 'soldier': {
        if (w.round.press && !harmless) {
          const o = nearestEnemyVessel(w, d, w.round.press);
          if (o) { const dist = moveTo(d, o.x, o.y, spd, dt); if (dist < 16 && d.cd <= 0) { scoredHit(w, owner, o, 1); d.cd = 1.8; } break; }
        }
        if (w.round.guardOffLane) { moveTo(d, d.homeX + Math.cos(d.id) * 20, d.homeY + Math.sin(d.id) * 20, spd, dt); }
        break;
      }
      case 'alate': {
        // Fast fliers: the nearest open objective (a plugged switch ahead in a race; else a crystal; else the rival queen).
        let tx = null, ty = null;
        if (w.game === 'race') { const s = nextPlugged(w, owner); if (s && (!w.round.leash || (s.x - d.homeX) ** 2 + (s.y - d.homeY) ** 2 < 700 * 700)) { tx = s.x; ty = s.y; } }
        if (tx == null && !w.round.leash) { const o = nearestEnemyVessel(w, d, 2000); if (o) { tx = o.x; ty = o.y; } }
        if (tx == null && w.round.leash) { const a = w.t * 2 + d.id; tx = d.homeX + Math.cos(a) * 120; ty = d.homeY + Math.sin(a) * 120; }
        if (tx != null) moveTo(d, tx, ty, spd, dt);
        if (d.cd <= 0 && !harmless) { const p = w.grid.nearest(d.x, d.y, 18, (q) => q.dom === 2 && !q.sh); if (p) { removePrism(w, p); d.cd = 0.5; } }
        break;
      }
      case 'worker': {
        if (d.laneI >= 0) { // grazing on the way
        }
        if (d.carry >= d.cap) {
          const m = nearestMound(w, owner, d.x, d.y);
          const hx = m ? m.x : d.homeX, hy = m ? m.y : d.homeY;
          if (moveTo(d, hx, hy, spd, dt) < 12) {
            for (let i = 0; i < d.carry; i++) { const a = w.rnd() * 6.283, r = 8 + w.rnd() * 26; const p = addPrism(w, hx + Math.cos(a) * r, hy + Math.sin(a) * r, d.dom, 0, m || null); if (m) m.alive++; }
            d.carry = 0;
          }
          break;
        }
        if (d.retarget <= 0 || !d.tgt || d.tgt.dead) { d.tgt = w.grid.nearest(d.x, d.y, 420, (q) => q.dom !== d.dom && !q.sh); d.retarget = 0.6; }
        if (d.tgt && !d.tgt.dead) {
          if (moveTo(d, d.tgt.x, d.tgt.y, spd, dt) < 10 && d.cd <= 0 && !harmless) { removePrism(w, d.tgt); d.carry++; d.tgt = null; d.cd = 0.7; }
        } else moveTo(d, d.homeX, d.homeY, spd, dt);
        break;
      }
      case 'sapper': {
        if (d.retarget <= 0 || !d.tgt || d.tgt.dead) {
          d.tgt = w.grid.nearest(d.x, d.y, 900, (q) => q.dom !== d.dom && q.dom !== 2 && q.tag && q.tag.prisms)
               || w.grid.nearest(d.x, d.y, 600, (q) => q.dom !== d.dom && q.dom !== 2)
               || (w.game === 'race' ? nextPluggedPrism(w, owner, d) : null);
          d.retarget = 0.8;
        }
        if (d.tgt && !d.tgt.dead) {
          if (moveTo(d, d.tgt.x, d.tgt.y, spd, dt) < 10 && d.cd <= 0 && !harmless) {
            const r = 26; const hit = []; w.grid.each(d.tgt.x, d.tgt.y, r, (q) => { if (q.dom !== d.dom) hit.push(q); });
            for (const q of hit.slice(0, 3 + Math.round(3 * lv(owner, 'Space')))) { if (q.sh) q.sh = 0; else removePrism(w, q); }
            d.cd = 0.9; d.tgt = null;
          }
        }
        break;
      }
    }
  }

  function firstFresh(w, v) { const L = v.lane; let lo = 0, hi = L.length; const cut = w.t - w.P.pherLife; while (lo < hi) { const m = (lo + hi) >> 1; if (L[m].t < cut) lo = m + 1; else hi = m; } return lo; }
  function nearestMound(w, v, x, y) { let best = null, bd = 1e12; for (const m of w.mounds) if (m.owner === v && m.alive > 0) { const d = (m.x - x) ** 2 + (m.y - y) ** 2; if (d < bd) { bd = d; best = m; } } return best; }
  function nextPlugged(w, v) {
    const n = w.switches.length;
    for (let k = 0; k < n; k++) { const s = w.switches[(v.nextSwitch + k) % n]; if (s.plugIds && s.plugIds.some((p) => !p.dead)) return s; }
    return null;
  }
  function nextPluggedPrism(w, v, d) { const s = nextPlugged(w, v); if (!s) return null; let best = null, bd = 1e12; for (const p of s.plugIds) if (!p.dead) { const q = (p.x - d.x) ** 2 + (p.y - d.y) ** 2; if (q < bd) { bd = q; best = p; } } return best; }

  function stepMounds(w, dt) {
    for (const m of w.mounds) {
      if (m.alive <= 0 || !w.round.moundSpawns) continue;
      m.spawnT -= dt;
      if (m.spawnT <= 0) {
        m.spawnT = w.round.moundSpawns;
        let kids = 0; for (const d of w.drones) if (!d.dead && d.mound === m) kids++;
        if (kids < 3 && liveDrones(w, m.owner) < w.P.maxDrones) {
          w.drones.push({ id: w.nextId++, type: 'worker', dom: m.dom, owner: m.owner, mound: m, x: m.x, y: m.y, hp: CASTES.worker.hp, dead: false, laneI: -1, homeX: m.x, homeY: m.y, tgt: null, carry: 0, cd: 0, retarget: 0, born: w.t, cap: Math.round(lerp(2, 4, lv(m.owner, 'Mass'))) });
        }
      }
    }
  }

  function stepCrystals(w, dt) {
    for (let i = w.crystals.length - 1; i >= 0; i--) {
      const c = w.crystals[i];
      for (const v of w.vessels) {
        if (v.kind !== 'queen') continue;
        if (c.team && c.owner !== v.dom) continue;
        if ((c.x - v.x) ** 2 + (c.y - v.y) ** 2 < 24 * 24) {
          if (c.el === 'Omni') { for (const e of ELS) v.el[e] = Math.min(10, v.el[e] + 1); v.ph = Math.min(w.P.maxPheromone, v.ph + (w.round.omniPher || 0)); }
          else { v.el[c.el] = Math.min(10, v.el[c.el] + 1); if (w.round.omniPher) v.ph = Math.min(w.P.maxPheromone, v.ph + 0.5); }
          w.crystals.splice(i, 1);
          if (!c.team) w.events.push({ t: w.t, k: 'respawn', el: c.el, at: w.t + 8 });
          break;
        }
      }
    }
    for (const e of w.events) if (e.k === 'respawn' && !e.done && w.t >= e.at) { e.done = true; spawnCrystal(w, e.el); }
    if (w.events.length > 600) w.events = w.events.filter((e) => !(e.done || (e.k !== 'respawn' && w.t - e.t > 3)));
  }
  function stepTunnels(w, dt) { for (const t of w.tunnels) t.life -= dt; w.tunnels = w.tunnels.filter((t) => t.life > 0); }

  // ---------------------------------------------------------------------------------------
  // The games
  // ---------------------------------------------------------------------------------------
  function stepGame(w, dt) {
    if (w.game === 'race') {
      const v = w.vessels[0], s = w.switches[v.nextSwitch];
      if ((s.x - v.x) ** 2 + (s.y - v.y) ** 2 < s.r * s.r) {
        v.nextSwitch = (v.nextSwitch + 1) % w.switches.length; v.threaded++;
        if (v.nextSwitch === 0) { w.laps[0]++; if (w.laps[0] < 3) plugSwitches(w); }
        if (w.laps[0] >= 3) { v.finished = w.t; w.over = true; w.winner = 0; }
      }
      if (w.t > 600) { w.over = true; w.winner = -1; }
      return;
    }
    if (w.game === 'duel') {
      if (w.t >= 120) { w.over = true; const a = w.stats[0].hitsDealt, b = w.stats[1].hitsDealt; w.winner = a > b ? 0 : b > a ? 1 : -1; }
      return;
    }
    // brood
    if (w.t >= w.nextBrood) {
      w.nextBrood += w.P.broodEvery;
      const inside = nucleusClaim(w);
      const dom = inside[0] > inside[1] ? 0 : inside[1] > inside[0] ? 1 : -1;
      if (dom >= 0 && inside[dom] >= w.P.broodMin) { w.broods[dom]++; w.events.push({ t: w.t, k: 'brood', dom }); }
      if (w.broods[0] >= w.P.broodTarget || w.broods[1] >= w.P.broodTarget) { w.over = true; w.winner = w.broods[0] > w.broods[1] ? 0 : 1; }
    }
    if (w.t >= 240 && !w.over) { w.over = true; w.winner = w.broods[0] > w.broods[1] ? 0 : w.broods[1] > w.broods[0] ? 1 : -1; }
  }
  function nucleusClaim(w) { const c = [0, 0, 0]; w.grid.each(0, 0, w.P.nucleusR, (p) => { c[p.dom]++; }); return c; }

  function lead(w) {
    if (w.game === 'brood') { const c = nucleusClaim(w); return (w.broods[0] - w.broods[1]) * 1000 + (c[0] - c[1]); }
    if (w.game === 'duel') return w.stats[0].hitsDealt - w.stats[1].hitsDealt;
    return 0;
  }
  function sampleStats(w, dt) {
    if ((w.t * 2 | 0) === ((w.t - dt) * 2 | 0)) return;
    for (let d = 0; d < 2; d++) { const st = w.stats[d]; let n = 0; for (const u of w.drones) if (!u.dead && u.dom === d) n++; st.unitsAlive += n; st.unitSamples++; }
    w.stats[0].leadSamples.push(lead(w));
  }

  function summary(w) {
    const st = w.stats[0], T = Math.max(1, w.t), L = st.leadSamples;
    let changes = 0; for (let i = 1; i < L.length; i++) if (Math.sign(L[i]) !== 0 && Math.sign(L[i]) !== Math.sign(L[i - 1]) && Math.sign(L[i - 1]) !== 0) changes++;
    const half = L[Math.floor(L.length / 2)] || 0;
    return {
      game: w.game, I: w.I, t: +w.t.toFixed(1), winner: w.winner, finished: w.vessels[0].finished,
      playsPerMin: st.plays / T * 60, choiceShare: st.plays ? st.choicePlays / st.plays : 0,
      capShare: st.capT / T, brokeShare: st.brokeT / T, hitsDealt: st.hitsDealt, hitsTaken: st.hitsTaken, queenHits: st.queenHits,
      unitsAlive: st.unitSamples ? st.unitsAlive / st.unitSamples : 0, fightsPerMin: st.fights / T * 60,
      laneShare: (st.laneUnits + st.offLaneUnits) ? st.laneUnits / (st.laneUnits + st.offLaneUnits) : 0,
      margin: w.game === 'race' ? -(w.vessels[0].finished > 0 ? w.vessels[0].finished : 600) : w.game === 'duel' ? w.stats[0].hitsDealt - w.stats[1].hitsDealt : (w.broods[0] - w.broods[1]) + 0.01 * (nucleusClaim(w)[0] - nucleusClaim(w)[1]),
      leadChanges: changes, behindAtHalf: half < 0, broods: w.broods.slice(), playsByCard: st.playsByCard, silencedShare: st.silencedT / T,
    };
  }

  return { SHIPPED, CARDS, CASTES, ROUNDS, ROUND_ORDER, cost, COUNTER, GAMES, GAME_ORDER, LADDER, ELS, mulberry32,
    makeWorld, step, play, turnOver, hand, canPlay, faceUp, nextUp, summary, nucleusClaim, firstFresh, freshLaneIndex, liveMounds, nearestMound, nextPlugged, lv, regen, cruise };
})();
if (typeof module !== 'undefined') module.exports = TermiteCore;
