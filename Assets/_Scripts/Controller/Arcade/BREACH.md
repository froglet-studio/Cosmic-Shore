# Breach - the Orca's Time race

> **Status.** Authored headless on 2026-11-07 (`claude/orca-convoy`), for Garrett's ask that every vessel get a Time
> game that suits it. The course, the AI's burn and their tests were compiled and RUN outside the editor (400 seeds per
> intensity for the tests, 200 for the clock sweep, `Tools/Build/breach_harness/run.sh`), against the Orca's shipped
> numbers read back off `Orca.prefab` and `OrcaCrewConfig.asset`. The mode compiles against Unity's reference
> assemblies. **Nothing here has been run in the Unity editor, and nobody has flown it.**

`GameModes.Breach = 83` is the **Orca's Time card**.

## 1. Why this race, for this hull

The Orca (`Crew/ORCA_CREW.md`, class 20) is a heavy four-seat crew hull. It cruises at **29.75 u/s** and turns at
about 46 degrees a second. The helm's Time ability is the **burn**: five times the speed (**114.75 u/s**) from a
**3 s tank** that refills at **0.25 s a second**, and only while the burn is let go. Its turn rate grows only a little
with speed (`speed x 0.055 + 44` deg/s), so a burning Orca turns round a circle about **3.5 times as wide** as a cruising
one (radius 131 u against 38).

So the Orca's clock is not its throttle. A full tank crosses 345 u against 90 at cruise, but it takes 12 s to refill,
so a race has about one full burn every 15 s. **The skill is where in each leg the helm spends it**: on the straights,
never into a turn too tight to make at speed, never into something that stops the hull. Breach builds each level on one
reason not to burn.

The vessel kit is untouched (the LOCKED mode rule). The mode's levers are the rings, the walls and the AI's coach.

## 2. The ladder (`BreachCourse.ForIntensity`, held by `BreachCourseTests`)

16 rings, flown once, every leg clear of the nucleus.

| | I1: open water | I2: hard turns | I3: walls | I4: breach |
|---|---|---|---|---|
| ordinary legs | 300-380 u, bend 15-40 | as I1 | as I1 | as I1 |
| hard turns | none | **every 2nd leg: 90-120 degrees, 160-220 u long** | none | every 3rd leg |
| walls | none | none | **every 2nd ring** (3, 5 ... 15) | rings 4, 7, 10, 13: the ring after each hard one |
| wall stands | - | - | 110 u before its ring, 16 u wider | 90 u before, 22 u wider |
| ring radius | 70 | 64 | 60 | 54 |

What each level asks:

- **I1, open water.** Gentle bends. Burn every straight and learn the tank: empty is fine, full is waste, and holding the
  burn on an empty tank keeps it empty (the tank refills only while the burn is let go).
- **I2, hard turns.** Every other leg turns 90-120 degrees and is short. A hull misses a ring when the leg is shorter
  than about `2r sin(turn)`, and r is 131 u burning against 38 at cruise: **burn into a hard turn and you overshoot the
  ring**. Coast the turn, burn out of it.
- **I3, walls.** A see-through **wall** of danger prisms (a checkerboard, §3) stands square across the line into every other ring, wider than the ring,
  so the hull has to dog-leg round its edge and back in. The wall is rounded on the **inside of the turn** (the side
  the previous leg comes from), so the shortest line is also the one that makes the dog-leg. A danger prism stops the
  hull dead and the throttle takes 3 s to recover. At cruise the dog-leg is easy; burning, the hull cannot turn back in
  before the ring. Or let the crew's guns breach it: the AI gunners shoot hostile prisms, so a wall met at cruise is
  often open by the time the hull gets there.
- **I4, breach.** Hard turns and walls in turn. A wall stands on the ring after each hard turn's, so the hull comes out
  of the hard turn, reads the wall down a full leg, and leaves it on an ordinary one (a test holds that a wall never
  meets a hard turn in or out). The smallest rings, and the widest, nearest walls.

Each wall is a cruise turn and not a burning one: a test holds that a hull at cruise can make the lateral swing round
the wall and back into the ring in the room the wall leaves, and that a burning hull cannot.

### What it measures (offline, 200 seeds, `run.sh --sweep`, the Orca's real numbers)

The clock flies a kinematic hull with the Orca's turn rates, a 0.3 s reaction lag and the exact `OrcaCrew` tank logic.
A wall-plane crossing inside a wall is a dead stop; a ring-plane crossing outside the ring is a miss (the hull turns
round and comes back). Four helms:

| | never burns | holds the burn | pulse (burns each full tank blind) | coach (the AI) | coach vs pulse |
|---|---|---|---|---|---|
| I1 | 178.3 s | 170.0 s | 112.0 s | 110.2 s | 1.6% |
| I2 | 155.9 s | 147.6 s | 107.3 s | 95.8 s | **10.7%** (wins 200 of 200) |
| I3 | 198.7 s | 190.3 s | 152.7 s (2.3 misses) | 136.7 s | **10.5%** |
| I4 | 174.9 s | 166.5 s | 146.9 s (4 misses) | 121.8 s | **17.1%** |

Read honestly:

- **Burning is the race.** Any helm that burns beats one that never does by 35-40%.
- **Holding the burn is a trap.** Holding it down drains the tank once and then keeps it empty: 5% faster than never
  burning. Letting go to refill is the first lesson, and I1 teaches it.
- **Where you burn is worth 10-17% from I2 up.** A blind burner wastes tanks into hard turns and walls and misses rings.
  That is the decision the ladder is built on, and it grows with each level. At I1 there is nowhere bad to burn, so the
  gap is small (1.6%) by design.
- **What the clock does not model:** the AI gunners breaching walls on their own (so the I3-I4 wall cost is an upper
  bound), a person's line (the clock flies the round point perfectly, which is why it shows misses and no wall hits),
  and the shield.

## 3. The walls

Laid by `BreachController.OnCourseRaised` from the broadcast rings: environment prisms (`SpawnablePrism`) in the **Blue
danger** domain, a **checkerboard** disc of them in the wall's plane (`IsWallCell`: every other cell of a 7 u grid), each
7 x 7 x 1.5 and turned square to the ring's axis. Neighbours touch at their corners, so every hole is a closed 7 u square
(9.9 u corner to corner, under the hull's `WallClear`): **you see the next ring through the wall and cannot fly through
it** (Garrett, 2026-11-15: "make the ring visible and maintain the spirit of the level"). Until then the wall was a solid
hex disc (every 9 u) and, from the ring before, hid the lime ring on 39% of I3 legs and 22% of I4's
(`Docs/Reports/SIGHT_LINES.md`); now 1% and 0, with 27% fewer prisms and the same burn lesson (the helm sweep: the burn
still saves 10.5% at I3 and 17.1% at I4). Tests: `No_hole_in_a_wall_admits_the_hull`,
`The_ring_shows_through_its_wall_from_the_ring_before` (46% of lines clear on average, the solid wall 27%).
A broken wall prism grows back **6 s** later, once no hull is at its wall, so every racer meets the wall and a crew that
breaches it breaches it for itself. Which rings are walled is the ring's index, and the wall stands on the ring's axis, so
every peer lays the same walls from the broadcast rings wherever the cell is (a test holds it). Nothing new is replicated.

## 3a. The garden ruins (I4 only, decoration; Yash, 2026-11-24)

The same ruins Spearline lays round its racing line (`SPEARLINE.md` §2a): `BreachRuins` CALLS `SpearlineRuins.Lay` with
Breach's rings and adds no ruin of its own. It states Breach's clearances and leaves out what the walls need left out.

- **Clearances** (`BreachRuins`): a **70 u** clear lane down every leg's flown line (the I4 ring is 54), nothing within
  **100 u** of a ring, only on legs of **300 u** or more. Spearline's own are 60, 120 and 380; Breach's ordinary legs
  are 300 to 380 u, so Spearline's floor would lay none.
- **Bare legs.** A hard-turn leg (160 to 220 u) is too short. A leg INTO a walled ring is left bare, because the hull
  does not fly that leg's line: it swings out round the wall's edge, past the lane. No ruin prism of any leg stands
  within 20 u of a wall's disc.
- **What stands.** Six ruins on every course (the legs into rings 1, 2, 5, 8, 11 and 14), about 420 prisms, measured
  over 100 seeds. **No wheel**: a wheel needs 250 u clear of every ring and no Breach leg has it, so the generator
  stands a pergola there instead. The hook still poses a wheel from the network clock if a course ever fits one.
- **Colour.** Each ruin is one domain colour, Jade, Ruby, Gold in turn round the course (scene > `ruinDomains`; empty =
  Blue), so they read apart from the Blue walls. They are PLAIN prisms in the walls' prefab, not danger.
- **Rules.** The game's own for a prism: a hull or a gun breaks them and nothing grows back. Nothing reads or writes a
  vessel. Every peer lays the same ruins from the broadcast rings (`BreachController.Ruins.cs`); nothing is replicated.

Tests (`BreachRuinsTests`, 100 seeds, in `breach_harness/run.sh`): none below I4, the lane and the ring margin hold, no
ruin on a walled or hard leg, none at a wall, a wheel whole or not at all, six ruins a course, the same lay for the
same rings. Negative control: ruins allowed on a walled leg fail two tests.

**Not measured:** the AI's I4 times with the ruins standing. The offline clock does not model prisms, and the AI
gunners shoot any prism of another domain, so they will spend shots on ruins as well as walls.

## 4. The vessel change (OrcaCrew; the Orca is Garrett's)

One, for the AI only: **`OrcaCrew.RaceCoach`** (`IOrcaRaceCoach`). **The shipped AI helm never burns**: `wantBoost` was
set only when a person held the helm, so an AI Orca flew every race at cruise. The coach is asked only when no person
holds the helm: `wantBoost = RaceCoach != null && RaceCoach.HelmBurns(this)`. With no coach set the AI is exactly as
shipped, and a person's burn never asks it.

`BoostTankSeconds` and `Boosting` were added as read-only accessors for the coach.

**Done since (2026-11-07, Garrett: "get everything shipped"):** every other Orca mode now has a default burn
(`OrcaCrew.HelmAIWantsBurn`, `ORCA_CREW.md`): Breach's rule without its course-specific turns and walls.

## 5. AI

The AI flies the gate race's own steering, with two things from the coach:

1. **Aim.** Into a walled ring, it aims at the **round point** (just past the wall's inside edge) until it is past the
   wall's plane, then at the ring (`AimPoint`, `TryOverrideAim`).
2. **Burn.** `BurnWanted` in order: no burn on a tank under 1 s unless already burning (so it lets go and refills);
   none with the nose more than 8 degrees off the aim; none within 150 u of a hard turn's ring; none into a walled ring
   before the wall is passed, or within 180 u of it.

The Orca's own helm spends the tank. The gunners are the shipped AI gunners, plus **ring shots**
(Garrett, 2026-12-09):
- A flown missile threads a ring for its hull (`ORCA_CREW.md`, "Missiles thread race rings").
- The coach names the next rings (`TryGetRingAhead`), and an AI gunner sends a missile through the next one once it
  is in reach.
- A wall in front of the ring bursts the missile, and the burst breaks the wall.
- The ladder's numbers in §2 and §5.1 predate this: they need a fresh judge.

### 5.1 Re-attack after a missed ring, from the real game (2026-11-17, elemental loop step 2)

The race judge (`Tools/Build/time_ladder_judge.py --mode Breach --hull Orca`, Amoebius headless) showed the AI Orca
timing out at I3 and I4. Only 1 of 8 Medium and Legendary races at those rungs finished on seeds 1-2. The trace showed
it missing a walled ring by a few units and then wandering 50-150 u past it until the clock ran out. Breach now turns on
the gate race's Regatta steering (`AICommitFromApproachPoint`: commit at the approach point and re-attack after a missed
mouth), as Spearline, Grizzly Time, Burrow Run and Lantern Run already do.

| Fresh seeds 4-6 | I1 | I2 | I3 | I4 |
|---|---|---|---|---|
| Legendary, median s | 120 | 116 | 160 | 141 |
| Medium, median s | 126 | 121 | 167 | 150 |

All 24 races finished. Still open: I4 is easier than I3 (0.88x), and Medium is only about 1.05x slower than Legendary.

## 6. Numbers, and where they are authored

| Knob | Where | Shipped |
|---|---|---|
| race length (rings) | FrogletTools > Game Modes > End Game Conditions, "Breach - Gate Target" (`breachGateTarget`) | **16** |
| the ladder | `BreachCourse.ForIntensity` | §2 |
| Orca numbers the cut depends on | `BreachCourse` constants, read back off `Orca.prefab` and `OrcaCrewConfig.asset` by `The_course_is_cut_for_the_shipped_orca` | min speed 8.5, throttle 21.25, boost x5, turn 44 + 0.055/u, tank 3, refill 0.25, danger recovery 3 |
| the burn's thresholds | `BreachCourse` (`BurnAlignDeg`, `HardTurnStop`, `WallStop`, `MinBurnStart`) | 8 deg, 150 u, 180 u, 1 s |
| wall regrow | scene > `wallRegrowSeconds`, `wallRegrowPerFrame` | **6 s**, 40 |
| ruin clearances (I4) | `BreachRuins` (`ClearRadius`, `RingMargin`, `MinLegLength`, `WallKeep`) | 70 u, 100 u, 300 u, 20 u |
| ruin colours | scene > `ruinDomains` | Jade, Ruby, Gold |
| detection clamp | scene > `maxPlausibleSpeed` | **500** (a 115 u/s burn, twice, with room) |
| comeback rate | `ArcadeGameBreach.asset` | **0.25** |

## 7. Assets

All authored by `Tools/Build/author_breach_assets.py` (on `hull_time_race.py`, Thresher Time's scene as the donor): the
card, the scoring rule (`GateRaceScoringRuleSO`), the scene, the preview, the toasts, the registrations. `--check` is the
drift gate. Card art: `render_card_backgrounds.py Breach` (an I4 course with its walls).

## 8. In-editor verification (owed)

1. Open the scene once and save it (it is a text clone); then `author_breach_assets.py --check`.
2. I1, one Orca with AI crew: hold the burn and watch the tank empty and stay empty; let go and it refills.
3. I2: burn into a hard turn and the hull swings wide of the ring; coast it and the ring is easy.
4. I3: the walls stand before every other ring, rounded on the inside of the turn. From the ring before, the lime ring
   shows through the checkerboard. Fly into one: the hull stops dead (no hole lets it through).
   Watch the gunners shoot a breach; the wall grows back 6 s after.
5. I4: a wall on the ring after each hard turn; neither ever meets the other.
6. Two AI Orcas: they burn the straights, coast the turns and walls, and finish. Note any wall an AI hits.
7. MPPM two clients: both see the same walls.
8. I4 (§3a, owed since 2026-11-24, never compiled or run in Unity): six ruins stand between rings in Jade, Ruby and
   Gold, none on a leg into a wall. Fly the line through each: the lane is open. Two AI Orcas still finish; note their
   times against 141 s (Legendary) and whether the gunners waste the wall's shots on a ruin.

## 9. Known limitations

- **A breach is local.** The crew's prism destruction does not replicate between machines, so a wall one client's gunners
  broke can still stand on another's. The walls are laid identically on every peer, and regrow on every peer.
- **The gunners are unmodelled.** The AI gunners breach walls on their own, so the measured wall cost is an upper bound.
- **The clock flies a perfect line.** A person's real cost at the walls is the line round them, and is unmeasured until
  someone flies it.
- **Every other Orca mode's AI still never burns** (§4).
