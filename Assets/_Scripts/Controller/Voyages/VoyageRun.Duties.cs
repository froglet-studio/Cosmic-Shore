using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// AI wingmates' voyage duties over their escort roles (Shombith, 2026-11-29: the vanilla six play and finish every
    /// voyage; the rules are <see cref="VoyageWingmateDuties"/>). In a Bounty the seats hunt the crew's unsilenced hulls
    /// (a scored hit silences one, and silenced escorts cannot wall her) and breach her Ark while it is open; at a core
    /// a Cultivator lays mass through the nucleus, the rest hunt the retake crew, guard the Ark through a wave and fill
    /// while the core is not yours. A duty only says where to fly (<see cref="ArkEscortErrand.Goal"/>); the role keeps
    /// pressing the hull's own kit, so nothing here changes a vessel.
    /// </summary>
    public sealed partial class VoyageRun
    {
        VesselArchetypesSO _dutyArchetypes;

        ArkEscortErrand DutyErrand(ArkEscortPilot pilot) =>
            DutyOf(pilot) == VoyageDuty.Role ? ArkEscortErrand.None : ArkEscortErrand.Goal;

        VoyageDuty DutyOf(ArkEscortPilot pilot)
        {
            if (!pilot || !_active || _fallen) return VoyageDuty.Role;
            // The Leviathan follows the Ark through every cell: it is lured at sea too.
            if (_state.AtSea)
                return _leviathan is { Decided: false } && LeviathanAlive
                    ? VoyageWingmateDuties.Leviathan(pilot.Seat, false, _assaultThreatsNear > 0, EscortGeneRegistry.DutyGuardSeat.On)
                    : VoyageDuty.Role;
            if (BountyOn)
                return VoyageWingmateDuties.Bounty(pilot.Seat, _bounty.Open && _rivalArk, UnsilencedBountyHulls(),
                    _assaultThreatsNear > 0, EscortGeneRegistry.DutyGuardSeat.On);
            if (HeistOn)
                return VoyageWingmateDuties.Heist(pilot.Seat,
                    _heist.State == VoyageHeist.Phase.Carried && pilot.Status != null && pilot.Status.PlayerName == _heist.Carrier,
                    _heist.State == VoyageHeist.Phase.Loose && _heart, LiveHeistHulls());
            if (_leviathan is { Decided: false } && LeviathanAlive)
                return VoyageWingmateDuties.Leviathan(pilot.Seat, _leviathan.State == VoyageLeviathan.Phase.Cornered,
                    _assaultThreatsNear > 0, EscortGeneRegistry.DutyGuardSeat.On);
            if (_core is { State: VoyageCoreHold.Outcome.Holding } && CurrentCell)
            {
                _dutyArchetypes ??= VesselArchetypesSO.Load();
                var type = pilot.Status != null ? pilot.Status.VesselType : VesselClassType.Any;
                var role = _dutyArchetypes ? _dutyArchetypes.RoleOf(type) : VesselRole.Destroyer;
                return VoyageWingmateDuties.Hold(role, _core.Yours, LiveRivalHulls(), CoreWaveOn);
            }
            return VoyageDuty.Role;
        }

        /// <summary>Where <paramref name="pilot"/>'s duty flies it this frame (<see cref="ArkEscortPilot.GoalOf"/>).</summary>
        Vector3 DutyGoal(ArkEscortPilot pilot)
        {
            Vector3 here = pilot ? pilot.transform.position : Vector3.zero;
            switch (DutyOf(pilot))
            {
                case VoyageDuty.Breach:
                    return _rivalArk ? _rivalArk.Position : here;
                case VoyageDuty.Steal:
                    return HeartPosition();
                case VoyageDuty.Carry:
                    return Ark ? Ark.Position : here;
                case VoyageDuty.Lure:
                {
                    // Weave across its nose, a third of the way from it to the Ark: the trail laid there is nearer to it
                    // than her plates.
                    var ark = Ark;
                    if (!LeviathanAlive || !ark) return here;
                    Vector3 it = _leviathanBody.transform.position;
                    Vector3 toArk = ark.Position - it;
                    Vector3 side = Vector3.Cross(toArk.sqrMagnitude > 1f ? toArk.normalized : Vector3.forward, Vector3.up);
                    if (side.sqrMagnitude < 1e-4f) side = Vector3.right;
                    float sway = VoyageWingmateDuties.LureSide(pilot.Seat, Time.time, LureWeaveSeconds, LureWeaveWidth);
                    return it + toArk * 0.35f + side.normalized * sway;
                }
                case VoyageDuty.Hunt:
                    return HuntPoint(pilot, here);
                case VoyageDuty.Fill:
                {
                    var cell = CurrentCell;
                    if (!cell) return here;
                    float radius = cell.NucleusWorldRadius * EscortGeneRegistry.DutyFillRadius;
                    float angle = VoyageWingmateDuties.FillAngle(pilot.Seat, Time.time, EscortGeneRegistry.DutyFillPeriod);
                    return cell.transform.position + Quaternion.AngleAxis(angle, Vector3.up) * (Vector3.forward * radius);
                }
                default:
                    return Ark ? Ark.Position : here;
            }
        }

        /// <summary>The rival hull this seat hunts, led along its course: a Bounty's unsilenced hull, else the core's
        /// retake crew.</summary>
        Vector3 HuntPoint(ArkEscortPilot pilot, Vector3 here)
        {
            IVesselStatus target = null;
            // A cornered Leviathan is the quarry (a Leviathan voyage has no rival crew of its own).
            if (_leviathan is { State: VoyageLeviathan.Phase.Cornered } && LeviathanAlive)
                return _leviathanBody.transform.position;
            if (HeistOn)
            {
                int live = LiveHeistHulls();
                int pick = VoyageWingmateDuties.HuntIndex(pilot.Seat, live);
                for (int i = 0, n = 0; i < _heistEscorts.Count && target == null; i++)
                {
                    var s = Alive(_heistEscorts[i]);
                    if (s == null) continue;
                    if (n++ == pick) target = s;
                }
            }
            else if (BountyOn)
            {
                int live = UnsilencedBountyHulls();
                int pick = VoyageWingmateDuties.HuntIndex(pilot.Seat, live);
                for (int i = 0, n = 0; i < _bountyEscorts.Count && target == null; i++)
                {
                    var s = Alive(_bountyEscorts[i]);
                    if (s == null || VesselSilence.RemainingSeconds(s.PlayerName) > 0f) continue;
                    if (n++ == pick) target = s;
                }
            }
            else
            {
                int pick = VoyageWingmateDuties.HuntIndex(pilot.Seat, LiveRivalHulls());
                for (int i = 0, n = 0; i < _rivalVessels.Count && target == null; i++)
                {
                    var s = Alive(_rivalVessels[i]);
                    if (s == null) continue;
                    if (n++ == pick) target = s;
                }
            }
            if (target == null || !target.Transform) return here;
            return target.Transform.position + target.Course * (target.Speed * EscortGeneRegistry.DutyHuntLead);
        }

        /// <summary>A luring seat's weave across the Leviathan's nose: one sway a period, this wide each way, u.</summary>
        const float LureWeaveSeconds = 6f;
        const float LureWeaveWidth = 160f;

        int UnsilencedBountyHulls()
        {
            int n = 0;
            foreach (var v in _bountyEscorts)
                if (Alive(v) is { } s && VesselSilence.RemainingSeconds(s.PlayerName) <= 0f) n++;
            return n;
        }

        int LiveRivalHulls()
        {
            int n = 0;
            foreach (var v in _rivalVessels)
                if (Alive(v) != null) n++;
            return n;
        }
    }
}
