using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A creature's ATTACK and BOOST animations, for every species that has none of its own (Garrett, 2026-11-14: "right
    /// trigger should animate the fauna with an attack animation against vessels (all the brittlestar's legs whip out).
    /// Fauna missing this should have this and use it against vessels when attacking an ark"; 2026-12-13: "the jewel wasp
    /// needs an animation for attacking and boosting (its triggers) when it takes over a fauna or a shapeshifter").
    /// Added on demand by <see cref="Fauna.PlayPossessionAttack"/> and <see cref="Fauna.PlayPossessionBoost"/>, so no
    /// prefab carries it and no species is left out.
    ///
    /// <para><b>The attack reads in three beats</b> (<see cref="FaunaGait.AttackReach"/>): a WIND-UP against the target,
    /// the STRIKE that lands at full speed at <see cref="StrikeAt"/> (the moment the Jewel Wasp scores the hit), and a
    /// RECOIL that swings past rest once and settles. <b>Limbs</b>: a body with a rig - a hub joint whose children are
    /// chains of joints (the Brittlestar's five arms A-E, joints 1-5; a grown body's limb spindles) - whips every chain:
    /// its root joint swings toward the target and a wave runs down the chain and out. <b>No rig</b> (a shapeshifter, a
    /// single-spindle body): the whole body - its spindle, skin and prisms together - draws back and squashes, then
    /// lunges and stretches toward the target, then recoils.</para>
    ///
    /// <para><b>The boost</b> (the Jewel Wasp's burst of speed): the body STREAMLINES for the length of the burst. Limbs
    /// fold back toward the tail and stroke fast and short, the way a squid's arms close into a dart or a bird's wings
    /// tuck in a dive; a body with no rig stretches long and thin and pulses with each stroke. A grown body's own wave
    /// beats faster and harder through it (<see cref="GrownLimbDriver.SetSurge"/>). It tucks in quickly and lets go
    /// slowly (<see cref="FaunaGait.BoostTuck"/>).</para>
    ///
    /// <para><b>Presentation only.</b> It decides nothing: whoever plays it decides what the attack hits (the Jewel Wasp's
    /// scored hit, <c>JewelWaspExecutor</c>; the Ark escort's wild strikes, <c>ArkEscortRun.Chaos</c>) and how fast the
    /// boost goes. It writes joint rotations in LateUpdate, after any Animator, from the pose captured when it began, and
    /// puts that pose back when both have ended, so a rig nothing animates is left exactly as it was found. It allocates
    /// nothing per frame.</para>
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class FaunaAttackDriver : MonoBehaviour
    {
        [Header("Attack")]
        [Tooltip("How far a limb's root joint swings toward the target at the height of the whip (degrees).")]
        [SerializeField, Range(0f, 120f)] float limbSwingDegrees = 65f;
        [Tooltip("The lash: how far each joint down a limb bends as the wave passes it (degrees).")]
        [SerializeField, Range(0f, 90f)] float lashDegrees = 28f;
        [Tooltip("Waves that run down a limb in one attack.")]
        [SerializeField, Range(0.5f, 4f)] float lashWaves = 1.5f;
        [Tooltip("The wind-up: how far the body draws back before it strikes, as a share of the strike.")]
        [SerializeField, Range(0f, 0.6f)] float windUp = 0.25f;
        [Tooltip("The recoil: how far past rest it swings after the strike, as a share of the strike.")]
        [SerializeField, Range(0f, 0.5f)] float recoil = 0.18f;
        [Tooltip("No rig: how far the body punches toward the target, as a share of its size.")]
        [SerializeField, Range(0f, 2f)] float lungeShare = 0.6f;
        [Tooltip("No rig: how much the body stretches along its length at the height of the lunge (it thins to keep its bulk).")]
        [SerializeField, Range(0f, 1f)] float lungeStretch = 0.3f;

        [Header("Boost")]
        [Tooltip("How far each limb folds back toward the tail at full tuck (degrees).")]
        [SerializeField, Range(0f, 90f)] float foldDegrees = 40f;
        [Tooltip("Strokes per second while boosting (the fast, short beat of a sprint).")]
        [SerializeField, Range(0.5f, 6f)] float boostStrokeHz = 2.6f;
        [Tooltip("How far each joint bends with each boosting stroke (degrees).")]
        [SerializeField, Range(0f, 45f)] float boostStrokeDegrees = 12f;
        [Tooltip("No rig: how much the body stretches along its length at full tuck.")]
        [SerializeField, Range(0f, 0.8f)] float boostStretch = 0.28f;
        [Tooltip("No rig: how much each stroke pulses the stretch, as a share of it.")]
        [SerializeField, Range(0f, 1f)] float boostPulse = 0.35f;
        [Tooltip("Seconds to tuck in at the start of a boost.")]
        [SerializeField, Range(0.02f, 1f)] float tuckInSeconds = 0.15f;
        [Tooltip("Seconds to let go at the end of a boost.")]
        [SerializeField, Range(0.05f, 2f)] float releaseSeconds = 0.45f;
        [Tooltip("A grown body's wave while boosting: its rate, x its own.")]
        [SerializeField, Range(1f, 3f)] float surgeBeat = 1.8f;
        [Tooltip("A grown body's wave while boosting: its size, x its own.")]
        [SerializeField, Range(0.5f, 2f)] float surgeSweep = 1.2f;

        sealed class Limb
        {
            public Transform[] Joints;
            public Quaternion[] Rest;
        }

        readonly List<Limb> _limbs = new();
        Transform _model;
        Vector3 _modelRestPos, _modelRestScale;
        GrownLimbDriver _grown;
        bool _scanned, _attacking, _boosting, _posed;
        float _start, _seconds, _boostStart, _boostSeconds;
        Vector3 _target;

        /// <summary>True while an attack plays.</summary>
        public bool Playing => _attacking;

        /// <summary>True while a boost plays.</summary>
        public bool Boosting => _boosting;

        /// <summary>How far through the attack it is (0..1), or -1 when none plays.</summary>
        public float Progress => _attacking ? Mathf.Clamp01((Time.time - _start) / _seconds) : -1f;

        /// <summary>The height of the strike: the attack reaches furthest at this share of its length.</summary>
        public const float StrikeAt = 0.35f;

        /// <summary>Strike toward <paramref name="target"/> (world) over <paramref name="seconds"/>. A new attack while one
        /// plays starts over from the pose the first one captured.</summary>
        public void Play(Vector3 target, float seconds)
        {
            BeginPose();
            _target = target;
            _seconds = Mathf.Max(0.1f, seconds);
            _start = Time.time;
            _attacking = true;
        }

        /// <summary>Streamline for a burst of <paramref name="seconds"/>. A new boost while one plays runs on from where
        /// that one is (it does not tuck in again).</summary>
        public void PlayBoost(float seconds)
        {
            BeginPose();
            float now = Time.time;
            float tuck = _boosting ? FaunaGait.BoostTuck(now - _boostStart, _boostSeconds, tuckInSeconds, releaseSeconds) : 0f;
            _boostSeconds = Mathf.Max(0.2f, seconds);
            // already tucked: start the new one as far in as the old one was
            _boostStart = now - (tuck > 0.99f ? tuckInSeconds : 0f);
            _boosting = true;
        }

        void BeginPose()
        {
            if (!_scanned) Scan();
            if (!_posed) CaptureRest();
            _posed = true;
        }

        void OnDisable()
        {
            _attacking = _boosting = false;
            EndPose();
        }

        void EndPose()
        {
            if (_grown) _grown.SetSurge(1f, 1f);
            if (!_posed) return;
            _posed = false;
            RestorePose();
        }

        void LateUpdate()
        {
            if (!_posed) return;
            float now = Time.time;
            if (_attacking && now - _start >= _seconds) _attacking = false;
            if (_boosting && now - _boostStart >= _boostSeconds) _boosting = false;
            if (!_attacking && !_boosting)
            {
                EndPose();
                return;
            }

            float tuck = _boosting ? FaunaGait.BoostTuck(now - _boostStart, _boostSeconds, tuckInSeconds, releaseSeconds) : 0f;
            if (_grown) _grown.SetSurge(Mathf.Lerp(1f, surgeBeat, tuck), Mathf.Lerp(1f, surgeSweep, tuck));
            float stroke = Mathf.Sin((now - _boostStart) * boostStrokeHz * FaunaGait.TwoPi);

            if (_limbs.Count > 0)
            {
                PoseLimbsAtRest();
                if (_boosting) FoldLimbs(tuck, stroke);
                if (_attacking)
                {
                    float t = (now - _start) / _seconds;
                    WhipLimbs(t, FaunaGait.AttackReach(t, StrikeAt, windUp, recoil));
                }
            }
            else if (_model)
            {
                float reach = _attacking ? FaunaGait.AttackReach((now - _start) / _seconds, StrikeAt, windUp, recoil) : 0f;
                float stretch = tuck * boostStretch * (1f + boostPulse * stroke) + Mathf.Max(0f, reach) * lungeStretch
                                - Mathf.Max(0f, -reach) * lungeStretch * 0.5f;
                PoseModel(reach, stretch);
            }
        }

        void PoseLimbsAtRest()
        {
            for (int l = 0; l < _limbs.Count; l++)
            {
                var limb = _limbs[l];
                for (int j = 0; j < limb.Joints.Length; j++)
                    if (limb.Joints[j]) limb.Joints[j].localRotation = limb.Rest[j];
            }
        }

        /// <summary>The boost on a rig: each limb folds back toward the tail, and a short fast stroke runs down it.</summary>
        void FoldLimbs(float tuck, float stroke)
        {
            if (tuck <= 0f) return;
            Vector3 centre = transform.position;
            Vector3 back = -transform.forward;
            for (int l = 0; l < _limbs.Count; l++)
            {
                var joints = _limbs[l].Joints;
                Transform root = joints[0], tip = joints[joints.Length - 1];
                if (!root || !tip) continue;
                Vector3 along = tip.position - root.position;
                if (along.sqrMagnitude < 1e-6f) along = root.position - centre;
                // fold about the axis that takes the limb toward the tail: a limb already pointing back folds no further
                Vector3 axis = Vector3.Cross(along, back);
                if (axis.sqrMagnitude < 1e-6f) continue;
                axis.Normalize();
                float room = Vector3.Angle(along, back);
                float fold = Mathf.Min(foldDegrees, room) * tuck;
                root.rotation = Quaternion.AngleAxis(fold, axis) * root.rotation;
                // the stroke: short and fast, larger toward the tip
                for (int j = 1; j < joints.Length; j++)
                {
                    if (!joints[j]) continue;
                    float s = (float)j / joints.Length;
                    float bend = boostStrokeDegrees * tuck * stroke * (0.3f + 0.7f * s);
                    joints[j].rotation = Quaternion.AngleAxis(bend, axis) * joints[j].rotation;
                }
            }
        }

        void WhipLimbs(float t, float reach)
        {
            Vector3 centre = transform.position;
            for (int l = 0; l < _limbs.Count; l++)
            {
                var limb = _limbs[l];
                var joints = limb.Joints;
                if (joints[0] == null) continue;

                // the root joint swings its limb toward the target (and away from it in the wind-up)
                Transform root = joints[0];
                Transform tip = joints[joints.Length - 1];
                Vector3 along = tip.position - root.position;
                if (along.sqrMagnitude < 1e-6f) along = root.position - centre;
                Vector3 toTarget = _target - root.position;
                if (along.sqrMagnitude > 1e-6f && toTarget.sqrMagnitude > 1e-6f)
                {
                    var full = Quaternion.FromToRotation(along, toTarget);
                    full.ToAngleAxis(out float angle, out Vector3 axis);
                    if (angle > 180f) angle -= 360f;
                    float swing = Mathf.Clamp(angle, -limbSwingDegrees, limbSwingDegrees) * reach;
                    if (axis.sqrMagnitude > 1e-6f) root.rotation = Quaternion.AngleAxis(swing, axis) * root.rotation;
                }

                // the lash: a wave runs from the root to the tip, the tip a beat behind
                Vector3 bendAxis = Vector3.Cross(along, toTarget);
                if (bendAxis.sqrMagnitude < 1e-6f) bendAxis = transform.right;
                bendAxis.Normalize();
                float strength = Mathf.Abs(reach);
                for (int j = 1; j < joints.Length; j++)
                {
                    if (!joints[j]) continue;
                    float s = (float)j / joints.Length;
                    float wave = Mathf.Sin((t * lashWaves - s * 0.5f) * FaunaGait.TwoPi);
                    float bend = lashDegrees * wave * strength * (0.4f + 0.6f * s);
                    joints[j].rotation = Quaternion.AngleAxis(bend, bendAxis) * joints[j].rotation;
                }
            }
        }

        /// <summary>The body with no rig: it moves <paramref name="reach"/> of a lunge toward the target (back in the
        /// wind-up) and stretches along its own length by <paramref name="stretch"/> (squashes when negative), thinning
        /// across to keep its bulk.</summary>
        void PoseModel(float reach, float stretch)
        {
            var parent = _model.parent;
            Vector3 pos = _modelRestPos;
            if (_attacking)
            {
                Vector3 dir = _target - transform.position;
                float size = Mathf.Max(1f, transform.lossyScale.magnitude);
                Vector3 localDir = dir.sqrMagnitude > 1e-6f ? parent.InverseTransformDirection(dir.normalized) : Vector3.forward;
                pos += localDir * (lungeShare * reach * size / Mathf.Max(0.01f, parent.lossyScale.magnitude));
            }
            _model.localPosition = pos;
            float along = Mathf.Max(0.3f, 1f + stretch);
            float across = 1f / Mathf.Sqrt(along);
            _model.localScale = new Vector3(_modelRestScale.x * across, _modelRestScale.y * across, _modelRestScale.z * along);
        }

        void CaptureRest()
        {
            for (int l = 0; l < _limbs.Count; l++)
            {
                var limb = _limbs[l];
                for (int j = 0; j < limb.Joints.Length; j++)
                    limb.Rest[j] = limb.Joints[j] ? limb.Joints[j].localRotation : Quaternion.identity;
            }
            if (_model)
            {
                _modelRestPos = _model.localPosition;
                _modelRestScale = _model.localScale;
            }
        }

        void RestorePose()
        {
            PoseLimbsAtRest();
            if (_model)
            {
                _model.localPosition = _modelRestPos;
                _model.localScale = _modelRestScale;
            }
        }

        static readonly List<Transform> s_chain = new();

        /// <summary>A joint a chain may run through: not a renderer, and not a prism or a crystal (conserved mass the
        /// body carries, never a bone of it).</summary>
        static bool IsJoint(Transform t) =>
            !t.GetComponent<Renderer>() && !t.GetComponent<Prism>() && !t.GetComponent<Crystal>();

        /// <summary>
        /// Find the limbs: the HUB is the joint with the most children that are chains (a joint with a child), and each such
        /// child, followed down its first child, is one limb. A body with fewer than three chains has no limbs to whip: it
        /// moves as one, and the part that moves is its body spindle (the skin and the prisms that ride it), else its
        /// first renderer's transform.
        /// </summary>
        void Scan()
        {
            _scanned = true;
            _limbs.Clear();
            _grown = GetComponentInChildren<GrownLimbDriver>(true);
            Transform hub = null;
            int bestChains = 0;
            var all = GetComponentsInChildren<Transform>(true);
            for (int i = 0; i < all.Length; i++)
            {
                var t = all[i];
                if (t == transform || !IsJoint(t)) continue;
                int chains = 0;
                for (int c = 0; c < t.childCount; c++)
                    if (t.GetChild(c).childCount > 0 && IsJoint(t.GetChild(c))) chains++;
                if (chains > bestChains) { bestChains = chains; hub = t; }
            }
            if (hub && bestChains >= 3)
            {
                for (int c = 0; c < hub.childCount; c++)
                {
                    var start = hub.GetChild(c);
                    if (start.childCount == 0 || !IsJoint(start)) continue;
                    s_chain.Clear();
                    for (var j = start; j && IsJoint(j); j = j.childCount > 0 ? j.GetChild(0) : null)
                    {
                        s_chain.Add(j);
                        if (s_chain.Count >= 12) break;
                    }
                    if (s_chain.Count < 2) continue;
                    _limbs.Add(new Limb { Joints = s_chain.ToArray(), Rest = new Quaternion[s_chain.Count] });
                }
                s_chain.Clear();
                if (_limbs.Count > 0) return;
            }
            // no rig: the body spindle carries the skin and the prisms together (a shapeshifter's body), so moving it
            // moves the whole creature as one
            var spindle = GetComponentInChildren<Spindle>(true);
            if (spindle && spindle.transform != transform) _model = spindle.transform;
            else
            {
                var r = GetComponentInChildren<Renderer>();
                _model = r && r.transform != transform ? r.transform : (transform.childCount > 0 ? transform.GetChild(0) : null);
            }
            if (_model && !_model.parent) _model = null;
        }
    }
}
