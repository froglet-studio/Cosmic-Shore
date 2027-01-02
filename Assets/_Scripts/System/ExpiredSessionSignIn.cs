using System;
using System.Threading.Tasks;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;

namespace CosmicShore.Core
{
    /// <summary>
    /// Signs the player in again after the sign-in EXPIRED, without a restart and without UI.
    ///
    /// <para><b>Why.</b> The SDK's session expires when it could not refresh its token in time: a long freeze (an
    /// editor stalled for 31 minutes on 2026-12-24), a phone left in the background, a long network loss. The SDK
    /// never signs in again by itself, and nothing in the game did either: only the boot and the sign-in screen
    /// sign in. Friends, cloud saves and the party then stayed off until the game was restarted.</para>
    ///
    /// <para><b>When.</b> Only in the main menu, and only while the game data does not say multiplayer mode. A
    /// sign-in raises <c>OnSignedIn</c> again and every listener runs again; with <c>GameDataSO.IsMultiplayerMode</c>
    /// set, <c>MultiplayerSetup.OnAuthenticationSignedIn</c> re-runs the multiplayer setup, which could disturb a
    /// match that would otherwise have outlived the expiry (Relay does not need the token once joined). That flag
    /// is not cleared by a plain return to the menu (only by <c>ResetAllData</c> or the next launch), so the app
    /// state alone is not enough. An expiry during a load or a match is held, and tried when the app is back in
    /// the main menu. A
    /// failed try (no network yet) is tried again at the next return to the main menu: a match ending, the app
    /// coming back from the background, the network coming back. With no saved session left there is nothing to
    /// try, and the sign-in screen is the way back.</para>
    ///
    /// <para>A sign-OUT is never undone: only <see cref="AuthenticationServiceFacade.SessionEnded"/> with
    /// <c>expired == true</c> arms this, and a later sign-out disarms it.</para>
    ///
    /// <para>Pure C# lazy DI singleton (registered in <c>AppManager.InstallBindings</c>, resolved by AppManager so
    /// it listens from boot).</para>
    /// </summary>
    public class ExpiredSessionSignIn
    {
        readonly Func<Task<bool?>> _signInAgain;
        readonly ApplicationStateDataVariable _appState;
        readonly Func<bool> _multiplayerMode;
        readonly AuthenticationServiceFacade _facade;
        readonly bool _allowLog;

        /// <summary>
        /// The instance currently subscribed. AppManager's bindings are installed into two containers, and a Play
        /// entered without a domain reload builds another: the newest one listens, alone. Same pattern as
        /// <see cref="ApplicationStateMachine"/>.
        /// </summary>
        static ExpiredSessionSignIn _liveInstance;

        bool _attemptInFlight;

        /// <summary>True from an expiry until the player is signed in again, or signs out.</summary>
        internal bool Pending { get; private set; }

        public ExpiredSessionSignIn(
            AuthenticationServiceFacade facade,
            ApplicationStateDataVariable appState,
            GameDataSO gameData,
            bool allowLog)
            : this(facade.SignInAgainAfterExpiryAsync, appState, () => gameData.IsMultiplayerMode, allowLog)
        {
            _facade = facade;
            _facade.SessionEnded += HandleSessionEnded;
        }

        /// <summary>For tests: the sign-in is any function, and the expiry is fed through <see cref="HandleSessionEnded"/>.</summary>
        internal ExpiredSessionSignIn(
            Func<Task<bool?>> signInAgain,
            ApplicationStateDataVariable appState,
            Func<bool> multiplayerMode,
            bool allowLog)
        {
            _signInAgain = signInAgain;
            _appState = appState;
            _multiplayerMode = multiplayerMode;
            _allowLog = allowLog;

            _liveInstance?.Unsubscribe();
            _liveInstance = this;

            _appState.Value.OnStateChanged.OnRaised += HandleStateChanged;
        }

        void Unsubscribe()
        {
            _appState.Value.OnStateChanged.OnRaised -= HandleStateChanged;

            if (_facade != null)
                _facade.SessionEnded -= HandleSessionEnded;
        }

        /// <summary>Where a second <c>OnSignedIn</c> disturbs nothing: no load, no match, and no multiplayer setup to re-run.</summary>
        internal static bool SafeToSignIn(ApplicationState state, bool multiplayerMode) =>
            state == ApplicationState.MainMenu && !multiplayerMode;

        internal void HandleSessionEnded(bool expired)
        {
            Pending = expired;

            if (expired)
                _ = TryNowAsync();
        }

        internal void HandleStateChanged(ApplicationState state)
        {
            if (Pending)
                _ = TryNowAsync();
        }

        /// <summary>Never throws: it is started from event handlers that do not await it.</summary>
        internal async Task TryNowAsync()
        {
            if (!Pending || _attemptInFlight)
                return;

            var state = _appState.Value.State;
            bool multiplayerMode = _multiplayerMode();
            if (!SafeToSignIn(state, multiplayerMode))
            {
                Log($"The sign-in expired (app state {state}, multiplayer mode {multiplayerMode}): " +
                    "signing in again is held until the main menu.");
                return;
            }

            _attemptInFlight = true;
            try
            {
                Log("The sign-in expired: signing in again with the saved session.");

                bool? signedIn = await _signInAgain();
                if (!Pending)
                    return; // the player signed out while the sign-in was in flight

                switch (signedIn)
                {
                    case true:
                        Pending = false;
                        break;
                    case false:
                        CSDebug.LogWarning("[UGS Auth] Signing in again after an expired sign-in did not succeed. " +
                                           "It is tried again at the next return to the main menu.");
                        break;
                    default:
                        Pending = false;
                        CSDebug.LogWarning("[UGS Auth] The sign-in expired and no saved session is left to sign in " +
                                           "again with. The player stays signed out until the sign-in screen.");
                        break;
                }
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[UGS Auth] Signing in again after an expired sign-in threw: {e}");
            }
            finally
            {
                _attemptInFlight = false;
            }
        }

        void Log(string msg)
        {
            if (_allowLog)
                CSDebug.LogVerbose(CSLogChannel.Boot, $"[UGS Auth] {msg}");
        }
    }
}
