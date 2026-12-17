using System;
using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Urchin's 2D ride: a MARBLE IN A HALF-PIPE (Garrett 2026-12-13: "surfaces should be fun to move around like a
    /// marble in a half pipe"). Ported from the Urchin Controls Lab (<c>hpField</c> / <c>hpStep</c>, rounds 3-4).
    ///
    /// <list type="bullet">
    /// <item>The floor is ONE smooth surface: a weighted blend of every prism of the scape near you (normal = their
    /// blended +Z, height = your blended height over their planes). Plates crossing it square-on, and sheets above you
    /// or far below you, fade out of it, so the floor never pops.</item>
    /// <item>"Down" is the floor you landed on. Speed is yours to keep: walls trade it for height and give it back.
    /// The push (RT) only works on level ground, never up a wall, so you PUMP. Too fast over a crest, or a wall too
    /// steep for your speed, and you leave the floor and fly a short arc back onto it.</item>
    /// <item>Steering is flying's: stick sideways turns your heading about the floor (and carves your momentum with
    /// it), stick up/down tilts your nose to look, never the roll.</item>
    /// <item>Speed is the reward: your own scape's top speed is far above flying's, and a faster top scales pull, push
    /// and grip so the same arcs are swung faster (<see cref="PrismscapeRideMath.HalfPipeForceScale"/>).</item>
    /// </list>
    ///
    /// A plain class owned by <see cref="GunVesselTransformer"/>; it writes nothing itself, it hands back the pose.
    /// </summary>
    [Serializable]
    public class PrismscapeHalfPipe
    {
        [Tooltip("Top speed (u/s) on your own scape. Lab round 4: 180 (BlockscapeFollower's 300 x 0.6).")]
        [SerializeField] float ownTopSpeed = 180f;
        [Tooltip("Top speed (u/s) on anyone else's scape.")]
        [SerializeField] float rivalTopSpeed = 20f;
        [Tooltip("The top speed the forces below are tuned at. Faster tops scale them by (top / this)^2.")]
        [SerializeField] float referenceSpeed = 90f;
        [Tooltip("Pull toward 'down' (u/s^2) at the reference speed.")]
        [SerializeField] float gravity = 60f;
        [Tooltip("The push (u/s^2) from a full trigger on level floor, at the reference speed. Nothing up a wall.")]
        [SerializeField] float thrust = 70f;
        [Tooltip("How much the floor can hold you to it (u/s^2) at the reference speed. Past it you leave the floor.")]
        [SerializeField] float grip = 300f;
        [Tooltip("Rolling drag (1/s). Higher settles the swing sooner.")]
        [SerializeField] float rollingDrag = 0.12f;
        [Tooltip("Share of a steering turn that also turns your momentum (1 = carve fully, 0 = only the nose turns).")]
        [Range(0f, 1f)] [SerializeField] float carve = 0.85f;
        [Tooltip("How fast the heading turns toward where you are actually rolling (1/s).")]
        [SerializeField] float faceTravel = 1.5f;
        [Tooltip("Ride height (u) over the blended floor.")]
        [SerializeField] float hover = 3f;
        [Tooltip("How fast the ride height closes (1/s), raised by the square root of the force scale so it keeps up at speed.")]
        [SerializeField] float hoverRate = 12f;
        [Tooltip("How fast the floor's normal follows the blend (1/s). High follows the curve tightly.")]
        [SerializeField] float floorSmoothing = 20f;
        [Tooltip("How fast 'down' re-centres onto the floor (1/s), only on gentle ground: on a wall it holds, " +
                 "so the wall gives your speed back.")]
        [SerializeField] float bowlForget = 0.4f;
        [Tooltip("The floor's reach, in multiples of the scape's scale (the larger of a prism and two gaps).")]
        [SerializeField] float floorReach = 1.2f;
        [Tooltip("Longest time in the air (s) before you are let go into free flight.")]
        [SerializeField] float maxAirTime = 3f;
        [Tooltip("Look up/down limit (degrees) while riding.")]
        [SerializeField] float lookLimit = 60f;

        // ---- ride state ----
        object _scape;
        float _reach;
        Vector3 _n = Vector3.up, _v, _head = Vector3.forward, _down = Vector3.down;
        float _look, _airTime;
        bool _air;

        /// <summary>The prism nearest the rider on the floor: the ground the payoff is paid on.</summary>
        public Prism Ground { get; private set; }

        /// <summary>The scape this ride is on (see <see cref="PrismscapeScape.KeyOf"/>).</summary>
        public object Scape => _scape;

        /// <summary>The floor's smoothed normal (up, away from the floor).</summary>
        public Vector3 FloorNormal => _n;

        /// <summary>The rider's velocity (u/s).</summary>
        public Vector3 Velocity => _v;

        public bool InAir => _air;

        static readonly List<Prism> s_query = new(128);

        /// <summary>Start the ride on <paramref name="prism"/> with the arrival velocity.</summary>
        public void Begin(Prism prism, Vector3 position, Quaternion attitude, Vector3 arrivalVelocity)
        {
            _scape = PrismscapeScape.KeyOf(prism);
            _reach = PrismscapeScape.Measure(prism).Reach(floorReach);
            Vector3 n0 = prism.transform.forward;
            if (Vector3.Dot(n0, position - prism.transform.position) < 0f) n0 = -n0;
            _n = Field(position, n0, out _, out var g) ? _fieldNormal : n0;
            Ground = g ? g : prism;

            Vector3 f = attitude * Vector3.forward;
            _head = Vector3.ProjectOnPlane(f, _n);
            if (_head.sqrMagnitude < 1e-6f) _head = Vector3.ProjectOnPlane(attitude * Vector3.up, _n);
            _head.Normalize();
            _v = Vector3.ProjectOnPlane(arrivalVelocity, _n);
            _down = -_n;
            _look = 0f;
            _air = false;
            _airTime = 0f;
        }

        /// <summary>
        /// Become a copy of <paramref name="other"/>, tuning and ride state alike, so <see cref="Step"/> on this one
        /// predicts the other's ride without touching it (the Urchin's path light). Every field, so a field added
        /// to the ride must be added here.
        /// </summary>
        public void CopyFrom(PrismscapeHalfPipe other)
        {
            ownTopSpeed = other.ownTopSpeed;
            rivalTopSpeed = other.rivalTopSpeed;
            referenceSpeed = other.referenceSpeed;
            gravity = other.gravity;
            thrust = other.thrust;
            grip = other.grip;
            rollingDrag = other.rollingDrag;
            carve = other.carve;
            faceTravel = other.faceTravel;
            hover = other.hover;
            hoverRate = other.hoverRate;
            floorSmoothing = other.floorSmoothing;
            bowlForget = other.bowlForget;
            floorReach = other.floorReach;
            maxAirTime = other.maxAirTime;
            lookLimit = other.lookLimit;

            _scape = other._scape;
            _reach = other._reach;
            _n = other._n;
            _v = other._v;
            _head = other._head;
            _down = other._down;
            _look = other._look;
            _airTime = other._airTime;
            _air = other._air;
            Ground = other.Ground;
            _fieldNormal = other._fieldNormal;
            _fieldGround = other._fieldGround;
        }

        public void End()
        {
            _scape = null;
            Ground = null;
        }

        /// <summary>What a frame of the ride did.</summary>
        public enum Outcome
        {
            Riding = 0,
            /// <summary>The ground prism changed: pay the payoff on <see cref="Ground"/>.</summary>
            Crossed = 1,
            /// <summary>Flown off the scape: the ride is over, fly on.</summary>
            FlewOff = 2,
        }

        /// <summary>
        /// One frame. Moves <paramref name="position"/>, returns the attitude to command in
        /// <paramref name="attitude"/>.
        /// </summary>
        /// <param name="stick">The left stick (x turns, y looks).</param>
        /// <param name="throttle">Signed throttle, deadband already applied (0 = coast).</param>
        /// <param name="owned">True when the ground is the rider's own.</param>
        /// <param name="yawRate">Degrees per second at full stick, the hull's own.</param>
        /// <param name="pitchRate">Degrees per second at full stick, the hull's own.</param>
        public Outcome Step(float dt, Vector2 stick, float throttle, bool owned, float yawRate, float pitchRate,
                            ref Vector3 position, out Quaternion attitude)
        {
            Outcome outcome = Outcome.Riding;
            float top = owned ? ownTopSpeed : rivalTopSpeed;
            float gs = PrismscapeRideMath.HalfPipeForceScale(top, referenceSpeed);
            float G = gravity * gs;

            // Steer like flying: sideways turns the heading about the floor and carves momentum with it.
            float yaw = stick.x * yawRate * dt;
            _head = (Quaternion.AngleAxis(yaw, _n) * _head).normalized;
            _v = Quaternion.AngleAxis(yaw * carve, _n) * _v;
            _look = Mathf.Clamp(_look - stick.y * pitchRate * dt, -lookLimit, lookLimit);

            if (_air)
            {
                _airTime += dt;
                _v += _down * (G * dt);
                position += _v * dt;
                if (Field(position, _n, out float h, out var g) && h <= hover + 0.75f && Vector3.Dot(_v, _fieldNormal) <= 0.5f)
                {
                    _air = false;
                    _n = _fieldNormal;
                    _v = Vector3.ProjectOnPlane(_v, _n);
                    Vector3 hd = Vector3.ProjectOnPlane(_head, _n);
                    if (hd.sqrMagnitude > 1e-6f) _head = hd.normalized;
                    if (g && g != Ground) { Ground = g; outcome = Outcome.Crossed; }
                }
                else if (_airTime > maxAirTime || (!g && _airTime > 0.3f && !NearScape(position, 3f * _reach)))
                {
                    Vector3 travel = _v.sqrMagnitude > 1f ? _v.normalized : _head;
                    attitude = Quaternion.LookRotation(travel, _n);
                    return Outcome.FlewOff;
                }
            }
            else if (!Field(position, _n, out _, out _))
            {
                // Past the rim: fly the arc, the floor will catch you or let you go.
                _air = true;
                _airTime = 0f;
            }
            else
            {
                // Carry the roll round the curve: velocity and heading turn WITH the floor, speed kept.
                Vector3 target = _fieldNormal;
                Quaternion toward = Quaternion.FromToRotation(_n, target);
                Vector3 nT = (Quaternion.Slerp(Quaternion.identity, toward, 1f - Mathf.Exp(-floorSmoothing * dt)) * _n).normalized;
                float turn = Vector3.Angle(_n, nT) * Mathf.Deg2Rad;
                bool convex = Vector3.Dot(nT - _n, _v) > 0f;
                Quaternion qn = Quaternion.FromToRotation(_n, nT);
                _v = qn * _v;
                _head = qn * _head;
                _n = nT;
                if (_fieldGround && _fieldGround != Ground) { Ground = _fieldGround; outcome = Outcome.Crossed; }

                // "Down" re-centres only on gentle ground; on a wall it holds, so the wall gives your speed back.
                float lv = Mathf.Clamp01(Vector3.Dot(_n, -_down));
                _down = Vector3.Lerp(_down, -_n, 1f - Mathf.Exp(-bowlForget * lv * lv * dt)).normalized;

                Vector3 a = _down * G;
                if (throttle != 0f)
                {
                    // The push is a pump, not a rocket: full on the floor, nothing on a wall, fading out toward top speed.
                    float along = Vector3.Dot(_v, _head) * Mathf.Sign(throttle);
                    float level = Mathf.Clamp01(Vector3.Dot(_n, -_down));
                    a += _head * (throttle * thrust * gs * level * Mathf.Clamp01(1f - along / Mathf.Max(1f, top)));
                }

                float pull = Vector3.Dot(a, _n);
                float need = (convex && dt > 0f ? _v.magnitude * turn / dt : 0f) + Mathf.Max(0f, pull);
                if (need > grip * gs && _v.magnitude > 2f)
                {
                    _air = true;
                    _airTime = 0f;
                }

                _v += Vector3.ProjectOnPlane(a, _n) * dt;
                _v = Vector3.ProjectOnPlane(_v * Mathf.Exp(-rollingDrag * dt), _n);

                float sp = _v.magnitude;
                if (sp > 4f && faceTravel > 0f)
                {
                    Vector3 vd = _v / sp;
                    Vector3 tg = Vector3.Dot(vd, _head) >= 0f ? vd : -vd;
                    _head = Quaternion.Slerp(Quaternion.identity, Quaternion.FromToRotation(_head, tg),
                                             1f - Mathf.Exp(-faceTravel * dt)) * _head;
                }
                Vector3 flat = Vector3.ProjectOnPlane(_head, _n);
                if (flat.sqrMagnitude > 1e-6f) _head = flat.normalized;

                position += _v * dt;
                if (Field(position, _n, out float h2, out _))
                    position += _n * ((hover - h2) * (1f - Mathf.Exp(-hoverRate * Mathf.Sqrt(gs) * dt)));
            }

            Vector3 right = Vector3.Cross(_n, _head);
            Vector3 nose = Quaternion.AngleAxis(_look, right) * _head;
            attitude = Quaternion.LookRotation(nose, _n);
            return outcome;
        }

        // The last Field() call's blended normal and nearest prism, so a caller reads them without a tuple.
        Vector3 _fieldNormal;
        Prism _fieldGround;

        /// <summary>
        /// The blended floor at <paramref name="p"/> (lab <c>hpField</c>): false when the scape offers no floor here.
        /// </summary>
        bool Field(Vector3 p, Vector3 nRef, out float height, out Prism nearest)
        {
            height = 0f;
            nearest = null;
            _fieldGround = null;
            var index = PrismSpatialIndex.Instance;
            if (!index || !index.IsAvailable || _reach <= 0f) return false;

            index.QuerySphere(p, _reach, s_query);
            Vector3 N = Vector3.zero;
            float H = 0f, W = 0f, best = float.MaxValue;
            for (int i = 0; i < s_query.Count; i++)
            {
                var pr = s_query[i];
                if (!PrismscapeScape.InScape(pr, _scape)) continue;
                Vector3 z = pr.transform.forward;
                float dz = Vector3.Dot(z, nRef);
                if (dz < 0f) z = -z;
                Vector3 off = p - pr.transform.position;
                float hh = Vector3.Dot(off, z);
                float d = off.magnitude;
                float wt = PrismscapeRideMath.FloorWeight(d, _reach, Mathf.Abs(dz), hh, hover);
                if (wt <= 0f) continue;
                N += z * wt;
                H += wt * hh;
                W += wt;
                if (d < best) { best = d; nearest = pr; }
            }
            if (W < 0.02f || N.sqrMagnitude < 1e-8f) return false;
            _fieldNormal = N.normalized;
            _fieldGround = nearest;
            height = H / W;
            return true;
        }

        bool NearScape(Vector3 p, float radius)
        {
            var index = PrismSpatialIndex.Instance;
            if (!index || !index.IsAvailable) return false;
            index.QuerySphere(p, radius, s_query);
            for (int i = 0; i < s_query.Count; i++)
                if (PrismscapeScape.InScape(s_query[i], _scape)) return true;
            return false;
        }
    }
}
