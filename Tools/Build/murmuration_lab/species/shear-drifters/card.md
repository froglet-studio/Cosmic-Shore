# Shear Drifters
*"They lean into the gale and the whole flock smears sideways, but it never lets go."*

**Rule (new vs boids):** wind field along +x whose speed grows with height relative to the flock centre (vertical shear `shear`), periodic gust fronts (Gaussian slab sweeping downwind every `gust_every` steps) and light sinusoidal turbulence. Wind acts as a push (`drag`*W); birds hold an upwind heading (`w_head` steering toward -x at v0) and a mild altitude band (`w_alt`). Higher k / cohesion than baseline to stop fragmenting. Up axis = y.

**Target signature / score:** one coherent flock (largest connected cluster), elongated along the wind, leaning (principal axis tilted in the x-y plane), still making headway upwind.
`score = 2*cohesion + 0.4*min(elong,4)/4 + 0.4*axis_along_wind + 0.3*tanh(upwind/0.3) + 0.2*min(|lean|,30)/30`

**Measured (rendered = hand-set base, shear 0.25):** elongation 2.47, axis along wind 0.88, lean -19.8 deg, largest-cluster fraction 0.75, upwind ground speed 1.35.
Search (8 sims, best 2.87) preferred low shear (0.057): single cluster but elongation only 1.3, so it lost the intended look; I kept the high-shear base for the GIF. metrics.json "search" holds the search stats/best params.

**Notes (honest):** partly works. v1 cohesion metric (median radius) was fooled: the flock had split into 3 clumps and the "elongation" was just clump layout. Replaced with a connected-cluster metric and raised k/w_coh; now mostly one sheared, leaning cloud, but about a quarter of birds trail as a loose fringe, and the score trades cohesion against elongation. Next steps: score elongation and cohesion multiplicatively, or let the shear ramp up slowly.

**Unity port hint:** WindZone-like field: `wind0` + `shear`*height + gust pulses; per boid add `drag*W + w_head*(desiredHeading*v0 - v)`. Gusts could be shared with ship physics so the flock visibly shows the wind the player feels.
