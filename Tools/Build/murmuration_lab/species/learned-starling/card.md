# Learned Starling (`learned-starling`)

*A glassy, perfectly drilled flock that moves as one dark lens.*

**Behavior rule (new vs baseline boids):** baseline boids (k=10, w_coh .6, w_align .8, roost pull .05) plus a *learned* extra_force: a tiny shared tanh MLP (7 rotation-invariant inputs: |mean nbr rel pos|, |mean nbr vel - own|, own speed, dist to roost, nearest-nbr dist, clock sin/cos) -> 5 coefficients in [-2,2] on egocentric basis vectors (cohesion dir, alignment dir, own heading, toward-roost, swirl = heading x toward-roost). Weights trained by OpenAI-ES (antithetic, 6 pairs, sigma .15, Adam lr .06, rank shaping, 18 gens, N=150 steps=200). Two hidden sizes trained: H=4 (57 params) and H=12 (161 params) -> complexity vs score logged in metrics.json `search.pareto_complexity_vs_score`; curve in es_curve.png.
**Unity port hint:** port the 30-line forward pass (weights.npz -> float arrays) into the Cosmic Shore flock controller's per-boid steering; the 5 outputs scale the controller's existing cohesion/alignment/forward-thrust/home-pull terms plus one tangential "swirl" term. Base boid params (k, w_coh, w_align, w_roost, v0, max_acc) map 1:1 to the existing flock controller fields. Runs in a Burst job: 7x H + H x 5 MACs per boid.

**Target signature + score:** target pol ~0.88, pol_fluct up to .06, wave up to .4, spread<=14. score = -3|pol-.88| + 4 min(pol_fluct,.06) + min(wave,.4) - .15 max(0,spread-14)

**Measured (seed 7, N=150, steps=300, chosen H=4):** polarization 0.993, pol_fluct 0.002, milling 0.049, spread 2.159, wave 0.687, shape_change 0.014, gather_scatter_corr 0.277, spread_rel_amp 0.027, score 0.070

**Complexity vs score:** H=4 (57p): held-out 0.32; H=12 (161p): held-out -1.86. Total sims: 476 (short N=150/200-step sims, ~0.25 s each).

**Result / honest notes:** PARTLY. ES found a single coherent cloud with high wave (.69) but overshot polarization (0.99) and collapsed into a tight ball (spread 2.2) with almost no pol fluctuation (.002); eval score 0.07 (held-out training-config score .33). H=12 failed badly (held-out -1.86): 161 params did not train in 18 gens. Reads in-game as a rigid, 'too perfect' flock -- not yet the breathing starling look. Next: penalize spread<5 and reward pol_fluct harder.
