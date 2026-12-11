# hourglass-swarm
*Flavor:* "It parts like an hourglass to let the hunter through the waist, then pours back into one."
**Rule (new vs boids):** hook-level striker every 150 steps. At each strike the split axis u = the flock's longest extent perpendicular to the striker path. Under alarm, birds are pulled toward lobe centres at centre +/- lobe_L*u, and birds near the mid-plane are squeezed toward the axis (forming the neck). When calm, a weak merge pull to the centre.
**Target signature / score:** density along the main axis drops in the middle under threat but not when calm. neck_ratio = middle-bin density / lobe-peak density; score = (calm - threat) + 0.5*(1 - threat).
**Measured (10-sim search, best 1.5 = metric maximum, default 1.28):** neck_ratio 0.0 under threat and 1.0 when calm.
**Honest notes:** PARTLY works. It splits and colours as two lobes (orange/violet), but neck_ratio 0.0 means a full split with NO birds in the neck: two separate clouds, not an hourglass. The score rewards that (gameable). Re-merging is slow and incomplete: frames show lobes still apart well after the pass. Next: score a target neck around 0.2-0.4 and raise the merge pull and k.
**Unity port:** `splitAxis` computed once per threat event (PCA of positions), `lobeOffset`=lobe_L, `lobePull`=w_lobe, `neckSqueeze`=w_squeeze, `mergePull`=w_merge.
