using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The quasicrystal flora's star field (Docs/ECOSYSTEM.md 37.12): the shortcut the runtime
    /// evaluates is the plane-wave field it claims to be, a vertex the offset sits on lights
    /// its twelve struts together, the lit struts are whole stars along the default path, the
    /// path closes and stays inside its radius, and the thresholds hold a strut steady. Pure
    /// maths on the shipped lattice tables: no scene, no prism.
    /// </summary>
    public class QuasicrystalStarFieldTests
    {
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

        static List<QuasicrystalEdge> PatchEdges(HashSet<QuasicrystalVertex> vertices)
        {
            var edges = new List<QuasicrystalEdge>();
            foreach (var v in vertices)
                for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++)
                    if (vertices.Contains(v.Step(axis, 1)))
                        edges.Add(new QuasicrystalEdge(v, axis));
            return edges;
        }

        static IEnumerable<QuasicrystalEdge> StarOf(QuasicrystalVertex centre)
        {
            for (int axis = 0; axis < QuasicrystalLatticeData.AxisCount; axis++)
            {
                yield return new QuasicrystalEdge(centre, axis);
                yield return new QuasicrystalEdge(centre.Step(axis, -1), axis);
            }
        }

        static float StrutField(QuasicrystalEdge edge, Vector3 offset) =>
            QuasicrystalStarField.AtStrut(QuasicrystalLatticeData.VertexPerp(edge.MinusEnd), edge.Axis, offset);

        [Test]
        public void PerpShortcut_IsThePlaneWaveField()
        {
            var vertices = PatchVertices(5f);
            Assert.Greater(vertices.Count, 400, "the patch is too small to mean anything");

            var offsets = new[]
            {
                Vector3.zero, new Vector3(0.21f, -0.13f, 0.08f), new Vector3(-0.5f, 0.4f, 0.3f),
                new Vector3(0.9f, 0.2f, -0.7f)
            };

            double worst = 0.0;
            foreach (var offset in offsets)
            foreach (var v in vertices)
            {
                double waves = QuasicrystalStarField.EvaluatePlaneWaves(QuasicrystalLatticeData.ParUnit(v), offset);
                double shortcut = QuasicrystalStarField.AtVertex(QuasicrystalLatticeData.VertexPerp(v), offset);
                worst = System.Math.Max(worst, System.Math.Abs(waves - shortcut));
            }

            // Exact in real arithmetic; what is left here is the float physical position.
            Assert.Less(worst, 2e-3, "the perp-only form drifted from the plane waves it stands for");
        }

        [Test]
        public void AStrut_ReadsTheBrighterOfItsEnds()
        {
            var offset = new Vector3(0.11f, 0.2f, -0.05f);
            foreach (var edge in PatchEdges(PatchVertices(4f)))
            {
                float minus = QuasicrystalStarField.AtVertex(QuasicrystalLatticeData.VertexPerp(edge.MinusEnd), offset);
                float plus = QuasicrystalStarField.AtVertex(QuasicrystalLatticeData.VertexPerp(edge.PlusEnd), offset);
                float strut = StrutField(edge, offset);
                Assert.AreEqual(Mathf.Max(minus, plus), strut, QuasicrystalStarField.StrutTolerance, $"{edge}");
                Assert.LessOrEqual(strut, QuasicrystalStarField.Peak + QuasicrystalStarField.StrutTolerance);
            }
        }

        [Test]
        public void TheSweepsCosine_StaysWithinItsTolerance()
        {
            float worst = 0f;
            for (int k = -40000; k <= 40000; k++)
            {
                float x = k * 0.00025f;   // -10 to 10 half-turns, well past what a strut can ask for
                worst = Mathf.Max(worst, Mathf.Abs(QuasicrystalStarField.CosPi(x) - Mathf.Cos(Mathf.PI * x)));
            }
            Assert.Less(worst, QuasicrystalStarField.StrutTolerance / 6f, "six of these must fit the strut tolerance");
        }

        [Test]
        public void OffsetOnAVertex_LightsItsTwelveStrutsToThePeak()
        {
            // The offset that sits exactly on the origin vertex's perp image: the star's centre.
            var offset = QuasicrystalLatticeData.VertexPerp(QuasicrystalVertex.Zero);

            int struts = 0;
            foreach (var edge in StarOf(QuasicrystalVertex.Zero))
            {
                Assert.AreEqual(QuasicrystalStarField.Peak, StrutField(edge, offset),
                    QuasicrystalStarField.StrutTolerance, $"{edge}");
                struts++;
            }
            Assert.AreEqual(12, struts);
        }

        [Test]
        public void AtTheWindowCentre_TheStarsSitOnTheHearts()
        {
            Assert.IsTrue(QuasicrystalLatticeData.IsHeart(QuasicrystalVertex.Zero));

            var config = ScriptableObject.CreateInstance<QuasicrystalStarShieldConfigSO>();
            try
            {
                foreach (var edge in StarOf(QuasicrystalVertex.Zero))
                    Assert.GreaterOrEqual(StrutField(edge, Vector3.zero), config.ArmAt,
                        $"{edge} of the origin heart's star is not armed");
            }
            finally
            {
                Object.DestroyImmediate(config);
            }
        }

        [Test]
        public void AlongTheDefaultPath_ArmedStrutsAreWholeStars()
        {
            var config = ScriptableObject.CreateInstance<QuasicrystalStarShieldConfigSO>();
            try
            {
                var edges = PatchEdges(PatchVertices(6f));
                int armed = 0, inWholeStar = 0;
                for (int k = 0; k < 40; k++)
                {
                    var offset = QuasicrystalStarField.OffsetAt(k / 40.0, config.PathRadius,
                        config.PathFrequencies, config.PathPhases);
                    foreach (var edge in edges)
                    {
                        float minus = QuasicrystalStarField.AtVertex(QuasicrystalLatticeData.VertexPerp(edge.MinusEnd), offset);
                        float plus = QuasicrystalStarField.AtVertex(QuasicrystalLatticeData.VertexPerp(edge.PlusEnd), offset);
                        if (Mathf.Max(minus, plus) < config.ArmAt) continue;

                        // Every strut round the bright end reads at least that end's value, so the star is
                        // whole exactly when that end is twelve-coordinated.
                        armed++;
                        var centre = minus >= plus ? edge.MinusEnd : edge.PlusEnd;
                        if (QuasicrystalLatticeData.IsTwelveCoordinated(centre)) inWholeStar++;
                    }
                }

                Assert.Greater(armed, 500, "the path lit too little of the patch to judge");
                Assert.Greater(inWholeStar / (float)armed, 0.95f,
                    $"only {inWholeStar} of {armed} armed struts belong to a whole twelve-strut star");
            }
            finally
            {
                Object.DestroyImmediate(config);
            }
        }

        [Test]
        public void Path_ClosesAndStaysInsideItsRadius()
        {
            const float radius = 0.3f;
            var frequencies = new Vector3Int(3, 4, 5);
            var phases = new Vector3(0f, 1.3f, 2.1f);

            var start = QuasicrystalStarField.OffsetAt(0.0, radius, frequencies, phases);
            var end = QuasicrystalStarField.OffsetAt(1.0, radius, frequencies, phases);
            Assert.Less((end - start).magnitude, 1e-6f, "the loop has a seam");

            // Across the seam the path keeps the same small step it has everywhere else.
            var before = QuasicrystalStarField.OffsetAt(1.0 - 1e-4, radius, frequencies, phases);
            var after = QuasicrystalStarField.OffsetAt(1e-4, radius, frequencies, phases);
            Assert.Less((after - before).magnitude, 2e-3f);

            for (int k = 0; k < 4000; k++)
            {
                var u = QuasicrystalStarField.OffsetAt(k / 4000.0, radius, frequencies, phases);
                Assert.LessOrEqual(u.magnitude, radius + 1e-5f);
            }
        }

        [Test]
        public void Thresholds_HoldAStrutSteady()
        {
            const float arm = 5f, drop = 4.5f;
            Assert.IsFalse(QuasicrystalStarField.Armed(4.9f, false, arm, drop), "arms below the arm value");
            Assert.IsTrue(QuasicrystalStarField.Armed(5f, false, arm, drop));
            Assert.IsTrue(QuasicrystalStarField.Armed(4.7f, true, arm, drop), "drops inside the gap");
            Assert.IsFalse(QuasicrystalStarField.Armed(4.5f, true, arm, drop));
        }

        [Test]
        public void Config_DefaultsToOff_AndItsThresholdsAreOrdered()
        {
            var config = ScriptableObject.CreateInstance<QuasicrystalStarShieldConfigSO>();
            try
            {
                Assert.IsFalse(config.Enabled, "star shields change the food web: they ship off until switched on");
                Assert.Greater(config.ArmAt, 0f);
                Assert.Greater(config.DropAt, 0f);
                Assert.LessOrEqual(config.DropAt, config.ArmAt);
                Assert.LessOrEqual(config.ArmAt, QuasicrystalStarField.Peak, "a threshold over the peak arms nothing");
                Assert.LessOrEqual(config.PathRadius, QuasicrystalStarField.FullStarRadius + 1e-6f,
                    "the default path keeps the stars whole");
            }
            finally
            {
                Object.DestroyImmediate(config);
            }
        }

        [Test]
        public void EmptyField_TicksWithoutWork()
        {
            QuasicrystalStarShields.ResetState();
            QuasicrystalStarShields.EnabledOverride = true;
            Assert.DoesNotThrow(() => QuasicrystalStarShields.Tick(0.016f));
            Assert.AreEqual(0, QuasicrystalStarShields.StrutCount);
            Assert.AreEqual(0, QuasicrystalStarShields.RaisedCount);
            QuasicrystalStarShields.ResetState();
        }
    }
}
