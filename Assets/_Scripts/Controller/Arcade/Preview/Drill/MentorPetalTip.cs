using CosmicShore.Data;
using CosmicShore.UI;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// THE MENTOR'S PETAL TIP - the one thing a new pilot needs told the first time a hit knocks
    /// one of their own petals loose: that crystal is THEIR petal, the step their flower just took,
    /// and they can take it back, silenced or not (the Loop Atlas's sys.petals hole 0;
    /// Docs/ElementalAbilitySystem/SILENCE.md: a silenced pilot keeps collecting).
    ///
    /// <para><b>Said once per account.</b> It is remembered in the Mentor's own account memory -
    /// the seen tips of <see cref="DrillProgressStore"/>, under <see cref="TipId"/> - so it is the
    /// same "said once" record the microgame Mentor keeps, merged across devices, and the Froglet
    /// tool that resets the drill (FrogletTools > FTUE > Reset Microgame Lessons) brings it back.</para>
    ///
    /// <para><b>Fired by the event, not a timer.</b> <see cref="ElementalCrystalEjector.Eject"/>
    /// calls <see cref="NotifyEjected"/> each time it throws petals out of a hull; only the human
    /// pilot on THIS machine (<c>IPlayer.IsLocalPilot</c>) is told, and only about their own hull.
    /// A tip waiting on a Moment changes WHEN it is said, never WHICH (TRAINING_PLAN D3), so it
    /// stays curated rather than a diagnosis.</para>
    ///
    /// <para><b>Every word is authored.</b> This posts the toast SITUATION
    /// <see cref="GameToastSituation.MentorPetalTip"/> with no arguments; the line itself is the
    /// shared toast config's entry (Assets/_SO_Assets/Game Toasts/GameToastConfig_Shared.asset),
    /// tinted the colour of the crystal it is about. Nothing crosses the wire: the ejection is
    /// minted on every peer, and each peer tells only its own pilot.</para>
    /// </summary>
    public static class MentorPetalTip
    {
        /// <summary>The Mentor's seen-tip id. Renaming it says the tip again to every account.</summary>
        public const string TipId = "mentor-petal-crystal-yours";

        // Session cache so the account store (a PlayerPrefs string split) is read once, not on
        // every ejection. Cleared on domain reload and by the drill reset tool.
        static bool _settled;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => _settled = false;

        /// <summary>Forget this session's "already said" cache (the drill reset tool calls it).</summary>
        public static void ForgetSession() => _settled = false;

        /// <summary>
        /// Whether the tip should be said for this ejection. Pure, so the rule is testable without
        /// a vessel: the hull is this machine's human pilot's, at least one petal left, and the
        /// account has not been told.
        /// </summary>
        public static bool ShouldSay(bool isLocalPilot, int petals, bool alreadySeen) =>
            isLocalPilot && petals > 0 && !alreadySeen;

        /// <summary>
        /// <paramref name="petals"/> of <paramref name="victim"/>'s petals were just thrown out as
        /// crystals. Says the tip the first time that happens to this machine's pilot, ever.
        /// </summary>
        public static void NotifyEjected(IVesselStatus victim, int petals)
        {
            if (_settled || victim == null || petals <= 0) return;

            var player = victim.Player;
            if (player == null || !player.IsLocalPilot) return;

            bool seen = DrillProgressStore.SeenTipIds().Contains(TipId);
            _settled = true;
            if (!ShouldSay(true, petals, seen)) return;

            DrillProgressStore.MarkTipSeen(TipId);
            // Domains.Blue is the free-for-all an ejected petal is minted in, so the line wears
            // the same collect-me colour as the crystal it points at.
            GameToastAPI.Post(GameToastSituation.MentorPetalTip, Domains.Blue);
        }
    }
}
