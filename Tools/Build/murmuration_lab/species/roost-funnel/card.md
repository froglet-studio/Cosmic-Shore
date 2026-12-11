# Roost Funnel
*"At dusk the cloud pours itself down into the reeds like smoke into a bottle."*

**Rule (new vs boids):** free murmuration (spherical roost boundary) until `t_dusk`; then a dusk intensity ramps 0->1 over `ramp` steps that (a) cancels the old roost boundary, (b) swirls birds around the vertical axis through a ground roost point, (c) pulls them onto a cone whose radius = cone*height + 1, and (d) drives a descent speed `v_desc`. Birds that reach the roost bed (radius `bed_r`) land and are pinned in place (pos/vel overwritten in place) for the rest of the run.

**Target signature / score:** everyone landed by the end, funnel shape (positive correlation of flying birds' height with horizontal radius), coherent swirl.
`score = frac_landed_end + 0.5*max(funnel_corr,0) + 0.3*|swirl_index|`

**Measured (best of 14 sims, score 1.67):** frac_landed_end 1.00, funnel corr(height, radius) 0.83, swirl index 0.86, 50% landed at step 322 of 500 (dusk starts at 102).

**Notes:** first try (v_desc 0.9) only landed 16% in time; faster descent + earlier dusk fixed it. Some search samples landed 0% (slow descent), so v_desc is the sensitive knob. The GIF auto-scale is computed from the last frames (mostly landed birds), so the early murmuration appears zoomed/partly out of frame. Landed birds sit on a flat disc (no perch geometry).

**Unity port hint:** RoostPoint transform + dusk event; parameters `t_dusk`, `ramp`, `cone`, `w_cone`, `w_swirl`, `v_desc`, `bed_r`; on landing disable boid steering and parent to roost. Great as an end-of-level/day-cycle ambient beat.
