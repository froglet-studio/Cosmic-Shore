using System;
using System.Threading.Tasks;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Unity.Services.Authentication;
using Unity.Services.Core;

namespace CosmicShore.Core
{
    /// <summary>
    /// UGS username/password accounts (the TEMPORARY cross-play sign-in, <see cref="PasswordSignInConfigSO"/>): UGS's
    /// rules checked before a request is sent, and the three calls - sign in, create, and save the signed-in pilot to a
    /// username. Each call answers with the line to show (from the config) or null when it worked; it never throws.
    /// </summary>
    public static class UgsPasswordAccount
    {
        /// <summary>What the player asked the window to do.</summary>
        public enum Action { SignIn = 0, Create = 1, SaveToThisPilot = 2 }

        /// <summary>The rule line for what is wrong with the input, or null when both meet UGS's rules.</summary>
        public static string CheckInput(string username, string password, PasswordSignInConfigSO words)
        {
            if (!PasswordRules.IsValidUsername(username)) return words.BadUsernameLine;
            if (!PasswordRules.IsValidPassword(password)) return words.BadPasswordLine;
            return null;
        }

        /// <summary>Runs <paramref name="action"/>. Null when it worked, else the line to show.</summary>
        public static async Task<string> RunAsync(Action action, string username, string password, PasswordSignInConfigSO words)
        {
            username = username?.Trim() ?? string.Empty;
            // Signing in checks nothing locally: an account made under older rules must still get in.
            var invalid = action == Action.SignIn ? null : CheckInput(username, password, words);
            if (invalid != null) return invalid;

            IAuthenticationService svc;
            try { svc = AuthenticationService.Instance; }
            catch (Exception) { return words.OfflineLine; }
            if (svc == null) return words.OfflineLine;

            try
            {
                switch (action)
                {
                    case Action.SignIn:
                        await svc.SignInWithUsernamePasswordAsync(username, password).AsMainThread();
                        break;
                    case Action.Create:
                        await svc.SignUpWithUsernamePasswordAsync(username, password).AsMainThread();
                        break;
                    default:
                        if (!string.IsNullOrEmpty(svc.PlayerInfo?.Username)) return words.AlreadyHasUsernameLine;
                        await svc.AddUsernamePasswordAsync(username, password).AsMainThread();
                        break;
                }
                return null;
            }
            catch (Exception e)
            {
                await MainThreadDispatcher.SwitchToMainThreadAsync();
                return LineFor(action, e, words);
            }
        }

        /// <summary>The line for a refused request. The service's own message goes to the log only.</summary>
        public static string LineFor(Action action, Exception e, PasswordSignInConfigSO words)
        {
            int code = e is RequestFailedException failed ? failed.ErrorCode : 0;
            CSDebug.LogWarning($"[PasswordSignIn] {action} refused ({code}: {e.Message})");
            if (code == CommonErrorCodes.TransportError) return words.OfflineLine;
            // The service, or another sign-in still running: nothing is wrong with what the player typed.
            if (code == CommonErrorCodes.Timeout || code == CommonErrorCodes.ServiceUnavailable ||
                code == CommonErrorCodes.TooManyRequests || code == AuthenticationErrorCodes.ClientInvalidUserState)
                return words.ServiceBusyLine;
            if (code == AuthenticationErrorCodes.InvalidParameters)
                return action == Action.SignIn ? words.SignInFailedLine : words.BadPasswordLine;
            return action == Action.SignIn ? words.SignInFailedLine : words.CreateFailedLine;
        }
    }
}
