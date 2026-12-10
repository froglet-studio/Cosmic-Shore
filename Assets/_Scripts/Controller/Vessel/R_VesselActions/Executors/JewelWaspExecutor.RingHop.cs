using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Jewel Wasp's RING HOP (<c>JEWEL_WASP.md</c> section 1a; Garrett, 2026-12-09: "the jewel wasp race is pointless
    /// because there are no fauna or flora to jump to. jumping through rings should be the fun part"). In a gate race the
    /// pilot's next ring is a host the wasp can jump to: RT held lights it when it is in reach (it breathes), and letting
    /// go darts the wasp through its centre and out along its axis at <see cref="JewelWaspConfigSO.RingHopSpeed"/>. A hop
    /// let go inside the last one's chain window is chained and reaches further (<see cref="JewelWaspRingHop"/>).
    ///
    /// <para>The hop is a sting whose target is a ring: the same mode (<see cref="WaspMode.Stinging"/>, the hull held,
    /// laying nothing, solid to nothing), the same published flight pose, so a networked peer mirrors it with no new wire
    /// field and the ring's own crossing test credits it (the flight passes through the mouth's centre). The race is
    /// asked, never told: <see cref="GateRaceController.TryGetNextRing"/>, the read the Wrasse's kite uses.</para>
    /// </summary>
    public sealed partial class JewelWaspExecutor
    {
        RaceGateRing _hopRing;        // the ring being hopped through, or null
        Vector3 _hopCentre, _hopAxis;
        bool _hopPastCentre;
        float _hopExitAt = -10f;      // when the last hop came out of its ring
        int _hopChain;                // hops in a row, each let go inside the last one's window
        bool _hopQueued;              // RT let go in the hop's last moments: hop on at the exit
        RaceGateRing _hopCued;        // the ring breathing for this machine's pilot
        int _hopCount;                // hops taken, for the AI's spread of chain delays
        RaceGateRing _hopPassed;      // the ring the last hop came through, until the race credits it

        /// <summary>How long after a hop its ring is read as threaded while the race's credit is on its way (s).</summary>
        const float PassedReadSeconds = 1f;

        bool Hopping => _hopRing && _mode == WaspMode.Stinging;
        bool InChainWindow => _hopChain > 0 && Time.time - _hopExitAt <= config.RingChainSeconds;

        void ResetHop()
        {
            _hopRing = _hopPassed = null;
            _hopPastCentre = _hopQueued = false;
            _hopExitAt = -10f;
            _hopChain = 0;
            SetHopCue(null);
        }

        /// <summary>The ring this hull must thread next in the gate race running here, or false.</summary>
        bool TryNextRing(out RaceGateRing ring)
        {
            ring = null;
            var vessel = _status?.Vessel;
            var passed = Time.time - _hopExitAt <= PassedReadSeconds ? _hopPassed : null;
            return vessel != null && GateRaceController.TryGetNextRing(vessel, passed, out ring) && ring;
        }

        /// <summary>The reach of a hop let go now: chained inside the window, cold otherwise.</summary>
        float HopReach(bool chained) => JewelWaspRingHop.Reach(config.RingHopReach.EvaluateLive(_status),
                                                               chained ? _hopChain : 0, config.RingChainBonus,
                                                               config.RingChainMaxLinks);

        bool CanHop(RaceGateRing ring, bool chained)
        {
            var hull = _status.Transform;
            return JewelWaspRingHop.CanHop(hull.position, hull.forward, ring.transform.position, ring.Axis,
                                           HopReach(chained), config.RingHopFunnelDegrees, config.RingHopAimDegrees);
        }

        /// <summary>The next ring, when a hop let go now would take it.</summary>
        bool HopReadyRing(out RaceGateRing ring)
        {
            if (!TryNextRing(out ring)) return false;
            // a mirror cannot see the server's chain window: it lights on the cold reach (the hop is still the server's)
            bool chained = !Mirrors && InChainWindow;
            if (CanHop(ring, chained)) return true;
            ring = null;
            return false;
        }

        /// <summary>RT let go free: hop the next ring if it is ready. A cold hop waits for the sting's wait (none at Time 5,
        /// Restless); a chained one never does.</summary>
        bool TryHopOnRelease()
        {
            if (_mode != WaspMode.Free || !TryNextRing(out var ring)) return false;
            bool chained = InChainWindow;
            if (!chained && Time.time < _stingReadyAt && !TimeUpgraded) return false;
            if (!CanHop(ring, chained)) return false;
            BeginHop(ring, chained);
            return true;
        }

        void BeginHop(RaceGateRing ring, bool chained)
        {
            _hopChain = chained ? _hopChain + 1 : 1;
            _hopCount++;
            _hopRing = ring;
            _hopCentre = ring.transform.position;
            _hopAxis = ring.Axis;
            _hopPastCentre = _hopQueued = false;
            _stingTarget = null;
            _stingStartedAt = Time.time;
            _stingArrivedAt = -1f;
            _flightPosition = _status.Transform.position;
            _flightRotation = _status.Transform.rotation;
            _mode = WaspMode.Stinging;
            HoldHull(true);
            SetPen(true);
            SetIncorporeal(true);
            SetHopCue(null);
            Flash();
            PlayCue(config.RingHopEvent, _flightPosition);
        }

        /// <summary>Through the centre, then out along the axis; the hull is placed every frame, so the race's own crossing
        /// test sees it pass through the mouth.</summary>
        void StepHop(float dt)
        {
            if (Time.time - _stingStartedAt > config.StingMaxSeconds)
            {
                EndHop();
                return;
            }
            float step = config.RingHopSpeed * dt;
            Vector3 exit = JewelWaspRingHop.ExitPoint(_hopCentre, _hopAxis, config.RingHopExitDistance);
            while (step > 0f)
            {
                Vector3 goal = _hopPastCentre ? exit : _hopCentre;
                Vector3 to = goal - _flightPosition;
                float d = to.magnitude;
                if (d > step)
                {
                    _flightPosition += to / d * step;
                    if (SafeLookRotation.TryGet(to, out var look, this))
                        _flightRotation = Quaternion.Slerp(_flightRotation, look, 1f - Mathf.Exp(-30f * dt));
                    break;
                }
                _flightPosition = goal;
                step -= d;
                if (_hopPastCentre)
                {
                    _status.Transform.SetPositionAndRotation(_flightPosition, _flightRotation);
                    EndHop();
                    return;
                }
                _hopPastCentre = true;
            }
            _status.Transform.SetPositionAndRotation(_flightPosition, _flightRotation);
        }

        /// <summary>Out of the ring, flying free along its axis; the chain window opens.</summary>
        void EndHop()
        {
            var axis = _hopAxis;
            _hopPassed = _hopRing;
            _hopRing = null;
            _mode = WaspMode.Free;
            _hopExitAt = Time.time;
            _stingReadyAt = Time.time + config.StingCooldown;
            if (SafeLookRotation.TryGet(axis, _status.Transform.up, out var face, this))
            {
                _flightRotation = face;
                _status.Transform.rotation = face;
            }
            LetGo(launch: true);
            if (_hopQueued)
            {
                _hopQueued = false;
                TryHopOnRelease();
            }
        }

        /// <summary>RT let go mid-hop: within the early grace it counts as let go at the exit; earlier it does nothing.</summary>
        void QueueChainIfLate()
        {
            Vector3 exit = JewelWaspRingHop.ExitPoint(_hopCentre, _hopAxis, config.RingHopExitDistance);
            float left = _hopPastCentre
                ? Vector3.Distance(_flightPosition, exit)
                : Vector3.Distance(_flightPosition, _hopCentre) + config.RingHopExitDistance;
            if (left <= config.RingHopSpeed * config.RingChainEarlySeconds) _hopQueued = true;
        }

        /// <summary>An AI wasp in a race: a cold hop the moment the next ring is ready, a chained one a moment after the
        /// exit (its own spread, inside the window).</summary>
        void StepAIHop(RaceGateRing ring)
        {
            bool chained = InChainWindow;
            if (chained)
            {
                float delay = config.AIChainDelaySeconds * Hash01((uint)(GetInstanceID() * 7919 + _hopCount));
                if (Time.time - _hopExitAt < Mathf.Min(delay, config.RingChainSeconds * 0.9f)) return;
            }
            else if (Time.time < _stingReadyAt && !TimeUpgraded) return;
            if (CanHop(ring, chained)) BeginHop(ring, chained);
        }

        /// <summary>This machine's pilot sees the ring a hop would take breathe (its drawing only; the mouth is unchanged).</summary>
        void TickHopCue()
        {
            if (!IsLocalHuman || _mode != WaspMode.Free || !HopReadyRing(out var ring))
            {
                SetHopCue(null);
                return;
            }
            SetHopCue(ring);
            float breath = 0.5f + 0.5f * Mathf.Sin(Time.time * 12f);
            ring.SetHopCue(config.RingHopCueDepth * breath);
        }

        void SetHopCue(RaceGateRing ring)
        {
            if (_hopCued == ring) return;
            if (_hopCued) _hopCued.SetHopCue(0f);
            _hopCued = ring;
        }
    }
}
