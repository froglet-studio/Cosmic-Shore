#if UNITY_EDITOR
using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The breathing colony (Docs/ECOSYSTEM.md 37.17): the shipped quasicrystal flora, opted in, whose
    /// plants hop four struts across a rhombic dodecahedron and back while the complete cage of the
    /// element's kind decides each strut's state. These tests hold the parts that are pure lattice: the
    /// four cage shapes, the fifteen hops, the book that counts complete cages one edge at a time, the
    /// element rule, and the lattice frame's hold on a place whose strut is away. The driver itself
    /// moves real prisms and is hand-tested (Docs/UNITY_VERIFICATION_CHECKLIST.md).
    /// </summary>
    public class QuasicrystalCageBreathTests
    {
        static readonly int[] EdgeCounts = { 12, 40, 24, 60 };
        static readonly int[] OrientationCounts = { 10, 6, 15, 1 };

        static QuasicrystalEdge At(QuasicrystalVertex corner, QuasicrystalCages.HullEdge e) =>
            new(QuasicrystalCages.Add(corner, e.Offset), e.Axis);

        static QuasicrystalVertex Corner(int a, int b, int c) => new(a, b, c, -a, 0, 1);

        [Test]
        public void TheFourCages_AreClosedPolyhedra_OfTheRightSize()
        {
            for (int family = 0; family < QuasicrystalCages.FamilyCount; family++)
            {
                var cage = QuasicrystalCages.Get(family);
                Assert.AreEqual(EdgeCounts[family], cage.EdgeCount, $"family {family}: edges");
                Assert.AreEqual(OrientationCounts[family], cage.OrientationCount, $"family {family}: orientations");

                int listed = 0;
                for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++) listed += cage.ByAxis[axis].Length;
                Assert.AreEqual(cage.EdgeCount * cage.OrientationCount, listed, $"family {family}: every hull edge is listed under its axis");

                foreach (var hull in cage.Hulls)
                {
                    Assert.AreEqual(cage.EdgeCount, hull.Length);
                    var degree = new Dictionary<QuasicrystalVertex, int>();
                    var distinct = new HashSet<QuasicrystalEdge>();
                    foreach (var e in hull)
                    {
                        Assert.IsTrue(distinct.Add(new QuasicrystalEdge(e.Offset, e.Axis)), $"family {family}: an edge twice");
                        degree.TryGetValue(e.Offset, out int d);
                        degree[e.Offset] = d + 1;
                        var plus = e.Offset.Step(e.Axis, 1);
                        degree.TryGetValue(plus, out d);
                        degree[plus] = d + 1;
                    }
                    foreach (var d in degree.Values) Assert.GreaterOrEqual(d, 3, $"family {family}: a corner with fewer than three edges");
                    // Every face is a rhombus, so faces = edges / 2, and a closed convex polyhedron has V - E + F = 2.
                    Assert.AreEqual(2, degree.Count - hull.Length + hull.Length / 2, $"family {family}: not a closed polyhedron");
                }
            }
        }

        [Test]
        public void EachElement_WatchesItsOwnCage_AndWearsItsOwnState()
        {
            Assert.AreEqual(QuasicrystalCages.ThinRhombohedron, QuasicrystalCages.FamilyFor(Element.Mass));
            Assert.AreEqual(QuasicrystalCages.RhombicIcosahedron, QuasicrystalCages.FamilyFor(Element.Charge));
            Assert.AreEqual(QuasicrystalCages.RhombicDodecahedron, QuasicrystalCages.FamilyFor(Element.Space));
            Assert.AreEqual(QuasicrystalCages.RhombicTriacontahedron, QuasicrystalCages.FamilyFor(Element.Time));

            // Garrett, 2026-12-12: Mass shields, Charge endangers, Space shields, Time endangers.
            var config = ScriptableObject.CreateInstance<QuasicrystalCageBreathConfigSO>();
            Assert.IsTrue(config.StateFor(Element.Mass) == BreathingCrystalStrutState.Shield);
            Assert.IsTrue(config.StateFor(Element.Charge) == BreathingCrystalStrutState.Danger);
            Assert.IsTrue(config.StateFor(Element.Space) == BreathingCrystalStrutState.Shield);
            Assert.IsTrue(config.StateFor(Element.Time) == BreathingCrystalStrutState.Danger);
            Assert.IsTrue(config.HopsEnabled, "the breath ships on for a colony that asked for it.");
            Assert.GreaterOrEqual(config.MaxStateChangesPerFrame, 1);
            Assert.GreaterOrEqual(config.MaxHopsPerFrame, 1);
        }

        [Test]
        public void TheFifteenHops_EachHaveTwoMirroredSeats_InsideTheirCage()
        {
            var hops = QuasicrystalCages.Hops;
            Assert.AreEqual(15, hops.Count, "one hop for every four of the six directions.");
            foreach (var hop in hops)
            {
                Assert.AreEqual(24, hop.Hull.Length, "a hop's cage is a rhombic dodecahedron.");
                Assert.AreSame(hop, QuasicrystalCages.HopForAxes(hop.AxisMask));
                var skin = new HashSet<QuasicrystalVertex>();
                var middle = Vector3.zero;
                foreach (var e in hop.Hull)
                {
                    skin.Add(e.Offset);
                    skin.Add(e.Offset.Step(e.Axis, 1));
                }
                foreach (var v in skin) middle += QuasicrystalLatticeData.ParUnit(v);
                middle /= skin.Count;

                for (int s = 0; s < 2; s++)
                {
                    var seat = hop.Seats[s];
                    Assert.IsNotNull(seat);
                    Assert.IsFalse(skin.Contains(seat.At), "a seat is inside the cage, not on it.");
                    for (int i = 0; i < 4; i++)
                    {
                        var spoke = new QuasicrystalEdge(seat.SpokeMinus[i], hop.Axes[i]);
                        Assert.IsTrue(spoke.MinusEnd.Equals(seat.At) || spoke.PlusEnd.Equals(seat.At), "a spoke meets its seat.");
                        Assert.IsTrue(skin.Contains(seat.Ends[i]), "a spoke's far end is a corner of the cage.");
                        Assert.IsTrue(spoke.MinusEnd.Equals(seat.Ends[i]) || spoke.PlusEnd.Equals(seat.Ends[i]));
                    }
                }
                // Mirror images through the cage's middle: each strut keeps its direction, so it glides without turning.
                var a = QuasicrystalLatticeData.ParUnit(hop.Seats[0].At) - middle;
                var b = QuasicrystalLatticeData.ParUnit(hop.Seats[1].At) - middle;
                Assert.Less((a + b).magnitude, 1e-4f, "the two seats mirror each other.");
            }
            Assert.IsNull(QuasicrystalCages.HopForAxes(0b000111), "three directions make no hop.");
        }

        [Test]
        public void TheBook_CountsACage_OnlyWhileEveryEdgeStands()
        {
            for (int family = 0; family < QuasicrystalCages.FamilyCount; family++)
            {
                var cage = QuasicrystalCages.Get(family);
                var book = new QuasicrystalCageBook(family);
                var touched = new List<QuasicrystalEdge>();
                var corner = Corner(2, -1, 3);
                var hull = cage.Hulls[cage.OrientationCount - 1];

                for (int i = 0; i < hull.Length - 1; i++) book.Edge(At(corner, hull[i]), 1, touched);
                Assert.AreEqual(0, book.Complete, $"family {family}: a cage short of one edge is no cage.");
                Assert.AreEqual(0, book.CagedEdges);
                Assert.AreEqual(0, touched.Count, $"family {family}: no edge changed, so none is reported.");

                book.Edge(At(corner, hull[hull.Length - 1]), 1, touched);
                Assert.AreEqual(1, book.Complete, $"family {family}: the last edge closes the cage.");
                Assert.AreEqual(hull.Length, book.CagedEdges);
                foreach (var e in hull) Assert.IsTrue(book.IsCaged(At(corner, e)));
                var reported = new HashSet<QuasicrystalEdge>(touched);
                foreach (var e in hull)
                {
                    var edge = At(corner, e);
                    // The closing edge itself is the caller's to queue: it is the one that just arrived.
                    if (!edge.Equals(At(corner, hull[hull.Length - 1])))
                        Assert.IsTrue(reported.Contains(edge), $"family {family}: an edge whose state changed went unreported.");
                }

                // A strut that stands nearby but on no complete cage stays bare.
                var stray = new QuasicrystalEdge(Corner(40, 40, 40), 0);
                book.Edge(stray, 1, touched);
                Assert.IsFalse(book.IsCaged(stray));

                touched.Clear();
                book.Edge(At(corner, hull[0]), -1, touched);
                Assert.AreEqual(0, book.Complete, $"family {family}: one edge gone and the cage is gone.");
                Assert.AreEqual(0, book.CagedEdges);
                foreach (var e in hull) Assert.IsFalse(book.IsCaged(At(corner, e)));
                Assert.GreaterOrEqual(touched.Count, hull.Length - 1, $"family {family}: the edges that lost their cage are reported.");

                book.Clear();
                Assert.AreEqual(0, book.Complete);
            }
        }

        [Test]
        public void AnEdgeOnTwoCages_StaysCaged_UntilBothAreBroken()
        {
            // Two thin rhombohedra of one orientation, a step apart along one of their own directions, share a face.
            var cage = QuasicrystalCages.Get(QuasicrystalCages.ThinRhombohedron);
            var book = new QuasicrystalCageBook(QuasicrystalCages.ThinRhombohedron);
            var touched = new List<QuasicrystalEdge>();
            var hull = cage.Hulls[0];
            var first = Corner(0, 0, 0);
            var second = first.Step(hull[0].Axis, 1);

            var standing = new HashSet<QuasicrystalEdge>();
            foreach (var e in hull)
            {
                if (standing.Add(At(first, e))) book.Edge(At(first, e), 1, touched);
                if (standing.Add(At(second, e))) book.Edge(At(second, e), 1, touched);
            }
            Assert.AreEqual(2, book.Complete);
            Assert.AreEqual(standing.Count, book.CagedEdges);
            Assert.Less(standing.Count, 2 * hull.Length, "the two cages share edges.");

            // An edge of the first cage alone: the shared edges keep the second cage's claim.
            var shared = new HashSet<QuasicrystalEdge>();
            foreach (var e in hull) shared.Add(At(second, e));
            QuasicrystalEdge onlyFirst = default;
            foreach (var e in hull)
                if (!shared.Contains(At(first, e))) { onlyFirst = At(first, e); break; }
            book.Edge(onlyFirst, -1, touched);
            Assert.AreEqual(1, book.Complete);
            Assert.AreEqual(hull.Length, book.CagedEdges);
            foreach (var edge in shared) Assert.IsTrue(book.IsCaged(edge));
        }

        [Test]
        public void AHop_LeavesItsCageWhole()
        {
            // The hull stands and the four spokes sit at one seat: the dodecahedron is complete, and it still is
            // with the spokes at the other seat. A hop never breaks the cage it happens in.
            var book = new QuasicrystalCageBook(QuasicrystalCages.RhombicDodecahedron);
            var touched = new List<QuasicrystalEdge>();
            foreach (var hop in QuasicrystalCages.Hops)
            {
                book.Clear();
                var corner = Corner(1, 2, -3);
                foreach (var e in hop.Hull) book.Edge(At(corner, e), 1, touched);
                Assert.AreEqual(1, book.Complete);
                for (int seat = 0; seat < 2; seat++)
                {
                    for (int i = 0; i < 4; i++)
                        book.Edge(new QuasicrystalEdge(QuasicrystalCages.Add(corner, hop.Seats[seat].SpokeMinus[i]), hop.Axes[i]), 1, touched);
                    Assert.GreaterOrEqual(book.Complete, 1, "the cage the hop happens in stays whole.");
                    foreach (var e in hop.Hull) Assert.IsTrue(book.IsCaged(At(corner, e)));
                    for (int i = 0; i < 4; i++)
                        book.Edge(new QuasicrystalEdge(QuasicrystalCages.Add(corner, hop.Seats[seat].SpokeMinus[i]), hop.Axes[i]), -1, touched);
                }
                Assert.AreEqual(1, book.Complete);
            }
        }

        [Test]
        public void ThePlaceOfAStrutThatIsAway_IsKeptForIt()
        {
            var frame = new QuasicrystalLatticeFrame { WorldEdgeLength = 24f, CageBreath = true, CageElement = Element.Space };
            var place = new QuasicrystalEdge(Corner(0, 0, 0), 2);
            Assert.IsFalse(frame.IsOccupied(place));
            frame.Hold(place);
            Assert.IsTrue(frame.IsHeld(place));
            Assert.IsTrue(frame.IsOccupied(place), "growth must not fill a place whose strut is coming back.");
            frame.Release(place);
            Assert.IsFalse(frame.IsHeld(place));
            Assert.IsFalse(frame.IsOccupied(place), "once its strut is home, or gone for good, the place is the lattice's again.");
        }
    }
}
#endif
