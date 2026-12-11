using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Utility
{
    /// <summary>
    /// The Maelstrom game set's rules, with no asset or scene behind them so a test can hold each one: which card a set
    /// takes, how many games an intensity deals, and the random deal itself. <see cref="MaelstromDataSO"/> feeds them.
    /// </summary>
    public static class MaelstromGameSets
    {
        /// <summary>Every set, in the order the launch panel shows them.</summary>
        public static readonly MaelstromGameSet[] All =
        {
            MaelstromGameSet.All, MaelstromGameSet.Time, MaelstromGameSet.MassSpace,
            MaelstromGameSet.Charge, MaelstromGameSet.CuratedSquad,
        };

        /// <summary>
        /// True when a card of this <paramref name="category"/> belongs to <paramref name="set"/>.
        /// <paramref name="squadHull"/> says whether the card flies one of the curated squad's vessels; the squad
        /// takes only those vessels' element games (Time, Mass-Space, Charge), never a Party game.
        /// </summary>
        public static bool Takes(MaelstromGameSet set, ArcadeCategory category, bool squadHull) => set switch
        {
            MaelstromGameSet.All => true,
            MaelstromGameSet.Time => category == ArcadeCategory.Time,
            MaelstromGameSet.MassSpace => category == ArcadeCategory.MassSpace,
            MaelstromGameSet.Charge => category == ArcadeCategory.Charge,
            MaelstromGameSet.CuratedSquad => squadHull && category is ArcadeCategory.Time
                or ArcadeCategory.MassSpace or ArcadeCategory.Charge,
            _ => false,
        };

        /// <summary>
        /// How many games intensity <paramref name="intensity"/> deals out of <paramref name="available"/>:
        /// <paramref name="sizes"/>[intensity - 1], where 0 (or a missing entry) means every one of them.
        /// Never more than are available.
        /// </summary>
        public static int SizeAt(IReadOnlyList<int> sizes, int intensity, int available)
        {
            if (available <= 0) return 0;
            int i = Mathf.Clamp(intensity <= 0 ? 1 : intensity, 1, 4) - 1;
            int size = sizes != null && i < sizes.Count ? sizes[i] : 0;
            return size <= 0 ? available : Mathf.Min(size, available);
        }

        /// <summary>
        /// <paramref name="count"/> distinct entries of <paramref name="pool"/>, picked uniformly at random by
        /// <paramref name="rng"/> and returned in the pool's own order (the order a list shows them in).
        /// </summary>
        public static List<T> Deal<T>(IReadOnlyList<T> pool, int count, System.Random rng)
        {
            var picked = new List<T>();
            if (pool == null || pool.Count == 0 || count <= 0) return picked;

            var order = new int[pool.Count];
            for (int i = 0; i < order.Length; i++) order[i] = i;
            int take = Mathf.Min(count, order.Length);
            for (int i = 0; i < take; i++)
            {
                int j = i + rng.Next(order.Length - i);
                (order[i], order[j]) = (order[j], order[i]);
            }

            System.Array.Sort(order, 0, take);
            for (int i = 0; i < take; i++) picked.Add(pool[order[i]]);
            return picked;
        }

        /// <summary>How many <c>GameQueue</c> entries a dealt set can name on the wire: two 64-bit words.</summary>
        public const int MaskCapacity = 128;

        /// <summary>
        /// The queue positions in <paramref name="indices"/> as a 128-bit mask (<paramref name="lo"/> holds 0-63,
        /// <paramref name="hi"/> 64-127), which is how a host's deal reaches every guest. Returns false when a position
        /// does not fit (it is left out), so the caller can say so loudly.
        /// </summary>
        public static bool ToMask(IEnumerable<int> indices, out ulong lo, out ulong hi)
        {
            lo = 0UL;
            hi = 0UL;
            bool fits = true;
            if (indices == null) return true;
            foreach (int i in indices)
            {
                if (i < 0 || i >= MaskCapacity) { fits = false; continue; }
                if (i < 64) lo |= 1UL << i;
                else hi |= 1UL << (i - 64);
            }
            return fits;
        }

        /// <summary>The queue positions a mask names, ascending (queue order).</summary>
        public static List<int> FromMask(ulong lo, ulong hi)
        {
            var result = new List<int>();
            for (int i = 0; i < 64; i++) if ((lo & (1UL << i)) != 0) result.Add(i);
            for (int i = 0; i < 64; i++) if ((hi & (1UL << i)) != 0) result.Add(64 + i);
            return result;
        }
    }
}
