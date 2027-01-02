using System;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// The one rule every device store that roams through Cloud Save follows (favourites, colour pick, voyages,
    /// paintings): each side carries a UTC stamp of its last change, and the newer side wins. A device whose stamp is
    /// 0 (an install from before roaming, a fresh PC build) has never sent anything, so its first meeting with a cloud
    /// copy is decided by the store: union, keep its own, or take the cloud's.
    /// </summary>
    public static class RoamingRule
    {
        /// <summary>Which way one store moves.</summary>
        public enum Direction { None = 0, TakeCloud = 1, PushLocal = 2, FirstMeeting = 3 }

        /// <summary>
        /// <paramref name="localHasValue"/> is whether this device holds anything for the store: an unstamped empty
        /// device has nothing to send and simply takes the cloud's copy.
        /// </summary>
        public static Direction Decide(long cloudTicks, long localTicks, bool localHasValue)
        {
            if (cloudTicks > localTicks) return localTicks == 0 && localHasValue ? Direction.FirstMeeting : Direction.TakeCloud;
            if (localTicks > cloudTicks) return Direction.PushLocal;
            // Equal. Both 0 with a value here: a device from before roaming meets an empty cloud - send it.
            return cloudTicks == 0 && localHasValue ? Direction.PushLocal : Direction.None;
        }

        /// <summary>
        /// True while this device has never settled a store with an account and the cloud has not said what the account
        /// holds (offline, not signed in, or a failed load). A change made now is kept on the device WITHOUT a stamp: a
        /// stamp would read as newer than the account's copy at sign-in and replace it, though the two never met. The
        /// store attaches again with an answer (the sign-in, or the next launch) and <see cref="Decide"/> settles it.
        /// </summary>
        public static bool AwaitsFirstMeeting(long localTicks, bool cloudAnswered) => localTicks == 0 && !cloudAnswered;

        public static long Now() => DateTime.UtcNow.Ticks;

        /// <summary>This device's stamp for a store (PlayerPrefs, as a string: a long does not fit an int pref).</summary>
        public static long ReadTicks(string key) =>
            long.TryParse(PlayerPrefs.GetString(key, string.Empty), out long ticks) ? ticks : 0L;

        public static void WriteTicks(string key, long ticks)
        {
            PlayerPrefs.SetString(key, ticks.ToString());
            PlayerPrefs.Save();
        }

        /// <summary>Stamps a local change now and returns the stamp.</summary>
        public static long Stamp(string key)
        {
            long ticks = Now();
            WriteTicks(key, ticks);
            return ticks;
        }
    }
}
