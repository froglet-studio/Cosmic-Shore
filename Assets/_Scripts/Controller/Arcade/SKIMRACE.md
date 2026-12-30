# SkimRace Game Mode — Technical Documentation

## Overview

SkimRace is a competitive crystal-collection racing mode for 1-4 players. Players race along a procedurally generated track, collecting crystals. The first player to collect all crystals wins; losers are ranked by crystals remaining. The mode supports solo play with AI opponents, multiplayer with friends, or mixed human+AI lobbies.

**The crystals are drawn and collected as RACE RINGS** (since 2026-10-12, §7a) — the same `RaceGateRing` every gate race (Switchback, Redline, Headlong…) flies through, sized to the omni crystal it replaced at intensity 1 and half that at intensity 4 (even steps between), standing square across the track, painted the domain it belongs to, with a small omni crystal in its middle (what says it pays an omni crystal's boost), and threaded by its mouth instead of touched. Everything else in this document still calls them crystals because, underneath, they still are: placement, respawn, replication, scoring, the HUD count, the comeback system, the AI target and the objective arrow are unchanged.

**Key architectural facts:**

- **Single scene**: `Assets/_Scenes/Multiplayer Scenes/MinigameSkimRace.unity` — no separate singleplayer scene
- **Single GameMode enum**: `GameModes.SkimRace = 33` — no separate multiplayer variant
- **Always Netcode**: `SkimRaceController` extends the multiplayer controller hierarchy. Even solo play runs through Netcode (host is always active from Menu_Main)
- **Server-authoritative**: Track seed, crystal target, winner determination, and final score sync are all server-owned
- **Golf scoring**: Lower score = better rank. Winner's score = race time (seconds); losers' score = 10000 + crystals remaining

## Class Hierarchy

```
MiniGameControllerBase (MonoBehaviour + NetworkBehaviour)
  └── MultiplayerMiniGameControllerBase
      └── MultiplayerDomainGamesController
          └── SkimRaceController
```

## Execution Flow

### 1. Game Configuration (Menu_Main)

User selects SkimRace from the Arcade screen. `ArcadeGameConfigureModal` opens with configuration controls:

- **Player Count** (1-4): Constrained by `SO_ArcadeGame.MinPlayers` (1) and `MaxPlayers` (4). The card said 12 until 2026-12-01; the scene has four fixed start points, so a fifth pilot was dealt a start point another pilot already stood on (`GameDataSO.GetRandomSpawnPose` refills its pool), and 1-4 is what the code holds
- **Intensity** (1-4): Constrained by `SO_ArcadeGame.MinIntensity` (1) and `MaxIntensity` (4)
- **Vessel Selection**: From `SO_ArcadeGame.Vessels` list (Squirrel, Manta, Sparrow)

### 2. Player Count & AI Backfill Decision

When the user clicks "Start Game", `ArcadeGameConfigureModal.SyncAllGameDataForLaunch()` calculates:

```
humanCount = max(1, hostConnectionData.PartyMembers.Count)
aiBackfill = max(0, config.PlayerCount - humanCount)
```

| Scenario | Humans | Selected Players | AI Backfill | Total |
|---|---|---|---|---|
| Solo, selects 1 player | 1 | 1 | 0 | 1 |
| Solo, selects 2 players | 1 | 2 | 1 | 2 |
| Solo, selects 4 players | 1 | 4 | 3 | 4 |
| 2 friends in party, selects 2 | 2 | 2 | 0 | 2 |
| 2 friends in party, selects 4 | 2 | 4 | 2 | 4 |
| 3 friends in party, selects 3 | 3 | 3 | 0 | 3 |

**Data synced to GameDataSO:**

```
gameData.SceneName              = "MinigameSkimRace"     // SO_ArcadeGame.SceneName
gameData.GameMode               = GameModes.SkimRace
gameData.IsMultiplayerMode      = true                  // SO_ArcadeGame.IsMultiplayer
gameData.SelectedPlayerCount    = humanCount            // actual humans
gameData.RequestedAIBackfillCount = aiBackfill          // AI to spawn
gameData.ActiveSession          = PartySession          // Relay session (if party active)
gameData.SelectedIntensity      = config.Intensity
gameData.selectedVesselClass    = config.SelectedShip.Class
```

Then `gameData.InvokeGameLaunch()` raises the `OnLaunchGame` SOAP event.

### 3. Scene Loading

`SceneLoader.LaunchGame()` (listens to `OnLaunchGame` via SOAP code subscription):

`SceneLoader` is a `MonoBehaviour` singleton living in Bootstrap (DontDestroyOnLoad). It subscribes to SOAP events in code — no per-scene `EventListenerNoParam` wiring.

```csharp
var nm = NetworkManager.Singleton;
bool useNetworkSceneLoading = nm != null && nm.IsServer;
LoadSceneAsync(gameData.SceneName, useNetworkSceneLoading).Forget();
```

| Condition | Loading Method | When |
|---|---|---|
| Host running (always from Menu_Main) | Network scene load (`nm.SceneManager.LoadScene`) | Normal flow |
| No NetworkManager | Local scene load (`SceneManager.LoadScene`) | Edge case / fallback |

The application state transitions to `LoadingGame` before scene load begins.

Game config (intensity, player count, AI backfill, etc.) is synced to clients by `MultiplayerMiniGameControllerBase.SyncGameConfigToClients_ClientRpc()` in the game scene's `OnNetworkSpawn()`, not by SceneLoader.

### 4. SkimRace Scene Initialization

After scene load completes, the following chain runs:

```
Scene Load Complete
│
├─ SkimRaceController.OnNetworkSpawn()
│   ├─ base.OnNetworkSpawn()  — wires turn-end handler, syncs game config
│   ├─ numberOfRounds = 1, numberOfTurnsPerRound = 1
│   ├─ segmentSpawner.ExternalResetControl = true  — prevent auto-reset on replay
│   ├─ Subscribe to _netTrackSeed.OnValueChanged
│   ├─ [Server] SpawnTrackEarly().Forget()  (1500ms delay, then generate seed)
│   ├─ [Client, seed already set] SpawnTrackLocally(_netTrackSeed.Value)
│   └─ [Client, seed not yet set] StartSeedPoll()  — poll fallback (100ms × 50 attempts)
│
├─ ServerPlayerVesselInitializerWithAI.OnNetworkSpawn()
│   ├─ [Server] SpawnAIs()  — pre-spawns AI players based on RequestedAIBackfillCount
│   ├─ Mark all AI in _processedPlayers set
│   └─ base.OnNetworkSpawn()  — subscribe to OnPlayerNetworkSpawnedUlong for humans
│
├─ MultiplayerMiniGameControllerBase.OnNetworkSpawn()
│   ├─ [Server] SyncGameConfigToClients_ClientRpc()  — syncs intensity, player count, AI backfill, team count to clients
│   └─ InitializeAfterDelay().Forget()
│
├─ MultiplayerMiniGameControllerBase.InitializeAfterDelay()
│   ├─ await UniTask.Delay(1000ms)
│   ├─ gameData.InitializeGame()  → raises OnInitializeGame
│   ├─ [Replay reload] Subscribe to OnClientReady → FadeFromBlackOnReplay
│   ├─ [Server] gameData.InvokeSessionStarted()  — AppState → InGame
│   └─ [Server] SetupNewRound()
│       ├─ ResetReadyGate()
│       ├─ RaiseToggleReadyButtonEvent(true)  — show Ready button
│       └─ base.SetupNewRound()  → timer/round bookkeeping
│
└─ Player.OnNetworkSpawn()  [for each human + AI player]
    ├─ gameData.Players.Add(this)
    ├─ Raise OnPlayerNetworkSpawnedUlong(OwnerClientId)
    └─ ServerPlayerVesselInitializer handles vessel spawning
```

**Client track seed synchronization** has three redundant paths to ensure reliability:

| Path | Trigger | When |
|---|---|---|
| Immediate | `_netTrackSeed.Value != 0` at spawn time | Client joined after server set seed |
| OnValueChanged | `_netTrackSeed.OnValueChanged` callback | Normal flow: client spawned before server writes seed |
| Poll fallback | `WaitForTrackSeed()` — polls every 100ms for up to 5s | Edge case: `OnValueChanged` missed initial sync |

All three paths call `SpawnTrackLocally()`, which is guarded by `_trackSpawned` to prevent double-spawning.

### 5. Track Generation

Track generation is **deterministic** — all clients spawn an identical track from a shared seed.

**Server generates seed** (`SkimRaceController.SpawnTrackEarly()`):

```csharp
await UniTask.Delay(1500ms);  // wait for intensity sync
int generatedSeed = (seed != 0) ? seed : Random.Range(int.MinValue, int.MaxValue);
_netTrackSeed.Value = generatedSeed;  // NetworkVariable → triggers all clients
```

**All clients spawn track** (`SpawnTrackLocally()`):

```csharp
segmentSpawner.Seed = trackSeed;
segmentSpawner.NumberOfSegments = scaleNumberOfSegmentsWithIntensity
    ? baseNumberOfSegments * Intensity
    : baseNumberOfSegments;
segmentSpawner.StraightLineLength = scaleLengthWithIntensity
    ? baseStraightLineLength / Intensity
    : baseStraightLineLength;
ApplyHelixIntensity();
segmentSpawner.Initialize();
```

**Intensity Scaling:**

| Parameter | Formula | Intensity 1 | Intensity 2 | Intensity 3 | Intensity 4 |
|---|---|---|---|---|---|
| Number of Segments | `base * Intensity` | 10 | 20 | 30 | 40 |
| Straight Line Length | `base / Intensity` | 400 | 200 | 133 | 100 |
| Helix Radius | `Intensity / 1.3` | 0.77 | 1.54 | 2.31 | 3.08 |

**SegmentSpawner** (`Assets/_Scripts/Controller/Environment/MiniGameObjects/SegmentSpawner.cs`):
- Deterministic spawning via seeded `Random.InitState(seed)`
- Each segment slot calls `SelectSpawnable(currentIntensity)` to pick a track piece
- Domain cycling: segments cycle through active player domains (Jade, Ruby, Gold) for color theming
- Segments positioned along Z-axis: `index * StraightLineLength` offset
- Crystals are NOT part of the track: `NetworkCrystalManager` places one per player at the scene's per-intensity anchors (on the skim line near an anchor since 2026-12-01, "Rings on the skim line"; before that, a random point on a 35 u shell, `anchorJitterRadius`), and moves each to its next anchor on every pickup. They are drawn as race rings (§7a)

**Per-intensity waypoint tracks** (`SpawnableWaypointTrack` component in `MinigameSkimRace.unity`; the paired crystal anchors live on the scene's `CrystalManager`). Every loop is closed and begins near the shared player spawns at (700, ~0, −200) facing +Z. Crystals per lap (the waypoint count unless the track authors `crystalsPerLap`) drives the auto crystal target, with laps authored per level via `CrystalCollisionTurnMonitor.lapsPerIntensity` so the long tracks don't run as many laps as the short ones:

| Intensity | Waypoints | Laps | Target | Spline | Shape |
|---|---|---|---|---|---|
| 1 | 8 | 3 | 24 | Linear | Flat octagon, radius 700 |
| 2 | 10 | 3 | 30 | Catmull-Rom | Undulating tilted loop (±610 Y) |
| 3 | 28 | 2 | 56 | Catmull-Rom | Dumbbell circuit: two sinusoidal lanes at z = ±60 running 2,770 units along X (amplitude ±20 Y, 2 periods, antiphase — they braid in side view and are ridden in opposite directions), joined by two flat circles (R = 360, centers (340, 0, 0) and (−3140, 0, 0), ~341° sweep). The east circle's far pole is pinned at (700, 0, 0) by the shared spawns, so the track extends west to x ≈ −3500 (lap ≈ 9,846 units, ~848 prisms). Crystal anchors: each lane peak/valley (8) + 3 per circle (14 total), advancing in traversal order from the pole. |
| 4 | 182 (26 crystals/lap, marker blocks on those 26 only) | 2 | 52 | Catmull-Rom + ribbon normals | **Relativity** — five lobes, each its own shape, joined by five chords that cross the nucleus cage at five different places; pass 4 bows against the lap's turn (§5a). Lap 12,345 u, 1,015 prisms |

The target is **crystals per lap × laps**, where crystals per lap is `SpawnableWaypointTrack.crystalsPerLap[intensity]` when authored (> 0) and the waypoint count otherwise. I1–I3 author nothing there, so they keep waypoints × laps exactly as before; I4's waypoint list is a dense spline sample (182 points) carrying 26 crystal anchors, so it authors 26.

`lapsPerIntensity` is a `List<int>` matched to the waypoint sets by index (index 0 = intensity 1), the same convention `SpawnableWaypointTrack.useSplinePerIntensity` uses. An entry ≤ 0, or an intensity the list doesn't cover, falls back to the scalar `optionalLaps` — so scenes authored before the list (e.g. Crystal Capture) keep their original single-value behavior.

Note the target is a crystal *count*, not a literal lap counter — crystals respawn at the next anchor in traversal order, so "2 laps" means 2 passes' worth of anchors. Changing the resolved count outright (rather than the lap multiplier) is done in **FrogletTools ▸ Game Modes ▸ End Game Conditions**; SkimRace's entry there is `0` = auto, which is what routes through this table.

### 5a. Intensity 4 — "Relativity"

The ace track: one closed ribbon that threads the cell's nucleus **five times a lap**, so a pilot
on any lobe keeps crossing pilots on the others. Authored entirely by
`Tools/Build/author_skimrace_relativity_track.py` (never hand-edit the I4 lists — re-run it;
`--check` is the drift gate, `--report` prints the numbers). The design lives in two readable
tables at the top of that script, `PASSES` and `LOBES`.

**Core passes.** Five straight chords through the nucleus cage. Each starts from a strut of a
tensegrity icosahedron, is tilted 6–17° off its axis and pushed **130–185 u** from the
centre, so the five chords cross the cage at five different places — string art, not a knot on the
centre point. Strands never come within 119 u of each other.

**Lobes.** One petal per pair of consecutive passes, and every one is different:

| Lobe | Reach | Apex turn radius | Character |
|---|---|---|---|
| 0 (start) | 701 u | 215 u | the hairpin — tight, pointed, the start apex |
| 1 | 1,069 u | 405 u | the sweeper — the widest, slowest-turning lobe, bowed out of its plane |
| 2 | 984 u | 342 u | long and round |
| 3 | 863 u | 261 u | apex skewed early (the turn tightens as you enter) |
| 4 | 942 u | 319 u | apex skewed late |

**The snake (pass 4).** Every lobe is a long turn the same way round in the pilot's frame (ribbon
floor down: all five turn right), so without help the lap only ever turns one way. Pass 4 is not
straight: it bows **110 u sideways across its floor**, against that turn (`SNAKE` in the
generator: `A·sin³(πu)`, straight and curvature-free at both ends), and is 60 u longer each side to
give the bow room (its two lobes reach 60 u further so their petals keep the same room to turn). The
stretch reads right → **left (r 211 u)** → right: lobe 3, the bow round the neighbouring chords,
lobe 4. The pass's crystal sits on the bow's apex. The generator measures the yaw of the laid
ribbon in the pilot's frame and asserts a counter-turn of ≥ 150 u at ≤ 400 u radius (measured
180 u at 211 u; with the snake removed it is 0 and the assert fires).

**Markers mark crystals.** The wide waypoint marker block means "a crystal appears near here".
On a dense spline every waypoint would get one, so the track now authors
`SpawnableWaypointTrack.markedWaypoints`: per intensity, the waypoints that carry a marker (no entry
= every waypoint, so I1–I3 are unchanged). I4's waypoints are laid with a knot at every crystal
anchor — every anchor IS a waypoint — and only those 26 are marked. The generator asserts one
marker per crystal, each on its anchor.

**History — why it looks like this.** The first Relativity (2026-10-08, morning) was fully
symmetric (S6): six identical rose petals and six struts all within 64 u of the centre. Review
rejected it: *"too much repetition of curvature and piled up too much in the center."* The
second review added two more: the wide marker prisms were on every waypoint ("over used" — they
are meant to signal where crystals appear), and the lap still only turned one way — hence the
markers list and the snake above. The tables
were then found by a cross-entropy search over pass offsets/tilts/lengths and lobe reach,
fullness, warp and skew, holding every constraint below while pulling the lobes' turn radii and
reaches onto a ladder. The generator now ASSERTS both review points: lobe reaches must span
≥ 200 u and lobe turn radii ≥ 60 u, and no pass may come within 100 u of the centre. (The
symmetric placeholder fails both variety asserts — watched.)

**Ribbon frame — the Escher part.** The ribbon lies flat in each lobe's plane (its floor). Each
core pass rolls the ribbon about the direction of travel onto the next lobe's floor: here **2°,
74°, −74°, 75° and 12°** — some passes keep the floor, others turn it into a wall, as in Escher's
*Relativity*. Authored as per-waypoint ribbon normals, `SpawnableWaypointTrack.waypointUps`
(empty for I1–I3 = world up, unchanged), interpolated between waypoints exactly like the positions.

**Start.** The knot is rigidly rotated so lobe 0's apex sits just ahead of the shared spawn stack
(apex ≈ (701, 0, 0), heading +Z, ribbon horizontal): the grid lines up above and below the road,
the first crystal is ~70 u past the apex, and the hairpin dives into the nucleus.

**Crystals.** One anchor on every core pass (its point of closest approach to the centre — the
pickup is inside the weave; on the snake pass, the bow's apex) and each pass-to-pass span divided
evenly at ~470 u, so a long lobe carries more crystals than a short one: 26 per lap × 2 = **52**.

**What the generator proves before it writes** (on the prisms as `Spawn` lays them — 12 u
Catmull-Rom spacing, same up interpolation): strand clearance ≥ 100 u (measured 139.5), tightest
turn radius ≥ 200 u (202; the Squirrel turns a 143 u circle at 300 u/s before lag), centre miss
≥ 100 u (130), lobe reach spread ≥ 200 u, lobe turn spread ≥ 60 u, a counter-turn ≥ 150 u long at
≤ 400 u radius (180 u at 211 u), one marker per crystal on its anchor, spline within 3 u of the
analytic curve (1.43), ribbon roll ≤ 25° between waypoints (13.3), laid up ⊥ forward, start
alignment, every anchor on the ribbon with one per core pass, exactly five passes inside r = 330
per lap, lap 10.5–13.5 k u. Every review-driven assert was watched fail: the symmetric placeholder
(variety), a 30 u pass offset (centre pile), the snake removed (one-way turning). A mutated scene
is named by `--check`.

**Numbers.** Lap 12,345 u, 182 waypoints, 1,015 prisms, reach 1,069 u. Two laps of crystal chords
are ~23,500 u (78 s at the Squirrel's 300 u/s top speed); the ribbon is 24,700 u (82 s).

**Follow-ups (measured 2026-10-08, not done on the Relativity branch).**

- **I3 marks waypoints that carry no crystal — the same defect review found on I4.** The scene's
  I3 track has 28 waypoints and its `CrystalManager` 14 anchors, so 14 of its 28 wide marker blocks
  sit where no crystal appears. Fix shape: author I3's `markedWaypoints` entry with the 14 waypoints
  nearest its anchors (the I4 generator's knot-at-anchor layout is the model). Its target is
  unaffected (still `crystalsPerLap` unset → 28 × 2 = 56, i.e. four passes of the 14 anchors) — say
  whether that is intended before touching it. *Inconsistency → a fix.*
- **The layout rule now has three copies.** `SpawnableWaypointTrack.ResolveBlockPose` (C#), the
  generator's `lay()` (Python, used to validate before writing) and
  `skimrace_sim_harness/Sim.cs`'s `TrackPrisms` (C#, the AI simulator) all re-implement "Catmull-Rom
  at 12 u, up interpolated like the position, marker on `i == 0` of a marked waypoint". The
  edit-mode tests cross-check the first against the generator's numbers; nothing cross-checks the
  sim. A change to one that misses the others makes the generator validate, or the AI train on, a
  track the game does not lay. Candidate: have the sim compile `SpawnableWaypointTrack`'s pose code
  (the card-art harness already compiles the file against a shim). *Debt this branch created.*
- **Amoebius (`Port/`) is a snapshot behind.** `Port/src/.../SpawnableWaypointTrack.cs` and its
  `CrystalCollisionTurnMonitor` predate `lapsPerIntensity`, and know none of `waypointUps`,
  `crystalsPerLap` or `markedWaypoints`; run in the port, I4 would lay world-up prisms with a
  marker on all 182 waypoints and a target of 182 × `optionalLaps`. Port it with the next
  arcade-content pass.
- **The I4 AI benchmark limit (70 s) is below the course's physical floor** (~78 s on crystal
  chords): a product decision, recorded in `Docs/SKIM_RACE_AI.md` §6.13.

### 5b. Intensity 4: garden ruins round the ribbon

Decoration (Yash, 2026-11-24): the same garden ruins Spearline lays round its racing line at I4
(`SPEARLINE.md` §2a), laid round Relativity's ribbon. I1-I3 lay none. Skim Race adds no ruin of its
own and does not copy the generator: `SkimRaceRuins` (pure) turns the ribbon into the gates
`SpearlineRuins.Lay` reads and decides which of its ruins this course keeps;
`SkimRaceController.Ruins.cs` lays them. They are plain prisms with the game's own rules (a hull
breaks them, nothing grows back). Nothing reads or writes a vessel, a crystal or the ribbon.

**What Skim Race decides** (the ruin shapes, the 120 u margin round a gate and the 380 u minimum leg
are Spearline's):

| Rule | Value | Why |
|---|---|---|
| Gates | one at each of the 26 crystal markers, facing along the ribbon, radius 35 u | a crystal appears on a 35 u shell round its anchor |
| Ruins a lap | 7, picked from the 25 legs: spread evenly, never on neighbouring legs, a different kind each where the course allows | Spearline's lap has 7 legs; Relativity has 25 |
| Clear lane | 60 u round the ribbon AND round each straight crystal-to-crystal line | a pilot skims the ribbon or cuts the chord (the AI flies chords) |
| Nucleus | no ruin prism within 330 u of the cell's centre | the five passes cross there |
| Smallest ruin | 24 prisms left standing, or the leg carries none | fewer does not read as a ruin |
| Colours | Jade, Ruby, Gold in turn round the lap (`ruinDomains` on the controller; empty = Blue) | the ribbon and its markers are Blue |

**On the shipped I4 track** (run headless on the baked track, 2026-11-24): 7 ruins, 516 prisms, on
legs 1 (maze), 5 (vines), 9 (pergola), 11 (flower head), 13 (wall), 19 (vines) and 21 (tunnel).
**No turning wheel:** Spearline's wheel needs its centre 305 u from every gate, so a leg of at
least 610 u; Relativity's legs are 394-512 u. Six of the seven kinds stand, vines twice.

**Wiring.** `ruinTrack` (the scene's `SpawnableWaypointTrack`) and `ruinPrefab` (the prism
Spearline's ruins use) on `SkimRaceController` in `MinigameSkimRace.unity`; either unset means no
ruins and one warning. The ruins are laid inside the arena-build bracket, right after the track, so
the connecting screen waits for them. Tests: `SkimRaceRuinsTests` (a ribbon built in the test) and
`SkimRaceRuinsShippedTrackTests` (the baked track).

**Not yet checked in the editor:** how the ruins look, the frame cost of 516 more prisms at I4, and
whether the Skim Race AI loses time in them (its chords are kept clear, but it does not know the
ruins are there).

### 5c. The cell's own life round the track (2026-12-26, not run in Unity)

Bidipta, 2026-12-26: "Dont change the track for now, keep the old track layouts, just add environmental stuffs, maybe
get inspired from slingshot environment, and general lavalamp cells and floras and faunas. No need of making planets
and stars as this is our hypersea cell, make sure we dont violate our lexicon rules." On the plan: "Keep the ruins
too". The tracks, crystal anchors, rings and the I4 garden ruins (§5b) are unchanged. What changed is the cell each
intensity flies in, the way Thresher Time's four cells were made.

**Intensity 1 is half as crowded (Bidipta, 2026-12-29, not run in Unity):** "make the environmental obstacles and objects
50percent lesser. It's too hard for beginner, we can keep the track less crowded with flora and fauna at distances so
players face minimal contact with any obstacles. Intensity 1 in any time game is for introducing the player to the vessel
rather than facing chalenges to win". I1 only; I2 to I4 lay exactly what they did. The track, its rings and crystals are
unchanged.

| I1 | Until 2026-12-29 | Now |
|---|---|---|
| Plants | 10 | 5 |
| Grazers at the start (live cap) | 12 tadpoles (40), 4 brittlestars (16) | 6 (20), 2 (8): I1's own copies |
| Lane no plant is sown in and creatures keep out of | 200 u | 250 u |
| Set pieces (prisms) a lap, §5d | 48 (1,706) | 23 (756) |
| Pieces on the track | 5 arches, 3 canopies, 4 rib tunnels | 4 wide arches |
| Nearest set piece prism to the track's centre line | 14.2 u | 86.7 u |

The four cells:

- **Four cell configs** (`Assets/_SO_Assets/Cell Configs/Skim Race Cell Life/`, written by
  `Tools/Build/author_skimrace_cell_life_assets.py`, `--check` is its drift gate), copied from the Skim Race Cell
  Config, which is not edited (other generators read it as a donor). The scene's Cell is IntensityWise over them.
- **Prepared ground.** Each config names `SpawnableSkimRaceLifeformSites` at its own
  `EnvironmentIntensity`: it sows planting sites (and, since 2026-12-27, lays the set pieces of §5d) (`SkimRaceLifeformSites`, pure) round the ribbon of
  the baked track (`SkimRaceWaypointTrack.prefab`). The cell's ordinary flora spawner plants into them, so every plant
  is an ordinary food-web citizen (Regatta's pattern, `RegattaLifeformSites`). Nothing is placed as scenery.
- **The ladder.** A clear lane round the whole ribbon that no site is sown in: 250, 90, 55, 35 u (250, 140, 85, 50
  until 2026-12-27, when Yash asked for things nearer the track; the far beds moved in with it; I1 went to 200 and came
  back to 250 on 2026-12-29). I1: far beds only.
  I2: a wreath of beds round some crystal markers, in the marker's plane, so the lane through it stays open
  (Slingshot's belts round a corner, grown). I3 and I4: hanging baskets above the lane's edge for the glow threads.
  No site within 330 u of the centre (the nucleus the I4 track threads) or past 2,900 u (the cell's sensing reach).
  Sites on the shipped tracks, modelled: 8, 22, 39, 48; plants in the spawn profiles: 5, 20, 28, 40.
- **Plants**: Tendril, Anemone, Radiolarian, Fiddlehead, Clover and Glow Threads, the Time variants of the shared
  species. Since 2026-12-28 (Yash: "the flora shapes and colours look bad, make them bigger and brighter") every plant
  sets `PlantScale` (2.6, 2.2, 2.0, 1.8 at I1-I4: the whole plant, with no more prisms; setting it is also what gives
  the four phyllotactic species their drawn stems and leaves) and the budgets are 120, 320, 400, 300, 247, 330 (were
  120-250; Tendril, Fiddlehead and Clover now grow whole), about 11,400 prisms at I4 when all are grown (was 6,000).
  Each cell's `PhaseThresholds` rise by scale cubed times the budget ratio (Frenzy 53,707 / 37,128 / 29,398 / 21,852,
  was 2,000), so the cell turns at the same share of its garden grown (I1, with half the plants since 2026-12-29, stays calm longer). No field brightens a plain plant prism: plants
  and set pieces of one colour share the colour set's material, so the brighter look comes from size and form. They do not seed
  children here (`GrowthPerOffspring` 0): a child lands near its parent and is pulled into the species' band, which
  can be the lane. The cell's seeder replants grazed plants at the sites.
- **Creatures**: today's tadpoles and brittlestars on every rung (half as many at I1); one shark at I3; two sharks and a piranha
  school at I4 (Thresher Time's donors, live caps 25). At I1 and I2 the creatures keep out of a tube the width of the
  lane round the ribbon (`ICellFaunaCorridorSource`: steering and diet, never a wall). At I3 and I4 they may cross.
- **The cell's look** (`Docs/CELL_PARTS.md`): kelp membrane, minnow motes in streams, the murk sky. No starfield,
  river, hearth or spiral sky: a race cell is open sea, where stars are not seen.
- **Tests**: `SkimRaceLifeformSitesTests` (the shipped ribbons: lane, nucleus, reach, ground for every plant, the
  ladder, determinism, the prefab). Written, not run in the editor.

**Not yet checked in the editor:** how it looks, frame cost at I4, whether the AI loses time in the plants (it does
not know they are there), and whether the kelp wall crowds the I3 track, which runs past the membrane.

### 5d. Set pieces: shapes of prisms on and round the track (2026-12-27, not run in Unity)

Yash, 2026-12-27: the environments are "still too empty and the flora doesn't look that good. We need to use beautiful
colors using our jade, gold and ruby crystals, and in intensity 2, 3, 4 things need to be more closer to the track",
with "more objects made out of prisms, whether it be fauna, flora or random object shapes", so "we can use either the
track or the objects to skim faster". The tracks, crystal anchors, rings, garden ruins and the cell's life (§5c) are
kept. What is added is laid mass, by `SpawnableSkimRaceLifeformSites` from `SkimRaceSetPieces` (pure, three files):

- **On the track** (at I1 only a few wide arches; from I2 one shape per free stretch between two rings, seldom the same
  twice running; since 2026-12-29 which shapes a rung draws, and on which side they stand, is section 5e):
  an **arch** (a ring of beams the track runs through, with a crown), a **canopy** (slats a skimmer's reach above one
  face of the ribbon, with eaves and a ridge: skim the track and the roof at once), a **rib tunnel** (a skull ring,
  ribs that narrow along the track, a spine and a tail), **vines** (three strands wound round the ribbon, I4), a
  **slalom** (spires alternating either side, I4, all live), a **fence** (I2, I3) and **jaws** (I4).
- **Beside the track**: **crystal clusters**, **jellyfish** (a bell with tentacles trailing toward the track), **fish
  schools**, **coral fans** and **shells**, standing as near as the rung's lane allows. They are prism sculptures of
  creatures, not creatures: nothing here is alive, hunts or feeds.
- **Landmarks**: 3 to 10 sculptures a lap at two to three times the size, further out, so the open water is not empty.
- **Colour**: every piece is Jade, Ruby or Gold with a second as its accent, chosen so the three colours hold the same
  volume (33% each on every shipped track). A hull is not slowed by a plain prism of its own colour, so no team has
  the kinder course. The colours come from the domains' prism materials, not from a new colour.
- **The ladder** (prisms a lap on the shipped tracks; nearest prism to the track's centre line):

  | | I1 | I2 | I3 | I4 |
  |---|---|---|---|---|
  | Set piece prisms | 756 | 1,586 | 3,048 | 3,086 (plus 516 ruin prisms) |
  | Sculptures stand off the track by at least | 110 u | 50 u | 34 u | 12 u |
  | Arch radius | 90 u | 60 u | 44 u | none laid |
  | Nearest prism | 86.7 u | 10.7 u | 10.2 u | 8.2 u |
  | Live (danger) prisms | 0 | 39 | 115 | 282 |
  | Before 2026-12-29: prisms / live | 1,706 / 0 | 2,447 / 22 | 3,408 / 50 | 2,916 / 52 |

  The skimmer reaches 7.5 u and a hull rides about 6 u over the plate, so the roof and the spires are skimmed from the
  track; a sculpture is skimmed by leaving it. Live prisms slow every colour and pay ten times once Live Wire is on.
- **Rules every prism keeps**: its piece's lane off the whole ribbon (the other pass of a dumbbell or knot too);
  nothing within 42 u of the ribbon for four blocks either side of a ring, so every ring's water is open (since
  2026-12-29 measured from the ring anchors; the crystal markers it used before miss them at I2 and I3);
  off the planting sites, the garden ruins and (I4) the nucleus; every size inside the shared prism's 0.5..100 window.
- **The cell's phases**: the set pieces are 270,000 to 450,000 units of volume, against a Frenzy threshold of 32,000.
  The environment tells the cell what it laid (`ICellPhaseBaseline`, as Regatta's course genomes do), so the ladder
  is raised by that much and the cell opens as calm as before. Without it the plants would stop growing at the start.
- **Tests**: `SkimRaceSetPiecesTests` (the shipped ribbons: budget, lane, ring water, sizes, colour share, the ladder,
  determinism, the prefab). Written, not run in the editor. The numbers above are from a headless run of the same
  files against the baked ribbons.

**Not yet checked in the editor:** how it looks and flies, the frame rate (I3 adds 3,048 prisms, I4 3,602 with its ruins; the low-end budget
is in `Docs/Reports/SKIM_RACE_LOW_END_2026-12-27.md`), and the AI: `SkimRacePilot` treats every nearby prism as an
obstacle, so it will fly round the arches and under the roofs more slowly than a person. It was not retrained.

### 5e. I2 to I4 ask the pilot a question (2026-12-29, not run in Unity)

Bidipta, 2026-12-29: "4 is the real challenge boss, so it's difficulty should sweat people with adrenaline. But 2 and 3
can be more of strategical and smart plays. Environmental objects should be placed in such a way that it needs brain and
thinking to take the best advantage to win the race." The tracks, rings, crystals, ruins and the vessel are unchanged,
and so is I1.

**One language on every rung: live prisms mark the line that pays.** Every Squirrel starts I2 to I4 with Live Wire: a live
prism skimmed pays ten times a plain one (+1.5 boost), and one touched stops the hull and costs petals. Where the live
prisms stand is therefore the question, and it changes from rung to rung (`SkimRaceSetPieceChoices.cs`):

| | I2: read the track | I3: think two moves ahead | I4: the boss |
|---|---|---|---|
| Live roof | over the face the NEXT RING stands on; the other face is open | over the face the next ring is NOT on, so the pilot must cross back in time (9 blocks or more, about 108 u) | over both faces |
| Fence of live and plain posts | along the inside of the bend | starts on the outside, changes to the inside halfway | none; a slalom with every spire live |
| Stepping stones straight across a bend | 4 cuts, every 4th stone live | 8 cuts, every 3rd live | 9 cuts, every 2nd live |
| Jaws (ribs with live teeth, left then right) | none | none | 16 a lap |
| End of the lap | as the rest | as the rest | the last quarter is slaloms and jaws alone, one on every stretch |
| Arches, tunnels | a few wide arches | a few arches and tunnels, for breath | one vine |

- **The stones are a trade.** The straight line is shorter, but boost decays between stones. By a small model of
  the skim rules (not a flight), a pilot who arrives fast and takes the live stones gains a little or breaks even; one who
  arrives slow at I2 loses time, and so does one on any rung who flies wide of the live stones, unless already near full
  boost. So it is a choice, not a free road.
- **Hard, not unfair.** Through every piece on every rung one straight line inside the skim band touches nothing. Its
  gap to the nearest prism, past the wing tip, is never less than 7 u at I2 and I3 and 2.3 u at I4 (under the double
  roof).
- **The ring anchors are copied to the prefab** (`SpawnableSkimRaceLifeformSites.ringAnchors`) by
  `Tools/Build/author_skimrace_cell_life_assets.py`, because which face a ring stands on is read from its place on the lap
  (`SkimRaceHoops.FaceAt`). Move an anchor in the scene and run it again; its `--check` fails until then.
- **To tune**: everything is a field of the rung in `SkimRaceSetPieces.ForIntensity` (`Roof`, `LiveSlatEvery`,
  `FenceSwaps`, `ToothReach`, `CutoffSaving`, `LiveStoneEvery`, `Finale`). Bump `LayoutVersion` after a change.

**Not yet checked:** any flight, by a person or the AI. The AI pilot reads every prism as an obstacle and does not know a
live one pays, so it neither takes the cuts nor plays for the roofs, and I4 may stop it more often than before.

### 5f. Scenery paint and the pilot who sees the rings (2026-12-29, not run in Unity)

Yash, 2026-12-29: in play the rings could not be told from the environment. Two changes, both photons only. No
track, anchor, count, lane, species, budget or rule changed on any rung.

**Why the scenery was domain-coloured.** By request (§5d, 2026-12-27: "beautiful colors using our jade, gold and
ruby"): every set piece and garden ruin is laid OWNED by Jade, Ruby or Gold (33% of the volume each), and the cell's
spawner gives each plant and creature a random domain. A prism is painted from its owner's material, so thousands of
Jade, Ruby and Gold prisms stood round rings painted in the same three colours.

**The scenery paint.** Ownership stays exactly as it was (a hull is still not slowed by a plain prism of its own
colour, a grazer still spares its own, the cell's volume books are untouched). Only the paint changes:

- A prism has a **look** beside its domain (`PrismLook`: `Domain` or `Scenery`, held by `PrismTeamManager`, read
  wherever a prism picks a material). `Scenery` draws the owner's tier in the **scenery materials**, which
  `ThemeManager` keeps for the four domains beside the domain materials.
- Each scenery colour is `SceneryLookSO.Paint`: the worn colour set's **Blue** colour for that tier, with a slight
  tint of the owner's (`domainTint` 0.22) and a little less brightness (`brightness` 0.8, so the Blue track, the
  rings and the pilots' trails are the brightest things in the cell). Both inputs are the colour set's own fields, so
  the paint follows every set and no colour is authored (`colour_trace.py --check` passes unchanged). A danger prism
  keeps the set's danger rim whole: a hazard reads as one.
- A **cell config names the look** (`CellConfigDataSO.SceneryLook`). `Cell.ResolveSceneryLook()` tells the theme to
  wear it and answers `Scenery`; everything that lays scenery in the cell asks it: the environment build
  (`PrismLayLook`, a scope round the spawn, so cached and baked lays need no change), every lifeform's prisms
  (`HealthBlockTracker.Add`), and the garden ruins (`SkimRaceController.Ruins.cs`). A cell with no look is unchanged.
- **A stolen scenery prism wears the thief's real colour**: it is a pilot's mass from then on.
- Skim Race's four cells name `Assets/_SO_Assets/Cell Configs/Time Game Scenery Look.asset`, written by
  `author_skimrace_cell_life_assets.py` (the two weights are `SCENERY_TINT` and `SCENERY_BRIGHTNESS` there).
  **Any other mode's cell reuses it with one line in its cell config** (Scarab Rally is next, on its own branch).

What is NOT repainted: the Blue track and its markers, the rings, crystals, vessels and their trails; a creature's
spindles (they were never domain-coloured); a creature drawn by its own instanced renderer (none is in these cells);
the debris of a broken scenery prism, which bursts in its owner's colour.

**The pilot who sees the rings.** The mechanism already existed: every vessel's pilot carries one sight, shown while
LB (keyboard V) is held, with the rest of the world dimmed (`Docs/Pilots/CALLSIGNS.md`). What it did for Skim Race
before: the Squirrel flew whatever pilot the Hangar seat held (the first callsign, ENSIGN, when unset), and the one
sight made for rings, NEEDLE, had no code behind it, so LB could never light a ring.

- **NEEDLE is built** (`NeedleSight`): every drawn race ring (`RaceGateRing.Live`) and Scarab switch gets a halo the
  size of its mouth, through mass, in its owner's domain colour (white for a neutral ring). Another domain's rings
  are marked at 35% (`CallsignSet.needleRivalDim`), so yours are the bright ones.
- **A mode seats its sight** (`CallsignSet.objectiveSights`, written by `author_callsign_assets.py`
  `OBJECTIVE_SIGHTS`): in a listed mode the local pilot's seat holds the first pilot who carries that sight and can
  fly the hull, whatever the Hangar seat holds (`VesselPilotLoadout.ResolveLocalChoice`). The Hangar seat is not
  written, so every other mode still flies the player's own pilot. Rows today: Skim Race and Scarab Rally, both
  NEEDLE (Scarab Rally stands the same `RaceGateRing`s). A new Time game is one row.
- A deployed squad's seat keeps its slot's pilot (voyages); an AI has no sight. Nothing reads the sight to decide an
  outcome, and nothing about the vessel changes.

**Tests** (written, not run in the editor): `SceneryLookTests`, and `PilotSightTests`
(`NeedleLightsRingsAndSwitches`, `ATimeGameSeatsThePilotWhoseSightShowsItsRings`).

**Not yet checked in the editor:** how the blue scenery reads against the Blue track and the kelp wall on each rung
and in each colour set (the tint and brightness are the two dials), whether Jade, Ruby and Gold pieces can still be
told apart well enough to choose a line, the halo's size and brightness on a ring at range, and the cost of the
24 extra materials (8 block tiers for each of Jade, Ruby and Gold scenery; Blue's are never used here).

### 6. Ready State & Countdown

```
Player sees "Ready" button
│
├─ Player clicks Ready
│   └─ OnReadyClicked_() → RaiseToggleReadyButtonEvent(false)  — hide button
│       └─ OnReadyClicked_ServerRpc(playerName)
│           ├─ MarkClientReady(senderClientId)   ← a SET of who, not a count
│           ├─ NotifyPlayerReady_ClientRpc(playerName)  → game feed: "Player Ready"
│           └─ EvaluateReadyGate(...)  [also runs on every client DISCONNECT]
│               └─ if readyClients.Count >= humanCount:
│                   └─ OnAllPlayersReady() → OnReadyClicked_ClientRpc()
│                       └─ StartCountdownTimer()  — 3-second countdown
│
└─ Countdown ends
    └─ OnCountdownTimerEnded()  [Server only]
        └─ OnCountdownTimerEnded_ClientRpc()  [All clients]
            ├─ gameData.SetPlayersActive()  — enables vessel input
            └─ gameData.StartTurn()  — IsTurnRunning=true, raises OnMiniGameTurnStarted
```

**Note**: All players (including AI) must be ready. AI players are automatically marked ready by `ServerPlayerVesselInitializerWithAI`.

### 7. Race Loop: Crystal Collection & Turn Monitoring

```
gameData.OnMiniGameTurnStarted.Raise()
│
├─ SkimRaceScoreTracker.HandleTurnStarted()
│   ├─ _hasReported = false, _elapsedRaceTime = 0
│   ├─ Cache local vessel reference + VesselTelemetry
│   └─ _isTracking = true  → Update() starts counting elapsed time
│
├─ TurnMonitorController.StartMonitors()
│   └─ NetworkCrystalCollisionTurnMonitor.StartMonitor()
│       ├─ target = GetCrystalCollisionCount()  (39 crystals default)
│       ├─ [Server] _netCrystalCollisions.Value = target  [NetworkVariable]
│       ├─ [Server] gameData.CrystalTargetCount = target
│       ├─ Subscribe to ownStats.OnCrystalsCollectedChanged
│       └─ UpdateCrystalsRemainingUI()
│
├─ Every frame: SkimRaceScoreTracker.Update()
│   └─ _elapsedRaceTime += Time.deltaTime
│       └─ gameData.LocalRoundStats.Score = _elapsedRaceTime  (live race time)
│
├─ Crystal collected by player:
│   ├─ Collision → OnCrystalCollided → updates RoundStats.CrystalsCollected
│   ├─ RoundStats NetworkVariable syncs CrystalsCollected to all clients
│   └─ NetworkCrystalCollisionTurnMonitor.UpdateCrystalsRemainingUI()
│       └─ onUpdateTurnMonitorDisplay.Raise(remaining.ToString())
│
└─ TurnMonitorController.Update() — every frame
    └─ CheckEndOfTurn()
        └─ NetworkCrystalCollisionTurnMonitor.CheckForEndOfTurn()
            └─ return gameData.ScoringRule.IsObjectiveReached(gameData, out _)   // SumByDomain(Crystals) ≥ target
                └─ If true → OnTurnEnded() → gameData.InvokeGameTurnConditionsMet()
```
The end condition is **domain-aggregated**: the turn ends as soon as any active domain's summed CrystalsCollected reaches the target. Teammates (humans + AI on the same Domain) cross the finish line together.

### 7a. The crystals are race rings

Skim Race's `NetworkCrystalManager` spawns **`Assets/_Prefabs/Environment/SkimRaceRingCrystal.prefab`**
(it spawned `BigCrystalVariant.prefab` until 2026-10-12). That prefab is a **variant of
`BigCrystalVariant`** — the same omni crystal, `TeamCrystalImpactor` and Goal loop — with its root
scaled down to **1.704**, its `SphereCollider` **disabled**, and a **`CrystalRaceRing`**
(`_Scripts/Controller/Arcade/Racing/CrystalRaceRing.cs`) added, which raises a `RaceGateRing` around
the crystal and turns a threading of its mouth into a pickup. The crystal still draws: it is the small
omni crystal hanging in the middle of the ring, there to say *threading this pays what an omni crystal
pays* (the boost).

| Promise | How it is kept |
|---|---|
| **Same rings as the gate races** | `CrystalRaceRing` raises a `RaceGateRing` — the class Switchback/Redline/Headlong build their courses from — through `ToyFactory.AddSwitchRing`, the one builder every switch ring comes from. Same mesh, same prism material family, same bloom-in and wither-out. |
| **Ring size by intensity** | At **intensity 1** the mouth radius is **24 u** = `BigCrystalVariant`'s pickup sphere (`SphereCollider` r 1.2 × root scale 20), so the target a pilot has to hit is the one the crystal had. **Intensity 4 is half that** (`intensityFourMouthFraction` 0.5) and 2 and 3 fall at even steps between: **I1 24 · I2 20 · I3 16 · I4 12 u** radius (Ø 48 / 40 / 32 / 24) (`CrystalRaceRing.MouthRadiusFor`; an intensity past 4 holds I4's size). The ring follows the switch law (*the drawn ring IS the trigger*). A ring re-raises if the intensity it was sized for changes (a client's intensity arrives over the network). `SkimRaceRingCrystalTests` reads both prefabs for the I1 number and pins the ladder. History: first cut 10% of diameter per intensity (I4 = 70%); play test asked for I4 = 50%. |
| **The omni crystal in the middle** | The crystal's own models, root at **world scale 1.704** (`CrystalRaceRing.CrystalWorldScale` = `levelOneCrystalScale` 1.42 × `crystalSizeMultiplier` 1.2, applied in `Awake`) — **20% larger than a level-1 elemental crystal**. Level-1 size is measured, not tuned: one element level is a crystal at world scale 1 (`ElementalCrystalEjector.PetalCrystalWorldScale`), and the omni body is 0.72 u per unit of scale against the Charge body's 1.02 (the reference the elemental model corrections equalize to), so 1.02 / 0.72 = 1.42 (≈ 2 u across); × 1.2 → **≈ 2.4 u across**, in a 24–48 u ring. Tune the multiplier, not the reference. It wears its owner's domain crystal material, shatters on pickup and fades in at the next anchor exactly as the old crystal did, and the Squirrel's morph carries it onto the boost ring again. Purely visual — the omni pickup reads nothing from the crystal's size. `CrystalInTheRing_IsTwentyPercentLargerThanALevelOneElementalCrystal` measures both meshes. |
| **Placed on the skim line** | Since 2026-12-01 the ring stands where skimming the track threads it ("Rings on the skim line", at the end of this document). Until then it stood at anchor + `Random.onUnitSphere × anchorJitterRadius`, which is still the fallback. `CrystalManager` still moves it to the next anchor on every pickup, one per player. The ring follows its crystal: when the crystal moves, the threaded ring withers where it stood and a new one blooms at the next anchor. |
| **Square across the track** | The mouth faces the tangent of the LAID track at the ring's nearest point (`CrystalRaceRing.TrackAxisAt` over `SkimRaceCourse`, built once per match from the track prisms by `SkimRaceCourseSource`), so a pilot flying straight down the track looks into the open ring wherever the jitter put it. Crystals spawn on client-ready, often before the track is laid: such a ring raises on a placeholder axis and turns (`RaceGateRing.SetAxis`, no re-bloom) as soon as the lay finishes — behind the connecting panel, which the track's arena-build bracket holds. The course is never read mid-lay. |
| **Domain rules** | The ring is painted the crystal's domain (`RaceGateRing.Owner` → `ToySwitchSignal.Domain`, the "belongs to" reading the Scarab's switch already uses outside the toybox). Only a pilot the crystal's `TeamCrystalImpactor` accepts (`OmniCrystalImpactor.AcceptsDomain`) is tested; any other pilot flies through with nothing happening on either side. Before, a wrong-domain hull touching a crystal was refused by the crystal but still ran the vessel half of the pickup (speed buff, boost ring); a ring does not do that. |

**Detection — owner detects, server records** (the gate races' split). Each machine tests only the
pilots it simulates (`IPlayer.IsNetworkOwner`: the host's human and every AI, a client's own human)
with a swept segment-vs-mouth test (`RaceGateRing.CrossedMouth`), skipping teleports and implausible
steps exactly as `GateRaceController` does. On a crossing it dispatches the SAME impactor pair a
physics contact would have, through `ImpactorBase.AcceptImpacteeFromSweep`: the vessel's half locally
(its effects are owner-decided and broadcast by `NetworkVesselImpactor`), and the crystal's half via
`CrystalManager.ReportRingThreaded` — the host credits directly, a client sends
`NetworkCrystalManager.RingThreaded_ServerRpc` (own vessel only), and the server refuses a ring that
has already MOVED (a teammate took it first) so nobody is credited for the next anchor. Credit,
explode, respawn and stats are then the crystal's ordinary pickup path.

**Other changes.** `Crystal.HasBody`, and `SquirrelCrystalMorph.Begin` stands down quietly for a
crystal with no body (the first cut of the ring had none; today's carries the small omni crystal, so
the morph runs). The AI's `CrystalTrackObjective.CaptureRadius`
aims at `0.7 × mouth` for a ring crystal (Regatta's fraction), so it flies through the ring, not at
its rim.

**Card art:** the Skim Race card stages domain race rings on the track (`render_card_backgrounds.py`
reads the intensity-2 mouth off this prefab, drawn at a ×3.6 glyph scale; the 2.4 u omni crystal is
sub-pixel at card size and is not drawn).

**Not done here (follow-ups):** the offline AI simulator (`skimrace_sim_harness/Sim.cs`) still scores sphere
touches; Amoebius (`Port/`, formerly Prisma) still spawns the crystal model.

**Refactor rows found at ship (2026-10-14, `/ship-deep` D8 — rows, not edits):**

- **`Crystal.HasBody` guards nothing today** *(debt this branch created)*. It was added when the
  first cut of the ring crystal had no model; the shipped ring crystal carries the omni body, and
  `grep -rlE "^  crystalModels: \[\]" Assets --include=*.prefab` finds no bodyless crystal prefab.
  One production caller (`SquirrelCrystalMorph.Begin`'s stand-down) plus
  `SkimRaceRingCrystalTests`. Question that settles it: does any runtime path mint a crystal with no
  models (conveyor toy, ejector)? If not, the guard and its doc can go. *Vestige → a deletion
  proposal, not a deletion.*
- **A touched TEAM crystal still runs the wrong-domain vessel's half of a pickup** *(walked past)*.
  `TeamCrystalImpactor` refuses the pilot, but `VesselImpactor`'s `OmniCrystalImpactor` case does not
  check domain, so the speed buff / boost ring fire with no credit. The ring path no longer does this
  (it gates on `OmniCrystalImpactor.AcceptsDomain` before either half). `BigCrystalVariant` is still
  spawned by `ArcadeGameMultiplayer2v2CoOpVsAI.unity`, `MinigameWildlifeBlitzMultuplayerCoOp.unity`
  and `Recording Studio.unity`, and `TeamCrystal.prefab` uses the same impactor. *Inconsistency → a
  fix, outside this branch.*

### 8. Winner Determination & Score Sync

When any domain's summed crystals reach the target, the turn monitor detects the condition and the turn ends. Winner detection is **server-authoritative** and **domain-aggregated** via `OnTurnEndedCustom()`:

> **Source of truth:** the end condition, winning domain, per-player score, and ranked
> results are produced by `SkimRaceScoringRuleSO` (`IsObjectiveReached` / `AssignScores` /
> `BuildResults`) via `gameData.ScoringRule`; the turn monitor + controller delegate to it.
> (The old `gameData.TryGetDomainReaching*` helpers were retired.) The diagram shows the
> equivalent logic.

```
TurnMonitorController.CheckEndOfTurn()  [server, every frame]
│   └─ NetworkCrystalCollisionTurnMonitor.CheckForEndOfTurn()
│       └─ return gameData.ScoringRule.IsObjectiveReached(gameData, out _)
│           └─ If true → gameData.InvokeGameTurnConditionsMet()
│
├─ MultiplayerMiniGameControllerBase.HandleTurnEnd()  [server]
│   ├─ SyncTurnEnd_ClientRpc()  — notifies all clients
│   │   └─ [All clients] OnTurnEndedCustom()
│   │       └─ SkimRaceController.OnTurnEndedCustom()  [server only — guard: if (!IsServer) return]
│   │           ├─ Guard: if (_raceEnded) return
│   │           ├─ Find winning DOMAIN: gameData.ScoringRule.IsObjectiveReached(gameData, out winningDomain)
│   │           ├─ Representative WinnerName: best individual contributor on the winning domain
│   │           ├─ _raceEnded = true
│   │           ├─ For each player on the winning domain: stats.Score = elapsed race time
│   │           ├─ For each player on a losing domain:
│   │           │   └─ stats.Score = GolfScoreSentinels.EncodeSkimRaceLoserScore(target - ScoringMetrics.SumByDomain(gameData, Crystals, stats.Domain))  // 10000 + crystals-left
│   │           ├─ gameData.SortRoundStats(UseGolfRules: true)
│   │           ├─ gameData.CalculateDomainStats(UseGolfRules: true)
│   │           └─ SyncFinalScoresSnapshot(winnerName)
│   │               └─ SyncFinalScores_ClientRpc(names[], scores[], domains[], crystals[], winnerName)
│   │                   ├─ Update all RoundStats on all clients
│   │                   ├─ gameData.WinnerName = winnerName
│   │                   ├─ gameData.InvokeWinnerCalculated()
│   │                   └─ gameData.InvokeMiniGameEnd()
│   │
│   └─ ExecuteServerTurnEnd()
│       └─ TurnsTakenThisRound++ → ExecuteServerRoundEnd()
│           └─ HasEndGame=false → SetupNewRound()
│               └─ SkimRaceController.SetupNewRound() override
│                   └─ if (_raceEnded) return  — suppresses Ready button after race ends
│
├─ SkimRaceScoreTracker.HandleGameEnd()  [each client, on OnMiniGameTurnEnd]
│   ├─ Calculates local finalScore (race time for winner, 10000+remaining for losers)
│   └─ [Winner only] Reports UGS stats + vessel telemetry to UGSStatsManager
```

**`SetupNewRound()` suppression**: After the turn→round→game flow completes, the base controller calls `SetupNewRound()` (because `HasEndGame=false`). `SkimRaceController` overrides this to return immediately when `_raceEnded=true`, preventing the Ready button from appearing after the race ends.

**Scoring Rules:**

| Player | Score Formula | Example |
|---|---|---|
| Winner (collected all 39 crystals) | Race time in seconds | `45.3` |
| Loser (collected 30/39 crystals) | `10000 + remaining` | `10009` |
| Loser (collected 20/39 crystals) | `10000 + remaining` | `10019` |

Golf rules (`UseGolfRules = true`): Lower score = higher rank. Winner always ranks first.

### 9. End Game (Scoreboard)

There is no end-game cinematic. When the race ends, `EndGameSequencer` halts the vessels, plays the GameEnd SFX, and raises `OnShowGameEndScreen` — the signal the **`Scoreboard`** (and `LifeForm` ecology cleanup) already listen for. The `Scoreboard` is the sole end-game UI: a `"{DOMAIN} VICTORY"` banner plus one ranked `PlayerScoreCard` per player. Card order and text come from `SkimRaceScoringRuleSO` (`Results`) — winners show race time (mm:ss), losers show crystals remaining. Server authority is unchanged: `WinnerName`/`WinnerDomain` are set by `SyncFinalScores_ClientRpc`.

The old animated per-player `VICTORY`/`DEFEAT` reveal belonged to the removed cinematic. `SkimRaceScoringRuleSO.BuildReveal` is retained but currently unconsumed.

### 10. Replay (Play Again)

SkimRace uses **full network scene reload** for replay (`UseSceneReloadForReplay = true`). The in-place `OnResetForReplayCustom()` method was removed — flora, fauna, and environment spawners don't fully reset in-place, so a clean scene reload is required.

Play Again **restarts** for the host only — but since 2026-09-11 it is SHOWN to everyone, and a client's press is a **rematch VOTE** (`Scoreboard.CastRematchVote` → `MultiplayerMiniGameControllerBase.RequestRematch_ServerRpc`), toasted to every peer and tallied live on the host's own button. `RequestReplay` still guards the restart path, so a client can ask and only the host can act. Main Menu is now shown to clients too, where it LEAVES THE PARTY rather than returning it (`Docs/PartySystem/BUGS.md` B18). Note this is not a reversal of the earlier removal: that flow went as collateral of the per-mode-scoreboard deletion, not as a design call. The host's replay carries every client along via the Netcode scene load.

**Replay flow** (triggered by Scoreboard "Play Again" button):

```
Scoreboard.OnPlayAgainButtonPressed()  [host only]
│
├─ HideHostNavButtons()  — hide Play Again + Main Menu (anti-spam)
└─ gameController.RequestReplay() → ExecuteReplaySequence()
    │
    ├─ Guard: if (_isResetting) return
    ├─ _isResetting = true
    ├─ UseSceneReloadForReplay=true → ExecuteSceneReloadReplay().Forget()
    │
    └─ ExecuteSceneReloadReplay()
        ├─ gameData.IsReplayReload = true
        ├─ PrepareForSceneReload_ClientRpc()  — all clients:
        │   ├─ gameData.IsReplayReload = true
        │   └─ sceneTransitionManager.SetFadeImmediate(1f)  — instant fade to black
        ├─ await UniTask.Delay(500ms)  — wait for fade
        ├─ Clear vessel references:
        │   ├─ For each player: NetVesselId = 0
        │   ├─ Despawn AI players (spawned destroyWithScene=false — without this,
        │   │   SpawnAIs() would duplicate them after the reload)
        │   ├─ For each vessel: NetworkObject.Despawn(true)
        │   └─ gameData.Vessels.Clear()
        ├─ gameData.ResetRuntimeData()
        └─ nm.SceneManager.LoadScene(sceneName, LoadSceneMode.Single)
            └─ Scene destroyed + reloaded → fresh OnNetworkSpawn for everything

Post-Reload (via InitializeAfterDelay):
├─ gameData.IsReplayReload detected → subscribe to OnClientReady
├─ OnClientReady fires (vessel spawned) → FadeFromBlackOnReplay()
│   └─ sceneTransitionManager.FadeFromBlack()  — smooth fade in
└─ Normal initialization continues (SetupNewRound, Ready button, etc.)
```

**Scoreboard nav-button gating** (`BUGS.md` B14 — wired into the SkimRace scene as prefab-instance overrides on the GameCanvas-SkimRace prefab's internal `Scoreboard`):

| Field | Wired to | Behavior |
|---|---|---|
| `playAgainButton` | `PlayAgainButton` GO | Host-only — hidden for clients by `ConfigureLobbyButtons`; hidden for everyone once a navigation commits (`HideHostNavButtons`) |
| `mainMenuButton` | `HomeButton` GO | Same gating; the button's onClick routes through `PauseMenu.OnClickMainMenu` (host-guarded) |
| `onClickToMainMenu` | `EventOnClickToMainMenuButton.asset` | When the main-menu SOAP event fires (i.e. the transition is committed), the Scoreboard hides both nav buttons so the host can't spam-click during the unload |

## Trail cap on low-end phones (MobileLow only)

On the `MobileLow` device tier (`Docs/PLATFORM_UNIFICATION.md` §3.6) `OnNetworkSpawn` adds a
`RaceTrailCap` (`RaceTrailCap.Attach(this, gameData, profile.SkimRaceTrail)`): each vessel keeps
its share of a 6,000-prism race budget, clamped to 800–2,000 (one lap to two), and past it the
oldest prism withers and returns to its pool. Every other tier — every PC, every iPhone that tiers
High — sets no budget and adds nothing. This is an owner-authorized exception to the no-trail-cap
law, recorded in `Docs/ECOSYSTEM.md` §0 with its fence; it is not a precedent. Trail prisms are
local per peer, so in a phone-vs-PC race the phone's ribbons end a lap or two back while the PC
still draws them.

## Elemental Comeback System

`ElementalComebackSystem` (attached in scene alongside `SkimRaceController`):

- **Source**: the rule's `DomainValue` (`CrystalsCollected`) — tracks crystal gap between players
- **Effect**: Losing players receive elemental buffs proportional to their crystal deficit
- **Example**: With `SpaceWeight=1`, a player 4 crystals behind the leader gets Space element +4, growing their skimmer
- **Update interval**: Recalculates every 1 second
- **Comeback profile**: Configured via `SO_ElementalComebackProfile` (per-vessel, per-element weights)

## HUD & UI Components

| Component | Class | Purpose |
|---|---|---|
| In-game HUD | `SkimRaceHUD` (extends `MultiplayerHUD`) | Per-player crystal count cards; subscribes to `OnOmniCrystalsCollectedChanged` |
| Scoreboard | `Scoreboard` (base — `SkimRaceScoreboard` was deleted in the scoring refactor; lives inside the GameCanvas-SkimRace prefab, `gameController` + nav buttons wired via scene overrides) | End-game player ranking display |
| End Game | `EndGameSequencer` (shared) | Halts vessels, plays GameEnd SFX, raises `OnShowGameEndScreen` → the `Scoreboard` shows results. No cinematic. |
| Player Stats | `SkimRacePlayerStatsProfile` | Cloud-saved best race times by mode+intensity key |

## Shared State & NetworkVariables

| Variable | Owner | Type | Purpose |
|---|---|---|---|
| `SkimRaceController._netTrackSeed` | Server | `NetworkVariable<int>` | Deterministic track seed — all clients spawn identical track |
| `NetworkCrystalCollisionTurnMonitor._netCrystalCollisions` | Server | `NetworkVariable<int>` | Crystal target synced to all clients; `OnValueChanged` writes to `gameData.CrystalTargetCount` |
| `gameData.WinnerName` | Server (via `SyncFinalScores_ClientRpc`) | `string` (non-serialized field) | Authoritative winner identity; non-empty signals "results ready" |
| `gameData.CrystalTargetCount` | Server (via `_netCrystalCollisions.OnValueChanged`) | `int` (non-serialized field) | Crystal target readable by any system (controller, HUD, end game) |

## Stats & Telemetry

**UGS Stats Reporting** (winner only, via `SkimRaceScoreTracker`):

```csharp
ugsStatsManager.ReportSkimRaceStats(
    GameModes.SkimRace,
    intensity,
    squirrelTelemetry?.MaxCleanStreak ?? 0,
    vesselTelemetry.MaxDriftTime,
    squirrelTelemetry?.JoustsWon ?? 0,
    finalScore  // race time
);
```

**Cloud-saved profile** (`SkimRacePlayerStatsProfile`):
- `BestMultiplayerRaceTimes`: Dictionary keyed by `"SkimRace_{intensity}"`, value = best race time (lower is better)
- Stored via `UGSStatsManager.ReportScore()` → `PlayerDataService` → Unity Cloud Save

## Key Files Reference

| Role | File | Location |
|---|---|---|
| Game controller | `SkimRaceController.cs` | `_Scripts/Controller/Arcade/` |
| Garden ruins (I4): which of Spearline's ruins stand here | `SkimRaceRuins.cs` | `_Scripts/Controller/Arcade/` |
| Garden ruins (I4): the controller hook | `SkimRaceController.Ruins.cs` | `_Scripts/Controller/Arcade/` |
| Base multiplayer controller | `MultiplayerDomainGamesController.cs` | `_Scripts/Controller/Arcade/` |
| Base multiplayer mini-game | `MultiplayerMiniGameControllerBase.cs` | `_Scripts/Controller/Arcade/` |
| Base mini-game controller | `MiniGameControllerBase.cs` | `_Scripts/Controller/Arcade/` |
| Score tracker | `SkimRaceScoreTracker.cs` | `_Scripts/Controller/Arcade/` |
| Crystal turn monitor | `NetworkCrystalCollisionTurnMonitor.cs` | `_Scripts/Controller/Arcade/TurnMonitors/` |
| Track spawner | `SegmentSpawner.cs` | `_Scripts/Controller/Environment/MiniGameObjects/` |
| Waypoint track (per-intensity waypoints, ribbon normals, crystals per lap, marked waypoints) | `SpawnableWaypointTrack.cs` | `_Scripts/Controller/Environment/MiniGameObjects/` |
| Crystal drawn + collected as a race ring (§7a) | `CrystalRaceRing.cs` | `_Scripts/Controller/Arcade/Racing/` |
| The race ring itself (shared with every gate race) | `RaceGateRing.cs` | `_Scripts/Controller/Arcade/Racing/` |
| Ring crystal prefab (spawned by the scene's `NetworkCrystalManager`) | `SkimRaceRingCrystal.prefab` | `_Prefabs/Environment/` |
| Ring crystal tests (ring size by intensity, crystal size, track orientation, domain, scene wiring) | `SkimRaceRingCrystalTests.cs` | `_Scripts/Tests/Editor/` |
| I4 "Relativity" generator (scene track + crystal anchors + preview bake; `--check`, `--report`) | `author_skimrace_relativity_track.py` | `Tools/Build/` |
| I4 layout tests (on the baked preview prefab) | `SkimRaceRelativityTrackTests.cs` | `_Scripts/Tests/Editor/` |
| End-game sequencer | `EndGameSequencer.cs` (shared) | `_Scripts/Utility/DataContainers/` |
| In-game HUD | `SkimRaceHUD.cs` | `_Scripts/UI/` |
| Scoreboard | `Scoreboard.cs` (base — per-mode subclass deleted) | `_Scripts/UI/` |
| Player stats profile | `SkimRacePlayerStatsProfile.cs` | `_Scripts/UI/` |
| Elemental comeback | `ElementalComebackSystem.cs` | `_Scripts/Controller/Arcade/` |
| Arcade game config modal | `ArcadeGameConfigureModal.cs` | `_Scripts/UI/Modals/` |
| Arcade game config SO | `ArcadeGameConfigSO.cs` | `_Scripts/UI/Modals/` |
| Game SO definition | `SO_ArcadeGame.cs` | `_Scripts/ScriptableObjects/` |
| Scene loader | `SceneLoader.cs` | `_Scripts/System/` |
| GameMode enum | `GameModes.cs` | `_Scripts/Data/Enums/` |
| Game scene | `MinigameSkimRace.unity` | `_Scenes/Multiplayer Scenes/` |
| UGS stats manager | `UGSStatsManager.cs` | `_Scripts/UI/` |
| AI vessel spawner | `ServerPlayerVesselInitializerWithAI.cs` | `_Scripts/Controller/Multiplayer/` |

## SO Asset References

| Asset | Type | Key Values |
|---|---|---|
| SkimRace game config | `SO_ArcadeGame` | `Mode=SkimRace`, `IsMultiplayer=true`, `MinPlayers=1`, `MaxPlayers=4`, `GolfScoring=true`, `Vessels=[Squirrel, Manta, Sparrow]` |
| Arcade config runtime | `ArcadeGameConfigSO` | `Intensity`, `PlayerCount`, `SelectedShip` (runtime state) |

## Design Notes

1. **No separate singleplayer scene**: The original `MultiplayerSkimRace` concept was consolidated into a single scene. All games run through Netcode regardless of player count. Solo games run as a host with AI-spawned opponents.

2. **Server-authoritative winner detection**: Winner detection runs entirely on the server via `OnTurnEndedCustom()`, which fires when `SyncTurnEnd_ClientRpc` is sent to all clients. The server finds the first **domain** whose summed CrystalsCollected reaches the target (Jade → Ruby → Gold tie-break), picks the best individual contributor on that domain as the representative `WinnerName`, sets `_raceEnded=true`, calculates all scores, and broadcasts via `SyncFinalScores_ClientRpc`. `SkimRaceScoreTracker` only handles local elapsed-time tracking and UGS stats reporting — it does not participate in winner determination.

3. **Deterministic track**: All clients must produce identical tracks from the same seed + intensity. The `SegmentSpawner` uses `Random.InitState(seed)` before spawning to ensure determinism.

4. **Crystal target resolution**: The crystal target is resolved by `CrystalCollisionTurnMonitor.GetCrystalCollisionCount()` in priority order: (1) `EndConditionOverridesSO` (FrogletTools ▸ Game Modes ▸ End Game Conditions) if its SkimRace count is non-zero, (2) the `SpawnableWaypointTrack`'s crystals per lap (`crystalsPerLap`, else its waypoint count) × laps (`lapsPerIntensity`, else `optionalLaps`), (3) default 39. There is no per-scene `CrystalCollisions` inspector field — that was removed on purpose; see the `/EndGameConditions` skill. The resolved target is synced to all clients via `NetworkCrystalCollisionTurnMonitor._netCrystalCollisions` NetworkVariable and published to `gameData.CrystalTargetCount`.

5. **Comeback mechanics**: The `ElementalComebackSystem` is critical for competitive balance — it buffs losing players proportionally to their crystal deficit, preventing runaway victories. Configured via `SO_ElementalComebackProfile` with per-vessel, per-element weights.

6. **HasEndGame=false + SetupNewRound suppression**: `SkimRaceController` sets `HasEndGame => false` to prevent the base controller's turn→round→game flow from calling `SyncGameEnd_ClientRpc` (which would duplicate `InvokeMiniGameEnd`). SkimRace handles end-game entirely through `OnTurnEndedCustom()` → `SyncFinalScores_ClientRpc()`. Since `HasEndGame=false` causes `ExecuteServerRoundEnd` to call `SetupNewRound()` instead of `ExecuteServerGameEnd()`, `SkimRaceController` also overrides `SetupNewRound()` to return immediately when `_raceEnded=true`, preventing the Ready button from reappearing.

7. **Unified TurnMonitorController**: The scene uses a single `TurnMonitorController` class that orchestrates all turn monitors. It handles both singleplayer (`OnEnable`) and multiplayer (`OnNetworkSpawn`) lifecycle automatically. The turn monitor subclasses (e.g., `NetworkCrystalCollisionTurnMonitor`) handle their own network sync internally.

8. **DI-injected config**: `ArcadeGameConfigureModal` uses `[Inject]` for `GameDataSO` and `HostConnectionDataSO` (not `[SerializeField]`). Both are DI-registered in `AppManager`.

9. **Full scene reload for replay**: SkimRace uses `UseSceneReloadForReplay = true` instead of in-place reset. Flora, fauna, and environment spawners don't fully reset in-place, so a clean network scene reload ensures pristine state. The `OnResetForReplayCustom()` method was removed entirely — all race state, track, and environment objects are destroyed with the scene and re-initialized fresh via `OnNetworkSpawn`.

10. **ExternalResetControl**: `SkimRaceController` sets `segmentSpawner.ExternalResetControl = true` on spawn to prevent `SegmentSpawner` from auto-resetting on `OnResetForReplay` events. Since SkimRace uses scene reload, the track lifecycle is managed entirely by the controller (seed generation → `SpawnTrackLocally()` → scene destruction on replay).

11. **Client seed poll fallback**: In addition to the `OnValueChanged` callback on `_netTrackSeed`, clients start a polling fallback (`WaitForTrackSeed`) that checks the NetworkVariable every 100ms for up to 5 seconds. This covers edge cases where `OnValueChanged` doesn't fire for the initial sync and the `SpawnTrack_ClientRpc` was sent before the client spawned.

12. **Vessel flexibility**: While Squirrel is the primary racing vessel, SkimRace supports multiple vessel types via `SO_ArcadeGame.Captains`. Players can select any available vessel.


## The kit slot, what it teaches, and its ladder (2026-12-01)

**Slot: Time** (Yash's core game rule, 2026-12-02, `Docs/ArcadeRestructure/PLAN.md`). The aim for a Time game in Yash's
account of 2026-12-01 (not confirmed by Garrett): if a vessel's race is not fun, the Time game is made so that moving the
vessel is fun. For this hull: the Squirrel skims prisms to go faster, so its Time game lays tracks to skim.

**Skim Race already lays a prism track to skim on every rung** (the waypoint ribbon, a prism every 12 u; section 5).
It teaches Skimming, the Squirrel's Time ability:

| Quantity | Value | From |
|---|---:|---|
| Speed | 60 u/s at 1x boost, 300 u/s at 5x | `Docs/SKIM_RACE_AI.md` section 2, measured in the editor |
| Boost for each track prism inside the skimmer (7.5 u) | +0.1 | the same |
| Boost decay | 0.3 a second | the same |
| A ring threaded | +0.8 (a ring of 8 shielded boost prisms round the hull) | the same |
| The hull touching any prism | boost back to 1x, and up to half the speed | the same |
| Rebuilding boost from 1x | about 10 s of skimming | the same |

**The ladder as it stands in the scene** (the card authors no starting row, so the platform's standard ladder applies):

| | Track | Rings to win | Ring mouth | Starting levels | Team crystals | Fauna |
|---|---|---:|---:|---|---|---|
| I1 | flat octagon, radius 700 | 24 (8 x 3 laps) | 24 u | at rest | none | the cell's |
| I2 | tilted undulating loop | 30 (10 x 3) | 20 u | Time 5: each skim pays 1.5x, cruise 10% faster, Live Wire (a danger prism pays 10x) | none | the cell's |
| I3 | dumbbell circuit | 28 (28 x 1) | 16 u | Time 5 | **none: the platform's I3 crystals stand down in a mode scored on crystals** (`ElementLadderCrystals.Lay`) | the cell's |
| I4 | Relativity, with garden ruins | 26 (26 x 1) | 12 u | Time 5 | none, the same | the cell's, pinned to Time by the platform |

Laps are `lapsPerIntensity` in the scene (3, 3, 1, 1); the table in section 5 still shows the older 2 laps for I3 and I4.
The rings are the omni crystals: the mode lays no other. The cell (`Skim Race Cell Config`) is one config for all four
rungs with its own shark, brittle star and tadpole; how many live at each rung was not counted here.

### Rings on the skim line (built 2026-12-01, on Yash's yes; not run in Unity)

**The gap it closes.** A ring used to stand on a random point of a 35 u shell round its anchor. The skimmer reaches
7.5 u, so taking a ring often meant leaving the skim line, or crossing the track and striking it. Earlier simulator
results (`Docs/SKIM_RACE_AI.md` section 6): at I2 every controller tried either took 9 or more strikes a race, each a
boost reset, or flew slower or farther to avoid them, and landed at 98 to 110 s; the same policy with strikes removed
finished in 67 to 69 s.

**The rule.** Every ring can be threaded while skimming, on every rung. What climbs is how well the pilot has to place
themselves on the track. `SkimRaceHoops` holds it (pure):

| | Ring | Off the middle of the track | Face | Changes of face a lap |
|---|---|---:|---|---:|
| I1 | hangs round the track, mouth 24 u | up to 4 u | either | 0 |
| I2 | stands on one face, rim on the plate, mouth 20 u | up to 4 u | one | 2 |
| I3 | the same, mouth 16 u | up to 8 u | one | 4 |
| I4 | the same, mouth 12 u | up to 10 u | one | 6 |

- **The face comes from the place on the lap, never from a draw.** Every team's ring at one anchor is on the same
  face, so no team gets the near side, and a lap can be learned. The place along the track (up to 30 u from the
  anchor's foot) and across it is still drawn for each ring.
- **How it is wired.** `CrystalManager` asks an `ICrystalAnchorPlacement` on its own GameObject before it uses the
  random shell. `SkimRaceController.Hoops.cs` is the only one, and no other scene changes. The server asks and the
  position replicates as before, so there is no new message. It reads the authored waypoints
  (`SpawnableWaypointTrack.TryGetAuthoredTrack`), because the first rings are placed before the track is laid.
- **To compare old and new:** untick **Rings On Skim Line** on `SkimRaceController` in the scene (or in Play on the
  host: the next ring placed uses the old shell). The anchors, ring sizes, targets and laps did not change, and no
  scene or vessel file was edited.
- **Where it came from.** The geometry is Yash's unmerged `claude/squirrel-time-upgrade-b02f6b` (2026-11-11, "hoops on
  the rail"). Not taken from it: random faces, Time crystals, live wires, the I4 Time 5 card row (the platform now
  starts I2 to I4 at Time 5) and its toasts.

**Computed on the four scene tracks** (a Python copy of the rule, 150 random draws an anchor; geometry only, nobody
flew it). "Window" is how far across the plate a hull 6 u above it can be and still pass 3.5 u or more inside the rim.
That margin is stricter than the game, which counts any crossing of the mouth.

| | Window, worst ring | Threaded riding the middle of the right face | Faces round the lap |
|---|---:|---:|---|
| I1 | 25.9 u | 100% | `++++++++` (either face threads) |
| I2 | 15.7 u | 100% | `+++++-----` |
| I3 | 11.7 u | 84% | `--++++---++++-` |
| I4 | 8.4 u | 54% | `+++++----+++++----++++----` |

The old shell for comparison, with a looser test (the hull 2 u inside the mouth, the pilot free to move across the
track and change face) and **every anchor assumed to be on the track**: 88% / 77% / 65% / 38% of rings could be
threaded while skimming, and 30% / 19% / 12% / 7% with no steering, riding 5 u off the middle of the better face. I2's
real anchors are 21 to 35 u off the track, so its true figures are not those. At I1 a hanging ring clears the plate
by 3.6 u at its largest offset. No rim on any rung comes within 98 u of another part of the track.

**Still guesses:**

1. That it is more fun and not only easier. I1 asks for no steering beyond the track itself.
2. The number of face changes. At I4 a change comes every four or five rings; at 300 u/s that is about 7 s.
3. The AI. `SkimRaceAIConfig` was tuned on the 35 u shell. It picks a face for itself and may be slow to follow the
   ring's. The simulator comparison below has not been run. Nothing was retrained.
4. Rings of one colour at one anchor can now overlap more, because they share a face.

**The simulator comparison (not run: waiting for a slot).** `ph.RingMouth=1` makes the simulator take a ring the way
the game does, by crossing its mouth; the older numbers in `SKIM_RACE_AI.md` used a 25.5 u sphere at every rung and
cannot judge this. Then `ph.Hoops=0` against `ph.Hoops=1` on the same seeds, each rung, compares the two placements
for finish rate, time and strikes. The simulator change has not been compiled.

**I3 against the standard ladder.** The rule's I3 is team crystals of the game's element. Skim Race gets none, because
any crystal would count toward the ring target. Giving it Time crystals needs a platform change (ladder crystals that
do not count as collected), which is shared code and is not started.

**If level 5 were earned from omni crystals** (an idea in Yash's account of 2026-12-01, not a ruling and not confirmed
by Garrett). Today an omni crystal grants no element level; it runs the hull's own crystal effect (for the Squirrel, the ring
of boost prisms). What it would take, as a platform rule and not a vessel change:

1. a count of omni crystals a pilot has taken this match, mapped to levels in the game's element (for example one
   level a crystal up to 5), written through the same path the I2 starting row uses;
2. the I2 "start at level 5" row dropped where the rule applies, so I1 and I2 differ by something else;
3. omni crystals in every core game. Skim Race has them already (its rings: a pilot would reach Time 5 at the fifth
   ring, a fifth of the way round I1). Joust and Treeline lay none, so each would need a few on the map, and the
   HyperSea's rule of one omni crystal in the nucleus says how few.

Nothing of this is built.

**What the AI must learn here:** hold the skim line on one face of the ribbon, take each ring without touching the
ribbon, and from I2 use the Boost Ring as a danger ring to skim (Live Wire). The trained config
(`SkimRaceAIConfig`, loop step 3 `built`, model only) predates the standard ladder's Time 5 start at I2 to I4 and is
to be re-run once the rungs are signed off.

**What to measure in a flight:** race time and rings a second per rung; strikes a race (each one is the boost
dropping to 1x; whether the recorded flight counts them was not checked); how many rings you took while skimming against how many you left the ribbon for; whether I2
at Time 5 feels harder to hold than I1, as the ladder intends.
