# Undertow — Technical Documentation

## Overview

Undertow is the **Scarab-only cavitation duel**, and The Bends for the hull whose blast is a
sideways **plate** rather than a cone. Two to four Scarabs hunt each other through Wildlife
Liberation's caged arena with no guns and no hoops: the juke dash's **cavitation plate** — a
cylinder sweeping out from the hull along the dash and MIRRORED behind it, so it drags whatever is
behind you forward through you (SCARAB.md §3.7, §3.9) — is the only weapon, and two things it does
score:

| what the plate catches | what happens | points |
|---|---|---|
| an **opposing pilot** | the plate's all-element decaying debuff — every element stripped for four seconds, one **BEND** | **3** |
| a **creature** (its heart inside the plate) | the Squirrel's joust: the heart is freed, the body unravels from the heart outward and stands as a skeleton, one **KILL** | every **5th** kill pays **3** (one bend) |

First DOMAIN to **12 points** wins — four clean bends, twenty kills, or any mix.

**The Charge standard (Garrett, 2026-12-09).** Undertow used to pay 1 per kill over Wildlife Liberation's
550-creature swarm, and players stopped hunting each other. Like every Charge arcade game it now flies the standard
wildlife (`Assets/Resources/ChargeWildlife.asset`, about 11 creatures of nine kinds, the Ray among them, very few
QuadFish) instead of the arena's swarm, and five kills pay one bend (`ScoringRuleSO.creaturesPerPayout`). One table
writes both: `Tools/Build/charge_wildlife.json`, `author_charge_wildlife.py`. The arena's cages are unchanged.

So a round reads: **find a rival through the cages → dash beside them → the plate takes them, and
everything behind you → drag the swarm through it on the way to the next.**

## Why this needed no new weapon, resource, or ability

The Scarab already had everything: the plate fires off a committed juke, on its own CHARGE-scaled
cooldown (2.5 s at rest), and its container has debuffed any pilot it engulfs since the hull
shipped (`ScarabCavitationDebuffByExplosionEffect`, −0.5 on every element over 4 s). What was
missing was that nothing COUNTED the debuff and nothing let the plate reach a creature's heart.

## The platform change: the plate scores, and kills through a heart

`ScarabCavitationExplosionImpactorDataContainer` gains two effects, beside the two it carried:

1. **`VesselCombatHitByCavitation`** (`VesselCombatHitByExplosionEffectSO`, `hitClass = Debuff`)
   — the same script The Bends stamped for the Dolphin's cone. `requireDebuffableVictim` on: the
   score must follow the effect, so a pilot warded against Explosion-class debuffs
   (`ResourceSystem.IsImmuneTo`) pays no point. `requireOwningMachine` on: the plate exists on
   exactly one machine today (the local pilot's; the host's for an AI — `ScarabJukeController`
   gates the fire path on `IsLocalPilot`), so this is belt-and-braces, but it is exactly what
   stops a future replay of the blast onto a second machine from double-crediting. Its
   `sameVictimCooldownSeconds` (1) matches the debuff effect's own cooldown, because the plate
   resolves its vessel contacts over several frames and both effects need one per-victim window.
2. **`ScarabCavitationWitherLifeformEffect`** (`ExplosionWitherLifeformByCrystalEffectSO`,
   `faunaOnly`, own-domain NOT spared) — the Sparrow warhead's creature kill, on a plate.
   `ExplosionImpactor.SweepLifeformHearts` already runs on the cylinder path with the plate's own
   narrowphase; it was skipped only because the container authored no lifeform-crystal effects.
   Wildlife is quarry whatever colour it wears, for the reason Wildlife Liberation records: fauna
   spawn in ONE colour, so sparing your own would switch off half the mode for whoever shares the
   swarm's colour — and the plate's prism half already killed creatures of every colour by
   shredding their bodies.

Both land **platform-wide** — the plate now scores a Debuff-class hit in every mode (paid only
where `PointsForCombatHit` is non-zero: here) and kills a creature through its heart in every
mode (Scramble's and Tollway's cleanup crews were already dying to the plate's prism half; now a
creature whose heart is swept but whose body is not also dies). Counted everywhere, scored in one
place — the split Dog Fight established.

## The second platform change: an AI Scarab can dash

Shared with Wrecking Ball and recorded there: `ScarabJukeController.TryAutopilotDash`. Without it
this mode's AI would have been an opponent that could not play — the juke, and so the plate, was
inert under autopilot.

## Scoring: two stats, one fold, no new metric

`UndertowScoringRuleSO` keeps `metric = CombatPoints` (bends, already weighted at 3 by
`CombatHitScoring.Credit`) and folds kills in through **`DomainValue`** — the seam Switchback added
so that a domain's score is read in five places that can never disagree (`Remaining`,
`ResolveWinner`, `ResolvePlacementOrder`, `DomainDelta`, the HUD's domain boxes):

```
DomainValue(d) = Σ CombatPoints(d) + killPoints × Σ LifeformsKilled(d)
```

**The stated cost.** `ScoringRuleSO.LiveMetric` (the per-player HUD card) is not virtual and reads
the single metric, so the per-player card sees BENDS alone (×3) — the comeback deficit USED to as
well, and since 2026-09 reads the rule's `DomainValue` like everything else, while the goal row, the
domain boxes, the end condition and the placement order see bends plus kills. The scoreboard's
secondary line is the honest breakdown ("2 bends · 3 kills"). This is deliberate: the bend is the
act the mode is named for, and a new `ScoringMetric` member for a stat the platform already
counts would be a new metric whose SOURCE is not new — the bar CLAUDE.md sets for one.

Both raw counts travel in the final-score snapshot (`SyncFinalScores_ClientRpc` carries
`CombatPoints`, `DebuffHitsLanded` AND `LifeformsKilled`), or every loser's breakdown would read
0 on a client.

## The arena — Wildlife Liberation's, referenced and read-only

The mode wants exactly what that cell authors: a very heavy swarm of small creatures, bigger ones,
and the biggest and toughest, roaming ONE arena-wide band through three concentric cages at
1050 / 600 / 200 that the plate tears through; and a four-rung intensity ladder (`Wildlife
Liberation Cell Config 1..4`, referenced, never forked — the cell is per-ARENA, not per-mode, the
Salvo-in-the-Boneyard rule). A nucleus-less cell, which forces two scene edits the Bends donor
did not have:

- **the spawn ring** is Wildlife Liberation's own (floor 1150, equatorial) — the donor's
  "500 outside the nucleus" would collapse to 500u with no nucleus, inside the middle cage;
- **`noNucleusSpawnRadius = 480`** — the Dog Fight rule: a cell with no nucleus must author the
  omni-crystal respawn volume, or every crystal falls through to the arena's exact centre. The
  donor's `IntensityScaled` crystal ladder (2p / p / p−1 / 1) is kept; a Scarab forges balls
  from them, which here are a distraction rather than a tool, and a scarce one.

Two consequences worth stating: a ball forged here has no court to bounce off (the drag ramp
settles it — SCARAB.md §4.1c, a soft boundary), and the cages are triad-painted, so the plate
also shreds cage bars; nothing scores for that here (the metric is bends and kills), so the
erosion Wildlife Liberation accepted deliberately is just texture in this mode.

## AI

Every AI Scarab HUNTS (`UndertowController.ArmHunters`): `SetExternalTargetProvider` runs its
steering at an intercept point ahead of the nearest opposing pilot (humans preferred ×3, The
Bends' `aiAimHumanFocus`), falling back to the arena centre — where the innermost cage and its
wildlife are — with no rival alive. On its own 0.4 s clock it asks the juke for a committed dash
toward the rival whenever they are within `aiDashRange` (120u), else toward the densest hostile
mass (`Cell.GetExplosionTarget` — in this arena mostly the wildlife's own bodies and the bars
they roam through) within `aiWildlifeDashRange` (50u). The plate is mirrored, so which side the
target is on does not matter; the shove is projected off the course inside the juke as a pilot's
push is. Both ranges track the plate's reach (10× the hull radius, ~45u) and must move with
`ScarabCavitationBlast.radiusPerVesselRadius`.

## Comeback

`ComebackRatePerScoreDeficit = 0.5` against a target of 12, read off the SCORE deficit
(the rule's `DomainValue`, bends + kills since 2026-09): one bend behind (3 points, a quarter of the race) buys 1.5
element levels, two behind buys 3. The generator asserts the quarter-of-target rule. It matters
here as it did in The Bends: the thing a bend TAKES is element levels, so a losing pilot is by
construction also debuffed, and the comeback is what stops that being a spiral.

## Assets

All authored by `Tools/Build/author_undertow_assets.py` (`--check` passes; watched to fail on a
mutated card). Built on `Tools/Build/arcade_mode_lib.py`.

| Asset | Path |
|---|---|
| Card | `_SO_Assets/Games/ArcadeGameUndertow.asset` (Scarab only, 2–4 seats, 2–3 domains, comeback 0.5) |
| Settings | `_SO_Assets/Games/UndertowSettings.asset` |
| Rule | `_SO_Assets/Scoring Rules/UndertowScoringRule.asset` (metric 8, golf, bend 3 / kill 1) |
| Effects | `_SO_Assets/Effects/Vessel Explosion Effects/VesselCombatHitByCavitation.asset`, `_SO_Assets/Effects/Explosion Crystal Effects/ScarabCavitationWitherLifeformEffect.asset` — and the cavitation container re-emitted with both |
| Toasts | `_SO_Assets/Game Toasts/GameToastConfig_Undertow.asset` (82, 84 every 3, 95–97, 98 idle, 30) |
| Preview | `_SO_Assets/Mode Previews/ModePreview_Undertow.asset` (Wildlife Liberation's cells) |
| Scene | `_Scenes/Multiplayer Scenes/MinigameUndertow.unity` — a clone of The Bends' with the identity, the cell list, the AI hull, the spawn ring and the crystal volume swapped |
| Code | `Arcade/Undertow/UndertowController`, `UndertowSettingsSO`, `UndertowScoringRuleSO`; `TurnMonitors/UndertowPointTurnMonitor` (on `CombatPointTurnMonitorBase`) |

Shared-code touchpoints: `GameModes.Undertow = 55`, `EndConditionOverridesSO.undertowPointTarget`
(+ window rows), `ElementalComebackSystem` (CombatPoints), `MiniGameHUD` (The Bends' objective
provider — the nearest bendable pilot), `GameToastSituation` 95–98, `author_preview_spawns`.

## Collider budget

Wildlife Liberation's, unchanged — the arena is referenced. The two new effects add no colliders:
the heart sweep is an `OverlapSphere` the impactor already ran for the crystal forge.

## Verification — compiled and played once; the AI ranges are still geometry

Status at ship: the branch compiles in the editor and the mode was played once by the author
(reported as an excellent start). The AI dash ranges and the per-player HUD card's bends-only
read are unmeasured beyond that one session. The checklist stands as the re-verification pass
after any retune:

1. Compile.
2. Launch Undertow, two seats, one AI. Expect Wildlife Liberation's cages and swarm, pilots on
   the 1150u ring, crystals scattered inside 480u.
3. Dash beside the AI: it should take the debuff (its petals drop) AND the goal row should count
   3. Dash through a swarm: creatures should die the joust (heart freed, body unravels) and the
   row should count 1 each.
4. Watch the AI: it should chase you and visibly dash when close.
5. Regression: in Scarab Scramble, a dash through the cleanup crew now kills them through their
   hearts as well as their bodies — expected; nothing scores for it there.

## AI (step 3), 2026-12-27

Plan step `charge-arcade`. A hand search of the five AI numbers in `UndertowSettings.asset` (`aiRetargetSeconds`,
`aiInterceptLeadSeconds`, `aiDashRange`, `aiWildlifeDashRange`, `aiDashSampleSeconds`; `aiHumanFocus` is never
searched), flown in the real game headless (Amoebius, `Tools/Compute/evaluators/charge_ai_search.py`). Nothing here
was flown in Unity.

- **The match:** four Scarabs, 2v2 (Jade against Ruby), every seat the mode's own AI at Legendary, 300 s or the
  game's own 12-point team target, on I1 to I4, three seeds a candidate (1, 2, 3).
- **The score:** points a seat a minute, pooled over a rung's seeds (points summed over minutes summed, so a match
  that ends early on the target counts for the minutes it lasted). Composite = mean of I1-I4 + half the worst rung.
  Petals taken a seat a minute are logged beside it.
- **What it measures:** both teams fly the same numbers, so the score is how much combat the AI produces, not who
  wins.
- **The bar:** the shipped numbers' composite on each single seed; the largest minus the smallest is the swing. A
  candidate below shipped after its first seed is flown no further.

<!-- ai-step3-table:start -->
Search seeds 1, 2, 3; 168 matches flown so far. I1-I4 are points a seat a minute; petals are taken a seat a minute.

| Candidate | Seeds | Composite | Shipped, same seeds | I1 | I2 | I3 | I4 | Petals I1-I4 | Mean match s | Ended on target | Result |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| `shipped` | 1,2,3 | 7.38 | 7.38 | 5.93 | 6.34 | 3.75 | 5.99 | 0.00 / 2.11 / 1.25 / 2.00 | 51 | 12 of 12 | the bar: single seeds 8.04, 6.56, 8.49, swing 1.92 |
| `aiDashRange=30` | 1 | 3.95 | 8.04 | 7.75 | 2.23 | 1.38 | 1.70 | 0.00 / 0.74 / 0.46 / 0.57 | 134 | 4 of 4 | dropped after its first seed |
| `aiDashRange=120` | 1,2,3 | 11.06 | 7.38 | 6.86 | 8.33 | 7.64 | 7.71 | 0.00 / 2.78 / 2.55 / 2.57 | 36 | 12 of 12 | beats shipped by more than the swing |
| `aiDashSampleSeconds=0.2` | 1 | 7.14 | 8.04 | 3.32 | 4.24 | 6.55 | 7.80 | 0.00 / 1.41 / 2.18 / 2.60 | 50 | 4 of 4 | dropped after its first seed |
| `aiDashSampleSeconds=0.8` | 1 | 4.27 | 8.04 | 3.87 | 1.69 | 4.69 | 3.44 | 0.00 / 0.56 / 1.56 / 1.15 | 89 | 4 of 4 | dropped after its first seed |
| `aiInterceptLeadSeconds=0.3` | 1,2,3 | 8.13 | 7.38 | 4.81 | 6.39 | 5.35 | 6.36 | 0.00 / 2.13 / 1.78 / 2.12 | 47 | 12 of 12 | inside the swing; loses I1 |
| `aiInterceptLeadSeconds=1.2` | 1,2,3 | 12.47 | 7.38 | 9.28 | 10.86 | 6.71 | 9.60 | 0.00 / 3.62 / 2.24 / 3.20 | 24 | 12 of 12 | beats shipped by more than the swing |
| `aiRetargetSeconds=0.625` | 1 | 6.31 | 8.04 | 3.37 | 3.68 | 6.01 | 5.42 | 0.00 / 1.23 / 2.00 / 1.81 | 55 | 4 of 4 | dropped after its first seed |
| `aiRetargetSeconds=2.5` | 1 | 7.12 | 8.04 | 2.44 | 5.33 | 4.12 | 11.74 | 0.00 / 1.78 / 1.37 / 3.91 | 56 | 4 of 4 | dropped after its first seed |
| `aiWildlifeDashRange=25` | 1 | 5.83 | 8.04 | 1.42 | 5.71 | 2.69 | 10.65 | 0.00 / 1.90 / 0.90 / 3.55 | 78 | 4 of 4 | dropped after its first seed |
| `aiWildlifeDashRange=100` | 1,2,3 | 5.85 | 7.38 | 2.47 | 5.41 | 5.53 | 5.04 | 0.00 / 1.80 / 1.84 / 1.68 | 68 | 12 of 12 | below shipped; loses I1, I2, I4 |
| `dash120+lead1.2` | 1,2,3 | 18.54 | 7.38 | 12.77 | 13.32 | 11.15 | 14.62 | 0.00 / 4.44 / 3.72 / 4.87 | 17 | 12 of 12 | beats shipped by more than the swing |
| `aiInterceptLeadSeconds=1.8` | 1,2,3 | 18.26 | 7.38 | 11.75 | 13.20 | 11.18 | 14.56 | 0.00 / 4.40 / 3.73 / 4.85 | 19 | 12 of 12 | beats shipped by more than the swing |
| `aiDashRange=180` | 1,2,3 | 10.06 | 7.38 | 5.74 | 9.00 | 7.31 | 6.73 | 0.00 / 3.00 / 2.44 / 2.24 | 38 | 12 of 12 | beats shipped by more than the swing; loses I1 |
| `dash120+lead1.8` | 1,2,3 | 20.11 | 7.38 | 12.85 | 14.63 | 12.75 | 14.72 | 0.00 / 4.88 / 4.25 / 4.91 | 18 | 12 of 12 | beats shipped by more than the swing |
| `aiInterceptLeadSeconds=2.4` | 1,2,3 | 17.46 | 7.38 | 10.25 | 13.57 | 12.56 | 12.95 | 0.00 / 4.52 / 4.19 / 4.32 | 22 | 12 of 12 | beats shipped by more than the swing |

Confirm, fresh seeds 101, 102, 103 (shipped is the control on the same seeds):

| Candidate | Seeds | Composite | Shipped, same seeds | I1 | I2 | I3 | I4 | Petals I1-I4 | Mean match s | Ended on target | Result |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| `shipped` | 101,102,103 | 6.77 | 6.77 | 5.20 | 5.62 | 4.03 | 4.17 | 0.00 / 1.87 / 1.34 / 1.39 | 52 | 12 of 12 | the bar: single seeds 6.70, 10.39, 5.98, swing 4.42 |
| `dash120+lead1.8` | 101,102,103 | 17.20 | 6.77 | 9.80 | 14.19 | 11.79 | 13.40 | 0.00 / 4.73 / 3.93 / 4.47 | 21 | 12 of 12 | beats shipped by more than the swing |
<!-- ai-step3-table:end -->

**Result: confirmed.** `aiDashRange` 60 -> 120 and `aiInterceptLeadSeconds` 0.6 -> 1.8 (the other three numbers
unchanged) beat the shipped numbers on fresh seeds 101, 102, 103 with shipped flown on the same seeds: composite
17.20 against 6.77, a gap of 10.43 against a bar of 4.42 (the larger of the two shipped seed swings: 4.42 on the
fresh seeds, 1.92 on the search seeds), and no rung lost (I1 9.80 against 5.20, I2 14.19 against 5.62, I3 11.79
against 4.03, I4 13.40 against 4.17). 168 matches flown in all (144 search, 24 confirm); every one ended on the
game's 12-point target, none on the clock.

How to read it:

- **It is a mirror.** Both teams fly the same numbers, so the score says the new numbers make the AI land more plate
  dashes on each other, not that they win more. Whether they are a better opponent for a person was not measured.
- **The score is close to a ceiling.** With the new numbers a match reaches 12 points in about 20 s (shipped: 52 s).
  The three best candidates of the search (`aiInterceptLeadSeconds=1.8` alone 18.26, `dash120+lead1.2` 18.54,
  `dash120+lead1.8` 20.11) sit inside one seed swing of each other, so the search cannot rank them; only the last was
  flown on fresh seeds. Time to the target is the same reading as the score here, since every match ended on it.
- **Petals at I1 are 0 for every candidate** (the Scarab starts I1 with no Charge, so its debuff takes none).
- **What the sweeps said:** a longer intercept lead is the large effect (0.3: 8.13, 0.6: 7.38, 1.2: 12.47, 1.8: 18.26,
  2.4: 17.46); a longer rival dash range helps up to 120 (30: dropped, 120: 11.06, 180: 10.06 and it loses I1);
  the retarget clock, the wildlife dash range and the dash sample time did not beat shipped in either direction.
- **Not checked:** nothing was flown in Unity or against a person; a 1.8 s lead aims far ahead of a rival who turns,
  which a person does more than this AI. `Docs/UNITY_VERIFICATION_CHECKLIST.md` has the editor checks. Promotion of
  the step stays Yash's (no `loop.json` change was made).

## Known limitations / follow-ups

- **The per-player HUD card shows bends only** (see Scoring). If it reads wrong in play, the
  honest fix is a `ScoringMetric` for the fold, not a per-player hack.
- **The AI dash ranges are geometry, not measurements** — retune against the plate on screen.
- **A client's plate kill of a `NetworkSynced` shark** goes through `Predated`, which is
  authority-gated (the Wildlife Liberation open item); body-prism kills still credit.
