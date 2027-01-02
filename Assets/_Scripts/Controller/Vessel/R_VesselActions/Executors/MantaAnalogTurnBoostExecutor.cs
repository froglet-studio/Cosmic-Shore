using CosmicShore.Core;
using Reflex.Attributes;
using UnityEngine;
using UnityEngine.Serialization;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Per-frame executor for Manta analog trigger controls.
    /// Reads LeftTriggerAnalog and RightTriggerAnalog each frame and computes:
    ///   - Proportional yaw from the net trigger difference (RT - LT)
    ///   - Proportional boost from the trigger overlap min(LT, RT)
    ///
    /// Example: LT=1.0, RT=0.5 → turn left at 0.5 intensity, boost at 0.5 intensity.
    /// Both triggers fully pulled → full boost, no turn (current behavior preserved).
    ///
    /// Active on every device that writes the trigger mirrors (pad, keyboard, both mouse schemes). On touch, the event-driven
    /// Yawstery + Boost actions handle control via _gamepadActionOverrides.
    ///
    /// <para><b>An autopilot has no triggers, so it needs a DRIVE.</b> AIPilot writes the stick
    /// and the throttle and nothing else; before this an AI Manta could never Soar, which in a
    /// race cut around the Manta's full-boost radius (Redline) made every bot a 180 u/s
    /// obstacle. The drive mirrors the human trade rather than inventing a policy: a pilot
    /// holds both triggers flat when the line is straight and eases off to turn, so the
    /// autopilot's boost is "how straight is the stick" - full inside
    /// <see cref="aiBoostStickBand"/>, fading to nothing at its edge. Gated on the pilot being
    /// an AUTOPILOT (<c>AIPilot.AutoPilotEnabled</c>), not on the player being an AI, so the
    /// lava-lamp Manta and an AI-piloted companion fly the same kit a human does.</para>
    ///
    /// <para><b>Past <see cref="aiYawsteryStickBand"/> the drive also PIVOTS.</b> A yaw stick hauled
    /// further than that band is a bot asking for more turn than the stick has, which is the
    /// moment a human releases one trigger: the trigger on the turn's side is raised above the
    /// boost hold by the excess deflection, so a full yaw deflection is one trigger flat and the
    /// other released - the 82 u Yawstery pivot (REDLINE.md §1). The boost hold (the overlap) is
    /// exactly the band-only drive's at every stick, and below the Yawstery band the two triggers
    /// stay equal, so straights and ordinary corners fly as they did before the pivot existed.
    /// The pure shape is <see cref="AutopilotTriggers"/>.</para>
    /// </summary>
    public sealed class MantaAnalogTurnBoostExecutor : ShipActionExecutorBase
    {
        [Header("Yaw Response")]
        [Tooltip("Max yaw speed (deg/sec) at full net trigger pull.")]
        [SerializeField] private float maxYawDegPerSec = 60f;
        [Tooltip("The Yawstery asset whose Time turn-rate dial (turnRateMultiplier, x1 at rest to x1.5 at Time 10) " +
                 "this trigger turn follows. The number lives on that asset alone; until 2026-12-27 only the touch " +
                 "turn read it, so on a pad, a keyboard or a mouse Time did not speed the flat turn. " +
                 "Empty = a fixed rate.")]
        [SerializeField] private YawsteryActionSO yawsteryTuning;

        [Header("Boost")]
        [Tooltip("If > 0, overrides VesselStatus.BoostMultiplier as the base value.")]
        [SerializeField] private float boostMultiplierOverride;

        [Header("Unlock")]
        [Tooltip("Soar (the trigger-overlap boost) is the Manta's TIME level-5 upgrade (2026-11 overhaul): below it the " +
                 "triggers still turn the Manta (Yawstery) but never boost. None = always boosts.")]
        [SerializeField] private CosmicShore.Data.Element soarUnlockedBy = CosmicShore.Data.Element.Time;

        [Header("AI")]
        [Tooltip("An autopilot has no triggers: it holds both flat (full Soar) while its stick " +
                 "deflection is under this band, and eases the boost off linearly as the stick " +
                 "goes over it - the same boost-for-turn trade a human makes on the triggers. " +
                 "0 disables the drive (an autopilot then never Soars).")]
        [SerializeField, Range(0f, 1f)] private float aiBoostStickBand = 0.35f;
        [Tooltip("Past this YAW stick deflection an autopilot also Yawstery-pivots: the trigger on " +
                 "the turn's side rises above the boost hold by the excess deflection, reaching " +
                 "one trigger flat and the other released at a full yaw stick. The boost (the " +
                 "trigger overlap) is unchanged, and below this band both triggers stay equal. " +
                 "Keep it above Ai Boost Stick Band so a bot never pivots while it is still " +
                 "Soaring flat out. 1 disables the pivot.")]
        [FormerlySerializedAs("aiYastriStickBand")]
        [SerializeField, Range(0f, 1f)] private float aiYawsteryStickBand = 0.75f;

        [Header("Refs")]
        [SerializeField] private VesselTransformer vesselTransformer;

        [Inject] private AudioSystem audioSystem;

        private const float TriggerDeadzone = 0.05f;

        private IVesselStatus _status;
        private float _baseBoostMultiplier;
        // The mode's own Soar tuning (MantaSoarAITuningSO, e.g. learned from Regatta flights), looked up once the
        // autopilot first drives; null = this executor's own bands.
        private MantaSoarAITuningSO _aiTuning;
        private bool _aiTuningResolved;
        private bool _wasBoosting;

        public override void Initialize(IVesselStatus shipStatus)
        {
            _status = shipStatus;
            _aiTuning = null;
            _aiTuningResolved = false;
            _baseBoostMultiplier = boostMultiplierOverride > 0f
                ? boostMultiplierOverride
                : shipStatus.BoostMultiplier;

            if (vesselTransformer == null)
                vesselTransformer = shipStatus.VesselTransformer;
        }

        private void Update()
        {
            if (_status == null || vesselTransformer == null) return;
            if (_status.InputStatus == null) return;

            float lt, rt;
            if (IsAutopilotDriven)
            {
                // The drive: both triggers at the autopilot's boost intent, which is a
                // function of how straight it is flying, plus a Yawstery net trigger on the turn's
                // side once the yaw stick is past aiYawsteryStickBand (a hairpin pivot).
                var input = _status.InputStatus;
                ResolveAITuning();
                AutopilotTriggers(input.XSum, Mathf.Max(Mathf.Abs(input.XSum), Mathf.Abs(input.YSum)),
                    _aiTuning ? _aiTuning.BoostStickBand : aiBoostStickBand,
                    _aiTuning ? _aiTuning.YawsteryStickBand : aiYawsteryStickBand, out lt, out rt);
            }
            else
            {
                // Keyboard rides the same path: KeyboardInputStrategy writes the trigger analogs
                // from the two Shifts (digital 0/1), and keyboard resolves through the gamepad
                // override map — without this the desktop Manta had no turn or boost at all.
                // The two mouse schemes are the same case (2026-12-27): DualMouse and MouseKeyboard
                // also resolve their trigger presses against the gamepad overrides
                // (R_VesselActionHandler.OverridesFor) and write the trigger mirrors from the mouse
                // buttons, so naming only the pad and the keyboard here left a mouse-flown Manta with
                // no Yawstery and no Soar. Touch alone keeps the event-driven actions.
                if (_status.InputStatus.ActiveInputDevice == InputDeviceType.Touch) return;

                lt = _status.InputStatus.LeftTriggerAnalog;
                rt = _status.InputStatus.RightTriggerAnalog;
            }
            if (_status.IsStationary) return;

            if (lt < TriggerDeadzone) lt = 0f;
            if (rt < TriggerDeadzone) rt = 0f;

            // Net turn: positive = right, negative = left
            float rawTurn = rt - lt;

            // Boost intensity: overlap of both triggers - once Soar is unlocked (Time 5).
            float boostIntensity = SoarUnlocked ? Mathf.Min(lt, rt) : 0f;

            // Apply yaw
            if (Mathf.Abs(rawTurn) > 0.001f && !_status.IsTranslationRestricted)
            {
                // Time's turn dial, read at use time off the Yawstery asset (one authored number for
                // the touch turn and this one).
                float timeMultiplier = yawsteryTuning ? yawsteryTuning.TurnRateMultiplier(_status) : 1f;
                float yawDeg = TriggerYawDegrees(rawTurn, maxYawDegPerSec, timeMultiplier, Time.deltaTime);
                vesselTransformer.ApplyRotation(yawDeg, _status.Transform.up);
            }

            // Yawstery: the held single-trigger turn shapes the trail — the outer-lane flare. Driven every frame (0 clears it), so a
            // released trigger immediately hands the trail back its straight-line shape.
            var prismController = _status.VesselPrismController;
            if (prismController)
                prismController.SetTurnTrail(Mathf.Abs(rawTurn), rawTurn >= 0f ? 1 : -1);

            // Apply analog boost
            if (boostIntensity > 0.01f)
            {
                // Held for the overlap, not a one-shot: Boost Activate loops (see HeldVesselSfx).
                if (!_wasBoosting)
                    HeldVesselSfx.Begin(audioSystem, GameplaySFXCategory.BoostActivate, this, _status);

                _status.IsBoosting = true;
                _status.IsStationary = false;
                _status.BoostMultiplier = 1f + (_baseBoostMultiplier - 1f) * boostIntensity;
                _wasBoosting = true;
            }
            else if (_wasBoosting)
            {
                HeldVesselSfx.End(audioSystem, GameplaySFXCategory.BoostActivate, this);
                _status.IsBoosting = false;
                _status.BoostMultiplier = _baseBoostMultiplier;
                _wasBoosting = false;
            }
        }

        /// <summary>Soar's upgrade is live (or this executor gates on nothing).</summary>
        private bool SoarUnlocked =>
            soarUnlockedBy == CosmicShore.Data.Element.None
            || _status.ElementalAbilityHandler?.IsUpgradeActive(soarUnlockedBy) == true;

        /// <summary>The vessel is flown by its AIPilot right now - a backfill bot, a released
        /// companion, or the menu's lava-lamp autopilot.</summary>
        private void ResolveAITuning()
        {
            if (_aiTuningResolved) return;
            if (!_status.AIPilot.TryGetGameMode(out var mode)) return;   // game data not wired yet: ask again next frame
            _aiTuning = MantaSoarAITuningSO.LoadForMode(mode);
            _aiTuningResolved = true;
        }

        private bool IsAutopilotDriven =>
            _status.AIPilot != null && _status.AIPilot.AutoPilotEnabled;

        /// <summary>
        /// Degrees the trigger turn yaws the hull this frame: the net trigger (<c>rt - lt</c>, -1..1) times the
        /// authored rate times Time's turn dial. A multiplier of 1 (rest, or no Yawstery asset wired) is the rate as
        /// it shipped, and the dial never reverses or stops the turn (it is floored on the asset; negative is clamped).
        /// </summary>
        public static float TriggerYawDegrees(float netTrigger, float maxYawDegPerSec, float timeMultiplier, float deltaTime) =>
            netTrigger * maxYawDegPerSec * Mathf.Max(0f, timeMultiplier) * deltaTime;

        /// <summary>
        /// How hard an autopilot holds the triggers: 1 with the stick inside
        /// <paramref name="boostBand"/>, 0 at a full deflection, linear between (0 band = never).
        /// Reads the stick AIPilot last wrote (its steering loop and this Update are not ordered
        /// against each other, so the read can be a frame stale - harmless against a 1.5/s speed
        /// lerp), so a bot lining up on a gate boosts and one hauling round a hairpin does not -
        /// which is the corner trade the Manta's course is cut around.
        /// </summary>
        public static float AutopilotBoostIntent(float stickDeflection, float boostBand)
        {
            if (boostBand <= 0f) return 0f;
            float stick = Mathf.Abs(stickDeflection);
            if (stick <= boostBand) return 1f;
            return Mathf.Clamp01(1f - (stick - boostBand) / Mathf.Max(1e-4f, 1f - boostBand));
        }

        /// <summary>
        /// The autopilot's two triggers. Both start at <see cref="AutopilotBoostIntent"/> of the
        /// larger stick axis; past <paramref name="yawsteryBand"/> of YAW deflection the trigger on
        /// the turn's side (RT for a positive, rightward <paramref name="yawStick"/>) is raised by
        /// the excess, rescaled to 0..1 over the band's remainder and capped at 1. The overlap
        /// <c>min(lt, rt)</c> - the boost - is therefore always the boost intent, and the net
        /// <c>rt - lt</c> is zero inside the band, so the pivot only ever ADDS yaw where a bot is
        /// already asking for more turn than the stick gives. Positive <c>rt - lt</c> and positive
        /// XSum both rotate about the vessel's up axis in the same sense (Update and
        /// <c>VesselTransformer.Yaw</c>), so the pivot always agrees with the stick.
        /// </summary>
        public static void AutopilotTriggers(float yawStick, float stickDeflection, float boostBand,
            float yawsteryBand, out float lt, out float rt)
        {
            float hold = AutopilotBoostIntent(stickDeflection, boostBand);
            lt = rt = hold;

            float yaw = Mathf.Abs(yawStick);
            if (yaw <= yawsteryBand) return;
            float excess = Mathf.Clamp01((yaw - yawsteryBand) / Mathf.Max(1e-4f, 1f - yawsteryBand));
            float outer = Mathf.Min(1f, hold + excess);
            if (yawStick > 0f) rt = outer;
            else lt = outer;
        }

        private void OnDisable()
        {
            HeldVesselSfx.End(audioSystem, GameplaySFXCategory.BoostActivate, this);
            if (_wasBoosting && _status != null)
            {
                _status.IsBoosting = false;
                _status.BoostMultiplier = _baseBoostMultiplier;
                _wasBoosting = false;
            }

            if (_status != null)
            {
                var prismController = _status.VesselPrismController;
                if (prismController) prismController.SetTurnTrail(0f, 0);
            }
        }
    }
}
