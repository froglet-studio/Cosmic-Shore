using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Hotseat's AI (HOTSEAT.md), server only: meet the nucleus on its path, brake in time, and ride along inside it,
    /// flying round the obstacles. It writes what a pilot can press, the stick and the throttle, through
    /// <see cref="AIPilot"/>'s hooks; every hull's own autopilot keeps its abilities. The platform's break-off is off here:
    /// it turned a hull that had just arrived round and sent it thousands of units out again.
    /// </summary>
    public partial class HotseatController
    {
        const float FirstBrakeGuess = 60f;      // u/s^2, until the pilot has felt its own brakes
        const float ObstacleSweepRadius = 14f;

        static readonly RaycastHit[] s_hits = new RaycastHit[16];
        static int s_prismMask = -1;

        /// <summary>One AI's memory: how well its hull brakes, learned as it flies, and its spot inside the nucleus.</summary>
        sealed class SeatPilot
        {
            public float Brake = FirstBrakeGuess;
            public float LastSpeed = -1f;
            public float Wanted;
            public float Throttle = 1f;
            public float Fastest;               // the most speed it has shown
            public float Pace = 60f;            // the speed it has been making lately, outside the nucleus
            public float MeetIn;                // seconds until it can get to the nucleus, worked out a few times a second
            public float NextLookAt;
            public bool Leaving;                // robbed: on its way out, to fly in again
            public float RobbedFor;
            public Vector3 Station;             // off the centre, as a share of the radius
        }

        readonly Dictionary<AIPilot, SeatPilot> _seatPilots = new();
        System.Func<float, Vector3> _nucleusIn;   // cached, so a look allocates nothing

        void SteerAI()
        {
            foreach (var player in gameData.Players)
            {
                if (player != null && player.IsInitializedAsAI) ArmAIPilot(player);
            }
        }

        /// <summary>Also a human's hull handed to the AI mid-match (<see cref="PilotControl"/>).</summary>
        public bool ArmAIPilot(IPlayer player)
        {
            var pilot = player?.Vessel?.VesselStatus?.AIPilot;
            if (!IsServer || !pilot) return false;
            var mind = new SeatPilot { Station = Quaternion.Euler(0f, 137f * _seatPilots.Count, 0f) * Vector3.right * settings.aiStationShare };
            _seatPilots[pilot] = mind;
            pilot.SetExternalTargetProvider(() => AimFor(player, pilot, mind));
            pilot.SetThrottleProvider(() => mind.Throttle);
            pilot.SetEmergencySteerProvider(DodgeObstacle);
            return true;
        }

        void ReleaseAI()
        {
            foreach (var pilot in _seatPilots.Keys)
            {
                if (!pilot) continue;
                pilot.ClearExternalTargetProvider();
                pilot.SetEmergencySteerProvider(null);
            }
            _seatPilots.Clear();
        }

        Vector3 AimFor(IPlayer player, AIPilot pilot, SeatPilot mind)
        {
            pilot.MarkAimAsPathLead();          // no break-off: the nucleus is somewhere to stay, not to fly through
            Vector3 centre = arenaCell.NucleusCentre;
            var hull = player.Vessel?.Transform;
            if (!hull) return centre;

            float speed = player.Vessel.VesselStatus.Speed;
            FeelBrakes(mind, speed, Time.deltaTime);
            mind.Fastest = Mathf.Max(mind.Fastest, speed);
            Vector3 drift = NucleusVelocity;
            Vector3 station = centre + mind.Station * settings.nucleusRadius;
            float distance = Vector3.Distance(hull.position, centre);

            bool robbed = settings.contest == HotseatContest.NewestTakesIt && n_Holder.Value != Domains.Blue &&
                          n_Holder.Value != player.Domain && arenaCell.IsInsideNucleus(hull.position);
            mind.RobbedFor = robbed ? mind.RobbedFor + Time.deltaTime : 0f;
            // Fast enough to get ahead of it: go at once. Too slow: give the holder a moment to leave first.
            bool canLead = mind.Fastest > drift.magnitude * 1.3f;
            if (robbed && (canLead || mind.RobbedFor > settings.aiPatienceSeconds)) mind.Leaving = true;
            if (distance > settings.nucleusRadius + settings.leaveDistance || n_Holder.Value == player.Domain) mind.Leaving = false;

            Vector3 aim;
            if (mind.Leaving)
            {
                // Out by the front, where the nucleus comes to meet it again; a hull it outruns takes the nearest way out.
                Vector3 outward = (hull.position - centre).normalized + hull.forward * 0.3f;
                if (canLead) outward += drift.normalized * 0.7f;
                aim = hull.position + (outward.sqrMagnitude > 0.01f ? outward.normalized : hull.forward) * 200f;
                mind.Wanted = drift.magnitude + settings.aiLeaveSpeed;
            }
            else if (arenaCell.IsInsideNucleus(hull.position))
            {
                Vector3 wanted = HotseatFlight.HoldVelocity(hull.position, station, drift, settings.aiPullPerSecond);
                mind.Wanted = Mathf.Max(wanted.magnitude, settings.aiSlowest);
                aim = hull.position + (wanted.sqrMagnitude > 1f ? wanted.normalized : hull.forward) * 200f;
            }
            else
            {
                mind.Wanted = HotseatFlight.ApproachSpeed(distance, settings.nucleusRadius * 0.6f, drift.magnitude, mind.Brake);
                mind.Pace = Mathf.Lerp(mind.Pace, speed, 0.5f * Time.deltaTime);
                if (Time.time >= mind.NextLookAt)
                {
                    mind.NextLookAt = Time.time + 0.3f;
                    mind.MeetIn = HotseatFlight.MeetIn(hull.position, _nucleusIn ??= NucleusCentreIn,
                        Mathf.Max(15f, mind.Pace), settings.nucleusRadius * 0.85f, settings.aiLeadSeconds);
                }
                aim = NucleusCentreIn(mind.MeetIn);
            }
            mind.Throttle = HotseatFlight.Throttle(speed, mind.Wanted, settings.aiThrottleBand);
            return aim;
        }

        /// <summary>Learn how fast this hull slows with its throttle shut: they differ twentyfold across the fleet.</summary>
        static void FeelBrakes(SeatPilot mind, float speed, float dt)
        {
            if (mind.LastSpeed >= 0f && dt > 0f && mind.Throttle <= 0.01f)
            {
                float felt = (mind.LastSpeed - speed) / dt;
                if (felt > 0f) mind.Brake = Mathf.Lerp(mind.Brake, Mathf.Clamp(felt, 15f, 800f), 2f * dt);
            }
            mind.LastSpeed = speed;
        }

        /// <summary>An obstacle dead ahead: round it, on the side that is nearer clear.</summary>
        bool DodgeObstacle(Vector3 position, Vector3 velocity, Vector3 forward, out Vector3 steerTo)
        {
            steerTo = default;
            float speed = velocity.magnitude;
            if (speed < 5f || _obstacleCentres.Count == 0) return false;
            if (s_prismMask < 0) s_prismMask = LayerMask.GetMask("TrailBlocks");

            Vector3 course = velocity / speed;
            float reach = Mathf.Clamp(speed * settings.aiLookSeconds, 120f, 900f);
            int count = Physics.SphereCastNonAlloc(position, ObstacleSweepRadius, course, s_hits, reach, s_prismMask);
            float nearest = float.MaxValue;
            Vector3 middle = default;
            for (int i = 0; i < count; i++)
            {
                if (s_hits[i].distance >= nearest) continue;
                if (!s_hits[i].collider.TryGetComponent(out Prism prism) || prism.destroyed) continue;
                if (!_obstacleCentres.TryGetValue(prism, out var centre) || prism.ownerID != ObstacleOwnerId) continue;
                nearest = s_hits[i].distance;
                middle = centre;
            }
            if (nearest == float.MaxValue) return false;

            Vector3 away = SwitchbackPrismAvoidance.EscapeDirection(course, position - middle, forward, Vector3.up,
                1f - nearest / reach);
            steerTo = position + away * 200f;
            return true;
        }
    }
}
