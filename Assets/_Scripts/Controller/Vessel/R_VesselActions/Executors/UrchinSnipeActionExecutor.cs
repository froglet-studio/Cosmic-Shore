using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using FMODUnity;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Fires the reworked Urchin's Snipe (<see cref="UrchinSnipeActionSO"/>) and draws its scope.
    /// Per-vessel state (the charge clock, the cooldown, the lit prism) lives here, never on the
    /// shared asset. The press and release only count while the hull is riding a trail; a press
    /// in open space does nothing, and losing the rail mid-hold drops the charge unfired.
    /// </summary>
    public class UrchinSnipeActionExecutor : ShipActionExecutorBase
    {
        [Tooltip("The gun that spawns spikes (the spike executor's gun: same pools, same chain).")]
        [SerializeField] Gun gun;

        [Tooltip("Where the long spike leaves the hull. Its direction is the hull's facing, which " +
                 "on a rail is where the left stick points.")]
        [SerializeField] Transform muzzle;

        [Tooltip("The Snipe asset this hull binds. The scope shows from the moment the hull rides, " +
                 "before the first press, so it reads its probe numbers from here.")]
        [SerializeField] UrchinSnipeActionSO scopeConfig;

        [Header("Audio")]
        [Tooltip("FMOD event for a shot. Leave empty for silence.")]
        [SerializeField] EventReference shotEvent;

        IVesselStatus _status;
        UrchinSnipeActionSO _charging;
        float _chargeStart;
        float _nextShot;
        UrchinSnipeActionSO _scopeConfig;
        float _nextProbe;
        Prism _lit;
        readonly List<Prism> _probe = new();

        /// <summary>The scope is out: the hull is riding a trail with Snipe bound.</summary>
        public bool ScopeOut => _scopeConfig && Riding;

        /// <summary>The prism the shot would hit now, or null.</summary>
        public Prism ScopedPrism => _lit;

        bool Riding => _status != null && _status.IsAttached && _status.AttachedPrism;

        public override void Initialize(IVesselStatus shipStatus)
        {
            _status = shipStatus;
            if (gun) gun.Initialize(shipStatus);
            if (!muzzle) muzzle = transform;
            _charging = null;
            ClearScope();
            _scopeConfig = scopeConfig;
        }

        public void Begin(UrchinSnipeActionSO so)
        {
            if (!so) return;
            _scopeConfig = so;
            if (!Riding || Time.time < _nextShot) return;
            _charging = so;
            _chargeStart = Time.time;
        }

        public void End(UrchinSnipeActionSO so)
        {
            if (!so || _charging != so) return;
            _charging = null;
            if (!Riding) return; // left the rail mid-hold: the charge is dropped
            Fire(so, Time.time - _chargeStart);
        }

        void Fire(UrchinSnipeActionSO so, float held)
        {
            if (!gun || !gun.isActiveAndEnabled) return;
            var curves = so.SpikeCurves;

            bool charged = held >= so.MinChargeSeconds && curves;
            int generations = charged ? Mathf.Max(1, curves.ResolveGenerations(_status)) : 0;
            float rangeScale = so.ResolveRangeScale(_status);

            gun.ChainRangeScale = rangeScale;
            gun.ChainRangeFalloff = curves ? curves.ResolveRangeFalloff(_status) : 1f;
            gun.ChainVolleySize = charged
                ? UrchinSnipeActionSO.ChargedChainVolley(so.Charge01(held), curves.ResolveChainVolley(_status))
                : 0;

            Vector3 aim = _status.Transform ? _status.Transform.forward : muzzle.forward;
            Vector3 inherited = _status.Course * _status.Speed;
            gun.FireGun(muzzle, so.ProjectileSpeed * rangeScale, inherited, so.ProjectileScale, true,
                        so.ProjectileTime, 0, FiringPatterns.Default, generations, aimDirection: aim);
            gun.ChainVolleySize = 0;

            _nextShot = Time.time + so.CooldownSeconds;
            if (!shotEvent.IsNull && AudioSystem.Instance) AudioSystem.Instance.PlaySFXEvent(shotEvent, muzzle.position);
        }

        void Update()
        {
            if (_charging && !Riding) _charging = null;
            if (!_scopeConfig || !Riding) { ClearScope(); return; }
            // The scope is a look on the machine that shows it: only the local pilot draws it.
            if (!_status.IsLocalUser || _status.IsInitializedAsAI) { ClearScope(); return; }
            if (Time.time < _nextProbe) return;
            _nextProbe = Time.time + _scopeConfig.ScopeProbeSeconds;
            Light(ProbeTarget());
        }

        /// <summary>The first prism along the aim inside the spike's range that is not the rail underfoot.</summary>
        Prism ProbeTarget()
        {
            var index = PrismSpatialIndex.EnsureInstance();
            if (index == null || !_status.Transform) return null;
            Vector3 from = muzzle.position;
            Vector3 dir = _status.Transform.forward;
            float range = _scopeConfig.ResolveRange(_status);
            _probe.Clear();
            index.QuerySegment(from, from + dir * range, _scopeConfig.ScopeProbeRadius, _probe);

            Prism best = null;
            float bestAlong = float.MaxValue;
            var underfoot = _status.AttachedPrism;
            foreach (var p in _probe)
            {
                if (!p || p == underfoot || p.Domain == _status.Domain) continue; // own mass is not a target
                float along = Vector3.Dot(p.transform.position - from, dir);
                if (along <= 0f || along >= bestAlong) continue;
                best = p;
                bestAlong = along;
            }
            return best;
        }

        void Light(Prism target)
        {
            if (target == _lit) return;
            float fade = _scopeConfig ? _scopeConfig.ScopeFadeSeconds : 0f;
            if (_lit) _lit.SetColorLift(0f, fade);
            _lit = target;
            if (_lit) _lit.SetColorLift(_scopeConfig.ScopeLift, fade);
        }

        void ClearScope()
        {
            if (_lit) _lit.SetColorLift(0f, _scopeConfig ? _scopeConfig.ScopeFadeSeconds : 0f);
            _lit = null;
        }

        void OnDisable()
        {
            _charging = null;
            ClearScope();
        }
    }
}
