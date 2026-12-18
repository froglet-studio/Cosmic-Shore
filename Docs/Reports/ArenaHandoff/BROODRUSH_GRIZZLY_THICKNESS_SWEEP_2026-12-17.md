# Brood Rush: Grizzly trail block thickness sweep (2026-12-17, judge only, nothing written)

**Why.** Caleb's Unity runs on 12-17 (same teams as 12-14): flown by Caleb, the Grizzly took about 2.6x a fair share
once the Stoat is set aside, by launching across the nucleus over and over. The judge had it at ~2.2x. Its trail volume
knob (`trailVolume`, 0.4) is already at its floor in `brood_trail_levers.py`, so the lever tried is the thickness of the
blocks it lays, the way the Sparrow's Sky Burst was fixed on 12-11: `Grizzly.prefab` VesselPrismController
(fileID 874579555101021522) `BaseScale` 10 x 5 x 5 (x = width across both rails, y = height, z = length along the flight): y and z cut together, width kept.

**Setup.** `brood_judge.py` with in-memory overrides (no file changed), Medium, 3 teams of 3, the card's 17 hulls,
60 fps, deal seeds 11-14 x 5 rounds = 40 matches a size (0.5x: seeds 11-12 only, dropped once it read too far).
"Now" = the 12-15 current-field run on the same deals. Tree: `claude/caleb-arena` 0bb79251 + the 12-15 report.

| thickness (y = z) | volume | Grizzly | in bar (of 17) |
|---|---|---|---|
| 5 (now) | 1.00 | 2.22 ± 0.10 | 6 |
| 4.2 (0.84x) | 0.71 | 1.67 ± 0.17 | 5 |
| **3.54 (0.71x)** | **0.50** | **1.00 ± 0.09** | 4 |
| 3.0 (0.6x) | 0.36 | 0.98 ± 0.10 | 5 |
| 2.5 (0.5x) | 0.25 | 0.94 ± 0.15 (20 matches) | 8 |

**Reading.** 3.54 (half the volume per block, same length) brings the AI Grizzly to fair; thinner gains little more.
When the Grizzly drops, the Urchin climbs (1.37 to 1.76), so the in-bar count does not rise: the rest of the field's
spread (Urchin, Dolphin high; Thresher, Manta, Stoat, Squirrel low) is untouched by this lever.

**Caveats.** A human Grizzly out-scored the judge's (2.6x vs 2.2x), so 3.54 may still leave a well-flown Grizzly strong:
fly it before writing. It is a vessel change: it reaches every mode the Grizzly flies, and in Broadside the Grizzly
already read weak (0.60 on 12-14); not re-judged there. Needs a person's yes and `Design-approved-by:` (performance
rule does not apply: same prism count) and an approvals entry for the Grizzly's owner.

## Follow-up: one trail block (Caleb's shape, 2026-12-17)

Caleb: the Grizzly is a one-thumb flyer and lays ONE trail. Its Gap 17 was wider than its 10-wide slab, so today's two
rails are squeezed to 0.5-wide slivers (the 2026-08-24 ClampHalfGap fix missed it; nothing says it was intended).
Shaped in the Grizzly trail shaper artifact (https://claude.ai/artifact/URa4fEUT326WyweE1g8Y1a): BaseScale 0.5 x 5 x 3,
initialWavelength 8 (minWavelength 6.8 so a drift still tightens it), Gap 0, MinimumGap 0, trailVolume 0.4. Laid block
0.5 x 3.68 x 2.21 = 4.07, measured 4.07 a block in the judge; about 49% of today's volume per distance.
Same setup, 40 matches: **Grizzly 1.24 ± 0.13**, 6 of 17 in the bar (as today). At the same volume the two slivers
read 1.00, so one solid block holds the nucleus better. On the test commit 9775b3de (this thread's branch), not on
caleb-arena.
Spacing 8 -> 9 (Caleb's pick after a Toybox flight; minWavelength 7.6), same 40 matches: **Grizzly 1.30 ± 0.12**, no
change from 1.24 within the noise. Laying less often did not lower its share here. Test commit c09f86a3.
