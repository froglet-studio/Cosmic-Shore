# halo-dancers
*"A thin rainbow halo whirls around the omnicrystal, its tilt slowly precessing like a top."*

**Rule:** the nucleus (omnicrystal) sits at the origin. The ring-plane normal precesses: n(t) = (sin θ cos ωt, cos θ, sin θ sin ωt), θ = 0.6, ω = 0.006 per step. Each bird gets tangential drive around n, a radial spring to R0 = 10, and a strong out-of-plane spring (w_plane 1.7) that keeps the ring thin. Separation radius is small (0.59) so birds string out into a single file.
**Target:** a thin, full, rotating ring whose fitted normal follows n(t). Score = ring_mill + normal_tracking + phase_coverage - 4*rel_thickness.
**Measured:** ring_mill 0.99, normal_tracking 0.9998, phase coverage 100%, relative thickness 0.05, polarization 0.11. Search: 12 sims, best 2.792.
**Notes:** It worked, and it looks the cleanest of the four. Colour = HSV by angular phase in the ring plane (per frame). The nucleus is drawn as a glowing dot. One precession period is 1047 steps, so the 500-step GIF shows about half a precession. Raise prec to about 0.0126 for a full turn per clip.
**Unity port:** OrbitRing behaviour: target = nucleus transform, a normal vector rotated by a precession quaternion each frame, and params R0, w_tan, w_rad, w_plane, tilt, prec. Shader colour = atan2 phase.
