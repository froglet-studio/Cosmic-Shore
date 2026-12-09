using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The quasicrystal flora's phason drift (Docs/ECOSYSTEM.md 37.13): the shifted window is the
    /// shipped one at home, a shift moves no vertex's depth by more than its own length (what the
    /// drift's one-compare skips rest on), no heart can leave at the widest drift and the founding
    /// crystal keeps its whole star, every vertex the drift lets in has an owner by the static
    /// tree rule, and the window walks out, follows its path and comes home to rest at a bounded
    /// step. Maths on the shipped lattice tables and the driver with no struts: no scene, no prism.
    /// </summary>
    public class QuasicrystalPhasonTests
    {
        const float PatchRadius = 5f;

        // The widest lay margin the config allows: what "inside the window" has to clear at worst.
        const float WidestLayMargin = 0.05f;

        static HashSet<QuasicrystalVertex> PatchVertices(float radius)
        {
            var seen = new HashSet<QuasicrystalVertex> { QuasicrystalVertex.Zero };
            var queue = new Queue<QuasicrystalVertex>();
            queue.Enqueue(QuasicrystalVertex.Zero);
            while (queue.Count > 0)
            {
                var v = queue.Dequeue();
                for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++)
                for (int sign = -1; sign <= 1; sign += 2)
                {
                    var next = v.Step(axis, sign);
                    if (seen.Contains(next) || !QuasicrystalLatticeData.IsAccepted(next)) continue;
                    if (QuasicrystalLatticeData.ParUnit(next).magnitude > radius) continue;
                    seen.Add(next);
                    queue.Enqueue(next);
                }
            }
            return seen;
        }

        /// <summary>The patch and the ring of Z^6 neighbours round it, accepted or not: every
        /// vertex a drifting window could take out, and every one it could let in.</summary>
        static List<QuasicrystalVertex> WithNeighbours(HashSet<QuasicrystalVertex> patch)
        {
            var all = new HashSet<QuasicrystalVertex>(patch);
            foreach (var v in patch)
                for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++)
                for (int sign = -1; sign <= 1; sign += 2)
                    all.Add(v.Step(axis, sign));
            return new List<QuasicrystalVertex>(all);
        }

        /// <summary>Shifts of one length along the directions that matter most: straight at each
        /// window face (where a shift takes the most depth off) and along each perp axis.</summary>
        static List<Vector3> Shifts(float length)
        {
            var shifts = new List<Vector3>();
            for (int k = 0; k < QuasicrystalLatticeData.WindowFaceCount; k++)
            {
                var n = QuasicrystalLatticeData.WindowFaceNormal(k);
                shifts.Add(n * length);
                shifts.Add(n * -length);
            }
            for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++)
            {
                var b = QuasicrystalLatticeData.PerpAxisUnit(axis);
                shifts.Add(b * length);
                shifts.Add(b * -length);
            }
            return shifts;
        }

        static float Depth(QuasicrystalVertex v, Vector3 shift) =>
            QuasicrystalPhasonWindow.Margin(QuasicrystalLatticeData.VertexPerp(v), shift);

        [Test]
        public void AtHome_TheShiftedWindowIsTheShippedOne()
        {
            foreach (var v in WithNeighbours(PatchVertices(PatchRadius)))
                Assert.AreEqual((float)QuasicrystalLatticeData.AcceptMargin(v), Depth(v, Vector3.zero), 1e-5f,
                    "an unshifted window must give the shipped margin");
        }

        [Test]
        public void AShift_MovesNoDepthByMoreThanItsOwnLength()
        {
            var vertices = WithNeighbours(PatchVertices(PatchRadius));
            foreach (float length in new[] { 0.05f, 0.1f, QuasicrystalPhasonWindow.MaxRadius })
            foreach (var shift in Shifts(length))
            foreach (var v in vertices)
            {
                float change = Mathf.Abs(Depth(v, shift) - Depth(v, Vector3.zero));
                Assert.LessOrEqual(change, length + 1e-5f,
                    "the drift skips a strut deeper than the window has moved, so this bound must hold");
            }
        }

        [Test]
        public void TwelveCoordinatedDepth_IsTheWindowsOwn_AndEveryHeartIsThatDeep()
        {
            float steepest = 0f;
            for (int k = 0; k < QuasicrystalLatticeData.WindowFaceCount; k++)
            for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++)
                steepest = Mathf.Max(steepest, Mathf.Abs(Vector3.Dot(
                    QuasicrystalLatticeData.WindowFaceNormal(k), QuasicrystalLatticeData.PerpAxisUnit(axis))));
            Assert.AreEqual(steepest, QuasicrystalPhasonWindow.TwelveCoordinatedDepth, 1e-5f);

            int hearts = 0;
            foreach (var v in PatchVertices(PatchRadius))
            {
                if (!QuasicrystalLatticeData.IsHeart(v)) continue;
                hearts++;
                Assert.GreaterOrEqual(QuasicrystalLatticeData.AcceptMargin(v),
                    QuasicrystalPhasonWindow.TwelveCoordinatedDepth - 1e-5f, "a heart is twelve-coordinated");
            }
            Assert.Greater(hearts, 5, "the patch should hold several hearts");
        }

        [Test]
        public void AtTheWidestDrift_NoHeartLeaves_AndTheFoundingCrystalKeepsItsStar()
        {
            Assert.IsTrue(QuasicrystalLatticeData.IsHeart(QuasicrystalVertex.Zero), "the origin is the founder's heart");

            // The constant the radius cap is set under is the origin star's own shallowest ray.
            float shallowest = float.MaxValue;
            for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++)
            for (int sign = -1; sign <= 1; sign += 2)
                shallowest = Mathf.Min(shallowest,
                    (float)QuasicrystalLatticeData.AcceptMargin(QuasicrystalVertex.Zero.Step(axis, sign)));
            Assert.AreEqual(shallowest, QuasicrystalPhasonWindow.OriginStarDepth, 1e-4f);
            Assert.Less(QuasicrystalPhasonWindow.MaxRadius + WidestLayMargin, QuasicrystalPhasonWindow.OriginStarDepth);
            Assert.Less(QuasicrystalPhasonWindow.MaxRadius + WidestLayMargin, QuasicrystalPhasonWindow.TwelveCoordinatedDepth);

            var hearts = new List<QuasicrystalVertex>();
            foreach (var v in PatchVertices(PatchRadius))
                if (QuasicrystalLatticeData.IsHeart(v)) hearts.Add(v);

            foreach (var shift in Shifts(QuasicrystalPhasonWindow.MaxRadius))
            {
                foreach (var heart in hearts)
                {
                    Assert.Greater(Depth(heart, shift), WidestLayMargin, "no heart may leave the window");

                    int rays = 0;
                    for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++)
                    for (int sign = -1; sign <= 1; sign += 2)
                        if (Depth(heart.Step(axis, sign), shift) > WidestLayMargin) rays++;
                    Assert.GreaterOrEqual(rays, 1, "a heart always holds a ray to seed a plant on");
                    if (heart.Equals(QuasicrystalVertex.Zero))
                        Assert.AreEqual(12, rays, "the founding crystal keeps all twelve struts");
                }
            }
        }

        [Test]
        public void WhatTheDriftLetsIn_HasAnOwnerByTheStaticTreeRule()
        {
            var vertices = WithNeighbours(PatchVertices(PatchRadius));
            int entered = 0;
            foreach (var shift in Shifts(QuasicrystalPhasonWindow.MaxRadius))
            foreach (var v in vertices)
            {
                if (QuasicrystalLatticeData.IsAccepted(v) || Depth(v, shift) <= 0.002f) continue;
                entered++;
                Assert.IsTrue(QuasicrystalLatticeData.TryGetOwningHeart(v, out var owner), "an entered vertex needs a plant");
                Assert.IsTrue(QuasicrystalLatticeData.IsHeart(owner));
                int distance = QuasicrystalLatticeData.HeartDistance(v);
                Assert.GreaterOrEqual(distance, 1);
                Assert.LessOrEqual(distance, QuasicrystalLatticeData.HeartDistanceMax);
            }
            Assert.Greater(entered, 100, "a shift this wide should let many vertices in");
        }

        [Test]
        public void Config_DefaultsToOff_AndItsBoundsHold()
        {
            var config = ScriptableObject.CreateInstance<QuasicrystalPhasonDriftConfigSO>();
            try
            {
                Assert.IsFalse(config.Enabled, "the drift ships off");
                Assert.AreEqual(QuasicrystalPhasonWindow.MaxRadius, QuasicrystalPhasonDriftConfigSO.MaxRadius, 0f);
                Assert.LessOrEqual(config.DriftRadius, QuasicrystalPhasonWindow.MaxRadius);
                Assert.LessOrEqual(config.LayMargin, WidestLayMargin);
                Assert.LessOrEqual(config.MaxStepPerSweep, 0.5f * config.LayMargin + 1e-7f,
                    "what left the window must be dissolved before its successor may be laid");
            }
            finally
            {
                Object.DestroyImmediate(config);
            }
        }

        [Test]
        public void AtRest_GrowthAsksTheStaticWindow()
        {
            QuasicrystalPhasonDrift.ResetState();
            Assert.IsFalse(QuasicrystalPhasonDrift.IsActive);
            foreach (var v in WithNeighbours(PatchVertices(PatchRadius)))
            {
                Assert.AreEqual(QuasicrystalLatticeData.IsAccepted(v), QuasicrystalPhasonDrift.Admits(v));
                // A colony that asks for the drift itself (FloraVariantTuning.QuasicrystalPhasonDrift) is asked the
                // same thing while the window is at rest.
                Assert.AreEqual(QuasicrystalLatticeData.IsAccepted(v), QuasicrystalPhasonDrift.Admits(v, true));
            }
        }

        [Test]
        public void WithNoColonyAsking_BothSystemsFollowTheirSwitches()
        {
            QuasicrystalStarShields.ResetState();
            QuasicrystalPhasonDrift.ResetState();
            try
            {
                // The shipped switches are off, and nothing registered has asked: both are off.
                Assert.AreEqual(0, QuasicrystalStarShields.StarColonistCount);
                Assert.AreEqual(0, QuasicrystalStarShields.DriftColonistCount);
                Assert.AreEqual(QuasicrystalStarShields.Config.Enabled, QuasicrystalStarShields.IsOn);
                Assert.AreEqual(QuasicrystalPhasonDrift.Config.Enabled, QuasicrystalPhasonDrift.IsOn);

                // Switched on, the window carries EVERY colony, asked or not.
                QuasicrystalPhasonDrift.EnabledOverride = true;
                for (int i = 0; i < 200; i++) QuasicrystalPhasonDrift.Tick(1f);
                Assert.Greater(QuasicrystalPhasonDrift.Offset.magnitude, 0f);
                foreach (var v in WithNeighbours(PatchVertices(PatchRadius)))
                    Assert.AreEqual(QuasicrystalPhasonDrift.Admits(v, true), QuasicrystalPhasonDrift.Admits(v, false));
            }
            finally
            {
                QuasicrystalPhasonDrift.ResetState();
                QuasicrystalStarShields.ResetState();
            }
        }

        [Test]
        public void TheWindow_WalksOutAtItsStep_FollowsItsPath_AndComesHomeToRest()
        {
            QuasicrystalStarShields.ResetState();
            QuasicrystalPhasonDrift.ResetState();
            try
            {
                var config = QuasicrystalPhasonDrift.Config;
                float step = config.MaxStepPerSweep;
                float radius = config.DriftRadius * config.Weight;
                var vertices = WithNeighbours(PatchVertices(PatchRadius));

                // With no struts every tick is a whole sweep, so every tick is one move of the window.
                QuasicrystalPhasonDrift.EnabledOverride = true;
                var last = Vector3.zero;
                for (int i = 0; i < 400; i++)
                {
                    QuasicrystalPhasonDrift.Tick(1f);
                    var now = QuasicrystalPhasonDrift.Offset;
                    Assert.LessOrEqual((now - last).magnitude, step + 1e-6f, "the window moves a bounded step per sweep");
                    Assert.LessOrEqual(now.magnitude, radius + 1e-6f, "the window stays inside its radius");
                    last = now;
                }
                Assert.IsTrue(QuasicrystalPhasonDrift.IsActive);
                var onPath = QuasicrystalStarField.OffsetAt(QuasicrystalPhasonDrift.Phase, radius,
                    config.PathFrequencies, config.PathPhases);
                Assert.Less((onPath - last).magnitude, 1e-5f, "once out, the window rides its path");
                Assert.Greater(last.magnitude, 0.2f * radius, "the path keeps the window away from home");

                // Growth now asks the window where it stands, with the lay margin.
                int changed = 0;
                foreach (var v in vertices)
                {
                    float depth = Depth(v, last);
                    if (Mathf.Abs(depth - config.LayMargin) < 1e-4f) continue;   // on the threshold to float rounding
                    bool expected = depth > config.LayMargin;
                    Assert.AreEqual(expected, QuasicrystalPhasonDrift.Admits(v));
                    if (expected != QuasicrystalLatticeData.IsAccepted(v)) changed++;
                }
                Assert.Greater(changed, 0, "a drifted window differs from the shipped one somewhere");

                // Off: home at the same step, one clean sweep there, and then at rest.
                QuasicrystalPhasonDrift.EnabledOverride = false;
                int ticks = 0;
                while (QuasicrystalPhasonDrift.IsActive && ticks++ < 400)
                {
                    QuasicrystalPhasonDrift.Tick(1f);
                    var now = QuasicrystalPhasonDrift.Offset;
                    Assert.LessOrEqual((now - last).magnitude, step + 1e-6f, "going home is no faster than going out");
                    last = now;
                }
                Assert.IsFalse(QuasicrystalPhasonDrift.IsActive, "off must come to rest");
                Assert.AreEqual(0f, QuasicrystalPhasonDrift.Offset.magnitude, 0f, "at rest the window is exactly home");
                foreach (var v in vertices)
                    Assert.AreEqual(QuasicrystalLatticeData.IsAccepted(v), QuasicrystalPhasonDrift.Admits(v));
            }
            finally
            {
                QuasicrystalPhasonDrift.ResetState();
                QuasicrystalStarShields.ResetState();
            }
        }

        [Test]
        public void AHeldWindow_WalksToItsPointAndStays()
        {
            QuasicrystalStarShields.ResetState();
            QuasicrystalPhasonDrift.ResetState();
            try
            {
                var config = QuasicrystalPhasonDrift.Config;
                float step = config.MaxStepPerSweep;
                var point = QuasicrystalStarField.OffsetAt(0.5, config.DriftRadius * config.Weight,
                    config.PathFrequencies, config.PathPhases);

                QuasicrystalPhasonDrift.EnabledOverride = true;
                QuasicrystalPhasonDrift.HoldPhase(0.5);
                var last = Vector3.zero;
                for (int i = 0; i < 200; i++)
                {
                    QuasicrystalPhasonDrift.Tick(1f);
                    var now = QuasicrystalPhasonDrift.Offset;
                    Assert.LessOrEqual((now - last).magnitude, step + 1e-6f, "a hold walks, it does not jump");
                    last = now;
                }
                Assert.Less((point - last).magnitude, 1e-5f, "a held window arrives at its point");
                Assert.AreEqual(0.5f, (float)QuasicrystalPhasonDrift.Phase, 1e-6f, "and the path waits for it");
            }
            finally
            {
                QuasicrystalPhasonDrift.ResetState();
                QuasicrystalStarShields.ResetState();
            }
        }
    }
}
