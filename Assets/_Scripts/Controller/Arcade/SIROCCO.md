# Sirocco (`GameModes.Sirocco = 61`)

> **Flown by the Tiger Moth since 2026-10-29**, when it replaced the Butterfly (`R_VesselActions/TIGER_MOTH.md`): the
> same airframe, dust and modes. "Butterfly" below
> means that airframe.
>
> **2026-12-01: the fun pass, the flues and a target a match reaches** (sections "Fun pass", "The flues" and "The
> target" below). The mode now lays dust tubes in the forest's clearing, and the target is 60 prisms for a one-pilot
> team (105 for two, 150 for three), down from 400.

The Butterfly's **SPACE** game — an erosion race through Rampage's cactus forest. On the Butterfly
**Space is the reach of the Scale Dust**: the capsule hanging below the hull in Dust mode is 60
units long at rest and 150 at Space 10. On opposing mass the dust destroys one prism in three it
touches (it shrinks or steals the others), so the mode is flying **low and long** over the forest,
and a longer capsule is a wider swath. First **DOMAIN** to destroy the hostile-prism target wins.

One of the Butterfly's four element games: **Waystation** (Time, a race), **Dustup** (Charge,
working pilots over), **Tapestry** (Mass, making mass), and this (Space, destroying mass).

| | |
|---|---|
| Scene | `Assets/_Scenes/Multiplayer Scenes/MinigameSirocco.unity` |
| Controller | `SiroccoController : MultiplayerDomainGamesController` |
| Metric | `ScoringMetric.PrismsDestroyed` (5) — **reused** |
| Rule | `SiroccoScoringRuleSO : RampageScoringRuleSO` — Rampage's rule, only the reveal wording differs |
| Turn monitor | `SiroccoPrismTurnMonitor` (Wrecking Ball's shape, its own getter) |
| Target | `EndConditionOverridesSO.siroccoPrismTarget` (**60** for a one-pilot team; the monitor adds 75% for each further pilot on the largest team: 105, 150). 600 until 2026-10-26, 400 until 2026-12-01 |
| Comeback | rate **0.07** — a quarter behind buys 1.05 element levels on 60, 1.8 on 105, 2.6 on 150 |
| Arena | **the flues** (`SiroccoArena`, the mode's own) in the clearing of **Rampage's cactus forest**, which is referenced read-only (four intensity configs) |
| Objective arrow | `HostileMassObjectiveProvider` — the densest standing hostile stand (the point the AI's erosion runs steer to), never the crystal |
| Generator | `Tools/Build/author_sirocco_assets.py` (`--check`) |

## The loop

1. **Dust mode** (right trigger): the wake narrows and the capsule switches on below you.
2. **Skim low over the forest.** Every prism the capsule enters rolls one outcome,
   deterministically per prism so every peer agrees:
   - **another colour's plant** (or neutral mass): destroyed (scores), shrunk, or stolen;
   - **your own colour's plant**: grown, armed (danger) or shielded — your side of the forest gets
     *harder* as you pass, and nothing of your own ever scores.
3. **Come back over the same stand.** A shrunk prism re-rolls (the roll hashes its size), so a
   stand erodes pass by pass rather than in one blast — hence the name.
4. **The hearts are your progression.** When the dust reaches an opposing plant's heart it
   withers the plant the way a joust does, and the heart is **auto-collected** by you
   (`Lifeform.Jousted`). A Space heart lengthens your capsule; a Charge heart sharpens the bite.

`ModeGenre` reads PrismsDestroyed as **Space** — the card's genre petal and the element that scales
the verb are the same element, which is the design of the whole four-game set.

## Reused, and why

- **The metric and rule are Rampage's.** What counts is exactly what Rampage counts: prisms not
  wearing your own colour, credited by whichever machine simulates the attacker (environment mass
  is per-peer, `Docs/ECOSYSTEM.md §27`). The dust already calls `PrismEffectHelper.DamageProportional`
  with the pilot's status, so every destroyed prism was already counted in every mode.
- **The arena is Rampage's**, the same four configs The Bends and Bloomrush reference, and its
  intensity ladder comes with it: the forest's **density** (295 / 217 / 137 / 59 plants). The target
  is one number across the ladder and sits under a quarter of the sparsest rung's forest, so a match
  ends with forest standing — asserted by the generator.
- **The scene** is cloned from Undertow (`butterfly_games_common.py`), with Rampage's own spawn ring
  (500 outside the nucleus) read off The Bends.

## AI

Every AI Butterfly flies **erosion runs**: Dust mode for the whole turn
(`ButterflyAutopilotModeDriver`, see `DUSTUP.md`) and steering to a point **above** the densest
hostile mass (`Cell.GetExplosionTarget`), re-read every 4 s so a pass is finished rather than
abandoned halfway through a stand on a 45°/s hull. Crystal seeking is deliberately overridden — the
objective is mass, not a crystal (the Wrecking Ball shape; the reverse of Rampage's rule, where the
crystal IS the weapon).

### AI trained (2026-11-21, elemental loop step 3)

Raced on the Brood Rush volume books (VC + VD, `brood_judge.py --mode Sirocco`, Tiger Moth against Tiger Moth). In a
1v1 the 600-prism target is never reached in 200 s (every match timed out), and a seat's score is its own wake
(~7k, deterministic) plus what its dust STEALS off the forest (1.8k-14k, the noisy half; neutral forest destroyed is
not VD). None of the erosion-run settings moved it beyond that noise (seeds 1-4, 8 seats): dust hover 0 / 30 / 55 / 90
12.9k / 12.6k / 13.2k / 13.4k, retarget 2 / 4 / 8 s 14.6k / 12.6k / 14.8k, and a run that overshoots the stand by 150 /
400 u (tried in code, not shipped) 16.0k / 14.8k against 15.0k. So `SiroccoSettings.asset` is unchanged.

The one lever that reaches it is the generic AIPilot throttle (0.6 -> 1.0, shipped through the Mass-Space AI plan row,
not the prefab): the faster hull lays ~25% more wake every match; its steals stay noisy.

| Mean seat VC + VD (seeds 11-12) | I1 | I2 | I3 | I4 |
|---|---|---|---|---|
| shipped | 11.7k | 19.1k | 12.9k | 12.8k |
| plan-row throttle 1.0 | 14.0k | 15.3k | 13.3k | 17.5k |

Seeds 1-4 at I2: 15.0k -> 16.6k (+10%). What is still wrong is the kit's, not the AI's: a dust pass destroys one prism
in three it touches, and destroyed neutral forest scores nothing on the volume books, so the hull's Space game pays
mostly for its wake.

## Fun pass (2026-12-01, elemental loop step 1, on paper)

Scored on the six dimensions of `Docs/AI_SYSTEM/TIME_GAME_FUN_SCORES.md` from the code, this doc and the 2026-11-21
judge numbers above. Nobody has flown it.

| | Verb | Flow | Ladder | Feedback | Rivals | Fairness | Fun | Floor |
|---|---|---|---|---|---|---|---|---|
| Before | 4 | 4 | 5 | 5 | 3 | 2 | **3.8** | 2 Fairness |
| With the flues and the new target (est.) | 7 | 7 | 6 | 5 | 4 | 5 | **5.7** | 4 Rivals |

- **The abilities and the game together.** Space on the Tiger Moth is the dust's LENGTH, 60 u at rest and 150 u at
  Space 10, along the hull's own down. A cactus forest is a volume with no down: the dust touches a plant only when
  the belly happens to face it, and a longer dust then reaches mass a pilot was not aiming at. So in the forest the
  element this game is about barely showed (Verb 4), and there was no line to fly (Flow 4).
- **The lowest floor was Fairness: the match did not end.** The judge's 1v1 never reached the target in 200 s. From
  its numbers a seat stole 1.8k to 14k of forest volume in 200 s; a forest prism averages 91 volume (I2: 3,965,178
  over 43,468), and the dust steals as often as it destroys, so that is about 20 to 150 prisms destroyed, 0.1 to
  0.8 a second. At that rate 400 takes 8 minutes or more.
- **Raised through the environment:** the flues, which give the dust a wall to work on and make Space the depth of
  a run; and a target sized from the flues' own yield. The vessel is not changed: one prism in three is still what
  the dust takes.
- **What is still low.** Rivals: the AI's flue run is new steering and unflown. Feedback: every 100 prisms had a
  toast, which a 60-prism match never reaches (the lead-change toast still fires).

## The flues (2026-12-01)

Dust tubes in the forest's clearing (the cell's nucleus, which the planting band is clamped outside): rings of
slabs round a 36 u bore, with more shells behind the first (`SiroccoArena` over `DustTubes`;
`SiroccoController.Arena.cs` lays them through `DustTubeField`). Rampage's cell configs are not edited.

**Why a tube.** Down a bore the wall is under the hull whichever way it is rolled, so a run is in the dust for its
whole length. **Why shells.** The first shell's inner face is 36 u from the axis, the second 72 u, the third 108 u.
The dust reaches one shell at rest (60 u), two from Space 3 (87 u) and three from Space 6 (114 u). Space is how deep
a run bites, and a pilot can see the shell they are one crystal short of.

The clearing shrinks with the rung (490 / 392 / 294 / 196 u), so the flues do too:

| Rung | Flues | Length | Shells | Rings | Shielded rings | Danger mouths | Slabs | What the rung adds |
|---|---|---|---|---|---|---|---|---|
| I1 | 4 | 420 u | 1 | 36 | none | no | 720 | fly the bore in Dust mode: the whole run scores |
| I2 | 3 | 320 u | 2 | 21 | every 4th | no | 945 | the Space 5 start (the standard ladder) reaches both shells; a shield takes two runs |
| I3 | 2 | 260 u | 3 | 19 | every 3rd | yes | 1,140 | the third shell needs Space 6, one more than the start: the team Space crystals (the standard ladder) open it |
| I4 | 1 | 260 u | 3 | 22 | every 2nd | yes | 660 | one flue for everybody, and Space fauna round it (the standard ladder) |

A slab the dust steals turns your colour: your later runs tend it and it no longer scores for you, and a rival's
run can destroy it. A used flue is a patchwork, which is the erosion the mode is named for. Nothing regrows; when
the flues are spent the forest is what is left.

**Rules it keeps** (Palisade's arena is the pattern): laid on every peer from a pure function of the rung, at GO;
every slab is `Domains.Blue` with owner id `SiroccoFlues`, hostile to every team's dust
(`StatsManager.IsFriendlyEnvironmentPrism`), so a slab destroyed scores like any hostile prism; colours are the Blue
domain's own from the worn colour set; the prism is the lit environment prism (`SpawnablePrism.prefab` on
`SiroccoSettings.arenaPrism`). The generator fails if an arena source mentions an input, an element scale or a
vessel status, or if a Rampage cell's nucleus is no longer the radius the flues were sized for.

**The AI flies them** (`TryFlueTarget`, steering only): to a line-up point 300 u outside the nearer mouth on the
axis (skipped when the hull is already coming down the axis), then at a point 90 u ahead of itself on the axis until
it is out of the far mouth, then the next flue; a leg not finished in 22 s is given up; seat N starts on flue N; a flue with fewer than 20
slabs left for its team is skipped, and when none is left the AI flies the forest as before.

## The target (2026-12-01)

**60 prisms for a one-pilot team**, and 75% more for each further pilot on the largest team (105 for two, 150 for
three; `SiroccoPrismTurnMonitor.extraPilotShare`, `SiroccoArena.TargetFor`), so a 1v1 and a 3v3 last about as long.
One number could not do that: a team of three destroys about three times what one pilot does.

The paper model it is sized on (not a measurement): the dust takes one slab a ring a shell and destroys a third of
the plain ones. A run plus the turn to the next flue is 13 to 16 s at 67 u/s.

| Rung | Slabs touched a run | Destroyed a run | A second, one pilot |
|---|---|---|---|
| I1 (one shell) | 36 | 12 | 0.77 |
| I2 (two shells, a quarter shielded) | 42 | 10.7 | 0.76 |
| I3 (two shells at Space 5; three at Space 6) | 38; 57 | 8.7; 13 | 0.66; 0.98 |
| I4 (two shells at Space 5; three at Space 6) | 44; 66 | 7.3; 11 | 0.5; 0.7, plus the forest |

At about 0.75 a second, 60 prisms is about 80 s for a person. An AI flies at 45 u/s unless the Mass-Space plan row
lifts its throttle, and lines up less cleanly; expect 100 to 130 s in an all-AI 1v1. **Time one match a rung** and
move the number in the End Game Conditions window (`Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Sirocco: the flues").
Supply: I1's four flues hold 720 slabs, of which about half can be destroyed by first contacts and re-rolls; a 2v2
needs 210 between the two teams.

## The numbers: measured, modelled, guessed (2026-12-01)

| Number | Value | Standing |
|---|---|---|
| The 400 target was not reached in a 200 s 1v1 | every match timed out | **Measured** headless, 2026-11-21 |
| AI seat score, forest only | 11.7k-19.1k VC + VD, of which about 7k is its own wake | **Measured** headless, 2026-11-21 |
| Forest volume stolen a seat | 1.8k-14k in 200 s | **Measured** headless, 2026-11-21 |
| Forest prisms destroyed a seat | about 20-150 in 200 s (0.1-0.8 a second) | **Derived** from the line above at 91 volume a prism; the judge did not count prisms |
| Slabs a run touches | 36 / 42 / 38 / 44 at the rung's starting Space | **Computed** from `SiroccoArena` (one slab a ring a shell in reach) |
| Slabs a run destroys | 12 / 10.7 / 8.7 / 7.3 | **Modelled**: a third of the plain ones. Never seen |
| A pilot's rate | about 0.75 a second | **Modelled** on a 13-16 s run cycle at 67 u/s |
| Target | 60, plus 75% a further pilot | **Modelled** for 80 s a person, 100-130 s an AI 1v1. The first thing to time |
| AI flue legs of 22 s, skip under 20 slabs | | **Guess** |

**What to measure in the flight.** Switch the `[Arcade]` channel on (FrogletTools > Toolbox > Logging) before the flight: when a match ends the host prints one line (`[Sirocco] I<n> ended at <s> s ...`) with: the match length, the
target, prisms destroyed by team, how many slabs are still neutral, held by a team, or gone, and the AI's runs
started, through and given up. One match a rung, 1v1 and 2v2, gives:

- match length against 90 s: move `siroccoPrismTarget` by the ratio;
- slabs gone divided by runs through: destroyed a run, against 12 / 10.7 / 8.7 / 7.3 (an upper bound, since a
  person's runs are not counted);
- prisms destroyed minus slabs gone: what the forest still contributes;
- runs given up against runs started: can the AI line up;
- slabs still neutral at the end: were the flues spent before the target was reached (supply);
- by eye: at I2, does the dust visibly take the second shell; at I3, does it start taking the third after one Space
  crystal.

## Verification status

**Type-checked and its layout tested, not run.** The original scripts are in the open editor's
`Assembly-CSharp.dll` (2026-12-01), so they compile in Unity. The flues, the AI's flue run and the per-pilot target
were type-checked with Unity's own Roslyn and references outside the editor, and `DustTubesTests` (13 tests: the
flues fit each rung's clearing, a clear bore, no flue inside another, which shells each Space level reaches, the
ladder, the target by team size) passed in a runner outside Unity, with one negative control seen failing (an I4
flue too long for its clearing). Neither is an editor compile or an EditMode run. Also proved: the generator's
`--check` and the clone's diff against its donor. Not proved: that it plays.

## Known limitations

- **The target is a paper model, not a measurement** (section "The target"). It rests on a run taking one slab a
  ring a shell, which nobody has seen. 600 and then 400 were guesses for the forest alone and were never reached.
- **Charge plants are shielded** (the Charge armour law), so the dust sheds their shield first and
  takes them on a second pass.
- **The AI's run is the DENSEST hostile stand, not the nearest.** A bot may cross the forest to
  reach it.
- **Rampage intensity 1 is the heaviest cell in any arcade mode and is not profiled** (CLAUDE.md,
  Rampage) — inherited, not added.
- **Card art** is rendered by `/cardart` (MODEL tier over Rampage's intensity-2 forest, with a gold erosion
  swath cut through one stand). It is staging, not a screenshot.
