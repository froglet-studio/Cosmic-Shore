using System;
using System.Threading;
using System.Threading.Tasks;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Unity.Services.Core;
using Unity.Services.Core.Environments;
using Unity.Services.Authentication;
#if UNITY_EDITOR
using Unity.Multiplayer.PlayMode;
#endif

namespace CosmicShore.Core
{
    public class AuthenticationServiceFacade
    {
        /// <summary>
        /// True when Unity Services has finished initializing. UnityServices.State THROWS when
        /// read off the Unity thread, so the read is guarded rather than assumed - "not on the
        /// main thread" is answered as "not initialized", which routes the caller into the
        /// initialize path instead of past it.
        /// </summary>
        static bool ServicesInitialized
        {
            get
            {
                try
                {
                    return UnityServices.State == ServicesInitializationState.Initialized;
                }
                catch (Exception)
                {
                    return false;
                }
            }
        }

        /// <summary>
        /// The SDK singleton, or null when Unity Services has not finished initializing.
        ///
        /// AuthenticationService.Instance THROWS ServicesInitializationException before
        /// initialization - it never returns null - so every `Instance != null` test in this
        /// file was dead code that threw instead of taking its own guarded branch. That matters
        /// on more than a cold boot: [RuntimeInitializeOnLoadMethod] ResetStaticsOnLoad() nulls
        /// the SDK singleton on EVERY entry into play mode, including under this project's
        /// disabled domain reload, so the second Play of an editor session starts here.
        /// Verified against com.unity.services.authentication 3.6.1.
        /// </summary>
        static bool TryGetAuthService(out IAuthenticationService service)
        {
            try
            {
                service = AuthenticationService.Instance;
            }
            catch (Exception)
            {
                service = null;
            }

            return service != null;
        }

        public bool IsSignedIn =>
            TryGetAuthService(out var svc) && HasLiveSession(svc);

        /// <summary>
        /// True when the SDK holds a session it can still use. The SDK's own <c>IsSignedIn</c> stays TRUE after its
        /// session expires (com.unity.services.authentication 3.7.3: Authorized, Refreshing or Expired), with the
        /// access token already cleared, and the SDK never refreshes an expired session by itself. Every "already
        /// signed in" fast path in this file asked <c>IsSignedIn</c>, so a sign-in asked for after an expiry was
        /// answered "already signed in" and announced without one request sent. Bug hunt 2026-12-27.
        /// </summary>
        internal static bool HasLiveSession(bool sdkSignedIn, bool sdkExpired) => sdkSignedIn && !sdkExpired;

        static bool HasLiveSession(IAuthenticationService svc) => HasLiveSession(svc.IsSignedIn, svc.IsExpired);

        public string PlayerId =>
            TryGetAuthService(out var svc) && HasLiveSession(svc) ? svc.PlayerId : string.Empty;

        public bool SessionTokenExists =>
            TryGetAuthService(out var svc) && svc.SessionTokenExists;

        readonly AuthenticationDataVariable _authenticationDataVariable;
        readonly bool _allowLog;

        /// <summary>
        /// The instance currently wired to <c>AuthenticationService.Instance</c>'s own events
        /// (SignedIn/SignInFailed/SignedOut/Expired). <c>_eventsWired</c> below only stops THIS
        /// instance re-wiring itself; it does nothing for a second instance, and with Domain
        /// Reload + Scene Reload both off a Bootstrap re-entry constructs exactly that - a
        /// fresh facade whose own <c>_eventsWired</c> starts false, wiring 4 more handlers onto
        /// the SAME SDK-owned event the previous instance is still subscribed to. This is the
        /// same defect class the constructor comment on <see cref="ResetRuntimeState"/> already
        /// fixes for the SOAP mirror, and the one confirmed via production PostHog data on
        /// AnalyticsServiceFacade. A double sign-in event would double-trigger everything
        /// downstream of OnSignedIn (HostConnectionService, UGSDataService, PlayerDataService,
        /// MultiplayerSetup).
        /// </summary>
        static AuthenticationServiceFacade _liveInstance;

        AuthenticationData authenticationData => _authenticationDataVariable.Value;

        bool _startupAttempted;
        bool _eventsWired;
        bool _successNotified;
        Task _initTask;

        /// <summary>
        /// The one in-flight anonymous sign-in, shared by every caller - the sign-in twin of
        /// <see cref="_initTask"/>.
        /// </summary>
        Task _signInTask;

        /// <summary>
        /// True while a platform sign-in (Steam, Game Center; PlatformSignIn) is being tried. A refused attempt falls
        /// back to anonymous, so the SDK's SignInFailed for it is not a failed sign-in and is not reported as one.
        /// Read on the SDK's thread.
        /// </summary>
        volatile bool _steamAttemptInFlight;

        /// <summary>The facade every container of this Play hands out. See <see cref="Shared"/>.</summary>
        static AuthenticationServiceFacade s_shared;

        /// <summary>
        /// The ONE facade of this Play, however many DI containers ask for it. Bindings resolve through here,
        /// never through the constructor.
        ///
        /// <para>
        /// AppManager's bindings are installed twice: into Reflex's root container (AppManager.prefab is a root
        /// scope, installed from the prefab asset) and into the Bootstrap scene's container (the prefab's instance
        /// in Bootstrap.unity carries a ContainerScope). A "singleton" factory is single per container, so
        /// AppManager got one facade and every later scene got another. AppManager's facade started the boot
        /// sign-in; the Authentication scene's facade had no <see cref="_signInTask"/> to join, so when it asked
        /// while that sign-in was still in flight it issued a second <c>SignInAnonymouslyAsync</c>. The SDK
        /// refused it ("The player is already signing in") and the facade stamped Failed over a sign-in that
        /// then succeeded. When the first sign-in had already landed, the second facade raised OnSignedIn a
        /// second time instead (its own success latch was clear). Docs/Multiplayer/BUGS.md, "already signing in".
        /// </para>
        /// </summary>
        public static AuthenticationServiceFacade Shared(AuthenticationDataVariable authenticationDataVariable, bool allowLog)
        {
            if (s_shared == null || s_shared._authenticationDataVariable != authenticationDataVariable)
                s_shared = new AuthenticationServiceFacade(authenticationDataVariable, allowLog);

            return s_shared;
        }

        /// <summary>A new Play builds its own facade (the project enters Play without a domain reload).</summary>
        [UnityEngine.RuntimeInitializeOnLoadMethod(UnityEngine.RuntimeInitializeLoadType.SubsystemRegistration)]
        internal static void ResetShared() => s_shared = null;

        /// <summary>True while the one shared sign-in is running. A caller that sees this joins it.</summary>
        internal bool SignInInFlight => _signInTask is { IsCompleted: false };

        public AuthenticationServiceFacade(AuthenticationDataVariable authenticationDataVariable, bool allowLog)
        {
            _authenticationDataVariable = authenticationDataVariable;
            _allowLog = allowLog;

            // Must run before anything wires an event - see _liveInstance.
            _liveInstance?.Unsubscribe();
            _liveInstance = this;

            // State / IsSignedIn / PlayerId are plain auto-properties on a class held by a
            // ScriptableObject, so Unity does not serialize them and SOAP never resets them.
            // With Enter Play Mode Options disabling domain reload (this project does), that
            // object survives play-mode exit and the NEXT session starts holding the LAST
            // session's SignedIn - which made EnsureInitializedAsync short-circuit and
            // UnityServices.InitializeAsync never run. This facade is the single writer, so
            // it resets at construction. CLAUDE.md, SOAP anti-patterns.
            ResetRuntimeState();
        }

        /// <summary>Clears the runtime mirror without raising anything.</summary>
        void ResetRuntimeState()
        {
            var data = _authenticationDataVariable != null ? _authenticationDataVariable.Value : null;
            if (data == null)
                return;

            data.State = AuthenticationData.AuthState.NotInitialized;
            data.IsSignedIn = false;
            data.PlayerId = string.Empty;
        }

        /// <summary>
        /// Kicks off initialization, and the sign-in when there is one to do on its own: a saved session, the platform's
        /// own sign-in, or a run with nobody at the keyboard (<see cref="BootSignsIn"/>).
        /// Safe to call from AppManager.Start() as fire-and-forget.
        ///
        /// <para>With none of those it stops after initializing. It used to create a guest here, before the
        /// Authentication scene had loaded, so the sign-in window (username and password, Play as guest) never showed:
        /// a new player could not choose, and a player who signed out to use a username came back as yet another
        /// guest.</para>
        /// </summary>
        public async void StartAuthentication()
        {
            if (_startupAttempted)
                return;

            _startupAttempted = true;

            try
            {
                await EnsureInitializedAsync();
                if (!BootSignsIn(SessionTokenExists, PlatformSignIn.IsEnabled, IsUnattendedRun))
                {
                    Log("No saved session - the sign-in window asks the player.");
                    return;
                }
                await EnsureSignedInAnonymouslyAsync();
            }
            catch (Exception e)
            {
                OnSignInFailed(e);
            }
        }

        /// <summary>Whether the boot signs in without asking. False leaves it to the sign-in window.</summary>
        internal static bool BootSignsIn(bool savedSession, bool platformSignIn, bool unattended) =>
            savedSession || platformSignIn || unattended;

        /// <summary>An automatic multiplayer run (-csMpAutoHost / -csMpAutoJoin): nobody is there to press Play as guest.</summary>
        static bool IsUnattendedRun
        {
            get
            {
#if UNITY_EDITOR || DEVELOPMENT_BUILD
                var autoArgs = CosmicShore.Gameplay.MultiplayerAutoPilot.Args;
                return autoArgs != null && autoArgs.IsActive;
#else
                return false;
#endif
            }
        }

        /// <summary>
        /// Initializes Unity Services and wires auth events.
        /// Coalesces concurrent callers into a single initialization attempt.
        /// </summary>
        public Task EnsureInitializedAsync()
        {
            // Asked of the SDK, never of our own mirror. The mirror is a REPORT of this state
            // and can disagree with it - it survives a play-mode exit under fast enter-play-mode,
            // and a raise that threw can leave it stale mid-session - and when it does, this
            // guard skips the one call that makes AuthenticationService.Instance exist. Reconcile
            // with independently readable state rather than trusting the mirror (the same rule
            // AnalyticsServiceFacade records for its _signedIn latch).
            if (ServicesInitialized)
            {
                // Short-circuiting must not skip the event wiring: SignedIn / SignInFailed /
                // Expired are how a sign-in that completes OUTSIDE our own await is heard at all.
                WireAuthEventsOnce();

                if (authenticationData.State == AuthenticationData.AuthState.NotInitialized)
                    authenticationData.State = AuthenticationData.AuthState.Ready;

                return Task.CompletedTask;
            }

            if (_initTask != null && !_initTask.IsCompleted)
                return _initTask;

            _initTask = InitializeCore();
            return _initTask;
        }

        async Task InitializeCore()
        {
            authenticationData.State = AuthenticationData.AuthState.Initializing;
            Log("Initializing Unity Services...");

            // Marshalled back to the MAIN THREAD: everything after this line writes the SOAP
            // mirror and (downstream of sign-in) raises OnSignedIn, whose listeners instantiate
            // NetworkManager, load cloud data and touch ScriptableObjects. SOAP raises inline,
            // so an off-thread continuation surfaces as EnsureRunningOnMainThread inside a
            // listener - swallowed by the async-void catch, leaving sign-in silently unfinished.
            // Docs/THREADING.md.
            //
            // The UGS environment comes from the build stamp: release players talk to production,
            // development builds and the Editor to development, unless the pipeline named one
            // (BuildStamp.ResolveUgsEnvironment, Docs/LAUNCH/BUILD_STAMP.md). This is the ONLY
            // UnityServices.InitializeAsync in the game; every other service rides on it.
            var stamp = BuildStamp.Current;
            CSDebug.LogVerbose(CSLogChannel.Boot,
                $"[Auth] UGS environment '{stamp.ugsEnvironment}' (build {BuildStamp.Describe(stamp)}).");
            var options = new InitializationOptions().SetEnvironmentName(stamp.ugsEnvironment);
            await UnityServices.InitializeAsync(options).AsMainThread();
            SwitchMppmProfileIfNeeded();
            WireAuthEventsOnce();

            authenticationData.State = AuthenticationData.AuthState.Ready;
            Log("Unity Services initialized.");
        }

        /// <summary>
        /// Signs in anonymously if not already signed in.
        /// Uses cached session token when available for silent re-authentication.
        ///
        /// <para>
        /// Concurrent callers COALESCE onto one attempt, exactly as
        /// <see cref="EnsureInitializedAsync"/> coalesces initialization - and for a reason that
        /// really happens: <see cref="StartAuthentication"/> is fired by AppManager and never
        /// awaited, while the Authentication scene loads on its own splash timer and asks again
        /// a moment later. Those are two independent clocks, so on a slow UGS round trip the
        /// scene wins. The SDK refuses a second concurrent sign-in
        /// (<c>ClientInvalidUserState</c> - "already signing in"), the caller reads that refusal
        /// as "there is no session", and the boot walks into its not-signed-in branch while the
        /// FIRST attempt is a heartbeat from succeeding. Joining the in-flight attempt is what
        /// makes the answer true.
        /// </para>
        /// </summary>
        public async Task EnsureSignedInAnonymouslyAsync()
        {
            await EnsureInitializedAsync();

            if (!TryGetAuthService(out var svc))
            {
                OnSignInFailed("AuthenticationService is unavailable after initialization.");
                return;
            }

            if (HasLiveSession(svc))
            {
                Log($"Already signed in. PlayerId={svc.PlayerId}");
                OnSignInSuccess();
                return;
            }

            await SharedSignInAsync();
        }

        /// <summary>
        /// Returns the anonymous sign-in already in flight, or starts one. Every caller that
        /// joins observes the same outcome and the same single OnSignedIn / OnSignInFailed raise.
        /// </summary>
        Task SharedSignInAsync()
        {
            if (SignInInFlight)
                return _signInTask;

            _signInTask = SignInAnonymouslyCore();
            return _signInTask;
        }

        /// <summary>
        /// The actual sign-in. Deliberately never throws - every exit routes through
        /// <see cref="OnSignInSuccess"/> or <see cref="OnSignInFailed"/> - so a caller that
        /// merely JOINED it does not have to own a failure it did not start.
        /// </summary>
        async Task SignInAnonymouslyCore()
        {
            if (!TryGetAuthService(out var svc))
            {
                OnSignInFailed("AuthenticationService is unavailable after initialization.");
                return;
            }

            if (HasLiveSession(svc))
            {
                OnSignInSuccess();
                return;
            }

            authenticationData.State = AuthenticationData.AuthState.SigningIn;

            // Steam on PC, Game Center on iOS (fair play, Threat Board T1; PlatformSignIn): with no cached session,
            // sign in WITH the platform so a reinstall lands on the same account; with one, resume it anonymously
            // and link the platform afterwards.
            bool platform = PlatformSignIn.IsEnabled;
            bool resumingCachedSession = svc.SessionTokenExists;
            Log($"Signing in... (SessionTokenExists={resumingCachedSession}, Platform={platform})");

            try
            {
                bool signedInWithPlatform = false;
                if (platform && !resumingCachedSession)
                {
                    _steamAttemptInFlight = true;
                    try { signedInWithPlatform = await PlatformSignIn.TrySignInAsync(svc); }
                    finally { _steamAttemptInFlight = false; }
                }

                if (!signedInWithPlatform)
                    await svc.SignInAnonymouslyAsync().AsMainThread();
            }
            catch (Exception e)
            {
                OnSignInFailed(e);
                return;
            }

            // Deliberately OUTSIDE the try. OnSignInSuccess raises OnSignedIn inline, so a
            // throwing LISTENER used to be caught here and reported as a sign-in failure -
            // flipping the state to Failed on a session that had in fact signed in, and taking
            // the rest of the listener chain down with it.
            OnSignInSuccess();

            if (platform && resumingCachedSession)
                PlatformSignIn.LinkInBackground(svc);
        }

        /// <summary>How many times in a row this launch could not restore the saved session. UGS drops the saved token
        /// only when the token itself is invalid; every other refusal keeps it and can repeat for good.</summary>
        public int SessionRestoreFailures { get; private set; }

        /// <summary>
        /// Attempts to restore a cached session without showing UI.
        /// Returns true if the user is now signed in.
        ///
        /// <para>
        /// The session token decides only whether to START a sign-in - never whether to WAIT for
        /// one. An attempt fired by <see cref="StartAuthentication"/> may still be in flight, and
        /// this method used to issue a competing <c>SignInAnonymouslyAsync</c> against it: the
        /// SDK refused the second call, the catch below stamped
        /// <see cref="AuthenticationData.AuthState.Failed"/> over a sign-in that was in fact
        /// succeeding, and the caller was told there is no session. Join the attempt instead and
        /// report what is actually true once it lands.
        /// </para>
        /// </summary>
        public async Task<bool> TrySignInCachedAsync()
        {
            bool? signedIn = await RestoreSavedSessionAsync();
            if (signedIn == null)
                return false;

            SessionRestoreFailures = signedIn.Value ? 0 : SessionRestoreFailures + 1;
            return signedIn.Value;
        }

        /// <summary>
        /// Signs in again with the saved session after the SDK's session expired, without UI. True when the player
        /// is signed in afterwards, false when the try failed, null when there was nothing to try: with no saved
        /// session it does nothing, a new guest is never made here.
        ///
        /// <para>It is <see cref="TrySignInCachedAsync"/> without the launch's restore-failure count, which belongs
        /// to the sign-in window's decisions at boot. <see cref="ExpiredSessionSignIn"/> decides WHEN this runs: a
        /// sign-in raises <c>OnSignedIn</c> again, and in a game scene that re-runs the multiplayer setup.</para>
        /// </summary>
        public Task<bool?> SignInAgainAfterExpiryAsync() => RestoreSavedSessionAsync();

        /// <summary>Null when there was nothing to try (no service, no saved session and no sign-in in flight).</summary>
        async Task<bool?> RestoreSavedSessionAsync()
        {
            await EnsureInitializedAsync();

            if (!TryGetAuthService(out var svc))
                return null;

            if (HasLiveSession(svc))
            {
                OnSignInSuccess();
                return true;
            }

            bool signInInFlight = SignInInFlight;
            if (!signInInFlight && !svc.SessionTokenExists)
                return null;

            Log(signInInFlight
                ? "A sign-in is already in flight - joining it instead of starting a second one."
                : "Attempting cached session sign-in...");

            // SharedSignInAsync owns the state writes and the success/failure raise, and never
            // throws - so there is no second AuthState.Failed to stamp here.
            await SharedSignInAsync();

            return TryGetAuthService(out var afterSignIn) && HasLiveSession(afterSignIn);
        }

        public void SignOut(bool clearSessionToken = false)
        {
            if (!TryGetAuthService(out var svc))
                return;

            try
            {
                svc.SignOut();

                if (clearSessionToken)
                    svc.ClearSessionToken();

                OnSignedOut("Manual SignOut invoked.");
            }
            catch (Exception e)
            {
                Log($"SignOut threw exception: {e}");
                OnSignedOut("Manual SignOut invoked (exception occurred).");
            }
        }

        /// <summary>
        /// Allows the caller to reset the startup guard so authentication
        /// can be re-attempted after a failure or sign-out.
        /// </summary>
        public void ResetStartupState()
        {
            _startupAttempted = false;

            // Only FINISHED attempts are forgotten. An attempt still in flight stays joinable: forgetting it
            // would let the next caller start a second SDK sign-in beside it, which the SDK refuses
            // ("already signing in") and which was then reported as a failed sign-in.
            if (_initTask is { IsCompleted: true }) _initTask = null;
            if (!SignInInFlight) _signInTask = null;
        }

        /// <summary>
        /// Full reset for the RECONNECT flow (<see cref="ReconnectService"/>): re-arms the
        /// startup guard AND clears the success latch, so a subsequent successful sign-in
        /// raises <c>OnSignedIn</c> again.
        ///
        /// <para>
        /// That raise is the trunk the whole online stack hangs off - HostConnectionService's
        /// lobby + Relay session, UGSDataService's cloud load, MultiplayerSetup's host wiring.
        /// <see cref="ResetStartupState"/> alone leaves <c>_successNotified</c> latched from a
        /// prior session, so a reconnect that signs in successfully would go silent and
        /// nothing downstream would ever start. Auth events stay wired
        /// (<c>_eventsWired</c>) - they are idempotent SDK subscriptions, not session state.
        /// </para>
        /// </summary>
        public void ResetForReconnect()
        {
            ResetStartupState();
            _successNotified = false;

            // State is deliberately NOT reset - it would defeat the IsSignedIn fast path the
            // auth scene relies on to re-announce a still-live session. (Re-initialization is
            // no longer a risk either way: EnsureInitializedAsync asks UnityServices.State
            // rather than this mirror.) Clearing the success latch is the whole job: it is
            // what lets the next sign-in - or the fast path over an existing one - raise
            // OnSignedIn again.
            Log("Reset for reconnect - OnSignedIn will re-raise on the next sign-in.");
        }

        // Provider stubs for future platform sign-in. Kept on purpose (Shombith, 2026-11-29): the sign-in UI stays, and
        // the buttons of providers that are not switched on are locked (SignInProvidersSO.showUnavailableAsLocked).
        // These do nothing; the real sign-ins are System/Steam/SteamSignIn.cs, System/PlatformSignIn/ and, for the
        // Google button, System/Systems/Authentication/GooglePlatformSignIn.cs.
        public Task SignInWithGoogleAsync(string idToken) => Task.CompletedTask;
        public Task SignInWithAppleAsync(string identityToken) => Task.CompletedTask;
        public Task SignInWithFacebookAsync(string accessToken) => Task.CompletedTask;
        public Task SignInWithSteamAsync(string steamSessionTicket) => Task.CompletedTask;
        public Task SignInWithUnityPlayerAccountAsync(string token) => Task.CompletedTask;
        public Task LinkWithGoogleAsync(string idToken) => Task.CompletedTask;
        public Task LinkWithAppleAsync(string identityToken) => Task.CompletedTask;
        public Task LinkWithFacebookAsync(string accessToken) => Task.CompletedTask;
        public Task LinkWithSteamAsync(string steamSessionTicket) => Task.CompletedTask;

        // ──────────────────────────────────────────────
        //  MPPM Profile Isolation
        // ──────────────────────────────────────────────

        /// <summary>
        /// When running as an MPPM virtual player, switches to a tag-based
        /// auth profile so each editor instance gets its own UGS identity.
        /// Must be called after InitializeAsync() but before SignInAnonymouslyAsync().
        /// </summary>
        void SwitchMppmProfileIfNeeded()
        {
#if UNITY_EDITOR || DEVELOPMENT_BUILD
            // A standalone development player launched with -csMpProfile (MultiplayerAutoArgs) names its own
            // profile, so two players on one PC are two UGS players. It wins over the MPPM tags below.
            var autoArgs = CosmicShore.Gameplay.MultiplayerAutoPilot.Args;
            if (autoArgs != null && !string.IsNullOrEmpty(autoArgs.Profile))
            {
                if (TryGetAuthService(out var autoSvc))
                {
                    autoSvc.SwitchProfile(autoArgs.Profile);
                    Log($"Command line: switched to auth profile '{autoArgs.Profile}'.");
                }
                return;
            }
#endif
#if UNITY_EDITOR
            if (CurrentPlayer.IsMainEditor)
                return;

            var tags = CurrentPlayer.Tags;
            var profileName = tags != null && tags.Count > 0
                ? $"mppm-{string.Join("-", tags)}"
                : "mppm-clone";

            if (!TryGetAuthService(out var svc))
                return;

            svc.SwitchProfile(profileName);
            Log($"MPPM: Switched to auth profile '{profileName}'.");
#endif
        }

        // ──────────────────────────────────────────────
        //  UGS Auth Event Wiring
        // ──────────────────────────────────────────────

        void WireAuthEventsOnce()
        {
            if (_eventsWired)
                return;

            if (!TryGetAuthService(out var svc))
                return;

            _eventsWired = true;

            // Named handlers rather than inline lambdas: Unsubscribe() below needs the exact
            // same delegate it subscribed with, which a freshly-written lambda expression at
            // the unsubscribe site is not guaranteed to match.
            //
            // Every one of these handlers writes the SOAP mirror and raises a SOAP event, which
            // runs its listeners INLINE. The SDK raises them on whatever thread finished the
            // request, so they are marshalled first. Docs/THREADING.md.
            svc.SignedIn += HandleSdkSignedIn;
            svc.SignInFailed += HandleSdkSignInFailed;
            svc.SignedOut += HandleSdkSignedOut;
            svc.Expired += HandleSdkExpired;
        }

        void HandleSdkSignedIn() => OnMainThread(OnSignInSuccess);

        void HandleSdkSignInFailed(RequestFailedException ex)
        {
            if (_steamAttemptInFlight)
                return; // the anonymous fallback follows; SteamSignIn logs the refusal
            OnMainThread(() => OnSignInFailed(ex));
        }

        void HandleSdkSignedOut() => OnMainThread(() => OnSignedOut("Auth event: SignedOut"));

        void HandleSdkExpired() => OnMainThread(() => OnSignedOut("Auth event: Session Expired", expired: true));

        /// <summary>Mirror image of <see cref="WireAuthEventsOnce"/>. See <see cref="_liveInstance"/>.</summary>
        void Unsubscribe()
        {
            if (!_eventsWired)
                return;

            if (!TryGetAuthService(out var svc))
                return;

            svc.SignedIn -= HandleSdkSignedIn;
            svc.SignInFailed -= HandleSdkSignInFailed;
            svc.SignedOut -= HandleSdkSignedOut;
            svc.Expired -= HandleSdkExpired;
        }

        /// <summary>
        /// Runs <paramref name="action"/> on the main thread - immediately when already there,
        /// so the common case keeps its synchronous ordering.
        /// </summary>
        static async void OnMainThread(Action action)
        {
            try
            {
                if (!MainThreadDispatcher.IsOnMainThread)
                    await MainThreadDispatcher.SwitchToMainThreadAsync();

                action();
            }
            catch (Exception e)
            {
                CSDebug.LogError($"[UGS Auth] Auth event handler threw: {e}");
            }
        }

        // ──────────────────────────────────────────────
        //  Centralized State + SOAP Event Helpers
        // ──────────────────────────────────────────────

        void OnSignInSuccess()
        {
            if (!TryGetAuthService(out var svc))
            {
                OnSignInFailed("OnSignInSuccess called but AuthenticationService is unavailable.");
                return;
            }

            // Prevent double-raising (await completion + SignedIn event)
            if (_successNotified && authenticationData.State == AuthenticationData.AuthState.SignedIn)
                return;

            _successNotified = true;

            authenticationData.State = AuthenticationData.AuthState.SignedIn;
            authenticationData.IsSignedIn = true;
            authenticationData.PlayerId = svc.PlayerId;

            Log($"Sign-in complete. PlayerId={svc.PlayerId}");
            authenticationData.OnSignedIn?.Raise();
        }

        void OnSignInFailed(Exception e)
        {
            authenticationData.State = AuthenticationData.AuthState.Failed;
            authenticationData.IsSignedIn = false;
            authenticationData.PlayerId = string.Empty;

            LogFailure($"Sign-in failed: {e}");
            authenticationData.OnSignInFailed?.Raise();
        }

        void OnSignInFailed(string reason)
        {
            authenticationData.State = AuthenticationData.AuthState.Failed;
            authenticationData.IsSignedIn = false;
            authenticationData.PlayerId = string.Empty;

            LogFailure($"Sign-in failed: {reason}");
            authenticationData.OnSignInFailed?.Raise();
        }

        /// <summary>
        /// Raised on the main thread after the mirror says signed out and <c>OnSignedOut</c> has been raised. True
        /// when the SDK's session EXPIRED (the player did not sign out, and the saved session can sign in again);
        /// false for a sign-out. <see cref="ExpiredSessionSignIn"/> is the listener.
        /// </summary>
        public event Action<bool> SessionEnded;

        void OnSignedOut(string reason, bool expired = false)
        {
            _successNotified = false;

            authenticationData.State = AuthenticationData.AuthState.Ready;
            authenticationData.IsSignedIn = false;
            authenticationData.PlayerId = string.Empty;

            Log(reason);
            authenticationData.OnSignedOut?.Raise();
            SessionEnded?.Invoke(expired);
        }

        void Log(string msg)
        {
            if (_allowLog)
                CSDebug.LogVerbose(CSLogChannel.Boot, $"[UGS Auth] {msg}");
        }

        /// <summary>
        /// A sign-in failure is NEVER gated on the verbose flag. Everything downstream of
        /// OnSignedIn - cloud data, the presence lobby, the Relay session, analytics - simply
        /// waits when sign-in does not complete, so the only symptom is a boot that sits there.
        /// The one component that knows why has to say so unprompted.
        /// </summary>
        static void LogFailure(string msg) => CSDebug.LogWarning($"[UGS Auth] {msg}");
    }
}
