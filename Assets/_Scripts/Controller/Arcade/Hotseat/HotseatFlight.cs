using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// How a Hotseat AI flies, pure (HOTSEAT.md): get to the nucleus, and then stay in it. Every answer is a velocity the
    /// pilot wants; its direction is the stick and its length is the throttle.
    /// </summary>
    public static class HotseatFlight
    {
        /// <summary>
        /// Outside: the fastest approach it can still brake out of. <paramref name="brake"/> is the hull's own braking,
        /// units a second squared; the speed allowed falls to the nucleus's own at the edge of its middle.
        /// </summary>
        public static float ApproachSpeed(float distance, float middle, float nucleusSpeed, float brake) =>
            nucleusSpeed + Mathf.Sqrt(2f * brake * Mathf.Max(0f, distance - middle));

        /// <summary>
        /// Inside: the velocity that puts the pilot on the centre in <paramref name="seconds"/>, given where the centre will
        /// be by then. On the centre already, that is the nucleus's own, bends included.
        /// </summary>
        public static Vector3 HoldVelocity(Vector3 position, Vector3 centreThen, float seconds) =>
            (centreThen - position) / seconds;

        /// <summary>The throttle that takes <paramref name="speed"/> to <paramref name="wanted"/>: full or shut when far
        /// off, and eased across <paramref name="band"/> units a second.</summary>
        public static float Throttle(float speed, float wanted, float band) =>
            Mathf.Clamp01(0.5f + (wanted - speed) / Mathf.Max(1f, band));

        /// <summary>
        /// Seconds until a pilot can first be where the nucleus will be: the earliest time on its path the hull, at
        /// <paramref name="pace"/>, covers the distance to within <paramref name="reach"/> of it. A fast hull gets a small
        /// lead; one the nucleus outruns gets a spot farther round the loop to cut across to. <paramref name="most"/> when
        /// there is none.
        /// </summary>
        public static float MeetIn(Vector3 position, System.Func<float, Vector3> nucleusIn, float pace, float reach, float most)
        {
            for (float t = 0f; t < most; t += Mathf.Max(0.2f, t * 0.06f))
                if (Vector3.Distance(position, nucleusIn(t)) - reach <= pace * t) return t;
            return most;
        }
    }
}
