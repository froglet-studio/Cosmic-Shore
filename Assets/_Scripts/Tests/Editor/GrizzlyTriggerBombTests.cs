using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Grizzly trigger bombs' one rule: a pull's PEAK pressure is the commitment - it sets the
    /// bomb's size, the blast's size and the ammo spent together - and a pull the pool cannot pay
    /// for in full fires the biggest bomb it can. Tested against a fresh config instance (its
    /// field initializers are the shipped asset's values) so a retune that breaks monotonicity,
    /// the end points or affordability fails here.
    /// </summary>
    [TestFixture]
    public class GrizzlyTriggerBombTests
    {
        GrizzlyTriggerBombConfigSO _cfg;

        [SetUp] public void SetUp() => _cfg = ScriptableObject.CreateInstance<GrizzlyTriggerBombConfigSO>();
        [TearDown] public void TearDown() => Object.DestroyImmediate(_cfg);

        [Test]
        public void LightPressIsTheSmallestBomb()
        {
            Assert.AreEqual(0f, _cfg.SizeForPressure(0f), 1e-5f);
            Assert.AreEqual(0f, _cfg.SizeForPressure(_cfg.PressureForMinBomb), 1e-5f);
        }

        [Test]
        public void FullSqueezeIsTheBiggestBomb()
        {
            Assert.AreEqual(1f, _cfg.SizeForPressure(1f), 1e-5f);
            Assert.AreEqual(1f, _cfg.SizeForPressure(_cfg.PressureForMaxBomb), 1e-5f);
        }

        [Test]
        public void SizeRisesMonotonicallyWithPressure()
        {
            float prev = -1f;
            for (float p = 0f; p <= 1.0001f; p += 0.01f)
            {
                float s = _cfg.SizeForPressure(p);
                Assert.GreaterOrEqual(s, prev, $"size fell at pressure {p}");
                prev = s;
            }
        }

        [Test]
        public void AHarderSqueezeCostsMoreAndBlowsBigger()
        {
            Assert.Greater(_cfg.MaxAmmoCost, _cfg.MinAmmoCost, "a full squeeze must cost more ammo than a tap");
            Assert.Greater(_cfg.MaxBlastScale, _cfg.MinBlastScale, "a full squeeze must blow a bigger blast");
            Assert.AreEqual(_cfg.MinAmmoCost, _cfg.AmmoCostForSize(0f), 1e-5f);
            Assert.AreEqual(_cfg.MaxAmmoCost, _cfg.AmmoCostForSize(1f), 1e-5f);
            Assert.AreEqual(_cfg.MinBlastScale, _cfg.BlastScaleForSize(0f), 1e-4f);
            Assert.AreEqual(_cfg.MaxBlastScale, _cfg.BlastScaleForSize(1f), 1e-4f);
            Assert.Greater(_cfg.ProjectileScaleForSize(1f), _cfg.ProjectileScaleForSize(0f),
                "the visible bomb must say how big the blast will be");
        }

        [Test]
        public void APoolThatCanPayFiresTheRequestedBomb()
        {
            Assert.AreEqual(1f, _cfg.AffordableSize(1f, 1f), 1e-5f);
            Assert.AreEqual(0.4f, _cfg.AffordableSize(0.4f, 1f), 1e-5f);
            Assert.AreEqual(1f, _cfg.AffordableSize(1f, _cfg.MaxAmmoCost), 1e-5f,
                "exactly enough ammo is enough");
        }

        [Test]
        public void AShortPoolFiresTheBiggestBombItCanPayFor()
        {
            float half = Mathf.Lerp(_cfg.MinAmmoCost, _cfg.MaxAmmoCost, 0.5f);
            float size = _cfg.AffordableSize(1f, half);
            Assert.AreEqual(0.5f, size, 1e-4f);
            Assert.LessOrEqual(_cfg.AmmoCostForSize(size), half + 1e-5f,
                "the bomb actually fired must never cost more than the pool holds");
        }

        [Test]
        public void APoolBelowTheSmallestBombFizzles()
        {
            Assert.Less(_cfg.AffordableSize(1f, _cfg.MinAmmoCost * 0.5f), 0f);
            Assert.Less(_cfg.AffordableSize(0f, 0f), 0f);
        }

        [Test]
        public void AFullPoolBuysMoreThanOneFullBomb()
        {
            // Two triggers, two bombs: a full pool that bought only one full squeeze would make
            // the second trigger dead on arrival every time.
            Assert.GreaterOrEqual(1f / _cfg.MaxAmmoCost, 2f);
        }

        // ── Plant and pop (Yash, 2026-12-30; Docs/Studios/GRIZZLY_BOMB_LAB.md) ──

        [Test]
        public void ATapPlantsAndAHoldThrows()
        {
            Assert.Greater(_cfg.PlantTapSeconds, 0f, "planting ships on");
            Assert.IsTrue(_cfg.IsPlantTap(0f), "an autopilot presses and lets go in one frame: that must be a tap");
            Assert.IsTrue(_cfg.IsPlantTap(_cfg.PlantTapSeconds * 0.5f));
            Assert.IsFalse(_cfg.IsPlantTap(_cfg.PlantTapSeconds + 0.01f), "a pull held past the tap time throws the bomb");
            Assert.LessOrEqual(_cfg.PlantTapSeconds, 0.3f, "a throw must not ask for a long hold: it is the old quick gesture's cost");
        }

        [Test]
        public void APlantedBombSitsWhereTheHullCanRideItsBlast()
        {
            Assert.Greater(_cfg.PlantAheadDistance, 0f, "planted on the muzzle there is no flying over it");
            Assert.Less(_cfg.PlantAheadDistance, _cfg.CleanPopRadius,
                "a bomb planted outside the clean radius could never be popped clean from where it was set");
            Assert.Less(_cfg.CleanPopRadius, _cfg.MaxBlastScale * 0.5f,
                "a clean pop is a pop from well inside the blast, or it rewards nothing");
        }

        [Test]
        public void APlantedBombIsNeverSmallerThanItsFloor()
        {
            Assert.AreEqual(1f, _cfg.PlantSizeFloor, 1e-5f, "every planted bomb ships as a full bomb: a quick tap rarely reads a full squeeze");
            Assert.AreEqual(_cfg.PlantSizeFloor, _cfg.PlantedSize(0f), 1e-5f);
            Assert.AreEqual(1f, _cfg.PlantedSize(1f), 1e-5f);
            for (float p = 0f; p <= 1.0001f; p += 0.1f)
                Assert.GreaterOrEqual(_cfg.PlantedSize(p), p - 1e-5f, "the floor never shrinks a harder tap");
        }

        [Test]
        public void ABlastThrowsYouAwayFromTheBombUnlessYouAreRushing()
        {
            var nose = Vector3.forward;
            var bombToHull = new Vector3(3f, -2f, 9f);
            Assert.AreEqual(0f, Vector3.Distance(bombToHull.normalized, _cfg.LaunchDirection(bombToHull, nose, false)), 1e-5f,
                "not rushing: away from the bomb (Garrett, 2026-11-25)");
            Assert.AreEqual(0f, Vector3.Distance(nose, _cfg.LaunchDirection(Vector3.zero, nose, false)), 1e-5f,
                "sitting on the bomb there is no away: the nose stands in");

            // Rushing: along the nose whatever side the bomb is on - ahead, behind, beside, on it.
            foreach (var side in new[] { Vector3.forward, Vector3.back, Vector3.left, Vector3.up, new Vector3(0.3f, -0.8f, 0.5f), Vector3.zero })
                Assert.AreEqual(0f, Vector3.Distance(nose, _cfg.LaunchDirection(side * 12f, nose, true)), 1e-5f,
                    $"rushing, a bomb at {side} must still throw you along the nose");

            var slanted = new Vector3(0f, 3f, 4f);
            Assert.AreEqual(1f, _cfg.LaunchDirection(Vector3.back, slanted, true).magnitude, 1e-5f);
            Assert.IsTrue(_cfg.RushLaunchesForward, "the Rush launch ships on");
            Assert.Greater(_cfg.RushLaunchGraceSeconds, 0f);
        }

        [Test]
        public void ACleanPopNeedsTheBombCloseBehindYou()
        {
            var nose = Vector3.forward;
            float blast = _cfg.MaxBlastScale * 0.5f;
            // bombToHull = hull - bomb: a bomb BEHIND the hull gives a vector along the nose.
            Assert.IsTrue(_cfg.IsCleanPop(nose * 8f, nose, false, blast), "8 u behind: clean");
            Assert.IsTrue(_cfg.IsCleanPop(Vector3.zero, nose, false, blast), "sitting on it: the nose stands in, clean");
            Assert.IsFalse(_cfg.IsCleanPop(-nose * _cfg.PlantAheadDistance, nose, false, blast),
                "still ahead of the nose: it throws you back, never clean");
            Assert.IsFalse(_cfg.IsCleanPop(nose * (_cfg.CleanPopRadius + 5f), nose, false, blast), "too far behind");
            Assert.IsFalse(_cfg.IsCleanPop(Vector3.right * 8f, nose, false, blast), "beside you: thrown sideways, not clean");
            Assert.IsFalse(_cfg.IsCleanPop(nose * 12f, nose, false, 10f), "outside a small bomb's blast there is no throw to reward");
            Assert.IsTrue(_cfg.IsCleanPop(-nose * 6f, nose, true, blast),
                "rushing, the throw is along the nose whatever side the bomb is on, so a close pop is clean");
        }

        [Test]
        public void ACleanPopGivesPowderBackButNeverPaysForTheBomb()
        {
            Assert.AreEqual(_cfg.CleanPopRefund, _cfg.CleanPopRefundForSize(1f), 1e-5f);
            for (float size = 0f; size <= 1.0001f; size += 0.1f)
            {
                Assert.Greater(_cfg.CleanPopRefundForSize(size), 0f, $"size {size:F1}: a clean pop must give something back");
                Assert.Less(_cfg.CleanPopRefundForSize(size), _cfg.AmmoCostForSize(size),
                    $"size {size:F1}: a pop that paid for itself would be powder for nothing");
            }
        }

        [Test]
        public void WidePopReachesFurtherAndChangesNothingElse()
        {
            // Space level 5 (Yash, 2026-12-30): the same clean pop, from further away.
            var nose = Vector3.forward;
            float blast = _cfg.MaxBlastScale * 0.5f;
            Assert.AreEqual(_cfg.CleanPopRadius, _cfg.CleanPopRadiusFor(false), 1e-5f);
            Assert.Greater(_cfg.CleanPopRadiusFor(true), _cfg.CleanPopRadius, "the upgrade must reach further, or level 5 gives nothing");
            Assert.Less(_cfg.CleanPopRadiusFor(true), blast, "a clean pop is still a pop from inside the blast");

            float between = (_cfg.CleanPopRadius + _cfg.WidePopRadius) * 0.5f;
            Assert.IsFalse(_cfg.IsCleanPop(nose * between, nose, false, blast), "past the plain radius: not clean without the upgrade");
            Assert.IsTrue(_cfg.IsCleanPop(nose * between, nose, false, blast, widePop: true), "the same pop is clean with it");
            Assert.IsFalse(_cfg.IsCleanPop(nose * (_cfg.WidePopRadius + 2f), nose, false, blast, widePop: true), "past the wide radius: not clean");
            Assert.IsFalse(_cfg.IsCleanPop(-nose * 6f, nose, false, blast, widePop: true), "a bomb still ahead throws you back: never clean");
            Assert.IsFalse(_cfg.IsCleanPop(Vector3.right * between, nose, false, blast, widePop: true), "beside you: still not clean");
            Assert.IsFalse(_cfg.IsCleanPop(nose * between, nose, false, 10f, widePop: true), "outside a small bomb's blast: still nothing to reward");
        }

        [Test]
        public void TheFieldInitializersAreTheShippedAssetsValues()
        {
            // These tests read a fresh instance, so its field initializers must be the shipped asset's numbers
            // (two autopilot values had drifted: the class said 180 and 0 where the asset says 25 and 100).
            const string asset = "Assets/_SO_Assets/VesselActions/Grizzly/GrizzlyTriggerBombConfig.asset";
            const System.Reflection.BindingFlags Private = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic;
            int compared = 0;
            foreach (var line in System.IO.File.ReadAllLines(asset))
            {
                var m = System.Text.RegularExpressions.Regex.Match(line, @"^  ([a-z][A-Za-z0-9]*): (-?[0-9.]+)\s*$");
                if (!m.Success) continue;
                var field = typeof(GrizzlyTriggerBombConfigSO).GetField(m.Groups[1].Value, Private);
                if (field == null) continue;
                float shipped = float.Parse(m.Groups[2].Value, System.Globalization.CultureInfo.InvariantCulture);
                object value = field.GetValue(_cfg);
                float fresh = value switch { float f => f, int i => i, bool b => b ? 1f : 0f, _ => float.NaN };
                if (float.IsNaN(fresh)) continue;
                Assert.AreEqual(shipped, fresh, 1e-4f, $"{field.Name}: the class says {fresh}, the shipped asset says {shipped}");
                compared++;
            }
            Assert.GreaterOrEqual(compared, 30, "the asset's plain numbers were not found: the file moved or its layout changed");
        }

        // ── Autopilot (an AI Grizzly that cannot bomb never launches) ──

        [Test]
        public void AutopilotDriveIsOnAndDetonatesInsideItsOwnBlast()
        {
            Assert.Greater(_cfg.AiFireStickBand, 0f,
                "the shipped band is 0, which disables the drive - every AI Grizzly flies at cruise");
            Assert.Less(_cfg.AiFreezeDistance, _cfg.MaxBlastScale * 0.5f,
                "an autopilot that freezes its bomb outside the blast radius is never launched by it");
            Assert.Greater(_cfg.AiDetonateBehindDistance, 0f,
                "the launch is AWAY from the bomb, so the autopilot must blow it once it is BEHIND the hull");
            Assert.Less(_cfg.AiDetonateBehindDistance, _cfg.MaxBlastScale * 0.5f,
                "an autopilot that waits until its bomb is outside the blast is never launched by it");
            // The autopilot plants (a tap) and pops once the bomb is behind: its pop must be able to be a clean one.
            Assert.Less(_cfg.AiLaunchMinSeparation, _cfg.CleanPopRadius,
                "an aimed autopilot that may not pop before the clean radius is gone never pops clean");
            Assert.Less(_cfg.AiDetonateBehindDistance, _cfg.CleanPopRadius,
                "the unaimed autopilot pops this far past its bomb: it must still be a clean pop");
        }

        [Test]
        public void AutopilotAimsItsLaunchAtTheRing()
        {
            // Regatta judge, 2026-12-15: the unaimed drive threw the hull off line (250 s alone, 4 seeds); aiming the
            // throw within 25 degrees of the next ring and holding fire inside 100 u made it 180 s. Longer or harder
            // throws were slower still (they overshoot rings about 250 u apart and cannot be steered).
            Assert.Less(_cfg.AiLaunchAimDegrees, 180f, "180 is the old unaimed drive");
            Assert.Greater(_cfg.AiLaunchAimDegrees, 0f, "a 0 degree cone never lines up, so every launch waits for the blast's edge");
            Assert.Less(_cfg.AiLaunchMinSeparation, _cfg.MaxBlastScale * 0.5f * 0.85f,
                "an aimed launch must be able to line up before the hull leaves its own blast");
            Assert.GreaterOrEqual(_cfg.AiLaunchMinRange, 0f);
        }

        // ── Small before, big after (design ask, 2026-10-08) ──

        [Test]
        public void TheBombIsSmallAndItsBlastIsHuge()
        {
            // A blast's SCALE is its diameter (the AOE sphere's collider radius is 0.5), as is the
            // projectile's. "Smaller before it explodes, bigger explosion": every bomb's blast must
            // be at least ten times the bomb, and a full squeeze's blast the biggest Grizzly blast.
            for (float size = 0f; size <= 1.0001f; size += 0.1f)
                Assert.GreaterOrEqual(_cfg.BlastScaleForSize(size), 10f * _cfg.ProjectileScaleForSize(size),
                    $"at size {size:F1} the blast is not ten times the bomb");
            // Garrett, 2026-11-20: the full squeeze no longer out-blasts the cannon (120). One smaller radius serves the
            // self-launch, rival harm and prisms, and the launch multiplier keeps the throw (TheLaunchThrows... below).
            Assert.AreEqual(80f, _cfg.MaxBlastScale, 1e-4f, "a full squeeze's blast is 80 (40 u reach) since 2026-11-20");
        }

        // ── Launch 3x, trigger-only detonation, danger shades (design ask, 2026-10-08) ──

        [Test]
        public void TheLaunchThrowsThreeTimesHarderThanAnyOtherShove()
        {
            // Every shove a vessel takes shares VesselTransformer's 100 u/s ceiling; the bomb
            // launch raises it for its own lifetime only. Read off the source so a change to the
            // shared cap names this test.
            const string transformer = "Assets/_Scripts/Controller/Vessel/VesselTransformer.cs";
            var m = System.Text.RegularExpressions.Regex.Match(System.IO.File.ReadAllText(transformer),
                @"float velocityModifierMax = ([0-9.]+)f;");
            Assert.IsTrue(m.Success, "VesselTransformer.velocityModifierMax not found");
            float shared = float.Parse(m.Groups[1].Value, System.Globalization.CultureInfo.InvariantCulture);
            Assert.AreEqual(3f * shared, _cfg.SelfLaunchCeiling, 1e-3f,
                "the bomb launch was asked to throw 3x as hard as the shared ceiling it used to sit on");
            // 4.5 on the 50-200 blast; 11.25 on the 20-80 blast (x 200/80) keeps every launch exactly as hard.
            Assert.AreEqual(4.5f * 200f / 80f, _cfg.SelfLaunchMultiplier, 1e-4f,
                "the launch keeps the 4.5 x (50-200 blast) throw now the blast is 20-80");
            Assert.AreEqual(200f * 4.5f, _cfg.MaxBlastScale * _cfg.SelfLaunchMultiplier, 1e-3f,
                "a full squeeze's launch must stay what it was when the blast shrank");
            // 1.2 s = AOEGrizzlyExplosion's ExplosionDuration; 0.5 = the launch's weakest weight
            // (cos ease 1.5 -> 0.5), so this is its LAST frame.
            Assert.GreaterOrEqual(_cfg.MaxBlastScale / 1.2f * _cfg.SelfLaunchMultiplier * 0.5f, _cfg.SelfLaunchCeiling,
                "a full squeeze ridden at the bomb must hold the raised ceiling for its whole second");
        }

        [Test]
        public void BothBombsAreDangerColouredAndToldApart()
        {
            var danger = new Color(1f, 0.004f, 0.005f, 1f);   // the shipped palette's rim, normalised
            var left = _cfg.BombColor(true, danger);
            var right = _cfg.BombColor(false, danger);
            Color.RGBToHSV(danger, out float hd, out _, out _);
            Color.RGBToHSV(left, out float hl, out float sl, out float vl);
            Color.RGBToHSV(right, out float hr, out float sr, out float vr);

            float Wrap(float d) => Mathf.Abs(Mathf.Repeat(d + 0.5f, 1f) - 0.5f);
            Assert.Greater(Wrap(hl - hr), 0.05f, "LT's and RT's bombs must read as two colours");
            Assert.LessOrEqual(Wrap(hl - hd), _cfg.SideHueShift + 1e-3f, "LT's bomb must stay a DANGER shade");
            Assert.LessOrEqual(Wrap(hr - hd), _cfg.SideHueShift + 1e-3f, "RT's bomb must stay a DANGER shade");
            Assert.Less(_cfg.SideHueShift, 1f / 12f, "past 30 degrees a shade stops reading as danger red");
            Assert.Greater(sl, 0.9f); Assert.Greater(sr, 0.9f);
            Assert.AreEqual(1f, vl, 1e-3f); Assert.AreEqual(1f, vr, 1e-3f);
        }

        [Test]
        public void APaletteWithNoDangerColourFallsBackToDangerRed()
        {
            // GetDangerSignalColor answers alpha 0 when the palette authors none.
            var left = _cfg.BombColor(true, new Color(0f, 0f, 0f, 0f));
            Assert.AreEqual(1f, left.a);
            Assert.Greater(left.r, 0.5f, "the fallback must still be a red, not black");
            Assert.AreNotEqual(_cfg.BombColor(true, default), _cfg.BombColor(false, default));
        }

        [Test]
        public void TheLaunchIsStrongestAtTheBombAndNeverInverts()
        {
            Assert.Greater(_cfg.SelfLaunchMultiplier, 0f, "a self-launch of 0 launches nobody");
            Assert.Greater(_cfg.SelfLaunchSeconds, 0f);
            Assert.GreaterOrEqual(_cfg.SelfLaunchEdgeStrength, 0f, "a negative edge strength would pull you INTO the bomb");
            Assert.LessOrEqual(_cfg.SelfLaunchEdgeStrength, 1f, "the edge of a blast must not throw harder than its heart");
        }

        [Test]
        public void TheBlastCatchesAHullThatFlewThroughItDuringTheLastFrame()
        {
            // A blast of radius 30 at the origin; the hull was 40 u short of it at the frame before last and is 40 u
            // past it now - outside at both ends, straight through it in between (a low frame rate at speed).
            Vector3 bomb = Vector3.zero, from = new Vector3(0f, 0f, -40f), now = new Vector3(0f, 0f, 40f);
            Assert.Greater(Vector3.Distance(now, bomb), 30f, "a point test misses it");
            Assert.AreEqual(0f, GrizzlyTriggerBombExecutor.ClosestApproach(bomb, from, now), 1e-4f);
        }

        [Test]
        public void ThePathTestIsThePointTestForAHullStandingStill()
        {
            var at = new Vector3(3f, 4f, 0f);
            Assert.AreEqual(5f, GrizzlyTriggerBombExecutor.ClosestApproach(Vector3.zero, at, at), 1e-4f);
        }

        [Test]
        public void AHullFlyingPastTheBlastIsNotCaught()
        {
            // A pass 50 u to the side of the bomb comes no closer than 50 u.
            Assert.AreEqual(50f, GrizzlyTriggerBombExecutor.ClosestApproach(Vector3.zero,
                new Vector3(50f, 0f, -100f), new Vector3(50f, 0f, 100f)), 1e-4f);
        }
    }

    /// <summary>
    /// The bomb's spike crown (<see cref="GrizzlyBombVisual.SpikeMesh"/>): twelve cones that must
    /// stay SEATED on the core whatever the core's shader does to it. The core's fresnel shader
    /// pushes every vertex a world unit along its normal, so the spikes carry radial normals to
    /// ride the same push, and their bases sit inside the core so retracting them is a scale.
    /// </summary>
    [TestFixture]
    public class GrizzlyBombSpikeMeshTests
    {
        const float CoreRadius = 0.5f;   // Unity's sphere mesh, the core's object space

        [Test]
        public void TwelveSpikesSpreadEvenly()
        {
            var axes = GrizzlyBombVisual.SpikeAxes();
            Assert.AreEqual(12, axes.Length);
            for (int i = 0; i < axes.Length; i++)
            {
                Assert.AreEqual(1f, axes[i].magnitude, 1e-4f, "a spike axis must be a direction");
                for (int j = i + 1; j < axes.Length; j++)
                    Assert.GreaterOrEqual(Vector3.Angle(axes[i], axes[j]), 60f,
                        "the icosahedron's nearest vertices are ~63 deg apart - two spikes this close would overlap");
            }
        }

        [Test]
        public void BasesHideInsideTheCoreAndTipsStandOutOfIt()
        {
            var mesh = GrizzlyBombVisual.SpikeMesh;
            var verts = mesh.vertices;
            Assert.AreEqual(12 * (GrizzlyBombVisual.SpikeSides + 1), verts.Length);
            int tips = 0;
            foreach (var v in verts)
            {
                if (Mathf.Abs(v.magnitude - GrizzlyBombVisual.SpikeTipRadius) < 1e-4f) { tips++; continue; }
                Assert.Less(v.magnitude, CoreRadius, "a spike's base must sit inside the core, or retracting it shows a floating cone");
            }
            Assert.AreEqual(12, tips);
            Assert.Greater(GrizzlyBombVisual.SpikeTipRadius, CoreRadius / 0.7f,
                "a tip must clear the core even well retracted");
        }

        [Test]
        public void NormalsAreRadialSoTheCorePushKeepsThemSeated()
        {
            var mesh = GrizzlyBombVisual.SpikeMesh;
            var verts = mesh.vertices;
            var normals = mesh.normals;
            for (int i = 0; i < verts.Length; i++)
                Assert.AreEqual(1f, Vector3.Dot(normals[i], verts[i].normalized), 1e-4f,
                    "a cone normal would push the spike sideways off the core by the shader's _Spread");
        }

        [Test]
        public void EveryTriangleUsesItsOwnSpike()
        {
            var tris = GrizzlyBombVisual.SpikeMesh.triangles;
            int per = GrizzlyBombVisual.SpikeSides + 1;
            Assert.AreEqual(12 * GrizzlyBombVisual.SpikeSides * 3, tris.Length);
            for (int t = 0; t < tris.Length; t += 3)
            {
                int spike = tris[t] / per;
                Assert.AreEqual(spike, tris[t + 1] / per);
                Assert.AreEqual(spike, tris[t + 2] / per);
            }
        }
    }
}
