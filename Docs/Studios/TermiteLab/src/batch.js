// Termite Lab batch: matches, the fun scorecard, the control index. Pure: no drawing.
'use strict';
const TermiteBatch = (function () {
  const C = (typeof TermiteCore !== 'undefined') ? TermiteCore : require('./core.js');
  const B = (typeof TermiteBots !== 'undefined') ? TermiteBots : require('./bots.js');

  // One match: P1 (dom 0) flies `style`, P2 flies `rival` (or the ladder's). A race is two solo worlds.
  function match(opts) {
    const dt = opts.dt || 1 / 30;
    if (opts.game === 'race') {
      const a = solo(opts, opts.style, dt), b = solo(opts, opts.rival || 'expert', dt);
      const s = a.sum; s.rivalT = b.sum.finished; s.winner = a.sum.finished < 0 ? 1 : b.sum.finished < 0 ? 0 : a.sum.finished <= b.sum.finished ? 0 : 1;
      return s;
    }
    const lad = C.LADDER[opts.game][(opts.intensity || 2) - 1];
    const w = C.makeWorld({ game: opts.game, intensity: opts.intensity, seed: opts.seed, round: opts.round, P: opts.P, styles: [opts.style, opts.rival || lad.rival] });
    const queens = w.vessels.filter((v) => v.kind === 'queen');
    B.init(w, queens[0], opts.style, opts.seed); B.init(w, queens[1], opts.rival || lad.rival, opts.seed + 1000);
    while (!w.over) { for (const q of queens) B.decide(w, q, dt); C.step(w, dt); }
    return C.summary(w);
  }
  function solo(opts, style, dt) {
    const w = C.makeWorld({ game: 'race', intensity: opts.intensity, seed: opts.seed, round: opts.round, P: opts.P, styles: [style] });
    B.init(w, w.vessels[0], style, opts.seed);
    while (!w.over) { B.decide(w, w.vessels[0], dt); C.step(w, dt); }
    return { w, sum: C.summary(w) };
  }

  const mean = (a) => a.length ? a.reduce((s, x) => s + x, 0) / a.length : 0;
  const r2 = (x) => Math.round(x * 100) / 100;

  // The scorecard: per game, the expert against the ladder's rival at I2, plus the controls.
  // Columns are the Clash Royale itch decomposed (TERMITE_LAB.md, "The itch, as columns").
  function scorecard(opts) {
    opts = opts || {};
    const round = opts.round || 'r6', seeds = opts.seeds || [1, 2, 3, 4], I = opts.intensity || 2, rows = [];
    for (const game of opts.games || C.GAME_ORDER) {
      for (const style of opts.styles || ['expert', 'rookie', 'spam', 'bank', 'none', 'autopilot', 'scatter']) {
        const ms = seeds.map((seed) => match({ game, style, rival: game === 'race' ? 'expert' : null, seed, round, intensity: I, P: opts.P }));
        rows.push(row(game, style, ms));
      }
    }
    return rows;
  }
  function row(game, style, ms) {
    return {
      game, style, n: ms.length,
      win: r2(mean(ms.map((m) => m.winner === 0 ? 1 : m.winner === -1 ? 0.5 : 0))),
      margin: r2(mean(ms.map((m) => m.margin))),
      time: r2(mean(ms.map((m) => m.game === 'race' ? (m.finished > 0 ? m.finished : 600) : m.t))),
      plays: r2(mean(ms.map((m) => m.playsPerMin))),
      choice: r2(mean(ms.map((m) => m.choiceShare))),
      leak: r2(mean(ms.map((m) => m.capShare))),
      broke: r2(mean(ms.map((m) => m.brokeShare))),
      hits: r2(mean(ms.map((m) => m.hitsDealt))),
      qhits: r2(mean(ms.map((m) => m.queenHits))),
      taken: r2(mean(ms.map((m) => m.hitsTaken))),
      units: r2(mean(ms.map((m) => m.unitsAlive))),
      fights: r2(mean(ms.map((m) => m.fightsPerMin))),
      lane: r2(mean(ms.map((m) => m.laneShare))),
      swings: r2(mean(ms.map((m) => m.leadChanges))),
      comeback: r2(mean(ms.filter((m) => m.behindAtHalf).map((m) => m.winner === 0 ? 1 : 0))),
      silenced: r2(mean(ms.map((m) => m.silencedShare))),
      cards: topCards(ms),
    };
  }
  function topCards(ms) { const c = {}; for (const m of ms) for (const k in m.playsByCard) c[k] = (c[k] || 0) + m.playsByCard[k]; return Object.entries(c).sort((a, b) => b[1] - a[1]).map(([k, n]) => k + ' ' + n).join(', '); }

  // The control index: how much of the result your PLACEMENT and your FLYING decide, between the
  // Starlings (neither: you only pick) and the Angler (both, and you aim each beam).
  function control(rows) {
    const out = {};
    for (const game of new Set(rows.map((r) => r.game))) {
      const g = (s) => rows.find((r) => r.game === game && r.style === s) || {};
      const metric = (r) => r.margin || 0;
      const ex = metric(g('expert')), ap = metric(g('autopilot')), sc = metric(g('scatter')), no = metric(g('none'));
      const span = Math.abs(ex - no) || 1e-9;
      out[game] = { flying: r2((ex - ap) / span), placing: r2((ex - sc) / span), cards: r2((ex - no) / span) };
    }
    return out;
  }

  // The verifier's batch: small, fast, deterministic.
  function runBatch(opts) { opts = opts || {}; return scorecard({ round: opts.round || 'r6', seeds: opts.seeds || [1, 2], games: opts.games, styles: opts.styles || ['expert', 'none'], intensity: opts.intensity }); }

  return { match, scorecard, control, runBatch };
})();
if (typeof module !== 'undefined') module.exports = TermiteBatch;
