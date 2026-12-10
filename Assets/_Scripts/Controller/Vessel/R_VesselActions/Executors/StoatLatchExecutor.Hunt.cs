using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// What the neck latch lends the Stoat's omni crystal hunt, the Lookout (<see cref="StoatOmniHunt"/>;
    /// <c>R_VesselActions/STOAT_OMNI_HUNT.md</c>): its aim pass along any ray, and its lunge and bite on what that pass
    /// holds, with a longer give-up time and no wait for the cooldown. The hunt adds no prey rule, no lunge and no bite of
    /// its own: what may be hunted, how the Stoat flies there and what the bite does are the latch's, unchanged.
    /// </summary>
    public sealed partial class StoatLatchExecutor
    {
        /// <summary>One allowed prey the Lookout's view shows: what it is, where, and how big its ring is in the world.</summary>
        public struct HuntMark
        {
            public StoatLatchMath.Prey Prey;
            public Vector3 Point;
            public float Radius;
        }

        // How long a hunt's replicated press stays armed: the press runs in the same frame on the machine that sends it.
        const float HuntArmSeconds = 0.25f;

        bool _huntViewUp;
        bool _huntIgnoresCooldown;
        float _huntLungeSeconds;
        float _huntArmedUntil = float.NegativeInfinity;
        float _lungeMaxSeconds;

        bool HuntPressArmed => Time.time <= _huntArmedUntil;

        /// <summary>The Lookout's view went up or came down on this machine. While it is up the latch's own aim, ring and
        /// autopilot press stand down: the hunt aims, and the only bite is the pilot's.</summary>
        public void SetHuntView(bool up)
        {
            _huntViewUp = up;
            if (up)
            {
                _aim = default;
                HideRing();
            }
        }

        /// <summary>Every peer: the swing lets go when the omni crystal is taken (the latch's one call into the swing).</summary>
        public void LetGoOfSwingForHunt() => LetGoOfSwing();

        /// <summary>
        /// The latch's aim pass along the hunt's own ray: the prey nearest <paramref name="forward"/> from
        /// <paramref name="origin"/> inside the cone, no further than <paramref name="maxRange"/> from the hull. The
        /// latch's aim becomes that prey (or nothing). Every candidate that passed is added to <paramref name="marks"/>
        /// when a list is given. The hull's simulating machine only.
        /// </summary>
        public bool HuntAim(Vector3 origin, Vector3 forward, float cosCone, float maxRange, List<HuntMark> marks)
        {
            if (config == null || _status == null || _status.Player == null || _lunging) return false;
            var hull = _status.Transform;
            if (!hull) { _aim = default; return false; }
            SetAim(Sweep(origin, forward, hull.position, maxRange, cosCone, marks));
            return HasLock;
        }

        /// <summary>What <see cref="HuntAim"/> holds: the point the lunge would fly at and what kind of prey it is.</summary>
        public bool TryGetHuntLock(out HuntMark mark)
        {
            mark = default;
            if (!HasLock) return false;
            mark = new HuntMark
            {
                Prey = _aim.Prey,
                Point = _aim.Point,
                Radius = _aim.Prey == StoatLatchMath.Prey.Creature
                    ? Mathf.Max(config.RingMinRadius, _aim.BodyRadius * config.RingBodyScale)
                    : config.RingHullRadius,
            };
            return true;
        }

        /// <summary>
        /// The pilot's bite from the Lookout's view (the hull's simulating machine, which is where the view is): the
        /// latch's own lunge at what <see cref="HuntAim"/> holds, allowed <paramref name="maxSeconds"/> before it gives
        /// up. False when nothing is held, a lunge is flying, or the latch cools and may not be skipped.
        /// </summary>
        public bool HuntLunge(float maxSeconds, bool ignoreCooldown)
        {
            if (config == null || _status == null || _status.Player == null) return false;
            if (!MantaStingActionExecutor.IsSimAuthority(_status)) return false;
            if (_lunging || !HasLock || (Cooling && !ignoreCooldown)) return false;
            _huntLungeSeconds = maxSeconds;
            LetGoOfSwing();
            BeginLunge();
            return _lunging;
        }

        /// <summary>
        /// An AI Stoat's one bite after an omni crystal: the same LT through the replicated path its own latch presses
        /// (input only), armed so that press takes the prey <see cref="HuntAim"/> holds instead of its nose's, flies the
        /// longer lunge and may skip the cooldown. False when nothing is held or the latch is bound to no input yet.
        /// </summary>
        public bool HuntPressReplicated(float maxSeconds, bool ignoreCooldown)
        {
            if (config == null || _status == null || !HasLock || _lunging) return false;
            var handler = _status.ActionHandler;
            if (!handler || !ResolveBoundInput(handler, out var ie)) return false;
            _huntLungeSeconds = maxSeconds;
            _huntIgnoresCooldown = ignoreCooldown;
            _huntArmedUntil = Time.time + HuntArmSeconds;
            _aiLastLatchAt = Time.time;
            handler.PerformShipControllerActionsReplicated(ie);
            handler.StopShipControllerActionsReplicated(ie);
            return true;
        }
    }
}
