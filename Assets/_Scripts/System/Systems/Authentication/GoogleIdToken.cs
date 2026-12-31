using System;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.Text;

namespace CosmicShore.Core
{
    /// <summary>
    /// The parts of Sign in with Google that need no engine and no network (<see cref="GooglePlatformSignIn"/>): the
    /// address the browser opens, reading what Google sends back, and reading an ID token's claims. An ID token is
    /// what UGS's Google provider takes (<c>SignInWithGoogleAsync</c>), and UGS accepts one only when it was issued to
    /// the Web App client ID set in its dashboard. So the browser is asked for the ID token itself
    /// (<c>response_type=id_token</c>, posted back to this computer), which needs no client secret: a code exchange
    /// for a Web App client needs its secret, and a game cannot keep one.
    /// </summary>
    public static class GoogleIdToken
    {
        public const string AuthorizationEndpoint = "https://accounts.google.com/o/oauth2/v2/auth";

        /// <summary>A fresh random value for <c>state</c> or <c>nonce</c>: 32 bytes, URL-safe.</summary>
        public static string NewSecret()
        {
            var bytes = new byte[32];
            using (var random = RandomNumberGenerator.Create())
                random.GetBytes(bytes);
            return Convert.ToBase64String(bytes).TrimEnd('=').Replace('+', '-').Replace('/', '_');
        }

        /// <summary>Where Google sends the browser back to. It must be listed, exactly, under the client's
        /// "Authorized redirect URIs" (Tools/UGS/README.md).</summary>
        public static string RedirectUri(int port) => $"http://127.0.0.1:{port}";

        /// <summary>The Google page to open. <c>form_post</c> has Google post the token to <paramref name="redirectUri"/>,
        /// so it is never in an address or the browser's history.</summary>
        public static string AuthorizationUrl(string clientId, string redirectUri, string scope, string state, string nonce) =>
            AuthorizationEndpoint +
            "?client_id=" + Uri.EscapeDataString(clientId ?? string.Empty) +
            "&redirect_uri=" + Uri.EscapeDataString(redirectUri ?? string.Empty) +
            "&response_type=id_token" +
            "&response_mode=form_post" +
            "&scope=" + Uri.EscapeDataString(scope ?? string.Empty) +
            "&state=" + Uri.EscapeDataString(state ?? string.Empty) +
            "&nonce=" + Uri.EscapeDataString(nonce ?? string.Empty) +
            "&prompt=select_account";

        /// <summary>Reads <c>a=1&amp;b=two+words</c> (a form body, a query or a fragment). A name given twice keeps
        /// its first value.</summary>
        public static Dictionary<string, string> ParseForm(string form)
        {
            var values = new Dictionary<string, string>(StringComparer.Ordinal);
            if (string.IsNullOrEmpty(form)) return values;
            foreach (var pair in form.Split('&'))
            {
                if (pair.Length == 0) continue;
                int eq = pair.IndexOf('=');
                string name = Decode(eq < 0 ? pair : pair.Substring(0, eq));
                string value = eq < 0 ? string.Empty : Decode(pair.Substring(eq + 1));
                if (name.Length > 0 && !values.ContainsKey(name)) values[name] = value;
            }
            return values;
        }

        static string Decode(string text)
        {
            try { return Uri.UnescapeDataString(text.Replace('+', ' ')); }
            catch (UriFormatException) { return string.Empty; }
        }

        /// <summary>Whether two secrets are the same, in a time that does not depend on where they differ.</summary>
        public static bool SameSecret(string a, string b)
        {
            if (string.IsNullOrEmpty(a) || string.IsNullOrEmpty(b) || a.Length != b.Length) return false;
            int diff = 0;
            for (int i = 0; i < a.Length; i++) diff |= a[i] ^ b[i];
            return diff == 0;
        }

        /// <summary>The claims of an ID token (<c>header.payload.signature</c>), as JSON. It is NOT verified here: UGS
        /// checks the signature, the audience and the expiry when it takes the token.</summary>
        public static bool TryReadPayloadJson(string idToken, out string json)
        {
            json = null;
            if (string.IsNullOrEmpty(idToken)) return false;
            var parts = idToken.Split('.');
            if (parts.Length != 3 || parts[1].Length == 0) return false;
            string padded = parts[1].Replace('-', '+').Replace('_', '/');
            padded = padded.PadRight(padded.Length + (4 - padded.Length % 4) % 4, '=');
            try
            {
                json = Encoding.UTF8.GetString(Convert.FromBase64String(padded));
                return json.Length > 0;
            }
            catch (FormatException)
            {
                return false;
            }
        }
    }
}
