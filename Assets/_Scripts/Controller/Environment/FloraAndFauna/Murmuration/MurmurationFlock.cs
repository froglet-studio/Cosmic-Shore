using System.Collections.Generic;
using CosmicShore.Utility;
using Unity.Profiling;
using UnityEngine;
using SVector3 = System.Numerics.Vector3;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Unity glue of one MURMURATION flock (Docs/MURMURATION_FAUNA.md): every creature whose species data is one
    /// <see cref="MurmurationDataSO"/> flies as one flock, steered by its rule in a <see cref="MurmurationCore"/>.
    ///
    /// <para>A member asks for its velocity each frame from <see cref="LightFauna"/>'s swim (<see cref="TrySwim"/>); the
    /// first ask in a frame steps the flock. The core reads every member's REAL position before a step, so a member that
    /// stopped to feed, or that a rider took, is where it is; one that has not asked for a second (possessed, leashed,
    /// dead) leaves the flock until it asks again. Behaviour only: the flock never spawns, feeds or kills a creature.
    /// The flock runs on the peer that simulates its creatures (a puppet never swims locally).</para>
    ///
    /// <para>The sim frame is the flock's ROOST: world = roost + sim * UnitScale, world axes. The roost is where the flock
    /// first gathered and drifts slowly round the cell along its band (<see cref="MurmurationDataSO.RoostDrift"/>), so the
    /// flock passes over the garden and its members feed as they go.</para>
    /// </summary>
    public sealed class MurmurationFlock
    {
        static readonly Dictionary<MurmurationDataSO, MurmurationFlock> s_flocks = new();
        static readonly Collider[] s_overlap = new Collider[64];
        static readonly HashSet<IVesselStatus> s_seen = new();
        static readonly ProfilerMarker s_pmStep = new("Fauna.Murmuration.Step");

        /// <summary>A member that has not asked for this long (seconds) leaves the flock until it asks again.</summary>
        const float LeaveAfter = 1f;
        /// <summary>At most this many lab steps a frame (a hitch is not caught up all at once).</summary>
        const int MostStepsAFrame = 3;

        readonly MurmurationDataSO _data;
        readonly MurmurationCore _core;
        readonly Dictionary<LightFauna, int> _slot = new();
        readonly List<LightFauna> _members = new();
        /// <summary>When each core slot's member last asked (Time.time).</summary>
        float[] _askedAt = new float[32];
        readonly MurmurationThreat[] _threats = new MurmurationThreat[8];
        int _threatCount;
        int _frame = -1;
        float _accum;
        Vector3 _roost;
        bool _hasRoost;

        MurmurationFlock(MurmurationDataSO data)
        {
            _data = data;
            _core = new MurmurationCore(data.Flock, data.GetInstanceID());
        }

        /// <summary>The flock <paramref name="data"/>'s creatures fly in, or null when none has asked yet.</summary>
        public static MurmurationFlock Of(MurmurationDataSO data) => data && s_flocks.TryGetValue(data, out var f) ? f : null;

        /// <summary>The core (read-only use: a debug view, a test).</summary>
        public MurmurationCore Core => _core;

        /// <summary>The flock's roost (world): the origin of its sim frame.</summary>
        public Vector3 Roost => _roost;

        /// <summary>
        /// The velocity <paramref name="member"/> swims at this frame (world units a second): its flock's wish, followed
        /// from <paramref name="current"/> at the species' agility. False when the flock has nothing to say (no data).
        /// </summary>
        public static bool TrySwim(LightFauna member, MurmurationDataSO data, Vector3 cellCentre, Vector3 current, float dt,
                                   out Vector3 velocity)
        {
            velocity = current;
            if (!member || !data || dt <= 0f) return false;
            if (!s_flocks.TryGetValue(data, out var flock))
            {
                PruneDeadFlocks();
                s_flocks[data] = flock = new MurmurationFlock(data);
            }
            return flock.Swim(member, cellCentre, current, dt, out velocity);
        }

        /// <summary>A flock whose every member is gone (a scene unloaded) is dropped when the next one is made.</summary>
        static void PruneDeadFlocks()
        {
            List<MurmurationDataSO> dead = null;
            foreach (var kv in s_flocks)
            {
                bool any = false;
                foreach (var m in kv.Value._members) if (m) { any = true; break; }
                if (!any || !kv.Key) (dead ??= new List<MurmurationDataSO>()).Add(kv.Key);
            }
            if (dead != null) foreach (var k in dead) s_flocks.Remove(k);
        }

        bool Swim(LightFauna member, Vector3 cellCentre, Vector3 current, float dt, out Vector3 velocity)
        {
            float unit = _data.UnitScale, time = _data.TimeScale;
            if (!_hasRoost)
            {
                _roost = member.transform.position;
                _hasRoost = true;
            }
            if (_frame != Time.frameCount)
            {
                _frame = Time.frameCount;
                Tick(cellCentre, dt);
            }
            if (!_slot.TryGetValue(member, out int slot))
            {
                slot = _core.Add(ToSim(member.transform.position), ToSim(current, true));
                _slot[member] = slot;
                _members.Add(member);
            }
            if (slot >= _askedAt.Length) System.Array.Resize(ref _askedAt, Mathf.Max(slot + 1, _askedAt.Length * 2));
            _askedAt[slot] = Time.time;
            var v = _core.Vel[slot];
            var wish = new Vector3(v.X, v.Y, v.Z) * (unit * time);
            velocity = Vector3.Lerp(current, wish, 1f - Mathf.Exp(-_data.Agility * dt));
            return true;
        }

        void Tick(Vector3 cellCentre, float dt)
        {
            using var _ = s_pmStep.Auto();

            // members that are gone, dying or no longer asking leave the flock
            for (int i = _members.Count - 1; i >= 0; i--)
            {
                var m = _members[i];
                int slot = _slot.TryGetValue(m, out int s) ? s : -1;
                if (m && !m.IsDying && slot >= 0 && Time.time - _askedAt[slot] <= LeaveAfter) continue;
                if (slot >= 0) _core.Remove(slot);
                _slot.Remove(m);
                _members.RemoveAt(i);
            }

            // the roost drifts round the cell along its band (about the cell's up, at the roost's own radius)
            var arm = _roost - cellCentre;
            float radius = arm.magnitude;
            if (_data.RoostDrift > 0f && radius > 1f)
            {
                float degrees = _data.RoostDrift / radius * dt * Mathf.Rad2Deg;
                var shifted = cellCentre + Quaternion.AngleAxis(degrees, Vector3.up) * arm;
                Shift(shifted - _roost);
                _roost = shifted;
            }

            _accum += dt * _data.TimeScale;
            float step = Mathf.Max(1e-3f, _data.Flock.Dt);
            int steps = 0;
            while (_accum >= step && steps < MostStepsAFrame)
            {
                _accum -= step;
                steps++;
                // every member where it really is (a member that stopped to feed has not flown the flock's wish)
                foreach (var kv in _slot)
                    if (kv.Key) _core.Pos[kv.Value] = ToSim(kv.Key.transform.position);
                if (_data.ReactsToVessels) SenseVessels();
                else _threatCount = 0;
                _core.Step(new System.ReadOnlySpan<MurmurationThreat>(_threats, 0, _threatCount));
            }
            if (steps == MostStepsAFrame) _accum = 0f;
        }

        /// <summary>The roost moved by <paramref name="d"/> (world): the sim frame moves with it, members stay put.</summary>
        void Shift(Vector3 d)
        {
            var s = ToSim(d, true);
            foreach (var kv in _slot) _core.Pos[kv.Value] -= s;
        }

        void SenseVessels()
        {
            _threatCount = 0;
            s_seen.Clear();
            var c = _core.Centre();
            Vector3 centre = _roost + new Vector3(c.X, c.Y, c.Z) * _data.UnitScale;
            float radius = _data.Flock.SenseR * _data.UnitScale + _data.VesselRadius;
            int hits = Physics.OverlapSphereNonAlloc(centre, radius, s_overlap, Fauna.VesselSenseMask);
            float toSimVel = 1f / Mathf.Max(1e-3f, _data.UnitScale * _data.TimeScale);
            for (int h = 0; h < hits && _threatCount < _threats.Length; h++)
            {
                var col = s_overlap[h];
                if (!col) continue;
                if (!col.TryGetComponent(out IVesselStatus status))
                    status = col.GetComponentInParent<IVesselStatus>();
                if (status == null || status is not Component comp || !comp || !s_seen.Add(status)) continue;
                var v = status.Course * status.Speed * toSimVel;
                _threats[_threatCount++] = new MurmurationThreat
                {
                    C = ToSim(comp.transform.position),
                    V = new SVector3(v.x, v.y, v.z),
                    R = _data.VesselRadius / _data.UnitScale,
                };
            }
        }

        SVector3 ToSim(Vector3 world, bool direction = false)
        {
            var d = direction ? world : world - _roost;
            float k = 1f / _data.UnitScale;
            return new SVector3(d.x * k, d.y * k, d.z * k);
        }
    }
}
