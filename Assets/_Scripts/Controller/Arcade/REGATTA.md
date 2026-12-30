# Regatta — the arena race

> `GameModes.Regatta = 56`. Every playable hull on the same closed circuit of eight switch
> rings, with three **super-shielded rails** — one per playable domain — braided along the
> racing line. Every pilot flies **three laps** of it in order. The race ends when the first
> pilot threads the last gate of the last lap, and the **team with the most gates threaded —
> every pilot's gates, summed** — wins (§6.5). Opponent AI fly **Squirrels** until the racing AI
> can drive every hull; teammates pick their **ally AI's hulls** on the launch panel (§6). It is an **Arena** card
> (`ArenaGames`, the `ArenaLaunchPanel` vessel carousel), and the first one built for the
> whole fleet rather than for a hull.

## 1. What the mode is asking

> **What is your hull FOR, on a course everyone shares?**

A Rhino ramps to 840 u/s on a straight and pays ~3.6 s of wind-up (at rest) for every corner it
cannot hold. *(This line said 1200 u/s and five seconds before the 2026-09-25 ramp retune.)* A Manta trades Soar for yaw one trigger at a time. A Scarab's ceiling is its Time
level. An Urchin latches onto the rail in its colour and lets the cable drive at 300 u/s
through corners that cost it nothing. A Squirrel skims the same rail for the boost energy that
is its only speed. A Dolphin chains a charge into a discharge and holds 347 through a drift. A
Serpent spends charges. A Sparrow holds its afterburner and picks lines.

The rails are what makes a mixed grid a race rather than a demonstration. They are ordinary
conserved mass, laid by the Cell like any authored environment, in the three domain colours,
**super-shielded** — so no cone, gun, plate or spike removes a prism of them and a rider's speed
resource is never shot out from under them. The only thing that opens a hole is the Rhino's
**energised** sword (`RHINO_ENERGY_SWORD.md`), and a rider bridges a hole at full pace
(`URCHIN_TRAIL_RIDER.md`, `DestroyedTerrainSpeed` 300). A shield swaps the mesh and the mass,
never the collider, so ~2,000 super-shielded prisms cost **zero always-on colliders**
(`BREAKWATER.md` verified `shieldMeshCollider.enabled = true` appears nowhere).

## 2. Who can do what to the rails — the table the mode rests on

Measured off the shipped code and assets (the vessel-numbers pass that preceded this mode):

| hull | on the rail | speed source | what a rail costs it |
|---|---|---|---|
| **Urchin** | grinds its OWN colour at 300 u/s (`FriendlyTerrainSpeed`); a rival's at 20 (Time-5 Slipstream: 300) | riding, no resource | nothing; corners are the rail's |
| **Squirrel** | skims any colour: +0.1 boost per contact to ×5 → 300 u/s | skim energy, decays 0.3/s | ramming a rail prism **resets the boost** (`VesselResetBoostPrismEffect`) |
| **Manta** | flies beside it | Soar (free; costs yaw) 720 u/s | ram = slow (`VesselChangeSpeedByPrism`) |
| **Rhino** | flies beside it; an **energised** sword pops a rail prism | ramp (straightness) 840 u/s (1200 before the 2026-09-25 retune) | none, **by design** — the hull ploughs prisms aside (`RhinoPloughPrismEffect`) and ramming costs no speed ("the bulldozer ignores mass", recorded in the Time row's description since 2026-10-16) |
| **Dolphin** | skims for seed energy, not speed | charge (drift) → discharge 347 u/s | ram = slow + half the charge |
| **Serpent** | flies beside it | 4 charges × 6 s at 160 u/s, no clock regen (refills only while its wall eats its trail, 2026-10-31) | none wired |
| **Sparrow** | flies beside it | indefinite boost 135 u/s | ram = slow |
| **Scarab** | flies beside it | 216 u/s ceiling, ×1.5 at Time 10 | none wired |
| **Stoat** (on the card 2026-10-17) | flies beside it; its pair's gravity **never moves a rail** (super-shielded prisms are never admitted to `BlackHoleGravityField`) | the WARP of a held pair (orbit only since 2026-11-02): the flight clock ×2.7 (Time → ×5.6); turns scale with it, so its 72 u turning circle holds at any warp | none wired; a vessel crossing its attractor's horizon is carried out of the repulsor |

Three rails, one per domain, because `TrailFollower` keys friendly terrain on **domain**: a
neutral rail would be hostile to every rider. In a two-domain lobby the third rail is hostile to
both sides and — by the braid's symmetry — no shorter than either (Hijack's third-colour rule).

## 3. The card balances the grid — with a platform capability it introduced

Element levels are the only lever that reaches a hull's speed without touching the vessel, and
they were never applied in multiplayer: `SO_Vessel.InitialResourceLevels` is read only on the
legacy single-player launch path, every class asset authors zeros, and `ResourceSystem.Start`
seeds nothing. So the card now carries **`SO_ArcadeGame.StartingElements`** — one row per hull
(and optionally per intensity), applied in `VesselController.Initialize` on every spawn path on
every machine, shipped to clients inside the config-sync RPC because element levels are
simulated on the owning machine and never replicate. See `VesselStartingElements` (Data) and
`GameDataSO.TryGetStartingElements`. The menu clears the table so no handicap follows a pilot
home.

The table is authored by `Tools/Build/regatta_balance.py`, an offline lap-time model over the
**measured** circuits, and the honest result is this (three laps, competent pilot on the best
line, intensity 1; re-run 2026-10-17):

| hull | lever | at rest | tuned | with |
|---|---|---|---|---|
| Rhino | **none** | 17.8 s | 17.8 s | — |
| Manta | Time → Soar ×0.7..1.3 | 20.3 s | 23.9 s | Time −5 |
| Dolphin | Time → fill rate | 41.9 s | 41.9 s | rest (inert: a leg's first cycle dominates) |
| Scarab | Time → ceiling ×1..1.5 | 67.3 s | 44.9 s | Time 10 |
| Urchin | none (rail) | 48.3 s | 48.3 s | — |
| Squirrel | none (rail) | 48.5 s | 48.5 s | — |
| Serpent | Time → boost ×1.6, duration ×1.6 | 100.9 s | 58.1 s | Time 10 |
| Sparrow | Time → boost ×1.5 | 107.5 s | 73.6 s | Time 10 |
| Stoat | Time → warp ×2.7..5.6 | 98.1 s | 49.4 s | Time 10 |

**Spread 6.03× at rest → 4.13× tuned at intensity 1** (I2 3.80×, I3 3.50×, I4 3.46×; `python3
Tools/Build/regatta_balance.py`). That residual is the finding, not
a rounding: an element spans ~1.5× on the hulls it reaches and nothing at all on the Rhino, while
the fleet's straight-line speeds span 34×. Tighter corners compress it a little (the fast hulls
pay them; a rider pays nothing), which is why the ladder tightens the floors. What would close
the rest is recorded in §8 rather than faked here. The comeback system is the second balancer
in play: six gates behind buys 2.1 levels of every element, and Time is speed on five hulls.

The generator asserts the tuned spread stays under **6.1×** so a vessel retune that breaks the
grid fails the build, and asserts the measured course JSON's source hash matches the shipped
C# so a course edit cannot ship on stale numbers.

## 4. The course

The circuit is `HeadlongCircuit`, shared, cut for **nobody in particular** (`RegattaCourse`):
Redline's corner profiles (the solver's proven reach at each rung), absolute corner floors set
where the fastest hull that cannot slow instantly — the Scarab at 216 u/s, ~102 u then and ~87 u since 2026-12-29 — still makes
the corner, and mouths a step wider than Headlong's because a Rhino crosses one at 1200 u/s (sized before the
2026-09-25 retune; the Rhino now tops out at 840, so the mouths are generous for it, not tight).

| intensity | turn profile (deg) | floor | mouth | measured tightest corner | spine | prisms |
|---|---|---|---|---|---|---|
| 1 | 90 72 58 48 38 28 16 10 | 200 | 110 | 362 u | 4,828 u | 1,812 |
| 2 | 118 92 66 40 22 12 6 4 | 150 | 88 | 151 u | 5,432 u | 2,038 |
| 3 | 135 112 78 22 7 3 2 1 | 120 | 72 | 135 u | 5,887 u | 2,209 |
| 4 | 150 124 86 0 0 0 0 0 | 100 | 54 | 104 u | 5,868 u | 2,201 |

**The rails are the racing line, made of mass.** A closed Hermite spline is run through the
gates with each ring's axis as its tangent, so the spine crosses every ring plane at the centre
along its axis — which is what lets a rider thread a gate by riding. Three lanes sit 22 u off
the spine at 120°, carried on a rotation-minimising frame plus exactly **one twist per lap**, so
an inside lane on one corner is the outside lane on another and the three lanes come out within
**1.9%** of one length (measured over 240 seeds; asserted at 3%). One (6,6,8) prism every 8 u,
laid down each lane's own **closed** `Trail` (a loop has no ends to launch off — an Urchin that
stays on rides the whole race), `PrismscapeDimension.Trail`.

**The rails are flush, not overlapping (2026-10-20, Docs/ECOSYSTEM.md §49.10).** Each prism looks
down the chord to its successor, so on a bend two 6 u-wide boxes met at an angle and crossed at
their inner corners: every consecutive pair on every lane clipped (worst 0.55 u). Each prism's
LENGTH is now fitted at authoring time to its two neighbours (`RegattaCourse.FlushRailLengths`:
the longest length a pair can share and only touch, separated on the plane normal to their
chord - closed form, a few dot products per prism). The 6 u cross-section (the catch window), the
count and every pose are unchanged; the median prism keeps 99% of its 8 u, the worst 93%, and the
rails' volume drops 0.9-1.4% (517,194 / 580,342 / 627,530 / 625,649 at intensities 1-4, measured
by `Tools/Build/regatta_course_harness/run.sh` into `railVolume`). The cell's volume ladder prices
that measured volume (`author_regatta_assets.py`), never count x 288.

**The seed lives on the arena.** `SpawnableRegattaRails` (one prefab variant per circuit) lays
the rails from its own seed, and `RegattaController.BuildCourse` re-derives the SAME gates from
the same pure call off the cell's *expected* config — Skein's pattern — so rails and rings
cannot disagree, and the start line can be answered during the spawn chain. A given prefab is the
same circuit every match; the variety comes from the course pool below.

### 4.1 The shuffled course pool (2026-11-07)

Garrett, 2026-11-06: one Regatta level, no intensities, several balanced course variants shuffled.
**Intensity no longer picks the course.** `Regatta Course Pool.asset` (`RegattaCoursePoolSO`, next
to the cell configs) holds the shuffle: eight genome courses picked from the balanced archive3six pool
(2026-11-18, PR #2211; `Tools/Build/regatta_shuffle_pool.json`, written by the W3 course search). Each is
a `RegattaShuffleRails<Label>` prefab whose `courseGenome` is the whole `RegattaCourseGenome` the
real-game judge raced. Picked on five-hull imbalance (Urchin, Scarab, Sparrow, Dolphin, Squirrel),
the worse of card and L5 starts, 3 seeds: 1.13x card, 1.08x L5.

The four old circuits in the table above (Wide, Mixed, Hairpins, Tight) were deleted from the pool
and the project on 2026-11-18 (Garrett). The rows of `RegattaCourse.ForIntensity` stay in code as
the circuit an empty genome lays. **Ref1-Ref4** are four of the eight, chosen as the tightest by
five-hull spread and ordered by lap time (61-76 s). They are pool entries 0-3: the reference courses
anything that needs a stable course races. The race judge and the training harness lay entry
`intensity - 1` when they race "Regatta I1-I4" without a genome.

| step | where | what |
|---|---|---|
| draw | host, `RegattaController.DrawCourseVariant` (called once by `MultiplayerMiniGameControllerBase.OnNetworkSpawn` before the config broadcast, or earlier by the start line during the spawn chain) | `RegattaCoursePoolSO.Draw`: a pinned variant (`CourseVariantOverride`: a replay, a benchmark) wins, else a **shuffle bag** (`CourseShuffleBag`) deals every enabled entry once before any repeats and never the same circuit twice running |
| carry | `GameDataSO.CourseVariant` (-1 = none drawn), sent in `SyncGameConfigToClients_ClientRpc` (last argument before the rpc params) | cleared on every runtime reset, so each match draws afresh |
| lay | the scene's Cell, `CellTypeChoiceOptions.CourseVariantWise` (3) | `CellConfigs[CourseVariant]`; waits (on the host too) until the variant is known, so no peer latches the wrong arena; runs the same life spawner IntensityWise did |
| record | replay summary `CoursePoolEntry` (one-based), flight JSON `courseVariant` | a replay re-lays the circuit it was flown on |

An entry IS a cell config: its `EnvironmentPrefab` carries the circuit (row, seed and any per-arena
setting the course search adds) and its phase thresholds ride that circuit's measured volume, so the
course data stays where the harness and the parity gates read it. The pool's entries must be the
Cell's `CellConfigs` in the same order (`author_regatta_assets.py` checks it; the controller warns
at runtime). An entry is taken out of the shuffle with its `Enabled` toggle. A searched course
(the pool search, `Docs/AI_SYSTEM/REGATTA_BALANCE_PLAN.md`) joins as a new entry in
`regatta_shuffle_pool.json`; the generator writes its rails prefab, cell config and pool row.

**Not yet decided by this change:** the card's `StartingElements` rows are still keyed by
intensity, though intensity no longer picks the circuit they were measured on; removing intensity
from the arena launch and its per-intensity rows is the "Replace arena intensities with vessel
selection modes" work.

**The `StartingElements` rows are kept as they were, on purpose (2026-11-18).** They are still
`regatta_balance.py`'s answer over the four circuits #2212 deleted (Manta Time -5 levels; Serpent,
Sparrow and Scarab +10, at every intensity), and they do NOT track the shipped shuffle. Re-keying the
lap-time model onto Ref1-Ref4 was not done: the shuffle was picked by the real-game judge, which the
Python model disagrees with, so model rows over the refs would re-balance against the wrong numbers.
Garrett's open card recommends dropping the rows when step 5's next lever refit lands (the refit
balances the hulls on the vessels themselves). Until he answers, the rows stay, and
`author_regatta_assets.py` says so where it writes them. The real-game judge's calibration course is
Ref1 (`regatta_judge.CALIBRATION_GENOME`), so it tracks the shipped level.

**Laps are derived, not authored twice.** The arena lays exactly `RingsPerLap` (8) rings, the
end-condition target is authored once (24), and `LapsPerRace = target / 8`. A target that is not
a multiple of eight races to the course's honest length and warns.

### 4.2 Lifeforms are a course setting, off on every shipped course (2026-11-06)

A course may grow plants beside its spine and carry creatures (`Plan step: time-arena-course`, Garrett:
"lifeforms, etc."). The arena never spawns one: `SpawnableRegattaRails` prepares planting SITES per leg
(`RegattaLifeformSiteSettings`: sites per leg, offset from the spine, side window, leg window, ring clearance;
the pure `RegattaLifeformSites.Sow` keeps every site off every rail, out of every mouth and inside the shell)
and may ask its cell for a fauna corridor round the spine (`ICellFaunaCorridorSource`, adopted by the `Cell`
like a garden's beds). WHICH species and HOW MANY are the course's own spawn profile, forked from Tollway's
networked race-court plants (Spire, Cacti, Borromean; no lattice species, whose colonies grow off-site) and
Skim Race's tadpole, with counts changed only. `Tools/Build/regatta_lifeforms.py` is the one description
(catalogue, presets, search space, validation, `--self-test`); `author_regatta_assets.py`'s `LIFEFORMS` table
writes it, today `RL.NONE` on all four, so the Barren profile and the cell configs are unchanged. The offline
model sees none of this; a lifeform course is judged in the real game only. Report:
`Docs/Reports/REGATTA_LIFEFORMS.md`.
### 4.3 Course features: what the course is beyond its rings (2026-11-06, brief 10 of the balance plan)
`RegattaCourseFeatures` (on each `SpawnableRegattaRails` variant, `courseFeatures`; **empty on every shipped variant,
which is the course above, prism for prism**) is the space a course search moves beyond the ring geometry (Garrett:
"not all supershielded ... gaps ... omnicrystals ... perturb regatta in much more interesting ways"):
- **Rail sections** (`RegattaRailSection`, per leg or every leg, a share of the leg's spine arc, later entries win):
  the stretch's KIND (super-shielded as today, shielded, or plain - a plain rail can be cut by abilities, so a rider's
  stretch is contested), its COLOUR (neutral = `RegattaCourseFeatures.NeutralDomain`, no team's lane: an Urchin leaves
  its rail, a Squirrel still skims it), a DETOUR (the whole braid swings off the spine by a sine-squared bow that is
  zero at the section's ends, so every lane still threads every ring at 22 u), and a GAP (nothing laid; the lane is cut
  into OPEN trails there, because a hole inside one trail is bridged at full pace - URCHIN_TRAIL_RIDER.md "Holes").
- **Alternate rings** (`RegattaAlternateGate`): a second ring in the course ring's plane, either one counts
  (`RegattaController.ThreadsGate`, Serpent Time's pattern). The rails thread only the course ring, so it is a route
  choice. An AI takes it only when here -> ring -> next gate is shorter by `aiAlternateMargin` (decided once per gate,
  `RegattaAlternateChoice`); an attached Urchin and the Squirrel's pilot keep the course ring.
- **Line crystals** (`RegattaLineCrystals`, at most 4 a lap): crystals on the spine, laid as the crystal manager's
  course keys (Switchback Blast Run's seam), which REPLACE the nucleus crystals while on. No AI detours for one
  (`AIDetoursForCrystals` stays false; Yash's rule).
Every AI reader of the rails reads them by LANE (`SpawnableRegattaRails.LanePrisms`, `LaneDomain`, `LaneOf`), not by
trail or first-prism colour, so gaps and neutral stretches do not hand a pilot a rival's lane. The offline mirror is
`Tools/Compute/evaluators/regatta_features.py` (the port, the search space and each feature's price per hull),
held to the C# by `Tools/Build/regatta_course_harness/features.sh` (which also RUNS `RegattaCourseFeaturesTests`
offline); the report is `Docs/Reports/REGATTA_COURSE_FEATURES.md`.

## 5. The start

Everyone spawns on a ring **behind gate 0, pointed through it** (`IPlayerSpawnLine`, 260 u
standoff, 120 u ring), not on the platform's equatorial ring 1120 u out facing the centre with
gate 0 on the pole above — a grid of hulls whose cruise speeds span 34× does not want a first
corner it did not ask for.

## 6. AI

**The Stoat (on the card 2026-10-17, Yash; orbit only since 2026-11-02, `Docs/Studios/STOAT_FIELD_TRAJECTORY_PARKED.md`; OFF the card since 2026-11-17, Garrett: it will be reworked a lot, so it is judge-only in `author_regatta_assets.py` JUDGE_ONLY_HULLS, keeps its race line and is out of the polished set).** It flies the same gate
steering, and its autopilot is `StoatSlingExecutor`: it slings to turn (ring ≥ 7.84° off, ≥ 123 u away, every 0.94 s) and presses for
the warp alone while its ring is ≥ 280 u away (`aiWarpMinDistance`). In Regatta it reads those numbers through `AIModeTuning`
(`StoatSlingConfig_Regatta`, which `Tools/Build/learn_drives_from_flights.py` would write; none exists, so it flies the hull's own row). A
person flying the Stoat reads the same config. In the offline model (`Tools/Build/stoat_orbit_sim.py`, gate steering only, no race line or
rails) an AI Stoat at the card's Time 10 runs 59.5 / 60.6 / 65.3 / 93.6 s at I1-I4, among the Dolphin and the Squirrel (54-72 s and
48.5-59.5 s, `Docs/AI_SYSTEM/REGATTA_BALANCE_PLAN.md`) and behind them at I4. Opponent AI draw from the card like allies (the
Squirrel pin retired 2026-11-17); to race an AI Stoat on purpose, tap an AI chip in the launch panel (the host can pick any seat, an opponent's too), or fly your own
hull on the Third Eye's AI.

The platform's gate-race AI (two-waypoint approach, latched side) plus one override for the one
hull that ATTACHES: an AI **Urchin** flies its kit through the shared `UrchinAutopilotDriver`
(#975, the driver Skein and Hijack use), called from `RegattaController.TryOverrideAim` exactly
the way `SkeinController` calls it — Regatta's own course logic (the same `_course` ring through
the same lap-wrapping `RingIndexFor`) supplies the objective:

- **Attached, on its own rail:** every lane threads every ring (a ring's capture radius, 0.8 of a
  54–110 u mouth, always contains a lane 22 u off the spine), so the driver RIDES and aims down the
  rail's tangent — hold the throttle, let the cable drive.
- **Attached, the wrong way round the loop:** the ring threads BEHIND, so it REVERSES (the ride's
  direction is the pilot's facing) instead of riding most of a lap backwards.
- **Attached to a RIVAL's rail:** the braid puts the three lanes 22 u apart, so an AI latches
  whichever it touches. A rival's lane crawls at 20 u/s, and — unlike Skein's plain cable —
  Regatta's rails are **super-shielded**, so no spike can convert them (`PrismTeamManager.Steal`
  refuses a super-shielded prism). The driver therefore treats the crawl as always "dry"
  (`UrchinRailAssessment.IsDryCrawl`, convertible = `UrchinAutopilotDriver.IsConvertible`) and
  **Slips off** unless the ring is within `DryCrawlArc` (80 u), and it **never spikes** the rail —
  a volley there would only spend the meter. With the **Time-5 Slipstream** a rival's lane rides at
  full pace (`TrailFollower.IsCrawlTerrain` is false), is not a crawl, and is ridden.
- **A stall** (a reversal caught in the throttle deadband) is Slipped after `ParkedSeconds`.
- **The lanes are CLOSED loops**, so the rail walk wraps past the seam exactly as the ride does
  (`UrchinRailAssessment.Scan(..., loop: Trail.IsLoop)`). Skein's and Hijack's rails are open and
  walk exactly as before; without the wrap a pilot just before a Regatta lane's seam would have read
  the ring beyond it as unreachable and slipped off its own lane.
- **Free:** the platform's gate aiming flies it at the ring (no crystal detour in Regatta, below), and on a
  long, straight, lined-up shot it lays a **Track Projector** rail at the ring (`TryProjectTrackToward`).

Before this, an attached AI aimed down whatever rail it had latched — right on its own lane, but a
pilot on a rival's lane crawled at 20 u/s for the rest of the race. **Unmeasured:** after a Slip the
pilot flies back at the ring through the braid and may re-latch a rival's lane (1.5 s
`MinSlipIntervalSeconds` bounds the loop); how often an AI Urchin ends up on its own lane is a
playtest number. **Measured 2026-10-25** from 17 recorded races with an AI Urchin rival: on its own lane in 15 (300-304
u/s, won 10), on the human's lane in 2 (both I4 Hard, the only AI; within 14 u of it for 96% of the race at 42-48 u/s,
5-10 of 24 rings in 105 s). Two fixes, NOT editor-verified: a **dry-crawl cap** (`UrchinAutopilotConfigSO.MaxDryCrawlSeconds`
4 s, `UrchinRailAssessment.DryCrawlTooLong`: the arc test keeps a crawl that threads the next ring, and a rival's lane
threads every ring, so without a cap it crawled ring after ring), and a **stand-off approach** (`RegattaController
.OwnLaneApproach`: a free Urchin nearer a rival's lane than its own, within `aiRivalLaneClearance` 30 u, aims
`aiOwnLaneStandOff` 20 u past its own lane straight away from the rival point, so it leaves that rail at once). Every other hull is untouched — none attaches, and the driver finds every
control by capability. `AIPilot` is unchanged. The AI templates are
`Random`, so the bot grid draws its hulls from the card. The Manta's boost has an autopilot
drive; the Rhino's ramp did NOT engage for an AI (2026-10-14 audit: the press only comes from a human input
strategy) and is now driven by `RampBoostAIPolicySO`; every other
hull's AI now spends its boost through a per-hull **AI boost policy**
(`AI/AI_BOOST.md`): the Sparrow holds its afterburner down each straight, the Serpent stacks
pellets on long legs, the Dolphin discharges its drift charge onto the straight instead of
into the turn, and a Time-5 Scarab
Snap Dashes (below Time 5 the Scarab is already at its throttle ceiling). None of them is
Regatta-specific and none has been measured in a race yet — the claim that an all-AI domain
in those hulls can now WIN is unverified until a playtest says so. The **Squirrel** is the
exception: in Regatta it does not fly `AIPilot` at all (and so never runs its `SkimRing` boost
policy) — it flies the Skim Race pilot, below.

**Two kinds of AI seat** (`AIHullSeating`, read by the lobby chips, the backfill and the arena
hull backstop alike):

- **Opponent seat** — an AI on a domain no human flies. It draws its hull from the card the way an ally
  does (`PickAIVesselType`, arena seating: one pilot per hull). **The card pinned
  `SO_ArcadeGame.OpponentAIVessel` to the Squirrel until 2026-11-17**, while the Squirrel was the only hull the racing
  AI drove well; Garrett retired it once every card hull had a trained AI ("a vestige that needs to go away now that we
  have more than the squirrel racing effectively"). In the real-game judge, a drawn five-AI field on the shipped course
  and archive courses a9 and a6 (seed 11) went from three opponent Squirrels (9-14 gates when the race ended) to a
  Sparrow, an Urchin and a Thresher (13-22 gates). The field and its pinned-opponent seating stay in the platform for a
  card that wants them; `author_regatta_assets.py --check` fails if Regatta's card pins one again. Every Regatta Squirrel AI flies the **Skim Race pilot**
  (`SkimRacePilot`, `Docs/SKIM_RACE_AI.md`) with `RegattaRingObjective`: the same racing AI, its
  crystal swapped for the next ring and its track for the domain's rail. On the platform
  `AIPilot`'s ring waypoints the Squirrels threaded no rings at all (first playtest, 2026-10-06).
  (A pinned opponent would sit outside arena seating, and the arena backstop
  `ServerPlayerVesselInitializer.ResolveArenaUniqueHull` would skip it; Regatta no longer pins one.)
- **Ally seat** — an AI on a domain a human flies. On the launch panel its avatar chip on the
  team tile shows the hull it will fly; **tap one of your own team's ally chips to step its hull**
  through *auto → the card's hulls in order → auto*, skipping hulls another pilot has claimed or
  another ally already flies. The host owns the roster: a guest's tap is a
  `RequestAllyVesselCycle` ServerRpc, the host refuses a pick for another team's AI, and the picks
  replicate in `LobbySnapshot.AiV0..AiV5` beside the placements. At launch the picks go to
  `GameDataSO.RequestedAIVessels` (entry *i* = bot *i*); the spawner honours a pick that is on the
  card, built and still free, and otherwise draws from the card as before. *Auto* (no pick) is
  the old behaviour. Picks are per session — not remembered with the launch preference.
- **The host picks every seat** (2026-10-14, for testing a mixed grid): the host may tap ANY AI chip,
  an opponent's included, and step it through *auto → the card's hulls → auto*. On an opponent seat
  *auto* is the pinned Squirrel; a pick replaces the pin for that seat only and then follows arena
  seating like any pick (one pilot per hull). A guest still picks only their own allies.
  `AIHullSeating.MayPick` / `SeatHull`, read by the chips, the host's check and the spawner.

### 6.1 The five-AI audit (2026-10-14) — what was fixed, what is still open

Five read-only audits traced each racing AI's Regatta path (Squirrel, Manta, Rhino, Urchin, Dolphin). NOT
EDITOR-VERIFIED; compiled headless only.

| Hull | Found | Done |
|---|---|---|
| Rhino | **The ramp never engaged for an AI** (only a human input raises its press): it cruised at ~19–50 u/s and could not finish 3 laps | `RampBoostAIPolicySO` on `Rhino.prefab` (`AI/AI_BOOST.md`) |
| All | AIs raced at their skill throttle (0.3–0.9) | Regatta asks full throttle (`AIThrottleFloor`, `AIPilot.SetThrottleFloor`, carried by a pilot swap) |
| Manta (fast hulls) | The approach point sat up to 480 u before a ring on 461–858 u legs, i.e. behind the ring just threaded, inside a fast hull's turn: break-offs every ring | The approach lead is capped at 40% of the leg into the ring (`GateRaceController`, every gate race) |
| Dolphin | In a drift the nose pointed at the cell centre, so the discharge fired wide of the ring; on a gamepad host the AI's drift had depth 0 and never locked the course | Gate races aim the drift nose at the AI's own target (`SetDriftLookTargetProvider`); the charge driver spends only with the nose on the objective; the AI holds the drift trigger while it holds its commit drift |
| Urchin | Free, it aimed at the ring's spine, so the first lane it touched was its own only one time in three; a rival lane is a 20 u/s crawl or a slip / re-latch loop. Riding, the orbit detector fired and dropped it to 0.6 throttle | A free AI Urchin heads for its own-domain lane just ahead (`RegattaController.TryOwnLaneAhead`); no orbit break while attached |
| Squirrel | A pilot swap handed the AI a Squirrel on the old ring-blind autopilot; Regatta flew Skim Race's per-intensity tuning files | `PilotSwap` installs the Skim Race pilot; outside Skim Race it loads Regatta's own copy, `SkimRaceAIConfig_Regatta` (`SkimRaceAIDeployment`, `SkimRaceAIConfigSO.LoadForRegatta`; generated by `author_skimrace_ai_config.py`, ring face learned from flights 2026-10-16) |
| All | Difficulty did nothing in Regatta | Regatta offers Easy / Medium / Hard (`AIDifficultyRules`) |
| All (2026-10-15, from the Regatta AI studio) | The AI committed to the far-side point 420 u out whether lined up or not, so on a short leg it crossed the plane beside the mouth; the side was latched once per ring, so after a miss it circled the far-side point until a break-off fired. The studio finished 17/32 Hard hull x intensity races this way | It commits no earlier than its approach point (`GateRaceController.CommitDistanceFor`: the smaller of `aiCommitDistance` and the approach lead plus half the turning radius) and, after crossing the plane outside the mouth (`RaceGateRing.PlaneCrossing`), re-latches the side and breaks off at once (`AIPilot.BreakOffNow`). The studio's lab fix, ported line for line: 30/32. On in Regatta only (`AICommitFromApproachPoint`); the other gate races keep their shipped steering until their owners test it |

**Still open (not fixed, by priority):** the Manta's Soar cuts only after a corner has started (the look-ahead now
exists, `AIBoostContext.CornerDegrees`; dropping Soar before a corner was modelled 2026-10-17 and was slower on every
course, so the Manta instead holds Soar deeper into turns in Regatta, below); an
Urchin riding a tight inside-lane corner at I3–I4 can flip its ride direction; Skim Race lane heights stack across
every AI seat instead of per domain (Squirrels lift off their rail); the Rhino's overshoot at full ramp is
addressed but unmeasured (2026-10-17: it brakes ON the ramp at 300 u/s² to a corner speed, `AI/AI_BOOST.md`). The bleeding-edge commit `fb2bff7ac` (Skim Race ring
crystals) merges cleanly and does not change Regatta.

**2026-10-17 (not editor-verified).** Regatta's gate steering now puts the "through" point on
the line from the pilot through the ring's CENTRE, not on the ring's axis (`GateRaceController.ArmRacer`, gated by
`AICommitFromApproachPoint`, so Regatta only). A drifting hull locks its course on that point, and an axis point lay off
that line when the pilot committed off-axis, so the locked line passed beside the mouth. In the offline models the axis
point stalled the Dolphin at I2-I4 and the old Rhino drive at I3-I4; on the centre line every race finished. It
affects every Regatta AI. The same day the Dolphin's drive learned to drift again at its discharge's peak (`9b064721b`),
and the Manta got Regatta Soar bands (`f4e35748c`, below).

**Per-hull Regatta variants.** The Rhino, Dolphin and Manta drives and the Stoat's three configs each read a
Regatta-only copy when one exists (`Resources/AIBoostPolicies/<asset>_Regatta`, written by
`learn_drives_from_flights.py` from people's editor flights). Only the Manta's exists: `MantaSoarAITuning_Regatta`,
Soar bands 0.8 / 0.85 against the executor's 0.35 / 0.75 (since 2026-10-24: 0.975 / 0.975, learned from Yash's 3 fastest of 9 finished Manta flights; `LEARNED_DRIVES.md`) (2026-10-17, set from `Tools/Build/manta_drive_sim.py`, which
raced three laps 1.5-2 s faster at every intensity; Manta flights replace it). So the Squirrel
(`SkimRaceAIConfig_Regatta`) and the Manta fly Regatta numbers; the Rhino, the Dolphin and the Stoat fly their shipped
numbers.

**Watching them:** the in-game AI Diagnose panel (F2; until 2026-11-01 the FrogletTools ▸ AI ▸ Third Eye window). Every pilot now leaves a **trail** of its last seconds of flight
(toolbar *Trails*, length in Settings), and each AI's readout names its phase (Approach / Through ring N, Crystal on
the way, Not noticed yet, Misjudged, Riding the rail, Heading for its own rail, Finished), its lap, the ring it is
after (the cyan ring marker), and its boost decision (the Rhino's ramp, the Dolphin's charge).

**No AI targets a crystal in Regatta (2026-10-17, Yash):** *"in Regatta no AI should target an omni crystal; only
the waypoints of the track."*
- **The rule:** every Regatta AI steers for the course's rings, and for its rail while it rides one.
- **How:** since 2026-10-26 the rule is every gate race's (Yash: "while playing any racing game mode, AI should not go
  for crystals"): `GateRaceController.AIDetoursForCrystals` is false in code, so `aiCrystalDetourSlack` (220 u in the
  scenes) is read only by a mode that opts in, and none does. No scene edit can turn the detour back on. (2026-10-17 to
  10-26 it was Regatta's own override, `RegattaController.AICrystalDetourSlack` = 0.)
- **Why:** in Yash's editor flights, rival AIs came within 20 u of crystals whenever the recording could see one (the
  Manta, Dolphin, Sparrow and Serpent beside omni crystals; the Rhino beside others).
- **Test:** `RaceAIWaypointsOnlyTests` (was `RegattaNoCrystalTargetTests`), with an opted-in mode as the negative control.
- **The Squirrel** already aimed only at rings (`RegattaRingObjective`). The Third Eye's "Crystal on the way" phase
  no longer appears in Regatta.

### 6.2 Every hull races its own line, along the sides (2026-10-17)

Yash, 2026-10-17: "every vessel moves in different ways ... bigger vessels like the Rhino are trying to get to the
center of the track like the Squirrel does, but that's not how it should fly ... it's always better to play from the
sides." The centre of the track IS the middle of the braid: the spine runs through every ring's centre and the three
super-shielded rails are braided 22 u round it, so a hull aiming at ring centres flies 22 u from all three rails at
once, and a big hull scrapes them (a ram slows the Manta, Dolphin and Sparrow and resets the Squirrel's boost, §2).

- **The line** (`RegattaRaceLine`, pure): the bisector of the GAP between the two rails that are not the pilot's
  domain's, at a radius from the spine. At radius r its nearest rail is sqrt(r² + 22² - 22 r) away, so it never crosses
  a rail, and it twists with the braid, so it threads every ring inside the mouth. Built once from the live rails.
  Measured on the recorded rails (2026-10-17): at I1 a line at r = 60 stays **51 u** from every rail (the centre: 22),
  crosses each ring at 55% of the mouth and is **3%** longer than the spine; at I3, r = 41: 35 u, 57%, the same length.
- **Each hull's style** (`RaceLineStyleSO`, `Resources/RaceLines/<Hull>_Regatta`, authored by
  `Tools/Build/author_race_lines.py`): how far out it flies (`LaneShare`), the room its hull keeps from a rail or the
  rim (`HullClearance`), and its **risk**. Bold cuts more of each bend (a longer look-ahead) and keeps 0.75x the room;
  careful follows the line tightly with 1.5x. Every AI seat draws its own risk round the hull's (seeded per seat), so a
  grid has careful and bold pilots of the same hull. Starting values: Rhino 0.80 / 18 u / 0.40 (biggest, fastest:
  out wide, safer; line set 2026-10-24 from Yash's six Rhino races: 0.676), Manta 0.70 / 16 / 0.50 (line learned 2026-10-24: 0.809), Dolphin 0.60 / 12 / 0.50 (line set 2026-10-24 from Yash's one Dolphin race: 0.785), Stoat 0.55 / 10 / 0.60, Serpent 0.60 / 12 /
  0.50, Sparrow 0.55 / 10 / 0.50, Scarab 0.60 / 12 / 0.45 (line set 2026-10-25 from Yash's two Scarab races: 0.788).
- **Learned from people**: `learn_drives_from_flights.py` measures where a person crosses the rings in their fastest
  three finished races of a hull and writes that hull's `LaneShare` (`race_lines_learned.json`, read by the
  generator). Each crossing is scaled by its OWN ring's mouth (an I1 crossing read against the I3 mouth looked far
  wider: the Rhino's six races read 0.815 that way and 0.676 crossing by crossing, I1 0.676 and I3 0.672). The Manta's
  line is learned (0.809). The Rhino's 0.676 was SET BY HAND on 2026-10-24 (Yash's ask) from all six of his Rhino races,
  four of them unfinished, because only two finished; the learner replaces it at the third finished race. The Dolphin's 0.785 was set by hand the same day from Yash's one
  Dolphin race (I1, 22 crossings, unfinished); the learner replaces it at the third finished race too. The Scarab's 0.788
  was set by hand on 2026-10-25 from Yash's two Scarab races (I2, 37 crossings, both unfinished: the AI Stoat won).
- **Steering** (`GateRaceController.TryRaceLine`, overridden here): asked after the difficulty belief and the
  missed-mouth test, so an Easy pilot's mistakes and a missed ring are still flown the gate way (a missed ring is flown
  the gate way until threaded, or the closed line would carry the pilot a whole lap round to it). The point a second
  look-ahead further on is the boost drivers' corner (`AIBoostContext.CornerDegrees`).
- **The speed drives judge the RING, not the steering point** (2026-10-17, found checking the Dolphin): every boost
  driver gauges its runway as distance ÷ speed to its target, and on the line the target is one look-ahead (0.35-0.8 s)
  ahead. The Rhino ramps only with 1.5 s of runway and the Dolphin spends only with 2.5 s, so on the line neither would
  ever have fired its speed verb. `AIPilot.TickBoostPolicy` now hands the drivers the ring the mode reports
  (`AIPilot.ObjectivePosition`: bearing, range and the turn there; a difficulty mistake keeps the believed point), and
  the line's "after" is a look-ahead past the RING, so `CornerDegrees` is the turn at the ring. The Manta's drive reads
  the stick and was unaffected.
- **The Stoat needed one fix for it** (2026-10-17): its field and sling autopilots judged RANGE by the point they
  steer for, and the line keeps that point one look-ahead ahead (60 u at cruise), inside their "far enough to lay a
  pair" tests (90 u, 120 u). It would have laid no pair, warped nowhere and raced at cruise. They now take the bearing
  from the line and the range from the ring they are after (`AIPilot.ObjectivePosition`,
  `StoatDipoleMath.AutopilotGauge`; `StoatDipoleTests`). The mode switch reads only the angle and was unaffected.
- **Not on a line:** the Squirrel (its own Skim Race pilot; Yash's own Squirrel crosses rings 11 u from the centre,
  median of 1,042 crossings: the braid's middle IS the Squirrel's line) and the Urchin (rides its own lane).
- **Tests:** `RegattaRaceLineTests` (clearance, radius, the centre line as the negative control, the loop, the
  style's bounds and seeded risk, which hulls have a style). Not editor-verified.

### 6.3 The line's aim is a path lead, and it never cuts a mouth (2026-10-25)

Yash, 2026-10-25: "I need all vessels to fly and win the race in Regatta based on their AI skills ... modifying their
default AI skills." **Measured first, from the rivals in 87 stored editor Regatta races** (`Tools/Build/
regatta_rival_report.py`; each flight records every AI rival's position and rings at 10 Hz): the Urchin threaded 23.5
rings a minute and the Squirrel 13.7, but every hull on the generic gate steering or the race line threaded only
5.5-9.3 (Serpent 9.3, Manta 7.9, Dolphin 7.2, Sparrow 6.4, Rhino 6.3, Scarab 5.5), where the offline drive models had
them at 25-58. Difficulty did not explain it (Hard was often worse than Medium). Traced: these AIs crossed the ring's
plane just OUTSIDE the mouth (median 1.1-1.7 ring radii from the centre; the Squirrel and Urchin: 0.3, the
measurement's floor) and swung 500-1500 u wide before re-attacking, the Manta missing one ring for every two it
threaded; on the line, the fastest two missed more rings than they threaded (Manta 13 / 5, Scarab 9 / 8).

Two causes, both in the shared steering, both fixed:

- **The orbit break-off fired on the line.** `AIPilot.UpdateOrbitBreak` is built for chasing a crystal: it breaks off
  when the objective sits inside the turning circle off the nose, or when 360° of turning passes without the range
  falling. The line's aim is a LEAD POINT one look-ahead ahead, so its range never falls (one lap of the circuit IS
  360°) and every sharp bend puts it off the nose inside the circle; the break-off then flew an escape leg of
  2 x max(2R - 18, 1.5 s x speed) (966 u for the Scarab): the wide swings. A rail's aim is the same kind of point and
  was already exempt. Now the mode marks the line's aim each frame (`AIPilot.MarkAimAsPathLead`, called by
  `GateRaceController` when it returns `TryRaceLine`'s point) and the break-off skips it. Other modes and every other
  aim keep the break-off (the flag is cleared before every sample).
- **The look-ahead cut the mouth.** Steering at a point a look-ahead along the line cuts every bend; at a ring on a
  bend the chord to that point crosses the ring's plane outside a small mouth (I3/I4: 72 u) when the hull is fast.
  `RegattaRaceLine.AimThroughRing`: when the ring's crossing point is nearer along the line than the look-ahead AND
  the chord would cross outside the mouth less the hull's room (`RaceLineStyleSO.ClearanceAt`), the pilot aims at the
  crossing point pushed straight on by what is left of the look-ahead. Where the chord already threads, the line is
  untouched.

**Offline model** (`Tools/Build/regatta_line_sim.py`: the real line over the exported rails, `AIPilot`'s own stick
law, the shipped break-off; each hull at its recorded race speed), seconds for 3 laps, before → after, and the
break-offs plus misses in the four races:

| Hull | u/s | I1 | I2 | I3 | I4 | Break-offs + misses |
|---|---:|---|---|---|---|---|
| Manta | 267 | 88.5 → 53.3 | 87.1 → 59.8 | 104.2 → 66.5 | 215.5 → 66.5 | 83 → 0 |
| Scarab | 322 | 59.7 → 43.8 | 58.1 → 48.2 | 135.3 → 53.6 | 145.2 → 53.3 | 81 → 0 |
| Rhino | 130 | 126.9 → 109.9 | 139.9 → 123.3 | 150.5 → 131.3 | 149.0 → 130.9 | 26 → 0 |
| Sparrow | 80 | 189.6 → 178.5 | 223.2 → 200.6 | 231.8 → 213.9 | 231.3 → 212.7 | 24 → 0 |
| Dolphin | 120 | 119.3 → 119.3 | 136.7 → 133.6 | 173.8 → 142.7 | 163.3 → 141.4 | 19 → 0 |
| Serpent | 157 | 100.1 → 90.8 | 113.6 → 101.5 | 122.3 → 108.7 | 124.0 → 107.5 | 18 → 0 |

The shipped column is close to the real races for the slow hulls (Rhino, Sparrow, Dolphin: about 6-12 rings a
minute in both), which is why the model is trusted to rank the fix; the editor is still the measurement.

**What else was measured and left alone:**
- **The Scarab's corner lift** (lift the throttle, its only brake, before a corner): modelled
  (`scarab_drive_sim.py`), never faster than flat out on Regatta's steering, so not shipped. Its lost races were the
  two causes above.
- **Each hull's timed default skills** (`AIPilot.abilities`, cycled on a timer): the Dolphin's three are all bound to
  the commit control and skipped by the cycle; the Sparrow's guns cost no boost (its afterburner is free, full auto
  costs 0 ammo); the Rhino, Manta, Scarab and Squirrel have none; the Serpent's are Garrett's (in-flight branch
  `cece/vibrant-archimedes-n3xn3x`). Nothing in the recordings tied a timed skill to a lost race, so none changed.
- **Rail rams:** 90-94% of the time the Dolphin, Sparrow, Squirrel and Urchin spent under 20 u/s mid-race they were
  within 15 u of a rail prism. Most of those races predate the line (2026-10-17), which exists to keep hulls off the
  rails; re-measure with races flown after this change.
  **Re-measured 2026-11-07 for the Sparrow** (`Tools/Build/sparrow_regatta_sim.py --measure`, 5 races since the line):
  within 15 u of a rail 0-3% of a race (26-48% before), rams costing 0.4-7 s; its slowness is its base drive letting go
  of the afterburner every 0.6 s (cruise 35, afterburner 197.5 u/s). `Docs/Reports/SPARROW_AI.md`.

Tests: `RegattaRaceLineTests` (`AimThroughRing_*`, `DistanceAlong_*`). The break-off flag is held by the model's
self-test, not a Unity test (`AIPilot` needs a live vessel). Not editor-verified (`UNITY_VERIFICATION_CHECKLIST.md`).

### 6.4 On the line, "straight" is judged on the path (2026-10-25, the Rhino first)

The Rhino, measured on its own line for the first time (`Tools/Build/rhino_line_sim.py`: the ramp drive
`RampBoostAIPolicySO` on the real race line with `AIPilot`'s stick law, the Regatta variant's numbers and §6.3's fix):
it ramped only **5-10%** of a race and took **196-216 s** for three laps; the real Rhino AIs raced at its 50 u/s cruise
(5-6 rings a minute) after the line arrived. Every frame the ramp stayed off, the one gate that failed was the
angle: `AIBoostPolicySO.IsStraight` asks for the course within 12 deg of the target, and since 2026-10-17 the target the
drives judge is the RING (so the runway is the ring's range, §6.2). But the line follows the braid's curve between
rings, so the hull is pointed along the curve and the ring round the bend sat 18-35 deg off the course (median 21 deg):
no stretch of the line was ever straight, for ANY hull's speed verb that asks it (the Rhino's ramp, the Sparrow's
afterburner, the Scarab's dash, the Serpent's pellets, the Dolphin's spend; the Manta's Soar reads the stick).

**Fix:** `AIBoostContext.PathDirection`: when the pilot's aim is a path's lead point (`AIPilot.MarkAimAsPathLead`,
only Regatta's line sets it) the drives judge "straight" (`AngleToTarget`, and the Dolphin's nose check) on where the
pilot is going; the runway and the corner stay the ring's. Every other mode and aim is unchanged (no path, no change).

| Rhino, 3 laps | I1 | I2 | I3 | I4 |
|---|---|---|---|---|
| cruise only (no ramp) | 285.3 s | 320.2 s | 341.3 s | 340.0 s |
| judged by the ring (before) | 196.7 s, ramping 5% | 198.1 s, 7% | 195.7 s, 10% | 216.2 s, 8% |
| judged by the path (now) | **29.6 s**, 100% | **40.7 s**, 82% | **51.8 s**, 70% | **48.0 s**, 85% |

No mouth missed in any of them. **Not changed, for Yash to decide:** the sweep (`rhino_line_sim.py --sweep`) finds
170 → 119 s over the four courses with `cornerSpeed` 1000 (it is 333, set by hand on 2026-10-24 from Yash's Rhino
races) and `engageRunwaySeconds` 0.6 (1.5). The model has no rail rams, which matter at 700 u/s, so the person's number
stands until editor races say otherwise. Tests: `RegattaDriveTuningTests.Context_*`, `RampPolicy_OnTheLine_*`.

### 6.4.1 The AI's nose lags: a longer look-ahead for the Manta and the Rhino (2026-10-25, the Manta)

**Every model before this one turned the nose the instant the stick moved. The game does not, for an AI.** The stick
turns the COMMANDED heading (`VesselTransformer.accumulatedRotation`) and the nose slerps toward it at 1.5/s
(`LERP_AMOUNT`, a 0.67 s time constant). People lost that lag on 2026-10-21; AI, autopilot and remote hulls kept it
(`NoseFollowFraction`), and only the Squirrel's Skim Race pilot leads its corners for it. A pilot chasing a point 0.35-0.8
s ahead through a 0.67 s lag overshoots, corrects, overshoots: its stick sits near full. The models now carry it
(`regatta_line_sim.turn_with_lag`, `lag=True`; `manta_line_sim.py` `nose="nose"`; `rhino_line_sim.py`, on by default)
and match the real races far better: the shipped Manta races I1-I3 in 53-96 s and stalls at I4, where the real AI Manta
threaded about 8 rings a minute at 240-268 u/s, i.e. barely above its 180 u/s cruise.

**The Manta** (`Tools/Build/manta_line_sim.py`: its Soar executor law on its line, with the lag, and a rail ram costing
half its speed as `MantaVesselChangeSpeedByPrism` does on a rail that is not its colour). Under the lag its stick sat
near full, so its Soar (full below a 0.975 stick) was on only 1-18% of the race. A longer look-ahead calms the stick:

| Manta look-ahead (careful / bold s), lag on | I1 | I2 | I3 | I4 | misses | rail rams |
|---|---|---|---|---|---|---|
| 0.35 / 0.8 (every hull's default) | 53.2 | 78.1 | 95.7 | stalled | 0 / 3 / 8 / 178 | 2 / 9 / 19 / 187 |
| **0.6 / 1.0 (shipped)** | 54.3 | 64.5 | 77.3 | 84.0 | none | 0 / 10 / 6 / 30 |
| 0.8 / 1.4 | 54.4 | 61.7 | 74.8 | 81.5 | none | 2 / 10 / 18 / 50 |

The Regatta Soar bands (0.975, learned from Yash's flights) stay: on the line they are the best of the three sets tried
with or without the lag, and the corner cap `manta_drive_sim.py` dropped (cut Soar before a corner) is slower on the
line too. Raising `MaxLookahead` past 520 u changes nothing measurable. Judging the error from where the nose is about
to point (part way to the command) was tried in both models and gains under 10%: not shipped.

**The Rhino, re-measured with the lag** (§6.4's path judging still halves its race: 898.6 → 447.7 s over I1-I4, with a
miss now flown the gate way as `GateRaceController` does). Once its ramp fires on the line it reaches 450-585 u/s and
missed 12 I3/I4 mouths through the same lag; 0.8 / 1.4 s: 405.4 s and none.

**What changed:** `Resources/RaceLines/Manta_Regatta` and `Rhino_Regatta` look-ahead seconds (written by
`Tools/Build/author_race_lines.py`, `--check` green). These were still the defaults every hull got on 2026-10-17, never
learned; the learned `LaneShare` values stay. **The lag itself is left as it is**: it is the fleet feel AI hulls share
with remote players, and Garrett's call (`VesselTransformer`).
**Re-checked under the lag:** §6.3's fix (no break-off on the line, never cut a mouth) still makes every hull faster or
equal on every course, but the Manta and the Scarab still miss mouths at I2-I4 in the fixed-speed model; the Scarab is
next to look at with its own model.

### 6.6 Hulls seated on the real-game judge (2026-11-17)

The card seated nine hulls; any other hull was swapped for a Squirrel. Two more now sit on it, the **Thresher** and the
**Brittle Star** (`author_regatta_assets.py` `JUDGED_HULLS`). Six were raced; all six finished the shipped course and
three `archive3six` courses alone under both starts (card and every hull at Time 5) in Amoebius headless
(`regatta_judge.py`, seed 11, Legendary), and kept threading gates in a fourteen-hull field (the field race ends at the
first finisher). The card is also the hull draw for every ally AI (`PickAIVesselType` reads its Vessels; opponents are
pinned to the Squirrel), so only the hulls within about 1.5x of the first nine stay on it. The **Wrasse, Meerkat, Grizzly
and Angler** finish at 2-5x the pace and are judge-only (`JUDGE_ONLY_HULLS`): they keep their race lines, and the judge
seats any hull by name (RaceJudge adds a requested hull the card does not list to the card, in memory, for that run).
They were on the card for a few hours (#2123, #2127) before coming off.

| hull | alone, card start (s) | alone, L5 start (s) | race line |
|---|---|---|---|
| Thresher | 79 / 81 / 110 / 96 | 79 / 81 / 110 / 96 | trained in Thornline: nose 6.37/s, lead 2.77, drive `ThresherAIBoostPolicy_Regatta` (was 98.5 s mean at 10/s on its own policy) |
| Wrasse | 167 / 169 / 196 / 171 | 110 / 118 / 123 / 130 | nose follow 10/s; about 900 rail contacts a race |
| Grizzly | 209 / 209 / 176 / 350 | 164 / 164 / 176 / 350 | nose follow 10/s (gate way at 1.5/s stalled on one archive course) |
| Meerkat | 280 / 280 / 372 / 353 | 274 / 274 / 327 / 319 | nose follow 10/s |

Courses in order: shipped, then archive3six card records 9, 6 and 0 (Thresher: mean of seeds 11-12). Apart from the Thresher (Thornline run1, 2026-11-17), none of these hulls trained a nose pair in its own
Time game (they fly the fleet lag there), so the race lines take the rate the Regatta judge picked from 1.5 / 5 / 10.
`regatta_balance.py` has no model of them, so they take no StartingElements row. The Wrasse, Grizzly and Meerkat are
slow beside the first nine: that gap is for step 5 and their own AI training to close before they return to the card.

Second round (the same courses, seed and race line rate; a 600 s limit to read the Angler's time):

| hull | alone, card start (s) | alone, L5 start (s) |
|---|---|---|
| Brittle Star | 82 / 82 / 89 / 87 | 73 / 73 / 77 / 79 |
| Angler | 372 / 376 / 428 / 432 | 350 / 365 / 417 / 430 |

Both kept threading gates in a fourteen-hull field (Brittle Star 10-13, Angler 2-3 by the first finish). On the gate way at
the fleet lag the Brittle Star threaded 20 of 24 gates in 400 s with 800-1,300 prism hits: its race line is what seats it.
The Brittle Star is on the card and in `regatta_qd.ENGINE_TRUSTED`; the Angler finishes past the search's 400 s limit and
is judge-only.

Not seated yet:
- **Honeyguide**: 395-485 s, and a 14-gate stall on one archive course, on its race line or on the gate way. (A faster
  read that night, 94-126 s, was a Squirrel standing in: the Honeyguide was off the card, so the game swapped it. Before
  RaceJudge seated hulls by name, an off-card hull raced under its own name as the card's Squirrel.)
- **Shrike**: 11-15 gates. It cruises at 18 u/s and needs its sling, which only fires at a block near its aim
  (Thornline's AI plan aims at thorns).
- **Jacks** (2026-11-19): off a coach an AI Jacks herds on its own rhythm and crawls at 50 u/s (4 of 24 gates in 600 s).
  `RegattaJacksCoach` (`aiJacksCoach` on the controller) runs Decoy Run's door cycle on each ring through
  `DecoyRunCourse.PlanCycle`: it finishes every course, card 158 s / L5 154 s on the shuffle (3 seeds), 2.2-2.4x the
  five, so it stays off the card and is flagged in `Docs/ElementalLoop/REDESIGN.md`.
- **Meerkat** (2026-11-19, judge-only): shuffle 294 s card / 257 s L5 (2 seeds), 4.0x the five on its trained AI. Its
  Time rush at the lever cap only reaches 3.4x, so it is flagged in `Docs/ElementalLoop/REDESIGN.md`.

**The Goby** joined the card on 2026-11-19. It had threaded 0 gates: two faults, both upstream of balance.
- No coach. Perch Run's `IGobyRaceCoach` is set by `PerchRunController` only, so in Regatta the seat's Goby AI laid
  islands for the Pistol. `RegattaController` is now the Goby's coach too (`RegattaGobyDart`, a field on the
  controller): Perch Run's plan on Regatta's gates, a double shot through the next gate to the one after when one dart
  reaches, else a clear shot at the next gate's centre or rim (`GobyPistolDuo.RaceDartStops` asks whether a block
  stops the dart; none does once Time 5 phases it through), and fly straight while the gate is inside the turning circle.
- A stuck stick. The seat's Goby AI stops the hull's autopilot, which left the stick where it last held it (full
  pitch), so the nose spun and never settled within the dart's 0.5 degrees. `GobyPistolDuo.ReleaseStick` zeroes it.
Then its Time lever (PERCH_RUN.md 4.3, `dartPace` at rest x1.0 -> x1.25, the level-5 value unchanged) brought it inside
the bar: 15 seeds on the shipped shuffle, card 83.3 -> 78.1 s (1.06x the polished five), L5 62.6 s (0.97x).

**The Swordfish** joined the card on 2026-11-17, toward Garrett's "regatta 10". It flies the Rhino's airframe and ramp
(`RhinoAIBoostPolicy_Regatta` by the base policy's name) on the Rhino's line and nose pair, with Spearline's 10 degree
lead cap. Raced alone, it ran level with the Rhino: shipped course 32 vs 36 s, the L5 start 31 vs 31 s, three archive
card courses 47 / 39 / 31 vs 40 / 35 / 38 s. It finishes in a full field too. With the Rhino it is the fastest hull on
the card. (The 1.5x read was against the Stoat, 49 s, which came off the card later that night; against the hulls on the
card now it is about 2x the Manta on the shipped course.)

**The Tiger Moth** joined the card on 2026-11-18, on Garrett's word ("he wants it in the ten"). On 2026-11-17 it ran
214 s on the shipped course: its speed is the Drop, and only Waystation's controller pressed it. Two changes seat it:
- `RegattaTigerMothDrop` (a field on `RegattaController`) is Waystation's long-drop coach on Regatta's rings, for the
  autopilot only. Before a leg worth a drop, the pilot steers its heading square to the next ring, rolls its belly onto
  it, presses when the belly is on, and lets go short of the ring's plane. It always lines up by roll: Waystation's
  pitch-up line-up overshot on Regatta's open legs and never dropped. Alone, seeds 1-2, card start: 214 s to 143 s.
- The Drop recharges in 10 s instead of 20 (`TigerMothDropAction.fullCooldownSeconds`), a vessel change and Garrett's
  pick. The sweep over 1x / 1.5x / 2x / 3x / 4x cheaper ran 143 / 132 / 131 / 131 / 131 s at the card start and
  108 / 91 / 87 / 87 / 87 s at L5. It is flat past 2x because by then the pilot drops once a ring, so 2x is the knee.
  Waystation's I1-I4 stayed flat across the sweep, and its tower model still passes; the hard far edge of a hop moved
  out by up to 35 u (`waystation_tower_course.py` `FAR_EDGE_GIVE`).

Judged alone, seeds 1-3 on the shipped course, all 24 rings: **card start 131 s**, about **1.6x** the slowest hull
seated before it (Manta 82 s), so past the 1.5x rule. **L5 start 87 s**, 1.25x the slowest (Serpent 70 s). Seated on
Garrett's word with that gap stated. What closes the rest is its 67 u/s cruise between drops.

### 6.7 The Serpent's burn length, its step-5 Time lever (2026-11-17)

The Serpent sat at Time 10 on the card and still raced the pools at 138 s (card) and 142 s (L5), about 1.9x the field:
it spends its pellets in lap 1 and its Wall Seeds refill (one wall per about 42 s, `train/Serpent/regatta-trace`) cannot
keep up. Its one Time lever is the pellet burn length, `ConsumeBoostAction.timeDurationMultiplier` (x1.6 at Time 10).
Swept on `w3/SIX_POOLS_1225.json` plus the pass-3 pools (8 card, 8 L5 courses, 3 seeds, Serpent alone, no DNF):

| burn Max at Time 10 | change | card mean (s) | L5 mean (s) |
|---|---|---|---|
| 1.6 | 0 | 138.1 | 141.7 |
| 2.0 | +25% | 111.7 | 117.4 |
| 2.4 | +50% | 98.0 | 104.8 |
| **2.8** | **+75%** | **75.0** | **80.7** |
| 3.2 | +100% | 61.8 | 65.9 |

The curve has no knee: every step buys more, because a longer burn also stretches the lap-1 tank further. Pool
imbalance stops falling where the Serpent stops being the slowest hull (the Squirrel, about 83 s card and 90 s L5),
near +70%. **Shipped 2.8**, which lands the Serpent mid-field (pass 3's card median is about 76 s) and does not overshoot it;
3.2 would put it among the fast hulls. Serpentine, seeds 1-2: I1 103 s unchanged (Time 0), I2 74 -> 62, I3 76 -> 68,
I4 93 -> 75, every rung inside its bars. A kit change: it moves the Serpent in every mode that raises its Time.

## 6.5 Scoring — the team sum

`RegattaScoringRuleSO` (a `GateRaceScoringRuleSO` subclass; the asset is points rules,
`golfRules: 0`, and `RegattaController.UseGolfRules` is false to match):

- **A team's score is the SUM of every pilot's gates** (`DomainValue` = `SumByDomain`), so the
  HUD's domain boxes, the comeback deficit, the placement order and the winner all read the team
  total. It used to be the lead runner's (`BestByDomain`), so only the fastest pilot counted.
- **The race ends when any pilot finishes the course** — three laps, as before. Ending on a team
  total would make the race length depend on team size; one clock for everyone keeps it a race.
- **The highest team total at that moment wins**; a tie goes to the team that put the finisher
  across.
- Each pilot's `Score` is their own gate count, so the end-game domain totals
  (`CalculateDomainStats` sums Score) are the team sums. The scoreboard lists the winning team
  first, each row reading the pilot's own gates and the team total.
- **Not normalised for team size**: a team with more pilots has more laps to sum, and the
  comeback deficit is measured in summed gates. The host shapes the teams with Add AI, which is
  where that balance is set.

## 7. Assets and where they are authored

Everything by `Tools/Build/author_regatta_assets.py` (`--check` passes; `--check` was watched to
fail on a mutated cell config). The card is registered in the **master roster and `ArenaGames`**
(`arcade_mode_lib.register_arena_card`), never `ArcadeGames`. The scene is a clone of
`MinigameRedline` with the controller, rule, field block, cell list (CourseVariantWise since 2026-11-07,
IntensityWise before) and AI templates swapped; the controller also carries the course pool. Preview: four cells by intensity, `Vessel: -1` (the carousel's pick flies).

**Toasts** (`GameToastConfig_Regatta.asset`, authored by the generator): two idle hints
(`RegattaRailHint` 110, `RegattaLaneHint` 111), the comeback line, and — since #985 — the four
shared **race beats** that `GateRaceController`'s `DomainRaceToasts` posts for every gate race,
in the gate-race family's voice (`{0}` leading domain, `{1}` its score, `{2}` the target):

| situation | id | template |
|---|---|---|
| `DomainRaceHalf` | 129 | `{0} is halfway home - {1}/{2} gates` |
| `DomainRaceLeadChanged` | 130 | `{0} takes the lead - {1}/{2} gates` |
| `DomainRaceHomeStretch` | 131 | `{0} is on the home stretch - {1}/{2} gates` |
| `DomainRaceFinalLap` | 132 | `{0} is on the final lap` |

No Quarter (128); no gate race authors it. **Regatta's score is a TEAM SUM**, so the beats are
measured against the leading team's combined courses, not one pilot's: `RegattaController`
sets `RaceToastsSumTeams`, and `DomainRaceToasts` then scales the target, the 3-gate home
stretch and the final-lap mark by that team's pilot count (`DomainRaceToasts.Evaluate`,
`CountPilots` over the replicated RoundStats). A two-pilot team is "halfway home" at 24 of 48
gates and on the final lap at 32 — `{2}` reads 48. Before this, the beats compared the summed
score with one pilot's 24-gate course, so a pair each a quarter of the way round was announced
halfway, and with two or more pilots per team halfway, home stretch and final lap all fired
early. Every other gate race passes no counter and its arithmetic is unchanged
(`DomainRaceToastsTests.OnePilot_MatchesTheUnscaledThresholds`).

Measurement chain: `Tools/Build/regatta_course_harness/run.sh` compiles the three pure course
files against a UnityEngine math stub with Roslyn and RUNS them (the four shipped seeds plus the
60-seed sweep the editor tests make), writing `regatta_course_measurements.json`;
`regatta_balance.py` reads that plus every flight constant out of the prefabs and ability
assets; the generator reads both.

## 8. Verification status and known limitations

- **The five-hull test race (2026-10-14) — NOT EDITOR-VERIFIED.** Solo, Arcade ▸ Regatta, 6 seats
  (you + 5 AI) over 3 domains. Tap each AI chip (as host you can tap every team's) to put **Squirrel,
  Manta, Rhino, Urchin, Dolphin** (and since 2026-10-17 the **Stoat**) on the grid, and fly a sixth hull yourself (or one of the five, leaving
  that AI on *auto*). Intensity 1, Hard. Record per hull: finished 3 laps or not, place, rings missed,
  where it got stuck. The model's skilled-pilot I1 times for these five are Rhino 17.8 s, Manta 23.9 s,
  Dolphin 41.9 s, Urchin 48.3 s, Squirrel 48.5 s (`regatta_balance.py`): a 2.7× spread before any AI
  error. The result decides the next step: AI fixes for a hull that does not finish, then
  `StartingElements` or a pursuit start for the spread.

**Authored headless and never run in the editor.** The pure course code was compiled and run
for real (Roslyn, 244 circuits, every contract the editor tests assert held); the C# that
touches Unity — the controller, the spawnable, the platform's starting-element plumbing — is
inspected, not compiled. First editor run: open `MinigameRegatta`, confirm three coloured rails
bloom in through eight rings, an Urchin latches at 300 u/s on its colour, a Squirrel's boost
gauge fills on the rail, the HUD flowers show the seeded levels (fire petals on a Manta, white
on a Sparrow), and a guest's own hull carries the same levels as the host's replica.

- **First playtest (2026-09-15): the carousel offered two hulls and the Scarab wore the Sparrow's
  icon.** Neither was this mode's: the arena carousel filtered the card's `Vessels` by the
  Hangar's purchase lock, and the Scarab's `IconActive` was a codex bake that photographed the
  hidden Sparrow the Scarab wraps. Both fixed platform-wide — `Docs/HomeHub/ARCHITECTURE.md`
  §3.3/§3.4 — and held by `ArenaRosterTests`.
- **Second playtest (2026-09-15): the CONFIRM button sat on Play, and the Urchin was a white
  square.** `SelectVesselButton` was a clone of `Play Button`'s RectTransform (same parent, anchors,
  pivot and offset) that never got moved, hidden on confirm — reported as a strange button over Play
  that goes away when clicked; it now lives inside the carousel under the vessel icon at the CONFIRM
  plate's native 272×72, and `Tools/Build/author_arena_launch_panel_layout.py --check` proves it and
  Play disjoint. `SO_Class_Urchin.IconActive`/`IconInactive` pointed at sprite guids no `.meta` owns
  (a missing sprite draws a solid white quad); `author_urchin_card_icons.py` re-points them at
  `Urchin_Square.png` plus a derived `Urchin_Inactive.png`, and `check_vessel_class_icons.py` gates
  every class asset's icons. `Docs/HomeHub/ARCHITECTURE.md` §3.5.
- **Team play (2026-10-06): Squirrel opponents, the ally hull picker, the team-sum score — NOT
  EDITOR-VERIFIED.** Compiled headless against real Unity references
  (`Tools/Build/unity_refcompile`, player and editor configs: 0 project errors, none of the changed
  files in the unobtainable-package bucket beyond `GameDataSO`'s pre-existing
  `Unity.Services.Multiplayer` lines). `AIHullSeating` was also run for real under .NET 8 (every
  seating/cycle case passed). The NUnit tests in `RegattaTeamPlayTests` and
  `ArcadeLobbySnapshotTests` compile but were not run (no editor). First editor run: open the
  Regatta card solo with one AI placed on Ruby and one on Jade — the Ruby chip shows the
  Squirrel and does not react to a tap; tapping the Jade chip steps it auto → Manta → Dolphin …
  → auto, skipping your own confirmed hull. Launch: every Ruby bot is a Squirrel, the Jade bot
  flies the hull you picked. As a guest, tap your own team's ally chip and confirm the host's
  chip follows; tap another team's and confirm nothing changes. In the race, the domain boxes
  climb by every pilot's gates, the race ends when the first pilot finishes lap three, and the
  scoreboard puts the higher team total first.
- **AI Urchin rail choice (2026-10, #975 follow-up) — NOT EDITOR-VERIFIED.** §6. The pure half
  (`UrchinRailAssessment`) was compiled with Roslyn against a math stub and the whole
  `UrchinRailAssessmentTests` file RUN through a minimal NUnit shim: 20/20 pass, the 13
  pre-existing tests included (the loop-aware `Scan` rewrite changed no open-rail answer). Two
  negative controls discriminated: restoring the old "hostile and no ammo" dry-crawl rule fails
  three cases, and disabling the loop wrap fails both closed-rail tests. `RegattaController`, the
  driver, `TrailFollower.IsCrawlTerrain` and `Trail.IsLoop` compile against real Unity references
  (`Tools/Build/unity_refcompile`, player and editor configs: 0 project errors; a planted missing
  member in a changed file failed the player run as expected). First editor run: solo Regatta, Jade, with one ally AI stepped
  to the **Urchin** on the launch panel. Watch it from the spectator/pilot-swap view: on its own
  (Jade) lane it rides through ring after ring at ~300 u/s; when it latches a Ruby or Gold lane it
  lets go within ~0.25–1.5 s (a short ghost flicker = Slip) rather than crawling at 20 u/s, and no
  spikes fly at the rail; if it latches its own lane facing backwards it swings round within a
  second. Then give that ally a Time-5 start (or collect to Time 5) and confirm it now RIDES a
  rival's lane at full pace instead of slipping.
- **The residual 5–6× spread is real.** The lever the user named — starting elements — reaches
  five hulls by ~1.5×. **This used to read "and the Rhino not at all", which was half wrong and
  is now wholly stale.** `RampBoostActionExecutor` has always read `Multiplier(Element.Time)` and
  scaled `accelerationPerSecond` by it; the Rhino's map entry was simply an `(open design slot)`
  authored 1.0/1.0, and Broadside's first playtest filled it (**Ramp Spool**, 2.5 / 0.5 — see
  `BROADSIDE.md` § "What the first playtest changed"). So Time now reaches the Rhino's **wind-up
  rate**, fleet-wide. What it still does **not** reach is the ramp's **ceiling**
  (`maxBoostMultiplier` 24 when this was written; **16.8** since the 2026-09-25 retune), which over a lap is most of what a race is bounded by — so this
  model's numbers stand and its Rhino row is **unchanged and now stale in one respect**:
  `rhino_model` returns its acceleration as a constant and does not scale it by level. The honest
  next steps, in order of how much they respect the fundamentals: (1) teach `rhino_model` the new
  endpoint and re-solve, then decide whether a Rhino Time row buys a Regatta lap anything (this
  file claims nothing until it is measured); (2) make `maxBoostMultiplier` an `ElementalFloat`
  too, if (1) is not enough — that is the ceiling, and it is a `/vessel` change; (3) a **pursuit
  start** — the regatta's own answer to mixed boats, a per-hull start release derived from this
  model, first through the last ring wins outright; (4) a playtest before any of them, because
  this model is arithmetic.
- **2026-10-16 Rhino kit — needs a playtest.** (1) **AI Rhinos now cut the rails.**
  `SwordfishSwordAutopilot` holds the energize stance near super-shielded mass, and every rail prism is
  super-shielded, so an AI Rhino flying beside a rail will now energize and pop holes in it — before
  today no AI could. A rider bridges a hole at full pace, but whether a bot grid shreds the braid is
  a playtest question. (2) **The AI now ramps** (`RampBoostAIPolicySO`), so the AI Rhino's lap time
  is no longer a cruise lap (the model's 12 s always assumed a ramping pilot); re-check the all-AI-domain claim in §6.
  (3) **Momentum** (Time L5, danger immunity above 588 u/s) — the rails are super-shielded, not
  danger, so it matters here only against danger prisms a Rhino lays itself (Mass-L5 Danger
  Afterimages) or the comeback/Surge levels push a rival to. (4) **Afterimages** put up to 5 s of
  blade-shaped prisms on the racing line after every energize, which the lap-time model does not
  carry. `regatta_balance.py` reads `maxBoostMultiplier` from the asset, so re-run it before quoting
  the Rhino row again.
- The Dolphin's Time lever is inert here (the first charge cycle of every leg dominates), and
  its 347 peak is `BoostMultiplier × ChargedBoostCharge` — a squaring the vessel pass flagged
  as a possible defect. The model follows the code.
- Gate 0 sits at ~1,056–1,070 u from the centre at every rung, inside the 1,080 shell; the start
  line's 120 u ring reaches 1,190 — inside the 1,200 membrane by ten units. If the membrane
  ever shrinks, the standoff/ring must move.
- Squirrel skim energy on a super-shielded rail is unmodelled beyond "saturates": the shell
  tier dispatches skim contacts at the octahedron surface, which is 1.5× the prism — so the
  skimmer sphere reaches it earlier than a plain prism, in the rider's favour.
