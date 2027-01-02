using System.Collections.Generic;
using CosmicShore.Core;
using Reflex.Attributes;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.Serialization;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
namespace CosmicShore.Gameplay
{
    [RequireComponent(typeof(IVessel))]
    [RequireComponent(typeof(NetworkVesselImpactor))]
    public class VesselImpactor : ImpactorBase
    {
        /// <summary>Raised on every hull-to-prism contact that reaches the prism effects (after the self-trail grace
        /// and the shell guard), on the peer that runs the contact. A diagnostic hook: listeners only read.</summary>
        public static event System.Action<IVesselStatus, Prism> PrismHullContact;

        // Vessels can carry more than one hull collider (the Squirrel has two
        // BoxColliders), so a single crystal pass raises OnTriggerEnter once per
        // collider pair and the whole crystal effect chain used to run twice.
        // Latch per crystal instance for the same window the crystal itself
        // holds IsExploding (Crystal.WaitForImpact) so the chain fires once.
        const float CrystalImpactLatchSeconds = 0.5f;

        [Inject] AudioSystem audioSystem;
        [Inject] GameDataSO gameData;
        [SerializeField] VesselImpactorDataContainerSO vesselImpactorDataContainerSO;
        [SerializeField] NetworkVesselImpactor networkVesselImpactor;

        readonly Dictionary<int, float> _lastCrystalImpactTime = new();

        SkimmerImpactor[] _skimmerImpactors;

        public IVessel Vessel { get; private set; }
        protected override bool isInitialized => Vessel?.VesselStatus?.Player != null;
        public override Domains OwnDomain => Vessel.VesselStatus.Domain;

        IHullContactGate _contactGate;
        IHullPrismFilter _prismFilter;

        /// <summary>
        /// Whether this hull's TOUCH takes a crystal now (<see cref="IHullContactGate"/>; true for a hull without a gate).
        /// Read by both halves of a crystal contact, so a gated hull neither runs its pickup nor has the crystal credit it.
        /// </summary>
        public bool TakesCrystalsByContact => _contactGate == null || _contactGate.TakesCrystalsByContact;

        /// <summary>Whether this hull's TOUCH meets a prism now (<see cref="IHullContactGate"/>; true without a gate). Read by
        /// both halves of a prism contact.</summary>
        public bool TakesPrismsByContact => _contactGate == null || _contactGate.TakesPrismsByContact;

        /// <summary>Whether this hull's TOUCH meets <paramref name="prism"/> now: <see cref="TakesPrismsByContact"/>, and no
        /// <see cref="IHullPrismFilter"/> leaves this one alone. Read by both halves of a prism contact.</summary>
        public bool TouchesPrism(Prism prism) => TakesPrismsByContact && (_prismFilter == null || !_prismFilter.LeavesAlone(prism));

        private void Awake()
        {
            Vessel ??= GetComponent<IVessel>();
            networkVesselImpactor ??= GetComponent<NetworkVesselImpactor>();
            TryGetComponent(out _contactGate);
            TryGetComponent(out _prismFilter);
        }

        // Shell-tier probes: the hull colliders whose trigger events land on THIS
        // impactor — i.e. every collider attached to this GameObject's Rigidbody
        // (Unity routes trigger callbacks to the collider's GO and its
        // attachedRigidbody's GO). Child colliders owned by their own Rigidbody
        // (the skimmer; Manta's per-wing bodies) are excluded, exactly matching
        // the events this impactor receives today. Cached once — hull collider
        // sets don't change at runtime; world poses are re-read every frame.
        Collider[] _probeColliders;

        /// <summary>
        /// The vessel's own HULL colliders — the same set the shell tier probes with, i.e. every
        /// collider routed to this impactor by the root Rigidbody, with the skimmer (and any other
        /// child that owns a Rigidbody) excluded. Exposed because a vessel's hull volume is a
        /// gameplay quantity beyond collision: the Scarab sizes its cavitation blast off it
        /// (<see cref="ScarabCavitationBlast"/>), so retuning the hull retunes the punch instead of
        /// leaving a second number to drift. Do NOT mutate the returned array — it is the cached
        /// probe set.
        /// </summary>
        public Collider[] HullColliders => _probeColliders ??= GatherHullColliders();

        void OnEnable()
        {
            _probeColliders ??= GatherHullColliders();
            PrismShellContactManager.RegisterProbeOwner(this, _probeColliders);
        }

        void OnDisable()
        {
            PrismShellContactManager.UnregisterProbeOwner(this);
        }

        Collider[] GatherHullColliders()
        {
            if (!TryGetComponent(out Rigidbody rootBody))
                return GetComponents<Collider>();

            var all = GetComponentsInChildren<Collider>(true);
            var hull = new List<Collider>(all.Length);
            foreach (var col in all)
            {
                if (FindAncestorRigidbody(col.transform) == rootBody)
                    hull.Add(col);
            }
            return hull.ToArray();
        }

        static Rigidbody FindAncestorRigidbody(Transform t)
        {
            while (t != null)
            {
                if (t.TryGetComponent(out Rigidbody rb))
                    return rb;
                t = t.parent;
            }
            return null;
        }

        protected override void AcceptImpactee(IImpactor impactee)
        {
            // Same doctrine as SkimmerImpactor: an unwired container must fail loud ONCE, never
            // throw per PhysX contact (that storm reads as an editor freeze).
            if (IsEffectContainerMissing(vesselImpactorDataContainerSO, nameof(vesselImpactorDataContainerSO)))
                return;

            switch (impactee)
            {
                case PrismImpactor prismImpactee:
                    if (!IsSweepDispatch && !TouchesPrism(prismImpactee.Prism)) return;   // the Jacks' net takes it instead; the Goby leaves the pair's own alone
                    // A pilot does not ram the ribbon still coming out of their own ship. Sits
                    // above the SFX and the whole effect loop, because a self-ram used to cost
                    // real gameplay: VesselDamagePrismEffect shreds your own fresh trail, and on
                    // the Dolphin VesselChangeResourceByPrismEffect / ...ChangeBoostByPrismEffect
                    // halve the skim energy and the charged boost you just banked — none of the
                    // three carries a self-guard of its own (VesselChangeSpeedByPrismEffectSO's
                    // is domain-scoped, which is a different, weaker rule). OWNER-scoped and
                    // time-boxed, so another pilot's trail and this pilot's older trail still
                    // hit exactly as before. See SelfTrailContactConfigSO.
                    if (SelfTrailContactConfigSO.SuppressesHullContact(prismImpactee.Prism, Vessel?.VesselStatus))
                        return;
                    // While a prism's engaged shell owns contact, the shell tier
                    // (PrismShellContactManager) dispatches this pair at the visible
                    // shell surface — suppress the box-trigger dispatch for the same
                    // prism so a shielded hit can't double-fire.
                    if (!IsShellDispatch && PrismShellContactManager.ShellOwnsContact(prismImpactee.Prism))
                        return;
                    if (!DoesEffectExist(vesselImpactorDataContainerSO.VesselPrismEffects)) return;
                    // A real hull contact (past the self-trail and shell guards): modes that count hits listen
                    // (Switchback's SwitchbackHitStats). Null when nobody listens; reads only.
                    PrismHullContact?.Invoke(Vessel?.VesselStatus, prismImpactee.Prism);
                    // SkimRace's track is built from indestructible, environment-owned prisms
                    // (no player name) rather than destructible player trails. Hitting the
                    // track gets its own SFX in SkimRace; every other prism collision (and all
                    // other modes) keeps the standard VesselImpact sound.
                    bool isTrackImpact =
                        gameData != null
                        && gameData.GameMode == GameModes.SkimRace
                        && prismImpactee.Prism != null
                        && prismImpactee.Prism.IsEnvironmentOwned;
                    audioSystem?.PlayGameplaySFX(
                        isTrackImpact ? GameplaySFXCategory.TrackImpact : GameplaySFXCategory.VesselImpact,
                        transform.position);
                    // The camera following this vessel takes the hit, as heavy as the prism is (Docs/CAMERA_FEEL.md).
                    VesselCameraFeel.Impact(Vessel?.VesselStatus, prismImpactee.transform.position,
                        VesselCameraFeel.PrismWeight(prismImpactee.Prism));
                    var prismEffects = vesselImpactorDataContainerSO.VesselPrismEffects;
                    for (int i = 0; i < prismEffects.Length; i++)
                    {
                        if (IsEffectSlotEmpty(prismEffects[i], vesselImpactorDataContainerSO,
                                nameof(VesselImpactorDataContainerSO.VesselPrismEffects), i))
                            continue;
                        var pe = prismEffects[i];
                        try { pe.Execute(this, prismImpactee); } catch (System.Exception ex) { ReportEffectThrow(ex, pe); }
                    }
                    break;

                case OmniCrystalImpactor omniCrystalImpactee:
                {
                    if (!IsSweepDispatch && !TakesCrystalsByContact) break;   // the Jacks' net takes it instead
                    if (!IsSweepDispatch && SolitonIsolation.Sealed(omniCrystalImpactee.Crystal)) break;   // carried in a tube
                    if (!TryLatchCrystalImpact(omniCrystalImpactee.Crystal)) break;
                    audioSystem?.PlayGameplaySFX(GameplaySFXCategory.CrystalCollect, transform.position);
                    VesselCameraFeel.Pickup(Vessel?.VesselStatus);
                    var data = CrystalImpactData.FromCrystal(omniCrystalImpactee.Crystal);
                    switch (RouteCrystalPickup())
                    {
                        case CrystalPickupRoute.Broadcast: networkVesselImpactor.ExecuteOnHitOmniCrystal(data); break;
                        case CrystalPickupRoute.Local: ExecuteOmniCrystalImpact(data); break;
                    }
                    break;
                }

                case ElementalCrystalImpactor elementalCrystalImpactee:
                {
                    // A hull inside a Soliton Tunnel touches no crystal, a lifeform's heart included, and a crystal a
                    // tunnel carries is touched by nobody (SolitonIsolation). A sweep (a race ring) still lands.
                    if (!IsSweepDispatch && (SolitonIsolation.Sealed(Vessel?.VesselStatus)
                                             || SolitonIsolation.Sealed(elementalCrystalImpactee.Crystal))) break;
                    // A LIVING lifeform's embedded crystal (its heart) is a JOUST surface, not a
                    // pickup: skip the collect chain and run the lifeform-crystal effects instead
                    // (e.g. Squirrel Space-5 Crystal Joust). Local-only - the ecosystem sim is local.
                    if (elementalCrystalImpactee.Crystal && elementalCrystalImpactee.Crystal.IsEmbedded)
                    {
                        if (!TryLatchCrystalImpact(elementalCrystalImpactee.Crystal)) break;
                        var lifeformEffects = vesselImpactorDataContainerSO.VesselLifeformCrystalEffects;
                        if (!DoesEffectExist(lifeformEffects)) break;
                        VesselCameraFeel.Bump(Vessel?.VesselStatus, elementalCrystalImpactee.transform.position);
                        for (int i = 0; i < lifeformEffects.Length; i++)
                        {
                            if (IsEffectSlotEmpty(lifeformEffects[i], vesselImpactorDataContainerSO,
                                    nameof(VesselImpactorDataContainerSO.VesselLifeformCrystalEffects), i))
                                continue;
                            var le = lifeformEffects[i];
                            try { le.Execute(this, elementalCrystalImpactee.Crystal); } catch (System.Exception ex) { ReportEffectThrow(ex, le); }
                        }
                        break;
                    }

                    if (!TryLatchCrystalImpact(elementalCrystalImpactee.Crystal)) break;
                    audioSystem?.PlayGameplaySFX(GameplaySFXCategory.CrystalCollect, transform.position);
                    VesselCameraFeel.Pickup(Vessel?.VesselStatus);
                    var data = CrystalImpactData.FromCrystal(elementalCrystalImpactee.Crystal);
                    switch (RouteCrystalPickup())
                    {
                        case CrystalPickupRoute.Broadcast: networkVesselImpactor.ExecuteOnHitElementalCrystal(data); break;
                        case CrystalPickupRoute.Local: ExecuteElementalCrystalImpact(data); break;
                    }
                    break;
                }

                case SkimmerImpactor skimmerImpactee:
                    // A vessel never impacts its own skimmer (the Rhino's sword capsule
                    // permanently overlaps its own hull) - see the mirror guard in
                    // SkimmerImpactor.AcceptImpactee.
                    if (skimmerImpactee.Skimmer
                        && ReferenceEquals(skimmerImpactee.Skimmer.VesselStatus, Vessel?.VesselStatus)) return;
                    // a hull inside a Soliton Tunnel and a skimmer outside it never meet (SolitonIsolation)
                    if (skimmerImpactee.Skimmer
                        && SolitonIsolation.Apart(skimmerImpactee.Skimmer.VesselStatus, Vessel?.VesselStatus)) return;
                    var skimmerEffects = vesselImpactorDataContainerSO.VesselSkimmerEffects;
                    if (!DoesEffectExist(skimmerEffects)) return;
                    audioSystem?.PlayGameplaySFX(GameplaySFXCategory.VesselImpact, transform.position);
                    VesselCameraFeel.Bump(Vessel?.VesselStatus, skimmerImpactee.transform.position);
                    for (int i = 0; i < skimmerEffects.Length; i++)
                    {
                        if (IsEffectSlotEmpty(skimmerEffects[i], vesselImpactorDataContainerSO,
                                nameof(VesselImpactorDataContainerSO.VesselSkimmerEffects), i))
                            continue;
                        var se = skimmerEffects[i];
                        try { se.Execute(this, skimmerImpactee); } catch (System.Exception ex) { ReportEffectThrow(ex, se); }
                    }
                    break;
            }
        }

        /// <summary>
        /// Where this machine sends its half of a crystal pickup. See <see cref="RouteCrystalPickup(bool, bool)"/>.
        /// </summary>
        public enum CrystalPickupRoute
        {
            /// <summary>Offline: no network copy exists, so the chain runs here and only here.</summary>
            Local = 0,
            /// <summary>This machine owns the vessel: it reports the pickup and every peer runs the chain once.</summary>
            Broadcast = 1,
            /// <summary>A spawned copy of someone else's vessel: their owner's broadcast runs it here.</summary>
            OwnerBroadcasts = 2,
        }

        CrystalPickupRoute RouteCrystalPickup() =>
            RouteCrystalPickup(networkVesselImpactor.IsSpawned, networkVesselImpactor.IsOwner);

        /// <summary>
        /// A crystal pickup's vessel chain runs ONCE per machine, carried by the vessel's owner
        /// (<see cref="NetworkVesselImpactor"/>'s ServerRpc → ClientRpc reaches every peer).
        ///
        /// A non-owner copy also touches the crystal in its own physics, and that contact used to
        /// fall into the offline branch and run the chain locally as well — so every peer watching
        /// another pilot ran it TWICE: once from its own contact, once from the owner's broadcast.
        /// For a Squirrel the first run's morph landed on the ring that run laid, and the second
        /// found no ring (the explosion effect's 0.15 s anti-spam swallowed it), held the crystal's
        /// body for <c>targetGraceSeconds</c> and faded it out: a collider-less ghost crystal left
        /// behind on every screen but the collector's.
        /// </summary>
        public static CrystalPickupRoute RouteCrystalPickup(bool isSpawned, bool isOwner) =>
            !isSpawned ? CrystalPickupRoute.Local
            : isOwner ? CrystalPickupRoute.Broadcast
            : CrystalPickupRoute.OwnerBroadcasts;

        /// <summary>
        /// True exactly once per crystal per latch window — false for the
        /// duplicate hits a multi-collider hull generates on the same crystal.
        /// </summary>
        bool TryLatchCrystalImpact(Crystal crystal)
        {
            if (!crystal) return true; // no identity to latch on — let it through

            int id = crystal.GetInstanceID();
            float now = Time.time;
            if (_lastCrystalImpactTime.TryGetValue(id, out var last)
                && now - last < CrystalImpactLatchSeconds)
                return false;

            _lastCrystalImpactTime[id] = now;
            return true;
        }

        /// <summary>
        /// Confirmed-joust dispatch: this vessel is the scoring impactee whose skimmer a
        /// slower opponent swept through. Finds the joust effect in this vessel's skimmer
        /// effect containers and runs its confirmed half (explosion, scoring raise, audio,
        /// game-feed post). Called on every machine from
        /// NetworkVesselImpactor.ExecuteJoust_ClientRpc after the impactee's owner
        /// validated and reported the joust.
        /// </summary>
        public void ExecuteJoustImpact(VesselImpactor impactorVesselImpactor)
        {
            _skimmerImpactors ??= GetComponentsInChildren<SkimmerImpactor>(true);

            foreach (var skimmerImpactor in _skimmerImpactors)
            {
                var container = skimmerImpactor.EffectContainer;
                if (container == null || !DoesEffectExist(container.VesselSkimmerEffects))
                    continue;

                foreach (var effect in container.VesselSkimmerEffects)
                {
                    if (effect is not VesselExplosionBySkimmerEffectSO joustEffect)
                        continue;

                    joustEffect.ExecuteConfirmed(impactorVesselImpactor, this);
                    return;
                }
            }

            CSDebug.LogWarning("[VesselImpactor] Confirmed joust arrived for " +
                $"'{Vessel?.VesselStatus?.PlayerName}' but no VesselExplosionBySkimmerEffectSO " +
                "is wired in its skimmer effect containers.");
        }

        /// <summary>
        /// This vessel's bespoke omni-crystal retirement, or null when it keeps the shared husk
        /// spray. Read by <see cref="OmniCrystalImpactor"/> so a crystal this hull retires itself
        /// is exploded WITHOUT its husk — the two would otherwise draw over each other.
        /// </summary>
        public VesselOmniCrystalRetirementSO OmniCrystalRetirement =>
            vesselImpactorDataContainerSO != null
                ? vesselImpactorDataContainerSO.OmniCrystalRetirement
                : null;

        public void ExecuteOmniCrystalImpact(CrystalImpactData data)
        {
            if (IsEffectContainerMissing(vesselImpactorDataContainerSO, nameof(vesselImpactorDataContainerSO)))
                return;

            // Rings laid from here to the end carry this pickup's id, so its retirement can tell its
            // own ring from another pickup's however far the ship has flown since the collect.
            using var pickup = CrystalPickupDispatch.Open();

            // The retirement runs FIRST, on every peer: it takes over the crystal's body, and a
            // sibling effect below is what lays the mass it lands on (the Squirrel's boost ring),
            // so it has to be listening before that is laid.
            var retirement = vesselImpactorDataContainerSO.OmniCrystalRetirement;
            if (retirement != null)
                try { retirement.Execute(this, data); } catch (System.Exception ex) { ReportEffectThrow(ex, retirement); }

            var effects = vesselImpactorDataContainerSO.VesselCrystalEffects;
            if (!DoesEffectExist(effects)) return;
            RunCrystalEffects(effects, nameof(VesselImpactorDataContainerSO.VesselCrystalEffects), data);
        }

        public void ExecuteElementalCrystalImpact(CrystalImpactData data)
        {
            if (IsEffectContainerMissing(vesselImpactorDataContainerSO, nameof(vesselImpactorDataContainerSO)))
                return;
            VesselCrystalEffectSO[] effects;
            string field;
            switch (data.Element)
            {
                case Element.Mass:
                    effects = vesselImpactorDataContainerSO.VesselMassCrystalEffects;
                    field = nameof(VesselImpactorDataContainerSO.VesselMassCrystalEffects);
                    break;
                case Element.Charge:
                    effects = vesselImpactorDataContainerSO.VesselChargeCrystalEffects;
                    field = nameof(VesselImpactorDataContainerSO.VesselChargeCrystalEffects);
                    break;
                case Element.Space:
                    effects = vesselImpactorDataContainerSO.VesselSpaceCrystalEffects;
                    field = nameof(VesselImpactorDataContainerSO.VesselSpaceCrystalEffects);
                    break;
                case Element.Time:
                    effects = vesselImpactorDataContainerSO.VesselTimeCrystalEffects;
                    field = nameof(VesselImpactorDataContainerSO.VesselTimeCrystalEffects);
                    break;
                default:
                    return;
            }

            if (!DoesEffectExist(effects)) return;

            RunCrystalEffects(effects, field, data);
        }

        void RunCrystalEffects(VesselCrystalEffectSO[] effects, string field, CrystalImpactData data)
        {
            for (int i = 0; i < effects.Length; i++)
            {
                if (IsEffectSlotEmpty(effects[i], vesselImpactorDataContainerSO, field, i))
                    continue;
                var ef = effects[i];
                try { ef.Execute(this, data); } catch (System.Exception ex) { ReportEffectThrow(ex, ef); }
            }
        }


        void OnValidate()
        {
            Vessel ??= GetComponent<IVessel>();
            networkVesselImpactor ??= GetComponent<NetworkVesselImpactor>();
        }
    }
}