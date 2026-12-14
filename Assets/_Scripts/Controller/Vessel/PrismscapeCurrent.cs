using System;
using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Urchin's 3D ride: GUIDED FLIGHT through a volume prismscape (quasicrystal, nested gyroid). Garrett
    /// 2026-12-13: "volumes are closer to flying but with a feeling like the quasicrystal or other network is helping
    /// guide you subtly." Ported from the Urchin Controls Lab (<c>guideOf</c> / <c>volField</c> / <c>volStep</c>).
    ///
    /// You keep flying, forward and in reverse. Each prism offers the network a LINE (a strut: one axis 3x its next),
    /// a PLANE (a plate: thin), or, for a blob, the bonds to its nearest neighbours. When your course is within
    /// <see cref="coneDegrees"/> of what the prisms around you offer, the network turns you onto it - slower than you
    /// can turn yourself, and less the harder you push the stick - and eases you into a lane beside it. Speed is the
    /// reward: the more a line carries you, the nearer your speed comes to the terrain's
    /// (<see cref="PrismscapeRideMath.GuidedSpeedFactor"/>).
    ///
    /// A plain class owned by <see cref="GunVesselTransformer"/>; it hands back the turn and the lane nudge.
    /// </summary>
    [Serializable]
    public class PrismscapeCurrent
    {
        [Tooltip("Speed (u/s) the network carries you at on your own volume, at full guidance. Lab round 4: 112.")]
        [SerializeField] float ownTerrainSpeed = 112f;
        [Tooltip("Speed (u/s) at full guidance on anyone else's volume.")]
        [SerializeField] float rivalTerrainSpeed = 20f;
        [Tooltip("The network only guides a course already within this many degrees of a line or plane it offers.")]
        [SerializeField] float coneDegrees = 30f;
        [Tooltip("Degrees per second the network turns you at full guidance (raised with speed, so its path keeps " +
                 "its shape). Your own turn rate is faster, so you can always fly out.")]
        [SerializeField] float guideRate = 70f;
        [Tooltip("How much a full stick quiets the guidance (1 = it lets go entirely while you steer).")]
        [Range(0f, 1f)] [SerializeField] float stickYield = 0.8f;
        [Tooltip("The lane (u) the network eases you into beside a strut, or above a plate.")]
        [SerializeField] float laneDistance = 3f;
        [Tooltip("How fast you are eased into the lane (1/s) at full guidance.")]
        [SerializeField] float laneRate = 0.8f;
        [Tooltip("How fast the guidance follows the network as you move through it (1/s).")]
        [SerializeField] float smoothing = 6f;
        [Tooltip("The network's reach, in multiples of the scape's scale (the larger of a prism and two gaps).")]
        [SerializeField] float reach = 1.4f;
        [Tooltip("Seconds with no prism of the volume in reach before the ride lets go.")]
        [SerializeField] float letGoAfter = 0.35f;

        [Tooltip("How fast (1/s) the hull rolls about its own forward to keep its up square to the line the network " +
                 "guides along - a rail's roll, in a volume - at full guidance. 0 = off.")]
        [SerializeField] float rollAlignRate = 4f;

        [Tooltip("Degrees the nose must be off the guided line for the roll alignment to work at full rate.")]
        [Range(1f, 90f)] [SerializeField] float rollAlignFullAt = 20f;

        int _rollSide = 1;

        object _scape;
        float _reach, _spacing, _out;
        Vector3 _guide;
        bool _hasGuide;

        /// <summary>How strongly the network carries you right now, 0..1.</summary>
        public float Guidance { get; private set; }

        /// <summary>True while a volume ride is on.</summary>
        public bool Active => _active;
        bool _active;

        /// <summary>The scape being flown through.</summary>
        public object Scape => _scape;

        static readonly List<Prism> s_query = new(256);
        static readonly List<Prism> s_bondQuery = new(64);
        Dictionary<Prism, Vector3[]> _bonds = new();

        // A copy made by CopyFrom shares its original's bond cache and must never clear it.
        bool _sharesBonds;

        /// <summary>Enter (or, from another prism of the same volume, keep) the ride.</summary>
        public void Enter(Prism prism)
        {
            object key = PrismscapeScape.KeyOf(prism);
            if (_active && ReferenceEquals(key, _scape)) { _out = 0f; return; }
            var scale = PrismscapeScape.Measure(prism);
            _scape = key;
            _active = true;
            _reach = scale.Reach(reach);
            _spacing = scale.Spacing;
            _out = 0f;
            _hasGuide = false;
            Guidance = 0f;
            _bonds.Clear();
        }

        public void Leave()
        {
            _scape = null;
            _active = false;
            _hasGuide = false;
            Guidance = 0f;
            if (!_sharesBonds) _bonds.Clear();
        }

        /// <summary>
        /// Become a copy of <paramref name="other"/>, tuning and guidance alike, so <see cref="Step"/> on this one
        /// predicts the other's flight without touching it (the Urchin's path light). The bond cache is shared, not
        /// copied: bonds are facts about the prisms, and this copy never clears them. Every field, so a field added
        /// to the current must be added here.
        /// </summary>
        public void CopyFrom(PrismscapeCurrent other)
        {
            ownTerrainSpeed = other.ownTerrainSpeed;
            rivalTerrainSpeed = other.rivalTerrainSpeed;
            coneDegrees = other.coneDegrees;
            guideRate = other.guideRate;
            stickYield = other.stickYield;
            laneDistance = other.laneDistance;
            laneRate = other.laneRate;
            smoothing = other.smoothing;
            reach = other.reach;
            letGoAfter = other.letGoAfter;
            rollAlignRate = other.rollAlignRate;
            rollAlignFullAt = other.rollAlignFullAt;

            _rollSide = other._rollSide;
            _scape = other._scape;
            _reach = other._reach;
            _spacing = other._spacing;
            _out = other._out;
            _guide = other._guide;
            _hasGuide = other._hasGuide;
            Guidance = other.Guidance;
            _active = other._active;
            _bonds = other._bonds;
            _sharesBonds = true;
        }

        /// <summary>The scape's prism spacing (u): how far apart its prisms stand.</summary>
        public float Spacing => _spacing;

        /// <summary>
        /// This frame's roll (radians, about <paramref name="forward"/>) that keeps the hull's up square to the line the
        /// network is guiding along - the 1D rail's rule (<see cref="PrismscapeRideMath.RollToClearRadians"/>), scaled
        /// by how strongly the network carries you.
        /// </summary>
        public float RollToClear(Vector3 forward, Vector3 up, float dt)
        {
            if (!_active || !_hasGuide || rollAlignRate <= 0f || Guidance <= 1e-3f) return 0f;
            return PrismscapeRideMath.RollToClearRadians(forward, up, _guide, rollAlignRate * Guidance, rollAlignFullAt,
                                                         dt, ref _rollSide);
        }

        /// <summary>The terrain speed at full guidance.</summary>
        public float TerrainSpeed(bool owned) => owned ? ownTerrainSpeed : rivalTerrainSpeed;

        /// <summary>
        /// One frame. <paramref name="course"/> is the way you are moving (the nose, or its reverse when backing).
        /// Returns false when the ride let go. <paramref name="turn"/> is the rotation to put on the commanded
        /// attitude; <paramref name="nudge"/> the lane step to add to the position.
        /// </summary>
        /// <param name="speedRatio">|speed| / flight top speed; guidance turns harder above 1.</param>
        /// <param name="stick">Largest stick deflection, 0..1.</param>
        public bool Step(float dt, Vector3 position, Vector3 course, float speed, float speedRatio, float stick,
                         out Quaternion turn, out Vector3 nudge)
        {
            turn = Quaternion.identity;
            nudge = Vector3.zero;
            if (!_active) return false;

            Field(position, course, out Vector3 T, out float s, out Vector3 lane, out float near);
            float k = 1f - Mathf.Exp(-smoothing * dt);
            Guidance += (s - Guidance) * k;
            if (T != Vector3.zero)
            {
                _guide = _hasGuide && Vector3.Dot(_guide, T) > 0f ? Vector3.Lerp(_guide, T, k).normalized : T;
                _hasGuide = true;
            }

            float ks = Mathf.Max(1f, speedRatio);
            if (Mathf.Abs(speed) > 1f && _hasGuide && Guidance > 1e-3f)
            {
                float give = 1f - stickYield * Mathf.Clamp01(stick);
                float ang = Vector3.Angle(course, _guide);
                float step = Mathf.Min(ang, guideRate * ks * Guidance * give * dt);
                if (ang > 1e-3f && step > 0f)
                    turn = Quaternion.Slerp(Quaternion.identity, Quaternion.FromToRotation(course, _guide), step / ang);
                float L = lane.magnitude;
                Vector3 lc = L > 6f ? lane * (6f / L) : lane;
                nudge = lc * (1f - Mathf.Exp(-laneRate * ks * Guidance * dt));
            }

            if (near <= 0f)
            {
                _out += dt;
                if (_out > letGoAfter) { Leave(); return false; }
            }
            else _out = 0f;
            return true;
        }

        void Field(Vector3 p, Vector3 m, out Vector3 dir, out float strength, out Vector3 lane, out float near)
        {
            dir = Vector3.zero;
            strength = 0f;
            lane = Vector3.zero;
            near = 0f;
            var index = PrismSpatialIndex.Instance;
            if (!index || !index.IsAvailable || _reach <= 0f) return;

            float coneCos = Mathf.Cos(coneDegrees * Mathf.Deg2Rad);
            Vector3 T = Vector3.zero, laneSum = Vector3.zero;
            float sw = 0f, nearSum = 0f;
            index.QuerySphere(p, _reach, s_query);
            for (int i = 0; i < s_query.Count; i++)
            {
                var pr = s_query[i];
                if (!PrismscapeScape.InScape(pr, _scape)) continue;
                Vector3 off = p - pr.transform.position;
                float d = off.magnitude;
                float q = 1f - (d / _reach) * (d / _reach);
                if (q <= 0f) continue;
                nearSum += q * q;

                var t = pr.transform;
                var shape = PrismscapeRideMath.ClassifyGuide(pr.TargetScale, out int axisIndex);
                if (shape == PrismscapeRideMath.GuideShape.Plane)
                {
                    Vector3 a = Axis(t, axisIndex);
                    Vector3 along = Vector3.ProjectOnPlane(m, a);
                    float al = along.magnitude;
                    if (al > 1e-6f) Take(along / al, al, a * Vector3.Dot(off, a), d);
                }
                else if (shape == PrismscapeRideMath.GuideShape.Line)
                {
                    TakeLine(Axis(t, axisIndex), off, d);
                }
                else
                {
                    var bonds = BondsOf(pr);
                    for (int b = 0; b < bonds.Length; b++) TakeLine(bonds[b], off, d);
                }
            }

            near = nearSum;
            if (sw <= 0f) return;
            float coherence = T.magnitude / sw;
            strength = coherence * (1f - Mathf.Exp(-sw / 0.5f));
            if (T.sqrMagnitude > 1e-12f) dir = T.normalized;
            lane = laneSum / sw;

            void TakeLine(Vector3 lineAxis, Vector3 fromPrism, float dist)
            {
                float c = Vector3.Dot(lineAxis, m);
                Take(c >= 0f ? lineAxis : -lineAxis, Mathf.Abs(c), Vector3.ProjectOnPlane(fromPrism, lineAxis), dist);
            }

            void Take(Vector3 offered, float alignment, Vector3 sideways, float dist)
            {
                float w = PrismscapeRideMath.GuideWeight(dist, _reach, alignment, coneCos);
                if (w <= 0f) return;
                T += offered * w;
                sw += w;
                float de = sideways.magnitude;
                if (de > 1e-4f) laneSum += sideways * (w * (laneDistance - de) / de);
            }
        }

        static Vector3 Axis(Transform t, int index) => index == 0 ? t.right : index == 1 ? t.up : t.forward;

        /// <summary>A blob's bonds: the distinct directions to its neighbours of the same scape within 1.5 gaps.
        /// Cached per prism for the ride (cleared on enter and leave).</summary>
        Vector3[] BondsOf(Prism pr)
        {
            if (_bonds.TryGetValue(pr, out var cached)) return cached;
            var bonds = new List<Vector3>(6);
            var index = PrismSpatialIndex.Instance;
            Vector3 c = pr.transform.position;
            index.QuerySphere(c, _spacing * 1.5f, s_bondQuery);
            for (int j = 0; j < s_bondQuery.Count; j++)
            {
                var other = s_bondQuery[j];
                if (other == pr || !PrismscapeScape.InScape(other, _scape)) continue;
                Vector3 d = other.transform.position - c;
                if (d.sqrMagnitude < 1e-6f) continue;
                d.Normalize();
                bool dup = false;
                for (int k = 0; k < bonds.Count && !dup; k++) dup = Mathf.Abs(Vector3.Dot(bonds[k], d)) > 0.95f;
                if (!dup) bonds.Add(d);
            }
            var arr = bonds.ToArray();
            _bonds[pr] = arr;
            return arr;
        }
    }
}
