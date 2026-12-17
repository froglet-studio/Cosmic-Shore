using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The voyage beginner AI: how a hull without an escort role of its own flies a wingmate seat (Shombith, 2026-11-29:
    /// "create a beginner AI for voyages through code only and then later train it as users pick it ... the same mind of
    /// the AI should be used here in voyages as well"). It invents no new pilot. It flies the hull's own arcade AI and only
    /// picks which one fits the voyage's work (<see cref="VoyageWingmateDuties.Mind"/>):
    /// <list type="bullet">
    /// <item><b>Arcade mind</b>: the hull's <see cref="AIPilot"/> ability cycle, the AI its Time and Charge games fly.
    /// Left running as authored.</item>
    /// <item><b>Mass-Space mind</b>: the hull's learned row in <see cref="AIMassSpacePlanSO"/>, the AI its Mass and Space
    /// games and Brood Rush fly. While it is on, the arcade cycle is paused (<see cref="AIPilot.SetCycledAbilityFilter"/>)
    /// and this role presses the row's abilities on the row's own durations and cooldowns, exactly as the cycler would.</item>
    /// </list>
    /// Where to fly is the voyage's: a duty or errand (<see cref="ArkEscortPilot.Errand"/>: salvage hunts crystals with the
    /// hull's own pilot and banks them, a core pumps mass round the nucleus, a Bounty hunts and breaches) outranks this
    /// role; with none, it flies at the claimed creature's heart and holds its station by the Ark otherwise. Nothing here
    /// changes a vessel or its kit. Plan step <c>squad-ai</c> (Docs/AI_SYSTEM/ai_plan.json); Docs/Voyages/BEGINNER_AI.md.
    /// </summary>
    public sealed class VoyageBeginnerRole : ArkEscortRoleBase
    {
        sealed class Press
        {
            public ShipActionSO Ability;
            public float Duration, Cooldown, NextAt, ReleaseAt;
            public bool Down;
        }

        static AIMassSpacePlanSO s_plan;
        static bool s_looked;

        readonly List<Press> _massSpace = new();
        Fauna _target;
        VoyageMind _mind = VoyageMind.Arcade;
        string _hull = "?";
        int _massSpacePresses;

        public override string Name => "Beginner";

        /// <summary>The mind this seat flies with right now.</summary>
        public VoyageMind Mind => _mind;

        /// <summary>Whether <paramref name="hull"/> has a learned Mass-Space AI to fly.</summary>
        public static bool HasMassSpaceMind(VesselClassType hull) => RowOf(hull) != null;

        static AIMassSpacePlanSO.Row RowOf(VesselClassType hull)
        {
            if (!s_looked)
            {
                s_plan = Resources.Load<AIMassSpacePlanSO>(AIMassSpacePlanSO.ResourcePath);
                s_looked = true;
            }
            if (!s_plan) return null;
            foreach (var r in s_plan.Rows)
                if (r != null && r.Hull == hull) return r;
            return null;
        }

        public override void Arm(ArkEscortPilot pilot)
        {
            base.Arm(pilot);
            _mind = VoyageMind.Arcade;
            _massSpacePresses = 0;
            DestroyMassSpace();
            var hull = Status != null ? Status.VesselType : VesselClassType.Any;
            _hull = hull.ToString();
            var row = RowOf(hull);
            if (row == null || Status == null) return;
            foreach (var a in row.Abilities)
            {
                if (a == null || !a.Ability) continue;
                // One instance per seat, as AIPilot.Initialize makes: an ability SO holds its vessel.
                var inst = Object.Instantiate(a.Ability);
                inst.name = $"{a.Ability.name} [Voyage AI:{Status.PlayerName}]";
                inst.Initialize(Status);
                _massSpace.Add(new Press { Ability = inst, Duration = Mathf.Max(0f, a.Duration), Cooldown = Mathf.Max(0f, a.Cooldown) });
            }
        }

        public override void Disarm()
        {
            UseMind(VoyageMind.Arcade);
            DestroyMassSpace();
            base.Disarm();
        }

        public override Vector3 Steer(ArkEscortContext ctx)
        {
            _target = ctx.Claim(Seat, _target);
            return _target ? ArkEscortContext.HeartOf(_target) : Station(ctx);
        }

        protected override void OnTick(ArkEscortContext ctx)
        {
            var duty = Pilot && Pilot.DutyOf != null ? Pilot.DutyOf(Pilot) : VoyageDuty.Role;
            bool salvaging = Pilot && Pilot.CurrentErrand is ArkEscortErrand.Seek or ArkEscortErrand.Bank;
            UseMind(VoyageWingmateDuties.Mind(Pilot ? Pilot.SeatElement : Element.None, duty, salvaging, _massSpace.Count > 0));
            if (_mind == VoyageMind.MassSpace) CycleMassSpace();
        }

        void UseMind(VoyageMind mind)
        {
            if (mind == _mind) return;
            _mind = mind;
            ReleaseMassSpace();
            if (Ai) Ai.SetCycledAbilityFilter(mind == VoyageMind.MassSpace ? NothingCycled : null);
        }

        static bool NothingCycled(ShipActionSO _) => false;

        /// <summary>The row's cycle, as <c>AIPilot.UseAbilityCoroutine</c> runs it: press for Duration, wait Cooldown.</summary>
        void CycleMassSpace()
        {
            float now = Time.time;
            foreach (var p in _massSpace)
            {
                if (p.Down)
                {
                    if (now < p.ReleaseAt) continue;
                    Press(p.Ability, false);
                    p.Down = false;
                    p.NextAt = now + p.Cooldown;
                }
                else if (now >= p.NextAt)
                {
                    Press(p.Ability, true);
                    p.Down = true;
                    p.ReleaseAt = now + p.Duration;
                    _massSpacePresses++;
                }
            }
        }

        void ReleaseMassSpace()
        {
            foreach (var p in _massSpace)
            {
                if (p.Down) Press(p.Ability, false);
                p.Down = false;
                p.NextAt = 0f;
            }
        }

        void DestroyMassSpace()
        {
            ReleaseMassSpace();
            foreach (var p in _massSpace)
                if (p.Ability) Object.Destroy(p.Ability);
            _massSpace.Clear();
        }

        public override string Notes() =>
            $"{Who} beginner AI ({_hull}): {_mind} mind now, {_massSpacePresses} Mass-Space presses";
    }
}
