# Tapestry (`GameModes.Tapestry = 60`)

> **Flown by the Tiger Moth since 2026-10-29**, when it replaced the Butterfly (`R_VesselActions/TIGER_MOTH.md`): the
> same airframe, dust and modes. "Butterfly" below
> means that airframe.
>
> **2026-12-01: the fun pass and an arena of its own, the Loom** (sections "Fun pass" and "The Loom" below): spools
> of neutral cloth that Dust mode steals a slab at a time. The cell under them is still the bare Barren cell.

The Butterfly's **MASS** game — a **timed** painting war. The Butterfly is the hull that makes the
2D prismscape, and on it **Mass is the width of the wake**: Mass mode lays keys 5× the narrow line
at Mass 0 and 20× at Mass 15. The score is the prism **volume a domain has standing when the clock
runs out**, so the right trigger is the whole game: **Mass mode paints**, **Dust mode raids**, and
you cannot do both at once.

One of the Butterfly's four element games: **Waystation** (Time, a race), **Dustup** (Charge,
working pilots over), **Sirocco** (Space, destroying mass), and this (Mass, making mass).

| | |
|---|---|
| Scene | `Assets/_Scenes/Multiplayer Scenes/MinigameTapestry.unity` |
| Controller | `TapestryController : MultiplayerDomainGamesController` |
| Metric | `ScoringMetric.VolumeRemaining` (12) — **new**, see below |
| Rule | `TapestryScoringRuleSO` — timed, highest wins, `IsObjectiveReached` never fires |
| Turn monitor | `TapestryTimeTurnMonitor : NetworkTimeBasedTurnMonitor` |
| Round length | `EndConditionOverridesSO.tapestryRoundSeconds` (**90**; 150 until 2026-10-26, `Docs/ARCADE_MATCH_LENGTH.md`) |
| Comeback | rate **0.00002** per unit of volume — derived, see below |
| Arena | **the Loom** (`TapestryArena`, the mode's own spools) in the bare **Barren** cell (no flora; fauna only from the standard ladder at I4) |
| Objective arrow | `BendsObjectiveProvider` — the nearest rival, whose freshest paint is behind them |
| Generator | `Tools/Build/author_tapestry_assets.py` (`--check`) |

## The loop

1. **Paint.** Mass mode (the Butterfly spawns in it) lays a wide key every 9 units of flight.
   Everything you leave standing is score. Fly broad arcs; the keys are a surface, not a line.
2. **Grow the brush.** Elemental crystals are scattered through the cell at the start. A **Mass**
   crystal widens the wake; at **Mass 5** (*Gilded Wake*) Mass mode lays **shielded** keys, which a
   rival's dust can only shed, not take.
3. **Raid.** Flip to Dust mode (right trigger) and fly **over** a rival's painting. The dust rolls
   one outcome per prism it touches — destroy, shrink, or **steal** — deterministically per prism,
   so every peer agrees. A steal moves the volume straight onto your score: it is worth twice a
   destroy. Dust on your **own** paint grows it, arms it (danger) or shields it.
4. **The whistle.** The domain with the most volume standing wins.

## Why a new metric, and why timed

**The score has to be volume, not a count.** `PrismsRemaining` already existed and is the obvious
candidate, and it deletes the mode: the Butterfly lays one key per wavelength whichever mode it is
in, so a count pays a narrow Dust-mode line exactly as much per second as a 5×-20× Mass-mode brush.
`VolumeRemaining` is the volume twin (`IRoundStats.VolumeRemaining`, already replicated and already
maintained platform-wide by `StatsManager`: `+` on lay, on growth — the prism's growth delta is
credited to its owner — and on steal; `−` on destroy, on shrink and on being stolen from). The
metric is one enum member and one `ScoringMetrics.Read` row; genre **Mass** (`ModeGenre`), objective
label "Hold volume".

**It is a LIVE stock, so the mode is timed.** Every other domain race counts up and can only count
up; this one falls when a rival raids you, so a first-past-the-post target would end a match on a
number that was true for one frame. "Most standing at the whistle" is the only end condition that
means what it says. Bloomrush is the shape (timed, points mode, `UseGolfRules = false`); the round
length lives in `EndConditionOverridesSO` and `TapestryTimeTurnMonitor` reads it at `StartMonitor`
on every peer, so it is not a per-scene field.

## No food web — deliberately

The arena is the Barren cell for Hijack's reason. With fauna in a cell, herbivores graze whatever
the controlling colour does not own, and the leader's colour is by definition the most abundant —
so a swarm would preferentially eat whatever the **trailing** team just painted, an anti-comeback
current in a mode whose whole economy is contested mass. Here the only forces that remove mass are
the pilots' own dust.

Because Barren grows no lifeforms, no hearts drop, so element progression comes from a **crystal
scatter** (Bloomrush's recipe — peer-local and deterministic off a seed). Its size is the
**intensity** dial: **24 / 16 / 10 / 6** crystals. Plenty of progression at 1 (wide brushes, shields
early); scarce at 4 (a narrower, more contested board).

## The comeback rate is derived from the hull

`bonusLevels = deficit × rate`, and here the deficit is a volume, so the rate is a function of how
much volume the Butterfly paints. The generator reads the wake off the **shipped** assets —
`BaseScale.x × XScaler / 2 × massModeWidth.Min × BaseScale.y × BaseScale.z` = **265 volume per key**,
`topSpeed / initialWavelength` = **7.44 keys/s**, so **~1,974 volume/s** per painting pilot — and
sizes the rate so a domain a quarter of a reference match behind (two pilots painting half of a
90 s round, ~178k; 150 s and ~296k until 2026-10-26) buys ~1.5 element levels. A vessel retune moves the rate with it, or fails the
assert.

## AI

On a slow clock (6 s — a mode switch costs the wake's 1.5 s blend each way) each AI decides:
**raid** while its domain trails the best rival by more than 10%, and in the last 25 s regardless;
**paint** otherwise. Painting is a slow orbit of the cell on the bot's own great circle (so two
painters do not lay one arc twice), detouring for any elemental crystal within 450 units. Raiding
flies **above** the densest opposing mass (`Cell.GetExplosionTarget`) so it passes through the dust
hanging below the hull. The mode switch is `ButterflyAutopilotModeDriver` (see `DUSTUP.md`) — a
replicated press, read back rather than counted.

### AI trained (2026-11-21, elemental loop step 3)

Raced on the Brood Rush volume books (each pilot's VC + VD, `brood_judge.py --mode Tapestry`, Amoebius headless, Tiger
Moth against Tiger Moth). **What the shipped policy failed to do: its raid takes almost nothing.** A raiding bot aimed at
the cell's densest opposing voxel (`Cell.GetExplosionTarget`), which the 60-unit capsule mostly misses: a raid's VD was
0.1-0.8k against a painter's ~120k VC. So the 10% deficit rule was a death spiral (the trailing bot raided, fell further
behind and raided for the rest of the round: seats of 12-19k beside 110-129k), and the 25 s closing raid cost a quarter
of the round's paint for nothing.

The knobs (all on `TapestrySettings.asset`, read by `TapestryController` only, so no other mode sees them):

| Field | Was | Now | Why |
|---|---|---|---|
| `aiRaidDeficitFraction` | 0.1 | **0.5** | raid only when far behind (a mirror never is; a human who paints much better is) |
| `aiLateRaidSeconds` | 25 | **0** | the closing raid cost ~27% of the score (seeds 1-2: no raid 162k, late raid only 118k) |
| `aiCrystalReach` | 450 | **900** | a Mass crystal widens the brush, which is score here (crystal reach 0 / 450 / 900: 148k / 161k / 168k) |
| `aiWakeSampleSeconds` (new) | - | **0.5** | a raid now flies DOWN the nearest rival's wake: the server samples every pilot's path, and a raider aims a few samples further along the one nearest it, so the dust hangs on fresh keys (`TryRivalWake`). Raid VD rose ~3-6x (to 2.6-6k), still far under paint, which is why raids are now rare |

Also searched, no gain: dust hover 0 / 70, orbit radius 0.3 / 0.9, orbit 15 deg/s, the decision clock. Generic AIPilot
throttle (0.6 -> 1.0) is a further +30-40% here and is shipped through the Mass-Space AI plan row (`AIMassSpacePlan.asset`,
ThrottleScale 1.67), not the prefab, so Regatta and Waystation keep the hull's feel-tuned 0.6.

| Mean seat VC + VD (seeds 11-12, 4 seats) | I1 | I2 | I3 | I4 |
|---|---|---|---|---|
| shipped | 22.1k | 91.4k | 93.4k | 91.0k |
| settings (this asset) | 22.1k | 172.0k | 161.7k | 159.8k |
| settings + plan-row throttle 1.0 | 30.4k | 231.3k | 215.7k | 210.5k |

I1 is unchanged by the settings: there the mirror stays close and the bots never raided in either version (M0 start).
Regatta does not read this asset (only `TapestryController` does). Checked anyway, shuffle course, seeds 1-3, new vs old
values: card start identical on all four courses (176.5 / 147.3 / 120.5 / 142.8 s); `--start L5` 119.8 vs 129.9,
132.4 = 132.4, 107.0 = 107.0, 119.8 vs 120.1 s (the two differences are L5 run noise, and the new side is the faster). Raw: `/mnt/project-files/regatta-flywheel/mass7/tigermoth/`.

## Fun pass (2026-12-01, elemental loop step 1, on paper)

Scored on the six dimensions of `Docs/AI_SYSTEM/TIME_GAME_FUN_SCORES.md` from the code, this doc and the 2026-11-21
judge numbers above. Nobody has flown it.

| | Verb | Flow | Ladder | Feedback | Rivals | Fairness | Fun | Floor |
|---|---|---|---|---|---|---|---|---|
| Before | 8 | 4 | 4 | 5 | 3 | 6 | **5.0** | 3 Rivals |
| With the Loom (est.) | 8 | 6 | 6 | 5 | 5 | 6 | **6.0** | 5 Feedback / Rivals |

- **The abilities and the game together.** Mass on the Tiger Moth is the wake's width, and the score is volume
  standing, so Mass mode is the verb and it scores well (8). The other half of the trigger, Dust mode, is meant to
  be the raid.
- **The lowest floor was Rivals.** The judge measured a raid taking 0.1 to 0.8k of volume against a painter's 120k:
  the dust is one capsule under the hull, and over a rival's thin wake it touches almost nothing. So the best play
  was to never raid, and two teams painted side by side for 90 s without meeting. Flow and Ladder were low for the
  same bare cell: nowhere to go, and the rungs differed only in how many crystals lay about.
- **Raised through the environment:** the Loom (next section). The vessel is not changed.
- **What is still low.** Feedback: the score is a six-figure number and a steal has no sound slot. Rivals is an
  estimate until a person flies it.

## The Loom (2026-12-01)

A stack of **spools** round the cell's centre: tubes 560 u long with a 36 u bore, walled with slabs of neutral cloth
(`TapestryArena` over `DustTubes`; `TapestryController.Arena.cs` lays them through `DustTubeField`).

**Why a tube.** The dust hangs along the hull's own down. Over open mass it works only when the belly faces the
mass. Down a bore the wall is under the hull whichever way it is rolled, so a run is in the dust for its whole
length, for a person and for the AI alike.

**What a run pays.** The dust rolls one outcome a slab: destroy, shrink or steal. A steal puts the slab's volume
straight onto your standing score (`StatsManager.CreditPrismSteal`). A slab is about 40 u wide and the dust 24, so
a run takes one slab a ring. Stolen cloth stays in the spool in your colour, where the other team's next run can
take it; your own later runs tend it (grow, arm or shield it). So the spools are where the two teams meet.

**Sized against painting** (a paper model; the wake model above gives a painter 1,974 volume a second at Mass 0 and
3,948 at Mass 5, where I2 to I4 start; a run is 780 u at 67 u/s plus about 6 s to come round; 395 a second is the
narrow Dust-mode wake laid meanwhile):

| Rung | Spools | Rings | Slab volume | Shielded rings | Danger mouths | Slabs | A run steals | Run / paint |
|---|---|---|---|---|---|---|---|---|
| I1 | 4 | 21 | 6,950 | none | no | 504 | 7 slabs, 48.7k | 3.1k / 2.0k a second: 1.6x |
| I2 | 4 | 15 | 17,000 | every 5th | no | 360 | 4 slabs, 68k | 4.2k / 3.9k: 1.1x |
| I3 | 3 | 13 | 23,900 | every 4th | yes | 234 | 3.3 slabs, 80k | 4.8k / 3.9k: 1.2x |
| I4 | 2 | 11 | 32,100 | every 3rd | yes | 132 | 2.7 slabs, 85k | 5.2k / 3.9k: 1.3x |

The ladder is **contest**, one step a rung: fewer spools, each slab worth more, and more of it costs something. A
shielded ring is shed on one run and taken on the next. A danger ring at a mouth costs a hull that clips it.
Nothing regrows. The crystal scatter (24 / 16 / 10 / 6) is unchanged, and the standard ladder still adds the Mass 5
start at I2, team Mass crystals at I3 and Mass fauna at I4.

**Rules it keeps** (Palisade's arena, section 9 of `PALISADE.md`, is the pattern): laid on every peer from a pure
function of the rung, at GO, with the crystals; every slab is `Domains.Blue` with owner id `TapestryLoom`, so it is
in no team's standing volume until stolen; colours are the Blue domain's own from the worn colour set; the prism is
the lit environment prism (`SpawnablePrism.prefab` on `TapestrySettings.arenaPrism`), none thinner than 8 u. The
generator fails if an arena source mentions an input, an element scale or a vessel status.

**The AI flies it** (`TryClaimTarget`, steering and the mode switch only): every painter makes a spool run at GO
and again after each 22 s of painting (`aiClaimEverySeconds`), seat N starting on spool N, then the next spool
each time; a spool with fewer than 12 slabs left for its team is skipped. A run is two legs: to a line-up point
300 u outside the nearer mouth on the axis (skipped when the hull is already coming down the axis), then at a point
90 u ahead of itself on the axis until it is out of the far mouth; a leg not finished in 30 s is given up. A raid
still comes first when a team is 50% behind.

**Not known yet.** Nothing here has been seen in the game: whether a spool reads as a thing to fly down; whether an
AI on a 45 degree a second hull lines up on a 36 u bore; whether the model's rates hold (they decide whether the
spools are used at all at I2 to I4); whether the neutral cloth (3.5M to 6.1M volume) moves the Barren cell's phase
(its Frenzy threshold is 640k) and what that changes; and the card's background, which shows the bare cell.

## The numbers: measured, modelled, guessed (2026-12-01)

| Number | Value | Standing |
|---|---|---|
| A painter's rate | 1,974 volume a second at Mass 0, 3,948 at Mass 5 | **Modelled** from the shipped prefab and wings asset (`author_tapestry_assets.py`), full speed assumed |
| AI seat score, no Loom | I1 22-30k, I2-I4 160-231k (VC + VD, seeds 11-12, 4 seats) | **Measured** headless, 2026-11-21 (the table above). I1's 22k is the narrow wake's rate, unexplained |
| A raid's take, no Loom | 0.1-0.8k against 120k painted; 2.6-6k after the wake raid | **Measured** headless, 2026-11-21 |
| Slab volume | 6,950 / 17,000 / 23,900 / 32,100 | **Computed** from `TapestryArena` (`SlabVolume`) |
| Slabs stolen a run | 7 / 4 / 3.3 / 2.7 | **Modelled**: one slab a ring, a third stolen, shielded rings skipped. Never seen |
| A run's rate against painting | 1.6x / 1.1x / 1.2x / 1.3x | **Modelled** on an 18 s run cycle for a person. Decides whether spools are used at I2-I4 |
| AI spool run every 22 s, legs of 30 s | | **Guess** |
| Round length | 90 s | **By definition** (timed) |

**What to measure in the flight.** Switch the `[Arcade]` channel on (FrogletTools > Toolbox > Logging) before the flight: when a match ends the host prints one line (`[Tapestry] I<n> ended at 90 s ...`) with: standing and stolen
volume by team, the slab's volume, how many slabs are still neutral, held by a team, or gone, and the AI's runs
started, through and given up. One match a rung gives:

- slabs held by a team divided by the AI's runs through: slabs stolen a run, against 7 / 4 / 3.3 / 2.7;
- stolen volume as a share of standing volume: is the Loom a side dish or the whole meal?
- runs given up against runs started: can the AI line up on a 36 u bore at all;
- at I1, standing volume against the model's 178k for two painters half the round: is Mass mode painting 5x wide;
- by eye: your own run through one spool, timed mouth to mouth, and how many slabs changed colour.

## Verification status

**Type-checked and its layout tested, not run.** The original scripts are in the open editor's
`Assembly-CSharp.dll` (2026-12-01), so they compile in Unity. The Loom was type-checked with Unity's own Roslyn
and references outside the editor, and `DustTubesTests` (13 tests: every peer lays the same tubes, a clear bore,
no tube inside another, the field fits the cell, the ladder, the run lines) passed in a runner outside Unity, with
one negative control seen failing. Neither is an editor compile or an EditMode run. Also proved: the generator's
`--check` and the wake model's arithmetic. Not proved: that it plays. `Docs/UNITY_VERIFICATION_CHECKLIST.md`,
"Tapestry: the Loom".

## Known limitations

- **Six-figure scores.** A domain's standing volume reaches the hundreds of thousands, and the HUD's
  domain columns were laid out for counts. The goal row is a clock (the monitor publishes seconds),
  so it is unaffected; the columns may clip. If they do, the fix is a display unit on the metric,
  not a smaller score.
- **The paint rate model assumes full speed and resting Mass.** Boost scaling on the key
  (`ApplyBoostScale`) and in-flight growth are not modelled; the comeback is conservative against
  both, since either only makes volume bigger.
- **The AI's raid target is the DENSEST opposing mass, not the nearest.** A bot may cross the whole
  cell to raid. `Cell.GetExplosionTarget` is the query the platform has. With the Loom standing, the densest mass
  that is not the raider's colour may be a spool's neutral cloth; the raid then flies at a spool wall from outside,
  where the dust takes little. The wake raid (`TryRivalWake`) comes first, so this is the fallback only.
- **I1 measured 22k a seat on 2026-11-21, the narrow wake's rate, not the 5x wake's** (about 119k at the AI's
  throttle). Check in the editor that Mass mode paints 5x wide at Mass 0; if it does not, I1's spool model above
  is off by the same factor.
- **Card art** is rendered by `/cardart` (MODEL tier: arcs of wide keys in two domains across the bare cell,
  with one raided gap). It is staging, not a screenshot.
