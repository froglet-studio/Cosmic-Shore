using System;
using UnityEngine;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using CosmicShore.Data;
namespace CosmicShore.Gameplay
{
    public class PrismFactory : MonoBehaviour
    {
        private static readonly int DarkColorID = Shader.PropertyToID("_DarkColor");
        private static readonly int BrightColorID = Shader.PropertyToID("_BrightColor");

        /// <summary>
        /// Benchmark/diagnostic override of the retired per-frame pooled-death VFX
        /// caps. Death visuals are batched (D4) and no longer consult a spawn
        /// budget; the explosion harness still writes this so lift/restore stays
        /// a no-op rather than a missing-field compile break. Gameplay never sets it.
        /// </summary>
        public static int VFXBudgetPerFrameOverride = 0;

        /// <summary>
        /// Benchmark/diagnostic switch: disables the pressure-shortening of effect
        /// durations (every death animates at full length regardless of how many
        /// effects are live). Shared home so <see cref="PrismExplosion.PressuredDuration"/>
        /// (still used if a pooled explosion is ever Get()d) can gate on one flag.
        /// Gameplay never sets this.
        /// </summary>
        public static bool EffectPressureScalingDisabled = false;

        static bool _loggedDeathVisualRefuse;

        // Benchmark-harness overrides; a play exit mid-run must not leave them lifted.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetBudgetOverrides()
        {
            VFXBudgetPerFrameOverride = 0;
            EffectPressureScalingDisabled = false;
            _loggedDeathVisualRefuse = false;
        }

        [Header("Pool Managers")]
        [SerializeField] private InteractivePrismPoolManager dolphinPrismPool;
        [SerializeField] private InteractivePrismPoolManager serpentPrismPool;
        [SerializeField] private InteractivePrismPoolManager sparrowPrismPool;
        [SerializeField] private InteractivePrismPoolManager mantaPrismPool;
        [SerializeField] private InteractivePrismPoolManager squirrelPrismPool;
        [SerializeField] private InteractivePrismPoolManager rhinoPrismPool;
        [SerializeField] private InteractivePrismPoolManager interactivePrismPool;
        [Tooltip("Dedicated pool for fast-growing, collider-live-on-spawn boost prisms - the " +
                 "BoostRingBuilder rings (omnicrystal, joust, Squirrel tube). Serves the " +
                 "FastGrowPrism prefab. Separate from the shared pools so the waitTime/GrowthRate " +
                 "overrides can't leak into normal trail/AOE prisms.")]
        [SerializeField] private InteractivePrismPoolManager boostPrismPool;

        [Tooltip("Prefab on this pool is the authored death-explosion CONFIG " +
                 "(mesh / material / layer / clamp / duration) PrismDebris reads. " +
                 "Gameplay never Get()s this pool (D4); do not delete the reference.")]
        [SerializeField] private PrismExplosionPoolManager explosionPool;
        [Tooltip("Prefab is the authored suction CONFIG PrismDebris reads AND the " +
                 "live Grow pool (Sparrow ReverseSuction via PrismType.Grow). Death " +
                 "implosions never Get() this pool (D4); Grow still does.")]
        [SerializeField] private PrismImplosionPoolManager implosionPool;
        // Add more later: PrismShockwavePoolManager, PrismDisintegrationPoolManager, etc.

        [Header("Boost Prism Tuning")]
        [Tooltip("Grow-in speed for boost prisms (fast bloom). The clock growth stamp " +
                 "clamps the derived rate (PrismScaleAnimator.ClockRateK: growthRate * 0.04 " +
                 "into [0.05, 0.1]), so values below ~6 are indistinguishable from the " +
                 "default; 8 pins the bloom at the max speed across framerates. The collider " +
                 "never waits on this — under the clock law the transform is final at stamp, " +
                 "so boost prisms have a full-size world footprint from frame 0.")]
        [SerializeField] private float boostPrismGrowthRate = 8f;

        [Header("Data Containers")]
        [SerializeField] private ThemeManagerDataContainerSO _themeManagerData;

        [Header("Event Channels")]
        [SerializeField] private PrismEventChannelWithReturnSO _onPrismSpawnedEventChannel;

        private MaterialPropertyBlock mpb;
        
        #region Lifecycle
        private void OnEnable()
        {
            if (_onPrismSpawnedEventChannel)
                _onPrismSpawnedEventChannel.OnEventReturn += OnPrismSpawnedEventRaised;
            
            mpb = new MaterialPropertyBlock();

            // Configure the debris pipelines HERE rather than leaving it to the first
            // death that needs one.
            //
            // The per-request calls in SpawnExplosion / SpawnImplosion are how the config
            // TRACKS a pool swap, and they were also the only thing that ever established
            // it — so until the first prism exploded, PrismDebris.TryGetExplosionConfig
            // answered false. That is invisible on the death path itself (the first
            // explosion configures and then proceeds) and NOT invisible to the OTHER
            // producer of explosion debris: a shield disengaging before any prism has died
            // was refused outright, and the strict-mode diagnostic is warn-once, so one
            // early shatter could silence the report for the whole session.
            //
            // General shape: a lazily-established shared config is established by whichever
            // consumer happens to run first, so a SECOND consumer inherits that ordering as
            // a hidden precondition. Establish it where the thing that owns the pools comes
            // up, and let the lazy calls go on tracking changes.
            CosmicShore.Utility.PrismDebris.Configure(explosionPool != null ? explosionPool.Prefab : null);
            CosmicShore.Utility.PrismDebris.ConfigureImplosion(implosionPool != null ? implosionPool.Prefab : null);
        }

        private void OnDisable()
        {
            if (_onPrismSpawnedEventChannel)
                _onPrismSpawnedEventChannel.OnEventReturn -= OnPrismSpawnedEventRaised;
        }
        #endregion

        #region Event Handling
        // PrismEventData is a STRUCT (see its declaration): the payload can no longer
        // be null, so the old null-guard is gone rather than made unreachable. An
        // unset field arrives as default, which every spawner below already tolerates.
        private PrismReturnEventData OnPrismSpawnedEventRaised(PrismEventData data)
        {
            GameObject spawned = null;

            switch (data.PrismType)
            {
                case PrismType.Interactive:
                    spawned = SpawnInteractivePrism(data);
                    break;
                case PrismType.Dolphin:
                    spawned = SpawnDolphinPrism(data);
                    break;
                case PrismType.Serpent:
                    spawned = SpawnSerpentPrism(data);
                    break;
                case PrismType.Rhino:
                    spawned = SpawnRhinoPrism(data);
                    break;
                case PrismType.Squirrel:
                    spawned = SpawnSquirrelPrism(data);
                    break;
                case PrismType.Manta:
                    spawned = SpawnMantaPrism(data);
                    break;
                case PrismType.Sparrow:
                    spawned = SpawnSparrowPrism(data);
                    break;
                
                case PrismType.Explosion :
                    spawned = SpawnExplosion(data);
                    break;

                case PrismType.Implosion :
                    spawned = SpawnImplosion(data);
                    break;
                
                case PrismType.Grow :
                    spawned = SpawnGrow(data);
                    break;

                case PrismType.Boost :
                    spawned = SpawnBoostPrism(data);
                    break;

                // Add more cases here later
                // case "Shockwave":
                //     spawned = SpawnShockwave(data.OwnTeam, data.Position, data.Rotation);
                //     break;
            }

            return new PrismReturnEventData { SpawnedObject = spawned };
        }
        #endregion

        #region Spawners

        
        GameObject SpawnInteractivePrism(PrismEventData data)
        {
            if (interactivePrismPool == null) { CSDebug.LogWarning("[PrismFactory] interactivePrismPool not set."); return null; }
            var prism = interactivePrismPool.Get(data.SpawnPosition, data.Rotation, interactivePrismPool.transform);
            ClearPriorLifeKind(prism);
            return prism ? prism.gameObject : null;
        }
            
        GameObject SpawnDolphinPrism(PrismEventData data)
        {
            if (dolphinPrismPool == null) { CSDebug.LogWarning("[PrismFactory] dolphinPrismPool not set."); return null; }
            var prism = dolphinPrismPool.Get(data.SpawnPosition, data.Rotation, dolphinPrismPool.transform);
            ClearPriorLifeKind(prism);
            return prism ? prism.gameObject : null;
        }

        GameObject SpawnSerpentPrism(PrismEventData data)
        {
            if (serpentPrismPool == null) { CSDebug.LogWarning("[PrismFactory] serpentPrismPool not set."); return null; }
            var prism = serpentPrismPool.Get(data.SpawnPosition, data.Rotation, serpentPrismPool.transform);
            ClearPriorLifeKind(prism);
            return prism ? prism.gameObject : null;
        }

        GameObject SpawnSparrowPrism(PrismEventData data)
        {
            if (sparrowPrismPool == null) { CSDebug.LogWarning("[PrismFactory] sparrowPrismPool not set."); return null; }
            var prism = sparrowPrismPool.Get(data.SpawnPosition, data.Rotation, sparrowPrismPool.transform);
            ClearPriorLifeKind(prism);
            return prism ? prism.gameObject : null;
        }

        GameObject SpawnMantaPrism(PrismEventData data)
        {
            if (mantaPrismPool == null) { CSDebug.LogWarning("[PrismFactory] mantaPrismPool not set."); return null; }
            var prism = mantaPrismPool.Get(data.SpawnPosition, data.Rotation, mantaPrismPool.transform);
            ClearPriorLifeKind(prism);
            return prism ? prism.gameObject : null;
        }

        GameObject SpawnSquirrelPrism(PrismEventData data)
        {
            if (squirrelPrismPool == null) { CSDebug.LogWarning("[PrismFactory] squirrelPrismPool not set."); return null; }
            var prism = squirrelPrismPool.Get(data.SpawnPosition, data.Rotation, squirrelPrismPool.transform);
            ClearPriorLifeKind(prism);
            return prism ? prism.gameObject : null;
        }

        GameObject SpawnRhinoPrism(PrismEventData data)
        {
            if (rhinoPrismPool == null) { CSDebug.LogWarning("[PrismFactory] rhinoPrismPool not set."); return null; }
            var prism = rhinoPrismPool.Get(data.SpawnPosition, data.Rotation, rhinoPrismPool.transform);
            ClearPriorLifeKind(prism);
            return prism ? prism.gameObject : null;
        }

        // Fast-growing, collider-live-on-spawn prisms for boost-off surfaces (Squirrel tube,
        // joust danger blocks). waitTime 0 → the collider comes on the frame after Initialize
        // instead of after the 0.6s spawn window, so a skimmer can boost off it right away;
        // a high GrowthRate blooms it in fast. These timing overrides are safe because this is
        // a DEDICATED pool - they never recycle into a normal trail/AOE prism.
        GameObject SpawnBoostPrism(PrismEventData data)
        {
            if (boostPrismPool == null) { CSDebug.LogWarning("[PrismFactory] boostPrismPool not set."); return null; }
            var prism = boostPrismPool.Get(data.SpawnPosition, data.Rotation, boostPrismPool.transform);
            if (!prism) return null;

            prism.waitTime = 0f;
            prism.SetGrowthRate(boostPrismGrowthRate);

            // The same boost pool serves shielded omnicrystal rings AND danger joust rings; the consumer applies its
            // own kind after Initialize (see BoostRingBuilder.LayOne).
            ClearPriorLifeKind(prism);
            return prism.gameObject;
        }

        /// <summary>
        /// Pooled reuse: prismProperties kind flags persist across pool lives and Initialize re-engages from them, so
        /// a prior life's shield or danger would leak into this one. Every pool this factory serves clears them at Get;
        /// the requester sets its own kind after the spawn returns (VesselPrismController.CreateBlock only ever sets
        /// IsShielded to true). Until 2026-12-05 only the boost pool did: once PrismRecycler returned dead prisms, a
        /// Squirrel's drift-shielded prisms came back shielded in its straight trail (Caleb's fly test).
        /// </summary>
        static void ClearPriorLifeKind(Prism prism)
        {
            if (!prism || prism.prismProperties == null) return;
            prism.prismProperties.IsShielded = false;
            prism.prismProperties.IsSuperShielded = false;
            prism.prismProperties.IsDangerous = false;
            prism.prismProperties.speedDebuffAmount = 0f;
        }
        
        GameObject SpawnExplosion(PrismEventData data)
        {
            bool configured = CosmicShore.Utility.PrismDebris.Configure(explosionPool != null ? explosionPool.Prefab : null);

            // A CUT (the Rhino sword, Docs/PRISM_ANIMATION.md §4.10) is tried first and falls
            // through to the ordinary explosion on any refusal — the slice budget is full, its
            // config is off, the cut is degenerate — so a blade kill never loses its visual. It
            // wears the same tier palette the explosion would have.
            if (configured && data.SliceNormal.sqrMagnitude > 1e-8f &&
                TryGetTeamColors(data.ownDomain, data.Kind, out var sliceBright, out var sliceDark) &&
                CosmicShore.Utility.PrismSlice.TryRequest(
                    data.SpawnPosition, data.Rotation, data.Scale,
                    sliceBright, sliceDark, data.Velocity, data.SlicePoint, data.SliceNormal))
            {
                return null;
            }

            // The DETAIL LEVEL of the death (Docs/PRISM_ANIMATION.md §4.12), tried next on the same
            // terms: close to the viewer and within the budget, the cut of the explosion's wedges at a depth;
            // everywhere else (and for prism movement's collisions above level 1, which ask for plain)
            // level 0, the same fragment law on the explosion's own 24 wedges — leaving on the explosion's
            // own flight in its palette. Any refusal falls through to the explosion's graph, so a death
            // never loses its visual.
            if (configured &&
                TryGetTeamColors(data.ownDomain, data.Kind, out var detailBright, out var detailDark) &&
                CosmicShore.Utility.PrismInteractionLod.TryDestruction(
                    data.SpawnPosition, data.Rotation, data.Scale,
                    detailBright, detailDark, data.Velocity, data.DebrisSpeedLimit, data.Kind, data.PlainDeath))
            {
                return null;
            }

            // Batched pure-entity debris is the ONLY death-explosion carrier (D4).
            // The pool prefab stays the authored CONFIG source (mesh / material /
            // layer / clamp / duration). The factory never Get()s explosionPool
            // for this type. Callers treat a null spawn as fire-and-forget.
            if (configured &&
                TryGetTeamColors(data.ownDomain, data.Kind, out var bright, out var dark) &&
                CosmicShore.Utility.PrismDebris.TryRequestExplosion(
                    data.SpawnPosition, data.Rotation, data.Scale,
                    bright, dark, data.Velocity, data.DebrisSpeedLimit, data.Kind))
            {
                return null;
            }

            LogDeathVisualRefused("explosion");
            return null;
        }

        GameObject SpawnImplosion(PrismEventData data)
        {
            // Batched suction is the ONLY death-implosion carrier (D4). Grow
            // (PrismType.Grow / SpawnGrow) still Get()s implosionPool because the
            // batched carrier has no completion callback — ReverseSuction needs
            // OnGrowCompleted to spawn the real prism.
            bool configured = CosmicShore.Utility.PrismDebris.ConfigureImplosion(implosionPool != null ? implosionPool.Prefab : null);

            // The DETAIL LEVEL of the consumption (Docs/PRISM_ANIMATION.md §4.12, round 15), tried first: the
            // destruction's silver gnomon cut at the depth the prism's size on screen and the budget allow — level 0,
            // the explosion's own 24 wedges, everywhere else — every fragment drawn into the eater over the
            // implosion's own life. Any refusal falls through to the SuctionGraph's implosion, so a consumption never
            // loses its visual.
            if (configured &&
                TryGetTeamColors(data.ownDomain, data.Kind, out var detailBright, out var detailDark) &&
                CosmicShore.Utility.PrismInteractionLod.TrySuction(
                    data.SpawnPosition, data.Rotation, data.Scale,
                    detailBright, detailDark, data.TargetTransform))
            {
                return null;
            }

            if (configured &&
                TryGetTeamColors(data.ownDomain, data.Kind, out var bright, out var dark) &&
                CosmicShore.Utility.PrismDebris.TryRequestImplosion(
                    data.SpawnPosition, data.Rotation, data.Scale,
                    bright, dark, data.TargetTransform))
            {
                return null;
            }

            LogDeathVisualRefused("implosion");
            return null;
        }

        static void LogDeathVisualRefused(string family)
        {
            if (_loggedDeathVisualRefuse) return;
            _loggedDeathVisualRefuse = true;
            CSDebug.LogError(
                $"[PrismFactory] Batched {family} debris declined (unconfigured prefab, " +
                "missing theme colours, PrismRenderService off, or a 5s drain-fail hold). " +
                "Pooled death spawn is retired (Docs/PRISM_ANIMATION.md D4) — this death " +
                "has no visual. Grow (Sparrow ReverseSuction) is unaffected.");
        }

        GameObject SpawnGrow(PrismEventData data)
        {
            // LIVE gameplay carrier (Sparrow ReverseSuction). D4 retired pooled
            // death spawn; Grow stays on this pool because batched implosion is
            // fire-and-forget and has no OnGrowCompleted machinery.
            if (implosionPool == null)
            {
                CSDebug.LogError("[PrismFactory] SpawnGrow: implosionPool is unassigned — ReverseSuction visual dropped.");
                return null;
            }
            var obj = implosionPool.Get(data.SpawnPosition, data.Rotation, implosionPool.transform);
            if (obj == null)
            {
                CSDebug.LogError("[PrismFactory] SpawnGrow: implosionPool.Get returned null — ReverseSuction visual dropped.");
                return null;
            }
            obj.transform.localScale = data.Scale;
            ConfigureForTeam(obj.gameObject, data.ownDomain, data.Kind);

            // Self-unsubscribing callback so lambdas don't accumulate on pool reuse
            Action<PrismImplosion> growCallback = null;
            growCallback = _ =>
            {
                obj.OnReturnToPool -= growCallback;
                data.OnGrowCompleted?.Invoke();
            };
            obj.OnReturnToPool += growCallback;

            obj.StartGrow(data.TargetTransform, data.GrowDuration);

            return obj.gameObject;
        }
        
        /// <summary>
        /// Palette lookup shared by the entity-debris path (which has no GameObject for
        /// <see cref="ConfigureForTeam"/> to visit). Keyed on (domain, kind) and routed
        /// through <see cref="SO_ColorSet.TryGetPrismKindColors"/> — the same composition
        /// <c>ThemeManager</c> paints the live prism with — so a death visual always wears
        /// the colours of the mass it came from. A danger prism therefore shatters into the
        /// hot danger rim over its domain's shielded base, not into plain-domain debris.
        /// False when the theme is not populated yet — the death visual is skipped
        /// (pooled death spawn is retired; Grow still tints via <see cref="ConfigureForTeam"/>).
        /// </summary>
        private bool TryGetTeamColors(Domains domain, PrismKind kind, out Color bright, out Color dark)
        {
            bright = Color.white;
            dark = Color.black;
            if (!_themeManagerData || !_themeManagerData.ColorSet) return false;
            return _themeManagerData.ColorSet.TryGetPrismKindColors(domain, kind, out bright, out dark);
        }

        private void ConfigureForTeam(GameObject obj, Domains domain, PrismKind kind)
        {
            if (!obj) return;

            if (!_themeManagerData || !_themeManagerData.ColorSet)
            {
                CSDebug.LogWarning("[PrismFactory] ThemeManagerData or ColorSet is null.");
                return;
            }

            if (!_themeManagerData.TeamMaterialSets.TryGetValue(domain, out var materialSet))
            {
                CSDebug.LogWarning($"[PrismFactory] No material set for team '{domain}'.");
                return;
            }

            if (!_themeManagerData.ColorSet.TryGetPrismKindColors(domain, kind, out var bright, out var dark))
                return;

            // Effect components route team colors to whichever render path is
            // active (companion entity overrides or legacy MPB) when their
            // animation starts — the factory just hands them the palette.
            if (obj.TryGetComponent(out CosmicShore.Utility.PrismExplosion explosion))
            {
                explosion.SetTeamColors(bright, dark);
                return;
            }
            if (obj.TryGetComponent(out CosmicShore.Utility.PrismImplosion implosion))
            {
                implosion.SetTeamColors(bright, dark);
                return;
            }

            var renderer = obj.GetComponent<Renderer>();
            if (renderer && materialSet)
            {
                renderer.GetPropertyBlock(mpb);
                // Apply basic material set - refine later if different prisms need different materials
                mpb.SetColor(DarkColorID, dark);
                mpb.SetColor(BrightColorID, bright);
                renderer.SetPropertyBlock(mpb);
            }
        }
        #endregion
    }
}
