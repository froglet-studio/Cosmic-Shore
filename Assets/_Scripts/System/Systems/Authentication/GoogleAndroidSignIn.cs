using System.Threading;
using CosmicShore.ScriptableObjects;
using Cysharp.Threading.Tasks;
#if UNITY_ANDROID && !UNITY_EDITOR
using System;
using System.Threading.Tasks;
using CosmicShore.Utility;
using UnityEngine;
using UnityEngine.Scripting;
#endif

namespace CosmicShore.Core
{
    /// <summary>
    /// Gets a Google ID token on Android through Google's own account sheet (Credential Manager's "Sign in with
    /// Google"), for the same Google client the browser way asks for (<see cref="GoogleBrowserSignIn"/>), so a pilot is
    /// the same pilot on a phone and on a computer. The Java half is
    /// <c>Assets/Plugins/Android/GoogleSignIn.androidlib</c>. Android players only; everywhere else it answers
    /// <see cref="SignInStatus.Unavailable"/> at once.
    /// </summary>
    public static class GoogleAndroidSignIn
    {
        const string BridgeClass = "com.froglet.cosmicshore.googlesignin.GoogleSignInBridge";
        /// <summary>The bridge's reason when the player closed Google's sheet.</summary>
        public const string CancelledReason = "cancelled";

        public static bool IsSupported =>
#if UNITY_ANDROID && !UNITY_EDITOR
            true;
#else
            false;
#endif

        /// <summary>
        /// What the bridge's answer means: a token is passed on only when it carries this request's
        /// <paramref name="nonce"/>; the player closing the sheet is <see cref="SignInStatus.Cancelled"/>.
        /// </summary>
        public static GoogleTokenResult Read(string idToken, string reason, string nonce)
        {
            if (!string.IsNullOrEmpty(idToken) && string.IsNullOrEmpty(reason))
                return GoogleTokenResult.Checked(idToken, nonce);
            return new GoogleTokenResult(reason == CancelledReason ? SignInStatus.Cancelled : SignInStatus.Failed,
                                         null, null, $"Android answered '{reason}'");
        }

        /// <summary>
        /// Shows Google's account sheet and waits for the token. Throws <see cref="System.OperationCanceledException"/>
        /// only when <paramref name="ct"/> is cancelled (the sheet is closed with it); running out of time answers
        /// <see cref="SignInStatus.Cancelled"/>.
        /// </summary>
        public static async UniTask<GoogleTokenResult> RequestIdTokenAsync(GoogleSignInConfigSO config, CancellationToken ct)
        {
#if UNITY_ANDROID && !UNITY_EDITOR
            await MainThreadDispatcher.SwitchToMainThreadAsync();
            ct.ThrowIfCancellationRequested();

            string nonce = GoogleIdToken.NewSecret();
            var pending = new TaskCompletionSource<(string IdToken, string Reason)>(TaskCreationOptions.RunContinuationsAsynchronously);
            AndroidJavaObject closeSheet;
            try
            {
                using var unityPlayer = new AndroidJavaClass("com.unity3d.player.UnityPlayer");
                using var activity = unityPlayer.GetStatic<AndroidJavaObject>("currentActivity");
                using var bridge = new AndroidJavaClass(BridgeClass);
                closeSheet = bridge.CallStatic<AndroidJavaObject>("requestIdToken", activity, config.WebClientId, nonce,
                                                                  new Callback(pending));
            }
            catch (Exception e)
            {
                return new GoogleTokenResult(SignInStatus.Failed, null, null, $"could not start Google's sign-in ({e.Message})");
            }

            using (closeSheet)
            using (var timed = CancellationTokenSource.CreateLinkedTokenSource(ct))
            using (timed.Token.Register(() => pending.TrySetCanceled()))
            {
                timed.CancelAfter(TimeSpan.FromSeconds(config.TimeoutSeconds));
                try
                {
                    var answer = await pending.Task.AsMainThread();
                    return Read(answer.IdToken, answer.Reason, nonce);
                }
                catch (OperationCanceledException)
                {
                    closeSheet.Call("cancel");
                    ct.ThrowIfCancellationRequested();
                    return new GoogleTokenResult(SignInStatus.Cancelled, null, null, "Google's sheet did not answer in time");
                }
            }
#else
            await UniTask.CompletedTask;
            return new GoogleTokenResult(SignInStatus.Unavailable, null, null, "not an Android player");
#endif
        }

#if UNITY_ANDROID && !UNITY_EDITOR
        /// <summary>The Java bridge's callback; Java calls <see cref="onResult"/> by name, once, never with null.</summary>
        [Preserve]
        sealed class Callback : AndroidJavaProxy
        {
            readonly TaskCompletionSource<(string IdToken, string Reason)> _pending;

            public Callback(TaskCompletionSource<(string IdToken, string Reason)> pending) : base(BridgeClass + "$Callback") =>
                _pending = pending;

            [Preserve]
            public void onResult(string idToken, string error) => _pending.TrySetResult((idToken, error));
        }
#endif
    }
}
