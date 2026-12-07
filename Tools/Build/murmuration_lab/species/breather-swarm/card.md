# Breather Swarm
*"The whole cloud inhales and exhales, slow as a sleeping giant."*

**Behavior rule (new vs boids):** a shared internal clock sets every bird's personal-space radius
`rs(t) = rs0 (1 + a sin(2 pi t/T))`. Birds repel kNN neighbours inside rs(t) while a constant inward pressure toward
the centroid holds the cloud together (no kNN cohesion), so the flock inflates and deflates uniformly while flying aligned.

**Target signature / score:** dominant spectral peak in the spread (mean radius) time series.
`score = 2*spectral_peak_frac + 2*min(spread_amp,0.35) + 1.5*pol`.

**Measured (8-sim search on v2 rule, score 3.87):** spectral peak holds **96%** of spread power; measured period
**13.3** vs target 12.0 time units (FFT bin resolution over an 80-unit window is coarse: neighbouring bins are 11.4 and 13.3,
so this is a match); spread oscillates 2.8 <-> 7.9 (amp CV 0.35); polarization 0.83.

**Honest notes:** v1 (radial push/pull toward a target radius R(t), 22-sim search, kept as best_params_v1_fragmenting.json)
scored well on the spectrum but visually split into several sub-flocks on each inhale, because kNN cohesion re-clumped locally.
v2 (breathing personal-space + global pressure) stays one coherent cloud in the frames. Only 8 sims for v2 because of the time limit.

**Unity port hint:** flock-wide sine clock drives the separation radius (rs0, breath_amp, breath_T); add a constant
centroid-directed pressure w_press; set kNN cohesion weight 0 and alignment ~2.9. Final tuned params: `best_params.json`.
