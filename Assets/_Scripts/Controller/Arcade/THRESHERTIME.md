# Thresher Time — the Thresher-only target race

> `GameModes.ThresherTime = 66`. A closed loop of gates is cut through the cell and every pilot flies
> **two laps** of it in order; the first **domain** whose **lead runner** clears the last gate of the last lap
> wins, on finish **time** (golf). Grizzly Time's shape (itself Redline's on Headlong's solver), cut against the
> Thresher's sling. The hull: `R_VesselActions/THRESHER.md`. **Since 2026-11-07 the rings are the gates again**: fly
> through each in order (your next one lime), threaded by the hull or the ball (Garrett, 2026-10-19;
> `IRingThreadProbe`, THRESHER.md §5b). Yash, after flying the nests: "I dont wanna break anything in here, just pass
> through waypoints, and win the track". The nests of §0 (2026-11-04 to 11-07) stay in the code behind
> `nestsAtGates`, authored OFF; the places (§0's plants and creatures) stay on.

> **Since 2026-12-09 the lap is CLUMPS OF RINGS ACROSS THE CELL** (Garrett: "thresher and tiger moth have abilities that
> are fun for covering large distances at once. their time arcade maps at all intensity levels need to be designed to
> send players across the cell to different clumps of rings"). Section 00 below. Sections 1 and 3 (Headlong's octagon,
> the corner ladder) are the record of the circuit it replaced.

## 00. Clumps across the cell (Garrett, 2026-12-09)

The octagon's legs were 470 to 610 u, so the Thresher's best move (an aimed launch, x4.8, up to 2,299 u/s, carrying about
1,450 u above cruise before it bleeds out) was always thrown wide of the next corner. Now a lap is three or four CLUMPS on
opposite sides of the cell, and every leg between two clumps is a crossing of the cell.

- **A crossing** runs 1,000 to 1,540 u from the clump's last ring to the next clump's first: 8 to 12 s at the 125 u/s
  cruise, about a second after an aimed launch. Every crossing is more than twice a ceiling sling's 90 % bleed (404 u),
  so the boosted launch, not the plain sling or the cruise, is the way across.
- **A clump is a hairpin round one point.** Its three rings stand on an arc about the clump's centre, tangent to the
  crossing that arrives and to the one that leaves, so the arc turns the flight from one crossing onto the next. Plant at
  the centre, swing through the rings, and the last ring already faces the next crossing: let go there. A pilot who never
  slings flies the arc at cruise (every corner at least 1.6 times the 60 u cruise circle).
- **The ladder:**

  | | I1 | I2 | I3 | I4 |
  |---|---|---|---|---|
  | Shape | triangle, 3 clumps | triangle, 3 clumps | tetrahedron, 4 clumps (leaves the spawn plane) | tetrahedron, 4 clumps |
  | Hairpin radius | 260 u (holds a ceiling sling, 229 u) | 210 u | 180 u | 150 u |
  | Wander off the shape | 8 deg | 14 deg | 12 deg | 18 deg |
  | Mouth | 96 | 72 | 58 | 46 |
  | Rings a lap / a race (2 laps) | 9 / 18 | 9 / 18 | 12 / 24 | 12 / 24 |
  | Crossings (400 seeds) | 1,094..1,222 u | 1,150..1,381 u | 1,074..1,417 u | 1,001..1,540 u |
  | Hairpin legs | 245..268 u | 188..221 u | 164..190 u | 129..162 u |
  | Lap (median) / race | 4,985 / 9,970 u | 4,986 / 9,972 u | 6,470 / 12,940 u | 6,423 / 12,845 u |

  The octagon's race was 9.4 to 10.4 k u at every rung, so I1 and I2 are the same length and I3 and I4 are about 25 %
  longer at cruise; most of the extra is crossing, which a launch flies in a second.
- **Ring 0 is on the spawn pole** (every pilot on the equatorial spawn ring is the same distance from it), the lap's
  orientation is spun by the seed, and every mouth stays inside the shell (measured [700, 1016] u against [480, 1060]).
- **The Belfry rides on top unchanged, except for one rule:** a mace hangs only over a leg of at least
  `ThresherBelfry.MaceMinLeg` (400 u), so the maces swing across the crossings and never inside a hairpin, and "every
  other straight" (I2) counts crossings. Per lap: I2 2 maces, I3 4, I4 8 (two a crossing); moving prisms at most
  45 / 82 / 128 / 448, the same 448 at I4 as before. The I4 garden ruins stand on the crossings (a hairpin leg is under
  Spearline's 380 u minimum), the closing crossing bare: 254 to 760 standing prisms a lap.
- **The race length is the course's.** `ThresherTimeCourseSource.AuthoredGateTarget` answers laps x
  `ThresherTimeCourse.RingsPerLap` (18 / 18 / 24 / 24); `thresherTimeGateTarget` (16) sized the octagon and is only the
  pre-race placeholder now. The comeback rate (0.45 a gate) was sized on 16, so a quarter-race deficit now buys a little
  more (5-6 gates, 2.3-2.7 levels).
- **Code.** `ThresherTimeCourse.Build` and `ClumpSettings` (pure); `ThresherTimeCourseSource.Build` calls it. The octagon's
  `ForIntensity`, `GatesPerLap` and `BaseRadius` are gone; the card art harness and the sight-line audit lay the clump lap.
  Tests: `ThresherTimeCourseTests` (closed lap, pole, shell, mouths apart, every crossing crosses the cell to a clump of its
  own, hairpins flyable at cruise and tightening, rings face the flight, ladder, determinism, the Belfry's maces on the
  crossings and its budget), `ThresherTimeRuinsTests` (ruins on crossings only). All of them, with `ThresherBelfryTests`,
  run without Unity: `bash Tools/Build/thresher_time_course_harness/run_tests.sh --self-test` (37 tests, five negative
  controls).
- **Not done.** Never flown. The AI flies gate to gate as before and its trained launch policy
  (`ThresherAIBoostPolicy_ThresherTime`) was fitted on the octagon; it relearns automatically on the new lap.
  `Tools/Build/thresher_time_sim.py` (the offline race model the Compute evaluator uses; Compute is paused) still models
  the octagon. The card art PNG was not re-rendered. What to look for when it is flown: do you plant at a clump and
  launch across, or cruise the crossings? Is a crossing at cruise long enough to feel like a penalty (it should), and
  does the I4 race land near the octagon's times or longer?

## 0a. The Belfry: a clockwork course (Yash, 2026-11-07)

> "can't we make the time game of thresher different, it should be about the time element"

The fleet's Time is rate and mobility (`Docs/ElementalAbilitySystem/ARCHITECTURE.md`), and the Thresher's Time makes its
spin wind up to launch speed sooner (the Plant). So the course runs on a clock, and winding up sooner is catching a window
a slower pilot misses. Nothing about the vessel changes: the clock is the track's (`ThresherBelfry`).

- **Every ring swings.** A ring hangs on a chain from a pivot further out from the cell's centre and swings across the
  flight line, in its own mouth plane. At the middle of its swing it is exactly on its gate. It is still the gate:
  thread its live mouth to clear it, your next one lime, and the objective arrow follows it. The AI flies at the ring
  where it is (`ChooseAIGate`).
- **Maces** (a chain and a morning-star head: a core and six spikes) swing across the straights. Each head crosses the
  line at the middle of its swing and clears it, head and hull, at either end. That gap is the window.
- **Shutters** (I4): two danger bars slide across every mouth on their own beat. They never meet: at their closest
  each stays 15% of the mouth's radius out from the middle.

| | I1 | I2 | I3 | I4 |
|---|---|---|---|---|
| Ring chain / swing / period | 200 u / 12° / 9 s | 190 u / 20° / 7.5 s | 175 u / 28° / 6 s | 160 u / 34° / 5 s |
| Ring sweep across the line, top speed | ±42 u, 29 u/s | ±65 u, 55 u/s | ±82 u, 90 u/s | ±89 u, 119 u/s |
| Maces | none | 1 on every other straight, plain | 1 a straight, danger head | 2 a straight, swinging against each other, danger heads |
| Shutters | - | - | - | danger bars, 3.5 s beat |
| Moving prisms | ~40 | ~100 | ~160 | ~450 |

A ring's top speed stays under the Thresher's 125 u/s cruise at every rung, so a ring can always be chased down.
Everything is a closed-form function of the course and the SERVER clock (Switchback's movers' pattern), so every peer
lays and poses the same prisms and nothing is replicated. A broken chain link, mace or shutter bar grows back 6 s later
where its part now is (`belfryRegrowSeconds`). Authored by the generator (`belfry`, `belfryPrismPrefab`); tests:
`ThresherBelfryTests` (the rest pose is the gate, the swing stays in the mouth plane, the ladder only climbs, a ring can be
chased, maces cross the line and clear it with a negative control, shutters stay in the mouth and never shut, closed
form, the budget).

**The AI reads the clock** (`AI/ThresherBelfryAI.cs`, plan step `time-arcade`, 2026-11-07):
- **It leads the ring.** It solves for the time it reaches a swinging ring (`|Bob(now + tau) - p| + turn cost = v tau`,
  one root because the ring is slower than the pilot, found by bisection on a bracket that provably holds it) and aims
  where the ring will be then (read one frame back, as the race scores it). Far out the aim fades to the gate; inside
  135 u the solved arrival is latched so the aim holds still. `ChooseAIGate` hands the race the led gate, so the
  sling's aim follows it too. The turn cost is measured to where the pilot is already heading (last frame's aim), not
  to the gate. **With an aimed launch coming (planted, launch view up) it leads for the launch**: the next move is a
  straight shot at the config's boost times its exit buff (4.8 x 2) over the orbit's speed, so the solve takes that
  speed and no turn (the spinning nose is not a turn). A plain let-go (no launch view) leaves on the tangent at the
  orbit's speed, and is led as flying. Speeds are converted to the Belfry clock's
  seconds by `Time.timeScale` (the clock is the server's real time; hulls move in game time).
- **It ducks danger maces.** A mace swings in the plane square to its straight and never comes more than its head's
  reach below its hang point, so a pilot whose path meets a head on its way through steers for the point 30.5 u below
  the hang point AT the mace's plane (`AIEmergencySteerFor`), clear of the head and chain at every angle; the straight
  path there crosses the plane the full 30.5 u down however late the threat is seen. Past the plane the point runs 20 u
  ahead of the hull (`belfryAIDuckCarrot`), so it is never behind it. Plain (I2) maces are not ducked
  (`belfryAIDodgePlain`). A level's timing error on a mace's beat is 0.60 / 0.35 / 0.15 / 0.03 s, Easy to Legendary;
  the rings' error is the race's own handicap.
- **Why lead at all:** a ring slower than the pilot can be chased, and with a perfect nose chasing hits it. But the
  AI's nose lags (turn rate grows with the angle off) and an aimed launch is flown straight, and then the chase misses.
  Offline (32 phases a rung):
  - lagging nose, led: 32/32 at every intensity, median miss 0.2 / 0.6 / 1.7 / 4.9 u (I1-I4); chased: 12/32 at I4;
  - aimed launch led for the launch, flown on the hull's real profile (boost x exit buff, easing back to cruise at
    1.5/s): 32/32, median 0.4-1.4 u; led for the orbit's speed with the spinning nose (the first build, caught in
    review): 8/32 at I4.
  `ThresherBelfryAITests` holds each, with its negative control.
- **Known limits** (from the review, not fixed): the launch is led from where the hull is, not from the point on the
  circle it will leave from; during the Thresher's hit-stop (time scale 0.05) the clock-scaled speed falls under the
  ring's and the solve may pick a far root for those few frames; a mace threat first seen inside the last 20 u before
  its plane cannot be dived under (the hull cannot drop 30 u in 20 u).
- **Raced in Unity, 2026-11-07** (the A/B soak, `-ttSoakBelfryAI 0|1`, same courses, seeds 7001-7003, 3 races a rung,
  time scale 1; every race finished in both arms; `Logs/tt_belfry_ab.jsonl`):

  | | median s, off -> on | mean s, off -> on | off-ring deg | Belfry broken | ducks |
  |---|---|---|---|---|---|
  | I1 | 96.5 -> 88.8 | 101.8 -> 85.6 | 5.1 -> 5.5 | 0 -> 0 | 0 |
  | I2 | 126.5 -> 119.8 | 128.8 -> 119.7 | 4.6 -> 5.6 | 112 -> 87 | 0 |
  | I3 | 146.3 -> 148.0 | 138.7 -> 141.8 | 6.8 -> 5.0 | 215 -> 149 | 5 |
  | I4 | 215.7 -> 217.8 | 245.6 -> 202.8 | 6.3 -> 4.8 | 980 -> 886 | 23 |

  Faster at I1-I2 in every measure; even at I3; at I4 the median is even but the mean and the worst race (330 -> 241 s)
  are better. Three races a rung is a small sample. **What it leaves:** I4 still breaks ~890 Belfry prisms a race - the
  AI flies through the ring's centre while the I4 shutters sweep across it, and it does not time them yet. That is the
  next lever (wait or arrive on the shutters' open beat), and I4 is still about twice the pre-Belfry 111 s.
- The AI numbers are authored by the generator (`BELFRY_AI_FIELDS`, checked equal to the C# defaults).

## 0b. Garden ruins round the line at I4 (Yash, 2026-11-24)

The update Spearline got (SPEARLINE.md §2a), here: at intensity 4 the legs between the rings run through the ruins of
old flora gardens. Decoration only: plain prisms with the game's own rules (a hull, the ball or a blast breaks them,
nothing grows back), and nothing reads or writes a vessel. No ruins at I1-I3.

- **Spearline's generator is called, not copied.** `ThresherTimeRuins.Lay` hands `SpearlineRuins.Lay` this course's
  eight gates. One ruin to a leg, the seven kinds taking turns (pergola, flower head, vines, a wall with a doorway, a
  tunnel, a 3D maze, a turning wheel); the leg that closes the lap carries none; only legs of 380 u or more.
- **The Belfry's clearances.** The rings swing here, so the numbers are this mode's (`ThresherTimeRuins.ForIntensity`):
  - the clear lane is **140 u** (Spearline's is 60): the I4 ring swings 94 u from rest, plus its 46 u mouth, so the
    line between any two poses of a leg's rings stays open by a mouth's width;
  - no ruin prism within **140 u** of a ring's mouth at rest (Spearline's 120 + 20), which leaves at least 40 u to a
    ring at any point of its swing.
- **Out of the maces' way.** A ruin prism that would stand where a mace swings is not laid, and a wheel that would
  turn through one is left out whole, so a danger mace is never hidden inside a ruin.
- **Colours.** One domain colour a ruin, Jade, Ruby, Gold in turn (`ruinDomains` on the controller; empty = Blue), so
  they read apart from the Belfry's Blue rings, chains, maces and shutters.
- **The wheel** turns at 25 deg/s, posed every frame off the Belfry's shared clock, so every peer sees the same angle.
  It is the only ruin that sweeps the line (its hub and the gaps between its spokes are open).
- **How much.** Measured headless on 12 seeds: 830 to 1,190 standing prisms a lap on all seven legs (the Belfry itself
  is 448 at I4); about 20 to 80 a lap are left out for the maces. A wheel was laid on 6 of the 12 courses.
- **Code.** `ThresherTime/ThresherTimeRuins.cs` (pure), `ThresherTimeController.Ruins.cs` (the hook: `LayRuins` after
  the Belfry is raised, `TickRuins`, `ClearRuins`). Tests: `ThresherTimeRuinsTests`.
- **Not done.** Compiled and tested outside Unity only (§7); nobody has seen it. The AI does not know the ruins are
  there: it flies its line, which the lane keeps clear, but a planted orbit swings wide of it. The frame cost of the
  extra prisms at I4 is not measured.

## 0c. Fun pass, on paper (PLAYBOOK step 1; 2026-12-01)

Nothing in the mode changed in this pass: it is the one Thresher game that has been raced in Unity, and its numbers
are Yash's own. This is the scoring, and what to look for.

The Thresher's Time ability is the **Plant** (brake, pivot, launch; Time scales how fast the spin winds up, x1 to
x1.75) and, at Time 5, **Anchor Ward** (danger prisms cannot drain a planted Thresher). Scored 0-10 on the six
dimensions of `Docs/AI_SYSTEM/TIME_GAME_FUN_SCORES.md` (it scored 6 / 7 / 7 / 5 / 4 / 4 on 2026-10-27, before the
aimed launch, the Belfry and the ruins):

| Verb | Flow | Ladder | Feedback | Rivals | Fairness | Fun | Floor |
|---:|---:|---:|---:|---:|---:|---:|---|
| 7 | 7 | 6 | 5 | 6 | 5 | 6.0 | 5 Feedback, Fairness |

- **Verb 7.** The sling wins: an AI that launches aimed won every race of section 4's table, and the cruise-only
  seat cleared 6 to 15 of 16 rings. The Belfry makes winding up sooner worth a window.
- **Ladder 6.** The AI's median with the Belfry is 89 / 120 / 148 / 218 s at I1-I4 (section 0a): three even steps and
  then a jump. At I4 it flies through the shutters and breaks about 890 Belfry prisms a race.
- **Feedback 5.** The toasts are Redline's race beats. Nothing marks a clean thread or a launch.
- **Rivals 6.** The AI raced and finished every rung in Unity. It still does not time the I4 shutters.
- **Fairness 5.** People finished I1 (Garrett, 64.6 s), I2 (106.1 s) and I4 (Shombith, 120.1 s) before the Belfry.
  Nobody is recorded on the Belfry or the I4 ruins.

**The ladder with the standard element ladder.** I2 starts every hull at Time 5: the spin winds up 1.375 times as
fast, and Anchor Ward is on. Anchor Ward does nothing until there is danger on the course, which is I3 (danger mace
heads) and I4 (the shutters, two maces a straight). So the top two rungs ask for the one thing the upgrade gives:
plant beside the ring, where the danger cannot drain you, and launch through on the open beat. Whether a pilot finds
that is the thing to watch at I3.

**About 90 seconds a rung.** Two laps is 89 s for the AI at I1 and near a person's times at I1 and I2. I3 and I4 run
long for the AI (148 and 218 s) because it ploughs the danger; a person's time on the Belfry is not known. Nothing was
changed: the levers, if I3 and I4 prove long for a person too, are the lap count (`thresherTimeGateTarget` 16, two
laps of eight rings; one number for every rung today) and the shutters' gap (`ThresherBelfry`: each bar stays 15 % of
the mouth's radius out from the middle when shut, a 14 u gap in the 46 u mouth). An unmerged branch,
`claude/thresher-time-upgrade-624536` (2026-11-11, "the Carillon"), widened that gap among other things; it was never
flown.

**What to look for when it is flown:** I1, does a first lap read (the lime ring, the arrow, the gentle swing)? I2, is
a sling worth it against the 55 u/s ring? I3, do you plant by the danger maces? I4, is the shutter gap threadable on
the beat, and is the race near two minutes or near four?

## 0. Targets: a nest to break at every gate (Yash, 2026-11-04)

> "It should not have rings, it should have objects that it can break as target, and then move to another object
> ... I definitely want the Intensity 4 of Thresher's time game to be intensely hard and rewarding as possible."

**The loop.** The rings are still the course (the objective arrow, the race toasts, the AI's steering read them),
but they are hidden (`RaceGateRing.SetVisualHidden`). At each one stands a **nest** (`ThresherTimeNest`): a core of
blocks inside a cage of plates. Break any core block - the ball, a chain cut, a charged blast, a ram, a Mass Mode
steal all do - and the whole nest bursts. A gate is cleared by the pilot whose next gate it is passing within the
**credit radius** of an open nest: beside it as it broke, or through its wreck before it grows back
(`ThresherTimeNest.PassesNear`, `ThresherTimeController.ThreadsGate`). It grows back after the **regrow** time,
once no hull is inside it. The metric is still `SwitchesThreaded` and the scoring rule, turn monitor, toasts and
comeback are unchanged, so the card stays a Time game (`ModeGenre`).

**Your target is ringed in lime** (Yash, 2026-11-07: "very hard for me to find out the target"). Eight blue nests
look alike, so the one that is YOUR next gate shows its ring again, round the nest, in the lime every gate race uses
for "yours next". It blooms in when it becomes yours and withers out when you clear it; every other ring stays hidden
(`ThresherTimeController.OnLocalNextGateChanged`, `RaceGateRing.SetVisualShown`). It is drawn on your machine only,
like every gate race's lime ring. The ring's mouth (96 / 72 / 58 / 46 u at I1-I4) is wider than the nest at every
intensity and well inside the credit radius, so the mark tells the truth: fly through it and you ram the core, or,
once it is open, you clear the gate. The objective arrow still points the way to it.

**The Thresher's way through a nest** (THRESHER.md §2-2a): plant beside it and orbit, so the chain sweeps the cage,
slicing plates and banking energy in the ball; then let go and hit the core with the charged ball, whose blast
(45 u at rest, 180 u at 30 slices) opens it. A ram through the cage works too, slower and through danger plates.

| | I1 | I2 | I3 | I4 |
|---|---|---|---|---|
| Core | 7 x 6 u blocks | 3 x 5 u | 1 x 5 u | 1 x 3.5 u |
| Cage | none | 2 rings, plain | 3 rings, every 3rd plate danger | 4 rings + 2 latitude rings, shielded, every 4th danger, a danger halo across the approach |
| Prisms a nest | 7 | 37 | 49 | 110 |
| Credit radius | 320 u | 280 u | 240 u | 200 u |
| Regrow | 3 s | 3 s | 2.5 s | 2 s |

Short regrows and a tight radius at the top make I4 a race to break your OWN nest, not to follow someone through
theirs. **Reward:** a crystal sits in the core of every third nest (`crystalEveryNthTarget`, the crystal manager's
course keys, Switchback's seam), so cracking it open and flying through its heart takes it.

Authored by `Tools/Build/author_thresher_time_assets.py` (the controller's target block in the scene, the card and
preview text). Tests: `ThresherTimeNestTests` (core first, the armour ladder, the budget, closed form, the credit
rule with a negative control).

**Plants and creatures: each intensity is its own place, grown by the cell** (Yash, 2026-11-04: "some floras to
destroy, some faunas to kill", and "never break Garrett's rule"). The mode lays no plant and no creature. It picks
which cell each intensity races in, Serpentine's and Tollway's way, and that cell's own spawner grows them under the
locked ecology law (`Docs/claude/ECOSYSTEM_DESIGN_PRINCIPLES.md`):
- plants roll Jade, Ruby or Gold;
- creatures take the cell's controlling colour;
- everything blooms in and withers out, and nothing has a timer.

A pilot meets them with the kit as it is (a mode never changes the vessel). A **rival-coloured** plant or creature is
a target: the ball, the chain or a blast takes it apart, and its heart is a crystal, which feeds the element bars. One
in **your own colour** is a bumper your ball bounces off. So the gates never depend on a colour roll: the nests are the
gates, and the living things are the hazards and the rewards along the line.

| | I1 Shallows | I2 Kelp Line | I3 Hunting Grounds | I4 The Thicket |
|---|---|---|---|---|
| Plants | 8 Spire | 8 Spire, 4 Gyroid | 10 Cacti, 6 Gyroid | 14 Cacti, 8 Spire, 6 Gyroid |
| Creatures (live cap) | tadpoles 10 | tadpoles 14, brittlestars 6 | sharks 3, piranha 10, tadpoles 10 | sharks 3, piranha 12, brittlestars 4, tadpoles 6 |

The plants grow in the shell the course is cut through (480-1,080 u of the 1,200 u membrane), so they line the
track. Every config is an existing one copied with only its name and numbers changed, re-read from its source on
every run. No other mode's cell, plant or creature is touched:
- the cell and spawn profile are Skim Race's;
- the creatures are Serpentine's four;
- the plants are Tollway's networked court species (Spire and Cacti at a 40-prism budget).

The files are in `Assets/_SO_Assets/Cell Configs/Thresher Time Cell/`, and the scene's Cell is `IntensityWise`. The
plants replicate (`NetworkSynced`). The creatures are as networked as every creature in the game today, which is not
at all: no fauna config has `NetworkSynced` on yet. So each peer grows its own, as it already did in the Skim Race
cell this mode used before.

**AI.** No AI change: the gate-race steering already flies at the ring's centre, which is the core, and the hull's
ram breaks it; the sling AI keeps slinging. Whether it breaks nests well is for the soak to measure
(`ThresherTimeSoakRunner`), and the Thresher's Time genome has to be learned again on the new mode
(`Docs/AI_SYSTEM/AI_PLAN.md`, step `time-arcade`).

## 1. What the mode is asking

The Thresher cruises at **125 u/s** at full throttle (`DefaultMinimumSpeed` 15 + `DefaultThrottleScaler`
110 on `Thresher.prefab`) and turns at a flat **120 °/s** — `RotationThrottleScaler` is 0, so the
rate never grows with speed and the circle grows in proportion to it: **60 u** at cruise.

Everything past cruise is **slinging** (THRESHER.md §4–§4a, §5a). Pull LT all the way and the ball
stops and plants; the ship hooks onto an orbit round it and the orbit spins up; RT is the chain's
rigidity, and pulling it winds the orbit in, which spins it up further by angular momentum
(`ThresherChainSolver.StepElasticRadius`: the orbit's speed scales by old radius / new radius). Let
go and the hull leaves the circle at the orbit's speed. The orbit is clamped by the BALL's ceiling,
`maxBall × gameCruise / sandboxCruise` = 2600 × 70 / 380 = **479 u/s** (`ThresherConfig.asset`), so
that is the sling's top speed — nearly four times cruise.

Measured with the **shipped solver** at `ThresherConfig.asset`'s analog dials (the scratch harness
of §7, 60 Hz, planting from a 125 u/s tow; "carried" is the distance the release covers above
cruise while it bleeds back down):

| how the sling was wound | release speed | its circle | carried above cruise |
|---|---|---|---|
| rigid plant (RT held), let go at 0.5 s | 136 u/s | 65 u | ~0 |
| rigid plant, let go at 1 s | ~230 | 110 u | 58 u |
| slack orbit 1 s, then RT wound in for 0.6 s | 270 | 129 u | 88 u |
| slack orbit 2 s + wind-in | 362 | 173 u | 143 u |
| slack orbit 3 s + wind-in | ~451 | 215 u | 192 u |
| the ceiling (`SlingCeiling`) | **479** | **229 u** | ~200 (236 analytic, without the ball's tug) |

**A sling is the hull's OWN momentum, not a push.** The Thresher flies the vector flight model,
whose grip snaps momentum onto the nose every frame outside a drift, so — unlike the Grizzly's
world-space blast launch, which the turn rate never sees — the hull turns ALL of a sling at its 120
°/s, on a circle that grows with the speed. And the throttle's step pulls the speed back to cruise at
`LERP_AMOUNT` **1.5/s** (`VesselTransformer.cs`; the towed ball's tug makes it a little faster — a 452
u/s release is at ~192 u/s a second later). So a corner is one question:

> **How much sling is this corner worth?**

A corner wider than the full-sling circle (229 u) keeps a ceiling sling; a tighter one throws it
wide, and the pilot either lets the sling bleed before the turn-in or **turns the corner by planting
at it** — a plant is itself a corner (a rigid plant had swung the hull 155° half a second after the
pull) and the next sling. The orbit is time not spent going round the track: a three-second wound
sling buys ~190 u of excess, so **a sling pays as a CORNER, not on a straight** — the skill is
planting where the course turns anyway and letting go on the next leg's line.

**Intensity is how many corners a lap asks that question at.** Measured over 400 seeds, the median
lap (`ThresherTimeCourseTests`; percentages are of the 479 u/s top speed via
`FastestSpeedForCorner`):

| intensity | corners that cost sling | hardest corner | 2nd | 3rd | mouth radius | lap |
|---|---|---|---|---|---|---|
| 1 | **0** of 8 | 321 u · 100% | 387 u · 100% | 487 u · 100% | 96 | ~4.7 k u |
| 2 | **1** of 8 | 161 u · **71%** | 314 u · 100% | 363 u · 100% | 72 | ~4.9 k u |
| 3 | **2** of 8 | 136 u · **59%** | 149 u · 65% | 306 u · 100% | 58 | ~5.1 k u |
| 4 | **3** of 8 | 101 u · **44%** | 118 u · 52% | 201 u · 88% | 46 | ~5.2 k u |

A two-lap race is ~10 k u: about 80 s at cruise (three laps, ~15 k u, until 2026-10-26). How much under that a good slinger gets is the
open play-test question (§8).

## 2. What the mode does NOT add

No new ability, no cell of its own, no new scoring metric, and **no circuit generator**. It reuses:

- `ScoringMetric.SwitchesThreaded` (9), the `BestByDomain` fold, the goal-stack row, the objective
  icon — all keyed on the metric. `ModeGenre` needs no row (a race metric is the Time petal).
- `GateRaceScoringRuleSO` — one class, one asset per mode (`ThresherTimeScoringRule.asset`).
- `GateRaceController` and the whole gate-race platform (course broadcast, rings, crossing
  detection, owner-detects/server-records, AI steering, final scores, the shared race toasts).
- **`HeadlongCircuit`**, the shared closed-circuit solver. `ThresherTimeCourse` supplies the
  Thresher's settings exactly as `GrizzlyTimeCourse` supplies the Grizzly's; the solver is untouched.
- `RaceGateObjectiveProvider` (registered in `MiniGameHUD.CreateObjectiveProviderForGameMode`).
- The Thresher's shipped kit, untouched — **no vessel file was edited for this mode**. The Plant is the
  sling, the Winch is the wind-in, the ball smashes whatever a rival lays across the line, and the
  aimed launch's boost (×4.8, `launchBoost`, every crosshair launch since 2026-10-13) is above the ladder (§3).

## 3. The cut — Grizzly Time's octagon, against the 229 u circle

A corner's radius on this metric is `(shorter leg / 2) / tan(turn / 2)`. The Thresher's full-sling
circle (**229 u**) is within 8% of the Grizzly's full-launch circle (211 u), so the cut is Grizzly
Time's, re-measured against the Thresher's curve with the shipped solver compiled out of editor:

- **Eight gates a lap** on Headlong's **800 u** base circle, two laps a race (16 gate threadings; three laps and 24 until 2026-10-26).
- **Grizzly Time's corner profiles and `AngularSpread`s** (REDLINE.md §4: spread is the reach dial).
  Measured against 229 u they give the same 0 / 1 / 2 / 3 ladder; each level's hardest corner costs
  ≥ 8 points of top speed more than the last (100 / 71 / 59 / 44%).
- **Floors in the Thresher's own units**: `CornerFloorRadius` = 0.80 / 0.50 / 0.45 / 0.42 × 229 =
  **183 / 114 / 103 / 96 u** — every one at least **1.6× the 60 u cruise circle**, so a pilot who
  never slings (and every AI, §4) holds every corner at full throttle. The test asserts > 1.5×.
- **Legs long enough to spend a sling on**: a ceiling sling bleeds 90% of its excess over **~404 u**
  (`BleedDistance`), and the shortest leg of a median lap is 474–535 u at every level
  (`Legs_are_long_enough_to_spend_a_sling_on`), so a release is spent on its leg rather than thrown
  into the next corner.
- **Mouths are Headlong's** (96 / 72 / 58 / 46): a sling arrives at up to 479 u/s — a Rhino's pace — on
  a hull that corrects at only 120 °/s, so its lateral authority on the way in is a Rhino's too.
- **Presentation caps** (50 / 70 / 72 / 76°) each sit over the level's measured worst half-turn
  (43.5 / 67.2 / 68.2 / 73.3°). `RadialSwing` 0.42 and the lateral swing are Headlong's.

**Above the ladder — and now outrunning it (2026-10-13).** Every aimed launch (out of the crosshair
view, THRESHER.md §5a) leaves at `launchBoost` **×4.8** the orbit's speed, whatever its timing, so a
ceiling sling leaves at **2 299 u/s** (`BoostedSlingSpeed`) on a ~1 100 u circle — wider than the
1 080 u course shell, so a boosted launch is thrown wide of every corner and spent on the leg, while a
spin-cap launch (154 u/s orbit) leaves at 739 u/s on a ~350 u circle. Until that date the boost was
Time L5's ×1.6 "Perfect Release" on a 0.25 s timing window (766 u/s ceiling, 366 u circle), which the
ladder could absorb. **The ladder was not re-cut for the change** — whether the race keeps the boost,
caps it, or is re-cut is a design call (THRESHER.md §9); only the detection clamp moved. The skim boost (a rival's trail, ×5 on the 110 u/s
throttle span, 565 u/s) is the other channel past cruise; it depends on rivals, so nothing is cut
against it. Time (`spinMultiplier` ×1 → ×1.75) raises the spin-up's own cap (154 → 270 u/s) and
rate, so it reaches the ceiling sooner, not higher.

## 4. AI — cruise only, honestly

`AIPilot` writes the stick and the throttle and nothing else, and the Thresher's sling is the
**triggers** (LT plants, RT winds). **Since 2026-10-26 an AI Thresher slings the sharp corners**
(`ThresherSlingAIPolicySO`, below); everywhere else it races at cruise on the
gate-race platform's approach steering — throttle `lerp(0.2, 0.9, skill)` with skill = intensity ×
0.25, so 56 / 76 / 95 / **114 u/s** at levels 1–4 (the towed ball, its chain slack because no RT is
pulled, costs 1–10% of that in a hard turn) — on a ≤ 60 u circle. That is why every floor sits above
1.5× the cruise circle: **every corner of every level is flyable at an AI's speed**, so an all-AI
domain completes the race (the Tollway rule) — it is a cruise-pace field, not a slinging one, and a
human who slings will beat it.

- AI approach numbers are sized to that cruise circle, not the 229 u full-sling one: Slingshot's
  ratios (2.2 / 2.5 / 1.7×) on 60 u — commit **135** / lead **150** / through **100**. The generator
  asserts they sit outside the cruise circle (AIPilot has no arrive-and-stop).
- `Thresher.prefab`'s `AIPilot` is enabled (asserted). Its `boostPolicy` is **`ThresherAIBoostPolicy`**
  (`ThresherSlingAIPolicySO`, 2026-10-26). Until then it was the Squirrel's `SkimRingAIPolicySO`, inherited
  with the hull clone, which binds only a `SquirrelTubeActionSO` the Thresher does not carry, so the AI never
  slung.
- **The autopilot sling** is the design this section used to leave as the follow-up. When the ring is at
  least `plantMinTurnDegrees` (70) off the course and `plantMinDistance` (120 u) away, it presses Plant and,
  with `windWhilePlanted`, Winch. The ball stops, the ship swings round it and the rigid chain spins it up.
  It lets go once the course (the orbit's tangent) is within `releaseConeDegrees` (15) of the ring, or after
  `maxPlantSeconds` (3). Released unaimed, it leaves along the tangent at the orbit's speed (the same let-go
  as a human with no launch view; the ×4.8 aimed launch stays a human's). Both edges go through the
  REPLICATED press, because every peer simulates the chain from the presses. It is a boost policy rather
  than code in `ThresherExecutor`, so its numbers are per-mode assets the AI learning sweep can learn from
  people's Thresher races (`Docs/AI_SYSTEM/AUTO_LEARNING.md`). The course is still cut for an AI at cruise
  (every corner flyable without a sling), so an AI that slings badly still finishes.
- **The aimed launch** (2026-11-02, learned from Garrett's races). What is above is the BASE policy; in this mode the AI
  flies `ThresherAIBoostPolicy_ThresherTime`, learned from people's races by the sweep (`AIBoostPolicySO.ForMode`): it
  plants when a ring is at least 6.7° off and 115 u away, at most every 2.9 s, and, with `aimedLaunch` on, launches AIMED.
  Garrett's races show why: 85% of his planted time is the aimed launch (both triggers full), planted with the ring
  nearly ahead (4-20° off, 370-990 u away), let go after 1.2-3 s, leaving 0.05-1.3 s later within 2-10° of the ring at
  480-4,600 u/s. The AI had learned his let-go TIMING but let go unaimed, so it left along the tangent up to 63° off the
  ring at the orbit's own speed. Now, once the launch view is up (the same rule that puts up a pilot's crosshair: both
  triggers full on a spin of at least `spectateSpinRate`), the driver hands `ThresherExecutor.AimAutopilotLaunch` its
  objective every tick; the executor tilts the orbit plane onto it at the pilot's own `aimPitchRate`
  (`ThresherCameraFraming.LayAimTowards`) and the let-go, after `aimedHoldSeconds` (1.54, his median) with the aim
  within `aimToleranceDegrees` (3), ARMS the same launch with the same ×4.8 boost and exit buff. A local pilot's own aim
  always wins; the aim is the AI's believed objective, so a difficulty mistake carries over. As for a person's aimed
  launch, a remote replica sees the press only and lets go along the tangent. The plain let-go's cone is no longer
  learned from an aimed launcher (his arms read as 62.8°, his brake taps as 103°): the variant's is the base's 15°, and
  it waits `aimedHoldSeconds` first (`WantsUnaimedLetGo`), because a plant with the ring nearly ahead is inside the cone
  on its first tick and would let go before the launch view could come up.
  The solver flies any armed aim; laying the plane first is what makes the launch leave from the point where the circle
  already faces the ring, as a pilot's snap aim does, instead of kinking the flight line by the ring's tilt. Tests:
  `ThresherSlingAIPolicyTests`, `ThresherChainSolverTests.AutopilotAim_*` (with a negative control: an unlaid plane
  kinks an off-plane launch by its tilt).
- **Measured in the real game** (2026-11-02, `ThresherTimeSoakRunner`: the normal launch path, every seat an AI Thresher,
  Unity batch mode, time scale 1, I1, course seeds 7001 and 7002, two AI seats plus the host's hull handed to the AI). The
  host seat flies cruise-only: the boost policy's `requireAIPlayer` keeps it off a seat that is not an AI player, so the
  sling never runs on a hull a person hands to the AI. That makes it a free control.

  | Seed | Aimed launch ON | Aimed launch OFF (the plain let-go, today's 15° cone) |
  |---|---|---|
  | 7001 | an AI Thresher won in **77.0 s**; the other AI 11 / 16 rings, the cruise-only host 7 / 16 | the cruise-only host won in 159.6 s; the AI Threshers 1 / 16 and 3 / 16 (30-31 plants, no launch) |
  | 7002 | an AI Thresher won in **115.7 s**; the other AI 15 / 16, the host 15 / 16 | the cruise-only host won in 142.0 s; the AI Threshers 2 / 16 and 4 / 16 |

  With the aim on, each AI launched 17-26 times a race at a median 2,410-3,760 u/s, the median launch 4.1-9.6° off its
  next ring and 71-82% of launches within 15° of it. With it off, the learned plant rule (a ring 6.7° off, every 2.9 s)
  makes the AI plant at nearly every chance and orbit instead of race: worse than never slinging.

  Every intensity, aimed launch on (2026-11-02; headless 2 races on seeds 7001 / 7002, and one watched race per
  intensity in a Unity window with the AI Diagnose panel up, seed 7001). An AI Thresher won every race:

  | Intensity | Headless winner | Watched winner | Launches a race, median speed, median off the ring | Cruise-only seat |
  |---|---|---|---|---|
  | I1 | 77.0 / 115.7 s | 78.7 s | 17-26, 2,410-4,069 u/s, 4.1-9.6° | 7-15 / 16 rings |
  | I2 | 110.9 / 97.8 s | 148.2 s | 20-32, 1,790-4,098 u/s, 5.9-8.6° | 10-12 / 16 |
  | I3 | - | 100.6 s | 21-23, 4,165-4,258 u/s, 1.5-2.7° | 6 / 16 |
  | I4 | - | 110.8 s | 23-24, 3,794-3,815 u/s, 3.6-4.8° | 6 / 16 |

  People's races for scale (other courses, `LEARNED_DRIVES_ThresherTime.md`): Garrett won I1 in 64.6 s and I2 in
  106.1 s; Shombith won I4 in 120.1 s. The watched I2 race ran 37 s slower than the headless one on the same course
  (rendering and a second editor open on the PC: the AI and the chain step per frame); one race is one sample. Not raced:
  the aimed launch off at I2-I4, the variant as it was before 2026-11-02 (its 62.8° cone), more seeds. Each race is one sample; the winner is the AI, not a
  person. To run it: `Unity -batchmode -nographics -projectPath . -executeMethod
  CosmicShore.Editor.ThresherTimeSoakLauncher.Run -ttSoak "1:2" -ttSoakAimed 1 -ttSoakOut Logs/tt_soak.jsonl -ttSoakTag
  aimed -ttSoakQuit` (`-ttSoakAimed 0` for the plain let-go, `-ttSoakSeed` the first course seed); one JSON line per
  pilot per race. A run rewrites a few project and runtime-data assets (materials, `ProjectSettings`, the selected
  vessel and player count): put them back before committing.

## 5. Numbers, and where they are authored

| Knob | Where | Shipped |
|---|---|---|
| race length (laps × rings) | `Resources/EndConditionOverrides` → `thresherTimeGateTarget` | **16** (24 until 2026-10-26) |
| laps | `MinigameThresherTime.unity` → `ThresherTimeController.laps` | **2** (3 until 2026-10-26) |
| rings per lap / base circle | `ThresherTimeCourse.GatesPerLap` / `.BaseRadius` | **8** / **800** |
| corner profile, spread, floor, mouth, presentation | `ThresherTimeCourse.ForIntensity` | §3 |
| AI commit / lead / through | scene → `GateRaceController` | 135 / 150 / 100 |
| detection clamp | scene → `maxPlausibleSpeed` | **4600** (2× the 2 299 u/s boosted sling; 1600 before 2026-10-13) |
| sling ceiling | `ThresherConfig.asset` → `dials.maxBall` × `gameCruise` / `sandboxCruise` | 2600 × 70 / 380 = 479 u/s |
| spin-up cap / aimed-launch boost | `ThresherConfig.asset` → `dials.lockMax`, `launchBoost` | 2.2 (× 70 = 154 u/s); 4.8 |
| cruise / turn | `Thresher.prefab` → `DefaultMinimumSpeed` + `DefaultThrottleScaler`; `Pitch/YawScaler`, `RotationThrottleScaler` | 15 + 110; 120, 0 |
| sling bleed rate | `VesselTransformer.LERP_AMOUNT` (C# const) | 1.5/s |
| comeback rate | `ArcadeGameThresherTime.asset` | **0.3** (6 gates behind buys 1.8 levels) |
| course shell | scene → `courseOuterRadius` / `courseInnerRadiusFallback` | 1080 / 480 |

Every vessel number the cut depends on is restated as a constant on `ThresherTimeCourse` and **read
back off `Thresher.prefab`, `ThresherConfig.asset` and `VesselTransformer.cs`** by
`Course_constants_match_the_shipped_Thresher_and_its_sling` — retune the hull, the chain or the
throttle and the test names the constant that moved. (`Thresher.prefab` keys present in the prefab
are live; the cut reads none the prefab leaves to its C# initializer.)

## 6. Assets — all authored by `Tools/Build/author_thresher_time_assets.py`

The scene is cloned once from `MinigameGrizzlyTime` (controller script, field block, fresh
project-unique `GlobalObjectIdHash`es) and then adopted as committed (`arcade_mode_lib.committed_scene`).
The generator authors the card (`ArcadeGameThresherTime`, Vessels = `SO_Class_Thresher`), the scoring
rule, the toast config (`GameToastConfig_ThresherTime`, Redline's race beats, registered in
`GameToastLibrary`), the preview (`ModePreview_ThresherTime`, registered in `Resources/ModePreviewLibrary`), the
build-scene row, the always-unlocked row, both rosters (`OrganicRematchGames` + `ArcadeGames`) and the
end-condition target, and asserts the comeback rate, the lap arithmetic, the constants it shares with
the C#, the HUD provider row, the detection clamp against the boosted sling, the AI approach against
the cruise circle, the AI prefab state, the sling ceiling's dials and the toybox roster. `--check` diffs
every file. `arcade_mode_lib.VESSELS` gained the Thresher.

**Card art** is the `/cardart` COURSE-tier render (`CardBackgrounds/ThresherTime.png`): the shipped
`ThresherTimeCourse` at intensity 2 through the card-art harness, a `ThresherTime` branch of the gate
circuits' recipe in `render_card_backgrounds.py`.

## 7. Verification status

**Authored headless, not yet run in the editor** (no Unity in the session that built it).

- The course and its test file were compiled and **run** out of editor (Roslyn, against the card-art
  harness's Unity shim and a scratch NUnit shim): **14/14** over 400 seeds × 4 intensities, and the
  suite was watched failing under three mutations (turn scaler 120 → 90: three tests; level-4 profile
  swapped for level 1's: the corner count; level-4 floor 0.42 → 0.20: the cruise-circle floor test).
- The sling table of §1 was measured by compiling the shipped `ThresherChainSolver.cs` beside the
  Thresher chain harness's stubs and flying `ThresherAnalogTriggerTests`'s stand-in pilot (the same
  `Flight` model) at full-throttle cruise.

- **The I4 ruins (§0b, 2026-11-24)**: `ThresherTimeRuinsTests` compiled with Roslyn against the Spearline harness's
  shims and run, **7/7** on 12 seeds, and watched failing under two mutations (mace filter off: the mace test and its
  control; Spearline's own lane and a narrower ring margin: the lane and ring tests). The game assembly was compiled
  with Unity's own compiler arguments outside the editor (no error in this mode's files). Not compiled in the editor,
  no edit-mode run in Unity, never seen in Play.

### In-editor verification

1. **Arcade card.** Menu → Arcade: **Thresher Time** appears, clickable on a fresh account; its launch
   panel pins the vessel to **Thresher**.
2. **Launch at intensity 1, 2 players.** Eight rings bloom in a closed loop; your next gate is lit and
   the objective arrow points at it. The goal row reads 0/16.
3. **Sling a lap.** Plant (LT full), wind in (RT), let go on the next leg's line. A long slack orbit
   then a wind-in should leave at well over 400 u/s and bleed to cruise inside two seconds. At
   intensity 1 every corner can be taken with a sling running.
4. **Lap wrap.** After gate 8 the lit ring returns to gate 1 and the goal row reads 8/16.
5. **Intensity 4.** A median lap is a triangle: two near-hairpins (~100–120 u) that throw a sling wide
   and a third (~200 u) that holds most of one. Planting at the hairpins should be the fast line.
6. **AI.** Add AI Threshers: they steer and thread rings at cruise. At a sharp corner (the next ring 70°+
   off) they plant, swing round the ball and leave toward the ring. They finish the race. The Third Eye's
   readout says "planted: swinging round the ball" while one is planted.
7. **MPPM two clients.** Both see the same circuit; a client's gate reports are credited once; a
   sling at the ceiling is not read as a respawn (`maxPlausibleSpeed` 1600).
8. **Regressions.** Grizzly Time, Redline and Headlong unchanged.
9. **The ball threads (2026-10-19).** Fly past the lit ring just outside its mouth and swing the ball
   through it: the ring counts once and the next one lights. A respawn beside a ring threads nothing.
10. **Ruins (2026-11-24).** Intensity 4: each leg but the last runs through a ruin in Jade, Ruby or Gold, the lane to
    the swinging ring is open, no mace swings through a ruin, the wheel (not on every course) turns. Intensities 1-3:
    no ruins. Frame rate at I4 against before.

## 8. Known limitations / follow-ups

- **Not editor-verified.** Nobody has flown it.
- **The AI's sling is unmeasured** (§4, 2026-10-26): not run in Unity, its numbers are the design's, not tuned.
- **Whether slinging WINS is the open question.** The orbit is time off the track; the table in §1
  says a sling pays as a corner, not as a straight. If a cruise pilot who never plants keeps up with a
  slinger, the dials are the chain's (`lockSpin`, `chainRigidRate`, `maxBall`) or the course (tighter
  corners make the plant the only good line) — the ladder's reference circle moves with `maxBall`.
- **The curve is the steady-state circle at the speed held**, and a sling's speed is not held: a corner
  taken a second after the release is taken on a smaller circle than the release speed's.
- **Analog depths do not replicate** (THRESHER.md §7): a remote peer sees the sling's ball and chain
  differently during a partial pull. Gate credit is owner-detected, so scores agree.
- **No toasts of its own beyond the race beats**: `GameToastConfig_ThresherTime` is Redline's set word for word
  (halfway / lead change / home stretch / final lap / comeback). A sling-specific idle hint would need its own
  `GameToastSituation` block.
