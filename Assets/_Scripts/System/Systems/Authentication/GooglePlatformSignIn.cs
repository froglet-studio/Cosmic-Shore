using System;
using System.Threading;
using System.Threading.Tasks;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Services.Authentication;
using Unity.Services.Core;

namespace CosmicShore.Core
{
    /// <summary>
    /// Sign in with Google behind the sign-in UI (<see cref="SignInProvider.Google"/>, Docs/MENU_REDESIGN_B.md §54):
    /// the Google button of the sign-in window and the Google row of Settings > Account. It wraps the registered
    /// <see cref="IPlatformSignIn"/> and answers only for Google; every other call goes to the inner one.
    /// <list type="bullet">
    /// <item>Sign in: the player chooses a Google account, in their browser on a computer
    /// (<see cref="GoogleBrowserSignIn"/>) or on Google's own account sheet on Android
    /// (<see cref="GoogleAndroidSignIn"/>), and UGS signs in as that account's pilot, making one the first time. Both
    /// ask for the same Google client, so one Google account is one pilot on every device.</item>
    /// <item>Link: adds the Google account to the signed-in pilot, keeping its progress. A Google account that already
    /// has a pilot answers <see cref="SignInStatus.AlreadyHasPilot"/>; pilots never merge.</item>
    /// <item>Switch: after that answer, saves this pilot, signs this device in as the Google account's pilot and
    /// closes the game, so the other pilot starts from a clean launch.</item>
    /// </list>
    /// Offered on desktop players and in the editor while <see cref="GoogleSignInConfigSO.Enabled"/> is on, and on
    /// Android while <see cref="GoogleSignInConfigSO.OnAndroid"/> is on too. Anywhere else, and while it is off, Google
    /// stays what the inner provider says it is: not available. A phone cannot close the game, so on Android there is
    /// no switch to the other pilot and no sign-out (<see cref="UgsPilotSession.CanCloseGame"/>), as with the password.
    /// </summary>
    public sealed class GooglePlatformSignIn : IPlatformSignIn
    {
        const string Tag = "GoogleSignIn";
        /// <summary>A token Google just issued is used again for the switch within this long, sparing the player a
        /// second trip to Google. Google's tokens live for an hour.</summary>
        static readonly TimeSpan RefusedTokenFreshFor = TimeSpan.FromMinutes(4);

        readonly IPlatformSignIn _inner;
        readonly GoogleSignInConfigSO _config;
        readonly AuthenticationServiceFacade _auth;
        readonly Func<Task> _flush;
        readonly Func<string> _thisPilotName;
        Action _changed;

        /// <summary>The player whose info was asked for, so it is asked once per player and not once per draw.</summary>
        string _infoAskedFor;
        /// <summary>The Google account's name from this launch's token, and the player it belongs to. Never saved.</summary>
        string _accountName, _accountNameFor;
        /// <summary>The token of the link UGS refused because the account has a pilot, kept for the switch.</summary>
        string _refusedToken;
        DateTime _refusedAtUtc;

        public GooglePlatformSignIn(IPlatformSignIn inner, GoogleSignInConfigSO config, AuthenticationServiceFacade auth,
                                    Func<Task> flush = null, Func<string> thisPilotName = null)
        {
            _inner = inner ?? new NoPlatformSignIn();
            _config = config;
            _auth = auth;
            _flush = flush;
            _thisPilotName = thisPilotName;
        }

        static bool Mine(SignInProvider provider) => provider == SignInProvider.Google;

        /// <summary>This build asks through Google's own account sheet (Android), not through the browser.</summary>
        static bool OnAndroid => GoogleAndroidSignIn.IsSupported;

        bool Offered => _config && _config.Enabled &&
                        (OnAndroid ? _config.OnAndroid : GoogleBrowserSignIn.IsSupported && _config.LoopbackPorts.Count > 0);

        UniTask<GoogleTokenResult> RequestIdTokenAsync(CancellationToken ct) => OnAndroid
            ? GoogleAndroidSignIn.RequestIdTokenAsync(_config, ct)
            : GoogleBrowserSignIn.RequestIdTokenAsync(_config, ct);

        public bool IsAvailable(SignInProvider provider) => Mine(provider) ? Offered : _inner.IsAvailable(provider);

        public bool UsesBrowser(SignInProvider provider) =>
            (Mine(provider) && Offered && !OnAndroid) || _inner.UsesBrowser(provider);

        public bool IsLinked(SignInProvider provider) => Mine(provider) ? Offered && Linked() : _inner.IsLinked(provider);

        public string LinkedName(SignInProvider provider)
        {
            if (!Mine(provider)) return _inner.LinkedName(provider);
            var svc = UgsPilotSession.Service;
            return Offered && Linked() && svc.PlayerId == _accountNameFor ? _accountName ?? string.Empty : string.Empty;
        }

        public bool CanSignOut => _inner.CanSignOut || (Offered && UgsPilotSession.CanCloseGame && Linked());

        public bool CanDeleteAccount => _inner.CanDeleteAccount;

        public async UniTask<SignInOutcome> SignInAsync(SignInProvider provider, CancellationToken ct)
        {
            if (!Mine(provider)) return await _inner.SignInAsync(provider, ct);
            if (!Offered) return SignInOutcome.Unavailable(provider);

            var svc = await ServiceAsync();
            if (svc == null) return new SignInOutcome(SignInStatus.Failed, "Unity Services did not start");
            if (svc.IsSignedIn) return new SignInOutcome(SignInStatus.Failed, "a pilot is already signed in");

            var token = await RequestIdTokenAsync(ct);
            if (!token.Succeeded) return new SignInOutcome(token.Status, token.Reason);

            try
            {
                await svc.SignInWithGoogleAsync(token.IdToken).AsMainThread();
            }
            catch (Exception e)
            {
                return Refused("sign-in", e);
            }
            RememberName(svc, token.AccountName);
            _changed?.Invoke();
            return new SignInOutcome(SignInStatus.Succeeded);
        }

        public async UniTask<SignInOutcome> LinkAsync(SignInProvider provider, CancellationToken ct)
        {
            if (!Mine(provider)) return await _inner.LinkAsync(provider, ct);
            if (!Offered) return SignInOutcome.Unavailable(provider);

            var svc = await ServiceAsync();
            if (svc == null || !svc.IsSignedIn) return new SignInOutcome(SignInStatus.Failed, "no pilot is signed in");

            var token = await RequestIdTokenAsync(ct);
            if (!token.Succeeded) return new SignInOutcome(token.Status, token.Reason);

            try
            {
                await svc.LinkWithGoogleAsync(token.IdToken).AsMainThread();
            }
            catch (AuthenticationException e) when (e.ErrorCode == AuthenticationErrorCodes.AccountAlreadyLinked)
            {
                // A device that cannot close the game (a phone) cannot change pilot, so it has no choice to offer:
                // the link is refused and both pilots stay as they are.
                if (!UgsPilotSession.CanCloseGame)
                    return new SignInOutcome(SignInStatus.Failed, "this Google account already has a pilot, and this device cannot change pilot");

                // The Google account has a pilot of its own. Neither is touched: the player chooses which to fly.
                _refusedToken = token.IdToken;
                _refusedAtUtc = DateTime.UtcNow;
                return new SignInOutcome(SignInStatus.AlreadyHasPilot, e.Message,
                                         PilotSummary.NameOnly(_thisPilotName?.Invoke()),
                                         PilotSummary.NameOnly(_config.OtherPilotName));
            }
            catch (Exception e)
            {
                return Refused("link", e);
            }
            RememberName(svc, token.AccountName);
            _changed?.Invoke();
            return new SignInOutcome(SignInStatus.Succeeded);
        }

        public async UniTask<SignInOutcome> SwitchToLinkedPilotAsync(SignInProvider provider, CancellationToken ct)
        {
            if (!Mine(provider)) return await _inner.SwitchToLinkedPilotAsync(provider, ct);
            if (!Offered || !UgsPilotSession.CanCloseGame) return SignInOutcome.Unavailable(provider);

            var svc = await ServiceAsync();
            if (svc == null || !svc.IsSignedIn) return new SignInOutcome(SignInStatus.Failed, "no pilot is signed in");

            // The token is in hand BEFORE this pilot is left, so a browser that never answers leaves nothing changed.
            string idToken = _refusedToken;
            bool fresh = !string.IsNullOrEmpty(idToken) && DateTime.UtcNow - _refusedAtUtc < RefusedTokenFreshFor;
            _refusedToken = null;
            if (!fresh)
            {
                var token = await RequestIdTokenAsync(ct);
                if (!token.Succeeded) return new SignInOutcome(token.Status, token.Reason);
                idToken = token.IdToken;
            }

            // This pilot's last changes go to ITS account, then it is left with its session kept on the device: if
            // UGS refuses the Google pilot, the same session signs this pilot back in.
            await UgsPilotSession.FlushAsync(_flush, Tag);
            if (_auth != null) _auth.SignOut(clearSessionToken: false);
            else svc.SignOut();

            try
            {
                await svc.SignInWithGoogleAsync(idToken).AsMainThread();
            }
            catch (Exception e)
            {
                var refused = Refused("switch", e);
                await ReturnToSavedPilotAsync(svc);
                return refused;
            }
            _changed?.Invoke();
            UgsPilotSession.CloseGame();
            return new SignInOutcome(SignInStatus.Succeeded);
        }

        public async UniTask SignOutAsync(CancellationToken ct)
        {
            if (_inner.CanSignOut)
            {
                await _inner.SignOutAsync(ct);
                return;
            }
            if (!Offered || !UgsPilotSession.CanCloseGame || !Linked()) return;

            await UgsPilotSession.FlushAsync(_flush, Tag);
            _auth?.SignOut(clearSessionToken: true);
            _changed?.Invoke();
            UgsPilotSession.CloseGame();
        }

        public UniTask<AccountDeletionStatus> DeleteAccountAsync(CancellationToken ct) => _inner.DeleteAccountAsync(ct);

        public event Action AccountsChanged
        {
            add { _changed += value; _inner.AccountsChanged += value; }
            remove { _changed -= value; _inner.AccountsChanged -= value; }
        }

        async UniTask<IAuthenticationService> ServiceAsync() =>
            await UgsPilotSession.EnsureServicesAsync(_auth, Tag) ? UgsPilotSession.Service : null;

        /// <summary>The signed-in pilot has a Google account. A session restored from its token may not carry the
        /// pilot's accounts, so the first ask that finds none fetches the player's info once and redraws.</summary>
        bool Linked()
        {
            var svc = UgsPilotSession.Service;
            if (svc == null || !svc.IsSignedIn) return false;
            bool linked = !string.IsNullOrEmpty(svc.PlayerInfo?.GetGoogleId());
            if (!linked && _infoAskedFor != svc.PlayerId)
            {
                _infoAskedFor = svc.PlayerId;
                FetchPlayerInfoAsync(svc).Forget();
            }
            return linked;
        }

        async UniTaskVoid FetchPlayerInfoAsync(IAuthenticationService svc)
        {
            try
            {
                await svc.GetPlayerInfoAsync().AsMainThread();
                if (!string.IsNullOrEmpty(svc.PlayerInfo?.GetGoogleId())) _changed?.Invoke();
            }
            catch (Exception e)
            {
                _infoAskedFor = null;   // ask again the next time the Account tab draws; a linked pilot must not read as a guest
                CSDebug.LogVerbose(CSLogChannel.CloudData, $"[{Tag}] Player info not fetched: {e.Message}");
            }
        }

        void RememberName(IAuthenticationService svc, string accountName)
        {
            _accountName = accountName;
            _accountNameFor = svc.PlayerId;
        }

        /// <summary>After a refused switch: this pilot's session is still on the device, so sign back in with it.</summary>
        static async UniTask ReturnToSavedPilotAsync(IAuthenticationService svc)
        {
            if (svc.IsSignedIn || !svc.SessionTokenExists) return;
            try
            {
                await svc.SignInAnonymouslyAsync().AsMainThread();
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[{Tag}] This pilot could not be signed back in ({e.Message}); the next launch restores it.");
            }
        }

        static SignInOutcome Refused(string what, Exception e)
        {
            int code = e is RequestFailedException failed ? failed.ErrorCode : 0;
            return new SignInOutcome(SignInStatus.Failed, $"UGS refused the Google {what} ({code}: {e.Message})");
        }
    }
}
