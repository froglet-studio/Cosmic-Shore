# gyre-moths
*"A slow ember-coloured wheel of moths turning around something you can't see."*

**Rule (new vs boids):** each moth is steered toward tangential flight `v0*phi_hat` around a hidden, tilted axis (0.35,1,0.25) through the origin, plus a torus-tube spring pulling it toward a core circle of radius R0 (dead-zone of tube_r). Alignment and cohesion are kept weak (w_align 0.2, w_coh 0.15, k=6) so the ring stays continuous; no roost pull.
**Target signature:** high flocklab milling, low polarization, no birds in the hole. Score = milling + |axis_mill| - polarization - 2*hole_frac.
**Measured:** milling 0.99, polarization 0.13, axis_mill 0.998, hole_frac 0.0, shape_change 0.0005 (very stable). Search: 12 sims, best 1.856; final 1.862 after hand-tune.
**Notes:** It worked. The first searched version (w_coh 0.5, k=10) broke into 5 beads strung along the ring. Dropping cohesion and k gave one continuous torus. Colour = magma by angular position around the axis, so you can see it turn. It is almost too stable (shape_change ~0); add noise or a slowly wandering axis for more life.
**Unity port:** FlockController + VortexForce(axis, center, w_tan, R0, w_rad, tube_r). Map w_align/w_coh/k to boid weights and neighbour count; set roost weight 0.
