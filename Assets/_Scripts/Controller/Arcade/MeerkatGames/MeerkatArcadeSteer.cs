using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The one AI hook the Meerkat's arcade games (Sentry, Warren, Cave-in, Undermine; MEERKAT_GAMES.md) share: it tells each AI
    /// Meerkat WHERE to go, and nothing else. Server-only.
    ///
    /// <para><b>Steering only - the Meerkat's kit is untouched</b> (the LOCKED vessel rule). The hull's own autopilot
    /// (<c>MeerkatSolitonExecutor.Autopilot</c>) already plans a soliton toward whatever its <see cref="AIPilot"/> is
    /// steering for - it bends the reticle, squeezes LT and presses RT through the replicated press path - and
    /// <c>MeerkatSolitonKit</c> already turns Sentinel Mode on for an AI. So a mode only has to choose the point: this
    /// class gives every AI Meerkat on the roster an <see cref="AIPilot.SetExternalTargetProvider"/> that returns its
    /// seat's <see cref="Seat.Steer"/>, and asks the mode's <see cref="Picker"/> for a new one every
    /// <c>retargetSeconds</c> of that seat's AI level. It presses nothing; each mode's generator fails if its picker
    /// or this class ever writes an input.</para>
    ///
    /// <para><b>Difficulty is the seat's AI level, never the intensity</b> (<c>AIDifficulty.cs</c>): every ladder a
    /// picker reads is indexed by <see cref="Seat.Level"/> through <see cref="Rung"/>.</para>
    /// </summary>
    public sealed class MeerkatArcadeSteer
    {
        /// <summary>One AI Meerkat and what it is steering for.</summary>
        public sealed class Seat
        {
            public IPlayer Player;
            /// <summary>The seat's AI level, 1 Easy - 4 Legendary (<see cref="GameDataSO.AIDifficultyFor"/>).</summary>
            public int Level;
            public IVesselStatus Status;
            public AIPilot Autopilot;
            public System.Random Rng;
            /// <summary>The point the autopilot steers for (and so plans its solitons toward).</summary>
            public Vector3 Steer;
            public float NextRetargetAt;
            /// <summary>A mode's own per-seat memory (Cave-in: the plate it is mining and the one it fires at).</summary>
            public int StateA = -1, StateB = -1;
        }

        /// <summary>A mode's choice of where a seat goes next.</summary>
        public delegate Vector3 Picker(Seat seat, Transform self);

        readonly List<Seat> _seats = new();
        GameDataSO _gameData;
        Picker _pick;
        Func<Seat, float> _retargetSeconds;

        public bool IsArmed => _seats.Count > 0;
        public IReadOnlyList<Seat> Seats => _seats;

        /// <summary>
        /// Arms every AI Meerkat on the roster. <paramref name="salt"/> seeds each seat's own random stream (the mode's
        /// <c>GameModes</c> id), so two modes never share a stream and a rematch replays the same choices.
        /// </summary>
        public void Arm(GameDataSO gameData, int salt, Vector3 start, Picker pick, Func<Seat, float> retargetSeconds)
        {
            Disarm();
            if (gameData == null || pick == null) return;
            _gameData = gameData;
            _pick = pick;
            _retargetSeconds = retargetSeconds;

            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var p = players[i];
                if (p == null || !p.IsInitializedAsAI) continue;
                var status = p.Vessel?.VesselStatus;
                if (status == null || !status.Transform) continue;
                // TryGetComponent, not VesselStatus.AIPilot: that getter ADDS an autopilot to a hull without one.
                var autopilot = status is Component c && c && c.TryGetComponent(out AIPilot ai) ? ai : null;
                if (autopilot == null) continue;
                // The cards seat only Meerkats; anything else keeps the platform's own steering.
                if (!status.Transform.GetComponentInChildren<MeerkatSolitonExecutor>(true)) continue;

                var seat = new Seat
                {
                    Player = p,
                    Level = (int)gameData.AIDifficultyFor(p),
                    Status = status,
                    Autopilot = autopilot,
                    Rng = new System.Random(unchecked((int)p.PlayerNetId * 7919 + salt)),
                    Steer = start,
                };
                _seats.Add(seat);
                var captured = seat;
                autopilot.SetExternalTargetProvider(() => captured.Steer);
            }
        }

        /// <summary>Hands every autopilot back to the platform's own steering. Safe to call twice.</summary>
        public void Disarm()
        {
            for (int i = 0; i < _seats.Count; i++)
                if (_seats[i].Autopilot) _seats[i].Autopilot.ClearExternalTargetProvider();
            _seats.Clear();
        }

        public void Tick()
        {
            if (_pick == null) return;
            float now = Time.time;
            for (int i = 0; i < _seats.Count; i++)
            {
                var s = _seats[i];
                var self = s.Player?.Vessel?.Transform;
                if (!self || !s.Autopilot || !s.Autopilot.AutoPilotEnabled) continue;
                if (now < s.NextRetargetAt) continue;
                s.NextRetargetAt = now + Mathf.Max(0.1f, _retargetSeconds != null ? _retargetSeconds(s) : 1f);
                s.Steer = _pick(s, self);
            }
        }

        // ------------------------------------------------------------------ shared answers a picker asks

        /// <summary>The rung for AI level <paramref name="level"/> (1 Easy - 4 Legendary, clamped) of a ladder.</summary>
        public static float Rung(float[] ladder, int level)
        {
            if (ladder == null || ladder.Length == 0) return 0f;
            return ladder[Mathf.Clamp(level - 1, 0, ladder.Length - 1)];
        }

        /// <summary>
        /// The nearest rival pilot (another domain, with a hull) within <paramref name="range"/> of
        /// <paramref name="from"/>, or null. A human rival counts as <paramref name="humanFocus"/> times nearer.
        /// </summary>
        public IPlayer NearestRival(Seat seat, Vector3 from, float range, float humanFocus = 1f)
        {
            IPlayer best = null;
            float bestCost = float.MaxValue;
            var players = _gameData != null ? _gameData.Players : null;
            if (players == null) return null;
            for (int i = 0; i < players.Count; i++)
            {
                var c = players[i];
                if (c == null || ReferenceEquals(c, seat.Player) || c.Domain == seat.Player.Domain) continue;
                var tf = c.Vessel?.Transform;
                if (!tf) continue;
                float d = Vector3.Distance(tf.position, from);
                if (d > range) continue;
                float cost = c.IsInitializedAsAI ? d : d / Mathf.Max(1f, humanFocus);
                if (cost >= bestCost) continue;
                bestCost = cost;
                best = c;
            }
            return best;
        }

        /// <summary>Where <paramref name="rival"/> will be <paramref name="seconds"/> from now on its own course.</summary>
        public static Vector3 Led(IPlayer rival, float seconds)
        {
            var tf = rival?.Vessel?.Transform;
            if (!tf) return Vector3.zero;
            var status = rival.Vessel.VesselStatus;
            return tf.position + (status != null ? status.Course * status.Speed * seconds : Vector3.zero);
        }

        /// <summary>The nearest live OMNI crystal to <paramref name="from"/>, or null (elemental crystals are skipped).</summary>
        public static Vector3? NearestOmniCrystal(Vector3 from)
        {
            Vector3? best = null;
            float bestSqr = float.MaxValue;
            var active = Crystal.Active;
            for (int i = 0; i < active.Count; i++)
            {
                var c = active[i];
                if (!c || c.IsEmbedded || c.crystalProperties.IsElemental) continue;
                float d = (c.transform.position - from).sqrMagnitude;
                if (d >= bestSqr) continue;
                bestSqr = d;
                best = c.transform.position;
            }
            return best;
        }

        /// <summary>
        /// A fresh point in open space round <paramref name="centre"/>, between <paramref name="inner"/> and
        /// <paramref name="outer"/> u out, in a random direction from the seat's own stream: where a builder lays trail
        /// and exit portals that nobody has raided yet.
        /// </summary>
        public static Vector3 OpenSpacePoint(Seat seat, Vector3 centre, float inner, float outer, Vector3 fallbackDir)
        {
            var dir = new Vector3((float)(seat.Rng.NextDouble() * 2 - 1), (float)(seat.Rng.NextDouble() * 2 - 1),
                                  (float)(seat.Rng.NextDouble() * 2 - 1));
            if (dir.sqrMagnitude < 1e-6f) dir = fallbackDir.sqrMagnitude > 1e-6f ? fallbackDir : Vector3.forward;
            outer = Mathf.Max(inner + 1f, outer);
            return centre + dir.normalized * Mathf.Lerp(inner, outer, (float)seat.Rng.NextDouble());
        }

        /// <summary>One breakable plate's face in world space: its centre, its axis, two in-plane axes and its radius.</summary>
        public readonly struct Plate
        {
            public readonly Vector3 Centre, Axis, U, W;
            public readonly float Radius;

            public Plate(Vector3 centre, Vector3 axis, Vector3 u, Vector3 w, float radius)
            {
                Centre = centre;
                Axis = axis;
                U = u;
                W = w;
                Radius = radius;
            }
        }

        /// <summary>
        /// Every breakable plate of a Shatterplane environment in world space, a stack's plates one by one, into
        /// <paramref name="into"/> (cleared first). The super-shielded screens are skipped: they never break and a
        /// soliton never moves them. With no environment (a bare cell) the list stays empty.
        /// </summary>
        public static void CollectPlates(SpawnableShatterplane env, List<Plate> into)
        {
            into.Clear();
            if (!env) return;
            var structures = new List<ShatterplanePlates.Structure>();
            env.CollectStructures(structures);
            float front = env.FrontOffset;
            int plates = env.PlatesPerStack;
            float radius = env.PlateWorldRadius;
            var tf = env.transform;
            for (int i = 0; i < structures.Count; i++)
            {
                var st = structures[i];
                if (st.Screen) continue;
                var axis = tf.TransformDirection(st.N).normalized;
                var u = tf.TransformDirection(st.U).normalized;
                var w = tf.TransformDirection(st.W).normalized;
                for (int p = 0; p < plates; p++)
                    into.Add(new Plate(tf.TransformPoint(st.Centre + st.N * (front - p * env.ShelfGap)), axis, u, w,
                                       radius));
            }
        }

        /// <summary>The nearest plate to <paramref name="from"/> other than <paramref name="skip"/>, or -1 for none.</summary>
        public static int NearestPlate(IReadOnlyList<Plate> plates, int skip, Vector3 from)
        {
            int best = -1;
            float bestSqr = float.MaxValue;
            for (int i = 0; i < plates.Count; i++)
            {
                if (i == skip && plates.Count > 1) continue;
                float d = (plates[i].Centre - from).sqrMagnitude;
                if (d >= bestSqr) continue;
                bestSqr = d;
                best = i;
            }
            return best;
        }

        /// <summary>
        /// The plate within <paramref name="range"/> of <paramref name="from"/> that lies most nearly on the way to
        /// <paramref name="target"/> and nearer than it (within 60 degrees), or -1. A soliton formed on this side of it
        /// swallows its prisms and fires them out of the far side toward <paramref name="target"/>.
        /// </summary>
        public static int PlateToward(IReadOnlyList<Plate> plates, Vector3 from, Vector3 target, float range)
        {
            var way = target - from;
            float reach = way.magnitude;
            if (reach < 1e-3f) return -1;
            way /= reach;
            int best = -1;
            float bestCos = 0.5f;
            for (int i = 0; i < plates.Count; i++)
            {
                var to = plates[i].Centre - from;
                float d = to.magnitude;
                if (d < 1e-3f || d > range || d >= reach) continue;
                float cos = Vector3.Dot(to / d, way);
                if (cos <= bestCos) continue;
                bestCos = cos;
                best = i;
            }
            return best;
        }

        /// <summary>A point on <paramref name="plate"/>'s face, up to <paramref name="spread"/> of its radius from the
        /// centre, from the seat's own stream: a soliton formed against it swallows it.</summary>
        public static Vector3 PointOnFace(Seat seat, in Plate plate, float spread)
        {
            float r = plate.Radius * spread * Mathf.Sqrt((float)seat.Rng.NextDouble());
            float a = (float)(seat.Rng.NextDouble() * Mathf.PI * 2.0);
            return plate.Centre + (plate.U * Mathf.Cos(a) + plate.W * Mathf.Sin(a)) * r;
        }

        /// <summary>A point off <paramref name="at"/> by up to <paramref name="error"/> u in a random direction.</summary>
        public static Vector3 Jitter(Seat seat, Vector3 at, float error)
        {
            if (error <= 0f) return at;
            var d = new Vector3((float)(seat.Rng.NextDouble() * 2 - 1), (float)(seat.Rng.NextDouble() * 2 - 1),
                                (float)(seat.Rng.NextDouble() * 2 - 1));
            return at + (d.sqrMagnitude > 1e-6f ? d.normalized : Vector3.right) * (error * (float)seat.Rng.NextDouble());
        }
    }
}
