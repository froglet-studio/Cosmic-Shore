using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>How well an AI of one difficulty reads the nucleus. It changes what the AI believes, never its stick or hull.</summary>
    [System.Serializable]
    public struct HotseatSkill
    {
        [Tooltip("Seconds late it sees where the nucleus is. The faster the nucleus flies, the farther off this puts it.")]
        [Range(0f, 3f)] public float seesLate;
        [Tooltip("How far off it can misjudge the centre, as a share of the nucleus's radius. It misjudges afresh every few seconds.")]
        [Range(0f, 1.5f)] public float misjudges;
        [Tooltip("Seconds of flight ahead it looks for obstacles.")]
        [Range(0f, 4f)] public float looksAhead;
    }

    /// <summary>Hotseat's tunable numbers. The match length is the End Game Conditions window's, never here.</summary>
    [CreateAssetMenu(menuName = "ScriptableObjects/Games/Hotseat Settings", fileName = "HotseatSettings")]
    public class HotseatSettingsSO : ScriptableObject
    {
        [Header("The seat (the nucleus, world units)")]
        [Tooltip("Its radius. It never changes during a match.")]
        [Min(10f)] public float nucleusRadius = 440f;

        [Header("The white Cacti that marks the centre (look only: ships fly through it)")]
        [Tooltip("The game's Cacti plant. It is grown the same way every match, from the seed.")]
        public Flora cactusPlant;
        public Mesh cactusBlock;
        public Material cactusBlockMaterial;
        public MeshFilter cactusStalk;
        [Tooltip("Another number is another shape.")]
        public int cactusSeed = 8;
        [Tooltip("Blocks and stalks in it.")]
        [Range(50, 600)] public int cactusParts = 260;
        [Tooltip("How wide it is, world units.")]
        [Min(1f)] public float cactusSize = 90f;
        [Tooltip("How bright its edges are, and its faces.")]
        [Min(0f)] public float cactusGlow = 1.5f;
        [Range(0f, 1f)] public float cactusFace = 0.25f;
        [Tooltip("How fast it turns, degrees a second.")]
        public float cactusTurnSpeed = 40f;
        [Tooltip("It slowly grows and shrinks by this share of its size. 0: it keeps still.")]
        [Range(0f, 0.5f)] public float cactusBreath = 0.08f;
        [Tooltip("Seconds for one breath, in and out.")]
        [Min(0.5f)] public float cactusBreathSeconds = 3f;
        [Tooltip("When a different team takes the nucleus it jumps up by this share of its size. 0: no pop.")]
        [Range(0f, 2f)] public float cactusPop = 0.5f;
        [Tooltip("Seconds the pop lasts.")]
        [Min(0.05f)] public float cactusPopSeconds = 0.4f;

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
        [Tooltip("Seconds nearest the centre, inside the nucleus, for one point.")]
        [Min(0.1f)] public float secondsPerPoint = 1f;

        [Tooltip("How often the game looks at who is nearest. The nucleus can change colour this often, so keep it slow enough not to flash.")]
        [Min(0.35f)] public float lookSeconds = 0.5f;

        [Header("Feedback")]
        [Tooltip("How brightly the nucleus glows while nobody has it, in white (1: the plain cage).")]
        [Min(0f)] public float freeGlow = 6f;
        [Tooltip("How brightly it glows in its holder's colour.")]
        [Min(0f)] public float heldGlow = 12f;
        [Tooltip("Seconds the nucleus takes to turn to its new holder's colour.")]
        [Min(0.01f)] public float colourEaseSeconds = 0.25f;
        [Tooltip("The flare when the seat changes hands: how much brighter, and for how long.")]
        [Min(0f)] public float flareGain = 1.5f;
        [Min(0f)] public float flareSeconds = 0.6f;
        [Tooltip("The least seconds between two 'took the seat' toasts.")]
        [Min(0f)] public float takenToastSeconds = 10f;

        [Header("AI")]
        [Tooltip("Outside the nucleus, an AI aims where the nucleus will be when it can get there, at most this many seconds ahead. Long enough lets a slow ship cut across the loop and wait.")]
        [Min(0f)] public float aiLeadSeconds = 90f;
        [Tooltip("Inside, an AI flies to be on the centre in this many seconds. Shorter is sharper; too short and a heavy ship swings past.")]
        [Range(0.3f, 5f)] public float aiCatchUpSeconds = 1.3f;
        [Tooltip("The slowest an AI flies inside: under this a hull cannot turn.")]
        [Min(0f)] public float aiSlowest = 30f;
        [Tooltip("How gently an AI works its throttle: speed it is off by, units a second, from half to full.")]
        [Min(1f)] public float aiThrottleBand = 40f;
        [Tooltip("An AI misjudges the centre afresh this often, seconds.")]
        [Min(0.5f)] public float aiMisjudgeSeconds = 3f;
        [Tooltip("The launch screen's AI difficulty.")]
        public HotseatSkill easy = new() { seesLate = 1f, misjudges = 0.8f, looksAhead = 0.5f };
        public HotseatSkill medium = new() { seesLate = 0.5f, misjudges = 0.45f, looksAhead = 0.9f };
        public HotseatSkill hard = new() { seesLate = 0.2f, misjudges = 0.2f, looksAhead = 1.2f };
        public HotseatSkill legendary = new() { looksAhead = 1.5f };

        public HotseatSkill SkillFor(AIDifficulty level) => AIDifficultyRules.Resolve(level) switch
        {
            AIDifficulty.Easy => easy,
            AIDifficulty.Hard => hard,
            AIDifficulty.Legendary => legendary,
            _ => medium,
        };

        [Header("Testing")]
        [Tooltip("Editor and development builds only: the AI flies your ship too, and the left and right arrows move the camera from ship to ship.")]
        public bool watchAI;
    }
}
