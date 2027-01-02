using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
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
        /// Re-derive every DEFAULT AI seat (one not placed by hand) from the humans' domains, in seat order: each takes
        /// the balanced domain (<see cref="ServerPlayerVesselInitializerWithAI.GetBalancedDomain"/>) against the humans
        /// on the match's active domains and the default seats before it. Seats placed by hand are never moved, and only
        /// settle a TIE between domains the balance finds equal: building a roster by hand never makes a default seat
        /// jump (<paramref name="keep"/>: a seat whose domain is still as good as any stays), and when a human moves, a
        /// default seat takes the tied domain with the fewest AI placed by hand. Returns whether any seat moved.
        ///
        /// <para>Why (Yash, 2026-12-12, Slingshot): the default seats used to be placed ONCE, against wherever the
        /// humans stood at that moment, and then kept - also across launches, through the remembered roster. A pilot
        /// whose own domain landed afterwards (their remembered pick, their squad's, a tile tap) could end up sharing it
        /// with a bot nobody had chosen: "me and an AI on Gold, one on Jade". A default seat now always answers the
        /// humans as they stand, so what the card opens with is the default for THIS party, and what the host or a pilot
        /// sets by hand is what plays.</para>
        ///
        /// <para>Why the tie (Bidipta, 2026-12-30, Slingshot): "I chose 3 domains for 3 players, it chose 2 players in
        /// Jade and 1 in Gold". A default AI on Ruby, one put on Jade by hand, then the pilot took Gold: Jade and Ruby
        /// held no human and tied, the hand-placed AI was not looked at, and the default AI left Ruby for Jade.</para>
        /// </summary>
        /// <param name="aiDomains">The AI seats, entry i is bot i; default seats are rewritten in place.</param>
        /// <param name="placedByHand">Parallel to <paramref name="aiDomains"/>; a missing entry is a default seat.</param>
        /// <param name="humanDomains">Every human's domain (any order). Domains outside the active set are not counted.</param>
        /// <param name="domainCount">The match's domain count: the active set is its prefix of the playable domains.</param>
        /// <param name="keep">Parallel to <paramref name="aiDomains"/>: the domain each default seat stays on while no
        /// other is better. The seats themselves when no human moved, the remembered ones when a card re-opens, null when
        /// a human moved.</param>
        public static bool ResolveDefaultSeats(IList<Domains> aiDomains, IReadOnlyList<bool> placedByHand,
                                               IEnumerable<Domains> humanDomains, int domainCount,
                                               IReadOnlyList<Domains> keep = null)
        {
            if (aiDomains == null || aiDomains.Count == 0) return false;

            var active = ServerPlayerVesselInitializerWithAI.BuildActiveDomains(System.Math.Max(1, domainCount));
            if (active == null || active.Count == 0) return false;

            var humanCounts = new Dictionary<Domains, int>();
            foreach (var d in active) humanCounts[d] = 0;
            if (humanDomains != null)
                foreach (var d in humanDomains)
                    if (humanCounts.ContainsKey(d)) humanCounts[d]++;
            var totalCounts = new Dictionary<Domains, int>(humanCounts);

            var handCounts = new Dictionary<Domains, int>();
            for (int i = 0; i < aiDomains.Count; i++)
                if (IsByHand(placedByHand, i))
                    handCounts[aiDomains[i]] = handCounts.TryGetValue(aiDomains[i], out var n) ? n + 1 : 1;

            bool changed = false;
            for (int i = 0; i < aiDomains.Count; i++)
            {
                if (IsByHand(placedByHand, i)) continue;

                var domain = ServerPlayerVesselInitializerWithAI.GetBalancedDomain(totalCounts, humanCounts);
                domain = SettleTie(domain, active, totalCounts, humanCounts, handCounts,
                                   keep != null && i < keep.Count ? keep[i] : Domains.Blue);
                totalCounts[domain] = totalCounts.TryGetValue(domain, out var t) ? t + 1 : 1;
                if (aiDomains[i] == domain) continue;
                aiDomains[i] = domain;
                changed = true;
            }
            return changed;
        }

        static bool IsByHand(IReadOnlyList<bool> placedByHand, int ordinal) =>
            placedByHand != null && ordinal < placedByHand.Count && placedByHand[ordinal];

        /// <summary>
        /// Among the domains the balance finds equal to <paramref name="balanced"/>: <paramref name="keep"/> when it is
        /// one of them (Blue keeps nothing), else the one with the fewest AI placed by hand, else the first.
        /// </summary>
        static Domains SettleTie(Domains balanced, List<Domains> active, Dictionary<Domains, int> totalCounts,
                                 Dictionary<Domains, int> humanCounts, Dictionary<Domains, int> handCounts, Domains keep)
        {
            var best = balanced;
            int fewest = handCounts.TryGetValue(best, out var h) ? h : 0;
            foreach (var d in active)
            {
                if (totalCounts[d] != totalCounts[balanced] || humanCounts[d] != humanCounts[balanced]) continue;
                if (d == keep) return d;
                int hand = handCounts.TryGetValue(d, out var n) ? n : 0;
                if (hand >= fewest) continue;
                best = d;
                fewest = hand;
            }
            return best;
        }

        /// <summary>
        /// Flag as placed by hand every default seat that <see cref="ResolveDefaultSeats"/> would move although no human
        /// moved: the HOST just changed the roster (added, moved or removed an AI), and a seat that hops teams because of
        /// that makes a roster impossible to build. The seats this leaves alone keep following the humans.
        /// </summary>
        public static void KeepSeatsWhereTheHostSeesThem(IReadOnlyList<Domains> aiDomains, IList<bool> placedByHand,
                                                         IEnumerable<Domains> humanDomains, int domainCount)
        {
            if (aiDomains == null || placedByHand == null || placedByHand.Count != aiDomains.Count) return;
            var humans = new List<Domains>(humanDomains ?? System.Array.Empty<Domains>());
            // Never more teams than pilots: a kick is about to drop the third team, and the AI still on it would hop.
            domainCount = System.Math.Min(domainCount, System.Math.Max(1, humans.Count + aiDomains.Count));

            // One flag changes what the seats after it resolve to, so start again after each.
            for (bool flagged = true; flagged;)
            {
                flagged = false;
                var resolved = new List<Domains>(aiDomains);
                ResolveDefaultSeats(resolved, new List<bool>(placedByHand), humans, domainCount, keep: aiDomains);
                for (int i = 0; i < resolved.Count && !flagged; i++)
                {
                    if (placedByHand[i] || resolved[i] == aiDomains[i]) continue;
                    placedByHand[i] = true;
                    flagged = true;
                }
            }
        }

        /// <summary>
        /// True when the roster stands exactly where default seats would for these humans. Such a roster names no seat the
        /// host put anywhere in particular, so a remembered one comes back as default seats and follows the pilot. An AI
        /// put beside the pilot on purpose, or two on one team against them, does not match and stays where it was put.
        /// </summary>
        public static bool IsDefaultRoster(IReadOnlyList<Domains> aiDomains, IEnumerable<Domains> humanDomains, int domainCount)
        {
            if (aiDomains == null || aiDomains.Count == 0) return false;
            var resolved = new List<Domains>(aiDomains);
            return !ResolveDefaultSeats(resolved, null, humanDomains, domainCount);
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
