# Arcade sessions: hand-over note (2026-12-01)

The "Arcade time mini-games" session and its sub-sessions are archived. This note holds what the other docs do not.
Work on the six vessels is in [`SIX_VESSEL_MATRIX.md`](SIX_VESSEL_MATRIX.md) (with the test log) and
[`SWORDFISH_COMPLETION.md`](SWORDFISH_COMPLETION.md) section 5. The Swordfish games are being restructured on
`claude/swordfish-games-acb941`, so that session keeps the Swordfish list current.

## Manta: parked by Yash until the six vessels are flown

Do not restart it without Yash's word.

**Where the Bloomrush merge is.** Branch `parked/manta-bloomrush-2026-12-01` (commit `c4959f79bc`, based on
`442f7e7e52`). It is a git stash pushed as a commit; the same stash is kept in the B: checkout. **Never merge the
branch or run a plain `git stash pop`.** It also holds three Bug hunt files (`GyroidColonyFrontier.cs`,
`AssembledFlora.cs`, `Flora.cs`), already committed separately in `cdafa38aa8`.

**Restore it in its own worktree.** Use bash, on a new branch from `Ys-bleeding-edge`:

```bash
git fetch origin parked/manta-bloomrush-2026-12-01
D=Assets/_Scripts/Controller
git diff --binary 442f7e7e52 c4959f79bc -- . ":!$D/Assemblers/GyroidColonyFrontier.cs" \
  ":!$D/Environment/FloraAndFauna/AssembledFlora.cs" ":!$D/Environment/FloraAndFauna/Flora.cs" | git apply --index -3
git checkout c4959f79bc^3 -- .
```

The first part is the edits (24 files), the last line adds the new files (arenas, `BloomrushPilots.cs`,
`BloomrushTeamCrystals.cs`, `BloomrushMassSpaceTests.cs`, `bloomrush_cells.py`). On 2026-12-01 the edits were applied
to the tip in a scratch index and went in cleanly; the new files were only listed, not restored.

**What it is** (the Manta session's report, not checked in Unity). Bloomrush (52) becomes the Manta's one Mass-Space
game on Brood Rush's rule: every 30 s the team holding the nucleus scores a brood, first to 3 wins, no time limit.
- Nucleus radius 490 / 392 / 294 / 196 u at I1-I4, in its own copies of four cactus reefs; fierce creatures at I4.
- Removed: the 90 s timer and hostile-volume win, `BloomrushScoringRuleSO`, the 16 random crystals, and
  `FuseSecondsOverride` with its hook in `MantaStingConfigSO`. Base fuses go from 30 to 20 s at I1 and 25 to 20 s at I2.
- It changes shared wave code (`IntensityWiseLifeSpawner`, `SpawnProfileSO`, `Cell`). Caleb claimed Brood Rush on
  2026-11-26, so talk to Caleb first and run `approvals.py check`.

**State.** Its last compile, outside Unity, had 0 errors (the session's report). An earlier Unity compile of the
unfinished files had 5 errors (missing `using` lines, since fixed, it says). No Unity compile since, no tests, not played.

**Still to do:** the gates, card art, docs, checklist entries, `/approve` entries for Garrett and Caleb (not filed),
then a Unity compile, the tests and I1-I4 matches. Tell Yash before the first push.

**Decisions.** Yash chose the merge, said no email to Garrett for now, and will decide these:
1. Restarting ahead of the Dolphin: the Manta is not in Garrett's first-vessels list (`Docs/ArcadeRestructure/PLAN.md`).
2. Whether "no new Mass or Space game" is Garrett's rule (a roster note says so); getting access to Garrett's full
   plan doc, which did not open for this account.
3. What I3 and I4 add for two elements. The session proposes 2 Mass and 2 Space crystals per team at I3.
4. Seats: Bloomrush's card stays 2-9 (Garrett's plan); Yash's general rule for now is 4.
5. The direction of the Soar redesign (Garrett's 18 Nov flag), and Redline's Time 6 start.
6. One AI per element, or one for Mass and Space together (`PLAYBOOK.md` section 9). `massspace_ai.json` has no Manta.

The Manta session also reports that Yash told it to use its defaults and remove everything on its list.

**The other Manta games.** Redline and Corona still need a person to fly them. Corona has no tests of its own.

## Tests

On `1800adcfd4`, eight of nine Redline, Manta, element-ladder and genre test groups passed in Unity.
`RedlineHeatTests.Grade_boundaries` failed. `f79b9988c4` is meant to fix it, but **it has not been re-run in Unity**,
so the cause (float rounding) is not proven. Details: `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Redline and Manta
EditMode tests".

## Unfinished Time-game commits (2026-11-11)

Each is the one commit on its branch that is not in `Ys-bleeding-edge`. Later work may replace them. Compare before
using them, and do not merge them blind.

| Branch | Commit | What |
|---|---|---|
| `claude/scarab-time-upgrade-04f76d` | `bd805369e0` | Scarab Rally stages; not wired, not compiled |
| `claude/squirrel-time-upgrade-b02f6b` | `9e61020d46` | Skim Race hoops, Time crystals, live wires |
| `claude/thresher-time-upgrade-624536` | `2125f84a74` | Thresher Time Carillon ring pairs and double peals |

## Yash's to delete

The temp folders `B:\CSPromote` (still a registered git worktree) and `B:\CSPromoteLF`.
