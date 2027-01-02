using System.Collections.Generic;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// What the CPU owes a GROWN creature's motion (the Ray and its kin, <c>Tools/Build/fauna_kit</c>).
    ///
    /// <para><b>Riders.</b> A grown body's wave runs in the spindle shader (<c>SpindleGrownSway.hlsl</c>): every mesh
    /// vertex carries the sine and cosine parts of its own wave, and the vertex stage adds them from the platform
    /// clock. A prism is a collider and must be where it is drawn, so each body prism (a rider) is carried along the
    /// same wave here, from the same clock and the same per-spindle phase: its local position is its seat plus
    /// <c>riderSin * sin(t) + riderCos * cos(t)</c>, the wave of the limb where it sits.</para>
    ///
    /// <para><b>The turn</b> (Garrett, 2026-11-18: "its rotations just happen ... i want the wings to take on chiral
    /// movements that match their rotations"). The body's own angular velocity is measured here every frame and turned
    /// into four answers, three of them handed to the shader per creature (a MaterialPropertyBlock on its skins) and
    /// applied to the riders with the same formula: the OUTSIDE of a turn beats harder than the inside
    /// (<see cref="strokeSeconds"/>); in a roll the hind edges deflect like ailerons, one side up and the other down
    /// (<see cref="twistSeconds"/>); everything far from the heart lags the rotation and springs back
    /// (<see cref="lagSeconds"/>); and the whole body banks into the turn (<see cref="bankSeconds"/>, a roll of the
    /// body under the root, so the heart and the creature's own heading are untouched). All four are zero for a body
    /// that is not turning, and the two sides of the body always do mirrored things.</para>
    ///
    /// <para><b>Joints</b> (the fallback, a spec that says <c>"sway": "joints"</c>). Each joint turns about its own
    /// axis, back and forth, a little behind the joint before it, so a wave runs out along the limb; the beat quickens
    /// and deepens with the creature's own speed. With the wave in the shader the joint lists are empty and the
    /// joints are left to the attack (<see cref="FaunaAttackDriver"/>).</para>
    ///
    /// <para><b>The gait</b> (Garrett, 2026-12-13: "fluid motions, variance in their behaviors, performant
    /// optimization"). The creature's mood (<see cref="FaunaMood"/>, handed in by <see cref="GrownFauna"/> through
    /// <see cref="SetMood"/>) and a rider's surge (<see cref="SetSurge"/>, the Jewel Wasp's boost) change how FAST the
    /// wave beats and how LARGE it is. The shader's wave is clock * rate + phase, so a new rate alone would jump it: the
    /// phase is moved with the rate (<see cref="FaunaGait.Retime"/>) and the wave never skips. Back at its own pace the
    /// body steers its phase home (a slow phase lock, at most a tenth faster or slower) and then hands its skins the
    /// authored numbers again, so a creature at rest draws exactly as before and nothing is written per frame.
    /// The riders (prisms) take the same rate, phase and size on the CPU. A pulse swimmer's thrust is read off the
    /// same wave (<see cref="TryStrokePhase"/>, <see cref="ThrustPhase"/>), so it surges when its arms snap shut.</para>
    ///
    /// <para>Everything is authored on the prefab by <c>Tools/Build/fauna_kit/unity_port.py</c> from the creature's
    /// spec, never typed here. Nothing is authoritative and nothing replicates: every peer moves its own copy.</para>
    /// </summary>
    [DefaultExecutionOrder(-1)]
    public sealed class GrownLimbDriver : MonoBehaviour
    {
        [Header("Joints (parallel lists, authored by unity_port.py)")]
        [Tooltip("The joint transforms, root to tip along each limb.")]
        [SerializeField] Transform[] joints;

        [Tooltip("Each joint's turning axis, in its own local space.")]
        [SerializeField] Vector3[] axes;

        [Tooltip("Each joint's sweep either side of its rest pose at full beat, in degrees. Negative mirrors it.")]
        [SerializeField] float[] degrees;

        [Tooltip("How far behind the beat each joint runs, in radians. A joint further out lags more: that is the wave.")]
        [SerializeField] float[] phases;

        [Header("Cadence")]
        [Tooltip("Beats per second while drifting.")]
        [Min(0f)] [SerializeField] float idleHz = 0.38f;

        [Tooltip("Beats per second at and above 'Speed For Full Beat'.")]
        [Min(0f)] [SerializeField] float fastHz = 0.9f;

        [Tooltip("The share of the full sweep used while drifting.")]
        [Range(0f, 1f)] [SerializeField] float idleSweepShare = 0.6f;

        [Tooltip("The creature's speed (u/s) at which the beat reaches its fast cadence and full sweep.")]
        [Min(0.01f)] [SerializeField] float speedForFullBeat = 40f;

        [Header("Riders on the shader's wave (parallel lists, authored by unity_port.py)")]
        [Tooltip("The body prisms that ride the wave of the limb they sit on.")]
        [SerializeField] Transform[] riders;

        [Tooltip("The sine part of each rider's wave, in its parent's space and units.")]
        [SerializeField] Vector3[] riderSin;

        [Tooltip("The cosine part of each rider's wave.")]
        [SerializeField] Vector3[] riderCos;

        [Tooltip("Waves per second: the material's _GrownFrequency over 2 pi. 0 leaves the riders at their seats.")]
        [Min(0f)] [SerializeField] float waveHz;

        [Tooltip("Where each rider sits in the BODY's own space at rest (the shader's position for it): the turn's terms are functions of it.")]
        [SerializeField] Vector3[] riderHome;

        [Header("The turn: how the body answers its own rotation (authored by unity_port.py from the spec's turn block)")]
        [Tooltip("The skins that draw the body. Each is handed the turn's numbers every frame.")]
        [SerializeField] Renderer[] skins;

        [Tooltip("The transform that banks: the body under the root, so the heart and the heading do not roll with it.")]
        [SerializeField] Transform bankRoot;

        [Tooltip("The body's reach: how far most of it lies from the heart (its wingtips), in its own units. The turn's angles are AT this distance; a tail longer than it lags by more.")]
        [Min(0.01f)] [SerializeField] float reach = 30f;

        [Tooltip("LAG: how far behind the rotation the wingtips trail, in seconds of turning. 0 = a rigid body.")]
        [Min(0f)] [SerializeField] float lagSeconds = 0.14f;

        [Tooltip("The most the tips ever trail, in radians.")]
        [Min(0f)] [SerializeField] float maxLag = 0.45f;

        [Tooltip("How fast the lag springs back, in cycles a second. Lower is heavier.")]
        [Min(0.05f)] [SerializeField] float springHz = 1.3f;

        [Tooltip("How quickly the spring settles: 1 never overshoots, 0.4 swings past once and settles.")]
        [Range(0.05f, 1.5f)] [SerializeField] float damping = 0.45f;

        [Tooltip("STROKE: how much harder the outside of a turn beats than the inside, per radian a second of turning.")]
        [Min(0f)] [SerializeField] float strokeSeconds = 0.3f;

        [Tooltip("The most one side's beat is ever raised (and the other's lowered): 0.75 = 1.75 x and 0.25 x.")]
        [Range(0f, 1f)] [SerializeField] float maxStroke = 0.75f;

        [Tooltip("TWIST: how far the hind edges deflect in a roll, in radians at the wingtip per radian a second of roll.")]
        [Min(0f)] [SerializeField] float twistSeconds = 0.12f;

        [Tooltip("The most the hind edges ever deflect, in radians at the wingtip.")]
        [Min(0f)] [SerializeField] float maxTwist = 0.35f;

        [Tooltip("BANK: how far the body rolls into a turn, in seconds of turning (0.45 = 26 degrees at one radian a second).")]
        [Min(0f)] [SerializeField] float bankSeconds = 0.45f;

        [Tooltip("The most it ever banks, in degrees.")]
        [Range(0f, 80f)] [SerializeField] float maxBankDegrees = 38f;

        [Header("The learned turn field (authored by unity_port.py; FaunaTurnField)")]
        [Tooltip("The turn field bank (FaunaTurnFields.bytes). Empty: no learned turn, and the LAG spring answers the turn as before.")]
        [SerializeField] TextAsset turnFields;

        [Tooltip("Which field of the bank bends this body. It must be the one its meshes' basis was baked for (unity_port.py writes both).")]
        [SerializeField] FaunaTurnField.Choice turnField = FaunaTurnField.Choice.Balanced;

        [Tooltip("The body's length in its own units (its bounding box's longest side): the field works in body lengths. 0 = off.")]
        [Min(0f)] [SerializeField] float turnLength;

        [Tooltip("The body's centre in its own units: the field bends the body about it.")]
        [SerializeField] Vector3 turnCentre;

        [Tooltip("Seconds of low-pass on the turn history before the field reads it. Takes out jitter at a cost in follow-through; 0 = none.")]
        [Min(0f)] [SerializeField] float turnSmoothing = 0.1f;

        [Tooltip("Each rider's basis numbers (the field's M, 8, a rider, rider after rider): the mesh's TEXCOORD3 and TEXCOORD4 at its seat.")]
        [SerializeField] float[] riderTurnBasis;

        static readonly int BendXId = Shader.PropertyToID("_GrownBendX");
        static readonly int BendYId = Shader.PropertyToID("_GrownBendY");
        static readonly int BendZId = Shader.PropertyToID("_GrownBendZ");
        static readonly int StrokeXId = Shader.PropertyToID("_GrownStrokeX");
        static readonly int StrokeYId = Shader.PropertyToID("_GrownStrokeY");
        static readonly int TwistId = Shader.PropertyToID("_GrownTwist");
        static readonly int FrequencyId = Shader.PropertyToID("_GrownFrequency");
        static readonly int StrengthId = Shader.PropertyToID("_GrownSway");
        static readonly int PhaseId = Shader.PropertyToID("_Phase");
        static MaterialPropertyBlock s_block;
        static readonly int[] TurnAIds = MakeTurnAIds();
        static readonly Dictionary<TextAsset, FaunaTurnField.Field[]> s_turnBanks = new();

        static int[] MakeTurnAIds()
        {
            var ids = new int[12];
            for (int i = 0; i < ids.Length; i++) ids[i] = Shader.PropertyToID("_GrownTurnA" + i);
            return ids;
        }

        // the learned turn: the field, this creature's history, the weights it makes now and their twelve rows
        FaunaTurnField.Field _field;
        FaunaTurnField.History _history;
        float[] _turnZ, _turnA, _turnWritten, _rot9;
        readonly Vector4[] _turnRows = new Vector4[12];
        bool _turnChanged;

        // the trial (FaunaTurnTrial; every switch off = exactly the shipped behaviour above): the field's single-matrix
        // twin, the sample before the newest (for blending), what is drawn this frame, the other version (for the gap),
        // the pose a frame ago (for placing a hitch's samples), and the points the cap checks
        FaunaTurnField.Field _twin;
        float[] _turnAPrev, _turnDraw, _turnOther, _turnZOther;
        Vector3 _turnPrevPosition;
        Quaternion _turnPrevRotation;
        bool _turnUsesMatrix, _turnBent;
        float _turnGap = -1f;
        float[] _capPhi, _capQ;
        float _capScale = 1f;

        Quaternion[] _rest;
        Vector3[] _seat;
        Transform[] _seatParent;
        Quaternion _bankRest = Quaternion.identity;
        Quaternion _lastRotation;
        Vector3 _omega, _lag, _lagVelocity;
        Vector2 _stroke;
        float _twist, _bank;
        Spindle _spindle;
        float _wavePhase;
        bool _wavePhaseKnown;
        Vector3 _lastPosition;
        float _clock;
        bool _skinsAtRest;

        // the gait: the mood's and the surge's asks, what is drawn now, and the phase moved with the rate
        float _moodBeat = 1f, _moodSweep = 1f, _surgeBeat = 1f, _surgeSweep = 1f;
        float _beat = 1f, _sweep = 1f, _gaitOffset;
        float _authoredStrength = 1f;
        float _writtenBeat = 1f, _writtenSweep = 1f, _writtenOffset;
        bool _gaitAtRest = true, _strengthKnown;
        float _thrustPhase;
        bool _hasStroke;

        /// <summary>How far a beat may be pulled off its own rate to bring its phase home (a tenth).</summary>
        const float PhaseLockShare = 0.1f;

        /// <summary>How quickly the drawn rate and size follow what is asked, per second.</summary>
        const float GaitEase = 3f;

        /// <summary>Above this many radians a second a measured rate is held here: the hardest turns still get an answer.</summary>
        const float FastestTurn = 6f;

        /// <summary>A body that moved faster than this many full-beat speeds in one frame was placed, not swum.</summary>
        const float PlacedSpeeds = 10f;

        /// <summary>The learned turn's weights are handed to the skins only when one moves by more than this.</summary>
        const float TurnWriteStep = 1e-4f;

        void Awake()
        {
            int n = joints != null ? joints.Length : 0;
            _rest = new Quaternion[n];
            for (int i = 0; i < n; i++)
                _rest[i] = joints[i] ? joints[i].localRotation : Quaternion.identity;

            int r = riders != null ? riders.Length : 0;
            _seat = new Vector3[r];
            _seatParent = new Transform[r];
            for (int i = 0; i < r; i++)
            {
                _seat[i] = riders[i] ? riders[i].localPosition : Vector3.zero;
                _seatParent[i] = riders[i] ? riders[i].parent : null;
            }
            _spindle = GetComponentInChildren<Spindle>(true);
            if (bankRoot) _bankRest = bankRoot.localRotation;
            FindTheStroke();
            _field = LoadTurnField();
            if (_field != null)
            {
                _history = new FaunaTurnField.History { Smoothing = turnSmoothing };
                _turnZ = new float[FaunaTurnField.ZDim];
                _turnA = new float[6 * _field.M];
                _turnWritten = new float[6 * _field.M];
                _rot9 = new float[9];
                _turnAPrev = new float[6 * _field.M];
                _turnDraw = new float[6 * _field.M];
                _turnOther = new float[6 * _field.M];
                _turnZOther = new float[FaunaTurnField.ZDim];
                GatherCapPoints();
            }
        }

        /// <summary>The field this body answers its turns with, or null (no bank, no length, or a bank this body's basis
        /// does not fit). Each bank is parsed once and shared.</summary>
        FaunaTurnField.Field LoadTurnField()
        {
            if (!turnFields || !(turnLength > 0f)) return null;
            if (!s_turnBanks.TryGetValue(turnFields, out var bank))
            {
                bank = FaunaTurnField.Parse(turnFields.bytes);
                s_turnBanks[turnFields] = bank;
            }
            int at = (int)turnField;
            if (at < 0 || at >= bank.Length || bank[at].M * 2 != 16 || !bank[at].Rotation) return null;
            // the single-matrix twin on the same basis, for the trial (FaunaTurnTrial); absent in a version 1 bank
            _twin = null;
            string twinName = bank[at].Name + "-matrix";
            foreach (var candidate in bank)
                if (candidate.Name == twinName && candidate.IsMatrix && candidate.M == bank[at].M && candidate.Rotation) _twin = candidate;
            return bank[at];
        }

        // ── the gait's surface ───────────────────────────────────────────

        /// <summary>The creature's mood: its stroke rate and size, x its kind's (1, 1 = as authored).</summary>
        public void SetMood(float beat, float sweep)
        {
            _moodBeat = Mathf.Clamp(beat, 0.2f, 3f);
            _moodSweep = Mathf.Clamp(sweep, 0f, 2f);
        }

        /// <summary>A rider's surge on top of the mood (the Jewel Wasp's boost): rate and size, x (1, 1 = none).</summary>
        public void SetSurge(float beat, float sweep)
        {
            _surgeBeat = Mathf.Clamp(beat, 0.2f, 3f);
            _surgeSweep = Mathf.Clamp(sweep, 0f, 2f);
        }

        /// <summary>True when the body's power stroke is known: its prisms ride a wave that opens and closes round its
        /// axis (an umbrella, a jet). <see cref="ThrustPhase"/> is then where it closes fastest.</summary>
        public bool HasStroke => _hasStroke;

        /// <summary>The wave phase (radians) at which the body's radial stroke closes fastest: its power stroke.</summary>
        public float ThrustPhase => _thrustPhase;

        /// <summary>The wave's phase now, the shader's own (radians, unwrapped): false until the spindle has started.</summary>
        public bool TryStrokePhase(out float phase)
        {
            phase = 0f;
            if (waveHz <= 0f) return false;
            if (!_wavePhaseKnown && _spindle) _wavePhaseKnown = _spindle.TryGetSwayPhase(out _wavePhase);
            if (!_wavePhaseKnown) return false;
            phase = WaveAngle(PrismClock.Now);
            return true;
        }

        /// <summary>The wave's angle at <paramref name="clock"/>: clock x rate x beat + the spindle's phase + the phase the
        /// gait moved it by. With beat 1 and no offset, exactly the shader's authored t.</summary>
        float WaveAngle(float clock) => clock * waveHz * FaunaGait.TwoPi * _beat + _wavePhase + _gaitOffset;

        /// <summary>
        /// The radial part of the riders' wave: how the body's mean reach from its axis rides sin and cos. A body whose
        /// prisms ride a real radial stroke (the Octopus, the Nettle, the Ammon) has a power stroke where that reach
        /// shrinks fastest. Read once, from the authored numbers, at rest.
        /// </summary>
        void FindTheStroke()
        {
            _hasStroke = false;
            if (riders == null || riderHome == null || riderSin == null || riderCos == null) return;
            int count = Mathf.Min(riders.Length, Mathf.Min(riderHome.Length, Mathf.Min(riderSin.Length, riderCos.Length)));
            var body = bankRoot ? bankRoot : transform;
            float a = 0f, b = 0f, scale = 0f;
            for (int i = 0; i < count; i++)
            {
                if (!riders[i] || !_seatParent[i]) continue;
                Vector3 home = riderHome[i];
                var outward = new Vector2(home.x, home.y);
                if (outward.sqrMagnitude < 1e-6f) continue;
                outward.Normalize();
                // the wave is stated in the rider's parent's space; the reach is the body's
                Vector3 s = body.InverseTransformDirection(_seatParent[i].TransformDirection(riderSin[i]));
                Vector3 c = body.InverseTransformDirection(_seatParent[i].TransformDirection(riderCos[i]));
                a += s.x * outward.x + s.y * outward.y;
                b += c.x * outward.x + c.y * outward.y;
                scale += riderSin[i].magnitude + riderCos[i].magnitude;
            }
            // a stroke worth the name: the radial part is at least a fifth of the whole wave
            if (scale <= 1e-5f || Mathf.Sqrt(a * a + b * b) < 0.1f * scale) return;
            _thrustPhase = FaunaGait.ClosingPhase(a, b);
            _hasStroke = true;
        }

        void OnEnable()
        {
            _lastPosition = transform.position;
            _lastRotation = transform.rotation;
            _omega = _lag = _lagVelocity = Vector3.zero;
            _stroke = Vector2.zero;
            _twist = _bank = 0f;
            _skinsAtRest = false;
            _moodBeat = _moodSweep = _surgeBeat = _surgeSweep = 1f;
            _beat = _sweep = 1f;
            _gaitOffset = 0f;
            _gaitAtRest = true;
            _history?.Clear();
            if (_turnA != null)
            {
                System.Array.Clear(_turnA, 0, _turnA.Length);
                System.Array.Clear(_turnAPrev, 0, _turnAPrev.Length);
                System.Array.Clear(_turnDraw, 0, _turnDraw.Length);
                System.Array.Fill(_turnWritten, 1f);      // so the zeros are written once
                _turnBent = false;
                _turnGap = -1f;
                _capScale = 1f;
            }
            _turnPrevPosition = transform.position;
            _turnPrevRotation = transform.rotation;
            _turnChanged = _turnA != null;
            // a pooled body starts its next life from rest, and each individual on its own beat
            _clock = (transform.position.x + transform.position.z) * 0.37f;
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f || _rest == null) return;


            Vector3 position = transform.position;
            float speed = (position - _lastPosition).magnitude / dt;
            _lastPosition = position;

            float effort = Mathf.Clamp01(speed / speedForFullBeat);
            AdvanceGait(dt);
            bool placed = speed > speedForFullBeat * PlacedSpeeds;
            _placedThisFrame = placed;
            if (!FaunaTurnTrial.SampleAfterMove) AdvanceTurnField(dt, placed);
            AnswerTheTurn(dt, effort, placed);
            _clock += dt * Mathf.Lerp(idleHz, fastHz, effort) * (Mathf.PI * 2f) * _beat;
            float sweep = Mathf.Lerp(idleSweepShare, 1f, effort) * _sweep;

            int n = Mathf.Min(_rest.Length, Mathf.Min(axes.Length, Mathf.Min(degrees.Length, phases.Length)));
            for (int i = 0; i < n; i++)
            {
                var joint = joints[i];
                if (!joint) continue;
                float angle = degrees[i] * sweep * Mathf.Sin(_clock - phases[i]);
                joint.localRotation = _rest[i] * Quaternion.AngleAxis(angle, axes[i]);
            }

            CarryRiders();
        }

        bool _placedThisFrame;

        static readonly Unity.Profiling.ProfilerMarker s_lateUpdateMarker = new("GrownLimbDriver.LateUpdate");

        /// <summary>The trial's "sample after the move": the history is read once LightFauna has moved the body this frame,
        /// and the skins and riders are handed what it makes in the same frame.</summary>
        void LateUpdate()
        {
            using var stallScope = s_lateUpdateMarker.Auto();
            if (_field == null || !FaunaTurnTrial.SampleAfterMove) return;
            float dt = Time.deltaTime;
            if (dt <= 0f || _rest == null) return;
            AdvanceTurnField(dt, _placedThisFrame);
            if (_turnChanged) WriteSkins(false);
            CarryRiders();
        }

        /// <summary>Each rider to its seat plus the wave there: the shader's own formula, clock and phase.</summary>
        void CarryRiders()
        {
            if (waveHz <= 0f || _seat == null || _seat.Length == 0) return;
            // the phase is the bucket the spindle's material variant was minted from; it is known once the spindle starts
            if (!_wavePhaseKnown && _spindle) _wavePhaseKnown = _spindle.TryGetSwayPhase(out _wavePhase);
            if (!_wavePhaseKnown) return;

            float t = WaveAngle(PrismClock.Now);
            float sin = Mathf.Sin(t) * _sweep, cos = Mathf.Cos(t) * _sweep;
            int count = Mathf.Min(_seat.Length, Mathf.Min(riderSin.Length, riderCos.Length));
            bool turning = riderHome != null && riderHome.Length >= count;
            float inv = 1f / reach;
            Vector3 lag = _lag * inv;
            for (int i = 0; i < count; i++)
            {
                var rider = riders[i];
                // a prism the body no longer holds (left behind as its skeleton when it died) is not this body's to move
                if (!rider || rider.parent != _seatParent[i]) continue;
                Vector3 offset = riderSin[i] * sin + riderCos[i] * cos;
                if (turning)
                {
                    // SpindleGrownSway.hlsl, line for line, at the rider's place in the body
                    Vector3 p = riderHome[i];
                    offset *= Mathf.Max(0f, 1f + (_stroke.x * p.x + _stroke.y * p.y) * inv);
                    offset += Vector3.Cross(lag, p) * p.magnitude;
                    offset += Vector3.Cross(new Vector3(_twist * inv * p.x, 0f, 0f), p);
                    if (_field != null && riderTurnBasis != null && riderTurnBasis.Length >= (i + 1) * _field.M)
                    {
                        // the learned turn at the rider's place: SpindleGrownSway.hlsl's second half, line for line
                        Vector3 q = (p - turnCentre) / turnLength;
                        _field.Offset(_turnDraw, riderTurnBasis, i * _field.M, q.x, q.y, q.z, out float ox, out float oy, out float oz);
                        offset += new Vector3(ox, oy, oz) * turnLength;
                    }
                }
                rider.localPosition = _seat[i] + offset;
            }
        }

        /// <summary>
        /// The gait for this frame: the drawn rate and size ease toward the mood's and the surge's, the phase moves with
        /// the rate so the wave never skips, and at its own pace the body steers the phase home before it lets go.
        /// </summary>
        void AdvanceGait(float dt)
        {
            float wantBeat = _moodBeat * _surgeBeat;
            float wantSweep = _moodSweep * _surgeSweep;
            bool home = Mathf.Abs(wantBeat - 1f) < 1e-3f && Mathf.Abs(wantSweep - 1f) < 1e-3f;
            if (home && _gaitAtRest) return;

            float beat = FaunaGait.Ease(_beat, wantBeat, GaitEase, dt);
            float sweep = FaunaGait.Ease(_sweep, wantSweep, GaitEase, dt);
            if (home && Mathf.Abs(beat - 1f) < 0.02f)
            {
                // the phase lock: how far ahead of the authored wave this one would be at the authored rate, steered home
                // by beating at most a tenth slower or faster
                float w0 = waveHz * FaunaGait.TwoPi;
                float ahead = FaunaGait.Wrap(FaunaGait.Retime(PrismClock.Now, w0 * _beat, w0, _gaitOffset));
                if (Mathf.Abs(ahead) < 0.01f && Mathf.Abs(sweep - 1f) < 0.005f)
                {
                    // home: the authored wave, exactly (the last step is under a hundredth of a radian)
                    _beat = _sweep = 1f;
                    _gaitOffset = 0f;
                    _gaitAtRest = true;
                    WriteSkins(true);
                    return;
                }
                beat = 1f - Mathf.Clamp(ahead * 0.25f, -PhaseLockShare, PhaseLockShare);
            }
            if (!Mathf.Approximately(beat, _beat))
            {
                float w0 = waveHz * FaunaGait.TwoPi;
                _gaitOffset = FaunaGait.Retime(PrismClock.Now, w0 * _beat, w0 * beat, _gaitOffset);
            }
            _beat = beat;
            _sweep = sweep;
            _gaitAtRest = false;
        }

        /// <summary>
        /// Measures how the body is rotating, in its own frame, and turns it into the four answers. Sign notes, in the
        /// body's frame (z ahead, x to one side): a turn toward +x is a positive y rate, so the INSIDE of that turn is
        /// +x and the stroke on +x drops; a roll that takes +x down is a negative z rate, and +x's hind edge lifts.
        /// </summary>
        void AnswerTheTurn(float dt, float effort, bool placed)
        {
            var rotation = transform.rotation;
            var step = rotation * Quaternion.Inverse(_lastRotation);
            _lastRotation = rotation;
            step.ToAngleAxis(out float degrees, out Vector3 axis);
            if (degrees > 180f) degrees -= 360f;
            Vector3 omega = Vector3.zero;
            if (!float.IsNaN(axis.x) && !float.IsInfinity(axis.x) && Mathf.Abs(degrees) > 1e-4f)
                omega = transform.InverseTransformDirection(axis) * (degrees * Mathf.Deg2Rad / dt);
            // a body that was placed did not turn; one that turns very hard is answered as the hardest turn
            omega = placed ? Vector3.zero : Vector3.ClampMagnitude(omega, FastestTurn);
            _omega = Vector3.Lerp(_omega, omega, 1f - Mathf.Exp(-dt * 10f));

            // the lag is a spring toward "this far behind the rotation": it trails, overshoots a little and settles.
            // A body with the learned field follows its own path instead: the field IS its lag, so the spring rests.
            float h = Mathf.Min(dt, 1f / 30f);
            float w = springHz * (Mathf.PI * 2f);
            Vector3 target = _field != null ? Vector3.zero : Vector3.ClampMagnitude(-lagSeconds * _omega, maxLag);
            _lagVelocity += (w * w * (target - _lag) - 2f * damping * w * _lagVelocity) * h;
            _lag = Vector3.ClampMagnitude(_lag + _lagVelocity * h, maxLag * 1.5f);

            _stroke = Vector2.ClampMagnitude(new Vector2(-_omega.y, _omega.x) * strokeSeconds, maxStroke);
            _twist = Mathf.Clamp(-twistSeconds * _omega.z, -maxTwist, maxTwist);

            float wantBank = Mathf.Clamp(-bankSeconds * _omega.y * Mathf.Rad2Deg * effort, -maxBankDegrees, maxBankDegrees);
            _bank = Mathf.Lerp(_bank, wantBank, 1f - Mathf.Exp(-dt * 4f));
            if (bankRoot) bankRoot.localRotation = _bankRest * Quaternion.AngleAxis(_bank, Vector3.forward);

            WriteSkins(false);
        }

        /// <summary>
        /// The learned turn: the body's place and heading go into its history 30 times a second, and each new sample
        /// gives the field's weights for this frame (zero swimming straight). A body that was placed starts a new path.
        /// </summary>
        void AdvanceTurnField(float dt, bool placed)
        {
            if (_field == null) return;
            if (placed) _history.Clear();
            var t = transform;
            Vector3 at = t.position;
            Quaternion rotation = t.rotation;
            float length = turnLength * Mathf.Abs(t.lossyScale.x);
            bool took;
            if (FaunaTurnTrial.SmoothHitches && _history.Count > 0 && !placed)
            {
                // the trial: each owed sample where the body was at that moment of the frame, not all at its end
                int owed = _history.Owe(dt, out float first);
                for (int k = 0; k < owed; k++)
                {
                    float f = Mathf.Clamp01((first + k * FaunaTurnField.Dt) / dt);
                    FillRot9(Quaternion.Slerp(_turnPrevRotation, rotation, f));
                    Vector3 x = Vector3.Lerp(_turnPrevPosition, at, f);
                    _history.Take(x.x, x.y, x.z, _rot9, length);
                }
                took = owed > 0;
            }
            else
            {
                FillRot9(rotation);
                took = _history.Advance(dt, at.x, at.y, at.z, _rot9, length);
            }
            _turnPrevPosition = at;
            _turnPrevRotation = rotation;

            _turnUsesMatrix = _twin != null && FaunaTurnTrial.UsesMatrix(GetInstanceID());
            if (took)
            {
                System.Array.Copy(_turnA, _turnAPrev, _turnA.Length);
                var field = _turnUsesMatrix ? _twin : _field;
                System.Array.Copy(_history.Z, _turnZ, _turnZ.Length);      // Weights clamps its input in place
                field.Weights(_turnZ, _turnA);
                _turnGap = -1f;
                if (FaunaTurnTrial.Measure && _twin != null)
                {
                    System.Array.Copy(_history.Z, _turnZOther, _turnZOther.Length);
                    (_turnUsesMatrix ? _field : _twin).Weights(_turnZOther, _turnOther);
                    _turnGap = GapAtRiders(_turnA, _turnOther);
                }
            }

            // what is drawn: the newest sample (as shipped), or blended between the last two by where this frame sits
            if (FaunaTurnTrial.BlendSamples)
            {
                float f = Mathf.Clamp01(_history.Clock / FaunaTurnField.Dt);
                for (int i = 0; i < _turnDraw.Length; i++) _turnDraw[i] = _turnAPrev[i] + (_turnA[i] - _turnAPrev[i]) * f;
            }
            else System.Array.Copy(_turnA, _turnDraw, _turnA.Length);
            // the cap's scale is worked out when what is drawn changes (a new sample, or every frame while blending)
            if (FaunaTurnTrial.CapBend)
            {
                if (took || FaunaTurnTrial.BlendSamples) _capScale = CapScale();
                if (_capScale < 1f)
                    for (int i = 0; i < _turnDraw.Length; i++) _turnDraw[i] *= _capScale;
            }

            // a change too small to see is not written: a body swimming straight lets its skins batch again
            float most = 0f, size = 0f;
            for (int i = 0; i < _turnDraw.Length; i++)
            {
                most = Mathf.Max(most, Mathf.Abs(_turnDraw[i] - _turnWritten[i]));
                size = Mathf.Max(size, Mathf.Abs(_turnDraw[i]));
            }
            if (most > TurnWriteStep) _turnChanged = true;
            _turnBent = size > TurnWriteStep;
            FaunaTurnTrial.Report(Time.frameCount, _turnUsesMatrix, _turnBent ? _turnGap : -1f);
        }

        void FillRot9(Quaternion rotation)
        {
            Vector3 right = rotation * Vector3.right, up = rotation * Vector3.up, forward = rotation * Vector3.forward;
            _rot9[0] = right.x; _rot9[1] = up.x; _rot9[2] = forward.x;
            _rot9[3] = right.y; _rot9[4] = up.y; _rot9[5] = forward.y;
            _rot9[6] = right.z; _rot9[7] = up.z; _rot9[8] = forward.z;
        }

        /// <summary>The trial's gap: the largest distance, in body lengths, between where the two versions put a rider.</summary>
        float GapAtRiders(float[] a, float[] b)
        {
            if (riderHome == null || riderTurnBasis == null) return -1f;
            int count = Mathf.Min(riderHome.Length, riderTurnBasis.Length / _field.M);
            if (count == 0) return -1f;
            float worst = 0f;
            for (int i = 0; i < count; i++)
            {
                Vector3 q = (riderHome[i] - turnCentre) / turnLength;
                _field.Offset(a, riderTurnBasis, i * _field.M, q.x, q.y, q.z, out float ax, out float ay, out float az);
                _field.Offset(b, riderTurnBasis, i * _field.M, q.x, q.y, q.z, out float bx, out float by, out float bz);
                float dx = ax - bx, dy = ay - by, dz = az - bz;
                worst = Mathf.Max(worst, Mathf.Sqrt(dx * dx + dy * dy + dz * dz));
            }
            return worst;
        }

        /// <summary>
        /// The cap: the scale (at most 1) that brings the furthest any checked point is moved (body lengths) down to
        /// <see cref="FaunaTurnTrial.CapShare"/> by shrinking the whole bend, so its shape is kept. The points are the
        /// riders' seats and up to 64 of the skins' own vertices (when their meshes are readable), gathered once in Awake.
        /// </summary>
        float CapScale()
        {
            if (_capPhi == null) GatherCapPoints();
            int m = _field.M, n = _capQ.Length / 3;
            float worst = 0f;
            for (int i = 0; i < n; i++)
            {
                _field.Offset(_turnDraw, _capPhi, i * m, _capQ[3 * i], _capQ[3 * i + 1], _capQ[3 * i + 2], out float ox, out float oy, out float oz);
                worst = Mathf.Max(worst, ox * ox + oy * oy + oz * oz);
            }
            worst = Mathf.Sqrt(worst);
            if (worst <= FaunaTurnTrial.CapShare) return 1f;
            FaunaTurnTrial.Capped++;
            return FaunaTurnTrial.CapShare / worst;
        }

        void GatherCapPoints()
        {
            var phi = new List<float>();
            var q = new List<float>();
            int m = _field.M;
            if (riderHome != null && riderTurnBasis != null)
                for (int i = 0; i < Mathf.Min(riderHome.Length, riderTurnBasis.Length / m); i++)
                {
                    Vector3 p = (riderHome[i] - turnCentre) / turnLength;
                    q.Add(p.x); q.Add(p.y); q.Add(p.z);
                    for (int k = 0; k < m; k++) phi.Add(riderTurnBasis[i * m + k]);
                }
            var uv3 = new List<Vector4>();
            var uv4 = new List<Vector4>();
            var vertices = new List<Vector3>();
            if (skins != null)
                foreach (var skin in skins)
                {
                    if (!skin || !skin.TryGetComponent(out MeshFilter filter)) continue;
                    var mesh = filter.sharedMesh;
                    if (!mesh || !mesh.isReadable) continue;
                    mesh.GetUVs(3, uv3); mesh.GetUVs(4, uv4); mesh.GetVertices(vertices);
                    if (uv3.Count != vertices.Count || uv4.Count != vertices.Count) continue;
                    int step = Mathf.Max(1, vertices.Count / 64);
                    for (int v = 0; v < vertices.Count; v += step)
                    {
                        Vector3 p = (vertices[v] - turnCentre) / turnLength;
                        q.Add(p.x); q.Add(p.y); q.Add(p.z);
                        phi.Add(uv3[v].x); phi.Add(uv3[v].y); phi.Add(uv3[v].z); phi.Add(uv3[v].w);
                        phi.Add(uv4[v].x); phi.Add(uv4[v].y); phi.Add(uv4[v].z); phi.Add(uv4[v].w);
                    }
                }
            _capPhi = phi.ToArray();
            _capQ = q.ToArray();
        }

        /// <summary>
        /// Hand the skins this frame's turn and gait. Swimming straight at its own pace: the turn's zeros and the authored
        /// wave once, then nothing (the spindle clears its own block when it settles, and a renderer with no block
        /// batches again). <paramref name="force"/> writes even then: the gait has just come home.
        /// </summary>
        void WriteSkins(bool force)
        {
            if (skins == null || skins.Length == 0) return;
            bool turnRest = _lag.sqrMagnitude < 1e-6f && _stroke.sqrMagnitude < 1e-6f && Mathf.Abs(_twist) < 1e-3f;
            // nothing new to say: the turn at rest as last written, and the gait's three numbers as last written
            // the trial's fade fix: a bent body re-states its rows every frame, so a spindle that cleared the block cannot
            // leave it drawn straight
            bool keepRows = FaunaTurnTrial.KeepRowsThroughFades && _turnBent;
            bool same = turnRest && _skinsAtRest && _beat == _writtenBeat && _sweep == _writtenSweep && _gaitOffset == _writtenOffset
                        && !_turnChanged && !keepRows;
            if (same && !force) return;
            bool field = _turnChanged || (keepRows && _turnDraw != null);
            if (_turnChanged)
            {
                for (int k = 0; k < _turnRows.Length; k++)
                    _turnRows[k] = new Vector4(_turnDraw[4 * k], _turnDraw[4 * k + 1], _turnDraw[4 * k + 2], _turnDraw[4 * k + 3]);
                System.Array.Copy(_turnDraw, _turnWritten, _turnDraw.Length);
                _turnChanged = false;
            }
            _skinsAtRest = turnRest;
            _writtenBeat = _beat;
            _writtenSweep = _sweep;
            _writtenOffset = _gaitOffset;
            float inv = turnRest ? 0f : 1f / reach;
            bool gait = waveHz > 0f && _wavePhaseKnown;
            if (gait && !_strengthKnown)
            {
                var shared = skins[0] ? skins[0].sharedMaterial : null;
                if (shared && shared.HasProperty(StrengthId)) _authoredStrength = shared.GetFloat(StrengthId);
                _strengthKnown = true;
            }
            s_block ??= new MaterialPropertyBlock();
            for (int i = 0; i < skins.Length; i++)
            {
                var skin = skins[i];
                if (!skin) continue;
                // keep whatever else is stamped on this renderer (the spindle's own fade)
                skin.GetPropertyBlock(s_block);
                s_block.SetFloat(BendXId, _lag.x * inv);
                s_block.SetFloat(BendYId, _lag.y * inv);
                s_block.SetFloat(BendZId, _lag.z * inv);
                s_block.SetFloat(StrokeXId, _stroke.x * inv);
                s_block.SetFloat(StrokeYId, _stroke.y * inv);
                s_block.SetFloat(TwistId, _twist * inv);
                if (field)
                    for (int k = 0; k < _turnRows.Length; k++) s_block.SetVector(TurnAIds[k], _turnRows[k]);
                if (gait)
                {
                    // the wave the riders ride: the same rate, phase and size (at rest, exactly the authored three)
                    s_block.SetFloat(FrequencyId, waveHz * FaunaGait.TwoPi * _beat);
                    s_block.SetFloat(PhaseId, Mathf.Repeat(_wavePhase + _gaitOffset, FaunaGait.TwoPi));
                    s_block.SetFloat(StrengthId, _authoredStrength * _sweep);
                }
                skin.SetPropertyBlock(s_block);
            }
        }
    }
}
