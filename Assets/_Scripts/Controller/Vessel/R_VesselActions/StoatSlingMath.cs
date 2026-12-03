using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The pure arithmetic of the Stoat's slingshot, the SWING (<c>R_VesselActions/STOAT.md</c> §2, <c>STOAT_DIPOLE.md</c> §1b):
    /// what a squeeze is worth, where the hole goes, how far and how fast it turns you, and when the autopilot presses and lets
    /// go. No scene, no time, no input device — every method is a function of its arguments, so <c>StoatSlingTests</c> hold it
    /// directly and the executor only applies it. The catch orbit's, the aimed exit's, the trampoline's and the crystal
    /// style's arithmetic was deleted with them (2026-11-21).
    /// </summary>
    public static class StoatSlingMath
    {
        /// <summary>
        /// The squeeze, 0–1. A device with real analog triggers reports its travel; one without
        /// (keyboard, mouse, touch all write a binary 0/1 into the same field) ramps with hold time
        /// over <paramref name="rampSeconds"/>, so "hold longer = bigger" is the same verb
        /// everywhere; the autopilot writes no trigger and takes a fixed squeeze.
        /// </summary>
        public static float Hold01(float rawAnalog, float heldSeconds, bool hasAnalogTriggers, float rampSeconds,
            bool autopilot, float autopilotHold01)
        {
            if (autopilot) return Mathf.Clamp01(autopilotHold01);
            if (hasAnalogTriggers) return Mathf.Clamp01(rawAnalog);
            return rampSeconds > 0f ? Mathf.Clamp01(heldSeconds / rampSeconds) : 1f;
        }

        /// <summary>
        /// The squeeze a hold has reached: the DEEPEST sample so far, never the latest. A real trigger
        /// is let go over several frames — its travel sweeps back down through the samples before
        /// it crosses the deadzone and the release edge fires — so the latest sample at release is
        /// ~the deadzone. The keyboard ramp and the autopilot's fixed squeeze never fall, so for them peak == latest.
        /// </summary>
        public static float Peak(float peakSoFar, float sample) => Mathf.Max(Mathf.Clamp01(peakSoFar), Mathf.Clamp01(sample));

        // ------------------------------------------------------------------ the autopilot's press

        /// <summary>
        /// The autopilot's turn: given its target in the HULL's local frame, press when the target
        /// is at least <paramref name="minTurnDegrees"/> off the nose on the hull's horizontal and
        /// <paramref name="minDistance"/> away, on the side it wants to turn (target to the left,
        /// x &lt; 0, → the left trigger). A target behind the hull counts as a full turn toward its side.
        /// </summary>
        public static bool TryAutopilotSide(Vector3 targetLocal, float minTurnDegrees, float minDistance, out bool turnLeft)
        {
            turnLeft = targetLocal.x < 0f;
            var flat = new Vector2(targetLocal.x, targetLocal.z);
            if (flat.sqrMagnitude < 1e-6f || targetLocal.magnitude < minDistance) return false;
            float offNose = Mathf.Abs(Mathf.Atan2(targetLocal.x, targetLocal.z)) * Mathf.Rad2Deg;
            return offNose >= minTurnDegrees;
        }

        /// <summary>
        /// Whether an autopilot presses for the warp alone: its target at least <paramref name="warpDistance"/> away, at any
        /// bearing (0 = never). <see cref="TryAutopilotSide"/> never fires with the target dead ahead, so without this a
        /// lined-up AI never earns the swing's warp down a straight.
        /// </summary>
        public static bool WantsWarp(Vector3 targetLocal, float warpDistance) =>
            warpDistance > 0f && targetLocal.magnitude >= warpDistance;

        /// <summary>
        /// Whether the autopilot presses, and on which side the hole goes: for a turn it wants (<see cref="TryAutopilotSide"/>),
        /// or for the warp alone on a long leg (<see cref="WantsWarp"/>; 0 = never).
        /// </summary>
        public static bool AutopilotPress(Vector3 targetLocal, float minTurnDegrees, float minDistance, float warpDistance,
            out bool turnLeft) =>
            TryAutopilotSide(targetLocal, minTurnDegrees, minDistance, out turnLeft) | WantsWarp(targetLocal, warpDistance);

        // ------------------------------------------------------------------ the fling's (optional) push and its momentum

        /// <summary>The push at a fling: <paramref name="speed"/> × lerp(min, max, the deepest squeeze), u/s.</summary>
        public static float SlingBoost(float speed, float peak01, float minFraction, float maxFraction) =>
            Mathf.Max(0f, speed) * Mathf.Lerp(Mathf.Max(0f, minFraction), Mathf.Max(0f, maxFraction), Mathf.Clamp01(peak01));

        /// <summary>The push a fling may add: <paramref name="kick"/>, but never past <paramref name="capShare"/> × the speed at
        /// the fling.</summary>
        public static float CappedKick(float kick, float releaseSpeed, float capShare) =>
            Mathf.Clamp(kick, 0f, Mathf.Max(0f, (capShare - 1f) * releaseSpeed));

        /// <summary>
        /// The push, capped so <paramref name="flightClock"/> × the push (the speed the world sees it add) is never past
        /// <paramref name="capCruise"/> × <paramref name="cruiseSpeed"/>. A clock below 1 does not raise the cap.
        /// </summary>
        public static float WarpCappedKick(float kick, float flightClock, float cruiseSpeed, float capCruise) =>
            Mathf.Clamp(kick, 0f, Mathf.Max(0f, capCruise) * Mathf.Max(0f, cruiseSpeed) / Mathf.Max(1f, flightClock));

        /// <summary>
        /// A fling's momentum as a flight-clock warp: the swing's <paramref name="releaseClock"/> × the
        /// <paramref name="timing01"/>, fading linearly to 1 over <paramref name="seconds"/>.
        /// </summary>
        public static float MomentumWarp(float releaseClock, float timing01, float age, float seconds)
        {
            if (seconds <= 0f || age >= seconds || age < 0f) return 1f;
            float top = 1f + (Mathf.Max(1f, releaseClock) - 1f) * Mathf.Clamp01(timing01);
            return 1f + (top - 1f) * (1f - age / seconds);
        }

        /// <summary>
        /// The share of the stick's turn rate the Stoat keeps at flight clock <paramref name="clock"/> (Yash, 2026-12-03: "the
        /// faster the vessels move, the more controlled its orientation should be on the thumbsticks"). The warp runs the
        /// whole flight faster, the stick's turn included, so a thumb that is fine at cruise over-rotates at a slingshot's
        /// speed. clock^-<paramref name="steadiness"/>: 0 = the warp speeds the turn up as it always did; 1 = the stick turns
        /// you the same degrees a second at any warp as at cruise (the path's curve opens with the speed); above 1, slower
        /// still. Never below <paramref name="floor"/>; 1 at or below cruise.
        /// </summary>
        public static float SteerScale(float clock, float steadiness, float floor)
        {
            if (clock <= 1f || steadiness <= 0f) return 1f;
            return Mathf.Clamp(Mathf.Pow(clock, -steadiness), Mathf.Clamp01(floor), 1f);
        }

        /// <summary>Space-5 Accretion: <paramref name="captured"/> × <paramref name="perPrism"/>, clamped to 0..<paramref name="max"/>.</summary>
        public static float AccretionBonus(int captured, float perPrism, float max) =>
            Mathf.Clamp(Mathf.Max(0, captured) * Mathf.Max(0f, perPrism), 0f, Mathf.Max(0f, max));

        // ------------------------------------------------------------------ the swing (STOAT_DIPOLE.md §1b)

        /// <summary>Where the swing's black hole is laid: <paramref name="ahead"/> along the nose and <paramref name="side"/> to
        /// the pressed side (RT right, LT left), so flying on you pass beside it on that side.</summary>
        public static Vector3 SwingHole(Vector3 position, Vector3 forward, Vector3 right, bool pressedRight, float ahead, float side)
        {
            var f = forward.sqrMagnitude > 1e-8f ? forward.normalized : Vector3.forward;
            var r = right.sqrMagnitude > 1e-8f ? right.normalized : Vector3.right;
            return position + f * Mathf.Max(0f, ahead) + r * ((pressedRight ? 1f : -1f) * Mathf.Max(0f, side));
        }

        /// <summary>The swing starts: within <paramref name="reach"/> of the hole, with the hole at least
        /// <paramref name="catchDegrees"/> off the nose (passing beside it, not flying into it).</summary>
        public static bool SwingStarts(Vector3 hull, Vector3 forward, Vector3 hole, float reach, float catchDegrees)
        {
            var toHole = hole - hull;
            return toHole.sqrMagnitude <= reach * reach && Vector3.Angle(forward, toHole) >= catchDegrees;
        }

        /// <summary>The swing's turn axis, fixed at its start: turning the nose about it by a positive angle turns it toward the
        /// hole (the plane of the nose and the hole). Dead ahead or behind, the hull's up.</summary>
        public static Vector3 SwingAxis(Vector3 forward, Vector3 toHole, Vector3 fallbackUp)
        {
            var axis = Vector3.Cross(forward, toHole);
            if (axis.sqrMagnitude < 1e-8f) axis = fallbackUp;
            return axis.sqrMagnitude > 1e-8f ? axis.normalized : Vector3.up;
        }

        /// <summary>
        /// The angle a swing turns the hull, read from the stick: the stick's share toward the hole (the stick
        /// <paramref name="stickX"/> right / <paramref name="stickY"/> up against the hole's direction in the hull's frame,
        /// <paramref name="holeX"/> / <paramref name="holeY"/>) maps <paramref name="minDegrees"/> (away) .. the middle (at rest)
        /// .. <paramref name="maxDegrees"/> (toward). Read every frame, so moving the stick moves the exit.
        /// </summary>
        public static float SwingTurnDegrees(float stickX, float stickY, float holeX, float holeY, float minDegrees, float maxDegrees)
        {
            var hole = new Vector2(holeX, holeY);
            float toward = hole.sqrMagnitude > 1e-8f ? Vector2.Dot(new Vector2(stickX, stickY), hole.normalized) : 0f;
            return Mathf.Lerp(minDegrees, maxDegrees, 0.5f + 0.5f * Mathf.Clamp(toward, -1f, 1f));
        }

        /// <summary>How fast a swing turns the hull, degrees a second: its speed over its distance from the hole (ω = v / d, as a
        /// circle round the hole), never faster than <paramref name="maxDegreesPerSecond"/>.</summary>
        public static float SwingRate(float speed, float distance, float maxDegreesPerSecond) =>
            Mathf.Min(Mathf.Max(0f, speed) / Mathf.Max(1f, distance) * Mathf.Rad2Deg, Mathf.Max(0f, maxDegreesPerSecond));

        // ------------------------------------------------------------------ the pair (Yash, 2026-12-03: both triggers, two holes)

        /// <summary>One hole's part in a swing: what <see cref="SwingWants"/> and <see cref="SwingStep"/> read and advance.</summary>
        public struct SwingPull
        {
            /// <summary>This hole is up (laid and not yet collapsed). An up hole near the hull straightens a pair pass
            /// (<see cref="PresenceBalance01"/>) before it pulls.</summary>
            public bool Up;
            /// <summary>Its reach, world units (the swing starts inside it).</summary>
            public float Reach;
            /// <summary>This hole is turning the hull (it was passed beside, inside its reach).</summary>
            public bool Pulling;
            /// <summary>Its turn axis, fixed when it started (<see cref="SwingAxis"/>).</summary>
            public Vector3 Axis;
            /// <summary>The hull's distance from it now, world units.</summary>
            public float Distance;
            /// <summary>The angle it would turn the hull with no other hole pulling (the stick's, <see cref="SwingTurnDegrees"/>).</summary>
            public float AloneDegrees;
            /// <summary>The angle it pulls for in this pass (<see cref="SwingWants"/> writes it).</summary>
            public float Want;
            /// <summary>Its own pull so far, degrees. With one hole this is the angle the hull has turned.</summary>
            public float Turned;
        }

        /// <summary>A hole's pull on the heading, degrees a second, before the cap: the hull's speed over its distance from the
        /// hole (ω = v / d).</summary>
        public static float SwingPullRate(float speed, float distance) => Mathf.Max(0f, speed) / Mathf.Max(1f, distance) * Mathf.Rad2Deg;

        /// <summary>What every pull is scaled by so the strongest is never past <paramref name="maxDegreesPerSecond"/>. One hole:
        /// its pull becomes <see cref="SwingRate"/>. Two: both shrink together, so the nearer hole still wins by the same share
        /// (capping each alone would make every pass between two close holes a dead straight line).</summary>
        public static float PullScale(float strongestPull, float maxDegreesPerSecond)
        {
            float cap = Mathf.Max(0f, maxDegreesPerSecond);
            return strongestPull > cap && strongestPull > 1e-6f ? cap / strongestPull : 1f;
        }

        /// <summary>How evenly two pulls match, 0..1: the weaker over the stronger. 0 with one hole pulling.</summary>
        public static float PairBalance01(float pullA, float pullB)
        {
            float strong = Mathf.Max(pullA, pullB);
            return strong > 1e-6f ? Mathf.Clamp01(Mathf.Min(pullA, pullB) / strong) : 0f;
        }

        /// <summary>The angle a hole pulls for. Alone it is the stick's (<paramref name="aloneDegrees"/>). As a second hole's
        /// pull comes to match it (<paramref name="balance01"/>) it goes to the middle of <paramref name="minDegrees"/> and
        /// <paramref name="maxDegrees"/>: a stick cannot lean toward two holes on opposite sides, so in a pair it only flies
        /// the hull.</summary>
        public static float PairPullDegrees(float aloneDegrees, float minDegrees, float maxDegrees, float balance01) =>
            Mathf.Lerp(aloneDegrees, 0.5f * (minDegrees + maxDegrees), Mathf.Clamp01(balance01));

        /// <summary>The share of the holes' pull that cancelled, 0..1: 1 − the turn the hull actually made over the pull the
        /// holes spent. One hole: 0. Through the exact middle of two level holes: 1.</summary>
        public static float PairCancel01(float netDegrees, float pulledDegrees) =>
            pulledDegrees > 1e-4f ? Mathf.Clamp01(1f - Mathf.Abs(netDegrees) / pulledDegrees) : 0f;

        /// <summary>How evenly two UP holes near the hull would pull it, 0..1: each counted once it is within
        /// <paramref name="presenceReach"/> × its reach, pulling or not yet (so a hole laid a moment later still counts on the
        /// approach). 0 with fewer than two.</summary>
        public static float PresenceBalance01(in SwingPull a, in SwingPull b, float speed, float presenceReach)
        {
            float pa = a.Up && a.Distance <= presenceReach * a.Reach ? SwingPullRate(speed, a.Distance) : 0f;
            float pb = b.Up && b.Distance <= presenceReach * b.Reach ? SwingPullRate(speed, b.Distance) : 0f;
            return PairBalance01(pa, pb);
        }

        /// <summary>
        /// The share of the hull's turn a PAIR takes away, 0..<paramref name="straighten"/> (Yash, 2026-12-03: "passing through
        /// them from an approximate middle position should always slingshot straight ... using one black hole should give a
        /// more bending effect"). Smoothstep of <paramref name="balance01"/> over <paramref name="fullBalance"/>: between two
        /// holes pulling about evenly the pass flies straight; close by one of them its bend comes back; one hole alone
        /// (balance 0) is untouched. 0 straighten = the raw sum of the two pulls.
        /// </summary>
        public static float PairStraighten(float balance01, float straighten, float fullBalance)
        {
            if (straighten <= 0f) return 0f;
            float x = fullBalance > 1e-4f ? Mathf.Clamp01(balance01 / fullBalance) : (balance01 > 0f ? 1f : 0f);
            return Mathf.Clamp01(straighten) * x * x * (3f - 2f * x);
        }

        /// <summary>How close a pair pass was, 0..1: each hole's mean pull over the cap. A fast pass between two near holes pulls
        /// at the cap (1); a slow one, or one between holes laid far apart, pulls less.</summary>
        public static float PairClose01(float pulledDegrees, float seconds, float maxDegreesPerSecond) =>
            seconds > 1e-5f && maxDegreesPerSecond > 0f ? Mathf.Clamp01(0.5f * pulledDegrees / (maxDegreesPerSecond * seconds)) : 0f;

        /// <summary>The forward push a pass has earned, 0..1: the cancelled share × how close it was. Read from the RAW pulls
        /// (before the pair straightens the turn), so a clean line still earns more than a sloppy one. 0 for one hole.</summary>
        public static float PairPush01(float cancel01, float close01) => Mathf.Clamp01(cancel01) * Mathf.Clamp01(close01);

        /// <summary>The flight clock a pass throws you at: the swing's <paramref name="clock"/> raised by
        /// <paramref name="flingShare"/> × the push, never past <paramref name="capShare"/> × it. One hole (push 0): the
        /// swing's own clock, as before.</summary>
        public static float PairFlingClock(float clock, float push01, float flingShare, float capShare) =>
            Mathf.Max(1f, clock) * Mathf.Min(1f + Mathf.Max(0f, flingShare) * Mathf.Clamp01(push01), Mathf.Max(1f, capShare));

        /// <summary>A laid hole that is not turning the hull collapses <paramref name="releaseSeconds"/> after its trigger is let
        /// go, or at <paramref name="maxSeconds"/> of age with the trigger still held. One that is turning the hull stays until
        /// it lets the hull go.</summary>
        public static bool HoleCollapses(bool held, float sinceRelease, float releaseSeconds, float age, float maxSeconds, bool pulling) =>
            !pulling && (age >= maxSeconds || (!held && sinceRelease >= Mathf.Max(0f, releaseSeconds)));

        /// <summary>The angle each hole pulls for this frame (<see cref="SwingPull.Want"/>), from how evenly the two pull now.</summary>
        public static void SwingWants(ref SwingPull a, ref SwingPull b, float speed, float minDegrees, float maxDegrees)
        {
            float balance = PairBalance01(a.Pulling ? SwingPullRate(speed, a.Distance) : 0f, b.Pulling ? SwingPullRate(speed, b.Distance) : 0f);
            a.Want = PairPullDegrees(a.AloneDegrees, minDegrees, maxDegrees, balance);
            b.Want = PairPullDegrees(b.AloneDegrees, minDegrees, maxDegrees, balance);
        }

        /// <summary>This hole has pulled the angle it pulls for: the pass ends, and every pulling hole lets go with it.</summary>
        public static bool PulledOut(in SwingPull pull) => pull.Pulling && pull.Turned >= pull.Want;

        /// <summary>
        /// One frame of a swing. Each pulling hole turns the nose toward itself by its own share (ω = v / d, the strongest
        /// capped at <paramref name="maxDegreesPerSecond"/>, <see cref="PullScale"/>), up to the angle it pulls for: that sum is
        /// <paramref name="raw"/>. With two holes up and near, the turn is then cut by <see cref="PairStraighten"/> of how evenly
        /// they would pull (<see cref="PresenceBalance01"/>). Returns the hull's turn this frame as axis × degrees. One hole:
        /// its step about its axis, exactly the single swing. <paramref name="pulled"/> is the degrees the holes spent (the
        /// sum of both steps), for <see cref="PairCancel01"/> with <paramref name="raw"/>.
        /// </summary>
        public static Vector3 SwingStep(ref SwingPull a, ref SwingPull b, float speed, float maxDegreesPerSecond, float straighten,
            float fullBalance, float presenceReach, float dt, out float pulled, out Vector3 raw)
        {
            float pa = a.Pulling ? SwingPullRate(speed, a.Distance) : 0f;
            float pb = b.Pulling ? SwingPullRate(speed, b.Distance) : 0f;
            float scale = PullScale(Mathf.Max(pa, pb), maxDegreesPerSecond) * Mathf.Max(0f, dt);
            float sa = a.Pulling ? Mathf.Min(pa * scale, Mathf.Max(0f, a.Want - a.Turned)) : 0f;
            float sb = b.Pulling ? Mathf.Min(pb * scale, Mathf.Max(0f, b.Want - b.Turned)) : 0f;
            a.Turned += sa;
            b.Turned += sb;
            pulled = sa + sb;
            raw = a.Axis * sa + b.Axis * sb;
            var net = raw * (1f - PairStraighten(PresenceBalance01(a, b, speed, presenceReach), straighten, fullBalance));
            float cap = Mathf.Max(0f, maxDegreesPerSecond) * Mathf.Max(0f, dt);
            float turn = net.magnitude;
            return turn > cap && turn > 1e-8f ? net * (cap / turn) : net;
        }

        /// <summary>The autopilot lets the swing throw it once it has turned at least <paramref name="minDegrees"/> and either faces
        /// its target (within <paramref name="faceDegrees"/>) or has its target no longer on the swing's side
        /// (<paramref name="targetOnTurnSide"/> false: turning on would turn it away - a press for the warp alone), or once it has
        /// turned <paramref name="maxDegrees"/>.</summary>
        public static bool SwingAiLetsGo(float turnedDegrees, float offTargetDegrees, float minDegrees, float maxDegrees, float faceDegrees,
            bool targetOnTurnSide) =>
            turnedDegrees >= maxDegrees || (turnedDegrees >= minDegrees && (offTargetDegrees <= faceDegrees || !targetOnTurnSide));

        /// <summary>The target is on the swing's side of the nose: turning on about <paramref name="axis"/> brings the nose toward
        /// it.</summary>
        public static bool OnSwingSide(Vector3 forward, Vector3 toTarget, Vector3 axis) =>
            Vector3.Dot(Vector3.Cross(forward, toTarget), axis) > 0f;
    }
}
