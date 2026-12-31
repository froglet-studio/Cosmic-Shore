using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The questions <see cref="FaunaPrismScan"/> asks the creature it scans for. The answers stay the creature's own
    /// (the ONE diet rule, <c>Fauna.IsPreyForMe</c>): the scan never copies a rule, it only decides which prisms are
    /// worth asking about. Every answer must be free of side effects on the prisms, because the scan skips questions
    /// whose answer cannot matter. Implement as a struct, so the calls are direct.
    /// </summary>
    public interface IFaunaPrismScanRules
    {
        /// <summary>True when this creature, a herbivore, may eat <paramref name="prism"/> standing at
        /// <paramref name="position"/>.</summary>
        bool IsEdible(Prism prism, Vector3 position);

        /// <summary>True when <paramref name="body"/> is part of another creature this predator hunts.</summary>
        bool IsHuntedBody(HealthPrism body);

        /// <summary>True when <paramref name="body"/> belongs to a lifeform of this creature's own domain.</summary>
        bool IsOwnDomain(HealthPrism body);
    }

    /// <summary>
    /// One creature's pass over the prisms it senses: which one it would eat (the nearest edible, painted prisms ranking
    /// closer) and how hard the rest push it away. Pulled out of <c>LightFauna.UpdateBehavior</c> so a test can hold it
    /// to the loop it replaced (<c>FaunaPrismScanTests</c>).
    /// <para>The result is the same as asking every question of every prism in range. The saving is the questions that
    /// cannot change it: a plain prism means nothing to a creature that does not graze, and a health prism that is
    /// neither nearer than the best meal so far nor inside the separation radius can be neither meal nor push, so its
    /// edibility is not asked.</para>
    /// </summary>
    public static class FaunaPrismScan
    {
        public struct Result
        {
            /// <summary>The nearest edible prism, or null.</summary>
            public Prism Meal;

            /// <summary>The separation handed in, plus every push from the prisms.</summary>
            public Vector3 Separation;

            /// <summary>Health prisms sensed (plain prisms were never counted as neighbours).</summary>
            public int Neighbors;
        }

        /// <param name="prisms">The snapshot in range (<see cref="PrismSpatialIndex.QuerySphere"/>); its order decides
        /// ties, so it is walked in order.</param>
        /// <param name="separation">The push gathered so far (vessels), which the prisms' pushes add to.</param>
        /// <param name="dropFriendly">Frenzy: own-domain bodies stop pushing.</param>
        public static Result Run<TRules>(List<Prism> prisms, int count, Vector3 self, FaunaDiet diet,
            float separationRadiusSqr, bool dropFriendly, Vector3 separation, TRules rules)
            where TRules : struct, IFaunaPrismScanRules
        {
            bool grazes = diet == FaunaDiet.Herbivore;
            bool hunts = diet == FaunaDiet.Predator;
            var result = new Result { Separation = separation };
            float bestRank = float.PositiveInfinity;

            for (int i = 0; i < count; i++)
            {
                var prism = prisms[i];
                var body = prism as HealthPrism;

                // Before the transform read, which is most of what a visit costs.
                if (body is null && !grazes) continue;
                if (!prism || prism.destroyed) continue;

                // The transform, not the spatial index's copy: the two differ for about 9% of the prisms sensed in the
                // menu cell (up to 34 m, measured 2026-11-26), which would move the meal and the push.
                Vector3 position = prism.transform.position;
                Vector3 diff = self - position;
                float sqr = diff.sqrMagnitude;
                if (sqr <= 0f) continue;

                if (body is null)
                {
                    // Plain (trail) prisms are only ever food, never a push.
                    float plainRank = PaintedPrey.Rank(prism, sqr);
                    if (plainRank < bestRank && rules.IsEdible(prism, position))
                    {
                        bestRank = plainRank;
                        result.Meal = prism;
                    }
                    continue;
                }

                result.Neighbors++;

                // Prey bodies never repel a hunting predator - a shark doesn't avoid its dinner. The kill itself is
                // mouth-driven (LightFauna.TryDevourPreyAtMouth). Anything else falls through to the push.
                if (hunts && rules.IsHuntedBody(body)) continue;

                bool pushes = sqr < separationRadiusSqr;

                // FOOD ATTRACTS AND NEVER REPELS: an edible health prism (flora) is a meal candidate and exempt from
                // separation; a non-edible one (own canopy, the nucleus claim, a creature's body) pushes.
                if (grazes)
                {
                    float rank = PaintedPrey.Rank(prism, sqr);
                    bool nearest = rank < bestRank;
                    if (!nearest && !pushes) continue;
                    if (rules.IsEdible(prism, position))
                    {
                        if (nearest)
                        {
                            bestRank = rank;
                            result.Meal = prism;
                        }
                        continue;
                    }
                }

                if (pushes && !(dropFriendly && rules.IsOwnDomain(body)))
                    result.Separation += diff / sqr;
            }
            return result;
        }
    }
}
