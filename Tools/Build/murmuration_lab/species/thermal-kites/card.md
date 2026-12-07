# Thermal Kites
*"Watch where the kites kettle: that's where the sky lifts."*

**Rule (new vs boids):** three invisible vertical thermal columns (Gaussian lift profile, radius th_r) plus constant sink elsewhere. Per-bird two-state machine: CLIMB = velocity target that circles a ring inside the current column (CCW kettle); on reaching `ceiling` the bird picks a different column and switches to GLIDE = straight, level dash toward it; arriving inside a column flips back to CLIMB. Up axis = y. No spherical roost; soft floor + outer ring bound.

**Target signature / score:** high fraction of time inside thermals, positive altitude gain, birds spread over several thermals (hopping), real climb rate in columns, penalty if >85% in thermals (no gliding).
`score = frac_in + 0.15*min(gain,15)/15 + 0.1*thermals_occupied + 0.2*tanh(climb_rate) - 0.6*max(0, frac_in-0.85)`

**Measured (best of 16 sims, score 1.15):** frac_in_thermal 0.52, altitude gain +21.8, 3/3 thermals occupied at end, climb rate in thermals 1.34/s. Baseline params scored 0.62 (frac_in 0.30).

**Notes:** First version used a raw tangential force and birds orbited far outside the columns (centripetal demand > max_acc); switching to velocity-target steering fixed it. Kettles read as helical columns in the GIF; glide legs show as streams between them. Altitude keeps climbing over the run because gliders still get lift crossing columns (no hard ceiling cap). The camera recentres on the flock, so altitude gain is not visible in the GIF.

**Unity port hint:** thermal = trigger cylinder with `lift`, `th_r`; FlockController state per boid {Climb, Glide}; `w_circ`/`w_glide` = steering gains toward desired velocity; `ceiling` = topout height; `sink` = global downward accel. Thermals could mark updraft/boost zones for the player ship.
