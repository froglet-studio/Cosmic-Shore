using System.Collections.Generic;

namespace CosmicShore.Data
{
    /// <summary>
    /// The Vessel Changer's crossing (Loop Atlas proposal toy.changers, hole toybox 0: "a toy's exit is a crossing ...
    /// offers it when the player has done the toy's verb a few times"; "Each toy ends by offering its scored cousin: the
    /// Vessel Changer offers the hull's Time game"). A hull picked in the Vessel Changer and flown for a while in freestyle
    /// is offered its Time arcade game at Intensity 1 when the flight ends - once per hull per sitting (the app's run).
    ///
    /// <para>Pure and static so the rule is tested without a scene (ToyCrossingRulesTests). The ledger is in memory only,
    /// on purpose: "once per session" is the app's run, so a restart may offer again. The scene half is
    /// <c>CosmicShore.UI.ToyCrossingOffer</c>; the words and the hull-to-game table are
    /// <c>Assets/Resources/ToyCrossingConfig.asset</c>.</para>
    /// </summary>
    public static class ToyCrossingRules
    {
        static readonly HashSet<VesselClassType> s_picked = new();
        static readonly HashSet<VesselClassType> s_offered = new();
        static readonly Dictionary<VesselClassType, float> s_flown = new();

        /// <summary>The Vessel Changer swapped the player into <paramref name="hull"/>: its flight now counts.</summary>
        public static void NotePicked(VesselClassType hull) => s_picked.Add(hull);

        /// <summary>True once the player has picked <paramref name="hull"/> in the Vessel Changer this sitting.</summary>
        public static bool WasPicked(VesselClassType hull) => s_picked.Contains(hull);

        /// <summary>Add <paramref name="seconds"/> of freestyle flight in <paramref name="hull"/>. Only a hull picked in
        /// the Vessel Changer counts (the toy's verb); negative time is ignored.</summary>
        public static void AddFlight(VesselClassType hull, float seconds)
        {
            if (seconds <= 0f || !s_picked.Contains(hull)) return;
            s_flown.TryGetValue(hull, out var flown);
            s_flown[hull] = flown + seconds;
        }

        /// <summary>Seconds flown in <paramref name="hull"/> since it was first picked this sitting.</summary>
        public static float SecondsFlown(VesselClassType hull) => s_flown.TryGetValue(hull, out var s) ? s : 0f;

        /// <summary>True when <paramref name="hull"/>'s offer was already shown this sitting.</summary>
        public static bool WasOffered(VesselClassType hull) => s_offered.Contains(hull);

        /// <summary>The offer for <paramref name="hull"/> was shown: it is not shown again this sitting, taken or not.</summary>
        public static void MarkOffered(VesselClassType hull) => s_offered.Add(hull);

        /// <summary>
        /// Whether the flight that just ended earns <paramref name="hull"/> its offer: picked in the Vessel Changer, flown
        /// at least <paramref name="thresholdSeconds"/>, not yet offered, the hull has a Time game to offer, and nothing
        /// in the menu is in the way (<paramref name="blocked"/>: a party guest, a guided path, a window open, a launch).
        /// </summary>
        public static bool ShouldOffer(VesselClassType hull, float thresholdSeconds, bool hasTimeGame, bool blocked) =>
            !blocked && hasTimeGame && s_picked.Contains(hull) && !s_offered.Contains(hull)
            && SecondsFlown(hull) >= thresholdSeconds;

        /// <summary>Forget the sitting (tests, and a domain reload).</summary>
        public static void Reset()
        {
            s_picked.Clear();
            s_offered.Clear();
            s_flown.Clear();
        }

        [UnityEngine.RuntimeInitializeOnLoadMethod(UnityEngine.RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => Reset();
    }
}
