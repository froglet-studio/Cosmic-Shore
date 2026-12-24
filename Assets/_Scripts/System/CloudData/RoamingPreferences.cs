using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// Device preferences that roam with the account through PLAYER_SETTINGS (Backend Codex step 11): the favourite
    /// arcade games (<see cref="FavoriteSystem"/>) and the picked colour set (<see cref="ColorSetPreference"/>). Both
    /// stay device stores, so they work offline; this keeps the cloud copy beside them.
    ///
    /// <para>Each preference follows <see cref="RoamingRule"/> on its own stamp. At a first meeting favourites are
    /// UNIONED so neither device's list is lost, and the colour pick stays this device's own.</para>
    ///
    /// <para><see cref="UGSDataService"/> attaches it whenever the cloud data is (re)loaded.</para>
    /// </summary>
    public static class RoamingPreferences
    {
        const string FavoritesTicksKey = "CosmicShore.Favorites.ModifiedUtcTicks";
        const string ColorSetTicksKey = "CosmicShore.ColorSet.ModifiedUtcTicks";

        static PlayerSettingsRepository s_repo;
        static bool s_applying;   // set while cloud values are written locally, so they do not echo back

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            s_repo = null;
            s_applying = false;
        }

        /// <summary>Favourites both devices had, local order first. Duplicates dropped.</summary>
        public static List<int> Union(IEnumerable<int> local, IEnumerable<int> cloud)
        {
            var all = new List<int>();
            foreach (var v in local) if (!all.Contains(v)) all.Add(v);
            foreach (var v in cloud) if (!all.Contains(v)) all.Add(v);
            return all;
        }

        /// <summary>Starts roaming with <paramref name="repo"/> (loaded) and reconciles both preferences now.</summary>
        public static void Attach(PlayerSettingsRepository repo)
        {
            if (repo == null) return;
            if (s_repo == null)
            {
                FavoriteSystem.OnFavoriteChanged += HandleFavoriteChanged;
                ColorSetPreference.Saved += HandleColorSetSaved;
            }
            s_repo = repo;
            ReconcileFavorites();
            ReconcileColorSet();
        }

        // ── Favourites ──

        static void ReconcileFavorites()
        {
            var cloud = s_repo.Data;
            if (cloud.FavoriteModes == null) cloud.FavoriteModes = new List<int>();
            var local = ToValues(FavoriteSystem.All());
            long localTicks = RoamingRule.ReadTicks(FavoritesTicksKey);
            if (RoamingRule.AwaitsFirstMeeting(localTicks, !s_repo.CloudAnswerPending)) return;

            switch (RoamingRule.Decide(cloud.FavoritesModifiedUtcTicks, localTicks, local.Count > 0))
            {
                case RoamingRule.Direction.TakeCloud:
                    ApplyFavorites(cloud.FavoriteModes, cloud.FavoritesModifiedUtcTicks);
                    break;
                case RoamingRule.Direction.FirstMeeting:
                    var both = Union(local, cloud.FavoriteModes);
                    ApplyFavorites(both, RoamingRule.Now());
                    PushFavorites(both, RoamingRule.ReadTicks(FavoritesTicksKey));
                    break;
                case RoamingRule.Direction.PushLocal:
                    PushFavorites(local, localTicks == 0 ? RoamingRule.Stamp(FavoritesTicksKey) : localTicks);
                    break;
            }
        }

        static void HandleFavoriteChanged(GameModes game, bool favorited)
        {
            if (s_applying || s_repo == null) return;
            if (RoamingRule.AwaitsFirstMeeting(RoamingRule.ReadTicks(FavoritesTicksKey), !s_repo.CloudAnswerPending)) return;
            PushFavorites(ToValues(FavoriteSystem.All()), RoamingRule.Stamp(FavoritesTicksKey));
        }

        static void ApplyFavorites(List<int> values, long ticks)
        {
            var games = new List<GameModes>();
            foreach (var v in values)
                if (Enum.IsDefined(typeof(GameModes), v)) games.Add((GameModes)v);   // a mode this build lacks stays in the cloud list only
            s_applying = true;
            try { FavoriteSystem.ReplaceAll(games); }
            finally { s_applying = false; }
            RoamingRule.WriteTicks(FavoritesTicksKey, ticks);
        }

        static void PushFavorites(List<int> values, long ticks)
        {
            var cloud = s_repo.Data;
            // Keep the modes this build does not know: another build's favourites must survive this one's save.
            foreach (var v in cloud.FavoriteModes ?? new List<int>())
                if (!Enum.IsDefined(typeof(GameModes), v) && !values.Contains(v)) values.Add(v);
            cloud.FavoriteModes = values;
            cloud.FavoritesModifiedUtcTicks = ticks;
            s_repo.MarkDirty();
        }

        static List<int> ToValues(List<GameModes> games) => games.ConvertAll(g => (int)g);

        // ── Colour set ──

        static void ReconcileColorSet()
        {
            var cloud = s_repo.Data;
            string local = ColorSetPreference.Load();
            long localTicks = RoamingRule.ReadTicks(ColorSetTicksKey);

            switch (RoamingRule.Decide(cloud.ColorSetModifiedUtcTicks, localTicks, !string.IsNullOrEmpty(local)))
            {
                case RoamingRule.Direction.TakeCloud:
                    ApplyColorSet(cloud.ColorSetId ?? string.Empty, cloud.ColorSetModifiedUtcTicks);
                    break;
                case RoamingRule.Direction.FirstMeeting:
                case RoamingRule.Direction.PushLocal:
                    // This device made a pick of its own: it stands, and the cloud follows it.
                    PushColorSet(local, localTicks == 0 ? RoamingRule.Stamp(ColorSetTicksKey) : localTicks);
                    break;
            }
        }

        static void HandleColorSetSaved(string id)
        {
            if (s_applying || s_repo == null) return;
            PushColorSet(id, RoamingRule.Stamp(ColorSetTicksKey));
        }

        static void ApplyColorSet(string id, long ticks)
        {
            if (id == ColorSetPreference.Load())
            {
                RoamingRule.WriteTicks(ColorSetTicksKey, ticks);
                return;
            }

            s_applying = true;
            try
            {
                // Worn at once when the set is in this build's catalog and pickable here; otherwise only saved, and
                // ThemeManager checks it again on the next launch (an unlock may still be on its way).
                var theme = ThemeManager.Instance;
                var set = theme ? ThemeManager.PickedColorSet(ThemeManager.Data ? ThemeManager.Data.Catalog : null, id) : null;
                if (!set || !theme.ApplyColorSet(set, id))
                    ColorSetPreference.Save(id);
            }
            finally { s_applying = false; }
            RoamingRule.WriteTicks(ColorSetTicksKey, ticks);
            CSDebug.LogVerbose(CSLogChannel.CloudData, $"[RoamingPreferences] Colour set '{id}' taken from the account.");
        }

        static void PushColorSet(string id, long ticks)
        {
            var cloud = s_repo.Data;
            cloud.ColorSetId = id ?? string.Empty;
            cloud.ColorSetModifiedUtcTicks = ticks;
            s_repo.MarkDirty();
        }
    }
}
