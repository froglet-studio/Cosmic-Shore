using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The closed cages of the quasicrystal lattice, and the one local move the lattice allows
    /// (Docs/ECOSYSTEM.md 37.17). Pure lattice arithmetic: no prisms, no scene.
    ///
    /// <para><b>Cages.</b> Treat each strut as an edge. Any three to six of the lattice's six strut directions
    /// span a zonohedron whose edges are all lattice edges: the thin rhombohedron (3 directions, 12 edges), the
    /// rhombic dodecahedron (4, 24), the rhombic icosahedron (5, 40) and the rhombic triacontahedron (6, 60). A
    /// cage is complete only while a strut stands on every one of its edges. Each element watches one family
    /// (Garrett, 2026-12-12; the same rule the breathing crystal bakes, 37.16).</para>
    ///
    /// <para><b>The hop.</b> A rhombic dodecahedron holds four rhombohedra round one inside point, and that point
    /// has two possible seats, mirror images through the middle. Moving it from one seat to the other carries
    /// its four struts across without turning them. Only one of the two seats is in the ideal lattice.</para>
    /// </summary>
    public static class QuasicrystalCages
    {
        public const int ThinRhombohedron = 0;
        public const int RhombicIcosahedron = 1;
        public const int RhombicDodecahedron = 2;
        public const int RhombicTriacontahedron = 3;
        public const int FamilyCount = 4;

        /// <summary>The cage family an element's colony watches. An element with no rule of its own watches Time's.</summary>
        public static int FamilyFor(Element element) => element switch
        {
            Element.Mass => ThinRhombohedron,
            Element.Charge => RhombicIcosahedron,
            Element.Space => RhombicDodecahedron,
            _ => RhombicTriacontahedron,
        };

        /// <summary>One edge of a cage: the strut from <see cref="Offset"/> (measured from the cage's base corner) along <see cref="Axis"/>.</summary>
        public readonly struct HullEdge
        {
            public readonly QuasicrystalVertex Offset;
            public readonly int Axis;
            public HullEdge(QuasicrystalVertex offset, int axis) { Offset = offset; Axis = axis; }
        }

        /// <summary>One way a strut can sit on a cage of a family: as the hull edge at <see cref="Offset"/> of the cage turned as <see cref="Orientation"/>.</summary>
        public readonly struct Membership
        {
            public readonly int Orientation;
            public readonly QuasicrystalVertex Offset;
            public Membership(int orientation, QuasicrystalVertex offset) { Orientation = orientation; Offset = offset; }
        }

        public sealed class Family
        {
            /// <summary>Per orientation, the cage's edges.</summary>
            public HullEdge[][] Hulls;
            /// <summary>Per strut direction, every way a strut along it sits on a cage of this family.</summary>
            public Membership[][] ByAxis;
            public int EdgeCount;
            public int OrientationCount => Hulls.Length;
        }

        /// <summary>One of the two seats of a dodecahedron's inside point, and the four struts that meet there.</summary>
        public sealed class Seat
        {
            /// <summary>The seat, from the dodecahedron's base corner.</summary>
            public QuasicrystalVertex At;
            /// <summary>The directions whose strut reaches the seat from behind (its plus end is the seat), as a bit per direction.</summary>
            public int BackMask;
            /// <summary>Per the hop's four directions: the minus end of the strut along it, from the base corner.</summary>
            public readonly QuasicrystalVertex[] SpokeMinus = new QuasicrystalVertex[4];
            /// <summary>Per the hop's four directions: the strut's far end (the corner of the hull it reaches), from the base corner.</summary>
            public readonly QuasicrystalVertex[] Ends = new QuasicrystalVertex[4];
        }

        public sealed class Hop
        {
            public int Index;
            public int[] Axes;
            public int AxisMask;
            public HullEdge[] Hull;
            public readonly Seat[] Seats = new Seat[2];
        }

        static Family[] s_families;
        static Hop[] s_hops;
        static Hop[] s_hopByMask;

        public static Family Get(int family)
        {
            Build();
            return s_families[Mathf.Clamp(family, 0, FamilyCount - 1)];
        }

        /// <summary>The fifteen dodecahedra a hop can cross, one for each choice of four strut directions.</summary>
        public static IReadOnlyList<Hop> Hops
        {
            get { Build(); return s_hops; }
        }

        /// <summary>The hop across the dodecahedron on exactly these four directions (a bit per direction), or null.</summary>
        public static Hop HopForAxes(int axisMask)
        {
            Build();
            return axisMask >= 0 && axisMask < s_hopByMask.Length ? s_hopByMask[axisMask] : null;
        }

        public static QuasicrystalVertex Add(QuasicrystalVertex a, QuasicrystalVertex b) =>
            new(a.N0 + b.N0, a.N1 + b.N1, a.N2 + b.N2, a.N3 + b.N3, a.N4 + b.N4, a.N5 + b.N5);

        public static QuasicrystalVertex Subtract(QuasicrystalVertex a, QuasicrystalVertex b) =>
            new(a.N0 - b.N0, a.N1 - b.N1, a.N2 - b.N2, a.N3 - b.N3, a.N4 - b.N4, a.N5 - b.N5);

        static void Build()
        {
            if (s_families != null) return;

            var six = new[] { 0, 1, 2, 3, 4, 5 };
            var triples = Choose(six, 3);
            // Three directions span a rhombohedron: ten of the twenty are thick and ten thin, told apart by volume.
            float least = float.MaxValue, most = 0f;
            var volumes = new float[triples.Count];
            for (int i = 0; i < triples.Count; i++)
            {
                var t = triples[i];
                volumes[i] = Mathf.Abs(Vector3.Dot(QuasicrystalLatticeData.AxisUnit(t[0]),
                    Vector3.Cross(QuasicrystalLatticeData.AxisUnit(t[1]), QuasicrystalLatticeData.AxisUnit(t[2]))));
                least = Mathf.Min(least, volumes[i]);
                most = Mathf.Max(most, volumes[i]);
            }
            float thinBelow = 0.5f * (least + most);
            var thin = new List<int[]>();
            for (int i = 0; i < triples.Count; i++)
                if (volumes[i] < thinBelow) thin.Add(triples[i]);

            var fours = Choose(six, 4);
            var families = new Family[FamilyCount];
            families[ThinRhombohedron] = BuildFamily(thin);
            families[RhombicIcosahedron] = BuildFamily(Choose(six, 5));
            families[RhombicDodecahedron] = BuildFamily(fours);
            families[RhombicTriacontahedron] = BuildFamily(new List<int[]> { six });

            var hops = new Hop[fours.Count];
            var byMask = new Hop[64];
            for (int index = 0; index < fours.Count; index++)
            {
                var axes = fours[index];
                var hop = new Hop { Index = index, Axes = axes, Hull = Zonohedron(axes) };
                var skin = new HashSet<QuasicrystalVertex>();
                foreach (var e in hop.Hull)
                {
                    skin.Add(e.Offset);
                    skin.Add(e.Offset.Step(e.Axis, 1));
                }
                int seats = 0;
                for (int bits = 0; bits < 16; bits++)
                {
                    var at = QuasicrystalVertex.Zero;
                    int back = 0;
                    for (int i = 0; i < 4; i++)
                        if ((bits >> i & 1) != 0) { at = at.Step(axes[i], 1); back |= 1 << axes[i]; }
                    if (skin.Contains(at)) continue;
                    if (seats >= 2) { seats++; break; }
                    var seat = new Seat { At = at, BackMask = back };
                    for (int i = 0; i < 4; i++)
                    {
                        bool behind = (back >> axes[i] & 1) != 0;
                        seat.SpokeMinus[i] = behind ? at.Step(axes[i], -1) : at;
                        seat.Ends[i] = behind ? at.Step(axes[i], -1) : at.Step(axes[i], 1);
                    }
                    hop.Seats[seats++] = seat;
                }
                if (seats != 2)
                    Debug.LogError($"QuasicrystalCages: dodecahedron {index} has {seats} inside seats, not 2 - the lattice axes are wrong.");
                foreach (int a in axes) hop.AxisMask |= 1 << a;
                hops[index] = hop;
                byMask[hop.AxisMask] = hop;
            }

            s_hops = hops;
            s_hopByMask = byMask;
            s_families = families;
        }

        static Family BuildFamily(List<int[]> orientations)
        {
            var family = new Family { Hulls = new HullEdge[orientations.Count][] };
            var byAxis = new List<Membership>[QuasicrystalLatticeData.AxisCount];
            for (int a = 0; a < byAxis.Length; a++) byAxis[a] = new List<Membership>();
            for (int o = 0; o < orientations.Count; o++)
            {
                var hull = Zonohedron(orientations[o]);
                family.Hulls[o] = hull;
                family.EdgeCount = hull.Length;
                foreach (var e in hull) byAxis[e.Axis].Add(new Membership(o, e.Offset));
            }
            family.ByAxis = new Membership[byAxis.Length][];
            for (int a = 0; a < byAxis.Length; a++) family.ByAxis[a] = byAxis[a].ToArray();
            return family;
        }

        /// <summary>
        /// The hull edges of the zonohedron spanned by a set of strut directions, from its base corner. Each pair
        /// of directions gives two opposite rhombic faces; a face sits at the sum of the other directions that
        /// point to its side.
        /// </summary>
        static HullEdge[] Zonohedron(int[] axes)
        {
            var seen = new HashSet<QuasicrystalEdge>();
            var edges = new List<HullEdge>();
            void Put(QuasicrystalVertex offset, int axis)
            {
                if (seen.Add(new QuasicrystalEdge(offset, axis))) edges.Add(new HullEdge(offset, axis));
            }

            for (int x = 0; x < axes.Length; x++)
                for (int y = x + 1; y < axes.Length; y++)
                    for (int sign = -1; sign <= 1; sign += 2)
                    {
                        int i = axes[x], j = axes[y];
                        Vector3 normal = Vector3.Cross(QuasicrystalLatticeData.AxisUnit(i), QuasicrystalLatticeData.AxisUnit(j));
                        var corner = QuasicrystalVertex.Zero;
                        foreach (int k in axes)
                            if (k != i && k != j && sign * Vector3.Dot(QuasicrystalLatticeData.AxisUnit(k), normal) > 0f)
                                corner = corner.Step(k, 1);
                        Put(corner, i);
                        Put(corner, j);
                        Put(corner.Step(j, 1), i);
                        Put(corner.Step(i, 1), j);
                    }
            return edges.ToArray();
        }

        static List<int[]> Choose(int[] from, int n)
        {
            var into = new List<int[]>();
            Choose(from, n, 0, new int[n], 0, into);
            return into;
        }

        static void Choose(int[] from, int n, int start, int[] picked, int count, List<int[]> into)
        {
            if (count == n) { into.Add((int[])picked.Clone()); return; }
            for (int i = start; i <= from.Length - (n - count); i++)
            {
                picked[count] = from[i];
                Choose(from, n, i + 1, picked, count + 1, into);
            }
        }
    }

    /// <summary>
    /// Keeps count of the complete cages of one family as struts stand up and come down on a lattice. An edge
    /// event touches at most sixty cages; nothing here runs unless a strut arrives or leaves.
    /// </summary>
    public sealed class QuasicrystalCageBook
    {
        readonly QuasicrystalCages.Family _family;
        readonly Dictionary<(QuasicrystalVertex, int), int> _standing = new();
        readonly Dictionary<QuasicrystalEdge, int> _cagedBy = new();

        public QuasicrystalCageBook(int family)
        {
            FamilyId = family;
            _family = QuasicrystalCages.Get(family);
        }

        public int FamilyId { get; }

        /// <summary>Complete cages now.</summary>
        public int Complete { get; private set; }

        /// <summary>Edges on at least one complete cage now.</summary>
        public int CagedEdges => _cagedBy.Count;

        /// <summary>True while every edge of some cage this edge belongs to has a strut.</summary>
        public bool IsCaged(QuasicrystalEdge edge) => _cagedBy.ContainsKey(edge);

        /// <summary>
        /// A strut stood up (+1) or came down (-1) on an edge. Every edge whose cages changed because of it is
        /// appended to <paramref name="touched"/> (an edge can appear more than once).
        /// </summary>
        public void Edge(QuasicrystalEdge edge, int delta, List<QuasicrystalEdge> touched)
        {
            var ways = _family.ByAxis[edge.Axis];
            int whole = _family.EdgeCount;
            for (int w = 0; w < ways.Length; w++)
            {
                var corner = QuasicrystalCages.Subtract(edge.MinusEnd, ways[w].Offset);
                var key = (corner, ways[w].Orientation);
                _standing.TryGetValue(key, out int had);
                int has = had + delta;
                if (has > 0) _standing[key] = has;
                else _standing.Remove(key);

                bool completed = has == whole, broken = had == whole;
                if (completed == broken) continue;
                Complete += completed ? 1 : -1;
                var hull = _family.Hulls[ways[w].Orientation];
                for (int e = 0; e < hull.Length; e++)
                {
                    var on = new QuasicrystalEdge(QuasicrystalCages.Add(corner, hull[e].Offset), hull[e].Axis);
                    _cagedBy.TryGetValue(on, out int n);
                    n += completed ? 1 : -1;
                    if (n > 0) _cagedBy[on] = n;
                    else _cagedBy.Remove(on);
                    touched?.Add(on);
                }
            }
        }

        public void Clear()
        {
            _standing.Clear();
            _cagedBy.Clear();
            Complete = 0;
        }
    }
}
