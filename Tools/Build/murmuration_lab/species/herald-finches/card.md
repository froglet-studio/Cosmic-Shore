# Herald Finches
*"Follow the bright ones: they know where the nectar is, even if they'll never tell you."*

**Behavior rule (new vs baseline boids).** 5% of the flock (13 of 260) are *heralds* holding a hidden goal that hops between 20 waypoints on a 15 m sphere every 180 steps. Heralds steer their velocity toward the goal, but *wait* (blend toward the flock centroid) when they get more than half a flock-radius ahead (`wait_r`). Followers never see the goal; they only have a **signalling** rule: if a conspicuous herald is within `sig_r`, copy its velocity (`w_sig`). Everything else is k-NN boids (k=21, strong cohesion).

**Target signature / score.** Flock centroid tracks an unseen goal while staying one tight, polarized cloud.
`score = goal_tracking_cos - 0.5*goal_dist_late_norm + 0.5*polarization + frac_in_main_cloud - 0.02*spread`
- goal_tracking_cos = mean cos(centroid velocity, goal - centroid)
- goal_dist_late_norm = centroid-to-goal distance in the last 40% of each leg / goal_r

**Measured (500 steps).** goal_tracking_cos **0.85**, late goal distance **0.20 x goal_r** (about 3 m), polarization 0.95, spread 2.7, 100% in one cloud. Search: 10 sims, best 2.02 (final re-run 2.16).

**Honest notes.** v1 (heralds just pulled toward the goal) failed completely (tracking cos -0.75): heralds flew off alone and the flock kept straight on its momentum. Adding the wait rule alone was not enough either. The fix was the signalling term (followers copy nearby heralds) plus lower alignment. The flock hovers/mills tightly at each goal until the next waypoint. The waiting rule uses the global centroid, which is a cheat; a local version (count of followers nearby) would be more honest. GIF uses a fixed world camera: orange = heralds, red x = hidden goal (shown for debugging only).

**Unity port hint.** In the Cosmic Shore flock controller: flag ~5% of agents `isHerald` with a `Transform goal` (crystal / objective). Heralds: `steer = wGoal*(v0*dir(goal) - v)`, scaled by `wait = exp(-max(0, |p - flockCenter| - 0.5*flockRadius)/waitR)`. Followers: an extra alignment term toward the nearest herald within `sigR` (spatial-hash query on the herald list only, which is cheap). Key params: frac_leaders 0.05, w_goal 3.2, w_sig 4.5, sig_r 5.5, wait_r 2.0, k 21, w_coh 1.9, w_align 0.9. Gameplay: shoot or tag the heralds and the flock loses its direction.
