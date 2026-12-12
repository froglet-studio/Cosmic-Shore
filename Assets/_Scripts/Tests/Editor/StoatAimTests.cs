using System.IO;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Stoat's placed hole (Yash, 2026-12-10, <c>Docs/Stoat/CONTROLS_PLAN.md</c>): the right stick's POSITION is the
    /// reticle's place and letting go returns it to rest; RT places the hole there; the left stick alone flies. The pure arithmetic of
    /// the aim (<see cref="StoatSlingMath.AimTarget"/>, <see cref="StoatSlingMath.AimOffset"/>,
    /// <see cref="StoatSlingMath.AiAim"/>) and the wiring read as text. The swing itself is unchanged by where its hole is
    /// laid: <c>StoatSlingTests</c> still covers it.
    /// </summary>
    [TestFixture]
    public class StoatAimTests
    {
        const string Exec = "Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatSlingExecutor.cs";
        const float Ahead = 100f, SideMax = 60f, MinSide = 20f;

        static string Read(string path)
        {
            Assert.IsTrue(File.Exists(path), $"{path} is missing.");
            return File.ReadAllText(path).Replace("\r\n", "\n");
        }

        static Vector3 Offset(Vector2 aim, float reach = 1f) =>
            StoatSlingMath.AimOffset(aim, Vector3.right, Vector3.up, Ahead, SideMax, reach);

        // The shipped swing (StoatSlingConfig.asset): what the reticle's forecast flies by.
        static StoatSlingMath.SwingRules Rules => new()
        {
            CatchDegrees = 90f, MinDegrees = 15f, MaxDegrees = 180f, DegreesPerSecond = 360f,
            Straighten = 0.9f, FullBalance = 0.5f, PresenceReach = 2f, EaseSeconds = 0.2f, HoldGain = 3f,
            Rule = StoatSlingMath.SwimRule.BothPull,
        };

        // The reticle's forecast for ONE hole placed with the right stick at `aim`, flown from the origin along +z.
        static StoatSlingMath.SwingForecast Forecast(Vector2 aim, float squeeze, float fullTilt = 0.5f)
        {
            var offset = Offset(aim);
            var pull = new StoatSlingMath.SwingPull
            {
                Up = true, Reach = 70f, Straight = StoatSlingMath.AimStraight(offset, SideMax, 1f, fullTilt),
            };
            var points = new Vector3[400];
            StoatSlingMath.PredictSwing(Vector3.zero, Vector3.forward, Vector3.up, Vector3.zero, offset, pull, Vector3.zero,
                default, squeeze, squeeze, 60f, Rules, 0.02f, 4f, 0.6f, points, out var forecast);
            return forecast;
        }

        // ------------------------------------------------------------------ the stick's position is the reticle's place

        [Test]
        public void AimTarget_TheSticksPositionIsTheReticlesPlace_AndLettingGoIsRest()
        {
            // Yash, 2026-12-10: POSITION, not rate. "Letting go of the stick returns the reticle to rest."
            Assert.AreEqual(Vector2.zero, StoatSlingMath.AimTarget(Vector2.zero, 0.15f), "a stick at rest: the rest place");
            Assert.AreEqual(Vector2.zero, StoatSlingMath.AimTarget(new Vector2(0.1f, 0.1f), 0.15f), "inside the dead zone: rest");
            Assert.AreEqual(Vector2.right, StoatSlingMath.AimTarget(Vector2.right, 0.15f), "full right: the rim");
            // The dead zone's edge is the centre, so the reticle leaves rest without a jump.
            Assert.AreEqual(0f, StoatSlingMath.AimTarget(new Vector2(0.1501f, 0f), 0.15f).x, 1e-3f);
            Assert.AreEqual(0.5f, StoatSlingMath.AimTarget(new Vector2(0.575f, 0f), 0.15f).x, 1e-5f, "half way past the dead zone");
            // The direction is the stick's; a diagonal past the rim stops on it.
            var diagonal = StoatSlingMath.AimTarget(new Vector2(1f, 1f), 0.15f);
            Assert.AreEqual(1f, diagonal.magnitude, 1e-5f);
            Assert.AreEqual(diagonal.x, diagonal.y, 1e-6f);
            // No memory: the same stick is the same place, whatever came before.
            Assert.AreEqual(StoatSlingMath.AimTarget(new Vector2(-0.4f, 0.6f), 0.15f), StoatSlingMath.AimTarget(new Vector2(-0.4f, 0.6f), 0.15f));
        }

        [Test]
        public void FeelPass_ASmallTiltIsASmallBend_AndFullTiltStillReachesTheMost()
        {
            // Yash, 2026-12-10, after flying the aimed hole: "very uncontrollable, all the time its getting over aimed".
            // The shipped feel numbers (StoatSlingConfig.asset): dead zone 0.2, curve 1.5, 40 u at the rim, the whole turn
            // only at full tilt, a tapped hole 0.3 of the trigger's range.
            const float dead = 0.2f, curve = 1.5f, side = 35f, fullTilt = 1f, tap = 0.3f;
            Assert.AreEqual(Vector2.zero, StoatSlingMath.AimTarget(new Vector2(0.19f, 0f), dead, curve), "a resting thumb aims nothing");
            Assert.AreEqual(1f, StoatSlingMath.AimTarget(Vector2.right, dead, curve).x, 1e-5f, "full tilt is still the rim");
            Assert.AreEqual(Mathf.Pow(0.5f, 1.5f), StoatSlingMath.AimTarget(new Vector2(0.6f, 0f), dead, curve).x, 1e-5f,
                "half way past the dead zone is 35% of the way out");
            Assert.AreEqual(StoatSlingMath.AimTarget(new Vector2(0.3f, -0.5f), dead), StoatSlingMath.AimTarget(new Vector2(0.3f, -0.5f), dead, 1f),
                "curve 1 is the plain stick");
            // It only ever grows with the tilt, and never jumps (the dead zone's edge included).
            float last = 0f;
            for (float x = 0f; x <= 1f; x += 0.002f)
            {
                float here = StoatSlingMath.AimTarget(new Vector2(x, 0f), dead, curve).x;
                Assert.GreaterOrEqual(here, last - 1e-6f, $"the reticle went back at stick {x}");
                Assert.LessOrEqual(here - last, 0.005f, $"a jump at stick {x}");
                last = here;
            }

            // The bend a TAPPED hole gives at a raw stick tilt, degrees: the trigger's turn (or the tilt's own, tiltTurn) x
            // how far off straight it was aimed (StoatSlingMath.AimedTurnDegrees).
            float Bend(float raw, float deadZone, float power, float sideMax, float full, float squeeze, float tiltTurn = 0f)
            {
                var offset = StoatSlingMath.AimOffset(StoatSlingMath.AimTarget(new Vector2(raw, 0f), deadZone, power), Vector3.right, Vector3.up,
                    Ahead, sideMax, 1f);
                return StoatSlingMath.AimedTurnDegrees(squeeze, StoatSlingMath.AimStraight(offset, sideMax, 1f, full), tiltTurn, 15f, 180f);
            }
            Assert.AreEqual(0f, Bend(0f, dead, curve, side, fullTilt, tap, 1f), 1e-4f, "hands off: straight on");
            Assert.AreEqual(64.5f, Bend(1f, dead, curve, side, fullTilt, tap), 1e-3f, "the trigger alone: full tilt, a tap (the feel pass)");
            Assert.AreEqual(180f, Bend(1f, dead, curve, side, fullTilt, tap, 1f), 1e-3f, "the tilt's own turn: full tilt, a tap, 180 degrees");
            Assert.AreEqual(180f, Bend(1f, dead, curve, side, fullTilt, 1f), 1e-3f, "full tilt and the trigger all the way: still the full turn");
            // Before (dead zone 0.15, no curve, 60 u, the whole turn from half tilt, a tap 0.5): 0.3 of the stick was
            // already 34 degrees, half of it 80. Now 3 and 15: the tilt's own turn is under a tap's there, so it adds nothing.
            foreach (float raw in new[] { 0.3f, 0.5f })
            {
                float before = Bend(raw, 0.15f, 1f, 60f, 0.5f, 0.5f), now = Bend(raw, dead, curve, side, fullTilt, tap, 1f);
                Assert.Less(now, before / 2f, $"stick {raw}: {now:F1} against {before:F1} degrees");
                Assert.AreEqual(Bend(raw, dead, curve, side, fullTilt, tap), now, 1e-4f, $"stick {raw}: the small tilts are the feel pass's");
            }
            Assert.Less(Bend(0.5f, dead, curve, side, fullTilt, tap, 1f), 16f, "half the stick is a gentle bend");

            var asset = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            foreach (var row in new[] { "aimDeadZone: 0.2\n", "aimCurve: 1.5\n", "aimSideMax: 35\n", "aimAhead: 85\n", "aimBendFullTilt: 1\n", "tiltTurnShare: 1\n", "placedSqueeze: 0.3\n" })
                StringAssert.Contains("  " + row, asset);
            // The pace: a laid hole flies the hull at x1.6 and a swing at x2.53 of a 42 u/s cruise (x1.86 and x3.13 of 48 before).
            StringAssert.Contains("  catchWarpShare: 0.8\n", asset);
            StringAssert.Contains("  DefaultThrottleScaler: 42\n", Read("Assets/_Prefabs/Spacevessels/Stoat.prefab"));
        }

        [Test]
        public void TheStraightSlingshot_SpeedsUpIntoTheHole_AndTheBentSwingsAreLeftAlone()
        {
            // Yash, 2026-12-10: "Going straight through black hole to slingshot forward is very slow, no acceleration at
            // all, we need to increase speed by 30 percent." Before, a hole on the flight line gave only the laid hole's
            // warp (x1.6 of a 42 u/s cruise = 67 u/s), all of it within 0.15 s of the press and nothing at the hole.
            // Yash, 2026-12-12: "the forward slingshot need to be more fast, by 20%": 0.3 -> 0.56 (1.3 x 1.2 = 1.56).
            // Yash, 2026-12-12 again (the chase camera's brief): 10% faster still, 1.56 x 1.1 = 1.716 -> 0.72.
            const float bonus = 0.72f, ahead = 85f, cruise = 42f;
            float laid = 1f + (2.2f - 1f) * 0.5f, swing = 2.2f * 1.15f;
            Assert.AreEqual(0f, StoatSlingMath.StraightPassBonus(1f, ahead, ahead, bonus), 1e-6f, "at the press: the laid hole's warp, no more");
            Assert.AreEqual(0.36f, StoatSlingMath.StraightPassBonus(1f, ahead / 2f, ahead, bonus), 1e-6f, "half way: half of it");
            Assert.AreEqual(bonus, StoatSlingMath.StraightPassBonus(1f, 0f, ahead, bonus), 1e-6f, "at the hole: all of it");
            float last = -1f;
            for (float d = ahead; d >= 0f; d -= 1f)
            {
                float here = StoatSlingMath.StraightPassBonus(1f, d, ahead, bonus);
                Assert.Greater(here, last, "it only ever speeds up on the way in");
                last = here;
            }
            // The exit: about 10% faster than the 105 u/s of 0.56, and now faster than a turning swing (106), which Yash accepts.
            float exit = cruise * laid * (1f + bonus);
            Assert.AreEqual(115.584f, exit, 0.01f);
            Assert.AreEqual(1.1f, exit / 104.832f, 0.005f, "10 percent more than the 105 u/s of the 0.56 pass");
            Assert.AreEqual(1.72f, exit / (cruise * laid), 1e-5f, "the laid hole's warp and 72 percent more");
            Assert.Greater(exit, cruise * swing, "the straight slingshot is now the fastest thing the Stoat does (Yash, 2026-12-12)");
            // Only a hole aimed straight: full tilt (Straight 0) and every autopilot's hole (laid with Straight 0) get none.
            Assert.AreEqual(0f, StoatSlingMath.StraightPassBonus(0f, 0f, ahead, bonus), 1e-6f);
            Assert.AreEqual(0.36f, StoatSlingMath.StraightPassBonus(0.5f, 0f, ahead, bonus), 1e-6f, "a part tilt: its straight share");
            Assert.AreEqual(0f, StoatSlingMath.StraightPassBonus(1f, 200f, ahead, bonus), 1e-6f, "flown away from it: nothing");
            Assert.AreEqual(0f, StoatSlingMath.StraightPassBonus(1f, 0f, 0f, bonus), 1e-6f, "no distance to ramp over");

            StringAssert.Contains("  straightPassBonus: 0.72\n", Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset"));
            string exec = Read(Exec);
            StringAssert.Contains("if (_swing[i].Up && !_swing[i].Passed && !_swing[i].Pull.Pulling)", exec, "only a hole still ahead and not yet swinging you");
            StringAssert.Contains("LaidDistance = (at - hull.position).magnitude,", exec);
            StringAssert.Contains("(1f + (swingTop - 1f) * sc.PressWarpShare) * (1f + _sling.StraightPassBonus)",
                Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatPathfinderExecutor.cs"),
                "the one writer of the clock multiplies it into the laid hole's warp only");
        }

        [Test]
        public void TheLeftStick_CorrectsASwing_Smoothly()
        {
            // Yash, 2026-12-12: "if we are rotating leftwards using a blackhole, and we feel we will rotate too much, we can
            // push our left-thumbstick towards right side ... I dont want snappy, jaggery experience".
            // Stronger the same day ("I can't stop earlier, it still turns me lot more than I want to"): cut 0.3 -> 1, ease
            // 0.18 -> 0.12, curve 0.6 -> 0.45, and the turn's tail after the throw is cut too.
            const float dead = 0.1f, curve = 0.45f, cut = 1f, add = 0.15f, ease = 0.12f, tailCut = 0.6f;
            // A hole on the right turns the hull about +up. The stick's yaw is about the same axis: right is with, left against.
            var swing = Vector3.up;
            Assert.AreEqual(1f, StoatSlingMath.SwingCorrectTarget(Vector3.up, swing, dead, curve), 1e-5f, "full stick into the turn");
            Assert.AreEqual(-1f, StoatSlingMath.SwingCorrectTarget(Vector3.down, swing, dead, curve), 1e-5f, "full stick against it");
            Assert.AreEqual(0f, StoatSlingMath.SwingCorrectTarget(Vector3.right, swing, dead, curve), 1e-5f, "up or down out of the swing's plane is plain steering");
            Assert.AreEqual(0f, StoatSlingMath.SwingCorrectTarget(Vector3.down * 0.08f, swing, dead, curve), 1e-5f, "a resting thumb corrects nothing");
            // A half push reads 0.29 on the eased stick; the curve gives it a fair share.
            float half = StoatSlingMath.SwingCorrectTarget(Vector3.down * 0.29f, swing, dead, curve);
            Assert.That(half, Is.InRange(-0.55f, -0.45f));
            float last = 0f;
            for (float push = 0f; push <= 1f; push += 0.05f)
            {
                float here = -StoatSlingMath.SwingCorrectTarget(Vector3.down * push, swing, dead, curve);
                Assert.GreaterOrEqual(here, last, "a harder push never corrects less");
                last = here;
            }

            // Smooth: a full jab moves the correction a little each frame, most of the way in the ease time, and never past it.
            float one = StoatSlingMath.EaseCorrect(0f, -1f, 1f / 60f, ease);
            Assert.That(one, Is.InRange(-0.15f, -0.1f), "one frame of a full jab");
            Assert.Less(180f - StoatSlingMath.SwingCorrectWant(180f, one, cut, add), 25f, "so one frame takes under 25 degrees off a full turn");
            float c = 0f;
            for (int f = 0; f < 7; f++) c = StoatSlingMath.EaseCorrect(c, -1f, 1f / 60f, ease);
            Assert.That(c, Is.InRange(-0.68f, -0.58f), "about two thirds after the ease time");
            for (int f = 0; f < 120; f++) c = StoatSlingMath.EaseCorrect(c, -1f, 1f / 60f, ease);
            Assert.AreEqual(-1f, c, 1e-3f);
            Assert.GreaterOrEqual(c, -1f);
            Assert.AreEqual(-1f, StoatSlingMath.EaseCorrect(0f, -1f, 1f / 60f, 0f), 1e-6f, "0 seconds: no ease");

            // What it does to the hole's turn.
            Assert.AreEqual(180f, StoatSlingMath.SwingCorrectWant(180f, 0f, cut, add), 1e-4f, "hands off: the swing as it was");
            Assert.AreEqual(0f, StoatSlingMath.SwingCorrectWant(180f, -1f, cut, add), 1e-3f, "full against, held: the hole lets go now, wherever the swing is");
            Assert.AreEqual(90f, StoatSlingMath.SwingCorrectWant(180f, -0.5f, cut, add), 1e-3f, "half the correction: half the turn");
            // The turn's tail after the throw: 0.2 s hands off, 0.08 s under a full counter-push, untouched by a push with it.
            Assert.AreEqual(0.2f, StoatSlingMath.CorrectedTailSeconds(0.2f, 0f, tailCut), 1e-6f);
            Assert.AreEqual(0.08f, StoatSlingMath.CorrectedTailSeconds(0.2f, -1f, tailCut), 1e-6f);
            Assert.AreEqual(0.2f, StoatSlingMath.CorrectedTailSeconds(0.2f, 1f, tailCut), 1e-6f);
            Assert.AreEqual(207f, StoatSlingMath.SwingCorrectWant(180f, 1f, cut, add), 1e-3f, "full with: a little more");
            Assert.AreEqual(0f, StoatSlingMath.SwingCorrectWant(0f, -1f, cut, add), 1e-6f, "a straight slingshot stays straight");
            // With the stick's own turn against the pull (48 x swingSteerGain 1.25 = 60 of the pull's 174 degrees a second),
            // which alone left 65% of the turn.
            const float pull = 42f * 2.53f / 35f * Mathf.Rad2Deg, stick = 48f * 1.25f;
            Assert.That((pull - stick) / pull, Is.InRange(0.63f, 0.68f));

            string asset = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            foreach (var row in new[] { "  swingCorrectCut: 1\n", "  swingCorrectTailCut: 0.6\n", "  swingCorrectAdd: 0.15\n", "  swingCorrectEaseSeconds: 0.12\n",
                         "  swingCorrectDeadZone: 0.1\n", "  swingCorrectCurve: 0.45\n" })
                StringAssert.Contains(row, asset);
            string exec = Read(Exec);
            StringAssert.Contains("if (!autopilot)", exec, "an AI's swing is never corrected");
            StringAssert.Contains("_correct = StoatSlingMath.EaseCorrect(_correct, SwingCorrectTarget(hull, left, right), dt, config.SwingCorrectEaseSeconds * _correctScale);", exec);
            StringAssert.Contains("ease = StoatSlingMath.CorrectedTailSeconds(ease, _correct, config.SwingCorrectTailCut, _correctScale);", exec);
            StringAssert.Contains("hull.TransformDirection(_pathfinder.StickTurnAxis()), swing.normalized,", exec, "the stick's turn is read where the hull's steering reads it");
            StringAssert.Contains("_passPulled = _passSeconds = _pairPush = _correct = 0f;", exec, "every swing starts uncorrected and eases in");
        }

        // One 180 degree swing at `rate` degrees a second, a full counter-push from the moment the hole has pulled 90: the
        // degrees the hull still turns after the push. The executor's own steps (StepPull, StepTurnTail), without the stick's
        // separate steering. reference 0 = the correction before it followed the turn rate.
        static float TurnAfterACounterPush(float rate, float reference, float rateCut)
        {
            const float want = 180f, cut = 1f, tailCut = 0.6f, correctEase = 0.12f, swingEase = 0.2f, dt = 1f / 240f;
            float scale = StoatSlingMath.SwingCorrectRateScale(rate, reference);
            float correct = 0f, pulled = 0f, hull = 0f, atPush = -1f;
            var turn = Vector3.zero;
            for (int guard = 0; guard < 100000; guard++)
            {
                bool pushing = pulled >= 90f;
                if (pushing && atPush < 0f) atPush = hull;
                correct = StoatSlingMath.EaseCorrect(correct, pushing ? -1f : 0f, dt, correctEase * scale);
                if (pulled >= StoatSlingMath.SwingCorrectWant(want, correct, cut, 0.15f)) break;
                turn = StoatSlingMath.EaseTurn(turn, Vector3.up * rate * StoatSlingMath.SwingCorrectTurnShare(correct, rateCut), dt,
                    StoatSlingMath.CorrectedTailSeconds(swingEase, correct, tailCut, scale));
                pulled += rate * dt;
                hull += turn.magnitude * dt;
            }
            for (int guard = 0; guard < 100000 && turn.magnitude > 0.1f; guard++)
            {
                correct = StoatSlingMath.EaseCorrect(correct, -1f, dt, correctEase * scale);
                turn = StoatSlingMath.EaseTurn(turn, Vector3.zero, dt, StoatSlingMath.CorrectedTailSeconds(swingEase, correct, tailCut, scale));
                hull += turn.magnitude * dt;
            }
            return hull - atPush;
        }

        [Test]
        public void ACounterPush_StopsTheTurnInTheSameAngle_AtAnyTurnSpeed()
        {
            // Yash, 2026-12-12: "still it is hard to recorrect direction during a high speed turn, we need to be able to
            // redirect correctly during any turn speeds". The correction's times were fixed in seconds, so the degrees the
            // hull ran on after a push grew with the swing's turn rate.
            const float slow = 60f, normal = 174f, top = 180f, reference = 100f, rateCut = 0.5f;
            float slowBefore = TurnAfterACounterPush(slow, 0f, 0f), normalBefore = TurnAfterACounterPush(normal, 0f, 0f);
            Assert.Greater(normalBefore, 2f * slowBefore, "before: a fast swing ran on more than twice as far as a slow one");
            Assert.That(normalBefore, Is.InRange(28f, 40f));

            float s = TurnAfterACounterPush(slow, reference, rateCut), n = TurnAfterACounterPush(normal, reference, rateCut),
                t = TurnAfterACounterPush(top, reference, rateCut);
            Assert.AreEqual(n, s, 4f, "slow and normal: the same angle");
            Assert.AreEqual(n, t, 1f, "normal and top: the same angle");
            Assert.Less(n, 0.65f * normalBefore, "and a fast swing stops in far fewer degrees than it did");
            Assert.That(n, Is.InRange(14f, 24f));

            // The pieces.
            Assert.AreEqual(1f, StoatSlingMath.SwingCorrectRateScale(100f, reference), 1e-6f, "at the reference rate the times are as written");
            Assert.AreEqual(100f / 174f, StoatSlingMath.SwingCorrectRateScale(174f, reference), 1e-5f, "a fast swing: shorter");
            Assert.AreEqual(100f / 60f, StoatSlingMath.SwingCorrectRateScale(60f, reference), 1e-5f, "a slow swing: longer, the same angle");
            Assert.AreEqual(2f, StoatSlingMath.SwingCorrectRateScale(10f, reference), 1e-6f, "held to 2");
            Assert.AreEqual(0.25f, StoatSlingMath.SwingCorrectRateScale(1000f, reference), 1e-6f, "and to a quarter");
            Assert.AreEqual(1f, StoatSlingMath.SwingCorrectRateScale(174f, 0f), 1e-6f, "0 = off");
            Assert.AreEqual(1f, StoatSlingMath.SwingCorrectTurnShare(0f, rateCut), 1e-6f, "hands off: the swing's whole rate");
            Assert.AreEqual(0.5f, StoatSlingMath.SwingCorrectTurnShare(-1f, rateCut), 1e-6f, "full against: half of it, at any rate");
            Assert.AreEqual(1f, StoatSlingMath.SwingCorrectTurnShare(1f, rateCut), 1e-6f, "with the turn: not slowed");
            Assert.AreEqual(0.2f, StoatSlingMath.CorrectedTailSeconds(0.2f, 0f, 0.6f, 0.5f), 1e-6f, "hands off: the swing's own ease, at any rate");

            string asset = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            StringAssert.Contains("  swingCorrectReferenceRate: 100\n", asset);
            StringAssert.Contains("  swingCorrectRateCut: 0.5\n", asset);
            string exec = Read(Exec);
            StringAssert.Contains("_correctScale = StoatSlingMath.SwingCorrectRateScale(pullRate, config.SwingCorrectReferenceRate);", exec);
            StringAssert.Contains("StoatSlingMath.SwingCorrectTurnShare(_correct, config.SwingCorrectRateCut), dt,", exec);
        }

        [Test]
        public void AFullTurn_IsATighterCircle_AndFinishesInsideTheHolesLife()
        {
            // Yash, 2026-12-10, after flying the feel pass: "make the turn radius and black hole distance little bit less,
            // closer, so we get 180 degree turns easier". The hole is 85 u ahead (100 before) and full tilt is 35 u off the
            // nose (40 before): the swing circles the hole at the distance it passes it, so that is the turn's radius.
            const float ahead = 85f, radius = 35f, cruise = 42f, cap = 180f, life = 4f;
            float laid = cruise * (1f + (2.2f - 1f) * 0.5f), swing = cruise * 2.2f * 1.15f;   // the warp once laid, and in the swing
            float rate = StoatSlingMath.SwingRate(swing, radius, cap);
            Assert.Less(rate, cap, "under the turn cap, so the hole stays the centre of the circle");
            Assert.Greater(rate, StoatSlingMath.SwingRate(swing, 40f, cap), "it turns faster than on the 40 u circle");
            float seconds = ahead / laid + 180f / rate;
            Assert.Less(seconds, life, "placed, reached and turned right round before the hole's life is over");
            Assert.Less(seconds, 100f / laid + 180f / StoatSlingMath.SwingRate(swing, 40f, cap), "sooner than before");
            // The reticle sweeps the same share of the view: 35 / 85 against 40 / 100.
            Assert.AreEqual(Mathf.Atan2(40f, 100f), Mathf.Atan2(radius, ahead), 0.02f);
            // At rest the hole is still on the nose line and asks no turn: the forward slingshot.
            var rest = StoatSlingMath.AimOffset(Vector2.zero, Vector3.right, Vector3.up, ahead, radius, 1f);
            Assert.AreEqual(new Vector3(0f, 0f, ahead), rest);
            Assert.AreEqual(1f, StoatSlingMath.AimStraight(rest, radius, 1f, 1f), 1e-6f);
        }

        [Test]
        public void AimEase_FollowsTheStick_ReturnsToRest_TheSameAtAnyFrameRate()
        {
            Assert.AreEqual(Vector2.right, StoatSlingMath.AimEase(Vector2.zero, Vector2.right, 0.02f, 0f), "0 seconds: at once");
            // One ease time closes 63 % of the gap.
            Assert.AreEqual(1f - Mathf.Exp(-1f), StoatSlingMath.AimEase(Vector2.zero, Vector2.right, 0.08f, 0.08f).x, 1e-5f);
            // Let go: it comes back to rest and is all but there after a few return times.
            var aim = new Vector2(0.8f, -0.6f);
            for (int i = 0; i < 60; i++) aim = StoatSlingMath.AimEase(aim, Vector2.zero, 1f / 60f, 0.15f);
            Assert.Less(aim.magnitude, 0.01f, "a second after letting go the reticle is at rest");
            // 30 fps and 120 fps land in the same place.
            Vector2 slow = Vector2.zero, fast = Vector2.zero;
            for (int i = 0; i < 6; i++) slow = StoatSlingMath.AimEase(slow, Vector2.up, 1f / 30f, 0.08f);
            for (int i = 0; i < 24; i++) fast = StoatSlingMath.AimEase(fast, Vector2.up, 1f / 120f, 0.08f);
            Assert.AreEqual(slow.y, fast.y, 1e-4f);
            // Never past the target, so never off the disc.
            Assert.LessOrEqual(StoatSlingMath.AimEase(Vector2.zero, Vector2.right, 5f, 0.08f).x, 1f);
        }

        [Test]
        public void TheReticle_IsPosition_NotRate_AndATouchHoldKeepsItsPlaceForTheLift()
        {
            string exec = Read(Exec);
            StringAssert.Contains("var target = StoatSlingMath.AimTarget(input.RightNormalizedJoystickPosition, config.AimDeadZone, config.AimCurve);", exec);
            StringAssert.Contains("atRest ? config.AimReturnSeconds : config.AimEaseSeconds", exec);
            StringAssert.Contains("if (!(atRest && _hold.Holding && _hold.OnLift))", exec, "the lift that places the hole does not recentre it first");
            StringAssert.DoesNotContain("AimStep", exec, "the rate reticle is back");
            string asset = Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset");
            StringAssert.Contains("  aimEaseSeconds: 0.12\n", asset);
            StringAssert.Contains("  aimReturnSeconds: 0.15\n", asset);
            StringAssert.DoesNotContain("aimRate", asset);
        }

        // ------------------------------------------------------------------ where the hole would be laid

        [Test]
        public void AimOffset_AtRestIsOnTheNoseLine_FullRightIsTheMost()
        {
            // Yash, 2026-12-10: "when Right thumbstick is released or untouched ... the ultimate flight path will go
            // forward straight". The rest place is on the flight line, whichever way the stick was last pushed.
            Assert.AreEqual(new Vector3(0f, 0f, Ahead), Offset(Vector2.zero), "at rest: on the nose line, 100 ahead");
            Assert.AreEqual(new Vector3(SideMax, 0f, Ahead), Offset(Vector2.right), "full right");
            Assert.AreEqual(new Vector3(0f, SideMax, Ahead), Offset(Vector2.up), "full up: a hole above");
            Assert.AreEqual(new Vector3(-0.5f * SideMax, 0f, Ahead), Offset(new Vector2(-0.5f, 0f)), "the tilt is the distance");
            // Past the rim is the rim.
            Assert.AreEqual(Offset(new Vector2(1f, 1f).normalized), Offset(new Vector2(4f, 4f)));
        }

        [Test]
        public void AimOffset_LeavesRestWithoutAJump_AlongTheSticksOwnDirection()
        {
            for (float x = -1f; x <= 1f; x += 0.125f)
            for (float y = -1f; y <= 1f; y += 0.125f)
            {
                var p = Offset(new Vector2(x, y));
                Assert.LessOrEqual(new Vector2(p.x, p.y).magnitude, SideMax + 1e-3f);
                Assert.AreEqual(Ahead, p.z, 1e-4f);
            }
            // A small push is a small move off the nose line (no push out to a least side any more).
            var up = Offset(new Vector2(0f, 0.05f));
            Assert.AreEqual(0f, up.x, 1e-4f);
            Assert.AreEqual(0.05f * SideMax, up.y, 1e-4f);
        }

        [Test]
        public void AimOffset_ReadsTheCamerasFrame_UpOnTheStickIsUpOnTheScreen()
        {
            // The camera rolled 30 degrees about the nose: its right and up, in the hull's frame.
            float c = Mathf.Cos(30f * Mathf.Deg2Rad), s = Mathf.Sin(30f * Mathf.Deg2Rad);
            Vector3 camRight = new Vector3(c, s, 0f), camUp = new Vector3(-s, c, 0f);
            var p = StoatSlingMath.AimOffset(Vector2.up, camRight, camUp, Ahead, SideMax, 1f);
            Assert.AreEqual(camUp.x * SideMax, p.x, 1e-4f);
            Assert.AreEqual(camUp.y * SideMax, p.y, 1e-4f);
            Assert.AreEqual(Ahead, p.z, 1e-4f, "the plane's depth is the hull's nose");
            // Rest is the nose line in any frame.
            Assert.AreEqual(new Vector3(0f, 0f, Ahead), StoatSlingMath.AimOffset(Vector2.zero, camRight, camUp, Ahead, SideMax, 1f));
        }

        /// <summary>A rotation of <paramref name="degrees"/> about a unit axis, in managed code (runs outside the editor too).</summary>
        static Quaternion Rot(Vector3 axis, float degrees)
        {
            float half = degrees * Mathf.Deg2Rad * 0.5f, s = Mathf.Sin(half);
            return new Quaternion(axis.x * s, axis.y * s, axis.z * s, Mathf.Cos(half));
        }

        static (string name, Quaternion rot)[] HullPoses() => new[]
        {
            ("heading 0", Rot(Vector3.up, 0f)),
            ("heading 90", Rot(Vector3.up, 90f)),
            ("heading 180", Rot(Vector3.up, 180f)),
            ("half a pitch loop", Rot(Vector3.right, 180f)),
            ("nose straight up", Rot(Vector3.right, -90f)),
            ("just past vertical", Rot(Vector3.right, -91f)),
            ("a full pitch loop", Rot(Vector3.right, 360f)),
            ("rolled 90", Rot(Vector3.forward, 90f)),
            ("rolled 180", Rot(Vector3.forward, 180f)),
            ("a swing's exit", Rot(Vector3.up, 200f) * Rot(Vector3.right, 37f) * Rot(Vector3.forward, 115f)),
        };

        [Test]
        public void TheSameStick_IsTheSamePlaceInTheVesselsFrame_AtAnyHeadingPitchOrRoll()
        {
            // Yash, 2026-12-13: "if we rotate 180 degree ... the input of up points the reticle downward". The view here
            // never moves (it faces world +z, as at heading 0): the worst case for a frame that is not the hull's.
            var view = Rot(Vector3.up, 0f);
            var hullPos = new Vector3(40f, -15f, 220f);
            foreach (var stick in new[] { Vector2.up, Vector2.right, Vector2.down, new Vector2(-0.6f, 0.3f) })
            {
                var first = Offset(stick);
                foreach (var (name, rot) in HullPoses())
                {
                    StoatSlingMath.AimPlaneAxes(StoatSlingMath.AimFrame.Hull, rot, true, view, out var right, out var up);
                    var p = StoatSlingMath.AimOffset(stick, right, up, Ahead, SideMax, 1f);
                    Assert.That(Vector3.Distance(first, p), Is.LessThan(1e-4f), $"{name}, stick {stick}: the same offset in the vessel's frame");
                    // In the world: out along the vessel's own up and right from the point on its nose line.
                    var world = hullPos + rot * p - (hullPos + rot * new Vector3(0f, 0f, Ahead));
                    Assert.AreEqual(stick.y * SideMax, Vector3.Dot(world, rot * Vector3.up), 1e-3f, $"{name}, stick {stick}: stick up is the vessel's up");
                    Assert.AreEqual(stick.x * SideMax, Vector3.Dot(world, rot * Vector3.right), 1e-3f, $"{name}, stick {stick}: stick right is the vessel's right");
                    Assert.AreEqual(0f, Vector3.Dot(world, rot * Vector3.forward), 1e-3f, $"{name}: on the plane across the nose");
                }
            }
        }

        [Test]
        public void TheCamerasFrame_IsWhatFlipped_AndTheShippedSettingIsTheHulls()
        {
            // The bug, kept as a record: a view that still faces the old heading, read from a hull turned round.
            var view = Rot(Vector3.up, 0f);
            StoatSlingMath.AimPlaneAxes(StoatSlingMath.AimFrame.Camera, Rot(Vector3.up, 180f), true, view, out var r, out var u);
            Assert.Less(StoatSlingMath.AimOffset(Vector2.right, r, u, Ahead, SideMax, 1f).x, 0f, "heading 180: stick right went left");
            StoatSlingMath.AimPlaneAxes(StoatSlingMath.AimFrame.Camera, Rot(Vector3.right, 180f), true, view, out r, out u);
            Assert.Less(StoatSlingMath.AimOffset(Vector2.up, r, u, Ahead, SideMax, 1f).y, 0f, "half a loop: stick up went down");
            // With no view the Camera setting falls back to the hull's frame.
            StoatSlingMath.AimPlaneAxes(StoatSlingMath.AimFrame.Camera, Rot(Vector3.up, 180f), false, view, out r, out u);
            Assert.AreEqual(Vector3.right, r);
            Assert.AreEqual(Vector3.up, u);

            StringAssert.Contains("aimFrame: 1\n", Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset"), "the Stoat ships the hull's frame");
            string exec = Read(Exec);
            StringAssert.Contains("StoatSlingMath.AimPlaneAxes(config.AimFrame, hull.rotation,", exec, "the executor asks the frame each frame, from the hull's rotation now");
            StringAssert.DoesNotContain("view.transform.right", exec, "no camera axis is read outside AimPlaneAxes");
        }

        [Test]
        public void AimOffset_SpaceScalesEveryDistance()
        {
            foreach (var aim in new[] { Vector2.zero, Vector2.right, new Vector2(-0.5f, 0.5f) })
            {
                var one = Offset(aim);
                var big = Offset(aim, 1.4f);
                Assert.AreEqual(one.x * 1.4f, big.x, 1e-3f);
                Assert.AreEqual(one.y * 1.4f, big.y, 1e-3f);
                Assert.AreEqual(one.z * 1.4f, big.z, 1e-3f);
            }
        }

        // ------------------------------------------------------------------ the bend follows the tilt (Yash, 2026-12-10)

        [Test]
        public void AimStraight_IsOneAtRest_AndFallsWithTheTiltToTheWholeTurn()
        {
            Assert.AreEqual(1f, StoatSlingMath.AimStraight(Offset(Vector2.zero), SideMax, 1f, 0.5f), "at rest: no turn at all");
            Assert.AreEqual(0.5f, StoatSlingMath.AimStraight(Offset(new Vector2(0.25f, 0f)), SideMax, 1f, 0.5f), 1e-5f, "a quarter tilt: half the turn");
            Assert.AreEqual(0.5f, StoatSlingMath.AimStraight(Offset(new Vector2(0f, -0.25f)), SideMax, 1f, 0.5f), 1e-5f, "any direction");
            Assert.AreEqual(0f, StoatSlingMath.AimStraight(Offset(new Vector2(0.5f, 0f)), SideMax, 1f, 0.5f), 1e-5f, "half tilt: the whole turn");
            Assert.AreEqual(0f, StoatSlingMath.AimStraight(Offset(Vector2.right), SideMax, 1f, 0.5f), "and beyond");
            Assert.AreEqual(0.5f, StoatSlingMath.AimStraight(Offset(new Vector2(0.5f, 0f)), SideMax, 1f, 1f), 1e-5f, "fullTilt 1: the whole turn only at the rim");
            // Space scales the plane and the measure together: the same stick is the same share at any reach.
            Assert.AreEqual(0.5f, StoatSlingMath.AimStraight(Offset(new Vector2(0.25f, 0f), 1.4f), SideMax, 1.4f, 0.5f), 1e-5f);
        }

        [Test]
        public void SwingTriggers_CutEachHolesTurnByHowStraightItWasAimed()
        {
            var rest = new StoatSlingMath.SwingPull { Up = true, Straight = 1f };
            var half = new StoatSlingMath.SwingPull { Up = false, Straight = 0.5f };
            StoatSlingMath.SwingTriggers(ref rest, ref half, 0.5f, 0.5f, 15f, 180f, 0f);
            Assert.AreEqual(0f, rest.AloneDegrees, "a rest hole turns 0 degrees at any squeeze");
            Assert.AreEqual(0.5f * 97.5f, half.AloneDegrees, 1e-4f);
            StoatSlingMath.SwingTriggers(ref rest, ref half, 1f, 1f, 15f, 180f, 0f);
            Assert.AreEqual(0f, rest.AloneDegrees, "held all the way in, still straight");
            // A hole with no Straight (every hole before 2026-12-10, and an autopilot's) keeps its whole turn.
            var old = new StoatSlingMath.SwingPull { Up = true };
            var none = default(StoatSlingMath.SwingPull);
            StoatSlingMath.SwingTriggers(ref old, ref none, 0.5f, 0.5f, 15f, 180f, 0f);
            Assert.AreEqual(97.5f, old.AloneDegrees, 1e-4f);
        }

        [Test]
        public void FullTilt_TheStickAloneTurnsYou180_ATapIsEnough()
        {
            // Yash, 2026-12-10: "we should be able to turn 180 degree just by using right thumbstick pushed to extreme left /
            // right". Before, the turn was the TRIGGER's (15..180 by its squeeze) cut by the tilt, so a tap at full tilt
            // turned placedSqueeze 0.3 = 64.5 degrees and only RT held all the way in reached 180.
            const float tap = 0.3f;
            Assert.AreEqual(64.5f, StoatSlingMath.AimedTurnDegrees(tap, 0f, 0f, 15f, 180f), 1e-4f, "tiltTurn 0: the trigger alone, as before");
            Assert.AreEqual(180f, StoatSlingMath.AimedTurnDegrees(tap, 0f, 1f, 15f, 180f), 1e-4f, "full tilt, a tap: 180");
            Assert.AreEqual(180f, StoatSlingMath.AimedTurnDegrees(0f, 0f, 1f, 15f, 180f), 1e-4f, "whatever the trigger");
            Assert.AreEqual(0f, StoatSlingMath.AimedTurnDegrees(1f, 1f, 1f, 15f, 180f), 1e-4f, "at rest: still straight on");
            Assert.AreEqual(97.5f * 0.5f, StoatSlingMath.AimedTurnDegrees(tap, 0.5f, 1f, 15f, 180f), 1e-4f,
                "half the bend: the tilt asks half the trigger's range, then is cut by half");
            Assert.AreEqual(0.5f * StoatSlingMath.SwingTriggerDegrees(0.9f, 15f, 180f), StoatSlingMath.AimedTurnDegrees(0.9f, 0.5f, 1f, 15f, 180f), 1e-4f,
                "a held trigger still asks more at part tilt");
            float last = 0f;
            for (float straight = 1f; straight >= 0f; straight -= 0.01f)
            {
                float turn = StoatSlingMath.AimedTurnDegrees(tap, straight, 1f, 15f, 180f);
                Assert.GreaterOrEqual(turn, last - 1e-4f, "more tilt, never less turn");
                last = turn;
            }

            // Flown: one hole at full tilt, the trigger tapped, nothing else. The hull comes out heading back the way it came.
            foreach (float x in new[] { 1f, -1f })
            {
                var offset = Offset(new Vector2(x, 0f));
                var pull = new StoatSlingMath.SwingPull
                {
                    Up = true, Reach = 70f, Straight = StoatSlingMath.AimStraight(offset, SideMax, 1f, 1f), TiltTurn = 1f,
                };
                var points = new Vector3[600];
                StoatSlingMath.PredictSwing(Vector3.zero, Vector3.forward, Vector3.up, Vector3.zero, offset, pull, Vector3.zero,
                    default, tap, tap, 60f, Rules, 0.02f, 10f, 0.6f, points, out var f);
                Assert.GreaterOrEqual(f.ReleaseIndex, 0, $"stick {x}: the swing lets go");
                Assert.AreEqual(180f, Vector3.Angle(Vector3.forward, f.ReleaseForward), 3f, $"stick {x}: turned round");
                Assert.AreEqual(Mathf.Sign(x), Mathf.Sign(f.ReleasePosition.x), $"stick {x}: round the side it was pushed to");
            }
        }

        [Test]
        public void FullTilt_IsTheRim_EvenWhileTheCameraLagsTheTurn()
        {
            // The camera trails the hull's turn, so its right leans along the nose in the hull's frame. Full tilt must still
            // put the hole sideMax off the nose line (the whole bend, so the whole turn), on the plane at the aim's depth.
            foreach (float lag in new[] { 0f, 20f, 45f })
            {
                float c = Mathf.Cos(lag * Mathf.Deg2Rad), s = Mathf.Sin(lag * Mathf.Deg2Rad);
                Vector3 camRight = new Vector3(c, 0f, -s), camUp = Vector3.up;
                var p = StoatSlingMath.AimOffset(Vector2.right, camRight, camUp, Ahead, SideMax, 1f);
                Assert.AreEqual(SideMax, p.x, 1e-3f, $"lag {lag}: full right is the rim");
                Assert.AreEqual(Ahead, p.z, 1e-3f, $"lag {lag}: on the aim plane");
                Assert.AreEqual(0f, StoatSlingMath.AimStraight(p, SideMax, 1f, 1f), 1e-5f, $"lag {lag}: the whole bend");
                var half = StoatSlingMath.AimOffset(new Vector2(0.5f, 0f), camRight, camUp, Ahead, SideMax, 1f);
                Assert.AreEqual(0.5f * SideMax, half.x, 1e-3f, $"lag {lag}: half tilt is half way out");
            }
        }

        [Test]
        public void TheTiltsOwnTurn_IsAPersonsOnly_TheAutopilotKeepsItsTrainedTurn()
        {
            var exec = Read(Exec);
            StringAssert.Contains("TiltTurn = _status.AutoPilotEnabled ? 0f : config.TiltTurnShare,", exec, "a laid hole: a person's only");
            StringAssert.Contains("TiltTurn = config.TiltTurnShare,", exec, "the ghost the reticle forecasts from");
            // An autopilot's hole (Straight 0, TiltTurn 0) asks exactly what it asked before.
            var ai = new StoatSlingMath.SwingPull { Up = true };
            var none = default(StoatSlingMath.SwingPull);
            StoatSlingMath.SwingTriggers(ref ai, ref none, 1f, 1f, 15f, 180f, 0f);
            Assert.AreEqual(180f, ai.AloneDegrees, 1e-4f);
            StoatSlingMath.SwingTriggers(ref ai, ref none, 0.4f, 0.4f, 15f, 180f, 0f);
            Assert.AreEqual(StoatSlingMath.SwingTriggerDegrees(0.4f, 15f, 180f), ai.AloneDegrees, 1e-4f);
        }

        [Test]
        public void AtRest_TheHoleCatchesYouAndThrowsYouStraightOn_WhateverTheSqueeze()
        {
            foreach (float squeeze in new[] { 0f, 0.5f, 1f })
            {
                var f = Forecast(Vector2.zero, squeeze);
                Assert.GreaterOrEqual(f.CatchIndex, 0, "the hole on the flight line catches the hull as it flies through");
                Assert.GreaterOrEqual(f.ReleaseIndex, 0, "and lets go: there is an exit arrow to draw");
                Assert.Less(Vector3.Angle(Vector3.forward, f.ReleaseForward), 0.01f, $"squeeze {squeeze}: the exit is the heading it came in on");
                Assert.Less(Mathf.Abs(f.ReleasePosition.x) + Mathf.Abs(f.ReleasePosition.y), 0.01f, "it never leaves the flight line");
                Assert.AreEqual(Ahead, f.ReleasePosition.z, 60f * 0.02f * 2f, "thrown as it passes the hole");
            }
        }

        [Test]
        public void Tilted_ThePathBendsTowardTheTiltedSide_InProportionToTheTilt()
        {
            float last = 0f;
            foreach (float tilt in new[] { 0.1f, 0.25f, 0.4f, 0.5f })
            {
                var right = Forecast(new Vector2(tilt, 0f), 0.5f);
                Assert.GreaterOrEqual(right.ReleaseIndex, 0, $"tilt {tilt}");
                float turn = Vector3.Angle(Vector3.forward, right.ReleaseForward);
                Assert.Greater(right.ReleaseForward.x, 0f, $"tilt {tilt} right: the exit bends right");
                Assert.Greater(turn, last, "more tilt, more bend");
                Assert.AreEqual(97.5f * Mathf.Clamp01(tilt / 0.5f), turn, 12f, $"tilt {tilt}: its share of the tap's 97.5 degrees");
                last = turn;
                // The same tilt the other way, and upward, is the mirror.
                var left = Forecast(new Vector2(-tilt, 0f), 0.5f);
                Assert.AreEqual(-right.ReleaseForward.x, left.ReleaseForward.x, 1e-3f);
                Assert.Greater(Forecast(new Vector2(0f, tilt), 0.5f).ReleaseForward.y, 0f, "tilt up: the exit bends up");
            }
            // Past the full-bend tilt the turn is the trigger's, as before: the hole only moves further out.
            Assert.AreEqual(Vector3.Angle(Vector3.forward, Forecast(new Vector2(0.5f, 0f), 0.5f).ReleaseForward),
                Vector3.Angle(Vector3.forward, Forecast(Vector2.right, 0.5f).ReleaseForward), 12f);
        }

        [Test]
        public void TheReticle_MovesSmoothly_NoJumpAcrossTheNose_AndIsBuiltAfterTheHullHasMoved()
        {
            // Yash, 2026-12-10: the reticle was "very jaggery". Cause 1: the least-side push. Inside a third of the stick's
            // range the hole could only sit on a 20 u ring round the nose line, so a thumb crossing the centre (or the stick
            // bouncing as it was let go) threw the hole 40 u across the nose in one frame. Now the hole's place is
            // continuous in the stick: a small move of the thumb is a small move of the hole, everywhere on the disc.
            const float step = 0.01f;
            for (float x = -1f; x <= 1f; x += step)
            {
                var here = Offset(new Vector2(x, 0.003f));
                var next = Offset(new Vector2(x + step, -0.003f));
                Assert.LessOrEqual(Vector3.Distance(here, next), SideMax * (step + 0.006f) + 1e-3f, $"a jump at stick x {x}");
            }
            // ...and through the dead zone's edge, from the raw stick: no jump as the thumb leaves or comes back to rest.
            for (float x = 0f; x <= 0.4f; x += 0.002f)
            {
                var here = Offset(StoatSlingMath.AimTarget(new Vector2(x, 0f), 0.15f));
                var next = Offset(StoatSlingMath.AimTarget(new Vector2(x + 0.002f, 0f), 0.15f));
                Assert.LessOrEqual(Vector3.Distance(here, next), 0.2f, $"a jump at raw stick {x}");
            }
            // Cause 2: built in Update, in no set order with the input reader and the hull's transformer, the world-space
            // reticle could be a frame behind the hull. It is built in LateUpdate.
            string exec = Read(Exec);
            int late = exec.IndexOf("void LateUpdate()", System.StringComparison.Ordinal);
            Assert.Greater(late, 0, "the executor has a LateUpdate");
            int update = exec.IndexOf("void Update()", System.StringComparison.Ordinal);
            string updateBody = exec.Substring(update, late - update);
            StringAssert.DoesNotContain("StepAim(", updateBody, "the aim is read after the frame's input, not in Update");
            StringAssert.DoesNotContain("TickReticle();", updateBody, "the reticle is built after the hull has moved, not in Update");
            string lateBody = exec.Substring(late, 400);
            StringAssert.Contains("StepAim(_status.InputStatus, _status.AutoPilotEnabled);", lateBody);
            StringAssert.Contains("TickReticle();", lateBody);
        }

        [Test]
        public void ARestHole_IsOnNoSide_SoItNeverMakesThePair()
        {
            var rest = Offset(Vector2.zero);
            Assert.IsFalse(StoatSlingMath.OppositeSides(rest, Offset(Vector2.right)));
            Assert.IsFalse(StoatSlingMath.OppositeSides(Offset(Vector2.left), rest));
            Assert.IsTrue(StoatSlingMath.OppositeSides(Offset(Vector2.left), Offset(Vector2.right)), "the pair is still two tilts across the nose");
        }

        [Test]
        public void TheExecutor_RestsOnTheNoseLine_AndGivesEachHoleItsStraightShare()
        {
            string exec = Read(Exec);
            StringAssert.DoesNotContain("_aimSide", exec, "the rest place no longer remembers a side");
            StringAssert.Contains("_aimLocal = StoatSlingMath.AimOffset(_aim, right, up, config.AimAhead, config.AimSideMax, config.AimReach(_status));", exec);
            StringAssert.Contains("Straight = _status.AutoPilotEnabled ? 0f : AimStraight()", exec, "a person's hole bends by the tilt; an AI's keeps its trained turn");
            StringAssert.Contains("StoatSlingMath.AimStraight(_aimLocal, config.AimSideMax, config.AimReach(_status), config.AimBendFullTilt)", exec,
                "read from the published offset, so every peer agrees");
            StringAssert.Contains("  aimBendFullTilt: 1\n", Read("Assets/_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset"));
        }

        // ------------------------------------------------------------------ every peer lays the same hole

        [Test]
        public void TheOffsetTravels_TheSamePoseLaysTheSameWorldPoint()
        {
            // A hull at (10, 20, 30) yawed 90 degrees to the right (its nose along +x), the quaternion written by hand.
            float h = Mathf.Sqrt(0.5f);
            var rot = new Quaternion(0f, h, 0f, h);
            var pos = new Vector3(10f, 20f, 30f);
            var offset = Offset(new Vector2(0.5f, 0.25f));
            var world = StoatSlingMath.AimWorld(pos, rot, offset);
            // Hull right (+x local) is world -z, hull forward (+z local) is world +x.
            Assert.AreEqual(pos.x + offset.z, world.x, 1e-3f);
            Assert.AreEqual(pos.y + offset.y, world.y, 1e-3f);
            Assert.AreEqual(pos.z - offset.x, world.z, 1e-3f);
            // Another peer, the same pose and the published offset: the same point.
            Assert.AreEqual(0f, Vector3.Distance(world, StoatSlingMath.AimWorld(pos, rot, offset)), 1e-6f);
            string exec = Read(Exec);
            StringAssert.Contains("var sent = handler.NetStoatDipoleSink.Value;", exec, "a peer that does not own the hull reads the published aim");
            StringAssert.Contains("var now = new Vector4(_aimLocal.x, _aimLocal.y, _aimLocal.z, _placesOnLift ? 1f : 0f);", exec,
                "the offset is in the hull's frame, with the touch place-on-lift flag");
        }

        // ------------------------------------------------------------------ the AI aims; it has no stick

        [Test]
        public void AiAim_IsOnTheTurnsSide_AndTighterForASharperTurn()
        {
            // The shipped rule, sharpDegrees 0: always the least, the place the trained rows flew (20 aside, 100 ahead).
            Assert.AreEqual(new Vector3(MinSide, 0f, Ahead), StoatSlingMath.AiAim(new Vector3(50f, 0f, 50f), Ahead, SideMax, MinSide, 0f, 1f));
            Assert.AreEqual(new Vector3(-MinSide, 0f, Ahead), StoatSlingMath.AiAim(new Vector3(-50f, 0f, 50f), Ahead, SideMax, MinSide, 0f, 1f));
            var above = StoatSlingMath.AiAim(new Vector3(0f, 80f, 10f), Ahead, SideMax, MinSide, 0f, 1f);
            Assert.AreEqual(0f, above.x, 1e-4f);
            Assert.AreEqual(MinSide, above.y, 1e-4f, "a target above gets a hole above");
            Assert.AreEqual(new Vector3(MinSide, 0f, Ahead), StoatSlingMath.AiAim(Vector3.forward * 90f, Ahead, SideMax, MinSide, 0f, 1f),
                "dead ahead takes the right");
            // With a sharp angle set: a gentle turn lays wide, a sharp one tight, never outside the plane.
            float gentle = StoatSlingMath.AiAim(new Vector3(Mathf.Tan(30f * Mathf.Deg2Rad), 0f, 1f), Ahead, SideMax, MinSide, 90f, 1f).x;
            float sharp = StoatSlingMath.AiAim(new Vector3(1f, 0f, -0.5f), Ahead, SideMax, MinSide, 90f, 1f).x;
            Assert.Greater(gentle, sharp);
            Assert.AreEqual(MinSide, sharp, 1e-3f, "at or past the sharp angle: the least");
            Assert.AreEqual(Mathf.Lerp(SideMax, MinSide, 30f / 90f), gentle, 1e-2f);
            // Space scales it like a person's.
            Assert.AreEqual(MinSide * 1.4f, StoatSlingMath.AiAim(new Vector3(50f, 0f, 50f), Ahead, SideMax, MinSide, 0f, 1.4f).x, 1e-3f);
        }

        [Test]
        public void TheAutopilot_AimsThenTaps_ThroughTheReplicatedPath()
        {
            string exec = Read(Exec);
            StringAssert.Contains("_aimLocal = StoatSlingMath.AiAim(local, config.AimAhead, config.AimSideMax, config.AimMinSide,", exec);
            StringAssert.Contains("handler.PerformShipControllerActionsReplicated(ie);", exec, "the press goes the way a person's does");
            StringAssert.Contains("handler.StopShipControllerActionsReplicated(ie);", exec, "and so does the let-go");
            StringAssert.DoesNotContain("RightNormalizedJoystickPosition = ", exec, "the AI writes no stick: it sets the aim it publishes");
        }

        // ------------------------------------------------------------------ one trigger, one thumb

        [Test]
        public void OneTrigger_ThePressPlaces_TheLetGoFlingsOnlyASwingItCaught()
        {
            string exec = Read(Exec);
            StringAssert.Contains("public void BeginHold()", exec);
            StringAssert.Contains("public void Release()", exec);
            StringAssert.DoesNotContain("BeginHold(Side", exec, "the sling has one trigger: no side on the press");
            StringAssert.Contains("if (!_hold.OnLift) LaySwing(autopilot ? _hold.Peak : config.PlacedSqueeze);", exec,
                "a pad or a key places on the press; an AI's hole keeps its trained squeeze");
            StringAssert.Contains("LaySwing(Mathf.Max(config.PlacedSqueeze, ended.Peak));", exec, "a touch hold places on its lift");
            string action = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Data Containers/StoatSlingActionSO.cs");
            StringAssert.Contains("exec.BeginHold();", action);
            StringAssert.Contains("exec.Release();", action);
        }

        [Test]
        public void OneThumb_TheLeftStickFlies_OnTheStoatsOwnClock_AndTheRightStickNeverTurnsTheHull()
        {
            string transformer = Read("Assets/_Scripts/Controller/Vessel/StoatVesselTransformer.cs");
            StringAssert.Contains("class StoatVesselTransformer : VesselTransformer", transformer,
                "the vector flight model and the warp clock stay: not the scalar SingleStickVesselTransformer");
            StringAssert.Contains("IsSingleStickControls = true", transformer);
            StringAssert.DoesNotContain("RightNormalizedJoystickPosition", transformer, "the right stick aims; it steers nothing");
            StringAssert.Contains("FlightDeltaTime", transformer, "the stick's turn runs on the flight clock, as the base's does");
            string path = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatPathfinderExecutor.cs");
            StringAssert.Contains("IsSingleStickControls", path, "the forecast reads the same one-thumb mix the transformer flies");
        }

        [Test]
        public void FlickTurn_ReadsTheLeftStickAlone()
        {
            // Aiming (the right stick alone) is no flick: the travel is 0 and the turn keeps its plain rate.
            float travel = StoatSlingMath.StickTravel(Vector2.zero, Vector2.zero, Vector2.zero, Vector2.zero, 0.02f);
            Assert.AreEqual(0f, travel, 1e-6f);
            Assert.AreEqual(1f, StoatSlingMath.AimGain(travel, 2f, 5f, false, 2f), 1e-5f);
            string path = Read("Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/StoatPathfinderExecutor.cs");
            StringAssert.DoesNotContain("StickTravel(input.LeftNormalizedJoystickPosition, input.RightNormalizedJoystickPosition", path,
                "the right stick is back in the flick");
        }

        [Test]
        public void TheMouse_AimsTheReticle_WhileTheKeysFly()
        {
            string status = Read("Assets/_Scripts/Controller/Vessel/IVesselStatus.cs");
            StringAssert.Contains("bool AimsWithRightStick", status);
            string input = Read("Assets/_Scripts/Controller/IO/InputController.cs");
            StringAssert.Contains("singleStickMouseStrategy.MouseAims = status != null && status.AimsWithRightStick;", input);
            string exec = Read(Exec);
            StringAssert.Contains("_status.AimsWithRightStick = true;", exec);
            StringAssert.Contains("if (_status != null) _status.AimsWithRightStick = false;", exec, "handed back when the hull is swapped");
        }

        [Test]
        public void Touch_TheRTDiscAimsWhileHeld_AndThereIsNoSecondSlingDisc()
        {
            string profiles = Read("Assets/Resources/TouchControlProfiles.asset");
            var stoat = System.Text.RegularExpressions.Regex.Match(profiles, @"  - vessel: 15\n(?:    .*\n)*").Value;
            Assert.IsNotEmpty(stoat, "the Stoat's touch profile");
            StringAssert.Contains("    - input: 1\n      behaviour: 0\n      aimsWhileHeld: 1\n", stoat, "hold the RT disc and drag to aim");
            Assert.AreEqual(1, System.Text.RegularExpressions.Regex.Matches(stoat, @"    - input: \d+\n").Count,
                "one sling disc: the left one went with the left trigger");
        }
    }
}
