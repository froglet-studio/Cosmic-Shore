# Burrow Run (`GameModes.BurrowRun = 71`)

The **Jewel Wasp's time race**, a race of **ring hops**. A closed loop of **eight** switch rings stands in the barren
race cell, laid as **hop chains**; every pilot flies **two laps** of it in order, and the first **DOMAIN** whose **LEAD
RUNNER** threads the last ring of the last lap wins (golf: finish time).

**Redesigned 2026-12-09 (Garrett):** "the jewel wasp race is pointless because there are no fauna or flora to jump to.
jumping through rings should be the fun part." The wasp's whole kit is jumping to hosts, and the barren race cell had
none, so the race asked nothing of it (the wasp flew a Stoat's circle at a 55 u/s cruise; AI races ran 230 game
seconds). Now a race ring IS a host the wasp jumps to (the **Ring Hop**, `JEWEL_WASP.md` section 1a), and the course is
laid in the hop's own numbers (section 1).

**Re-seated 2026-11-22 (Yash):** the mode was built as the Meerkat's race (the Vessel Studio's Meerkat race). The
Meerkat keeps one Time game, Warpline, and Burrow Run moved to a hull that had none. The name, id, scene, circuit,
target and scoring did not change; the card, the preview, the AI numbers and the Meerkat-only parts did (section 5).

| | |
|---|---|
| Scene | `Assets/_Scenes/Multiplayer Scenes/MinigameBurrowRun.unity` (cloned from `MinigameWarpline`) |
| Controller | `BurrowRunController : GateRaceController` |
| Course | `BurrowRunCourseSource` → `BurrowRunCourse` (hop chains, this mode's own; Slingshot's circle until 2026-12-09) |
| Hop rule | `Vessel/R_VesselActions/Executors/JewelWaspRingHop.cs` (the wasp's; the course's tests prove against it) |
| Tests | `Tests/Editor/BurrowRunCourseTests.cs`, `BurrowRunRuinsTests.cs`; offline: `bash Tools/Build/burrowrun_course_harness/run.sh` (`--sweep`, `--ruins`, `--self-test`) |
| Metric | `ScoringMetric.SwitchesThreaded` (9), **reused**, golf |
| Target | `EndConditionOverridesSO.burrowRunGateTarget` = **16** (2 laps × 8 rings) - FrogletTools ▸ Game Modes ▸ End Game Conditions |
| Card | `_SO_Assets/Games/ArcadeGameBurrowRun.asset` - Vessels: `SO_Class_JewelWasp` only |
| Generator | `Tools/Build/author_burrowrun_assets.py` (`--check`) |
| Vessel | `R_VesselActions/JEWEL_WASP.md` |

## 1. The race: hop chains (2026-12-09)

**The loop.** Hold RT: when the next ring is in **reach**, in **front** of it (within 50° of its axis) and within 30°
of the nose, it **breathes** (its drawing pulses smaller; the mouth never changes). Let go and the wasp darts through
its centre at 1100 u/s and out along its axis. Let go again within **0.5 s of coming out** (or in the hop's last
0.15 s) and the next hop is **chained**: it reaches **x1.25** after one hop in a row and **x1.5** after two (capped).
Miss the window and the next hop is cold, so a ring laid past the cold reach has to be flown to. The fun is the rhythm
(hop, hop, hop), the line-up for each run's first ring, and on the high rungs a flick of the nose inside the window.

**Time is the race's element, and it is now in the race.** Time scales the hop's cold reach, 140 u at rest to 280 u at
level 10 (`ringHopReach`). The element ladder starts I1 at rest (140 u) and I2-I4 at Time 5 (210 u), where Restless
also takes away the wait after a cold hop. I3-I4's Time crystals and the comeback's levels make every hop longer.

**The course** (`BurrowRunCourse.ForIntensity`; every number is a share of the rung's own reach):

| Rung | Runs a lap | Chained links | Turn at each chained ring | Gaps (U-turns) | What it asks |
|---|---|---|---|---|---|
| I1 Skips | 4 + 4 | 104 u, all inside the cold 140 u | 13° (inside the 30° cone) | 406-453 u | learn the hop and the line-up; chaining is only faster |
| I2 Strides | 4 + 4 | 216-262 u, two of three past the cold 210 u | 19-25° (inside the cone) | 541-602 u | keep the rhythm: miss the window and the next ring is out of reach |
| I3 Switchbacks | 5 + 3 | 222-281 u | 32-45°: a nose turn inside the window on every link | 552-742 u | rhythm and a flick |
| I4 Long Jumps | 6 + 2 | 231-296 u, at 0.92 of the chain's reach | 41-48° | 768-855 u | a six-ring run at the edge of reach, the hardest flicks |

Measured over 200 seeds a rung (`run.sh --sweep`). A run's first ring faces its first hop turned back by the run's
bend, so the U-turn arrives along the run and the first hop asks the bend; every chained ring faces the hop arriving
at it. The rings sit on a sphere at mid-shell (every ring the same distance from the cell centre), so the arc over the
cell is part of each turn and the shell is kept by construction; ring 0 is turned onto the spawn formation's pole.

**What the chain is worth** (the sweep's race-clock model: a 55 u/s cruise, a U-turn flown at 1.3x its straight line):
a pilot who chains every link laps in 21 / 29 / 32 / 39 s (I1-I4); one who never chains in 25 / 35 / 39 / 48 s, so the
rhythm is worth 17% at I1 and 20-23% from I2. A whole race (two laps) runs about 45-80 s plus the start, where the old
circle ran 230 game seconds for the AI.

**Proved offline** against the hop rule itself (17 tests, 200 seeds a rung, three negative controls that must fail:
links past reach, a hoppable gap, flat high rungs): every chained link hoppable from the last exit at the chain's reach;
no gap hoppable even at the longest reach; every run's first ring can be lined up and hopped cold inside the shell;
I1-I2 never ask for a turn and I3-I4 do (under 60°); from I2, at least three links a lap need the chain.

**The race spawns no crystal (2026-11-23).** The scene's crystal manager is FixedCount with a count of 0: an omni
crystal hatches a predator under a Jewel Wasp (`JewelWaspHatchByCrystalEffectSO`), and before this every AI wasp rode
creatures and nobody finished. The generator fails if the scene can spawn a crystal.

## 2. Creatures in the race, and the AI

- **An AI wasp races the rings.** `JewelWaspExecutor.StepAIFree` asks the race first (`GateRaceController.TryGetNextRing`):
  racing, it hops the next ring the moment it is ready and lets go of a chained hop 0-0.3 s after the exit (spread per
  hop, inside the window); it never stings a creature. Off a race it is the wasp's AI it was. The gate race's own
  steering (`AIPilot`, the approach point) flies it between hops, which lines it up on each ring's axis.
- **I4's ladder fauna** (Time creatures in the cell's colour, `Cell.LadderFaunaApplies`) were pulling every AI wasp out
  of the race before this (it stung any creature in the cell). Now they are a choice for a person: ride one, burst with
  LT (Time), and a ring ridden through still counts (it counts the hull's position).
- **Networked:** the server decides the hop like any sting (`JEWEL_WASP.md` section 6.1) and publishes its flight; the
  owner's hull follows it through the ring, and the race counts the crossing on the owner. A ring just hopped reads as
  threaded until the server's credit lands (`TryGetNextRing(vessel, passed, ...)`), so a client chains on time.

## 3. Reused, not built

Everything but the course and the hop is the platform's, exactly as Warpline: `GateRaceController` (rings, ordering, laps, the lead-
runner rule, the AI approach and the Regatta steering), `RaceGateTurnMonitor`, `RaceGateObjectiveProvider` (registered
in `MiniGameHUD`), `GateRaceScoringRuleSO` (one more asset), the barren race cell, the equatorial spawn ring, the shared
race toasts, the comeback.

## 4. AI

The platform's `AIPilot` flies the line between hops (the gate approach, `AICommitFromApproachPoint`) and the wasp's
own AI hops (section 2); the mode presses nothing. The approach numbers are Warpline's (commit 160, lead 180, through
120): no search has flown a Jewel Wasp here. Easy and Medium race on `GateRaceHandicap` (`AIDifficultyRules.HasOwnHandicap`).

## 4a. Garden ruins at I4 (2026-11-24, Yash)

Decoration on the hardest rung only: ruins of old flora gardens round the racing line, the update Spearline got
(`SPEARLINE.md` section 2a). Burrow Run **calls** Spearline's generator (`SpearlineRuins.Lay`) with one lap of its own
rings; nothing is copied and no Spearline file changed. The hook is `BurrowRun/BurrowRunController.Ruins.cs`.

- **Rules, all the generator's:** one ruin to a leg, never on the leg that closes the lap; every prism at least 8 u
  thick; a 60 u clear lane down the flown line (the I4 mouth is 26 u); nothing within 120 u of a ring; only on legs
  380 u or longer; I1 to I3 have none.
- **What stands on this circuit (measured, ten seeds, 2026-12-09):** **1 ruin a lap**, 107 prisms, on the U-turn that
  is not the closing leg. Every chained link (231-296 u) falls under the 380 u floor. It was 4 ruins a lap on
  Slingshot's circle; Yash's approval queue has the entry.
- **No wheel turns here yet.** The turning wheel needs 150 u of sweep clear of every other leg and 270 u from a ring,
  and no leg of this circuit has that on any of the ten seeds. The hook poses a wheel from the network clock if one is
  ever laid.
- **Colours:** each ruin wears one domain colour, Jade, Ruby, Gold in turn, from the controller's `ruinDomains` field
  (empty = Blue), apart from the rings (neutral, the next one lime).
- **Prism:** `ruinPrefab` on the controller, the environment prism (`SpawnablePrism`), wired by the generator. Unset =
  no ruins and a warning.
- **Plain prisms, the game's own rules:** a hull breaks them, nothing grows back, they go back to the pool on despawn.
  Nothing reads or writes a vessel, and a prism is not a creature, so an AI wasp still has nothing to sting.
- **Open:** seven a lap and a wheel need this mode's own clearances (a leg floor near 340 u). Spearline's generator is
  gaining per-game settings for that in another session; Burrow Run takes them once they are committed.
- **Tests:** `Tests/Editor/BurrowRunRuinsTests.cs` (none below I4, the counts above, the clear lane, the ring margin,
  thickness, purity), run without Unity against the shipped sources with Roslyn: 8 of 8, and two negative controls
  fired (ruins at I2, a blocked lane). The generator fails if the hook stops calling `SpearlineRuins.Lay`, if a copy of
  the generator appears in this mode, or if the scene loses `ruinPrefab`.
- **Not done:** the controller hook was **not compiled** and the ruins were **not watched** in the Editor.

## 5. What the re-seat changed (2026-11-22)

- **Card:** seats `SO_Class_JewelWasp`; the words describe the ring race, not the tunnel.
- **Preview:** flies the Jewel Wasp (class 31); its objective line is the ring race's.
- **AI approach:** the Meerkat's searched genes (commit 42, lead 702, through 74, run1 2026-11-17) and its nose row
  (follow 7.97/s) were that hull's and left with it; the scene went back to Warpline's numbers through the generator.
- **Omnicrystals:** the controller no longer lays the Meerkat's omnicrystals between the rings
  (`MeerkatOmnicrystalField.ForCourse`). They are the Meerkat's ability and belong to no other hull's race.
- **Generator checks:** the Meerkat's wormhole checks went; in their place the wasp's prefab flies under `AIPilot`,
  the cell is barren while the wasp's AI chases rivals in a host, the detection clamp covers the wasp's sting flight,
  the controller names nothing of the Meerkat and the card does not seat it.
- **Not changed:** the card background (the circuit is the same, so `/cardart`'s render still shows this arena), the
  target, the scoring rule, the scene's Netcode hashes, any vessel file.

## 6. Status

**2026-12-09, the hop redesign:** course, hop and AI written; the course and ruins tests pass offline (17 of 17, three
negative controls fired); `unity_refcompile` shows no error in any changed file (its remaining errors are packages this
machine cannot fetch); the generator's `--check` is green and fails if the course's copy of the hop numbers drifts from
`JewelWaspConfig`. **Not run in the Unity editor**: how the hop feels, the breathing cue, the AI's hops and a client's
chain need a play test (`Docs/UNITY_VERIFICATION_CHECKLIST.md`). The card background still shows Slingshot's circle
(`/cardart` re-render is open).

**History.** Re-seated from the Meerkat on 2026-11-22 (section 5); first run in Unity 2026-11-23 on the old circle (I1,
three AI wasps: game over at 230 game seconds, wasps cruising a median 27-33 u/s).
