using System;
using System.Threading;
using System.Threading.Tasks;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Services.Authentication;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// The TEMPORARY cross-play sign-in (Shombith, 2026-11-29): UGS username/password accounts, offered as
    /// <see cref="SignInProvider.UsernamePassword"/> beside the platform providers until Steam, Google and Apple are
    /// switched on. It wraps the registered <see cref="IPlatformSignIn"/> and answers only for its own provider;
    /// every other call goes to the inner one, so the platform providers' lock (SignInProvidersSO) is unchanged.
    /// <list type="bullet">
    /// <item>Sign in (the sign-in window): <see cref="PasswordSignInWindow"/> signs in to, or creates, an account.</item>
    /// <item>Link (Settings > Account): gives the signed-in pilot a username and password, keeping its progress.</item>
    /// <item>Sign out: flushes the pilot's data, signs out, forgets the session and CLOSES the game, so the next pilot
    /// starts from a clean launch (in-memory services keep the pilot they loaded). Offered on desktop builds and in the
    /// editor only; a phone saves its pilot to a username and signs in with it on a fresh install.</item>
    /// </list>
    /// Switched off by <see cref="PasswordSignInConfigSO.Enabled"/>.
    /// </summary>
    public sealed class PasswordPlatformSignIn : IPlatformSignIn
    {
        readonly IPlatformSignIn _inner;
        readonly PasswordSignInConfigSO _words;
        readonly AuthenticationServiceFacade _auth;
        readonly Func<Task> _flush;
        Action _changed;
        /// <summary>The player whose info was asked for, so it is asked once per player and not once per launch.</summary>
        string _infoAskedFor;

        public PasswordPlatformSignIn(IPlatformSignIn inner, PasswordSignInConfigSO words, AuthenticationServiceFacade auth,
                                      Func<Task> flush = null)
        {
            _inner = inner ?? new NoPlatformSignIn();
            _words = words;
            _auth = auth;
            _flush = flush;
        }

        static bool Mine(SignInProvider provider) => provider == SignInProvider.UsernamePassword;

        bool Offered => _words && _words.Enabled;

        /// <summary>Signing out closes the game, which only a desktop build (or the editor) may do.</summary>
        static bool CanCloseGame =>
            Application.isEditor || (!Application.isMobilePlatform && Application.platform != RuntimePlatform.WebGLPlayer);

        public bool IsAvailable(SignInProvider provider) => Mine(provider) ? Offered : _inner.IsAvailable(provider);

        public bool UsesBrowser(SignInProvider provider) => !Mine(provider) && _inner.UsesBrowser(provider);

        public bool IsLinked(SignInProvider provider) =>
            Mine(provider) ? Offered && !string.IsNullOrEmpty(Username()) : _inner.IsLinked(provider);

        public string LinkedName(SignInProvider provider) => Mine(provider) ? Username() ?? string.Empty : _inner.LinkedName(provider);

        /// <summary>A pilot with a username signs out and back in on any device; a guest may leave too, after the
        /// guest warning (Settings > Account), to sign in with a username made elsewhere.</summary>
        public bool CanSignOut => _inner.CanSignOut || (Offered && CanCloseGame && _auth != null && _auth.IsSignedIn);

        public bool CanDeleteAccount => _inner.CanDeleteAccount;

        public async UniTask<SignInOutcome> SignInAsync(SignInProvider provider, CancellationToken ct)
        {
            if (!Mine(provider)) return await _inner.SignInAsync(provider, ct);
            if (!Offered) return SignInOutcome.Unavailable(provider);
            bool ok = await RunWindowAsync(PasswordSignInWindow.Mode.SignIn, ct);
            return ok ? new SignInOutcome(SignInStatus.Succeeded) : new SignInOutcome(SignInStatus.Cancelled, "closed the password window");
        }

        public async UniTask<SignInOutcome> LinkAsync(SignInProvider provider, CancellationToken ct)
        {
            if (!Mine(provider)) return await _inner.LinkAsync(provider, ct);
            if (!Offered) return SignInOutcome.Unavailable(provider);
            bool ok = await RunWindowAsync(PasswordSignInWindow.Mode.SaveToThisPilot, ct);
            if (ok) _changed?.Invoke();
            return ok ? new SignInOutcome(SignInStatus.Succeeded) : new SignInOutcome(SignInStatus.Cancelled, "closed the password window");
        }

        public UniTask<SignInOutcome> SwitchToLinkedPilotAsync(SignInProvider provider, CancellationToken ct) =>
            Mine(provider) ? UniTask.FromResult(SignInOutcome.Unavailable(provider)) : _inner.SwitchToLinkedPilotAsync(provider, ct);

        public async UniTask SignOutAsync(CancellationToken ct)
        {
            if (_inner.CanSignOut)
            {
                await _inner.SignOutAsync(ct);
                return;
            }
            if (!Offered || !CanCloseGame) return;

            // The pilot's last changes go to ITS account before the session is dropped.
            if (_flush != null)
            {
                try { await _flush().AsUniTask(); }
                catch (Exception e) { CSDebug.LogWarning($"[PasswordSignIn] Flush before sign-out failed: {e.Message}"); }
            }
            await MainThreadDispatcher.SwitchToMainThreadAsync();
            _auth?.SignOut(clearSessionToken: true);
            _changed?.Invoke();
            CloseGame();
        }

        public UniTask<AccountDeletionStatus> DeleteAccountAsync(CancellationToken ct) => _inner.DeleteAccountAsync(ct);

        public event Action AccountsChanged
        {
            add { _changed += value; _inner.AccountsChanged += value; }
            remove { _changed -= value; _inner.AccountsChanged -= value; }
        }

        /// <summary>Opens the window and waits for it to close: true when what the player pressed worked.</summary>
        async UniTask<bool> RunWindowAsync(PasswordSignInWindow.Mode mode, CancellationToken ct)
        {
            await MainThreadDispatcher.SwitchToMainThreadAsync();
            var done = new UniTaskCompletionSource<bool>();
            var window = PasswordSignInWindow.Open(mode,
                async (action, username, password) => await EnsureServicesAsync()
                    ? await UgsPasswordAccount.RunAsync(action, username, password, _words)
                    : _words.OfflineLine,
                ok => done.TrySetResult(ok));
            using (ct.Register(() => { if (window) window.Cancel(); }))
                return await done.Task;
        }

        /// <summary>Unity Services may not have started (the game was launched without a connection). Try again here, or
        /// the window answered "No connection" for the rest of the launch, however good the connection had become.</summary>
        async UniTask<bool> EnsureServicesAsync()
        {
            if (_auth == null) return true;
            try
            {
                await _auth.EnsureInitializedAsync().AsMainThread();
                return true;
            }
            catch (Exception e)
            {
                await MainThreadDispatcher.SwitchToMainThreadAsync();
                CSDebug.LogWarning($"[PasswordSignIn] Unity Services did not start: {e.Message}");
                return false;
            }
        }

        /// <summary>The signed-in account's username, or null. The first ask after a cached sign-in fetches the player's
        /// info once (a session restored from its token may not carry the username) and redraws the Account tab.</summary>
        string Username()
        {
            IAuthenticationService svc;
            try { svc = AuthenticationService.Instance; }
            catch (Exception) { return null; }
            if (svc == null || !svc.IsSignedIn) return null;
            var name = svc.PlayerInfo?.Username;
            if (string.IsNullOrEmpty(name) && _infoAskedFor != svc.PlayerId)
            {
                _infoAskedFor = svc.PlayerId;
                FetchPlayerInfoAsync(svc).Forget();
            }
            return name;
        }

        async UniTaskVoid FetchPlayerInfoAsync(IAuthenticationService svc)
        {
            try
            {
                await svc.GetPlayerInfoAsync().AsMainThread();
                if (!string.IsNullOrEmpty(svc.PlayerInfo?.Username)) _changed?.Invoke();
            }
            catch (Exception e)
            {
                _infoAskedFor = null;   // ask again the next time the Account tab draws; a saved pilot must not read as a guest
                CSDebug.LogVerbose(CSLogChannel.CloudData, $"[PasswordSignIn] Player info not fetched: {e.Message}");
            }
        }

        static void CloseGame()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
