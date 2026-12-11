# Twinned Flock
*"Rose swifts skim the top, teal barges ride below: two kinds, one sky, never quite mixing."*

**Behavior rule (new vs baseline boids).** Two interleaved sub-species of 150 each. **Swifts**: cruise 2.4, full agility. **Barges**: cruise 1.6, sluggish, with half the alignment response (`heavy_damp` 0.5). Base cohesion is off. Instead cohesion is split by kin: `w_kin` toward same-species kNN neighbours and a weaker `w_stranger` toward other-species ones. Alignment is shared across species. A soft **altitude band** pushes swifts to +dy and barges to -dy relative to the joint centroid. Speeds are relaxed per species.

**Target signature / score.** Braided/layered, which means partly segregated (kin fraction of 6 nearest ≈ 0.75; 0.5 = fully mixed, 1 = split) but still one cohesive, polarized cloud.
`score = -4*|kin_frac - 0.75| - 2*max(0, centroid_sep/spread - 0.8) + polarization - 0.03*max(0, spread-15)`

**Measured (500 steps).** kin fraction **0.83**, centroid separation **0.39 x spread**, layer offset **1.3 m** (swifts above), polarization 0.77, spread 4.5. Speed ratio fast/slow is only **1.07**: social alignment drags the two speeds together. Searches: 2 x 10 sims, best 0.50; final 0.45 after a hand roost tweak.

**Honest notes.** Partly worked. The first search (weak stranger cohesion) always split into two separate species flocks (kin 0.97–1.0). Raising stranger cohesion to about 0.9 x kin gave a clear **layered** look: pink on top, teal below, with interleaving at the seam. Real braiding (strands exchanging over time) is weak. The cloud also sometimes pinches into two sub-clouds, each still layered, so a few GIF frames are partly off-centre. The intended speed contrast mostly collapses inside the joint flock.

**Unity port hint.** Give each agent a `speciesId` and two profiles (maxSpeed, turnRate/alignGain). In the neighbour loop, accumulate cohesion separately for kin and strangers: `wKin*kinCentroid + wStranger*strangerCentroid`, with alignment over all neighbours. Add `wLayer*(centerY ± dy - y)`. Key params: w_kin 1.49, w_stranger 1.31, layer_dy 1.95, w_layer 0.19, k 22, v_fast 2.4, v_slow 1.6, heavy_damp 0.5, w_roost 0.3. Gameplay: the predator or player can target one layer, and the shared alignment makes the other species react too.
