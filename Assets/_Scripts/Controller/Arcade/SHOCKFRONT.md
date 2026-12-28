# Shockfront (`GameModes.Shockfront = 119`)

The Stoat's **CHARGE** game: a duel in Dog Fight's Boneyard. Squeeze a trigger to lay a black hole ahead, fly
past beside it to swing round, and when the hole collapses it throws a **ripple** through space. Every rival its front sweeps over
loses one petal of every element. **Every rival stripped is one point.** The first **domain** to the target wins,
golf-timed.

> **2026-12-10 - the hit is the Neck Latch now (Yash).** The Stoat's Charge ability changed from the Ripple to the
> Neck Latch (`R_VesselActions/STOAT_LATCH.md`): the left trigger lunges at the rival in the middle of the screen and
> bites it, and a bitten rival loses one petal of every element. That bite is the same Debuff-class scored hit, so the
> rule, the monitor and the target are unchanged (their names still say ripple). The card, the hint (194), toast 82
> and the preview were re-worded by the generator, which now asserts the latch's config and executor instead of the
> ripple's. The Boneyard's scavengers are latch prey too (a heart each, no points). **First pass only, not flown:** see
> "After the latch" at the end. Where the text below says ripple or strip, read latch or bite.

Built 2026-11-15 for Garrett's "make all the missing games" (`Docs/ElementalLoop/GAME_KIT_ROSTER.md` row 29, which
reserved the ids: `GameModes` 119, hint toast 194).

> **Status.** Authored headless on 2026-11-15 (`claude/stoat-arcade-games`). The generator, the shared gates and the
> reference compile ran; **nothing here has been run in the Unity editor, and nobody has flown it.** The target (10) is
> a first cut.

| | |
|---|---|
| Scene | `Assets/_Scenes/Multiplayer Scenes/MinigameShockfront.unity` (cloned from `MinigameUndertow.unity`, as Dustup is) |
| Controller | `ShockfrontController : MultiplayerDomainGamesController` |
| AI | steering-only hunters inside the controller (below) |
| Metric | `ScoringMetric.CombatPoints` (8), reused. The genre badge reads Charge through `ModeGenre`'s metric fallback |
| Rule | `ShockfrontScoringRuleSO`: a Debuff-class hit (a ripple strip) pays **1**, every other class **0**; breakdown is `DebuffHitsLanded` |
| Turn monitor | `ShockfrontRippleTurnMonitor : CombatPointTurnMonitorBase` |
| Target | `EndConditionOverridesSO.shockfrontRippleTarget` (**10**) |
| Comeback | rate **0.6**: a quarter behind (2.5 hits) buys 1.5 element levels; on the Stoat Charge is the ripple's reach |
| Arena | Dog Fight's **Boneyard**, referenced read-only (four intensity configs), Dog Fight's spawn ring and crystal volume |
| Objective arrow | `BendsObjectiveProvider`: the nearest rival pilot |
| Toasts | 82 (a ripple hit: `DebuffHitsLanded` rose), 128-130 (shared race beats via `DomainRaceToasts`), 194 (the hint), 30 (comeback) |
| Generator | `Tools/Build/author_shockfront_assets.py` (`--check`) |

## The loop, in the Stoat's own terms

The Stoat flies the swing (`R_VesselActions/STOAT_DIPOLE.md` §1b): a trigger lays one black hole 150 u ahead and 35 u to
that side, passing beside it swings the hull toward it by the angle the stick asks, and the hole collapses when the swing
ends, is passed or runs out of time. Its **Charge ability is the Ripple** (§1c), passive: every collapse throws a front
from where the hole was, 54 u x Charge (x1 -> x2), and Accretion (Space 5) widens it by up to 40%. A rival the front sweeps over is stripped of one whole petal of every element it holds (shed as crystals round
it, or with Charge 5's Siphon handed to the Stoat). Creatures it reaches die.

So a round reads: **swing round close to a rival, so your hole collapses where they are flying.** The Boneyard's wrecks
are cover to swing round and canyons to lose a hunter in.

## The one vessel change (made on the vessel, not by the mode)

Until 2026-11-15 the Ripple took petals but was **not a scored hit**: it never passed `CombatHitDrain`, never silenced
its victim and scored in no mode. That broke the one-to-one rule every other petal take keeps (`SILENCE.md`: "a scored
hit and a petal theft are one event"), and it left the Stoat with no Charge game possible. Fixed on the Stoat:

- `StoatRippleExecutor.ReportHit`: on the machine that owns the Stoat, each strip is admitted through
  `CombatHitDrain.TryAdmitPetals` as `CombatHitClass.Debuff`, priced in the four petals it takes (a four-second silence),
  and raised on `Event_CombatHitStats` (`StoatRippleConfigSO.onCombatHitLanded`, `hitCooldownSeconds` 0.5).
- A **silenced** Stoat's ripple strips nothing on any peer (`VesselSilence.IsSilenced`, published to every peer).
- The take itself is unchanged: the per-peer strip through `AccrueElementalLoss`, ward honoured.

This touches every mode the Stoat flies (Slingshot, Warpline, Regatta): a ripple now silences the rival it strips. That
is what `SILENCE.md` asks of every hit. Queued for the Stoat's owners through `/approve`.

## The AI

`ShockfrontController.ArmHunters`: every AI Stoat's steering runs at a lead point on the nearest opposing pilot
(`aiInterceptLeadSeconds` 0.8 of the rival's velocity, humans counted `aiHumanFocus` x2 nearer, re-chosen every 1.5 s).
That is all. The Stoat's own autopilot lays a hole whenever its target is 20 deg or more off the nose and about 123 u
away (`StoatSlingExecutor.AutopilotSwing`, the replicated press), so a hunter turning toward a rival swings round, and its
hole collapses when the swing lets it go. The generator fails if the controller presses an input or reads the Stoat's
configs (the LOCKED vessel rule).

## Intensity

The Boneyard's own ladder (Dog Fight's, `DOGFIGHT.md`): the same four configs, so intensity is the wreck field's
density. Nothing is forked. The seat's AI difficulty is the opponent's skill, never the intensity.

## Verification and known limits

- Authored headless. The scene is a text clone; the Editor owns its fileIDs once committed (`committed_scene`).
- Not flown: whether ten hits is a good race length, and whether the hunters sling close enough often enough, are the
  first two things to watch. If the AI rarely strips, lead it to a point BESIDE the rival rather than at it.
- No offline race model: this is a Charge duel, so it is not a self-play training ground yet.

## After the latch (2026-12-10): what the first pass did not do

- **No rung has a giant.** The Charge-5 plan asks for a giant on a Shockfront rung so the player meets Big Game. The
  Boneyard has no flora, and a swarm with nothing to graze starves down (`SwarmFauna.Starving`). A rung with a giant
  needs its own cell (a fork of one Boneyard rung with a food band for the giant), and that is an ecology decision to
  make by flying it. Until then Big Game is met in the Swarm cell.
- **The rungs are not re-tuned.** Target 10, comeback 0.6 and the AI's retarget numbers were set for a passive ripple
  that hit everything within reach. A latch is one aimed press per 1.2 s on one rival, so a race to 10 may run long.
  Fly it before changing the target.
- **The AI.** A hunter's nose is steered at its rival by this mode (unchanged), and the Stoat's own autopilot presses
  the latch when a rival has sat inside a 9 degree cone of its nose for 0.5 s (`StoatLatchConfigSO`, belief only).
  Whether it bites often enough is the first thing to watch.

## AI (step 3), 2026-12-28

Plan step `charge-arcade`. A hand search of the two AI numbers in `ShockfrontSettings.asset` (`aiRetargetSeconds`,
`aiInterceptLeadSeconds`; `aiHumanFocus` is never searched), flown in the real game headless (Amoebius,
`Tools/Compute/evaluators/charge_ai_search.py`, the commands `UNDERTOW.md` proved on 2026-12-27). Nothing here was
flown in Unity.

- **The match:** four Stoats, 2v2 (Jade against Ruby), every seat the mode's own AI at Legendary, 300 s or the game's
  own 10-point team target, on I1 to I4, three seeds a candidate (1, 2, 3).
- **The score:** points a seat a minute, pooled over a rung's seeds (points summed over minutes summed). Composite =
  mean of I1-I4 + half the worst rung. Petals taken a seat a minute are logged beside it.
- **What it measures:** both teams fly the same numbers, so the score is how much combat the AI produces, not who
  wins.
- **The bar:** the shipped numbers' composite on each single seed; the largest minus the smallest is the swing. A
  candidate below shipped after its first seed is flown no further.

<!-- ai-step3-table:start -->
Search seeds 1, 2, 3; 56 matches flown so far. I1-I4 are points a seat a minute; petals are taken a seat a minute.

| Candidate | Seeds | Composite | Shipped, same seeds | I1 | I2 | I3 | I4 | Petals I1-I4 | Mean match s | Ended on target | Result |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| `shipped` | 1,2,3 | 5.53 | 5.53 | 1.65 | 5.54 | 4.49 | 7.14 | 0.00 / 0.14 / 0.59 / 0.00 | 55 | 12 of 12 | the bar: single seeds 5.40, 9.05, 7.11, swing 3.65 |
| `aiInterceptLeadSeconds=0.4` | 1 | 3.75 | 5.40 | 2.67 | 2.55 | 2.55 | 2.40 | 0.00 / 2.41 / 2.35 / 2.40 | 93 | 4 of 4 | dropped after its first seed |
| `aiInterceptLeadSeconds=1.6` | 1,2,3 | 6.20 | 5.53 | 3.36 | 4.29 | 5.21 | 5.24 | 0.00 / 0.33 / 1.30 / 0.13 | 41 | 12 of 12 | inside the swing; loses I2, I4 |
| `aiRetargetSeconds=0.75` | 1,2,3 | 8.57 | 5.53 | 6.09 | 4.90 | 6.22 | 7.26 | 0.00 / 0.42 / 0.00 / 0.20 | 29 | 12 of 12 | inside the swing; loses I2 |
| `aiRetargetSeconds=3` | 1 | 4.58 | 5.40 | 6.69 | 4.65 | 1.13 | 3.59 | 0.00 / 2.04 / 0.00 / 0.00 | 67 | 4 of 4 | dropped after its first seed |
| `aiRetargetSeconds=0.375` | 1,2,3 | 4.83 | 5.53 | 3.59 | 6.78 | 0.85 | 6.40 | 0.00 / 0.70 / 0.28 / 0.40 | 65 | 11 of 12 | below shipped; loses I3, I4 |
<!-- ai-step3-table:end -->
