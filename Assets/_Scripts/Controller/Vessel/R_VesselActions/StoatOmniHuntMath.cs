using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Stoat's omni crystal hunt, the Lookout (<c>Docs/Stoat/OMNI_HUNT_PLAN.md</c>), as pure arithmetic: the view's
    /// clock, the reticle on the screen and its ray into the world, the pulled-back camera, what is on screen, and how
    /// big a ring must be to be seen from there. No scene, no state: <see cref="StoatOmniHunt"/> holds those.
    ///
    /// <para>The reticle's position is in SCREEN HEIGHTS from the middle of the screen: y runs -0.5 (bottom) to 0.5
    /// (top), x runs -aspect/2 to aspect/2. One unit of stick travel is therefore the same distance in both axes.</para>
    /// </summary>
    public static class StoatOmniHuntMath
    {
        /// <summary>True once the view has been up for its whole time.</summary>
        public static bool ViewOver(float elapsed, float viewSeconds) => elapsed >= Mathf.Max(0f, viewSeconds);

        /// <summary>The view's time left as a fill, 1 at the pickup to 0 at the end.</summary>
        public static float Left01(float elapsed, float viewSeconds) =>
            viewSeconds <= 0f ? 0f : Mathf.Clamp01(1f - elapsed / viewSeconds);

        /// <summary>Half the screen in screen heights, less the margin the reticle keeps from the edge.</summary>
        public static Vector2 ReticleBounds(float aspect, float margin) =>
            new(Mathf.Max(0f, 0.5f * Mathf.Max(0.1f, aspect) - margin), Mathf.Max(0f, 0.5f - margin));

        /// <summary>The reticle after <paramref name="dt"/> of <paramref name="stick"/> (each axis -1..1) at
        /// <paramref name="speed"/> screen heights a second, held inside the screen.</summary>
        public static Vector2 StepReticle(Vector2 reticle, Vector2 stick, float speed, float dt, float aspect, float margin)
        {
            stick = Vector2.ClampMagnitude(stick, 1f);
            return ClampReticle(reticle + stick * (Mathf.Max(0f, speed) * Mathf.Max(0f, dt)), aspect, margin);
        }

        /// <summary>
        /// The reticle's velocity (screen heights a second) the pilot is asking for: nothing inside the stick's
        /// <paramref name="deadZone"/>, then the push past it raised to <paramref name="curve"/> so a small tilt moves it
        /// slowly, up to <paramref name="speed"/> at full tilt. The hole reticle's own dead zone and curve
        /// (<see cref="StoatSlingMath.AimTarget"/>).
        /// </summary>
        public static Vector2 ReticleVelocity(Vector2 stick, float deadZone, float curve, float speed) =>
            StoatSlingMath.AimTarget(Vector2.ClampMagnitude(stick, 1f), deadZone, curve) * Mathf.Max(0f, speed);

        /// <summary>The reticle's velocity eased toward what the pilot asks for over about <paramref name="seconds"/>,
        /// the same at any frame rate, so a twitch of the stick does not throw it. 0 seconds follows the stick at once.</summary>
        public static Vector2 SmoothVelocity(Vector2 velocity, Vector2 wanted, float dt, float seconds) =>
            StoatSlingMath.AimEase(velocity, wanted, dt, seconds);

        /// <summary>The reticle after <paramref name="dt"/> at <paramref name="velocity"/>, held inside the screen.</summary>
        public static Vector2 MoveReticle(Vector2 reticle, Vector2 velocity, float dt, float aspect, float margin) =>
            ClampReticle(reticle + velocity * Mathf.Max(0f, dt), aspect, margin);

        /// <summary>
        /// Where a world <paramref name="point"/> is on the screen, in the reticle's units (screen heights from the
        /// middle): the inverse of <see cref="ReticleDirection"/>. False behind the camera.
        /// </summary>
        public static bool WorldToReticle(Vector3 cameraPosition, Quaternion cameraRotation, float tanHalfFov, Vector3 point,
            out Vector2 reticle)
        {
            Vector3 local = Quaternion.Inverse(cameraRotation) * (point - cameraPosition);
            reticle = default;
            if (local.z <= 0.01f) return false;
            float k = 2f * Mathf.Max(1e-4f, tanHalfFov) * local.z;
            reticle = new Vector2(local.x / k, local.y / k);
            return true;
        }

        /// <summary>
        /// How much the aim help holds the reticle to a prey at <paramref name="toPrey"/> (the prey's screen place less
        /// the reticle's), 0 to 1. Nothing outside <paramref name="radius"/>. With the stick at rest it is whole. With
        /// the stick pushed it is the share of the push that goes TOWARD the prey, so pushing across or away lets go.
        /// </summary>
        public static float AssistHold(Vector2 toPrey, Vector2 wanted, float radius)
        {
            float distance = toPrey.magnitude;
            if (radius <= 0f || distance > radius) return 0f;
            float push = wanted.magnitude;
            if (push <= 1e-5f) return 1f;
            if (distance <= 1e-5f) return 0f;   // on the prey and pushing: every way is away
            return Mathf.Clamp01(Vector2.Dot(wanted / push, toPrey / distance));
        }

        /// <summary>
        /// The share of the reticle's speed kept near a prey: <paramref name="slow"/> on it, rising to 1 at
        /// <paramref name="radius"/>, and 1 whenever the help has let go (<paramref name="hold"/> 0).
        /// </summary>
        public static float AssistSpeedShare(float distance, float radius, float slow, float hold)
        {
            if (radius <= 0f || hold <= 0f || distance >= radius) return 1f;
            return Mathf.Lerp(Mathf.Clamp01(slow), 1f, Mathf.Clamp01(distance / radius));
        }

        /// <summary>The reticle eased onto the prey's screen place <paramref name="prey"/> over about
        /// <paramref name="seconds"/>, by the share <paramref name="hold"/>; the same at any frame rate.</summary>
        public static Vector2 AssistPull(Vector2 reticle, Vector2 prey, float hold, float dt, float seconds)
        {
            if (hold <= 0f) return reticle;
            float step = seconds <= 1e-4f ? 1f : 1f - Mathf.Exp(-Mathf.Max(0f, dt) / seconds);
            return Vector2.Lerp(reticle, prey, Mathf.Clamp01(hold) * step);
        }

        /// <summary>A reticle position held inside the screen.</summary>
        public static Vector2 ClampReticle(Vector2 reticle, float aspect, float margin)
        {
            var bounds = ReticleBounds(aspect, margin);
            return new Vector2(Mathf.Clamp(reticle.x, -bounds.x, bounds.x), Mathf.Clamp(reticle.y, -bounds.y, bounds.y));
        }

        /// <summary>A pointer's pixel position as a reticle position (screen heights from the middle).</summary>
        public static Vector2 PixelToReticle(Vector2 pixel, float screenWidth, float screenHeight)
        {
            float h = Mathf.Max(1f, screenHeight);
            return new Vector2((pixel.x - 0.5f * screenWidth) / h, (pixel.y - 0.5f * h) / h);
        }

        /// <summary>The unit world direction the reticle points along, for a perspective camera turned
        /// <paramref name="cameraRotation"/> whose half vertical field of view has tangent <paramref name="tanHalfFov"/>.</summary>
        public static Vector3 ReticleDirection(Vector2 reticle, Quaternion cameraRotation, float tanHalfFov)
        {
            float k = 2f * Mathf.Max(1e-4f, tanHalfFov);
            return cameraRotation * new Vector3(reticle.x * k, reticle.y * k, 1f).normalized;
        }

        /// <summary>True when <paramref name="point"/> is in front of the camera and inside its picture.</summary>
        public static bool OnScreen(Vector3 cameraPosition, Quaternion cameraRotation, float tanHalfFov, float aspect, Vector3 point)
        {
            Vector3 local = Quaternion.Inverse(cameraRotation) * (point - cameraPosition);
            if (local.z <= 0.01f) return false;
            float halfHeight = local.z * Mathf.Max(1e-4f, tanHalfFov);
            return Mathf.Abs(local.y) <= halfHeight && Mathf.Abs(local.x) <= halfHeight * Mathf.Max(0.1f, aspect);
        }

        /// <summary>The cosine of the angle from the camera's forward to a corner of its picture: a cone that holds the
        /// whole screen, for the pass that finds everything the view shows.</summary>
        public static float CosScreenCorner(float tanHalfFov, float aspect)
        {
            float y = Mathf.Max(1e-4f, tanHalfFov), x = y * Mathf.Max(0.1f, aspect);
            return 1f / Mathf.Sqrt(1f + x * x + y * y);
        }

        /// <summary>
        /// The pulled-back camera: <paramref name="distance"/> from the Stoat, behind it along
        /// <paramref name="heldForward"/> and raised <paramref name="pitchDegrees"/> toward <paramref name="heldUp"/>,
        /// looking at the Stoat, which is therefore in the middle of the screen.
        /// </summary>
        public static void CameraPose(Vector3 stoat, Vector3 heldForward, Vector3 heldUp, float distance, float pitchDegrees,
                                      out Vector3 position, out Vector3 lookAt)
        {
            float pitch = Mathf.Clamp(pitchDegrees, 0f, 89f) * Mathf.Deg2Rad;
            float d = Mathf.Max(1f, distance);
            position = stoat - heldForward.normalized * (d * Mathf.Cos(pitch)) + heldUp.normalized * (d * Mathf.Sin(pitch));
            lookAt = stoat;
        }

        /// <summary>
        /// A ring's world radius when it must never look smaller than <paramref name="minScreenHeights"/> of the screen's
        /// height from <paramref name="distanceFromCamera"/>: its own radius, or the radius that size needs, whichever is
        /// larger. What makes a 10 u creature findable from 1,000 u away.
        /// </summary>
        public static float SeenRadius(float worldRadius, float distanceFromCamera, float tanHalfFov, float minScreenHeights) =>
            Mathf.Max(worldRadius, ScreenRadius(distanceFromCamera, tanHalfFov, minScreenHeights));

        /// <summary>The world radius that covers <paramref name="screenHeights"/> of the screen's height at
        /// <paramref name="distanceFromCamera"/>.</summary>
        public static float ScreenRadius(float distanceFromCamera, float tanHalfFov, float screenHeights) =>
            Mathf.Max(0f, distanceFromCamera) * 2f * Mathf.Max(1e-4f, tanHalfFov) * Mathf.Max(0f, screenHeights);

        /// <summary>How many of a ring's <paramref name="segments"/> are drawn with <paramref name="left01"/> of the
        /// time left: all at 1, none at 0, never fewer than 1 while any time is left.</summary>
        public static int ArcSegments(float left01, int segments) =>
            left01 <= 0f ? 0 : Mathf.Clamp(Mathf.CeilToInt(Mathf.Clamp01(left01) * segments), 1, Mathf.Max(1, segments));

        /// <summary>The longest a lunge over <paramref name="distance"/> may take before it gives up: the flight at
        /// <paramref name="speed"/> plus <paramref name="slackSeconds"/>, never past <paramref name="maxSeconds"/>.</summary>
        public static float LungeSeconds(float distance, float speed, float slackSeconds, float maxSeconds) =>
            Mathf.Min(Mathf.Max(0.05f, maxSeconds), Mathf.Max(0f, distance) / Mathf.Max(1f, speed) + Mathf.Max(0f, slackSeconds));
    }
}
