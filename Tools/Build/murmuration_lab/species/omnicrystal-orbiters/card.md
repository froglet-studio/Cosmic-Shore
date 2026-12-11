# Omnicrystal Orbiters
*"A living shell of light that never stops flowing around its core."*

**Rule (new vs boids):** nucleus at origin. Radial spring toward shell radius `shell_R` + damping of radial velocity keeps birds on the sphere; alignment is projected onto the local tangent plane (`w_tanalign`) so the flock streams over the surface; a weak global spin about y (`w_spin`) seeds a coherent current (band flow, poles act as the hairy-ball defects); large `sep_r` spreads birds evenly over the shell; weak cohesion.
Variant (`python species.py --gyroid`): same machinery with the normal/distance taken from the gyroid implicit surface sin x cos y + sin y cos z + sin z cos x = 0 inside a ball.

**Target signature / score:** thin shell (radial std / mean radius small), velocity almost purely tangential and fast, whole sphere covered (60 Fibonacci cells).
`score = -4*radial_std/mean + tangential_fraction + 0.3*min(tan_speed/v0,1.2) + 0.8*coverage`

**Measured (best of 16 sims, score 1.93):** radial std/mean 0.031, tangential fraction 0.9997, tangential speed 2.13 (v0 2.2), coverage 0.95, milling ~0.94. Baseline 1.69 (coverage 0.75).
Gyroid variant (hand-set, not searched): |f|/|grad f| / cell size 0.0125, tangential fraction 0.99, tangential speed 1.47.

**Notes:** the sphere works cleanly and reads well. The gyroid variant does stick birds to the sheet by the metric, but at N=380 the sheet is too sparse to read in the 2D projected GIF: it looks like a noisy ball. It needs more birds or rendering with depth cues/trails to be game-readable.

**Unity port hint:** for Cosmic Shore: nucleus transform + `shell_R`; per-boid add `-w_rad*(r-R)*n - w_rdamp*(v.n)*n`, project the alignment vector onto the tangent plane, add `w_spin` swirl around the crystal's up axis. The gyroid = swap the SDF (any SDF works the same way, so this generalises to any crystal shape).
