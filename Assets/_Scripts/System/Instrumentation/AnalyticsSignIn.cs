using System;
using System.Collections.Generic;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Services.Authentication;

namespace CosmicShore.Core
{
    /// <summary>
    /// The <c>signed_in</c> event (Froglet Analytics only, Docs/Analytics/EVENT_SCHEMA.json): which identity provider
    /// a sign-in used and what kind of account it is, for the analytics console's Sign-ins page. Pure, so the mapping
    /// from UGS's identity list is held by <c>AnalyticsSignInTests</c>.
    /// </summary>
    public static class AnalyticsSignIn
    {
        // provider: the identity provider the account signs in with
        public const string ProviderAnonymous = "anonymous";
        public const string ProviderUsername = "username";
        public const string ProviderSteam = "steam";
        public const string ProviderGameCenter = "apple_game_center";
        public const string ProviderPlayGames = "google_play_games";
        public const string ProviderOther = "other";
        public const string ProviderNone = "none";

        // account_type: guest, username or platform; browser is the browser Toybox, which has no account
        public const string AccountGuest = "guest";
        public const string AccountUsername = "username";
        public const string AccountPlatform = "platform";
        public const string AccountBrowser = "browser";

        // how: the first sign-in of the session, or a change of player id during it
        public const string HowLaunch = "launch";
        public const string HowSwitch = "switch";

        /// <summary>
        /// The provider and account type from UGS's <c>PlayerInfo</c>: its identity type ids and its username. A
        /// platform identity wins over a username (it is the stronger sign-in); a username over nothing; no identity
        /// and no username is an anonymous guest.
        /// </summary>
        public static (string Provider, string AccountType) Classify(IEnumerable<string> identityTypeIds, string username)
        {
            string platform = null;
            bool other = false;
            if (identityTypeIds != null)
            {
                foreach (var id in identityTypeIds)
                {
                    switch (id)
                    {
                        case null:
                        case "":
                            continue;
                        case "steam":
                            platform ??= ProviderSteam;
                            break;
                        case "apple-game-center":
                            platform ??= ProviderGameCenter;
                            break;
                        case "google-play-games":
                            platform ??= ProviderPlayGames;
                            break;
                        case "username":
                        case "username-password":
                            username = string.IsNullOrEmpty(username) ? id : username;
                            break;
                        default:
                            other = true;
                            break;
                    }
                }
            }

            if (platform != null) return (platform, AccountPlatform);
            if (!string.IsNullOrEmpty(username)) return (ProviderUsername, AccountUsername);
            if (other) return (ProviderOther, AccountPlatform);
            return (ProviderAnonymous, AccountGuest);
        }

        /// <summary>
        /// The signed-in player's provider and account type from UGS's player info, fetched once when a restored
        /// session did not carry it; the browser Toybox has none (none, browser). Never throws: a failed fetch classifies from what the session already knew.
        /// Returns on the main thread.
        /// </summary>
        public static async UniTask<(string Provider, string AccountType)> ResolveAsync()
        {
            if (WebToybox.IsBuild)
                return (ProviderNone, AccountBrowser); // the browser Toybox: no account
            PlayerInfo info = null;
            try
            {
                var svc = AuthenticationService.Instance;
                info = svc?.PlayerInfo;
                if (svc != null && svc.IsSignedIn && (info?.Identities == null || info.Identities.Count == 0)
                    && string.IsNullOrEmpty(info?.Username))
                    info = await svc.GetPlayerInfoAsync().AsMainThread();
            }
            catch (Exception e)
            {
                CSDebug.LogVerbose(CSLogChannel.CloudData, $"[Analytics] Player info not fetched for signed_in: {e.Message}");
            }
            await MainThreadDispatcher.SwitchToMainThreadAsync();

            var identities = new List<string>();
            if (info?.Identities != null)
                foreach (var identity in info.Identities)
                    if (identity != null) identities.Add(identity.TypeId);
            return Classify(identities, info?.Username);
        }

        /// <summary>signed_in's parameters, exactly the schema's three.</summary>
        public static Dictionary<string, object> BuildParameters(string provider, string accountType, string how) => new()
        {
            [UGSKeys.ParamProvider] = provider ?? ProviderOther,
            [UGSKeys.ParamAccountType] = accountType ?? AccountGuest,
            [UGSKeys.ParamHow] = how ?? HowLaunch
        };

        /// <summary>The browser Toybox's visit: no account, nothing signed in to.</summary>
        public static Dictionary<string, object> BrowserParameters() =>
            BuildParameters(ProviderNone, AccountBrowser, HowLaunch);

        /// <summary>The prefix of the browser Toybox's analytics identity, beside its install id.</summary>
        public const string BrowserIdPrefix = "web_";

        /// <summary>The browser Toybox's analytics identity: <c>web_</c> and the device's install id. No account.</summary>
        public static string BrowserDistinctId(string installId) =>
            string.IsNullOrEmpty(installId) ? string.Empty : BrowserIdPrefix + installId;
    }
}
