using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: the one-shot opening intensity (the Vessel Changer's crossing, 2026-12-11).
    public partial class ArcadeGameConfigureModal
    {
        static int s_openingIntensity;

        /// <summary>
        /// The next card this modal opens starts on <paramref name="intensity"/> instead of its remembered rung (0 clears
        /// it). One-shot: the next open takes it. Used by the Vessel Changer's crossing (<see cref="ToyCrossingOffer"/>),
        /// which offers a hull's Time game at Intensity 1 through the ordinary launch panel rather than a second launch
        /// pipeline.
        /// </summary>
        public static void OpenNextCardAt(int intensity) => s_openingIntensity = Mathf.Max(0, intensity);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetOpeningIntensity() => s_openingIntensity = 0;

        /// <summary>Take the one-shot rung, if any, clamped to the card and to what is unlocked. The weekly challenge's
        /// pinned terms win.</summary>
        void ApplyOpeningIntensity(SO_ArcadeGame game, int maxUnlocked)
        {
            int opening = s_openingIntensity;
            s_openingIntensity = 0;
            if (opening <= 0 || _weeklyChallengeLocked || config == null) return;
            int ceiling = Mathf.Max(game.MinIntensity, Mathf.Min(game.MaxIntensity, maxUnlocked));
            config.Intensity = Mathf.Clamp(opening, game.MinIntensity, ceiling);
        }
    }
}
