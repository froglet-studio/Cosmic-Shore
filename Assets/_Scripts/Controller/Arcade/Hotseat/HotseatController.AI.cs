using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Hotseat's AI (HOTSEAT.md), server only: meet the nucleus on its path, brake in time, and ride along as near its
    /// centre as it can, flying round the obstacles. A weaker AI flies the same way to a centre it has read late or wrong
    /// (<see cref="HotseatSkill"/>). It writes what a pilot can press, the stick and the throttle, through
    /// <see cref="AIPilot"/>'s hooks; every hull's own autopilot keeps its abilities. The platform's break-off is off here:
    /// it turned a hull that had just arrived round and sent it thousands of units out again.
    /// </summary>
    public partial class HotseatController
    {
        const float FirstBrakeGuess = 60f;      // u/s^2, until the pilot has felt its own brakes
        const float ObstacleSweepRadius = 14f;

        static readonly RaycastHit[] s_hits = new RaycastHit[16];
        static int s_prismMask = -1;

        /// <summary>One AI's memory: how well its hull brakes, learned as it flies, and where it thinks the centre is.</summary>
        sealed class SeatPilot
        {
            public float Brake = FirstBrakeGuess;
            public float LastSpeed = -1f;
            public float Wanted;
            public float Throttle = 1f;
            public float Pace = 60f;            // the speed it has been making lately, outside the nucleus
            public float MeetIn;                // seconds until it can get to the nucleus, worked out a few times a second
            public float NextLookAt;
            public HotseatSkill Skill;
            public System.Random Dice;
            public Vector3 Error, NextError;    // how far off it has the centre, as a share of the radius, and where that is heading
            public float NextErrorAt;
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
            var mind = new SeatPilot
            {
                Skill = settings.SkillFor(gameData.AIDifficultyFor(player)),
                Dice = new System.Random(unchecked(System.Environment.TickCount * 31 + pilot.GetInstanceID())),
            };
            _seatPilots[pilot] = mind;
            pilot.SetExternalTargetProvider(() => AimFor(player, pilot, mind));
            pilot.SetThrottleProvider(() => mind.Throttle);
            pilot.SetEmergencySteerProvider((Vector3 position, Vector3 velocity, Vector3 forward, out Vector3 steerTo) =>
                DodgeObstacle(mind, position, velocity, forward, out steerTo));
            pilot.SetTargetBelief(null);        // the mistakes are this mode's own, sized to the nucleus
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
            Misjudge(mind);
            Vector3 centre = BelievedCentre(mind, 0f);
            var hull = player.Vessel?.Transform;
            if (!hull) return centre;

            float speed = player.Vessel.VesselStatus.Speed;
            FeelBrakes(mind, speed, Time.deltaTime);
            Vector3 drift = NucleusVelocity;

            Vector3 aim;
            if (arenaCell.IsInsideNucleus(hull.position))
            {
                Vector3 wanted = HotseatFlight.HoldVelocity(hull.position,
                    BelievedCentre(mind, settings.aiCatchUpSeconds), settings.aiCatchUpSeconds);
                mind.Wanted = Mathf.Max(wanted.magnitude, settings.aiSlowest);
                aim = hull.position + (wanted.sqrMagnitude > 1f ? wanted.normalized : hull.forward) * 200f;
            }
            else
            {
                mind.Wanted = HotseatFlight.ApproachSpeed(Vector3.Distance(hull.position, centre),
                    settings.nucleusRadius * 0.6f, drift.magnitude, mind.Brake);
                mind.Pace = Mathf.Lerp(mind.Pace, speed, 0.5f * Time.deltaTime);
                if (Time.time >= mind.NextLookAt)
                {
                    mind.NextLookAt = Time.time + 0.3f;
                    mind.MeetIn = HotseatFlight.MeetIn(hull.position, _nucleusIn ??= NucleusCentreIn,
                        Mathf.Max(15f, mind.Pace), settings.nucleusRadius * 0.85f, settings.aiLeadSeconds);
                }
                aim = BelievedCentre(mind, mind.MeetIn);
            }
            mind.Throttle = HotseatFlight.Throttle(speed, mind.Wanted, settings.aiThrottleBand);
            return aim;
        }

        /// <summary>Where this pilot thinks the centre will be in <paramref name="seconds"/>: seen late, and off to one side.</summary>
        Vector3 BelievedCentre(SeatPilot mind, float seconds) =>
            NucleusCentreIn(seconds - mind.Skill.seesLate) + mind.Error * settings.nucleusRadius;

        void Misjudge(SeatPilot mind)
        {
            if (Time.time >= mind.NextErrorAt)
            {
                mind.NextErrorAt = Time.time + settings.aiMisjudgeSeconds * (0.5f + (float)mind.Dice.NextDouble());
                mind.NextError = new Vector3(Roll(mind), Roll(mind), Roll(mind)).normalized
                                 * (mind.Skill.misjudges * (float)mind.Dice.NextDouble());
            }
            mind.Error = Vector3.Lerp(mind.Error, mind.NextError, 1.5f * Time.deltaTime);
        }

        static float Roll(SeatPilot mind) => (float)mind.Dice.NextDouble() * 2f - 1f;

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
        bool DodgeObstacle(SeatPilot mind, Vector3 position, Vector3 velocity, Vector3 forward, out Vector3 steerTo)
        {
            steerTo = default;
            float speed = velocity.magnitude;
            if (speed < 5f || mind.Skill.looksAhead <= 0f || _obstacleCentres.Count == 0) return false;
            if (s_prismMask < 0) s_prismMask = LayerMask.GetMask("TrailBlocks");

            Vector3 course = velocity / speed;
            float reach = Mathf.Clamp(speed * mind.Skill.looksAhead, 80f * mind.Skill.looksAhead, 900f);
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
