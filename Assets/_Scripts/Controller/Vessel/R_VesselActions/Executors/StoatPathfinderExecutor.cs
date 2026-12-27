using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using FMODUnity;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Stoat's flight CLOCK - its Time ability, passive (<c>R_VesselActions/STOAT_DIPOLE.md</c> §1b). It keeps its old
    /// name so the prefab's script reference holds; it draws nothing.
    ///
    /// <para><b>The warp.</b> While the swing's hole is up (<see cref="StoatSlingExecutor.WarpsFlight"/>) the hull's own flight
    /// clock (<see cref="VesselTransformer.FlightTimeScale"/>) rises toward <see cref="StoatSlingConfigSO.CatchWarpTarget"/> of
    /// <see cref="StoatDipoleConfigSO.Boost"/> (Time is rate) - EARNED: before the swing starts only
    /// <see cref="StoatSlingConfigSO.PressWarpShare"/> of it, the whole of it (and <see cref="StoatSlingConfigSO.OrbitSpeedBonus"/>
    /// more, and <see cref="StoatSlingExecutor.PairSpeedBonus"/> between two holes) while the swing turns the hull, and after the fling its momentum (<see cref="StoatSlingExecutor.MomentumWarp"/>). The
    /// largest wins; they never add. This is the swing's speed-up: the one slingshot.</para>
    ///
    /// <para><b>Steering at speed</b> (Yash, 2026-12-03: "the faster the vessels move, the more controlled its orientation
    /// should be on the thumbsticks"). The clock runs the stick's turn faster too, so the same thumb over-rotates the nose at
    /// a slingshot's speed. With the clock it writes <see cref="VesselTransformer.ExternalTurnRateMultiplier"/> =
    /// <see cref="StoatSlingMath.SteerScale"/> (<see cref="StoatSlingConfigSO.SteerSteadiness"/> 1: the stick turns you as many
    /// degrees a second at any warp as at cruise). It eases with the clock, and it is handed back at 1 with it. The swing's
    /// own turn (<c>ApplyRotation</c>) does not read it. A PERSON's thumb only, like the input strategy's other
    /// human-only feel (no nose lag): an AI's stick is exact and its corners are flown on the warped turn.</para>
    ///
    /// <para><b>Nothing is drawn, for any pilot</b> (Yash, 2026-11-22: "I dont need to see the drawing line either"). The swing's
    /// reach ring, its dotted exit line and its fling ring were deleted with the class that drew them; Time 5's Foresight
    /// and every older path and ring went on 2026-11-21.</para>
    ///
    /// <para><b>One writer.</b> This is the only writer of <see cref="VesselTransformer.FlightTimeScale"/> on the Stoat; it
    /// hands it back at 1 whenever it stops (disable, no authority). The warp runs on the machine that flies the hull.</para>
    /// </summary>
    public sealed class StoatPathfinderExecutor : ShipActionExecutorBase
    {
        [Header("Config")]
        [Tooltip("The warp's boost lives in the Stoat's dipole config. A passive ability's config is wired on its executor.")]
        [SerializeField] StoatDipoleConfigSO config;

        IVesselStatus _status;
        StoatSlingExecutor _sling;
        float _boost = 1f;
        bool _warped;
        bool _wasWarped;
        float _overclockUntil = float.NegativeInfinity;

        /// <summary>The boost multiplier on the hull's flight clock this frame (1 = none).</summary>
        public float BoostMultiplier => _boost;
        /// <summary>True while the warp is on (a swing hole up, its momentum, or the omni crystal's Overclock).</summary>
        public bool IsWarped => _warped;
        /// <summary>The swing's own clock target this frame, without the momentum a throw left (1 with no hole up, 0 while an
        /// Overclock holds the clock): what a
        /// chained throw (Time 5, <see cref="StoatSlingMath.ChainOwnClock"/>) reads its own speed from.</summary>
        public float SwingClock => _swingClock;
        float _swingClock = 1f;
        /// <summary>True while an omni crystal's Overclock holds the boost at full.</summary>
        public bool IsOverclocked => Time.time < _overclockUntil;

        /// <summary>
        /// The omni crystal's OVERCLOCK (<see cref="StoatOverclockByCrystalEffectSO"/>): for <paramref name="seconds"/> the
        /// warp holds at the field's full boost whether or not a hole is up. A second pickup extends it.
        /// </summary>
        public void Overclock(float seconds) => _overclockUntil = Mathf.Max(_overclockUntil, Time.time) + Mathf.Max(0f, seconds);

        public override void Initialize(IVesselStatus shipStatus)
        {
            ReleaseClock();
            _status = shipStatus;
            _sling = TryGetComponent<ActionExecutorRegistry>(out var registry) ? registry.Get<StoatSlingExecutor>() : null;
            if (!_sling) TryGetComponent(out _sling);
            _boost = 1f;
            _warped = _wasWarped = false;
            _overclockUntil = float.NegativeInfinity;
            if (config == null)
                CSDebug.LogError($"[Stoat] {name}: StoatPathfinderExecutor has no StoatDipoleConfig — no warp. " +
                                 "Wire Assets/_SO_Assets/VesselActions/Stoat/StoatDipoleConfig.asset on the prefab.");
        }

        void Update()
        {
            if (config == null || _status == null) return;
            var transformer = _status.VesselTransformer;
            if (!transformer || !_status.Transform || !MantaStingActionExecutor.IsSimAuthority(_status))
            {
                ReleaseClock();
                return;
            }

            bool flying = transformer.IsActive && !_status.IsStationary && !_status.IsTranslationRestricted;
            // The omni crystal's Overclock holds the field's full boost; otherwise the swing's warp.
            float target = Mathf.Max(1f, config.Boost.EvaluateLive(_status));
            bool warped = IsOverclocked;
            var sc = _sling ? _sling.Config : null;
            _swingClock = 0f;   // unknown this frame (an Overclock): a chained throw then reads the clock itself
            if (!warped && sc)
            {
                // EARNED: a laid hole alone gives pressWarpShare of the swing's warp, the swing all of it and a little more,
                // (more again while two holes pull against each other, StoatSlingExecutor.PairSpeedBonus), a fling its
                // momentum. The flight runs at the largest, never their sum.
                float swingTop = sc.CatchWarpTarget(target);
                float held = _sling.IsOrbiting ? swingTop * (1f + sc.OrbitSpeedBonus + _sling.PairSpeedBonus)
                    : _sling.WarpsFlight ? (1f + (swingTop - 1f) * sc.PressWarpShare) * (1f + _sling.StraightPassBonus) : 1f;
                _swingClock = held;
                target = Mathf.Max(held, _sling.MomentumWarp);
                warped = target > 1.001f;
            }
            _warped = flying && warped;
            _boost = flying ? StoatDipoleMath.StepBoost(_boost, warped, target, config.BoostRise, config.BoostFadeSeconds, Time.deltaTime) : 1f;
            transformer.FlightTimeScale = _boost;
            // The stick's turn, held steady as the clock runs it faster (the one writer of both on the Stoat). A person's thumb
            // only: an AI's stick is exact, and its corners are flown on the warped turn (stoat_orbit_sim.py: steadied, the
            // trained rows took 61 -> 141 s at I1 and missed gates).
            transformer.ExternalTurnRateMultiplier = sc && IsHumanPilot
                ? StoatSlingMath.SteerScale(_boost, sc.SteerSteadiness, sc.SteerFloor) * AimGain(sc) : 1f;

            if (warped && !_wasWarped) PlayOneShot(config.WarpEvent);
            _wasWarped = warped;
        }

        /// <summary>
        /// The person's aim help (Yash, 2026-12-05): a fast thumb turns more, a slow one less, and the sticks turn
        /// <see cref="StoatSlingConfigSO.SwingSteerGain"/> × as fast while a hole swings you
        /// (<see cref="StoatSlingMath.AimGain"/>). Read from the eased sticks every strategy writes.
        /// </summary>
        float AimGain(StoatSlingConfigSO sc)
        {
            var input = _status.InputStatus;
            if (input == null) return 1f;
            // The LEFT stick alone: the right stick aims the hole, and aiming must not turn the hull harder.
            Vector2 left = input.EasedLeftJoystickPosition;
            float dt = Time.deltaTime;
            float travel = _hasSticks ? StoatSlingMath.StickTravel(left, Vector2.zero, _prevLeft, Vector2.zero, dt) : 0f;
            _prevLeft = left;
            _hasSticks = true;
            _flick = StoatSlingMath.EaseFlick(_flick, travel, dt, sc.FlickEaseSeconds);
            return StoatSlingMath.AimGain(_flick, sc.FlickTurnMax, sc.FlickTravelRate, _sling.IsOrbiting, sc.SwingSteerGain);
        }

        /// <summary>
        /// The stick's turn now in the hull's frame, degrees a second (x pitch, y yaw, z roll), as <c>VesselTransformer</c>
        /// turns it this frame: the input × (speed × RotationThrottleScaler + scaler) × the turn multiplier the pathfinder writes
        /// (steadiness and aim help) × the flight clock. For the forecast only (the swing reticle).
        /// </summary>
        public Vector3 StickSteerRate()
        {
            var transformer = _status.VesselTransformer;
            var input = _status.InputStatus;
            if (!transformer || input == null) return Vector3.zero;
            float k = Mathf.Max(0f, transformer.ExternalTurnRateMultiplier) * Mathf.Max(0f, transformer.FlightTimeScale);
            float fromSpeed = transformer.TrackedSpeed * transformer.RotationThrottleScaler;
            if (_status.IsSingleStickControls)
            {
                // One-thumb flight (SingleStickVesselTransformer): pitch and yaw from the left stick, and the bank into the turn.
                Vector2 stick = input.EasedLeftJoystickPosition;
                float bank = transformer.BankIntoTurnSuppressed ? 0f : -stick.x * (fromSpeed + transformer.RollScaler);
                return new Vector3(-stick.y * (fromSpeed + transformer.PitchScaler), stick.x * (fromSpeed + transformer.YawScaler), bank) * k;
            }
            float roll = input.HoldsRollAngle || transformer.BankIntoTurnSuppressed ? 0f : input.YDiff * (fromSpeed + transformer.RollScaler);
            return new Vector3(input.YSum * (fromSpeed + transformer.PitchScaler), input.XSum * (fromSpeed + transformer.YawScaler), roll) * k;
        }

        /// <summary>The turn the stick asks for now, in the hull's frame, as an axis x its push 0..1 (x pitch, y yaw): the
        /// same reading as <see cref="StickSteerRate"/> without the rates. The swing reads it to let the left stick correct a
        /// turn (<see cref="StoatSlingMath.SwingCorrectTarget"/>).</summary>
        public Vector3 StickTurnAxis()
        {
            var input = _status?.InputStatus;
            if (input == null) return Vector3.zero;
            Vector2 stick = input.EasedLeftJoystickPosition;
            var axis = _status.IsSingleStickControls ? new Vector3(-stick.y, stick.x, 0f) : new Vector3(input.YSum, input.XSum, 0f);
            return Vector3.ClampMagnitude(axis, 1f);
        }

        Vector2 _prevLeft;
        bool _hasSticks;
        float _flick;

        /// <summary>A person flies this hull (no AI seat, no autopilot): the steady turn is theirs.</summary>
        bool IsHumanPilot => _status != null && !_status.IsInitializedAsAI && !_status.AutoPilotEnabled;

        void ReleaseClock()
        {
            _boost = 1f;
            _warped = false;
            _swingClock = 1f;
            _hasSticks = false;
            _flick = 0f;
            var transformer = _status?.VesselTransformer;
            if (!transformer) return;
            transformer.FlightTimeScale = 1f;
            transformer.ExternalTurnRateMultiplier = 1f;
        }

        void PlayOneShot(EventReference reference)
        {
            if (reference.IsNull) return;
            var audio = AudioSystem.Instance;
            if (audio) audio.PlayVesselSFXEvent(reference, transform.position, _status);
        }

        void OnDisable()
        {
            ReleaseClock();
            _wasWarped = false;
        }
    }
}
