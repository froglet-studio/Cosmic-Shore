using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.UI;
using Cysharp.Threading.Tasks;
using UnityEngine;

namespace CosmicShore.Titles
{
    /// <summary>
    /// The player's titles on this device: the server's TITLE_DATA as last answered (<see cref="Current"/>) and every
    /// title held at its best rarity (<see cref="Earned"/>: match titles from TITLE_DATA, ladders from the numbers the
    /// game already saves). Reads only; the server is TITLE_DATA's only writer. Every call is a no-op while
    /// <see cref="TitleReportGate"/> is off, except <see cref="Recompute"/> (ladders need no server).
    /// </summary>
    public static class TitleDataService
    {
        static TitleData s_current = new();
        static List<TitleRef> s_earned = new();

        /// <summary>TITLE_DATA as the server last answered; empty before the first answer.</summary>
        public static TitleData Current => s_current;

        /// <summary>Every title held, once each, at its best rarity.</summary>
        public static IReadOnlyList<TitleRef> Earned => s_earned;

        /// <summary>Raised when <see cref="Current"/> or <see cref="Earned"/> changes.</summary>
        public static event Action Changed;

        /// <summary>
        /// Raised with what a finished match newly earned (a rarity step, Unbroken and its omni), as the server
        /// answered. The reward cards turn each into a card in the app shell.
        /// </summary>
        public static event Action<IReadOnlyList<TitleEarned>> NewlyEarned;

        /// <summary>The held title for a key at its best rarity, or an empty title.</summary>
        public static TitleRef Held(string key) => TitleProgress.Held(s_earned, key);

        /// <summary>Asks the server for TITLE_DATA (app start, after sign-in).</summary>
        public static async UniTask RefreshAsync()
        {
            if (!TitleReportGate.IsActive) { Recompute(); return; }
            var result = await ServerTitles.StateAsync();
            if (result is { ok: true, data: not null }) s_current = result.data;
            Recompute();
        }

        /// <summary>Sends a finished match's titles; the server counts the caller's own and answers what it earned.</summary>
        public static async UniTask RecordMatchAsync(string matchId, string mode, List<ServerTitles.Award> awards)
        {
            if (!TitleReportGate.IsActive || string.IsNullOrEmpty(matchId) || awards is not { Count: > 0 }) return;
            var result = await ServerTitles.RecordAsync(matchId, mode, awards);
            if (result is not { ok: true }) return;
            if (result.data != null) s_current = result.data;
            Recompute();
            if (result.earned is { Count: > 0 }) NewlyEarned?.Invoke(result.earned);
        }

        /// <summary>Rebuilds <see cref="Earned"/> from TITLE_DATA, the hangar and the profile, and raises
        /// <see cref="Changed"/>. Call after the hangar or profile loads.</summary>
        public static void Recompute()
        {
            var catalog = TitleCatalogSO.Load();
            var hangar = UGSDataService.Instance != null && UGSDataService.Instance.Hangar.IsLoaded
                ? UGSDataService.Instance.Hangar.Data : null;
            var profile = PlayerDataService.Instance != null ? PlayerDataService.Instance.CurrentProfile : null;
            s_earned = TitleProgress.Earned(catalog, s_current, hangar, profile);
            Changed?.Invoke();
        }

        /// <summary>For edit-mode tests and the editor preview: holds a record as if the server had answered it.</summary>
        internal static void SetForTests(TitleData data, List<TitleRef> earned)
        {
            s_current = data ?? new TitleData();
            s_earned = earned ?? new List<TitleRef>();
            Changed?.Invoke();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            s_current = new TitleData();
            s_earned = new List<TitleRef>();
            Changed = null;
            NewlyEarned = null;
        }
    }
}
