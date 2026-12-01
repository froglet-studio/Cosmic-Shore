#if UNITY_EDITOR
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Ark Race's map: one scale both ways so cells stay round; across (the pause menu) Tollmoor at the left and the
    /// right of the course down, the whole course inside the drawing; the round minimap (Shombith, 2026-12-01: "inside a
    /// circular thing lets say like GTA") Gullbone up before it turns, and turned so the camera's way is up; the race strip
    /// reads each Ark's share of the way.
    /// </summary>
    public class VoyageRaceChartTests
    {
        static VoyageRaceChart Chart()
        {
            var c = new VoyageRaceChart();
            for (int k = 0; k < VoyageRaceChart.Cells; k++)
            {
                c.CellAt[k] = new Vector2(k * 10000f, 0f);
                c.CellRadius[k] = 1000f;
            }
            c.Lanes[0].Add(new Vector2(5000f, 2000f));
            c.Lanes[1].Add(new Vector2(5000f, 0f));
            c.Lanes[2].Add(new Vector2(5000f, -2000f));
            c.ArkAt[0] = new Vector2(0f, 0f);
            c.ArkAt[1] = new Vector2(15000f, 0f);
            c.ArkAt[2] = new Vector2(30000f, 0f);
            return c;
        }

        [Test]
        public void Across_FitsTheWholeCourseAtOneScale()
        {
            var c = Chart();
            var size = new Vector2(1250f, 670f);
            var start = c.ToFit(c.CellAt[0], size);
            var finish = c.ToFit(c.CellAt[VoyageRaceChart.Cells - 1], size);
            Assert.Less(start.x, finish.x, "Tollmoor left of Gullbone");
            Assert.AreEqual(size.y * 0.5f, start.y, 1e-3f, "the course runs across the middle");
            float s = c.FitScale(size);
            Assert.AreEqual(size.x / 32000f, s, 1e-6f, "the long way decides the scale here");
            Assert.GreaterOrEqual(c.ToFit(new Vector2(c.AlongMin, 0f), size).x, -1e-3f, "Tollmoor's far edge inside");
            Assert.LessOrEqual(c.ToFit(new Vector2(c.AlongMax, 0f), size).x, size.x + 1e-3f, "Gullbone's far edge inside");
            var right = c.ToFit(new Vector2(5000f, 2000f), size);
            Assert.Less(right.y, start.y, "the right of the course is drawn down (y up from the bottom)");
            Assert.AreEqual(2000f * s, start.y - right.y, 1e-3f, "the same scale across as along");
        }

        [Test]
        public void Radar_PutsGullboneUpBeforeItTurns()
        {
            Assert.AreEqual(new Vector2(0f, 100f), VoyageRaceChart.ToRadar(new Vector2(1000f, 0f), 0.1f), "ahead is up");
            Assert.AreEqual(new Vector2(50f, 0f), VoyageRaceChart.ToRadar(new Vector2(0f, 500f), 0.1f), "the right is right");
        }

        [Test]
        public void Radar_TurnsTheCamerasWayUp()
        {
            foreach (var heading in new[] { new Vector2(1f, 0f), new Vector2(0f, 1f), new Vector2(-1f, 0f), new Vector2(0.6f, -0.8f) })
            {
                var turned = Quaternion.Euler(0f, 0f, VoyageRaceChart.RadarTurn(heading)) * VoyageRaceChart.ToRadar(heading, 1f);
                Assert.AreEqual(0f, turned.x, 1e-4f, $"{heading} points up once turned");
                Assert.Greater(turned.y, 0f, $"{heading} points up once turned");
            }
        }

        [Test]
        public void Share_RunsFromTollmoorToGullbone()
        {
            var c = Chart();
            Assert.AreEqual(0f, c.Share(0), 1e-4f);
            Assert.AreEqual(0.5f, c.Share(1), 1e-4f);
            Assert.AreEqual(1f, c.Share(2), 1e-4f);
        }

        [Test]
        public void Project_ReadsTheFrameItWasFilledIn()
        {
            var c = Chart();
            c.Origin = new Vector3(100f, 0f, 0f);
            c.Along = Vector3.forward;
            c.Side = Vector3.right;
            Assert.AreEqual(new Vector2(50f, 20f), c.Project(new Vector3(120f, 7f, 50f)));
            Assert.AreEqual(new Vector2(0f, 1f), c.Heading(Vector3.right));
        }

        [Test]
        public void Clear_EmptiesWhatTheRunRefills()
        {
            var c = Chart();
            c.Hoops.Add(new VoyageRaceChart.Hoop { At = Vector2.zero, Ark = 0, Next = true });
            c.Clear();
            Assert.AreEqual(0, c.Hoops.Count);
            Assert.AreEqual(0, c.Lanes[0].Count);
        }
    }
}
#endif
