#if UNITY_EDITOR
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The decisions of Corona's AI (<see cref="CoronaStingerPlan"/>) a playtest would argue about: when it leaves the
    /// crystal for a rival, which rival it can really meet, and when it turns back in.
    /// </summary>
    public class CoronaStingerPlanTests
    {
        const float Cruise = 170f, TurnRadius = 152f, Touch = 18f;

        [Test]
        public void Plants_only_with_a_bomb_and_never_while_breaking_off()
        {
            Assert.IsTrue(CoronaStingerPlan.MayPlant(1, 0, 2, 2f, -1f, 6f, false));
            Assert.IsFalse(CoronaStingerPlan.MayPlant(0, 0, 2, 2f, -1f, 6f, false));
            Assert.IsFalse(CoronaStingerPlan.MayPlant(1, 0, 2, 2f, -1f, 6f, true));
            Assert.IsFalse(CoronaStingerPlan.MayPlant(1, 0, 0, 2f, -1f, 6f, false));
        }

        [Test]
        public void The_cash_count_is_reachable_with_the_rivals_there_are()
        {
            // Asked to wait for three bombs with two rivals, it cashes at two.
            Assert.IsTrue(CoronaStingerPlan.MayPlant(1, 1, 2, 3f, 15f, 6f, false));
            Assert.IsFalse(CoronaStingerPlan.MayPlant(1, 2, 2, 3f, 15f, 6f, false));
            Assert.IsFalse(CoronaStingerPlan.MayPlant(1, 1, 1, 3f, 15f, 6f, false));
        }

        [Test]
        public void A_short_fuse_ends_the_planting()
        {
            Assert.IsTrue(CoronaStingerPlan.MayPlant(1, 1, 2, 2f, 6.5f, 6f, false));
            Assert.IsFalse(CoronaStingerPlan.MayPlant(1, 1, 2, 2f, 5.5f, 6f, false));
        }

        [Test]
        public void An_even_race_never_catches_a_rival_flying_away()
        {
            Assert.IsFalse(CoronaStingerPlan.TryIntercept(Vector3.forward * 60f, Vector3.forward * Cruise, Cruise, 60f, out _));
            Assert.IsFalse(CoronaStingerPlan.TryIntercept(Vector3.forward * 60f, Vector3.forward * (Cruise + 20f), Cruise,
                                                          60f, out _));
        }

        [Test]
        public void A_head_on_rival_is_met_halfway()
        {
            Assert.IsTrue(CoronaStingerPlan.TryIntercept(Vector3.forward * 340f, Vector3.back * Cruise, Cruise, 1.5f,
                                                         out float seconds));
            Assert.AreEqual(1f, seconds, 1e-3f);
            Assert.IsFalse(CoronaStingerPlan.TryIntercept(Vector3.forward * 340f, Vector3.back * Cruise, Cruise, 0.9f, out _));
        }

        [Test]
        public void The_meeting_point_is_where_both_arrive_together()
        {
            Vector3 to = new Vector3(120f, 30f, 200f), velocity = new Vector3(-140f, 0f, 20f);
            Assert.IsTrue(CoronaStingerPlan.TryIntercept(to, velocity, Cruise, 5f, out float seconds));
            Assert.AreEqual(Cruise * seconds, (to + velocity * seconds).magnitude, 0.05f);
        }

        [Test]
        public void Runs_out_only_once_the_crystal_is_behind_and_out_of_reach()
        {
            Assert.IsFalse(CoronaStingerPlan.ShouldRunOut(Vector3.forward * 100f, Vector3.forward, TurnRadius, Touch));
            Assert.IsTrue(CoronaStingerPlan.ShouldRunOut(new Vector3(80f, 0f, -20f), Vector3.forward, TurnRadius, Touch));
            // Two turning circles off, any heading reaches it.
            Assert.IsFalse(CoronaStingerPlan.ShouldRunOut(Vector3.right * 2f * TurnRadius, Vector3.forward, TurnRadius, Touch));
        }

        [Test]
        public void Comes_in_with_a_run_up_and_when_the_silence_will_be_over()
        {
            Assert.IsFalse(CoronaStingerPlan.ShouldComeIn(200f, 289f, 426f, TurnRadius, Cruise, 0f));
            Assert.IsTrue(CoronaStingerPlan.ShouldComeIn(300f, 289f, 426f, TurnRadius, Cruise, 0f));
            Assert.IsFalse(CoronaStingerPlan.ShouldComeIn(300f, 289f, 426f, TurnRadius, Cruise, 7f));
            Assert.IsTrue(CoronaStingerPlan.ShouldComeIn(300f, 289f, 426f, TurnRadius, Cruise, 3f));
            Assert.IsTrue(CoronaStingerPlan.ShouldComeIn(430f, 289f, 426f, TurnRadius, Cruise, 8f));   // never further
        }

        [Test]
        public void The_entry_point_is_on_the_near_side_of_the_shell()
        {
            Assert.IsTrue(CoronaStingerPlan.TryEntryPoint(Vector3.back * 400f, Vector3.zero, 190f, out Vector3 point));
            Assert.AreEqual(0f, (point - Vector3.back * 190f).magnitude, 1e-2f);
            Assert.IsFalse(CoronaStingerPlan.TryEntryPoint(Vector3.back * 100f, Vector3.zero, 190f, out _));   // already inside
            Assert.IsFalse(CoronaStingerPlan.TryEntryPoint(Vector3.back * 400f, Vector3.back * 300f, 190f, out _));   // stops short
        }
    }
}
#endif
