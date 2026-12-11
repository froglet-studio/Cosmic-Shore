using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Turns an Ark Race hoop's ring round its own mouth (Shombith, 2026-12-01: "the green loop we can make them rotating"): on
    /// the ring's drawing only, about the axis the course flows through it, so the mouth and its crossing test never move.
    /// </summary>
    public sealed class RaceHoopSpin : MonoBehaviour
    {
        [Tooltip("Degrees a second the ring turns (negative: the other way).")]
        public float DegreesPerSecond = 40f;

        void Update() => transform.Rotate(0f, 0f, DegreesPerSecond * Time.deltaTime, Space.Self);
    }
}
