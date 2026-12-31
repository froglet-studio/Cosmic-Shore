using System;
using System.Threading.Tasks;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Services.Authentication;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// What every <see cref="IPlatformSignIn"/> provider does to the signed-in pilot's session the same way
    /// (<see cref="PasswordPlatformSignIn"/>, <see cref="GooglePlatformSignIn"/>): start Unity Services late, save the
    /// pilot before leaving it, and close the game after the pilot changed. The services in memory keep the pilot
    /// they loaded, so a change of pilot ends in a clean launch, which only a desktop build (or the editor) may do.
    /// </summary>
    public static class UgsPilotSession
    {
        /// <summary>Leaving the pilot closes the game, which only a desktop build (or the editor) may do.</summary>
        public static bool CanCloseGame =>
            Application.isEditor || (!Application.isMobilePlatform && Application.platform != RuntimePlatform.WebGLPlayer);

        /// <summary>The SDK's service, or null while Unity Services has not started (asking for it throws then).</summary>
        public static IAuthenticationService Service
        {
            get
            {
                try { return AuthenticationService.Instance; }
                catch (Exception) { return null; }
            }
        }

        /// <summary>Unity Services may not have started (the game was launched without a connection). Tries again
        /// here; false when it still does not start. <paramref name="tag"/> names the caller in the log.</summary>
        public static async UniTask<bool> EnsureServicesAsync(AuthenticationServiceFacade auth, string tag)
        {
            if (auth == null) return true;
            try
            {
                await auth.EnsureInitializedAsync().AsMainThread();
                return true;
            }
            catch (Exception e)
            {
                await MainThreadDispatcher.SwitchToMainThreadAsync();
                CSDebug.LogWarning($"[{tag}] Unity Services did not start: {e.Message}");
                return false;
            }
        }

        /// <summary>Sends the pilot's last changes to ITS account. Never throws: a pilot that could not be saved must
        /// still be able to leave.</summary>
        public static async UniTask FlushAsync(Func<Task> flush, string tag)
        {
            if (flush != null)
            {
                try { await flush().AsUniTask(); }
                catch (Exception e) { CSDebug.LogWarning($"[{tag}] Saving the pilot before leaving it failed: {e.Message}"); }
            }
            await MainThreadDispatcher.SwitchToMainThreadAsync();
        }

        public static void CloseGame()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
