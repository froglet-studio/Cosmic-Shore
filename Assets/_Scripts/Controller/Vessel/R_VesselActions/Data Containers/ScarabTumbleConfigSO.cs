using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Every dial of the Scarab's Tumble (<see cref="ScarabTumble"/>, SCARAB.md §3.12). The Vessel Studio's Scarab page
    /// is the source: the names, labels and defaults are its own, and <c>Tools/Build/studio_to_unity.py --vessel Scarab</c>
    /// writes them here (<c>--check</c> reports drift). <see cref="style"/> puts today's flight back in one click.
    /// </summary>
    [CreateAssetMenu(fileName = "ScarabTumbleConfig", menuName = "ScriptableObjects/Vessel Actions/Scarab Tumble Config")]
    public sealed class ScarabTumbleConfigSO : ScriptableObject
    {
        [Tooltip("Flight. Unity Today = RT is the engine and LT the drift, as shipped before 2026-12-31. Tumble Plain = the " +
                 "rolls alone. Tumble Full = the rolls with the landing chain, the wind launch and the half roll. It can be " +
                 "changed while playing.")]
        [SerializeField] ScarabFlightStyle style = ScarabFlightStyle.TumbleFull;

        [Header("Roll")]
        [Tooltip("One roll takes (s). Seconds for one 360 degree somersault, forward or backward. Shorter " +
                 "= a faster beat and more taps.")]
        [SerializeField, Range(0.3f, 0.9f)] float rollTime = 0.5f;
        [Tooltip("Push per forward roll (u/s). Speed one full forward roll adds along the nose. 60 u/s " +
                 "every 0.5 s is exactly the 120 u/s2 engine Unity ships, so holding RT reaches top speed " +
                 "in the same time.")]
        [SerializeField, Range(30f, 120f)] float push = 60f;
        [Tooltip("Glide drag (no trigger) (u/s2). How fast speed bleeds off when neither trigger is " +
                 "pressed. Unity ships 120; softer here, so letting go to time the next tap costs little.")]
        [SerializeField, Range(0f, 120f)] float glide = 35f;

        [Header("Chain")]
        [Tooltip("Links at most. How many clean landings can stack. 0 turns the chain off.")]
        [SerializeField, Range(0, 10)] int links = 5;
        [Tooltip("Top speed per link (x). Each link raises the top speed by this share of 216 u/s. Five " +
                 "links at 0.06 = 281 u/s.")]
        [SerializeField, Range(0f, 0.15f)] float linkGain = 0.06f;
        [Tooltip("Landing window: before (s). Tapping this long before the hull lands still counts as " +
                 "clean (the next roll waits for the landing). The wing cases crack open when the window " +
                 "opens.")]
        [SerializeField, Range(0.02f, 0.3f)] float early = 0.14f;
        [Tooltip("Landing window: after (s). Tapping this long after the landing still counts as clean.")]
        [SerializeField, Range(0f, 0.3f)] float late = 0.1f;
        [Tooltip("Window at a full chain (x). The landing window shrinks as the chain grows, down to this " +
                 "share of it at a full chain. The first link is easy; keeping five is the skill you keep " +
                 "getting better at.")]
        [SerializeField, Range(0.2f, 1f)] float tighten = 0.5f;
        [Tooltip("Chain survives a pause of (s). Coast longer than this with no roll and the chain is " +
                 "gone.")]
        [SerializeField, Range(0.2f, 2f)] float chainHold = 0.6f;
        [Tooltip("Held rolls per lost link. Just holding RT keeps rolling, but every this many held rolls " +
                 "costs one link. So a chain needs one clean tap now and then, not mashing.")]
        [SerializeField, Range(1, 12)] int heldRolls = 4;

        [Header("Back roll")]
        [Tooltip("Speed shed per back roll (u/s). What one full backward roll takes off your speed.")]
        [SerializeField, Range(30f, 200f)] float brake = 90f;
        [Tooltip("Share kept as wind (x). How much of the shed speed is stored. The next forward roll " +
                 "releases it along the NEW nose. 0 turns the launch off.")]
        [SerializeField, Range(0f, 1f)] float store = 0.8f;
        [Tooltip("Wind holds at most (u/s). The most speed the coil can hold.")]
        [SerializeField, Range(40f, 240f)] float windCap = 150f;
        [Tooltip("Wind fades over (s). After you let go of LT a full coil is empty again after this long. " +
                 "Launch before it is gone.")]
        [SerializeField, Range(0.3f, 4f)] float windFade = 1.4f;
        [Tooltip("Nose follow while rolling back (/s). How fast the hull catches up with your stick during " +
                 "a back roll. Unity ships 1.5 /s on a pad, a soft lag; the back roll is where you want to " +
                 "aim sharply.")]
        [SerializeField, Range(1.5f, 15f)] float backNose = 7f;
        [Tooltip("Backward top speed (u/s). Hold LT past a standstill and the hull keeps rolling backward " +
                 "up to this speed.")]
        [SerializeField, Range(0f, 216f)] float reverse = 108f;

        [Header("Turnaround")]
        [Tooltip("Half roll: press LT and RT together to turn round.")]
        [SerializeField] bool flip = true;
        [Tooltip("Speed kept in a half roll (x). Press LT and RT together: the hull turns round and keeps " +
                 "this share of its speed.")]
        [SerializeField, Range(0.2f, 1f)] float flipKeep = 0.7f;

        [Header("Ball")]
        [Tooltip("Power shot (x). Hitting a ball during a forward roll launches it this much harder and " +
                 "straighter along your nose. During a back roll it goes over your head, behind you.")]
        [SerializeField, Range(1f, 2.5f)] float ballPower = 1.3f;

        [Header("Lab constants")]
        [Tooltip("Lab: launch release time (s). A stored wind is let go over this long.")]
        [SerializeField, Min(0f)] float launchTime = 0.15f;
        [Tooltip("Lab: bleed over the top speed (u/s2). How fast speed above the live top speed fades back " +
                 "to it.")]
        [SerializeField, Min(0f)] float overDrag = 60f;
        [Tooltip("Lab: absolute top speed (u/s). A launch can never pass it.")]
        [SerializeField, Min(0f)] float hardMax = 290f;
        [Tooltip("Lab: half roll time (s).")]
        [SerializeField, Min(0f)] float flipTime = 0.55f;
        [Tooltip("Lab: LT and RT pressed within this long of each other (s) are one press.")]
        [SerializeField, Min(0f)] float flipPress = 0.12f;
        [Tooltip("Lab: a clean roll pushes this much harder (x).")]
        [SerializeField, Min(0f)] float linkKick = 1.25f;
        [Tooltip("Lab: after a committed juke (s) the next RT tap counts as a clean landing.")]
        [SerializeField, Min(0f)] float jukeClean = 0.3f;

        [Header("Unity only (the camera and the hull)")]
        [Tooltip("The fastest the pilot's own camera may turn while a half roll swings the hull round (degrees/s), and for " +
                 "cameraSettleSeconds after it. The chase camera is bolted to the hull, so without a cap half a turn in " +
                 "half a second is a whip. 0 = no cap.")]
        [SerializeField, Min(0f)] float cameraMaxFollowTurnRate = 300f;
        [Tooltip("Seconds the camera cap stays on after the half roll ends, while the camera catches up.")]
        [SerializeField, Min(0f)] float cameraSettleSeconds = 0.6f;
        [Tooltip("Degrees the wing cases crack open while the landing window is open: tap now.")]
        [SerializeField, Range(0f, 90f)] float wingCrackDegrees = 34f;
        [Tooltip("How much a full wind brightens the hull (a share of the body flare, 0 = not at all).")]
        [SerializeField, Range(0f, 1f)] float windGlow = 0.7f;
        [Tooltip("How much a full chain brightens the hull (a share of the body flare, 0 = not at all).")]
        [SerializeField, Range(0f, 1f)] float chainGlow = 0.3f;

        public ScarabFlightStyle Style => style;
        public float CameraMaxFollowTurnRate => cameraMaxFollowTurnRate;
        public float CameraSettleSeconds => cameraSettleSeconds;
        public float WingCrackDegrees => wingCrackDegrees;
        public float BallPower => ballPower;
        public float WindGlow => windGlow;
        public float ChainGlow => chainGlow;

        /// <summary>The numbers for the pure step. <paramref name="coastDrag"/> is the hull's own released-throttle drag,
        /// which Tumble Plain keeps.</summary>
        public ScarabTumbleTuning Tuning(float coastDrag) => new()
        {
            CoastDrag = coastDrag, Flip = flip,
            RollTime = rollTime, Push = push, Glide = glide, Links = links,
            LinkGain = linkGain, Early = early, Late = late, Tighten = tighten,
            ChainHold = chainHold, HeldRolls = heldRolls, Brake = brake, Store = store,
            WindCap = windCap, WindFade = windFade, BackNose = backNose, Reverse = reverse,
            FlipKeep = flipKeep, BallPower = ballPower, LaunchTime = launchTime, OverDrag = overDrag,
            HardMax = hardMax, FlipTime = flipTime, FlipPress = flipPress, LinkKick = linkKick,
            JukeClean = jukeClean,
        };
    }
}
