using System;
using System.Threading;
using System.Threading.Tasks;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Reflex.Attributes;
using TMPro;
using Unity.Netcode;
using Unity.Services.Authentication;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace CosmicShore.Core
{
    /// <summary>
    /// Controls the authentication scene UI flow.
    ///
    /// On Start:
    ///   1. Checks if the user is already signed in (cached session from Bootstrap).
    ///   2. If signed in, auto-skips to the main menu.
    ///   3. Otherwise, shows the auth panel for guest login / username setup.
    ///
    /// Auth state is read from the <see cref="AuthenticationDataVariable"/> SOAP asset.
    /// Sign-in is performed via the DI-provided <see cref="AuthenticationServiceFacade"/>.
    /// Uses SceneTransitionManager for fade transitions when available.
    /// </summary>
    public class AuthenticationSceneController : MonoBehaviour
    {
        [Header("Words (empty shows nothing)")]
        [Tooltip("Under the pilot-name field when the name could not be set. {error} is the reason.")]
        [SerializeField] string usernameFailedLine = "Failed to set username: {error}";
        [Tooltip("The status line while the player is being signed in.")]
        [SerializeField] string signingInLine = "Signing in…";
        [Tooltip("The status line when there is no connection and the game starts offline.")]
        [SerializeField] string offlineLine = "No connection. Starting offline…";
        [Tooltip("The status line while the signed-in player's profile loads.")]
        [SerializeField] string loadingProfileLine = "Loading profile…";

        [Header("Panels")]
        [SerializeField] private GameObject authPanel;
        [SerializeField] private GameObject usernameSetupPanel;

        [Header("Boot Status SOAP")]
        [Tooltip("Raised to drive the BootStatusPanel surface (status text + retry button).")]
        [SerializeField] private ScriptableEventBootStatusRequest bootStatusEvent;

        [Header("Guest Login")]
        [SerializeField] private Button guestLoginButton;
        [SerializeField] private TMP_Text statusText;

        [Header("Platform sign-in (Rev 9, Docs/MENU_REDESIGN_B.md §54)")]
        [Tooltip("The auth window's chooser: the platform's provider buttons, the waiting / failed face and the " +
                 "signed-in-for-you card. Empty: the panel offers Play as guest only, as before.")]
        [SerializeField] private SignInChooser signInChooser;

        [Header("Username Setup")]
        [SerializeField] private TMP_InputField usernameInputField;
        [SerializeField] private Button confirmUsernameButton;
        [SerializeField] private TMP_Text usernameStatusText;

        [Header("Timeouts")]
        [SerializeField, Tooltip("Seconds before the boot notes that a saved session is still signing in. The sign-in window waits for that attempt either way (bounded by the safety timeout), so a signed-in player never sees it.")]
        private float cachedAuthTimeout = 3f;

        [SerializeField, Tooltip("Seconds to wait for PlayerDataService init after auth.")]
        private float playerDataTimeout = 5f;

        [SerializeField, Tooltip("Hard safety timeout on signing in - force-navigates to main menu if it hangs. Loading the profile after it has its own (Player Data Timeout).")]
        private float safetyTimeout = 10f;

        [SerializeField, Tooltip("Seconds to wait per attempt for HostConnectionService to start the Relay host (minimum 15s). Three attempts are made before giving up.")]
        private float networkHostTimeout = 15f;

        [SerializeField, Tooltip("Seconds the offline notice stays on screen before continuing to the main menu, so the player reads why they are not signed in.")]
        private float offlineNoticeDwell = 2f;

        [Inject] private AuthenticationServiceFacade _facade;
        [Inject] private AuthenticationDataVariable _authDataVariable;
        [Inject] private PlayerDataService _playerDataService;
        [Inject] private SceneNameListSO _sceneNames;
        [Inject] private SceneTransitionManager _sceneTransitionManager;
        [Inject] private ApplicationStateMachine _appStateMachine;
        [Inject] private HostConnectionDataSO _connectionData;
        [Inject] private OfflineModeService _offlineMode;
        [Inject] private IPlatformSignIn _platformSignIn;

        CancellationTokenSource _cts;
        CancellationTokenSource _providerCts;
        bool _navigated;

        /// <summary>
        /// True once the flow has deliberately stopped on a surface the player must act on
        /// (the guest-login panel, or username entry). It is what tells a legitimate "waiting
        /// for a human" apart from a stall, and it is cleared the moment they act - or the
        /// moment a sign-in lands underneath them.
        /// </summary>
        bool _awaitingPlayerInput;

        bool _signedInSubscribed;

        /// <summary>When (realtimeSinceStartup) the boot gives up on the flow. Pushed back once signed in.</summary>
        float _safetyDeadline;

        /// <summary>The boot decided there is no session to be had now: the menu starts offline without waiting for Relay.</summary>
        bool _startOffline;

        /// <summary>Play as guest presses that ended with no session. The second one starts the game offline.</summary>
        int _guestFailures;
        const int GuestFailuresBeforeOffline = 2;

        AuthenticationData AuthData => _authDataVariable?.Value;

        // ──────────────────────────────────────────────
        //  Lifecycle
        // ──────────────────────────────────────────────

        void OnEnable()
        {
            _cts = new CancellationTokenSource();

            if (guestLoginButton)
                guestLoginButton.onClick.AddListener(OnGuestLoginClicked);

            if (confirmUsernameButton)
                confirmUsernameButton.onClick.AddListener(OnConfirmUsernameClicked);

            // Enter in the name field confirms it; it only left the field before.
            if (usernameInputField)
                usernameInputField.onSubmit.AddListener(OnUsernameSubmitted);

            if (signInChooser)
            {
                signInChooser.ProviderChosen += OnProviderChosen;
                signInChooser.CancelRequested += CancelProviderSignIn;
                signInChooser.GuestRequested += OnGuestLoginClicked;
            }
        }

        void OnDisable()
        {
            UnsubscribeSignedIn();

            _cts?.Cancel();
            _cts?.Dispose();
            _cts = null;

            if (guestLoginButton)
                guestLoginButton.onClick.RemoveListener(OnGuestLoginClicked);

            if (confirmUsernameButton)
                confirmUsernameButton.onClick.RemoveListener(OnConfirmUsernameClicked);

            if (usernameInputField)
                usernameInputField.onSubmit.RemoveListener(OnUsernameSubmitted);

            if (signInChooser)
            {
                signInChooser.ProviderChosen -= OnProviderChosen;
                signInChooser.CancelRequested -= CancelProviderSignIn;
                signInChooser.GuestRequested -= OnGuestLoginClicked;
            }
            CancelProviderSignIn();
        }

        void Start()
        {
            ClearStatusMessages();

            // Subscribed here rather than in OnEnable: [Inject] fields are populated after
            // Awake and before Start, so _authDataVariable is still null in OnEnable.
            SubscribeSignedIn();

            if (signInChooser) signInChooser.Bind(_platformSignIn);

            RunAuthFlowAsync(_cts.Token).Forget();
        }

        // ──────────────────────────────────────────────
        //  Main Auth Flow
        // ──────────────────────────────────────────────

        async UniTaskVoid RunAuthFlowAsync(CancellationToken ct)
        {
            HideAllPanels();

            // The browser Toybox signs in to nothing (WebToybox): no cached session, no username
            // step, no Relay. Straight to the single-player local host and Menu_Main.
            if (WebToybox.IsBuild)
            {
                ShowLoading(WebToyboxLoadingText);
                if (!await WaitForWebAudioBanksAsync(ct)) return;
                NavigateToMainMenu();
                return;
            }

            ShowLoading(IsOffline ? offlineLine : signingInLine, BootStep.SigningIn);

            try
            {
                // The first-run privacy flow (age gate + consent) is a persistent overlay that
                // Bootstrap creates and does NOT block on, so on a fresh install it is still on
                // screen when this scene starts. Every clock below — cached sign-in, profile
                // load, the safety timeout — used to start ticking behind its scrim, and by
                // the time the player had typed a birth year the boot had already timed out
                // past the username panel and force-navigated to the menu. Wait for the
                // player first: nothing here is worth doing while they cannot see it.
                await WaitForPrivacyFlowAsync(ct);

                // Race the auth flow against a hard safety timeout. The deadline moves once the player is signed in
                // (HandlePostAuthFlowAsync): a slow profile load is not a server that cannot be reached, and cutting it
                // short skipped the pilot-name step for new players.
                // WhenAny returns the 0-based index of the first task to complete; the loser is cancelled, so a flow
                // that was timed out cannot open the sign-in window or the name step over the menu it is loading.
                using var flow = CancellationTokenSource.CreateLinkedTokenSource(ct);
                _safetyDeadline = Time.realtimeSinceStartup + safetyTimeout;
                int winnerIndex = await UniTask.WhenAny(
                    RunAuthFlowCoreAsync(flow.Token),
                    UniTask.WaitUntil(() => Time.realtimeSinceStartup >= _safetyDeadline, cancellationToken: flow.Token)
                );
                flow.Cancel();

                if (winnerIndex == 1 && !_navigated)
                {
                    CSDebug.LogWarning($"[AuthScene] Safety timeout reached after {safetyTimeout}s. Force-navigating to main menu.");
                    await ShowOfflineNoticeAsync(ct);
                    NavigateToMainMenu();
                }
                else if (winnerIndex == 0 && !_navigated && !_awaitingPlayerInput)
                {
                    // The core flow finishing is what retires the safety timeout above, so a
                    // finish that neither navigated nor left the player something to act on
                    // retires the only thing that was going to rescue the boot. Nothing here
                    // is expected to hit this today - it exists so that the next branch added
                    // to the flow cannot strand the boot silently.
                    CSDebug.LogWarning("[AuthScene] Auth flow finished without navigating and with no surface for the player. Force-navigating to main menu.");
                    NavigateToMainMenu();
                }
            }
            catch (OperationCanceledException) { /* scene destroyed - expected */ }
            catch (Exception ex)
            {
                CSDebug.LogWarning($"[AuthScene] Auth flow failed: {ex.Message}. Navigating to main menu.");
                await ShowOfflineNoticeAsync(ct);
                NavigateToMainMenu();
            }
        }

        /// <summary>
        /// Holds the boot while <see cref="PrivacyConsentOverlay"/> owns the screen. No timeout of
        /// its own, deliberately: the player is on a surface they have to act on, which is the
        /// one state the safety timeout must not rescue (a force-navigate mid-question is the
        /// bug). Resolves when the overlay finishes OR is destroyed, so a flow torn down by any
        /// other path can never strand the boot here.
        /// </summary>
        async UniTask WaitForPrivacyFlowAsync(CancellationToken ct)
        {
            var overlay = PrivacyConsentOverlay.Current;
            if (overlay == null) return;

            CSDebug.LogVerbose(CSLogChannel.Boot, "[AuthScene] Privacy flow (age gate / consent) is on screen - holding sign-in until the player answers.");
            ShowLoading("Waiting for you…");

            var done = new UniTaskCompletionSource();
            void Complete() => done.TrySetResult();
            overlay.OnPrivacyFlowCompleted += Complete;
            try
            {
                // Destroy() without Finish() would never raise the event; poll the instance
                // as the backstop so the wait cannot outlive the overlay. The overlay's own null test
                // matters: once destroyed, Current is null and Unity calls null equal to a destroyed overlay.
                while (!done.Task.Status.IsCompleted() && overlay != null && PrivacyConsentOverlay.Current == overlay)
                    await UniTask.Yield(PlayerLoopTiming.Update, ct);
            }
            finally
            {
                if (overlay != null) overlay.OnPrivacyFlowCompleted -= Complete;
            }

            CSDebug.LogVerbose(CSLogChannel.Boot, "[AuthScene] Privacy flow resolved - resuming sign-in.");
            ShowLoading(IsOffline ? offlineLine : signingInLine, BootStep.SigningIn);
        }

        async UniTask RunAuthFlowCoreAsync(CancellationToken ct)
        {
            // 1. Already signed in (from Bootstrap, or still signed in across a RECONNECT -
            //    coming back online never signs out).
            if (IsAlreadySignedIn())
            {
                CSDebug.LogVerbose(CSLogChannel.Boot, "[AuthScene] Already signed in. Auto-skipping sign-in.");

                // Re-announce it. This branch used to jump straight to the post-auth flow
                // without touching the facade, so OnSignedIn was never raised - and that event
                // is the trunk the entire online stack hangs off: HostConnectionService's
                // presence lobby + Relay session, UGSDataService's cloud load, and
                // MultiplayerSetup's Netcode wiring all subscribe to it and nothing else.
                // On a reconnect that meant no session was ever created, so the Relay wait
                // below timed out three times against an event nobody was going to fire.
                //
                // EnsureSignedInAnonymouslyAsync is the right call and not a redundant one: it
                // fast-paths on IsSignedIn with no network round-trip, and re-raises only when
                // the facade's success latch was cleared (ResetForReconnect). At boot the latch
                // is already set, so this is a no-op there.
                if (_facade != null)
                {
                    try
                    {
                        // .AsMainThread(), not .AsUniTask(): everything downstream of this
                        // (NavigateToMainMenu → PlayerPrefs, reachability, scene load) is
                        // main-thread-only. The fast path happens to complete synchronously
                        // today, but "it resumes inline" is exactly the assumption that put
                        // the reachability read on a timer thread above.
                        await _facade.EnsureSignedInAnonymouslyAsync().AsMainThread()
                            .AttachExternalCancellation(ct);
                    }
                    catch (OperationCanceledException) { throw; }
                    catch (Exception ex)
                    {
                        CSDebug.LogWarning($"[AuthScene] Re-announcing sign-in failed: {ex.Message}");
                    }
                }

                await HandlePostAuthFlowAsync(ct);
                return;
            }

            // 2. Try cached session sign-in with a timeout.
            if (_facade != null)
            {
                bool cached = await TrySignInCachedWithTimeoutAsync(ct);
                if (cached)
                {
                    CSDebug.LogVerbose(CSLogChannel.Boot, "[AuthScene] Cached session valid. Auto-skipping.");
                    await HandlePostAuthFlowAsync(ct);
                    return;
                }
            }

            // 3. Nobody to sign in, and asking would strand the player: the sign-in window has no way past it without a
            //    connection. Play offline when they chose to, when the device has no network, or the first time a
            //    saved session is still there but could not be restored. Coming back online after that asks: UGS drops the
            //    token only when the token is invalid, so any other lasting refusal would keep the player offline for good.
            if (StartsOfflineWithoutSession(_offlineMode is { OfflinePreferred: true }, IsOffline,
                                            _facade is { SessionTokenExists: true, SessionRestoreFailures: <= 1 }))
            {
                CSDebug.LogVerbose(CSLogChannel.Boot, "[AuthScene] No session and no way to get one now. Starting offline.");
                StartOffline();
                return;
            }

            // 4. No cached auth - show UI or auto-login.
            HideLoading();
            if (authPanel != null)
            {
                // The platform's silent provider first (Steam on PC signs the player in on its own); the
                // chooser appears only if it is not usable or does not produce a session.
                var silent = signInChooser ? signInChooser.SilentProvider : SignInProvider.None;
                if (silent != SignInProvider.None)
                    await RunPlatformSignInAsync(silent, true, ct);
                else
                    ShowAuthPanel();
            }
            else
            {
                CSDebug.LogWarning("[AuthScene] No auth panel in scene - attempting automatic anonymous sign-in.");
                await AttemptAutoSignInAsync(ct);
            }
        }

        /// <summary>
        /// Without a session: true starts the game offline, false asks the player to sign in.
        /// </summary>
        internal static bool StartsOfflineWithoutSession(bool offlinePreferred, bool deviceOffline, bool savedSessionNotRestored) =>
            offlinePreferred || deviceOffline || savedSessionNotRestored;

        /// <summary>To the menu on the offline local host. The offline notice explains it, unless the player chose it.</summary>
        void StartOffline()
        {
            _startOffline = true;
            NavigateToMainMenu();
        }

        // ──────────────────────────────────────────────
        //  Cached Auth
        // ──────────────────────────────────────────────

        bool IsAlreadySignedIn()
        {
            try
            {
                return AuthenticationService.Instance != null
                    && AuthenticationService.Instance.IsSignedIn;
            }
            catch
            {
                return false;
            }
        }

        async UniTask<bool> TrySignInCachedWithTimeoutAsync(CancellationToken ct)
        {
            try
            {
                // The facade answers false AT ONCE when there is no saved session, so an attempt still running after
                // the short wait is a saved session being restored. Giving up on it then showed the sign-in window to
                // a player who was signed in a moment later (and the late-sign-in net only took it away again after
                // it had been seen). So the short wait only decides whether to say so; the window waits for the
                // attempt, and the safety timeout in RunAuthFlowAsync still bounds the whole boot.
                var attempt = _facade.TrySignInCachedAsync();
                var first = await Task.WhenAny(attempt, Task.Delay(TimeSpan.FromSeconds(cachedAuthTimeout), ct)).AsMainThread();
                ct.ThrowIfCancellationRequested();
                if (first != attempt)
                    CSDebug.LogVerbose(CSLogChannel.Boot,
                        $"[AuthScene] Saved session still signing in after {cachedAuthTimeout}s - holding the sign-in window until it ends.");

                // .AsMainThread() inside the cancellation: the caller goes on to touch UI and PlayerPrefs (BH-1.3).
                return await attempt.AsMainThread().AttachExternalCancellation(ct);
            }
            catch (OperationCanceledException)
            {
                await MainThreadDispatcher.SwitchToMainThreadAsync();
                throw;   // only the scene leaving cancels now
            }
            catch (Exception ex)
            {
                await MainThreadDispatcher.SwitchToMainThreadAsync();
                CSDebug.LogWarning($"[AuthScene] Cached auth failed: {ex.Message}");
                return false;
            }
        }

        // ──────────────────────────────────────────────
        //  Auto Sign-In (no UI panel)
        // ──────────────────────────────────────────────

        async UniTask AttemptAutoSignInAsync(CancellationToken ct)
        {
            try
            {
                if (_facade != null)
                {
                    await _facade.EnsureSignedInAnonymouslyAsync().AsUniTask()
                        .AttachExternalCancellation(ct);

                    // The facade reports a failed sign-in through OnSignInFailed, it does not
                    // throw - so reaching here is not proof of a session (BH-1.4). Without this
                    // check the scene went on to wait out the whole profile timeout for a
                    // profile that was never going to load.
                    if (!_facade.IsSignedIn)
                    {
                        CSDebug.LogWarning("[AuthScene] Auto sign-in did not produce a session. Navigating to main menu.");
                        NavigateToMainMenu();
                        return;
                    }
                }

                await HandlePostAuthFlowAsync(ct);
            }
            catch (OperationCanceledException) { throw; }
            catch (Exception ex)
            {
                CSDebug.LogWarning($"[AuthScene] Auto sign-in failed: {ex.Message}. Navigating to main menu.");
                NavigateToMainMenu();
            }
        }

        // ──────────────────────────────────────────────
        //  Guest Login (button handler)
        // ──────────────────────────────────────────────

        void OnGuestLoginClicked()
        {
            OnGuestLoginAsync(_cts?.Token ?? CancellationToken.None).Forget();
        }

        async UniTaskVoid OnGuestLoginAsync(CancellationToken ct)
        {
            _awaitingPlayerInput = false;   // they acted - this is no longer a parked boot
            if (guestLoginButton) guestLoginButton.interactable = false;
            // The other ways in wait too: UGS refuses a second sign-in beside this one, which read as a wrong password.
            if (signInChooser) signInChooser.SetBusy(true);
            ClearStatusMessages();
            ShowLoading(signingInLine, BootStep.SigningIn);

            try
            {
                if (_facade != null)
                {
                    await _facade.EnsureSignedInAnonymouslyAsync().AsUniTask()
                        .AttachExternalCancellation(ct);

                    // Failure arrives through OnSignInFailed, not as an exception (BH-1.4):
                    // treat "no session" as a failed attempt, not a success.
                    if (!_facade.IsSignedIn)
                    {
                        CSDebug.LogWarning("[AuthScene] Guest login did not produce a session.");
                        OnGuestSignInFailed();
                        return;
                    }
                }

                await HandlePostAuthFlowAsync(ct);
            }
            catch (OperationCanceledException) { /* scene destroyed */ }
            catch (Exception ex)
            {
                CSDebug.LogWarning($"[AuthScene] Guest login failed: {ex}");
                OnGuestSignInFailed();
            }
            finally
            {
                if (guestLoginButton) guestLoginButton.interactable = true;
            }
        }

        // ──────────────────────────────────────────────
        //  Platform sign-in (Steam / Google / Apple, through IPlatformSignIn)
        // ──────────────────────────────────────────────

        void OnProviderChosen(SignInProvider provider)
        {
            RunPlatformSignInAsync(provider, false, _cts?.Token ?? CancellationToken.None).Forget();
        }

        void CancelProviderSignIn()
        {
            // Cleared first: Cancel() can run the cancelled sign-in's own continuation before it returns.
            var running = _providerCts;
            _providerCts = null;
            running?.Cancel();
            running?.Dispose();
        }

        /// <summary>
        /// Signs in with a provider and continues to the post-auth flow on a session. <paramref name="silent"/> is the
        /// platform's own provider tried before the chooser shows: its card is drawn while it runs, and any failure
        /// falls back to the chooser without a failure window (the player never asked for it).
        /// </summary>
        async UniTask RunPlatformSignInAsync(SignInProvider provider, bool silent, CancellationToken ct)
        {
            CancelProviderSignIn();
            _awaitingPlayerInput = false;   // a sign-in of our own is under way; the late-sign-in net must not race it
            if (authPanel) authPanel.SetActive(true);
            if (usernameSetupPanel) usernameSetupPanel.SetActive(false);
            HideLoading();
            ClearStatusMessages();

            if (_platformSignIn == null || !_platformSignIn.IsAvailable(provider))
            {
                if (silent) ShowAuthPanel();
                else
                {
                    signInChooser.ShowFailed(provider, SignInStatus.Unavailable);
                    ParkForPlayerInput($"{provider} is not in this build");
                }
                return;
            }

            _providerCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
            var token = _providerCts.Token;
            if (silent) signInChooser.ShowAuto(provider, _platformSignIn.LinkedName(provider));
            else signInChooser.ShowWaiting(provider, _platformSignIn.UsesBrowser(provider));

            SignInOutcome outcome;
            try
            {
                outcome = await _platformSignIn.SignInAsync(provider, token);
            }
            catch (OperationCanceledException)
            {
                await MainThreadDispatcher.SwitchToMainThreadAsync();
                if (ct.IsCancellationRequested) return;      // scene leaving
                // Cancel, or Other ways: back to the chooser, waiting for the player again - unless another sign-in
                // replaced this one and owns the window now.
                if (_providerCts == null) ShowAuthPanel();
                return;
            }
            catch (Exception ex)
            {
                outcome = new SignInOutcome(SignInStatus.Failed, ex.Message);
            }
            await MainThreadDispatcher.SwitchToMainThreadAsync();
            if (ct.IsCancellationRequested) return;          // scene leaving

            if (outcome.Succeeded && (_facade == null || _facade.IsSignedIn))
            {
                await HandlePostAuthFlowAsync(ct);
                return;
            }

            // The username and password window is the game's own: closing it is a plain "back", not a failure.
            if (provider == SignInProvider.UsernamePassword && outcome.Status == SignInStatus.Cancelled)
            {
                ShowAuthPanel();
                return;
            }
            CSDebug.LogWarning($"[AuthScene] {provider} sign-in ended {outcome.Status}: {outcome.Reason}");
            if (silent)
            {
                ShowAuthPanel();
                return;
            }
            signInChooser.ShowFailed(provider, outcome.Status);
            ParkForPlayerInput($"{provider} sign-in did not finish");
        }

        /// <summary>No network, or a second failure in a row: the game starts offline rather than keeping the player at
        /// a button that cannot work. A first failure with a network up says so and lets them try again.</summary>
        void OnGuestSignInFailed()
        {
            _guestFailures++;
            if (IsOffline || _guestFailures >= GuestFailuresBeforeOffline)
            {
                StartOffline();
                return;
            }
            ShowGuestSignInFailed();
        }

        void ShowGuestSignInFailed()
        {
            HideLoading();
            ShowAuthPanel();
            if (statusText)
                statusText.text = IsOffline
                    ? "No internet connection. Check your network and try again."
                    : "Sign-in failed. Please try again.";
        }

        // ──────────────────────────────────────────────
        //  Post-Auth Flow
        // ──────────────────────────────────────────────

        async UniTask HandlePostAuthFlowAsync(CancellationToken ct)
        {
            ShowLoading(loadingProfileLine, BootStep.LoadingProfile);
            // The profile wait below has its own timeout; the sign-in's safety timeout only backs it up from here.
            _safetyDeadline = Mathf.Max(_safetyDeadline, Time.realtimeSinceStartup + playerDataTimeout + 5f);

            // Wait for the signed-in player's own profile, with a timeout. After an offline start the service is already
            // initialized, but with a stand-in, so IsInitialized alone does not say the profile is theirs.
            if (_playerDataService != null && !_playerDataService.HoldsSignedInProfile)
            {
                using var timeoutCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
                timeoutCts.CancelAfter(TimeSpan.FromSeconds(playerDataTimeout));

                try
                {
                    await UniTask.WaitUntil(
                        () => _playerDataService.HoldsSignedInProfile,
                        cancellationToken: timeoutCts.Token);
                }
                catch (OperationCanceledException) when (!ct.IsCancellationRequested)
                {
                    CSDebug.LogWarning("[AuthScene] The player's profile did not load in time. Continuing anyway.");
                }
            }

            if (CheckIfUsernameNeeded())
            {
                HideLoading();
                ShowUsernameSetup();
            }
            else
            {
                NavigateToMainMenu();
            }
        }

        bool CheckIfUsernameNeeded() => _playerDataService != null && _playerDataService.NeedsDisplayName;

        // ──────────────────────────────────────────────
        //  Username Setup (button handler)
        // ──────────────────────────────────────────────

        /// <summary>
        /// True from the moment a submit is accepted until it either fails (retryable) or
        /// navigation begins. Disabling the button alone was not enough: the finally below
        /// re-enabled it on the SUCCESS path too, so it became clickable again during the
        /// scene transition and a second click issued a second name claim and a second
        /// profile save against a scene that was already leaving.
        /// </summary>
        bool _usernameSubmitInFlight;

        void OnUsernameSubmitted(string _) => OnConfirmUsernameClicked();

        void OnConfirmUsernameClicked()
        {
            if (_usernameSubmitInFlight) return;
            OnConfirmUsernameAsync(_cts?.Token ?? CancellationToken.None).Forget();
        }

        async UniTaskVoid OnConfirmUsernameAsync(CancellationToken ct)
        {
            if (_usernameSubmitInFlight) return;
            _usernameSubmitInFlight = true;
            _awaitingPlayerInput = false;   // they acted - this is no longer a parked boot

            // Cleared on every path that leaves the player able to try again. NOT cleared once
            // navigation starts - there is no going back to this screen.
            bool navigatingAway = false;

            string username = usernameInputField ? usernameInputField.text : string.Empty;

            // Local rules first (length, characters, profanity) - instant feedback with
            // no service round-trip. The service call below re-validates and adds the
            // global duplicate check.
            var localCheck = DisplayNameValidator.Validate(username);
            if (!localCheck.IsValid)
            {
                if (usernameStatusText)
                    usernameStatusText.text = localCheck.Message;
                _usernameSubmitInFlight = false;
                return;
            }

            if (confirmUsernameButton) confirmUsernameButton.interactable = false;

            try
            {
                if (_playerDataService != null)
                {
                    var result = await _playerDataService.TrySetDisplayNameAsync(username)
                        .AttachExternalCancellation(ct);

                    if (!result.IsValid)
                    {
                        if (usernameStatusText)
                            usernameStatusText.text = result.Message;
                        return;
                    }
                }

                navigatingAway = true;
                NavigateToMainMenu();
            }
            catch (OperationCanceledException) { /* scene destroyed */ }
            catch (Exception ex)
            {
                if (usernameStatusText)
                    usernameStatusText.text = TemplateText.Fill(usernameFailedLine, "error", ex.Message);
                CSDebug.LogWarning($"[AuthScene] Set username failed: {ex}");
            }
            finally
            {
                // Only hand the button back when the player is still here to press it.
                // Re-enabling during the scene transition is what allowed the second click.
                if (!navigatingAway)
                {
                    _usernameSubmitInFlight = false;
                    if (confirmUsernameButton) confirmUsernameButton.interactable = true;
                }
            }
        }

        // ──────────────────────────────────────────────
        //  Panel Management
        // ──────────────────────────────────────────────

        void HideAllPanels()
        {
            if (authPanel) authPanel.SetActive(false);
            if (usernameSetupPanel) usernameSetupPanel.SetActive(false);
        }

        void ShowAuthPanel()
        {
            if (authPanel) authPanel.SetActive(true);
            if (usernameSetupPanel) usernameSetupPanel.SetActive(false);
            HideLoading();
            EnsureGuestLoginVisible();
            var guest = guestLoginButton ? guestLoginButton.gameObject : null;
            if (signInChooser) signInChooser.ShowChoose(guest);
            else Focus(guest);
            ParkForPlayerInput("sign-in");
        }

        void ShowUsernameSetup()
        {
            if (authPanel) authPanel.SetActive(false);
            if (usernameSetupPanel) usernameSetupPanel.SetActive(true);
            HideLoading();
            Focus(usernameInputField ? usernameInputField.gameObject : null);
            ParkForPlayerInput("username entry");
        }

        /// <summary>
        /// Puts the pad and keyboard on the panel's one action as it appears (Docs/MENU_REDESIGN_B.md
        /// section 26): A / Enter presses Play as guest, and the name field takes focus so the player
        /// can type at once. Without a selection the pad moved nothing on either panel.
        /// </summary>
        static void Focus(GameObject target)
        {
            var events = UnityEngine.EventSystems.EventSystem.current;
            if (events && target) events.SetSelectedGameObject(target);
        }

        /// <summary>
        /// The auth panel's ONLY control. It ships inactive in <c>Authentication.unity</c> and
        /// nothing ever activated it, so showing the panel drew a bare background with no button
        /// and (after <see cref="HideLoading"/>) no text - a dead end the player reads as a hung
        /// loading screen. Asserting it here as well as in the scene keeps the guarantee next to
        /// the code path that depends on it.
        /// </summary>
        void EnsureGuestLoginVisible()
        {
            if (!guestLoginButton)
            {
                CSDebug.LogWarning("[AuthScene] Auth panel shown with no guest login button wired - " +
                                   "the player has no way forward from this screen.");
                return;
            }

            if (!guestLoginButton.gameObject.activeSelf)
            {
                CSDebug.LogWarning("[AuthScene] Guest login button was inactive - activating it so the auth panel is usable.");
                guestLoginButton.gameObject.SetActive(true);
            }

            guestLoginButton.interactable = true;
        }

        /// <summary>
        /// Records - and just as importantly ANNOUNCES - that the boot has deliberately stopped
        /// and is waiting for a human. A terminal state that logs nothing is indistinguishable
        /// from a hang: this one produced a completely silent console while the whole online
        /// stack came up healthily behind a screen the player could not act on.
        /// </summary>
        void ParkForPlayerInput(string what)
        {
            _awaitingPlayerInput = true;
            CSDebug.LogVerbose(CSLogChannel.Boot, $"[AuthScene] Waiting for the player: {what}. " +
                        "The boot stops here until they act, or until a sign-in lands.");
        }

        /// <summary>
        /// The boot's self-healing net, and the reason it is needed: the splash timer that loads
        /// this scene and the UGS sign-in round trip are independent clocks, so the scene can
        /// legitimately conclude "not signed in", park on the auth panel, and have the sign-in
        /// land a heartbeat later. Everything downstream of that raise - the presence lobby, the
        /// Relay session, the host - then comes up behind a screen that is never going to move.
        /// Resume instead.
        /// </summary>
        void SubscribeSignedIn()
        {
            if (_signedInSubscribed) return;

            var signedIn = AuthData?.OnSignedIn;
            if (signedIn == null) return;

            signedIn.OnRaised += HandleSignedInWhileWaiting;
            _signedInSubscribed = true;
        }

        void UnsubscribeSignedIn()
        {
            if (!_signedInSubscribed) return;

            var signedIn = AuthData?.OnSignedIn;
            if (signedIn != null)
                signedIn.OnRaised -= HandleSignedInWhileWaiting;

            _signedInSubscribed = false;
        }

        void HandleSignedInWhileWaiting()
        {
            if (_navigated || !_awaitingPlayerInput) return;

            CSDebug.LogVerbose(CSLogChannel.Boot, "[AuthScene] Sign-in landed while the boot was waiting for the player - resuming.");
            _awaitingPlayerInput = false;
            ResumeAfterLateSignInAsync(_cts?.Token ?? CancellationToken.None).Forget();
        }

        async UniTaskVoid ResumeAfterLateSignInAsync(CancellationToken ct)
        {
            try
            {
                // OnSignedIn is also raised from the SDK's own SignedIn event, whose continuation
                // is not guaranteed to be Unity's thread - and SOAP raises listeners INLINE, so
                // everything below would be running wherever that raise came from. A no-op when
                // we are already on the main thread (Docs/THREADING.md).
                await MainThreadDispatcher.SwitchToMainThreadAsync();

                await HandlePostAuthFlowAsync(ct);
            }
            catch (OperationCanceledException) { /* scene destroyed - expected */ }
            catch (Exception ex)
            {
                CSDebug.LogWarning($"[AuthScene] Resume after a late sign-in failed: {ex.Message}. Navigating to main menu.");
                NavigateToMainMenu();
            }
        }

        // `step` is the boot milestone this status starts (the splash bar's percentage counts from it).
        void ShowLoading(string text, BootStep step = BootStep.None)
            => bootStatusEvent?.Raise(new BootStatusRequest(BootStatusMode.Status, text, step));

        void HideLoading()
            => bootStatusEvent?.Raise(new BootStatusRequest(BootStatusMode.Hide));

        void ClearStatusMessages()
        {
            if (statusText) statusText.text = string.Empty;
            if (usernameStatusText) usernameStatusText.text = string.Empty;
        }

        /// <summary>
        /// Device-level reachability. Cheap and synchronous, and enough to tell "the player has no
        /// network" apart from "UGS is having a bad day" - which want different copy.
        /// </summary>
        static bool IsOffline => Application.internetReachability == NetworkReachability.NotReachable;

        /// <summary>
        /// Explains why the player is arriving at the menu unauthenticated, then holds it on screen
        /// long enough to read. Without this the offline path is a silent jump that looks like the
        /// sign-in was skipped for no reason.
        /// </summary>
        async UniTask ShowOfflineNoticeAsync(CancellationToken ct)
        {
            string message = IsOffline
                ? "No internet connection. Starting in offline mode - online play and progress sync are unavailable."
                : "Could not reach the servers. Starting in offline mode - online play and progress sync are unavailable.";

            ShowLoading(message);
            if (statusText) statusText.text = message;
            CSDebug.LogWarning($"[AuthScene] {message}");

            try
            {
                await UniTask.Delay(
                    TimeSpan.FromSeconds(Mathf.Max(0f, offlineNoticeDwell)),
                    ignoreTimeScale: true,
                    cancellationToken: ct);
            }
            catch (OperationCanceledException) { /* scene destroyed - fine, we are leaving anyway */ }
        }

        // ──────────────────────────────────────────────
        //  Navigation
        // ──────────────────────────────────────────────

        /// <summary>
        /// For a run with nobody at the keyboard (the mode smoke test, the real-play fidelity run): when the boot is
        /// parked on the sign-in window, press Play as guest; when it is parked on the username step, go to the menu
        /// without claiming a name, as the scene's safety timeout does for a boot that hangs. Returns whether the
        /// username step was skipped, so a caller keeps asking until it is. Never called by the game itself.
        /// </summary>
        public bool SkipUsernameStepUnattended()
        {
            if (!_awaitingPlayerInput) return false;
            if (!IsAlreadySignedIn())
            {
                OnGuestLoginClicked();
                return false;
            }
            NavigateToMainMenu();
            return true;
        }

        void NavigateToMainMenu()
        {
            if (_navigated) return;
            _navigated = true;
            _awaitingPlayerInput = false;

            _appStateMachine?.TransitionTo(ApplicationState.MainMenu);
            CSDebug.LogVerbose(CSLogChannel.Boot, "[AuthScene] Navigating to Main Menu...");
            LoadMainMenuNetworkedAsync(_cts?.Token ?? CancellationToken.None).Forget();
        }

        /// <summary>
        /// Brings the player into Menu_Main with a session. Online (the Relay path), the menu loads
        /// FIRST, locally, and the Relay host starts after it (B36, Docs/PartySystem/BUGS.md): Relay
        /// drops a host it has not heard from for about 10 s, and this load froze one frame for
        /// 10-62 s (cold and warm boots). That is the order the leave-party and bounce paths already use. Then it waits
        /// for HostConnectionService to confirm a live Relay session (state InParty), up to 3 attempts
        /// of <see cref="networkHostTimeout"/> seconds each, and falls back to the offline local host.
        /// Without Relay attempts (offline chosen, no network, the browser Toybox) it starts the
        /// loopback host first and loads the menu through Netcode, as before: a loopback host
        /// cannot time out.
        ///
        /// The splash stays opaque throughout and is released by
        /// <see cref="SceneLoader.FadeFromSplashOnReady"/> when <c>OnClientReady</c> fires.
        ///
        /// On the Relay path the menu load destroys this controller, so everything after it runs
        /// on <see cref="Application.exitCancellationToken"/> (cancelled when Play stops, B38) and
        /// touches only persistent services, SOAP assets and Unity-null-checked scene fields.
        /// </summary>
        async UniTaskVoid LoadMainMenuNetworkedAsync(CancellationToken ct)
        {
            const int maxAttempts = 3;
            bool networkReady = false;
            string menuScene = _sceneNames != null ? _sceneNames.MainMenuScene : "Menu_Main";
            float timeout = Mathf.Max(networkHostTimeout, 15f);

            // Three reasons to skip the Relay attempts outright:
            //   • the player CHOSE offline (the menu toggle) - a deliberate choice must not
            //     cost them 45s of attempts they asked not to make;
            //   • the device reports no network at all - the attempts cannot succeed;
            //   • an offline session is already live.
            // A REACHABLE device whose UGS calls merely fail still walks the retry loop,
            // because "the player has no network" and "UGS is having a bad day" deserve the
            // attempts.
            bool offlinePreferred = _offlineMode != null && _offlineMode.OfflinePreferred;
            var plan = PlanBootNetwork(offlinePreferred, IsOffline || _startOffline, _offlineMode?.IsOfflineSession ?? false,
                                       webToybox: WebToybox.IsBuild);
            bool attemptRelay = plan.AttemptRelay;

            if (offlinePreferred)
                CSDebug.LogVerbose(CSLogChannel.Boot, "[AuthScene] Offline preferred by the player - going straight to the local host.");

            // B36: load the menu before the Relay host exists. HostConnectionService holds the party
            // session until Menu_Main has loaded and starts it from there. If a host is somehow already
            // listening (a session started before the hold existed for it), loading the menu locally
            // would pull the scene out from under it, so that case keeps the Netcode load below.
            bool menuFirst = LoadsMenuBeforeHost(attemptRelay, NetworkManager.Singleton is { IsListening: true });
            if (menuFirst)
            {
                _sceneTransitionManager?.SetFadeImmediate(1f);
                CSDebug.LogVerbose(CSLogChannel.Boot, $"[AuthScene] Loading {menuScene} before the Relay host starts (B36)...");
                CosmicShore.Utility.PerformanceBenchmark.LoadInsights.BeginBootLoad(
                    $"Boot - {SceneManager.GetActiveScene().name} -> {menuScene}");
                // This scene and its cancellation source end with this load; the rest of the boot lives
                // as long as Play does.
                ct = Application.exitCancellationToken;
                try
                {
                    await SceneManager.LoadSceneAsync(menuScene, LoadSceneMode.Single).ToUniTask(cancellationToken: ct);
                }
                catch (OperationCanceledException)
                {
                    return; // Play stopped during the load
                }
            }

            for (int attempt = 1; attempt <= maxAttempts && !networkReady && attemptRelay; attempt++)
            {
                using var linkedCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
                linkedCts.CancelAfter(TimeSpan.FromSeconds(timeout));
                try
                {
                    // Wait for the Relay session to be confirmed live (InParty reached).
                    // OnHostConnectionEstablished fires twice: at lobby join (NM not listening)
                    // and after Relay creation (NM listening). WaitForRelayReadyAsync only
                    // completes on the second fire.  .AsMainThread() guarantees the
                    // continuation runs on Unity's main thread, since the upstream SOAP
                    // raise may originate from a UGS Task completion on the ThreadPool.
                    await WaitForRelayReadyAsync(linkedCts.Token).AsMainThread();
                    networkReady = true;
                    CSDebug.LogVerbose(CSLogChannel.Boot, $"[AuthScene] Relay session confirmed live (attempt {attempt}/{maxAttempts}).");
                }
                catch (OperationCanceledException) when (!ct.IsCancellationRequested)
                {
                    // This exception is raised by linkedCts's timer. .AsMainThread() now marshals
                    // in a finally (2026-09), so the catch already resumes on the main thread -
                    // but it did not always, and every Unity call below it
                    // (Application.internetReachability, PlayerPrefs, the status text) throws
                    // EnsureRunningOnMainThread off-thread. The explicit switch is kept as a
                    // no-op guard (Docs/THREADING.md).
                    await MainThreadDispatcher.SwitchToMainThreadAsync();

                    if (attempt < maxAttempts)
                    {
                        CSDebug.LogWarning($"[AuthScene] Relay session not ready (attempt {attempt}/{maxAttempts}) - retrying HCS init...");
                        try
                        {
                            var hcs = HostConnectionService.Instance;
                            if (hcs != null)
                            {
                                // Bounded by the same per-attempt timeout. Unbounded, a create that
                                // hangs (UGS reachable but not answering) held the gate as long as it
                                // liked, so "three attempts" was a minimum and the offline fallback
                                // could arrive minutes late. Abandoning the wait is safe: the call
                                // keeps running, and EnsurePartySessionAsync re-checks the offline
                                // flag before it touches the NetworkManager.
                                using var retryCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
                                retryCts.CancelAfter(TimeSpan.FromSeconds(timeout));
                                await hcs.EnsurePartySessionAsync().AttachExternalCancellation(retryCts.Token).AsMainThread();
                            }
                        }
                        catch (OperationCanceledException) when (!ct.IsCancellationRequested)
                        {
                            CSDebug.LogWarning($"[AuthScene] HCS retry did not finish within {timeout:F0}s - counting the attempt as failed.");
                        }
                        catch (Exception hcsEx)
                        {
                            // Unauthenticated / UGS-down create throws here. It must count as
                            // a failed attempt, not kill this UniTaskVoid - the offline
                            // fallback below is unreachable if this exception escapes.
                            CSDebug.LogWarning($"[AuthScene] HCS retry failed: {hcsEx.Message}");
                        }
                    }
                    else
                    {
                        CSDebug.LogWarning("[AuthScene] Auto-retry exhausted after 3 attempts. Surfacing manual retry button.");
                    }
                }
            }

            if (!networkReady)
            {
                // Belt and braces: the loop can also be left without entering the catch (a
                // cancelled HCS retry), and everything below touches Unity APIs.
                await MainThreadDispatcher.SwitchToMainThreadAsync();

                // Relay is unreachable (or the device is plainly offline). Fall back to the
                // OFFLINE LOCAL HOST - the single-player fallback Steam offline mode
                // requires (Docs/OFFLINE_MODE.md): a plain 127.0.0.1 host, so the whole
                // Netcode spawn chain and every AI-backfilled mode runs unchanged, and the
                // player's last-known-good profile / unlocks load from the local
                // cloud-cache. The session stays offline until the app restarts.
                // Counted: an unwanted offline start is the failure the request policy exists to prevent
                // (Docs/MultiplayerArchitecture/REVIEW_INVITE_AND_RESILIENCE.md, B24).
                if (plan.UnwantedFallback) UgsRequestTelemetry.Count(UgsRequestCounter.OfflineFallback);
                string startingText = WebToybox.IsBuild ? WebToyboxLoadingText : "Starting offline…";
                if (plan.UnwantedFallback)
                    await ShowOfflineNoticeAsync(ct);   // explains an UNWANTED offline start

                ShowLoading(startingText);

                bool offlineReady;
                try
                {
                    offlineReady = _offlineMode != null
                        && await _offlineMode.EnterOfflineSessionAsync(ct);
                }
                catch (OperationCanceledException)
                {
                    return; // scene destroyed mid-fallback
                }

                if (offlineReady)
                {
                    networkReady = true;
                    CSDebug.LogWarning("[AuthScene] Offline session started - local host on 127.0.0.1.");
                }
                else
                {
                    // Last resort (no NetworkManager / StartHost refused - never expected in
                    // a shipped build). Keep the manual retry surface so a recovered
                    // connection can still bring the session up; the wait is unbounded
                    // because there is nothing further to fall back to.
                    bootStatusEvent?.Raise(new BootStatusRequest(BootStatusMode.Retry,
                        "We could not start a session. Check your network, then retry."));

                    try
                    {
                        await WaitForRelayReadyAsync(ct).AsMainThread();
                        CSDebug.LogVerbose(CSLogChannel.Boot, "[AuthScene] Relay session confirmed live after manual retry.");

                        // Clear the latched Retry surface. Without this the panel
                        // stays in Retry mode after the session recovers (whether
                        // via a manual tap or the session coming up on its own),
                        // and the orphaned retry button resurfaces on the next
                        // opaque splash - invite-accept or game launch.
                        ShowLoading("Connected…");
                    }
                    catch (OperationCanceledException)
                    {
                        return;
                    }
                }
            }

            // On the Relay path the menu is already loaded: the host that just came up spawns the
            // player's vessel into it, and SceneLoader fades the splash on OnClientReady.
            if (menuFirst) return;

            // Keep the splash opaque through the scene transition.  SceneLoader.OnSceneLoaded
            // will re-assert this on the Menu_Main side and subscribe FadeFromSplashOnReady
            // to OnClientReady so the overlay fades once the vessel spawns.
            _sceneTransitionManager?.SetFadeImmediate(1f);

            CSDebug.LogVerbose(CSLogChannel.Boot, $"[AuthScene] Loading {menuScene} via network scene management...");
            // Timed when online: before the menu-first boot (B36) this load ran with the Relay host already up, and
            // on 26 Oct one frame of it lasted 10.4 s and Relay dropped the host. Now it runs over a loopback host
            // (or a host that was already up). SceneLoader ends the recording when the menu shows.
            CosmicShore.Utility.PerformanceBenchmark.LoadInsights.BeginBootLoad(
                $"Boot - {SceneManager.GetActiveScene().name} -> {menuScene}");
            NetworkManager.Singleton.SceneManager.LoadScene(menuScene, LoadSceneMode.Single);
        }

        /// <summary>
        /// B36: whether the boot loads Menu_Main locally BEFORE any host starts. Only on the Relay path (a
        /// Relay host drops after ~10 s without traffic; a loopback host cannot), and only while no host is
        /// listening yet (a live host must get its menu through Netcode's scene manager).
        /// </summary>
        internal static bool LoadsMenuBeforeHost(bool attemptRelay, bool hostListening)
            => attemptRelay && !hostListening;

        /// <summary>What the boot gate does about the network. See <see cref="PlanBootNetwork"/>.</summary>
        internal readonly struct BootNetworkPlan
        {
            /// <summary>Walk the bounded Relay attempts before falling back.</summary>
            public readonly bool AttemptRelay;

            /// <summary>
            /// If the session ends up offline, nobody asked for it: count it
            /// (<see cref="UgsRequestCounter.OfflineFallback"/>) and say why on screen. False only for
            /// the player's own choice, which gets neither.
            /// </summary>
            public readonly bool UnwantedFallback;

            public BootNetworkPlan(bool attemptRelay, bool unwantedFallback)
            {
                AttemptRelay = attemptRelay;
                UnwantedFallback = unwantedFallback;
            }
        }

        /// <summary>
        /// The boot gate's network decision, from the three facts it has
        /// (HARDENING_PLAN_STEAM_LAUNCH.md §4.1 cases 1-3). No attempts when the player chose
        /// offline (a deliberate choice must not cost them 45 s of attempts they asked not to
        /// make), when the device reports no network (they cannot succeed), or when an offline
        /// session is already live. A REACHABLE device whose UGS calls merely fail still walks the
        /// attempts - "no network" and "UGS is having a bad day" are different failures.
        ///
        /// <para>The browser Toybox (<paramref name="webToybox"/>) is offline by design: it never
        /// attempts Relay and its local session is not a fallback, so it is neither counted nor
        /// explained on screen.</para>
        /// </summary>
        internal static BootNetworkPlan PlanBootNetwork(bool offlinePreferred, bool deviceOffline, bool offlineSessionLive,
                                                        bool webToybox = false) =>
            new BootNetworkPlan(
                attemptRelay: !webToybox && !offlinePreferred && !deviceOffline && !offlineSessionLive,
                unwantedFallback: !webToybox && !offlinePreferred);

        /// <summary>The loading line the browser Toybox shows while its local session starts.</summary>
        const string WebToyboxLoadingText = "Starting the Toybox…";
        const string WebToyboxAudioLoadingText = "Loading sound…";
        const float WebAudioBankTimeoutSeconds = 90f;

        /// <summary>
        /// A WebGL player loads FMOD's banks asynchronously, over the network, from StreamingAssets
        /// (SFX.bank alone is ~37 MB). An event created before its bank arrives fails once and stays
        /// silent, so the menu's music and the freestyle sounds would be lost. The browser Toybox
        /// waits here, on the loading text, up to a timeout; past it the menu opens anyway and
        /// sound joins late. Native players load banks synchronously at start, so this only
        /// matters on the web. False when the scene went away while waiting.
        /// </summary>
        async UniTask<bool> WaitForWebAudioBanksAsync(CancellationToken ct)
        {
            if (Application.platform != RuntimePlatform.WebGLPlayer) return true;

            float deadline = Time.realtimeSinceStartup + WebAudioBankTimeoutSeconds;
            bool shown = false;
            while (!BanksLoaded())
            {
                if (Time.realtimeSinceStartup > deadline)
                {
                    CSDebug.LogWarning($"[AuthScene] FMOD banks still loading after {WebAudioBankTimeoutSeconds:0} s; " +
                                       "opening the Toybox without them. Sounds created before they arrive stay silent.");
                    return true;
                }
                if (!shown) { ShowLoading(WebToyboxAudioLoadingText); shown = true; }
                await UniTask.Yield(PlayerLoopTiming.Update);
                if (ct.IsCancellationRequested) return false;
            }
            return true;

            static bool BanksLoaded()
            {
                try { return FMODUnity.RuntimeManager.HaveAllBanksLoaded; }
                catch (Exception) { return true; } // FMOD failed to start: nothing to wait for.
            }
        }

        /// <summary>
        /// Resolves when <see cref="HostConnectionDataSO.OnHostConnectionEstablished"/> fires
        /// AND <see cref="NetworkManager.IsListening"/> is true - confirming the Relay session
        /// is live and NM is running as host.
        ///
        /// The event fires twice during startup: once at lobby join (NM not yet listening) and
        /// once after Relay creation (NM listening).  Only the second fire satisfies both
        /// conditions, so the lobby-join fire is silently ignored.
        /// </summary>
        async UniTask WaitForRelayReadyAsync(CancellationToken ct)
        {
            // Fast path: Relay is already live before we even subscribed.
            if (NetworkManager.Singleton is { IsListening: true })
                return;

            var tcs = new UniTaskCompletionSource();

            void OnEstablished()
            {
                if (NetworkManager.Singleton is { IsListening: true })
                    tcs.TrySetResult();
            }

            if (_connectionData?.OnHostConnectionEstablished != null)
                _connectionData.OnHostConnectionEstablished.OnRaised += OnEstablished;

            try
            {
                await tcs.Task.AttachExternalCancellation(ct);
            }
            finally
            {
                if (_connectionData?.OnHostConnectionEstablished != null)
                    _connectionData.OnHostConnectionEstablished.OnRaised -= OnEstablished;
            }
        }
    }
}
