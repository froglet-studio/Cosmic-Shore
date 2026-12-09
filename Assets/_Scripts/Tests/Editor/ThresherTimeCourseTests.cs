using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The Thresher Time course contract. Since 2026-12-09 a lap is CLUMPS of rings across the cell
    /// (<see cref="ThresherTimeCourse.Build"/>): every crossing is long enough that the aimed launch, not the cruise,
    /// is how it is flown, and every clump is a hairpin to plant through and launch out of. Asserted across a 400-seed
    /// sweep of every intensity, because a generated course is exactly the kind of thing that is fine on the seed you
    /// looked at. The vessel constants are read back off the shipped prefab, ThresherConfig.asset (which owns the
    /// sling's dials) and VesselTransformer.cs (the throttle's tracking rate), so a retune of any of them is seen.
    /// </summary>
    public class ThresherTimeCourseTests
    {
        // The race cell's derived shell - the same cell Headlong, Redline and Grizzly Time race in
        // (see RedlineCourseTests): Nucleus x1.22 -> 480, membrane x0.9 -> 1080.
        const float Inner = 480f;
        const float Outer = 1080f;
        const int Seeds = 400;

        static float CornerRadius(List<RaceGate> c, int i)
        {
            int n = c.Count;
            return RaceCourseGeometry.CornerRadius(c[(i - 1 + n) % n].Position, c[i].Position,
                                                   c[(i + 1) % n].Position);
        }

        // ── The vessel constants the whole ladder is derived from ────────────

        static string ReadText(string path)
        {
            Assert.IsTrue(File.Exists(path), $"{path} is missing");
            return File.ReadAllText(path);
        }

        static float AssetFloat(string path, string key)
        {
            var m = Regex.Match(ReadText(path), $@"^\s+{key}: ([-0-9.eE]+)\s*$", RegexOptions.Multiline);
            Assert.IsTrue(m.Success, $"{key} not found in {path}");
            return float.Parse(m.Groups[1].Value, System.Globalization.CultureInfo.InvariantCulture);
        }

        [Test]
        public void Course_constants_match_the_shipped_Thresher_and_its_sling()
        {
            const string prefab = "Assets/_Prefabs/Spacevessels/Thresher.prefab";
            const string config = "Assets/_SO_Assets/VesselActions/Thresher/ThresherConfig.asset";
            const string transformer = "Assets/_Scripts/Controller/Vessel/VesselTransformer.cs";
            const string why = " moved - ThresherTimeCourse states it as a constant and the whole ladder is cut against it. " +
                               "Update the constant, re-run the sweep and re-read THRESHERTIME.md §3.";

            Assert.AreEqual(ThresherTimeCourse.ThresherThrottleScaler, AssetFloat(prefab, "DefaultThrottleScaler"), 1e-4f, "Thresher DefaultThrottleScaler" + why);
            Assert.AreEqual(ThresherTimeCourse.ThresherMinimumSpeed, AssetFloat(prefab, "DefaultMinimumSpeed"), 1e-4f, "Thresher DefaultMinimumSpeed" + why);
            Assert.AreEqual(ThresherTimeCourse.ThresherRotationThrottleScaler, AssetFloat(prefab, "RotationThrottleScaler"), 1e-4f, "Thresher RotationThrottleScaler" + why);
            Assert.AreEqual(ThresherTimeCourse.ThresherTurnScaler,
                Mathf.Min(AssetFloat(prefab, "PitchScaler"), AssetFloat(prefab, "YawScaler")), 1e-4f, "Thresher Pitch/YawScaler" + why);
            Assert.AreEqual(ThresherTimeCourse.SandboxCruise, AssetFloat(config, "sandboxCruise"), 1e-4f, "ThresherConfig sandboxCruise" + why);
            Assert.AreEqual(ThresherTimeCourse.GameCruise, AssetFloat(config, "gameCruise"), 1e-4f, "ThresherConfig gameCruise" + why);
            Assert.AreEqual(ThresherTimeCourse.MaxBallSandbox, AssetFloat(config, "maxBall"), 1e-4f, "ThresherConfig maxBall" + why);
            Assert.AreEqual(ThresherTimeCourse.LockMax, AssetFloat(config, "lockMax"), 1e-4f, "ThresherConfig lockMax" + why);
            Assert.AreEqual(ThresherTimeCourse.LaunchBoost, AssetFloat(config, "launchBoost"), 1e-4f, "ThresherConfig launchBoost" + why);

            var lerp = Regex.Match(ReadText(transformer), @"const float LERP_AMOUNT = ([0-9.]+)f;");
            Assert.IsTrue(lerp.Success, $"LERP_AMOUNT not found in {transformer}");
            Assert.AreEqual(ThresherTimeCourse.ThrottleTrackingRate,
                float.Parse(lerp.Groups[1].Value, System.Globalization.CultureInfo.InvariantCulture), 1e-4f,
                "VesselTransformer.LERP_AMOUNT (the rate a sling bleeds to cruise)" + why);
        }

        [Test]
        public void Sling_ceiling_and_circles_match_the_shipped_Thresher()
        {
            Assert.AreEqual(125f, ThresherTimeCourse.CruiseSpeed, 0.01f, "15 floor + 110 throttle: cruise at full throttle");
            Assert.AreEqual(478.9f, ThresherTimeCourse.TopSpeed, 0.1f,
                "the ball's 2600 sandbox ceiling x 70/380. If it moved, so did every corner.");
            Assert.Greater(ThresherTimeCourse.TopSpeed, ThresherTimeCourse.OrbitSpinCap,
                "the ceiling must sit above the spin-up's own cap, or the wind-in buys nothing");
            Assert.AreEqual(154f, ThresherTimeCourse.OrbitSpinCap, 0.01f, "lockMax 2.2 x gameCruise 70");
            Assert.AreEqual(2298.7f, ThresherTimeCourse.BoostedSlingSpeed, 0.5f, "the ceiling out of the crosshair view, x4.8");

            // 479 u/s over 120 deg/s: a 229 u circle at the ceiling; 125 u/s over 120: 60 u cruising.
            Assert.AreEqual(228.7f, ThresherTimeCourse.FullSlingRadius, 0.5f, "full-sling radius changed - re-derive the ladder");
            Assert.AreEqual(59.7f, ThresherTimeCourse.CruiseRadius, 0.5f, "cruise radius changed - re-derive the safety floors");
        }

        [Test]
        public void Corner_radius_is_monotone_in_sling()
        {
            float previous = 0f;
            for (int step = 0; step <= 20; step++)
            {
                float radius = ThresherTimeCourse.CornerRadiusAtSling(step / 20f);
                Assert.GreaterOrEqual(radius, previous, $"radius must not shrink with sling (step {step})");
                previous = radius;
            }

            Assert.AreEqual(1f, ThresherTimeCourse.FastestSlingForCorner(ThresherTimeCourse.FullSlingRadius + 1f), 1e-4f);
            Assert.AreEqual(0f, ThresherTimeCourse.FastestSlingForCorner(ThresherTimeCourse.CruiseRadius - 1f), 1e-4f);
            Assert.AreEqual(0.5f, ThresherTimeCourse.FastestSlingForCorner(ThresherTimeCourse.CornerRadiusAtSling(0.5f)), 1e-3f,
                "the inverse must recover the sling the forward curve was evaluated at");
        }

        [Test]
        public void A_ceiling_sling_bleeds_over_one_to_two_full_sling_circles()
        {
            // The distance a release carries while it bleeds is what makes WHERE you let go a
            // DECISION: under one full-sling circle and the sling would be spent before it mattered;
            // over two and a release on one leg would still be running through the corner after it.
            float top = ThresherTimeCourse.TopSpeed;
            Assert.AreEqual(top, ThresherTimeCourse.LaunchSpeedAfter(top, 0f), 1e-3f, "a sling leaves at its release speed");
            float leftAfterTwo = (ThresherTimeCourse.LaunchSpeedAfter(top, 2f) - ThresherTimeCourse.CruiseSpeed)
                                 / (top - ThresherTimeCourse.CruiseSpeed);
            Assert.Less(leftAfterTwo, 0.1f, "two seconds after a ceiling sling, under a tenth of its excess should be left");

            float bleed = ThresherTimeCourse.BleedDistance(top, 0.9f);
            Assert.Greater(bleed, ThresherTimeCourse.FullSlingRadius, "a ceiling sling should carry the hull a real distance");
            Assert.Less(bleed, 2f * ThresherTimeCourse.FullSlingRadius, "a ceiling sling should not still be running two circles on");
            Assert.Greater(bleed, ThresherTimeCourse.BleedDistance(ThresherTimeCourse.OrbitSpinCap, 0.9f),
                "a wound-in sling must carry further than one released at the spin-up's own cap");
        }

        // ── The lap: clumps of rings across the cell (2026-12-09) ────────────

        // Garrett, 2026-12-09: "thresher and tiger moth have abilities that are fun for covering large distances at
        // once. their time arcade maps at all intensity levels need to be designed to send players across the cell to
        // different clumps of rings, so they are encouraged to use these fun abilities."

        static List<RaceGate> Lap(int intensity, int seed) => ThresherTimeCourse.Build(seed, intensity);

        static int Per(int intensity) => ThresherTimeCourse.ClumpSettings.ForIntensity(intensity).RingsPerClump;

        static bool IsCrossing(int intensity, int leg) => leg % Per(intensity) == Per(intensity) - 1;

        [Test]
        public void Every_intensity_yields_a_closed_lap_of_clumps()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var s = ThresherTimeCourse.ClumpSettings.ForIntensity(intensity);
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var c = Lap(intensity, seed);
                    Assert.AreEqual(ThresherTimeCourse.RingsPerLap(intensity), c.Count, $"i{intensity} seed {seed}: ring count");
                    Assert.AreEqual(s.Clumps * s.RingsPerClump, c.Count, $"i{intensity}: clumps x rings");
                    foreach (var g in c)
                    {
                        Assert.AreEqual(1f, g.Axis.magnitude, 1e-3f, "gate axis must be unit");
                        Assert.AreEqual(s.RingRadius, g.Radius, 1e-3f, "mouth radius");
                    }
                }
            }
        }

        [Test]
        public void Gate_zero_sits_on_the_spawn_pole()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
                for (int seed = 1; seed <= Seeds; seed++)
                    Assert.Less(RaceCourseGeometry.Angle(Lap(intensity, seed)[0].Position, Vector3.up),
                        0.1f, $"i{intensity} seed {seed}: gate 0 is off the spawn pole");
        }

        [Test]
        public void Every_mouth_stays_inside_the_cell_shell()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
                for (int seed = 1; seed <= Seeds; seed++)
                    foreach (var g in Lap(intensity, seed))
                    {
                        float r = g.Position.magnitude;
                        Assert.GreaterOrEqual(r - g.Radius, Inner, $"i{intensity} seed {seed}: a mouth reaches the nucleus");
                        Assert.LessOrEqual(r + g.Radius, Outer - 20f, $"i{intensity} seed {seed}: a mouth reaches the membrane");
                    }
        }

        [Test]
        public void No_two_mouths_are_within_a_ring_diameter()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                float min = ThresherTimeCourse.ClumpSettings.ForIntensity(intensity).RingRadius * 2f;
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var c = Lap(intensity, seed);
                    for (int i = 0; i < c.Count; i++)
                        for (int j = i + 1; j < c.Count; j++)
                            Assert.Greater((c[i].Position - c[j].Position).magnitude, min,
                                $"i{intensity} seed {seed}: gates {i} and {j} overlap");
                }
            }
        }

        /// <summary>The ask itself. Every leg from one clump to the next CROSSES the cell (1,000 u at least, against a
        /// 2,160 u cell; 8 s at cruise), far past where a ceiling sling has bled out (~404 u), so the aimed launch - not
        /// the cruise - is how a crossing is flown; and every clump lands somewhere the lap has not been.</summary>
        [Test]
        public void Every_crossing_crosses_the_cell_to_a_clump_of_its_own()
        {
            float bleed = ThresherTimeCourse.BleedDistance(ThresherTimeCourse.TopSpeed, 0.9f);
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                int per = Per(intensity);
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var c = Lap(intensity, seed);
                    int n = c.Count;
                    for (int i = 0; i < n; i++)
                    {
                        float leg = (c[(i + 1) % n].Position - c[i].Position).magnitude;
                        if (IsCrossing(intensity, i))
                        {
                            Assert.GreaterOrEqual(leg, 990f, $"i{intensity} seed {seed}: crossing {i} does not cross the cell");
                            Assert.Greater(leg, 2f * bleed, $"i{intensity} seed {seed}: a ceiling sling would fly crossing {i} on its own");
                        }
                        else
                        {
                            Assert.Less(leg, 400f, $"i{intensity} seed {seed}: leg {i} is a crossing inside a clump");
                        }
                    }
                    for (int i = 0; i < n; i++)
                        for (int j = i + 1; j < n; j++)
                            if (i / per != j / per)
                                Assert.Greater((c[i].Position - c[j].Position).magnitude, 900f,
                                    $"i{intensity} seed {seed}: rings {i} and {j} of two clumps are close");
                }
            }
        }

        /// <summary>A clump is a hairpin you can fly at cruise (an AI that never slings, or a person who does not want
        /// to): every corner well outside the 60 u cruise circle. I1's hairpin holds a ceiling sling; from I2 it is
        /// tighter than the full-sling circle, so the sling is planted at the clump or bled before it.</summary>
        [Test]
        public void Every_hairpin_is_flyable_at_cruise_and_the_ladder_tightens_it()
        {
            float previous = float.MaxValue;
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var s = ThresherTimeCourse.ClumpSettings.ForIntensity(intensity);
                Assert.Less(s.HairpinRadius, previous, $"i{intensity}: the hairpin must tighten up the ladder");
                previous = s.HairpinRadius;
                if (intensity == 1)
                    Assert.GreaterOrEqual(s.HairpinRadius, ThresherTimeCourse.FullSlingRadius, "i1's hairpin holds a ceiling sling");
                else
                    Assert.Less(s.HairpinRadius, ThresherTimeCourse.FullSlingRadius, $"i{intensity}'s hairpin costs sling");

                int per = s.RingsPerClump;
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var c = Lap(intensity, seed);
                    for (int i = 0; i < c.Count; i++)
                    {
                        if (i % per == 0 || i % per == per - 1) continue;   // the apex rings: both legs in the clump
                        Assert.Greater(CornerRadius(c, i), 1.6f * ThresherTimeCourse.CruiseRadius,
                            $"i{intensity} seed {seed}: the hairpin at {i} is too tight to fly at cruise");
                    }
                }
            }
        }

        /// <summary>Every ring faces the way the lap is flown through it: a clump's rings along its arc, its first ring
        /// toward the crossing that arrives, its last toward the crossing that leaves (so a launch from the last ring is
        /// already on the line).</summary>
        [Test]
        public void Every_ring_faces_along_the_flight()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
                for (int seed = 1; seed <= Seeds; seed++)
                {
                    var c = Lap(intensity, seed);
                    int n = c.Count;
                    for (int i = 0; i < n; i++)
                    {
                        Vector3 arrive = c[i].Position - c[(i - 1 + n) % n].Position;
                        Vector3 leave = c[(i + 1) % n].Position - c[i].Position;
                        Assert.Less(RaceCourseGeometry.Angle(c[i].Axis, arrive), 60f,
                            $"i{intensity} seed {seed}: ring {i} faces away from the leg into it");
                        Assert.Less(RaceCourseGeometry.Angle(c[i].Axis, leave), 60f,
                            $"i{intensity} seed {seed}: ring {i} faces away from the leg out of it");
                    }
                }
        }

        [Test]
        public void The_ladder_adds_clumps_and_shrinks_the_mouths()
        {
            int clumps = 0;
            float mouth = float.MaxValue;
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var s = ThresherTimeCourse.ClumpSettings.ForIntensity(intensity);
                Assert.GreaterOrEqual(s.Clumps, clumps, $"i{intensity} has fewer clumps");
                Assert.Less(s.RingRadius, mouth, $"i{intensity}'s mouth is not smaller");
                clumps = s.Clumps;
                mouth = s.RingRadius;
            }
            Assert.AreEqual(3, ThresherTimeCourse.ClumpSettings.ForIntensity(1).Clumps, "i1 is a triangle");
            Assert.AreEqual(4, ThresherTimeCourse.ClumpSettings.ForIntensity(4).Clumps, "i4 is a tetrahedron");
        }

        [Test]
        public void Course_is_deterministic_per_seed_and_differs_between_seeds()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
            {
                var a = Lap(intensity, 12345);
                var b = Lap(intensity, 12345);
                var other = Lap(intensity, 12346);
                float moved = 0f;
                for (int i = 0; i < a.Count; i++)
                {
                    Assert.AreEqual(0f, (a[i].Position - b[i].Position).magnitude, 1e-5f, "positions");
                    Assert.AreEqual(0f, (a[i].Axis - b[i].Axis).magnitude, 1e-5f, "axes");
                    moved = Mathf.Max(moved, (a[i].Position - other[i].Position).magnitude);
                }
                Assert.Greater(moved, 100f, $"i{intensity}: two seeds lay the same lap");
            }
        }

        /// <summary>The Belfry on the real lap: its maces swing across the crossings only (a hairpin's legs are under
        /// <see cref="ThresherBelfry.MaceMinLeg"/>), and the arena can carry every prism it poses.</summary>
        [Test]
        public void The_Belfry_hangs_its_maces_on_the_crossings_and_stays_in_budget()
        {
            for (int intensity = 1; intensity <= 4; intensity++)
                for (int seed = 1; seed <= 40; seed++)
                {
                    var c = Lap(intensity, seed);
                    var layout = new ThresherBelfry.Layout();
                    ThresherBelfry.Build(c, intensity, layout);
                    Assert.AreEqual(c.Count, layout.Rings.Count);
                    Assert.LessOrEqual(layout.Parts.Count, 600, $"i{intensity} seed {seed}: moving prisms posed every frame");
                    foreach (var mace in layout.Maces)
                        Assert.IsTrue(IsCrossing(intensity, mace.Gate), $"i{intensity} seed {seed}: a mace hangs in a clump");
                    if (intensity >= 3)
                    {
                        int crossings = ThresherTimeCourse.ClumpSettings.ForIntensity(intensity).Clumps;
                        int perLeg = ThresherBelfry.SpecFor(intensity).MacesPerLeg;
                        Assert.AreEqual(crossings * perLeg, layout.Maces.Count, $"i{intensity} seed {seed}: a mace on every crossing");
                    }
                }
        }
    }
}
