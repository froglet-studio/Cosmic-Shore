using System;
using System.Collections.Generic;

namespace CosmicShore.Core
{
    /// <summary>
    /// Persists player settings/preferences to UGS Cloud Save.
    /// Mirrors GameSetting fields so settings roam across devices.
    ///
    /// JSON example:
    /// {
    ///   "MusicEnabled": true,
    ///   "SFXEnabled": true,
    ///   "HapticsEnabled": true,
    ///   "InvertYEnabled": false,
    ///   "InvertThrottleEnabled": false,
    ///   "JoystickVisualsEnabled": true,
    ///   "MusicLevel": 0.8,
    ///   "SFXLevel": 1.0,
    ///   "HapticsLevel": 1.0,
    ///   "ModifiedUtcTicks": 638600000000000000
    /// }
    ///
    /// <c>ModifiedUtcTicks</c> is the last-writer-wins stamp GameSetting compares against its local
    /// PlayerPrefs stamp before applying this snapshot (0 = written by a build that predates the
    /// stamp, or never saved). Absent from a legacy payload, Newtonsoft leaves it 0.
    /// </summary>
    [Serializable]
    public class PlayerSettingsCloudData
    {
        public bool MusicEnabled = true;
        public bool SFXEnabled = true;
        public bool HapticsEnabled = true;
        public bool InvertYEnabled;
        public bool InvertThrottleEnabled;
        public bool JoystickVisualsEnabled = true;
        public float MusicLevel = 1.0f;
        public float SFXLevel = 1.0f;
        public float HapticsLevel = 1.0f;
        public long ModifiedUtcTicks;

        // ── Roaming preferences (RoamingPreferences). Each group has its own stamp, so a settings change on one
        // device never drags another device's favourites or colour pick with it. ──

        /// <summary>Favourite arcade games, as their pinned <c>GameModes</c> VALUES (a rename cannot orphan one).</summary>
        public List<int> FavoriteModes = new();
        /// <summary>UTC ticks of the last favourite change. 0: no device has sent favourites yet.</summary>
        public long FavoritesModifiedUtcTicks;

        /// <summary>The picked colour set's catalog id. Empty: the authored palette.</summary>
        public string ColorSetId = "";
        /// <summary>UTC ticks of the last colour-set pick. 0: no device has sent one yet.</summary>
        public long ColorSetModifiedUtcTicks;
    }
}
