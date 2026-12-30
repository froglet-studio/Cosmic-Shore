using System;
using System.Threading;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>What asking Google for an ID token ended with.</summary>
    public readonly struct GoogleTokenResult
    {
        public readonly SignInStatus Status;
        public readonly string IdToken;
        /// <summary>The Google account's name, when the scope asks for it (<c>profile</c>); else empty.</summary>
        public readonly string AccountName;
        /// <summary>For the log; never shown.</summary>
        public readonly string Reason;

        public GoogleTokenResult(SignInStatus status, string idToken, string accountName, string reason)
        {
            Status = status;
            IdToken = idToken;
            AccountName = accountName ?? string.Empty;
            Reason = reason;
        }

        public bool Succeeded => Status == SignInStatus.Succeeded;

        /// <summary>The claims read from a token. Google's field names.</summary>
        [Serializable]
        sealed class Claims
        {
            public string nonce;
            public string name;
        }

        /// <summary>
        /// The result for a token Google handed back: succeeded only when the token carries this request's
        /// <paramref name="nonce"/>, so a token made for another request (or another app) is never passed on. UGS
        /// checks the token's signature and who it was made for.
        /// </summary>
        public static GoogleTokenResult Checked(string idToken, string nonce)
        {
            Claims claims = null;
            if (GoogleIdToken.TryReadPayloadJson(idToken, out string json))
            {
                try { claims = JsonUtility.FromJson<Claims>(json); }
                catch (ArgumentException) { claims = null; }
            }
            if (claims == null || !GoogleIdToken.SameSecret(nonce, claims.nonce))
                return new GoogleTokenResult(SignInStatus.Failed, null, null, "the token is not the answer to this sign-in");
            return new GoogleTokenResult(SignInStatus.Succeeded, idToken, claims.name, null);
        }
    }

    /// <summary>
    /// Gets a Google ID token through the player's own browser (Docs/MENU_REDESIGN_B.md §54, "Finish in your
    /// browser"): opens Google's page, waits on 127.0.0.1 for the answer (<see cref="GoogleLoopbackListener"/>) and
    /// checks it is the answer to THIS request. Desktop players and the editor only: a phone and a browser build have
    /// no port to be handed back to, and Google does not allow this way for phone apps (Android has its own:
    /// <see cref="GoogleAndroidSignIn"/>).
    /// </summary>
    public static class GoogleBrowserSignIn
    {
        public static bool IsSupported =>
            Application.isEditor ||
            Application.platform == RuntimePlatform.WindowsPlayer ||
            Application.platform == RuntimePlatform.OSXPlayer ||
            Application.platform == RuntimePlatform.LinuxPlayer;

        /// <summary>
        /// Opens the browser and waits for the token. Throws <see cref="OperationCanceledException"/> only when
        /// <paramref name="ct"/> is cancelled (Cancel, or Open again); running out of time answers
        /// <see cref="SignInStatus.Cancelled"/>.
        /// </summary>
        public static async UniTask<GoogleTokenResult> RequestIdTokenAsync(GoogleSignInConfigSO config, CancellationToken ct)
        {
            await MainThreadDispatcher.SwitchToMainThreadAsync();
            ct.ThrowIfCancellationRequested();

            using var listener = GoogleLoopbackListener.TryStart(config.LoopbackPorts);
            if (listener == null)
                return new GoogleTokenResult(SignInStatus.Failed, null, null, "every sign-in port on this computer is in use");

            string state = GoogleIdToken.NewSecret(), nonce = GoogleIdToken.NewSecret();
            var pages = new GoogleBrowserPages(config.DonePageTitle, config.DonePageBody, config.FailedPageTitle, config.FailedPageBody);
            using var timed = CancellationTokenSource.CreateLinkedTokenSource(ct);
            timed.CancelAfter(TimeSpan.FromSeconds(config.TimeoutSeconds));
            var waiting = listener.WaitAsync(state, pages, timed.Token);

            Application.OpenURL(GoogleIdToken.AuthorizationUrl(
                config.WebClientId, GoogleIdToken.RedirectUri(listener.Port), config.Scope, state, nonce));

            GoogleCallback callback;
            try
            {
                callback = await waiting.AsMainThread();
            }
            catch (OperationCanceledException)
            {
                ct.ThrowIfCancellationRequested();
                return new GoogleTokenResult(SignInStatus.Cancelled, null, null, "the browser did not answer in time");
            }

            if (string.IsNullOrEmpty(callback.IdToken))
            {
                // access_denied is the player closing Google's page or choosing Cancel there.
                bool cancelled = callback.Error == "access_denied";
                return new GoogleTokenResult(cancelled ? SignInStatus.Cancelled : SignInStatus.Failed, null, null,
                                             $"Google answered '{callback.Error}'");
            }

            return GoogleTokenResult.Checked(callback.IdToken, nonce);
        }
    }
}
