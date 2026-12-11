# Learned Mill (`learned-mill`)

*A slow teal vortex that turns over itself above the roost.*

**Behavior rule (new vs baseline boids):** baseline boids (k=10, w_coh .6, w_align .8, roost pull .05) plus a *learned* extra_force: a tiny shared tanh MLP (7 rotation-invariant inputs: |mean nbr rel pos|, |mean nbr vel - own|, own speed, dist to roost, nearest-nbr dist, clock sin/cos) -> 5 coefficients in [-2,2] on egocentric basis vectors (cohesion dir, alignment dir, own heading, toward-roost, swirl = heading x toward-roost). Weights trained by OpenAI-ES (antithetic, 6 pairs, sigma .15, Adam lr .06, rank shaping, 18 gens, N=150 steps=200). Two hidden sizes trained: H=4 (57 params) and H=12 (161 params) -> complexity vs score logged in metrics.json `search.pareto_complexity_vs_score`; curve in es_curve.png.
**Unity port hint:** port the 30-line forward pass (weights.npz -> float arrays) into the Cosmic Shore flock controller's per-boid steering; the 5 outputs scale the controller's existing cohesion/alignment/forward-thrust/home-pull terms plus one tangential "swirl" term. Base boid params (k, w_coh, w_align, w_roost, v0, max_acc) map 1:1 to the existing flock controller fields. Runs in a Burst job: 7x H + H x 5 MACs per boid.

**Target signature + score:** high milling, low polarization, spread<=16. score = 2 milling - pol - .15 max(0,spread-16)

**Measured (seed 7, N=150, steps=300, chosen H=4):** polarization 0.612, pol_fluct 0.127, milling 0.452, spread 6.506, wave 0.416, shape_change 0.117, gather_scatter_corr -0.027, spread_rel_amp 0.163, score 0.293

**Complexity vs score:** H=4 (57p): held-out 0.37; H=12 (161p): held-out 0.05. Total sims: 476 (short N=150/200-step sims, ~0.25 s each).

**Result / honest notes:** PARTLY. milling .45, polarization .61 (still fairly high), spread 6.5. Last frame shows the flock split into ~3 sub-flocks orbiting the roost, so part of the milling value comes from sub-flocks circling rather than one torus. H=4 (57 params) beat H=12 (held-out .37 vs .05). Next: add a single-cluster term (largest-component fraction) to the score.
