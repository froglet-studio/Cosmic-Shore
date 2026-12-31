using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>What a Corona stinger is flying at.</summary>
    public enum CoronaStingerGoal
    {
        /// <summary>The heart's omni crystal, with nothing planted: the touch blooms round the hull itself.</summary>
        Heart = 0,
        /// <summary>The heart's omni crystal, with bombs planted: the touch blooms every one of them.</summary>
        Cash = 1,
        /// <summary>A pass off a rival's hull, to graze a bomb onto it.</summary>
        Plant = 2,
        /// <summary>Away from the heart with a bomb held: the run-up the next touch needs.</summary>
        RunOut = 3,
        /// <summary>Away from the heart without a bomb: along a shell, so its tiles pay energy.</summary>
        Arm = 4,
    }

    /// <summary>
    /// The decisions of <see cref="CoronaStinger"/> as pure functions, so the ones a playtest would argue about are
    /// tested (<c>CoronaStingerPlanTests</c>) as they ship.
    ///
    /// <para>The Manta's geometry decides the loop: at its cruise it turns in a circle wider than the heart, so it
    /// cannot stay in the heart and it cannot follow a rival that turns. It can only come through, go out far enough to
    /// turn, and come through again.</para>
    /// </summary>
    public static class CoronaStingerPlan
    {
        /// <summary>
        /// Is a pass on a rival worth leaving the crystal for? Only with a bomb held, able to score, and before the
        /// board is full or the fuse is short: then the crystal comes first.
        /// </summary>
        public static bool MayPlant(int armed, int planted, int liveRivals, float cashAtBombs, float fuseRemaining,
                                    float cashAtFuseSeconds, bool breakingOff)
        {
            if (armed <= 0 || breakingOff || liveRivals <= 0) return false;
            if (planted <= 0) return true;
            // Never wait for more bombs than there are rivals to carry them (a 2v2 has two).
            if (planted >= Mathf.Min(cashAtBombs, liveRivals)) return false;
            return fuseRemaining < 0f || fuseRemaining > cashAtFuseSeconds;
        }

        /// <summary>
        /// Seconds until the hull meets the rival, both on their present courses, with the hull turned straight onto
        /// the meeting point at <paramref name="speed"/>. False when it cannot be met within
        /// <paramref name="maxSeconds"/>: an even race never closes on a hull that is flying away.
        /// </summary>
        public static bool TryIntercept(Vector3 toRival, Vector3 rivalVelocity, float speed, float maxSeconds,
                                        out float seconds)
        {
            // |toRival + v t| = speed t, the smaller positive root.
            seconds = 0f;
            float a = rivalVelocity.sqrMagnitude - speed * speed;
            float b = 2f * Vector3.Dot(toRival, rivalVelocity);
            float c = toRival.sqrMagnitude;
            if (Mathf.Abs(a) < 1e-3f)
            {
                if (b >= -1e-4f) return false;
                seconds = -c / b;
            }
            else
            {
                float disc = b * b - 4f * a * c;
                if (disc < 0f) return false;
                float root = Mathf.Sqrt(disc);
                float t0 = (-b - root) / (2f * a), t1 = (-b + root) / (2f * a);
                float low = Mathf.Min(t0, t1), high = Mathf.Max(t0, t1);
                seconds = low > 0f ? low : high;
            }
            return seconds > 0f && seconds <= maxSeconds;
        }

        /// <summary>
        /// Should the hull turn from running out to coming in? Out until the crystal is a run-up away
        /// (<paramref name="runway"/>), and on while <paramref name="silencedSeconds"/> would still be running on arrival
        /// (half a turn and the way back): a silenced pilot's bloom scores nothing. Never further than
        /// <paramref name="furthest"/>, however long the silence.
        /// </summary>
        public static bool ShouldComeIn(float distance, float runway, float furthest, float turnRadius, float speed,
                                        float silencedSeconds)
        {
            if (distance < runway) return false;
            if (distance >= furthest) return true;
            return silencedSeconds <= (distance + Mathf.PI * turnRadius) / Mathf.Max(1f, speed);
        }

        /// <summary>
        /// Has the run at the crystal failed (passed it, or it moved to where the hull cannot turn to)? Never while the
        /// hull is closing on it.
        /// </summary>
        public static bool ShouldRunOut(Vector3 toCrystal, Vector3 heading, float turnRadius, float touchRadius) =>
            Vector3.Dot(toCrystal, heading) <= 0.5f * toCrystal.magnitude * heading.magnitude &&
            PursuitReachability.IsInsideTurningCircle(toCrystal, heading, turnRadius, touchRadius);

        /// <summary>
        /// Where the straight line <paramref name="from"/> to <paramref name="to"/> goes in through a shell of
        /// <paramref name="radius"/> round the origin, or false when it does not.
        /// </summary>
        public static bool TryEntryPoint(Vector3 from, Vector3 to, float radius, out Vector3 point)
        {
            point = default;
            if (from.sqrMagnitude <= radius * radius) return false;
            Vector3 d = to - from;
            float a = d.sqrMagnitude;
            if (a < 1e-6f) return false;
            float b = Vector3.Dot(from, d);
            float disc = b * b - a * (from.sqrMagnitude - radius * radius);
            if (b >= 0f || disc < 0f) return false;
            float t = (-b - Mathf.Sqrt(disc)) / a;
            if (t > 1f) return false;
            point = from + d * t;
            return true;
        }
    }
}
