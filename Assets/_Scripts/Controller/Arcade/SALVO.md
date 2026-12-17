# Salvo — Technical Documentation


> **⚠ Changed under this mode's feet (2026-09).** The premise below — *"the tank never regenerates
> and the only refuel is an omni crystal"* — is no longer the whole truth. The Sparrow's missiles
> now also recharge by **destroying prisms with GUNFIRE** (any domain; a rocket's own blast pays
> nothing — 0.01 per prism, 25 per base rocket and 50 per heavy one:
> `VesselRearmOnPrismDestruction`), which in Salvo is the mode's own objective. So the crystal run
> is no longer the only way to reload, and the crystal-run rhythm this mode is built around is
> correspondingly weaker.
>
> **The wingman reload is untouched** and is still the reason to play together: an omni crystal
> collected by any pilot fills the whole domain's bays instantly, where prism-destruction pays one
> pilot 2% of a rack at a time. But the balance between the two wants a playtest, and if the
> crystal line needs to matter more the lever is `ammoPerPrism` on `Sparrow.prefab`, not this
> mode. Missiles also now carry a proximity fuze and a second, creature-killing blast — see
> `_Scripts/Controller/Vessel/R_VesselActions/SPARROW_SKYBURST_BAY.md`.


> **Naming.** `GameModes.Salvo = 44` is the code/data/enum identity, and the player-facing
> `DisplayName` on `ArcadeGameSalvo.asset` is **"Salvo"** too. Do not rename the enum, the
> controller, the scene, or this file (the Maelstrom/"Maelstrom" precedent covers a display
> split if one is ever wanted).
>
> **ID history:** authored as 42, renumbered to **44** when this branch merged
> bleeding-edge — upstream had already taken 42 (`Bends`) and 43 (`ScarabScramble`).
> The number is set in `Tools/Build/author_salvo_assets.py`; re-run the generator
> rather than hand-editing the card.

## The fun pass and the ladder (2026-12-01, elemental loop steps 1 and 2, on paper)

> **Kit slot (Yash's account of 2026-12-01, not confirmed by Garrett): none of the three core slots.** Every vessel's kit is Charge, Time and ONE
> Mass-Space game, with a Party game later. Salvo is the Sparrow's Party game (Yash, 2026-12-01), as it stands; the
> Mass-Space game is built on Wildlife Liberation's cages (`Docs/ElementalLoop/SPARROW_KIT_PLAN.md`). The card is
> marked Party when that game is built, after the Dolphin, Squirrel and Swordfish; until then nothing changes here.
> **Replaced by Yash's core game rule of 2026-12-02** ([`Docs/ArcadeRestructure/PLAN.md`](../../../../Docs/ArcadeRestructure/PLAN.md)): Salvo and
> Wildlife Liberation, the Sparrow's two Space games, are merged into its ONE Mass-Space game. Nothing is built yet.

Read from the code and the assets; nothing here was flown. Scored on the six fun dimensions of
`Docs/AI_SYSTEM/TIME_GAME_FUN_SCORES.md`, with the Sparrow's Space row beside the game (unknown counts against).

| | Verb | Flow | Ladder | Feedback | Rivals | Fairness | Fun | Floor |
|---|---|---|---|---|---|---|---|---|
| before | 5 | 6 | 3 | 6 | 3 | 3 | 4.3 | 3 Ladder / Rivals / Fairness |
| after (est.) | 5 | 6 | 6 | 6 | 3 | 3 | 4.8 | 3 Rivals / Fairness |

- **Verb 5.** Space is the guns' row, and on the Sparrow it reaches the guns only at level 5 (Piercing Bullets). Below
  5 it widens a skimmer that carries no skim effect (`SparrowSkimmerImpactorDataContainer` is empty), so the element
  the game teaches does nothing a pilot feels until the upgrade. The pierce does pay here: one round goes through a
  line of prisms. Most of the levelling is the rocket (Charge). That is a vessel question (the Space row is waiting
  for its re-cut, `SPARROW_SPRAY_ACCURACY.md` Round 7), not one this mode may answer.
- **Ladder 3, the floor the environment could raise.** Salvo flew the Boneyard's four configs, whose cover grows 3.8x
  from I1 to I4. That spread was tuned for Dog Fight, where wreckage is cover. Here wreckage is the score, so every
  rung up put MORE to shoot in front of the pilot, with the same crystals. The ladder ran backwards.
- **Rivals 3, Fairness 3.** The AI is the platform default (it flies at omni crystals and fires on timers) and nobody
  has judged it. No person's flight of Salvo is on record, and 700 has no measured match behind it. Not raised here:
  nothing was trained and nothing was flown.

**What changed: Salvo's own four yards.** The same `SpawnableBoneyard` script, seed and scatter, with Salvo's counts
(`author_salvo_assets.py` `SALVO_YARDS`, priced by `boneyard_budget.py`). The Boneyard's own configs are shared by
nine scenes (Broadside's arena among them) and are not touched.

| Rung | Yard | density, hulks / spires / frames / overpasses | prisms | omni crystals | what the pilot meets |
|---|---|---|---|---|---|
| I1 | Stockpile | 0.90, 12 / 8 / 3 / 2 | 16,698 | players + 5 | hull-heavy: a hulk is 594 prisms in one place, so a rocket into one is a big number. Teaches "rockets level hulks, guns restock" |
| I2 | Yard | 0.90, 8 / 12 / 5 / 4 | 16,100 | players + 3 | the Boneyard's own intensity 2, the level that arena was tuned at; every hull starts at Space 5, so rounds pierce |
| I3 | Lattice | 0.70, 3 / 12 / 14 / 9 | 15,424 | players + 1 | girders and broken spans: thin, see-through targets, so a blast finds less and aim does the work; three hulks are the prizes; each team's own Space crystals stand inside the yard |
| I4 | Pickings | 0.45, 2 / 5 / 4 / 3 | 7,404 | players | under half the Yard, two hulks in the whole arena, so every domain converges on the same wreck; the scavengers (most at this rung) and the I4 fauna are a real share of what is left |

- **The crystal ladder** is `CrystalCountMode.IntensityScaled`, the mode Rampage's ladder uses, on the scene's
  `NetworkCrystalManager`. An omni crystal reloads the whole team's missile bays (the wingman reload), so fewer of
  them means the guns have to earn the rockets and a reload is a thing two teams race for.
- **I3's team crystals are inside the yard** (`SalvoController.CollectLadderCrystalPoints`). The platform default
  scatters them out to 960 u, and the yard ends at 520: five in six hung in open water.
- **Checked by the generator:** every yard holds at least 8 targets' worth of prisms, the hulk count falls rung by
  rung, the crystal count never rises with the rung, the Yard equals the Boneyard's intensity 2, and the scene no
  longer lists a Boneyard config. `--check` passes.
- **Not known** (needs a flown match): whether 700 at Pickings is a fair race or a long one; whether the default AI
  can find two hulks; frame rate is not a question (the heaviest yard is under half the heaviest Boneyard).

### The numbers behind this section, and what to measure in a flight (2026-12-01)

| What | I1 Stockpile | I2 Yard | I3 Lattice | I4 Pickings | How it is known |
|---|---|---|---|---|---|
| Prisms | 16,698 | 16,100 | 15,424 | 7,404 | `boneyard_budget.budget`, the exact mirror of the C# |
| In hulks (594 each) | 7,128, 43 % | 4,752, 30 % | 1,782, 12 % | 1,188, 16 % | the same |
| In girder cages and overpasses | 1,284 | 2,226 | 5,940 | 1,752 | the same |
| Danger prisms | 127 | 81 | 31 | 23 | the same |
| Targets' worth (prisms / 700) | 23.9 | 23.0 | 22.0 | 10.6 | arithmetic; the generator fails under 8 |
| Omni crystals, 2 pilots / 4 pilots | 7 / 9 | 5 / 7 | 3 / 5 | 2 / 4 | `CRYSTALS_BY_INTENSITY` |
| Scavengers at seed / cap | 60 / 150 | 80 / 200 | 100 / 250 | 120 / 300 | the Boneyard's spawn profiles, unchanged |
| Prisms before this pass | 9,043 | 16,100 | 24,807 | 34,654 | the Boneyard's four configs |
| I3 team crystals inside the yard | - | - | all four a team (was about 1 in 6) | all four a team | a 120 to 400 u shell; the default 0 to 960 u shell has 15.9 % of its volume inside 520 u |

**Guesses, not measurements:** every count in `SALVO_YARDS` (chosen for the direction of the ladder, never flown);
that hulk-poor yards are harder and not just slower; the 700 target on any rung; the crystal steps; what the default
AI scores; the fun scores. No match of Salvo is on record, by a person or an AI.

**Measure in the flight** (each rung flown to the end, then the fun card; the flight record keeps the time):
- time to 700 on each rung, and the rival domain's count at the end;
- prisms from one rocket into a hulk (watch the score jump), and from ten seconds of gunfire;
- how often the bays ran empty, and how many wing reloads (omni crystals) each team took;
- at I4, whether the match ends at all, and where the AI spends its time;
- frame rate at I1 if it stutters (it is the heaviest yard, under half of Dog Fight's I4).

## Overview

Salvo is the **Sparrow-only demolition race** — Dog Fight's inverse in the same Boneyard.
There, the wreckage is cover and a pilot who spends the match demolishing scenery loses; here
**tearing the wreck apart IS the score**. Two to four pilots race by DOMAIN to destroy the
hostile-prism target (default **700**): guns chip one prism at a time for free, skyburst
missiles level whole hulks, and the missiles run on a **crystal economy** — the tank does not
regenerate, a rocket costs half of it, and the only refuel is an omni crystal.

**The reason to play it together: the WINGMAN RELOAD.** Every omni crystal collected reloads
the missile bays of **every pilot on the collector's domain**, not just the collector. One
pilot flies the crystal line while a wingman camps the densest wreckage and fires every reload
the runner buys — a real division of labour on top of the domain-pooled score, instead of
parallel solo demolition.

**Key architectural facts:**

- **Scene**: `Assets/_Scenes/Multiplayer Scenes/MinigameSalvo.unity` — cloned from
  `MinigameDogFight.unity`, so the arena, spawn sphere, AI templates and cell wiring are the
  Boneyard's, verbatim
- **GameMode enum**: `GameModes.Salvo = 44`
- **Controller**: `SalvoController : MultiplayerDomainGamesController` — a structural sibling
  of `RampageController` (1 round / 1 turn, `HasEndGame=false`, server winner detection in
  `OnTurnEndedCustom`, snapshot `SyncFinalScores_ClientRpc`), plus the wingman-reload RPC
- **Scoring**: `SalvoScoringRule.asset` (`SalvoScoringRuleSO : RampageScoringRuleSO` —
  metric `ScoringMetric.PrismsDestroyed`, golf-timed; the subclass only changes the end-game
  reveal label to "SALVO TIME")
- **Turn monitor**: `SalvoPrismTurnMonitor` — resolves the target from
  `EndConditionOverridesSO.GetSalvoPrismTarget()` (default **700**, FrogletTools ▸ Game Modes
  ▸ End Game Conditions — never a per-scene field), syncs via NetworkVariable →
  `GameDataSO.PrismTargetCount`
- **Players**: **2–4** with AI backfill. `MinDomainsAllowed = 2` (a race needs a rival),
  `MaxDomainsAllowed = 3`
- **Vessels**: **Sparrow only** — the standard three platform clamp layers, fed by the single
  `Vessels` entry on `ArcadeGameSalvo.asset`
- **Crystals** *(a ladder since 2026-12-01: players + 5 / + 3 / + 1 / + 0 by intensity, see the top section)*: `CrystalCountMode.PlayerCountPlusExtra` **+5** (7 omni crystals in a 2-player
  lobby, 9 in a full one) **plus** 14 scattered elemental pickups (seed 42)
- **Comeback**: the rule's `DomainValue` (`PrismsDestroyed`), rate **0.013** (a quarter-of-target
  deficit ≈ 2.3 element levels — clears the "must buy a whole level" floor, well under
  Rampage's ~4.9-level footing since the target came down and the rate did not)
- **Environment** *(Salvo's own four yards since 2026-12-01, `Salvo Cell Config {1..4}` and `SpawnableSalvoYard{1..4}`: 16,698 / 16,100 / 15,424 / 7,404 prisms; the line below is the history)*: the Boneyard cell assets **reused verbatim** (`Boneyard Cell Config
  {1..4}`, spawn profiles, scavengers, `SpawnableBoneyard{1..4}`) — 9,043 → 34,654 prisms by
  intensity
- **Config**: `_SO_Assets/Games/ArcadeGameSalvo.asset` (registered in
  `GameLists/OrganicRematchGames.asset`, `ProgressionConfig.alwaysUnlockedModes`)

## The loop (why the pieces already existed)

The whole missile economy is the Sparrow's shipped wiring, not this mode's invention:

| Piece | Where it lives |
|---|---|
| Missile tank: max **1**, starts full, **no regeneration** | `Sparrow.prefab` ResourceSystem, resource 0 ("Missiles") |
| A skyburst costs **0.5** of the tank → 2 rockets per refuel | `SkyBurstGunAction.asset` (`ammoCost`) |
| Full-auto guns cost **0** — always available, chip damage | `FullAutoAction.asset` |
| ~~An omni crystal **sets the tank full** on collect~~ — **RETIRED 2026-09** | `SparrowVesselChangeResourceByCrystalEffect.asset` is DELETED. Missiles now reload by DESTROYING PRISMS WITH GUNFIRE (`VesselRearmOnPrismDestruction` on `Sparrow.prefab`, 0.01 per prism = 25 per base rocket, 50 per heavy one; any domain, and a rocket's own blast pays nothing); the omni crystal grants an 8 s elemental-debuff ward instead. See the ⚠ section below |

Salvo's job was to build a mode where that loop is the game: stock the arena with crystals,
make destruction the score, and extend the refuel to the domain.

## The wingman reload (the one new mechanism)

```
OmniCrystalImpactor.AcceptImpactee            [SERVER only - clients early-out]
  └─ raises EventOnCrystalCollected (SOAP ScriptableEventCrystalStats,
     payload = collector's PlayerName)                 ← StatsManager already listens here
        └─ SalvoController.HandleOmniCrystalCollected  [server]
            ├─ resolve domain: gameData.TryGetRoundStats(name).Domain
            └─ RefuelDomainMissiles_ClientRpc(domain, collector)   (collector = FixedString64Bytes
                │                                                    of the PlayerName, display-only)
                ├─ on EVERY peer (host included): for each player of that domain,
                │  ResourceSystem.SetResourceAmount(missileResourceIndex, MaxAmount)
                └─ if the domain fields 2+ pilots: GameToastAPI.Post(SalvoWingReload (136),
                   domain, collector, domain name)  → "<b>{0}</b> reloaded the wing"
```

Why this shape:

- **The signal originates server-side** because omni collection resolves server-only
  (`OmniCrystalImpactor.IsNetworkClient()` early-out) — the SOAP raise simply never happens on
  a client, and the handler re-guards on `IsServer` anyway.
- **Ammo is deliberately LOCAL state.** Each machine simulates its own vessel's firing
  (projectiles are local objects — see DOGFIGHT.md "Multiplayer"), so a broadcast set-to-full
  on every peer is exactly as authoritative as the ammo system itself. The write that matters
  lands on each vessel's OWNER machine; the same write on replicas is a harmless idempotent
  set.
- **The collector is refilled by the same RPC** as the rest of the domain. (This line used to
  say the platform crystal effect refilled them first; that effect was retired 2026-09 - see the
  table above.)
- **A blast-consumed crystal refuels nobody** — `ConsumeByBlast` raises with an empty
  `PlayerName` and the handler skips it; there is no pilot to credit a reload to.
- **Elemental crystals do NOT refuel.** They raise a different channel
  (`ElementalCrystalImpactor.OnCrystalCollected`, the static event) and pay element levels.
  Omni = ammo, elemental = progression — the same split Dog Fight uses.

## Scoring (nothing new)

`ScoringMetric.PrismsDestroyed` against `GameDataSO.PrismTargetCount` — the exact Rampage /
Cleave machinery. The destruction stat auto-increments through `StatsManager.PrismDestroyed`
(server-side for trails, and via `Player.ReportEnvironmentPrismDestroyed_ServerRpc` for the
client-simulated environment — the Boneyard's wreckage is environment-owned `Domains.Blue`
mass, hostile to every domain, so all of it scores). Fauna bodies count too (a scavenger is
prisms); teammates' trails never score, by the roster domain check.

The Sparrow-vs-Sparrow combat-hit effects still run here (they are wired on the shared weapon
containers), but `PointsForCombatHit` is 0 in this rule — shooting a rival pilot does not score.
That is deliberate: interference is free, the quarry is the arena. (This paragraph used to say
the hit *"suppresses them (spin + skimmer shrink)"*; both of those victim effects were removed in
Sep 2026 — a weapon may take a pilot's petals and nothing else, `Docs/ELEMENTAL_ECONOMY.md §9` —
so what a rival hit does here now is drain petals, which this rule still pays nothing for.)

## Crystals

- **Omni** *(since 2026-12-01 `crystalCountMode: 2`, `IntensityScaled`, four rows: players + 5 / + 3 / + 1 / + 0)*: `crystalCountMode: 1` (`PlayerCountPlusExtra`), `extraCrystalsToSpawnBeyondPlayerCount: 5`,
  `noNucleusSpawnRadius: 420` kept from the donor (the Boneyard has no nucleus; without the
  fallback every crystal stacks on the arena's exact centre). Rampage's inversion: there the
  crystal count IS the scarcity dial; here abundance is the point, because a Sparrow with an
  empty tank and no crystal in reach is a pilot with nothing to do but plink.
- **Elemental**: 14, scattered by `SalvoController.SpawnElementalCrystals` — the same
  deterministic per-peer recipe as Dog Fight (seed 42), same standing caveat: collection is
  per-peer, tolerable only because they score nothing.

## AI

**Platform default, deliberately** — the same reasoning as Rampage: an AI pilot already seeks
the nearest collectible cell item (here: the omni crystals, i.e. its own ammo line), and the
Sparrow prefab's `AIPilot` already fires FullAuto and SkyBurst on their own cooldowns at
whatever the wreck field puts in front of it. Salvo is **not** in
`ServerPlayerVesselInitializerWithAI`'s seek-players set (hunting pilots is Dog Fight's game),
and the controller installs **no** `SetExternalTargetProvider` — which is the one thing that
must not override crystal seeking (the Rampage lesson). AI missile ammo refuels through the
same wingman-reload RPC as everyone else (ClientRpcs execute on the host's client half, which
owns every AI).

## Objective marker

`MiniGameHUD.CreateObjectiveProviderForGameMode` maps Salvo to **`RampageObjectiveProvider`**
— the nearest managed, collectable omni crystal. Right for the same reason it is right in
Rampage: the crystal is the thing the match is played around (there the blast trigger, here
the reload), and the arena rains lifeform hearts + elemental pickups that must not be pointed
at.

## End condition

Authored ONLY through **FrogletTools ▸ Game Modes ▸ End Game Conditions**
(`EndConditionOverridesSO.salvoPrismTarget`, 0 = default **700**) — the hostile prisms **one
domain** must destroy. Live/Build split + build auto-restore work like every other mode.

700 vs Rampage's 2000: the Sparrow's destruction comes in crystal-rationed bursts (a rocket
costs half the tank) rather than the Dolphin's continuous graze-and-blast loop, and the
Boneyard's intensity-1 arena is 9,043 prisms against Rampage's 9,830 seeded forest. Retuned
down from the launch value of 1500 for a shorter match; neither number has a measured match
behind it yet.

## Assets

| Asset | Path |
|---|---|
| Arcade game config | `_SO_Assets/Games/ArcadeGameSalvo.asset` |
| Scoring rule | `_SO_Assets/Scoring Rules/SalvoScoringRule.asset` |
| Scene | `_Scenes/Multiplayer Scenes/MinigameSalvo.unity` (in `EditorBuildSettings`) |
| End conditions | `Assets/Resources/EndConditionOverrides.asset` (`salvoPrismTarget`) |
| Yards (4) | `_Prefabs/Spawnables/SpawnableSalvoYard{1..4}.prefab`, `_SO_Assets/Cell Configs/Salvo Cell/Salvo Cell Config {1..4}.asset` (2026-12-01) |
| Spawn profiles, scavengers, the arena script | Dog Fight's `Boneyard *` assets and `SpawnableBoneyard.cs`, referenced, not forked |

Every Salvo-owned asset is authored by `Tools/Build/author_salvo_assets.py` (deterministic
GUIDs, idempotent, validates before writing). **Re-tune there and re-run** rather than
hand-editing YAML. The generator cloned `MinigameDogFight.unity` as its donor on first
bring-up; since #969 (2026-10) it goes through `arcade_mode_lib.committed_scene`, so the
committed `MinigameSalvo.unity` is adopted as-is, the clone stands down when the Dog Fight donor
has moved, and the blocks the generator still authors must appear verbatim in the committed
scene. `--check` now diffs every file against disk (it used to print "no files written" and exit
0 without comparing).

## Shared-code touchpoints (added for this mode)

| Site | Change |
|---|---|
| `GameModes` | `Salvo = 44` |
| `SalvoController` | new controller (Rampage shape + wingman reload + elemental scatter) |
| `SalvoPrismTurnMonitor` | new turn monitor reading `GetSalvoPrismTarget()` |
| `SalvoScoringRuleSO` | new rule subclass (`RampageScoringRuleSO` + "SALVO TIME" reveal) |
| `EndConditionOverridesSO` (+ window + asset) | `salvoPrismTarget` live/build/getter, default 700 |
| `ElementalComebackSystem` | reads `SalvoScoringRule`'s `DomainValue` (`PrismsDestroyed`) |
| `MiniGameHUD.CreateObjectiveProviderForGameMode` | Salvo → `RampageObjectiveProvider` |
| `GameToastSituation` (+ `GameToastConfig_Salvo.asset`) | `SalvoWingReload = 136`, posted by the wingman-reload RPC (#976) |

Nothing else moved: no new stats, no new metrics, no new impact effects, no vessel or cell
edits. The mode is deliberately a composition of shipped systems.

## In-editor verification (authored headless — NOT yet run)

1. **Open** `MinigameSalvo.unity`. Every script reference resolves; the controller's
   inspector shows `rule` = SalvoScoringRule, `onOmniCrystalCollected` =
   EventOnCrystalCollected, `missileResourceIndex` = 0, elemental scatter 14/400/42; the
   Cell shows the four Boneyard configs on Intensity Wise.
2. **DESTRUCTION SCORES — the load-bearing check.** Shoot wreckage with the full-auto: the
   domain score ticks per prism destroyed. Land a skyburst on a hulk: the score jumps by the
   blast's whole harvest. Shooting a TEAMMATE's trail scores nothing.
3. **THE WINGMAN RELOAD — the headline check.** In a 2v2 (or 1 human + AI teammate), empty
   your missile tank (two rockets), then have your TEAMMATE collect an omni crystal while you
   touch nothing. Your missile gauge must refill on your own machine, and a rocket must fire.
   An OPPONENT's collect must NOT refill you.
4. **Client refuel.** In a real lobby, the CLIENT empties its tank and the HOST collects (same
   domain): the client's gauge refills. Reverse it: host empties, client collects — host
   refills. If either direction fails, the RPC path is broken.
5. **Crystal abundance.** Count the omni crystals at match start: players + 5 (e.g. 9 in a
   4-player lobby), scattered inside r≈420, none stacked at the centre. Collect one and
   confirm it respawns somewhere else.
6. **Blast-consumed crystals refuel nobody** (if a Scarab forge or equivalent can run here:
   a blast spending a crystal must not reload anyone — the empty-name guard).
7. **Elementals don't refuel.** Skim an elemental crystal with an empty tank: element level
   rises, missile gauge stays empty.
8. **Win + scoreboard.** First domain to 700 ends the turn; winners show "SALVO TIME" +
   time, losers "N Prisms Left" with individual "N Prisms" secondary lines. Teammates share
   the win. Replay (scene reload) resets everything to 0.
9. **Comeback.** Let one domain fall ~175 prisms behind: the trailing pilots' element flowers
   fill ~2 levels; their turret prisms grow (Mass). Closing the gap drains it.
10. **AI participates.** AI Sparrows fly at crystals, fire guns/rockets into wreckage, and
    their domain's score climbs. They must NOT orbit enemy pilots (that is Dog Fight's brain;
    Salvo must not be in the seek-players set).
11. **Objective arrow** points at the nearest omni crystal, never at a lifeform heart or an
    elemental pickup.
12. **Regression — Dog Fight unchanged.** Launch Dog Fight: 4 fixed omni crystals (not
    players+5), gunnery scores, wreckage doesn't. The two modes share the Boneyard assets, so
    a Salvo retune must not have touched them.
13. **Pacing.** Time a full match at intensity 1 — if it runs long, the target
    (`salvoPrismTarget`) is one editor field; note how much destruction came from rockets vs
    guns.

## Known limitations / follow-ups

- **700 is still unmeasured** — retuned down from the launch value of 1500 on request, not from
  a playtest. The intended match length is 3–6 minutes; the target is the dial.
- **The wingman reload has a toast, no SFX.** Since #976 (2026-10) the RPC carries the
  collector's name and posts `GameToastSituation.SalvoWingReload` (136, "**<name>** reloaded the
  wing", domain-tinted, authored in `GameToastConfig_Salvo.asset`) - only when the domain fields
  two or more pilots, since a solo pilot refuelling itself is the ordinary crystal economy. A
  small SFX is still unauthored.
- **Milestones are the shared race beats.** Since #976 (2026-10-06) `SalvoController` ticks
  `DomainRaceToasts` (a local poll over replicated RoundStats), and `GameToastConfig_Salvo.asset`
  authors its quarter (128), halfway (129) and lead-change (130) beats, the prisms-levelled stat
  toast (83) and the comeback toast (30). Rampage gets the same beats.
- **The yards are Salvo's own since 2026-12-01** (the fork the next line said to make when the two modes needed to
  diverge). What is still shared: the arena script, its scatter and the scavenger profiles.
- **Shared-arena coupling is deliberate but real**: retuning the Boneyard for Dog Fight
  (structure counts, danger, PhaseThresholds) retunes Salvo's quarry too. If the two modes
  ever need to diverge, fork the cell configs then — not preemptively.
- **The elemental scatter is per-peer** (Dog Fight's standing caveat) — fine while they score
  nothing.
