#if UNITY_EDITOR
using CosmicShore.Gameplay;
using NUnit.Framework;

namespace CosmicShore.Tests
{
    /// <summary>
    /// A person's dart button on the Goby (<see cref="GobyDartPress"/>, 2026-11-30): no press is lost to the cooldown.
    /// Shombith's six Perch Run flights (2026-11-26, fun card "weakest Verb") let go of 15 of 82 presses while the dart
    /// recovered, on average 0.5 s before it was ready, and each did nothing. Pure, so no scene is needed.
    /// </summary>
    [TestFixture]
    public class GobyDartPressTests
    {
        // the shipped dart (GobyPistolConfig.asset): 140 u untouched, 600 u after a 0.8 s hold
        const float Min = 140f, Max = 600f, Charge = 0.8f, Dt = 0.02f;

        static float Run(ref GobyDartPress press, float seconds, bool held, bool ready)
        {
            float fired = 0f;
            for (float t = 0f; t < seconds - 1e-4f; t += Dt)
            {
                float f = press.Step(Dt, held, ready, Min, Max, Charge);
                if (f > 0f) { Assert.AreEqual(0f, fired, "one press fired twice"); fired = f; }
            }
            return fired;
        }

        [Test]
        public void A_press_while_ready_fires_on_release_at_the_held_length()
        {
            var press = new GobyDartPress();
            Assert.AreEqual(0f, Run(ref press, 0.4f, held: true, ready: true), "nothing fires while the button is down");
            float fired = Run(ref press, Dt, held: false, ready: true);
            Assert.AreEqual(GobyDartPress.LengthFor(0.4f, Min, Max, Charge), fired, 1f, "a 0.4 s hold is half the range");
        }

        [Test]
        public void A_tap_let_go_during_the_cooldown_fires_the_moment_the_dart_is_ready()
        {
            var press = new GobyDartPress();
            Run(ref press, 0.36f, held: true, ready: false);                       // his mean hold
            Assert.AreEqual(0f, Run(ref press, 0.5f, held: false, ready: false), "nothing fires before ready");
            Assert.IsTrue(press.Queued, "the let-go press waits for the dart");
            float fired = Run(ref press, Dt, held: false, ready: true);
            Assert.AreEqual(GobyDartPress.LengthFor(0.36f, Min, Max, Charge), fired, 1f, "at the length the hold charged");
            Assert.IsFalse(press.Queued);
        }

        [Test]
        public void The_charge_runs_from_the_press_not_from_ready()
        {
            var press = new GobyDartPress();
            Run(ref press, Charge, held: true, ready: false);
            Assert.AreEqual(1f, press.Charge01(Charge), 0.03f, "a full hold through the cooldown is a full charge");
            Assert.AreEqual(Max, Run(ref press, Dt, held: false, ready: true), 1f);
        }

        [Test]
        public void A_new_press_replaces_a_dart_still_waiting()
        {
            var press = new GobyDartPress();
            Run(ref press, Charge, held: true, ready: false);
            Run(ref press, 0.1f, held: false, ready: false);                       // a full dart queued
            Run(ref press, 0.1f, held: true, ready: false);                        // pressed again: choosing anew
            Assert.IsFalse(press.Queued);
            float fired = Run(ref press, Dt, held: false, ready: true);
            Assert.Less(fired, 300f, "the second, short press is the one that fires");
        }

        [Test]
        public void Nothing_fires_without_a_press_and_a_clear_forgets_it()
        {
            var press = new GobyDartPress();
            Assert.AreEqual(0f, Run(ref press, 1f, held: false, ready: true));
            Run(ref press, 0.3f, held: true, ready: false);
            Run(ref press, Dt, held: false, ready: false);
            press.Clear();
            Assert.AreEqual(0f, Run(ref press, Dt, held: false, ready: true), "a seat swap drops a waiting dart");
            Assert.AreEqual(0f, press.Charge01(Charge));
        }
    }
}
#endif
