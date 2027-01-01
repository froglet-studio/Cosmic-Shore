using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>How a Hotseat AI flies (HOTSEAT.md): it meets the nucleus, brakes in time and rides along.</summary>
    public class HotseatFlightTests
    {
        static Vector3 Circling(float t) => Quaternion.Euler(0f, 6f * t, 0f) * Vector3.forward * 1000f;   // about 105 a second

        [Test]
        public void AShipTheNucleusOutruns_CutsAcrossToMeetIt()
        {
            var start = new Vector3(0f, 0f, -200f);
            float t = HotseatFlight.MeetIn(start, Circling, 40f, 200f, 90f);
            Assert.Less(t, 30f, "chasing it round the loop would never end");
            Assert.LessOrEqual(Vector3.Distance(start, Circling(t)) - 200f, 40f * t + 0.01f, "it can be there by then");
        }

        [Test]
        public void AFastShipTakesAShortLead() =>
            Assert.Less(HotseatFlight.MeetIn(new Vector3(0f, 0f, 500f), Circling, 400f, 100f, 90f), 2f);

        [Test]
        public void TheApproachCanAlwaysBrakeToTheNucleusSpeed([Values(40f, 90f, 400f)] float brake)
        {
            float distance = 3000f, speed = HotseatFlight.ApproachSpeed(distance, 260f, 0f, brake);
            while (speed > 1f)
            {
                speed -= brake * 0.01f;
                distance -= speed * 0.01f;
            }
            Assert.GreaterOrEqual(distance, 255f);
        }

        [Test]
        public void InsideItRidesAlong_AndPullsBackToItsSpot()
        {
            var drift = new Vector3(80f, 0f, 0f);
            Assert.AreEqual(drift, HotseatFlight.HoldVelocity(Vector3.zero, Vector3.zero, drift, 0.6f));
            Assert.Greater(HotseatFlight.HoldVelocity(Vector3.zero, Vector3.up * 100f, drift, 0.6f).y, 0f);
        }
    }
}
