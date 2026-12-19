using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The clock a shapeshifter's replicated decisions are stamped with (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S4): the
    /// session's server time while one is live (the same number on every peer, give or take the link), the local
    /// unscaled time otherwise. A puppet reads how long ago a decision was taken as <c>Now - stamp</c>.
    /// </summary>
    public static class ShapeshifterNetClock
    {
        public static float Now
        {
            get
            {
                var nm = NetworkManager.Singleton;
                return nm && nm.IsListening ? (float)nm.ServerTime.Time : Time.unscaledTime;
            }
        }

        /// <summary>Seconds since server time <paramref name="stamp"/>, never negative.</summary>
        public static float Since(float stamp) => Mathf.Max(0f, Now - stamp);
    }
}
