using System.Collections.Generic;
using System.Linq;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The AI pilot of Friction's Rhino HUNTERS: it chases, harasses and catches the Squirrels. Server-only.
    ///
    /// <para><b>Input only, the Rhino untouched</b> (the LOCKED "a game mode never changes the vessel" rule). It hands
    /// <see cref="AIPilot.SetExternalTargetProvider"/> a steering point and <see cref="AIPilot.SetThrottleFloor"/> a
    /// throttle. The ramp is pressed by the hull's own boost policy in Friction's tuning
    /// (<c>Resources/AIBoostPolicies/RhinoAIBoostPolicy_Friction</c>, found by <c>AIBoostPolicySO.ForMode</c>), and a
    /// catch is the Rhino's own scored gore (<c>RhinoGoreBySkimmerEffectSO</c>), whose life cost
    /// <c>FrictionController.HandleCombatHitForCatchPenalty</c> hangs off the admitted hit.</para>
    ///
    /// <para><b>What was wrong.</b> The stock autopilot aims at the prey's CURRENT position at the skill throttle (0.6
    /// at skill 0 on a 50 u/s hull: 30 u/s, slower than a cruising Squirrel), and its ramp presses only on a tight
    /// straight. That is the slow knot Riposte's first duelist measured (RIPOSTE.md section 3) in another costume. This
    /// pilot flies the shape that fixed it: long straight legs through the prey and on past (<see cref="FrictionPursuit"/>).</para>
    ///
    /// <para><b>Chase</b>: aim at where the prey WILL be (its course x speed, capped), thrown off by the rung's miss,
    /// and on past it. <b>Extend</b>: after a pass that missed, run straight on to wind the ramp up again.
    /// <b>Pack</b>: each hunter takes the cheapest prey (near, ahead, not just caught, not already hunted), and a hunter
    /// that is not first on its prey leads it further and from the side, so a Squirrel that jinks from one meets the next.</para>
    /// </summary>
    public sealed class FrictionHunterPilot
    {
        sealed class Hunter
        {
            public IPlayer Player;
            public IVesselStatus Status;
            public AIPilot Autopilot;
            public System.Random Rng;

            public FrictionPursuit.Leg Leg;
            public float LegEndsAt;
            public Vector3 RunOutTo;

            public IPlayer Prey;
            public int Slot;
            public float NextRetargetAt;
            public Vector3 MissAxis;
            public Vector3 Steer;
        }

        readonly List<Hunter> _hunters = new();
        readonly Dictionary<string, int> _lastLives = new();
        readonly Dictionary<string, float> _caughtAt = new();
        GameDataSO _gameData;
        FrictionHunterTuning _tuning;
        int _rung;
        Vector3 _centre;

        public bool IsArmed => _hunters.Count > 0;

        /// <summary>Arms every hunter on the roster (the hulls <see cref="FrictionHunterTag"/> marks).
        /// <paramref name="intensity"/> picks the rung of the tuning's tables.</summary>
        public void Arm(GameDataSO gameData, FrictionHunterTuning tuning, int intensity, Vector3 centre)
        {
            Disarm();
            if (gameData == null || tuning == null || !tuning.useHunterPilot) return;
            _gameData = gameData;
            _tuning = tuning;
            _rung = Mathf.Max(1, intensity);
            _centre = centre;

            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var p = players[i];
                if (!IsHunter(p)) continue;
                var status = p.Vessel?.VesselStatus;
                if (status == null) continue;
                // TryGetComponent, not VesselStatus.AIPilot: that getter ADDS an autopilot to a hull without one.
                var autopilot = status is Component c && c && c.TryGetComponent(out AIPilot ai) ? ai : null;
                if (autopilot == null) continue;

                var hunter = new Hunter
                {
                    Player = p,
                    Status = status,
                    Autopilot = autopilot,
                    Rng = new System.Random(unchecked((int)p.PlayerNetId * 7919 + 61)),
                    Leg = FrictionPursuit.Leg.Chase,
                    LegEndsAt = Time.time + tuning.legSeconds,
                    Steer = centre,
                };
                _hunters.Add(hunter);
                var captured = hunter;
                autopilot.SetExternalTargetProvider(() => captured.Steer);
                autopilot.SetThrottleFloor(FrictionPursuit.Rung(tuning.throttleFloor, _rung));
            }
        }

        /// <summary>Hands every autopilot back (the throttle floor goes with the target). Safe to call twice.</summary>
        public void Disarm()
        {
            for (int i = 0; i < _hunters.Count; i++)
                if (_hunters[i].Autopilot) _hunters[i].Autopilot.ClearExternalTargetProvider();
            _hunters.Clear();
            _lastLives.Clear();
            _caughtAt.Clear();
            _tuning = null;
        }

        /// <summary>Once a frame on the server while the turn runs. A hunter held dormant (its autopilot off) is skipped.</summary>
        public void Tick()
        {
            if (_tuning == null) return;
            float now = Time.time;
            NoteCatches(now);

            for (int i = 0; i < _hunters.Count; i++)
            {
                var h = _hunters[i];
                var self = h.Player?.Vessel?.Transform;
                if (!self || !h.Autopilot || !h.Autopilot.AutoPilotEnabled) continue;

                if (now >= h.NextRetargetAt || !IsLivePrey(h.Prey))
                    Retarget(h, self, now);

                Advance(h, self, now);
                h.Steer = Steer(h, self);
            }
        }

        /// <summary>A prey that lost a life since the last look was just caught: its invulnerable window is open.</summary>
        void NoteCatches(float now)
        {
            var stats = _gameData.RoundStatsList;
            if (stats == null) return;
            for (int i = 0; i < stats.Count; i++)
            {
                var s = stats[i];
                if (s == null) continue;
                if (_lastLives.TryGetValue(s.Name, out int before) && s.Lives < before)
                    _caughtAt[s.Name] = now;
                _lastLives[s.Name] = s.Lives;
            }
        }

        bool Recovering(IPlayer prey, float now) =>
            prey != null && _caughtAt.TryGetValue(prey.Name, out float at) &&
            now - at < _tuning.preyInvulnerableSeconds;

        static bool IsHunter(IPlayer p) => FrictionController.IsHunter(p);

        bool IsLivePrey(IPlayer p)
        {
            if (p == null || IsHunter(p) || p.Vessel == null || !p.Vessel.Transform) return false;
            var stats = _gameData.RoundStatsList?.FirstOrDefault(s => s != null && s.Name == p.Name);
            return stats == null || !stats.IsEliminated;
        }

        void Retarget(Hunter h, Transform self, float now)
        {
            h.NextRetargetAt = now + Mathf.Max(0.1f, _tuning.retargetSeconds);

            IPlayer best = null;
            float bestCost = float.PositiveInfinity;
            var players = _gameData.Players;

            // The pack hunts the PEOPLE. AI racers (Friction seats them by default) are prey only once no person is
            // left, unless the tuning says otherwise: with racers in the pool the crowd penalty spread the pack over
            // them, so most hunters tailed racers near the ring, read as Rhinos dogfighting each other, and only the
            // odd one came for the player.
            bool anyPersonLive = false;
            for (int i = 0; i < players.Count && !anyPersonLive; i++)
                anyPersonLive = IsLivePrey(players[i]) && !players[i].IsInitializedAsAI;

            for (int i = 0; i < players.Count; i++)
            {
                var p = players[i];
                if (!IsLivePrey(p)) continue;
                if (!FrictionPursuit.InPreyPool(!p.IsInitializedAsAI, anyPersonLive, _tuning.chaseRacers)) continue;
                Vector3 to = p.Vessel.Transform.position - self.position;
                float cost = FrictionPursuit.PreyCost(to.magnitude, Vector3.Angle(self.forward, to),
                                                      Recovering(p, now), HuntersOn(p, h),
                                                      _tuning.recoveringPenalty, _tuning.crowdPenalty);
                if (cost < bestCost) { bestCost = cost; best = p; }
            }

            if (!ReferenceEquals(best, h.Prey))
            {
                h.Prey = best;
                // A fresh miss for this prey: a random direction, at up to the rung's radius.
                var m = new Vector3((float)(h.Rng.NextDouble() * 2 - 1), (float)(h.Rng.NextDouble() * 2 - 1),
                                    (float)(h.Rng.NextDouble() * 2 - 1));
                h.MissAxis = (m.sqrMagnitude > 1e-6f ? m.normalized : Vector3.right) *
                             (FrictionPursuit.Rung(_tuning.missRadius, _rung) * (float)h.Rng.NextDouble());
            }
            h.Slot = best == null ? 0 : HuntersOn(best, h);
        }

        /// <summary>How many OTHER hunters are on <paramref name="prey"/> right now (the slot a hunter takes on it).</summary>
        int HuntersOn(IPlayer prey, Hunter except)
        {
            int n = 0;
            for (int i = 0; i < _hunters.Count; i++)
                if (!ReferenceEquals(_hunters[i], except) && ReferenceEquals(_hunters[i].Prey, prey)) n++;
            return n;
        }

        void Advance(Hunter h, Transform self, float now)
        {
            var preyTf = h.Prey?.Vessel?.Transform;
            bool hasPrey = preyTf;
            bool passed = hasPrey && FrictionPursuit.Passed(self.position, self.forward, preyTf.position, _tuning.passRadius);
            bool arrived = h.Leg == FrictionPursuit.Leg.Extend &&
                           (h.RunOutTo - self.position).sqrMagnitude <= _tuning.arriveRadius * _tuning.arriveRadius;
            bool clockRanOut = now >= h.LegEndsAt;
            // A chase still far from its prey has not missed: only a close one that ran its clock gives way to a run-out.
            bool timedOut = h.Leg == FrictionPursuit.Leg.Chase && hasPrey
                ? FrictionPursuit.MissedChase(clockRanOut, (preyTf.position - self.position).magnitude, _tuning.closeRange)
                : clockRanOut;

            var next = FrictionPursuit.Next(h.Leg, hasPrey, passed, arrived, timedOut);
            if (next == h.Leg)
            {
                // A chase that never closes goes on: its clock restarts so it is judged afresh, not abandoned.
                if (next == FrictionPursuit.Leg.Chase && clockRanOut) h.LegEndsAt = now + _tuning.legSeconds;
                return;
            }

            h.Leg = next;
            h.LegEndsAt = now + _tuning.legSeconds;
            if (next == FrictionPursuit.Leg.Extend)
                // Entered only with a prey (Next needs one), so the ball is round it, not round the world origin.
                h.RunOutTo = FrictionPursuit.RunOutPoint(self.position, self.forward,
                    FrictionPursuit.Rung(_tuning.runOutDistance, _rung), preyTf.position, _tuning.arenaRadius);
        }

        Vector3 Steer(Hunter h, Transform self)
        {
            if (h.Leg == FrictionPursuit.Leg.Extend) return h.RunOutTo;

            var preyTf = h.Prey?.Vessel?.Transform;
            if (!preyTf) return _centre;

            var status = h.Prey.Vessel.VesselStatus;
            Vector3 velocity = status != null ? status.Course * status.Speed : Vector3.zero;
            Vector3 aim = FrictionPursuit.InterceptPoint(self.position, h.Status.Speed, preyTf.position, velocity,
                              FrictionPursuit.Rung(_tuning.maxLeadSeconds, _rung), _tuning.minLeadSpeed,
                              FrictionPursuit.LeadScale(h.Slot, _tuning.flankLeadStep))
                          + h.MissAxis
                          + FrictionPursuit.FlankOffset(status != null ? status.Course : Vector3.zero, h.Slot,
                                                        _tuning.flankRadius);
            return FrictionPursuit.ThroughPoint(self.position, aim, FrictionPursuit.Rung(_tuning.overshoot, _rung));
        }
    }
}
