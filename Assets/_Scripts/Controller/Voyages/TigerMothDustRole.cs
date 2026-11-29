using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Tiger Moth as a <b>Pumper</b> with an <b>Enhancer</b> secondary on escort (Shombith, 2026-11-29: the vanilla
    /// six play every voyage). Its one weapon is the Scale Dust hanging below the hull in Dust mode, and the dust grows the
    /// own-domain prisms it passes over; Mass mode lays its wide wake. Two jobs by state:
    /// <list type="bullet">
    /// <item><b>Dust.</b> A claimed creature: fly a point above its heart along the hull's own up
    /// (<c>ai.tigermoth.dustHover</c>) so the capsule passes through the body, holding Dust mode within
    /// <c>ai.tigermoth.dustReach</c> (the Dustup hunter's aim, <see cref="TigerMothDustAutopilot"/>).</item>
    /// <item><b>Tend.</b> Nothing to hunt: circle the Ark at <c>ai.tigermoth.tendRadius</c> hull radii in Dust mode, so
    /// the dust passes over her own-domain prisms and grows them.</item>
    /// </list>
    /// The mode is switched through <see cref="ButterflyAutopilotModeDriver"/>, the replicated press a human's right
    /// trigger travels; the kit is unchanged.
    /// </summary>
    public sealed class TigerMothDustRole : ArkEscortRoleBase
    {
        readonly ButterflyAutopilotModeDriver _modes = new();
        Fauna _target;
        bool _wantDust;
        float _angle;
        float _dustSeconds, _tendSeconds;

        public override string Name => "TigerMothDust";

        public override string Notes() => $"{Who} Tiger Moth: dust {_dustSeconds:0}s, tend {_tendSeconds:0}s";

        public override void Arm(ArkEscortPilot pilot)
        {
            base.Arm(pilot);
            _target = null;
            _angle = Seat * 120f;
        }

        public override void Disarm()
        {
            _modes.ReleaseAll();
            base.Disarm();
        }

        public override Vector3 Steer(ArkEscortContext ctx)
        {
            _target = ctx.Claim(Seat, _target);
            Vector3 up = Self ? Self.up : Vector3.up;
            if (_target)
            {
                Vector3 heart = ArkEscortContext.HeartOf(_target);
                float reach = EscortGeneRegistry.TigerMothDustReach;
                _wantDust = (heart - Position).sqrMagnitude <= reach * reach;
                return heart + up * EscortGeneRegistry.TigerMothDustHover;
            }

            var ark = ctx.Ark;
            if (!ark) return Station(ctx);
            _wantDust = true;
            _angle = Mathf.Repeat(_angle + 40f * Time.deltaTime, 360f);
            float r = ctx.HullRadius * EscortGeneRegistry.TigerMothTendRadius;
            Vector3 around = Quaternion.AngleAxis(_angle, ark.transform.up) * (ark.transform.right * r);
            return ark.Position + around + up * EscortGeneRegistry.TigerMothDustHover;
        }

        protected override void OnTick(ArkEscortContext ctx)
        {
            var self = Status?.Player;
            if (self != null) _modes.Drive(self, _wantDust);
            if (_wantDust) { if (_target) _dustSeconds += Time.deltaTime; else _tendSeconds += Time.deltaTime; }
        }
    }
}
