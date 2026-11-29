namespace CosmicShore.Data
{
    /// <summary>What an AI wingmate does over its escort role in a voyage whose work is not the escort.</summary>
    public enum VoyageDuty
    {
        /// <summary>Its escort role decides (guard the Ark, hunt creatures, the Crystal Run's errands).</summary>
        Role = 0,
        /// <summary>Fly at a rival hull: a Bounty's unsilenced escort or runaway, a core's retake crew.</summary>
        Hunt = 1,
        /// <summary>Fly at the rival Ark while her hull is open (a Bounty).</summary>
        Breach = 2,
        /// <summary>Lay mass through the core's nucleus (Hold the Core).</summary>
        Fill = 3,
    }

    /// <summary>
    /// The voyage duties of an AI wingmate (Shombith, 2026-11-29: the vanilla six play and finish every voyage). The escort
    /// roles only knew how to guard the Ark, so in a Bounty no AI went after the crew and at a core none built. These are
    /// the rules, pure so they are tested headless; <c>VoyageRun.Duties</c> reads the fight and flies them. Every duty is
    /// flown with the hull's own kit, through its role's presses: nothing here changes a vessel.
    /// </summary>
    public static class VoyageWingmateDuties
    {
        /// <summary>
        /// A Bounty: every seat breaches while her hull is open; otherwise every seat hunts an unsilenced hull, except that
        /// the first seat stays on the Ark while creatures threaten her (when <paramref name="guardSeat"/>).
        /// </summary>
        public static VoyageDuty Bounty(int seat, bool arkOpen, int unsilencedHulls, bool threatsNearArk, bool guardSeat)
        {
            if (arkOpen) return VoyageDuty.Breach;
            if (unsilencedHulls <= 0) return VoyageDuty.Role;
            if (guardSeat && seat == 0 && threatsNearArk) return VoyageDuty.Role;
            return VoyageDuty.Hunt;
        }

        /// <summary>
        /// Hold the Core: a Cultivator fills the nucleus always (the hold runs on its volume); any other seat hunts the
        /// retake crew while it is there, guards the Ark through a wave, and otherwise fills while the core is not yours.
        /// </summary>
        public static VoyageDuty Hold(VesselRole role, bool coreYours, int rivalHulls, bool waveOn)
        {
            if (role == VesselRole.Cultivator) return VoyageDuty.Fill;
            if (rivalHulls > 0) return VoyageDuty.Hunt;
            if (waveOn) return VoyageDuty.Role;
            return coreYours ? VoyageDuty.Role : VoyageDuty.Fill;
        }

        /// <summary>Which of <paramref name="count"/> rival hulls a seat hunts: the seats spread over them.</summary>
        public static int HuntIndex(int seat, int count) => count <= 0 ? -1 : ((seat % count) + count) % count;

        /// <summary>The angle (degrees) a seat lays mass at round the nucleus at <paramref name="time"/>: one lap a
        /// <paramref name="period"/>, the seats a third of a lap apart.</summary>
        public static float FillAngle(int seat, float time, float period) =>
            (period <= 0f ? 0f : time / period * 360f + seat * 120f) % 360f;
    }
}
