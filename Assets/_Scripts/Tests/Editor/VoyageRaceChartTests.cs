#if UNITY_EDITOR
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Ark Race's map (Shombith, 2026-12-01: "this in the game should be vertical ... showing the whole map ... showing
    /// where we are"): on its side Tollmoor is at the bottom and Gullbone at the top with the course's right to the right;
    /// across, Tollmoor is at the left and the right of the course down; the whole course fills the drawing either way up,
    /// and the race strip reads each Ark's share of the way.
    /// </summary>
    public class VoyageRaceChartTests
    {
        static VoyageRaceChart Chart()
        {
            var c = new VoyageRaceChart { CellRadius = 1000f };
            for (int k = 0; k < VoyageRaceChart.Cells; k++) c.CellAt[k] = new Vector2(k * 10000f, 0f);
            c.Lanes[0].Add(new Vector2(5000f, 2000f));
            c.Lanes[1].Add(new Vector2(5000f, 0f));
            c.Lanes[2].Add(new Vector2(5000f, -2000f));
            c.ArkAt[0] = new Vector2(0f, 0f);
            c.ArkAt[1] = new Vector2(15000f, 0f);
            c.ArkAt[2] = new Vector2(30000f, 0f);
            return c;
        }

        [Test]
        public void Vertical_PutsTollmoorAtTheBottomAndGullboneAtTheTop()
        {
            var c = Chart();
            var size = new Vector2(250f, 550f);
            var start = c.ToDrawing(c.CellAt[0], size, vertical: true);
            var finish = c.ToDrawing(c.CellAt[VoyageRaceChart.Cells - 1], size, vertical: true);
            Assert.Less(start.y, finish.y, "Tollmoor below Gullbone");
            Assert.AreEqual(size.x * 0.5f, start.x, 1e-3f, "the course runs up the middle");
            Assert.AreEqual(0f, c.ToDrawing(new Vector2(c.AlongMin, 0f), size, true).y, 1e-3f, "the far edge of Tollmoor at the bottom");
            Assert.AreEqual(size.y, c.ToDrawing(new Vector2(c.AlongMax, 0f), size, true).y, 1e-3f, "the far edge of Gullbone at the top");
            var right = c.ToDrawing(new Vector2(5000f, 2000f), size, vertical: true);
            Assert.AreEqual(size.x, right.x, 1e-3f, "the farthest lane to the right touches the right edge");
        }

        [Test]
        public void Across_PutsTollmoorAtTheLeftAndTheRightOfTheCourseDown()
        {
            var c = Chart();
            var size = new Vector2(1250f, 670f);
            var start = c.ToDrawing(c.CellAt[0], size, vertical: false);
            var finish = c.ToDrawing(c.CellAt[VoyageRaceChart.Cells - 1], size, vertical: false);
            Assert.Less(start.x, finish.x, "Tollmoor left of Gullbone");
            var right = c.ToDrawing(new Vector2(5000f, 2000f), size, vertical: false);
            Assert.AreEqual(0f, right.y, 1e-3f, "the right of the course is drawn down (y up from the bottom)");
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
        public void Headings_TurnWithTheDrawing()
        {
            var ahead = new Vector2(1f, 0f);
            Assert.AreEqual(Vector2.up, VoyageRaceChart.HeadingInDrawing(ahead, vertical: true), "ahead is up on its side");
            Assert.AreEqual(Vector2.right, VoyageRaceChart.HeadingInDrawing(ahead, vertical: false), "ahead is right across");
            Assert.AreEqual(Vector2.right, VoyageRaceChart.HeadingInDrawing(new Vector2(0f, 1f), vertical: true),
                "the course's right is right on its side");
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
