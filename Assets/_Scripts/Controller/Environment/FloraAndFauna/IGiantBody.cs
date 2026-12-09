using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A GIANT: a population whose members make up ONE body - a swarm (every swarm grows a body plan), a substrate
    /// population whose species has a body plan (today only the leviathan), a worm colony. The rule is read from authored
    /// data by each anchor (<see cref="IsGiant"/>), never from a name (<c>Docs/Stoat/CHARGE_L5_PLAN.md</c> §2).
    ///
    /// <para>What it is for: something that hunts a giant as a whole needs two things the anchor alone can answer - where
    /// the body is (one sphere, so an aim never walks the members) and a BITE out of it. The Stoat's Charge-5 latch is the
    /// first caller (<c>StoatLatchExecutor</c>, <c>R_VesselActions/STOAT_LATCH.md</c>).</para>
    ///
    /// <para><b>A bite is the platform's own death, many times.</b> <see cref="Bite"/> kills the members nearest a point
    /// through each member's sealed death (<see cref="Fauna.Predated(string, Transform)"/>): the heart drops first, the
    /// body implodes into the mouth, nothing pops, mass is conserved, each death is an ordinary kill report. A data member
    /// is made real first through the anchor's own materialise path. The giant answers by its own rules (a swarm morphs,
    /// a worm splits and regrows); nothing here scripts that. On the fauna's simulating machine only.</para>
    /// </summary>
    public interface IGiantBody
    {
        /// <summary>True when this population is one body right now (a substrate species with no body plan is not).</summary>
        bool IsGiant { get; }

        /// <summary>The body's centre, world space, as of the last published tick.</summary>
        Vector3 BodyCentre { get; }

        /// <summary>The radius of the sphere that holds the body, world units.</summary>
        float BodyRadius { get; }

        /// <summary>Live members (a worm: segments).</summary>
        int LiveMembers { get; }

        /// <summary>True when a member is a whole segment with its own body (the worm): a bite is counted in segments.</summary>
        bool MembersAreSegments { get; }

        /// <summary>
        /// Kill up to <paramref name="count"/> live members, nearest <paramref name="at"/> first, each by
        /// <see cref="Fauna.Predated(string, Transform)"/> with <paramref name="mouth"/> as the suction sink. Returns how
        /// many died (a silenced killer, a spawn-immune member or a non-simulating machine kills none). One walk of the
        /// members, O(members); never call it per frame.
        /// </summary>
        int Bite(Vector3 at, int count, string killer, Transform mouth);
    }

    /// <summary>The pure half of a bite: how many members, and which ones (the nearest). No Unity object, so it is tested
    /// as it ships (<c>GiantBiteTests</c>).</summary>
    public static class GiantBite
    {
        /// <summary>The most members one <see cref="Nearest"/> can hold: the ceiling of any bite.</summary>
        public const int MaxBite = 64;

        /// <summary>
        /// Members a bite takes from a body of <paramref name="live"/>: <paramref name="share"/> of them, at least
        /// <paramref name="min"/>, at most <paramref name="max"/>, never more than are alive (8 at 12.5 % gives 1, 192
        /// gives 24, 1 gives 1, 0 gives 0).
        /// </summary>
        public static int Count(int live, float share, int min, int max)
        {
            if (live <= 0) return 0;
            max = Mathf.Clamp(max, 1, MaxBite);
            int n = Mathf.FloorToInt(live * Mathf.Clamp01(share) + 0.5f);
            n = Mathf.Clamp(n, Mathf.Clamp(min, 1, max), max);
            return Mathf.Min(n, live);
        }

        /// <summary>The N nearest of a stream of (index, squared distance) offers, kept sorted nearest first. Reused, so a
        /// bite allocates nothing.</summary>
        public sealed class Nearest
        {
            readonly int[] _index = new int[MaxBite];
            readonly float[] _sqr = new float[MaxBite];
            int _want;

            public int Count { get; private set; }
            public int this[int i] => _index[i];

            public void Reset(int want)
            {
                _want = Mathf.Clamp(want, 0, MaxBite);
                Count = 0;
            }

            public void Offer(int index, float sqrDistance)
            {
                if (_want <= 0) return;
                if (Count == _want && sqrDistance >= _sqr[Count - 1]) return;
                int at = Count < _want ? Count++ : Count - 1;
                while (at > 0 && _sqr[at - 1] > sqrDistance)
                {
                    _sqr[at] = _sqr[at - 1];
                    _index[at] = _index[at - 1];
                    at--;
                }
                _sqr[at] = sqrDistance;
                _index[at] = index;
            }
        }
    }
}
