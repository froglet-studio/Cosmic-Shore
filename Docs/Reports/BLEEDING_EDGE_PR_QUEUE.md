# Branches waiting to go into `bleeding-edge` (historical, 2026-12-01)

**This file was a snapshot of 2026-12-01 and its queue is out of date.** The queue moved to PR
[#2512](https://github.com/froglet-studio/Cosmic-Shore/pull/2512) (2026-12-02), which carries most of it, and the PR
states the snapshot gave are wrong now (for example, #2495 has since merged). Read the open PRs on GitHub for the current
queue. What follows is kept because it still applies.

## Rules for every branch

1. **Before a C# branch's PR opens**, Unity must compile the exact result of merging it with the latest
   `bleeding-edge`, and its tests must run on that result. A failed or missing test goes to Yash. After each merge,
   check the remaining branches again. Docs-only branches need no Unity compile.
2. **Run a new lane check on the exact head** (`approvals.py check`). If it reports a collision nobody has decided on,
   Yash decides. Do not edit files just to avoid one. Record the head, the `bleeding-edge` commit, the full output and
   the exit code.
3. **Put each PR's missing checks first in its text.** A green `pr-compile` or guard is not proof of a Unity compile.
4. **The 2026-12-01 arcade kit direction is Yash's account, and Garrett has not confirmed it.** Do not present it as
   Garrett's ruling or words. The repo's record is Yash's core game rule of 2026-12-02 in
   `Docs/ArcadeRestructure/PLAN.md`. The vessel order and the L5 omni crystal idea are not rulings. Whether a Charge hit
   switches abilities off, or leaves them working but harmless (`SILENCE.md`), is not settled: do not change silence
   because of it. Garrett's 2026-11-17 rulings in `PLAN.md` are separate.
5. **Review work built from a wrong brief first.** A brief told the Dolphin, Squirrel and Swordfish sessions to build
   what it presented as following directly from Garrett's words, which is not what Yash had said. Do not describe that
   work as requested by Yash or Garrett.
6. One Unity job at a time on the test PC, with no heavy job while someone is testing on it.

## Open corrections (read from code or records, not run)

- **Jackstraw's lab figure** (`JACKSTRAW.md`, `Docs/ArcadeRestructure/THRESHER_KIT.md` and its approval entry) is about
  one strike per pilot every 1.5 to 4 s, not 2 to 3 s. "56 a minute at every AI level" is from the old hunter: against a
  pilot who only laps, the new one gets 0 / 0 / 30 / 55 a minute.
- **Dog Fight and Salvo team crystals** (approval entry `4c2aa7`): the move applies at I3 and I4, `DOGFIGHT.md` changed
  too, and "five in six" compares volumes (about 84% of the old spawn volume was outside the yard); it is not a measured
  crystal count.
- **A dusting does silence.** `TIGER_MOTH_KIT.md` says a dusting silences nobody. The code does not support that: an
  admitted paced hit calls `CombatHitDrain.TryAdmitPetals`, then `VesselSilence.OnPetalsAdmitted` (1 s a petal, 8 s at
  most), and `DUSTUP.md` already says it silences. The plan's proposed vessel change rests on the opposite reading.
- **Waystation.** Keeping Waystation and the Tiger Moth's Time kit as they are was a session's choice that Yash
  confirmed later (2026-12-01). `WAYSTATION.md` lines 42-43 and 73-75 give the order the other way round. It decides no
  cluster change, the redesign (its owner is open) or the merge.
- **"Nobody has flown it"** (`DUSTUP.md` 98, `SIROCCO.md` 96, `TAPESTRY.md` 132) is wrong for Dustup. There are seven
  flights from before the petal bank, and in one (I4, 2026-10-28) a rival won at 223.7 s. Its 4-dusting target is
  probable, and it predates the 2026-10-31 shred rule. Sirocco also has a recorded match (below), and Tapestry has a
  full I1 match from before the Loom that still needs checking.
- **Sirocco's target.** #2496 cut it from 400 to 60 (105 for two pilots, 150 for three), partly because 400 was said
  never to be reached in a 200 s 1v1. The source section says 600, and nobody has checked which target was used. A
  recorded I3 match (2026-11-16) reached 400 in 210.6 s, but it was not a 1v1 and the AI flew the recorded vessel for
  part of it. That does not show 60 is wrong, but do not call the cut measured: the new target is a paper model.
  Whether to look at it again is for Yash and Garrett. Places to check: `SIROCCO.md` 75, 107 and 188,
  `author_sirocco_assets.py` 75, entry `d88360`, and `9c76d77441`'s message.
- No recorded flight has been found with the petal bank, Loom, flues or new Sirocco target.

## A fix that is ready but not applied: failed test runs lose their frame data

Codex found this on [#2495](https://github.com/froglet-studio/Cosmic-Shore/pull/2495#discussion_r4758275981), and the
same code is in `bleeding-edge`. When a `-csMpPlay` run times out, returns to the menu early or cannot hand its hull to
the AI, its result file has no frame rate or worst frame. This code runs only in the editor and development builds. The fix
saves the numbers on every exit. **It has not been compiled or tested**: compile it first, then give it its own small PR.

```diff
--- a/Assets/_Scripts/Controller/Party/MultiplayerAutoPilot.cs
+++ b/Assets/_Scripts/Controller/Party/MultiplayerAutoPilot.cs
@@ -581,14 +581,14 @@
                 }
 
                 _countFrames = false;
-                _result.play = FrameLine();
-                Step($"game ended {Time.realtimeSinceStartup - started:0} s after the turn started; my hull flew {flown:0} u; {_result.play}; {ScoreLine(gameData)}");
+                Step($"game ended {Time.realtimeSinceStartup - started:0} s after the turn started; my hull flew {flown:0} u; {FrameLine()}; {ScoreLine(gameData)}");
                 WriteMarker(EndedSuffix);
                 return null;
             }
             finally
             {
                 _countFrames = false;
+                _result.play = FrameLine();   // on every exit: a run that failed needs its frames most
                 gameData.OnWinnerCalculated.OnRaised -= OnEnded;
             }
         }
```
