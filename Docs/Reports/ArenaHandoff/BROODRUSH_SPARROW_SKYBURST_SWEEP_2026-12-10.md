# Sparrow Sky Burst sweep for Brood Rush, 2026-12-10 (judge only)

## Update 2026-12-11: written, Caleb's thinner prisms

Caleb shaped the Sky Burst in the shaper artifact (https://claude.ai/artifact/UySUAmoyXMnpcJSAxnrFCY): keep all 12
batches of 6 shielded prisms on the same cone, and make each prism **0.65 as thick** (`baseBlockScale` 3 x 3 x 10 to
1.95 x 1.95 x 10 on `AOEConicSkyBurst.prefab`). That keeps the look and lays about 42% of today's volume, the same
as 5 batches. It is written on `claude/caleb-arena`. Judged on the same 60-match deal as below:

| | 60 fps | 30 fps |
|---|---|---|
| Sparrow, thinner prisms | **0.97 ± 0.07** | **1.02 ± 0.07** |
| hulls inside 0.9-1.1 | 13 of 17 (out: TigerMoth 1.37, Orca 0.86, Urchin 0.72, Thresher 1.089 at the edge) | 13 of 17 (out: Dolphin 1.42, TigerMoth 1.23, Urchin 0.86, Scarab 0.71) |

The Orca at 0.86 is its held lever (open call 1). Smaller prisms are floored at 0.5 per side by the prism pool, so the
nearest ones lose less than 0.65; the judge reading includes that. Not opened in Unity (hand tests in
`Docs/UNITY_VERIFICATION_CHECKLIST.md`). Garrett has an approvals entry.

## The sweep (2026-12-10)

**Result.** If the Sky Burst lays **5 rays instead of 12** (`numberOfRays` on `AOEConicSkyBurst.prefab`, with the rays
still shielded), the Sparrow reads **1.06 ± 0.07 at 60 fps and 0.98 ± 0.07 at 30 fps**. That is inside 0.9-1.1 at
both rates; today it reads 1.49 / 1.52. Caleb chose this lever on 2026-12-10 (a Sky Burst ray sweep rather than a
REDESIGN flag), after the trace in `BROODRUSH_SPARROW_TRACE_2026-12-09.md`. Nothing is written yet: the value needs
Caleb's yes. It also touches Garrett's Sparrow (queue him an `approvals.py` entry when it is written).

**Which prefab.** The Sparrow's Sky Burst detonates `Assets/_Prefabs/Projectile/AOEConicSkyBurst.prefab`
(`AOERadialBlocks`, component fileID 447888847298330991), and only the Sparrow uses it: every effect asset that
references it is in `SparrowSkyBurstProjectileImpactContainer`. `SkyBurstAOE.prefab` has the same fields but nothing
references it, so overriding it changes nothing. That was checked: no rays on it still read 1.35.

**The change reaches every mode the Sparrow flies**, because it is the vessel's own ability, not a Brood Rush setting.
That includes Broadside, its Charge game and its Space game. None of those was re-judged here.

## Setup

The same as `BROODRUSH_REMEASURE_2026-12-09.md`: `brood_judge.py` with Medium AI, 3 teams of 3, the card's 17 hulls
dealt 9 to a match, intensity 2, one match a process. Deal seeds 11-16 with 5 rounds each gives **60 matches a
configuration** (30-34 seats a hull). The tree is `claude/caleb-arena` 92826384 (#2659's shims included). The
override is in memory through the spec's `overrides` (`--overrides` file below); no file was edited.

## Sparrow index by setting

| Sky Burst | rays | shielded | 60 fps (60 matches) | 30 fps (60 matches) |
|---|---|---|---|---|
| today | 12 | yes | 1.49 ± 0.11 (re-measure, 90 matches) | 1.52 ± 0.09 |
| | 6 | yes | 1.13 ± 0.08 | not run |
| **proposed** | **5** | **yes** | **1.06 ± 0.07** | **0.98 ± 0.07** |
| | 12 | no | 0.91 ± 0.06 | not run |
| no rays (12 Sparrow matches only, deal 11) | 0 | | 0.64 | |

A quicker first pass played the same 12 Sparrow matches (deal seeds 11-12, 6 rounds) for each setting: 12 rays read
1.65, 6 rays 1.07 and unshielded rays 0.96. Fixing the rosters and seeds did not pair the matches tightly, because a
single match diverges once anything differs. That is why the full deal decided.

## The other hulls with 5 rays

At 60 fps, **15 of 17 hulls are inside the bar** (the re-measure had 12). The two outside are TigerMoth 1.19 and
Urchin 0.58, both at their lever caps (Garrett's open call 3).

At 30 fps, 12 of 17 are inside (the re-measure had 10). Outside: TigerMoth 1.48, Dolphin 1.42 (AI frame-rate
dependence), Squirrel 0.82, Scarab 0.74 (drops at 30 fps, as before) and Urchin 0.66.

With a weaker Sparrow the match mean falls, so most other hulls move up by about 0.02-0.07. The Orca goes from
0.83 / 0.86 to 0.96 / 0.94, and the Wrasse from 0.90 / 0.91 to 0.93 / 1.04.

Not run in the Unity editor. Not run at Legendary (Garrett's open call 2).

## Rerun

```
echo '[{"asset":"Assets/_Prefabs/Projectile/AOEConicSkyBurst.prefab","component":447888847298330991,"fields":{"numberOfRays":5}}]' > ov.json
H=Meerkat,Wrasse,Urchin,Honeyguide,Stoat,Sparrow,Scarab,Squirrel,Dolphin,Orca,TigerMoth,Thresher,Shrike,Grizzly,Rhino,Swordfish,Manta
REGATTA_JUDGE_WORKERS=3 python3 Tools/Compute/evaluators/brood_judge.py --hulls $H --rounds 5 --deal-seed 11 \
  --difficulty Medium --n-teams 3 --team-size 3 --overrides ov.json --out r5_60_11.json   # JUDGE_DT=0.0333 for 30 fps
```
One chunk takes about 4.5 minutes on a 4-core, 16 GB container; run deal seeds 11-16.
