# Joust Game Mode — Technical Documentation

## Overview

Joust is a collision-based competitive mode for 2-4 players. Players score joust points by overtaking **opponents** — sweeping their faster vessel's skimmer past a slower enemy. Overtaking a same-domain teammate scores nothing (it buffs the teammate instead). The first domain to reach the collision target wins; losers are ranked by jousts remaining. The mode supports multiplayer with friends, mixed human+AI lobbies, or solo play with AI backfill (minimum **2 players and 2 domains** required, so there is always an opposing team to joust).

**Key architectural facts:**

- **Single scene**: `Assets/_Scenes/Multiplayer Scenes/MinigameJoust_Gameplay.unity` — no separate singleplayer scene
- **Single GameMode enum**: `GameModes.Joust = 34`
- **Always Netcode**: `JoustController` extends the multiplayer controller hierarchy. Even solo play runs through Netcode
- **Server-authoritative**: Collision sync, winner determination, and final score sync are all server-owned
- **Golf scoring**: Lower score = better rank. Winner's score = race time (seconds); losers' score = 99999f
- **Scene reload for replay**: `UseSceneReloadForReplay = true` (matches SkimRace / Crystal Capture)

## Class Hierarchy

```
MiniGameControllerBase (MonoBehaviour + NetworkBehaviour)
  └── MultiplayerMiniGameControllerBase
      └── MultiplayerDomainGamesController
          └── JoustController
```

## Execution Flow

### 1. Game Configuration (Menu_Main)

User selects Joust from the Arcade screen. `ArcadeGameConfigureModal` opens with configuration controls:

- **Player Count** (2-4): Constrained by `SO_ArcadeGame.MinPlayers` (2) and `MaxPlayers` (4, the scene's four fixed start points; see "Seats" below)
- **Domain (Team) Count** (2-4): Floored at `SO_ArcadeGame.MinDomainsAllowed` (**2** for Joust). The modal computes the default domain count **after** player count is set (commit `22900f8b`), so the stepper defaults to 2 — never 1, which would put every player on one team and leave the AI with no opponent to joust. See Design Note 8.
- **Intensity** (1-4): Constrained by `SO_ArcadeGame.MinIntensity` (1) and `MaxIntensity` (4)
- **Vessel Selection**: From `SO_ArcadeGame.Vessels` list

### 2. Player Count & AI Backfill Decision

When the user clicks "Start Game", `ArcadeGameConfigureModal.SyncAllGameDataForLaunch()` calculates:

```
humanCount = max(1, hostConnectionData.PartyMembers.Count)
aiBackfill = max(0, config.PlayerCount - humanCount)
```

| Scenario | Humans | Selected Players | AI Backfill | Total |
|---|---|---|---|---|
| Solo, selects 2 players | 1 | 2 | 1 | 2 |
| Solo, selects 4 players | 1 | 4 | 3 | 4 |
| 2 friends in party, selects 4 | 2 | 4 | 2 | 4 |
| 3 friends in party, selects 3 | 3 | 3 | 0 | 3 |

**Note**: `MinPlayersAllowed=2` — a minimum of 2 total players is required for jousting.

### 3. Scene Loading

`SceneLoader.LaunchGame()` (listens to `OnLaunchGame` via SOAP code subscription):

```csharp
var nm = NetworkManager.Singleton;
bool useNetworkSceneLoading = nm != null && nm.IsServer;
LoadSceneAsync(gameData.SceneName, useNetworkSceneLoading).Forget();
```

The application state transitions to `LoadingGame`. Game config is synced to clients by `MultiplayerMiniGameControllerBase.SyncGameConfigToClients_ClientRpc()` in `OnNetworkSpawn()`.

### 4. Scene Initialization

After scene load completes:

```
Scene Load Complete
│
├─ JoustController.OnNetworkSpawn()
│   ├─ base.OnNetworkSpawn()  — wires turn-end handler, syncs game config
│   ├─ numberOfRounds = 1, numberOfTurnsPerRound = 1
│   └─ _finalResultsSent = false
│
├─ ServerPlayerVesselInitializerWithAI.OnNetworkSpawn()
│   ├─ [Server] SpawnAIs()  — pre-spawns AI players based on RequestedAIBackfillCount
│   └─ base.OnNetworkSpawn()  — subscribe to OnPlayerNetworkSpawnedUlong for humans
│
├─ MultiplayerMiniGameControllerBase.InitializeAfterDelay()
│   ├─ await UniTask.Delay(1000ms)
│   ├─ gameData.InitializeGame()  → raises OnInitializeGame
│   ├─ [Server] gameData.InvokeSessionStarted()  — AppState → InGame
│   └─ [Server] SetupNewRound()
│       ├─ ResetReadyGate()
│       ├─ RaiseToggleReadyButtonEvent(true)  — show Ready button
│       └─ base.SetupNewRound()  → timer/round bookkeeping
│
└─ Player.OnNetworkSpawn()  [for each human + AI player]
    ├─ gameData.Players.Add(this)
    └─ Raise OnPlayerNetworkSpawnedUlong(OwnerClientId)
```

Like Crystal Capture, Joust has **no deterministic environment generation**: the scene's `SegmentSpawner` lays one standing structure, chosen by the intensity (see "The intensity ladder" below).

### 5. Ready State & Countdown

```
Player sees "Ready" button
│
├─ Player clicks Ready
│   └─ OnReadyClicked_() → RaiseToggleReadyButtonEvent(false)
│       └─ OnReadyClicked_ServerRpc(playerName)
│           ├─ MarkClientReady(senderClientId)   ← a SET of who, not a count
│           ├─ NotifyPlayerReady_ClientRpc(playerName)  → game feed: "Player Ready"
│           └─ EvaluateReadyGate(...)  [also runs on every client DISCONNECT]
│               └─ if readyClients.Count >= humanCount:
│                   └─ OnAllPlayersReady() → OnReadyClicked_ClientRpc()
│                       └─ StartCountdownTimer()
│
└─ Countdown ends
    └─ OnCountdownTimerEnded()  [Server only]
        └─ OnCountdownTimerEnded_ClientRpc()  [All clients]
            ├─ gameData.SetPlayersActive()
            └─ gameData.StartTurn()  — raises OnMiniGameTurnStarted
```

### 6. Gameplay Loop: Collision Mechanics & Turn Monitoring

```
gameData.OnMiniGameTurnStarted.Raise()
│
├─ TurnMonitorController.StartMonitors()
│   └─ NetworkJoustCollisionTurnMonitor.StartMonitor()
│       ├─ Subscribe ALL players' OnJoustCollisionChanged events
│       └─ UpdateUI()  — display collisions remaining
│
├─ Vessel-skimmer collision occurs (physics observes it PER MACHINE):
│   └─ VesselExplosionBySkimmerEffectSO.Execute()  [wherever locally observed]
│       ├─ Speed check: skimmer vessel must be faster than impacting vessel
│       ├─ Domain check: skimmer vessel and impacting vessel must be on
│       │   different domains — overtaking a teammate scores nothing
│       ├─ OWNER GATE: only the machine that owns the impactee (scoring)
│       │   vessel proceeds — everyone else observed a replica overlap
│       ├─ Anti-spam cooldown check (0.15s per impactee, owner-side)
│       └─ NetworkVesselImpactor.ReportJoust(impactorNetImpactor)
│           └─ ExecuteJoust_ServerRpc → ExecuteJoust_ClientRpc  [ALL machines]
│               └─ VesselImpactor.ExecuteJoustImpact(impactorVesselImpactor)
│                   └─ VesselExplosionBySkimmerEffectSO.ExecuteConfirmed()
│                       ├─ Create AOE explosion visual
│                       ├─ OnJoustCollision.Raise(impacteeVessel.PlayerName)
│                       │   └─ [Server only via StatsManager._allowRecord]
│                       │       RoundStats.JoustCollisions++  (scorer's stats)
│                       │       └─ OnJoustCollisionChanged event fires
│                       │           └─ NetworkJoustCollisionTurnMonitor.OnCollisionChanged
│                       │               └─ [Server] SyncCollision_ClientRpc(name, count)
│                       │                   └─ [Clients only] update local stats
│                       ├─ JoustScored / JoustReceived SFX (per-machine local user)
│                       └─ GameToastAPI.PostJoust(hitPlayer, hitDomain, hitterPlayer, hitterDomain)
│
└─ TurnMonitor.Update() — every frame
    └─ NetworkJoustCollisionTurnMonitor.CheckForEndOfTurn()  [server only]
        └─ return gameData.ScoringRule.IsObjectiveReached(gameData, out _)   // SumByDomain(Jousts) ≥ target
            └─ If true → OnTurnEnded() → gameData.InvokeGameTurnConditionsMet()
```
The end condition is **domain-aggregated**: the turn ends as soon as any active domain's summed JoustCollisions reaches the target. Teammates (humans + AI on the same Domain) hit the joust target together.

### 7. Winner Determination & Score Sync

Winner detection is **server-authoritative** via `OnTurnEndedCustom()`:

> **Source of truth:** the end condition, winning domain, per-player score, and ranked
> results are produced by `JoustScoringRuleSO` (`IsObjectiveReached` / `AssignScores` /
> `BuildResults`) via `gameData.ScoringRule`; the turn monitor + controller delegate to it.
> (The old `gameData.TryGetDomainReachingJoustTarget` / `SumJoustCollisionsByDomain` helpers
> were retired — use `ScoringMetrics.SumByDomain(gameData, Jousts, domain)`.)

```
TurnMonitor detects collision target reached → gameData.InvokeGameTurnConditionsMet()
│
├─ MultiplayerMiniGameControllerBase.HandleTurnEnd()  [server]
│   ├─ SyncTurnEnd_ClientRpc()  — notifies all clients
│   │   └─ [All clients] OnTurnEndedCustom()
│   │       └─ JoustController.OnTurnEndedCustom()  [server only]
│   │           ├─ Guard: if (_finalResultsSent) return
│   │           ├─ CalculateJoustScores_Server():
│   │           │   ├─ currentTime = Time.time - gameData.TurnStartTime
│   │           │   ├─ Winning DOMAIN = active domain with the highest ScoringMetrics.SumByDomain(gameData, Jousts, …)
│   │           │   ├─ Representative WinnerName = best individual contributor on winning domain
│   │           │   ├─ Every player on the winning domain: stats.Score = currentTime
│   │           │   └─ All other players: stats.Score = 99999f
│   │           ├─ gameData.SortRoundStats(UseGolfRules: true)  — ascending
│   │           ├─ gameData.CalculateDomainStats(UseGolfRules: true)
│   │           ├─ _finalResultsSent = true
│   │           └─ SyncJoustResults_Authoritative()
│   │               └─ SyncJoustResults_ClientRpc(names[], scores[], collisions[], domains[], winnerName)
│   │                   ├─ Update all RoundStats on all clients
│   │                   ├─ gameData.WinnerName = winnerName
│   │                   ├─ gameData.InvokeWinnerCalculated()
│   │                   └─ gameData.InvokeMiniGameEnd()
│   │
│   └─ ExecuteServerTurnEnd()
│       └─ TurnsTakenThisRound++ → ExecuteServerRoundEnd()
│           └─ HasEndGame=false → SetupNewRound()
│               └─ JoustController.SetupNewRound() override
│                   └─ if (_finalResultsSent) return  — suppresses Ready button
│
├─ JoustStatsReporter.ReportStats()  [each client, on OnMiniGameEnd]
│   └─ [Winner only] Reports time + joust count + vessel telemetry to UGS
```

**Scoring Rules (domain-aggregated):**

| Player | Score Formula | Example |
|---|---|---|
| Player on the winning **domain** (the domain whose summed JoustCollisions reached the target first) | Elapsed time in seconds | `32.5` |
| Player on a losing domain | `99999f` | `99999` |

Golf rules (`UseGolfRules = true`): Lower score = higher rank. Every teammate on the winning domain shares the same elapsed-time score (the joust scoreboard's tie-break — `JoustCollisions` descending — orders the finisher above the assist). All losers are tied at 99999.

### 8. End Game (Scoreboard)

There is no end-game cinematic. When the game ends, `EndGameSequencer` halts the vessels, plays the GameEnd SFX, and raises `OnShowGameEndScreen` — the signal the **`Scoreboard`** (and `LifeForm` ecology cleanup) already listen for. The `Scoreboard` is the sole end-game UI: a `"{DOMAIN} VICTORY"` banner plus one ranked `PlayerScoreCard` per player. Card order, primary score and the secondary line all come from `JoustScoringRuleSO` (`Results`) — the single scoring source. Winning-domain teammates share the finish time; losers show jousts remaining.

The old animated per-player `VICTORY`/`DEFEAT` reveal belonged to the removed cinematic. `JoustScoringRuleSO.BuildReveal` is retained but currently unconsumed.

### 9. Replay (Play Again)

Joust uses **full network scene reload** for replay (`UseSceneReloadForReplay = true`), matching SkimRace and Crystal Capture. Play Again is **host-only**: the Scoreboard hides the button for non-host clients (`ConfigureLobbyButtons`), and both `Scoreboard.OnPlayAgainButtonPressed` and `MultiplayerMiniGameControllerBase.RequestReplay` guard the call path. The host's replay forces every client to follow via the Netcode scene load.

```
Scoreboard.OnPlayAgainButtonPressed()  [host only]
└─ gameController.RequestReplay()  → JoustController (wired in scene)
    └─ ExecuteReplaySequence() → ExecuteSceneReloadReplay()
        ├─ gameData.IsReplayReload = true
        ├─ PrepareForSceneReload_ClientRpc()  — fade to black on all clients
        ├─ Clear NetVesselId on all spawned players
        ├─ Despawn AI players + all vessels (AI spawn with destroyWithScene=false,
        │   so they must be explicitly despawned or SpawnAIs() would duplicate them)
        ├─ gameData.ResetRuntimeData()  — clears rosters, winner, targets, counters
        └─ nm.SceneManager.LoadScene(gameData.SceneName)  — server-authoritative reload
            │
            ▼ fresh scene
            ├─ JoustController.OnNetworkSpawn()  — _finalResultsSent=false
            ├─ ServerPlayerVesselInitializerWithAI — re-spawns AI (RequestedAIBackfillCount
            │   survives ResetRuntimeData), rediscovers persistent human Players
            ├─ Player.PrepareForNewScene()  — RoundStats.Cleanup() zeroes
            │   JoustCollisions / Score for persistent human players
            ├─ InitializeAfterDelay() consumes IsReplayReload → fade from black on
            │   OnClientReady
            └─ Ready button → countdown → fresh game
```

The pause menu's Restart button routes through the same `RequestReplay()` path (`PauseMenu.OnClickReplayButton`, `gameController` wired in scene).

**Scene wiring requirement (this broke Play Again once):** the Joust scene removes the GameCanvas-SkimRace prefab's internal `Scoreboard` component and adds its own scene-level `Scoreboard` (with `gameController` → `JoustController`). The prefab's `PlayAgainButton.onClick` persistent call targets the *internal* prefab Scoreboard, so the scene **must override** `m_OnClick.m_PersistentCalls.m_Calls.Array.data[0].m_Target` on that Button to point at the scene-added Scoreboard. With the override left null (or pointing at the removed component), clicking Play Again silently does nothing. SkimRace avoids this by keeping the prefab's internal Scoreboard and overriding only its `gameController`.

**Button gating (host-only + anti-spam):** the Scoreboard's `playAgainButton` (PlayAgainButton GO) and `mainMenuButton` (HomeButton GO) fields are wired in all three domain-game scenes so `ConfigureLobbyButtons` can hide both from non-host clients — only the host navigates; clients follow via the Netcode scene load. Once the host commits a navigation (Play Again clicked, or the main-menu SOAP event `Event_OnClickToMainMenuButton` fires from `PauseMenu.OnClickMainMenu`), `Scoreboard.HideHostNavButtons()` hides both buttons so the transition can't be spam-clicked. The `onClickToMainMenu` field must reference the same event asset PauseMenu raises.

## Trail cap on low-end phones (MobileLow only)

On the `MobileLow` device tier (`Docs/PLATFORM_UNIFICATION.md` §3.6) `OnNetworkSpawn` adds a
`RaceTrailCap` (`RaceTrailCap.Attach(this, gameData, profile.JoustTrail)`): each vessel keeps
its share of a 4,000-prism race budget, clamped to 400–1,200, and past it the
oldest prism withers and returns to its pool. Every other tier — every PC, every iPhone that tiers
High — sets no budget and adds nothing. This is an owner-authorized exception to the no-trail-cap
law, recorded in `Docs/ECOSYSTEM.md` §0 with its fence; it is not a precedent. Trail prisms are
local per peer, so in a phone-vs-PC joust the phone's ribbons are shorter than the PC's. Joust is flown
in the Barren cell, where the intensity's structure and the rivals' ribbons are the mass to skim — the cap keeps them,
it only bounds their length.

## Collision Mechanics

The jousting collision system is triggered by `VesselExplosionBySkimmerEffectSO` (`_Scripts/Controller/ImpactEffects/EffectsSO/Vessel Skimmer Effects/`):

### Collision Chain

1. **Trigger**: A `VesselImpactor` (vessel A) physically collides with a `SkimmerImpactor` (skimmer belonging to vessel B). Physics observes this independently on every machine (replicated transforms), so `Execute` may fire on any subset of machines for one physical pass
2. **Speed check**: Vessel B (the skimmer's owner) must be **faster** than vessel A. If not, the collision is ignored
3. **Domain check**: Vessel B and vessel A must be on **different domains**. Overtaking a same-domain teammate scores no joust point and spawns no explosion — the teammate is buffed instead (see *Buff / Debuff on Overtake* below). If they share a domain, the collision is ignored
4. **Owner gate (networked)**: only the machine that **owns vessel B** (the scoring impactee — host for AI vessels, the client for its own vessel) may confirm the joust. Its own vessel + skimmer are at their true, non-interpolated positions locally, making it the most reliable observer of its own sweep; ownership also gives exactly-once semantics with no cross-machine dedupe
5. **Anti-spam**: A per-impactee cooldown dictionary (`_explosionCooldown = 0.15f`) on the confirming machine prevents rapid-fire collisions from the same vessel pair
6. **Report & broadcast**: `NetworkVesselImpactor.ReportJoust` → `ExecuteJoust_ServerRpc` → `ExecuteJoust_ClientRpc` → `VesselImpactor.ExecuteJoustImpact` → `ExecuteConfirmed` on **every** machine (offline contexts skip the RPC and run `ExecuteConfirmed` directly)
7. **Effect**: An AOE explosion is created at the collision point (all machines)
8. **Joust point**: `OnJoustCollision.Raise(vesselB.PlayerName)` — the **hit vessel** (whose skimmer was impacted) receives the joust point, not the vessel that did the impacting. The raise happens on all machines; only the server's raise records (`StatsManager._allowRecord`), and replication fans the count back out
9. **Game toast**: `GameToastAPI.PostJoust()` posts the Joust situation on every machine, and only for jousts that actually scored. The copy ("A(pts) jousted B(pts)", domain-colored names, live joust points) comes from `GameToastConfig_Joust.asset`, which also authors the idle hint shown after a minute without a joust

**Key insight**: The collision credit goes to the **impactee's vessel** (the one whose skimmer was hit by a faster opponent). This means the faster player — whose skimmer sweeps through the slower player's path — earns the point for the slower player. The design rewards getting jousted while moving fast.

### Buff / Debuff on Overtake

The Squirrel skimmer runs **two** effect SOs on every vessel-skimmer collision (both wired in `SquirrelSkimmerImpactorDataContainer.asset`):

| Effect SO | Role | Domain behavior |
|---|---|---|
| `VesselExplosionBySkimmerEffectSO` | Joust scoring + explosion VFX | Opponent overtake only — same-domain overtakes are skipped entirely |
| `VesselOvertakeBySkimmerEffectSO` | Elemental buff/debuff on the overtaken vessel | Opponent → temporary debuff; same-domain teammate → temporary buff |

The two effects compose: overtaking an **opponent** scores a joust point *and* debuffs them, while overtaking a **teammate** scores nothing but buffs them. Because scoring is opponent-only, a domain's joust count can never be inflated by teammates bumping into each other.

### Network Collision Sync

**Joust confirmation is owner-authoritative** (mirrors the crystal-impact round-trip in `NetworkVesselImpactor`): the impactee's owner validates the collision locally, then `ReportJoust` → `ExecuteJoust_ServerRpc` → `ExecuteJoust_ClientRpc` runs `ExecuteConfirmed` on every machine. The server's `OnJoustCollision` raise is the only one `StatsManager` records (`_allowRecord` is false on clients), so the joust point is always written on the server exactly once.

`NetworkJoustCollisionTurnMonitor` then handles count synchronization outward:

| Source | Path | Purpose |
|---|---|---|
| Server records collision | `SyncCollision_ClientRpc(name, count)` | Broadcast to all clients |
| Client stat echo | `ReportCollision_ServerRpc(name, count)` | Legacy safety net: server accepts only counts **higher** than its current value |

**Server validation**: `ReportCollision_ServerRpc` only accepts reports where the count is **higher** than the server's current value, preventing stale or duplicate updates. (With owner-authoritative confirmation, clients no longer originate counts — this path now only sees rejected echoes of the server's own sync.)

**Anti-recursion guard**: When the server receives `OnCollisionChanged`, it broadcasts via `SyncCollision_ClientRpc` but does **not** re-assign `JoustCollisions` on itself (which would trigger the setter → fire `OnCollisionChanged` again → infinite recursion). The `SyncCollision_ClientRpc` includes `if (IsServer) return` to prevent the host from double-processing.

## HUD & UI Components

| Component | Class | Purpose |
|---|---|---|
| In-game HUD | `JoustHUD` (extends `MultiplayerHUD`) | Per-player joust collision count cards; subscribes to `OnJoustCollisionChanged` |
| Scoreboard | `JoustScoreboard` (extends `Scoreboard`) | End-game ranking; winner shows time `MM:SS:ms`, losers show `"N Joust(s) Left"`; sorts ascending (golf rules) |
| End Game | `EndGameSequencer` (shared) | Halts vessels, plays GameEnd SFX, raises `OnShowGameEndScreen` → the `Scoreboard` shows results. No cinematic. |
| Stats Reporter | `JoustStatsReporter` | Reports winner's time + joust count + vessel telemetry to UGS (winner only) |

## Shared State & NetworkVariables

| Variable | Owner | Type | Purpose |
|---|---|---|---|
| `RoundStats.n_JoustCollisions` | Server | `NetworkVariable<int>` (per player) | Joust collision count; replicated to all clients via `OnValueChanged` |
| `gameData.WinnerName` | Server (via `SyncJoustResults_ClientRpc`) | `string` (non-serialized field) | Authoritative winner identity; non-empty signals "results ready" |

Note: `JoustController` declares **no NetworkVariables**. `NetworkJoustCollisionTurnMonitor` also uses no NetworkVariables — it syncs collisions purely via `ReportCollision_ServerRpc` / `SyncCollision_ClientRpc`.

## Stats & Telemetry

**UGS Stats Reporting** (winner only, via `JoustStatsReporter`):

```csharp
ugsStatsManager.ReportJoustStats(
    gameMode,
    gameData.SelectedIntensity.Value,
    localStats.JoustCollisions,
    raceTime  // elapsed time in seconds
);
```

Also reports vessel telemetry via `ugsStatsManager.ReportVesselTelemetry()`.

## Key Files Reference

| Role | File | Location |
|---|---|---|
| Game controller | `JoustController.cs` | `_Scripts/Controller/Arcade/` |
| Base domain games controller | `MultiplayerDomainGamesController.cs` | `_Scripts/Controller/Arcade/` |
| Base multiplayer mini-game | `MultiplayerMiniGameControllerBase.cs` | `_Scripts/Controller/Arcade/` |
| Base mini-game controller | `MiniGameControllerBase.cs` | `_Scripts/Controller/Arcade/` |
| Joust turn monitor (network) | `NetworkJoustCollisionTurnMonitor.cs` | `_Scripts/Controller/Arcade/TurnMonitors/` |
| Collision effect SO | `VesselExplosionBySkimmerEffectSO.cs` | `_Scripts/Controller/ImpactEffects/EffectsSO/Vessel Skimmer Effects/` |
| Joust confirm RPC carrier | `NetworkVesselImpactor.cs` | `_Scripts/Controller/ImpactEffects/Impactors/` |
| Confirmed-joust dispatch | `VesselImpactor.cs` | `_Scripts/Controller/ImpactEffects/Impactors/` |
| End-game sequencer | `EndGameSequencer.cs` (shared) | `_Scripts/Utility/DataContainers/` |
| In-game HUD | `JoustHUD.cs` | `_Scripts/UI/` |
| Scoreboard | `JoustScoreboard.cs` | `_Scripts/UI/` |
| Stats reporter | `JoustStatsReporter.cs` | `_Scripts/Controller/Arcade/` |
| Arcade game config modal | `ArcadeGameConfigureModal.cs` | `_Scripts/UI/Modals/` |
| Game SO definition | `SO_ArcadeGame.cs` | `_Scripts/ScriptableObjects/` |
| Scene loader | `SceneLoader.cs` | `_Scripts/System/` |
| GameMode enum | `GameModes.cs` | `_Scripts/Data/Enums/` |
| AI vessel spawner | `ServerPlayerVesselInitializerWithAI.cs` | `_Scripts/Controller/Multiplayer/` |
| AI pilot (opponent seek) | `AIPilot.cs` | `_Scripts/Controller/AI/` |
| End-game scoreboard (shared) | `Scoreboard.cs` | `_Scripts/UI/` |
| Game toast API | `GameToastAPI.cs` | `_Scripts/UI/GameToastSystem/` |
| Game scene | `MinigameJoust_Gameplay.unity` | `_Scenes/Multiplayer Scenes/` |

## SO Asset References

| Asset | Type | Key Values |
|---|---|---|
| Joust game config | `SO_ArcadeGame` | `Mode=Joust(34)`, `IsMultiplayer=true`, `MinPlayers=2`, `MaxPlayers=4`, `MinDomainsAllowed=2`, `MinIntensity=1`, `MaxIntensity=4` |
| Arcade config runtime | `ArcadeGameConfigSO` | `Intensity`, `PlayerCount`, `SelectedShip` (runtime state) |

## Design Notes

1. **Collision attribution is counter-intuitive**: The joust point goes to the vessel whose skimmer was hit (the `impactee`), not the vessel that physically collided. The speed check (`impacteeVessel.Speed > impactorVessel.Speed`) ensures only the faster vessel's skimmer-collisions count — essentially rewarding the faster player for "jousting" past a slower opponent.

2. **HasEndGame=false + SetupNewRound suppression**: Joust handles end-game through `OnTurnEndedCustom()` → `SyncJoustResults_ClientRpc()`, which calls `InvokeWinnerCalculated()` + `InvokeMiniGameEnd()`. Setting `HasEndGame=false` prevents the base controller's `SyncGameEnd_ClientRpc` from duplicating these calls. `SetupNewRound()` is overridden to return when `_finalResultsSent=true`.

3. **Scene reload for replay (commit 21d538d3)**: Joust matches SkimRace and Crystal Capture with `UseSceneReloadForReplay=true` — Play Again performs a full network scene reload so all per-round state, environment, and AI re-initialize fresh via `OnNetworkSpawn`. The old in-place `OnResetForReplayCustom()` was removed; `_finalResultsSent` / `_winningDomain` reset in `OnNetworkSpawn`, and persistent human players' `JoustCollisions`/`Score` are zeroed by `Player.PrepareForNewScene()` → `RoundStats.Cleanup()`. See §9 for the scene-wiring requirement on the Play Again button.

4. **Infinite recursion fix (commit 3fb2e05)**: The `OnCollisionChanged` handler in `NetworkJoustCollisionTurnMonitor` originally re-assigned `JoustCollisions` on the server side, which triggered the setter → fired `OnCollisionChanged` → infinite recursion. The fix: (1) server path in `OnCollisionChanged` only broadcasts via `SyncCollision_ClientRpc` without re-assigning, (2) `SyncCollision_ClientRpc` includes `if (IsServer) return` to prevent the host from self-updating.

5. **EndGame never triggering fix (commit 6d08fa9)**: Two bugs prevented the end game from working: (1) both the Joust-specific path and the base class path were calling `InvokeMiniGameEnd()` — fixed by adding `HasEndGame=false`, and (2) the `JoustCollisions` setter was gated on `!IsSpawned` (always false in multiplayer), so `OnJoustCollisionChanged` never fired — fixed by making the event always fire.

6. **Anti-spam cooldown**: `VesselExplosionBySkimmerEffectSO` uses a per-impactee cooldown dictionary with `_explosionCooldown = 0.15f` to prevent rapid-fire collisions from the same vessel pair. The dictionary is static (shared across all instances of the SO) and is only consulted on the machine that confirms the joust (the impactee's owner, or the sole machine offline) — the broadcast path needs no cooldown because a single authority already guarantees one confirmation per pass.

7. **Losers all tied**: All non-winners receive a score of `99999f`, so they are all ranked equally. There is no distinction between 2nd and 3rd place in Joust — only the winner matters.

8. **Minimum 2 players AND 2 domains** (commit `22900f8b`): Joust is opponent-based, so a single team makes it unplayable. Two SO fields enforce this on the configure modal:
   - `MinPlayersAllowed=2` — Joust cannot be played solo without at least one AI opponent. The effective minimum player count in the UI stepper is `max(game.MinPlayersAllowed, currentPartyHumanCount)`.
   - `MinDomainsAllowed=2` — added to `SO_ArcadeGame` (default 1, `[Range(1,3)]`) and set to 2 on the Joust asset. `ArcadeGameConfigureModal.MinDomainsForGame` reads it and floors the domain count everywhere it previously floored at the global `MinDomains` const (stepper init, the PC-change re-clamp, the DC-change clamp, and the client-sync `CommitConfiguration` path).

   The bug this fixed: `DefaultDomainCount` was 1 *and* the default was computed in `Configure()` before `PlayerCount` was set (`ResetState()` leaves PC at 0), so Joust opened with one domain — every player on the same team — and the AI had no opponent to chase, so it idled/flew off. The fix also computes the default domain count **after** player count is initialized, and makes `ComputeMaxDomainCount()` fall back to the hard max when PC is unset and never drop below `MinDomainsForGame`.

9. **Comeback runs on jousts, not Score**: `ElementalComebackSystem` is a REQUIRED component of every party game, so Joust has it — auto-created by `MultiplayerMiniGameControllerBase.OnNetworkSpawn` (only SkimRace authors one in-scene). It reads the rule's `DomainValue` (`Jousts`) (the per-domain sum of `JoustCollisions`), **not** `Score`: `JoustScoringRuleSO.AssignScores` writes `Score` only at game end — winner a finish time, losers `GolfScoreSentinels.JoustLoserScore` — so a Score-sourced deficit would read a flat zero for the whole match. The trailing DOMAIN's pilots gain all four elements equally at `ComebackRatePerScoreDeficit` levels per joust of team deficit (`ArcadeGameJoust.asset` inherits the default `1.0`), capped at level 10 by `ResourceSystem.SustainedCeiling`.

   **This was dead until the comeback wiring fix.** `EnsureExists` assigned `gameData` one line after `AddComponent`, but Unity runs `OnEnable` *synchronously inside* `AddComponent` — so the system logged `GameDataSO is not assigned!`, returned before subscribing to the turn/game events, and never activated. Every auto-created instance was affected, i.e. every mode except SkimRace. This doc previously read "No comeback system: Joust has no handicap or catch-up mechanics", which described the bug rather than the design. Set the asset's rate to `0` if Joust should genuinely opt out.

10. **Scoreboard requires inspector wiring**: The scene-added `Scoreboard` (per-mode scoreboard/cinematic subclasses were deleted in the scoring refactor, and the end-game cinematic itself was removed in favour of `EndGameSequencer` + the base `Scoreboard` — see `Docs/ScoringSystem/CHANGELOG.md`) must have `gameController` wired to the scene's `JoustController`, and the prefab `PlayAgainButton.onClick` must be re-targeted at that scene-added Scoreboard (see §9). `PauseMenu`'s `gameController` / `replayButton` overrides must also point at the Joust controller for the pause-menu Restart path.

11. **Opponent-only scoring**: `VesselExplosionBySkimmerEffectSO` checks `impacteeVessel.Domain != impactorVessel.Domain` before scoring. Without this check, two teammates bumping skimmers each scored joust points, inflating the domain sum to the (low) `collisionsNeeded` target almost instantly — the game ended within a few collisions, before the in-game HUD was visibly in play. Overtake buffs/debuffs are unaffected: `VesselOvertakeBySkimmerEffectSO` still buffs teammates and debuffs opponents regardless. AI pilots already chase opponents only (`AIPilot.SelectClosestOpponent` skips `player.Domain == myDomain`), which complements this rule.

12. **AI keeps jousting when it loses its target** (commit `975271aa`): the player-seek AI (`AIPilot` with `seekPlayers=true`, used for Joust) used to fly off in a straight line whenever its opponent set went empty (e.g. a 1v1 opponent mid-respawn). `UpdatePlayerTarget` only wrote `_targetPosition` when it found a live different-domain opponent; with no fallback the target held its stale/zero value and the vessel coasted along its forward axis. Three changes fix it:
    - The targeting coroutine was split — `UpdatePlayerTarget` now only RE-SELECTS *which* opponent to chase (via `SelectClosestOpponent`), storing the chosen `Transform` in `_targetVesselTransform`; `Update()` reads that opponent's **live** position every frame, so the AI never chases a 0.5s-stale point.
    - `SelectClosestOpponent` falls back to the **cell centre** when no opponent qualifies (mirroring the crystal-seek fallback in `UpdateCellContent`), instead of holding a stale/zero target. While no opponent is locked it re-scans on the faster `playerReacquireInterval` (0.1s) rather than the locked-on `playerSeekUpdateInterval` (0.5s), so a respawning 1v1 target is re-acquired promptly.
    - The div-by-zero early-return (target coincident with the vessel) now zeroes the turn inputs before returning, so the AI flies a clean straight pass-through instead of latching the previous frame's turn input and veering.

13. **Scoreboard stays on-base across re-shows** (commit `660e4d91`): the shared `Scoreboard.PlayEntranceAnimation` slid the panel in by mutating its own `anchoredPosition` (reading the current pos as the rest target, shoving it down by `offset`, tweening back via `DOAnchorPos`) and never restored it on `HideScoreboard()`. On Joust's stretch-anchored panel a re-entrant/interrupted show captured the already-displaced position as the new rest target, so the board drifted off-base in modes that re-show it (Joust / Crystal Capture). SkimRace was immune (`HasEndGame=false` → shown once then a full scene reload). The slide is now disabled: `ShowScoreboard` calls `ShowScoreboardImmediate()` (authored position, forces full CanvasGroup alpha + unit banner scale). Re-enable the slide once the rest position is captured at `Awake` and restored on hide.

14. **Owner-authoritative joust confirmation** (`Docs/ScoringSystem/BUGS.md` B16): joust physics is observed independently per machine on interpolation-delayed replicas, while `StatsManager` records only on the server — so a joust that only the jouster's own machine observed used to show a toast + explosion locally yet never score anywhere (the turn monitor's "client reports up" branch was unreachable: nothing ever wrote `JoustCollisions` on a client except the server's own sync). Now only the impactee's **owner** confirms a validated joust and it is broadcast through `NetworkVesselImpactor.ReportJoust → ExecuteJoust_ServerRpc → ExecuteJoust_ClientRpc`, with all feedback (explosion, SFX, toast, scoring raise) running in `ExecuteConfirmed` on every machine. A toast therefore appears **iff** the joust was recorded. The owner is the best observer of its own skimmer sweep (true local positions); AI vessels are host-owned so solo play confirms on the host exactly as before. `VesselOvertakeBySkimmerEffectSO` (buff/debuff) still runs per-machine local detection — transient feel only, no score impact.

## The intensity ladder (found in the assets, 2026-12-01)

Joust has a ladder; this doc did not describe it. It is two things added together.

**The scene's structure.** `MinigameJoust_Gameplay.unity` holds a `SegmentSpawner` ("Spawners", radius 250,
`InitializeOnStart`) whose `spawnableByIntensity` list picks one standing structure at the cell's centre by
`gameData.SelectedIntensity`. The cell itself is the Barren cell at every intensity (no flora, no authored fauna), so
this structure and the pilots' own trails are all the mass there is to skim for boost.

**The standard element ladder** (`ElementLadder`, Garrett 2026-11-16), which the platform applies to Joust with no
authoring: the rule's metric is `Jousts`, so the game's element is Charge, the card authors no `StartingElements`, and
Joust is not an arena card.

| | Structure to skim | Charge at the start | Least joust speed | Platform adds |
|---|---|---|---|---|
| I1 | `SpawnableTorusKnot` | at rest | 90 u/s | |
| I2 | `SpawnableHopf` | level 5 | 67.5 u/s | |
| I3 | `SpawnableSchwarzP` | level 5 | 67.5 u/s | each team's own Charge crystals, scattered between the nucleus and the membrane |
| I4 | `SpawnableGyroid` | level 5 | 67.5 u/s | the same crystals, and Charge fauna in the cell's colour |

The least joust speed is `SquirrelJoustSpeed.asset` (`JoustSpeedConfigSO`: 90 u/s at Charge 0 down to 45 u/s at Charge
10). The Squirrel cruises at 60 u/s, so at I1 a joust always needs skim boost first, and from I2 a little less. Charge 5
also opens Shepherd (jousting your own domain's creature nourishes it), which matters from I4, where there are creatures.

Not checked in the editor: how dense each structure is at radius 250, and whether the order (torus knot, Hopf, Schwarz P,
gyroid) reads as easier to harder for a person. Nothing in the ladder was changed on 2026-12-01.

## The AI seat (2026-12-01)

**What flies an AI seat.** The stock `AIPilot` in player-seek mode (`ServerPlayerVesselInitializerWithAI.
ConfigureAIPilotForMode` sets `shouldSeekPlayers` for Joust): it chases the nearest opposing pilot's live position and
falls back to the cell's centre when it has none (Design Note 12). Its skill is `intensity x 0.25`, and the lobby's AI
difficulty gives Easy to Hard a belief with mistakes. Nothing is trained (loop Charge step 3 is still to do).

**The gap that was there.** A joust needs the jouster to be faster than the rival AND at least the least joust speed
above. The Squirrel's only speed is skim boost, the stock pilot never flies near mass on purpose, and the hull's own AI
boost (`SquirrelAIBoostPolicy`: lay the Boost Ring on a straight and fly its bore) listed Joust in `disabledInModes`.
That list was written on 2026-10-06, before the least joust speed existed. So an AI seat cruised at 60 u/s and could not
land a joust on any rung unless it brushed mass by accident.

**The fix (hand-set, nothing trained).** Joust is off the base policy's `disabledInModes`, and Joust flies its own
variant, `Assets/Resources/AIBoostPolicies/SquirrelAIBoostPolicy_Joust.asset` (`AIBoostPolicySO.ForMode`): the base
gates, with `clearanceBeyondRing` 60 -> 20, because the objective is a rival and the joust is the pass right after the
ring. An AI chasing a rival on a straight now lays a ring, flies its bore (8 danger prisms skimmed, the same launch pad
a person uses) and arrives boosted. Every other mode's Squirrel AI is unchanged. No vessel file changed.

**Not verified.** No Joust has been run with it. One ring's boost is expected to clear 90 u/s but was not measured; the
editor check is in `Docs/UNITY_VERIFICATION_CHECKLIST.md`. If I1 still starves the AI of jousts, the lever is this
variant's `ringBelowBoost` and `ringAlignDegrees`, never the joust speed (a vessel number).

## Seats (2026-12-01)

The card said 2-12. The code never seats 12: `SO_ArcadeGame.MaxSeats` caps every card at three a team (9 with three
teams), and this scene has four fixed start points (`arrangeSpawnPointsAroundCell: 0`), so a fifth pilot is dealt a
start point another pilot already stands on (`GameDataSO.GetRandomSpawnPose` refills its pool). The card now says 2-4,
which is what the scene holds. Seating 9 needs the cell-ring start the 86 nine-seat cards use, a scene change to make
and check in the editor.

## The numbers, and what to measure in a flight (2026-12-01)

Read from the assets. **Nothing here is a measurement of play.**

| Quantity | Value | From |
|---|---:|---|
| Jousts a team needs | 2 | `EndConditionOverrides.asset` `joustCount` |
| Least joust speed | 90 u/s at Charge 0, 67.5 at Charge 5, 45 at Charge 10 | `SquirrelJoustSpeed.asset` |
| Cruise | 60 u/s | the joust speed config's own note |
| Boost needed to joust at I1 | 1.5 times cruise | 90 / 60 |
| Boost needed from I2 | 1.125 times cruise | 67.5 / 60 |
| A Boost Ring | 8 danger prisms at radius 8, laid 100 u ahead, every 20 s | `SquirrelTubeAction.asset` |
| The AI lays one when | boost under 3, nose and course within 2.5 degrees of the rival, the rival at least 120 u off | `SquirrelAIBoostPolicy_Joust.asset` (100 + `clearanceBeyondRing` 20) |
| Comeback | 1 element level for each joust behind | the card's default rate, 1.0 |

Guesses, least trusted first: that one ring's 8 skims lift an AI past 90 u/s (the skim energy per contact was not read
off the hull); that a chasing AI is ever within 2.5 degrees for long enough to lay one; that 2 jousts is a match and
not a coin toss (the comeback gives the trailing team one level for the single joust it can be behind).

**In a flight.** Turn on the ArcadeMatch log channel (FrogletTools > Toolbox > Logging): at the end the controller
logs `[JoustController] Calculating scores. Winner=... Time=... Players=[name(domain):Nj, ...]`. Copy it here under a
dated heading, with the intensity and who was an AI.

| Question | Read | The number that says it works |
|---|---|---|
| Can an AI joust at all? | an AI's `Nj` in the line | above 0 in most matches, at I1 |
| Does the ring do it? | by eye: an AI lays a ring on a chase, flies it, then jousts | at least one ring a match per AI |
| Is 2 jousts a match? | `Time` | 45 to 120 s; under 20 s says the target is too low |
| Does the ladder climb? | `Time` and the human's `Nj` across I1 to I4 against the same AI level | I1 is the slowest to win (it needs the most boost) |
| Does I4's fauna matter? | by eye: Shepherd nourishing your creatures, creatures in the way | someone uses it |

## The kit slot, and the joust against the silence rule (2026-12-01)

**Slot: Charge** (Yash's core game rule of 2026-12-02 in `Docs/ArcadeRestructure/PLAN.md`: every vessel's kit is one
Time, one Charge and one Mass-Space game, Party games later). Joust teaches the Squirrel's Charge ability, Crystal Joust: a joust needs speed, and Charge lowers the speed it
needs. It teaches that today: the only score is a joust, and at I1 a joust needs 1.5 times cruise.

**The Charge idea in Yash's account of 2026-12-01** (not confirmed by Garrett; `PLAN.md` lists Charge as still open):
a Charge hit takes away the victim's Charge and Space abilities for a moment. For the Squirrel, a pilot jousted or hit
by another vessel's Charge or Space ability loses its stealing (Space) and keeps skimming (Time).

**Checked against the code: Joust already does this, through the platform. Nothing in the mode was changed.**

| The idea | What the code does | Where |
|---|---|---|
| a joust takes the loser's abilities for a moment | a joust is a Strike, 8 points, admitted by `CombatHitDrain.TryAdmit`, which silences the loser for 8 / 10 x 4 x 1 = **3.2 s**; a second joust adds 3.2 s; the ceiling is 8 s | `VesselCombatHitBySkimmerEffectSO`, `VesselSilence.OnHitAdmitted`, `VesselSilenceConfig.asset` (`secondsPerPetal` 1, `maxSeconds` 8, contact is a silencing source) |
| loses its Charge ability | a silenced Squirrel's overtake scores no joust point and takes no petals; it cannot joust a creature's crystal | `VesselExplosionBySkimmerEffectSO.Execute` (the `IsSilenced` return), `CombatHitDrain.TryAdmit`, `LifeForm.Jousted`, `Fauna.Predated` |
| loses its stealing (Space) | every prism that is not its own colour deflects its steal, a rival's and a neutral one alike | `Prism.Steal` asks `DeflectsSilenced` first |
| keeps skimming (Time) | the skim boost is a separate effect with no silence gate, so every prism it passes still pays boost | `SkimmerBoostPrismEffectSO` |
| (not in the idea) the Boost Ring | still laid, but its prisms come out plain, not danger, so at Time 5 it does not pay Live Wire's 10x | `Prism.Initialize`, `suppressDangerProduction` 1 |

So in a Joust match the loser of a joust cannot joust back for 3.2 s and can still fly, skim and build boost. At
90 u/s that is 288 u of flight; a second joust inside the window makes it 6.4 s.

**The ladder by the standard rule** (`Docs/ElementalLoop/PLAYBOOK.md` step 2; the card authors no starting row, so the
platform applies it): I1 every hull at rest (joust at 90 u/s); I2 every hull starts at Charge 5 (joust at 67.5 u/s, and
Shepherd is live); I3 adds team Charge crystals, 4 a team, regrowing in 12 s; I4 adds Charge fauna in the cell's
colour. No omni crystal is laid by the mode at any rung; an omni crystal grants no element level today
(`Docs/ELEMENTAL_ECONOMY.md`).

**What to measure in a flight, for silence.** By eye and from the match line: after you are jousted, your own overtake
inside about 3 s must score nothing (the screen's danger vignette is on for the same time). If the loser regularly
jousts back the moment the vignette clears, 3.2 s is too short to get away at I2 and up, where a joust needs only
67.5 u/s. That is a fleet number (`VesselSilenceConfig.asset`), not the mode's.

**What the AI must learn here (loop step 3, not done):** to arrive faster than the rival (skim the structure, lay the
ring on a straight), to stay out of reach while silenced, and from I2 to stop when a joust would land on a rival who is
already faster.
