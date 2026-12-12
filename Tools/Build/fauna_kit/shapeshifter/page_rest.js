/* ---------- where they live: the galaxy from above */
const GAL = (() => {
  const g = SS.galaxy, cv = $('gal'), ctx = cv.getContext('2d'), W = cv.width, R_MAX = 58000, px = (W / 2 - 20) / R_MAX;
  const metal = (r) => Math.pow(10, -g.gradient * (r - g.sol) / g.ly_per_kpc), share = (r) => Math.min(1, g.at_sol * Math.pow(metal(r), -g.fixing));
  const say = (s) => (s >= 0.995 ? 'every fauna' : s >= 0.1 ? `1 in ${(1 / s).toFixed(1)}` : `1 in ${Math.round(1 / s).toLocaleString()}`);
  /* fauna as dots: violet where a shapeshifter, dim where fixed. Density thins past the rim as the game's disc does. */
  let seed = 7; const rn = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const dots = []; for (let i = 0; i < 5200; i++) { const r = Math.sqrt(rn()) * R_MAX, a = rn() * 6.283, keep = r > g.rim ? Math.exp(-(r - g.rim) / 6000) : 1; if (rn() > keep) continue; dots.push([r, a, rn() < share(r)]); }
  function draw(sel) {
    ctx.clearRect(0, 0, W, W); const c = W / 2;
    const grd = ctx.createRadialGradient(c, c, 0, c, c, R_MAX * px); for (let k = 0; k <= 12; k++) { const r = k / 12 * R_MAX, s = share(r), t = Math.min(1, Math.log10(s * 1e4) / 4); grd.addColorStop(k / 12, `rgba(${Math.round(30 + 150 * t)},${Math.round(34 + 90 * t)},${Math.round(60 + 190 * t)},${0.25 + 0.5 * t})`); }
    ctx.fillStyle = grd; ctx.beginPath(); ctx.arc(c, c, R_MAX * px, 0, 6.283); ctx.fill();
    for (const [r, a, sh] of dots) { ctx.fillStyle = sh ? 'rgba(214,180,255,0.95)' : 'rgba(120,150,180,0.38)'; const s = sh ? 2.6 : 1.5; ctx.fillRect(c + Math.sin(a) * r * px - s / 2, c - Math.cos(a) * r * px - s / 2, s, s); }
    ctx.font = '22px Literata, Georgia, serif'; ctx.textBaseline = 'middle';
    for (const r of [10000, 20000, 30000, 40000, 50000]) { ctx.strokeStyle = 'rgba(147,163,184,0.25)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(c, c, r * px, 0, 6.283); ctx.stroke(); ctx.fillStyle = 'rgba(147,163,184,0.8)'; ctx.fillText((r / 1000) + 'k ly', c + 6, c + r * px - 14); }
    ctx.strokeStyle = 'rgba(255,122,138,0.7)'; ctx.setLineDash([8, 8]); ctx.beginPath(); ctx.arc(c, c, g.rim * px, 0, 6.283); ctx.stroke(); ctx.setLineDash([]);
    const mark = (r, label, col, dx) => { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(c, c - r * px, 7, 0, 6.283); ctx.fill(); ctx.fillStyle = '#e6eef7'; ctx.fillText(label, c + (dx || 14), c - r * px); };
    mark(0, 'the centre', '#ffd27a'); mark(g.tumult, 'Tumult', '#ff7a8a', -100); mark(g.sol, 'Sol', '#5fe3ff'); ctx.fillStyle = 'rgba(255,122,138,0.95)'; ctx.fillText('the rim', c + 14, c - g.rim * px - 16);
    ctx.strokeStyle = '#ffd27a'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(c, c, Math.max(2, sel * px), 0, 6.283); ctx.stroke();
  }
  function paint() { const r = +$('rad').value, s = share(r); $('gBig').textContent = `${say(s)} is a shapeshifter`; $('gSub').textContent = `${r.toLocaleString()} light years out. Heavy elements here: ${metal(r).toFixed(2)} times Sol's.`; draw(r); }
  $('rad').addEventListener('input', paint);
  $('galTab').innerHTML = '<tr><th>Place</th><th>From the centre</th><th>Heavy elements, Sol = 1</th><th>Shapeshifters among fauna</th></tr>' + g.table.map((t) => `<tr><td>${t.place}</td><td class="n">${Math.round(t.r_ly).toLocaleString()} ly</td><td class="n">${t.metal.toFixed(2)}</td><td class="n">${say(t.share)}</td></tr>`).join('');
  paint();
  return { share, metal, paint, say };
})();

/* ---------- words and numbers */
(() => {
  const B = SS.bars, n = F.length, small = SMALL.length, parts = n - small, pct = (v) => (100 * v).toFixed(0) + '%', g = SS.galaxy;
  $('lede').textContent = `A shapeshifter is a fauna with no fixed form: a crystal, its prisms, and a skin that keeps changing. The fauna ladder says which body each prism count has, the mesh genome says how a skin gets from one body to the next, and together they are one body model that covers all ${small} one-crystal bodies and the colonies above them. Kill a prism or feed one and it turns into the nearest body of the new count. Catch it in the state of one species and it can be fixed as that species.`;
  $('railNote').textContent = `The rail is the ladder: every prism count from 1 to 20 and the bodies a shapeshifter can be at that count. Its skin is the same ${NV.toLocaleString()} vertices at every count and through every change, so nothing pops in or out. Its prisms ride the skin: each has a seat on a skin vertex and slides to the nearest seat of the next body.`;
  $('swLede').textContent = 'Tadpoles are the smallest shapeshifters: one prism, one crystal. A swarm of them draws the outline of a giant with a learned cellular automaton, in which every living cell is one tadpole. The outline grows from a single tadpole, heals when a piece is bitten out, and re-forms when the swarm is told to be a different giant. When enough tadpoles hold the outline they fuse: their prisms become the giant\'s prisms, their crystals merge twenty to one, and the swarm is one giant shapeshifter.';
  $('galLede').textContent = `Shapeshifters fill the outer reaches of the galaxy and thin out toward its centre. The rule follows the real Milky Way: its disc holds fewer heavy elements the further out you go (iron falls by ${g.gradient} dex per kiloparsec, measured from Cepheid stars), and here heavy elements are what fix a form. Where they are scarce, life stays unfixed.`;
  $('galNote').textContent = `The slope of heavy elements is measured (Trentin and others 2024, between 16,000 and 65,000 light years out; nearer the centre it is extended). Two numbers are chosen and are a co-owner's to tune: 1 fauna in ${Math.round(1 / g.at_sol)} is a shapeshifter at Sol's distance, and the share goes as heavy elements to the power of minus ${g.fixing}. With the measurement's own error the rim reads between ${pct(g.check.rim_share_range[0])} and ${pct(g.check.rim_share_range[1])}. Past ${g.check.all_shapeshifters_from_ly.toLocaleString()} light years every fauna is a shapeshifter.`;
  $('exLede').textContent = 'A proposal for the mechanic to come, built on what works on this page today. Fixed species can die out; shapeshifters cannot, because they are every species in turn. So the rim is the galaxy\'s seed bank, and a lost species is brought back by finding a shapeshifter in that species\' state and fixing it.';
  $('exCards').innerHTML = [
    ['A species goes extinct', ['When the last normal fauna of a species in the sea dies, the species is extinct: its cells stop spawning it, and what ate it or was eaten by it feels the gap.', 'Its form is not lost. Every species on the ladder is a state some shapeshifter passes through, and this page measures that every one of them can be reached.']],
    ['The mission', ['Fly out toward the rim, where shapeshifters are common. The nearer the centre a species lived, the longer the trip.', 'Find a shapeshifter and bring it to the right state: the species\' prism count, by killing or feeding prisms, and the species\' form, by waiting for its drift or steering it. The meter above is that test: 90% or more of one species, and no state reads 90% for two.', 'A special vessel carries it. An artifact does the three things the buttons above do: hold the skin still, steer its drift, and convert it. Then carry the new fauna home and release it.']],
    ['Built here, and still open', ['Built and measured on this page: the state meter, holding, steering to any species, converting into the species\' designed body, and the same for a giant made from a swarm.', 'Open, for a co-owner: how many converted fauna restore a species, whether an artifact is tied to one species or one element, which vessels can carry a giant, and what extinction does to a cell\'s ecology. None of this is in the game yet.']],
  ].map(([h, ps]) => `<div class="card"><h3>${h}</h3>${ps.map((p) => `<p>${p}</p>`).join('')}</div>`).join('');
  const rows = [], pf = (ok) => `<td class="${ok ? 'pass' : 'fail'}">${ok ? 'Pass' : 'Fail'}</td>`;
  const row = (what, bar, got, ok) => rows.push(`<tr><td>${what}</td><td>${bar}</td><td>${got}</td>${ok === null ? '<td>Reported</td>' : pf(ok)}</tr>`);
  row('Every form has a skin', `all ${n}; the median body vertex within ${SS.bar_floors.fit_median_pct}% of the body's length of its skin`, `${B.missing.length ? B.missing.length + ' missing' : 'all ' + n}; median ${B.fit.median.toFixed(2)}%, worst ${B.fit.worst[1]} at ${(+B.fit.worst[0]).toFixed(1)}%`, B.fit.pass_);
  if (B.fit.by_kind) { const k = B.fit.by_kind, say = (x, w) => (x ? `${x.n} ${w}: median ${x.median.toFixed(2)}%, ${x.over_3} over 3%, skin standing off the body ${x.negative_median.toFixed(1)}%` : '');
    row('The fit, by kind of body', 'reported: a skin of ribbons and tubes fits limbs better than woven barrels', [say(k.small, 'one-crystal bodies'), say(k.part, 'colony members')].filter(Boolean).join('; '), null); }
  row('One prism down, one prism up', 'every one-crystal body has a line that passes to a body one prism fewer and one more', B.step.no_viable_down.length + B.step.no_viable_up.length ? `none down for ${B.step.no_viable_down.join(', ') || 'no body'}; none up for ${B.step.no_viable_up.join(', ') || 'no body'}` : `all ${small}`, B.step.pass_);
  row('The nearest body is the one it turns into', `for ${pct(SS.bar_floors.nearest_viable_share)} of steps the nearest body's line passes (stretch)`, pct(B.step.nearest_viable), B.step.stretch);
  row('Lines that pass, turning', 'no strand leaves the body, none under half its length, the body never draws in under 0.8 of its reach', `${pct(B.step.viable_share)} of ${B.step.lines.toLocaleString()} lines; worst strand keeps ${pct(B.step.shrink_worst)}, worst reach ${pct(B.step.extent_worst)}`, null);
  row('The same lines, straight (the mesh genome\'s own blend)', 'the same bar', `${pct(B.step.straight_viable_share)} pass; the worst strand keeps a median ${pct(B.step.straight_shrink_median)} of its length`, null);
  row('Every species can be reached', `from the Tadpole, on passing lines only, all ${small}`, `${B.reach.reached} of ${B.reach.of}` + (B.reach.not_reached.length ? `; not ${B.reach.not_reached.slice(0, 6).join(', ')}` : ''), B.reach.pass_);
  row('The right state names one species', `no state reads ${pct(MATCH_MIN)} for two species: every pair of one count is over ${SS.bar_floors.state_gap.toFixed(1)} apart`, `closest pair ${B.state.closest[1]} and ${B.state.closest[2]}, ${B.state.gap.toFixed(2)} apart`, B.state.pass_);
  row('Prisms have seats on the skin', `the median prism within ${SS.bar_floors.seat_median_u} u of its seat`, `median ${B.seats.median.toFixed(2)} u over ${B.seats.prisms.toLocaleString()} prisms; 95% within ${B.seats.p95.toFixed(1)} u; worst ${B.seats.worst[1]} at ${(+B.seats.worst[0]).toFixed(1)} u`, B.seats.pass_);
  if (SW) for (const k of SW.goals) { const b = SW.bars[k], f = SW.bar_floors;
    row(`Swarm automaton, ${k}`, `grown in 96 steps ${f.grown}, held to 480 steps ${f.held}, regrown in 96 steps after ${pct(1 - b.cut_left)} is cut ${f.regrown}, re-formed from the other giant in 144 steps ${f.reformed}; cells within ${pct(f.count)}`, `grown ${b.grown.toFixed(2)}${b.grown_192 !== undefined ? ` (${b.grown_192.toFixed(2)} given 192 steps)` : ''}, held ${b.held.toFixed(2)}, regrown ${b.regrown.toFixed(2)}, re-formed ${b.reformed.toFixed(2)}; cells at 96 steps ${b.cells.join(', ')} of ${b.want}`, b.pass); }
  if (TESTS) for (const t of TESTS.rows) row(t.what, t.bar, t.got, t.pass);
  $('barTab').innerHTML = '<tr><th>What is measured</th><th>The bar, set before the run</th><th>Measured</th><th></th></tr>' + rows.join('');
  $('numLede').textContent = 'Every bar was written down before it was measured, and a failure is shown as a failure. Two were added after the first run: the half-hour hold, when that run showed the whale creeping, and the second giant\'s fusing, before its swarm had ever grown.';
  $('barNote').textContent = (TESTS ? `Page checks ran headless in Chromium on ${TESTS.when}. ` : 'The page checks have not run on this build. ') + 'Nothing here is in Unity or the Fauna Lab.';
  $('how').innerHTML = [
    `<b>One skin.</b> Every body, from the Tadpole to a whale's rib, is fitted with the same mesh genome: 16 ribbons and 16 tubes, ${NV.toLocaleString()} vertices, ${DIM.toLocaleString()} numbers. ${n} forms are fitted: ${small} one-crystal bodies and ${parts} colony members.`,
    '<b>A turning line.</b> A change of body runs along a line between two genomes on which every strand keeps its length: each of its segments changes length evenly and turns the short way round. The mesh genome\'s own straight blend shortens a limb that points a different way at each end; the table shows both. A change takes as long as its longest stride needs, so no part of the skin crosses more than a sixteenth of the body in a thirtieth of a second.',
    '<b>The ladder chooses.</b> At a new prism count the shapeshifter turns into the nearest body of that count whose line passes the bar. Left alone it drifts sideways between bodies of its count.',
    `<b>The right state.</b> Match is 1 minus the genome distance to a species, over the usual distance between neighbouring species of one count. At ${pct(MATCH_MIN)} with the right prism count it can be converted, and it becomes the species' own designed body.`,
    `<b>The swarm.</b> One Growing Neural Cellular Automaton (Mordvintsev and others 2020), told which giant to draw${SW ? `, trained for ${SW.trained_iters.toLocaleString()} steps on one processor core` : ''}. A living cell holds a tadpole. Fusing gives each prism of the giant one tadpole\'s prism, so no prism is made or lost. The Volvox swarm carries its daughter as a bud on the rear wall, where a real Volvox\'s daughters begin, and lets it go inward when it fuses.`,
  ].map((t) => `<li>${t}</li>`).join('');
  $('limits').innerHTML = [
    'Half way along a line the body is a tangle, not a creature: left and right are not kept the same, because strands are paired by nearness, not by symmetry.',
    'A skin is ribbons and tubes. It follows limbs well and woven sheets badly, so the colony members with barrels of membrane fit worst.',
    'The bar does not measure strands passing through each other or through the crystal during a turn.',
    'Older genomes were fitted to each species\' Time form where it has one; the newest to the body as its spec grows it. A converted body shows the same form its genome was fitted to.',
    'The swarm\'s outline is flat with a thickness, seen best from above. Only the Whale and the Volvox have swarm outlines; Giant and Kaiju colonies are reached from them by the ladder\'s own growth, which this page does not show.',
    'The automaton has no sense of place. An earlier training of it crept about one cell in 3,000 steps; this one held still through the half-hour check. The page still moves a body back a cell if it has crept most of one.',
    'Extinction and restoration are a proposal. The rule for the galaxy uses two chosen numbers. Nothing is in Unity or the Fauna Lab.',
  ].map((t) => `<li>${t}</li>`).join('');
})();

/* ---------- the clock */
const CLOCK = { manual: false, last: 0, frames: 0, t0: performance.now() };
function stepAll(dt) { HERO.step(dt); SWARM.step(dt); }
function frame(now) {
  if (!CLOCK.manual) { const dt = Math.min(0.05, CLOCK.last ? (now - CLOCK.last) / 1000 : 0.016); CLOCK.last = now; stepAll(dt);
    if (HERO.tank.view.seen) HERO.draw(); if (SWARM.tank.view.seen) SWARM.draw(); HERO.paint(); SWARM.paint(); CLOCK.frames++; }
  requestAnimationFrame(frame);
}
HERO.paint(true); SWARM.paint(true); requestAnimationFrame(frame);
window.__ss = { SS, SW, F, HERO, SWARM, GAL, CLOCK, stepAll, shiftVec, meshOf, gen, formV, gdist, f16, hungarian, NV, DIM, SMALL, BYCOUNT, formIdx, scaleOf, centreW, D_STATE, MATCH_MIN,
  advance(sec, dt) { dt = dt || 1 / 30; for (let t = 0; t < sec - 1e-9; t += dt) stepAll(dt); HERO.draw(); SWARM.draw(); HERO.paint(true); SWARM.paint(true); } };
