using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The pure arithmetic of the Stoat's neck latch (<c>R_VesselActions/STOAT_LATCH.md</c>), held by
    /// <c>StoatLatchTests</c>: which prey the aim picks, what the latch hunts at each Charge level, how the lunge flies
    /// and gives up, the cooldown, and who is a rival. No Unity object, no scene.
    /// </summary>
    public static class StoatLatchMath
    {
        /// <summary>What a candidate is to the latch. Values are sent over the network (<c>StoatLatchNetworkRelay</c>).</summary>
        public enum Prey : byte
        {
            None = 0,
            /// <summary>One creature with its own heart, belonging to no giant.</summary>
            Creature = 1,
            /// <summary>A giant's body (<see cref="IGiantBody"/>): bitten, never killed whole.</summary>
            Giant = 2,
            /// <summary>A rival vessel: a scored petal hit, never a kill (PvP is petals only).</summary>
            Rival = 3,
        }

        /// <summary>
        /// Whether the latch hunts <paramref name="prey"/>. Rivals at every level. Below Charge 5 small creatures only (a
        /// giant is not ringed). At Charge 5 (<paramref name="bigGame"/>) giants, and small creatures only when
        /// <paramref name="spareSmall"/> is off.
        /// </summary>
        public static bool Hunts(Prey prey, bool bigGame, bool spareSmall) => prey switch
        {
            Prey.Rival => true,
            Prey.Giant => bigGame,
            Prey.Creature => !bigGame || !spareSmall,
            _ => false,
        };

        /// <summary>The latch's range: <paramref name="baseRange"/> x Charge's reach (never below the base).</summary>
        public static float Range(float baseRange, float reach) => Mathf.Max(0f, baseRange) * Mathf.Max(1f, reach);

        /// <summary>
        /// One candidate against the aim. The aim ray starts at <paramref name="rayOrigin"/> (the camera; an AI's nose)
        /// along the unit <paramref name="rayForward"/>; the range is measured from <paramref name="hull"/>. The candidate
        /// is a sphere (<paramref name="radius"/> 0 for a heart or a hull): its point nearest the ray is what is aimed at,
        /// so a ray through a giant's body scores as dead centre. False outside the cone or past the range. A lower
        /// <paramref name="score"/> wins: the angle off the ray first (x <paramref name="angleWeight"/>), then the distance.
        /// </summary>
        public static bool Score(Vector3 rayOrigin, Vector3 rayForward, Vector3 hull, Vector3 centre, float radius,
                                 float range, float cosCone, float angleWeight, out float score, out Vector3 aimPoint,
                                 out float cos)
        {
            score = float.PositiveInfinity;
            cos = -1f;
            aimPoint = centre;
            if (radius > 0f)
            {
                float along = Mathf.Max(0f, Vector3.Dot(centre - rayOrigin, rayForward));
                Vector3 onRay = rayOrigin + rayForward * along;
                Vector3 off = onRay - centre;
                float offSqr = off.sqrMagnitude;
                aimPoint = offSqr <= radius * radius ? onRay : centre + off * (radius / Mathf.Sqrt(offSqr));
            }
            Vector3 fromHull = aimPoint - hull;
            float distSqr = fromHull.sqrMagnitude;
            if (distSqr > range * range) return false;
            Vector3 fromEye = aimPoint - rayOrigin;
            float eyeSqr = fromEye.sqrMagnitude;
            if (eyeSqr < 1e-4f) return false;
            cos = Vector3.Dot(fromEye / Mathf.Sqrt(eyeSqr), rayForward);
            if (cos < cosCone) return false;
            score = (1f - cos) * angleWeight + Mathf.Sqrt(distSqr);
            return true;
        }

        /// <summary>
        /// The aim axis turned toward the black hole reticle (Garrett via Yash, 2026-12-19: the bite aims where the reticle
        /// aims). <paramref name="viewForward"/> is the axis with the stick at rest, the middle of the screen.
        /// <paramref name="aimLocal"/> is the reticle's offset in the hull's own frame (<c>StoatSlingMath.AimOffset</c>, the
        /// one the placed hole and the drawn reticle use); at rest it lies on the nose line. The axis is turned by the
        /// rotation that carries the nose onto the line from the hull through the reticle, by <paramref name="share"/> of
        /// it (0 none, 1 all). The reticle at rest (or a zero share) returns <paramref name="viewForward"/> unchanged. The
        /// offset is in the hull's frame, so the same stick gives the same turn at any heading or roll.
        /// </summary>
        public static Vector3 ReticleAxis(Vector3 viewForward, Quaternion hullRotation, Vector3 aimLocal, float share)
        {
            share = Mathf.Clamp01(share);
            bool onNose = aimLocal.x == 0f && aimLocal.y == 0f;
            if (share <= 0f || onNose || aimLocal.sqrMagnitude < 1e-8f) return viewForward;
            // The turn from the nose onto the hull-to-reticle line, in the world (Rodrigues; no engine call, so the tests
            // run anywhere). The reticle is always ahead of the hull, so the two are never opposite.
            Vector3 nose = hullRotation * Vector3.forward, line = (hullRotation * aimLocal).normalized;
            Vector3 axis = Vector3.Cross(nose, line);
            float sin = axis.magnitude;
            if (sin < 1e-6f) return viewForward;
            axis /= sin;
            float angle = Mathf.Atan2(sin, Vector3.Dot(nose, line)) * share;
            float c = Mathf.Cos(angle), s = Mathf.Sin(angle);
            var v = viewForward;
            return (v * c + Vector3.Cross(axis, v) * s + axis * (Vector3.Dot(axis, v) * (1f - c))).normalized;
        }

        /// <summary>How near the middle of the screen the candidate is, 0 at the cone's edge to 1 dead centre (the ring
        /// tightens with it).</summary>
        public static float Centred01(float cos, float cosCone) =>
            cosCone >= 1f ? 1f : Mathf.Clamp01((cos - cosCone) / (1f - cosCone));

        /// <summary>
        /// One frame of the lunge: <paramref name="position"/> flies straight at <paramref name="target"/> (where the prey
        /// is NOW) at <paramref name="speed"/>. True on arrival, within <paramref name="biteDistance"/> or a frame's step;
        /// the position then stops <paramref name="biteDistance"/> short of the target on the lunge's line, so the hull is
        /// never put inside its prey. <paramref name="heading"/> is the lunge's unit direction this frame (kept when the
        /// hull is already on the target).
        /// </summary>
        public static bool StepLunge(ref Vector3 position, Vector3 target, float speed, float dt, float biteDistance,
                                     ref Vector3 heading)
        {
            Vector3 to = target - position;
            float dist = to.magnitude;
            if (dist > 1e-4f) heading = to / dist;
            float step = Mathf.Max(0f, speed) * Mathf.Max(0f, dt);
            if (dist <= Mathf.Max(biteDistance, step))
            {
                if (dist > biteDistance) position = target - heading * biteDistance;
                return true;
            }
            position += heading * step;
            return false;
        }

        /// <summary>Seconds a lunge over <paramref name="distance"/> takes (300 u at 1,400 u/s with an 8 u bite: 0.21 s).</summary>
        public static float LungeSeconds(float distance, float speed, float biteDistance) =>
            speed <= 0f ? float.PositiveInfinity : Mathf.Max(0f, distance - Mathf.Max(0f, biteDistance)) / speed;

        /// <summary>The lunge gives up: its prey is gone, or it has flown <paramref name="maxSeconds"/> without arriving.</summary>
        public static bool GivesUp(bool preyGone, float elapsed, float maxSeconds) => preyGone || elapsed > maxSeconds;

        /// <summary>The cooldown as a fill, 0 the moment the latch bit (or gave up) to 1 when LT will jump again.</summary>
        public static float Ready01(float now, float cooledAt, float cooldown) =>
            cooldown <= 0f ? 1f : Mathf.Clamp01(1f - (cooledAt - now) / cooldown);

        /// <summary>
        /// Whether a vessel is prey: never the Stoat itself, never a teammate (same domain), never a pilot whose domain is
        /// not known yet (the retired Ripple's rule, kept).
        /// </summary>
        public static bool IsRival(bool isSelf, bool domainsKnown, Domains theirs, Domains mine) =>
            !isSelf && domainsKnown && theirs != mine;

        /// <summary>
        /// The autopilot's press (belief only, never the stick): it has had this candidate in its cone for
        /// <paramref name="noticeSeconds"/>, and the candidate is within the tighter cone it accepts.
        /// </summary>
        public static bool AutopilotPresses(float seenFor, float noticeSeconds, float cos, float cosAccept) =>
            seenFor >= noticeSeconds && cos >= cosAccept;

        /// <summary>
        /// The simulating machine's check of an owner's bite: the bite point must be within <paramref name="tolerance"/>
        /// of where that machine sees the Stoat (the lunge's last stretch plus latency), and the prey it finds must be
        /// within <paramref name="snap"/> of the bite point.
        /// </summary>
        public static bool BiteAccepted(Vector3 stoatSeenAt, Vector3 bitePoint, Vector3 preyAt, float tolerance, float snap) =>
            (bitePoint - stoatSeenAt).sqrMagnitude <= tolerance * tolerance &&
            (preyAt - bitePoint).sqrMagnitude <= snap * snap;
    }
}
