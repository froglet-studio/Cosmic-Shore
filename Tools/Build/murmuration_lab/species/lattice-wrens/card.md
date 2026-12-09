# Lattice Wrens
*"They hold formation like frost on glass: every wren exactly one wingspan from the next."*

**Behavior rule (new vs boids):** cohesion and separation are replaced by a Hookean spring to each of k=12 topological
neighbours with rest length d0 (~2.1); compression is ~5x stiffer than stretch (rep_mult) and the stretch is clipped,
plus a weak centroid glue. Strong alignment, low noise. Result: a near-uniformly spaced quasi-crystal that drifts as one body.

**Target signature / score:** low CV of nearest-neighbour distance (gas/boids ~0.3-0.4) and of first-shell (6-NN) distances,
while staying polarized and moving. `score = (1-4*nn_cv) + (0.5-shell6_cv) + 0.8*pol + 0.2*min(com_speed,2)`.

**Measured (best of 22 sims, score 2.21):** nn_cv = **0.084**, shell6_cv = 0.062, polarization 0.994, CoM speed 1.58
(of v0=2), spread 5.0, shape_change 0.014 (rigid).

**Honest notes:** worked well; the frames show an evenly spaced round cloud with no clumps. It is quasi-lattice
(uniform spacing) rather than a true crystal - no explicit bond-orientational order check was done. Very rigid, so it
turns slowly; the first untuned version (rep_mult 2.5) had nn_cv 0.20 and a ragged edge.

**Unity port hint:** replace cohesion+separation in the flock controller with per-neighbour spring
`F += w_spring * clamp(d-d0, -clip, clip) * (d<d0 ? rep_mult : 1) * dir` averaged over 12 neighbours; w_align ~2, noise ~0.08.
Final tuned params: `best_params.json`.
