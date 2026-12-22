using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using CosmicShore.Gameplay;
using CosmicShore.UI;
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Reflex.Attributes;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// Unified facade for all player cloud data.
    /// Single Responsibility: orchestrates initialization and provides typed access
    ///                        to every data domain - does not own any domain logic.
    /// Dependency Inversion: depends on ICloudSaveProvider and ICloudDataRepository
    ///                       interfaces, not concrete UGS types.
    ///
    /// Registered in AppManager DI as a lazy MonoBehaviour singleton.
    /// Subscribes to SOAP OnSignedIn event for auth-driven initialization.
    /// </summary>
    public class UGSDataService : MonoBehaviour, IUGSDataService
    {
        /// <summary>
        /// Static accessor for non-DI contexts (editor tools, static utility classes).
        /// Runtime MonoBehaviours must use [Inject] instead.
        /// </summary>
        internal static UGSDataService Instance { get; private set; }

        [Header("Hangar Sync")]
        [Tooltip("Vessel list to sync unlock state with cloud on initialization.")]
        [SerializeField] SO_VesselList vesselList;

        /// <summary>The shipped vessel list this service seeds the hangar from (also read by fair play's server ownership).</summary>
        public SO_VesselList VesselList => vesselList;

        [Inject] AuthenticationDataVariable _authData;

        // ── Repositories ──
        PlayerProfileRepository _profile;
        ModeStatsRepository _modeStats;
        GameProgressionRepository _progression;
        HangarRepository _hangar;
        EpisodeProgressRepository _episodes;
        PlayerSettingsRepository _settings;
        WeeklyChallengeRepository _weeklyChallenge;
        TrainingProgressRepository _training;
        SquadRepository _squad;
        LoadoutRepository _loadout;
        QuestProgressRepository _questGraph;
        DrillProgressRepository _drill;
        InventoryRepository _inventory;
        VoyageRepository _voyage;
        PaintingProgressRepository _paintings;

        ICloudSaveProvider _provider;
        List<ICloudDataWriter> _allRepos;

        // ── IUGSDataService ──

        public bool IsInitialized { get; private set; }
        public event Action OnInitialized;

        /// <summary>Raised when a DIFFERENT player signed in to this running game, before their data loads.
        /// <see cref="IsInitialized"/> is false again and <see cref="OnInitialized"/> follows.</summary>
        public event Action OnPlayerChanging;

        /// <summary>Whose data the repositories hold. Empty while it came from an offline start.</summary>
        string _loadedPlayerId = string.Empty;

        /// <summary>True while a late sign-in is being settled against the cloud after an offline start.</summary>
        bool _reconciling;

        /// <summary>
        /// The repositories hold the records of the player who is signed in now. False after a sign-in until that player's
        /// load (or the reconcile after an offline start) has ended, even before <see cref="HandleSignedIn"/> has run.
        /// </summary>
        public bool HoldsSignedInPlayer => IsInitialized && !_reconciling && _loadedPlayerId == SignedInPlayerId();

        // Read-only accessors (for UI / query-only consumers)
        public ICloudDataReader<PlayerProfileData> Profile => _profile;
        public ICloudDataReader<ModeStatsCloudData> ModeStats => _modeStats;
        public ICloudDataReader<GameModeProgressionData> Progression => _progression;
        public ICloudDataReader<HangarCloudData> Hangar => _hangar;
        public ICloudDataReader<EpisodeProgressCloudData> Episodes => _episodes;
        public ICloudDataReader<PlayerSettingsCloudData> Settings => _settings;
        public ICloudDataReader<WeeklyChallengeCloudData> WeeklyChallenge => _weeklyChallenge;
        public ICloudDataReader<TrainingProgressCloudData> TrainingProgress => _training;
        public ICloudDataReader<SquadCloudData> Squad => _squad;
        public ICloudDataReader<LoadoutCloudData> Loadout => _loadout;
        public ICloudDataReader<QuestProgressCloudData> QuestGraph => _questGraph;
        public ICloudDataReader<DrillProgressCloudData> Drill => _drill;

        // Typed write access (for game systems that mutate + mark dirty)
        public PlayerProfileRepository ProfileRepo => _profile;
        public ModeStatsRepository ModeStatsRepo => _modeStats;
        public GameProgressionRepository ProgressionRepo => _progression;
        public HangarRepository HangarRepo => _hangar;
        public EpisodeProgressRepository EpisodesRepo => _episodes;
        public PlayerSettingsRepository SettingsRepo => _settings;
        public WeeklyChallengeRepository WeeklyChallengeRepo => _weeklyChallenge;
        public TrainingProgressRepository TrainingProgressRepo => _training;
        public SquadRepository SquadRepo => _squad;
        public LoadoutRepository LoadoutRepo => _loadout;
        public QuestProgressRepository QuestGraphRepo => _questGraph;
        public DrillProgressRepository DrillRepo => _drill;
        public InventoryRepository InventoryRepo => _inventory;
        public VoyageRepository VoyageRepo => _voyage;
        public PaintingProgressRepository PaintingsRepo => _paintings;

        void Awake()
        {
            Instance = this;

            // Resolve vesselList at runtime if not assigned via inspector
            if (vesselList == null)
                vesselList = Resources.FindObjectsOfTypeAll<SO_VesselList>().FirstOrDefault();

            _provider = new UGSCloudSaveProvider();
            CreateRepositories();
        }

        void Start()
        {
            _authData.Value.OnSignedIn.OnRaised += HandleSignedIn;

            if (_authData.Value.IsSignedIn)
                HandleSignedIn();
        }

        void OnDisable()
        {
            if (_authData != null)
                _authData.Value.OnSignedIn.OnRaised -= HandleSignedIn;
        }

        void OnDestroy()
        {
            if (Instance == this)
                Instance = null;
        }

        async void HandleSignedIn()
        {
            try
            {
                if (!IsInitialized)
                    await InitializeAsync();
                else if (DeviceDataOwner.IsForeign(_offlineInitialized ? DeviceDataOwner.Read() : _loadedPlayerId, SignedInPlayerId()))
                    await SwitchPlayerAsync();
                else if (_offlineInitialized)
                    await ReloadFromCloudAfterLateSignInAsync();
            }
            catch (Exception e)
            {
                CSDebug.LogError($"[UGSDataService] HandleSignedIn failed: {e.Message}");
            }
        }

        void CreateRepositories()
        {
            _profile = new PlayerProfileRepository(_provider);
            _modeStats = new ModeStatsRepository(_provider);
            _progression = new GameProgressionRepository(_provider);
            _hangar = new HangarRepository(_provider);
            _episodes = new EpisodeProgressRepository(_provider);
            _settings = new PlayerSettingsRepository(_provider);
            _weeklyChallenge = new WeeklyChallengeRepository(_provider);
            _training = new TrainingProgressRepository(_provider);
            _squad = new SquadRepository(_provider);
            _loadout = new LoadoutRepository(_provider);
            _questGraph = new QuestProgressRepository(_provider);
            _drill = new DrillProgressRepository(_provider);
            _inventory = new InventoryRepository(_provider);
            _voyage = new VoyageRepository(_provider);
            _paintings = new PaintingProgressRepository(_provider);

            _allRepos = new List<ICloudDataWriter>
            {
                _profile, _modeStats, _progression,
                _hangar, _episodes, _settings,
                _weeklyChallenge, _training, _squad, _loadout, _questGraph, _drill, _inventory,
                _voyage, _paintings
            };
        }

        /// <summary>
        /// True when the repositories were initialized WITHOUT a signed-in cloud provider -
        /// every key answered from the <see cref="LocalCloudDataCache"/> snapshot (or fresh
        /// defaults). Set by <see cref="InitializeOfflineAsync"/>; cleared once a late
        /// sign-in reconciles against the cloud.
        /// </summary>
        bool _offlineInitialized;

        /// <summary>
        /// Offline-session init (see <see cref="OfflineModeService"/>): runs the exact same
        /// load pipeline as the online path, but with the provider unavailable each
        /// repository falls back to its last-known-good local snapshot - so the player still
        /// gets their display name, unlocked vessels, unlocked episodes, game progression and
        /// settings with no network at all. <c>OnInitialized</c> fires as usual, which is what
        /// lets PlayerDataService merge the cached profile through its ordinary path.
        /// </summary>
        public async Task InitializeOfflineAsync(CancellationToken ct = default)
        {
            if (IsInitialized) return;

            _offlineInitialized = true;
            CSDebug.LogVerbose(CSLogChannel.CloudData, "[UGSDataService] Offline init - loading repositories from local snapshots...");
            await InitializeAsync(ct);
        }

        /// <summary>
        /// Reconciles an offline-initialized session after a LATE sign-in (network recovered
        /// and auth retried). Clean repositories re-load from the cloud (cloud wins).
        /// Repositories with unsaved offline changes ask the cloud too: a record that exists
        /// there replaces the offline stand-in, and with none their debounced save loop uploads
        /// them. The profile is always one of these (every session stamps it), and waiting for
        /// that loop let the auth scene read the stand-in's "Pilot####" and ask an existing pilot
        /// for a new name. Each settled repository raises its own OnDataChanged, so live
        /// consumers refresh. <see cref="HoldsSignedInPlayer"/> is false until this ends.
        /// </summary>
        async Task ReloadFromCloudAfterLateSignInAsync(CancellationToken ct = default)
        {
            _reconciling = true;
            try { await ReconcileAllAsync(ct); }
            finally { _reconciling = false; }
        }

        async Task ReconcileAllAsync(CancellationToken ct)
        {
            _offlineInitialized = false;
            ClaimDeviceData();   // same player, or a first account on this device: records whose data this is from now on
            CSDebug.LogVerbose(CSLogChannel.CloudData, "[UGSDataService] Late sign-in after offline init - reconciling repositories with the cloud...");

            string playerId = _loadedPlayerId;
            var loads = new List<Task>();
            foreach (var repo in _allRepos)
                if (repo is ICloudDataReloadable reloadable)
                    loads.Add(reloadable.ReconcileAsync(ct));

            // SyncHangarToVessels() below touches SO_Vessel assets, so the continuation has to
            // be back on the main thread. Docs/THREADING.md.
            await Task.WhenAll(loads).AsMainThread();
            if (playerId != _loadedPlayerId) return;   // another player signed in meanwhile and is loading
            SyncHangarToVessels();
            AttachDeviceStores();
        }

        /// <summary>
        /// Before an online load: when this device's saved data belongs to ANOTHER player (signed in another way, e.g.
        /// the temporary username sign-in), it is dropped first, so a key the new player has never saved does not fall
        /// back to someone else's snapshot and a device store does not push someone else's galaxy or paintings up.
        /// </summary>
        void ClaimDeviceData()
        {
            string playerId = SignedInPlayerId();
            if (string.IsNullOrEmpty(playerId)) return;
            _loadedPlayerId = playerId;

            if (DeviceDataOwner.IsForeign(DeviceDataOwner.Read(), playerId))
            {
                CSDebug.LogVerbose(CSLogChannel.CloudData, "[UGSDataService] This device's saved data belongs to another player - dropping it before loading.");
                ForgetDeviceData();
            }
            DeviceDataOwner.Write(playerId);
        }

        static string SignedInPlayerId()
        {
            try { return Unity.Services.Authentication.AuthenticationService.Instance?.PlayerId ?? string.Empty; }
            catch (Exception) { return string.Empty; }
        }

        static void ForgetDeviceData()
        {
            LocalCloudDataCache.DeleteAll();
            VoyageStore.ForgetDevice();
            PaintingProgressStore.ForgetDevice();
        }

        /// <summary>
        /// Another player signed in while the game was running (their old account was deleted, or they started offline on
        /// someone else's device data). The repositories still hold the last player's records, and saving those would
        /// write them into this player's account, so everything held is dropped and loaded again.
        /// </summary>
        async Task SwitchPlayerAsync(CancellationToken ct = default)
        {
            CSDebug.LogVerbose(CSLogChannel.CloudData, "[UGSDataService] A different player signed in - dropping the last player's data before loading.");
            IsInitialized = false;
            _offlineInitialized = false;
            foreach (var repo in _allRepos)
                repo.ForgetPlayer();
            ForgetDeviceData();
            ApplyStarterUnlocks();   // the last player's bought vessels; SyncHangarToVessels adds this player's own
            OnPlayerChanging?.Invoke();
            await InitializeAsync(ct);
        }

        /// <summary>
        /// The device stores that roam through these repositories (Backend Codex step 11) settle against the copy
        /// just loaded: favourites and the colour pick (PLAYER_SETTINGS), the galaxy, the painting counters.
        /// </summary>
        void AttachDeviceStores()
        {
            RoamingPreferences.Attach(_settings);
            VoyageStore.AttachCloud(_voyage);
            PaintingProgressStore.AttachCloud(_paintings);
        }

        public async Task InitializeAsync(CancellationToken ct = default)
        {
            if (IsInitialized) return;

            CSDebug.LogVerbose(CSLogChannel.CloudData, "[UGSDataService] Loading all repositories from cloud...");
            if (!_offlineInitialized) ClaimDeviceData();

            // Marshalled back to the MAIN THREAD. Without it this continuation runs on the
            // ThreadPool, SyncHangarToVessels() below touches SO_Vessel assets there, and
            // EnsureRunningOnMainThread throws - which HandleSignedIn's async-void catch swallows,
            // so IsInitialized is never set, OnInitialized never fires, and the auth scene waits
            // forever on a flag that can no longer become true. Docs/THREADING.md.
            await Task.WhenAll(
                _profile.LoadAsync(ct),
                _modeStats.LoadAsync(ct),
                _progression.LoadAsync(ct),
                _hangar.LoadAsync(ct),
                _episodes.LoadAsync(ct),
                _settings.LoadAsync(ct),
                _weeklyChallenge.LoadAsync(ct),
                _training.LoadAsync(ct),
                _squad.LoadAsync(ct),
                _loadout.LoadAsync(ct),
                _questGraph.LoadAsync(ct),
                _drill.LoadAsync(ct),
                _inventory.LoadAsync(ct),
                _voyage.LoadAsync(ct),
                _paintings.LoadAsync(ct)
            ).AsMainThread();

            // Restore vessel unlock state from cloud → SO_Vessel assets
            SyncHangarToVessels();
            AttachDeviceStores();

            IsInitialized = true;
            OnInitialized?.Invoke();

            CSDebug.LogVerbose(CSLogChannel.CloudData, "[UGSDataService] All repositories loaded successfully.");
        }

        public async Task FlushAllAsync(CancellationToken ct = default)
        {
            // Only flush repositories with pending changes - clean repos would
            // otherwise re-upload an unchanged payload on every flush.
            var tasks = new List<Task>();
            foreach (var repo in _allRepos)
                if (repo.IsDirty)
                    tasks.Add(repo.SaveAsync(ct));

            if (tasks.Count > 0)
                await Task.WhenAll(tasks).AsMainThread();
        }

        public async Task<bool> ResetAllDataAsync(CancellationToken ct = default)
        {
            try
            {
                CSDebug.LogVerbose(CSLogChannel.CloudData, "[UGSDataService] Resetting all player data...");

                await Task.WhenAll(
                    _profile.ResetAsync(ct),
                    _modeStats.ResetAsync(ct),
                    _progression.ResetAsync(ct),
                    _hangar.ResetAsync(ct),
                    _episodes.ResetAsync(ct),
                    _settings.ResetAsync(ct),
                    _weeklyChallenge.ResetAsync(ct),
                    _training.ResetAsync(ct),
                    _squad.ResetAsync(ct),
                    _loadout.ResetAsync(ct),
                    _questGraph.ResetAsync(ct),
                    _drill.ResetAsync(ct),
                    _inventory.ResetAsync(ct)
                ).AsMainThread();

                CSDebug.LogVerbose(CSLogChannel.CloudData, "[UGSDataService] All player data reset successfully.");
                return true;
            }
            catch (Exception e)
            {
                CSDebug.LogError($"[UGSDataService] Reset failed: {e.Message}");
                return false;
            }
        }

        /// <summary>
        /// Reconciles vessel ownership between the authored SO_Vessel assets and HANGAR_DATA,
        /// in both directions:
        ///
        /// <list type="bullet">
        ///   <item>Starters (<c>SO_Vessel.OwnedFromStart</c>) are seeded INTO the cloud record.
        ///   Without this the player's one free vessel never appears in HANGAR_DATA, because
        ///   <c>VesselUnlockSystem.UnlockVessel</c> early-returns on an already-unlocked vessel
        ///   and so never persists it - which is why the Squirrel was missing from every
        ///   player's hangar payload.</item>
        ///   <item>Purchases recorded in the cloud are applied back onto the assets.</item>
        ///   <item><c>SelectedVessel</c> falls back to the starter when the player has never
        ///   opened the vessel panel - the only writer is a deliberate pick, so before the first
        ///   one the field read as null.</item>
        /// </list>
        ///
        /// Called automatically after initialization and available publicly for re-sync.
        /// </summary>
        public void SyncHangarToVessels()
        {
            // Symmetric with the gated hangar WRITE paths (VesselUnlockSystem): while the
            // progression backend gate is closed, a stale cloud record must not resurrect
            // vessel unlocks on every sign-in — instead, normalize to the STARTER set so a
            // fresh session always begins with only the Squirrel flyable (SO_Vessel lock
            // state is runtime-mutable and lingers across editor play sessions otherwise).
            if (!ProgressionBackendGate.CloudEnabled)
            {
                ApplyStarterUnlocks();
                return;
            }

            if (vesselList == null || _hangar?.Data == null) return;

            var hangar = _hangar.Data;
            long nowUtcMs = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();
            string firstStarter = null;
            bool changed = false;

            foreach (var vessel in vesselList.VesselList)
            {
                if (vessel == null || string.IsNullOrWhiteSpace(vessel.Name)) continue;

                if (vessel.OwnedFromStart)
                {
                    firstStarter ??= vessel.Name;

                    if (!hangar.IsVesselUnlocked(vessel.Name))
                    {
                        hangar.UnlockVessel(vessel.Name, nowUtcMs);
                        changed = true;
                    }
                }

                if (hangar.IsVesselUnlocked(vessel.Name))
                    vessel.Unlock();
            }

            // Prefer a vessel the player actually owns; fall back to the starter.
            if (string.IsNullOrWhiteSpace(hangar.SelectedVessel) ||
                !hangar.IsVesselUnlocked(hangar.SelectedVessel))
            {
                string fallback = firstStarter ?? FirstUnlockedName(hangar);
                if (!string.IsNullOrWhiteSpace(fallback) && hangar.SelectedVessel != fallback)
                {
                    hangar.SelectedVessel = fallback;
                    changed = true;
                }
            }

            if (string.IsNullOrWhiteSpace(hangar.PreferredVessel))
            {
                // Nothing flown yet, so "most hours played" has no real answer - derive one from
                // the records rather than leaving it empty. Real flight time overwrites it later.
                hangar.RecomputePreferredVessel();
                changed |= !string.IsNullOrWhiteSpace(hangar.PreferredVessel);
            }

            if (changed)
                _hangar.MarkDirty();

            CSDebug.LogVerbose(CSLogChannel.CloudData, $"[UGSDataService] Synced hangar for {vesselList.VesselList.Count} vessels - " +
                        $"{hangar.UnlockedVesselCount()} unlocked, selected '{hangar.SelectedVessel}'.");
        }

        static string FirstUnlockedName(HangarCloudData hangar)
        {
            foreach (var name in hangar.UnlockedVesselNames())
                return name;
            return null;
        }

        /// <summary>
        /// Local-only testing baseline: the Squirrel (the FTUE / menu vessel) is unlocked,
        /// every other vessel is locked until earned. Applied at sign-in while the backend
        /// gate is closed, and by the quest editor's full progress reset.
        /// </summary>
        public void ApplyStarterUnlocks()
        {
            if (vesselList == null) return;

            foreach (var vessel in vesselList.VesselList)
            {
                if (vessel == null) continue;
                if (vessel.Class == CosmicShore.Data.VesselClassType.Squirrel)
                    vessel.Unlock();
                else
                    vessel.Lock();
            }

            CSDebug.Log("[UGSDataService] Vessel unlocks normalized to the starter set (Squirrel only).");
        }
    }
}
