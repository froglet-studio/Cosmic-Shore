using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The terms of one arcade launch at one stage of its way from the configure panel to the end screen: the
    /// intensity, the seat and domain counts, and every pilot's domain, hull and (for an AI) level.
    ///
    /// <para>Why (Yash, 2026-12-13): "Whatever is there in the config panel should come in the game. I should not see
    /// after the game ends that I chose one gold, one jade, one ruby, and here it shows I had a teammate of gold and
    /// one ruby. I chose no intensity, it defaulted to 4, I saw it in the UI, but when I'm playing it's intensity 1."
    /// A launch has four stages and each can be written as one of these, so they can be compared field by field:
    /// SHOWN (what the panel draws, <c>ArcadeGameConfigureModal.ShownTerms</c>), LAUNCHED (what Start leaves in
    /// <see cref="GameDataSO"/>, <see cref="Launched"/>), SEATED (what the match's spawn seats from that,
    /// <see cref="Seated"/>) and REPORTED (the domain each pilot's scoreboard row carries).</para>
    ///
    /// <para>The field names are shared with the Unity mode smoke runner's per-run JSON record
    /// (<c>ModeSmokeDriver</c>: shown / launched / seated / reported), so the two can be unified.</para>
    /// </summary>
    [Serializable]
    public sealed class ArcadeLaunchTerms
    {
        public int intensity;
        public int seatCount;
        public int domainCount;
        public List<Human> humans = new();
        public List<Ai> ai = new();

        [Serializable]
        public struct Human
        {
            public ulong clientId;
            public Domains domain;
            /// <summary>The hull this pilot flies; Random when the stage does not decide it.</summary>
            public VesselClassType hull;
        }

        [Serializable]
        public struct Ai
        {
            public int ordinal;
            public Domains domain;
            /// <summary>The level this AI flies; 0 when the stage names none (a card that offers no difficulty).</summary>
            public AIDifficulty level;
            /// <summary>The hull this AI flies; Random when the stage does not decide it (the spawn draws one).</summary>
            public VesselClassType hull;
        }

        /// <summary>
        /// LAUNCHED: what the launch left in <paramref name="gameData"/> (<c>SyncAllGameDataForLaunch</c>), read the
        /// way the match's spawn reads it - entry i of each requested list is bot i, a human is held on their launch
        /// domain and flies the hull on their own Player.
        /// </summary>
        public static ArcadeLaunchTerms Launched(GameDataSO gameData, IEnumerable<Player> humans)
        {
            var terms = new ArcadeLaunchTerms
            {
                intensity = gameData.SelectedIntensity ? gameData.SelectedIntensity.Value : 0,
                seatCount = gameData.SelectedPlayerCount ? gameData.SelectedPlayerCount.Value : 0,
                domainCount = gameData.RequestedDomainCount,
            };

            foreach (var h in humans)
            {
                if (!h || h.NetIsAI.Value) continue;
                // A human the launch does not hold flies wherever they stand (Blue is never held).
                if (!gameData.LaunchDomains.TryGet(h.OwnerClientId, out var held)) held = h.NetDomain.Value;
                terms.humans.Add(new Human { clientId = h.OwnerClientId, domain = held, hull = h.NetDefaultVesselType.Value });
            }

            for (int i = 0; i < gameData.RequestedAIBackfillCount; i++)
                terms.ai.Add(new Ai
                {
                    ordinal = i,
                    domain = i < gameData.RequestedAIDomains.Count ? gameData.RequestedAIDomains[i] : Domains.Blue,
                    level = gameData.RequestedAIDifficultyAt(i),
                    hull = i < gameData.RequestedAIVessels.Count ? gameData.RequestedAIVessels[i] : VesselClassType.Random,
                });
            return terms;
        }

        /// <summary>
        /// SEATED: what the match's spawn seats from the launch data, decided by the spawn's own statics in the
        /// spawn's order (<see cref="ServerPlayerVesselInitializerWithAI"/>: the humans, then each AI's domain, hull
        /// and level, then each human once more as their own vessel spawns). It WRITES what the spawn writes - each
        /// human's <see cref="Player.NetDomain"/> and <see cref="GameDataSO.RequestedDomainCount"/> - and spawns
        /// nothing.
        /// </summary>
        /// <param name="isBuilt">Whether a hull has a prefab (the scene's <c>VesselPrefabContainer</c>).</param>
        /// <param name="draw">The card's draw for an AI hull nobody decided; random in a match.</param>
        /// <param name="dealt">A Maelstrom's dealt AI seats (<c>MaelstromDataSO.MaelstromAISeats</c>): seat i replays
        /// its dealt domain, as the spawn does in a tournament round. Null outside a Maelstrom.</param>
        public static ArcadeLaunchTerms Seated(GameDataSO gameData, List<Player> humans,
                                               Func<VesselClassType, bool> isBuilt,
                                               Func<ICollection<VesselClassType>, VesselClassType> draw,
                                               IReadOnlyList<MaelstromAISeat> dealt = null)
        {
            ServerPlayerVesselInitializerWithAI.SeatHumansForMatch(humans, gameData, out var totalCounts, out var humanCounts);

            var hullsInUse = new HashSet<VesselClassType>();
            var humanDomains = new HashSet<Domains>();
            ServerPlayerVesselInitializerWithAI.PrepareAISeating(gameData, humans, humanCounts, hullsInUse, humanDomains);

            var terms = new ArcadeLaunchTerms();
            for (int i = 0; i < gameData.RequestedAIBackfillCount; i++)
            {
                var domain = dealt != null && i < dealt.Count
                    ? ServerPlayerVesselInitializerWithAI.DealtDomain(dealt[i], totalCounts)
                    : ServerPlayerVesselInitializerWithAI.PlacedOrBalancedDomain(
                        i, gameData.RequestedAIDomains, totalCounts, humanCounts);
                var hull = ServerPlayerVesselInitializerWithAI.SeatAIHull(
                    gameData, i, VesselClassType.Random, domain, humanDomains, hullsInUse, isBuilt, draw);
                terms.ai.Add(new Ai { ordinal = i, domain = domain, level = gameData.RequestedAIDifficultyAt(i), hull = hull });
            }

            // Then each human's own spawn: the persistent Player is re-initialized for the scene (the owner's hull is
            // re-read from the shared selection there), seated where they launched once more
            // (OnPlayerReadyToSpawnAsync), and flies the hull the mode allows.
            foreach (var h in humans)
                if (h && !h.NetIsAI.Value) h.PrepareForNewScene();
            ServerPlayerVesselInitializerWithAI.SeatHumansWhereLaunched(humans, gameData.LaunchDomains);
            foreach (var h in humans)
            {
                if (!h || h.NetIsAI.Value) continue;
                terms.humans.Add(new Human
                {
                    clientId = h.OwnerClientId,
                    domain = h.NetDomain.Value,
                    hull = gameData.ClampVesselToGame(h.NetDefaultVesselType.Value),
                });
            }

            terms.intensity = gameData.SelectedIntensity ? gameData.SelectedIntensity.Value : 0;
            terms.seatCount = terms.humans.Count + terms.ai.Count;
            terms.domainCount = gameData.RequestedDomainCount;
            return terms;
        }

        /// <summary>
        /// The first field where <paramref name="actual"/> departs from <paramref name="expected"/>, as
        /// <c>field: expected -> actual</c>, or null when they agree. A hull of Random on either side is a stage that
        /// does not decide that hull (the launch leaves an unpicked AI's to the spawn) and matches anything; so does
        /// a level of 0 in <paramref name="expected"/> (a pedestal that names none).
        /// </summary>
        public static string FirstDifference(ArcadeLaunchTerms expected, ArcadeLaunchTerms actual)
        {
            if (expected == null || actual == null) return expected == actual ? null : "terms: one stage is missing";
            if (expected.intensity != actual.intensity) return $"intensity: {expected.intensity} -> {actual.intensity}";
            if (expected.seatCount != actual.seatCount) return $"seatCount: {expected.seatCount} -> {actual.seatCount}";
            if (expected.domainCount != actual.domainCount) return $"domainCount: {expected.domainCount} -> {actual.domainCount}";

            if (expected.humans.Count != actual.humans.Count)
                return $"humans.Count: {expected.humans.Count} -> {actual.humans.Count}";
            for (int i = 0; i < expected.humans.Count; i++)
            {
                var e = expected.humans[i];
                var a = actual.humans[i];
                if (e.clientId != a.clientId) return $"humans[{i}].clientId: {e.clientId} -> {a.clientId}";
                if (e.domain != a.domain) return $"humans[{i}].domain: {e.domain} -> {a.domain}";
                if (AIHullSeating.IsConcrete(e.hull) && AIHullSeating.IsConcrete(a.hull) && e.hull != a.hull) return $"humans[{i}].hull: {e.hull} -> {a.hull}";
            }

            if (expected.ai.Count != actual.ai.Count) return $"ai.Count: {expected.ai.Count} -> {actual.ai.Count}";
            for (int i = 0; i < expected.ai.Count; i++)
            {
                var e = expected.ai[i];
                var a = actual.ai[i];
                if (e.ordinal != a.ordinal) return $"ai[{i}].ordinal: {e.ordinal} -> {a.ordinal}";
                if (e.domain != a.domain) return $"ai[{i}].domain: {e.domain} -> {a.domain}";
                if (e.level != 0 && e.level != a.level) return $"ai[{i}].level: {e.level} -> {a.level}";
                if (AIHullSeating.IsConcrete(e.hull) && AIHullSeating.IsConcrete(a.hull) && e.hull != a.hull) return $"ai[{i}].hull: {e.hull} -> {a.hull}";
            }
            return null;
        }

        public override string ToString()
        {
            var sb = new System.Text.StringBuilder();
            sb.Append("I").Append(intensity).Append(' ').Append(seatCount).Append(" seats ").Append(domainCount).Append(" domains |");
            foreach (var h in humans) sb.Append(" H").Append(h.clientId).Append(':').Append(h.domain).Append('/').Append(h.hull);
            sb.Append(" |");
            foreach (var a in ai) sb.Append(" AI").Append(a.ordinal).Append(':').Append(a.domain).Append('/').Append(a.level).Append('/').Append(a.hull);
            return sb.ToString();
        }
    }
}
