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

        // ------------------------------------------------------------------ Mass and Time 5 (Yash, 2026-12-04: "Use the proposals")

        /// <summary>
        /// Mass, the heavier hole: the swing hole's strength (what <c>BlackHoleRegistry.Spawn</c> takes) for its gravitational
        /// parameter <paramref name="poleGM"/> × Mass's <paramref name="pull"/> (<c>StoatSlingConfigSO.holePull</c>).
        /// The GM is what PRISMS feel; no vessel feels a hole it does not own the pull of, and the swing's own turn
        /// (ω = v / d, <see cref="SwingRate"/>) has no GM in it, so Mass never changes how a vessel moves.
        /// </summary>
        public static float HoleStrength(float poleGM, float pull, float gmPerStrength) =>
            Mathf.Max(0f, poleGM) * Mathf.Max(0f, pull) / Mathf.Max(1e-3f, gmPerStrength);

        /// <summary>
        /// Time 5, Chain: a swing that STARTS (a hole catches the hull) while the last throw's momentum is still fading
        /// (<paramref name="momentumAge"/> under <paramref name="momentumSeconds"/>) gets that throw's speed back.
        /// </summary>
        public static bool ChainKeeps(float momentumAge, float momentumSeconds) =>
            momentumSeconds > 0f && momentumAge >= 0f && momentumAge < momentumSeconds;

        /// <summary>
        /// Time 5, Chain: what a throw's own speed is read from - the flight clock with the KEPT speed taken out (the swing's
        /// own clock, <paramref name="swingClock"/>, the pathfinder's target without the momentum), so a chained throw never
        /// multiplies a kept speed again. A <paramref name="swingClock"/> of 0 or less (no pathfinder) reads the clock.
        /// </summary>
        public static float ChainOwnClock(float flightClock, float swingClock) =>
            swingClock > 0f ? Mathf.Min(Mathf.Max(1f, flightClock), Mathf.Max(1f, swingClock)) : Mathf.Max(1f, flightClock);

        /// <summary>
        /// Time 5, Chain: a throw flies at the larger of its own (<paramref name="ownClock"/>, from
        /// <see cref="PairFlingClock"/> on <see cref="ChainOwnClock"/>) and the speed kept from the last
        /// (<paramref name="keptWarp"/>, <see cref="MomentumWarp"/>) - never their sum or product, so a run of linked swings
        /// is never faster than the fastest one swing in it.
        /// </summary>
        public static float ChainFlingClock(float ownClock, float keptWarp) => Mathf.Max(1f, Mathf.Max(ownClock, keptWarp));

        /// <summary>Space-5 Accretion: <paramref name="captured"/> × <paramref name="perPrism"/>, clamped to 0..<paramref name="max"/>.</summary>
        public static float AccretionBonus(int captured, float perPrism, float max) =>
            Mathf.Clamp(Mathf.Max(0, captured) * Mathf.Max(0f, perPrism), 0f, Mathf.Max(0f, max));

        /// <summary>
        /// The feed: <paramref name="banked"/> rival prisms already counted toward the next level plus <paramref name="fresh"/>
        /// new ones, paid out at <paramref name="perLevel"/> a level. Returns the whole levels earned and leaves the
        /// remainder banked for the next hole. <paramref name="perLevel"/> 0 is off: nothing is paid or banked.
        /// </summary>
        public static int FeedLevels(ref int banked, int fresh, int perLevel)
        {
            if (perLevel <= 0) { banked = 0; return 0; }
            banked = Mathf.Max(0, banked) + Mathf.Max(0, fresh);
            int levels = banked / perLevel;
            banked -= levels * perLevel;
            return levels;
        }

        /// <summary>A dead hole leaves a stone only if it fed on at least <paramref name="min"/> prisms.</summary>
        public static bool LeavesStone(int swallowed, int min) => swallowed >= Mathf.Max(0, min) && swallowed > 0;

        /// <summary>The stone's size, x the hull's trail prism: linear in the Stoat's Mass petals, clamped.</summary>
        public static float StoneScale(int massPetals, float atZero, float perPetal, float min, float max) =>
            Mathf.Clamp(atZero + perPetal * Mathf.Max(0, massPetals), Mathf.Min(min, max), Mathf.Max(min, max));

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
        /// The angle a swing turns the hull, read from ITS trigger (Yash, 2026-12-03: "left trigger press amount proportional
        /// to turn degree"): the trigger's squeeze <paramref name="squeeze01"/> (<see cref="Hold01"/>, live) maps
        /// <paramref name="minDegrees"/> (a touch) .. <paramref name="maxDegrees"/> (all the way). Read every frame, so easing
        /// the trigger moves the exit. The stick no longer picks the angle; it only flies the hull.
        /// </summary>
        public static float SwingTriggerDegrees(float squeeze01, float minDegrees, float maxDegrees) =>
            Mathf.Lerp(minDegrees, maxDegrees, Mathf.Clamp01(squeeze01));

        /// <summary>
        /// The angle one hole turns the hull, from its trigger and its aim (Yash, 2026-12-10: "we should be able to turn 180
        /// degree just by using right thumbstick pushed to extreme left / right"). The bend is 1 − <paramref name="straight"/>
        /// (<see cref="AimStraight"/>): 0 at rest, 1 at full tilt. The squeeze the turn reads is the trigger's
        /// <paramref name="squeeze01"/> or <paramref name="tiltTurn"/> × the bend, whichever is more, so the stick alone
        /// reaches the whole turn at full tilt (a TAP turned <c>placedSqueeze</c>, 64.5 degrees, before) and a held trigger
        /// still asks more at part tilt. That angle (<see cref="SwingTriggerDegrees"/>) is then cut by the bend, so a rest
        /// hole still turns 0 degrees. <paramref name="tiltTurn"/> 0 = the trigger alone, as before.
        /// </summary>
        public static float AimedTurnDegrees(float squeeze01, float straight, float tiltTurn, float minDegrees, float maxDegrees)
        {
            float bend = 1f - Mathf.Clamp01(straight);
            float squeeze = Mathf.Max(Mathf.Clamp01(squeeze01), Mathf.Clamp01(tiltTurn) * bend);
            return SwingTriggerDegrees(squeeze, minDegrees, maxDegrees) * bend;
        }

        /// <summary>
        /// The pair's lean from the two squeezes, −1..1 (Yash, 2026-12-03: "if one trigger is pressed more than other, then the
        /// space time bends in that direction, but also gets dampened by the other trigger's black hole"). Positive: hole A's
        /// trigger is the harder one. Inside <paramref name="margin"/> of each other the two count as even (0): "pressing both
        /// trigger equally (assisted with larger margin of error ...)", so a pass between them still flies straight. Past it the
        /// lean grows to ±1 at one trigger full and the other let go.
        /// </summary>
        public static float PairLean(float squeezeA, float squeezeB, float margin)
        {
            float d = Mathf.Clamp01(squeezeA) - Mathf.Clamp01(squeezeB);
            float m = Mathf.Clamp(margin, 0f, 0.95f);
            float e = Mathf.Clamp01((Mathf.Abs(d) - m) / (1f - m));
            return d >= 0f ? e : -e;
        }

        /// <summary>
        /// Each up hole's part of a frame, from its trigger: its angle (<see cref="SwingTriggerDegrees"/>) and, with both holes
        /// up, the lean (<see cref="PairLean"/>): the softer trigger's hole is DAMPENED by the lean (its pull × (1 − lean),
        /// <see cref="SwingPull.Dampen"/>), so the harder one bends space its way and the softer one only eases the bend. One
        /// hole up: nothing is dampened, and the hole stays the centre of the turn. Each hole's angle is then cut by how
        /// straight it was aimed (<see cref="SwingPull.Straight"/>): a hole placed with the right stick at rest asks 0.
        /// </summary>
        public static void SwingTriggers(ref SwingPull a, ref SwingPull b, float squeezeA, float squeezeB, float minDegrees,
            float maxDegrees, float margin)
        {
            a.AloneDegrees = AimedTurnDegrees(squeezeA, a.Straight, a.TiltTurn, minDegrees, maxDegrees);
            b.AloneDegrees = AimedTurnDegrees(squeezeB, b.Straight, b.TiltTurn, minDegrees, maxDegrees);
            float lean = a.Up && b.Up ? PairLean(squeezeA, squeezeB, margin) : 0f;
            a.Dampen = Mathf.Max(0f, -lean);
            b.Dampen = Mathf.Max(0f, lean);
        }

        /// <summary>How fast a swing turns the hull, degrees a second: its speed over its distance from the hole (ω = v / d, as a
        /// circle round the hole), never faster than <paramref name="maxDegreesPerSecond"/>.</summary>
        public static float SwingRate(float speed, float distance, float maxDegreesPerSecond) =>
            Mathf.Min(Mathf.Max(0f, speed) / Mathf.Max(1f, distance) * Mathf.Rad2Deg, Mathf.Max(0f, maxDegreesPerSecond));

        // ------------------------------------------------------------------ swimming strokes (Yash, 2026-12-04)

        /// <summary>What a stroke does to the hole it catches you away from (Yash, 2026-12-04: "build both").</summary>
        public enum SwimRule
        {
            /// <summary>The stroke hole catches you and the hole you were circling lets go then: it collapses, and the swing
            /// goes on round the new hole with no throw between.</summary>
            HandOver = 0,
            /// <summary>The two pull together under the pair's rules, the pair's turn counted from the stroke's catch; letting
            /// go of one trigger, or leaving one hole 2 × its reach behind, collapses only that hole.</summary>
            BothPull = 1,
        }

        /// <summary>A press is a STROKE (Yash, 2026-12-04: "swim into the space time by spawning left right left right"): the
        /// other trigger's hole is up, the hull has been inside its reach, and it is still within 2 × its reach. Every peer can
        /// tell (the hole, its reach and the hull's position are on every peer), so every peer lays the stroke hole in the same
        /// place.</summary>
        public static bool Strokes(bool otherUp, bool otherWasNear, float otherDistance, float otherReach) =>
            otherUp && otherWasNear && otherDistance <= 2f * Mathf.Max(0f, otherReach);

        /// <summary>A new hole may be laid (Yash, 2026-12-05: "a blackhole spawn rate ... controlled by ... charge"): at least
        /// <paramref name="cooldown"/> seconds since the last hole was laid.</summary>
        public static bool LayReady(float sinceLastLay, float cooldown) => sinceLastLay >= Mathf.Max(0f, cooldown);

        /// <summary>
        /// Where a stroke's hole is laid (Yash, 2026-12-04: "mirrored from ... the plane of the up axis and the forward axis ...
        /// a little bit forward ... towards the direction of my current forward ... equidistant"): the other hole's offset
        /// from the hull mirrored across the hull's CURRENT up-forward plane, turned <paramref name="leanDegrees"/> toward the
        /// current forward (never past it), at the same distance, but never further than <paramref name="maxDistance"/> (the
        /// swing drifts out a little each turn; a stroke kept inside its reach always catches).
        /// </summary>
        public static Vector3 StrokeHole(Vector3 position, Vector3 forward, Vector3 right, Vector3 otherHole, float leanDegrees,
            float maxDistance)
        {
            var f = forward.sqrMagnitude > 1e-8f ? forward.normalized : Vector3.forward;
            var r = right.sqrMagnitude > 1e-8f ? right.normalized : Vector3.right;
            var v = otherHole - position;
            var m = v - 2f * Vector3.Dot(v, r) * r;   // across the up-forward plane: the right component flips
            float length = Mathf.Min(m.magnitude, Mathf.Max(0f, maxDistance));
            if (m.sqrMagnitude < 1e-8f) return position + f * length;
            var dir = m.normalized;
            // Turn it toward the nose within the plane of the two, by at most the angle between them.
            float lean = Mathf.Min(Mathf.Max(0f, leanDegrees), Vector3.Angle(dir, f)) * Mathf.Deg2Rad;
            var toward = f - Vector3.Dot(f, dir) * dir;
            if (lean > 1e-6f && toward.sqrMagnitude > 1e-8f) dir = Mathf.Cos(lean) * dir + Mathf.Sin(lean) * toward.normalized;
            return position + dir.normalized * length;
        }

        /// <summary>What a stroke's catch does to the other, pulling hole: true when it is to collapse
        /// (<see cref="SwimRule.HandOver"/>). <see cref="SwimRule.BothPull"/> keeps it and counts the pair's turn from now
        /// (its <see cref="SwingPull.Turned"/> back to 0), so the stroke never ends the pass on the angle the old hole had
        /// already turned.</summary>
        public static bool StrokeCatch(ref SwingPull other, SwimRule rule)
        {
            if (!other.Up || !other.Pulling) return false;
            if (rule == SwimRule.HandOver) return true;
            other.Turned = 0f;
            return false;
        }

        /// <summary><see cref="SwimRule.BothPull"/>: a pulling hole of a stroke left more than 2 × its reach behind while the
        /// other still pulls within its own collapses alone, with no throw.</summary>
        public static bool StrokeDropsFar(in SwingPull pull, in SwingPull other, SwimRule rule) =>
            rule == SwimRule.BothPull && (pull.Stroke || other.Stroke) && pull.Pulling && other.Pulling &&
            pull.Distance > 2f * pull.Reach && other.Distance <= 2f * other.Reach;

        // ------------------------------------------------------------------ the smooth feel (Yash, 2026-12-04: "buttery")

        /// <summary>
        /// The hull's turn rate (axis × degrees a second) eased toward what the holes ask (Yash, 2026-12-04: "I don't want super
        /// fast movement. I want gradual slurping"): it slurps into a swing, cross-fades from one hole to the next on a stroke,
        /// and eases back to straight after the throw, never jumping in one frame. Exponential over
        /// <paramref name="seconds"/>, the same at any frame rate; 0 = the target at once (the swing before 2026-12-04).
        /// </summary>
        public static Vector3 EaseTurn(Vector3 rate, Vector3 target, float dt, float seconds) =>
            seconds <= 1e-4f ? target : Vector3.Lerp(rate, target, 1f - Mathf.Exp(-Mathf.Max(0f, dt) / seconds));

        /// <summary>The turn still to come once nothing pulls: an eased rate decays to straight over this many degrees (the
        /// rate × the ease). The autopilot lets go that much early, so the hull ends up facing its target.</summary>
        public static float EaseTail(Vector3 rate, float seconds) => rate.magnitude * Mathf.Max(0f, seconds);

        /// <summary>
        /// Keeping the hole the centre of the turn under the ease: a hull the eased turn has let drift outside the circle (the
        /// hole fallen behind <paramref name="catchDegrees"/> off the nose) is pulled harder, one inside it softer:
        /// 1 + <paramref name="gain"/> × the drift / 90 deg, within 0.25..3. 0 gain = 1.
        /// </summary>
        public static float HoldCircle(Vector3 forward, Vector3 toHole, float catchDegrees, float gain) =>
            gain <= 0f ? 1f : Mathf.Clamp(1f + gain * (Vector3.Angle(forward, toHole) - catchDegrees) / 90f, 0.25f, 3f);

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
            /// <summary>The angle it would turn the hull with no other hole pulling (its trigger's, <see cref="SwingTriggerDegrees"/>).</summary>
            public float AloneDegrees;
            /// <summary>How much of its pull the other trigger's harder squeeze takes away, 0..1 (<see cref="SwingTriggers"/>).
            /// A dampened hole pulls × (1 − Dampen), takes the pair's straightening off by as much, and never ends the pass.</summary>
            public float Dampen;
            /// <summary>The angle it pulls for in this pass (<see cref="SwingWants"/> writes it).</summary>
            public float Want;
            /// <summary>Its own pull so far, degrees. With one hole this is the angle the hull has turned.</summary>
            public float Turned;
            /// <summary>It was laid as a stroke (<see cref="Strokes"/>, <see cref="StrokeHole"/>): its catch applies the
            /// <see cref="SwimRule"/>. A hole laid ahead (the first press, or a pair laid before either catches) never does.</summary>
            public bool Stroke;
            /// <summary>The pull's <see cref="HoldCircle"/> this frame; 0 (unset) reads as 1.</summary>
            public float CircleHold;
            /// <summary>How much of its trigger's turn the aim took away, 0..1 (<see cref="AimStraight"/>; Yash, 2026-12-10):
            /// 0 = the whole turn (every hole before the rest reticle, and an autopilot's), 1 = a hole placed with the
            /// right stick at rest, which turns the hull 0 degrees: it catches you as you pass and throws you straight on.</summary>
            public float Straight;
            /// <summary>How much of the turn the aim's tilt asks on its own, whatever the trigger, 0..1
            /// (<see cref="AimedTurnDegrees"/>; Yash, 2026-12-10: "we should be able to turn 180 degree just by using right
            /// thumbstick pushed to extreme left / right"). 1 = full tilt turns <c>swingMaxDegrees</c> on a tap. 0 (unset) = the
            /// trigger alone sets the turn, as before: an autopilot's holes, and every hole before this.</summary>
            public float TiltTurn;
        }

        // The circle-hold a pull's step is scaled by: 1 when unset.
        static float HoldOf(in SwingPull pull) => pull.CircleHold > 0f ? pull.CircleHold : 1f;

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

        /// <summary>The angle a hole pulls for. Alone it is its trigger's (<paramref name="aloneDegrees"/>). As a second hole's
        /// (dampened) pull comes to match it (<paramref name="balance01"/>) it goes to the middle of <paramref name="minDegrees"/>
        /// and <paramref name="maxDegrees"/>: an even pair cancels on the middle line, and its pass is as long as an even
        /// pass.</summary>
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

        /// <summary>A placed hole that is not turning the hull collapses at <paramref name="maxSeconds"/> of age, whether or
        /// not the trigger is held (Yash, 2026-12-10: a tap places a hole that lives its full life). One that is turning the
        /// hull stays until it lets the hull go.</summary>
        public static bool HoleCollapses(float age, float maxSeconds, bool pulling) => !pulling && age >= maxSeconds;

        /// <summary>A hole the hull has flown PAST without a swing: behind the nose and beyond its reach. It still lives
        /// (it goes on eating prisms), but it gives no press warp and the autopilot no longer waits for it.</summary>
        public static bool HolePassed(Vector3 forward, Vector3 toHole, float reach, bool pulling) =>
            !pulling && Vector3.Dot(forward, toHole) < 0f && toHole.sqrMagnitude > reach * reach;

        /// <summary>The frame the right stick's aim is read in (<c>StoatSlingConfigSO.aimFrame</c>).</summary>
        public enum AimFrame
        {
            /// <summary>The camera's right and up. Retired as the shipped setting (Yash, 2026-12-13): whenever the camera is
            /// not behind the hull the stick's directions come out wrong, mirrored when it faces the other way.</summary>
            Camera = 0,
            /// <summary>The hull's own right and up, around its nose: the same stick, the same place, at any heading.</summary>
            Hull = 1,
        }

        /// <summary>
        /// The reticle plane's right and up in the HULL's frame (Yash, 2026-12-13: "if we rotate 180 degree ... the input
        /// of up points the reticle downward ... we need to make it calculate based on vessel's forward").
        /// <see cref="AimFrame.Hull"/>, or no view: the hull's own right and up, whatever the hull's rotation and wherever
        /// the camera is, so nothing can flip. <see cref="AimFrame.Camera"/>: <paramref name="view"/>'s right and up
        /// carried into the hull's frame, which mirror once the view faces back along the nose.
        /// </summary>
        public static void AimPlaneAxes(AimFrame frame, Quaternion hull, bool hasView, Quaternion view, out Vector3 right, out Vector3 up)
        {
            right = Vector3.right;
            up = Vector3.up;
            if (frame != AimFrame.Camera || !hasView) return;
            var toHull = new Quaternion(-hull.x, -hull.y, -hull.z, hull.w); // a rotation's inverse
            right = toHull * (view * Vector3.right);
            up = toHull * (view * Vector3.up);
        }

        /// <summary>The angle each hole pulls for this frame (<see cref="SwingPull.Want"/>), from how evenly the two pull now.</summary>
        public static void SwingWants(ref SwingPull a, ref SwingPull b, float speed, float minDegrees, float maxDegrees)
        {
            float balance = PairBalance01(a.Pulling ? DampedPullRate(a, speed) : 0f, b.Pulling ? DampedPullRate(b, speed) : 0f);
            a.Want = PairPullDegrees(a.AloneDegrees, minDegrees, maxDegrees, balance);
            b.Want = PairPullDegrees(b.AloneDegrees, minDegrees, maxDegrees, balance);
        }

        // ------------------------------------------------------------------ the left stick corrects a swing (Yash, 2026-12-12)

        /// <summary>
        /// How hard the left stick pushes WITH (+) or AGAINST (-) the swing's turn, -1..1 (Yash, 2026-12-12: "if we are
        /// rotating leftwards using a blackhole, and we feel we will rotate too much, we can push our left-thumbstick
        /// towards right side"). <paramref name="stickAxis"/> is the turn the stick asks for as a world axis x its push
        /// (0..1); <paramref name="swingAxis"/> is the swing's unit turn axis. The part along it, past
        /// <paramref name="deadZone"/>, shaped by <paramref name="curve"/> (under 1: a small push counts for more).
        /// A push across the swing's plane (up or down out of it) is 0: that is plain steering.
        /// </summary>
        public static float SwingCorrectTarget(Vector3 stickAxis, Vector3 swingAxis, float deadZone, float curve)
        {
            float along = Mathf.Clamp(Vector3.Dot(stickAxis, swingAxis), -1f, 1f);
            float push = Mathf.Abs(along), dead = Mathf.Clamp(deadZone, 0f, 0.95f);
            if (push <= dead) return 0f;
            return Mathf.Sign(along) * Mathf.Pow((push - dead) / (1f - dead), Mathf.Max(0.1f, curve));
        }

        /// <summary>The correction follows the stick over <paramref name="seconds"/> (the same ease as
        /// <see cref="EaseTurn"/>), so a jab of the thumb cannot end a swing in one frame.</summary>
        public static float EaseCorrect(float now, float target, float dt, float seconds) =>
            seconds <= 1e-4f ? target : Mathf.Lerp(now, target, 1f - Mathf.Exp(-Mathf.Max(0f, dt) / seconds));

        /// <summary>The angle a hole pulls for under the stick's correction: a full push against the turn takes
        /// <paramref name="cut"/> of it away (the hole lets go that much sooner), a full push with it adds
        /// <paramref name="add"/>. 0 correction: <paramref name="want"/> unchanged.</summary>
        public static float SwingCorrectWant(float want, float correct, float cut, float add)
        {
            float c = Mathf.Clamp(correct, -1f, 1f);
            return want * (c < 0f ? 1f + Mathf.Clamp01(cut) * c : 1f + Mathf.Max(0f, add) * c);
        }

        /// <summary>How long the turn takes to die away after the throw while the stick pushes against it: a full push
        /// takes <paramref name="cut"/> of <paramref name="seconds"/> away, so the hull stops turning sooner (Yash,
        /// 2026-12-12: "I can't stop earlier, it still turns me lot more than I want to"). No push, or a push with the
        /// turn: <paramref name="seconds"/> unchanged.</summary>
        /// <remarks><paramref name="rateScale"/> (<see cref="SwingCorrectRateScale"/>) shortens the cut time again in a fast
        /// turn, so the degrees the hull coasts are the same at any turn rate.</remarks>
        public static float CorrectedTailSeconds(float seconds, float correct, float cut, float rateScale = 1f)
        {
            float against = Mathf.Clamp01(-correct);
            return Mathf.Max(0f, seconds) * Mathf.Lerp(1f, Mathf.Min(1f, (1f - Mathf.Clamp01(cut)) * Mathf.Max(0f, rateScale)), against);
        }

        /// <summary>
        /// The correction's times are authored for a swing turning at <paramref name="reference"/> degrees a second; a
        /// swing turning at <paramref name="rate"/> scales them by this (Yash, 2026-12-12: "still it is hard to recorrect
        /// direction during a high speed turn, we need to be able to redirect correctly during any turn speeds"). A time
        /// x this is the same ANGLE of turn at any rate, so a counter-push stops the hull within the same degrees whether
        /// the swing is slow or fast. Held between 0.25 and 2; 0 <paramref name="reference"/> = off (1).
        /// </summary>
        public static float SwingCorrectRateScale(float rate, float reference) =>
            reference <= 1e-3f ? 1f : Mathf.Clamp(reference / Mathf.Max(1e-3f, rate), 0.25f, 2f);

        /// <summary>The share of the swing's own turn rate the hull turns at under the stick's correction: a full push
        /// against the turn takes <paramref name="cut"/> of it away at once, whatever the rate is. With the turn: 1.</summary>
        public static float SwingCorrectTurnShare(float correct, float cut) => 1f - Mathf.Clamp01(cut) * Mathf.Clamp01(-correct);

        // A hole's pull after the other trigger's lean takes its share (SwingPull.Dampen).
        static float DampedPullRate(in SwingPull pull, float speed) => SwingPullRate(speed, pull.Distance) * (1f - Mathf.Clamp01(pull.Dampen));

        /// <summary>This hole has pulled the angle it pulls for: the pass ends, and every pulling hole lets go with it.</summary>
        public static bool PulledOut(in SwingPull pull) => pull.Pulling && pull.Turned >= pull.Want;

        /// <summary>The pass ends: a hole has pulled its angle (<see cref="PulledOut"/>). A DAMPENED hole (the softer trigger of
        /// a leaning pair) only eases the harder one's bend, so it ends the pass only once it is the one hole still pulling.</summary>
        public static bool PassEnds(in SwingPull a, in SwingPull b) =>
            (PulledOut(a) && (a.Dampen <= 0f || !b.Pulling)) || (PulledOut(b) && (b.Dampen <= 0f || !a.Pulling));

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
            float pa = a.Pulling ? DampedPullRate(a, speed) * HoldOf(a) : 0f;
            float pb = b.Pulling ? DampedPullRate(b, speed) * HoldOf(b) : 0f;
            float scale = PullScale(Mathf.Max(pa, pb), maxDegreesPerSecond) * Mathf.Max(0f, dt);
            float sa = a.Pulling ? Mathf.Min(pa * scale, Mathf.Max(0f, a.Want - a.Turned)) : 0f;
            float sb = b.Pulling ? Mathf.Min(pb * scale, Mathf.Max(0f, b.Want - b.Turned)) : 0f;
            a.Turned += sa;
            b.Turned += sb;
            pulled = sa + sb;
            raw = a.Axis * sa + b.Axis * sb;
            // A leaning pair bends: the straightening goes as the lean grows (the softer hole's Dampen).
            float lean = Mathf.Clamp01(Mathf.Max(a.Dampen, b.Dampen));
            var net = raw * (1f - (1f - lean) * PairStraighten(PresenceBalance01(a, b, speed, presenceReach), straighten, fullBalance));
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

        // ------------------------------------------------------------------ the forecast (the swing reticle, Yash 2026-12-03)

        /// <summary>The swing's numbers, as <see cref="StoatSlingConfigSO.SwingRules"/> reads them: what
        /// <see cref="PredictSwing"/> flies by.</summary>
        public struct SwingRules
        {
            public float CatchDegrees;
            public float MinDegrees;
            public float MaxDegrees;
            public float DegreesPerSecond;
            public float Straighten;
            public float FullBalance;
            public float PresenceReach;
            /// <summary>How far apart the two squeezes may be and still count as even (<see cref="PairLean"/>).</summary>
            public float PairMargin;
            /// <summary>The turn rate's ease, seconds (<see cref="EaseTurn"/>); 0 = none.</summary>
            public float EaseSeconds;
            /// <summary>How hard a drifting hull is pulled back onto the circle (<see cref="HoldCircle"/>); 0 = none.</summary>
            public float HoldGain;
            /// <summary>What a stroke's catch does to the other hole (<see cref="SwimRule"/>).</summary>
            public SwimRule Rule;
        }

        /// <summary>What <see cref="PredictSwing"/> found: the path's length in the caller's buffer, where the swing takes the
        /// hull and where it lets go, and each hole's nearest point on the path.</summary>
        public struct SwingForecast
        {
            /// <summary>Points written to the buffer (the hull's position first).</summary>
            public int Count;
            /// <summary>The point where a hole starts pulling, or -1 (the pass misses every hole).</summary>
            public int CatchIndex;
            /// <summary>The point where the swing lets go, or -1 (it never lets go inside the forecast).</summary>
            public int ReleaseIndex;
            public Vector3 ReleasePosition;
            /// <summary>The heading the swing throws you on, where its eased turn settles (<see cref="Settled"/>); the
            /// heading at the end when it never lets go.</summary>
            public Vector3 ReleaseForward;
            /// <summary>The path's nearest point to hole A / hole B.</summary>
            public Vector3 ClosestA, ClosestB;
        }

        /// <summary>
        /// The swing flown forward from now, with both triggers held where they are (Yash, 2026-12-03: "a path calculation
        /// trajectory kind of reticle ... where actually I will get slingshotted based on my current direction"). The
        /// executor's own frame (<c>StoatSlingExecutor.StepSwing</c> / <c>StepPull</c>) at a fixed <paramref name="dt"/>, on
        /// COPIES of its two <see cref="SwingPull"/>s, so a swing already turning goes on from where it is: each up hole's
        /// trigger angle and the pair's lean (<see cref="SwingTriggers"/>, from <paramref name="squeezeA"/> /
        /// <paramref name="squeezeB"/>), the start beside it (<see cref="SwingStarts"/>, <see cref="SwingAxis"/>), the angles it
        /// pulls for (<see cref="SwingWants"/>), the let-go (<see cref="PassEnds"/>, or swung out past 2 × its reach), the
        /// turn (<see cref="SwingStep"/>), and a hole passed without a swing collapsing. Then
        /// <paramref name="tailSeconds"/> of straight flight on the heading it throws you on. The hull flies at
        /// <paramref name="speed"/> throughout (ω = v / d is in the same speed, so the shape does not depend on it). The
        /// stick's own steering on top of the swing is in the overload that takes a steer rate (the arrow follows the
        /// sticks, Yash 2026-12-05); this one holds the sticks still. The hull's turn is eased from
        /// <paramref name="turnRate"/> (the executor's eased rate now) as the executor eases it (<see cref="EaseTurn"/>), held on
        /// the circle (<see cref="HoldCircle"/>), and a stroke's catch applies <see cref="SwingRules.Rule"/>; the tail goes on
        /// turning while the eased turn dies away, so <see cref="SwingForecast.ReleaseForward"/> is the heading you end up on.
        /// Writes into <paramref name="points"/> (no allocation) and stops when it is full.
        /// </summary>
        public static void PredictSwing(Vector3 position, Vector3 forward, Vector3 up, Vector3 turnRate, Vector3 holeA, SwingPull a,
            Vector3 holeB, SwingPull b, float squeezeA, float squeezeB, float speed, in SwingRules rules, float dt, float seconds,
            float tailSeconds, Vector3[] points, out SwingForecast forecast) =>
            PredictSwing(position, forward, up, turnRate, Vector3.zero, holeA, a, holeB, b, squeezeA, squeezeB, speed, rules, dt,
                seconds, tailSeconds, points, out forecast);

        /// <summary>
        /// <see cref="PredictSwing(Vector3, Vector3, Vector3, Vector3, Vector3, SwingPull, Vector3, SwingPull, float, float, float, in SwingRules, float, float, float, Vector3[], out SwingForecast)"/>
        /// with the sticks held as they are now: <paramref name="steerRate"/> is the stick's own turn in the hull's frame,
        /// degrees a second (x pitch about its right, y yaw about its up, z roll about its nose, the signs
        /// <c>VesselTransformer</c> turns by), applied every step on top of the swing and through the tail. So the path and the
        /// exit arrow move as you steer, and you aim the throw by watching them (Yash, 2026-12-05: "aiming with that arrow is
        /// little more sensitive and fast").
        /// </summary>
        public static void PredictSwing(Vector3 position, Vector3 forward, Vector3 up, Vector3 turnRate, Vector3 steerRate,
            Vector3 holeA, SwingPull a, Vector3 holeB, SwingPull b, float squeezeA, float squeezeB, float speed, in SwingRules rules,
            float dt, float seconds, float tailSeconds, Vector3[] points, out SwingForecast forecast)
        {
            forecast = new SwingForecast { CatchIndex = -1, ReleaseIndex = -1, ClosestA = holeA, ClosestB = holeB };
            if (points == null || points.Length == 0) return;
            var fwd = forward.sqrMagnitude > 1e-8f ? forward.normalized : Vector3.forward;
            var hullUp = up.sqrMagnitude > 1e-8f ? up.normalized : Vector3.up;
            var pos = position;
            var rate = turnRate;
            float step = Mathf.Max(1e-3f, dt), v = Mathf.Max(0f, speed);
            float bestA = float.MaxValue, bestB = float.MaxValue, tail = -1f;
            int n = 0;
            points[n++] = pos;
            int frames = Mathf.CeilToInt(Mathf.Max(0f, seconds) / step);
            for (int f = 0; f < frames && n < points.Length; f++)
            {
                var target = Vector3.zero;
                if (tail < 0f)
                {
                    bool caught = false;
                    SwingTriggers(ref a, ref b, squeezeA, squeezeB, rules.MinDegrees, rules.MaxDegrees, rules.PairMargin);
                    if (Look(ref a, holeA, pos, fwd, hullUp, rules.CatchDegrees, ref caught) && a.Stroke) Stroke(ref b, rules.Rule);
                    if (Look(ref b, holeB, pos, fwd, hullUp, rules.CatchDegrees, ref caught) && b.Stroke) Stroke(ref a, rules.Rule);
                    if (caught && forecast.CatchIndex < 0) forecast.CatchIndex = n - 1;
                    a.CircleHold = a.Pulling ? HoldCircle(fwd, holeA - pos, rules.CatchDegrees, rules.HoldGain) : 0f;
                    b.CircleHold = b.Pulling ? HoldCircle(fwd, holeB - pos, rules.CatchDegrees, rules.HoldGain) : 0f;
                    bool dropA = StrokeDropsFar(a, b, rules.Rule), dropB = StrokeDropsFar(b, a, rules.Rule);
                    if (dropA) a.Up = a.Pulling = false;
                    if (dropB) b.Up = b.Pulling = false;
                    if (a.Pulling || b.Pulling)
                    {
                        SwingWants(ref a, ref b, v, rules.MinDegrees, rules.MaxDegrees);
                        bool far = (a.Pulling && a.Distance > 2f * a.Reach) || (b.Pulling && b.Distance > 2f * b.Reach);
                        if (PassEnds(a, b) || far)
                        {
                            forecast.ReleaseIndex = n - 1;
                            forecast.ReleasePosition = pos;
                            // Where the eased turn settles once nothing pulls: the heading you leave on.
                            forecast.ReleaseForward = Settled(fwd, rate, rules.EaseSeconds);
                            if (a.Pulling) a.Up = false;
                            if (b.Pulling) b.Up = false;
                            tail = 0f;
                        }
                        else
                            target = SwingStep(ref a, ref b, v, rules.DegreesPerSecond, rules.Straighten, rules.FullBalance,
                                rules.PresenceReach, step, out _, out _) / step;
                    }
                    Turn(ref rate, target, step, rules.EaseSeconds, ref fwd, ref hullUp);
                    Steer(steerRate, step, ref fwd, ref hullUp);
                    Passed(ref a, holeA, pos, fwd);
                    Passed(ref b, holeB, pos, fwd);
                    // Nothing left to swing round: the rest is the tail.
                    if (tail < 0f && !a.Up && !b.Up) tail = 0f;
                }
                else
                {
                    if ((tail += step) > tailSeconds) break;
                    Turn(ref rate, target, step, rules.EaseSeconds, ref fwd, ref hullUp);   // the eased turn dies away
                    Steer(steerRate, step, ref fwd, ref hullUp);
                }

                pos += fwd * (v * step);
                points[n++] = pos;
                float da = (holeA - pos).sqrMagnitude, db = (holeB - pos).sqrMagnitude;
                if (da < bestA) { bestA = da; forecast.ClosestA = pos; }
                if (db < bestB) { bestB = db; forecast.ClosestB = pos; }
            }
            forecast.Count = n;
            if (forecast.ReleaseIndex < 0)
            {
                forecast.ReleasePosition = pos;
                forecast.ReleaseForward = fwd;
            }
        }

        /// <summary>The heading an eased turn settles on once nothing pulls: <paramref name="forward"/> turned on by
        /// <see cref="EaseTail"/> about the rate's axis.</summary>
        public static Vector3 Settled(Vector3 forward, Vector3 rate, float easeSeconds)
        {
            float degrees = EaseTail(rate, easeSeconds);
            return degrees > 1e-5f ? (Quaternion.AngleAxis(degrees, rate.normalized) * forward).normalized : forward;
        }

        // One frame of the hull's eased turn (EaseTurn), as StoatSlingExecutor.Turn applies it.
        static void Turn(ref Vector3 rate, Vector3 target, float dt, float easeSeconds, ref Vector3 fwd, ref Vector3 hullUp)
        {
            rate = EaseTurn(rate, target, dt, easeSeconds);
            float degrees = rate.magnitude * dt;
            if (degrees <= 1e-5f) return;
            var turn = Quaternion.AngleAxis(degrees, rate.normalized);
            fwd = (turn * fwd).normalized;
            hullUp = (turn * hullUp).normalized;
        }

        // One step of the stick's own turn in the hull's frame (VesselTransformer's Yaw, Pitch, Roll, in that order).
        static void Steer(Vector3 steerRate, float dt, ref Vector3 fwd, ref Vector3 hullUp)
        {
            if (steerRate.sqrMagnitude < 1e-8f) return;
            if (Mathf.Abs(steerRate.y) > 1e-5f)
                fwd = (Quaternion.AngleAxis(steerRate.y * dt, hullUp) * fwd).normalized;
            if (Mathf.Abs(steerRate.x) > 1e-5f)
            {
                var pitch = Quaternion.AngleAxis(steerRate.x * dt, Vector3.Cross(hullUp, fwd).normalized);
                fwd = (pitch * fwd).normalized;
                hullUp = (pitch * hullUp).normalized;
            }
            if (Mathf.Abs(steerRate.z) > 1e-5f)
                hullUp = (Quaternion.AngleAxis(steerRate.z * dt, fwd) * hullUp).normalized;
        }

        // ------------------------------------------------------------------ the aim (Yash, 2026-12-09: the right stick aims the hole)

        /// <summary>
        /// Where the right stick asks the reticle to be on the aim plane, in the unit disc (Yash, 2026-12-10: POSITION, not
        /// rate): the stick's own position, rescaled so the edge of <paramref name="deadZone"/> is the centre and full
        /// push is the rim. Inside the dead zone it is the centre: the reticle goes back to rest, like a stick recentring.
        /// <paramref name="curve"/> is the response curve (Yash, 2026-12-10: "all the time its getting over aimed"): the
        /// push past the dead zone raised to it, so above 1 a small tilt moves the reticle less and full tilt is still the
        /// rim (1.5: half tilt is 35% of the way out). 1 = in proportion.
        /// </summary>
        public static Vector2 AimTarget(Vector2 stick, float deadZone, float curve = 1f)
        {
            float push = stick.magnitude, dead = Mathf.Clamp(deadZone, 0f, 0.95f);
            if (push <= dead) return Vector2.zero;
            float past = Mathf.Clamp01((push - dead) / (1f - dead));
            return stick / push * (curve > 1f ? Mathf.Pow(past, curve) : past);
        }

        /// <summary>The reticle eased toward <paramref name="target"/> over about <paramref name="seconds"/>, so a twitch
        /// does not throw the wireframe; the same at any frame rate. 0 seconds snaps.</summary>
        public static Vector2 AimEase(Vector2 aim, Vector2 target, float dt, float seconds) =>
            seconds <= 1e-4f ? target : Vector2.Lerp(aim, target, 1f - Mathf.Exp(-Mathf.Max(0f, dt) / seconds));

        /// <summary>
        /// Where the hole would be laid, as an offset in the HULL's frame (x right, y up, z along the nose): the aim plane's
        /// centre <paramref name="ahead"/> along the nose, plus the reticle's place <paramref name="aim"/> (the unit disc)
        /// across <paramref name="planeRight"/> / <paramref name="planeUp"/> (the camera's right and up in the hull's frame,
        /// so up on the stick is up on the screen) out to <paramref name="sideMax"/>. At rest (<paramref name="aim"/> zero)
        /// it is ON the nose line (Yash, 2026-12-10: "the ultimate flight path will go forward straight"): that hole turns
        /// the hull 0 degrees (<see cref="AimStraight"/>), so it never catches head-on. The stick's direction is laid flat
        /// on the plane across the nose and its push kept whole, so a camera that lags the hull's turn (its right then leans
        /// along the nose) still puts full tilt <paramref name="sideMax"/> off the nose line: the bend is 1 and the whole
        /// turn is there (Yash, 2026-12-10: 180 degrees from the stick alone). Every distance × <paramref name="reach"/>
        /// (Space). Never behind the hull.
        /// </summary>
        public static Vector3 AimOffset(Vector2 aim, Vector3 planeRight, Vector3 planeUp, float ahead, float sideMax, float reach)
        {
            float k = Mathf.Max(0.01f, reach);
            var a = Vector2.ClampMagnitude(aim, 1f);
            var across = planeRight * a.x + planeUp * a.y;
            var flat = new Vector2(across.x, across.y);
            var side = flat.sqrMagnitude > 1e-10f ? flat.normalized * a.magnitude : Vector2.zero;
            float outward = Mathf.Max(0f, sideMax) * k;
            return new Vector3(side.x * outward, side.y * outward, Mathf.Max(0f, ahead) * k);
        }

        /// <summary>
        /// How straight a hole placed at <paramref name="offset"/> (the hull's frame, <see cref="AimOffset"/>) throws the
        /// hull, 0..1 (Yash, 2026-12-10: "only bend path when the thumbstick is tilted"): 1 on the nose line (the right
        /// stick at rest: the swing turns 0 degrees and the exit is the heading you came in on), falling in proportion to
        /// the tilt to 0 at <paramref name="fullTilt"/> of the stick's range (<paramref name="sideMax"/> ×
        /// <paramref name="reach"/> from the nose line) and beyond, where the trigger's whole turn is back. Read from the
        /// offset alone, which is what the press replicates, so every peer agrees.
        /// </summary>
        public static float AimStraight(Vector3 offset, float sideMax, float reach, float fullTilt)
        {
            float full = Mathf.Max(0f, sideMax) * Mathf.Max(0.01f, reach) * Mathf.Clamp01(fullTilt);
            float lateral = new Vector2(offset.x, offset.y).magnitude;
            return full > 1e-4f ? 1f - Mathf.Clamp01(lateral / full) : (lateral > 1e-4f ? 0f : 1f);
        }

        /// <summary>
        /// The STRAIGHT slingshot's speed-up (Yash, 2026-12-10: "going straight through black hole to slingshot forward is
        /// very slow, no acceleration at all"): how much faster than a laid hole's warp the hull flies as it closes on a
        /// hole aimed straight, as a share (0.3 = 30% more). It grows from 0 where the hole was laid
        /// (<paramref name="laidDistance"/> away) to <paramref name="bonus"/> at the hole, so the hull accelerates into
        /// it, and is scaled by how straight the hole was aimed (<paramref name="straight"/>,
        /// <see cref="AimStraight"/>): a hole at full tilt, and every autopilot's, gets none.
        /// </summary>
        public static float StraightPassBonus(float straight, float distance, float laidDistance, float bonus)
        {
            if (laidDistance <= 1e-3f) return 0f;
            float close = 1f - Mathf.Clamp01(distance / laidDistance);
            return Mathf.Max(0f, bonus) * Mathf.Clamp01(straight) * close;
        }

        /// <summary>The world point of a hull-frame <paramref name="offset"/> (<see cref="AimOffset"/>) for a hull at
        /// <paramref name="position"/> / <paramref name="rotation"/>. The press replicates the offset, and every peer lays its
        /// own copy of the hole from its own copy of the hull's pose.</summary>
        public static Vector3 AimWorld(Vector3 position, Quaternion rotation, Vector3 offset) => position + rotation * offset;

        /// <summary>The inverse of <see cref="AimWorld"/>: a world point in the hull's frame.</summary>
        public static Vector3 AimLocal(Vector3 position, Quaternion rotation, Vector3 world) =>
            Quaternion.Inverse(rotation) * (world - position);

        /// <summary>Two holes are on OPPOSITE sides of the nose line (both offsets in the hull's frame): a second hole placed
        /// across from a live one makes the pair, the straight warp (Yash, 2026-12-10: no new button). A hole on the nose
        /// line (the reticle at rest) is on no side, so it never makes a pair.</summary>
        public static bool OppositeSides(Vector3 offsetA, Vector3 offsetB) => offsetA.x * offsetB.x + offsetA.y * offsetB.y < 0f;

        /// <summary>
        /// Where an autopilot aims (it has no stick, <c>/vessel-ai</c>): on the side its target is on (the target's direction
        /// off the nose, in the hull's frame, so a target above gets a hole above), <paramref name="minSide"/> from the nose
        /// line for a turn of <paramref name="sharpDegrees"/> or more, widening to <paramref name="sideMax"/> for no turn
        /// at all; <paramref name="ahead"/> deep. <paramref name="sharpDegrees"/> 0 = always <paramref name="minSide"/>
        /// (the place the trained rows flew: 20 u aside). A target dead ahead or behind takes the right.
        /// </summary>
        public static Vector3 AiAim(Vector3 targetLocal, float ahead, float sideMax, float minSide, float sharpDegrees, float reach)
        {
            float k = Mathf.Max(0.01f, reach);
            var lateral = new Vector2(targetLocal.x, targetLocal.y);
            var dir = lateral.sqrMagnitude > 1e-6f ? lateral.normalized : Vector2.right;
            float turn = Vector3.Angle(Vector3.forward, targetLocal.sqrMagnitude > 1e-8f ? targetLocal : Vector3.forward);
            float sharp = sharpDegrees > 1e-3f ? Mathf.Clamp01(turn / sharpDegrees) : 1f;
            float distance = Mathf.Lerp(Mathf.Max(minSide, sideMax), Mathf.Max(0f, minSide), sharp) * k;
            return new Vector3(dir.x * distance, dir.y * distance, Mathf.Max(0f, ahead) * k);
        }

        // ── Aim help (Yash, 2026-12-05) ─────────────────────────────────────

        /// <summary>How far the thumbs moved this frame, in stick travel a second (each stick 0..1 a side). The Stoat passes
        /// the LEFT stick alone since 2026-12-09: the right stick aims, and aiming must not turn the hull harder.</summary>
        public static float StickTravel(Vector2 left, Vector2 right, Vector2 prevLeft, Vector2 prevRight, float dt) =>
            dt > 1e-6f ? ((left - prevLeft).magnitude + (right - prevRight).magnitude) / dt : 0f;

        /// <summary>The flick: <see cref="StickTravel"/> eased over <paramref name="easeSeconds"/>, so one jittery frame is not a
        /// flick and a quick flick is still felt.</summary>
        public static float EaseFlick(float flick, float travel, float dt, float easeSeconds) =>
            Mathf.Lerp(flick, Mathf.Max(0f, travel), 1f - Mathf.Exp(-Mathf.Max(0f, dt) / Mathf.Max(1e-3f, easeSeconds)));

        /// <summary>
        /// The stick's turn gain (Yash, 2026-12-05: "swifting my thumbstick ... should rotate more ... moving my thumbstick
        /// slowly ... slow down its rotation"; "harder to aim ... pitch up and pitch down"). A still or slow thumb turns at the
        /// plain rate; a fast one up to <paramref name="flickMax"/> × at <paramref name="flickRate"/> travel a second (smoothstep
        /// between). While a hole swings you the whole gain is <paramref name="swingSteer"/> × more, so the sticks can lift the
        /// swing out of its plane and aim the exit; the trigger still sets how far the hole turns you (up to 180°).
        /// </summary>
        public static float AimGain(float flick, float flickMax, float flickRate, bool swinging, float swingSteer)
        {
            float t = flickRate > 1e-4f ? Mathf.Clamp01(flick / flickRate) : 1f;
            float gain = 1f + (Mathf.Max(1f, flickMax) - 1f) * t * t * (3f - 2f * t);
            return gain * (swinging ? Mathf.Max(1f, swingSteer) : 1f);
        }

        // A stroke caught: the other hole's part under the rule (StoatSlingExecutor.StepSwing's).
        static void Stroke(ref SwingPull other, SwimRule rule)
        {
            if (StrokeCatch(ref other, rule)) other.Up = other.Pulling = false;
        }

        // PredictSwing's start of a frame for one hole: StoatSlingExecutor.StepSwing's. True when it starts pulling now.
        static bool Look(ref SwingPull pull, Vector3 hole, Vector3 pos, Vector3 fwd, Vector3 hullUp, float catchDegrees, ref bool caught)
        {
            if (!pull.Up) return false;
            var toHole = hole - pos;
            pull.Distance = toHole.magnitude;
            if (pull.Pulling || !SwingStarts(pos, fwd, hole, pull.Reach, catchDegrees)) return false;
            pull.Pulling = true;
            pull.Axis = SwingAxis(fwd, toHole, hullUp);
            pull.Turned = 0f;
            caught = true;
            return true;
        }

        // A hole flown past without a swing collapses (StoatSlingExecutor.StepSwing's "passed").
        static void Passed(ref SwingPull pull, Vector3 hole, Vector3 pos, Vector3 fwd)
        {
            if (!pull.Up || pull.Pulling) return;
            var toHole = hole - pos;
            if (Vector3.Dot(fwd, toHole) < 0f && toHole.magnitude > pull.Reach) pull.Up = false;
        }
    }
}
