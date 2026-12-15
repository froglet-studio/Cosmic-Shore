# Friction hunter AI - the Rhinos that chase, harass and catch the Squirrels

> **Status (2026-12-08).** Authored, unit-tested outside Unity (13 of 13, one negative control fired), **not compiled in
> Unity, not flown**. Nothing here has been seen in the editor.

## 1. Where the training data came from

The ask: use the Rhino's own Charge-game AI data if there is enough, else the data of a vessel whose AI can play its
own Charge game, to make the Friction hunters better at chasing, harassing and catching Squirrels.

- **The Rhino's Charge game is Bullrush. There is no data for it.** No recorded flight (`Docs/AI_SYSTEM/VESSEL_MODE_CHART.md`
  lists Rhino flights in BroodRush, Cleave, Headlong, Landslide, Regatta, Windrow and others, none in Bullrush), no
  `LEARNED_DRIVES_Bullrush.md`, and `BULLRUSH.md` says the mode is "authored headless, not yet run in the editor". Its
  AI is Jackstraw's hunter with Rhino numbers.
- **The one vessel with a built AI on its own Charge game is the Swordfish: Riposte**
  (`Docs/ElementalLoop/STATUS.md`, "Swordfish Charge | 3 AI on I1-I4 | built"; `RIPOSTE.md` sections 3-5). Its data is
  a real-game judge (Amoebius headless, 24 of 24 matches ended, median 96 s, against Jackstraw's hunter's 21 s slow
  knot at 30 u/s). It is hand-set from that judge, **not a search**, so what carries over is its measured *shape*, not
  fitted numbers.
- The Rhino and the Swordfish share the ramp (speed that winds up only on a straight line, graded by fuel;
  `RHINO_RAMP_BOOST.md`), which is why that shape transfers.

## 2. What was wrong in Friction

The hunters flew the stock autopilot (`AIPilot.SelectClosestOpponent`): aim at the nearest non-teammate's CURRENT
position, at the skill throttle (hunter skill is 0 / 0.34 / 0.67 / 1 by intensity, so 0.6 throttle at I1: 30 u/s on a
50 u/s Rhino, slower than a cruising Squirrel at about 60). No lead, no run-through, the hull's ramp policy pressing
only on a tight straight. Riposte measured the same pilot as a slow knot.

## 3. What changed

| Piece | What it does |
|---|---|
| `Friction/FrictionPursuit.cs` | Pure functions: Chase / Extend legs, the intercept lead, the through-point, flank offsets, prey cost. Held by `FrictionPursuitTests`. |
| `Friction/FrictionHunterPilot.cs` | Server-only pilot, input only (`SetExternalTargetProvider`, `SetThrottleFloor`): the Rhino is untouched. |
| `Friction/FrictionHunterTuning.cs` | Every number, authored on `FrictionController` (`hunterTuning`), per intensity. "Use Hunter Pilot" off restores the stock autopilot. |
| `Resources/AIBoostPolicies/RhinoAIBoostPolicy_Friction.asset` | The Rhino's ramp policy in Friction (found by `AIBoostPolicySO.ForMode`): ramp on a 30 degree straight with 0.6 s of runway, never brake before the prey (Riposte's tuning, same `RampBoostAIPolicySO`). |
| `FrictionController` | Arms the pilot after the countdown, ticks it each frame the turn runs, disarms it when the turn ends. `IsHunter` is now public. |

**Chase** aims at where the prey will be (course x speed x lead, lead capped by intensity, the hunter judged at no less
than 90 u/s so a hull winding up from rest does not lead by minutes) and runs **on past** it, so the hull passes through
the prey: a catch is the Rhino's own scored **gore** (section 4). **Extend** runs straight on after
a miss so the ramp can wind up again, the shape that ended Riposte's knot. **Harass**: a hunter takes the cheapest prey
(near, ahead), but a prey inside its 1.4 s post-catch window (a touch costs it nothing) costs 3x and a prey other hunters
are already on costs more per hunter, so the pack spreads over the party; a hunter that is not first on its prey leads
it further and from alternating sides, so a Squirrel that jinks from one meets the next. With only one Squirrel left
the hunters stay on it.

| | I1 | I2 | I3 | I4 |
|---|---|---|---|---|
| throttle floor | 0.9 | 1 | 1 | 1 |
| max lead (s) | 0.6 | 1 | 1.4 | 1.8 |
| overshoot (u) | 90 | 130 | 170 | 210 |
| run-out (u) | 140 | 180 | 220 | 260 |
| aim miss (u) | 24 | 14 | 6 | 0 |

The hunter count (2/3/4/5), skill, dormancy at I1-I2 and placement are unchanged.

## 3.1 Fix (2026-12-08): "not a single Rhino chased me", on I1, I2, I3 and I4

That report came from a flight on 2026-12-07, BEFORE this pilot existed (it was written 2026-12-08 and has not been
compiled in Unity since), so it is a fault of the stock autopilot and of the spawner under it, not of this pilot.

**The cause, read from the code: the hunters could be seated on the human's own domain.** The launch panel places one
AI per seat over the humans (`ArcadeGameConfigureModal.ReconcileAiPlacements`, on a real domain, balanced), and
`ServerPlayerVesselInitializerWithAI` seated a placed AI on its placement BEFORE asking the mode, so Friction's
`ResolveAIDomain` (Blue) was skipped for those hunters. A hunter on the human's domain is a teammate:
`AIPilot.SelectClosestOpponent` skips same-domain pilots, so it never chased anyone, and its crystals counted for the
humans. Fix: the base asks `HonorsPlacedAIDomains` first (`PlacedAIDomain`, pure and tested); Friction answers false,
so every hunter is Blue. This pilot targets by `FrictionHunterTag`, not domain, so it would have chased anyway.

Smaller changes in the same pass, not the cause:
- A run-out is kept inside a ball round the prey, not the world origin (`FrictionPursuit.RunOutPoint`). An earlier
  note here said the course runs 4000 u down +z; that was wrong: the scene authors one segment of length 1 with no
  scaling, so the arena sits near the origin.
- A chase whose clock runs out is a miss only inside `closeRange` (400 u); farther out it goes on
  (`FrictionPursuit.MissedChase`).
- Unchanged and by design: at I1-I2 the hunters hold still until a human takes the first crystal
  (`hunterDormancyMaxIntensity`).

## 4. The catch penalty (2026-12-08)

**A catch is one scored gore, and Friction's stake rides on it.** The Rhino already owns a PvP contact — its **Gore**
(`RhinoGoreBySkimmerEffectSO` + `VesselCombatHitByGore`, both in `RhinoSkimmerImpactorDataContainer`): the reporter
admits the contact through `CombatHitDrain.TryAdmit`, the take knocks the victim's petals loose, the hit silences them
for what it is worth, and the whole event is published on `Event_CombatHitStats`. Friction adds a **life** by listening
to that channel (`FrictionController.HandleCombatHitForCatchPenalty`, server-side), rather than by running a contact
effect of its own.

That is what makes the penalty legal rather than merely tidy: PvP is petals only (LOCKED, Garrett 2026-10-10) and
immunity from the score is the same as immunity from the theft, so a life taken OUTSIDE that gate would let a warded
pilot keep every petal and still lose a life. Riding the admitted hit also means the gore's 1.4 s same-victim cooldown
paces the life loss (no second window to keep in step), and a contact the gore refused — too slow to ram, or a Squirrel
backing into a hunter — costs nothing.

**What was there before, and why it went.** `VesselLifeLossByHunterSkimmerEffectSO` was a second, parallel contact
effect on the same container. It is **deleted** — script, asset and container entry — on four counts: it muted an input
for 3 s, which the locked rule names outright; it decremented a life without admitting the hit, breaking the
one-to-one; it kept its own 2 s invulnerability window beside the gore's 1.4 s one; and as a mode-specific effect on a
SHARED vessel container it sat against "a game mode never changes the vessel".

**Why a catch cost nothing before this.** The gore's ram-speed gate is Charge-scaled (`RhinoGoreSpeed`: 150 u/s at
Charge 0 falling to 50 u/s at Charge 10) and a hunter never collects a crystal, so it flew every run at Charge 0 and
needed **three times** a Rhino's 50 u/s cruise to score at all. Below the gate the contact is neither scored nor
robbed, so a hunter ran a Squirrel down for free. `hunterChargeByIntensity` seeds it
(`FrictionHunterVesselInitializer.SeedHunterCharge`) — the hunter pilot's loadout, not a change to the kit, the same
category of decision as its count and skill.

| | I1 | I2 | I3 | I4 |
|---|---|---|---|---|
| hunter Charge | 3 | 4 | 7 | 10 |
| ram speed a gore needs | 120 u/s | 110 u/s | 80 u/s | 50 u/s |
| petals | spill | spill | stolen | stolen |

Two things shape that curve. The **ceiling** is the hunter's own top speed: its ramp fuel starts empty, so it tops out
at the fumes ramp (125 u/s) until it ploughs some — a rung asking for more can never be caught, which is the very bug
this section fixes, so I1 sits just under it at 120 and an I1 catch needs a near-full ramp. The **crossover** is the
Rhino's own Charge-5 *Gore Steal* upgrade, deliberately inside the curve: at I1-I2 a catch SPILLS the petals as free
crystals the Squirrel can chase back, and at I3-I4 the hunter TAKES them. `requireFasterThanVictim` stays ON
throughout, so a Squirrel that keeps its speed up is not caught by a hunter merely touching it.

**Unverified:** every number here is reasoned from the shipped assets, not flown.

## 4.1 The roster: the pack PLUS the racers (2026-12-08)

Reported: "the AI opponents didn't seem to load into the match on any Intensity." They did not. `ResolveAICount`
returned the hunter count **alone**, so `RequestedAIBackfillCount` — every AI opponent the launch panel was asked for
— was discarded at every intensity. The card authors MinPlayers 1 / MaxPlayers 4 and `AIDifficultyRules.IsOfferedFor`
excludes only `Random`, so the panel offers both a player count and an AI difficulty for Friction and neither did
anything: a host could add three AI, launch, and race alone. **A control that silently does nothing is the defect, not
the count.** This is the other half of the bug that `HonorsPlacedAIDomains => false` fixed: that stopped the panel's
*placements* leaking onto the hunters, and this stops its *count* being dropped.

The roster is now `[racers..., hunters...]` — racers dealt FIRST (changed 2026-12-11, section 4.2), which is the
ordering every per-seat override keys off, established in `ResolveAICount` and nowhere else:

| Seat | Domain | Hull | Skill | Hunter tag | Start pose |
|---|---|---|---|---|---|
| hunter | `Blue`, placements ignored | `hunterVesselClass` (Rhino) | the intensity curve | yes | the stalking ring |
| racer | the host's placement, else balanced | the base's clamped pick (Squirrel) | **null** → the panel's difficulty; flies the Skim Race pilot (4.2) | no | the pose it drew |

**Placements are honoured for racers and ignored for hunters, and that split is why the lookup is in this class.**
`HonorsPlacedAIDomains` has to be off for the mode — on, a placement lands on a HUNTER and the autopilot's
same-domain skip leaves the pack never chasing anyone — but off in the base means off for the racers too, so a racer
the host put on Ruby would silently get a balanced pick: the same dead-control defect as the dropped count, one layer
down. `ResolveAIDomain` therefore reads `RequestedAIDomains[seat]` for a racer through the base's own
`PlacedAIDomain` helper, and returns a placed domain AS GIVEN — the base's note is that quietly moving a seat off Gold
in a two-domain lobby is the "cannot add to gold" playtest defect.

Four couplings, each of which would be a bug if missed:

- **The tag is hunters only.** `FrictionHunterTag` is what the pack reads to skip its own and what
  `FrictionController` reads to price a catch, so tagging a racer would make it invisible to the hunters AND exempt
  from the catch penalty — a free win. Read off `aiPlayer.NetDomain.Value`, which the base sets before the hook.
- **The ring is indexed by HUNTER, not by seat.** Racers are dealt first, so a hunter's ring slot is its seat minus the
  racer count (`HunterRingSlot`), and the slot COUNT must be `HunterCount`; passing `aiCount` would spread the pack over
  an arc sized for the racers.
- **A racer keeps the pose it drew.** It starts the race with the party it is racing; the stalking ring would put a
  rival a thousand units from the first crystal.
- **Skill is null for a racer**, or the host's difficulty pick does nothing.

A racer needs no change in the pilot: `IsLivePrey` excludes hunters, not AI, so the pack chases racers like humans.
`AllHumansEliminatedTurnMonitor` still counts humans only, so a racer dying does not end the run, and
`FrictionScoringRuleSO`'s domain sums make a racer a rival that actually scores.

**Unverified, and worth a look:** the crowd/flank spreading was tuned against a party of humans; a racer is an AI that
can out-fly one. A 4-player I4 match is now 1 human + 3 racers + 5 hunters = 9 vessels.

## 4.2 The racers fly the Skim Race pilot, and the card seats them (2026-12-11)

Reported (a playtester): "there are no Squirrel AI opponents in the match on any Intensity level." Two causes:

- **Nobody seated one.** The card opened with `MinPlayersAllowed: 1`, the number of seats the launch screen OPENS
  with (`SO_ArcadeGame`'s tooltip: "with fewer pilots in the party, AIs fill up to it"), so a solo launch at any
  intensity had zero AI seats and the roster was the pack alone. The card now opens with **4** (its maximum): a solo
  host starts with three placed racers, and can still remove each one (the floor is `FewestSeats`, one).
- **A racer flew the platform autopilot**, which knows nothing of skimming. `SkimRaceAIDeployment` now claims Friction:
  every Squirrel AI seat (and a person's own Squirrel handed to the AI with the Third Eye's You / AI toggle) flies
  `SkimRacePilot` with a `CrystalTrackObjective`, exactly as Skim Race's AI do, on the scene's own
  `SpawnableWaypointTrack` ring for its domain's crystal. The Rhinos are not Squirrels (`FliesHull`), so they keep
  `AIPilot` and the hunter pilot. The policy is the GENERAL one (`SkimRaceAIConfigSO.LoadDefault`): the per-intensity
  tuning files are fingerprinted to Skim Race's maps and Friction lays its own ring. The handicap is the seat's lobby
  difficulty, as in Skim Race.

What moved with it:

- **Racers are dealt first** (4.1): the base reads the seat's own difficulty, hull pick and placement BY SEAT INDEX, so
  with the pack first a racer read past the end of the panel's lists and a hunter took its pick. The difficulty is now
  what the Skim Race handicap is built from, so the misalignment would have been visible.
- **A lane is a seat this pilot flies.** `SkimRacePilot.ResolveLane` ranked a seat among EVERY AI seat by domain; Blue
  (3) sorts before Gold, so a Gold racer under a five-hunter pack skimmed five lanes higher than the racers alone need.
  It now ranks only seats on a hull the pilot flies. No change in Skim Race (every AI is a Squirrel); in Regatta an
  ally AI on another hull no longer takes a lane it never flies.
- **The low intensities' quiet start waits for a HUMAN's crystal**, as `HandleCrystalCollectedForHunters` always said;
  the code checked only "not a hunter", and a racer takes its first crystal within seconds.
- **A Friction race is not filed with the Skim Race recordings** (`CrystalTrackObjective.RecordsManualRaces` is Skim
  Race only): `BenchmarkResults/SkimRaceAI/manual_I<n>` would otherwise mix Friction runs in with Skim Race's.

**Not done:** the racers do not dodge the hunters (the pilot has no notion of a pursuer), and a racer the pack
eliminates keeps flying (`IsEliminated` changes nothing on the hull, as for a human). Not compiled in Unity, not flown.

## 4.3 The pack hunts the people, not the racers (2026-12-11)

Reported: "most of the Rhino chasers don't chase the player, they dog fight with each other; one chased me in I4".
The hunters never target each other (the pilot skips anything carrying `FrictionHunterTag`, and the stock lock skips
the Blue hunters' own domain). What changed was the prey pool: since §4.2 the card seats AI racers by default, and the
pilot treated every non-hunter as prey and spread the pack over them (`crowdPenalty`). With one person and three
racers most hunters tailed racers near the ring, which reads as Rhinos dogfighting, and only the odd one came for the
player.

Fix: `FrictionPursuit.InPreyPool`. A person is always prey; an AI racer only once no person is left alive, unless
`FrictionHunterTuning.chaseRacers` is on (off by default). The pack still spreads and flanks, now over the people.
Not flown yet.

## 5. Not done, and open

- **Not compiled in Unity and not flown.** `FrictionHunterPilot` and the controller edits were never compiled; only
  `FrictionPursuit` and the tuning run, in the stub harness, not Unity. No Python on this machine, so the project gates
  (`check_agent_first.py`, `unity_refcompile`, `approvals.py check`, `who_works_where.py`) did not run.
- **The Rhino's ramp fuel starts empty** (earned by ploughing prisms), so a hunter tops out at the fumes ramp, 125 u/s,
  until it ploughs some. That already beats a 60 u/s Squirrel; whether a hunter earns enough fuel from the course to
  matter was not measured. It is also the ceiling on the Charge curve in section 4: at I1 (120 u/s) a catch needs a
  near-full ramp, so if I1 reads as "they never catch me", that pairing is the first thing to measure.
- **A life is still invisible.** `IRoundStats.Lives` replicates and now moves on every catch, but it reaches no UI
  anywhere in the project, so the only thing a caught Squirrel reads is the petal loss and the silence. A 2D lives
  counter is the WRONG fix (a world fact is shown in the world, in 3D — LOCKED, Garrett 2026-10-21): the honest
  channels are the ones the rule names, the hull's own petals and element morphs, so the remaining work is to make the
  hull show how close it is to its last life rather than to print "3".
- The numbers are hand-set from Riposte's shape, not searched, and nothing measures a catch rate. A search would need an
  evaluator (lives lost per minute against a scripted Squirrel) and a plan step: this is a Party game, so it serves none
  today (`AI_PLAN.md`: work off the plan is a proposal to Garrett first).
- `preyInvulnerableSeconds` (1.4) mirrors `VesselCombatHitByGore.sameVictimCooldownSeconds`; keep them equal (section 4).
- Hunters on a Squirrel with no `RoundStats` row treat it as live.
- **To watch in a flight:** a hunter's speed (should pass 100 u/s on a straight), passes that run on rather than circle,
  two hunters taking different Squirrels, and lives lost per minute against the old autopilot (switch "Use Hunter Pilot"
  off for the comparison).
