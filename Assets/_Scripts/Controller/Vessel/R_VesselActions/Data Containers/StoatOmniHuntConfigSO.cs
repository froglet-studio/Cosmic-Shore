using FMODUnity;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Every number of the Stoat's omni crystal hunt, the Lookout (<c>Docs/Stoat/OMNI_HUNT_PLAN.md</c>; as built:
    /// <c>R_VesselActions/STOAT_OMNI_HUNT.md</c>). What is hunted, the lunge's speed, the bite and the rings' material are
    /// the neck latch's (<see cref="StoatLatchConfigSO"/>); the prism's size rule is the hole's stone
    /// (<see cref="StoatSlingConfigSO"/>). This asset holds only what the hunt adds.
    /// </summary>
    [CreateAssetMenu(fileName = "StoatOmniHuntConfig", menuName = "ScriptableObjects/Vessel Actions/Stoat Omni Hunt Config")]
    public sealed class StoatOmniHuntConfigSO : ScriptableObject
    {
        [Header("The prism")]
        [Tooltip("On: the prism is the size of the hole's stone (StoatSlingConfig: 1.5 x a trail prism plus 0.5 per Mass petal, 1 to 8). Off: prismScale.")]
        [SerializeField] bool prismUsesStoneScale = true;
        [Tooltip("The prism's size as a multiple of a trail prism, when the stone's rule is off or the hull has no sling.")]
        [SerializeField, Range(0.5f, 10f)] float prismScale = 2f;

        [Header("The view")]
        [Tooltip("Seconds the pulled-back view stays up at most.")]
        [SerializeField, Range(1f, 15f)] float viewSeconds = 5f;
        [Tooltip("Seconds the camera takes to pull back.")]
        [SerializeField, Range(0.05f, 2f)] float zoomOutSeconds = 0.35f;
        [Tooltip("Seconds the camera takes to return to the chase view.")]
        [SerializeField, Range(0.05f, 2f)] float zoomInSeconds = 0.3f;
        [Tooltip("How far from the Stoat the pulled-back camera sits, in world units.")]
        [SerializeField, Range(100f, 3000f)] float viewDistance = 1000f;
        [Tooltip("How far above the Stoat's tail the pulled-back camera is raised, in degrees.")]
        [SerializeField, Range(0f, 89f)] float viewPitchDegrees = 35f;
        [Tooltip("On: the camera keeps the direction it faced at the pickup, so the autopilot's turns do not swing the screen under the reticle. Off: it turns with the Stoat.")]
        [SerializeField] bool holdHeading = true;
        [Tooltip("On: a second omni crystal taken during the view starts its seconds again.")]
        [SerializeField] bool restartOnSecondCrystal = true;

        [Header("The reticle")]
        [Tooltip("On: the left stick moves the reticle. Off (Yash, 2026-12-10): the right stick does.")]
        [SerializeField] bool leftStickAims;
        [Tooltip("How fast a full push of the stick moves the reticle, in screen heights a second.")]
        [SerializeField, Range(0.2f, 4f)] float reticleSpeed = 0.6f;
        [Tooltip("The stick's dead zone: a tilt inside it does not move the reticle, so a resting thumb or a drifting stick leaves it still. The hole reticle's rule.")]
        [SerializeField, Range(0f, 0.6f)] float aimDeadZone = 0.2f;
        [Tooltip("The stick's response curve: the tilt past the dead zone is raised to this, so a small tilt moves the reticle slowly and only a full push reaches the top speed. 1 is a straight line.")]
        [SerializeField, Range(1f, 3f)] float aimCurve = 2f;
        [Tooltip("How long the reticle takes to pick up and lose speed, in seconds. 0 follows the stick at once.")]
        [SerializeField, Range(0f, 0.4f)] float reticleSmoothSeconds = 0.08f;

        [Header("Aim help (stick and keys only; a mouse or a touch points by itself)")]
        [Tooltip("On: near an allowed prey the reticle slows, and with the stick at rest or pushed toward the prey it eases onto it and follows it. Pushing across or away lets go.")]
        [SerializeField] bool aimAssist = true;
        [Tooltip("How near a prey the reticle must be for the help to act, in screen heights.")]
        [SerializeField, Range(0f, 0.3f)] float assistRadius = 0.09f;
        [Tooltip("The share of its speed the reticle keeps when it is on a prey (it rises to the whole speed at the help's edge).")]
        [SerializeField, Range(0.1f, 1f)] float assistSlow = 0.45f;
        [Tooltip("How long the reticle takes to settle onto the prey, in seconds.")]
        [SerializeField, Range(0f, 1f)] float assistEaseSeconds = 0.18f;
        [Tooltip("How near the reticle's ray a prey must be to be picked, in degrees.")]
        [SerializeField, Range(0.5f, 20f)] float reticleConeDegrees = 4f;
        [Tooltip("How far from the screen's edge the reticle stops, in screen heights.")]
        [SerializeField, Range(0f, 0.2f)] float reticleMargin = 0.03f;
        [Tooltip("The reticle ring's radius, in screen heights.")]
        [SerializeField, Range(0.01f, 0.15f)] float reticleScreenRadius = 0.04f;
        [Tooltip("The reticle ring's tube, as a share of its radius.")]
        [SerializeField, Range(0.01f, 0.3f)] float reticleTube = 0.07f;
        [Tooltip("The reticle's opacity.")]
        [SerializeField, Range(0f, 1f)] float reticleAlpha = 1f;

        [Header("The rings on prey")]
        [Tooltip("The smallest a ring on an allowed prey may look, as a radius in screen heights.")]
        [SerializeField, Range(0.005f, 0.1f)] float markMinScreenRadius = 0.018f;
        [Tooltip("The opacity of the faint ring every allowed prey wears.")]
        [SerializeField, Range(0f, 1f)] float markAlpha = 0.45f;
        [Tooltip("How much larger the picked prey's ring is than a faint one.")]
        [SerializeField, Range(1f, 3f)] float pickScale = 1.35f;
        [Tooltip("Degrees a second the picked prey's ring turns.")]
        [SerializeField] float pickSpinDegrees = 120f;

        [Header("The bite")]
        [Tooltip("The far bound of the hunt, measured from the Stoat, in world units.")]
        [SerializeField, Range(100f, 5000f)] float huntMaxRange = 1500f;
        [Tooltip("The longest a hunt's lunge may fly before it gives up, in seconds.")]
        [SerializeField, Range(0.2f, 5f)] float huntJumpMaxSeconds = 1.5f;
        [Tooltip("Seconds a lunge is given past its straight-line flight time (the prey moves).")]
        [SerializeField, Range(0f, 2f)] float huntJumpSlackSeconds = 0.4f;
        [Tooltip("On: the hunt's bite is allowed while the latch cools. The latch cools from it either way.")]
        [SerializeField] bool ignoreLatchCooldown = true;

        [Header("An AI Stoat")]
        [Tooltip("On: an AI Stoat that takes an omni crystal gets one bite on the best allowed prey ahead of it (it has no screen).")]
        [SerializeField] bool aiBites = true;
        [Tooltip("How far off its nose an AI Stoat's one bite may reach, in degrees.")]
        [SerializeField, Range(5f, 180f)] float aiConeDegrees = 60f;

        [Header("Audio (exposed fields, shipped empty)")]
        [SerializeField] EventReference openEvent;
        [SerializeField] EventReference pickEvent;
        [SerializeField] EventReference closeEvent;

        public bool PrismUsesStoneScale => prismUsesStoneScale;
        public float PrismScale => prismScale;
        public float ViewSeconds => Mathf.Max(0.1f, viewSeconds);
        public float ZoomOutSeconds => Mathf.Max(0.01f, zoomOutSeconds);
        public float ZoomInSeconds => Mathf.Max(0.01f, zoomInSeconds);
        public float ViewDistance => Mathf.Max(1f, viewDistance);
        public float ViewPitchDegrees => viewPitchDegrees;
        public bool HoldHeading => holdHeading;
        public bool RestartOnSecondCrystal => restartOnSecondCrystal;
        public bool LeftStickAims => leftStickAims;
        public float ReticleSpeed => Mathf.Max(0f, reticleSpeed);
        public float AimDeadZone => Mathf.Clamp(aimDeadZone, 0f, 0.6f);
        public float AimCurve => Mathf.Clamp(aimCurve, 1f, 3f);
        public float ReticleSmoothSeconds => Mathf.Max(0f, reticleSmoothSeconds);
        public bool AimAssist => aimAssist;
        public float AssistRadius => Mathf.Max(0f, assistRadius);
        public float AssistSlow => Mathf.Clamp(assistSlow, 0.1f, 1f);
        public float AssistEaseSeconds => Mathf.Max(0f, assistEaseSeconds);
        public float CosReticleCone => Mathf.Cos(reticleConeDegrees * Mathf.Deg2Rad);
        public float ReticleMargin => reticleMargin;
        public float ReticleScreenRadius => reticleScreenRadius;
        public float ReticleTube => Mathf.Clamp(reticleTube, 0.01f, 0.3f);
        public float ReticleAlpha => Mathf.Clamp01(reticleAlpha);
        public float MarkMinScreenRadius => markMinScreenRadius;
        public float MarkAlpha => Mathf.Clamp01(markAlpha);
        public float PickScale => Mathf.Max(1f, pickScale);
        public float PickSpinDegrees => pickSpinDegrees;
        public float HuntMaxRange => Mathf.Max(1f, huntMaxRange);
        public float HuntJumpMaxSeconds => Mathf.Max(0.05f, huntJumpMaxSeconds);
        public float HuntJumpSlackSeconds => Mathf.Max(0f, huntJumpSlackSeconds);
        public bool IgnoreLatchCooldown => ignoreLatchCooldown;
        public bool AiBites => aiBites;
        public float CosAiCone => Mathf.Cos(Mathf.Clamp(aiConeDegrees, 1f, 180f) * Mathf.Deg2Rad);
        public EventReference OpenEvent => openEvent;
        public EventReference PickEvent => pickEvent;
        public EventReference CloseEvent => closeEvent;
    }
}
