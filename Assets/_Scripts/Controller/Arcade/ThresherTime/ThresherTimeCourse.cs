using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Thresher's circuit, stated against the THRESHER's own flight model - every number below
    /// is read off Thresher.prefab, ThresherConfig.asset and VesselTransformer rather than picked
    /// by eye. The lap is CLUMPS of rings across the cell (<see cref="Build"/>, since 2026-12-09); until then it was
    /// <see cref="HeadlongCircuit"/>'s octagon cut against the curve below.
    ///
    /// <para><b>The Thresher's speed is not its throttle.</b> It cruises at <c>15 + 110</c> =
    /// 125 u/s at full throttle and turns at a flat 120 deg/s (`RotationThrottleScaler` 0, so the
    /// rate never grows with speed) - a 60 u circle. Everything past cruise comes from SLINGING
    /// (THRESHER.md §4-§4a, §5a): a full LT pull stops the ball and plants it, the ship hooks onto
    /// an orbit round it, the orbit spins up, and RT - the chain's rigidity - winds it in, which
    /// spins it up further by angular momentum (<c>ThresherChainSolver.StepElasticRadius</c>: the
    /// orbit's speed scales by old radius / new radius). Letting go throws the hull off the circle
    /// at the orbit's speed. The orbit's speed is clamped by the BALL's ceiling,
    /// <c>maxBall x gameCruise / sandboxCruise</c> = 479 u/s, so that is the sling's top speed.
    /// Measured with the shipped solver at ThresherConfig's analog dials (THRESHERTIME.md §1): a
    /// rigid plant held 1 s leaves at ~230 u/s, a slack orbit held 2 s then wound in leaves at
    /// ~360, held 3 s at ~450.</para>
    ///
    /// <para><b>A sling is the hull's OWN momentum, not a push.</b> The Thresher flies the vector
    /// flight model, whose grip snaps momentum onto the nose every frame outside a drift - so,
    /// unlike the Grizzly's world-space blast launch, the hull turns ALL of a sling at its 120
    /// deg/s, on a circle that grows with the speed: 229 u at the ceiling, 60 u at cruise. And the
    /// throttle bleeds it back to cruise at <c>LERP_AMOUNT</c> 1.5/s (the towed ball's tug a
    /// little faster). <see cref="CornerRadiusAtSling"/> is the curve, the same shape
    /// <see cref="GrizzlyTimeCourse.CornerRadiusAtLaunch"/> is for the Grizzly.</para>
    ///
    /// <para><b>So a corner is one question: how much sling is it worth?</b> A corner wider than
    /// the full-sling circle keeps a ceiling launch; a tighter one throws it wide, and the pilot
    /// either lets the sling bleed before the turn-in or turns the corner by planting at it - the
    /// plant is itself a corner, any angle round the ball, and the next sling. The cut's
    /// reference circle (229 u) is within 8% of the Grizzly's full-launch circle (211 u), so the
    /// Grizzly Time corner profiles produce the same ladder here; the floors, the curve and the
    /// leg rule are the Thresher's.</para>
    ///
    /// <para><b>The curve is the STEADY-STATE circle at the speed held</b>, and a sling's speed is
    /// not held: it bleeds (<see cref="LaunchSpeedAfter"/>). A corner taken a second after the
    /// release is taken on a smaller circle than the release speed's. The ladder states what a
    /// corner COSTS a launch carried into it, which is the decision the pilot makes.</para>
    /// </summary>
    public static class ThresherTimeCourse
    {
        // ── The vessel this course is cut for ────────────────────────────────
        // ThresherTimeCourseTests reads every one of these back off its asset (or source file).

        /// <summary>`DefaultThrottleScaler` on Thresher.prefab (ThresherVesselTransformer) - the
        /// throttle's span.</summary>
        public const float ThresherThrottleScaler = 110f;

        /// <summary>`DefaultMinimumSpeed` on Thresher.prefab - the floor under the throttle.</summary>
        public const float ThresherMinimumSpeed = 15f;

        /// <summary>`RotationThrottleScaler` on Thresher.prefab. 0: the turn rate does not grow
        /// with speed, so the circle grows in proportion to it.</summary>
        public const float ThresherRotationThrottleScaler = 0f;

        /// <summary>The smaller of `PitchScaler` (120) and `YawScaler` (120) on Thresher.prefab -
        /// the axis `VesselTransformer.MaxTurnRateDegreesPerSecond` reads.</summary>
        public const float ThresherTurnScaler = 120f;

        /// <summary>`dials.sandboxCruise` on ThresherConfig.asset - the 2D sandbox's cruise, which
        /// every chain dial is authored in (THRESHER.md §4).</summary>
        public const float SandboxCruise = 380f;

        /// <summary>`dials.gameCruise` on ThresherConfig.asset - the game cruise the dials are
        /// scaled to (k = gameCruise / sandboxCruise).</summary>
        public const float GameCruise = 70f;

        /// <summary>`dials.maxBall` on ThresherConfig.asset, in SANDBOX units - the ball's speed
        /// cap, which also clamps the planted orbit's speed (`ThresherChainSolver` clamps
        /// `LockSpeed` to `MaxBallSpeed`), so it is the sling's ceiling.</summary>
        public const float MaxBallSandbox = 2600f;

        /// <summary>`dials.lockMax` on ThresherConfig.asset - where the orbit's own spin-up stops,
        /// as a multiple of `gameCruise` (154 u/s). Only the wind-in carries an orbit past it.</summary>
        public const float LockMax = 2.2f;

        /// <summary>`launchBoost` on ThresherConfig.asset - EVERY aimed launch (out of the crosshair
        /// view) leaves this many times the orbit's speed, whatever its timing. Until 2026-10-13 this
        /// was Time L5's x1.6 "Perfect Release" on a timing window.</summary>
        public const float LaunchBoost = 4.8f;

        /// <summary>`LERP_AMOUNT` in VesselTransformer.cs (a C# constant, not an asset): the rate
        /// at which the throttle's step pulls the hull's speed toward its target, so the rate a
        /// sling bleeds back to cruise.</summary>
        public const float ThrottleTrackingRate = 1.5f;

        // ── The speeds ───────────────────────────────────────────────────────

        /// <summary>Cruise at full throttle: <c>DefaultMinimumSpeed + DefaultThrottleScaler</c>,
        /// 125 u/s. (Neutral sticks fly at <see cref="GameCruise"/>, 70.)</summary>
        public const float CruiseSpeed = ThresherMinimumSpeed + ThresherThrottleScaler;

        /// <summary>The sling's ceiling, in game units: <c>maxBall x gameCruise / sandboxCruise</c>,
        /// ~479 u/s - the fastest an orbit may spin, so the fastest a release leaves.</summary>
        public const float SlingCeiling = MaxBallSandbox * GameCruise / SandboxCruise;

        /// <summary>Where the orbit's own spin-up stops: <c>lockMax x gameCruise</c>, 154 u/s at
        /// Time at rest. The wind-in carries the orbit past it, up to <see cref="SlingCeiling"/>.</summary>
        public const float OrbitSpinCap = LockMax * GameCruise;

        /// <summary>The fastest a Thresher can ever leave a sling: the ceiling out of the crosshair
        /// view, boosted (~2299 u/s). Every human's aimed launch takes the boost, so this is reachable
        /// by anyone who winds a sling to the ceiling - the ladder is still cut against the UNBOOSTED
        /// ceiling (THRESHERTIME.md §3, "the boost outruns the ladder"). The number the scene's
        /// detection clamp has to cover.</summary>
        public const float BoostedSlingSpeed = SlingCeiling * LaunchBoost;

        /// <summary>Turn rate at <paramref name="speed"/>, deg/s - the transformer's own formula,
        /// <c>speed x RotationThrottleScaler + min(Pitch, Yaw)</c>. A flat 120 for the Thresher.</summary>
        public static float TurnRateDegPerSec(float speed) =>
            speed * ThresherRotationThrottleScaler + ThresherTurnScaler;

        // ── The sling ────────────────────────────────────────────────────────

        /// <summary>Speed carried at a share <paramref name="sling"/> in [0,1] of the sling's span
        /// above cruise: 479 u/s at a full (ceiling) sling, 125 cruising.</summary>
        public static float SpeedAtSling(float sling) =>
            CruiseSpeed + (SlingCeiling - CruiseSpeed) * Mathf.Clamp01(sling);

        /// <summary>Top speed: a sling at the ceiling. ~479 u/s.</summary>
        public static float TopSpeed => SpeedAtSling(1f);

        /// <summary>The steady circle a Thresher flies at sling share <paramref name="sling"/>:
        /// ~229 u at the ceiling, ~60 u cruising. Speed over turn rate - grip keeps a sling on the
        /// nose, so the whole of it turns at the hull's rate.</summary>
        public static float CornerRadiusAtSling(float sling)
        {
            float v = SpeedAtSling(sling);
            return v / (TurnRateDegPerSec(v) * Mathf.Deg2Rad);
        }

        /// <summary>THE number the course is cut around: the tightest corner a Thresher holds
        /// without giving up any of a ceiling sling. ~229 u.</summary>
        public static float FullSlingRadius => CornerRadiusAtSling(1f);

        /// <summary>The cruise circle at full throttle - ~60 u. Every floor sits well above it, so
        /// a pilot who never slings (and every AI, which cannot) holds every corner at cruise.</summary>
        public static float CruiseRadius => CornerRadiusAtSling(0f);

        /// <summary>
        /// The most sling a Thresher can carry through a corner of <paramref name="radius"/>, by
        /// inverting <see cref="CornerRadiusAtSling"/> (monotone: speed over a turn rate that does
        /// not shrink with speed). 1 at or above <see cref="FullSlingRadius"/>.
        /// </summary>
        public static float FastestSlingForCorner(float radius)
        {
            if (radius >= FullSlingRadius) return 1f;
            if (radius <= CruiseRadius) return 0f;
            float lo = 0f, hi = 1f;
            for (int i = 0; i < 40; i++)
            {
                float mid = 0.5f * (lo + hi);
                if (CornerRadiusAtSling(mid) > radius) hi = mid; else lo = mid;
            }
            return lo;
        }

        /// <summary>Speed the Thresher carries through a corner of <paramref name="radius"/>.</summary>
        public static float FastestSpeedForCorner(float radius) =>
            SpeedAtSling(FastestSlingForCorner(radius));

        /// <summary>
        /// A sling's speed <paramref name="seconds"/> after it left at <paramref name="releaseSpeed"/>:
        /// the throttle's step pulls the hull back to cruise exponentially, at
        /// <see cref="ThrottleTrackingRate"/>. The towed ball's tug makes the real bleed a little
        /// faster (measured: a 452 u/s release is at ~192 u/s a second later; this says ~198).
        /// </summary>
        public static float LaunchSpeedAfter(float releaseSpeed, float seconds) =>
            CruiseSpeed + (releaseSpeed - CruiseSpeed) * Mathf.Exp(-ThrottleTrackingRate * Mathf.Max(0f, seconds));

        /// <summary>
        /// How far a sling released at <paramref name="releaseSpeed"/> carries the hull while it
        /// bleeds <paramref name="bledShare"/> (0..1) of its excess over cruise - the integral of
        /// <see cref="LaunchSpeedAfter"/>. ~404 u for a ceiling sling to bleed 90%: the length a leg
        /// needs for a release at the ceiling to be SPENT on it rather than thrown into the next
        /// corner.
        /// </summary>
        public static float BleedDistance(float releaseSpeed, float bledShare)
        {
            float share = Mathf.Clamp(bledShare, 0f, 0.999f);
            float t = -Mathf.Log(1f - share) / ThrottleTrackingRate;
            return CruiseSpeed * t + (releaseSpeed - CruiseSpeed) * share / ThrottleTrackingRate;
        }

        // ── The course: clumps of rings across the cell (2026-12-09) ─────────

        /// <summary>
        /// The shipped lap at <paramref name="intensity"/>: <see cref="ClumpSettings.Clumps"/> CLUMPS of rings on
        /// opposite sides of the cell, flown in order and closed into a lap (Garrett, 2026-12-09: "thresher and tiger moth
        /// have abilities that are fun for covering large distances at once. their time arcade maps at all intensity
        /// levels need to be designed to send players across the cell to different clumps of rings").
        ///
        /// <para><b>A crossing is where the sling pays.</b> Between clumps the line runs 1,000 to 1,500 u straight across
        /// the cell: at cruise that is 8 to 12 s, and an aimed launch (x4.8, up to 2,299 u/s, bleeding back at 1.5/s,
        /// so ~1,450 u carried above cruise) covers it in about a second. On Headlong's octagon (until 2026-12-09) every
        /// leg was 470-610 u and a launch was thrown wide of the next corner.</para>
        ///
        /// <para><b>A clump is a hairpin round one point.</b> Its rings sit on an arc of
        /// <see cref="ClumpSettings.HairpinRadius"/> about the clump's centre, tangent to the crossing that arrives and
        /// to the crossing that leaves, so the arc turns the flight from one to the other. Plant there, swing through the
        /// rings and let go on the next crossing's line: a plant is itself a corner (THRESHERTIME.md §1), and this is the
        /// corner every clump asks for. A pilot who never slings flies the arc at cruise: its radius is at least 2.5
        /// times the 60 u cruise circle on every rung.</para>
        ///
        /// <para><b>The ladder.</b> I1 and I2 are a triangle of three clumps (a 120 degree hairpin each), I3 and I4 a
        /// loop round the four corners of a tetrahedron, so the crossings leave the spawn plane. The hairpin tightens
        /// (260 -> 150 u: I1's holds a ceiling sling, 229 u, the rest must be planted or bled), the mouths shrink
        /// (Headlong's 96 -> 46), and the clumps wander further off the regular shape (8 -> 18 degrees). The Belfry
        /// swings the rings on top of it (<see cref="ThresherBelfry"/>).</para>
        ///
        /// <para>Pure: <see cref="RaceCourseGeometry.Rng"/> only, so every peer lays the same lap from the seed. Ring 0
        /// sits on the spawn pole (the one direction every pilot on the equatorial spawn ring is equidistant from) and
        /// every ring stays inside the course shell. ThresherTimeCourseTests holds each property over many seeds.</para>
        /// </summary>
        public static List<RaceGate> Build(int seed, int intensity)
        {
            var s = ClumpSettings.ForIntensity(intensity);
            var rng = new RaceCourseGeometry.Rng(seed);
            int n = Mathf.Max(3, s.Clumps);
            int k = Mathf.Max(2, s.RingsPerClump);

            // The regular shape, clump 0 on the pole; then every other clump wanders off it.
            var centres = new Vector3[n];
            for (int j = 0; j < n; j++)
            {
                Vector3 v = Corner(n, j);
                if (j > 0) v = RaceCourseGeometry.Deflect(ref rng, v, s.JitterDegrees);
                centres[j] = v * s.ClumpSphereRadius;
            }

            var gates = new List<RaceGate>(n * k);
            for (int j = 0; j < n; j++)
            {
                Vector3 o = centres[j];
                Vector3 arrive = RaceCourseGeometry.SafeNormalize(o - centres[(j + n - 1) % n], Vector3.forward);
                Vector3 leave = RaceCourseGeometry.SafeNormalize(centres[(j + 1) % n] - o, arrive);
                // The hairpin's frame: m along the flight at the arc's middle, inward toward where the turn goes.
                Vector3 m = RaceCourseGeometry.SafeNormalize(arrive + leave, RaceCourseGeometry.Perpendicular(arrive));
                Vector3 inward = RaceCourseGeometry.SafeNormalize(leave - arrive, RaceCourseGeometry.Perpendicular(m));
                float turn = RaceCourseGeometry.Angle(arrive, leave) * Mathf.Deg2Rad;
                for (int r = 0; r < k; r++)
                {
                    float theta = -0.5f * turn + turn * r / (k - 1);
                    Vector3 p = o + s.HairpinRadius * (-inward * Mathf.Cos(theta) + m * Mathf.Sin(theta));
                    Vector3 axis = RaceCourseGeometry.SafeNormalize(inward * Mathf.Sin(theta) + m * Mathf.Cos(theta), m);
                    gates.Add(new RaceGate(p, axis, s.RingRadius));
                }
            }

            // Ring 0 onto the pole, then a seeded spin about it: the lap's orientation differs every race.
            Vector3 first = RaceCourseGeometry.SafeNormalize(gates[0].Position, Vector3.up);
            Vector3 tilt = Vector3.Cross(first, Vector3.up);
            float tiltAngle = RaceCourseGeometry.Angle(first, Vector3.up) * Mathf.Deg2Rad;
            tilt = tilt.sqrMagnitude > 1e-8f ? tilt.normalized : Vector3.zero;   // RotateAbout takes a unit axis
            float spin = rng.Range(0f, 2f * Mathf.PI);
            for (int i = 0; i < gates.Count; i++)
            {
                Vector3 p = gates[i].Position, a = gates[i].Axis;
                if (tilt.sqrMagnitude > 1e-8f && tiltAngle > 1e-5f)
                {
                    p = RaceCourseGeometry.RotateAbout(p, tilt, tiltAngle);
                    a = RaceCourseGeometry.RotateAbout(a, tilt, tiltAngle);
                }
                p = RaceCourseGeometry.RotateAbout(p, Vector3.up, spin);
                a = RaceCourseGeometry.RotateAbout(a, Vector3.up, spin);
                gates[i] = new RaceGate(p, RaceCourseGeometry.SafeNormalize(a, Vector3.forward), gates[i].Radius);
            }
            return gates;
        }

        /// <summary>Clump <paramref name="j"/> of the regular shape, a unit vector: three on a great circle through the
        /// pole, 120 degrees apart; or the four corners of a tetrahedron with one on the pole.</summary>
        public static Vector3 Corner(int clumps, int j)
        {
            if (clumps == 4)
            {
                if (j == 0) return Vector3.up;
                float polar = Mathf.Acos(-1f / 3f);
                float azimuth = (j - 1) * 2f * Mathf.PI / 3f;
                return new Vector3(Mathf.Sin(polar) * Mathf.Cos(azimuth), Mathf.Cos(polar), Mathf.Sin(polar) * Mathf.Sin(azimuth));
            }
            float a = j * 2f * Mathf.PI / Mathf.Max(3, clumps);
            return new Vector3(Mathf.Sin(a), Mathf.Cos(a), 0f);
        }

        /// <summary>Rings a lap lays at <paramref name="intensity"/>: clumps x rings a clump.</summary>
        public static int RingsPerLap(int intensity)
        {
            var s = ClumpSettings.ForIntensity(intensity);
            return Mathf.Max(3, s.Clumps) * Mathf.Max(2, s.RingsPerClump);
        }

        /// <summary>One rung of the clump course.</summary>
        public struct ClumpSettings
        {
            /// <summary>Clumps a lap: 3 is a triangle, 4 the corners of a tetrahedron.</summary>
            public int Clumps;

            /// <summary>Rings in a clump's hairpin: entry, apex, exit.</summary>
            public int RingsPerClump;

            /// <summary>The hairpin's radius about the clump's centre (u): where to plant, and the circle a pilot who
            /// never slings flies through the clump.</summary>
            public float HairpinRadius;

            /// <summary>How far every clump's centre is from the cell's centre (u). With the hairpin bulging outward from
            /// it, this keeps every mouth inside the shell (measured [705, 1016] u).</summary>
            public float ClumpSphereRadius;

            /// <summary>How far each clump but the first wanders off the regular shape (degrees).</summary>
            public float JitterDegrees;

            /// <summary>The mouth: Headlong's, as before (a sling arrives at a Rhino's pace on a hull that turns at
            /// 120 deg/s).</summary>
            public float RingRadius;

            public static ClumpSettings ForIntensity(int intensity)
            {
                int i = Mathf.Clamp(intensity, 1, 4) - 1;
                return new ClumpSettings
                {
                    Clumps = new[] { 3, 3, 4, 4 }[i],
                    RingsPerClump = 3,
                    HairpinRadius = new[] { 260f, 210f, 180f, 150f }[i],
                    ClumpSphereRadius = new[] { 660f, 720f, 770f, 810f }[i],
                    JitterDegrees = new[] { 8f, 14f, 12f, 18f }[i],
                    RingRadius = new[] { 96f, 72f, 58f, 46f }[i],
                };
            }
        }
    }
}
