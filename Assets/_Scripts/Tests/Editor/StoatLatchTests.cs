using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Stoat's neck latch (<c>R_VesselActions/STOAT_LATCH.md</c>), as pure arithmetic: what it hunts, which prey the
    /// aim holds, the lunge, the cooldown, the autopilot's press and the simulating machine's check of a bite
    /// (<see cref="StoatLatchMath"/>), the giant's bite (<see cref="GiantBite"/>) and the lock ring's mesh
    /// (<see cref="StoatLatchRing.Build"/>). The numbers are the shipped config's (12 degrees, 300 u, weight 4000).
    /// </summary>
    public class StoatLatchTests
    {
        const float Range = 300f, Weight = 4000f;
        static readonly float CosCone = Mathf.Cos(12f * Mathf.Deg2Rad);

        static bool Score(Vector3 centre, float radius, out float score, out Vector3 aim, out float cos) =>
            StoatLatchMath.Score(Vector3.zero, Vector3.forward, Vector3.zero, centre, radius, Range, CosCone, Weight,
                                 out score, out aim, out cos);

        static Vector3 TenDegreesOff(float distance) =>
            new Vector3(Mathf.Sin(10f * Mathf.Deg2Rad), 0f, Mathf.Cos(10f * Mathf.Deg2Rad)) * distance;

        // ------------------------------------------------------------------ what it hunts

        [Test]
        public void Hunts_ARivalAlways_SmallCreaturesBelowChargeFive_GiantsAtChargeFive()
        {
            Assert.IsTrue(StoatLatchMath.Hunts(StoatLatchMath.Prey.Rival, false, true));
            Assert.IsTrue(StoatLatchMath.Hunts(StoatLatchMath.Prey.Rival, true, true));
            Assert.IsTrue(StoatLatchMath.Hunts(StoatLatchMath.Prey.Creature, false, true));
            Assert.IsFalse(StoatLatchMath.Hunts(StoatLatchMath.Prey.Creature, true, true), "Big Game passes small creatures over");
            Assert.IsTrue(StoatLatchMath.Hunts(StoatLatchMath.Prey.Creature, true, false), "unless the config says it keeps them");
            Assert.IsFalse(StoatLatchMath.Hunts(StoatLatchMath.Prey.Giant, false, true), "a giant is no prey below Charge 5");
            Assert.IsTrue(StoatLatchMath.Hunts(StoatLatchMath.Prey.Giant, true, true));
            Assert.IsFalse(StoatLatchMath.Hunts(StoatLatchMath.Prey.None, true, false));
        }

        [Test]
        public void IsRival_NeverItself_NeverATeammate_NeverAnUnknownDomain()
        {
            Assert.IsTrue(StoatLatchMath.IsRival(false, true, Domains.Ruby, Domains.Jade));
            Assert.IsFalse(StoatLatchMath.IsRival(true, true, Domains.Ruby, Domains.Jade));
            Assert.IsFalse(StoatLatchMath.IsRival(false, true, Domains.Jade, Domains.Jade));
            Assert.IsFalse(StoatLatchMath.IsRival(false, false, Domains.Ruby, Domains.Jade));
        }

        // ------------------------------------------------------------------ the aim

        [Test]
        public void Range_IsTheBaseTimesCharge_NeverBelowTheBase()
        {
            Assert.AreEqual(300f, StoatLatchMath.Range(300f, 1f), 1e-4f);
            Assert.AreEqual(600f, StoatLatchMath.Range(300f, 2f), 1e-4f, "Charge 10 doubles the reach");
            Assert.AreEqual(300f, StoatLatchMath.Range(300f, 0.5f), 1e-4f, "a Charge deficit never shortens it");
        }

        [Test]
        public void Score_RefusesWhatIsOutOfRangeOrOutsideTheCone()
        {
            Assert.IsTrue(Score(new Vector3(0f, 0f, 200f), 0f, out _, out _, out float cos));
            Assert.AreEqual(1f, cos, 1e-4f);
            Assert.IsFalse(Score(new Vector3(0f, 0f, 301f), 0f, out _, out _, out _), "past the range");
            Assert.IsFalse(Score(new Vector3(0f, 0f, -100f), 0f, out _, out _, out _), "behind");
            float off = Mathf.Tan(13f * Mathf.Deg2Rad) * 200f;
            Assert.IsFalse(Score(new Vector3(off, 0f, 200f), 0f, out _, out _, out _), "13 degrees off is outside a 12 degree cone");
            off = Mathf.Tan(11f * Mathf.Deg2Rad) * 200f;
            Assert.IsTrue(Score(new Vector3(off, 0f, 200f), 0f, out _, out _, out _), "11 degrees off is inside");
        }

        [Test]
        public void Score_NearestTheCentreWins_OverNearestTheHull()
        {
            // The Jewel Wasp's score: (1 - cos) x 4000 + distance. 10 degrees off costs what 61 u further costs, so a prey
            // dead ahead beats one 10 degrees off that is 40 u nearer, and loses to one that is 100 u nearer.
            Assert.IsTrue(Score(new Vector3(0f, 0f, 200f), 0f, out float centred, out _, out _));
            Assert.IsTrue(Score(TenDegreesOff(160f), 0f, out float a, out _, out _));
            Assert.Less(centred, a);
            Assert.IsTrue(Score(TenDegreesOff(100f), 0f, out float b, out _, out _));
            Assert.Less(b, centred);
            // Two dead ahead: the nearer one.
            Assert.IsTrue(Score(new Vector3(0f, 0f, 100f), 0f, out float nearer, out _, out _));
            Assert.Less(nearer, centred);
        }

        [Test]
        public void Score_AGiantIsAimedAtWhereTheRayMeetsItsBody()
        {
            // The centre is 40 degrees off, far outside the cone, but the body's sphere crosses the aim ray.
            var centre = new Vector3(120f, 0f, 150f);
            Assert.IsFalse(Score(centre, 0f, out _, out _, out _), "as a point it is outside the cone");
            Assert.IsTrue(Score(centre, 130f, out _, out var aim, out float cos), "as a body it is under the crosshair");
            Assert.AreEqual(1f, cos, 1e-3f);
            Assert.AreEqual(0f, aim.x, 1e-3f, "the aim point is on the ray");
            Assert.AreEqual(150f, aim.z, 1e-3f);
            // A body the ray misses is aimed at its nearest surface point.
            Assert.IsTrue(Score(new Vector3(40f, 0f, 200f), 20f, out _, out aim, out _));
            Assert.AreEqual(20f, aim.x, 1e-3f);
        }

        [Test]
        public void Centred01_IsZeroAtTheConesEdge_OneDeadCentre()
        {
            Assert.AreEqual(0f, StoatLatchMath.Centred01(CosCone, CosCone), 1e-4f);
            Assert.AreEqual(1f, StoatLatchMath.Centred01(1f, CosCone), 1e-4f);
            float mid = StoatLatchMath.Centred01(Mathf.Cos(6f * Mathf.Deg2Rad), CosCone);
            Assert.Greater(mid, 0f);
            Assert.Less(mid, 1f);
        }

        // ------------------------------------------------------------------ the lunge

        [Test]
        public void StepLunge_FliesStraightAtThePrey_AndStopsABiteShort()
        {
            var position = Vector3.zero;
            var heading = Vector3.right;
            var target = new Vector3(0f, 0f, 300f);
            int frames = 0;
            while (!StoatLatchMath.StepLunge(ref position, target, 1400f, 1f / 60f, 8f, ref heading))
            {
                frames++;
                Assert.Less(frames, 60, "300 u at 1,400 u/s arrives within the half second the lunge is given");
            }
            Assert.AreEqual(Vector3.forward, heading);
            Assert.AreEqual(292f, position.z, 1e-2f, "it stops a bite's distance short, never inside the prey");
            Assert.AreEqual(frames, Mathf.FloorToInt(StoatLatchMath.LungeSeconds(300f, 1400f, 8f) * 60f), 1);
        }

        [Test]
        public void StepLunge_FollowsAPreyThatMoves_AndArrivesAtOnceWhenAlreadyInside()
        {
            var position = Vector3.zero;
            var heading = Vector3.forward;
            Assert.IsFalse(StoatLatchMath.StepLunge(ref position, new Vector3(0f, 0f, 200f), 1400f, 1f / 60f, 8f, ref heading));
            Assert.IsFalse(StoatLatchMath.StepLunge(ref position, new Vector3(200f, 0f, position.z), 1400f, 1f / 60f, 8f, ref heading));
            Assert.AreEqual(Vector3.right, heading, "the heading is where the prey is NOW");

            var at = new Vector3(0f, 0f, 5f);
            var before = at;
            Assert.IsTrue(StoatLatchMath.StepLunge(ref at, new Vector3(0f, 0f, 9f), 1400f, 1f / 60f, 8f, ref heading));
            Assert.AreEqual(before, at, "already within a bite: it does not move");
        }

        [Test]
        public void GivesUp_WhenThePreyIsGone_OrTheLungeRunsOutOfTime()
        {
            Assert.IsFalse(StoatLatchMath.GivesUp(false, 0.2f, 0.5f));
            Assert.IsTrue(StoatLatchMath.GivesUp(true, 0.2f, 0.5f));
            Assert.IsTrue(StoatLatchMath.GivesUp(false, 0.51f, 0.5f));
        }

        [Test]
        public void Ready01_RefillsOverTheCooldown()
        {
            Assert.AreEqual(0f, StoatLatchMath.Ready01(10f, 11.2f, 1.2f), 1e-4f);
            Assert.AreEqual(0.5f, StoatLatchMath.Ready01(10.6f, 11.2f, 1.2f), 1e-4f);
            Assert.AreEqual(1f, StoatLatchMath.Ready01(12f, 11.2f, 1.2f), 1e-4f);
            Assert.AreEqual(1f, StoatLatchMath.Ready01(0f, float.NegativeInfinity, 1.2f), 1e-4f, "never latched: ready");
            Assert.AreEqual(1f, StoatLatchMath.Ready01(0f, 5f, 0f), 1e-4f, "no cooldown: always ready");
        }

        // ------------------------------------------------------------------ the autopilot and the network check

        [Test]
        public void AutopilotPresses_OnlyAfterItHasNoticed_AndOnlyInsideTheConeItAccepts()
        {
            float accept = Mathf.Cos(9f * Mathf.Deg2Rad);
            Assert.IsFalse(StoatLatchMath.AutopilotPresses(0.2f, 0.5f, 1f, accept), "seen too briefly");
            Assert.IsFalse(StoatLatchMath.AutopilotPresses(1f, 0.5f, Mathf.Cos(11f * Mathf.Deg2Rad), accept), "in the latch cone, outside its own");
            Assert.IsTrue(StoatLatchMath.AutopilotPresses(0.5f, 0.5f, Mathf.Cos(5f * Mathf.Deg2Rad), accept));
        }

        [Test]
        public void BiteAccepted_OnlyNearWhereTheStoatIsSeen_AndOnlyOnAPreyAtThePoint()
        {
            var point = new Vector3(0f, 0f, 100f);
            Assert.IsTrue(StoatLatchMath.BiteAccepted(Vector3.zero, point, point + Vector3.up * 30f, 160f, 40f));
            Assert.IsFalse(StoatLatchMath.BiteAccepted(new Vector3(0f, 0f, -100f), point, point, 160f, 40f), "the Stoat is nowhere near");
            Assert.IsFalse(StoatLatchMath.BiteAccepted(Vector3.zero, point, point + Vector3.up * 50f, 160f, 40f), "no prey at the point");
            Assert.IsTrue(StoatLatchMath.BiteAccepted(new Vector3(0f, 0f, -9000f), point, point, float.PositiveInfinity, 40f),
                "the machine that flew the lunge does not check itself");
        }

        // ------------------------------------------------------------------ the giant's bite

        [Test]
        public void GiantBite_Count_IsAnEighth_AtLeastOne_AtMostTheCap_NeverMoreThanLive()
        {
            Assert.AreEqual(0, GiantBite.Count(0, 0.125f, 1, 24));
            Assert.AreEqual(1, GiantBite.Count(1, 0.125f, 1, 24));
            Assert.AreEqual(1, GiantBite.Count(8, 0.125f, 1, 24));
            Assert.AreEqual(12, GiantBite.Count(96, 0.125f, 1, 24));
            Assert.AreEqual(24, GiantBite.Count(192, 0.125f, 1, 24));
            Assert.AreEqual(24, GiantBite.Count(900, 0.125f, 1, 24), "24 at most, however big the giant");
            Assert.AreEqual(2, GiantBite.Count(40, 0.125f, 1, 2), "the worm: 2 segments at most");
            Assert.AreEqual(1, GiantBite.Count(1, 0.125f, 3, 24), "never more than are alive");
            Assert.AreEqual(GiantBite.MaxBite, GiantBite.Count(10000, 1f, 1, 10000), "the picker's own ceiling");
        }

        [Test]
        public void GiantBite_Nearest_KeepsTheNearest_SortedNearestFirst()
        {
            var nearest = new GiantBite.Nearest();
            nearest.Reset(3);
            float[] sqr = { 50f, 4f, 90f, 1f, 30f, 2f, 70f };
            for (int i = 0; i < sqr.Length; i++) nearest.Offer(i, sqr[i]);
            Assert.AreEqual(3, nearest.Count);
            Assert.AreEqual(3, nearest[0]);
            Assert.AreEqual(5, nearest[1]);
            Assert.AreEqual(1, nearest[2]);

            nearest.Reset(5);
            nearest.Offer(7, 9f);
            nearest.Offer(8, 3f);
            Assert.AreEqual(2, nearest.Count, "fewer members than the bite wants: all of them");
            Assert.AreEqual(8, nearest[0]);

            nearest.Reset(0);
            nearest.Offer(1, 1f);
            Assert.AreEqual(0, nearest.Count);
        }

        // ------------------------------------------------------------------ the lock ring

        [Test]
        public void Ring_IsAUnitTube_WholeWhenSolid_HalfWhenDashed()
        {
            var v = new List<Vector3>();
            var n = new List<Vector3>();
            var t = new List<int>();
            StoatLatchRing.Build(48, 4, 0.06f, 0, v, n, t);
            Assert.AreEqual(v.Count, n.Count);
            Assert.AreEqual(0, t.Count % 3);
            int solid = t.Count;
            Assert.Greater(solid, 0);
            foreach (var p in v)
            {
                float fromAxis = new Vector2(p.x, p.y).magnitude;
                Assert.LessOrEqual(Mathf.Abs(fromAxis - 1f), 0.06f + 1e-3f, "every vertex is on the tube round the unit circle");
                Assert.LessOrEqual(Mathf.Abs(p.z), 0.06f + 1e-3f);
            }
            foreach (var normal in n) Assert.AreEqual(1f, normal.magnitude, 1e-3f);
            foreach (int index in t) Assert.Less(index, v.Count);

            StoatLatchRing.Build(48, 4, 0.06f, 8, v, n, t);
            Assert.AreEqual(solid / 2, t.Count, "dashed: each dash is followed by a gap of its own length");
        }
    }
}
