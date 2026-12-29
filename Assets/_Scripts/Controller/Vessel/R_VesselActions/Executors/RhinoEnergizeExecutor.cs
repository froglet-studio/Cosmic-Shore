using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using FMODUnity;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Rhino's <b>Energize Prisms</b> (Charge, passive; tuning <see cref="RhinoEnergizeConfigSO"/>, design
    /// <c>R_VesselActions/RHINO_REWORK.md</c> section 4). The plough hands every prism it moves to <see cref="Energize"/>;
    /// when its slide ends the prism is destroyed, scored to the Rhino's pilot, and a spherical wave runs out from where it
    /// stopped. A rival vessel the front passes loses petals as a <see cref="CombatHitClass.Debuff"/> hit (12 points), at most
    /// once per rival per <see cref="RhinoEnergizeConfigSO.HitCooldownSeconds"/>.
    ///
    /// <para><b>Recharge</b> (Charge level 5): the front also breaks every plain or shielded prism it passes, and each one
    /// sends out its own wave a generation later, up to <see cref="RhinoEnergizeConfigSO.MaxGenerations"/> generations and
    /// within the per-wave and per-chain caps. Super-shielded prisms stop a wave.</para>
    ///
    /// <para><b>Where it runs.</b> On every peer, like the plough that feeds it (prism contact is simulated per peer), and
    /// reading Charge and the Recharge bit at the REPLICATED level, so every peer bursts the same waves. The petal take is
    /// decided once, on the Rhino's owner (<see cref="ElementalTransfer.IsDecidedHere"/>), as the gore's is.</para>
    /// </summary>
    public sealed class RhinoEnergizeExecutor : ShipActionExecutorBase
    {
        [Header("Config")]
        [Tooltip("The wave's numbers. A passive ability's config is wired on its executor (vessel rule 20).")]
        [SerializeField] RhinoEnergizeConfigSO config;

        static readonly List<VesselStatus> s_vessels = new();
        static readonly List<Prism> s_prisms = new();

        sealed class Chain
        {
            public int Broken;
        }

        struct Pending
        {
            public Prism Prism;
            public Vector3 At;
            public float BurstAt;
        }

        sealed class Wave
        {
            public Vector3 Centre;
            public float Radius, Age;
            public int Generation, Broken;
            public bool Drawn;
            public Chain Chain;
            public readonly HashSet<Object> Struck = new();
            public readonly List<VesselStatus> Candidates = new();
            public readonly List<Prism> Prisms = new();
        }

        readonly List<Pending> _pending = new();
        readonly List<Wave> _waves = new();
        readonly List<Wave> _born = new();
        readonly Stack<Wave> _spare = new();
        IVesselStatus _status;

        public RhinoEnergizeConfigSO Config => config;

        /// <summary>Waves still sweeping or waiting to burst.</summary>
        public int ActiveWaves => _waves.Count + _pending.Count;

        public override void Initialize(IVesselStatus shipStatus)
        {
            _status = shipStatus;
            Clear();
            if (config == null)
                CSDebug.LogError($"[Rhino] {name}: RhinoEnergizeExecutor has no RhinoEnergizeConfig - ploughed prisms will not burst. " +
                                 "Wire Assets/_SO_Assets/VesselActions/Rhino/RhinoEnergizeConfig.asset on the prefab.");
        }

        /// <summary>
        /// The plough just landed <paramref name="prism"/> at <paramref name="at"/>; it bursts after
        /// <paramref name="slideSeconds"/> (or the config's own delay, when one is authored).
        /// </summary>
        public void Energize(Prism prism, Vector3 at, float slideSeconds)
        {
            if (config == null || _status == null || !prism || prism.destroyed) return;
            float delay = config.BurstDelaySeconds > 0f ? config.BurstDelaySeconds : Mathf.Max(0f, slideSeconds);
            _pending.Add(new Pending { Prism = prism, At = at, BurstAt = Time.time + delay });
        }

        /// <summary>A prism the plough moved broke on another before it could land: the wave bursts there at once.</summary>
        public void BurstAt(Vector3 at)
        {
            if (config == null || _status == null) return;
            StartWave(at, 1, new Chain(), 0f);
        }

        void Update()
        {
            if (config == null || _status == null) return;
            float now = Time.time;
            for (int i = _pending.Count - 1; i >= 0; i--)
            {
                var p = _pending[i];
                if (now < p.BurstAt) continue;
                _pending.RemoveAt(i);
                // A prism that has moved since (another plough, a pool reuse) or died some other way does not burst.
                if (!p.Prism || p.Prism.destroyed || (p.Prism.transform.position - p.At).sqrMagnitude > 1f) continue;
                p.Prism.Damage(Vector3.up * config.BreakImpactSpeed, _status.Domain, _status.PlayerName, devastate: true);
                StartWave(p.At, 1, new Chain(), 0f);
            }

            float dt = Time.deltaTime;
            for (int i = _waves.Count - 1; i >= 0; i--)
            {
                var w = _waves[i];
                w.Age += dt;
                if (w.Age < 0f) continue;
                if (!w.Drawn) Draw(w);
                Sweep(w, RhinoEnergizeMath.Front(w.Age, config.ExpandSeconds, w.Radius));
                if (w.Age >= config.ExpandSeconds)
                {
                    _waves.RemoveAt(i);
                    Recycle(w);
                }
            }
            if (_born.Count > 0)
            {
                _waves.AddRange(_born);
                _born.Clear();
            }
        }

        void StartWave(Vector3 at, int generation, Chain chain, float delay)
        {
            var w = _spare.Count > 0 ? _spare.Pop() : new Wave();
            w.Centre = at;
            w.Radius = config.RadiusFor(_status);
            w.Age = -delay;
            w.Generation = generation;
            w.Broken = 0;
            w.Drawn = false;
            w.Chain = chain;
            w.Struck.Clear();
            w.Candidates.Clear();
            w.Prisms.Clear();

            s_vessels.Clear();
            s_vessels.AddRange(VesselStatus.Live);
            float reach = w.Radius + 200f;
            for (int i = 0; i < s_vessels.Count; i++)
            {
                var v = s_vessels[i];
                if (v && (v.transform.position - at).sqrMagnitude <= reach * reach) w.Candidates.Add(v);
            }
            s_vessels.Clear();

            if (config.Recharges(_status) && generation <= config.MaxGenerations)
            {
                var index = PrismSpatialIndex.Instance;
                if (index != null && index.IsAvailable)
                {
                    index.QuerySphere(at, w.Radius, s_prisms);
                    for (int i = 0; i < s_prisms.Count; i++)
                    {
                        var p = s_prisms[i];
                        if (p && !p.destroyed && p.prismProperties is not { IsSuperShielded: true }) w.Prisms.Add(p);
                    }
                    s_prisms.Clear();
                }
            }
            _born.Add(w);
        }

        void Draw(Wave w)
        {
            w.Drawn = true;
            if (config.Look) StoatRipple.Spawn(w.Centre, w.Radius, config.Look);
            var reference = config.BurstEvent;
            if (reference.IsNull) return;
            var audio = AudioSystem.Instance;
            if (audio) audio.PlaySFXEvent(reference, w.Centre);
        }

        void Sweep(Wave w, float front)
        {
            float front2 = front * front;
            for (int i = 0; i < w.Candidates.Count; i++)
            {
                var v = w.Candidates[i];
                if (!v || w.Struck.Contains(v)) continue;
                if ((v.transform.position - w.Centre).sqrMagnitude > front2) continue;
                w.Struck.Add(v);
                Strike(v, w.Centre);
            }

            for (int i = w.Prisms.Count - 1; i >= 0; i--)
            {
                var p = w.Prisms[i];
                if (!p || p.destroyed) { w.Prisms.RemoveAt(i); continue; }
                Vector3 offset = p.transform.position - w.Centre;
                if (offset.sqrMagnitude > front2) continue;
                w.Prisms.RemoveAt(i);
                if (!RhinoEnergizeMath.MayBreak(w.Broken, config.MaxBrokenPerWave, w.Chain.Broken, config.MaxBrokenPerChain))
                {
                    w.Prisms.Clear();
                    break;
                }
                Vector3 dir = offset.sqrMagnitude > 1e-6f ? offset.normalized : Vector3.up;
                Vector3 at = p.transform.position;
                p.Damage(dir * config.BreakImpactSpeed, _status.Domain, _status.PlayerName, devastate: true);
                if (!p.destroyed) continue;
                w.Broken++;
                w.Chain.Broken++;
                if (w.Generation < config.MaxGenerations)
                    StartWave(at, w.Generation + 1, w.Chain, config.GenerationDelaySeconds);
            }
        }

        /// <summary>
        /// The front reached <paramref name="victimComponent"/>: a rival loses petals as a scored Debuff hit, decided once on
        /// the Rhino's owner. A warded rival (the latch asks <c>IsImmuneToElementalDebuff</c>) is neither scored on nor robbed.
        /// </summary>
        void Strike(VesselStatus victimComponent, Vector3 centre)
        {
            IVesselStatus victim = victimComponent;
            bool isOwner = _status is Component self && self && self.transform == victimComponent.transform;
            bool known = victim.Player != null && _status.Player != null;
            if (!StoatRippleMath.Strips(isOwner, known, known ? victim.Domain : Domains.Blue, known ? _status.Domain : Domains.Blue))
                return;
            if (VesselSilence.IsSilenced(_status)) return;
            if (!ElementalTransfer.IsDecidedHere(_status)) return;
            if (_status.Player is { IsNetworkOwner: false }) return;
            if (!CombatHitDrain.TryAdmitPetals(victim, _status, CombatHitClass.Debuff, config.HitCooldownSeconds,
                    ElementalDebuffSources.Explosion, CombatHitDrain.PetalsFor(CombatHitClass.Debuff)))
                return;
            Vector3 away = victimComponent.transform.position - centre;
            Vector3 throwV = (away.sqrMagnitude > 1e-6f ? away.normalized : Vector3.up) * config.ShedSpeed;
            ElementalTransfer.ApplyAllAuthoritative(ElementalTransferForm.Eject, victim, _status,
                RhinoEnergizeMath.DebuffPerElement, throwV, ElementalDebuffSources.Explosion);
            if (config.OnCombatHitLanded)
                config.OnCombatHitLanded.Raise(new CombatHitStats
                {
                    ShooterName = _status.PlayerName,
                    VictimName = victim.PlayerName,
                    HitClass = CombatHitClass.Debuff,
                });
        }

        void Recycle(Wave w)
        {
            w.Candidates.Clear();
            w.Struck.Clear();
            w.Prisms.Clear();
            w.Chain = null;
            _spare.Push(w);
        }

        void Clear()
        {
            _pending.Clear();
            for (int i = 0; i < _waves.Count; i++) Recycle(_waves[i]);
            for (int i = 0; i < _born.Count; i++) Recycle(_born[i]);
            _waves.Clear();
            _born.Clear();
        }

        // A vessel swap or despawn ends its waves (the drawn rings finish on their own).
        void OnDisable() => Clear();
    }

    /// <summary>The wave's pure rules, so <c>RhinoReworkTests</c> can hold them without a scene.</summary>
    public static class RhinoEnergizeMath
    {
        /// <summary>The Debuff class's fleet price per element, in normalized level units (12 points: 0.12).</summary>
        public static float DebuffPerElement =>
            CombatHitDrain.PointsFor(CombatHitClass.Debuff) / CombatHitDrain.PointsPerLevel * CombatHitDrain.NormalizedPerLevel;

        /// <summary>The front's radius <paramref name="age"/> seconds after the burst: eased out, full at
        /// <paramref name="expandSeconds"/>.</summary>
        public static float Front(float age, float expandSeconds, float radius)
        {
            if (age <= 0f) return 0f;
            float u = Mathf.Clamp01(age / Mathf.Max(1e-4f, expandSeconds));
            return radius * (1f - (1f - u) * (1f - u));
        }

        /// <summary>True while a wave that has broken <paramref name="waveBroken"/> prisms, in a chain that has broken
        /// <paramref name="chainBroken"/>, may break one more.</summary>
        public static bool MayBreak(int waveBroken, int perWave, int chainBroken, int perChain) =>
            waveBroken < perWave && chainBroken < perChain;
    }
}
