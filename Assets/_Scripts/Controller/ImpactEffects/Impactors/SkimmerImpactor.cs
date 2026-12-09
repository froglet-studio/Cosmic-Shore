using System;
using System.Collections.Generic;
using CosmicShore.Gameplay;
using UnityEngine;
using UnityEngine.Serialization;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
namespace CosmicShore.Gameplay
{
    public class SkimmerImpactor : ImpactorBase
    {
        [FormerlySerializedAs("shipSkimmerEffectsSO")]
        [Header("Effect lists")]
        // [SerializeField] VesselSkimmerEffectsSO[] vesselSkimmerEffectsSO;
        // [SerializeField] SkimmerPrismEffectSO[] skimmerPrismEffectsSO;
        // [SerializeField] SkimmerCrystalEffectSO[] skimmerCrystalEffectsSO;
        [SerializeField]
        private SkimmerImpactorDataContainerSO skimmerImpactorDataContainer;

        /// <summary>
        /// Effect container for this skimmer - exposed so the vessel-level confirmed-joust
        /// dispatch (VesselImpactor.ExecuteJoustImpact) can locate the joust effect config
        /// wired to this vessel without duplicating the reference.
        /// </summary>
        public SkimmerImpactorDataContainerSO EffectContainer => skimmerImpactorDataContainer;

        //[Header("Block-Stay effects (tick while skimming)")] [SerializeField]
        //SkimmerPrismEffectSO[] skimmerPrismStayEffectsSO; // TODO -> Add to the container

        [Header("Refs")] [SerializeField] private Skimmer skimmer;
        public Skimmer Skimmer => skimmer;

        VesselImpactor _hull;
        Transform _hullOf;

        /// <summary>Whether this skimmer's hull meets prisms now (<see cref="VesselImpactor.TakesPrismsByContact"/>; true
        /// without a hull). The hull is looked up once per vessel, not per contact.</summary>
        bool HullTakesPrisms()
        {
            var t = skimmer ? skimmer.VesselStatus?.Transform : null;
            if (!t) return true;
            if (t != _hullOf) { _hullOf = t; t.TryGetComponent(out _hull); }
            return !_hull || _hull.TakesPrismsByContact;
        }
        public override Domains OwnDomain => Skimmer.Domain;
        // Null-safe: the shell-contact tier polls this every frame for registered
        // probes (not just inside trigger callbacks), so an unwired skimmer ref
        // must read as uninitialized rather than throw.
        protected override bool isInitialized => skimmer != null && skimmer.IsInitialized;

        // runtime state (moved from Skimmer)
        readonly Dictionary<string, float> _skimStartTimes = new();

        // Prisms currently inside this skimmer's BOX trigger (shell-owned contacts are
        // tracked by PrismShellContactManager instead). Maintained on enter/exit so the
        // Rhino energy sword can, on its energize rising edge, re-run its prism effects
        // against a prism that was already overlapping the blade before it ignited (no
        // fresh OnTriggerEnter fires for it). Generic + cheap; only the Rhino path calls
        // ReapplyPrismEffectsToOverlapping.
        //
        // Each entry remembers the LIFE it was recorded against (prismProperties.TimeCreated, which
        // Prism.Initialize re-stamps on every pool issue). A prism the blade destroys disables its
        // collider, so no OnTriggerExit ever removes it; once the pool hands it out again it is
        // alive, so `destroyed` no longer catches it either. Without the stamp the next ignition
        // re-ran the sword's effects on that recycled prism wherever the pool had placed it.
        readonly Dictionary<PrismImpactor, float> _overlappingPrisms = new();
        readonly List<KeyValuePair<PrismImpactor, float>> _reapplyBuffer = new();

        // Hulls currently inside this skimmer's trigger, counted per entering collider (a hull is
        // several colliders, and leaving through one is not leaving). Kept only while the container
        // carries an effect that RepeatsWhileInside, so every other skimmer pays nothing; the Tiger
        // Moth's dust re-runs those effects every frame through ReapplyVesselEffectsToOverlapping.
        readonly Dictionary<VesselImpactor, int> _overlappingVessels = new();
        readonly List<VesselImpactor> _vesselReapplyBuffer = new();
        //private int ActivelySkimmingBlockCount;
        //[HideInInspector]
        public float CombinedWeight; // exposed for effects that need it

        // ------------------------------------------------------------------
        // Trigger callbacks moved here

        //float scale;
        public float SqrSweetSpot;
        //float sigma;

        // Cached trigger sphere so the skim feel can scale by how close a prism passed to the
        // skimmer centre without a per-impact GetComponent on a dense-trail hot path.
        SphereCollider _sphereCollider;
        bool _sphereLookedUp;

        /// <summary>
        /// World-space radius of the skimmer's trigger sphere. Tracks the runtime SPACE-reach
        /// resize via lossyScale; falls back to half the scale if no sphere collider is present.
        /// </summary>
        public float SphereWorldRadius
        {
            get
            {
                if (!_sphereLookedUp)
                {
                    _sphereLookedUp = true;
                    TryGetComponent(out _sphereCollider);
                }
                float lossy = transform.lossyScale.x;
                return _sphereCollider != null ? _sphereCollider.radius * lossy : lossy * 0.5f;
            }
        }

        //float minMaturePrismSqrDistance;
        //Prism minMaturePrism;
        //PrismImpactor minPrismImpactor;

        //private void Start()
        //{

        //    scale = skimmer.transform.localScale.x;
        //    SqrSweetSpot = scale * scale / 16f;
        //    sigma = SqrSweetSpot / 2.355f;
        //}

        // Shell-tier probes: this skimmer's own colliders (the sphere; on the Rhino
        // also the sword capsule) measured against shielded prisms' analytic shells
        // by PrismShellContactManager. The component set is cached once — world
        // poses are re-read every frame, so runtime scale drivers need no events.
        Collider[] _probeColliders;

        void OnEnable()
        {
            _probeColliders ??= GetComponents<Collider>();
            PrismShellContactManager.RegisterProbeOwner(this, _probeColliders);
        }

        void OnDisable()
        {
            PrismShellContactManager.UnregisterProbeOwner(this);
            // Disabled colliders fire no OnTriggerExit, so the overlap set would go stale.
            _overlappingPrisms.Clear();
            _overlappingVessels.Clear();
        }

        /// <summary>
        /// Re-runs, against every hull standing inside this skimmer, only the vessel effects that
        /// <see cref="VesselSkimmerEffectsSO.RepeatsWhileInside"/>. A skimmer runs its vessel effects on
        /// ENTRY; the Tiger Moth's dust calls this every frame from <c>ButterflyDustField</c> so its
        /// shred keeps taking while a rival stays in the dust (the reporter's latch paces it). The
        /// vessel twin of <see cref="ReapplyPrismEffectsToOverlapping"/>.
        /// </summary>
        public void ReapplyVesselEffectsToOverlapping()
        {
            if (!isInitialized || _overlappingVessels.Count == 0) return;
            if (IsEffectContainerMissing(skimmerImpactorDataContainer, nameof(skimmerImpactorDataContainer)))
                return;
            var evs = skimmerImpactorDataContainer.VesselSkimmerEffects;
            if (!DoesEffectExist(evs)) return;

            _vesselReapplyBuffer.Clear();
            _vesselReapplyBuffer.AddRange(_overlappingVessels.Keys);
            for (int v = 0; v < _vesselReapplyBuffer.Count; v++)
            {
                var shipImpactor = _vesselReapplyBuffer[v];
                // A hull that left without an exit (despawned, swapped, its colliders switched off).
                if (!shipImpactor || !shipImpactor.isActiveAndEnabled || shipImpactor.Vessel?.VesselStatus == null)
                {
                    _overlappingVessels.Remove(shipImpactor);
                    continue;
                }
                for (int i = 0; i < evs.Length; i++)
                {
                    var ev = evs[i];
                    if (!ev || !ev.RepeatsWhileInside) continue;
                    try { ev.Execute(shipImpactor, this); } catch (System.Exception ex) { ReportEffectThrow(ex, ev); }
                }
            }
        }

        bool TracksStandingVessels()
        {
            var evs = skimmerImpactorDataContainer ? skimmerImpactorDataContainer.VesselSkimmerEffects : null;
            if (evs == null) return false;
            for (int i = 0; i < evs.Length; i++)
                if (evs[i] && evs[i].RepeatsWhileInside) return true;
            return false;
        }

        /// <summary>
        /// Re-runs this skimmer's prism effects against every prism currently inside its
        /// box trigger. The Rhino energy sword calls this on its ENERGIZE rising edge: a
        /// prism resting against the blade when it ignites sees no fresh OnTriggerEnter,
        /// so the standing overlap is re-dispatched through the same effect chain (its
        /// shell-tier counterpart is PrismShellContactManager.RedispatchPairsForOwner).
        /// Shell-owned prisms are skipped here for exact parity with AcceptImpactee's
        /// suppression — the shell tier owns those pairs.
        /// <para><paramref name="superShieldedOnly"/> limits the replay to SUPER-shielded mass, which
        /// is all an ignition exists to reach. Replaying every standing contact also gave a shielded
        /// prism resting in the blade a second slice for free (the Space-5 Breaker's whole effect).</para>
        /// </summary>
        public void ReapplyPrismEffectsToOverlapping(bool superShieldedOnly = false)
        {
            if (!isInitialized || _overlappingPrisms.Count == 0) return;
            if (IsEffectContainerMissing(skimmerImpactorDataContainer, nameof(skimmerImpactorDataContainer)))
                return;
            var esp = skimmerImpactorDataContainer.SkimmerPrismEffects;
            if (!DoesEffectExist(esp)) return;

            _reapplyBuffer.Clear();
            _reapplyBuffer.AddRange(_overlappingPrisms);
            for (int i = 0; i < _reapplyBuffer.Count; i++)
            {
                var prismImpactor = _reapplyBuffer[i].Key;
                var prism = prismImpactor ? prismImpactor.Prism : null;
                if (prism == null || prism.destroyed || prism.prismProperties == null
                    || prism.prismProperties.TimeCreated != _reapplyBuffer[i].Value)
                {
                    _overlappingPrisms.Remove(prismImpactor);
                    continue;
                }
                if (PrismShellContactManager.ShellOwnsContact(prism))
                    continue;
                if (superShieldedOnly && !prism.prismProperties.IsSuperShielded)
                    continue;
                for (int e = 0; e < esp.Length; e++)
                {
                    if (IsEffectSlotEmpty(esp[e], skimmerImpactorDataContainer,
                            nameof(SkimmerImpactorDataContainerSO.SkimmerPrismEffects), e))
                        continue;
                    var ep = esp[e];
                    try { ep.Execute(this, prismImpactor); } catch (System.Exception ex) { ReportEffectThrow(ex, ep); }
                }
            }
        }

        void OnTriggerStay(Collider other)
        {
            if (!isInitialized)
                return;
            
            if (skimmer.AllowVaccumCrystal && other.TryGetComponent<Crystal>(out var crystal)
                && !crystal.IsEmbedded) // a living lifeform's heart is never vacuumed out of its body
            {
                // NEW -> Vaccum logic transferred from skimmer to crystal, to reduce crystal dependency
                crystal.Vacuum(transform.position, skimmer.VaccumAmount);
                // skimmer.TryVacuumCrystal(crystal);
                // no return; a Crystal may also have a TrailBlock? (unlikely, safe to continue)
            }

            //// TrailBlock: compute combined weight & run stay effects
            //if (!other.TryGetComponent<PrismImpactor>(out var prismImpactor)) return;
            //var prism = prismImpactor.Prism;
            //if (!skimmer.AffectSelf && prism.Domain == skimmer.VesselStatus.Domain) return;

            //// ensure we started skimming
            //StartSkimIfNeeded(prism.ownerID);

            //// choose “mature & nearest” block per your old logic
            //// if (Time.time - prism.prismProperties.TimeCreated <= 4f) return;
            // if ((Time.time - prism.prismProperties.TimeCreated) < 0.25f) return;
            
            //float sqrDistance = (skimmer.transform.position - other.transform.position).sqrMagnitude;
            
            //minMaturePrismSqrDistance = Mathf.Min(minMaturePrismSqrDistance, sqrDistance);
            


            //if (sqrDistance != minMaturePrismSqrDistance) return;

            //minMaturePrism = prism;
            //minPrismImpactor = prismImpactor;
        }

        //private void FixedUpdate()
        //{
        //    if (minMaturePrism)
        //    {
        //        float distanceWeight = Skimmer.ComputeGaussian(minMaturePrismSqrDistance, SqrSweetSpot, sigma);
        //        float directionWeight = Vector3.Dot(skimmer.VesselStatus.Transform.forward, minMaturePrism.transform.forward);

        //        ExecuteBlockStayEffects(distanceWeight * Mathf.Abs(directionWeight), minPrismImpactor);
        //    }
        //    minMaturePrism = null;
        //    minPrismImpactor = null;
        //    minMaturePrismSqrDistance = Mathf.Infinity;
        //}

        void OnTriggerExit(Collider other)
        {
            if (!isInitialized)
                return;

            if (_overlappingVessels.Count > 0 && other.TryGetComponent(out ImpactCollider impactCollider)
                && impactCollider.Impactor is VesselImpactor leaving)
            {
                if (_overlappingVessels.TryGetValue(leaving, out int inside))
                {
                    if (inside <= 1) _overlappingVessels.Remove(leaving);
                    else _overlappingVessels[leaving] = inside - 1;
                }
                return;
            }

            if (!other.TryGetComponent<PrismImpactor>(out var prismImpactor)) return;
            var prism = prismImpactor.Prism;

            // The box-overlap set tracks BOX residency only, so a box exit always drops
            // the entry — even when the shell tier owns the prism's contact semantics
            // (e.g. a prism shielded mid-overlap), or the record leaks forever.
            _overlappingPrisms.Remove(prismImpactor);

            // Symmetric with the enter-side suppression: while the shell tier owns
            // this prism's contact, exiting the (smaller) box must not tear down
            // the skim bookkeeping the shell contact added - the shell tier's own
            // exit (NotifyShellContactExit) handles it.
            if (PrismShellContactManager.ShellOwnsContact(prism))
                return;
            if (!skimmer.AffectSelf && prism.Domain == skimmer.VesselStatus.Domain) return;

            if (!_skimStartTimes.Remove(prism.ownerID)) return;

            //ActivelySkimmingBlockCount = Mathf.Max(0, ActivelySkimmingBlockCount - 1);

            // if (ActivelySkimmingBlockCount < 1)
            //     ExecuteBlockStayEffects(0f, prismImpactor); // stop effects when no longer skimming anything
        }

        // ------------------------------------------------------------------

        protected override void AcceptImpactee(IImpactor impactee)
        {
            if (!isInitialized)
                return;

            // The legacy Components/Skimmer.prefab predated the container refactor, so the six
            // vessels that nest it without a per-instance override (Urchin, Manta, Grizzly,
            // Shrike, Termite, Falcon) ran this impactor with a null container. Every branch
            // below derefs it before its secondary calls, so a bare deref threw per contact —
            // an exception storm inside PhysX callbacks that froze the editor. The prefab now
            // defaults to NoEffectsSkimmerImpactorDataContainer (exactly the legacy, empty
            // lists); this guard stays for any impactor wired by hand: report once, skip.
            if (IsEffectContainerMissing(skimmerImpactorDataContainer, nameof(skimmerImpactorDataContainer)))
                return;

            switch (impactee)
            {
                case VesselImpactor shipImpactor:
                    // A skimmer never impacts its own vessel. The Rhino's sword capsule
                    // permanently overlaps its own hull, so without this guard the full
                    // victim-effect chain ran against the pilot themselves (muting their
                    // own RightStickAction and spamming impact SFX).
                    if (ReferenceEquals(shipImpactor.Vessel?.VesselStatus, skimmer.VesselStatus)) return;
                    // A hull inside a Soliton Tunnel and one outside it (or in another tube) are in different places:
                    // neither's skimmer lands on the other's hull (SolitonIsolation).
                    if (SolitonIsolation.Apart(skimmer.VesselStatus, shipImpactor.Vessel?.VesselStatus)) return;
                    if (!IsSweepDispatch && !IsShellDispatch && TracksStandingVessels())
                        _overlappingVessels[shipImpactor] =
                            _overlappingVessels.TryGetValue(shipImpactor, out int entered) ? entered + 1 : 1;
                    var evs = skimmerImpactorDataContainer.VesselSkimmerEffects;
                    if (!DoesEffectExist(evs)) return;
                    for (int i = 0; i < evs.Length; i++)
                    {
                        if (IsEffectSlotEmpty(evs[i], skimmerImpactorDataContainer,
                                nameof(SkimmerImpactorDataContainerSO.VesselSkimmerEffects), i))
                            continue;
                        var ev = evs[i];
                        try { ev.Execute(shipImpactor, this); } catch (System.Exception ex) { ReportEffectThrow(ex, ev); }
                    }

                    skimmer.ExecuteImpactOnShip(shipImpactor.Vessel); // secondary call
                    break;

                case PrismImpactor prismImpactor:
                    // a hull whose touch leaves prisms alone (IHullContactGate: the Jacks netting, the Meerkat inside a
                    // tunnel) does not skim them either
                    if (!IsSweepDispatch && !HullTakesPrisms()) return;
                    var prism = prismImpactor.Prism;
                    // A pilot does not skim the ribbon still coming out of their own ship.
                    // OWNER-scoped and time-boxed, never domain-scoped: a teammate's trail and
                    // this pilot's own older trail both skim normally, so a pursuing Squirrel
                    // still farms someone else's fresh ribbon all the way into joust range.
                    // Ahead of the shell guard so a shielded self-prism is suppressed on both
                    // dispatch tiers. See SelfTrailContactConfigSO.
                    if (SelfTrailContactConfigSO.SuppressesSkimContact(prism, skimmer.VesselStatus))
                        return;
                    // While a prism's engaged shell owns contact, the shell tier
                    // (PrismShellContactManager) dispatches this pair at the visible
                    // shell surface — the box trigger must not also dispatch it at
                    // bare-prism reach, or every shielded hit would double-fire.
                    if (!IsShellDispatch && PrismShellContactManager.ShellOwnsContact(prism))
                        return;
                    // Track genuine BOX overlaps only (a shell dispatch is not box
                    // residency; its lifecycle belongs to the shell tier's pair map).
                    if (!IsShellDispatch && prism.prismProperties != null)
                        _overlappingPrisms[prismImpactor] = prism.prismProperties.TimeCreated;
                    var esp = skimmerImpactorDataContainer.SkimmerPrismEffects;
                    skimmer.ExecuteImpactOnPrism(prism); // secondary call (booster viz, etc.)
                    if (!DoesEffectExist(esp)) return;

                    bool felt = false, quiet = false;
                    for (int i = 0; i < esp.Length; i++)
                    {
                        if (IsEffectSlotEmpty(esp[i], skimmerImpactorDataContainer,
                                nameof(SkimmerImpactorDataContainerSO.SkimmerPrismEffects), i))
                            continue;
                        var ep = esp[i];
                        if (ep.FeelsLikeASkim) felt = true; else quiet = true;
                        try { ep.Execute(this, prismImpactor); } catch (System.Exception ex) { ReportEffectThrow(ex, ep); }
                    }
                    // Only quiet effects ran (SkimmerPrismEffectSO.FeelsLikeASkim): the contact is not a felt skim,
                    // exactly as if the container had no prism effects.
                    if (quiet && !felt) return;

                    // The camera following this vessel feels the skim: a nudge away from the prism and a little
                    // rumble (Docs/CAMERA_FEEL.md). Every prism the effects above acted on, as the haptic does.
                    VesselCameraFeel.Skim(skimmer.VesselStatus, prismImpactor.transform.position,
                        transform.position, SphereWorldRadius);

                    if (!skimmer.AffectSelf && prism.Domain == skimmer.VesselStatus.Domain)
                        return;
                    StartSkimIfNeeded(prism.ownerID);

                    break;

                // The BASE crystal impactor, so OMNI and TEAM crystals reach the skimmer too — the
                // Scarab converts an omni crystal into a ball on skimmer contact (SCARAB.md §4.1).
                // Widening the case cannot change any shipped vessel, because an omni crystal is
                // only handed to effects that OPT IN (AlsoAppliesToOmniCrystals); elemental
                // crystals still go to every effect exactly as before.
                case CrystalImpactor crystalImpactor:
                {
                    // Mirror the crystal side's collectability guards (ElementalCrystalImpactor.
                    // AcceptImpactee): a living lifeform's embedded heart enters the trigger but is
                    // never skim-collectable — without this gate the skimmer's crystal effects
                    // (e.g. the Rhino sword's crystal burst) would fire on it, repeatedly, since
                    // the heart's collider never gets disabled by a collection.
                    var crystal = crystalImpactor.Crystal;
                    if (crystal == null || crystal.IsExploding) return;
                    // a crystal a Soliton Tunnel carries is not in the world (SolitonIsolation.Seal)
                    if (!IsSweepDispatch && SolitonIsolation.Sealed(crystal)) return;

                    // A LIVING lifeform's embedded heart is NOT a pickup, and the collectability
                    // guard below declines it on purpose. It IS a surface a skimmer can act on —
                    // the Butterfly's wings wither the hearts they pass through — so it gets its
                    // OWN list rather than a widened crystal arm: widening would hand every
                    // shipped skimmer crystal effect (the Rhino sword's burst) a heart it has
                    // never reacted to, repeatedly, since a heart's collider is never disabled
                    // by a collection. Every other vessel leaves the new list empty, so this is
                    // a no-op fleet-wide.
                    if (crystal.IsEmbedded)
                    {
                        var lifeformEffects = skimmerImpactorDataContainer.SkimmerLifeformCrystalEffects;
                        if (!DoesEffectExist(lifeformEffects)) return;
                        // Latched: a skimmer sphere overlaps a heart for many frames, and a
                        // skimmer is several colliders on some hulls.
                        if (!TryLatchCrystalImpact(crystal)) return;
                        for (int i = 0; i < lifeformEffects.Length; i++)
                        {
                            if (IsEffectSlotEmpty(lifeformEffects[i], skimmerImpactorDataContainer,
                                    nameof(SkimmerImpactorDataContainerSO.SkimmerLifeformCrystalEffects), i))
                                continue;
                            var le = lifeformEffects[i];
                            try { le.Execute(this, crystal); } catch (System.Exception ex) { ReportEffectThrow(ex, le); }
                        }
                        return;
                    }

                    bool elemental = crystalImpactor is ElementalCrystalImpactor;

                    var esc = skimmerImpactorDataContainer.SkimmerCrystalEffects;
                    if (!DoesEffectExist(esc)) return;
                    for (int i = 0; i < esc.Length; i++)
                    {
                        if (IsEffectSlotEmpty(esc[i], skimmerImpactorDataContainer,
                                nameof(SkimmerImpactorDataContainerSO.SkimmerCrystalEffects), i))
                            continue;
                        if (!elemental && !esc[i].AlsoAppliesToOmniCrystals) continue;
                        var ec = esc[i];
                        try { ec.Execute(this, crystalImpactor); } catch (System.Exception ex) { ReportEffectThrow(ex, ec); }
                    }

                    break;
                }
            }
        }

        /// <summary>
        /// True exactly once per crystal per latch window — false for the duplicate hits a
        /// skimmer generates while a heart sits inside its sphere. Mirrors
        /// <c>VesselImpactor</c>'s own latch (same window, same shape); the two are separate
        /// tables on purpose, so a vessel and its own skimmer sweeping the same heart are two
        /// events rather than one racing the other.
        /// </summary>
        bool TryLatchCrystalImpact(Crystal crystal)
        {
            if (!crystal) return true;   // no identity to latch on — let it through

            int id = crystal.GetInstanceID();
            float now = Time.time;
            if (_lastCrystalImpactTime.TryGetValue(id, out var last)
                && now - last < CrystalImpactLatchSeconds)
                return false;

            _lastCrystalImpactTime[id] = now;
            return true;
        }

        const float CrystalImpactLatchSeconds = 0.5f;
        readonly Dictionary<int, float> _lastCrystalImpactTime = new();

        /// <summary>
        /// Shell-contact exit — mirrors the prism branch of OnTriggerExit (the skim
        /// bookkeeping removal) for contacts that lived on the analytic shell tier
        /// instead of the box trigger.
        /// </summary>
        internal override void NotifyShellContactExit(PrismImpactor prismImpactor)
        {
            if (!isInitialized)
                return;
            var prism = prismImpactor != null ? prismImpactor.Prism : null;
            if (prism == null)
                return;
            if (!skimmer.AffectSelf && prism.Domain == skimmer.VesselStatus.Domain)
                return;
            _skimStartTimes.Remove(prism.ownerID);
        }

        // ------------------------------------------------------------------
        // Internals

        //void ExecuteBlockStayEffects(float combinedWeight, PrismImpactor prismImpactor)
        //{
        //    CombinedWeight = combinedWeight;

        //    if (skimmerPrismStayEffectsSO == null || skimmerPrismStayEffectsSO.Length == 0)
        //        return;

        //    // Run as self-effects. Effects can cast `impactor` to SkimmerImpactor and read `CombinedWeight`.
        //    foreach (var t in skimmerPrismStayEffectsSO)
        //        t?.Execute(this, prismImpactor);
        //}

        void StartSkimIfNeeded(string ownerId)
        {
            if (_skimStartTimes.ContainsKey(ownerId)) return;
            _skimStartTimes.Add(ownerId, Time.time);
            //ActivelySkimmingBlockCount++;
        }
    }
}