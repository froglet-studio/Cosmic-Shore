using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// Which player this device's saved data belongs to: the local Cloud Save snapshots
    /// (<see cref="LocalCloudDataCache"/>) and the device stores that roam (voyages, painting counters). With more than
    /// one way to sign in (the TEMPORARY username sign-in, 2026-11-29), a device can sign in as a DIFFERENT player than
    /// the one whose data it holds; that data must not fall in as the new player's progress (a missing cloud key falls
    /// back to the snapshot, and a device store meeting an empty cloud pushes its own copy).
    /// <see cref="UGSDataService"/> asks <see cref="IsForeign"/> before each online load.
    /// </summary>
    public static class DeviceDataOwner
    {
        const string Key = "CosmicShore.DeviceData.PlayerId";

        /// <summary>The data belongs to someone else. An install from before this was recorded (no owner yet) is
        /// treated as the signed-in player's own, as it always was.</summary>
        public static bool IsForeign(string owner, string playerId) =>
            !string.IsNullOrEmpty(owner) && !string.IsNullOrEmpty(playerId) && owner != playerId;

        public static string Read() => PlayerPrefs.GetString(Key, string.Empty);

        public static void Write(string playerId)
        {
            if (string.IsNullOrEmpty(playerId) || Read() == playerId) return;
            PlayerPrefs.SetString(Key, playerId);
            PlayerPrefs.Save();
        }
    }
}
