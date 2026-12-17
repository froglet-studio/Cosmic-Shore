using System;
using Cysharp.Threading.Tasks;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
namespace CosmicShore.Gameplay
{
    public class ElementalCrystalImpactor : CrystalImpactor
    {
        [Header("Collection Effects")]
        [Tooltip("Effects granted to the skimming vessel when this crystal is collected " +
                 "(e.g. element level powerup scaled by crystal size).")]
        [SerializeField] SkimmerCrystalEffectSO[] elementalCrystalShipEffects;

        [Header("Capture")]
        [Tooltip("Optional per-crystal override of the capture feel. Leave empty - the project's " +
                 "single Resources/CrystalCaptureConfig is the source of truth, and per-prefab " +
                 "timing is exactly how the old capture drifted to 1s on some lifeforms and 3s " +
                 "on others.")]
        [SerializeField] CrystalCaptureConfigSO captureConfigOverride;

        bool isImpacting;
        private bool _hasBeenCollected;
        public static event Action<string> OnCrystalCollected;

        /// <summary>
        /// The same moment as <see cref="OnCrystalCollected"/>, with the crystal's element: who took it and what it
        /// was. A voyage's Crystal Run counts each element it is stealing (Docs/Voyages/CRYSTAL_RUN.md).
        /// </summary>
        public static event Action<string, Element> OnCrystalCollectedAs;

        /// <summary>
        /// True once a skimmer has collected this crystal (it is now flying to the vessel and will
        /// self-destroy). Runtime owners - e.g. the conveyor toy's microscenes - read this so they
        /// stop managing a departing crystal as a live resident.
        /// </summary>
        public bool HasBeenCollected => _hasBeenCollected;

        /// <summary>
        /// Wires collection effects on a runtime-added impactor (lifeform prefabs author these as
        /// inspector overrides; runtime spawns - e.g. the conveyor toy's pickups - cannot).
        /// </summary>
        internal void SetCollectionEffects(SkimmerCrystalEffectSO[] effects) => elementalCrystalShipEffects = effects;

        /// <summary>
        /// The authored collection effects, readable so runtime crystal replacement (e.g.
        /// LifeFormCrystal's element-contract provisioning) can carry them onto the new crystal.
        /// </summary>
        internal SkimmerCrystalEffectSO[] CollectionEffects => elementalCrystalShipEffects;

        /// <summary>
        /// The one team a skim may take this crystal for, or null (the default) for anyone. Set only by a mode that lays a
        /// team its OWN crystals: Harvest's I3 Space crystals (<c>HarvestController.LayTeamCrystals</c>,
        /// Assets/_Scripts/Controller/Arcade/HARVEST.md) and Shatterplane's (<c>ShatterplaneController.Mint</c>,
        /// SHATTERPLANE.md), the only two callers. Every other elemental crystal - a lifeform's heart, an arena
        /// scatter, a toy's pickup - leaves it null and is collected by whoever touches it, exactly as before.
        /// </summary>
        Domains? _onlyFor;

        /// <summary>Restrict skim collection to <paramref name="domain"/>'s pilots (see <see cref="_onlyFor"/>).</summary>
        internal void RestrictTo(Domains domain) => _onlyFor = domain;

        CrystalCaptureConfigSO CaptureConfig =>
            captureConfigOverride ? captureConfigOverride : CrystalCaptureConfigSO.Load();

        void OnEnable()
        {
            _hasBeenCollected = false;
        }

        protected override void AcceptImpactee(IImpactor impactee)
        {
            // A living lifeform's embedded heart is joustable (vessel-side chain) but never
            // skim-collectable - it only becomes a pickup once death drops it (ActivateCrystal).
            if (Crystal && Crystal.IsEmbedded) return;
            if (impactee is not SkimmerImpactor skimmerImpactor) return;

            if (DefersToItsVesselsSkimmer(skimmerImpactor)) return;
            // A team's own crystal (Harvest and Shatterplane I3) is left for that team: another team's skim passes through it.
            if (_onlyFor.HasValue && skimmerImpactor.Skimmer && skimmerImpactor.Skimmer.VesselStatus != null &&
                skimmerImpactor.Skimmer.VesselStatus.Domain != _onlyFor.Value) return;
            // a hull whose touch leaves crystals alone (the Jacks netting, IHullContactGate) does not skim one up either
            if (!IsSweepDispatch && !VesselTakesByContact(skimmerImpactor)) return;
            // a crystal a Soliton Tunnel carries is not in the world: nobody skims it up (SolitonIsolation.Seal)
            if (!IsSweepDispatch && SolitonIsolation.Sealed(Crystal)) return;

            CollectBy(skimmerImpactor);
        }

        static bool VesselTakesByContact(SkimmerImpactor skimmer)
        {
            var hull = skimmer.Skimmer ? skimmer.Skimmer.VesselStatus?.Transform : null;
            return !hull || !hull.TryGetComponent(out VesselImpactor vessel) || vessel.TakesCrystalsByContact;
        }

        /// <summary>
        /// A skimmer its vessel never initialised has no one to credit, and taking the crystal with
        /// it spends it on nobody: no score, no element level, no hull fusion. The Grizzly carries one
        /// - a nested Skimmer prefab its VesselStatus does not list beside the DummySkimmer it does -
        /// and it was winning the race to every crystal (measured 2026-10-08, CRYSTAL_HULL_FUSION.md
        /// §12). Such a skimmer stands aside ONLY when its vessel has a skimmer that WILL take the
        /// crystal; a hull that initialised none (the Termite, Falcon and Shrike list no near-field
        /// skimmer at all) keeps collecting as it always has, rather than leaving the crystal in the
        /// world.
        /// </summary>
        static bool DefersToItsVesselsSkimmer(SkimmerImpactor skimmerImpactor)
        {
            var skimmer = skimmerImpactor.Skimmer;
            if (!skimmer || skimmer.VesselStatus != null) return false;
            var vessel = skimmerImpactor.GetComponentInParent<VesselStatus>();
            if (!vessel) return false;
            return IsLive(vessel.NearFieldSkimmer) || IsLive(vessel.FarFieldSkimmer);

            bool IsLive(Skimmer candidate) => candidate && candidate != skimmer && candidate.VesselStatus != null;
        }

        /// <summary>
        /// Awards this crystal to <paramref name="skimmerImpactor"/>'s vessel WITHOUT a skim
        /// contact - the auto-collect entry point, and the same chain a skim runs (collection
        /// effects, capture flourish into the vessel, spend).
        ///
        /// Its one caller is the Squirrel's Crystal Joust: the jouster reached into a lifeform
        /// and took its heart, so the crystal the kill just freed leaves with that pilot rather
        /// than sitting in the water for whoever passes next. The starvation death is the
        /// deliberate contrast - there nobody took it, so it drops as an ordinary pickup any
        /// vessel can collect (Docs/ECOSYSTEM.md §26).
        ///
        /// Idempotent; returns false when the crystal is already collected, mid-impact, or
        /// exploding.
        /// </summary>
        public bool CollectBy(SkimmerImpactor skimmerImpactor)
        {
            if (!skimmerImpactor) return false;
            if (_hasBeenCollected || isImpacting) return false;
            if (Crystal == null || Crystal.IsExploding) return false;

            isImpacting = true;
            _hasBeenCollected = true;

            var col = Crystal.GetComponent<Collider>();
            if (col) col.enabled = false;

            WaitForImpact().Forget();

            if (DoesEffectExist(elementalCrystalShipEffects))
            {
                foreach (var effect in elementalCrystalShipEffects)
                    effect.Execute(skimmerImpactor, this);
            }

            // Scoring is credited at CONTACT, not at the end of the flourish: the capture is a
            // visual, and a mode's objective must never wait on one.
            var vesselStatus = skimmerImpactor.Skimmer ? skimmerImpactor.Skimmer.VesselStatus : null;
            if (vesselStatus != null)
            {
                OnCrystalCollected?.Invoke(vesselStatus.PlayerName);
                OnCrystalCollectedAs?.Invoke(vesselStatus.PlayerName, Crystal.crystalProperties.Element);
            }

            RunCapture(vesselStatus).Forget();
            return true;
        }

        /// <summary>
        /// The capture flourish: snatch → suction → absorb, then the element's spent-crystal husk
        /// sprays into the vessel's wake and the crystal is spent. Feel lives entirely in
        /// <see cref="CrystalCaptureConfigSO"/>; this method owns only the geometry.
        /// </summary>
        async UniTaskVoid RunCapture(IVesselStatus vesselStatus)
        {
            var crystal = Crystal;
            if (crystal == null) return;

            // A (vessel, element) pair with its own fusion replaces this whole flourish: the
            // crystal joins the hull instead of flying into it and dissolving.
            if (TryFuseOntoHull(crystal, vesselStatus)) return;

            var cfg = CaptureConfig;
            var vesselTransform = vesselStatus?.VesselTransformer ? vesselStatus.VesselTransformer.transform : null;

            // The idle tumble is ours for the duration - two writers on one rotation would fight.
            var spinners = crystal.GetComponentsInChildren<CosmicShore.UI.JustRotate>(true);
            foreach (var spinner in spinners) spinner.canRotate = false;

            // And the tint block is ours: a collectability cross-fade still in flight (a jousted
            // heart is freed and auto-collected in the same beat, so it always is) would fight the
            // flare frame by frame. This freezes it at the displayed colour and flares from there.
            crystal.BeginCaptureVisual();

            // The Space crystal's blendshape pulse rides ALONG the flight now instead of being
            // awaited after it (that tail was 0.6s of a full-size crystal parked on the hull).
            PlayCollectAnimators(crystal);

            var crystalTransform = crystal.transform;
            Vector3 baseScale = crystalTransform.localScale;
            Quaternion baseRotation = crystalTransform.rotation;
            float radius = Mathf.Max(0.01f, crystalTransform.lossyScale.x);
            Vector3 spinAxis = UnityEngine.Random.onUnitSphere;

            Vector3 start = crystalTransform.position;
            Vector3 target = vesselTransform ? vesselTransform.position : start;
            Vector3 toVessel = target - start;

            // Recoil straight back from the vessel; a crystal captured exactly on the hull has no
            // direction to recoil along, so pick one.
            Vector3 away = toVessel.sqrMagnitude > 1e-4f ? -toVessel.normalized : UnityEngine.Random.onUnitSphere;
            Vector3 anchor = start + away * (cfg.SnatchRecoilRadii * radius);

            // A stable lateral axis for the arc, so the swing does not wobble frame to frame.
            Vector3 arcAxis = Vector3.Cross(toVessel.sqrMagnitude > 1e-4f ? toVessel : away,
                                            UnityEngine.Random.onUnitSphere);
            arcAxis = arcAxis.sqrMagnitude > 1e-4f ? arcAxis.normalized : Vector3.up;

            bool burstFired = false;
            float elapsed = 0f;
            float total = cfg.TotalDuration;

            while (elapsed < total)
            {
                if (crystal == null) return;

                var phase = cfg.ResolvePhase(elapsed, out float u);
                if (phase == CrystalCaptureConfigSO.Phase.Done) break;

                // Track the vessel LIVE - it is moving fast, and the whole reason the old capture
                // read as a drag is that it lerped toward a stale point over three seconds.
                if (vesselTransform) target = vesselTransform.position;

                Vector3 position;
                switch (phase)
                {
                    case CrystalCaptureConfigSO.Phase.Snatch:
                        position = Vector3.LerpUnclamped(start, anchor, CrystalCaptureConfigSO.SnatchProgress01(u));
                        break;

                    case CrystalCaptureConfigSO.Phase.Suction:
                    {
                        float flight = cfg.FlightProgress01(u);
                        position = Vector3.LerpUnclamped(anchor, target, flight)
                                 + arcAxis * (CrystalCaptureConfigSO.ArcOffset01(u) * cfg.SuctionArcRadii * radius);
                        break;
                    }

                    default: // Absorb - ride the hull.
                        if (!burstFired)
                        {
                            burstFired = true;
                            FireHuskBurst(crystal, cfg, vesselStatus, baseScale);
                        }
                        position = target;
                        break;
                }

                crystalTransform.SetPositionAndRotation(
                    position,
                    baseRotation * Quaternion.AngleAxis(cfg.SpinDegrees(phase, u), spinAxis));
                crystalTransform.localScale = baseScale * cfg.ScaleMultiplier(phase, u);

                crystal.ApplyCaptureVisual(cfg.FaceFlareMultiplier(phase, u), cfg.BodyFlareMultiplier(phase, u),
                                           CrystalCaptureConfigSO.Opacity(phase, u));

                elapsed += Time.deltaTime;
                await UniTask.Yield(PlayerLoopTiming.Update);
            }

            if (crystal == null) return;

            // A zero-length absorb still owes the payoff.
            if (!burstFired) FireHuskBurst(crystal, cfg, vesselStatus, baseScale);

            crystal.DestroyCrystal();
        }

        /// <summary>
        /// Hands the crystal to a <see cref="CrystalHullFusion"/> when
        /// <see cref="CrystalHullFusionConfigSO"/> lists this (vessel, element) pair. False -
        /// leaving the crystal untouched for the generic capture - when no entry exists or the
        /// fusion cannot be laid out on this hull (it names why, once).
        /// </summary>
        bool TryFuseOntoHull(Crystal crystal, IVesselStatus vesselStatus)
        {
            if (vesselStatus == null)
            {
                // A skimmer the vessel never initialised (not its near- or far-field skimmer) still
                // collects: the crystal gets no vessel, no score, no fusion. Said once, because it
                // reads on screen as "the old capture".
                if (!s_warnedNoVessel)
                {
                    s_warnedNoVessel = true;
                    CSDebug.LogWarning($"[CrystalMorph] [HullFusion] '{crystal.name}' was collected by a skimmer with no " +
                        "vessel (one its VesselStatus never initialised) - no score, no hull fusion; the generic capture plays.");
                }
                return false;
            }
            var config = CrystalHullFusionConfigSO.Load();
            if (!config || !config.TryGet(vesselStatus.VesselType, crystal.crystalProperties.Element, out var entry))
                return false;

            var fusion = CrystalHullFusion.Begin(crystal, vesselStatus, entry);
            if (!fusion) return false;

            RetireIntoFusion(crystal, fusion, vesselStatus).Forget();
            return true;
        }

        /// <summary>
        /// The fusion draws the crystal's body from here on; the crystal itself is hidden and only
        /// waits for the MATE beat - the moment its faces are down on the skin - to play its pickup
        /// sound there and leave the cell. No husk: the body is on the hull, not in the wake.
        /// </summary>
        static bool s_warnedNoVessel;

        static async UniTaskVoid RetireIntoFusion(Crystal crystal, CrystalHullFusion fusion, IVesselStatus vesselStatus)
        {
            await UniTask.WaitForSeconds(fusion.MateDelaySeconds);
            if (crystal == null) return;

            if (fusion) crystal.transform.position = fusion.LandingWorldPosition;
            crystal.Explode(new Crystal.ExplodeParams
            {
                Course = vesselStatus?.Course ?? crystal.transform.forward,
                Speed = vesselStatus?.Speed ?? 0f,
                PlayerName = vesselStatus != null ? vesselStatus.PlayerName : string.Empty,
                SuppressHusk = true,
            });
            crystal.DestroyCrystal();
        }

        /// <summary>
        /// Sprays this element's spent-crystal husk into the collecting vessel's wake - the same
        /// burst (and the same CrystalCollect SFX) an omni crystal pickup plays. Before this, an
        /// elemental crystal simply stopped existing at the end of its flight.
        ///
        /// The husk is sized off the crystal's PRE-capture scale, not its live one: by the time
        /// this fires the flourish has already shrunk the crystal into the hull, and the payoff
        /// should read as the crystal that was picked up.
        /// </summary>
        static void FireHuskBurst(Crystal crystal, CrystalCaptureConfigSO cfg, IVesselStatus vesselStatus,
                                  Vector3 preCaptureLocalScale)
        {
            if (!cfg.SpawnHuskBurst || crystal == null || crystal.IsExploding) return;

            var parent = crystal.transform.parent;
            var huskScale = parent ? Vector3.Scale(parent.lossyScale, preCaptureLocalScale) : preCaptureLocalScale;

            crystal.Explode(new Crystal.ExplodeParams
            {
                Course = vesselStatus?.Course ?? crystal.transform.forward,
                Speed = vesselStatus?.Speed ?? 0f,
                PlayerName = vesselStatus != null ? vesselStatus.PlayerName : string.Empty,
            }, huskScale);
        }

        static void PlayCollectAnimators(Crystal crystal)
        {
            var crystalModels = crystal.CrystalModels;
            if (crystalModels == null) return;

            foreach (var crystalModelData in crystalModels)
            {
                // Unity's implicit bool, not ?. - a destroyed animator is FAKE-null, which the
                // null-conditional happily calls through.
                if (crystalModelData?.spaceCrystalAnimator)
                    crystalModelData.spaceCrystalAnimator.PlayCollect();
            }
        }

        async UniTask WaitForImpact()
        {
            await UniTask.WaitForSeconds(0.5f);
            isImpacting = false;
        }
    }
}
