using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>Hotseat's tunable numbers. The point target is the End Game Conditions window's, never here.</summary>
    [CreateAssetMenu(menuName = "ScriptableObjects/Games/Hotseat Settings", fileName = "HotseatSettings")]
    public class HotseatSettingsSO : ScriptableObject
    {
        [Header("The seat (the nucleus, world units)")]
        [Tooltip("Its radius. It never changes during a match.")]
        [Min(10f)] public float nucleusRadius = 440f;

        [Header("The path (a new closed, irregular loop every match)")]
        [Tooltip("How fast the nucleus sets off, units a second. Most ships cruise at about 60.")]
        [Min(0f)] public float startSpeed = 50f;
        [Tooltip("The fastest it gets. Past a ship's own speed, that ship can only cut across the loop and meet it.")]
        [Min(0f)] public float topSpeed = 200f;
        [Tooltip("Seconds it takes to get from the first to the second.")]
        [Min(1f)] public float secondsToTopSpeed = 180f;
        [Tooltip("How far from the start the loop's farthest point is.")]
        [Min(100f)] public float pathReach = 1800f;

        [Header("Obstacles")]
        [Tooltip("The block every obstacle is made of.")]
        public Prism obstaclePrefab;
        [Tooltip("Danger: red, and a hit brakes a ship hard. Plain: a hit costs a little speed.")]
        public PrismKind obstacleKind = PrismKind.Danger;
        [Tooltip("How many obstacles: walls, pillars, triangles and rocks in turn. Fewer land if there is no room.")]
        [Range(0, 150)] public int obstacleCount = 60;
        [Tooltip("About half of them stand within this distance of the path.")]
        [Min(0f)] public float obstacleNearPath = 450f;
        [Tooltip("The rest stand within this distance of it, which fills the middle of the loop.")]
        [Min(0f)] public float obstacleScatter = 1000f;
        [Tooltip("No obstacle this close to the start. Keep it past the ring the ships start on (840).")]
        [Min(0f)] public float startClearRadius = 900f;

        [Header("Scoring")]
        [Tooltip("Seconds alone in the seat for one point.")]
        [Min(0.1f)] public float secondsPerPoint = 1f;

        [Header("Feedback")]
        [Tooltip("How brightly the nucleus glows while nobody has it, in the colour set's free-to-take colour (1: the plain cage).")]
        [Min(0f)] public float freeGlow = 6f;
        [Tooltip("How brightly it glows in its holder's colour.")]
        [Min(0f)] public float heldGlow = 12f;
        [Tooltip("Seconds the nucleus takes to turn to its new holder's colour.")]
        [Min(0.01f)] public float colourEaseSeconds = 0.25f;
        [Tooltip("The flare when the seat changes hands: how much brighter, and for how long.")]
        [Min(0f)] public float flareGain = 1.5f;
        [Min(0f)] public float flareSeconds = 0.6f;
        [Tooltip("The least seconds between two 'took the seat' toasts.")]
        [Min(0f)] public float takenToastSeconds = 4f;

        [Header("AI")]
        [Tooltip("Outside the nucleus, an AI aims where the nucleus will be when it can get there, at most this many seconds ahead.")]
        [Min(0f)] public float aiLeadSeconds = 15f;
        [Tooltip("Inside the seat an AI circles at this share of its radius.")]
        [Range(0.1f, 0.9f)] public float aiCircleShare = 0.45f;
        [Tooltip("Degrees ahead of itself an AI aims while it circles.")]
        [Range(20f, 120f)] public float aiCircleLeadDegrees = 70f;
    }
}
