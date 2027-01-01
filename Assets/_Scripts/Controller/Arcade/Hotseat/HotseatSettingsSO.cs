using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>Who scores while two or more pilots are inside the nucleus.</summary>
    public enum HotseatContest
    {
        NobodyScores = 0,
        NewestTakesIt = 1,
    }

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

        [Tooltip("With two or more inside. Nobody Scores: they block each other. Newest Takes It: the last to fly in has it, and a robbed pilot has to fly out and come back in.")]
        public HotseatContest contest = HotseatContest.NewestTakesIt;
        [Tooltip("Newest Takes It: how far past the edge a pilot has to get before flying in counts again.")]
        [Min(0f)] public float leaveDistance = 120f;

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
        [Tooltip("Outside the nucleus, an AI aims where the nucleus will be when it can get there, at most this many seconds ahead. Long enough lets a slow ship cut across the loop and wait.")]
        [Min(0f)] public float aiLeadSeconds = 90f;
        [Tooltip("Inside, each AI keeps its own spot this share of the radius off the centre, so they do not stack up.")]
        [Range(0f, 0.8f)] public float aiStationShare = 0.35f;
        [Tooltip("Inside, how hard an AI flies back to its spot: units a second for each unit it is off.")]
        [Range(0.1f, 3f)] public float aiPullPerSecond = 0.6f;
        [Tooltip("The slowest an AI flies inside: under this a hull cannot turn.")]
        [Min(0f)] public float aiSlowest = 30f;
        [Tooltip("Robbed, an AI too slow to get ahead of the nucleus waits this long before it flies out to come in again.")]
        [Min(0f)] public float aiPatienceSeconds = 3f;
        [Tooltip("Robbed, an AI flies out this much faster than the nucleus, units a second.")]
        [Min(0f)] public float aiLeaveSpeed = 120f;
        [Tooltip("How gently an AI works its throttle: speed it is off by, units a second, from half to full.")]
        [Min(1f)] public float aiThrottleBand = 40f;
        [Tooltip("Seconds of flight ahead an AI looks for obstacles.")]
        [Range(0.2f, 4f)] public float aiLookSeconds = 1.5f;

        [Header("Testing")]
        [Tooltip("Editor and development builds only: the AI flies your ship too, and the left and right arrows move the camera from ship to ship.")]
        public bool watchAI;
    }
}
