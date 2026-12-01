using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    public abstract partial class Fauna
    {
        static readonly List<Fauna> s_live = new();

        /// <summary>
        /// Every enabled fauna, kept by OnEnable/OnDisable - the set a
        /// <c>FindObjectsByType&lt;Fauna&gt;</c> + <c>isActiveAndEnabled</c> filter answers, without
        /// walking every loaded object (the same lever as <see cref="VesselStatus.Live"/>; perf hunt
        /// 2026-12-01). Copy it before doing anything that can enable or disable a fauna while you
        /// iterate. A subclass that needs OnEnable/OnDisable OVERRIDES them and calls base, or it
        /// silently drops out of this list.
        /// </summary>
        public static IReadOnlyList<Fauna> Live => s_live;

        // Drops only dead entries (no domain/scene reload on Play - see VesselStatus.ResetLive).
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetLive() => s_live.RemoveAll(f => !f);

        protected virtual void OnEnable() => s_live.Add(this);
        protected virtual void OnDisable() => s_live.Remove(this);
    }
}
