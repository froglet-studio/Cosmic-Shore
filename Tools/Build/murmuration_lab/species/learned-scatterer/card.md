# Learned Scatterer (`learned-scatterer`)

*An amber swarm that breathes on a clock: gather tight, then burst apart.*

**Behavior rule (new vs baseline boids):** baseline boids (k=10, w_coh .6, w_align .8, roost pull .05) plus a *learned* extra_force: a tiny shared tanh MLP (7 rotation-invariant inputs: |mean nbr rel pos|, |mean nbr vel - own|, own speed, dist to roost, nearest-nbr dist, clock sin/cos) -> 5 coefficients in [-2,2] on egocentric basis vectors (cohesion dir, alignment dir, own heading, toward-roost, swirl = heading x toward-roost). Weights trained by OpenAI-ES (antithetic, 6 pairs, sigma .15, Adam lr .06, rank shaping, 18 gens, N=150 steps=200). Two hidden sizes trained: H=4 (57 params) and H=12 (161 params) -> complexity vs score logged in metrics.json `search.pareto_complexity_vs_score`; curve in es_curve.png.
**Unity port hint:** port the 30-line forward pass (weights.npz -> float arrays) into the Cosmic Shore flock controller's per-boid steering; the 5 outputs scale the controller's existing cohesion/alignment/forward-thrust/home-pull terms plus one tangential "swirl" term. Base boid params (k, w_coh, w_align, w_roost, v0, max_acc) map 1:1 to the existing flock controller fields. Runs in a Burst job: 7x H + H x 5 MACs per boid.

**Target signature + score:** spread(t) tracks a sin clock (period 120 steps, given as input). score = 1.5 corr(spread, clock, best lag<=10) + 3 min(rel amplitude,.4) - .1 max(0,spread-22)

**Measured (seed 7, N=150, steps=300, chosen H=12):** polarization 0.443, pol_fluct 0.122, milling 0.189, spread 13.718, wave 0.173, shape_change 0.226, gather_scatter_corr 0.906, spread_rel_amp 0.405, score 2.559

**Complexity vs score:** H=4 (57p): held-out 2.40; H=12 (161p): held-out 2.63. Total sims: 476 (short N=150/200-step sims, ~0.25 s each).

**Result / honest notes:** YES. corr(spread, clock) = 0.91 on held-out seed, relative spread amplitude .41, score 2.56. Scatter phase breaks into several small clumps that re-merge on the gather phase. Only species where the larger net (H=12, 161 params) won (held-out 2.64 vs 2.40 for H=4) -- the clock-dependent policy benefits from capacity. Best of the family.
