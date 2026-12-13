#if UNITY_EDITOR
using NUnit.Framework;
using UnityEngine;
using CosmicShore.Gameplay;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The contact glide (Docs/ECOSYSTEM.md 37.18): while a gliding prism's picture flies to a transform that
    /// is already at its destination, the box and shell a vessel touches follow the picture. These tests hold
    /// the curve, which must be the flight stamp's own (PrismClockAnimation.hlsl, PrismFlightClock) or a vessel
    /// would meet a box that is not where the strut is drawn. Moving real colliders is hand-tested
    /// (Docs/UNITY_VERIFICATION_CHECKLIST.md, "Gliding struts: vessels hit the picture").
    /// </summary>
    public class PrismContactGlideTests
    {
        static readonly Vector3 Travel = new(10f, -4f, 2f);
        const float Duration = 0.55f;

        [Test]
        public void TheGlide_StartsWhereTheStrutWas_AndEndsOnTheTransform()
        {
            AssertNear(-Travel, PrismContactGlide.OffsetAt(Travel, 0f, Duration));
            AssertNear(Vector3.zero, PrismContactGlide.OffsetAt(Travel, Duration, Duration));
            AssertNear(Vector3.zero, PrismContactGlide.OffsetAt(Travel, Duration * 3f, Duration));
            AssertNear(-Travel, PrismContactGlide.OffsetAt(Travel, -1f, Duration));
        }

        [Test]
        public void TheGlide_FollowsTheFlightStampsQuarterSine()
        {
            for (int i = 0; i <= 20; i++)
            {
                float t = Duration * i / 20f;
                // The shader's form, written out: Velocity * (2T/pi) * (sin(t*pi/2/T) - 1), with
                // Velocity = travelled * pi / (2T) (BreathingCrystalFlora.StampGlide).
                Vector3 velocity = Travel * (Mathf.PI / (2f * Duration));
                Vector3 shader = velocity * (0.63661977f * Duration) * (Mathf.Sin(t * 1.5707963f / Duration) - 1f);
                AssertNear(shader, PrismContactGlide.OffsetAt(Travel, t, Duration));
            }
        }

        [Test]
        public void TheGlide_OnlyEverClosesOnTheTransform()
        {
            float last = float.MaxValue;
            for (int i = 0; i <= 50; i++)
            {
                float left = PrismContactGlide.OffsetAt(Travel, Duration * i / 50f, Duration).magnitude;
                Assert.LessOrEqual(left, last + 1e-5f, $"step {i}");
                last = left;
            }
        }

        [Test]
        public void ANoLengthGlide_IsNoOffset()
        {
            AssertNear(Vector3.zero, PrismContactGlide.OffsetAt(Travel, 0.1f, 0f));
        }

        [Test]
        public void TheDriver_WithNothingGliding_DoesNothing()
        {
            PrismContactGlide.EndAll();
            PrismContactGlide.Tick(123f);
            Assert.AreEqual(0, PrismContactGlide.GlidingCount);
        }

        static void AssertNear(Vector3 want, Vector3 got) =>
            Assert.Less((want - got).magnitude, 1e-4f, $"want {want}, got {got}");
    }
}
#endif
