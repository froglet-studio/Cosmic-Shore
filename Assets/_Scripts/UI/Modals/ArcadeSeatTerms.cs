using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;

namespace CosmicShore.UI
{
    /// <summary>
    /// What an AI seat on the configure panel SHOWS and what that seat FLIES, from one place (Yash, 2026-12-05: "if
    /// the player presses Start without touching them, the game must launch with exactly those shown values").
    ///
    /// <para>The panel draws each AI seat (its team, its level) with the Show* rules here, and the launch writes the
    /// match's AI seats with <see cref="WriteAiSeats"/>, so a pedestal can only name what the spawner will seat.
    /// The spawner reads entry i of each list for bot i (<c>ServerPlayerVesselInitializerWithAI</c>,
    /// <see cref="GameDataSO.RequestedAIDifficultyAt"/>).</para>
    /// </summary>
    public static class ArcadeSeatTerms
    {
        /// <summary>
        /// The domain AI seat <paramref name="ordinal"/> shows: its placement, which is what the launch writes, whenever
        /// it has one. <paramref name="drawn"/> (the balanced draw) only for a seat nobody placed, which happens only on
        /// a guest drawing before the host's roster lands; a guest never launches.
        /// </summary>
        public static Domains ShownAiDomain(IReadOnlyList<Domains> placed, int ordinal, Domains drawn) =>
            IsPlaced(placed, ordinal) ? placed[ordinal] : drawn;

        /// <summary>Whether AI seat <paramref name="ordinal"/> has a placement (Blue means none).</summary>
        public static bool IsPlaced(IReadOnlyList<Domains> placed, int ordinal) =>
            placed != null && ordinal >= 0 && ordinal < placed.Count && placed[ordinal] != Domains.Blue;

        /// <summary>
        /// The level AI seat <paramref name="ordinal"/>'s pedestal names: the level it flies, its own when it has one,
        /// else the card's (<see cref="ArcadeGameConfigSO.AIDifficultyAt"/>). 0 where the card offers no difficulty
        /// (the pedestal then says only "AI").
        /// <para>Always the RESOLVED level, never the raw per-seat entry: the lineup re-resolves a 0 against the level
        /// the difficulty row lights, and with an AI picked that row lights THAT AI's level, so every other AI's
        /// pedestal named the picked AI's level while it launched on the card's.</para>
        /// </summary>
        public static AIDifficulty ShownAiDifficulty(ArcadeGameConfigSO config, int ordinal, bool offered) =>
            offered && config ? config.AIDifficultyAt(ordinal) : 0;

        /// <summary>
        /// Write the AI seats the panel shows into the launch data: entry i of each list is bot i. The one writer of
        /// these fields on an arcade launch (<c>ArcadeGameConfigureModal.SyncAllGameDataForLaunch</c>).
        /// </summary>
        /// <param name="offersDifficulty">The card offers AI difficulty; otherwise every seat flies the default.</param>
        /// <param name="alliesPickHulls">The card lets teammates pick their ally AI's hulls (an arena card).</param>
        public static void WriteAiSeats(ArcadeGameConfigSO config, GameDataSO gameData, bool offersDifficulty,
                                        bool alliesPickHulls)
        {
            if (!config || !gameData) return;

            gameData.SetRequestedAIDomains(config.AIDomains);

            config.SyncAIVesselSlots();
            gameData.SetRequestedAIVessels(alliesPickHulls ? config.AIVessels : null);

            // A card that does not offer the setting launches on the default, so a value remembered on a card nobody
            // could see never reaches a match.
            gameData.RequestedAIDifficulty = offersDifficulty ? config.AIDifficulty : AIDifficultyRules.Default;
            gameData.SetRequestedAIDifficulties(offersDifficulty ? config.AIDifficulties : null);
        }

        /// <summary>
        /// The first AI seat whose shown domain differs from the launched one, or -1 when they agree (same count, same
        /// domain in every seat). The launch's tripwire: a mismatch is a roster the player never saw.
        /// </summary>
        public static int FirstMismatch(IReadOnlyList<Domains> shown, IReadOnlyList<Domains> launched)
        {
            int shownCount = shown?.Count ?? 0;
            int launchedCount = launched?.Count ?? 0;
            int n = System.Math.Min(shownCount, launchedCount);
            for (int i = 0; i < n; i++)
                if (shown[i] != launched[i]) return i;
            return shownCount == launchedCount ? -1 : n;
        }
    }
}
