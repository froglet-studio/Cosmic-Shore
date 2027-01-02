#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Reflection;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The arcade launch, stood up with no scene: a Netcode host, one Player per human, the real
    /// <see cref="ArcadeConfigSyncManager"/>, the real <see cref="ArcadeGameConfigureModal"/> and the three shipped launch
    /// panel prefabs (arcade, arena, Maelstrom), on the shipped GameData and ArcadeGameConfig assets. A test presses
    /// what a player presses (the widgets' own handlers) and reads each stage of the launch as
    /// <see cref="ArcadeLaunchTerms"/>.
    ///
    /// <para>It needs an engine in Play mode (the modal's party, its Players and the ready-up are Netcode), so it runs
    /// on the no-Unity runner (<c>Tools/Build/prisma_edit_mode_tests/run.sh</c>, whose engine always behaves like
    /// Play mode) and not in the Editor's edit mode: <see cref="Supported"/>.</para>
    /// </summary>
    internal sealed class ArcadeLaunchRig : IDisposable
    {
        const string GameDataPath = "Assets/_SO_Assets/Game Data/Runtime GameData.asset";
        const string ConfigPath = "Assets/_SO_Assets/Arcade Game Config/ArcadeGameConfig.asset";
        const string HullsPath = "Assets/_SO_Assets/Vessel Prefab Container.asset";
        const string ChipPath = "Assets/_Prefabs/UI Elements/Main Menu Screens/Configure/ConfigureSeatChip.prefab";
        public const string ArcadeListPath = "Assets/_SO_Assets/Games/GameLists/ArcadeGames.asset";
        public const string ArenaListPath = "Assets/_SO_Assets/Games/GameLists/ArenaGames.asset";

        // The panels the menu scene wires, most specific first (the arcade panel takes every card the others do not).
        static readonly string[] PanelPaths =
        {
            "Assets/_Prefabs/UI Elements/Main Menu Screens/Configure/ConfigureArenaView.prefab",
            "Assets/_Prefabs/UI Elements/Main Menu Screens/Configure/ConfigureMaelstromView.prefab",
            "Assets/_Prefabs/UI Elements/Main Menu Screens/Configure/ConfigureView.prefab",
        };

        /// <summary>The menu's own seed of the shared fields (MainMenuController: menuVesselClass, menuIntensity).</summary>
        public const VesselClassType MenuVesselClass = VesselClassType.Squirrel;
        public const int MenuIntensity = 1;

        const BindingFlags Members = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;

        public static bool Supported => Application.isPlaying;

        public GameDataSO GameData { get; }
        public ArcadeGameConfigSO Config { get; }
        public ArcadeGameConfigureModal Modal { get; }
        public ArcadeConfigSyncManager Sync { get; private set; }
        public SO_GameList ArcadeGames { get; }
        public SO_GameList ArenaGames { get; }
        public List<Player> Humans { get; } = new();

        /// <summary>Error and exception logs since <see cref="TakeErrors"/> was last called.</summary>
        readonly List<string> _errors = new();
        readonly List<Object> _owned = new();
        readonly VesselPrefabContainer _hulls;
        readonly NetworkManager _network;
        // The engine's connected-client list, written as its transport would (the rig runs no transport).
        readonly IList<ulong> _clientIds;
        readonly List<LaunchPreference> _savedPreferences;

        public ArcadeLaunchRig()
        {
            GameData = Load<GameDataSO>(GameDataPath);
            Config = Load<ArcadeGameConfigSO>(ConfigPath);
            _hulls = Load<VesselPrefabContainer>(HullsPath);
            ArcadeGames = Load<SO_GameList>(ArcadeListPath);
            ArenaGames = Load<SO_GameList>(ArenaListPath);

            // No saved loadouts and no remembered launches: every card opens as on a fresh install. The remembered
            // launches are put back when the rig goes (in the Editor they are the developer's own).
            StaticField(typeof(LoadoutSystem), "gameLoadouts").SetValue(null, new List<ArcadeGameLoadout>());
            LaunchPreferenceStore.TryGet(GameModes.Random, out _);   // loads the store
            var records = StaticField(typeof(LaunchPreferenceStore), "_records");
            _savedPreferences = (List<LaunchPreference>)records.GetValue(null);
            records.SetValue(null, new List<LaunchPreference>());

            Application.logMessageReceived += OnLog;
            GameData.ResetAllData();

            _network = Own(new GameObject("NetworkManager")).AddComponent<NetworkManager>();
            _network.SetSingleton();
            _clientIds = (IList<ulong>)_network.ConnectedClientsIds;
            if (_network.IsListening) _network.Shutdown();
            _network.StartHost();

            AddHuman();
            GameData.ClaimLocalPlayer(Humans[0]);

            var audio = Own(new GameObject("AudioSystem")).AddComponent<AudioSystem>();
            Set(audio, "warnOnUnwiredCategory", false);

            var modalObject = Own(new GameObject("ArcadeGameConfigureModal"));
            modalObject.SetActive(false);
            Modal = modalObject.AddComponent<ArcadeGameConfigureModal>();
            Set(Modal, "config", Config);
            Set(Modal, "gameData", GameData);
            Set(Modal, "audioSystem", audio);
            Set(Modal, "chipPrefab", Load<GameObject>(ChipPath).GetComponent<DomainAvatarChip>());
            var panels = new List<ArcadeLaunchPanel>();
            foreach (var path in PanelPaths)
            {
                var panel = Object.Instantiate(Load<GameObject>(path), modalObject.transform)
                    .GetComponentInChildren<ArcadeLaunchPanel>(true);
                if (!panel) throw new InvalidOperationException($"{path} carries no ArcadeLaunchPanel");
                panels.Add(panel);
            }
            Set(Modal, "launchPanels", panels);
            ReturnToMenu();
        }

        public void Dispose()
        {
            Application.logMessageReceived -= OnLog;
            if (Progression) DeveloperUnlockGate.AllUnlocked = _developerUnlock;
            if (_network && _network.IsListening) _network.Shutdown();
            foreach (var o in _owned) if (o) Object.Destroy(o);
            GameData.ResetAllData();
            Config.ResetState();
            StaticField(typeof(LaunchPreferenceStore), "_records").SetValue(null, _savedPreferences);
        }

        // ── The party ───────────────────────────────────────────────────────

        /// <summary>Make the party <paramref name="count"/> humans: the host, and guests on client ids 1, 2, ...</summary>
        public void SetHumanCount(int count)
        {
            count = Math.Max(1, count);
            while (Humans.Count < count) AddHuman();
            while (Humans.Count > count)
            {
                var guest = Humans[Humans.Count - 1];
                Humans.RemoveAt(Humans.Count - 1);
                ulong clientId = guest.OwnerClientId;
                _clientIds.Remove(clientId);
                guest.NetworkObject.Despawn(true);
                RaiseOnNetwork("OnClientDisconnectCallback", clientId);
            }
            Frame();
        }

        // What Netcode raises when a client arrives or leaves (the sync manager re-states the lobby's head-count on
        // both); the engine raises them only from its own transport, which this rig does not run.
        void RaiseOnNetwork(string callback, ulong clientId) =>
            (Field(_network, callback).GetValue(_network) as Action<ulong>)?.Invoke(clientId);

        void AddHuman()
        {
            ulong clientId = (ulong)Humans.Count;
            var go = Own(new GameObject("Player " + clientId));
            go.SetActive(false);
            var network = go.AddComponent<NetworkObject>();
            var player = go.AddComponent<Player>();
            Set(player, "gameData", GameData);
            go.SetActive(true);
            if (!_clientIds.Contains(clientId)) _clientIds.Add(clientId);
            network.SpawnAsPlayerObject(clientId);
            player.NetName.Value = clientId == 0 ? "Host" : "Guest " + clientId;
            player.NetDefaultVesselType.Value = MenuVesselClass;
            Humans.Add(player);
            if (clientId != 0) RaiseOnNetwork("OnClientConnectedCallback", clientId);
        }

        /// <summary>
        /// The state the menu scene leaves when it loads (first boot, or back from a match): the scene load's runtime
        /// reset, the menu's own seed of the shared fields (<c>MainMenuController.ConfigureMenuGameData</c>) and every
        /// pilot back on the menu domain with the last launch's held domains cleared
        /// (<c>MenuServerPlayerVesselInitializer</c>).
        /// </summary>
        public void ReturnToMenu()
        {
            LoadMenuSceneObjects();
            GameData.ResetRuntimeData();
            GameData.selectedVesselClass.Value = MenuVesselClass;
            GameData.SelectedIntensity.Value = MenuIntensity;
            GameData.PublishStartingElements(null);
            GameData.IsArenaMatch = false;
            GameData.OpponentAIVesselClass = VesselClassType.Random;
            Humans[0].NetDefaultVesselType.Value = MenuVesselClass;
            GameData.LaunchDomains.Clear();
            RestorePlayers();
            foreach (var human in Humans)
                if (human.NetDomain.Value != Domains.Jade) human.NetDomain.Value = Domains.Jade;
            Frame();   // the new scene's objects have had their Start before anybody opens a card
        }

        /// <summary>Forget every remembered launch, so a setup starts from what a fresh install shows.</summary>
        public void ForgetLaunches() =>
            ((List<LaunchPreference>)StaticField(typeof(LaunchPreferenceStore), "_records").GetValue(null)).Clear();

        /// <summary>
        /// The menu scene's own objects are new on every load: a fresh sync manager (no lobby open, nobody ready)
        /// and a modal that subscribes to it as it wakes.
        /// </summary>
        void LoadMenuSceneObjects()
        {
            Modal.gameObject.SetActive(false);
            if (Sync)
            {
                if (Sync.IsSpawned) Sync.NetworkObject.Despawn(false);
                Object.Destroy(Sync.gameObject);
            }

            var syncObject = Own(new GameObject("ArcadeConfigSyncManager"));
            syncObject.SetActive(false);
            var syncNetwork = syncObject.AddComponent<NetworkObject>();
            Sync = syncObject.AddComponent<ArcadeConfigSyncManager>();
            Set(Sync, "gameData", GameData);
            Set(Sync, "gameList", ArcadeGames);
            syncObject.SetActive(true);
            syncNetwork.Spawn();

            Set(Modal, "arcadeConfigSyncManager", Sync);
            Modal.gameObject.SetActive(true);
        }

        /// <summary>
        /// The menu writes the shared fields on its own schedule, also while a card is open: its seed
        /// (<c>MainMenuController.ConfigureMenuGameData</c>: intensity, hull, the host's own hull, the arena flags)
        /// and the seat count the reset paths write (1). Nothing of it may reach the launch: Start writes what the
        /// panel shows.
        /// </summary>
        public void MenuSeedsWhileCardOpen()
        {
            GameData.selectedVesselClass.Value = MenuVesselClass;
            GameData.SelectedIntensity.Value = MenuIntensity;
            GameData.SelectedPlayerCount.Value = 1;
            GameData.PublishStartingElements(null);
            GameData.IsArenaMatch = false;
            GameData.OpponentAIVesselClass = VesselClassType.Random;
            Humans[0].NetDefaultVesselType.Value = MenuVesselClass;
            Frame();
        }

        /// <summary>The scene load between Start and the match's spawn (<c>SceneLoader</c>: the runtime reset).</summary>
        public void LoadGameScene()
        {
            GameData.ResetRuntimeData();
            RestorePlayers();
        }

        /// <summary>
        /// Play Again on the scoreboard, the way the host's controller does it when the mode reloads its scene
        /// (<c>MultiplayerMiniGameControllerBase.ExecuteSceneReloadReplay</c>): the AI pilots and every vessel go, the
        /// runtime data is reset, and the same scene loads again - its spawn then seats everyone from the SAME launch
        /// data. Nothing of the launch is written again.
        /// </summary>
        public void PlayAgain()
        {
            GameData.IsReplayReload = true;
            foreach (var human in Humans) human.NetVesselId.Value = 0;
            LoadGameScene();
            GameData.IsReplayReload = false;
        }

        // The Players are persistent network objects: they outlive a scene load and stand in the roster again.
        void RestorePlayers()
        {
            foreach (var human in Humans)
                if (!GameData.Players.Contains(human)) GameData.Players.Add(human);
            GameData.ClaimLocalPlayer(Humans[0]);
        }

        // ── What a player presses ───────────────────────────────────────────

        public SO_ArcadeGame OpenCard => (SO_ArcadeGame)Get(Modal, "_selectedGame");
        public ArcadeLaunchPanel Panel => (ArcadeLaunchPanel)Get(Modal, "_activePanel");
        public bool IsArenaPanel => Panel is ArenaLaunchPanel;
        public int AiSeatCount => Config.AIDomains.Count;

        public void Open(SO_ArcadeGame card)
        {
            Modal.OpenFor(card);
            Frame();
        }

        public void Close()
        {
            Modal.OnCloseModal();
            Frame();
        }

        /// <summary>
        /// One frame of the game: every Update runs (the open panel lands a pending hull claim and sends a parked
        /// domain pick in its own) and destroyed objects go. The runner's engine has no frame loop of its own in a
        /// test, so the rig steps it.
        /// </summary>
        public void Frame() => s_tick?.Invoke(1f / 60f);

        static readonly Action<float> s_tick = FindEngineTick();

        // The runner's engine (Port/src/CosmicShore.Engine, SceneGraph/GameLoop.cs): GameLoop.Current.Tick(dt).
        // Found by reflection because the Editor has no such type (and does not run this rig: Supported).
        static Action<float> FindEngineTick()
        {
            foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
            {
                var loop = assembly.GetType(typeof(GameObject).Namespace + ".GameLoop");
                var current = loop?.GetProperty("Current", BindingFlags.Static | BindingFlags.Public);
                var tick = loop?.GetMethod("Tick", new[] { typeof(float) });
                if (current == null || tick == null) continue;
                return dt => tick.Invoke(current.GetValue(null), new object[] { dt });
            }
            return null;
        }

        /// <summary>Press the intensity row's button for <paramref name="level"/>, if the row offers it.</summary>
        public bool PressIntensity(int level)
        {
            if (!Panel) return false;
            foreach (var button in Panel.IntensityButtons)
            {
                if (!button || !button.isActiveAndEnabled || !button.IsActiveLevel || button.Intensity != level) continue;
                button.Select();
                return !button.IsLocked;
            }
            return false;
        }

        // ── What the player has unlocked ────────────────────────────────────

        /// <summary>The real progression service once <see cref="StandProgression"/> ran; null means the rig's
        /// first state, where no service exists and the panel treats every level as unlocked.</summary>
        public GameModeProgressionService Progression { get; private set; }
        bool _developerUnlock;

        /// <summary>
        /// Stand the game's own <see cref="GameModeProgressionService"/> (the panel asks it which levels are
        /// unlocked), with every listed mode unlocked to the top. Its cloud data service is an empty object: the rig
        /// has no backend, and the unlock state is set through the service's own debug setters.
        /// </summary>
        public void StandProgression()
        {
            if (Progression) return;
            // The master developer unlock opens every level on a development machine; a player does not have it.
            _developerUnlock = DeveloperUnlockGate.AllUnlocked;
            DeveloperUnlockGate.AllUnlocked = false;
            var go = Own(new GameObject("GameModeProgressionService"));
            go.SetActive(false);
            Progression = go.AddComponent<GameModeProgressionService>();
            Set(Progression, "progressionConfig", Load<ScriptableObject>("Assets/_SO_Assets/GameModeQuest/ProgressionConfig.asset"));
            Set(Progression, "_ugsDataService",
                System.Runtime.Serialization.FormatterServices.GetUninitializedObject(Field(Progression, "_ugsDataService").FieldType));
            go.SetActive(true);
            foreach (var list in new[] { ArcadeGames, ArenaGames })
                foreach (var card in list.Games)
                    if (card) SetUnlockCeiling(card.Mode, 4);
            Frame();
        }

        /// <summary>The level a new player has unlocked on a mode they have (the shipped progression config's
        /// DefaultMaxIntensity: 3).</summary>
        public int NewPlayerCeiling => Progression.Config.DefaultMaxIntensity;

        /// <summary>The highest level of <paramref name="mode"/> the player has unlocked, from
        /// <see cref="NewPlayerCeiling"/> to 4; 0 for a mode they have not unlocked at all.</summary>
        public void SetUnlockCeiling(GameModes mode, int ceiling)
        {
            Progression.DebugSetModeUnlocked(mode, ceiling > 0);
            if (ceiling > 0) Progression.DebugSetMaxIntensity(mode, ceiling);
        }

        /// <summary>The highest level the open panel may light for <paramref name="card"/>.</summary>
        public int UnlockCeiling(SO_ArcadeGame card) =>
            Progression ? Progression.GetMaxUnlockedIntensity(card.Mode) : card.MaxIntensity;

        /// <summary>Light a button on the intensity row as a redraw would, without the press that writes the card
        /// (a negative control's break).</summary>
        public void LightIntensityButtonOnly(int level)
        {
            foreach (var button in Panel.IntensityButtons)
                if (button) button.SetSelected(button.Intensity == level);
        }

        // ── The other ways into a match ─────────────────────────────────────

        const string MaelstromPath = "Assets/_SO_Assets/Maelstrom/MaelstromData.asset";
        MaelstromDataSO _maelstrom;

        /// <summary>The shipped Maelstrom tournament asset.</summary>
        public MaelstromDataSO Maelstrom => _maelstrom ? _maelstrom : _maelstrom = Load<MaelstromDataSO>(MaelstromPath);

        /// <summary>Open <paramref name="card"/> as this week's challenge (the Daily Job / challenge card's press).</summary>
        public void OpenWeeklyChallenge(SO_ArcadeGame card, int intensity, Domains domain)
        {
            Modal.OpenForWeeklyChallenge(card, new WeeklyChallenge
            {
                PeriodKey = "rig", GameMode = card.Mode, Intensity = intensity, Domain = domain, TargetValue = 1,
            });
            Frame();
        }

        /// <summary>Run <paramref name="press"/> while this machine is a client of somebody else's party.</summary>
        public void AsPartyGuest(Action press)
        {
            // Through reflection: only the runner's engine lets a test change which side of the network it is on.
            var isServer = typeof(NetworkManager).GetProperty("IsServer");
            isServer.SetValue(_network, false);
            try { press(); }
            finally { isServer.SetValue(_network, true); }
        }

        /// <summary>
        /// This machine hosts its own network, but its party list still holds another pilot and says it is their guest
        /// (a party that was left, a join that failed).
        /// </summary>
        public void HoldAStalePartyList()
        {
            var data = ScriptableObject.CreateInstance<HostConnectionDataSO>();
            data.PartyMembers = ScriptableObject.CreateInstance<ScriptableListPartyPlayerData>();
            data.PartyMembers.Add(new PartyPlayerData("host", "Host", 1));
            data.PartyMembers.Add(new PartyPlayerData("local", "Local", 2));
            data.IsPartyHost = false;
            Field(Modal, "hostConnectionData").SetValue(Modal, data);
        }

        /// <summary>No party list at all: a pilot on their own (undoes <see cref="HoldAStalePartyList"/>).</summary>
        public void DropPartyList() => Field(Modal, "hostConnectionData").SetValue(Modal, null);

        /// <summary>The host's open reaching this machine as a guest (<c>HandleConfigOpenedOnClient</c>).</summary>
        public void HostOpensOnThisGuest(SO_ArcadeGame card, int intensity, int challengeDomain = 0)
        {
            Sync.CommitConfiguration((int)card.Mode, intensity, Mathf.Max(1, card.MinPlayersAllowed), card.MaxSeats, 1, 2,
                                     (int)AIDifficultyRules.Default, challengeDomain);
            Call(Modal, "HandleConfigOpenedOnClient", (int)card.Mode, intensity, Mathf.Max(1, card.MinPlayersAllowed),
                 card.MaxSeats, 2);
            Frame();
        }

        public float SeatCardTeamAlpha(Domains domain) =>
            Panel.SeatCard.DomainButton(domain).GetComponentInParent<CanvasGroup>().alpha;

        public string SeatCardRole => ((TMPro.TMP_Text)Get(Panel.SeatCard, "roleText")).text;

        /// <summary>The Vessels row's arrows on an arena card: Pick, Random, Draft, Squad.</summary>
        public VesselSelectionMode StepVesselSelection(int direction)
        {
            Call(Modal, "HandleVesselSelectionStepRequested", direction);
            Frame();
            return VesselSelection;
        }

        public VesselSelectionMode VesselSelection => (VesselSelectionMode)Property(Modal, "SelectionMode");

        /// <summary>
        /// Let a dealt or drafted selection run to its end: frames pass (the host deals the AI and runs the draft's
        /// clock, the local pilot's panel asks for and confirms its own deal), and each guest's machine does what
        /// its own panel would - ask for its deal in a dealt mode. A draft seat nobody picks for is picked for by the
        /// host when its turn runs out. Returns whether Start is no longer held by the selection.
        /// </summary>
        public bool SettleVesselSelection(float seconds = 240f)
        {
            if (!IsArenaPanel || VesselSelection == VesselSelectionMode.Pick) return true;
            var card = OpenCard;
            var hulls = new List<VesselClassType>();
            foreach (var vessel in card.Vessels) if (vessel) hulls.Add(vessel.Class);
            for (float t = 0f; t < seconds; t += 0.5f)
            {
                if (VesselSelectionRules.HumanIsDealt(VesselSelection))
                    for (int i = 1; i < Humans.Count; i++)
                        if (Humans[i].ArenaHullClaim == VesselClassType.Random)
                            Humans[i].RequestArenaDealtClaim(null, hulls.ToArray());
                AdvanceServerClock(0.5);
                s_tick?.Invoke(0.5f);
                object[] reason = { null };
                bool held = (bool)typeof(ArcadeGameConfigureModal).GetMethod("SelectionHoldsStart", Members).Invoke(Modal, reason);
                if (!held && (bool)Get(Modal, "_vesselConfirmed") && AllGuestsClaimed()) return true;
            }
            return false;
        }

        // The engine's server clock stands still unless its harness moves it (a draft turn runs out on it).
        double _serverClock;

        void AdvanceServerClock(double seconds)
        {
            _serverClock += seconds;
            var clock = typeof(NetworkManager).GetProperty("ServerTime");
            if (clock == null || !clock.CanWrite) return;
            clock.SetValue(_network, Activator.CreateInstance(clock.PropertyType, _serverClock));
        }

        bool AllGuestsClaimed()
        {
            for (int i = 1; i < Humans.Count; i++)
                if (Humans[i].ArenaHullClaim == VesselClassType.Random) return false;
            return true;
        }

        /// <summary>The scoreboard's breath button launching <paramref name="card"/> at <paramref name="intensity"/>
        /// (<c>ScoreboardBreath.Launch</c>, the code behind its next-rung and crossing lines).</summary>
        public void BreathLaunch(SO_ArcadeGame card, int intensity) =>
            typeof(ScoreboardBreath).GetMethod("Launch", BindingFlags.Static | BindingFlags.NonPublic)
                .Invoke(null, new object[] { GameData, card, intensity });

        /// <summary>The level the intensity row lights now, 0 when no button is lit.</summary>
        public int LitIntensity()
        {
            if (!Panel) return 0;
            foreach (var button in Panel.IntensityButtons)
                if (button && button.isActiveAndEnabled && button.IsActiveLevel && button.IsSelected) return button.Intensity;
            return 0;
        }

        /// <summary>Tap a domain tile: the local pilot's own domain.</summary>
        public bool TapDomainTile(Domains domain)
        {
            var tile = Tile(domain);
            if (!tile || !tile.IsInteractable || !tile.Button) return false;
            tile.Button.onClick.Invoke();
            Frame();
            return true;
        }

        /// <summary>Tap a domain tile's + AI.</summary>
        public bool TapAddAiOnTile(Domains domain)
        {
            var tile = Tile(domain);
            if (!tile || !tile.AddAIButton) return false;
            int before = AiSeatCount;
            tile.AddAIButton.onClick.Invoke();
            return AiSeatCount > before;
        }

        /// <summary>The lineup's Add AI: the least filled team.</summary>
        public bool TapAddAiOnLineup()
        {
            int before = AiSeatCount;
            Call(Modal, "AddAiToLeastFilledTeam");
            return AiSeatCount > before;
        }

        /// <summary>The ✕ on AI seat <paramref name="ordinal"/>.</summary>
        public bool TapKickAi(int ordinal)
        {
            int before = AiSeatCount;
            Call(Modal, "HandleKickAIRequested", ordinal);
            return AiSeatCount < before;
        }

        /// <summary>Press AI seat <paramref name="ordinal"/>'s pedestal (a second press gives the panel back).</summary>
        public void TapAiSeat(int ordinal) => Call(Modal, "HandleSeatPicked", LineupIndexOfAi(ordinal));

        /// <summary>Press the local pilot's own pedestal.</summary>
        public void TapOwnSeat() => Call(Modal, "HandleSeatPicked", 0);

        /// <summary>A team tile on the seat card: moves the picked seat (your own domain, or the picked AI's).</summary>
        public void TapSeatCardTeam(Domains domain)
        {
            Call(Modal, "HandleSeatDomainPicked", domain);
            Frame();
        }

        /// <summary>
        /// Put AI seat <paramref name="ordinal"/> on a team by hand BEHIND the panel's own rules, and redraw: no press
        /// does this (the tiles and the seat card refuse a team the card does not seat). A negative control's tool.
        /// </summary>
        public void ForceAiTeam(int ordinal, Domains domain)
        {
            Config.SyncAIVesselSlots();
            Config.AIDomains[ordinal] = domain;
            Config.AIPlacedByHand[ordinal] = true;
            Call(Modal, "RefreshRoster");
            Frame();
        }

        /// <summary>A button on the AI difficulty row: the picked AI's level, or every AI's.</summary>
        public void PressDifficulty(AIDifficulty level) => Call(Modal, "HandleAIDifficultySelected", level);

        /// <summary>The vessel strip's arrows: your own hull, or the picked AI's. Only an arena card has the strip.</summary>
        public void PressVesselArrow(int direction)
        {
            if (!IsArenaPanel) return;
            Call(Modal, "HandleVesselCycleRequested", direction);
            Frame();
        }

        /// <summary>SELECT VESSEL (an arena card): claim the hull on show. The button is the pilot's own, so a picked
        /// AI's pedestal is given back first.</summary>
        public void PressSelectVessel()
        {
            if (!IsArenaPanel || (bool)Get(Modal, "_vesselConfirmed")) return;
            if ((int)Get(Modal, "_vesselSeat") != -1) TapOwnSeat();
            Call(Modal, "HandleVesselConfirmRequested");
            Frame();
        }

        /// <summary>
        /// What each guest's own machine does before they press Ready, which this rig has no second machine for:
        /// their panel commits the hull it shows them (<c>SyncLocalPlayerVesselType</c> at the commit) - the card's
        /// one hull, or on an arena card a hull they claim that nobody holds.
        /// </summary>
        public void GuestsCommitTheirHulls()
        {
            var card = OpenCard;
            if (!card || card.Vessels == null) return;
            for (int i = 1; i < Humans.Count; i++)
            {
                var guest = Humans[i];
                var hull = guest.NetDefaultVesselType.Value;
                if (card.ArenaRules && guest.ArenaHullClaim != VesselClassType.Random)
                    hull = guest.ArenaHullClaim;
                else if (card.ArenaRules)
                {
                    // Their SELECT VESSEL: the server grants it or not (the Vessels row's mode gates it), and
                    // only a hull they hold is committed.
                    foreach (var vessel in card.Vessels)
                    {
                        if (!vessel || IsClaimed(vessel.Class)) continue;
                        guest.RequestArenaHullClaim(vessel.Class);
                        break;
                    }
                    if (guest.ArenaHullClaim == VesselClassType.Random) continue;
                    hull = guest.ArenaHullClaim;
                }
                else if (card.Vessels.Count > 0 && card.Vessels[0] && !card.Vessels.Exists(v => v && v.Class == hull))
                    hull = card.Vessels[0].Class;

                if (guest.NetDefaultVesselType.Value != hull) guest.NetDefaultVesselType.Value = hull;
            }
            Frame();
        }

        bool IsClaimed(VesselClassType hull)
        {
            foreach (var human in Humans)
                if (human.ArenaHullClaim == hull) return true;
            return false;
        }

        /// <summary>A guest picks their own domain on their machine: the server's write of their request.</summary>
        public void GuestPicksDomain(int human, Domains domain)
        {
            if (human <= 0 || human >= Humans.Count) return;
            // Their panel offers only the teams the card seats, as the host's does.
            var card = OpenCard;
            if (card && Array.IndexOf(GameDataSO.ActiveDomains, domain) >= card.MaxDomainsAllowed) return;
            Humans[human].RequestSetDomain_ServerRpc(domain);
        }

        /// <summary>
        /// Every guest presses Ready, then the host presses Start. Returns whether the match launched (a refused
        /// Start launches nothing).
        /// </summary>
        public bool PressStart()
        {
            for (int i = 1; i < Humans.Count; i++) Call(Sync, "HandlePlayerReady", Humans[i].OwnerClientId);
            if (Panel && Panel.StartButton) Panel.StartButton.onClick.Invoke();
            else Modal.OnStartGameClicked();
            return OpenCard == null;
        }

        public bool StartHeldByOneTeam => (bool)Call(Modal, "IsOneTeamLobby");
        public bool OffersDifficulty => (bool)Property(Modal, "OffersAIDifficulty");

        // ── The stages ──────────────────────────────────────────────────────

        public ArcadeLaunchTerms Shown() => Modal.ShownTerms();
        public ArcadeLaunchTerms Launched() => ArcadeLaunchTerms.Launched(GameData, Humans);

        /// <summary>The match's spawn, from the launch data. The AI hull draw takes the first free built hull on the
        /// card (a match draws at random among the same hulls).</summary>
        public ArcadeLaunchTerms Seated() => ArcadeLaunchTerms.Seated(
            GameData, Humans, IsBuilt, Draw, GameData.IsMaelstromMode && Maelstrom ? Maelstrom.MaelstromAISeats : null);

        bool IsBuilt(VesselClassType hull) => _hulls.TryGetShipPrefab(hull, out _, reportMissing: false);

        VesselClassType Draw(ICollection<VesselClassType> hullsInUse)
        {
            foreach (var hull in GameData.AllowedVesselClasses)
                if (IsBuilt(hull) && !(GameData.IsArenaMatch && hullsInUse.Contains(hull))) return hull;
            foreach (var hull in GameData.AllowedVesselClasses)
                if (IsBuilt(hull)) return hull;
            return VesselClassType.Sparrow;
        }

        /// <summary>The error and exception logs since the last call, cleared.</summary>
        public List<string> TakeErrors()
        {
            var taken = new List<string>(_errors);
            _errors.Clear();
            return taken;
        }

        void OnLog(string condition, string stackTrace, LogType type)
        {
            if (type is LogType.Error or LogType.Exception or LogType.Assert) _errors.Add(condition);
        }

        // ── Plumbing ────────────────────────────────────────────────────────

        DomainInfoData Tile(Domains domain)
        {
            if (!Panel) return null;
            foreach (var tile in Panel.DomainTiles)
                if (tile && tile.Domain == domain && tile.gameObject.activeInHierarchy) return tile;
            return null;
        }

        int LineupIndexOfAi(int ordinal)
        {
            var shown = Modal.ShownTerms();
            return shown.humans.Count + ordinal;
        }

        static T Load<T>(string path) where T : Object
        {
            var asset = AssetDatabase.LoadAssetAtPath<T>(path);
            if (!asset) throw new InvalidOperationException($"{path} did not load as {typeof(T).Name}");
            return asset;
        }

        GameObject Own(GameObject go)
        {
            _owned.Add(go);
            return go;
        }

        static FieldInfo StaticField(Type type, string name) =>
            type.GetField(name, BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public)
            ?? throw new MissingFieldException(type.Name, name);

        static FieldInfo Field(object target, string name)
        {
            for (var t = target.GetType(); t != null; t = t.BaseType)
            {
                var f = t.GetField(name, Members);
                if (f != null) return f;
            }
            throw new MissingFieldException(target.GetType().Name, name);
        }

        static void Set(object target, string field, object value) => Field(target, field).SetValue(target, value);
        static object Get(object target, string field) => Field(target, field).GetValue(target);

        static object Property(object target, string name)
        {
            for (var t = target.GetType(); t != null; t = t.BaseType)
            {
                var p = t.GetProperty(name, Members);
                if (p != null) return p.GetValue(target);
            }
            throw new MissingMemberException(target.GetType().Name, name);
        }

        static object Call(object target, string method, params object[] args)
        {
            for (var t = target.GetType(); t != null; t = t.BaseType)
            {
                var m = t.GetMethod(method, Members);
                if (m == null) continue;
                try { return m.Invoke(target, args); }
                catch (TargetInvocationException e) when (e.InnerException != null)
                {
                    System.Runtime.ExceptionServices.ExceptionDispatchInfo.Capture(e.InnerException).Throw();
                    throw;
                }
            }
            throw new MissingMethodException(target.GetType().Name, method);
        }
    }
}
#endif
