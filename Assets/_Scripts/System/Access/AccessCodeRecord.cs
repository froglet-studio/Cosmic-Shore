using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>What the server (or the lack of one) said about a code.</summary>
    public enum AccessAnswer
    {
        /// <summary>No answer, or a server error. Never a refusal.</summary>
        Unreachable = 0,
        Accepted = 1,
        /// <summary>The server does not know the code.</summary>
        Unknown = 2,
        /// <summary>The code already belongs to as many players as it may.</summary>
        Used = 3,
        /// <summary>Refunded, or switched off by the team.</summary>
        Off = 4,
    }

    /// <summary>One answer from <c>POST /redeem</c>.</summary>
    public readonly struct AccessResult
    {
        public readonly AccessAnswer Answer;
        public readonly string Item;
        public readonly int Tokens;
        public readonly bool Lifetime;

        public AccessResult(AccessAnswer answer, string item = "", int tokens = 0, bool lifetime = false)
        {
            Answer = answer;
            Item = item ?? string.Empty;
            Tokens = Mathf.Max(0, tokens);
            Lifetime = lifetime;
        }

        public bool Accepted => Answer == AccessAnswer.Accepted;
        public bool Refused => Answer is AccessAnswer.Unknown or AccessAnswer.Used or AccessAnswer.Off;

        [Serializable]
        class Wire
        {
            public bool ok;
            public string reason;
            public string item;
            public int tokens;
            public bool lifetime;
        }

        /// <summary>
        /// Reads an answer. Only a 200 that says ok opens the game, and only a 403 that names one of the three reasons
        /// refuses it: a proxy's error page or a hotel's sign-in page is "unreachable", never a refusal.
        /// </summary>
        public static AccessResult Parse(long status, string body)
        {
            Wire wire = null;
            try { wire = JsonUtility.FromJson<Wire>(body); }
            catch (Exception) { /* not JSON: not our server */ }
            if (wire == null) return default;

            if (status == 200 && wire.ok) return new AccessResult(AccessAnswer.Accepted, wire.item, wire.tokens, wire.lifetime);
            if (status != 403 || wire.ok) return default;
            return wire.reason switch
            {
                "unknown" => new AccessResult(AccessAnswer.Unknown),
                "used" => new AccessResult(AccessAnswer.Used),
                "off" => new AccessResult(AccessAnswer.Off),
                _ => default,
            };
        }
    }

    /// <summary>The good codes entered on this device, and when the server last agreed with one. Kept in PlayerPrefs.</summary>
    [Serializable]
    public sealed class AccessCodeRecord
    {
        [Serializable]
        public sealed class Entry
        {
            public string code;
            /// <summary>Tokens on the code, by the server's last answer. Shown, never spent from here.</summary>
            public int tokens;
            /// <summary>Whether the code carries lifetime access, by the server's last answer.</summary>
            public bool lifetime;
        }

        public List<Entry> codes = new();
        public long lastGoodUtcMs;

        public bool HasCode => codes is { Count: > 0 };

        public int Tokens
        {
            get
            {
                int sum = 0;
                foreach (var entry in codes) sum += entry.tokens;
                return sum;
            }
        }

        public bool Lifetime => codes.Exists(e => e.lifetime);

        /// <summary>Saves a code with what it carries; a code already here takes the new answer.</summary>
        public void Add(string code, int tokens, bool lifetime)
        {
            code = Normalize(code);
            if (code.Length == 0) return;
            var known = codes.Find(e => e.code == code);
            if (known == null) codes.Add(known = new Entry { code = code });
            known.tokens = tokens;
            known.lifetime = lifetime;
        }

        public void Remove(string code) => codes.RemoveAll(e => e.code == Normalize(code));

        /// <summary>
        /// Whether a saved code still opens the game although the server did not answer. A clock set back by more than a
        /// day does not stretch the time.
        /// </summary>
        public bool WithinGrace(long nowUtcMs, int graceDays)
        {
            const long day = 86400000L;
            return HasCode && nowUtcMs - lastGoodUtcMs <= graceDays * day && nowUtcMs >= lastGoodUtcMs - day;
        }

        public static AccessCodeRecord FromJson(string json)
        {
            AccessCodeRecord record = null;
            try { record = string.IsNullOrEmpty(json) ? null : JsonUtility.FromJson<AccessCodeRecord>(json); }
            catch (Exception) { /* unreadable: the player types the code again */ }
            record ??= new AccessCodeRecord();
            record.codes ??= new List<Entry>();
            record.codes.RemoveAll(e => e == null || string.IsNullOrEmpty(e.code));
            return record;
        }

        /// <summary>
        /// One spelling per code, by the server's own rule (readCode in tools/store/worker.js): any case, spaces or
        /// dashes; O is 0, I and L are 1; the FROG in front is optional.
        /// </summary>
        public static string Normalize(string typed)
        {
            var sb = new StringBuilder();
            foreach (char c in (typed ?? string.Empty).ToUpperInvariant())
                if (c is >= 'A' and <= 'Z' or >= '0' and <= '9') sb.Append(c);
            string s = sb.ToString();
            if (s.StartsWith("FROG", StringComparison.Ordinal) || s.StartsWith("FR0G", StringComparison.Ordinal)) s = s.Substring(4);
            return s.Replace('O', '0').Replace('I', '1').Replace('L', '1');
        }
    }
}
