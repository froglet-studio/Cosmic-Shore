using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>Hotseat's tunable numbers. The point target is the End Game Conditions window's, never here.</summary>
    [CreateAssetMenu(menuName = "ScriptableObjects/Games/Hotseat Settings", fileName = "HotseatSettings")]
    public class HotseatSettingsSO : ScriptableObject
    {
        [Header("The seat (the nucleus, world units)")]
        [Tooltip("Its radius at the start, and what it grows back to while one pilot or nobody is inside.")]
        [Min(10f)] public float fullRadius = 220f;
        [Tooltip("The smallest it shrinks to while contested. Keep it wide enough for one hull to circle in.")]
        [Min(10f)] public float smallestRadius = 70f;
        [Tooltip("How fast it shrinks while two or more pilots are inside.")]
        [Min(0f)] public float shrinkPerSecond = 22f;
        [Tooltip("How fast it grows back.")]
        [Min(0f)] public float growPerSecond = 12f;

        [Header("Scoring")]
        [Tooltip("Seconds alone in the seat for one point.")]
        [Min(0.1f)] public float secondsPerPoint = 1f;

        [Header("Feedback")]
        [Tooltip("Seconds the nucleus takes to turn to its new holder's colour.")]
        [Min(0.01f)] public float colourEaseSeconds = 0.25f;
        [Tooltip("The flare when the seat changes hands: how much brighter, and for how long.")]
        [Min(0f)] public float flareGain = 1.5f;
        [Min(0f)] public float flareSeconds = 0.6f;
        [Tooltip("The least seconds between two 'took the seat' toasts.")]
        [Min(0f)] public float takenToastSeconds = 4f;

        [Header("AI")]
        [Tooltip("Inside the seat an AI circles at this share of its radius.")]
        [Range(0.1f, 0.9f)] public float aiCircleShare = 0.45f;
        [Tooltip("Degrees ahead of itself an AI aims while it circles.")]
        [Range(20f, 120f)] public float aiCircleLeadDegrees = 70f;
    }
}
