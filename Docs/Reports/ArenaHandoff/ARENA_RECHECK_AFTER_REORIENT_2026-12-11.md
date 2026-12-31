# Brood Rush and Broadside re-check after bringing in bleeding-edge, 2026-12-11 (measure only)

**Why.** Caleb asked to `/reorient` `claude/caleb-arena` onto current bleeding-edge, then re-judge Brood Rush with the
Sparrow's thinner Sky Burst prisms (44939da8) together with Garrett's 12-09 Brood Rush scoring change (959a3231d, books
count only the nucleus; 71bc942a2, a team's super-shielded prism holds the nucleus claim), and run Broadside as
reference data only. Nothing was re-tuned.

**Tree.** `claude/caleb-arena` 44939da8 + bleeding-edge ce530747a (709 commits), merged on
`claude/project-thread-9ihn6x` (b9259213), plus 3d12474c (#2659's two Mesh shims dropped: bleeding-edge now carries
the same ones, and the copies broke the judge's build with CS0111). Port/ now matches bleeding-edge, so the judges no
longer need #2659.

**Checks on the merged result.** Refcompile: 32 errors, 0 in files that differ from bleeding-edge (all from packages
this container cannot download). `check_meta_files.py --tracked`: identical to plain bleeding-edge (2 orphans as
before, and 4 `.cs` files on bleeding-edge itself with no `.meta`: MaelstromCatchUp.cs, MaelstromCatchUpTests.cs,
MassSpaceBooksTests.cs, MassSpaceWildlifeStandardTests.cs).

## Brood Rush

Same setup as the 12-09 re-measure and the 12-10 sweep: `brood_judge.py`, Medium AI, 3 teams of 3, the card's 17 hulls,
intensity 2, deal seeds 11-16 x 5 rounds. 60 fps: 58 matches (two lost to out-of-memory kills at 3 workers; 2 workers
after that, same speed). 30 fps (`JUDGE_DT=0.0333`): 60 matches.

| hull | 60 fps | 30 fps | before the merge (12-11, 60 / 30) | reading |
|---|---|---|---|---|
| Grizzly | 2.17 ± 0.18 | 1.81 ± 0.13 | inside the bar | far too strong |
| Urchin | 1.61 ± 0.23 | 1.53 ± 0.17 | 0.72 / 0.86 | too strong (was too weak) |
| TigerMoth | 1.22 ± 0.14 | 1.43 ± 0.14 | 1.37 / 1.23 | too strong, as before |
| Dolphin | 1.19 ± 0.06 | 1.35 ± 0.07 | in / 1.42 | too strong |
| Honeyguide | 0.87 ± 0.09 | 1.23 ± 0.07 | inside | swings with frame rate |
| Orca | 1.00 ± 0.08 | 0.87 ± 0.06 | 0.86 / in | about fair |
| **Sparrow** | **0.99 ± 0.11** | **0.81 ± 0.12** | 0.97 / 1.02 | fair at 60, a bit weak at 30 |
| Shrike | 0.97 ± 0.09 | 0.96 ± 0.12 | inside | fair |
| Wrasse | 0.96 ± 0.11 | 0.93 ± 0.10 | inside | fair |
| Meerkat | 0.93 ± 0.08 | 0.89 ± 0.08 | inside | fair |
| Rhino | 0.87 ± 0.08 | 1.01 ± 0.06 | inside | about fair |
| Scarab | 0.86 ± 0.06 | 0.86 ± 0.06 | in / 0.71 | a bit weak |
| Swordfish | 0.86 ± 0.12 | 0.83 ± 0.09 | inside | a bit weak |
| Squirrel | 0.68 ± 0.07 | 0.77 ± 0.09 | inside | too weak |
| Stoat | 0.68 ± 0.06 | 0.78 ± 0.06 | inside | too weak |
| Manta | 0.59 ± 0.06 | 0.62 ± 0.05 | inside | too weak |
| Thresher | 0.44 ± 0.05 | 0.30 ± 0.04 | 1.09 / in | far too weak |

Inside 0.90-1.10: **5 of 17 at 60 fps, 3 of 17 at 30 fps** (13 and 13 before the merge). The largest group fair
among themselves (the judge's renormalised subset): 9 at 60 fps (Swordfish, Scarab, Rhino, Honeyguide, Meerkat,
Wrasse, Shrike, Sparrow, Orca), 7 at 30 fps.

**What moved it.** The index is a share of the match, so the Grizzly's and Urchin's jump pulls every other hull's
share down by itself. Upstream, these hulls were changed in the 709 commits (none of them touched in this project):
the fleet element canon pass (Grizzly "every element reads as itself", Thresher "biggest blast scales with Charge,
Space is the Winch's reach", Manta, Dolphin, Honeyguide, Squirrel, Scarab, Orca, Shrike, Angler remaps), the Urchin
rework (one-thumb sphere, level-5 upgrades, energy volley), the fleet trail fly-test round (distance lay, stretch;
Dolphin, Thresher, Manta trails), and 15 Stoat commits. Garrett's scoring change came in the same merge. Reverting
only the scoring change does not apply cleanly (later commits build on it), so this run **cannot split the scoring
change from the vessel changes**; the hulls that moved most are the ones with vessel commits, which points at the
vessel changes.

**The Sparrow.** The thinner Sky Burst holds at 60 fps (0.99). At 30 fps it reads 0.81, below the bar, but most of
the field is below 0.9 at 30 fps because of the Grizzly and Urchin; among the fair group it sits inside.

## Broadside (reference only)

Same setup as `BROADSIDE_REMEASURE_2026-12-10.md`: `broadside_judge.py`, 4v4, timed 240 s, every hull at rest, the
card's six plus Orca and Grizzly, Thresher left out (Caleb, 12-10: until Garrett's omni crystal change lands). 3 runs
of 15 matches (plan seeds 1-3), 45 matches pooled, 60 fps. The Sparrow is not on this card.

| hull | on card | share (45) | run 1 / 2 / 3 | 12-10 |
|---|---|---|---|---|
| Stoat | yes | 1.77 ± 0.10 **out** | 1.87 / 1.70 / 1.74 | 1.04 |
| Jacks | yes | 1.25 ± 0.11 **out** | 1.02 / 1.34 / 1.40 | 1.17 |
| Angler | yes | 0.99 ± 0.07 | 1.06 / 0.96 / 0.95 | 1.03 |
| Scarab | yes | 0.98 ± 0.06 | 1.01 / 1.03 / 0.90 | 0.83 |
| Orca | no | 0.81 ± 0.07 **out** | 0.87 / 0.66 / 0.90 | 1.03 |
| Brittle Star | yes | 0.81 ± 0.08 **out** | 0.89 / 0.64 / 0.89 | 1.22 |
| Meerkat | yes | 0.76 ± 0.06 **out** | 0.80 / 0.85 / 0.64 | 0.97 |
| Grizzly | no | 0.63 ± 0.07 **out** | 0.48 / 0.81 / 0.60 | 0.72 |

2 of 8 inside (Angler, Scarab). The Stoat now takes about 1.8 shares in every run (it was 1.04); its strike and debuff
hits both count, and 15 Stoat commits landed upstream. Everyone else's share drops with it, as in Brood Rush.

## Where this stops

- Nothing tuned. Bars are not met in either mode after the merge.
- Not run in Unity, not run at Legendary or L5.
- Raw results were in `/tmp/jr` of the session's container (not kept); rerun commands are the 12-10 reports'.
