# Jackstraw (`GameModes.Jackstraw = 85`)

The Thresher's **CHARGE** game: a brawl in a 0G heap of pick-up sticks. Shombith asked for a charge game for the
Thresher on 2026-11-09 and picked this one from three drawn ideas (the others were Hammer Throw, reefs you sling
between, and Keepbreaker, team keeps in each team's colour).

A heap of straight sticks floats in the middle of a standard cell, every stick pointing a different way, with no table
and no up. Each stick is 120 u long, about a chain long (the Thresher's chain runs 22 to 140 u), so a swinging ball is
always about to clip one. A **strike**, the ball or any chain link reaching a rival hull, is one point. The first
**domain** to the target wins, golf-timed.

| | |
|---|---|
| Scene | `Assets/_Scenes/Multiplayer Scenes/MinigameJackstraw.unity` (cloned from `MinigameSerpentGulag.unity`) |
| Controller | `JackstrawController : MultiplayerDomainGamesController` |
| AI | `JackstrawHunter`, a server driver that only steers (below) |
| Metric | `ScoringMetric.CombatPoints` (8), reused. The genre badge reads Charge through `ModeGenre`'s metric fallback |
| Rule | `JackstrawScoringRuleSO`: `strikePoints` **1**, every other hit class **0**; every result line an authored template |
| Turn monitor | `JackstrawStrikeTurnMonitor : CombatPointTurnMonitorBase` |
| Target | `EndConditionOverridesSO.jackstrawStrikeTargetByIntensity` **3 / 9 / 12 / 15** (2026-12-01; the scalar `jackstrawStrikeTarget` 3 is Shombith's, 2026-11-09, and still I1's; nobody has played any of them) |
| Comeback | rate **1.5**: a quarter of I1's target behind (0.75 strikes) buys 1.125 element levels. Charge on the Thresher lowers the ball's smash speed (x1 to x0.6), and Charge 5 is the Magnet |
| Arena | four `Jackstraw Cell Config`s (IntensityWise) in the standard 1,200 u cell (`CapsuleMembrane`, the Boneyard's) |
| Environment | `SpawnableJackstraw`, one prefab per rung, baked (`Assets/Resources/PrismLayouts/SpawnableJackstraw_*.bytes`) |
| Census | `Tools/Build/jackstraw_budget.py`, an exact mirror of the C# |
| Judge | `Tools/Build/thresher_arcade_lab` (`run.py jackstraw`): two hunters on the shipped chain solver, strikes a minute |
| Objective arrow | `BendsObjectiveProvider`: the nearest rival pilot |
| Toasts | 86 (a strike, new: `StrikeHitsLanded` rose), 128-130 (shared race beats via `DomainRaceToasts`), 160 (the hint, new), 30 (comeback) |
| Generator | `Tools/Build/author_jackstraw_assets.py` (`--check`) |
| Card art | `Assets/_Graphics/ARCADE/CardBackgrounds/Jackstraw.png` (`/cardart`, RUN tier: the shipped generator at intensity 2) |

## The loop, in the Thresher's own terms

1. **Find a rival.** The arrow points at the nearest one. Pilots spawn on a ring just outside the heap, so the
   fight is in the sticks within seconds.
2. **Strike them.** The ball and all 24 chain links strike any enemy hull within `vesselHitRadius` at any speed,
   in Mass Mode too (`ThresherExecutor.HitVesselsAlong`). A strike steals 1 petal per element (fixed: `vesselHitPetals`; Charge lowers the smash speed instead),
   counts as a Strike-class combat hit through `CombatHitDrain.TryAdmit` (one per victim per second) and **silences**
   the victim for 1 s per petal, up to 8 s (`Docs/ElementalAbilitySystem/SILENCE.md`). No knockback, slow or stun:
   PvP is petals only.
3. **The sticks are cover and a price.** Every stick prism is neutral (`Domains.Blue`), so every ball breaks it, and
   below smash speed the ball keeps only `crushKeep` of its speed per kill (THRESHER.md §2). A clean line to a rival
   is the hot one; a swing through the heap arrives slow. The heap thins as the match goes on.
4. **Refuel in the clearings.** A silenced pilot cannot hurt anything, so it runs for the crystals, which float only
   in the heap's clearings, out of the sticks' cover.
5. **The tell is the ball.** At smash speed it turns red (THRESHER.md §2); a red ball coming through the sticks is
   the thing to dodge.

Nothing about the Thresher changes (the LOCKED vessel rule): the mode's levers are the heap, the crystals and the AI.

## The intensity ladder

| | Name | Heap | Sticks | Jacks | Clearings | Red tips | Ironwood | Prisms | Shielded | Danger | Spawn ring |
|---|---|---:|---:|---:|---|---|---|---:|---:|---:|---:|
| I1 | Loose Sticks | r 360 | 34 | 0 | centre r 120 | none | none | 408 | 0 | 0 | 450 |
| I2 | Woodpile | r 470 | 78 | 6 | centre r 100 + 4 at 280 (r 70) | 1 stick in 8 | 1 in 10 | 1,122 | 38 | 20 | 560 |
| I3 | Bramble | r 570 | 140 | 14 | centre r 90 + 6 at 330 (r 65) | 1 in 5 | 1 in 6 | 2,114 | 110 | 56 | 660 |
| I4 | Thicket | r 680 | 230 | 26 | centre r 80 + 8 at 400 (r 60) | 1 in 3 | 1 in 4 | 3,566 | 258 | 154 | 770 |

Each step adds at least 69 % more cover (the generator fails under 25 %). Volumes: 36,536 / 104,312 / 198,261 /
335,961. Every stick and jack finds room on every rung.

- **A stick** is 12 flush prisms, 3 x 3 x 10 u. **Red tips**: its two end prisms are danger. **Ironwood**: its middle
  four prisms are shielded, two hits to cut.
- **A jack** is three sticks crossed at right angles round a shielded 9 u knot cube: six arms of 5 prisms leave the
  cube's faces, so no two arms share volume.
- **Clearings** are balls no stick enters: one at the centre and a ring on a Fibonacci shell (no up). The omni
  crystal spawns inside the centre one (`noNucleusSpawnRadius` 50); the controller floats 3 elemental crystals in
  each (`crystalsPerClearing`), which grow back 8 s after they are taken.

**Flush, never interpenetrating**: sticks keep 7.5 u between their axes, prisms are laid a hair under their length.
The clip audit measures **0 clipping pairs** on all four prefabs.

**The mirror.** Every draw in `SpawnableJackstraw` is `Hash01` of an integer key, every per-unit count is a const,
and the only count-affecting rejections are deterministic geometry (a stick that enters a clearing or comes within
the gap of another re-draws, up to 8 times). So `jackstraw_budget.py` reproduces it exactly: the clip audit ran the
shipped C# and got 408 / 1,122 / 2,114 / 3,566 prisms and the same volumes, at every intensity (the layout reads no
intensity, so it bakes). The generator also asserts no accepted piece sits within 0.001 u of a rejection boundary,
so float32 in the C# and float64 in Python cannot pick different heaps. It greps the C# for every constant it mirrors.

## Fun pass, on paper (PLAYBOOK step 1; 2026-12-01)

The Thresher's Charge ability is the **Wrecking Ball** (the ball and chain strike rival hulls; Charge lowers the speed
at which the ball turns red, x1 to x0.6) and, at Charge 5, the **Magnet** (the free ball is drawn to the nearest enemy
hull within 150 u at 220 u/s2). Scored 0-10 on the six dimensions of `Docs/AI_SYSTEM/TIME_GAME_FUN_SCORES.md`. Nobody
has played it.

| | Verb | Flow | Ladder | Feedback | Rivals | Fairness | Fun | Floor |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Before this pass | 7 | 6 | 3 | 6 | 2 | 2 | 4.3 | 2 Rivals, Fairness: hunters lock into a chase; I2 and up end in seconds |
| Now | 7 | 6 | 4 | 6 | 4 | 3 | 5.0 | 3 Fairness: the Magnet at I2 and up, below |

What the lab measured (`run.py jackstraw`: two hunters, 110 u/s, the shipped chain solver and Magnet, no sticks, a
4 s silence after a strike, 6 seeds x 240 s; strikes a minute for one pilot):

| Hunter | Rival | Easy | Medium | Hard | Legendary |
|---|---|---:|---:|---:|---:|
| as first built, no Magnet (I1) | the same hunter | 7.5 | 13 | 45 | 48 |
| with the run-out, no Magnet (I1) | the same hunter | 0.8 | 0.9-1.4 | 10-18 | 24-33 |
| with the run-out, Magnet (I2 and up) | the same hunter | 22-24 | 26-27 | 15-37 | 19-39 |
| as first built, Magnet | a pilot who only flies laps | 56 | 56 | 56 | 56 |
| with the run-out, Magnet | a pilot who only flies laps | 0 | 0 | 30 | 55 |

1. **Rivals, raised: the run-out.** Two pure-pursuit hunters turn into each other and lock into a chase, each chain
   across the other's hull: a strike every 4 to 8 s at Easy and Medium, one a second at Hard and Legendary (the 1 s
   hit cooldown is the cap). Riposte's first duelist did the same in this heap (RIPOSTE.md: 10-63 s matches, the loser
   on 2 strikes). The hunter now runs out after each pass, so a fight is passes. At I1 two Medium hunters strike about
   once a minute each; in a 2v2 that is a domain's 3 strikes in about 90 s.
2. **Ladder and Fairness, the floor that is NOT fixed: the Magnet.** The standard element ladder starts every hull at
   Charge 5 from I2. The Magnet then draws each ball onto any rival inside 150 u, and the lab has every level trading
   a strike every 2 to 3 s; as first built, a hunter with the Magnet struck a pilot who was only flying laps 56 times
   a minute at every level. Three strikes would be a match of a few seconds, so the target now climbs: **3 / 9 / 12 /
   15**. That makes the rungs last longer; it does not change what they are. Things to judge in play:
   - whether a homing ball at I2 is the Jackstraw the team wants. The dials are the vessel's
     (`ThresherConfig.asset` `magnetRange` 150, `magnetAcceleration` 220) and Garrett's to change, not the mode's;
   - the snowball: a strike steals a Charge petal, and the Magnet relocks below Charge 4, so the pilot struck twice
     first loses the Magnet while the other keeps it;
   - the cliff between Medium (0 strikes a minute on a pilot who only laps) and Hard (30).
3. **The sticks are thinner cover than this doc says.** A ball's reach on a stick prism is about 8.5 u, and the heap
   holds 408 to 3,566 prisms in a ball 360 to 680 u across: a ball flies about 1,600 to 2,100 u between stick hits.
   "A swing through the heap arrives slow" is rarely true; the chain (24 links, up to 140 u) meets far more sticks
   than the ball. The heap was left as it is.

**The targets are guesses with a reason.** I1: 3, where the lab agrees with Shombith's number for a 2v2. I2-I4: 9 / 12
/ 15 is a hedge. If the lab is right about the Magnet they still end inside a minute and should rise (the End Game
Conditions window has the per-intensity row); if strikes are rarer in the real heap than in the lab, they are already
long, and a strike race has no clock.

## AI: the hunter

`JackstrawHunter` steers every AI Thresher with `AIPilot.SetExternalTargetProvider` and presses nothing. A Thresher
scores by being in the right place, and the hull's own autopilot sling (`ThresherSlingAIPolicySO`, on the prefab)
still plants on any corner past about 70 degrees and swings round the stopped ball. With a rival beside that ball, the
swing is a plant-scythe: the chain sweeps a disc a chain wide.

1. **Pick a rival**: the cheapest by distance and bearing, cheaper if human (`aiHumanFocus` 2) or silenced
   (`aiSilencedPreyFocus`).
2. **Run through them**: aim at their led position, off by the rung's miss radius, and 60 u past them
   (`aiOvershoot`), so the hull passes and the trailing ball crosses them instead of braking short.
3. **Run out** (2026-12-01): once the rival is behind the nose inside 120 u (`aiPassRange`), or the charge has run
   6 s, fly straight on for the rung's `aiRunOutDistance` (kept inside 700 u of the heap's centre) before turning
   in again.
4. **Refuel when silenced**: on each silence, roll the rung's chance to break off to the nearest live crystal.

Difficulty is the seat's AI level (`AIDifficultyFor`), never the intensity; the generator fails if the hunter reads
`SelectedIntensity` or presses an input.

| Ladder (Easy, Medium, Hard, Legendary) | Values |
|---|---|
| `aiRetargetSeconds` | 1.2, 0.9, 0.6, 0.4 |
| `aiHuntRange` | 600, 800, 1000, 1400 |
| `aiLeadSeconds` | 0, 0.15, 0.3, 2 (Legendary trained 2026-12-28, was 0.45; see "AI (step 3)") |
| `aiMissRadius` | 45, 30, 15, 5 |
| `aiRefuelWhenSilencedChance` | 0, 0.5, 1, 1 |
| `aiSilencedPreyFocus` | 1, 1, 1.5, 2 |
| `aiRunOutDistance` | 420, 340, 260, 200 |

No offline race model exists for this mode, so `/compute-scout` cannot teach it by self-play yet. Per the AI plan
(`Docs/AI_SYSTEM/AI_PLAN.md`), this is the Thresher's Charge arcade game, where its charge genome would train
(`charge-arcade`); nothing has been trained here.

## AI (step 3), 2026-12-27/28: the judge, the search, and one confirmed change: Legendary `aiLeadSeconds` 0.45 -> 2

**Result (2026-12-28).** The day-long search (300 s matches, Legendary, I1-I4, three seeds a candidate, one process at a
time) found one lever: the lead time. Written: **`aiLeadSeconds` Legendary 0.45 -> 2**, through
`Tools/Build/author_jackstraw_assets.py` (its `--check` passes, 47 files match) and the matching initializer in
`JackstrawSettingsSO.cs`. Nothing else changed; Easy, Medium and Hard are as shipped and were not scored. No Thresher
file is touched.

- Shipped on seeds 1-3: composite 0.876 / 0.666 / 0.700, mean 0.747, swing 0.210 (the bar: above 0.957, no rung lost).
- The one-gene sweep (27 values): only `aiLeadSeconds` 1.2 cleared the bar (3.249). `aiRunOutDistance` 420 reached
  1.077 on one short I1 match and was below shipped on seed 3; every other value was dropped on seed 1 or ended
  below the bar. `aiLeadSeconds` 0.8 scored 0.683 on seed 1 and 1.2 scored 3.596: the gain starts between them.
- The walk from 1.2: `aiLeadSeconds` 1.6 = 3.093, 2.0 = 3.733; 1.2 with `aiRunOutDistance` 300 = 2.421; 1.2 with
  `aiRunOutArrive` 120 = 2.588 on two seeds (its third was not flown). The combinations add nothing.
- **The confirm, fresh seeds 101-103, shipped flown on the same seeds:**

Legendary, 300 s matches (or to the target), one match a rung, strikes a seat a minute; petals = petals taken a seat a minute, mean of the rungs.

| Candidate | Seed | I1 | I2 | I3 | I4 | mean | composite | petals | ended | note |
|---|---|---|---|---|---|---|---|---|---|---|
| shipped | 101 | 0.61 | 0.50 | 0.55 | 0.45 | 0.53 | 0.752 | 0.30 | 1 of 4 |  |
| shipped | 102 | 1.19 | 0.35 | 0.99 | 0.55 | 0.77 | 0.945 | 0.42 | 2 of 4 |  |
| shipped | 103 | 0.27 | 0.50 | 0.35 | 0.20 | 0.33 | 0.429 | 0.16 | 1 of 4 |  |
| **shipped, 3 seeds** | | | | | | 0.54 | **0.709** | | | swing 0.516 |
| aiLeadSeconds 1.2 | 101 | 4.71 | 0.90 | 0.90 | 1.61 | 2.03 | 2.479 | 0.61 | 4 of 4 |  |
| aiLeadSeconds 1.2 | 102 | 0.45 | 0.45 | 3.58 | 2.05 | 1.63 | 1.854 | 1.27 | 3 of 4 |  |
| aiLeadSeconds 1.2 | 103 | 1.67 | 3.24 | 0.95 | 1.64 | 1.87 | 2.348 | 1.20 | 3 of 4 |  |
| **aiLeadSeconds 1.2, 3 seeds** | | | | | | 1.84 | **2.227** | | | swing 0.625 |
| aiLeadSeconds 2.0 | 101 | 1.72 | 5.83 | 3.62 | 2.33 | 3.38 | 4.236 | 2.02 | 4 of 4 |  |
| aiLeadSeconds 2.0 | 102 | 3.08 | 9.04 | 4.74 | 1.05 | 4.48 | 5.003 | 2.55 | 3 of 4 |  |
| aiLeadSeconds 2.0 | 103 | 1.55 | 2.83 | 1.64 | 4.55 | 2.64 | 3.420 | 1.37 | 4 of 4 |  |
| **aiLeadSeconds 2.0, 3 seeds** | | | | | | 3.50 | **4.220** | | | swing 1.583 |

  Rung means, strikes a seat a minute (I1 / I2 / I3 / I4): shipped 0.69 / 0.45 / 0.63 / 0.40; lead 1.2
  2.28 / 1.53 / 1.81 / 1.77; lead 2.0 2.12 / 5.90 / 3.33 / 2.64. Lead 2.0 is above shipped on every rung on every
  confirm seed; lead 1.2 loses I1 on seed 102 only. 2.0 beat 1.2 by more than either's swing, so 2.0 is written.
- With the longer lead most matches reach the game's target (11 of 12 on the confirm; shipped 4 of 12), and petals
  taken a seat a minute rise from about 0.3 to 1.4-2.6.

**Open, for Yash:** (1) 2.0 is the edge of what was flown, so the best lead may be longer still; (2) the ladder now
jumps from Hard 0.3 to Legendary 2, and whether Easy-Hard want the same lever was not tested; (3) a Legendary hunter
now lands about five times the strikes, which no person has felt yet; (4) promotion (`elemental_loop.py set`,
`loop.json`) is not done and is Yash's.

**History (2026-12-27, before the 300 s search):**

Elemental loop step 3 for the Thresher's Charge (AI plan step `charge-arcade`), in Yash's session
(`claude/ai-train-jackstraw-1227`). Mode settings only: no Thresher file is read or changed, and
`JackstrawSettings.asset` is unchanged. **The shipped baseline was scored on three seeds and one candidate flown; it did not confirm, so nothing was written.**

**The judge.** Amoebius headless, the race judge's strike-duel combat path (`RaceJudge` takes `"mode": "Jackstraw"`),
four Thresher AIs 2v2 (Jade against Ruby), every seat the mode's own hunter at one AI level, card start levels.
`Tools/Compute/evaluators/jackstraw_judge.py` runs a level x rung table (strikes a seat a minute, petals taken a seat a
minute); `jackstraw_search.py` scores one set of hunter genes on I1-I4 at once (mean strikes a seat a minute plus half
the worst rung) with the `ai*` fields overridden in memory, growing from the shipped level's own numbers (`--sweep`
writes the one-gene sweep list, `--walk N` a seeded walk round the best). Both are close copies of the Sentry pair.

**What was flown (2 matches started, 0 scored), shipped ladder, Legendary, I2, seed 1, 120 s limit:**

| Run | Wall | Result |
|---|---|---|
| 1 | 480 s | the judge's timeout (240 s + 2 x limit, copied from Sentry) fired while the player was still loading the menu |
| 2 (timeout raised to 900 s + 3 x limit) | 963 s | `scene-not-ready`. The menu was reached at 890 s wall (300 s sim, the judge's cap, not the fixed 5 s); `MinigameJackstraw` then loaded in 51 s, but the seats were never ready. The log holds 13 `OutOfMemoryException`s (textures that could not be decoded, and two thrown from a `Dictionary` constructor) |

One headless player held 10.1-11 GB of this machine's 15 GB (4 cores), one at a time (`--workers 1`). Those two
runs were blocked by the machine's memory, not the mode.

**The shipped baseline (Legendary, seed 1, 120 s matches, one match a rung; flown later the same day).** With
`DOTNET_GCHeapHardLimitPercent=5A DOTNET_GCConserveMemory=7 DOTNET_gcConcurrent=0` exported (found by the Bullrush
session), the player reaches the menu and the judge's Jackstraw path seats four Threshers and reads their strikes:
four matches in 1,018 s wall, about 255 s each, one player at a time.

| Rung | Strikes by seat (Jade, Ruby, Jade, Ruby) | Strikes a seat a minute | Petals taken a seat a minute | Ended at the target |
|---|---|---|---|---|
| I1 | 0, 1, 2, 0 | 0.37 | 0.00 | no |
| I2 | 1, 2, 0, 1 | 0.50 | 0.25 | no |
| I3 | 2, 1, 0, 0 | 0.37 | 0.12 | no |
| I4 | 3, 2, 0, 1 | 0.75 | 0.50 | no |

Mean 0.50, composite (mean + half the worst rung) 0.687. A match is 3 to 6 strikes in all, so one strike moves a rung
by 0.125: one seed cannot rank candidates, and a search needs several seeds or longer matches. No match reached its
target in 120 s (the I2 target is 9).

**Seed 2 and the first candidate (same day, 120 s, one match a rung), strikes a seat a minute:**

| Genes | Seed | I1 | I2 | I3 | I4 | mean | composite | petals a seat a minute |
|---|---|---|---|---|---|---|---|---|
| shipped Legendary | 1 | 0.37 | 0.50 | 0.37 | 0.75 | 0.50 | 0.687 | 0.22 |
| shipped Legendary | 2 | 0.50 | 0.50 | 0.62 | 0.62 | 0.56 | 0.812 | 0.28 |
| `aiRunOutDistance` 80 (was 200) | 1 | 0.84 | 0.875 | 0.75 | 1.50 | 0.99 | 1.366 | 0.59 |

The shipped composite swung 0.125 between the two seeds; the shorter run-out is 0.55-0.68 above both, on every rung.
Candidates flown: 1.

**The confirm on a fresh seed (3) did not hold, so nothing is written:**

| Genes | Seed | I1 | I2 | I3 | I4 | mean | composite |
|---|---|---|---|---|---|---|---|
| `aiRunOutDistance` 80 | 3 | 0.12 | 0.75 | 0.50 | 0.62 | 0.50 | 0.562 |
| shipped Legendary (negative control) | 3 | 0.25 | 0.75 | 0.25 | 0.87 | 0.53 | 0.656 |

On seed 3 the candidate is below the shipped ladder, so its seed-1 lead was the luck of one seed. Over its two seeds it
means 0.74 against the shipped 0.53 over three, with a rung moving by as much as 0.72 between seeds: one 120 s match a
rung (2 to 8 strikes in all) cannot tell them apart. A real search here needs longer matches (300 s or to the target)
and three or more seeds a candidate. 20 matches were scored in all (12 shipped, 8 the candidate).

**The long search (started 2026-12-27 on Yash's go-ahead; `jackstraw_campaign.py`, table rewritten after every
unit).** 300 s matches, seeds 1-3; the shipped level first (its seed swing is the bar), then the one-gene sweep; a
candidate below shipped on seed 1 is dropped. A winner must then confirm on seeds 101-103 against shipped.

<!-- jackstraw-campaign:begin -->
Legendary, 300 s matches (or to the target), one match a rung, strikes a seat a minute; petals = petals taken a seat a minute, mean of the rungs.

| Candidate | Seed | I1 | I2 | I3 | I4 | mean | composite | petals | ended | note |
|---|---|---|---|---|---|---|---|---|---|---|
| shipped | 1 | 1.46 | 0.35 | 0.55 | 0.45 | 0.70 | 0.876 | 0.28 | 1 of 4 |  |
| shipped | 2 | 0.51 | 0.40 | 0.35 | 0.70 | 0.49 | 0.666 | 0.29 | 1 of 4 |  |
| shipped | 3 | 0.50 | 0.40 | 0.60 | 0.50 | 0.50 | 0.700 | 0.31 | 1 of 4 |  |
| **shipped, 3 seeds** | | | | | | 0.56 | **0.747** | | | swing 0.210 |
| aiRunOutDistance 80 | 1 | 0.20 | 0.89 | 0.35 | 1.20 | 0.66 | 0.761 | 0.51 | 1 of 4 | dropped: below shipped on this seed |
| aiRunOutDistance 120 | 1 | 0.80 | 0.65 | 0.35 | 0.85 | 0.66 | 0.838 | 0.40 | 1 of 4 | dropped: below shipped on this seed |
| aiRunOutDistance 300 | 1 | 0.97 | 0.50 | 0.83 | 0.65 | 0.74 | 0.988 | 0.41 | 2 of 4 |  |
| aiRunOutDistance 300 | 2 | 0.65 | 0.75 | 0.45 | 0.50 | 0.59 | 0.812 | 0.34 | 1 of 4 |  |
| aiRunOutDistance 300 | 3 | 0.85 | 0.85 | 0.40 | 0.50 | 0.65 | 0.852 | 0.36 | 2 of 4 |  |
| **aiRunOutDistance 300, 3 seeds** | | | | | | 0.66 | **0.884** | | | swing 0.176 |
| aiRunOutDistance 420 | 1 | 0.53 | 0.58 | 0.90 | 0.55 | 0.64 | 0.908 | 0.37 | 2 of 4 |  |
| aiRunOutDistance 420 | 2 | 3.66 | 0.98 | 0.50 | 0.60 | 1.44 | 1.685 | 0.43 | 2 of 4 |  |
| aiRunOutDistance 420 | 3 | 0.32 | 0.45 | 0.75 | 0.40 | 0.48 | 0.639 | 0.31 | 1 of 4 |  |
| **aiRunOutDistance 420, 3 seeds** | | | | | | 0.85 | **1.077** | | | swing 1.046 |
| aiMissRadius 0 | 1 | 0.23 | 0.55 | 0.35 | 0.35 | 0.37 | 0.484 | 0.23 | 1 of 4 | dropped: below shipped on this seed |
| aiMissRadius 15 | 1 | 0.31 | 0.40 | 0.40 | 0.65 | 0.44 | 0.598 | 0.24 | 1 of 4 | dropped: below shipped on this seed |
| aiMissRadius 30 | 1 | 0.35 | 0.15 | 0.40 | 0.35 | 0.31 | 0.387 | 0.21 | 1 of 4 | dropped: below shipped on this seed |
| aiLeadSeconds 0 | 1 | 1.12 | 0.30 | 0.55 | 0.60 | 0.64 | 0.791 | 0.31 | 1 of 4 | dropped: below shipped on this seed |
| aiLeadSeconds 0.2 | 1 | 0.26 | 0.55 | 0.55 | 0.40 | 0.44 | 0.567 | 0.25 | 1 of 4 | dropped: below shipped on this seed |
| aiLeadSeconds 0.8 | 1 | 0.73 | 0.25 | 0.70 | 0.55 | 0.56 | 0.683 | 0.33 | 1 of 4 | dropped: below shipped on this seed |
| aiLeadSeconds 1.2 | 1 | 5.37 | 1.79 | 1.36 | 3.16 | 2.92 | 3.596 | 0.93 | 4 of 4 |  |
| aiLeadSeconds 1.2 | 2 | 0.61 | 10.07 | 1.83 | 0.90 | 3.35 | 3.659 | 3.09 | 3 of 4 |  |
| aiLeadSeconds 1.2 | 3 | 0.89 | 2.34 | 2.33 | 2.62 | 2.04 | 2.491 | 1.43 | 4 of 4 |  |
| **aiLeadSeconds 1.2, 3 seeds** | | | | | | 2.77 | **3.249** | | | swing 1.168 |
| aiOvershoot 0 | 1 | 0.10 | 0.40 | 0.40 | 0.75 | 0.41 | 0.462 | 0.30 | 0 of 4 | dropped: below shipped on this seed |
| aiOvershoot 30 | 1 | 0.26 | 0.50 | 0.50 | 0.40 | 0.42 | 0.548 | 0.28 | 1 of 4 | dropped: below shipped on this seed |
| aiOvershoot 120 | 1 | 0.48 | 0.55 | 0.10 | 0.65 | 0.45 | 0.495 | 0.30 | 1 of 4 | dropped: below shipped on this seed |
| aiPassRange 70 | 1 | 0.45 | 0.35 | 0.60 | 0.40 | 0.45 | 0.624 | 0.26 | 1 of 4 | dropped: below shipped on this seed |
| aiPassRange 200 | 1 | 0.53 | 0.60 | 0.55 | 0.50 | 0.54 | 0.794 | 0.36 | 1 of 4 | dropped: below shipped on this seed |
| aiRetargetSeconds 0.2 | 1 | 0.31 | 0.20 | 0.20 | 0.30 | 0.25 | 0.353 | 0.14 | 1 of 4 | dropped: below shipped on this seed |
| aiRetargetSeconds 0.8 | 1 | 1.03 | 0.65 | 0.55 | 0.60 | 0.71 | 0.982 | 0.35 | 1 of 4 |  |
| aiRetargetSeconds 0.8 | 2 | 0.70 | 0.50 | 0.35 | 0.35 | 0.47 | 0.650 | 0.26 | 1 of 4 |  |
| aiRetargetSeconds 0.8 | 3 | 0.48 | 0.62 | 0.50 | 0.40 | 0.50 | 0.700 | 0.27 | 2 of 4 |  |
| **aiRetargetSeconds 0.8, 3 seeds** | | | | | | 0.56 | **0.777** | | | swing 0.332 |
| aiChargeSeconds 3 | 1 | 0.20 | 0.25 | 0.70 | 0.35 | 0.38 | 0.475 | 0.26 | 0 of 4 | dropped: below shipped on this seed |
| aiChargeSeconds 10 | 1 | 0.49 | 0.51 | 0.30 | 0.80 | 0.53 | 0.677 | 0.30 | 2 of 4 | dropped: below shipped on this seed |
| aiRefuelWhenSilencedChance 0 | 1 | 0.62 | 0.55 | 0.40 | 0.30 | 0.47 | 0.617 | 0.24 | 1 of 4 | dropped: below shipped on this seed |
| aiRefuelWhenSilencedChance 0.5 | 1 | 0.52 | 0.74 | 0.50 | 0.35 | 0.53 | 0.703 | 0.29 | 2 of 4 | dropped: below shipped on this seed |
| aiSilencedPreyFocus 1 | 1 | 0.69 | 0.35 | 0.60 | 0.50 | 0.53 | 0.709 | 0.26 | 1 of 4 | dropped: below shipped on this seed |
| aiSilencedPreyFocus 4 | 1 | 0.26 | 0.25 | 0.45 | 0.50 | 0.36 | 0.490 | 0.34 | 1 of 4 | dropped: below shipped on this seed |
| aiHuntRange 600 | 1 | 0.31 | 0.40 | 0.40 | 0.50 | 0.40 | 0.557 | 0.28 | 1 of 4 | dropped: below shipped on this seed |
| aiHuntRange 2000 | 1 | 0.39 | 0.40 | 0.60 | 0.40 | 0.45 | 0.641 | 0.28 | 1 of 4 | dropped: below shipped on this seed |
| aiRunOutSeconds 3 | 1 | 0.81 | 0.60 | 1.03 | 0.50 | 0.74 | 0.986 | 0.41 | 2 of 4 |  |
| aiRunOutSeconds 3 | 2 | 0.41 | 0.70 | 0.30 | 0.50 | 0.48 | 0.628 | 0.30 | 1 of 4 |  |
| aiRunOutSeconds 3 | 3 | 0.20 | 0.50 | 0.65 | 0.55 | 0.48 | 0.578 | 0.34 | 1 of 4 |  |
| **aiRunOutSeconds 3, 3 seeds** | | | | | | 0.56 | **0.731** | | | swing 0.408 |
| aiRunOutArrive 120 | 1 | 1.04 | 0.81 | 0.75 | 0.60 | 0.80 | 1.100 | 0.41 | 2 of 4 |  |
| aiRunOutArrive 120 | 2 | 0.43 | 0.73 | 0.35 | 0.60 | 0.53 | 0.705 | 0.32 | 2 of 4 |  |
| aiRunOutArrive 120 | 3 | 0.44 | 0.76 | 0.25 | 0.65 | 0.52 | 0.649 | 0.32 | 2 of 4 |  |
| **aiRunOutArrive 120, 3 seeds** | | | | | | 0.62 | **0.818** | | | swing 0.451 |
| walk: aiLeadSeconds 1.6 | 1 | 0.86 | 2.21 | 4.42 | 3.29 | 2.69 | 3.122 | 2.38 | 4 of 4 |  |
| walk: aiLeadSeconds 1.6 | 2 | 0.71 | 1.57 | 1.95 | 2.50 | 1.68 | 2.036 | 1.25 | 4 of 4 |  |
| walk: aiLeadSeconds 1.6 | 3 | 1.69 | 6.96 | 2.71 | 1.74 | 3.28 | 4.120 | 2.40 | 4 of 4 |  |
| **walk: aiLeadSeconds 1.6, 3 seeds** | | | | | | 2.55 | **3.093** | | | swing 2.084 |
| walk: aiLeadSeconds 2.0 | 1 | 1.03 | 2.69 | 4.63 | 1.56 | 2.48 | 2.995 | 1.65 | 4 of 4 |  |
| walk: aiLeadSeconds 2.0 | 2 | 1.25 | 5.59 | 1.68 | 5.13 | 3.41 | 4.039 | 1.64 | 4 of 4 |  |
| walk: aiLeadSeconds 2.0 | 3 | 4.01 | 1.19 | 5.93 | 3.15 | 3.57 | 4.165 | 1.82 | 4 of 4 |  |
| **walk: aiLeadSeconds 2.0, 3 seeds** | | | | | | 3.15 | **3.733** | | | swing 1.170 |
| walk: aiLeadSeconds 1.2 + aiRunOutDistance 300 | 1 | 0.85 | 8.64 | 3.91 | 1.51 | 3.73 | 4.152 | 2.94 | 4 of 4 |  |
| walk: aiLeadSeconds 1.2 + aiRunOutDistance 300 | 2 | 0.73 | 0.69 | 1.76 | 2.11 | 1.32 | 1.671 | 0.72 | 4 of 4 |  |
| walk: aiLeadSeconds 1.2 + aiRunOutDistance 300 | 3 | 0.90 | 0.70 | 1.27 | 1.49 | 1.09 | 1.439 | 0.75 | 3 of 4 |  |
| **walk: aiLeadSeconds 1.2 + aiRunOutDistance 300, 3 seeds** | | | | | | 2.05 | **2.421** | | | swing 2.713 |
| walk: aiLeadSeconds 1.2 + aiRunOutArrive 120 | 1 | 1.35 | 1.23 | 2.62 | 1.64 | 1.71 | 2.326 | 0.91 | 4 of 4 |  |
| walk: aiLeadSeconds 1.2 + aiRunOutArrive 120 | 2 | 1.78 | 2.00 | 3.45 | 1.39 | 2.15 | 2.850 | 1.30 | 4 of 4 |  |
| **walk: aiLeadSeconds 1.2 + aiRunOutArrive 120, 2 seeds** | | | | | | 1.93 | **2.588** | | | swing 0.524 |
<!-- jackstraw-campaign:end -->

**To continue** (with the three `DOTNET_` variables above on a 16 GB machine, one worker; or more workers on a bigger one):

    export DOTNET_ROOT=$HOME/.dotnet10 PATH=$HOME/.dotnet10:$PATH REGATTA_JUDGE_BIN=/tmp/judge-bin REGATTA_JUDGE_WORKERS=<RAM GB / 11, rounded down>
    python3 Tools/Compute/evaluators/jackstraw_judge.py --levels Legendary --seeds 1,2 --limit 180 --out base.json
    python3 Tools/Compute/evaluators/jackstraw_search.py --sweep > sweep.json
    python3 Tools/Compute/evaluators/jackstraw_search.py --candidates sweep.json --log s.jsonl --seeds 1,2
    python3 Tools/Compute/evaluators/jackstraw_search.py --walk 12 --log s.jsonl --seeds 1,2
    python3 Tools/Compute/evaluators/jackstraw_judge.py --seeds 3,4 --limit 240 --out shipped_34.json
    python3 Tools/Compute/evaluators/jackstraw_judge.py --seeds 3,4 --limit 240 --settings '<the winner>' --out winner_34.json

The sweep is 28 candidates (the first is the shipped Legendary itself), four matches each on one seed.

**Not done:**

- The shipped baseline and any search on Easy, Medium and Hard.
- A lead longer than 2 s; a second sweep around the new Legendary.
- `Docs/ElementalLoop/loop.json` is not touched: Thresher Charge step 3 stays where it was until Yash promotes it.
- Not flown in Unity (see `Docs/UNITY_VERIFICATION_CHECKLIST.md`).

## Platform changes (all additive)

- `GameModes.Jackstraw = 85`, `EnumIntegrityTests` count 76 -> 77. It first took 84 (checked free on bleeding-edge and
  all 643 remote branches on 2026-11-09); the Brittle Star's Flatline (`claude/great-rubin-rur3xs`, PR #1863) claimed 84
  and 159 forty minutes later, and Shombith gave both to Flatline, so Jackstraw moved to 85 and its hint to 160.
- `EndConditionOverridesSO.jackstrawStrikeTarget` (+ `Build` twin, getter, `TryGetAuthoredTurnTarget` row, the three
  build-value rows) and its row in the End Game Conditions window.
- `GameToastSituation.StrikeLanded = 86` with its `StatToastDriver` watch on `StrikeHitsLanded`: any mode can now toast
  a strike (Dustup's dustings and Broadside's sword strikes are Strike-class too, but neither config asks for 86, so
  nothing changes for them). `JackstrawHint = 160`.
- `MiniGameHUD`: Jackstraw reuses `BendsObjectiveProvider`.
- Tooling (`Affects: Shombith's tooling`): the card-art harness had stopped compiling after the Regatta merge
  (`f7231d035c`) taught `SpawnableRegattaRails` new types. `render_card_backgrounds.SOURCES` gained
  `RegattaCourseFeatures.cs`, `RegattaLifeformSites.cs` and `ICellFaunaCorridorSource.cs`, and the harness shim gained
  `CellEnvironmentSpawnableBase.PreparesPlantingSites` and `Trail.TrailList`. That restored the card renderer, the
  layout bake and the clip audit, which share it.

## Verification status

**2026-12-01 (the fun pass):** `author_jackstraw_assets.py --check` OK with the run-out ladder and the per-intensity
target; the game and editor assemblies compiled with Unity's own compiler arguments outside the editor (0 errors; not an
in-editor compile). `JackstrawTests` (new: the target by intensity and its fall-backs, the run-out ladder) have not been
run. The mode's own code compiles in Unity today (Riposte, which shares `JackstrawController`, plays in the editor),
but Jackstraw itself has still never been run there.

Authored headless; **not yet run in the Unity editor**. Run offline on 2026-11-09:
`author_jackstraw_assets.py --check` (and watched it fail on a mutated cell config and a mutated C# constant),
`unity_refcompile` (0 errors in project code), the `/ship` gates (all OK), the clip audit (0 clipping, counts and
volumes equal to the mirror), `bake_prism_layouts.py --check`, `render_card_backgrounds.py Jackstraw --check`,
`author_preview_spawns.py --check`. The hand tests are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

## Known limitations

- The targets (3 / 9 / 12 / 15) and the comeback rate are unplayed. The lab measures strikes a minute for two
  hunters in open water; the per-attacker petal ledger the Charge plan asks for does not exist.
- The hunter does not read the sticks: it flies the straight line at its rival, and the autopilot's own obstacle
  avoidance (if any) is all that steers it round a stick. A stick costs the ball speed, not the hull.
- The card's `card_backgrounds_manifest.json` row is written only by a full roster run, which stops today on
  BurrowRun's missing recipe (REFACTOR_BACKLOG S99), so it is not in the manifest yet.
