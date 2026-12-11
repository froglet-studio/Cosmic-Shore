using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The AI pilot of Haul: a HAULER that laps inside a hoop with its Winch held, so its ball rides the ring and steals
    /// it. Server-only. See <see cref="HaulField"/> for why the loot is a hoop and why the lap is inside it.
    ///
    /// <para><b>It presses ONE thing of the hull's: the Winch, held while it laps.</b> With the Winch held the chain is
    /// rigid and the ball rides a steady <see cref="HaulField.WinchReach"/> outside the hull's lap; slack, the ball is
    /// flung a whole chain out and the chain shreds the hoop (measured in <c>Tools/Build/thresher_arcade_lab</c>: about
    /// 9 in 10 of a ring stolen with the Winch, about 1 in 10 without). The press goes through the replicated path
    /// (<see cref="R_VesselActionHandler.PerformShipControllerActionsReplicated"/>) on the input the hull's own binding
    /// maps give its <see cref="ThresherActionSO.ThresherControl.Winch"/> action, the way Harvest's reaper presses A.
    /// It never presses A, so its ball stays in Mass Mode (THRESHER.md 2b). The kit itself is untouched (the LOCKED
    /// vessel rule): this is a pilot using the hull's own trigger.</para>
    ///
    /// <para><b>The loop.</b></para>
    /// <list type="number">
    /// <item><b>Choose a hoop</b>: hauling, the nearest with prisms it can still take; raiding (the controller says
    /// when: it trails, or the clock is short), the one rivals hold most of.</item>
    /// <item><b>Enter</b>: fly at a point inside the first ring until it is in the hoop's plane.</item>
    /// <item><b>Lap each ring from the inside out</b>, the hull at <see cref="HaulField.LapRadius"/> so the ball rides
    /// the ring, for a lap and a bit; a ring that still stands (a shielded rind, a rival's armour) gets one more.</item>
    /// </list>
    ///
    /// <para><b>Difficulty is the seat's AI level, never the intensity</b> (<c>AIDifficulty.cs</c>): a lower level
    /// holds its lap less truly (<see cref="HaulSettingsSO.aiLapError"/>), so its chain cuts loot its ball should have
    /// taken, and it re-picks later. Plan step: <c>mass-arcade</c> (Docs/AI_SYSTEM/AI_PLAN.md).</para>
    /// </summary>
    public sealed class HaulHauler
    {
        /// <summary>What the hauler asks of the field: live prisms on a ring that are not <c>team</c>'s, and live
        /// prisms of a hoop held by a team other than <c>team</c> (never the unclaimed ones).</summary>
        public interface IFieldCensus
        {
            int Takeable(int hoop, int ring, Domains team);
            int RivalHeld(int hoop, Domains team);
        }

        sealed class Hauler
        {
            public IPlayer Player;
            public int Level;
            public IVesselStatus Status;
            public AIPilot Autopilot;
            public ThresherExecutor Thresher;
            public InputEvents? WinchInput;
            public bool WinchHeld;
            public float NextWinchCheckAt;
            public System.Random Rng;

            public int Hoop = -1;
            public int Ring;
            public bool Lapping;
            public bool Extended;
            public float RingEndsAt = -1f;
            public float RetargetAt;
            public float NextDecisionAt;
            public bool Raiding;
            public float Wobble;
            public Vector3 Steer;
        }

        readonly List<Hauler> _haulers = new();
        readonly List<HaulField.Hoop> _hoops = new();
        readonly List<ShipActionSO> _scratch = new(4);
        HaulSettingsSO _settings;
        IFieldCensus _census;
        Func<Domains, int, bool> _shouldRaid;
        Vector3 _centre;
        int _rings;

        public bool IsArmed => _haulers.Count > 0;

        /// <summary>Arms every AI pilot on the roster against <paramref name="hoops"/> (world space).
        /// <paramref name="shouldRaid"/> answers whether a team at an AI level should raid now.</summary>
        public void Arm(GameDataSO gameData, HaulSettingsSO settings, Vector3 centre, IReadOnlyList<HaulField.Hoop> hoops,
                        int rings, IFieldCensus census, Func<Domains, int, bool> shouldRaid)
        {
            Disarm();
            if (gameData == null || settings == null || census == null || hoops == null) return;
            _settings = settings;
            _census = census;
            _shouldRaid = shouldRaid;
            _centre = centre;
            _rings = Mathf.Max(1, rings);
            _hoops.Clear();
            _hoops.AddRange(hoops);

            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var p = players[i];
                if (p == null || !p.IsInitializedAsAI) continue;
                var status = p.Vessel?.VesselStatus;
                if (status == null) continue;
                // TryGetComponent, not VesselStatus.AIPilot: that getter ADDS an autopilot to a hull without one.
                var autopilot = status is Component c && c && c.TryGetComponent(out AIPilot ai) ? ai : null;
                if (autopilot == null) continue;
                var handler = status.ActionHandler;

                var hauler = new Hauler
                {
                    Player = p,
                    Level = (int)gameData.AIDifficultyFor(p),
                    Status = status,
                    Autopilot = autopilot,
                    Thresher = handler ? handler.Executors?.Get<ThresherExecutor>() : null,
                    Rng = new System.Random(unchecked((int)p.PlayerNetId * 7919 + 93)),
                    Steer = centre,
                };
                _haulers.Add(hauler);
                var captured = hauler;
                autopilot.SetExternalTargetProvider(() => captured.Steer);
            }
        }

        /// <summary>Lets every Winch go and hands every autopilot back. Safe to call twice.</summary>
        public void Disarm()
        {
            for (int i = 0; i < _haulers.Count; i++)
            {
                ReleaseWinch(_haulers[i]);
                if (_haulers[i].Autopilot) _haulers[i].Autopilot.ClearExternalTargetProvider();
            }
            _haulers.Clear();
        }

        public void Tick()
        {
            if (_settings == null || _census == null) return;
            float now = Time.time;
            for (int i = 0; i < _haulers.Count; i++)
            {
                var h = _haulers[i];
                var self = h.Player?.Vessel?.Transform;
                if (!self || !h.Autopilot || !h.Autopilot.AutoPilotEnabled) { ReleaseWinch(h); continue; }

                if (now >= h.NextDecisionAt)
                {
                    h.NextDecisionAt = now + _settings.aiDecisionSeconds;
                    bool raid = _shouldRaid != null && _shouldRaid(h.Player.Domain, h.Level);
                    if (raid != h.Raiding) { h.Raiding = raid; h.Hoop = -1; }
                }

                // A hoop is kept until it is worked through; one it only flies toward is re-picked on the level's clock.
                if (h.Hoop < 0 || (!h.Lapping && now >= h.RetargetAt))
                {
                    h.Hoop = ChooseHoop(h, self.position);
                    h.Lapping = false;
                    h.RetargetAt = now + HaulSettingsSO.Rung(_settings.aiRetargetSeconds, h.Level);
                }
                if (h.Hoop < 0)
                {
                    h.Steer = _centre;
                    ReleaseWinch(h);
                    continue;
                }

                var hoop = _hoops[h.Hoop];
                Vector3 to = self.position - hoop.Centre;
                float axial = Vector3.Dot(to, hoop.Axis);
                Vector3 radial = to - hoop.Axis * axial;
                float r = radial.magnitude;

                if (!h.Lapping)
                {
                    // Enter: a point inside the first ring, on the hull's own side of the axle.
                    Vector3 side = r > 1f ? radial / r : Vector3.Cross(hoop.Axis, self.up).normalized;
                    h.Steer = hoop.Centre + side * (0.5f * HaulField.LapRadius(0));
                    ReleaseWinch(h);
                    if (Mathf.Abs(axial) > _settings.aiEnterPlaneBand || r > HaulField.RingRadius(0)) continue;
                    h.Lapping = true;
                    h.Ring = FirstRingToTake(h);
                    h.RingEndsAt = -1f;
                    if (h.Ring < 0) { h.Hoop = -1; h.Lapping = false; continue; }
                }

                if (h.RingEndsAt < 0f)
                {
                    h.RingEndsAt = now + LapSeconds(h, h.Ring) * _settings.aiRingLaps;
                    h.Extended = false;
                    h.Wobble = HaulSettingsSO.Rung(_settings.aiLapError, h.Level) * (float)(h.Rng.NextDouble() * 2.0 - 1.0);
                }

                int left = _census.Takeable(h.Hoop, h.Ring, h.Player.Domain);
                if (left > 0 && now >= h.RingEndsAt && !h.Extended && left * 4 > HaulField.RingCount(h.Ring))
                {
                    // Most of the ring still stands (a shielded rind, a rival's armour): one more lap takes it.
                    h.Extended = true;
                    h.RingEndsAt = now + LapSeconds(h, h.Ring) * _settings.aiRingLaps;
                }
                else if (left <= 0 || now >= h.RingEndsAt)
                {
                    h.Ring++;
                    h.RingEndsAt = -1f;
                    if (h.Ring >= _rings)
                    {
                        h.Hoop = -1;
                        h.Lapping = false;
                        ReleaseWinch(h);
                        continue;
                    }
                }

                h.Steer = LapPoint(self, hoop, HaulField.LapRadius(h.Ring) + h.Wobble, _settings.aiLapLeadDegrees);
                HoldWinch(h, now);
            }
        }

        /// <summary>
        /// A point on the lap of <paramref name="radius"/> round the hoop's axle, in the hoop's plane, a set angle ahead
        /// of the hull. A hull steered at a point ahead on its own circle settles INSIDE that circle (by the cosine of
        /// the lead), so the circle asked for is widened by that and by the hull's own error.
        /// </summary>
        public static Vector3 LapPoint(Transform self, HaulField.Hoop hoop, float radius, float leadDegrees)
        {
            Vector3 radial = Vector3.ProjectOnPlane(self.position - hoop.Centre, hoop.Axis);
            float actual = radial.magnitude;
            radial = actual > 1e-3f ? radial / actual : Vector3.Cross(hoop.Axis, self.forward).normalized;
            Vector3 tangent = Vector3.Cross(hoop.Axis, radial);
            if (Vector3.Dot(self.forward, tangent) < 0f) tangent = -tangent;
            float lead = leadDegrees * Mathf.Deg2Rad;
            float ask = (radius + Mathf.Clamp(radius - actual, -30f, 30f)) / Mathf.Max(0.2f, Mathf.Cos(lead));
            return hoop.Centre + (radial * Mathf.Cos(lead) + tangent * Mathf.Sin(lead)) * ask;
        }

        float LapSeconds(Hauler h, int ring)
        {
            float speed = h.Status != null ? Mathf.Max(40f, h.Status.Speed) : 100f;
            return 2f * Mathf.PI * HaulField.LapRadius(ring) / speed;
        }

        int FirstRingToTake(Hauler h)
        {
            for (int ring = 0; ring < _rings; ring++)
                if (_census.Takeable(h.Hoop, ring, h.Player.Domain) > 0) return ring;
            return -1;
        }

        int ChooseHoop(Hauler h, Vector3 from)
        {
            Domains team = h.Player.Domain;
            int best = -1;
            float bestScore = float.MaxValue;
            for (int hoop = 0; hoop < _hoops.Count; hoop++)
            {
                int takeable = 0;
                for (int ring = 0; ring < _rings; ring++) takeable += _census.Takeable(hoop, ring, team);
                if (takeable <= 0) continue;
                float distance = (_hoops[hoop].Centre - from).magnitude;
                // Hauling: the nearest hoop with anything to take. Raiding: the hoop rivals hold most of, nearer first.
                float score = distance;
                if (h.Raiding)
                {
                    int held = _census.RivalHeld(hoop, team);
                    if (held <= 0) continue;
                    score = distance / held;
                }
                if (score >= bestScore) continue;
                bestScore = score;
                best = hoop;
            }
            // Nothing to raid: haul instead.
            if (best < 0 && h.Raiding)
            {
                h.Raiding = false;
                return ChooseHoop(h, from);
            }
            return best;
        }

        // ── The Winch (the hull's own trigger, through the replicated path) ──

        void HoldWinch(Hauler h, float now)
        {
            if (!h.Thresher || now < h.NextWinchCheckAt) return;
            h.NextWinchCheckAt = now + _settings.aiWinchCheckSeconds;
            // Pressed again when the hull's own sling policy has let it go: a held trigger reads a full depth.
            if (h.WinchHeld && h.Thresher.RightTriggerDepth > 0.5f) return;
            var handler = h.Status.ActionHandler;
            if (!handler || !ResolveWinch(h, handler)) return;
            handler.PerformShipControllerActionsReplicated(h.WinchInput.Value);
            h.WinchHeld = true;
        }

        void ReleaseWinch(Hauler h)
        {
            if (!h.WinchHeld) return;
            h.WinchHeld = false;
            h.NextWinchCheckAt = 0f;
            var handler = h.Status?.ActionHandler;
            if (handler && h.WinchInput.HasValue) handler.StopShipControllerActionsReplicated(h.WinchInput.Value);
        }

        /// <summary>The input this hull's binding maps give its Winch action; retried until the maps have filled.</summary>
        bool ResolveWinch(Hauler h, R_VesselActionHandler handler)
        {
            if (h.WinchInput.HasValue) return true;
            foreach (InputEvents candidate in Enum.GetValues(typeof(InputEvents)))
            {
                _scratch.Clear();
                handler.CollectBoundActions(candidate, _scratch);
                for (int a = 0; a < _scratch.Count; a++)
                {
                    if (_scratch[a] is ThresherActionSO t && t.Control == ThresherActionSO.ThresherControl.Winch)
                    {
                        h.WinchInput = candidate;
                        _scratch.Clear();
                        return true;
                    }
                }
            }
            _scratch.Clear();
            return false;
        }
    }
}
