using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using FMODUnity;
using Reflex.Attributes;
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

        [Header("Energy volley (omni crystal)")]
        [Tooltip("Energy a rival prism stolen by one of this Urchin's spikes is worth.")]
        [SerializeField, Min(0f)] float energyPerSteal = 1f;

        [Tooltip("Energy a rival vessel hit by one of this Urchin's spikes is worth.")]
        [SerializeField, Min(0f)] float energyPerVesselHit = 10f;

        [Tooltip("Energy that makes a FULL volley. Less still fires, scaled down to the floor below.")]
        [SerializeField, Min(1f)] float energyForFullVolley = 100f;

        [Tooltip("Spikes in the smallest volley (any energy above zero).")]
        [SerializeField, Range(2, 64)] int volleyMinSpikes = 6;

        [Header("Lime Sense (Charge level 5)")]
        [Tooltip("Edge colour while a rival vessel or a creature is in reach. Authored from the " +
                 "colour set's lime and worn through ColorTrace, so a palette swap recolours it.")]
        [SerializeField] Color limeSenseColor = new(0.59f, 0.92f, 0.16f, 1f);
        [Tooltip("Vignette intensity at full sense.")]
        [SerializeField, Range(0f, 1f)] float limeSenseIntensity = 0.35f;
        [Tooltip("Vignette smoothness at full sense.")]
        [SerializeField, Range(0.01f, 1f)] float limeSenseSmoothness = 0.6f;
        [Tooltip("Seconds the edge takes to fade in or out.")]
        [SerializeField] float limeSenseFadeSeconds = 0.25f;
        [Tooltip("Seconds between reach checks (a sphere query and a walk of the roster).")]
        [SerializeField] float limeSenseProbeSeconds = 0.2f;

        [Header("Audio")]
        [Tooltip("FMOD event for a shot. Leave empty for silence.")]
        [SerializeField] EventReference shotEvent;

        [Tooltip("FMOD event for the energy volley. Leave empty for silence.")]
        [SerializeField] EventReference volleyEvent;

        // Energy accrues from steals and hits that every peer re-executes (the cascade is
        // deterministic and runs on every machine), so each peer holds the same meter and fires
        // the same volley when the crystal impact runs there. Keyed by the vessel so a projectile
        // effect can find its shooter's meter without a component search per contact.
        static readonly Dictionary<IVesselStatus, UrchinSnipeActionExecutor> s_byVessel = new();
        float _energy;

        /// <summary>The meter of the Urchin that owns <paramref name="status"/>, or null.</summary>
        public static UrchinSnipeActionExecutor For(IVesselStatus status)
            => status != null && s_byVessel.TryGetValue(status, out var e) && e ? e : null;

        /// <summary>Stored energy, 0..<see cref="EnergyForFullVolley"/> (the omni card's fill).</summary>
        public float Energy => _energy;
        public float EnergyForFullVolley => energyForFullVolley;
        public float Energy01 => Mathf.Clamp01(_energy / energyForFullVolley);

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
            if (_status != null && s_byVessel.TryGetValue(_status, out var mine) && mine == this) s_byVessel.Remove(_status);
            _status = shipStatus;
            if (_status != null) s_byVessel[_status] = this;
            _energy = 0f;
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
            TickLimeSense();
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

        /// <summary>A spike of this Urchin stole a rival prism.</summary>
        public void CreditSteal() => _energy = Mathf.Min(energyForFullVolley, _energy + energyPerSteal);

        /// <summary>A spike of this Urchin hit a rival vessel.</summary>
        public void CreditVesselHit() => _energy = Mathf.Min(energyForFullVolley, _energy + energyPerVesselHit);

        /// <summary>
        /// The omni crystal's ability (Garrett 2026-12-11: it fires "on impact with the omnicrystal"):
        /// spend the stored energy on a burst in every direction whose spikes are Snipe shots - Snipe's
        /// speed and flight time, Space's reach, Charge's counts and depth. Full energy throws the
        /// level's full burst count; less scales down to <see cref="volleyMinSpikes"/>; none does nothing.
        /// </summary>
        public bool FireEnergyVolley()
        {
            if (_energy <= 0f || !gun || !gun.isActiveAndEnabled || !_scopeConfig) return false;
            var curves = _scopeConfig.SpikeCurves;
            if (!curves) return false;

            int full = curves.ChargedSpikeCount(1f, _status);
            int spikes = Mathf.Clamp(Mathf.RoundToInt(Mathf.Lerp(volleyMinSpikes, full, Energy01)),
                                     Mathf.Min(volleyMinSpikes, full), 64);
            float rangeScale = _scopeConfig.ResolveRangeScale(_status);

            gun.ChainRangeScale = rangeScale;
            gun.ChainRangeFalloff = curves.ResolveRangeFalloff(_status);
            gun.ChainVolleySize = curves.ResolveChainVolley(_status);
            gun.FireGun(muzzle, _scopeConfig.ProjectileSpeed * rangeScale, _status.Course * _status.Speed,
                        _scopeConfig.ProjectileScale, true, _scopeConfig.ProjectileTime, 0,
                        FiringPatterns.Spherical, curves.ResolveGenerations(_status), sphericalPoints: spikes);
            gun.ChainVolleySize = 0;

            _energy = 0f;
            if (!volleyEvent.IsNull && AudioSystem.Instance) AudioSystem.Instance.PlaySFXEvent(volleyEvent, muzzle.position);
            return true;
        }

        void OnDisable()
        {
            _charging = null;
            ClearScope();
            if (_senseDriving) DriveSense(0f);
        }

        // ---------------- Lime Sense (Charge level 5) ----------------

        [Inject] GameDataSO gameData;

        static readonly Collider[] s_senseHits = new Collider[64];
        static int s_senseMask = -1;
        float _senseWeight;
        bool _senseOn, _senseDriving;
        float _nextSense;

        /// <summary>
        /// The local pilot's edge glows lime while a rival vessel or a creature is inside the reach
        /// a shot would cover right now: Snipe's range on a rail, the spike's range off it. A look on
        /// the machine that shows it; it changes nothing in the world.
        /// </summary>
        void TickLimeSense()
        {
            bool local = _status != null && _status.IsLocalUser && !_status.IsInitializedAsAI;
            var abilities = local ? _status.ElementalAbilityHandler : null;
            if (abilities == null || !abilities.IsUpgradeActive(Element.Charge) || !_scopeConfig)
            {
                if (_senseDriving) DriveSense(0f);
                return;
            }

            if (Time.time >= _nextSense)
            {
                _nextSense = Time.time + Mathf.Max(0.02f, limeSenseProbeSeconds);
                _senseOn = SenseInReach(SenseRange());
            }
            float w = Mathf.MoveTowards(_senseWeight, _senseOn ? 1f : 0f,
                Time.deltaTime / Mathf.Max(0.01f, limeSenseFadeSeconds));
            if (w != _senseWeight || (w > 0f && !_senseDriving)) DriveSense(w);
        }

        float SenseRange()
        {
            if (Riding) return _scopeConfig.ResolveRange(_status);
            var spike = _scopeConfig.SpikeCurves;
            return spike ? spike.ProjectileSpeed * spike.ResolveRangeScale(_status) * spike.ProjectileTime : 0f;
        }

        bool SenseInReach(float range)
        {
            if (!(range > 0f) || !_status.Transform) return false;
            Vector3 at = _status.Transform.position;
            float r2 = range * range;

            if (gameData != null)
                foreach (var player in gameData.Players)
                {
                    if (player.Domain == _status.Domain || player.Vessel == null) continue;
                    var t = player.Vessel.Transform;
                    if (t && (t.position - at).sqrMagnitude <= r2) return true;
                }

            if (s_senseMask == -1) s_senseMask = ~LayerMask.GetMask("TrailBlocks", "Mound", "Crystals", "UI");
            int n = Physics.OverlapSphereNonAlloc(at, range, s_senseHits, s_senseMask, QueryTriggerInteraction.Collide);
            for (int i = 0; i < n; i++)
            {
                var fauna = s_senseHits[i] ? s_senseHits[i].GetComponentInParent<Fauna>() : null;
                if (fauna && fauna.IsAlivePrey) return true;
            }
            return false;
        }

        void DriveSense(float weight)
        {
            _senseWeight = weight;
            _senseDriving = weight > 0f;
            var post = PostProcessingManager.Instance;
            if (!post) return;
            post.SetSenseVignette(weight, ColorTrace.Retrace(ColorTrace.Ui, limeSenseColor),
                limeSenseIntensity, limeSenseSmoothness);
        }

        void OnDestroy()
        {
            if (_status != null && s_byVessel.TryGetValue(_status, out var mine) && mine == this) s_byVessel.Remove(_status);
        }
    }
}
