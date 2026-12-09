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
        /// <summary>Fly at a rival Ark's heart, in her or loose (a Heist).</summary>
        Steal = 4,
        /// <summary>Fly the stolen heart to the squad's Ark (a Heist's carrier).</summary>
        Carry = 5,
        /// <summary>Fly across the Leviathan's nose, so it chases the trail and not the Ark.</summary>
        Lure = 6,
    }

    /// <summary>
    /// Which of its hull's arcade AIs a voyage beginner AI flies with (<c>VoyageBeginnerRole</c>; Shombith, 2026-11-29:
    /// "the same mind of the AI should be used here in voyages as well"). The hull already knows its kit from its own
    /// arcade games; the voyage only picks which of those minds fits the work.
    /// </summary>
    public enum VoyageMind
    {
        /// <summary>The hull's own AIPilot ability cycle: the AI its Time and Charge games fly.</summary>
        Arcade = 0,
        /// <summary>The hull's learned Mass-Space AI (<c>AIMassSpacePlanSO</c>): the AI its Mass and Space games fly.</summary>
        MassSpace = 1,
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

        /// <summary>
        /// A Heist: the carrier flies the heart home. The heart is the pilot's to take out of her well (Shombith,
        /// 2026-11-29: the AI took it the moment her crew showed and the heist was over before it began), so while it is
        /// in her every AI seat hunts her crew. Once it is loose (a carrier was silenced) the first two seats go for it and
        /// the rest hunt; while a seat carries it every other seat hunts the crew that chases it.
        /// </summary>
        public static VoyageDuty Heist(int seat, bool carrier, bool heartLoose, int rivalHulls)
        {
            if (carrier) return VoyageDuty.Carry;
            if (heartLoose && seat < 2) return VoyageDuty.Steal;
            if (rivalHulls > 0) return VoyageDuty.Hunt;
            return heartLoose ? VoyageDuty.Steal : VoyageDuty.Role;
        }

        /// <summary>Who may take a Heist's heart: anyone when it is loose, only a pilot (a human seat) out of her well.</summary>
        public static bool MayTakeHeart(bool heartLoose, bool human) => heartLoose || human;

        /// <summary>The Leviathan: every seat lures it off the Ark on the way, and hunts it once it is cornered (the first
        /// seat stays on the Ark while creatures threaten her, when <paramref name="guardSeat"/>).</summary>
        public static VoyageDuty Leviathan(int seat, bool cornered, bool threatsNearArk, bool guardSeat)
        {
            if (guardSeat && seat == 0 && threatsNearArk) return VoyageDuty.Role;
            return cornered ? VoyageDuty.Hunt : VoyageDuty.Lure;
        }

        /// <summary>Where a luring seat flies (as a fraction of the way from the Leviathan to the Ark, and a sideways
        /// offset in units): the seats weave across its nose, a third of a lap apart.</summary>
        public static float LureSide(int seat, float time, float period, float width) =>
            width * (float)System.Math.Sin(((period <= 0f ? 0f : time / period) + seat / 3f) * 2.0 * System.Math.PI);

        /// <summary>Which of <paramref name="count"/> rival hulls a seat hunts: the seats spread over them.</summary>
        public static int HuntIndex(int seat, int count) => count <= 0 ? -1 : ((seat % count) + count) % count;

        /// <summary>The angle (degrees) a seat lays mass at round the nucleus at <paramref name="time"/>: one lap a
        /// <paramref name="period"/>, the seats a third of a lap apart.</summary>
        public static float FillAngle(int seat, float time, float period) =>
            (period <= 0f ? 0f : time / period * 360f + seat * 120f) % 360f;

        /// <summary>
        /// The mind a beginner AI seat flies with: the voyage's task first, then the seat's element. Pumping (a core's
        /// <see cref="VoyageDuty.Fill"/>) lays mass, so it flies the Mass-Space mind; a hunt, a breach or a salvage run
        /// (<paramref name="salvaging"/>: its own pilot hunting crystals) flies the arcade mind; guarding the Ark follows
        /// the seat's element (Mass or Space picks the Mass-Space mind). A hull with no learned Mass-Space AI
        /// (<paramref name="hasMassSpace"/> false) always flies its arcade mind.
        /// </summary>
        public static VoyageMind Mind(Element seatElement, VoyageDuty duty, bool salvaging, bool hasMassSpace)
        {
            if (!hasMassSpace) return VoyageMind.Arcade;
            if (duty == VoyageDuty.Fill) return VoyageMind.MassSpace;
            if (duty != VoyageDuty.Role || salvaging) return VoyageMind.Arcade;
            return seatElement is Element.Mass or Element.Space ? VoyageMind.MassSpace : VoyageMind.Arcade;
        }
    }
}
