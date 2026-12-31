# Brood Rush: does the Dec 11 element remap explain the field? (2026-12-15, measure only)

**Ask (Caleb, after talking to Garrett).** Treat the element remap as done, and Urchin and Stoat as still in flux. Put
the element settings back toward the prior mapping wherever an ability's element moved (e.g. the Thresher's Charge
and Space), judge the field, and decide the Grizzly and the Stoat from there.

**Answer.** The remap does not move Brood Rush. In a Brood Rush match every hull plays with all four elements at the
same low level (about 0.3 to 0.9 out of 10 on average, and the same in every element), because nobody picks up
elemental crystals there and the only lift is the comeback bonus, which raises all four elements together. An ability
that moved from Space to Charge (the Thresher's biggest blast) therefore has the same strength either way, and a
swap of the Thresher's Charge and Space starting levels would change nothing. Judged side by side, the prior mapping
and the current one give the same picture: Grizzly about double a fair share, Thresher about a third, Stoat, Manta and
Squirrel weak, 6 of 17 inside the bar both ways. Nothing was re-tuned and nothing in the game changed on this branch.

## How it was measured

- **Current field:** `claude/caleb-arena` 0bb79251 (bleeding-edge dbd3c9b4 plus this project's work; every remap commit
  is in it).
- **Prior-mapping field:** the same tree with the remap's game changes reverted, kept local and never pushed. Reverted:
  Grizzly 55a3dfa8, Thresher fa00e144, Manta 10c72ad4, Orca ece9440a, Scarab 139daf40, Dolphin 8b852924,
  Squirrel 04027d58, Honeyguide 53df1bce and ed7aa0af, Shrike 8c0af59d (Serpent 43b9bf99 and Angler 7535b83b too;
  neither is on the card). Docs were left as they are. Urchin and Stoat were left alone.
- Judge: `brood_judge.py`, Medium AI, 3 teams of 3, the card's 17 hulls, intensity 2, 60 fps, deal seeds 11-16 x 5
  rounds, **60 matches a field**, 30-34 seats a hull. Runs = deal seeds 11-12 / 13-14 / 15-16. Bar 0.90-1.10.
- Element levels were read with a few extra lines in `Port/src/CosmicShore.Player/BroodJudge.cs` (the mean and end
  level of each element per seat). Not committed: measurement only.

## Results

| hull | remap touched it? | prior mapping | runs | current | runs |
|---|---|---|---|---|---|
| Grizzly | yes | 1.92 ± 0.15 **out** | 1.85 / 1.72 / 2.22 | 2.22 ± 0.10 **out** | 2.39 / 2.06 / 2.21 |
| Urchin | in flux | 1.78 ± 0.22 **out** | 1.57 / 2.46 / 1.35 | 1.43 ± 0.19 **out** | 1.72 / 1.01 / 1.54 |
| Dolphin | yes | 1.22 ± 0.08 **out** | 1.30 / 1.25 / 1.11 | 1.20 ± 0.08 **out** | 1.24 / 1.30 / 1.07 |
| Rhino | no | 1.09 ± 0.09 | 1.10 / 0.94 / 1.24 | 1.18 ± 0.08 **out** | 1.06 / 1.24 / 1.24 |
| Honeyguide | yes | 0.95 ± 0.10 | 0.81 / 1.07 / 0.94 | 1.12 ± 0.10 **out** | 1.19 / 1.03 / 1.14 |
| Swordfish | no | 0.90 ± 0.09 | 0.88 / 0.94 / 0.90 | 1.10 ± 0.13 | 1.04 / 0.90 / 1.35 |
| TigerMoth | no | 1.12 ± 0.14 **out** | 1.26 / 1.12 / 0.99 | 0.98 ± 0.11 | 1.07 / 0.85 / 1.03 |
| Orca | yes | 1.07 ± 0.08 | 1.03 / 1.09 / 1.09 | 1.02 ± 0.06 | 1.08 / 1.02 / 0.93 |
| Meerkat | no | 0.86 ± 0.08 **out** | 0.99 / 0.80 / 0.79 | 1.03 ± 0.10 | 0.78 / 1.12 / 1.21 |
| Wrasse | no | 0.82 ± 0.09 **out** | 0.98 / 0.53 / 0.97 | 1.01 ± 0.10 | 0.88 / 1.26 / 0.89 |
| Scarab | yes | 0.86 ± 0.06 **out** | 0.90 / 0.74 / 0.94 | 0.93 ± 0.09 | 0.73 / 1.16 / 0.91 |
| Sparrow | no | 1.05 ± 0.14 | 1.15 / 0.92 / 1.06 | 0.77 ± 0.10 **out** | 0.73 / 0.90 / 0.68 |
| Shrike | yes | 1.04 ± 0.12 | 0.90 / 0.97 / 1.24 | 0.73 ± 0.11 **out** | 0.89 / 0.48 / 0.77 |
| Squirrel | yes | 0.68 ± 0.07 **out** | 0.78 / 0.74 / 0.49 | 0.68 ± 0.06 **out** | 0.63 / 0.89 / 0.51 |
| Stoat | in flux | 0.52 ± 0.05 **out** | 0.48 / 0.62 / 0.47 | 0.59 ± 0.05 **out** | 0.56 / 0.62 / 0.60 |
| Manta | yes | 0.71 ± 0.06 **out** | 0.66 / 0.77 / 0.70 | 0.58 ± 0.05 **out** | 0.56 / 0.62 / 0.55 |
| Thresher | yes | 0.35 ± 0.04 **out** | 0.33 / 0.36 / 0.36 | 0.37 ± 0.04 **out** | 0.47 / 0.34 / 0.29 |

Inside the bar: **6 of 17 both ways** (prior: Rhino, Orca, Sparrow, Shrike, Honeyguide, Swordfish; current: Swordfish,
TigerMoth, Orca, Meerkat, Wrasse, Scarab).

## Reading

- **Element levels in play:** every seat's four elements sit at the same average level, 0.3 to 0.9 (prior-field chunk 11,
  for example: Thresher 0.73 in all four, Grizzly 0.65-0.81). Elemental crystals collected: 0 for most hulls, at most a
  handful a match. Brood Rush is played at rest, so which element owns an ability does not matter here.
- **Hulls the remap touched:** Thresher (0.35 / 0.37), Dolphin, Orca, Squirrel and Scarab read the same either way. The
  Grizzly (1.92 to 2.22), Honeyguide (0.95 to 1.12), Shrike (1.04 to 0.73) and Manta (0.71 to 0.58) moved by 1.5-2
  standard errors, about as much as two hulls the remap never touched (Sparrow 1.05 to 0.77, Urchin 1.78 to 1.43) and
  partly through the code that came with the remap, not the element swap. None of it changes the shape of the field.
- **So the field's shape comes from elsewhere:** Garrett's 12-09 scoring change (only the nucleus counts), the Urchin
  rework and the Stoat changes, as the 12-14 re-measure suspected. The Grizzly's lead is almost all ordinary trail laid
  and held (about 44k volume created a seat against the Thresher's 4k; its AI barely uses abilities in these matches).
- **Playtests beat the judge:** Caleb's 12-14 Unity playtests saw a Stoat with huge stones in dense cells, which the
  judge's weak Stoat does not show. The Grizzly and Thresher numbers need a person's look in a real match too.

Not run in Unity, at level 5 or at other intensities. 30 fps not run.
