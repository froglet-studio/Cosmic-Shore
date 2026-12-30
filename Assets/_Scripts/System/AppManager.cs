using System;
using System.Diagnostics;
using System.Threading;
using CosmicShore.UI;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Reflex.Attributes;
using Reflex.Core;
using Reflex.Enums;
using UnityEngine;
using UnityEngine.SceneManagement;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using Debug = UnityEngine.Debug;
using Resolution = Reflex.Enums.Resolution;

namespace CosmicShore.Core
{
    /// <summary>
    /// Top-level application orchestrator. Lives in the Bootstrap scene (build index 0).
    ///
    /// Responsibilities:
    ///   1. Establish the DontDestroyOnLoad root for all persistent objects.
    ///   2. Configure platform settings (framerate, vsync, screen sleep).
    ///   3. Resolve and register all persistent managers via Reflex DI.
    ///   4. Start authentication and network monitoring.
    ///   5. Transition to the first gameplay scene.
    ///
    /// Execution order is set to -100 so Awake/Start run before all other scripts,
    /// including SceneTransitionManager (-50) and AudioSystem (-1).
    /// </summary>
    [DefaultExecutionOrder(-100)]
    public class AppManager : MonoBehaviour, IInstaller
    {
        [Header("Bootstrap Configuration")]
        [SerializeField, Tooltip("Bootstrap settings asset. Create via ScriptableObjects/Core/BootstrapConfig.")]
        BootstrapConfigSO _bootstrapConfig;

        [Header("Scene Names")]
        [SerializeField, Tooltip("Centralized scene name list. Registered in DI for all consumers.")]
        SceneNameListSO _sceneNames;

        [Header("Auth")]
        [SerializeField] AuthenticationDataVariable authenticationDataVariable;
        [SerializeField] bool authenticationWithLog;

        [Header("Network")]
        [SerializeField] NetworkMonitorDataVariable networkMonitorDataVariable;

        [Header("Data")]
        [SerializeField] GameDataSO gameData;

        [Header("Friends")]
        [SerializeField] FriendsDataSO friendsData;

        [Header("Party / Host Connection")]
        [SerializeField, Tooltip("SOAP data container for host connection, party members, and invites.")]
        HostConnectionDataSO hostConnectionData;

        [Header("Game List")]
        [SerializeField, Tooltip("Master list of all arcade games. Registered in DI for all consumers.")]
        SO_GameList gameList;

        [Header("Maelstrom")]
        [SerializeField, Tooltip("SOAP data container for the Maelstrom session (lineup, standings, points table).")]
        MaelstromDataSO tournamentData;

        [Header("Menu Freestyle Events")]
        [SerializeField, Tooltip("SOAP event container for menu/freestyle state transition bracket events.")]
        MenuFreestyleEventsContainerSO menuFreestyleEvents;

        [Header("Lifecycle Events")]
        [SerializeField, Tooltip("SOAP event container for application lifecycle events (pause, focus, quit, scene load/unload).")]
        ApplicationLifecycleEventsContainerSO lifecycleEvents;

        [Header("Application State")]
        [SerializeField, Tooltip("SOAP variable holding the current application state. Written by ApplicationStateMachine.")]
        ApplicationStateDataVariable applicationStateDataVariable;

        [Header("Singleton Persistent Scene References")]
        [SerializeField] GameSetting gameSetting;
        [SerializeField] AudioSystem audioSystem;
        [SerializeField] PlayerDataService playerDataService;
        [SerializeField] UGSStatsManager ugsStatsManager;
        [SerializeField] CaptainManager captainManager;
        [SerializeField] IAPManager iapManager;
        [SerializeField] SceneLoader sceneLoader;
        [SerializeField] ThemeManager themeManager;
        [SerializeField] CameraManager cameraManager;
        [SerializeField] PostProcessingManager postProcessingManager;
        [SerializeField] StatsManager statsManager;
        [SerializeField] SceneTransitionManager sceneTransitionManager;
        [SerializeField] MultiplayerSetup multiplayerSetup;
        [SerializeField] UGSDataService ugsDataService;
        [SerializeField] PrismFactory prismFactory;

        [Inject] AuthenticationServiceFacade authenticationServiceFacade;
        [Inject] FriendsServiceFacade friendsServiceFacade;
        [Inject] NetworkMonitor networkMonitor;
        [Inject] ApplicationStateMachine applicationStateMachine;
        [Inject] ReconnectService reconnectService;
        // Eagerly resolved so it hears a sign-in expiry from boot: nothing else asks for it.
        [Inject] ExpiredSessionSignIn expiredSessionSignIn;
        // Injected so the facade is constructed at bootstrap - it has no other
        // injection point until consumers appear, and its event subscriptions
        // (sign-in, game lifecycle, pause/quit) must exist from app start.
        [Inject] AnalyticsServiceFacade analyticsServiceFacade;
        // Eagerly resolved so the tournament brain is alive from bootstrap (subscribed to
        // OnMiniGameEnd + sceneLoaded) and survives every Single scene load.
        [Inject] MaelstromController tournamentController;
        // Eagerly resolved so match replays record from the first match: the service works from
        // GameDataSO's turn and end-screen events, and nothing else asks for it until the replay
        // browser does (Docs/REPLAYS.md).
        [Inject] ReplayService replayService;
        // Eagerly resolved so its sign-in subscription exists from boot: the live flags (the remote kill switches, the
        // minimum version) are fetched once after sign-in (Docs/LAUNCH/LIVE_FLAGS.md).
        [Inject] LaunchFlagsService launchFlagsService;
        // Eagerly resolved too: the player's Tumult pilots join the crew once per run (Docs/Pilots/TUMULT_PILOTS.md).
        [Inject] TumultPilotsService tumultPilotsService;

        static bool _hasBootstrapped;
        bool _resolved;
        CancellationTokenSource _cts;

        /// <summary>
        /// Fired after all services initialize and before the first scene loads.
        /// </summary>
        public static event Action OnBootstrapComplete;

        /// <summary>
        /// Fired if bootstrap encounters a fatal error. Passes the error message.
        /// </summary>
        public static event Action<string> OnBootstrapFailed;

        /// <summary>
        /// Whether the bootstrap sequence has completed at least once this session.
        /// </summary>
        public static bool HasBootstrapped => _hasBootstrapped;

        #region Unity Lifecycle

        void Awake()
        {
            // Guard against re-entry (e.g., scene reload in editor).
            if (_hasBootstrapped)
            {
                Log("Already bootstrapped this session. Destroying duplicate.");
                Destroy(gameObject);
                return;
            }

            DontDestroyOnLoad(gameObject);
            ConfigurePlatform();
            TryResolveManagersEarly();
        }

        void Start()
        {
            // A scene carrying StandaloneSceneMarker runs ALONE: no network monitor, no UGS
            // authentication, and no load of the Authentication scene. Reflex instantiates
            // this prefab as a ROOT SCOPE, so without this guard AppManager reaches every
            // scene in the project — and a bare measurement scene replaced itself with
            // Authentication after MinimumSplashDuration, which makes it unable to measure
            // anything.
            //
            // INSTALLING IS NOT BOOTING: InstallBindings has already run (Reflex calls it at
            // container construction, before any Start), so a standalone scene keeps every DI
            // binding and loses only the boot SEQUENCE.
            //
            // AutoCreateBootstrapFlow — the other way this class reaches a scene — has always
            // opened with `if (activeScene.buildIndex != 0) return;`. This is the same
            // decision applied to the path that never got it.
            if (StandaloneSceneMarker.IsActive)
            {
                Log("Standalone scene — bootstrap stood down. DI bindings ARE installed; " +
                    "auth, network monitor and the Authentication scene load are skipped.");
                return;
            }

            applicationStateMachine?.TransitionTo(ApplicationState.Bootstrapping);

            ConfigureGameData();

            // The browser Toybox (WebToybox) signs in to no online service: no network monitor, no
            // UGS sign-in, and so no Cloud Save, presence lobby or Friends, all of which start from
            // OnSignedIn. Its one connection is Froglet Analytics, after consent (below). The Authentication scene starts the single-player local host
            // and loads Menu_Main (AuthenticationSceneController.RunAuthFlowAsync).
            if (WebToybox.IsBuild)
            {
                Log("Browser Toybox build - network monitor, UGS sign-in and the disconnect notice are skipped.");
            }
            else
            {
                StartNetworkMonitor();
                StartAuthentication();

                // The one connection-loss surface that survives a scene load. Installed here rather
                // than authored into a scene because a game scene has no toast surface at all - which
                // is why a mid-match disconnect previously said nothing until after the bounce had
                // already rebuilt the menu. See Docs/UI_ARCHITECTURE_AUDIT.md section 4.2.1.
                DisconnectNotice.Install(networkMonitorDataVariable, gameData, reconnectService);
            }

            _cts = new CancellationTokenSource();
            RunBootstrapAsync(_cts.Token).Forget();
        }

        void OnDestroy()
        {
            _cts?.Cancel();
            _cts?.Dispose();
            _cts = null;
        }

        void OnDisable() => Shutdown();
        void OnApplicationQuit() => Shutdown();

        void Shutdown()
        {
            applicationStateMachine?.TransitionTo(ApplicationState.ShuttingDown);
            StopNetworkMonitor();
            gameData?.ResetAllData();
        }

        #endregion

        #region Platform Configuration

        void ConfigurePlatform()
        {
            if (_bootstrapConfig == null)
            {
                Debug.LogWarning("[AppManager] No BootstrapConfigSO assigned. Using defaults.");
                Application.targetFrameRate = 60;
                return;
            }

            if (_bootstrapConfig.TargetFrameRate > 0)
                Application.targetFrameRate = _bootstrapConfig.TargetFrameRate;
            else
                Application.targetFrameRate = -1;   // <= 0 = uncapped (render as fast as possible)

            QualitySettings.vSyncCount = _bootstrapConfig.VSyncCount;

            if (_bootstrapConfig.PreventScreenSleep)
                Screen.sleepTimeout = SleepTimeout.NeverSleep;
        }

        #endregion

        #region Bootstrap Sequence

        async UniTaskVoid RunBootstrapAsync(CancellationToken ct)
        {
            var stopwatch = Stopwatch.StartNew();
            Log("Bootstrap sequence starting...");

            try
            {
                // Wait one frame so all Awake() calls complete across the scene.
                await UniTask.Yield(PlayerLoopTiming.PreUpdate, ct);

                // Wait one more frame so any Start()-driven systems settle.
                await UniTask.Yield(PlayerLoopTiming.PostLateUpdate, ct);

                // Compile recorded shader variants while the splash overlay is
                // opaque, so first-use effects (crystal pickups, explosions,
                // trails) don't hitch on in-game shader compilation. Runs before
                // the minimum-splash wait so its cost is absorbed by the hold.
                WarmUpShaders();

                // Enforce minimum splash duration.
                // When auto-created (no config), use a short default so existing
                // services like auth have time to start.
                const float DefaultMinSplash = 0.5f;
                float elapsed = (float)stopwatch.Elapsed.TotalSeconds;
                float remaining = (_bootstrapConfig != null ? _bootstrapConfig.MinimumSplashDuration : DefaultMinSplash) - elapsed;
                if (remaining > 0f)
                {
                    Log($"Holding splash for {remaining:F2}s");
                    await UniTask.Delay(
                        TimeSpan.FromSeconds(remaining),
                        DelayType.UnscaledDeltaTime,
                        cancellationToken: ct);
                }

                // Splash is now managed by SceneTransitionManager as the persistent
                // transition overlay. The scene load below will fade it out.

                // Mark complete and transition.
                _hasBootstrapped = true;
                stopwatch.Stop();
                Log($"Bootstrap complete in {stopwatch.Elapsed.TotalSeconds:F2}s");

                OnBootstrapComplete?.Invoke();
                applicationStateMachine?.TransitionTo(ApplicationState.Authenticating);

                // First-run privacy flow. Created here rather than placed in a scene because a
                // scene-placed consent screen is one that can be forgotten - and was: the previous
                // one existed in code, sat in no scene, and left the consent gate permanently shut,
                // silently dropping every analytics event in the game. The overlay is persistent
                // and non-blocking: bootstrap continues to Authentication underneath it, and
                // granting consent starts collection whenever the player answers.
                // The browser Toybox asks too (Shombith, 2026-12-02: web play must reach analytics): it never signs
                // in to UGS, but it sends to Froglet Analytics as web_<install id> once the player is old enough
                // and agrees (AnalyticsServiceFacade.StartCollectionIfReady).
                PrivacyConsentOverlay.CreateIfNeeded(analyticsServiceFacade);

                string targetScene = _sceneNames != null ? _sceneNames.AuthenticationScene : "Authentication";
                Log($"Loading scene: {targetScene}");

                // Use SceneTransitionManager if available (provides fade transitions).
                // Skip fadeOut - the splash overlay is already opaque from bootstrap.
                if (sceneTransitionManager != null)
                    await sceneTransitionManager.LoadSceneAsync(targetScene, fadeOut: false);
                else
                    SceneManager.LoadScene(targetScene);
            }
            catch (OperationCanceledException)
            {
                Debug.LogWarning("[AppManager] Bootstrap sequence cancelled.");
            }
            catch (Exception ex)
            {
                Debug.LogError($"[AppManager] Fatal bootstrap error: {ex}");
                OnBootstrapFailed?.Invoke(ex.Message);
            }
        }

        /// <summary>
        /// Synchronously warms every ShaderVariantCollection wired on the
        /// bootstrap config. Runs once behind the splash — variants stay
        /// compiled for the rest of the session.
        /// </summary>
        void WarmUpShaders()
        {
            var collections = _bootstrapConfig != null ? _bootstrapConfig.ShaderWarmupCollections : null;
            if (collections == null || collections.Length == 0)
                return;

            var warmupWatch = Stopwatch.StartNew();
            int variantCount = 0;
            foreach (var collection in collections)
            {
                if (collection == null)
                {
                    Debug.LogWarning("[AppManager] Null entry in BootstrapConfig.ShaderWarmupCollections.");
                    continue;
                }

                if (!collection.isWarmedUp)
                    collection.WarmUp();
                variantCount += collection.variantCount;
            }
            warmupWatch.Stop();
            Log($"Shader warmup: {variantCount} variants in {warmupWatch.ElapsedMilliseconds}ms");
        }

        #endregion

        #region Manager Resolution & DI

        /// <summary>
        /// Best-effort early resolution of manager references from the scene.
        /// Finds unassigned managers via FindAnyObjectByType and marks them
        /// DontDestroyOnLoad. Does not warn on missing managers - the lazy
        /// DI factory handles that at injection time.
        /// </summary>
        void TryResolveManagersEarly()
        {
            if (_resolved) return;
            _resolved = true;

            TryResolveManager(ref gameSetting);
            TryResolveManager(ref audioSystem);
            TryResolveManager(ref playerDataService);
            TryResolveManager(ref ugsStatsManager);
            TryResolveManager(ref captainManager);
            TryResolveManager(ref iapManager);
            TryResolveManager(ref sceneLoader);
            TryResolveManager(ref themeManager);
            TryResolveManager(ref cameraManager);
            TryResolveManager(ref postProcessingManager);
            TryResolveManager(ref statsManager);
            TryResolveManager(ref sceneTransitionManager);
            TryResolveManager(ref multiplayerSetup);
            TryResolveManager(ref ugsDataService);
            TryResolveManager(ref prismFactory);
        }

        void TryResolveManager<T>(ref T field) where T : Component
        {
            // The root container installs from the prefab ASSET, where a reference to one of the
            // prefab's own components (SceneTransitionManager) is the asset's copy: never awake,
            // and unable to run a coroutine. Only a live object is a usable manager.
            if (field == null || !field.gameObject.scene.IsValid())
            {
                field = FindAnyObjectByType<T>();
            }

            if (field != null)
                EnsurePersistent(field);
        }

        /// <summary>
        /// Binds the authentication facade. These bindings are installed into more than one container (the root
        /// scope from the prefab asset, the Bootstrap scene's scope from its instance), and a Singleton factory
        /// is single per container only, so the factory hands out <see cref="AuthenticationServiceFacade.Shared"/>:
        /// two facades meant two competing UGS sign-ins at boot (Docs/Multiplayer/BUGS.md, "already signing in").
        /// </summary>
        internal static void RegisterAuthenticationFacade(ContainerBuilder builder,
            AuthenticationDataVariable authenticationDataVariable, bool allowLog)
        {
            builder.RegisterFactory(
                _ => AuthenticationServiceFacade.Shared(authenticationDataVariable, allowLog),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );
        }

        public void InstallBindings(ContainerBuilder builder)
        {
            // Bindings belong to the ROOT container only, which Reflex builds from the prefab asset
            // (ReflexSettings.RootScopes). The instance in the Bootstrap scene sits under the same
            // prefab's ContainerScope, so it is asked to install too. Installing there gave every
            // lazy singleton a second copy in the Bootstrap scene's container: this AppManager and
            // PartyServices used one set and every later scene the other, the second
            // ApplicationStateMachine's constructor put the app state back to None, the second
            // AuthenticationServiceFacade's cleared the sign-in mirror, and a disposable service
            // eagerly resolved here was disposed with the Bootstrap scene.
            if (gameObject.scene.IsValid()) return;

            // Best-effort early resolution. Reflex may call InstallBindings
            // before Awake, so we cannot rely on Awake alone.
            TryResolveManagersEarly();

            // ── ScriptableObject assets ──────────────────────────────────
            // Project-level assets wired via inspector. RegisterValue is the
            // correct Reflex API: the instance already exists and is immutable.
            RegisterAsset(builder, _sceneNames, nameof(_sceneNames));
            RegisterAsset(builder, gameData, nameof(gameData));
            RegisterAsset(builder, authenticationDataVariable, nameof(authenticationDataVariable));
            RegisterAsset(builder, networkMonitorDataVariable, nameof(networkMonitorDataVariable));
            RegisterAsset(builder, friendsData, nameof(friendsData));
            RegisterAsset(builder, hostConnectionData, nameof(hostConnectionData));
            RegisterAsset(builder, gameList, nameof(gameList));
            RegisterAsset(builder, tournamentData, nameof(tournamentData));
            RegisterAsset(builder, menuFreestyleEvents, nameof(menuFreestyleEvents));
            RegisterAsset(builder, lifecycleEvents, nameof(lifecycleEvents));
            RegisterAsset(builder, applicationStateDataVariable, nameof(applicationStateDataVariable));

            // ── MonoBehaviour singletons (lazy factory) ──────────────────
            // Scene-resolved managers may not exist in the Bootstrap scene at
            // registration time. RegisterFactory with Lazy resolution defers
            // the scene lookup until first [Inject] access, so registration
            // always succeeds.
            RegisterManagerSingleton<GameSetting>(builder, gameSetting);
            RegisterManagerSingleton<AudioSystem>(builder, audioSystem);
            RegisterManagerSingleton<PlayerDataService>(builder, playerDataService);
            RegisterManagerSingleton<UGSStatsManager>(builder, ugsStatsManager);
            RegisterManagerSingleton<CaptainManager>(builder, captainManager);
            RegisterManagerSingleton<IAPManager>(builder, iapManager);
            RegisterManagerSingleton<SceneLoader>(builder, sceneLoader);
            RegisterManagerSingleton<ThemeManager>(builder, themeManager);
            RegisterManagerSingleton<CameraManager>(builder, cameraManager);
            RegisterManagerSingleton<PostProcessingManager>(builder, postProcessingManager);
            RegisterManagerSingleton<StatsManager>(builder, statsManager);
            RegisterManagerSingleton<SceneTransitionManager>(builder, sceneTransitionManager);
            RegisterManagerSingleton<MultiplayerSetup>(builder, multiplayerSetup);
            RegisterManagerSingleton<UGSDataService>(builder, ugsDataService);
            RegisterManagerSingleton<PrismFactory>(builder, prismFactory);

            // ── Pure C# service singletons ───────────────────────────────
            // Created by factory, no scene object needed. Lazy so they are
            // only instantiated when first injected.
            RegisterAuthenticationFacade(builder, authenticationDataVariable, authenticationWithLog);

            builder.RegisterFactory(
                _ => new NetworkMonitor(networkMonitorDataVariable),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            builder.RegisterFactory(
                _ => new FriendsServiceFacade(authenticationDataVariable, friendsData, authenticationWithLog),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            builder.RegisterFactory(
                _ => new ApplicationStateMachine(
                    applicationStateDataVariable,
                    gameData,
                    networkMonitorDataVariable,
                    _bootstrapConfig == null || _bootstrapConfig.VerboseLogging),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            // Signs in again after the SDK's session expired, in the main menu only (ExpiredSessionSignIn).
            builder.RegisterFactory(
                _ => new ExpiredSessionSignIn(
                    AuthenticationServiceFacade.Shared(authenticationDataVariable, authenticationWithLog),
                    applicationStateDataVariable,
                    gameData,
                    authenticationWithLog),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            builder.RegisterFactory(
                _ => new AnalyticsServiceFacade(
                    authenticationDataVariable,
                    networkMonitorDataVariable,
                    gameData,
                    lifecycleEvents,
                    applicationStateDataVariable,
                    menuFreestyleEvents,
                    friendsData,
                    hostConnectionData,
                    _bootstrapConfig == null || _bootstrapConfig.VerboseLogging),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            // Maelstrom brain - persistent across the per-game Single loads. Capture the
            // serialized fields directly (like ApplicationStateMachine above) rather than
            // c.Resolve, so an un-wired tournamentData degrades to an inert controller instead
            // of throwing at bootstrap.
            builder.RegisterFactory(
                _ => new MaelstromController(gameData, tournamentData, _sceneNames),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            // ── Party system services ────────────────────────────────────────
            // Pure C# - registered as lazy singletons.
            // Concrete types for fields declared as concrete; interface types
            // for fields declared as interface (see HostConnectionService).
            // Registration order does not matter - all factories are lazy and
            // resolve their own deps from the container on first injection.

            // One retry / back-off / budget policy for every UGS call the party, presence and match
            // layers make (Docs/MultiplayerArchitecture/REVIEW_INVITE_AND_RESILIENCE.md §5.4). The
            // tunables ride HostConnectionDataSO so they are config; the INSTANCE is shared so the
            // per-minute retry budget is per client, not per service.
            builder.RegisterFactory(
                _ => new CosmicShore.Utility.UgsRequestPolicy(
                    hostConnectionData != null ? hostConnectionData.UgsRequestPolicySettings : null),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );
            // The live flags (Docs/LAUNCH/LIVE_FLAGS.md): one Cloud Code read after sign-in, under the same policy.
            builder.RegisterFactory(
                c => new LaunchFlagsService(authenticationDataVariable, c.Resolve<UgsRequestPolicy>()),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );
            // The player's own Tumult pilots in their crew (Docs/Pilots/TUMULT_PILOTS.md): one Cloud Code read after sign-in.
            builder.RegisterFactory(
                c => new TumultPilotsService(authenticationDataVariable, c.Resolve<UgsRequestPolicy>()),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );
            builder.RegisterFactory(
                c => new LobbyPropertyWriter(c.Resolve<UgsRequestPolicy>()),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            builder.RegisterFactory(
                _ => new SoapPartyEventBus(hostConnectionData),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            // Block 5 step 8: one safety poll under the presence and party pushes.
            builder.RegisterFactory(
                _ => new LobbyRefreshScheduler(LobbyRefreshScheduler.SAFETY_POLL_SECONDS),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            builder.RegisterFactory(
                _ => new InviteService(),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            builder.RegisterFactory<IPresenceLobbyService>(
                c => new PresenceLobbyService(hostConnectionData, c.Resolve<LobbyPropertyWriter>(), c.Resolve<UgsRequestPolicy>()),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            builder.RegisterFactory<IPartySessionService>(
                c => new PartySessionService(hostConnectionData, c.Resolve<GameDataSO>(), c.Resolve<UgsRequestPolicy>()),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            builder.RegisterFactory<IPartyMemberService>(
                c => new PartyMemberService(hostConnectionData, c.Resolve<SoapPartyEventBus>()),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            builder.RegisterFactory<INetworkTransitionService>(
                c => new NetworkTransitionService(c.Resolve<GameDataSO>()),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            // Offline / single-player fallback (Docs/OFFLINE_MODE.md): starts the loopback
            // local host when UGS auth / Relay is unreachable, and is the single writer of
            // GameDataSO.IsOfflineSession. Pure C# lazy singleton like the services above.
            builder.RegisterFactory(
                c => new OfflineModeService(c.Resolve<GameDataSO>()),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            // In-app account deletion (Docs/LAUNCH/READINESS.md §10 #15): Cloud Save, the analytics deletion request
            // and the UGS account, then a device wipe and a fresh boot. Provider-independent, so every IPlatformSignIn
            // delegates its DeleteAccountAsync here.
            builder.RegisterFactory(
                c => new AccountDeletionService(new UgsAccountDeletionSteps(
                    c.Resolve<AuthenticationServiceFacade>(),
                    c.Resolve<AnalyticsServiceFacade>(),
                    () => c.Resolve<ReconnectService>().ReconnectAsync().Forget())),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            // Platform sign-in (Steam / Google / Apple) behind the sign-in UI (Docs/MENU_REDESIGN_B.md §54), built
            // as wrappers that each answer for their own provider and pass the rest inward. NoPlatformSignIn is the
            // core: every provider unavailable, and Delete account through AccountDeletionService.
            // GooglePlatformSignIn answers for Google on desktop (GoogleSignInConfigSO switches it on).
            // PasswordPlatformSignIn is the TEMPORARY UGS username/password cross-play sign-in
            // (PasswordSignInConfigSO switches it off).
            builder.RegisterFactory<IPlatformSignIn>(
                c =>
                {
                    var auth = c.Resolve<AuthenticationServiceFacade>();
                    System.Func<System.Threading.Tasks.Task> flush =
                        () => UGSDataService.Instance ? UGSDataService.Instance.FlushAllAsync() : System.Threading.Tasks.Task.CompletedTask;
                    return new PasswordPlatformSignIn(
                        new GooglePlatformSignIn(
                            new NoPlatformSignIn(c.Resolve<AccountDeletionService>()),
                            GoogleSignInConfigSO.LoadOrDefault(),
                            auth,
                            flush,
                            () => PlayerDataService.Instance ? PlayerDataService.Instance.CurrentProfile?.Identity?.DisplayName : null),
                        PasswordSignInConfigSO.LoadOrDefault(),
                        auth,
                        flush);
                },
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            // Reconnect (Docs/OFFLINE_MODE.md §7): re-runs the boot chain in place so an
            // offline session can come back online with no app restart. A missing
            // SceneTransitionManager resolves to null, which degrades to a plain scene load.
            builder.RegisterFactory(
                c => new ReconnectService(
                    c.Resolve<GameDataSO>(),
                    _sceneNames,
                    c.Resolve<AuthenticationServiceFacade>(),
                    c.Resolve<INetworkTransitionService>(),
                    c.Resolve<ApplicationStateMachine>(),
                    c.Resolve<SceneTransitionManager>(),
                    c.Resolve<OfflineModeService>()),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );

            // Match replays (Docs/REPLAYS.md), built on Will Bogen's Theater: records the modes in
            // ReplayConfigSO from Go to the end screen and saves each match beside a summary. It
            // owns its Cloud Save index repository - nothing reads that index at sign-in, and the
            // repository refuses to upload over a record it failed to load - so UGSDataService is
            // not involved.
            builder.RegisterFactory(
                c => new ReplayService(
                    c.Resolve<GameDataSO>(),
                    new ReplayIndexRepository(new UGSCloudSaveProvider()),
                    c.Resolve<SceneNameListSO>(),
                    gameList),
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );
        }

        /// <summary>
        /// Registers a ScriptableObject asset via RegisterValue. These are
        /// project-level assets that must be wired in the inspector.
        /// Logs an error (fail-loud) if the asset is missing.
        /// </summary>
        static void RegisterAsset<T>(ContainerBuilder builder, T asset, string fieldName) where T : ScriptableObject
        {
            if (asset != null)
            {
                builder.RegisterValue(asset);
                return;
            }
            Debug.LogError($"[AppManager] {fieldName} ScriptableObject asset is not assigned - DI registration skipped.");
        }

        /// <summary>
        /// Registers a MonoBehaviour singleton via RegisterFactory with lazy
        /// resolution. The factory prefers the serialized/early-resolved reference;
        /// if that is null it falls back to a scene search at injection time.
        /// This ensures registration always succeeds even when the manager
        /// hasn't loaded into the scene yet.
        /// </summary>
        void RegisterManagerSingleton<T>(ContainerBuilder builder, T serializedRef) where T : Component
        {
            builder.RegisterFactory<T>(
                _ =>
                {
                    // Prefer the reference that was already resolved (serialized or early-found).
                    if (serializedRef != null)
                    {
                        EnsurePersistent(serializedRef);
                        return serializedRef;
                    }

                    // Deferred scene search at first injection time.
                    var found = FindAnyObjectByType<T>();
                    if (found != null)
                    {
                        EnsurePersistent(found);
                        return found;
                    }

                    // Play is ending, so there is nothing left to find: not a wiring fault.
                    if (IsLeavingPlayMode) return null;

                    Debug.LogError($"[AppManager] {typeof(T).Name} not found at injection time - DI resolution failed.");
                    return null;
                },
                lifetime: Lifetime.Singleton,
                resolution: Resolution.Lazy
            );
        }

        /// <summary>
        /// True while the editor is leaving Play mode. When Play is stopped during startup, the scene
        /// that was still loading can be activated and injected after the stop, when the managers
        /// cannot be found. Reads the editor's own state rather than <see cref="Application.quitting"/>:
        /// Reflex stops injecting scenes on that event, so an injection that still happens may come
        /// before it. Always false in a player build, where a missing manager stays an error.
        /// </summary>
        static bool IsLeavingPlayMode
        {
            get
            {
#if UNITY_EDITOR
                return UnityEditor.EditorApplication.isPlaying
                       && !UnityEditor.EditorApplication.isPlayingOrWillChangePlaymode;
#else
                return false;
#endif
            }
        }

        static void EnsurePersistent(Component component)
        {
            if (!component.TryGetComponent<DontDestroyOnLoad>(out _))
                component.gameObject.AddComponent<DontDestroyOnLoad>();
        }

        #endregion

        #region Service Startup

        void StartNetworkMonitor()
        {
            CosmicShore.Utility.NetworkDiagnostics.Initialize(networkMonitorDataVariable);
            InstallNetSessionProviders();
            networkMonitor?.StartMonitoring();
        }

        /// <summary>
        /// Tells the session recorder what this peer is. The recorder references nothing in the
        /// party layer on purpose (NetSessionRecorder.cs, "DEPENDENCY DIRECTION"), so the one
        /// place that already wires the network diagnostics answers for it. Read on demand -
        /// when a record is built - never per frame.
        /// </summary>
        void InstallNetSessionProviders()
        {
            NetSessionRecorder.OfflineProvider = () => gameData != null && gameData.IsOfflineSession;
            NetSessionRecorder.DeviceOnlineProvider = () =>
                Application.internetReachability != NetworkReachability.NotReachable;
            NetSessionRecorder.RoleProvider = () =>
            {
                if (gameData != null && gameData.IsOfflineSession) return "offline";
                var nm = Unity.Netcode.NetworkManager.Singleton;
                if (nm == null || !nm.IsListening) return "none";
                if (nm.IsHost) return "host";
                if (nm.IsServer) return "server";
                return hostConnectionData != null && hostConnectionData.IsSpectating ? "spectator" : "client";
            };
        }
        void StopNetworkMonitor() => networkMonitor?.StopMonitoring();
        void StartAuthentication() => authenticationServiceFacade?.StartAuthentication();

        void ConfigureGameData()
        {
            if (!gameData)
            {
                Debug.LogError("[AppManager] gameData is not assigned - cannot configure game data.");
                return;
            }

            gameData.ResetAllData();

            // Set sane defaults for the menu scene.
            gameData.SelectedPlayerCount.Value = 1;
            gameData.selectedVesselClass.Value = VesselClassType.Squirrel;
            gameData.SelectedIntensity.Value = 1;
        }

        #endregion

        #region Logging

        void Log(string message)
        {
            if (_bootstrapConfig == null || _bootstrapConfig.VerboseLogging)
                CSDebug.LogVerbose(CSLogChannel.Boot, $"[AppManager] {message}");
        }

        #endregion

        #region Static Safety Net

        /// <summary>
        /// Ensures the Bootstrap scene has loaded in standalone builds.
        /// In the editor, the existing SceneBootstrapper handles this via InitializeOnLoad.
        /// </summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void EnsureBootstrapOnStartup()
        {
            // Reset between domain reloads in the editor. The two static events are nulled too:
            // with domain reload disabled they otherwise carry last session's subscribers (the
            // edit-mode tests re-subscribe per [SetUp], so nulling costs them nothing).
            _hasBootstrapped = false;
            OnBootstrapComplete = null;
            OnBootstrapFailed = null;
        }

        /// <summary>
        /// Auto-creates the bootstrap flow objects in the Bootstrap scene when they
        /// are not already placed in the scene hierarchy. This bridges the gap between
        /// the code-defined flow and scenes that haven't been manually updated yet.
        /// </summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void AutoCreateBootstrapFlow()
        {
            if (_hasBootstrapped) return;

            var activeScene = SceneManager.GetActiveScene();
            if (activeScene.buildIndex != 0) return;

            if (FindAnyObjectByType<AppManager>() != null) return;

            CSDebug.LogVerbose(CSLogChannel.Boot, "[AppManager] No AppManager found in Bootstrap scene. Auto-creating flow objects.");

            var go = new GameObject("[BootstrapFlow]");

            // SceneTransitionManager is added first so it is available when
            // AppManager resolves managers during Awake.
            go.AddComponent<SceneTransitionManager>();
            go.AddComponent<ApplicationLifecycleManager>();
            go.AddComponent<AppManager>();

            // AppManager.Awake() handles DontDestroyOnLoad.
        }

        #endregion
    }
}
