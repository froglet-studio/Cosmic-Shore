using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// How the two triggers pose the sword. Values are pinned for serialization.
    /// </summary>
    public enum SwordPoseMapping
    {
        /// <summary>The Rhino's original swordsman: the blade is held raised, the DIFFERENCE sweeps it
        /// sideways through yaw and roll, the SUM chops it down (both triggers = a centred full chop).</summary>
        Chop = 0,
        /// <summary>The Swordfish (Garrett, 2026-11-08): the sword is the BILL. At rest it points straight
        /// ahead off the nose; one trigger swings it out to that side; both triggers raise it straight up.
        /// It pivots at its root on the nose, never about the hull's centre.</summary>
        Bill = 1,
    }

    /// <summary>
    /// Shared tuning for the sword swipe (the Swordfish's since the 2026-11-07 split). One asset serves both
    /// trigger directions and the analog drive, so left/right can never drift apart. How the triggers pose the
    /// blade is <see cref="PoseMapping"/>: <see cref="SwordPoseMapping.Chop"/> sweeps a raised blade on the
    /// DIFFERENCE and chops it down on the SUM; <see cref="SwordPoseMapping.Bill"/> (the Swordfish) swings the
    /// bill out to a side on the difference and stands it up on the shared pull. The rest pose is authored on
    /// the skimmer transform in the vessel's prefab.
    /// </summary>
    [CreateAssetMenu(fileName = "SwordfishShieldSwipeConfig", menuName = "ScriptableObjects/Vessel Actions/SwordfishShieldSwipeConfigSO")]
    public class SwordfishShieldSwipeConfigSO : ScriptableObject
    {
        [Header("Swipe (difference axis: right trigger - left trigger, -1..1)")]
        [Tooltip("Yaw at a full single-trigger pull. Positive = rightward for the right trigger.")]
        [SerializeField] float swipeYawDegrees = 90f;
        [Tooltip("Roll at a full single-trigger pull. Counterclockwise from the pilot's seat for the right trigger.")]
        [SerializeField] float swipeRollDegrees = 90f;

        [Header("Chop (sum axis: right trigger + left trigger, 0..2)")]
        [Tooltip("Downward pitch when BOTH triggers are fully pulled. A single full pull reaches half of this.")]
        [SerializeField] float chopPitchDegrees = 65f;

        [Header("Pose Mapping")]
        [Tooltip("Chop: the raised blade sweeps on the difference and chops on the sum (the Rhino's). Bill: the " +
                 "sword rests pointing straight ahead as the swordfish's bill, a single trigger swings it out to " +
                 "that side and both raise it straight up (the Swordfish's). The rest pose is the skimmer's " +
                 "authored transform either way.")]
        [SerializeField] SwordPoseMapping poseMapping = SwordPoseMapping.Chop;
        [Tooltip("Bill only. Yaw at a full single-trigger pull, degrees: 90 lays the sword straight out to the side.")]
        [SerializeField] float billSideYawDegrees = 90f;
        [Tooltip("Bill only. Roll at a full single-trigger pull, degrees: turns the flat of the bill as it swings " +
                 "out. 0 keeps it level.")]
        [SerializeField] float billSideRollDegrees = 0f;
        [Tooltip("Bill only. Pitch UP when both triggers are fully pulled, degrees: 90 stands the sword straight " +
                 "up. The raise is the SHARED part of the two pulls (the lesser trigger), so a single trigger " +
                 "never lifts it.")]
        [SerializeField] float billRaiseDegrees = 90f;

        [Header("Bill Camera (Swordfish)")]
        [Tooltip("Bill only. How much of the sword's offset from its rest the local pilot's camera pans by: 1 " +
                 "centres the sword in the frame (out to the side: an x pan; straight up: a y pan; at rest: " +
                 "none). 0 never pans.")]
        [SerializeField, Range(0f, 1f)] float billCameraCentring = 1f;
        [Tooltip("Bill only. Seconds the camera pan takes to catch up with the sword (an exponential ease's time " +
                 "constant: 63% of the way after this long, 95% after three times it). Long on purpose: a quick " +
                 "swing barely moves the camera, and only a held sword is centred, eventually (Garrett, 2026-12-01).")]
        [SerializeField, Min(0f)] float billCameraPanSeconds = 1.5f;

        [Header("Analog Tracking")]
        [Tooltip("Time constant for the pose tracking the physical triggers - the finger is the animation. Keep tiny; it only filters sensor jitter.")]
        [SerializeField] float analogSmoothingSeconds = 0.04f;

        [Header("Event Swing (binary inputs only: remote replay, touch)")]
        [Tooltip("Swing-out time for event-driven presses, whose targets snap instead of being pulled.")]
        [SerializeField] float swipeOutSeconds = 0.18f;
        [Tooltip("Return time after an event-driven release.")]
        [SerializeField] float returnSeconds = 0.3f;

        [Header("Swipe Recovery (the LATERAL swipe only — never the chop, never damage)")]
        [Tooltip("Seconds a swipe direction must recover after being released before it can sweep " +
                 "again, so the sword has a swing rhythm instead of flapping. Each direction keeps " +
                 "its own timer. ZERO while the blade is ENERGIZED (frenzy). This gates the POSE, " +
                 "not the blade: the sword still cuts everything it touches the whole time, and the " +
                 "chop/energize stance is never blocked — see RHINO_ENERGY_SWORD.md.")]
        [SerializeField] float swipeCooldownSeconds = 0.35f;
        [Tooltip("Difference magnitude a single trigger must reach for that direction to count as " +
                 "having SWUNG (and so to owe a recovery when it releases). Below this the sword is " +
                 "just drifting off centre and costs nothing.")]
        [SerializeField, Range(0f, 1f)] float swipeEngageThreshold = 0.4f;

        /// <summary>TIME -> the swing's RATE (the Swordfish's QUICKDRAW, 2026-11-12): divides the swipe recovery,
        /// x1 at rest, x2.5 at level 10 (0.35 -> 0.14 s), floored at x0.5. The same numbers as the energize's rate
        /// on ShieldSkimmerScaleConfig, on the asset that owns this parameter.</summary>
        [Tooltip("TIME (Quickdraw): divides the swipe recovery. x1 at rest, x2.5 at level 10, floored x0.5.")]
        [SerializeField] ElementalFloat timeSwipeRateMultiplier =
            ElementalFloat.Multiplier(1f, 2.5f, Element.Time, 0.5f);

        [Tooltip("Element whose level-5 upgrade, FLURRY, takes the swipe recovery away for good: the sword swings " +
                 "as freely as an energized blade, lit or not (the Swordfish: Time). Gated on the replicated " +
                 "unlock bit (IsUpgradeActive). None = no Flurry.")]
        [SerializeField] Element flurryUpgradeElement = Element.Time;

        [Header("Energize Stance — gesture thresholds (RHINO_ENERGY_SWORD.md)")]
        [Tooltip("Sum (left + right trigger, 0..2, from the replicated InputStatus mirrors so every " +
                 "peer computes the same verdict) above which the blade is in the lower/chop stance — " +
                 "the ENERGIZE gesture (the supershield key). ~1.5 requires both triggers meaningfully " +
                 "pulled; binary devices (DualMouse) write 0/1 mirrors and reach 2 with both held.")]
        [SerializeField, Range(0f, 2f)] float stanceSumThreshold = 1.5f;
        [Tooltip("Difference magnitude below which the stance counts as centered (both triggers even). " +
                 "Keeps a lopsided pull from reading as the energize stance.")]
        [SerializeField, Range(0f, 1f)] float stanceCenterEpsilon = 0.4f;

        [Header("Combos (RHINO_SWORD_COMBOS.md)")]
        [Tooltip("Flourishes called by rapid strings of trigger taps (RR, RL, RLR, ...), with an upgraded " +
                 "set for an ENERGIZED blade. Empty = no combos; the analog swordsmanship is unaffected " +
                 "either way. Authored by Tools/Build/author_swordfish_sword_combos.py.")]
        [SerializeField] SwordfishSwordComboLibrarySO comboLibrary;

        [Header("Audio")]
        [Tooltip("FMOD event played on the blade when a lateral SWIPE starts: a trigger crosses the engage " +
                 "threshold in a direction that is not recovering. Not played under a combo flourish (each combo " +
                 "carries its own sound in the combo library). Leave empty for silence.")]
        [SerializeField] FMODUnity.EventReference swipeEvent;

        public FMODUnity.EventReference SwipeEvent => swipeEvent;
        public SwordfishSwordComboLibrarySO ComboLibrary => comboLibrary;
        public SwordPoseMapping PoseMapping => poseMapping;
        public float BillSideYawDegrees => billSideYawDegrees;
        public float BillSideRollDegrees => billSideRollDegrees;
        public float BillRaiseDegrees => billRaiseDegrees;
        public float BillCameraCentring => Mathf.Clamp01(billCameraCentring);
        public float BillCameraPanSeconds => Mathf.Max(0f, billCameraPanSeconds);
        public float SwipeYawDegrees => swipeYawDegrees;
        public float SwipeRollDegrees => swipeRollDegrees;
        public float ChopPitchDegrees => chopPitchDegrees;
        public float AnalogSmoothingSeconds => analogSmoothingSeconds;
        public float SwipeOutSeconds => swipeOutSeconds;
        public float ReturnSeconds => returnSeconds;
        public float StanceSumThreshold => stanceSumThreshold;
        public float StanceCenterEpsilon => stanceCenterEpsilon;
        public float SwipeCooldownSeconds => Mathf.Max(0f, swipeCooldownSeconds);

        /// <summary>The swipe recovery at the owner's Time level (Quickdraw): live for the pilot, published for
        /// every remote copy, because each machine holds the blade centred for this long.</summary>
        public float SwipeCooldownSecondsFor(IVesselStatus status) =>
            SwipeCooldownSeconds / Mathf.Max(0.05f, timeSwipeRateMultiplier.EvaluateAsOwner(status));

        /// <summary>TIME level-5, Flurry: no swipe recovery at all. Through the replicated unlock bit.</summary>
        public bool FlurryActive(IVesselStatus status)
        {
            if (flurryUpgradeElement == Element.None) return false;
            var abilities = status?.ElementalAbilityHandler;
            return abilities && abilities.IsUpgradeActive(flurryUpgradeElement);
        }
        public float SwipeEngageThreshold => Mathf.Clamp01(swipeEngageThreshold);
    }
}
