# Curtain Drape
*"An aurora that flies: a tall shimmering curtain of birds sweeping across the dusk."*

**Behavior rule (new vs boids):** world-frame curtain. Birds are pinned near the vertical x-y plane through the centroid
with a damped spring, displaced by a travelling ripple `z = A sin(k x - w t)` that is stronger at the hem; each bird owns a
fixed height slot in [-H, H] (spring) so the curtain fills evenly top to bottom; a shared slow clock drives the curtain
sideways along +-z (perpendicular to its plane) and reverses every T/2. Colour = height (green hem -> cyan -> magenta crown).

**Target signature / score:** thin (low 3rd PCA ratio), vertical (plane normal is horizontal), tall, rippled, sweeping.
`score = (1-5*r3) + (1-|n_y|) + 0.05*min(height,20) + 0.3*min(ripple,2) + 0.03*min(sweep_range,30)`.

**Measured (best of 16 sims, score 3.66):** pca_ratio3 = **0.011**, normal vertical component 0.04 (i.e. curtain is vertical),
height extent (5-95%) 19.3, ripple depth 2.2, sweep range along z 6.5.

**Honest notes:** first version used a +-H band force which split the flock into a top and bottom strip; height slots fixed it.
Frames show a tall, folded aurora curtain. Sweep is modest (6.5 units) and polarization is low (0.21) by design - birds mill
inside the curtain plane rather than all flying one way. Colours are static per bird (mean height over last frames), which works because slots fix height.

**Unity port hint:** per-bird `heightSlot = H*(2*i/(N-1)-1)`; spring on local Y to the slot, spring on local Z to the ripple
(rip_A, rip_k, rip_w), shared sweep velocity sweep_S*sin(2*pi*t/sweep_T) along the curtain normal; colour gradient by slot.
Final tuned params: `best_params.json`.
