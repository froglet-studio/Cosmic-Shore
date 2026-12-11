using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Swordfish as a <b>Sapper</b> on escort (Shombith, 2026-11-29: the vanilla six play every voyage). Its sword
    /// hand (<see cref="SwordfishSwordAutopilot"/>, carried by the hull) already swings at the nearest hostile prism in
    /// reach and energizes beside hardened mass, through the trigger mirrors a pilot's fingers use. What the hull lacked
    /// on escort was a reason to be near a creature: this role flies it past the claimed creature's heart, a blade's
    /// standoff to one side (<c>ai.swordfish.standoff</c>) so the blade, not the nose, meets the body, and holds station
    /// on the Ark's flank with nothing to cut. It presses nothing itself.
    /// </summary>
    public sealed class SwordfishBladeRole : ArkEscortRoleBase
    {
        Fauna _target;
        int _cuts;

        public override string Name => "SwordfishBlade";

        public override string Notes() => $"{Who} Swordfish: {_cuts} creatures cut at";

        public override void Arm(ArkEscortPilot pilot)
        {
            base.Arm(pilot);
            _target = null;
            _cuts = 0;
        }

        public override Vector3 Steer(ArkEscortContext ctx)
        {
            var claimed = ctx.Claim(Seat, _target);
            if (claimed && claimed != _target) _cuts++;
            _target = claimed;
            if (!_target) return Station(ctx);

            Vector3 heart = ArkEscortContext.HeartOf(_target);
            Vector3 to = heart - Position;
            Vector3 pass = to.sqrMagnitude > 1e-4f ? to.normalized : Heading;
            Vector3 beside = Vector3.Cross(pass, Vector3.up);
            if (beside.sqrMagnitude < 1e-4f) beside = Vector3.Cross(pass, Vector3.right);
            return heart + beside.normalized * EscortGeneRegistry.SwordfishStandoff;
        }
    }
}
