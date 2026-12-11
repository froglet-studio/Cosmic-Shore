using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Thresher as a <b>Nuke</b> on escort (Shombith, 2026-11-29: the vanilla six play every voyage). Its wrecking
    /// ball is passive and always destructive: below smash speed it destroys the rival prisms it touches, so a creature's
    /// health prisms break on contact. The hull never needs to hit the creature itself; it flies a pass that drags the
    /// ball through the body: a point beside the heart (<c>ai.thresher.sideSwing</c>) and past it along the pass
    /// (<c>ai.thresher.overshoot</c>), the side flipping each pass so the chain's swing crosses the body both ways. The
    /// kit's own controls (Mass Mode, Winch, Plant) stay with the hull's pilot: this role presses nothing.
    /// </summary>
    public sealed class ThresherBallRole : ArkEscortRoleBase
    {
        Fauna _target;
        float _side = 1f;
        int _passes;

        public override string Name => "ThresherBall";

        public override string Notes() => $"{Who} Thresher: {_passes} passes";

        public override void Arm(ArkEscortPilot pilot)
        {
            base.Arm(pilot);
            _target = null;
            _passes = 0;
        }

        public override Vector3 Steer(ArkEscortContext ctx)
        {
            var claimed = ctx.Claim(Seat, _target);
            if (claimed != _target) { _target = claimed; _side = -_side; _passes++; }
            if (!_target) return Station(ctx);

            Vector3 heart = ArkEscortContext.HeartOf(_target);
            Vector3 to = heart - Position;
            Vector3 pass = to.sqrMagnitude > 1e-4f ? to.normalized : Heading;
            // Once the heart is behind the hull, the pass is done: turn round for the next one from the other side.
            if (Vector3.Dot(pass, Heading) < 0f && to.magnitude < EscortGeneRegistry.ThresherOvershoot)
            {
                _side = -_side;
                _passes++;
            }
            Vector3 beside = Vector3.Cross(pass, Vector3.up);
            if (beside.sqrMagnitude < 1e-4f) beside = Vector3.Cross(pass, Vector3.right);
            return heart + pass * EscortGeneRegistry.ThresherOvershoot + beside.normalized * (_side * EscortGeneRegistry.ThresherSideSwing);
        }
    }
}
