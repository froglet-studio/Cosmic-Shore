// Termite Lab bots: they write the SAME input a pad writes (a point to fly toward, a card slot to press),
// never the queen's or a drone's state (the game's AIPilot rule). Styles are parameter sets.
'use strict';
const TermiteBots = (function () {
  const C = (typeof TermiteCore !== 'undefined') ? TermiteCore : require('./core.js');
  const ELS = C.ELS;

  // A style: how it spends (asap / bank), whether it reads the board (expert utilities), its noise.
  const STYLES = {
    none:     { label: 'No cards (ability off)', plays: false },
    spam:     { label: 'Spammer: any card the moment it is affordable', plays: true, spend: 'asap', smart: false },
    bank:     { label: 'Banker: saves to 9, then the best card', plays: true, spend: 'bank', smart: true },
    expert:   { label: 'Expert: reads the board, lanes, counters', plays: true, spend: 'smart', smart: true, lanes: true },
    trickle:  { label: 'Trickler: the round-4 expert, any useful card the moment it is affordable', plays: true, spend: 'smart', smart: true, lanes: true, pushAt: 0 },
    rookie:   { label: 'Rookie: the expert, late and sloppy', plays: true, spend: 'smart', smart: true, lanes: true, noise: 140, delay: 1.1, misplay: 0.3 },
    autopilot:{ label: 'Control: expert cards, the queen roams on her own', plays: true, spend: 'smart', smart: true, roam: true },
    scatter:  { label: 'Control: expert, but every card lands somewhere random', plays: true, spend: 'smart', smart: true, lanes: true, randPlace: true },
  };

  function init(w, v, style, seed) {
    v.bot = { style: STYLES[style] || STYLES.expert, styleId: style, rnd: C.mulberry32(seed * 131 + v.id * 7), wait: 0, plan: null, planT: 0, roam: null };
    if (v.bot.style.randPlace) v.randPlace = true;
  }

  const d2 = (a, b) => (a.x - b.x) ** 2 + (a.y - b.y) ** 2;
  function rivalQueen(w, v) { return w.vessels.find((o) => o.kind === 'queen' && o.dom !== v.dom); }
  function enemyDronesNear(w, v, x, y, r) { let n = 0; for (const d of w.drones) if (!d.dead && d.dom !== v.dom && (d.x - x) ** 2 + (d.y - y) ** 2 < r * r) n++; return n; }
  function ownDrones(w, v, type) { let n = 0; for (const d of w.drones) if (!d.dead && d.owner === v && (!type || d.type === type)) n++; return n; }
  function enemyMound(w, v) { let best = null, bd = 1e12; for (const m of w.mounds) if (m.dom !== v.dom && m.alive > 0) { const q = d2(m, v); if (q < bd) { bd = q; best = m; } } return best; }
  function nearestRaider(w, v) { let best = null, bd = 1e12; for (const o of w.vessels) if (o.kind === 'raider' && o.dom !== v.dom) { const q = d2(o, v); if (q < bd) { bd = q; best = o; } } return best ? { o: best, d: Math.sqrt(bd) } : null; }
  function nearestCrystal(w, v, r) { let best = null, bd = r * r; for (const c of w.crystals) { if (c.team && c.owner !== v.dom) continue; const q = d2(c, v); if (q < bd) { bd = q; best = c; } } return best; }

  // ---- where to fly ----
  function steer(w, v, dt) {
    const b = v.bot, st = b.style;
    if (st.roam) { // control: the queen ignores the board
      if (!b.roam || d2(b.roam, v) < 60 * 60) { const a = b.rnd() * 6.283, r = b.rnd() * w.P.arenaR * 0.85; b.roam = { x: Math.cos(a) * r, y: Math.sin(a) * r }; }
      return b.roam;
    }
    if (b.plan && b.plan.fly && w.t < b.planT) return b.plan.fly;
    if (w.game === 'race') {
      const s = w.switches[v.nextSwitch];
      return { x: s.x, y: s.y };
    }
    const cr = nearestCrystal(w, v, 260); if (cr) return cr;
    const rq = rivalQueen(w, v), raid = nearestRaider(w, v);
    // Round 5 on (the expert and the rookie): a swarm chasing the queen is dragged across her own wake - turn across
    // its bearing so the alates fly through the trail she just laid (they break on rival mass).
    if (w.round.wake && st.lanes) {
      let sx = 0, sy = 0, n = 0;
      for (const d of w.drones) if (!d.dead && d.dom !== v.dom && d.type === 'alate' && (d.x - v.x) ** 2 + (d.y - v.y) ** 2 < 320 * 320) { sx += d.x; sy += d.y; n++; }
      if (n >= 2) { const bx = v.x - sx / n, by = v.y - sy / n, L = Math.hypot(bx, by) || 1, side = (v.id & 1) ? 1 : -1;
        return { x: v.x + (bx / L) * 120 + (-by / L) * side * 220, y: v.y + (by / L) * 120 + (bx / L) * side * 220 }; }
    }
    if (w.game === 'duel') {
      // Keep a raider at arm's length; hover near your own soldiers; drift toward the rival with soldiers out.
      if (raid && raid.d < 220 && ownDrones(w, v, 'soldier') + ownDrones(w, v, 'escort') < 3) return { x: v.x + (v.x - raid.o.x), y: v.y + (v.y - raid.o.y) };
      if (rq) { const a = Math.atan2(rq.y - v.y, rq.x - v.x) + Math.PI / 2, r = 330; return { x: rq.x - Math.cos(a - Math.PI / 2) * r + Math.cos(a) * 120, y: rq.y - Math.sin(a - Math.PI / 2) * r + Math.sin(a) * 120 }; }
      return { x: 0, y: 0 };
    }
    // brood: loop through the nucleus (the queen's own trail is claim mass)
    const own = C.nearestMound(w, v, 0, 0);
    if (enemyDronesNear(w, v, 0, 0, w.P.nucleusR + 80) >= 3) return { x: 0, y: 0 };
    const a = w.t * 0.55 + v.dom * 3.14, r = w.P.nucleusR * 0.55;
    return own && d2(own, { x: 0, y: 0 }) < w.P.nucleusR ** 2 ? { x: Math.cos(a) * r * 1.4, y: Math.sin(a) * r * 1.4 } : { x: Math.cos(a) * r, y: Math.sin(a) * r };
  }

  // ---- which card (utility of each face-up card right now; 0 = not now) ----
  function utility(w, v, slot) {
    const h = slot.card; if (!h) return 0;
    const id = slot.id, ph = v.ph, rq = rivalQueen(w, v), em = enemyMound(w, v), myMounds = C.liveMounds(w, v);
    const inNucleus = v.x * v.x + v.y * v.y < w.P.nucleusR ** 2;
    const blastR = C.lv(v, 'Charge') * 30 + 30;
    const threat = enemyDronesNear(w, v, v.x, v.y, 220);
    // what the rival has on the board near me (the expert reads and counters, round 4 on)
    const seen = { soldier: 0, alate: 0, worker: 0, sapper: 0, escort: 0 };
    if (w.round.counters) for (const d of w.drones) if (!d.dead && d.dom !== v.dom && (d.x - v.x) ** 2 + (d.y - v.y) ** 2 < 450 * 450) seen[d.type]++;
    const k = w.round.counters ? 1 : 0;
    switch (id) {
      case 'autothysis': {
        const clump = enemyDronesNear(w, v, v.x, v.y, blastR * 1.6 + 30);
        const vesselNear = w.vessels.some((o) => o.dom !== v.dom && o.dom !== 2 && d2(o, v) < (blastR * 1.4) ** 2);
        let wild = 0; if (w.game === 'race') w.grid.each(v.x, v.y, blastR, (p) => { if (p.dom === 2) wild++; });
        return (clump >= 3 ? 9 : vesselNear ? 8 : wild >= 3 ? 7 : 0) + k * (seen.alate >= 3 ? 3 : 0);
      }
      case 'teamCrystal': return ph >= 8 ? 3 : 0;
      case 'queenDrones': return w.game === 'race' ? (C.nextPlugged(w, v) ? 6 : 0) : threat ? 7 : (inNucleus ? 6 : 4);
      case 'moundDrones': return 5;
      case 'teleport': {
        if (w.game === 'race') { const s = w.switches[v.nextSwitch]; return d2(s, v) > 260 ** 2 ? 8 : 0; }
        const tgt = w.game === 'brood' ? { x: 0, y: 0 } : rq; return tgt && d2(tgt, v) > 500 ** 2 ? 5 : 0;
      }
      case 'newMound': return w.game === 'brood' && inNucleus && myMounds === 0 ? 9 : w.game === 'brood' && inNucleus ? 4 : 0;
      case 'alates': {
        if (w.game === 'race') { const s = C.nextPlugged(w, v); return s && d2(s, v) > 200 ** 2 ? 8 : 0; }
        return (rq && d2(rq, v) < 700 ** 2 ? 6 : 3) + k * (seen.soldier >= 2 ? 3 : 0);
      }
      case 'surge': return (ownDrones(w, v) >= 6 || w.game === 'race') && ph >= 6 ? 5 : 0;
      case 'soldiers': {
        if (w.game === 'race') { const raid = nearestRaider(w, v); return raid && raid.d < 350 ? 7 : 0; }
        const raid = nearestRaider(w, v);
        if (raid && raid.d < 300) return 8;
        if (threat >= 2) return 8;
        const ctr = k * ((seen.worker + seen.sapper >= 2 ? 3 : 0) - (seen.alate >= 2 ? 4 : 0));
        if (w.game === 'duel') return (rq && d2(rq, v) < 450 ** 2 ? 7 : 4) + ctr;
        return (inNucleus ? 5 : 3) + ctr;
      }
      case 'workers': {
        if (w.game === 'race') { const s = C.nextPlugged(w, v); return w.round.raceWorkers && s && d2(s, v) < 500 ** 2 && d2(s, v) > 150 ** 2 ? 6 : 0; }
        if (w.game === 'brood') return myMounds ? 6 : (inNucleus ? 6 : 3);
        return 2;
      }
      case 'mound': {
        if (w.game !== 'brood') return w.game === 'duel' && myMounds === 0 && ph >= 8 ? 2 : 0;
        return inNucleus && myMounds === 0 ? 9 : inNucleus && myMounds < 2 ? 5 : 0;
      }
      case 'sappers': {
        if (w.game === 'race') { const s = C.nextPlugged(w, v); return s && w.lad.shielded > 0 && d2(s, v) > 250 ** 2 ? 7 : 0; }
        return em && d2(em, v) < 900 ** 2 ? 8 : (w.game === 'brood' ? 2 : 0);
      }
      case 'tunnel': {
        if (w.game === 'race') { const s = w.switches[v.nextSwitch]; const ahead = Math.cos(Math.atan2(s.y - v.y, s.x - v.x) - v.hd); return w.round.burrow && ahead > 0.9 && d2(s, v) > 450 ** 2 ? 7 : 0; }
        if (w.round.burrow) { const tgt = w.game === 'brood' ? { x: 0, y: 0 } : rivalQueen(w, v); if (tgt && d2(tgt, v) > 550 ** 2 && Math.cos(Math.atan2(tgt.y - v.y, tgt.x - v.x) - v.hd) > 0.85) return 6; }
        const sap = slotFace(w, v, 'Space') === 'tunnel' && C.faceUp(w, v, 'Space');
        return em && d2(em, v) > 600 ** 2 && ph >= 6 ? 4 : 0;
      }
    }
    return 0;
  }
  function slotFace(w, v, el) { return C.faceUp(w, v, el); }

  function decide(w, v, dt) {
    const b = v.bot, st = b.style;
    // where to fly (with the rookie's sloppiness)
    const tgt = steer(w, v, dt);
    let tx = tgt.x, ty = tgt.y;
    if (st.noise) { if (!b.jit || b.jitT < w.t) { b.jit = { x: (b.rnd() - 0.5) * st.noise * 2, y: (b.rnd() - 0.5) * st.noise * 2 }; b.jitT = w.t + 1.5; } tx += b.jit.x; ty += b.jit.y; }
    v.input.tx = tx; v.input.ty = ty;
    if (!st.plays) return;
    b.wait -= dt; if (b.wait > 0) return;
    b.wait = st.delay ? st.delay * (0.5 + b.rnd()) : 0.25;
    const hand = C.hand(w, v).map((s, i) => Object.assign({ i }, s));
    const ok = hand.filter((s) => s.ok);
    if (!ok.length) return;
    if (st.spend === 'asap') { const s = ok[(b.rnd() * ok.length) | 0]; v.input.play = s.i; return; }
    if (st.spend === 'bank' && v.ph < 9) return;
    let best = null, bu = 0;
    for (const s of ok) { const u = utility(w, v, s); if (u > bu) { bu = u; best = s; } }
    if (st.misplay && b.rnd() < st.misplay) best = ok[(b.rnd() * ok.length) | 0];
    if (!best) { if (v.ph >= w.P.maxPheromone - 0.05) { best = ok.reduce((a, s) => (utility(w, v, s) >= utility(w, v, a) ? s : a), ok[0]); } else return; }
    // turn over a slot whose face-up card is useless while its other card is what the board wants
    if (st.smart && w.round.turnOver) {
      for (const s of hand) { if (!s.next) continue; const uNow = s.card ? utility(w, v, s) : 0, nc = C.CARDS[s.next], uNext = utility(w, v, { id: s.next, card: nc, i: s.i });
        if (uNow <= 2 && uNext >= 7 && v.ph >= C.cost(w, s.next) + w.round.turnOver) { v.input.turn = s.i; b.wait = 0.2; return; } }
    }
    if (st.spend === 'smart' && bu < 1) return; // the expert never sits on pheromone: tempo is the game (round-4 finding)
    // Round 5 on: answer a threat at once (utility >= 7), otherwise bank to `pushAt` and push (the banker beat the
    // trickling expert by 0.81 in the round-5 duel: a push of several cards at once beats a drip of single cards).
    if (st.spend === 'smart' && w.round.wake && bu < 7 && v.ph < (st.pushAt != null ? st.pushAt : 7)) return;
    // The lane technique (expert): offensive units go out along a fresh lane laid from the target back to here.
    if (st.lanes && w.round.lanes && best.card && best.card.kind === 'unit' && (best.id === 'soldiers' || best.id === 'sappers')) {
      const goal = best.id === 'sappers' ? enemyMound(w, v) : rivalQueen(w, v);
      const li = C.freshLaneIndex(w, v, v.x, v.y);
      if (goal && li < 0 && d2(goal, v) > 260 ** 2 && !b.plan) {
        // fly a pass at the target and back, then play on the lane (plan expires)
        b.plan = { fly: { x: goal.x, y: goal.y }, card: best.i, phase: 'out' }; b.planT = w.t + 6; return;
      }
    }
    if (b.plan && b.plan.phase === 'out') {
      // turn home once close: the lane now runs from the target back to the queen
      const goal = b.plan.fly; if (d2(goal, v) < 220 ** 2 || w.t >= b.planT) { b.plan = { fly: { x: v.x - (goal.x - v.x) * 2, y: v.y - (goal.y - v.y) * 2 }, card: b.plan.card, phase: 'back' }; b.planT = w.t + 2.2; }
      return;
    }
    if (b.plan && b.plan.phase === 'back') { if (w.t >= b.planT) { v.input.play = b.plan.card; b.plan = null; } return; }
    v.input.play = best.i;
  }

  return { STYLES, init, decide, utility };
})();
if (typeof module !== 'undefined') module.exports = TermiteBots;
