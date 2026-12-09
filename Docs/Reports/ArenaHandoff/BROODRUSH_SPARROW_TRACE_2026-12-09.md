# Why the Sparrow reads about 1.5 in Brood Rush (traced 2026-12-09, nothing re-tuned)

**Answer.** Nothing upstream made the Sparrow stronger. Garrett's 0.99 / 1.04 was low because of a bug in the judge
runs on his tree, and today's ~1.5 is the Sparrow's real reading. Unity read 1.54 / 1.55 in November, and the judge
read 1.65 on Unity's own rosters (`BROODRUSH_REFIT_FPS.md` §7). Those two always agreed with today's number.

**The bug.** `SkyBurstProjectile.prefab` had a round-end listener (`EventOnMiniGameRoundEnd` calling
`ReturnToFactory`) bound *Until Destroy*. So at every round end, each Sky Burst missile resting in the pool returned
itself to the pool a second time. In Unity that logged "Projectile already released!" (E-fc9c4c779c). In the
Amoebius judge it broke the Sky Burst for every later match in the same process. The judge plays
`seeds_per_roster` matches in one process with Play Again between them, so on Garrett's tree:

- the **first** match of a process: the Sparrow's Sky Burst works and its index is ~1.5;
- **every later match**: the Sky Burst lays nothing and the Sparrow falls to ~0.4.

Yash fixed it on 2026-12-01 (`1ad3e1bd8`, binding changed to *Until Disable*) while fixing that console error. It
was not a balance change, which is why no Sparrow asset diff explained the jump. The re-measure plays one match a
process, so it would read ~1.5 either way.

**What the Sky Burst is worth.** Its rays (`AOERadialBlocks`, prefab `SkyBurstAOE`) lay **shielded** prisms in the
Sparrow's name. The books count a shield shell at 3.5x its box (`VolumeLedger.ShieldExtra`). In today's matches,
shells are about half of the Sparrow's VC: for example 26,473 of 48,704, and 33,430 of 51,872. The Sparrow's
trail lever (0.4705) scales the box volume of its trail, not these rays. Garrett's lever refit was fitted against
the broken judge, and so was his own note that "if Unity is right it needs about 0.21, below its 0.4 floor".

## Evidence (judge, Medium, 3 teams of 3, 60 fps)

The same roster on both trees: `TigerMoth,Honeyguide,Sparrow / Scarab,Manta,Grizzly / Orca,Thresher,Squirrel`
(deal seed 11, round 0), seeds 1-4 in **one process**.

| tree | match 1 | match 2 | match 3 | match 4 |
|---|---|---|---|---|
| Garrett's integration tree `dab40e3ca` | **1.50** | 0.36 | 0.44 | 0.35 |
| today, `claude/caleb-arena` `ac6fefc2` | **1.42** | 0.68 | 2.05 | 1.65 |

On Garrett's tree, the Sparrow's VC equals its own created volume in matches 2-4: there are no shield shells, so no
Sky Burst rays. In match 1 its VC is 2.6x its created volume, the same as today.

**The fix, reverted:** today's tree with only the prefab binding set back to *Until Destroy* (0), plus a probe that
counts every `ActivateShield` call by its caller:

| roster | match 1 index / shields from Sky Burst rays | match 2 index / shields from Sky Burst rays |
|---|---|---|
| R1 (above) | 2.09 / 576 | **0.29 / 0** |
| R2 `Shrike,Sparrow,Wrasse / Dolphin,Grizzly,Swordfish / Manta,Squirrel,TigerMoth` | 2.29 / 432 | **0.93 / 0** |

With the fix in place, every match lays Sky Burst shields: 1.63 / 1.49 on R1, 2.44 / 2.15 on R2.

**Ruled out along the way.**
- The Sparrow's own assets. Since Garrett's tree they changed only in text (`Sparrow.asset` descriptions) and in the
  barrel roll moving to the right stick, which is inert for AI (it returns when `AutoPilotEnabled`).
- The 2026-12-05 prism-pool fixes (`31c87ad94`, `a1bba6c6d`). Reverting them kept the Sparrow at 2.06 / 1.88.
- The gun change in the same commit (`LoadedGun` / `ProjectileFactory.CanSupply`): it only gates chain volleys, the
  Urchin's. Caleb's sighting of the Sparrow's guns firing on a client is the full-auto cannon, a separate path.

## What it means

- **Sparrow:** ~1.5 at both rates is the number to work from. The bar is 0.9-1.1. Its trail lever reaches only part
  of its score, because about half is Sky Burst shells. Whether to cut it with a Sparrow lever (ray count, ray size or
  the rays' shield) or flag it in `Docs/ElementalLoop/REDESIGN.md` is Caleb's call (and touches Garrett's Sparrow
  map). Nothing has been changed.
- **Garrett's other Brood Rush numbers:** any match where his Sparrow's Sky Burst was dead slightly raised the other
  hulls' indexes (a weaker Sparrow lowers the match mean). The re-measure (`BROODRUSH_REMEASURE_2026-12-09.md`)
  does not have this problem and supersedes them.
- **Judge practice:** before trusting a judge run, compare match 1 with later matches in the same process. A
  round-end listener bound *Until Destroy* on a pooled prefab breaks every match after the first. Today
  `SkyBurstProjectile.prefab` is the only prefab under `Assets/_Prefabs` that listens to `EventOnMiniGameRoundEnd`,
  and it is bound *Until Disable*, so no other hull is affected now.

## Rerun

```
R='TigerMoth,Honeyguide,Sparrow/Scarab,Manta,Grizzly/Orca,Thresher,Squirrel'
REGATTA_JUDGE_WORKERS=3 python3 Tools/Compute/evaluators/brood_judge.py --teams $R --seeds 1,2,3,4 --difficulty Medium
```
Run it on `origin/claude/brood-night-integration` (Garrett's tree, which builds as is) and on this branch (which
needs #2659's shims, already cherry-picked here). Each run takes about 6 minutes. The shell/box split and the
`ActivateShield` caller probe were temporary edits to `BroodJudge.cs` and `PrismStateManager.cs`, and are not
committed.
