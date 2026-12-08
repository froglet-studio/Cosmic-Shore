# Arcade sessions: hand-over note (2026-12-01)

This note collects arcade work that the other docs do not cover.
Work on the six vessels is in [`SIX_VESSEL_MATRIX.md`](SIX_VESSEL_MATRIX.md) (with the test log) and
[`SWORDFISH_COMPLETION.md`](SWORDFISH_COMPLETION.md) section 5. Reported on 2026-12-01: the Swordfish games were being
restructured on `claude/swordfish-games-acb941`, which kept the Swordfish list current.

## Manta: parked

Confirm its status with the people responsible before restarting.

**Where the Bloomrush merge is.** Branch `parked/manta-bloomrush-2026-12-01` (commit `c4959f79bc`, based on
`442f7e7e52`). It is a git stash pushed as a commit. **Never merge the
branch or run a plain `git stash pop`.** It also holds three Bug hunt files (`GyroidColonyFrontier.cs`,
`AssembledFlora.cs`, `Flora.cs`). `cdafa38aa8` also changes these files; whether its changes are the same has not been
checked.

**Restore it in its own worktree.** Use bash, on a new branch from current `bleeding-edge`, and check that it
applies cleanly first (not tried there):

```bash
git fetch origin parked/manta-bloomrush-2026-12-01
D=Assets/_Scripts/Controller
git diff --binary 442f7e7e52 c4959f79bc -- . ":!$D/Assemblers/GyroidColonyFrontier.cs" \
  ":!$D/Environment/FloraAndFauna/AssembledFlora.cs" ":!$D/Environment/FloraAndFauna/Flora.cs" | git apply --index -3
git checkout c4959f79bc^3 -- .
```

The first part is the edits (24 files), the last line adds the new files (arenas, `BloomrushPilots.cs`,
`BloomrushTeamCrystals.cs`, `BloomrushMassSpaceTests.cs`, `bloomrush_cells.py`). Reported on 2026-12-01: the edits
applied cleanly, in a scratch index, to a tip that this note does not name; the new files were only listed, not
restored.

**What it is** (the Manta session's report, not checked in Unity). Bloomrush (52) becomes the Manta's one Mass-Space
game on Brood Rush's rule: every 30 s the team holding the nucleus scores a brood, first to 3 wins, no time limit.
- Nucleus radius 490 / 392 / 294 / 196 u at I1-I4, in its own copies of four cactus reefs; fierce creatures at I4.
- Removed: the 90 s timer and hostile-volume win, `BloomrushScoringRuleSO`, the 16 random crystals, and
  `FuseSecondsOverride` with its hook in `MantaStingConfigSO`. Base fuses go from 30 to 20 s at I1 and 25 to 20 s at I2.
- It changes shared wave code (`IntensityWiseLifeSpawner`, `SpawnProfileSO`, `Cell`). Check the Brood Rush lane and
  run `approvals.py check` before starting.

**State.** Its last compile, outside Unity, had 0 errors (the session's report). An earlier Unity compile of the
unfinished files had 5 errors (missing `using` lines, since fixed, it says). It also reported no Unity compile since,
no tests and no play.

**Still to do** (the session's report): the gates, card art, docs, checklist entries and `/approve` entries (not
filed), then a Unity compile, the tests and I1-I4 matches.

**Open topics.** Confirm these with the people responsible before restarting:
1. When the Manta comes, relative to the other vessels (`Docs/ArcadeRestructure/PLAN.md`).
2. Whether it may have a new Mass or Space game.
3. What I3 and I4 add for two elements.
4. Bloomrush's seat count.
5. The direction of the Soar redesign, and Redline's Time 6 start.
6. One AI per element, or one for Mass and Space together (`PLAYBOOK.md` section 9).

**The other Manta games** (the session's report). Redline and Corona still need a person to fly them. Corona has no tests of its own.

## Tests

Reported for `1800adcfd4`: eight of nine Redline, Manta, element-ladder and genre test groups passed in Unity, and
`RedlineHeatTests.Grade_boundaries` failed. `f79b9988c4`, which is in `cc9d654828`, is meant to fix it. The Redline
heat test passed in the Unity editor on `cc9d654828` (9/9). Nobody played Redline in that test. The cause (float
rounding) is not proven. Earlier run: `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Redline and Manta EditMode tests".

## Unfinished Time-game commits (2026-11-11)

Each was reported on 2026-12-01 as the only commit on its branch that was not in `Ys-bleeding-edge`. Check again
before use. Later work may replace them. Compare before using them, and do not merge them blind.

| Branch | Commit | Reported contents (not checked) |
|---|---|---|
| `claude/scarab-time-upgrade-04f76d` | `bd805369e0` | Scarab Rally stages; not wired, not compiled |
| `claude/squirrel-time-upgrade-b02f6b` | `9e61020d46` | Skim Race hoops, Time crystals, live wires |
| `claude/thresher-time-upgrade-624536` | `2125f84a74` | Thresher Time Carillon ring pairs and double peals |
