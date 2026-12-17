# Voyages around roles and archetypes

Shombith, 2026-11-26: voyages ask for vessel roles and archetypes, and the starters' archetypes matter. This replaced
the seven Milestone 2 voyage classes (Guardian, Protector, Destroyer, Cultivator, Hunter, Shepherd, Pathfinder).
Design doc: https://claude.ai/artifact/CBSraD4VoGxfvc7in3E7MR. Board (the source of truth):
https://claude.ai/artifact/Duwb9xJ7XdAykxMKAnMyFe, copied to `Docs/Vessels/archetypes.json`.

An archetype never changes a vessel's kit (CLAUDE.md, a game mode never changes the vessel). It decides what a voyage
asks for, who counters whom, and what the squad is paid. Voyages keep difficulty 1-9. The Crystal Run
(`job.raid.crystals`) asks for nothing and is unchanged.

## 1 Names and data

| Role | Archetypes |
|---|---|
| Cultivator (increases allied prism volume) | Pumper, Builder, Burster |
| Destroyer (destroys enemy prisms) | Sapper, Specialist, Nuke |
| Guardian (protects allied prisms) | Harraser, Zoner, Enhancer |

- Enums and fit rules: `VesselRole`, `VesselArchetype`, `VesselArchetypes` (`Data/VesselArchetype.cs`), shared with the
  Hangar and the ecology page.
- Each vessel's archetypes, the counter graph and the role and archetype words: the fleet's table, `VesselArchetypesSO`
  (`Resources/Vessels/VesselArchetypes`, `Tools/Build/author_vessel_archetypes.py`, `Docs/Vessels/ARCHETYPES.md`).
- What voyages add (the asks, named voyages' crews and counters, starters, fit pay, the voyage pages' words):
  `Resources/Voyages/VoyageArchetypes` (`VoyageArchetypesSO`, which reads every vessel fact from the fleet's table),
  written by `python3 Tools/Build/author_voyage_archetypes.py` (`--check`, `--self-test`, `--table`) from the same board
  copy. To take a new board state: save it over `Docs/Vessels/archetypes.json` and re-run both generators.
- The board's ids are its first draft's (`scout` is Builder, `hunters` Harraser, `builders` Zoner, `enhancers`
  Enhancer). A board vessel not in `VesselClassType` (the Wombat) is skipped.
- Tertiary: where the board gives two secondaries (Sparrow, Dolphin, Jewel Wasp), the second listed is the tertiary
  (Shombith, 2026-11-26). Zoner, which no vessel has, stays out of every ask for now.

## 2 The ask and fit

A voyage asks for three seats, each one archetype. A vessel meets a seat 1 on its primary and 0.5 on its secondary or
tertiary. Each vessel fills at most one seat, assigned for the best total: squad fit is 0 to 3 in halves
(`VesselArchetypes.Fit`, `VoyageArchetypesSO.Fit(job, voyageId, squad)`).

## 3 What each type asks for

Redesigned around the vanilla six on 2026-11-29 (Shombith: "these vessels get their place"; proposal
https://claude.ai/artifact/WCEwLmCX8kkRbqfPGWMWVp). The six (Squirrel, Sparrow, Dolphin, Thresher, Tiger Moth,
Swordfish) are owned from the start in the hangar, and voyages respect the hangar.

| Type | Seats | Why |
|---|---|---|
| Salvage `job.salvage.drift` | Nuke, Sapper, Harraser | Nuke cracks wreck mass, Sapper chips it, Harraser silences rival skimmers |
| Escort the Ark `escort` | Nuke, Sapper, Enhancer | Nuke clears swarms on her hull, Sapper picks off attackers, Enhancer shores up her prisms |
| Bounty `job.bounty.crew` | Harraser, Sapper, Nuke | Silenced escorts cannot wall her, Sapper wears the hull, Nuke breaks it while open |
| Hold the Core `job.defence.aid` | Pumper, Sapper, Nuke | Pumper fills the nucleus, Sapper strips the retake crew, Nuke breaks the waves |

The generator fails when the best trio of the six fits a type under 2.5, when the default line-up (Sparrow, Squirrel,
Dolphin) fits one under 2, or when a starter is a full seat nowhere. Fits: Salvage 2.5 (default 2.5), Escort 2.5
(default 2, Tiger Moth makes 2.5), Bounty 2.5 (2.5), Hold 3 (3). Specialist and Burster are in no ask for now; Zoner
still has no vessel.

## 4 Counters

A named voyage that meets a crew swaps its third seat for a counter of the crew's lead hull (its first hull's primary):
the counter most vessels hold as primary, a tie to the archetype order, one already asked for passing to the next, and only a counter one of the six holds (primary or lesser), so the vanilla squad can always meet it.
Bounty crews are the rivals' hulls (`voyage_slice.json` `rivals[].hulls`). Hold the Core voyages now name their retake
crew (`HOLD_CREWS` in the generator, `VoyageAsk.CrewHulls`), and `VoyageRun.Core.SendRetake` sends those hulls in that
order instead of the toy's one list. The giver's line is `CounterReason(voyageId)` ("The Quiet Spear fly Sappers.
Bring a Builder.").

## 5 What fit does

When a Salvage, Bounty or Hold voyage sets sail, its fit is recorded on the job (`VoyageJob.SquadFit`) and its pay
rises `fitPayPerPoint` (0.1, Shombith 2026-11-26) per point, once (`VoyageRun.PayFit`). The escort pays nothing today, so its fit is shown
only. Set `fitPayPerPoint` to 0 on the asset to turn fit pay off.

## 6 Not built yet

- The end board labels each seat with the archetype it filled and credits its role's measure (Cultivator
  `IRoundStats.VolumeCreated`, Destroyer `HostileVolumeDestroyed`, Guardian `VolumeRestored` plus silences).
- AI duties by archetype: Thresher, Tiger Moth and Swordfish have no escort AI of their own (`ArkEscortRoles.HasRole`),
  so three starters still need a person in a wingmate seat.
- The screens (ask under each role, the counter line, half segments) are the voyage UI thread's, on Frogma first; the
  pages read this table through the API above until they land.
