using System.Globalization;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Holds <see cref="ScarabDashPose"/> to the Vessel Studio's Scarab page, which decided it (2027-01-01). The rows are the
    /// page's own numbers: <c>dashTurn</c> (scarab-sim.js) and <c>dash</c> (scarab-parts.js) run in node on these inputs, the
    /// turn mirrored from three.js's frame (z back) to Unity's (z forward). The page's extra 15 degree bank is left out: it
    /// pictures the real root bank, which <see cref="ScarabJukeController"/> flies for real.
    /// </summary>
    public class ScarabDashPoseTests
    {
        const float Lean = 60f;   // partialLeanDegrees, the page's SHIP.juke.lean

        // dash x, dash y, strength, q, up / down dash, then where the hull's nose and its right side point.
        static readonly string[] TurnRows =
        {
            "1 0 1 0.25 0 0 0 1 0.556 -0.831 0",
            "1 0 1 0.25 1 0 0 1 0.556 -0.831 0",
            "1 0 1 0.25 2 0 0 1 0.556 -0.831 0",
            "1 0 1 0.72 0 0 0 1 0.361 0.933 0",
            "1 0 1 0.72 1 0 0 1 0.361 0.933 0",
            "1 0 1 0.72 2 0 0 1 0.361 0.933 0",
            "-1 0 1 0.3 0 0 0 1 0.212 0.977 0",
            "-1 0 1 0.3 1 0 0 1 0.212 0.977 0",
            "-1 0 1 0.3 2 0 0 1 0.212 0.977 0",
            "0 1 1 0.2 0 0 0 1 0.794 -0.608 0",
            "0 1 1 0.2 1 0 0.608 0.794 1 0 0",
            "0 1 1 0.2 2 -0.608 0 0.794 0.794 0 0.608",
            "0 1 1 0.75 0 0 0 1 0.556 0.831 0",
            "0 1 1 0.75 1 0 -0.831 0.556 1 0 0",
            "0 1 1 0.75 2 0.831 0 0.556 0.556 0 -0.831",
            "0 -1 1 0.45 0 0 0 1 -0.892 -0.453 0",
            "0 -1 1 0.45 1 0 -0.453 -0.892 1 0 0",
            "0 -1 1 0.45 2 0.453 0 -0.892 -0.892 0 -0.453",
            "0 -1 1 0.9 0 0 0 1 0.985 0.175 0",
            "0 -1 1 0.9 1 0 0.175 0.985 1 0 0",
            "0 -1 1 0.9 2 -0.175 0 0.985 0.985 0 0.175",
            "0.707 0.707 1 0.35 0 0 0 1 -0.198 -0.98 0",
            "0.707 0.707 1 0.35 1 0.599 0.693 0.401 0.401 -0.693 0.599",
            "0.707 0.707 1 0.35 2 -0.693 0.599 0.401 -0.198 -0.693 0.693",
            "-0.6 0.8 1 0.65 0 0 0 1 -0.198 -0.98 0",
            "-0.6 0.8 1 0.65 1 -0.575 -0.784 0.233 0.569 -0.588 -0.575",
            "-0.6 0.8 1 0.65 2 0.784 -0.575 0.233 -0.198 -0.588 -0.784",
            "-0.8 -0.6 1 0.15 0 0 0 1 0.928 0.373 0",
            "-0.8 -0.6 1 0.15 1 0.035 -0.224 0.974 0.954 0.298 0.035",
            "-0.8 -0.6 1 0.15 2 0.224 0.035 0.974 0.928 0.298 -0.224",
            "0.28 -0.96 1 0.55 0 0 0 1 -0.892 0.453 0",
            "0.28 -0.96 1 0.55 1 -0.508 0.434 -0.743 0.852 0.127 -0.508",
            "0.28 -0.96 1 0.55 2 -0.434 -0.508 -0.743 -0.892 0.127 0.434",
            "0.5 0.1 0.52 0.4 0 0 0 1 0.869 -0.495 0",
            "0.5 0.1 0.52 0.4 1 0.025 0.097 0.995 0.874 -0.485 0.025",
            "0.5 0.1 0.52 0.4 2 -0.097 0.025 0.995 0.869 -0.485 0.097",
            "-0.2 0.6 0.63 0.7 0 0 0 1 0.861 0.509 0",
            "-0.2 0.6 0.63 0.7 1 -0.042 0.483 0.875 0.986 0.161 -0.042",
            "-0.2 0.6 0.63 0.7 2 -0.483 -0.042 0.875 0.861 0.161 0.483",
            "0 -0.4 0.4 0.5 0 0 0 1 0.914 -0.407 0",
            "0 -0.4 0.4 0.5 1 0 -0.407 0.914 1 0 0",
            "0 -0.4 0.4 0.5 2 0.407 0 0.914 0.914 0 -0.407",
        };

        // dash x, dash y, strength, q, then (pitch, yaw, roll) for each part in ScarabDashPose's slot order.
        static readonly string[] PartRows =
        {
            "1 0 1 0.25 34 16 42 0 0 0 0 33.6 0 0 0 60 0 0 60 0 0 42 0 0 42 0 0 42 0 0 42 0 0 42 0 0 42 28 0 0 -28 0 0",
            "1 0 1 0.72 0 0 0 34 -16 -42 0 -15.869 0 0 0 -48 0 0 -48 0 0 -4.695 0 0 -24.806 0 0 -29.4 0 0 -4.695 0 0 -24.806 0 0 -29.4 -18.514 0 0 18.514 0 0",
            "-1 0 1 0.3 0 0 0 34 -16 -42 0 -33.6 0 0 0 -60 0 0 -60 0 0 -42 0 0 -42 0 0 -42 0 0 -42 0 0 -42 0 0 -42 -28 0 0 28 0 0",
            "0 1 1 0.2 23.782 11.192 26.58 23.782 -11.192 -26.58 -42 0 0 60 -24 0 60 24 0 -26.921 0 70.845 0 0 100 38 0 100 -26.921 0 -70.845 0 0 -100 38 0 -100 28 0 0 28 0 0",
            "0 1 1 0.75 18.818 8.856 21.032 18.818 -8.856 -21.032 21 0 0 -60 -24 0 -60 24 0 0 0 -30.321 0 0 -49.813 0 0 -50 0 0 30.321 0 0 49.813 0 0 50 -19.6 0 0 -19.6 0 0",
            "0 -1 1 0.45 25.864 12.171 28.907 25.864 -12.171 -28.907 17.083 0 0 -54.463 -21.785 0 -54.463 21.785 0 -38 0 100 0 0 100 38 0 100 -38 0 -100 0 0 -100 38 0 -100 -20.741 0 0 -20.741 0 0",
            "0 -1 1 0.9 17 8 19 17 -8 -19 -19.444 0 0 48.105 -19.242 0 48.105 19.242 0 0 0 -34.18 0 0 -34.18 0 0 -34.18 0 0 34.18 0 0 34.18 0 0 34.18 18.148 0 0 18.148 0 0",
            "0.707 0.707 1 0.35 34 16 40 17 -8 -19 -21 16.8 0 30 -12 30 30 12 30 -19 0 71 0 0 71 19 0 71 -19 0 -29 0 0 -29 19 0 -29 28 0 0 0 0 0",
            "-0.6 0.8 1 0.65 32.397 15.246 37.542 21.064 -9.913 -23.542 3.918 1.763 0 -27.205 -10.882 12.242 -27.205 10.882 12.242 -16.625 0 33.414 0 0 6.078 0 0 -15.172 -16.625 0 -54.086 0 0 -8.601 0 0 30.169 -1.6 0 0 -5.714 0 0",
            "-0.8 -0.6 1 0.15 0 0 0 17.656 -8.309 -21.81 15.12 -21.504 0 -21.6 -8.64 -38.4 -21.6 8.64 -38.4 -2.712 0 1.808 0 0 6.899 13.68 0 9.12 -2.712 0 -12.466 0 0 -47.567 13.68 0 -62.88 -28 0 0 7.84 0 0",
            "0.28 -0.96 1 0.55 32.085 15.099 35.949 31.837 -14.982 -35.642 0 0 0 -5.103 -2.041 0.434 -5.103 2.041 0.434 -35.021 0 95.453 0 0 93.093 20.776 0 56.628 -35.021 0 -88.867 0 0 -86.67 20.776 0 -52.722 0 0 0 0 0 0",
            "0.5 0.1 0.52 0.4 8.84 4.16 10.88 0.34 -0.16 -0.38 -0.354 7.087 0 0.6 -0.24 15 0.6 0.24 15 -0.38 0 11.5 0 0 11.5 0.38 0 11.5 -0.38 0 9.5 0 0 9.5 0.38 0 9.5 7.28 0 0 -6.72 0 0",
            "-0.2 0.6 0.63 0.7 8.799 4.141 9.96 7.728 -3.637 -8.637 4.773 0.424 0 -17.01 -6.804 1.512 -17.01 6.804 1.512 -2.499 0 4.704 0 0 -8.721 0 0 -13.249 -2.499 0 -5.099 0 0 9.94 0 0 15.101 -3.96 0 0 -4.95 0 0",
            "0 -0.4 0.4 0.5 6.642 3.125 7.423 6.642 -3.125 -7.423 0.361 0 0 -6 -2.4 0 -6 2.4 0 -7.6 0 20 0 0 20 7.273 0 19.141 -7.6 0 -20 0 0 -20 7.273 0 -19.141 -1.452 0 0 -1.452 0 0",
        };

        static float[] Row(string row)
        {
            string[] cells = row.Split(' ');
            var values = new float[cells.Length];
            for (int i = 0; i < cells.Length; i++) values[i] = float.Parse(cells[i], CultureInfo.InvariantCulture);
            return values;
        }

        static Vector3[] PartsAt(Vector2 dash, float q, float strength = 1f, float amount = 1f)
        {
            var into = new Vector3[ScarabDashPose.PartCount];
            ScarabDashPose.Parts(dash, q, strength >= 1f, strength, amount, new ScarabDashParts(), into);
            return into;
        }

        [Test]
        public void TheHullTurnsAsThePageTurnsIt()
        {
            foreach (string row in TurnRows)
            {
                float[] v = Row(row);
                bool committed = v[2] >= 1f;
                Quaternion turn = Quaternion.AngleAxis(
                    ScarabDashPose.TurnDegrees(v[3], committed, v[2], Lean),
                    ScarabDashPose.TurnAxis(new Vector2(v[0], v[1]), (ScarabUpDownDash)(int)v[4], invertRoll: false));
                Vector3 nose = turn * Vector3.forward, right = turn * Vector3.right;
                Assert.Less((nose - new Vector3(v[5], v[6], v[7])).magnitude, 0.003f, $"nose: {row}");
                Assert.Less((right - new Vector3(v[8], v[9], v[10])).magnitude, 0.003f, $"right side: {row}");
            }
        }

        [Test]
        public void EveryPartMovesAsThePageMovesIt()
        {
            foreach (string row in PartRows)
            {
                float[] v = Row(row);
                Vector3[] parts = PartsAt(new Vector2(v[0], v[1]), v[3], v[2]);
                for (int i = 0; i < ScarabDashPose.PartCount; i++)
                    Assert.Less((parts[i] - new Vector3(v[4 + i * 3], v[5 + i * 3], v[6 + i * 3])).magnitude, 0.01f,
                                $"part {i}: {row}");
            }
        }

        [Test]
        public void TheAxisFollowsTheThumbAtEveryAngle()
        {
            for (int degrees = 0; degrees < 360; degrees++)
            {
                float a = degrees * Mathf.Deg2Rad;
                Vector3 axis = ScarabDashPose.TurnAxis(new Vector2(Mathf.Cos(a), Mathf.Sin(a)), ScarabUpDownDash.Flip, false);
                Assert.AreEqual(1f, axis.magnitude, 1e-4f);
                Assert.AreEqual(-Mathf.Sin(a), axis.x, 1e-4f, $"flip share at {degrees}");
                Assert.AreEqual(-Mathf.Cos(a), axis.z, 1e-4f, $"roll share at {degrees}");
            }
        }

        [Test]
        public void InvertTurnsOverTheRollAndNeverTheFlip()
        {
            var dash = new Vector2(0.6f, 0.8f);
            Vector3 plain = ScarabDashPose.TurnAxis(dash, ScarabUpDownDash.Flip, false);
            Vector3 inverted = ScarabDashPose.TurnAxis(dash, ScarabUpDownDash.Flip, true);
            Assert.AreEqual(plain.x, inverted.x, 1e-6f);
            Assert.AreEqual(-plain.z, inverted.z, 1e-6f);
        }

        [Test]
        public void EveryPartStartsAndEndsTheDashAtRest()
        {
            for (int degrees = 0; degrees < 360; degrees += 15)
            {
                float a = degrees * Mathf.Deg2Rad;
                var dash = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                foreach (float q in new[] { 0f, 1f })
                    foreach (Vector3 part in PartsAt(dash, q))
                        Assert.Less(part.magnitude, 1e-3f, $"{degrees} degrees at {q}");
            }
        }

        [Test]
        public void MovingPartsAtZeroLeavesEveryPartAlone()
        {
            foreach (Vector3 part in PartsAt(Vector2.up, 0.4f, amount: 0f)) Assert.AreEqual(0f, part.magnitude);
            Assert.AreEqual(0f, ScarabDashPose.Firmness(0.4f, true, 1f, 0f));
        }

        [Test]
        public void ADirectionThatIsNotOneReadsAsADashToTheRight()
        {
            foreach (var bad in new[] { Vector2.zero, new Vector2(float.NaN, 1f), new Vector2(float.PositiveInfinity, 0f) })
                Assert.AreEqual(1f, ScarabDashPose.Direction(bad).x);
        }
    }
}
