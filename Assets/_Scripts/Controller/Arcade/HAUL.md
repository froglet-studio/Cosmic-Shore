# Haul (`GameModes.Haul = 93`)

The Thresher's **MASS** game: a timed steal. Row 3 of `Docs/ElementalLoop/GAME_KIT_ROSTER.md` (Garrett, 2026-11-15:
"make all the missing games you can"). It sits beside the Thresher's other cards: Thresher Time, Jackstraw (Charge) and
Harvest (Space).

> **Planned, not done (Yash's core game rule, 2026-12-02, `Docs/ArcadeRestructure/PLAN.md`):** Haul and Harvest are to become ONE Thresher Mass-Space game. The plan,
> and what of this game carries over, is `Docs/ArcadeRestructure/THRESHER_KIT.md`. Nothing is merged or retired until
> Yash says so.

**Hoops** of loose neutral prisms hang round the core. Every Thresher spawns in **Mass Mode**, where the ball steals
every prism it touches that is not its colour, shields every one that is, and lays a trail of its own (`R_VesselActions/
THRESHER.md` 2b). **The score is the volume standing in your colour when the clock runs out.**

**The move: hold the Winch and lap inside a hoop.** In a turn the ball rides outside the hull, so it rides the ring and
turns it your colour, and the chain behind it armours what the ball has just turned. Work the rings from the inside out.
Lap a rival's hoop to steal it back.

| | |
|---|---|
| Scene | `Assets/_Scenes/Multiplayer Scenes/MinigameHaul.unity` (cloned from `MinigameGlasshouse.unity`) |
| Controller | `HaulController : MultiplayerDomainGamesController` (lays the field on every peer; counts it for the AI; lead sampler; whistle snapshot) |
| Field | `HaulField`: the ladder and the hoops (below) |
| AI | `HaulHauler`: steers, and holds the hull's own Winch while it laps. Plan step `mass-arcade` |
| Metric | `ScoringMetric.VolumeRemaining` (12), reused. Genre **Mass** through `ModeGenre`'s metric fallback |
| Score keeping | the platform's: `StatsManager.CreditPrismSteal` credits every steal to its thief (and debits a rival victim) |
| Rule | `HaulScoringRuleSO`: timed, highest wins, `IsObjectiveReached` never fires; every line an authored template |
| Turn monitor | `HaulTimeTurnMonitor : NetworkTimeBasedTurnMonitor` |
| Round length | `EndConditionOverridesSO.haulRoundSeconds` (**90**, P-modes-02) |
| Comeback | a quarter of a reference domain (a quarter of the I2 field, 294 prisms x 343 volume = 100,842) behind buys 1.5 element levels (the generator asserts >= 1) |
| Arena | four `Haul Cell Config`s (IntensityWise): the standard 1,200 u cell with Barren's nucleus (~392 u), no environment, no flora, no fauna of its own |
| Omni crystals | the scene's `NetworkCrystalManager` (4 / 3 / 3 / 2), respawning inside the nucleus; each is a 12 s Windmill (THRESHER.md 2c) |
| Objective arrow | `RampageObjectiveProvider`: the nearest omni crystal |
| Toasts | 168 `HaulHint`, 130 lead change (the controller's own sampler), 30 comeback |
| Generator | `Tools/Build/author_haul_assets.py` (`--check`) |
| Judge | `Tools/Build/thresher_arcade_lab` (`run.py haul`): the shipped chain solver flown round a bale and a hoop |
| Card art | `Assets/_Graphics/ARCADE/CardBackgrounds/Haul.png` (`/cardart`). **Still the bales**: the recipe is ported to hoops but the renderer does not run on Windows, so the picture is not re-rendered |

## Why hoops (2026-12-01, Yash's fun pass; Affects: Garrett's Haul)

The field was first built as **bales**: balls of prisms the AI circled at 160 u "so the ball on its chain swings through
it". Nobody had run it. The lab flies the shipped `ThresherChainSolver` and `ThresherChainLinks` with the shipped dials
and `ThresherExecutor`'s contact rules, and it found two facts about the hull that the bales did not fit:

1. **In a turn the ball rides OUTSIDE the hull's lap.** With the Winch held it sits a steady 19 to 22 u outside
   (`HaulField.WinchReach` 21). With the chain slack it is flung a whole chain out (105 to 133 u at 100 to 125 u/s).
   It never comes inside the lap.
2. **The chain cuts whatever is not its pilot's colour, in Mass Mode too** (`ThresherExecutor.CutWithChain` has no Mass
   Mode exception; THRESHER.md 2b says so in one line). The hull breaks what it rams. A cut or rammed prism is gone:
   nobody scores it.

So a pilot who circles a bale keeps the ball away from it, and one who flies through it cuts the loot before the ball
arrives. Measured, one bale, the first AI rule, 20 s:

| Bale | Speed | Stolen | Destroyed |
|---|---:|---:|---:|
| 2 shells (64 prisms) | 70 / 100 / 125 u/s | 0 / 0 / 0 | 21 / 18 / 4 |
| 3 shells, crusted (177) | 70 / 100 / 125 u/s | 0 / 0 / 0 | 39 / 39 / 15 |

That is the design brief's own retire condition ("the bales do not matter"), met before a match was played. The fix is
the environment's and the AI's; nothing about the Thresher changed.

**A hoop is loot on the outside of a lap.** A few concentric rings of 7 u cubes in one plane, 15 u apart, the first at
110 u. Lap inside a ring with the Winch held, the hull 21 u inside it, and the ball rides the ring. The ball is swept
before the chain cuts (`StepChain`: `SweepBall`, then `CutWithChain`), so the ball steals a prism and the links behind
it then meet a prism of their own colour, which they shield. The same hoop in the lab:

| Hoop | Pilot | Stolen | Destroyed | Seconds on the hoop |
|---|---|---:|---:|---:|
| 2 rings (98 prisms) | the hauler, true lap, 85 / 100 / 125 u/s | 92 / 82 / 64 | 6 / 15 / 33 | 20 / 17 / 15 |
| 2 rings | the hauler, 12 u of error (Easy) | 70 / 65 / 46 | 22 / 29 / 45 | 20 / 18 / 15 |
| 3 rings, inner shielded (157) | the hauler, true lap | 120 / 124 / 115 | 36 / 32 / 41 | 34 / 30 / 25 |
| 2 rings | the same true lap, the Winch never pressed | 0 / 0 / 0 | 98 / 98 / 98 | 13 / 12 / 12 |

A hauler takes about **160 to 220 prisms a minute** (55,000 to 75,000 volume), transit included. Rings 15 u apart are
outside the ball's reach on a prism (9.2 u), so a ball on one ring never touches the next.

**What the hoop asks of a pilot, in the hull's own terms:**
- **Hold the Winch.** Slack, the long chain sweeps the whole band and shreds it: every prism of the hoop cut, none
  stolen.
- **Inside out.** With the ball on ring 1 the chain crosses ring 0. If ring 0 is already yours it is armoured; if you
  skipped it, it is cut.
- **A true lap.** The ball takes a ring within about 9 u of it. Wider than that and the chain's last links cut the ring
  instead.
- **Speed costs loot.** At 125 u/s the chain's links reach more prisms ahead of the ball than at 85 u/s (33 destroyed
  of 98 against 6). Slowing down for the lap is a real choice.

## The intensity ladder

| | Name | Hoops | Rings | Prisms | Shell | Shielded | Omni crystals | The standard element ladder adds |
|---|---|---:|---:|---:|---:|---|---:|---|
| I1 | Hayfield | 8 | 2 | 784 | 662 u | no | 4 | nothing: every hull at rest |
| I2 | Harvest | 12 | 2 | 1,176 | 767 u | no | 3 | every hull starts at Mass 5 (bigger trail prisms, laid shielded) |
| I3 | Granary | 12 | 3 | 1,884 | 766 u | the inner ring, 552 | 3 | team Mass crystals (the platform's `ElementLadderCrystals`) |
| I4 | Stronghold | 16 | 3 | 2,512 | 871 u | the inner ring, 736 | 2 | Mass fauna in the cell's colour (`ElementLadderFauna`) |

- A hoop prism is a 7 u cube (343 volume). Rings hold 46, 52 and 59 prisms (110, 125 and 140 u).
- Hoops hang on a golden-angle shell, each facing the core, so a pilot flying out from the spawn ring sees a ring
  face-on and enters down its axle. The generator asserts no two hoops come within a lap of each other.
- **The rind** (I3, I4): the inner ring is laid shielded. A steal on a shielded prism only sheds the shield, so the
  first ring takes two laps, and a chain that crosses it early pops and then cuts it.
- The first build laid 640 / 896 / 2,478 / 3,186 prisms in 10 / 14 / 14 / 18 bales.

**One demand a rung:** I1 the lap (8 hoops, close in, four Windmills to raid with). I2 more hoops than two pilots can
take, farther apart, and Mass 5 from the start. I3 the third ring and the rind's patience. I4 the longest transits, the
fewest Windmills and the grazers.

## Fun pass, on paper (PLAYBOOK step 1; 2026-12-01)

The Thresher's Mass ability is **Mass Mode** (the ball steals, shields and lays a trail; Mass scales the trail prism;
Mass 5 lays it shielded). Scored 0-10 on the six dimensions of `Docs/AI_SYSTEM/TIME_GAME_FUN_SCORES.md`. Nobody has
played it: Rivals and Fairness are capped by that.

| | Verb | Flow | Ladder | Feedback | Rivals | Fairness | Fun | Floor |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| As first built (bales) | 1 | 4 | 5 | 4 | 1 | 3 | 3.0 | 1 Verb, Rivals: the ball never reached a bale, for a person or the AI |
| Now (hoops) | 7 | 6 | 6 | 5 | 3 | 3 | 5.0 | 3 Rivals, Fairness: unplayed |

- **Verb 7.** The steal is now the hull's own swing: a lap with the ball on the ring. It needs the Winch, which is the
  Space card's trigger, so the Mass game teaches two cards.
- **Flow 6.** Twelve or more hoops in sight and one always nearest. The objective arrow points at omni crystals, not
  at a hoop.
- **Feedback 5.** A ring changing colour behind the ball is the reward, and the lead toast. No toast says "ring taken".
- **Rivals 3.** The hauler takes hoops in the lab; nothing has run in Unity.
- **Fairness 3.** See the risks.

**Risks to look for when it is flown:**
1. **Destroying is cheaper than hauling.** A slack chain through a rival's hoop cuts it in one pass; hauling it takes
   a lap a ring. The round may turn into shredding. The brief's retire condition names this ("a hoard is stolen back
   faster than it can be armoured"). Armour buys a second lap against a ball, and one frame against a chain.
2. **The Windmill mostly destroys.** For 12 s the ball circles the ship on its chain; the chain sweeps the whole disc
   and cuts what the ball does not reach first. In Haul an omni crystal is a raiding tool.
3. **The hint names the Winch.** A first-time pilot has to find which control that is (the Space card).

## AI: the hauler (`HaulHauler`)

It steers every AI Thresher with `AIPilot.SetExternalTargetProvider`, and **holds one input of the hull's: the Winch**,
through the replicated press (`ThresherActionSO.Control == Winch`, the way Harvest's reaper presses A; pressed again
every 0.5 s if the hull's own sling policy let it go, released when the lap ends). It never presses A, so its ball stays
in Mass Mode. The first build's AI only steered; without the Winch it cannot haul (the table above).

1. **Choose a hoop.** Hauling: the nearest with prisms it can still take. Raiding: the one rivals hold most of.
2. **Enter**: a point inside the first ring, until it is in the hoop's plane.
3. **Lap each ring from the inside out**, the hull at `HaulField.LapRadius` (the ring less 21 u), for 1.4 laps; a ring
   that still mostly stands (the rind, a rival's armour) gets the same again, once.

The controller counts the field every 0.5 s (who holds what, ring by ring) and the hauler reads only that.

| Ladder (Easy, Medium, Hard, Legendary) | |
|---|---|
| `aiLapError` (u off the true lap, re-rolled each ring) | 12, 8, 4, 0 |
| `aiRaidDeficitFraction` | 1 (never), 0.3, 0.15, 0.05 |
| `aiLateRaidSeconds` | 0, 15, 25, 35 |
| `aiRetargetSeconds` | 12, 9, 7, 5 |

Difficulty is the seat's AI level, never the intensity; the generator fails if the hauler reads `SelectedIntensity`,
presses Mass Mode or Plant, or stops pressing the Winch. Froglet Compute is paused, so no search was queued.

## Numbers that are still guesses

- **90 s** is the platform's match length (P-modes-02), unplayed here. In the lab one hauler takes 250 to 330 prisms
  in 90 s, so two pilots empty I1's 784 at about 70 s if nothing is destroyed, and the last 20 s is raiding.
- **The lap's numbers** (`aiRingLaps` 1.4, lead 40 degrees, `WinchReach` 21) come from the lab's hull: a set speed and
  the prefab's flat 120 deg/s turn. The real `AIPilot` turns differently; if its lap settles off the ring the hauler
  cuts more than it steals. That is the first thing to watch.
- **Ring radius 110 u**: the tightest lap the hull holds at cruise is 60 u, and the lap here is 89 u.

## Platform changes

- `GameModes.Haul = 93` (reserved by `GAME_KIT_ROSTER.md` row 3), `EnumIntegrityTests` 85 -> 86.
- `GameToastSituation.HaulHint = 168`.
- `EndConditionOverridesSO.haulRoundSeconds` (+ `Build` twin, getter, `LiveMatchesBuild` / `Apply` / `Capture` rows)
  and the window's field, label and build-summary rows.
- `MiniGameHUD.CreateObjectiveProviderForGameMode`: Haul -> `RampageObjectiveProvider`.
- `author_preview_spawns.SCENE_FOR_MODE` 93; `render_card_backgrounds.py` a Haul recipe and camera (ported to hoops
  2026-12-01, not run).

## Verification status

**Never run in the Unity editor.** 2026-12-01, outside the editor: the game and editor assemblies compiled with Unity's
own compiler arguments (0 errors; not an in-editor compile, and no test ran); `author_haul_assets.py --check` OK; the
lab's tables above. `HaulTests` gained the hoop's geometry, the ring spacing against the ball's reach (with a negative
control) and `HaulHauler.LapPoint`; they have not been run. The editor steps are in
`Docs/UNITY_VERIFICATION_CHECKLIST.md`.

## Known limitations

- **A client's steals** reach the score through the platform's client round-trip (`Player.ReportPrismStolen_ServerRpc`),
  as in every mode.
- **The lab is not the game**: it does not fly the rope's tug on the ship, the plant, the Windmill, the autopilot's own
  sling policy or a person.
- **The objective arrow** still points at omni crystals (Rampage's provider), not at the nearest hoop worth taking.
