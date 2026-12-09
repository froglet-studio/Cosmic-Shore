using System;
using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Titles
{
    /// <summary>
    /// The door every title surface listens at: the titles of the match that just ended, one per pilot, raised on every
    /// peer by MatchTitleReporter (Controller/Arcade, arcade and arena only). <see cref="Last"/> keeps them for a panel that
    /// opens later; a replay or a new match clears them.
    /// </summary>
    public static class MatchTitles
    {
        static readonly IReadOnlyList<MatchTitleAward> None = Array.Empty<MatchTitleAward>();

        /// <summary>Raised once per finished match with every pilot's title, best place first.</summary>
        public static event Action<IReadOnlyList<MatchTitleAward>> Decided;

        /// <summary>The last finished match's titles; empty until one ends, and after a replay starts.</summary>
        public static IReadOnlyList<MatchTitleAward> Last { get; private set; } = None;

        public static void Publish(IReadOnlyList<MatchTitleAward> awards)
        {
            Last = awards ?? None;
            Decided?.Invoke(Last);
        }

        public static void Clear() => Last = None;

        /// <summary>The award for a player by name (the scoreboard's rows carry names), or false.</summary>
        public static bool TryGetFor(string playerName, out MatchTitleAward award)
        {
            foreach (var a in Last)
                if (a.PlayerName == playerName) { award = a; return true; }
            award = default;
            return false;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            Decided = null;
            Last = None;
        }
    }
}
