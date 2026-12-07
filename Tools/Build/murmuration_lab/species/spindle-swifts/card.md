# spindle-swifts
*"Twin whirlpools of swifts spinning against each other, trading birds through the waist."*

**Rule:** each bird belongs to vortex L or R (centres at ±D on x). Vortex L spins +z and R spins -z (counter-rotating), with a radial spring to R0 and a flattening spring to z=0. Birds that pass through the waist gate (|x| < gate) flip membership with probability p_swap (cooldown 40 steps). The flipped bird then spins the other way around the other centre, which traces a figure-8 path.
**Target:** signed mill L ≈ +1, R ≈ -1, balanced populations, about 1-2 swaps per bird. Score = (millL - millR)/2 + 0.5*balance + 0.5*min(swaps/bird, 1) - 0.3*max(swaps/bird - 2, 0).
**Measured:** mill_left 0.97, mill_right -0.97, counter_rotation 0.97, balance 0.94, 536 swaps (1.8/bird), 32% of birds sit in the other vortex at the end. Global flocklab milling is about 0.04 (the two spins cancel, as intended). Search: 12 sims, best 1.964.
**Notes:** It worked. Colour = birth vortex (teal/amber), so the mixing is visible as amber birds in the teal wheel. The camera orbit is slowed (rot_speed 0.0015) because the vortex plane goes edge-on at the default orbit. The swap is a stochastic gate rule, not something that emerges.
**Unity port:** two VortexForce emitters with opposite sign. Give each boid a group id and flip it in a trigger volume at the waist. Params: D, R0, w_tan, w_rad, p_swap, gate.
