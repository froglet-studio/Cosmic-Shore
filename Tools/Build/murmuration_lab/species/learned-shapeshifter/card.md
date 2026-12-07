# Learned Shapeshifter (`learned-shapeshifter`)

*A violet cloud that keeps splitting, stretching and re-folding.*

**Behavior rule (new vs baseline boids):** baseline boids (k=10, w_coh .6, w_align .8, roost pull .05) plus a *learned* extra_force: a tiny shared tanh MLP (7 rotation-invariant inputs: |mean nbr rel pos|, |mean nbr vel - own|, own speed, dist to roost, nearest-nbr dist, clock sin/cos) -> 5 coefficients in [-2,2] on egocentric basis vectors (cohesion dir, alignment dir, own heading, toward-roost, swirl = heading x toward-roost). Weights trained by OpenAI-ES (antithetic, 6 pairs, sigma .15, Adam lr .06, rank shaping, 18 gens, N=150 steps=200). Two hidden sizes trained: H=4 (57 params) and H=12 (161 params) -> complexity vs score logged in metrics.json `search.pareto_complexity_vs_score`; curve in es_curve.png.
**Unity port hint:** port the 30-line forward pass (weights.npz -> float arrays) into the Cosmic Shore flock controller's per-boid steering; the 5 outputs scale the controller's existing cohesion/alignment/forward-thrust/home-pull terms plus one tangential "swirl" term. Base boid params (k, w_coh, w_align, w_roost, v0, max_acc) map 1:1 to the existing flock controller fields. Runs in a Burst job: 7x H + H x 5 MACs per boid.

**Target signature + score:** high shape_change and pol_fluct, spread<=16. score = 4 min(shape_change,.35) + 6 min(pol_fluct,.2) - .2 max(0,spread-16)

**Measured (seed 7, N=150, steps=300, chosen H=4):** polarization 0.754, pol_fluct 0.117, milling 0.564, spread 12.622, wave 0.348, shape_change 0.080, gather_scatter_corr 0.399, spread_rel_amp 0.325, score 1.024

**Complexity vs score:** H=4 (57p): held-out 1.91; H=12 (161p): held-out 1.01. Total sims: 476 (short N=150/200-step sims, ~0.25 s each).

**Result / honest notes:** PARTLY. pol_fluct .12 (high vs baseline ~.02), spread_rel_amp .33, spread 12.6 (bounded), but shape_change metric only .08 on eval seed; visually it achieves 'shape change' by fission/fusion into 2-3 clumps rather than one morphing cloud. H=4 beat H=12 (held-out 1.91 vs 1.01). Game-readable as a splitting/re-merging flock.
