using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A second body a vessel threads race rings with, beside its hull. The Thresher's wrecking ball is the
    /// one shipped: Garrett, 2026-10-19, "the thresher should activate rings like in its racing game with
    /// either the vessel or the ball". Implemented by the vessel's own executor and found under the vessel,
    /// so a ring system never names a hull class.
    /// </summary>
    public interface IRingThreadProbe
    {
        /// <summary>Where the probe is now, and its EPOCH: a count that changes whenever the body is
        /// re-placed rather than moved (the ball re-seeded beside a respawned hull). A segment across an
        /// epoch change is a jump and threads nothing, the same rule as
        /// <see cref="VesselTransformer.TeleportCount"/>. False while there is no body to test.</summary>
        bool TryGetRingProbe(out Vector3 position, out int epoch);
    }

    /// <summary>
    /// A probe that also trips the Toybox's switches (<see cref="Toy"/>): the Thresher's ball, the flail (Garrett,
    /// 2026-10-20: "lets flip things so the wrasse does not activate toys, but the thresher flail does"). A separate opt-in,
    /// so a probe that only threads race rings (the Wrasse's kite) does not fire every toy it swings past.
    /// </summary>
    public interface ISwitchThreadProbe : IRingThreadProbe { }

    /// <summary>
    /// SEVERAL bodies a vessel threads race rings with, each on its own slot: the Orca's flown missiles, one a gunner seat
    /// (Garrett, 2026-12-09: "the guided missiles fired by the weapon seats could go through the rings so the orca doesn't
    /// have to slowly fly through them itself"). Each body is an <see cref="IRingThreadProbe"/> with an epoch of its own
    /// (a new missile is a re-seed, so the gap between the last one's burst and the next one's launch threads nothing).
    /// These bodies ADD to the hull: unlike the vessel's own second body they never stand in for it, so
    /// <see cref="RingThreadProbeSample.Live"/> does not count them (Wrasse Run's kite rule is about the kite alone).
    /// </summary>
    public interface IRingThreadProbeSet
    {
        /// <summary>The slots, fixed for the vessel's life; a slot answers false while it has no body in flight.</summary>
        System.Collections.Generic.IReadOnlyList<IRingThreadProbe> RingProbes { get; }
    }

    /// <summary>
    /// The longest step a hull may take between two samples and still be FLYING rather than jumping (a respawn, an
    /// eject). Every ring system that tests a segment against <c>maxPlausibleSpeed</c> asks here, so they agree.
    ///
    /// <para><b>Why the last TWO frames.</b> A ring system samples the hull in its own <c>Update</c>, and the hull
    /// moves in <c>VesselTransformer.Update</c>; Unity runs the two in no set order. When the ring system runs first,
    /// the step it sees is the move the hull made LAST frame, with last frame's delta time. Measured against this
    /// frame's delta alone, a long frame followed by a short one - what a low or uneven frame rate is made of -
    /// refused a real flight as a "hitch", and a boosting Manta flew through switch rings that never counted
    /// (Garrett, 2026-12-09). The larger of the two deltas covers the move whichever order ran.</para>
    /// </summary>
    public static class RingStepGuard
    {
        static int s_frame = -1;
        static float s_delta, s_previousDelta;

        /// <summary>The longest plausible step for a body no faster than <paramref name="maxSpeed"/> u/s, given this
        /// frame's and the previous frame's delta time: twice the distance at that speed over the longer frame, plus 5.</summary>
        public static float MaxStep(float maxSpeed, float delta, float previousDelta) =>
            maxSpeed * Mathf.Max(delta, previousDelta) * 2f + 5f;

        /// <summary><see cref="MaxStep(float, float, float)"/> for the current frame. The previous frame's delta is
        /// remembered here; when the previous frame was not seen (the first call of a turn) this frame's stands in,
        /// which is the guard as it was.</summary>
        public static float MaxStep(float maxSpeed)
        {
            int frame = Time.frameCount;
            if (frame != s_frame)
            {
                s_previousDelta = s_frame == frame - 1 ? s_delta : Time.deltaTime;
                s_delta = Time.deltaTime;
                s_frame = frame;
            }
            return MaxStep(maxSpeed, s_delta, s_previousDelta);
        }
    }

    /// <summary>
    /// One pilot's probe samples, held by each ring system beside its hull sample
    /// (<see cref="GateRaceController"/>, <see cref="CrystalRaceRing"/>, <see cref="ModePreviewGateCourse"/>): the
    /// vessel's own second body (<see cref="IRingThreadProbe"/>) and every slot of its <see cref="IRingThreadProbeSet"/>s.
    /// <see cref="Advance(IVessel, float)"/> is called once per frame for every pilot, whatever the hull test then does, so
    /// each body's next segment is always one frame long; <see cref="AnyCrossed{T}"/> then asks whether any of them flew
    /// through a ring.
    /// </summary>
    public sealed class RingThreadProbeSample
    {
        sealed class Body
        {
            public IRingThreadProbe Probe;
            public Vector3 Last, Prev;
            public int Epoch;
            public bool Has, Flew;

            public bool Advance(IRingThreadProbe probe, float maxStepSqr, out Vector3 prev, out Vector3 cur)
            {
                prev = cur = default;
                Flew = false;
                if (probe == null || probe is Object uo && !uo || !probe.TryGetRingProbe(out cur, out int epoch))
                {
                    Has = false;
                    return false;
                }

                Flew = Has && epoch == Epoch && (cur - Last).sqrMagnitude <= maxStepSqr;
                prev = Prev = Last;
                Last = cur;
                Epoch = epoch;
                Has = true;
                return Flew;
            }
        }

        object _owner;                                                    // the vessel (or set) the bodies were found on
        bool _resolved;
        Body _own;                                                       // the vessel's own second body, or null
        readonly System.Collections.Generic.List<Body> _bodies = new();   // _own first, then every set's slots
        readonly Body _inHand = new();                                    // the probe-in-hand overload's (the tests')

        /// <summary>Drop every last sample: the next frame seeds instead of testing.</summary>
        public void Forget()
        {
            foreach (var b in _bodies) b.Has = b.Flew = false;
            _inHand.Has = _inHand.Flew = false;
        }

        /// <summary>True when the last sample found the vessel's OWN second body live (the Thresher's ball, the Wrasse's
        /// kite): the vessel threads with it this frame. A set's bodies (the Orca's missiles) never count here.</summary>
        public bool Live => (_own?.Has ?? false) || _inHand.Has;

        /// <summary>
        /// Sample every body of <paramref name="vessel"/> and return how many flew a segment since the last frame (false
        /// for a body on its first sample, after its epoch changed, or for a step longer than <paramref name="maxStepSqr"/>
        /// allows: a respawn or a hitch is not a flight).
        /// </summary>
        public int Advance(IVessel vessel, float maxStepSqr)
        {
            if (!_resolved || !ReferenceEquals(vessel, _owner)) Resolve(vessel);
            return Step(maxStepSqr);
        }

        /// <summary>The same, for a set of bodies already in hand (the tests drive this one).</summary>
        public int Advance(IRingThreadProbeSet set, float maxStepSqr)
        {
            if (!_resolved || !ReferenceEquals(set, _owner))
            {
                Begin(set);
                AddSlots(set);
            }
            return Step(maxStepSqr);
        }

        int Step(float maxStepSqr)
        {
            int flown = 0;
            foreach (var b in _bodies)
                if (b.Advance(b.Probe, maxStepSqr, out _, out _)) flown++;
            return flown;
        }

        /// <summary>
        /// Did any body flown in the last <see cref="Advance(IVessel, float)"/> cross a ring? <paramref name="crossed"/> is
        /// the ring system's own test of one segment (pass a static lambda: <paramref name="state"/> carries what it needs,
        /// so nothing is allocated per frame).
        /// </summary>
        public bool AnyCrossed<T>(T state, System.Func<T, Vector3, Vector3, bool> crossed)
        {
            foreach (var b in _bodies)
                if (b.Flew && crossed(state, b.Prev, b.Last)) return true;
            return false;
        }

        /// <summary>The same as one body, for a probe already in hand (the tests drive this one).</summary>
        public bool Advance(IRingThreadProbe probe, float maxStepSqr, out Vector3 prev, out Vector3 cur) =>
            _inHand.Advance(probe, maxStepSqr, out prev, out cur);

        // A swapped or respawned hull is a new set of bodies: resolved once, a hull without any cached as none.
        void Resolve(IVessel vessel)
        {
            Begin(vessel);
            var t = vessel is { Transform: var tf } && tf ? tf : null;
            if (!t) return;
            var own = t.GetComponentInChildren<IRingThreadProbe>(true);
            if (own != null) _bodies.Add(_own = new Body { Probe = own });
            foreach (var set in t.GetComponentsInChildren<IRingThreadProbeSet>(true)) AddSlots(set);
        }

        void Begin(object owner)
        {
            _owner = owner;
            _resolved = true;
            _own = null;
            _bodies.Clear();
        }

        void AddSlots(IRingThreadProbeSet set)
        {
            var slots = set?.RingProbes;
            if (slots == null) return;
            for (int i = 0; i < slots.Count; i++)
                if (slots[i] != null) _bodies.Add(new Body { Probe = slots[i] });
        }
    }

    /// <summary>
    /// A probe body flown on ANOTHER machine, replayed where the rings are tested: the path it flew, in the world, played
    /// back one step a frame (a crew seat a person rides from another machine - the Wrasse's kite, <c>KiteNavigator</c>).
    /// The rings are static and the same on every machine, so the segment a ring tests is one the body really flew. The
    /// replay never runs ahead of what has arrived, keeps each step under the ring systems' own guard
    /// (<see cref="RingThreadProbeSample"/>'s max step), catches up at that speed when it falls behind, and moves the
    /// epoch on a re-seed or a jump, which therefore threads nothing.
    /// </summary>
    public sealed class RingProbeReplay
    {
        /// <summary>The ring systems refuse a step longer than maxPlausibleSpeed x dt x 2 + 5; 400 u/s is their default
        /// (GateRaceController, CrystalRaceRing). The replay keeps to 90% of it. Measured 2026-10-23: no shipped scene sets
        /// a guard below the default (five at 400, one at 600, four at 1400, one at 4600, one at 5200), so the replay is
        /// always inside it; a scene that lowers one below 400 would refuse the replay's steps.</summary>
        public const float PlausibleSpeed = 400f;
        /// <summary>A recorded step longer than this is the body being re-placed, not flying.</summary>
        public const float JumpDistance = 300f;
        /// <summary>The most points held; past it the oldest go (the body is then far ahead, and the jump re-seeds).</summary>
        public const int MaxQueued = 256;

        readonly System.Collections.Generic.Queue<Vector3> _path = new();
        int _sourceEpoch = int.MinValue, _frame = int.MinValue;
        Vector3 _at;
        bool _has;

        /// <summary>Where the replayed body is (valid while <see cref="Has"/>).</summary>
        public Vector3 Position => _at;
        /// <summary>True once the replay has a point to stand on.</summary>
        public bool Has => _has;
        /// <summary>Changes on every re-seed and every jump: a segment across it threads nothing.</summary>
        public int Epoch { get; private set; }
        /// <summary>Points received and not yet played.</summary>
        public int Queued => _path.Count;

        /// <summary>Start again with nothing (the body changed: a different rider, or the local one again).</summary>
        public void Reset()
        {
            _path.Clear();
            _has = false;
            _sourceEpoch = int.MinValue;
            Epoch++;
        }

        /// <summary>Points the body flew, in order. <paramref name="sourceEpoch"/> is the flying machine's own epoch: when it
        /// changes the body was seated afresh there, and the path starts again.</summary>
        public void Enqueue(int sourceEpoch, Vector3 point)
        {
            if (sourceEpoch != _sourceEpoch)
            {
                Reset();
                _sourceEpoch = sourceEpoch;
            }
            _path.Enqueue(point);
            while (_path.Count > MaxQueued) _path.Dequeue();
        }

        /// <summary>Play one frame (<paramref name="frame"/> is the frame count: a second call in one frame does
        /// nothing, so every ring system that samples the probe this frame sees the same point).</summary>
        public void Step(int frame, float dt)
        {
            if (frame == _frame) return;
            _frame = frame;
            if (!_has)
            {
                if (_path.Count == 0) return;
                _at = _path.Dequeue();
                _has = true;
                return;
            }
            float budget = 0.9f * (PlausibleSpeed * dt * 2f + 5f);
            while (budget > 0f && _path.Count > 0)
            {
                var next = _path.Peek();
                float d = Vector3.Distance(_at, next);
                if (d > JumpDistance) { _at = _path.Dequeue(); Epoch++; break; }
                if (d <= budget) { _at = _path.Dequeue(); budget -= d; }
                else { _at = Vector3.MoveTowards(_at, next, budget); budget = 0f; }
            }
        }
    }
}
