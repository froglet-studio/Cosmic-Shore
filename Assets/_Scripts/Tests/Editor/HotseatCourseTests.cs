using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>Hotseat's course (HOTSEAT.md): a closed irregular loop, and obstacles that never sit on the start.</summary>
    public class HotseatCourseTests
    {
        [Test]
        public void EveryCourseIsAClosedIrregularLoop_ClearAtTheStart([Values(1, 7, 42, 1234, 99999)] int seed)
        {
            var course = new HotseatCourse(seed, 1800f, 60, 450f, 1000f, 900f);
            Assert.AreEqual(0f, course.PointAt(0f).magnitude, 0.01f, "it starts where the match starts");
            Assert.AreEqual(0f, course.PointAt(course.Length).magnitude, 0.01f, "it closes");

            var middle = Vector3.zero;
            for (int i = 0; i < 100; i++) middle += course.PointAt(course.Length * i / 100f) / 100f;
            float near = float.MaxValue, far = 0f;
            for (int i = 0; i < 100; i++)
            {
                var point = course.PointAt(course.Length * i / 100f);
                Assert.LessOrEqual(point.magnitude, 1801f);
                near = Mathf.Min(near, (point - middle).magnitude);
                far = Mathf.Max(far, (point - middle).magnitude);
            }
            Assert.Greater(far, near * 1.3f, "it is not a circle");

            Assert.Greater(course.ObstaclesPlaced, 30);
            foreach (var block in course.Blocks) Assert.Greater(block.Position.magnitude, 900f, "the start is clear");
        }
    }
}
