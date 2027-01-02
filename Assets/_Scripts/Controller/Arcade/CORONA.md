# Corona (`GameModes.Corona = 87`)

The Manta's **CHARGE** game: nested prism shells round a crystal heart, in a 0G volume with no up. Shombith asked for
a charge game for the Manta on 2026-11-10 and picked this one from three drawn ideas (the others were Tinderbox, a
lattice of prism struts, and Tiltyard, braided rails ridden head-on).

Skim a shell to arm a bomb, graze a rival to plant it, then come in through the gates and touch an omni crystal in the
heart: every bomb you planted goes off at once. **Every rival a bloom catches is one point.** The first **domain** to
the target wins, golf-timed.

> **Status.** Authored headless on 2026-11-10 (`claude/amazing-goldberg-7zn80e`). The arena's C# was compiled and RUN
> outside the editor (the bake, the clip audit and the card render all lay the mirror's census exactly), and the mode
> passes the reference compile and the `/ship` gates. **Nothing here has been run in the Unity editor, and nobody has
> flown it.** Hand tests: `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

| | |
|---|---|
| Scene | `Assets/_Scenes/Multiplayer Scenes/MinigameCorona.unity` (cloned from `MinigameKelpwood.unity`) |
| Controller | `CoronaController : MultiplayerDomainGamesController` |
| AI | `CoronaStinger`, a server driver that only steers (below) |
| Metric | `ScoringMetric.CombatPoints` (8), reused. The genre badge reads Charge through `ModeGenre`'s metric fallback |
| Rule | `CoronaScoringRuleSO`: a Debuff-class hit (a bloom) pays **1**, every other hit class **0**; breakdown is `DebuffHitsLanded` |
| Turn monitor | `CoronaBloomTurnMonitor : CombatPointTurnMonitorBase` |
| Target | `EndConditionOverridesSO.coronaBloomTarget` (**15**, a first cut: nobody has played it yet) |
| Comeback | rate **0.3**: a quarter behind (3.75 blooms) buys 1.1 element levels |
| Arena | four `Corona Cell Config`s (IntensityWise) in the standard 1,200 u cell (`CapsuleMembrane`), no nucleus, no flora, no fauna (one empty spawn profile) |
| Environment | `SpawnableCorona`, one prefab per rung, baked (`Assets/Resources/PrismLayouts/SpawnableCorona_*.bytes`) |
| Omni crystals | the scene's `NetworkCrystalManager`, per intensity, in a 45 u ball at the heart |
| Census | `Tools/Build/corona_budget.py`, an exact mirror of the C# (no random draws at all) |
| Objective arrow | `BendsObjectiveProvider`: the nearest rival pilot |
| Toasts | 82 (a bloom hit: `DebuffHitsLanded` rose), 128-130 (shared race beats via `DomainRaceToasts`), 162 (the hint, new), 30 (comeback) |
| Generator | `Tools/Build/author_corona_assets.py` (`--check`) |
| Card art | `Assets/_Graphics/ARCADE/CardBackgrounds/Corona.png` (`/cardart`, RUN tier: the shipped generator at intensity 2, from between the shells looking down an inner gate at a Kabloom) |

## The loop, in the Manta's own terms

The Manta's Charge kit is all passive (`R_VesselActions/MANTA_STING_KABLOOM.md` §0). Corona builds a place for it:

1. **Arm on a shell.** Every tile is neutral, and the skimmer pays energy from any prism it brushes (about three
   distinct tiles fill the one bomb of energy the Manta holds). The skimmer reaches 10 u at Space 0 (`Skimmer.Scale`
   20, sphere radius 0.5), 20 u at Space 10.
2. **Never touch.** A Manta's HULL touching any prism sets off every bomb it has planted at the small (fuse) size and
   empties its energy. A shell is fuel at skimmer reach and a trap at hull reach.
3. **Plant at the gates.** The omni crystals are only in the heart, so every Manta comes in through the gates. A graze
   plants a bomb (one per target; an already-bombed rival is denied to everyone). A plant only lands while you fly at
   least as fast as the rival (`TryPlantOnVessel`: `Speed >= target.Speed`), so a graze is an overtake or a faster
   pass, and the victim gets no tell.
4. **Cash at the heart.** All your bombs share one 20 s fuse that every plant resets. Touch an omni crystal and every
   bomb blooms at once at the Kabloom size, bigger the more there are, and a bloom also opens round your own ship, so
   cashing out in a crowded heart catches rivals there too. A fuse that runs out blooms small.
5. **The point.** Every bloom that catches a rival is a Debuff-class combat hit through `CombatHitDrain.TryAdmit`
   (`VesselCombatHitByCrystalBlast` on `MantaBloomExplosionImpactorDataContainer`): it takes petals (Charge scales how
   many), silences the victim for 1 s per petal up to 8 s, and pays one point. One per victim per second. A silenced
   Manta cannot score.
6. **The shells wear down.** Blooms destroy the tiles they reach, so a long match opens the shells. That is the
   platform's blast doing what it does everywhere; nothing in the mode regrows them.

**Nothing about the Manta changes** (the LOCKED vessel rule). The fuse is the Manta's own at every rung: Bloomrush's
per-intensity fuse override (`MantaBombRules.FuseSecondsOverride`) predates that rule and is deliberately not copied,
and the generator fails if the controller or the AI mentions it. The mode's levers are the shells, the heart's
crystals and the AI.

## The intensity ladder

| | Name | Shells (radii, u) | Gates per shell | Gate half-angle | Danger rim | Omni | Prisms | Danger | Spawn ring |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| I1 | Halo | 280 | 8 | 24.25° | none | 4 | 624 | 0 | 380 |
| I2 | Corona | 190, 310 | 6 | 19.75° | none | 3 | 1,334 | 0 | 410 |
| I3 | Chromosphere | 150, 250, 350 | 5 | 17.25° | 6.25° | 2 | 2,262 | 242 | 450 |
| I4 | Flare | 130, 220, 310, 400 | 4 | 14.25° | 6.75° | 1 | 3,703 | 284 | 500 |

Volumes: 606,528 / 1,296,648 / 2,198,664 / 3,599,316. The innermost gate is 237 / 131 / 90 / 65 u across.

- **A shell** is `round(4 pi r^2 / 32^2)` flat tiles, 18 x 3 x 18 u, one at each point of a Fibonacci sphere, facing
  out. Gates are round holes, one per point of a smaller Fibonacci sphere; each shell's gates turn 37° further about a
  fixed axis than the last, so no straight line runs from the rim to the heart. A rim is a band of DANGER tiles round
  each gate.
- **Flush, never interpenetrating.** Neighbouring tile centres are at least 27.9 u apart, more than a tile's 25.5 u
  diagonal, so no two tiles can touch at any in-plane angle; shells are at least 90 u apart.
- **The mirror is exact.** There are no random draws. The only comparisons that change a count (inside a gate,
  inside a rim) are measured by the mirror, and the generator fails if any tile sits within 1e-4 (cosine) of either
  boundary: that is why the gate angles are quarter-degree values. The bake and the clip audit, which run the compiled
  C#, laid exactly 624 / 1,334 / 2,262 / 3,703 prisms and the mirror's volumes, with 0 clipping.

**The approved drawing vs the build.** The drawing used 30 u tile spacing; the build uses 32 u and 18 u tiles, which
kept I4 under the 4,000-prism budget (3,703 against the drawing's 4,220). I4 also has four shells at 130 / 220 / 310 /
400 u, the drawing's I4 radii at 90 u spacing. The gate and rim angles moved by a quarter degree for the mirror's
margin. The shapes, the gate counts and the crystal ladder are the drawing's.

## AI: the stinger

`CoronaStinger` arms every AI Manta with `AIPilot.SetExternalTargetProvider` and **presses nothing**: every Charge verb
is passive, and the hull's own autopilot drive Soars on a straight stick (`MantaAnalogTurnBoostExecutor`). It reads the
bomb bay (`MantaStingActionExecutor`) to choose a goal; the decisions are pure functions in `CoronaStingerPlan`
(`CoronaStingerPlanTests`). Rewritten 2026-12-29.

1. **Heart / Cash**: the omni crystal it reaches soonest, one a team-mate is not nearer to. The touch blooms round its
   own hull and sets off every bomb it has planted.
2. **Plant**: with a bomb held and room on the board, a pass off a rival's hull, only when the two will really meet
   within `aiPassSeconds`, near its course and inside `aiLeashRadius` of the heart. It never chases.
3. **RunOut / Arm**: once the crystal is behind, straight out for a run-up; with no bomb, along the nearest shell at
   the rung's standoff. A silenced pilot that breaks off waits out its silence here, up to `aiFurthestTurns`.

**Gates.** Coming in, it goes through a gate (`SpawnableCorona.GateDirection`) when one lies within
`aiGateDetourDegrees` of its straight line. Otherwise it flies straight and may clip a tile, as the platform steering does.

| Ladder (Easy, Medium, Hard, Legendary) | |
|---|---|
| `aiRetargetSeconds` | 1.2, 0.9, 0.6, 0.4 |
| `aiHuntRange` | 150, 220, 300, 380 u |
| `aiLeadFraction` | 0.4, 0.6, 0.8, 1 of the true lead |
| `aiGrazeOffset` | 9, 7, 5, 4 u off the rival's hull |
| `aiSkimStandoff` | 10, 9, 8, 7 u off a shell |
| `aiGateError` | 0.5, 0.35, 0.2, 0.1 of a gate's radius |
| `aiCrystalError` | 24, 14, 6, 0 u |
| `aiCashAtBombs` | 1, 1, 2, 2, never more than there are rivals |
| `aiCashAtFuseSeconds` | 11, 9, 7, 6 s |
| `aiBreakOffWhenSilencedChance` | 0, 0.5, 1, 1 |
| `aiSilencedPreyFocus` | 1, 1, 1.5, 2 |

Difficulty is the seat's AI level (`GameDataSO.AIDifficultyFor`), never the intensity; the generator fails if the
stinger reads `SelectedIntensity`, presses an input or stops using `GateDirection`.

**Not an offline race model.** Corona has no offline sim of the Manta's flight, so a compute search cannot train its
AI yet. The `charge-arcade` step of `Docs/AI_SYSTEM/AI_PLAN.md` is where a trained Manta genome would come from.

## AI (step 3), 2026-12-28

Plan step `charge-arcade`. A hand search of the AI numbers in `CoronaSettings.asset` (the ten ladders at their
Legendary entry and the three shared numbers `aiGateApproach`, `aiSkimLookahead`, `aiBandClearance`; `aiHumanFocus`
is never searched), flown in the real game headless (Amoebius, `Tools/Compute/evaluators/charge_ai_search.py`).
Nothing here was flown in Unity. The Manta is one of the nine vessels flagged for redesign
(`Docs/Reports/AI_TRAINING_BEYOND_TIME_2026-12-27.md`); Yash asked for this search knowing that.

**Found first: the stingers were never armed.** Corona's first match in the judge logged `no SpawnableCorona in the
scene; the AI stingers are not armed`. The cell lays the shells by calling `Spawn` on its config's environment
PREFAB (`Cell.SpawnEnvironment`), so no `SpawnableCorona` is ever instantiated and the controller's two scene lookups
find nothing. This is the game's own code path, not the judge's, so it very likely holds in Unity too (not checked
there): every AI Manta in Corona has been flying the platform's own steering, and no `ai*` number has ever been read.
A fix was written for the search (commit `cf0fca6901f`: `CoronaController` takes the cell config's
`EnvironmentPrefab` as the geometry and the cell's transform as the frame, `CoronaStinger.Arm` takes the frame) and
is REVERTED at this branch's tip, for the reason the result below gives. `StandoffController` looks its arena up the same way
and was not touched.

- **The match:** four Mantas, 2v2 (Jade against Ruby), every seat the mode's own AI at Legendary, 300 s or the game's
  own 15-point team target, on I1 to I4, three seeds a candidate (1, 2, 3).
- **The score:** points a seat a minute, pooled over a rung's seeds. Composite = mean of I1-I4 + half the worst rung.
  Petals taken a seat a minute are logged beside it.
- **What it measures:** both teams fly the same numbers, so the score is how much combat the AI produces, not who
  wins and not whether it is a better opponent for a person.
- **`shipped` below is the shipped numbers WITH the stingers armed** (the fix above). The game as it ships today flies
  them unarmed: that is the `platform-steering` row, flown from the base commit on the same seeds.

<!-- ai-step3-table:start -->
Search seeds 1, 2, 3; 69 matches flown (12 of them `platform-steering`). I1-I4 are points a seat a minute; petals are taken a seat a minute.

| Candidate | Seeds | Composite | Shipped, same seeds | I1 | I2 | I3 | I4 | Petals I1-I4 | Mean match s | Ended on target | Result |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| `shipped` | 1,2,3 | 0.06 | 0.06 | 0.05 | 0.02 | 0.12 | 0.02 | 0.00 / 0.00 / 0.00 / 0.00 | 300 | 0 of 12 | the bar: single seeds 0.06, 0.04, 0.05, swing 0.02 |
| `aiHuntRange=425` | 1 | 0.14 | 0.06 | 0.25 | 0.05 | 0.05 | 0.10 | 0.00 / 0.00 / 0.00 / 0.00 | 300 | 0 of 4 | every rung inside shipped's single-match range (0 to 0.25); flown no further |
| `platform-steering` | 1,2,3 | 5.04 | 0.06 | 3.02 | 3.37 | 3.53 | 4.20 | 0.69 / 0.65 / 0.53 / 0.00 | 99 | 12 of 12 | NOT a candidate: the game as it ships (the stingers unarmed), for scale |
| `aiCashAtBombs=1` | 1 | 0.04 | 0.06 | 0.00 | 0.05 | 0.10 | 0.00 | 0.00 / 0.00 / 0.00 / 0.00 | 300 | 0 of 4 | below shipped on its first seed; flown no further |
| `aiGateApproach=90` | 1 | 0.15 | 0.06 | 0.15 | 0.30 | 0.15 | 0.00 | 0.00 / 0.00 / 0.00 / 0.00 | 300 | 0 of 4 | one rung (I2) above shipped's single-match range, I4 at 0; flown no further |
| `aiSkimStandoff=3.5` | 1,2,3 | 0.12 | 0.06 | 0.03 | 0.20 | 0.05 | 0.13 | 0.00 / 0.00 / 0.00 / 0.00 | 300 | 0 of 12 | above shipped by more than the 0.02 swing, but loses I1 and I3: not a winner |

The one-rung screen (I2, seed 1, 300 s) of the other 21 candidates. Shipped's own three I2 matches scored 0.00, 0.00, 0.05; its single matches on any rung, 0 to 0.25:

| Candidate | I2 points a seat a minute | Points (four seats) | Petals a seat a minute | Match s | Result |
|---|---:|---:|---:|---:|---|
| `aiCashAtFuseSeconds=12` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
| `aiCashAtBombs=2` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
| `aiCashAtFuseSeconds=3` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
| `aiHuntRange=1700` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
| `aiLeadSeconds=0.225` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
| `aiLeadSeconds=0.9` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
| `aiGrazeOffset=2` | 0.10 | 2 | 0.00 | 300 | inside shipped's single-match range |
| `aiGrazeOffset=8` | 0.10 | 2 | 0.00 | 300 | inside shipped's single-match range |
| `aiRetargetSeconds=0.2` | 0.20 | 4 | 0.00 | 300 | inside shipped's single-match range |
| `aiRetargetSeconds=0.8` | 0.20 | 4 | 0.00 | 300 | inside shipped's single-match range |
| `aiBandClearance=12.5` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
| `aiBandClearance=50` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
| `aiSkimLookahead=120` | 0.10 | 2 | 0.00 | 300 | inside shipped's single-match range |
| `aiSkimLookahead=30` | 0.15 | 3 | 0.00 | 300 | inside shipped's single-match range |
| `aiGateApproach=22.5` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
| `aiSkimStandoff=14` | 0.05 | 1 | 0.00 | 300 | inside shipped's single-match range |
| `aiGateError=0.05` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
| `aiGateError=0.2` | 0.05 | 1 | 0.00 | 300 | inside shipped's single-match range |
| `aiSilencedPreyFocus=1` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
| `aiSilencedPreyFocus=4` | 0.05 | 1 | 0.00 | 300 | inside shipped's single-match range |
| `aiBreakOffWhenSilencedChance=0.5` | 0.00 | 0 | 0.00 | 300 | inside shipped's single-match range |
<!-- ai-step3-table:end -->

**Result: no winner, and the settings are not the lever.** Nothing was written to `CoronaSettings.asset`. No
candidate was flown on fresh seeds, because none came near what the game does today without the stingers.

How to read the tables:

- **`platform-steering` is the game as it ships** (the base commit, where the stingers never arm): composite 5.04,
  3.0 to 4.2 points a seat a minute on every rung, all 12 matches won on the 15-point target in about 100 s.
- **`shipped` is the shipped numbers with the stingers armed**: composite 0.06. Twelve points in twelve full 300 s
  matches, no petals, no match near the target. Arming the stingers cuts the combat the AI makes by about 80 times.
- **When the points land (armed):** scattered. No point before 35 s in any match, then one at a time up to 275 s.
  This is not Bullrush's opening-run pattern; the armed AI almost never completes arm, plant, cash.
- **The bar.** The tool's bar (the composite's seed-to-seed swing, 0.02) is two extra points in 80 seat-minutes, so it
  cannot rank anything here. This search used the range of shipped's own single matches instead: 0 to 0.25 points a
  seat a minute. Every match ran the full clock (about 7 minutes of machine time each), so after two candidates on
  all four rungs the other 23 were screened on I2 and seed 1 only, and one that left that range was flown further.
  The tables hold 69 matches; six more were started outside them (the first unarmed match, two armed checks, one of
  which ran out of memory, and three traces).
- **The sweeps:** each of the 13 numbers at half and double (`aiBreakOffWhenSilencedChance`, already 1, at 0.5 only; `aiCashAtBombs` at 1
  and 2, since 3 cannot be reached with two rivals). 23 of 25 candidates stayed inside shipped's range. Two left it on
  I2: `aiGateApproach=90` (0.30) and `aiSkimStandoff=3.5` (0.40). On all four rungs `aiGateApproach=90` scored
  0.15, 0.30, 0.15, 0.00 on seed 1; `aiSkimStandoff=3.5` over three seeds scored 0.12 against shipped's 0.06, with
  I1 and I3 below shipped and its I2 at 0.40, 0.15, 0.05 on the three seeds.
  Neither is within a factor of ten of `platform-steering`.
- **It is a mirror.** Both teams fly the same numbers, so the score is how much combat the AI makes, not whether it
  is a better opponent for a person. Nothing is near a ceiling on the armed side; the unarmed matches end on the
  target in 59 to 145 s, their first point by 15 s and 10 to 65% of their points inside the first 30 s.
- **Petals** are 0 for every armed candidate (too few blooms to take a whole petal); unarmed takes 0.5 to 0.7 a seat a
  minute on I1 to I3 and 0 on I4.

**What the lever is, from reading `CoronaStinger` and two traced I2 matches** (150 s each, bomb bay sampled every
0.25 s; the trace code was a scratch patch to the judge, not committed):

1. **The hunt has no leash and cannot close.** An AI Manta held a bomb of energy 89 to 99% of the time, so energy is
   not what is missing. With a bomb, `Goal` aims at the chosen rival's led position, wherever that is. Every AI Manta
   Soars at the same speed (the trace shows identical speeds, 163 to 174 u/s), so a rival flying away is never
   caught, and the rival is chasing someone too. The seats spent about 80% of the match more than 600 u from the
   heart (the outer shell is at 310 u at I2, the cell's membrane at 1,200 u) and reached 5,000 u. Plants were rare
   (11 over four seats in 150 s, 8 of them by one seat) and happened far from any omni crystal.
2. **A plant made out there cannot be cashed.** The fuse is 20 s; the heart is 12 to 30 s of flight away, through
   the gates. Sending the AI to cash at once (`aiCashAtBombs=1`, `aiCashAtFuseSeconds=12`) changed nothing. A fuse
   that runs out blooms small on a rival moving at 170 u/s and catches nobody.
3. **The skim line cannot be flown from outside a shell.** `SkimPoint` asks for shell radius + standoff + 1.5 u
   (318.5 u at I2, Legendary). `InBand` then treats any target nearer the inner shell than `aiBandClearance` (25 u)
   as cutting the shell and bends it to mid-band (367 u, 57 u off the shell; the skimmer reaches 10 u). So an AI
   with no energy orbits out of reach until a rival's hull pays it. `aiBandClearance` would have to drop below the
   standoff (8.5 u), and the sweep's half value was 12.5; one traced 150 s match at 8 scored 2 points.
4. **`aiCashAtBombs` 3 (Hard, Legendary) is never met in a 2v2**: two rivals, one bomb a target. Cashing there is
   by the fuse number only.
5. **Close goals against a wide turn.** The skim point is 60 u ahead and a gate is lined up from 45 u; the autopilot
   spent 15 to 50% of the match in its orbit break-off (flying away from a goal inside its own turning circle).

Why the platform's steering does well: it flies at the omni crystals in the heart, over and over, so all four
Mantas keep meeting where the cash-out is. The fixes that follow from this are in the stinger's code, not in its
numbers: keep the hunt inside the arena and wait for rivals at the gates and the heart (the design's own "plant at
the gates"), go for the crystal the moment a bomb is planted, and let the skim line pass the band test.

**Where the branch stands.** The arming fix is commit `cf0fca6901f`. The commit after the search REVERTS it, so
this branch's tip flies Corona exactly as bleeding-edge does (platform steering): merging the fix alone would trade
5.04 for 0.06. Re-apply it (revert the revert) together with a stinger that works. Whether to arm, and who reworks
the stinger, is Yash's and Shombith's call. Not checked: anything in Unity or against a person
(`Docs/UNITY_VERIFICATION_CHECKLIST.md` has the editor checks); `StandoffController` finds its arena the same way and
very likely has the same unarmed AI. No `loop.json` change was made. **Checked 2026-12-29: it does.** Grizzly, I2,
Legendary, seeds 1 and 2, 300 s: unarmed 2.16 and 2.79 points per seat per minute, both on the target; armed as
written (scratch build, not committed) 0.60 and 0.25, both timed out. Whether to arm it is Yash's decision.

## AI (step 3), 2026-12-29: the stinger reworked and armed

Plan step `charge-arcade`. The arming fix is back and the stinger is the one described under "AI: the stinger". Same
match and score as 2026-12-28 (headless Amoebius, Legendary, 2v2, 300 s or the 15-point target). Points and petals are
per seat per minute, pooled over a rung's seeds. The unarmed game is what ships today, flown on the same seeds.

| 12 matches a row | Composite | I1 | I2 | I3 | I4 | Petals I1-I4 | Ended on the target |
|---|---:|---:|---:|---:|---:|---|---|
| Seeds 1, 2, 3: stinger, armed | 7.47 | 5.18 | 5.10 | 4.89 | 4.92 | 0.66, 0.87, 0.56, 0.00 | 12 of 12, 47 to 88 s |
| Seeds 1, 2, 3: unarmed, flown again 2026-12-29 | 4.35 | 2.46 | 3.26 | 3.16 | 3.59 | 0.40, 0.85, 0.28, 0.00 | 12 of 12, 62 to 161 s |
| Seeds 1, 2, 3: unarmed (flown 2026-12-28) | 5.04 | 3.02 | 3.37 | 3.53 | 4.20 | 0.69, 0.65, 0.53, 0.00 | 12 of 12, 59 to 145 s |
| **Fresh seeds 101, 102, 103: stinger, armed** | **7.47** | 4.68 | 5.91 | 5.20 | 4.73 | 1.60, 0.57, 0.26, 0.00 | 12 of 12, 33 to 96 s |
| **Fresh seeds 101, 102, 103: unarmed** | **4.51** | 2.25 | 3.84 | 3.91 | 3.55 | 0.67, 0.92, 0.80, 0.00 | 12 of 12, 60 to 191 s |

- **Score: above the unarmed game on every rung, in both seed sets.** Single fresh seeds: armed 7.24, 7.28, 7.18;
  unarmed 4.47, 4.41, 4.78. Over the six unarmed seeds flown on 2026-12-29 the composite runs 4.25 to 4.78, a swing of
  about 0.5; the gap is about 3.
- **Petals: level, not clearly better.** Averaged over the four rungs the fresh rate is 0.61 armed against 0.60 unarmed:
  more on I1, fewer on I2 and I3. Over all six seeds of 2026-12-29 it is 0.57 against 0.49. The armed matches are
  shorter, so a whole match takes fewer: 61 petals over 24 matches against 87. Neither AI takes a petal on I4.
- **The combat runs through the match.** Team points added up every 5 s, seed 101 on I2: armed 0, 1, 1, 1, 2, 5, 7, 10,
  11, 13, 16, 17, 19; unarmed 0, 1, 2, 2, 4, 4, 4, 5, 6, 6, 8, 11, 13, 15, 15, 16, 17, 21.
- **Matches are shorter.** A Legendary mirror match now ends in about a minute, where the plan wants 3 to 5. The 15-point
  target is a rule and was left alone.
- These are mirror matches: the score is how much combat the AI makes, not whether it is a better opponent for a person.
- The Manta is still one of the nine vessels flagged for redesign.

**Level order: it does not fully hold.** Seeds 1 and 2, points per seat per minute:

| Level | I2 | I4 | Mean | Matches ended on the target |
|---|---:|---:|---:|---|
| Easy | 2.66 | 1.76 | 2.21 | 4 of 4, 77 to 282 s |
| Medium | 4.68 | 4.82 | 4.75 | 4 of 4, 41 to 56 s |
| Hard | 4.54 | 5.85 | 5.19 | 4 of 4, 47 to 71 s |
| Legendary | 5.25 | 5.07 | 5.16 | 4 of 4, 47 to 63 s |
| Easy, unarmed (today's game) | 1.38 | 0.80 | 1.09 | 2 of 4, two ran to 300 s |

Hard and Legendary are level, and Medium is close behind; only Easy is clearly apart. Four matches a level cannot
separate them, and in a mirror match a sharper attacker also meets a sharper rival, so this score may not be able to.
Matches between two different levels would answer it; none were flown, and no number was tuned to force the order. The
armed Easy makes more combat than today's Easy. Medium and Hard were not flown unarmed.

**Found, not changed:** this doc, the generator's comment and the cell's description say the arena has no fauna. The
Charge standard's wildlife (`ChargeWildlife.asset`, which lists this mode) does put creatures in the heart, and the
Mantas plant bombs on them. The text is out of date.

Nothing has been opened in Unity.

## Known limits, to confirm in the editor

- **The platform autopilot's own obstacle handling** decides whether an AI hull grazes a tile on its way through a
  gate; the stinger only chooses the line. Watch the AI's prism-impact detonations at I3 and I4.
- **Planting needs speed parity.** An AI chasing a Soaring human from behind can graze without planting. That is the
  Manta's rule, not the mode's.
- **Blooms erode the shells.** Measure whether I1's single shell is still a shell after a full match.
- **15 blooms is a first cut.** The plan wants 3-5 minutes; time a 2v2 at I2.

## Files

| Role | File |
|---|---|
| Arena | `Controller/Environment/MiniGameObjects/SpawnableCorona.cs`, `_Prefabs/Spawnables/SpawnableCorona{1-4}.prefab` |
| Mirror | `Tools/Build/corona_budget.py` |
| Controller / AI / settings / rule / monitor | `Controller/Arcade/Corona/*.cs`, `TurnMonitors/CoronaBloomTurnMonitor.cs` |
| Assets | `_SO_Assets/Games/ArcadeGameCorona.asset`, `CoronaSettings.asset`, `Scoring Rules/CoronaScoringRule.asset`, `Cell Configs/Corona Cell/`, `Game Toasts/GameToastConfig_Corona.asset`, `Mode Previews/ModePreview_Corona.asset` |
| Generator | `Tools/Build/author_corona_assets.py` |
