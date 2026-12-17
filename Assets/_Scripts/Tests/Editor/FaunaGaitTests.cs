using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The arithmetic of a creature's motion (<see cref="FaunaGait"/>, <see cref="FaunaMood"/>) held to the lab's twin
    /// (<c>Tools/Build/fauna_kit/motion/gait.py</c>): every number here is one of <c>motion/golden.json</c>'s, which
    /// <c>gait.py --check</c> holds the Python to. Change the C# and the Python together, regenerate with
    /// <c>gait.py --golden</c>, and paste the new numbers here.
    /// </summary>
    public class FaunaGaitTests
    {
        const float Tol = 2e-4f;

        static void Near(float want, float have, string what) =>
            Assert.AreEqual(want, have, Tol * Mathf.Max(1f, Mathf.Abs(want)), what);

        [Test]
        public void StrokeThrust_MatchesTheLab()
        {
            Near(2.65f, FaunaGait.StrokeThrust(0.0f, 0.0f, 0.45f, 2), "thrust at 0.0");
            Near(1.7014113f, FaunaGait.StrokeThrust(1.0f, 0.3f, 0.5f, 1), "thrust at 1.0");
            Near(0.55f, FaunaGait.StrokeThrust(2.5f, 0.0f, 0.55f, 2), "thrust at 2.5");
            Near(2.03228407f, FaunaGait.StrokeThrust(-0.4f, 0.2f, 0.3f, 4), "thrust at -0.4");
            Near(2.10841762f, FaunaGait.StrokeThrust(0.7f, 0.0f, 0.0f, 3), "thrust at 0.7");
        }

        [Test]
        public void StrokeThrust_MeanOverAStrokeIsOne()
        {
            for (int p = 1; p <= 4; p++)
            {
                double sum = 0;
                const int n = 20000;
                for (int i = 0; i < n; i++) sum += FaunaGait.StrokeThrust(i * FaunaGait.TwoPi / n, 0.7f, 0.45f, p);
                Assert.AreEqual(1.0, sum / n, 1e-3, $"sharpness {p}: the ecology's speed is kept");
            }
        }

        [Test]
        public void ClosingPhase_Retime_Wrap_MatchTheLab()
        {
            Near(3.14159265f, FaunaGait.ClosingPhase(1.0f, 0.0f), "closing 1.0,0.0");
            Near(1.57079633f, FaunaGait.ClosingPhase(0.0f, 1.0f), "closing 0.0,1.0");
            Near(0.244978663f, FaunaGait.ClosingPhase(-2.0f, 0.5f), "closing -2.0,0.5");
            Near(4.30749719f, FaunaGait.ClosingPhase(0.3f, -0.7f), "closing 0.3,-0.7");
            Near(4.04955592f, FaunaGait.Retime(10.0f, 3.0f, 4.5f, 0.2f), "retime at 10.0");
            Near(0.576160885f, FaunaGait.Retime(1234.5f, 3.14159f, 2.0f, 5.0f), "retime at 1234.5");
            Near(0.0f, FaunaGait.Wrap(0.0f), "wrap 0.0");
            Near(-2.78318531f, FaunaGait.Wrap(3.5f), "wrap 3.5");
            Near(2.78318531f, FaunaGait.Wrap(-3.5f), "wrap -3.5");
            Near(0.716814693f, FaunaGait.Wrap(7.0f), "wrap 7.0");
            Near(0.566370614f, FaunaGait.Wrap(-12.0f), "wrap -12.0");
        }

        [Test]
        public void Retime_KeepsTheWaveWhereItWas()
        {
            const float clock = 517.25f, from = 3.1f, to = 5.4f, offset = 1.2f;
            float before = clock * from + offset;
            float after = clock * to + FaunaGait.Retime(clock, from, to, offset);
            Assert.AreEqual(0f, FaunaGait.Wrap(before - after), 2e-3f, "no jump in the wave");
        }

        [Test]
        public void Hierarchical_Spring_Hash_MatchTheLab()
        {
            Near(0.214745696f, FaunaGait.Hierarchical(0.0f, 3, 0.5f, 1.0f), "layers at 0.0");
            Near(-0.266845649f, FaunaGait.Hierarchical(2.7f, 3, 0.45f, 0.3f), "layers at 2.7");
            Near(0.0702711374f, FaunaGait.Hierarchical(11.0f, 4, 0.6f, 2.0f), "layers at 11.0");
            { float x = 0.0f, v = 0.0f; FaunaGait.Spring(ref x, ref v, 1.0f, 1.0f, 1.0f, 0.1f); Near(0.158845213f, x, "spring x"); Near(2.21291682f, v, "spring v"); }
            { float x = 0.5f, v = 2.0f; FaunaGait.Spring(ref x, ref v, 0.0f, 2.0f, 0.4f, 0.25f); Near(-0.112770059f, x, "spring x"); Near(-0.799140617f, v, "spring v"); }
            Near(0.615357518f, FaunaGait.Hash01(1u, 0u), "hash 1,0");
            Near(0.790491402f, FaunaGait.Hash01(12345u, 1001u), "hash 12345,1001");
            Near(0.0159525871f, FaunaGait.Hash01(4000000000u, 77u), "hash 4000000000,77");
            Near(0.464782f, FaunaGait.Hash01(2654435761u, 2000u), "hash 2654435761,2000");
        }

        [Test]
        public void AttackAndBoostEnvelopes_MatchTheLab()
        {
            Near(-0.0f, FaunaGait.AttackReach(0.0f, FaunaAttackDriver.StrikeAt, 0.25f, 0.18f), "attack at 0.0");
            Near(-0.112518519f, FaunaGait.AttackReach(0.07f, FaunaAttackDriver.StrikeAt, 0.25f, 0.18f), "attack at 0.07");
            Near(-0.25f, FaunaGait.AttackReach(0.15f, FaunaAttackDriver.StrikeAt, 0.25f, 0.18f), "attack at 0.15");
            Near(0.0625f, FaunaGait.AttackReach(0.25f, FaunaAttackDriver.StrikeAt, 0.25f, 0.18f), "attack at 0.25");
            Near(1.0f, FaunaGait.AttackReach(0.35f, FaunaAttackDriver.StrikeAt, 0.25f, 0.18f), "attack at 0.35");
            Near(0.274984125f, FaunaGait.AttackReach(0.5f, FaunaAttackDriver.StrikeAt, 0.25f, 0.18f), "attack at 0.5");
            Near(-0.0918203474f, FaunaGait.AttackReach(0.6f, FaunaAttackDriver.StrikeAt, 0.25f, 0.18f), "attack at 0.6");
            Near(-0.0952203379f, FaunaGait.AttackReach(0.8f, FaunaAttackDriver.StrikeAt, 0.25f, 0.18f), "attack at 0.8");
            Near(-0.0f, FaunaGait.AttackReach(1.0f, FaunaAttackDriver.StrikeAt, 0.25f, 0.18f), "attack at 1.0");
            Near(0.0f, FaunaGait.BoostTuck(0.0f, 1.5f, 0.15f, 0.45f), "tuck at 0.0");
            Near(0.259259259f, FaunaGait.BoostTuck(0.05f, 1.5f, 0.15f, 0.45f), "tuck at 0.05");
            Near(1.0f, FaunaGait.BoostTuck(0.15f, 1.5f, 0.15f, 0.45f), "tuck at 0.15");
            Near(1.0f, FaunaGait.BoostTuck(0.8f, 1.5f, 0.15f, 0.45f), "tuck at 0.8");
            Near(0.740740741f, FaunaGait.BoostTuck(1.2f, 1.5f, 0.15f, 0.45f), "tuck at 1.2");
            Near(0.0f, FaunaGait.BoostTuck(1.5f, 1.5f, 0.15f, 0.45f), "tuck at 1.5");
            Assert.AreEqual(1f, FaunaGait.AttackReach(FaunaAttackDriver.StrikeAt, FaunaAttackDriver.StrikeAt, 0.25f, 0.18f), 1e-4f, "the strike lands at StrikeAt");
            Assert.AreEqual(0f, FaunaGait.AttackReach(1f, FaunaAttackDriver.StrikeAt, 0.25f, 0.18f), 1e-4f, "it settles home");
        }

        [Test]
        public void Mood_MatchesTheLab_AndKeepsItsSpeed()
        {
            Near(0.948795535f, FaunaMood.LongRunSpeed(0.6f), "long-run speed at spurts x0.6");
            Near(0.957703488f, FaunaMood.LongRunSpeed(1.0f), "long-run speed at spurts x1.0");
            Near(0.968579627f, FaunaMood.LongRunSpeed(1.5f), "long-run speed at spurts x1.5");
            var mood = new FaunaMood();
            mood.Start(12345u);
            for (int i = 0; i < 600; i++) mood.Tick(1f / 30f, false);
            Assert.AreEqual(0, (int)mood.Now, "the same mood as the lab after 20 s");
            Near(1.03964511f, mood.Speed, "speed");
            Near(0.999655188f, mood.Beat, "beat");
            Near(0.983138458f, mood.Sweep, "sweep");

            // ten minutes: the distance is its own speed's
            var ten = new FaunaMood();
            ten.Start(42u);
            double d = 0;
            for (int i = 0; i < 18000; i++) { ten.Tick(1f / 30f, false); d += ten.Speed / 30.0; }
            Assert.AreEqual(1.0, d / 600.0, 0.06, "a mood is how it spends its speed, not more of it");
        }
    }
}
