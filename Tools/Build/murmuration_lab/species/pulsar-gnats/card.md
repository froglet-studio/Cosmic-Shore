# Pulsar Gnats
*"At first a scatter of sparks; then the whole swarm breathes light together."*

**Behavior rule (new vs baseline boids).** Each gnat carries a Kuramoto phase oscillator θ (natural frequency ω ≈ 1.2 ± 0.08 rad/s), coupled to its k=24 nearest neighbours: `dθ = ω + K*mean(sin(θj - θi))`. Flash brightness is `b = ((1+cos θ)/2)^6`. **Light modulates cohesion:** each gnat is pulled toward its neighbours, weighted by *their* brightness, and the pull scales with its own brightness (`w_flash*(0.4+b_i)`). So synchronized flashes make the swarm contract rhythmically. Swarm-style base: low alignment, high noise, strong roost to a 4 m hover point.

**Target signature / score.** Emergent synchrony from random phases (R ≈ 0.9 leaves visible phase waves), plus flash-locked breathing of the swarm size.
`score = -2*|R - 0.9| + 4*pulse_amp + flash_contract_corr - 0.1*max(0, spread-6)`

**Measured (500 steps).** Kuramoto R goes **0.14 → 0.97**, pulse amplitude (CV of swarm radius) **0.16**, corr(brightness, contraction) **+0.34**, spread 3.6, polarization 0.34 (a hovering swarm, not a flock). Search: 10 sims, best 1.02 (re-run 0.86).

**Honest notes.** Search 1 (k=10, weak roost) fragmented into 5–8 clumps, each synced internally but out of phase with the others. That is pretty, but it isn't one swarm. k=24 plus a strong roost fixed it. Sync then locks in fast, so the travelling sync waves only show during the first ~third of the GIF. After that the swarm flashes almost in unison: R 0.97 sits above the 0.9 target because K landed at 0.40 rather than 0.3. Between flashes the gnats are dim, so single frames can look empty. Colour: hue = phase (gold → green → teal); brightness and size = flash.

**Unity port hint.** Add `float phase` per agent and update it in the same neighbour loop: `phase += dt*(omega_i + K*avg(sin(phase_j - phase_i)))`. Emissive intensity is `pow((1+cos(phase))/2, 6)` (VFX Graph / GPU instancing). Extra cohesion term `wFlash*(0.4+b_i)*Σ b_j*(p_j-p_i)/(Σ b_j+0.5)`. Key params: K 0.40, omega 1.2, omega_sd 0.08, w_flash 7.1, flash_sharp 6, k 24, noise 0.9, w_roost 0.5, roost_r 4. Gameplay: K can be a "calm" parameter (the player's presence lowers K, which desyncs the swarm), or sync can serve as a visual tell before the swarm acts.
