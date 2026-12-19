# Headlong — the Rhino-only circuit race

> **2026-12-15, the Rhino rework (rw-rhino-ubcxqh, `R_VesselActions/RHINO_REWORK.md`):** the freight train is the hull now (a set-and-hold throttle, `RhinoVesselTransformer`), not the Time ability's ramp, and the Momentum ward is dropped (Invulnerable during a Rush is the Time level 5). Headlong's numbers below were measured on the old ramp; the AI now flies at full throttle. Re-measure before tuning Headlong again.

> **2026-11-07: the Rhino has no sword.** The Rhino split in two (`R_VesselActions/SWORDFISH.md`): the sword went to the Swordfish, and the Rhino is the plough with its new kit (`RHINO_PLOUGH.md` § "The plough kit"). Headlong stays the Rhino's. Where this doc says the sword is the interference or the AI swings it, that is no longer true. Watch item: the Mass Blade adds a 14 u plough blade at the nose at rest (40 u at Mass 10), wider than the hull the Stampede hedge model measured.

> `GameModes.Headlong = 49`. A closed loop of switch rings is cut through the cell and every
> pilot flies **laps** of it in order; the first **domain** whose **lead runner** threads the
> last gate of the last lap wins.

> **Rhino retuned 2026-09-25** — top speed 1200 → **840 u/s**, `RotationThrottleScaler` 0.5 →
> **0.2**. The flat-out radius went 355.9 → **666.2 u** in the same fixed 480..1080 shell, so every
> level got harder: median speed-costing corners per lap 1/2/2/3 → **2/4/4/5**, median hardest
> corner 99/80/50/37% → **92/66/47/34%** of top speed (400 seeds per level, measured by compiling
> and running the shipped generator and `HeadlongCircuitTests` offline — all 12 pass). Level 1's
> `CornerRadiusFactor` went 0.62 → **0.75** so it still never produces a hairpin; levels 2-4 are
> unchanged. Every table below that quotes 1200 u/s or a 332/356 u radius is the PRE-retune record;
> the live curve is in `RHINO_RAMP_BOOST.md`'s retune note. ⚠ Needs a playtest — the easiest
> level now asks for two lifts per lap where it asked for one.

## 0. The stampede (2026-11-07) - NOT editor-verified

Garrett, 2026-11-07: every Time game should be "a distinct and fun game that suits that vessel", like Switchback for
the Dolphin and Skim Race for the Squirrel. Headlong asked one question per corner (how much boost is it worth?) on an
empty circuit; it scored lowest of the fleet (4.8, `Docs/AI_SYSTEM/TIME_GAME_FUN_SCORES.md`) and its only feedback was
the speed readout. It now stands **hedges of mass** across the straights (`HeadlongHedges`, laid by
`HeadlongController.Stampede.cs`), because the Rhino is the one hull that goes THROUGH a wall:

- **The plough.** The hull shoves a rammed prism aside and loses no speed (`RHINO_PLOUGH.md`: it carries no
  `VesselChangeSpeedByPrismEffect`), while the ramp pays only on a straight line. So a plain hedge is free if you hold
  the line and costs ramp if you swerve round it. Drive through, never round.
- **The burn.** A danger slab costs the Rhino no speed either, but burns one petal of every element (the Tuned
  `PetalBurnRule`, one contact a second, so one per hedge). On the Rhino Time is Ramp Spool (x1 at Time 0, x2.5 at 10,
  x0.5 floor), so a burned Rhino winds up slower out of every corner for the rest of the race.
- **Momentum** (Time L5): at Time 5 or more and above 70% of top speed (588 u/s) the burn does not land.

| | The place | What stands | The question |
|---|---|---|---|
| I1 | **Open range** | plain hedges on the 4 longest legs | drive through, never round |
| I2 | **Grazing** | 6 plain hedges; 2 Time crystals inside the tightest apexes (`RedlineTimeCrystals.Apex`) | a tighter exit now for a faster spool for the rest of the race |
| I3 | **Thorns** | 8 hedges; the 3 longest legs' are danger, 160 u wide, each with a 32 u plain window 110 u off the line | swerve through the window (ramp now) or plough the thorns (spool later) |
| I4 | **Stampede** | start at Time 5 (the card's `StartingElements`); full danger hedges just past the 3 costing corners | carry the corner: each stands where a PERFECT exit first reaches 588 u/s, plus 30 u, so an exit about 16% slow is burned below Time 5 and loses Momentum until a crystal brings it back |

Measured on 400 seeds a level (`bash Tools/Build/headlong_course_harness/run.sh --sweep`): 4 / 6 / 8 / 8 hedges a lap,
0 / 0 / 3 / 3 danger, about 780 / 1170 / 2000 / 1530 prisms a lap (Switchback lays 1200-3400).
`HeadlongHedgesTests` (9 tests, run offline by the harness, four negative controls with `--self-test`) hold the
ladder, that the line through the rings meets every hedge, that no hedge crowds another leg or a ring's approach, the
windows, the stampede distance from the Rhino's own corner curve, the crystals and the budget.

**Is every choice real?** `python3 Tools/Build/headlong_stampede_model.py` races the shipped course and hedges with
`regatta_balance.py`'s competent Rhino (corner speeds off the prefab, the ramp's wind-up x Ramp Spool, the burn and
Momentum), under four fixed habits and a pilot who reads the race (each choice decided by rolling the rest of the race
out both ways). Five laps, 40 courses a level, seconds:

| | plough all | window all | crystals + plough | crystals + window | reads the race | reading beats the best habit by |
|---|---|---|---|---|---|---|
| I1 | 30.9 | 30.9 | 30.9 | 30.9 | 30.9 | 0% (nothing to choose: learn the ramp) |
| I2 | 31.9 | 31.9 | 31.8 | 31.8 | 31.4 | 1.1% (takes about half the crystals) |
| I3 | 37.6 | 37.7 | 39.1 | 36.6 | 35.2 | 3.9% (about 6 windows and 2 burns: early laps swerve, late laps plough) |
| I4 | 41.2 | 41.2 | 38.2 | 38.2 | 36.5 | 4.4% (a crystal at Time 5 is a spare level, so a burn keeps Momentum) |

At I3 ploughing and swerving are equally good as habits (37.6 and 37.7 s), which is what makes the choice worth
reading. The model is a competent pilot, not the AI and not a playtest: its race is 31-37 s against the editor
Rhinos' ~36-50 s in Regatta (`Docs/AI_SYSTEM/VESSEL_MODE_CHART.md` §3).

**The AI** ploughs every plain hedge (the waypoint line meets them all) and, at I3, swerves through a thorn's window
on every lap but the last (`aiTakesThornWindows`, `TryOverrideAim`), the choice the reading pilot makes on most early
laps. It does not steer for the crystals. **Hedges stand back up** 2.5 s after the last hull leaves them
(`hedgeRestandSeconds`; displaced slabs are re-posed, cut ones re-laid, 40 a frame), so every lap meets every hedge
whole; each peer stands its own hedges from what it saw, as Serpentine's shapes regrow.

**The vessel is not changed** (LOCKED, Shombith 2026-10-31): the plough, the burn, Ramp Spool and Momentum are the
Rhino's shipped kit. The mode lays mass on its own track and a starting Time level on its own card.

**To check in the editor** (`Docs/UNITY_VERIFICATION_CHECKLIST.md`): open and save `MinigameHeadlong` once; at I1 a
plain hedge sprays aside with no speed lost; at I3 a thorn burns a petal (the Time card's level drops) and its window
lets a Rhino through clean; at I4 the race starts at Time 5, a fast exit bulldozes a stampede hedge with no burn, a
slow one burns; ploughed hedges are whole again on the next lap; an AI Rhino swerves through windows before its last lap.

## 0a. Garden ruins at I4 (`HeadlongRuins`, `HeadlongController.Ruins.cs`; Yash, 2026-11-24) - compiled and AI-raced in the editor, not looked at by a person

The environment update Spearline got (`SPEARLINE.md` §2a), on Headlong's circuit. `HeadlongRuins.Lay` CALLS
`SpearlineRuins.Lay` with the lap's gates (the generator is not copied and no Spearline file is changed): one ruin on
each leg between gates except the leg into gate 0, the seven kinds taking turns (pergola, flower head, vines, a wall
with a doorway, a tunnel, a 3D maze, a turning wheel), every prism at least 8 u thick, a 60 u clear lane down the
flown line (the I4 gate is 46 u), nothing within 120 u of a gate, only on legs of 380 u or more, I4 only.

**What Headlong adds: the ruins keep off the stampede.** At I4 a hedge already stands across nearly every leg, about
where a ruin stands. So a ruin prism that would reach within 14 u of a hedge's disc (`HedgeGap`), or within 50 u of a
Time crystal (`CrystalGap`), is left out and the Blue hedge shows whole through its ruin. The wheel is laid whole or
not at all: it is left out where its sweep would turn through a hedge or a crystal.

Measured on 400 I4 courses (`bash Tools/Build/headlong_course_harness/run.sh --ruins`): 563 to 806
ruin prisms a lap, median 680 (803 before the hedges take their share), on top of the hedges' ~1530; 6 or 7 ruins a
lap; a wheel on 67 of the 400 courses (186 before the hedges: most I4 legs carry a hedge where the wheel would turn).

Each ruin is one domain colour, Jade, Ruby and Gold in turn round the lap, so they read apart from the Blue hedges
(`ruinDomains` on the controller; empty = Blue). They are laid in the hedges' prism by every peer from the broadcast
course and returned to the pool with the stampede. Decoration, with the game's own prism rules and nothing else: the
mode reads and writes no vessel.

**In the editor, 2026-11-24:** it compiles, `HeadlongRuinsTests` pass 8 of 8, and three AI Rhinos finished two I4
races (169 and 197 game seconds, 630 and 647 ruin prisms laid, no wheel on either course) with no error in the match.
A second pass on one fixed course (seed -652407953, 633 ruin prisms, one wheel): I1 to I3 lay none; no ruin prism
centre is nearer than 22 u to a hedge prism, 64 u to a Time crystal or 184 u to a gate; the wheel's prisms sit exactly
where `SpearlineRuins.Pose` puts them on the network clock; the hedges stand back up and the ruins do not; the ruins
are gone at game over. With the ruins removed the same course took 145, 175 and 193 game seconds against 160, 170, 178
and 195 with them, and the editor ran 48 to 72 fps against 46 to 78: no difference those races can show.
Details and what a person still has to look at: `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

**Open, not measured:**
- A Rhino ploughs a ruin as it ploughs any prism, and since #2233 ploughed prisms feed the ramp's fuel. So on Headlong
  the ruins are not neutral scenery the way they are for a hull that avoids prisms: a line through a ruin is fuel and a
  spray of prisms. That is the Rhino's shipped kit meeting more prisms, not a mode rule, but the I4 times and the AI's
  drive (`RhinoAIBoostPolicy_Headlong`) were measured without them.
- The hedges stand back up each lap; the ruins do not (nothing re-lays them), so lap 1 meets them whole and later laps
  meet what is left.
- A ruin in a pilot's own domain is that pilot's colour (as on Spearline).
- Frame rate with the ruins' prisms on top of the hedges' ~1530.

Held by `HeadlongRuinsTests` (8, offline in the harness with four negative controls of their own).

## 0b. Starting debris (`HeadlongDebris`, `HeadlongController.Debris.cs`; Garrett, 2026-12-09) - raced headless in the real game, not looked at by a person

Garrett, 2026-12-09: "rhino time arcade game needs initial debris so the first lap is fun because your plow has stuff
to hit."

**Why lap 1 was the slow one.** Since #2233 the ramp burns a tank that only ploughing fills (0.0018 a prism, empty at
the start), and an empty tank tops the ramp out at 125 u/s. From lap 2 on, the Rhino ploughs its OWN trail from the lap
before, so the tank fills; on lap 1 there is no trail. A hedge is a wall 4 u thick, so a pass through one pays almost
nothing. Measured headless (below), the shipped AI's lap 1 took 48-57 s against 20-26 s for laps 3-5.

**What is laid.** Rubble on the line down the middle of every leg: a clump of tumbled plain blocks (6-12 u) every
~45 u, each a short drift 20 u round the leg's flown line (the Hermite curve through the two rings along their axes,
`SpearlineRuins.LinePoint`, which is where pilots fly: they stray 10-40 u off the straight gate-to-gate line, and a
first version on that line was met about one block in eight). Nothing within 120 u of a ring, in another leg's lane
(40 u), in a hedge, on a Time crystal or in an I4 ruin or wheel sweep. Laid once when the course is raised and never
stood back up: lap 1 meets it whole, later laps meet what the plough threw aside. Blue, like the hedges (`debrisDomain`).

| | blocks a lap (median) | a blade on the flown line ploughs, lap 1 | 12 u off the line |
|---|---|---|---|
| I1 | 1373 | 490 blocks, 0.88 of a tank | 0.71 |
| I2 | 1251 | 462, 0.83 | 0.66 |
| I3 | 1230 | 449, 0.81 | 0.63 |
| I4 | 1279 | 473, 0.85 | 0.67 |

The rungs keep the same rubble, a little thinner going up (22 / 20 / 19 / 18 blocks a clump): debris is the first lap's
fuel, not a rung's difficulty. `bash Tools/Build/headlong_course_harness/run.sh --debris` prints the table.

**The AI steers down the rubble** (`aiPloughsDebris`, `TryDebrisAim`): on a leg that still has a clump lying 60-260 u
ahead, it aims along the bearing to that clump, 450 u out (`aiDebrisAimReach`: aimed at the clump itself, 60 u away,
the corner brake held it at cruise). A clump with under 35% of its blocks in place is ploughed and skipped. The thorn
window (I3) still comes first. A choice of the mode's AI, not of the vessel.

**Measured** in the real game (Amoebius headless race judge, the shipped Rhino AI alone, seeds 1-3, five laps; before =
bleeding-edge 34f9aa5b; medians, lap 1 in brackets):

| | I1 | I2 | I3 | I4 |
|---|---|---|---|---|
| Legendary, before | 140.6 s (48.5) | 153.2 (51.0) | 191.4 (56.3) | 160.8 (52.7) |
| Legendary, debris | 109.4 (23.0) | 112.9 (22.6) | 160.8 (44.2) | 118.3 (24.4) |
| Medium, before | 229.0 (49.4) | 223.9 (50.2) | 234.1 (55.9) | 213.2 (52.9) |
| Medium, debris | 118.9 (22.0) | 164.1 (43.2) | 181.4 (45.8) | 148.8 (31.4) |

Lap 1 now runs as fast as the laps after it at I1, I2 and I4 (Legendary). I3 gains least: the thorn window takes the
AI off the rubble for the 400 u before each of the three thorn hedges. Every race finished. **The ladder shape is
unchanged and still wrong** (I3 is the slowest rung and I4 sits near I1-I2, before and after); that is the course, not
the debris (Docs/LoopAtlas/BOARD.md "ladder").

**Not measured:** frame rate with ~1300 more prisms on the hedges' 780-2000 (and the I4 ruins' ~680); how it looks;
whether a person reads the rubble as the line to follow. Held by `HeadlongDebrisTests` (7) and four negative controls in
the harness, which also holds `FuelPerPrism` to `RhinoPloughFuelByPrismEffect`.

## 1. What the mode is asking

The Rhino's ramp boost pays **full** power only while the pilot holds full throttle and
near-zero stick (`StraightLineGesture`, deviation < 0.30), and past that it does not switch off —
it **grades down**, lerping the boost multiplier toward plain cruise as the stick goes over
(`RHINO_RAMP_BOOST.md`). So the mode is one question, asked once per corner:

> **How much of your boost is this corner worth?**

Turn rate is linear in stick and the max turn rate grows with speed, so composing those two with
the ramp's one lerp gives a continuous curve — the tightest circle the Rhino can hold at each
sustained speed *(pre-2026-09-25 record at 1200 u/s / `RotationThrottleScaler` 0.5 — see the retune
callout at the top; the live curve is in `RHINO_RAMP_BOOST.md`)*:

| stick | speed | radius it holds | reads as |
|---|---|---|---|
| 0.30 | **1200 u/s** | 332 u | flat out, nothing given up |
| 0.40 | 1036 | 244 | a fast sweeper |
| 0.50 | 871 | 190 | a real corner |
| 0.70 | 543 | 123 | slow in, hard out |
| 1.00 | 50 | 25 | pivot in place |

**A corner is therefore an optimisation, not a classification**: find the largest speed whose
radius fits, and trade it against how long the following straight is (a tighter line is quicker
*through* a corner and costs seconds of ramp coming out). That is what a pilot practises, and it
is different on every corner of every seed.

**Intensity is what mix of corners a lap asks for.** Measured over 600 seeds, the median lap
*(pre-2026-09-25 record; post-retune medians are 2/4/4/5 speed-costing corners, hardest 92/66/47/34%)*:

| intensity | corners that cost speed | its hardest corner | mouth ⌀ | reads as |
|---|---|---|---|---|
| 1 | **1** of 8 | 321 u — 99% of top | 192 | one gentle lift; learn the gates |
| 2 | **1** of 8 | 224 u — 82% | 144 | one corner to get right |
| 3 | **2** of 8 | 166 u — 65%, then 96% | 116 | a lap with a rhythm |
| 4 | **3** of 8 | 107 u — **37%**, then 64%, 91% | 92 | two hairpins and three straights |

Lift and you pay up to 5.2 s to wind back up (pre-retune; at 840 u/s and 220 u/s² the wind-up from cruise is ~3.6 s at rest, ~1.4 s at Time 10) — against a lap of roughly 5 k units, which a pilot
who held the boost covers in about four seconds. **The gap between a clean lap and a scruffy one
is most of a lap.**

### The first cut of this ladder did not deliver it, and the failure is worth carrying

Intensity originally authored only a corner **floor** — a lower bound the relaxation enforced —
and trusted a rising random perturbation to "genuinely PRODUCE sharper corners". Measured over
600 seeds × 8 corners against the shipped generator, it did not. A symmetric perturbation makes
as many corners wider as narrower and the floor then deletes exactly the courses that got
interesting, so the median corner sat near the base octagon's own radius at every level and
**93% of intensity-4 corners were takeable at full speed with no lift at all**. The mode's whole
premise — *intensity is how many corners you can take without lifting* — was false at every
level, and every test in `HeadlongCircuitTests` passed throughout.

> **A floor is a permission, not a demand.** If a generated property is the design, generate
> TOWARD it and assert the median, not the extreme.

`CornerProfile` is that fix: the ladder now authors the turn angles a lap is *built* to, and
`Every_intensity_demands_the_corners_it_claims` asserts how many corners of a median lap actually
cost speed.

## 2. Why the Rhino, and only the Rhino

Because its turn radius **converges** with speed, which is unique in the fleet. With
`RotationThrottleScaler` at 0.5, `R(v) = 180v / (π(0.5v + 90))` approaches **115 u** and never
exceeds it: 100 u at 1200 u/s, 113 u at 12 000 u/s. *(Pre-2026-09-25 numbers. At the shipped
0.2 the same curve, `180v / (π(0.2v + 90))`, converges on 180/(π·0.2) ≈ **286 u** — still a
ceiling, so the argument holds; the figures above are history.)* Every other hull's turning circle grows
without bound, so a circuit whose corners are cut at a fixed radius is a course only this vessel
gets *better* at as it accelerates.

Derivation, and the tuning pass that produced those numbers:
`_Scripts/Controller/Vessel/R_VesselActions/RHINO_RAMP_BOOST.md`.

## 3. What the mode does NOT add

No new weapon, no new ability, no cell of its own, no new scoring metric, and **nothing bespoke
about laps**. It reuses:

- `ScoringMetric.SwitchesThreaded` (9) and `IRoundStats.SwitchesThreaded` — a lapped circuit's
  gates are threaded in order exactly as an open chain's are, so the metric, the `BestByDomain`
  fold, the goal-stack row and the objective icon all come free. CLAUDE.md's rule: the goal row is
  keyed on the **metric**, never on the game mode.
- `GateRaceScoringRuleSO` — one class, one asset per mode. Nothing in it is mode-specific.
- `GateRaceController` and the whole gate-race platform (below).
- The Rhino's shipped kit for the racing; its **sword** is the interference.

A lap costs exactly one method: `GateRaceController.RingIndexFor` wraps a threaded count onto a
ring, and `RaceLength` is `rings × laps`. `SwitchThreadScoring.Credit` needed no change at all —
its validation is a bare equality against the pilot's own count with **no upper bound**, which is
precisely what a lapped course needs. A cap there would have made laps a special case in the one
place that has to stay a single equality test.

## 4. The circuit generator

`HeadlongCircuit` (+ `HeadlongCircuitSettings`), pure and deterministic — see
`RaceCourseGeometry` for the shared RNG and geometry. **Shared with Redline since 2026-09**: the
Manta's circuit supplies its own settings (`RedlineCourse.ForIntensity`) to this solver, and the
one change made for it is `HeadlongCircuitSettings.CornerFloorRadius` — an ABSOLUTE safety floor
that a course cut for another vessel states in its own units; `ForIntensity` here leaves it 0,
so this mode's circuits are bit-for-bit what they were. Redline's tuning pass also found that the
solver's REACH (`AngularSpread`) rather than its profile is what moves a level's corner demand —
see `REDLINE.md` §4 before re-cutting either ladder.

**It builds TO a corner profile.** Each intensity authors one target **turn angle** per gate; the
generator deals them around the lap, then solves a per-vertex "sharpness" by bisection (three
Gauss-Seidel sweeps, since a vertex's sharpness moves its two gate gaps and therefore its
neighbours' corners) until each vertex turns through what it was asked for.

Four things about that are load-bearing:

- **Turn angle, not corner radius.** A closed loop turns through 360° in total, so a profile
  stated in angles is satisfiable by construction as long as it sums to about that. A profile
  stated in radii can quietly ask for eight corners each tighter than the ring can give — at
  which point every vertex saturates the solver together, the contrast vanishes, and the
  generator hands back the neutral ring. The first attempt did exactly that and produced 100%
  free corners at every level while looking correct.
- **Both shape terms are CONTRAST**, measured against the ring's own mean. Driving radius
  absolutely meant that when the profile over-asked, every vertex went out together and the whole
  ring inflated to the shell — a *larger* regular octagon, i.e. gentler corners, in the name of
  tightening them. Only the differences between vertices can mean anything.
- **Radius alone cannot cut a tight corner.** On a circle the corner radius is exactly
  `BaseRadius × cos(gap/2)`, so a narrow gap shortens the leg and softens the turn in the same
  proportion and the two cancel. A hairpin needs a vertex driven **out** between two driven
  **in**, with its two gaps pulled angularly **together**.
- **Demanding corners are dealt APART**, not shuffled freely. Two hairpins landing adjacent is
  not merely a worse rhythm, it is geometrically self-defeating — both vertices ask to be the
  spike, the contrast cancels, and the solver settles for two medium corners (measured: adjacent
  135° and 100° targets both came out at ~92°). The sorted profile is dealt into even then odd
  slots, so the two biggest turns sit half a lap apart by construction; the rotation and a
  direction flip are what is left for the seed.

**It still cannot fail.** The profile solve is followed by the same legality/relaxation loop as
before — shell, mouth separation and a **safety** corner floor — relaxing the whole shape toward
the neutral ring, which is always legal. `CornerRadiusFactor` is now that safety floor rather
than the design.

**Gate 0 sits on the spawn formation's pole**, and that is a fairness rule rather than a layout
preference: pilots spawn on an equatorial ring, so only a point on that ring's axis is
equidistant from all of them. It is applied as a **rigid rotation of the finished circuit**,
which is why it is free — every property the solve just established (corner radii, turn angles,
leg lengths, distance from the cell centre) is rotation-invariant.

Each gate faces the **flow bisector** of its corner, and the jitter that makes it "randomly
oriented" is spent from what is *left* of the presentation cap after the corner has taken its
half. **So the cap must COVER half the level's hardest turn**: a 149° hairpin presents its mouth
74.4° off the line you arrive on however the jitter is spent, and no authoring can improve on
that. Get it wrong and `cap − halfTurn` clamps to zero at every real corner, so the gates that
most need to face you are the ones that stop being oriented at all. The caps
(50 / 64 / 74 / 78) each sit just above their level's measured worst half-turn.

### Measured

`HeadlongCircuitTests` sweeps **400 seeds × 4 intensities** and asserts the safety floor, the
shell, the mouth separation, the presentation cap, gate 0's pole placement, determinism, **and
the corner demand**. The shipped C# was additionally compiled against real
`Vector3`/`Quaternion`/`Mathf` and **run** over 600 seeds *(pre-2026-09-25 record at 1200 u/s —
history, not the shipped curve)*:

| intensity | corners costing speed (median lap) | #1 | #2 | #3 | legs | max turn |
|---|---|---|---|---|---|---|
| 1 | 1 / 8 | 321 u · 99% | 388 u · 100% | 486 u · 100% | 533–665 | 87° |
| 2 | 1 / 8 | 224 u · 82% | 434 u · 100% | 481 u · 100% | 397–762 | 121° |
| 3 | 2 / 8 | 166 u · 65% | 305 u · 96% | 369 u · 100% | 332–820 | 142° |
| 4 | 3 / 8 | **107 u · 37%** | 165 u · 64% | 268 u · 91% | 489–924 | 149° |

Percentages are of the Rhino's 1200 u/s top speed, via `FastestSpeedForCorner`. (They are unchanged from when that top speed was 1210: zeroing the Rhino's `DefaultMinimumSpeed` so the vessel can be brought to a stop moved every number in this table by less than the rounding — re-measured over the same 600 seeds, radii and percentages are IDENTICAL, and the generated gate positions are bit-identical.) Level 4 spends
its whole 360° budget on three corners and is therefore a **triangle with gates down its sides**:
three real braking zones and three long straights to wind the ramp back up, which is the most
demanding shape eight gates can make.

Two tests encode the ladder rather than the geometry, because the geometry was never what broke:
`Every_intensity_demands_the_corners_it_claims` (how many corners of a median lap cost speed) and
`The_hardest_corner_of_each_level_costs_more_speed_than_the_last` (each level's hardest corner
must cost at least 5 more points of top speed than the level below).

## 5. The gate-race platform

Headlong is the second mode on it, and the reason it exists. `SwitchbackController` was 780
lines of gate-race plumbing with about twenty of Switchback in it; the machinery moved to a
shared base rather than being forked:

| File | What it owns |
|---|---|
| `Racing/GateRaceController.cs` | course broadcast, ring construction, crossing detection, the optimistic report/reconcile round trip, AI steering, final scores |
| `Racing/RaceGateRing.cs` | one ring (runtime-created only) |
| `Racing/RaceGateTurnMonitor.cs` | the target — asked of the **controller**, never of an overrides key |
| `Racing/RaceGateObjectiveProvider.cs` | the per-viewer "which ring is mine next" arrow |
| `Racing/RaceCourseGeometry.cs` | `RaceGate`, the xorshift RNG, deflection, turn clamping, corner radius, min-turn-radius |
| `Racing/SwitchThreadScoring.cs` | the one place a threaded gate is credited |
| `Scoring/GateRaceScoringRuleSO.cs` | golf timing + the `BestByDomain` fold |

A subclass supplies **two** things: `ModeName` and `CreateCourseSource()`. (It was three -
`ModeName`, `BuildCourse`, `LapsPerRace` - until 2026-09, when the course, its laps, its lead-in
and its authored length moved onto a per-mode `RaceCourseSource` so the arcade card's preview
can lay the same rings without loading the scene; `Docs/ModePreview/TRAINING_PLAN.md` §7.)

**One real bug was found in the extraction**: the AI target provider tested
`index >= _course.Count` and indexed `_course[index]` directly, so on a lapped circuit every AI
would have finished after one lap and loitered for the rest of the race. `lockedIndex` stays
**raw** on purpose — arriving at the same ring on the next lap *is* a new leg.

**And one bug the extraction ITSELF shipped, worth recording for the next scripted refactor.**
The whole "what a subclass supplies" block above — `ModeName`, `LapsPerRace`, `RaceLength`,
`RingIndexFor`, `BuildCourse`, `ResolveShell` — never landed in `GateRaceController`, so the
branch did not compile (5 × CS0115, three on `HeadlongController` and two on
`SwitchbackController`). The script that performed the split made `_course`/`_rings`
`protected` in one `str.replace` and *then* tried to insert the hooks against an anchor that
still contained the old `readonly` text. **A Python `str.replace` with no match is a silent
no-op**: it returns the string unchanged, raises nothing, and the resulting diff showed only
the `protected` edit — which is exactly what a correct run would also show for that hunk. Two
rules come out of it, and the second is the one that actually costs you:

1. **A scripted edit must assert its own anchor** (`assert old in t`) for every replacement.
   An edit that did not happen is indistinguishable from an edit that was not needed.
2. **A diff review cannot see an edit that did not happen.** The review here was a deliberate
   `diff -u` rather than a compile, on the reasoning that stubbing Netcode + SOAP for these
   controllers was too expensive. It was not: the whole package boundary (UnityEngine, Netcode,
   Collections, SOAP, UniTask, Reflex) is ~400 lines of stubs, after which the three
   controllers, the four extracted `Racing/` files, `GateRaceScoringRuleSO` and the **real**
   `MiniGameControllerBase` → `MultiplayerMiniGameControllerBase` →
   `MultiplayerDomainGamesController` chain compile against the **real** `GameDataSO`,
   `ScoringRuleSO`, `ScoringMetrics`, `TurnMonitor`, `EndConditionOverridesSO` and `GameModes`.
   Build it *before* the refactor, not after the errors arrive — and prove it is a gate by
   deleting the block again and watching the same five errors come back.

## 6. Numbers, and where they are authored

| Knob | Where | Shipped |
|---|---|---|
| race length (laps × rings) | **FrogletTools ▸ Game Modes ▸ End Game Conditions** → "Headlong - Gate Target (laps x rings)" (`Resources/EndConditionOverrides` → `headlongGateTarget`, Build twin `headlongGateTargetBuild`) | **24** |
| laps | `MinigameHeadlong.unity` → `HeadlongController.laps` | **3** |
| rings per lap | `HeadlongCircuitSettings.ForIntensity` → `GateCount` | **8** |
| circuit base radius | same | **800** (~5 k per lap) |
| corner profile (turn angles) | same, per intensity | see §4 — **this is the design** |
| safety corner floor / mouth / present cap | same, per intensity | 0.62–0.20 × flat-out; see §4 |
| comeback rate | `ArcadeGameHeadlong.asset` | **0.35** |
| course shell | scene → `courseOuterRadius` / `courseInnerRadiusFallback` | 1080 / 480 |

**The race length is ONE number.** The controller divides it by `laps` to size the circuit and
the turn monitor asks the controller for the target, so the finish line and the course cannot be
different lengths. `Tools/Build/author_headlong_assets.py --check` asserts that, that the target
is a whole number of laps, and that the comeback rate still buys a whole element level at a
quarter-of-target deficit — the trap `DOGFIGHT.md`, `BENDS.md`, `WILDLIFE_LIBERATION.md` and
`SWITCHBACK.md` have each recorded independently.

**It is authored in the End Game Conditions window, and only there.** Until 2026-10 the SO field,
its `Build` twin, the getter, the `TryGetAuthoredTurnTarget` row and the asset value all existed but
the window drew no row, so changing it meant hand-editing the asset. The row changed nothing that
ships: the asset already held 24 / 24, and 24 over the scene's 3 laps is still 8 rings a lap.
`laps` stays a scene field on purpose - it is an input to the circuit's SHAPE, not a second end
condition: change it and the race is still 24 threadings, only the rings per lap move
(`ceil(target / laps)`, rounded UP so a lap is whole, after which the course's own length is the
target the monitor uses). A target that is not a multiple of `laps` therefore races to the next
multiple, and the monitor logs the correction.

## 7. The arena is a REFERENCE, not a fork

The scene is cloned from `MinigameSwitchback`, and almost nothing is changed — which is the
point. Switchback already flies a gate race in the barren Skim Race cell with an **equatorial**
spawn ring, which is exactly the fairness rule this mode needs (gate 0 on that ring's pole). The
clone swaps the controller, its scoring rule asset and `firstGateDistance → laps`, and the
generator **asserts** that the donor still provides the four things it is inheriting rather than
leaving them as an absence.

## 8. In-editor verification

1. **Arcade card.** Menu → Arcade: a **Headlong** card appears, is clickable on a fresh account,
   and its launch panel pins the vessel to **Rhino** with no other hull selectable.
2. **Launch at intensity 1, 2 players.** The connecting panel holds until the circuit arrives,
   then eight rings bloom in a closed loop. Your next gate is lit lime and the objective arrow
   points at it.
3. **Fly a lap holding full throttle.** Speed should climb linearly toward **840** over ~3.6 s
   (at rest; ~1.4 s at Time 10 — this step said 1200 / 5.2 s before the 2026-09-25 retune). At
   intensity 1 and 2 there should be exactly ONE corner that makes you give some of it back
   (pre-retune expectation; the retune callout measures a median of 2 at level 1 and 4 at level 2);
   everything else goes flat out with quiet hands. Watch the speed readout — it is the mode's
   only feedback on how much stick a corner cost you.
4. **Lap wrap.** After the eighth gate the lit ring should return to gate 1 and the goal row
   should read 8/24 — **not** "finished". This is the lap path, and it is the one thing the
   extraction could plausibly have broken.
5. **Intensity 4 — the pass this branch exists for.** A median lap must contain **three**
   corners that cost speed, one of them a hairpin taking you to roughly a third of top speed, and
   a couple of long straights to rebuild on. Confirm the trade is real and readable: feeding in a
   LITTLE more stick than the corner needs should visibly cost you speed on the exit straight,
   and a smooth minimum-stick line should beat a brake-and-pivot one everywhere except the
   hairpins.
5b. **The graded ramp is the new thing to judge**, and it is a vessel change — verify it in
   freestyle too, per `RHINO_RAMP_BOOST.md` step 3a. If the slope feels too forgiving, the dial
   is `straightnessGraceBand` (down toward 0.3); too punishing, up past 1.0.
6. **AI.** Add an AI and watch it complete **more than one lap** — the extraction bug above.
7. **MPPM two clients.** Both peers see the same circuit; a client's gate reports are credited
   (its goal row advances) and neither peer can be credited twice for one crossing.
8. **Regression — Switchback unchanged.** Launch Switchback: 20 gates in an open chain, Dolphin
   only, same feel as before. Its scene, its card and its 400-seed test suite are untouched.

## 9. Known limitations / follow-ups

- **Not editor-verified.** Everything above §8 is asserted by static analysis, a real
  out-of-editor **compile** of the whole racing set AND the vessel-side change against stubbed
  packages, a 2400-circuit offline run of the shipped generator, and a 21-test edit-mode suite
  compiled and run under a stub harness. Nobody has flown it, and there is no Headlong entry in
  `Docs/UNITY_VERIFICATION_CHECKLIST.md` yet, so the first-flight check is still unrecorded.
- **The AI has never been tuned for a circuit.** It inherits Switchback's approach/commit
  distances (260/300/220), which were sized for a Dolphin at 347 u/s. A Rhino at 840 arrives
  ~2.4× faster (the original note said 3.5× at the pre-retune 1200) and those numbers are very
  likely too short. The graded ramp helps here for free —
  an AI that steers now sheds speed rather than carrying full ramp into a corner it cannot
  make — but it is not a substitute for tuning the distances. *(2026-10-16: this bullet assumed
  the AI ramped. It did not — `FullSpeedStraightAction` is raised only by the human input
  strategies, so every AI lap ever run flew without the ramp. See the kit bullet below.)*
- **Intensity 4's hairpins present their mouths ~74° off the arrival line**, because a gate faces
  its corner's bisector and that is half of a 149° turn. The mouth was widened (40 → 46) to
  compensate; whether that is enough is a play-test question, and widening it further is the
  lever. Aiming the gate at the inbound line instead was considered and rejected: it only moves
  the problem to the exit, since no single axis can be within 50° of both legs of a hairpin.
- **The Rhino's ramp gained a Time endpoint after this mode shipped, and the corner table was
  not re-derived.** Broadside's first playtest filled the Rhino's `(open design slot)` Time row
  with **Ramp Spool** (`accelerationPerSecond` ×2.5 at level 10, ×0.5 at −5 — the multiply was
  already in `RampBoostActionExecutor`, only the asset was flat). It does **not** move
  `maxBoostMultiplier`, so **every speed and every corner radius in §4 and §6 is unchanged** —
  `HeadlongCircuitSettings` is cut against `SpeedAtStick`/`CornerRadiusAtStick`, which read the
  ceiling, not the wind-up. What *does* change is how much of a straight a pilot converts: at
  Time 10 the ramp reaches top in 2.1 s instead of 5.2 (pre-retune; at 840 u/s it is ~1.4 s
  instead of ~3.6), which makes this mode's short legs pay
  more than the circuit was tuned against. Headlong's card authors no Time row, so nothing moves
  at rest today — but the comeback system can hand a trailing Rhino element levels, and it now
  reaches this ability where it previously reached nothing. Worth a play-test before anyone
  authors a Time row here.
- **2026-10-16 Rhino kit — needs a playtest.** Three changes reach this mode. (1) **The AI now
  ramps**: `RampBoostAIPolicySO` (`RhinoAIBoostPolicy.asset`) ramps on a straight that pays the
  wind-up back, brakes on the ramp to a corner speed and lets go at sharp corners
  (`AI/AI_BOOST.md`, Ramp), so AI lap times change completely and the approach/commit distances above are
  now load-bearing rather than theoretical. The AI also swings the sword (`SwordfishSwordAutopilot`),
  so it now interferes with a rival's line. (2) **Momentum** (Time L5) — above 588 u/s (70% of
  840) danger prisms cannot drain the Rhino. The card authors no Time row, so only the comeback
  levels or an omni Surge (+2 levels) can reach L5 here; it matters only where a danger prism sits
  on the line, e.g. a rival's Mass-L5 Danger Afterimages. (3) **Afterimages** — for 5 s after an
  energized blade goes out the sword lays prisms in its own shape, which puts new mass on the
  circuit. Fly a 4-Rhino race (AI included) at intensity 4 before re-deriving anything.
- **The mode does not read the boost state anywhere.** The whole design rests on the pilot
  choosing to hold it, and nothing on the HUD says whether they still have it beyond the speed
  itself. A "boost held" streak readout is the obvious next thing and is deliberately not here.
- **`Tools/Build/author_switchback_assets.py --check` fails on two files** (`ArcadeGameSwitchback.
  asset`, `MinigameSwitchback.unity`) for reasons that **predate this branch** — the shipped
  scene was re-saved by Unity (fileID renumbering, `GlobalObjectIdHash`) and the card gained
  `CallToActionTargetType` from `fe92c813`. This branch repaired that script's script PATHS after
  the refactor but deliberately did not re-author those two files.
