using System;
using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.ScriptableObjects
{
    /// <summary>
    /// Sign in with Google (Docs/MENU_REDESIGN_B.md §54; <c>GooglePlatformSignIn</c>): the switch, the Google client
    /// and the words of the page the browser shows when it hands the player back. Loaded from
    /// <c>Resources/GoogleSignInConfig</c>. Off by default: with it off, or with no client ID, the Google button stays
    /// locked exactly as before. Switching it on is a few steps, in Tools/UGS/README.md ("Switching on Sign in with
    /// Google"); Android has a switch of its own, because it needs one more thing set up at Google first.
    /// </summary>
    [CreateAssetMenu(fileName = "GoogleSignInConfig", menuName = "ScriptableObjects/Sign-In/Google Sign-In Config")]
    public class GoogleSignInConfigSO : ScriptableObject
    {
        public const string ResourcePath = "GoogleSignInConfig";
        const string ClientIdSuffix = ".apps.googleusercontent.com";

        [Header("Switch")]
        [Tooltip("Offer Sign in with Google. Turn on only after the Google provider is enabled in the UGS dashboard with " +
                 "the client ID below (Tools/UGS/README.md); until then UGS refuses every Google sign-in.")]
        [SerializeField] bool signInWithGoogle;

        [Tooltip("Google Cloud console > APIs & Services > Credentials: the OAuth client of type \"Web application\" " +
                 "(…apps.googleusercontent.com). The SAME ID the UGS Google provider is set up with: UGS takes a Google " +
                 "sign-in only when it was made for that ID. Not a secret.")]
        [SerializeField] string webClientId = "";

        [Header("Phone sign-in (Android)")]
        [Tooltip("Offer it on Android too, through Google's own account sheet. Needs the switch above. Turn on only " +
                 "after the SAME Google Cloud project also has an OAuth client of type \"Android\" for the game's package " +
                 "name and the SHA-1 of EACH key a build is signed with (Play's app signing key, the upload key, a debug " +
                 "key for local builds); until then Google refuses on the phone. That client's ID goes nowhere in the game.")]
        [SerializeField] bool androidSignIn;

        [Header("Browser sign-in (Windows, macOS, Linux, the editor)")]
        [Tooltip("The ports on this computer Google may hand the player back to, tried in order (a port another program " +
                 "holds is skipped). EACH must be listed under the client's \"Authorized redirect URIs\" as " +
                 "http://127.0.0.1:<port> with nothing after it. Changing these means changing that list too.")]
        [SerializeField] int[] loopbackPorts = { 51731, 51732, 51733 };

        [Tooltip("What the game asks Google for. \"openid\" is the account's ID and nothing else. Adding \"profile\" also " +
                 "gives the account's name, shown on the Account row for this launch only and never saved; it is personal " +
                 "data, so the privacy policy and the store labels must say so first (Docs/Legal).")]
        [SerializeField] string scope = "openid";

        [Tooltip("How long to wait for the player to finish in the browser, or on Google's sheet on Android, before the " +
                 "sign-in window says it did not finish.")]
        [SerializeField, Min(30f)] float timeoutSeconds = 300f;

        [Header("Words: the browser page (empty shows nothing)")]
        [SerializeField] string donePageTitle = "You are signed in";
        [SerializeField] string donePageBody = "You can close this tab and go back to Cosmic Shore.";
        [SerializeField] string failedPageTitle = "Sign-in did not finish";
        [SerializeField] string failedPageBody = "Go back to Cosmic Shore and try again.";

        [Header("Words: Settings > Account")]
        [Tooltip("The other pilot's name in the link-conflict window. The game cannot read a pilot it is not signed in " +
                 "as, so this stands in for its name.")]
        [SerializeField] string otherPilotName = "your Google pilot";

        /// <summary>The switch is on and the client ID looks like one. Each platform adds its own need: the browser a
        /// port (<see cref="LoopbackPorts"/>), Android its switch (<see cref="OnAndroid"/>).</summary>
        public bool Enabled => signInWithGoogle && IsWebClientId(webClientId);
        public bool OnAndroid => androidSignIn;
        public string WebClientId => (webClientId ?? string.Empty).Trim();
        public IReadOnlyList<int> LoopbackPorts => loopbackPorts ?? Array.Empty<int>();
        public string Scope => string.IsNullOrWhiteSpace(scope) ? "openid" : scope.Trim();
        public float TimeoutSeconds => Mathf.Max(30f, timeoutSeconds);
        public string DonePageTitle => donePageTitle ?? string.Empty;
        public string DonePageBody => donePageBody ?? string.Empty;
        public string FailedPageTitle => failedPageTitle ?? string.Empty;
        public string FailedPageBody => failedPageBody ?? string.Empty;
        public string OtherPilotName => otherPilotName ?? string.Empty;

        /// <summary>Looks like a Google OAuth client ID. Catches an empty field and a pasted secret, not a wrong ID.</summary>
        public static bool IsWebClientId(string id)
        {
            id = id?.Trim();
            if (string.IsNullOrEmpty(id) || id.Length <= ClientIdSuffix.Length) return false;
            if (!id.EndsWith(ClientIdSuffix, StringComparison.Ordinal)) return false;
            foreach (var c in id)
                if (char.IsWhiteSpace(c)) return false;
            return true;
        }

        static GoogleSignInConfigSO s_loaded;

        public static GoogleSignInConfigSO LoadOrDefault()
        {
            if (s_loaded) return s_loaded;
            s_loaded = Resources.Load<GoogleSignInConfigSO>(ResourcePath);
            if (!s_loaded) s_loaded = CreateInstance<GoogleSignInConfigSO>();
            return s_loaded;
        }
    }
}
