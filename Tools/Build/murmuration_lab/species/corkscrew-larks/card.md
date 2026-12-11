# corkscrew-larks
*"Larks corkscrew up a spinning column, spill over the crown, and rain back down to climb again."*

**Rule:** a two-state machine per bird. CLIMB: steer to helical velocity v0*(sqrt(1-c^2)*phi_hat + c*up) at radius R0 around the vertical axis. At y > H the bird switches to PEEL: it swings out to R_out, keeps its spin and glides down (sink). Near the floor it is funnelled back inward, and at y < -2 it switches back to CLIMB (one recycle).
**Target:** strong spin about the vertical axis, positive climb in the core, most birds cycling through. Score = |helix_mill| + 2*clip(core climb speed, 0, 0.6) + 0.25*min(recycles, 2) + 0.5*(1 - |frac_in_column - 0.6|).
**Measured:** helix_mill 0.76, core climb 0.31 v0, 69% of birds in the column, 1.47 recycles per bird, 100% of birds recycled at least once. flocklab milling 0.61, polarization 0.21. Search: 12 sims, best 2.215. Final 2.205 after hand-tune (R0 3, w_rad 1.0, R_out 11, sink 1.1).
**Notes:** Partly worked. The cycle runs and is measurable, but visually it reads more as a fountain or vase than a crisp corkscrew. The column is fat and the descending outer sheet is sparse and spread out. Colour = plasma by height. Next steps: tighter tube (w_rad of 2 or more, smaller noise), alignment only within the same state, and a narrower peel band at the crown.
**Unity port:** a HelixColumn behaviour with a per-boid state enum (Climb/Peel). Params: R0, climb, H, R_out, sink, w_tan, w_rad. The state flips map to height thresholds.
