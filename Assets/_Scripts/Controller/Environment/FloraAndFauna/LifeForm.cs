using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Core;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using CosmicShore.Soap;
using Reflex.Attributes;
using UnityEngine;
using UnityEngine.Serialization;
using Random = UnityEngine.Random;
using CosmicShore.Data;
namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Abstract base for all lifeforms with health/spindle infrastructure (primarily Flora).
    /// Delegates health block tracking to <see cref="HealthBlockTracker"/> and
    /// spindle tracking to <see cref="SpindleTracker"/> for SRP compliance.
    /// </summary>
    public abstract class LifeForm : MonoBehaviour, ILifeFormEntity
    {
        [Inject] AudioSystem audioSystem;
        [Header("Data References")]
        [Inject] protected GameDataSO gameData;
        [SerializeField] protected CellRuntimeDataSO cellData;

        [Header("Health & Visuals")]
        [FormerlySerializedAs("healthBlock")]
        [SerializeField] protected HealthPrism healthPrism;
        [SerializeField] protected Spindle spindle;

        [Header("Lifecycle")]
        [SerializeField] int healthBlocksForMaturity = 1;
        [SerializeField] int minHealthBlocks = 0;
        [SerializeField] float shieldPeriod = 0;
        [SerializeField] private bool autoInitialize = true;

        [Tooltip("Seconds between spindle rings on a JOUSTED death, where the structure " +
                 "unravels from the heart outward instead of detonating (Docs/ECOSYSTEM.md §26). " +
                 "The fauna counterpart is LightFaunaDataSO.witherRingInterval. 0 collapses the " +
                 "whole body in a single frame, which reads as a pop - keep it above zero.")]
        [SerializeField, Min(0.01f)] float witherRingInterval = 0.25f;

        [Header("Team")]
        [FormerlySerializedAs("Team")]
        public Domains domain;

        [Header("Events")]
        [SerializeField] ScriptableEventInt onLifeFormCreated;
        [SerializeField] ScriptableEventInt onLifeFormDestroyed;

        // --- Public contract (ILifeFormEntity) ---
        public Domains Domain => domain;

        /// <summary>Elemental contract: the element this lifeform carries (its crystal's element).</summary>
        public Element Element => crystal ? crystal.crystalProperties.Element : Element.None;

        /// <summary>
        /// This lifeform's HEART, as a transform: the crystal while it lives, and the lifeform's
        /// own root when it carries none (a colony root, a plant whose crystal has not resolved
        /// yet). Read LIVE and never cached by callers - a lattice plant moves its crystal onto its
        /// lattice site after seating it, and a creature carries its heart with it.
        /// </summary>
        public Transform HeartTransform => crystal ? crystal.transform : transform;

        /// <summary>
        /// Elemental contract: sizes this lifeform's heart to the one elemental crystal size
        /// (<see cref="CosmicShore.ScriptableObjects.ElementalCrystalSetSO.CrystalWorldScale"/>).
        /// Called from the spawn path BEFORE Initialize — it spawns AT size, nothing pops.
        /// Idempotent, and safe before the crystal field is resolved.
        /// </summary>
        public void ApplyHeartSize()
        {
            // Resolve early: the spawner calls this BEFORE Initialize, so the field it assigns
            // is not populated yet unless ApplyElement provisioned one.
            if (!crystal) crystal = GetComponentInChildren<Crystal>(true);
            LifeFormCrystal.ApplyHeartSize(crystal);
        }

        /// <summary>Rooted flora never travel - which makes them trivially joustable.</summary>
        public float CurrentSpeed => 0f;

        /// <summary>
        /// A faster vessel jousted this lifeform's heart: dies through the normal death path
        /// (wither via spindles, crystal drop - mass conserved, continuity honored). Idempotent.
        ///
        /// The style is stamped BEFORE the death runs because the death READS it: a joust does
        /// not detonate the plant. The jouster took the heart, so the structure comes apart
        /// FROM THE HEART OUTWARD and its prisms stay standing as a skeleton
        /// (Docs/ECOSYSTEM.md §26).
        /// </summary>
        /// <inheritdoc/>
        /// <remarks>The exact pair <see cref="Jousted"/> has always gated on - published so a
        /// caller holding only the heart can ask the same question before acting on it.</remarks>
        public bool IsDying => dying || isCleaningUp;

        public bool Jousted(string killerName)
        {
            if (dying || isCleaningUp) return false;
            // A silenced pilot harms no lifeform (VesselSilence, Docs/ElementalAbilitySystem/SILENCE.md).
            if (VesselSilence.IsSilenced(killerName)) return false;
            dying = true;
            deathStyle = LifeformDeathStyle.Jousted;
            Die(killerName);
            return true;
        }

        /// <summary>
        /// NOURISH: an own-domain pilot fed this lifeform (the Squirrel's Space-5 'Shepherd'
        /// joust). The base lifeform has no food web of its own to advance, so it declines;
        /// <see cref="Flora"/> advances its growth quota toward the next seeding and
        /// <see cref="Fauna"/> resets its starvation clock and advances its birth counter.
        ///
        /// <para>This replaces the level-up that used to be the ally joust's whole effect
        /// (Docs/ECOSYSTEM.md §40.4). Shepherding now pays out as a POPULATION rather than as a
        /// bigger individual — the food web makes the change, not a designer.</para>
        /// </summary>
        public virtual bool Nourish() => false;

        /// <summary>
        /// Elemental contract: provisions this lifeform's crystal to EXACTLY the given element
        /// (element as data - one base prefab, per-element variants from config). Call BEFORE
        /// Initialize so the crystal lookup there finds the provisioned one. None is a no-op.
        /// </summary>
        public void ApplyElement(Element element)
        {
            if (element == Element.None) return;
            crystal = LifeFormCrystal.EnsureElementalCrystal(this, element);
        }

        /// <summary>
        /// Applies the config's per-variant expression - the deltas that used to force a flora
        /// prefab variant per element (see FloraVariantTuning). Base handles what every
        /// lifeform has (shield cadence); Flora / AssembledFlora layer leaf shape, growth
        /// tempo, planting radius, and prism budget on top. Call BEFORE Initialize - leafSize
        /// is consumed there.
        /// </summary>
        public virtual void ApplyVariantTuning(FloraVariantTuning tuning)
        {
            if (tuning == null) return;
            if (tuning.ShieldPeriod >= 0f) shieldPeriod = tuning.ShieldPeriod;
            if (tuning.WitherRingInterval > 0f) witherRingInterval = tuning.WitherRingInterval;
            // Every heart is the one elemental crystal size; the tuning's HeartWorldScale is no
            // longer read (Docs/ECOSYSTEM.md §40.2).
            ApplyHeartSize();
        }

        public static event Action<string, int> OnLifeFormDeath;

        // Scoring subscribers (BaseScoring) are plain C# objects that unsubscribe on a GAMEPLAY
        // event (turn end), not a lifecycle one — with domain reload disabled a mid-turn play
        // exit would carry their dead handlers into the next session.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => OnLifeFormDeath = null;

        // --- Composition: extracted trackers (SRP) ---
        protected HealthBlockTracker healthTracker;
        /// <summary>The live health prisms (body mass) this lifeform holds right now - for a plant, what is left to eat.
        /// Read-only; Tandava's director ranks plants by it.</summary>
        public int HealthBlockCount => healthTracker?.Count ?? 0;

        /// <summary>True when losing one more health prism would kill this lifeform (its count would fall to the
        /// lethal floor, or to nothing). An AMBIENT process that removes mass - the quasicrystal's phason drift,
        /// Docs/ECOSYSTEM.md 37.13 - asks first, so that it rearranges a plant and never kills one.</summary>
        public bool OneLossFromDeath => HealthBlockCount - 1 <= Mathf.Max(0, minHealthBlocks);
        protected SpindleTracker spindleTracker;

        // --- Internal state ---
        protected Crystal crystal;
        protected Cell cell;

        // How this lifeform is coming apart - written by the force that killed it (today only
        // Jousted, stamped in Jousted()). Everything else keeps the ordinary destruction.
        LifeformDeathStyle deathStyle = LifeformDeathStyle.Withered;

        bool dying;
        bool isCleaningUp;
        bool initialized;

        // --- Lifecycle: Enable / Disable ---

        protected virtual void OnEnable()
        {
            if (gameData != null)
                gameData.OnShowGameEndScreen.OnRaised += HandleTurnEnded;
        }

        protected virtual void OnDisable()
        {
            if (gameData != null)
                gameData.OnShowGameEndScreen.OnRaised -= HandleTurnEnded;
        }

        // --- Lifecycle: Start / Initialize ---

        protected virtual void Start()
        {
            if (!autoInitialize || initialized) return;
            if (!cell)
                cell = cellData.Cell;
            Initialize(cell);
        }

        public virtual void Initialize(Cell cell)
        {
            if (initialized) return;
            initialized = true;

            this.cell = cell;
            // Pass cell to the tracker so Add/Remove/CleanupDeadRefs forward to
            // Cell.AddBlock/RemoveBlock and feed Cell.LiveBlockCount.
            healthTracker = new HealthBlockTracker(healthBlocksForMaturity, minHealthBlocks, cell);
            spindleTracker = new SpindleTracker();

            crystal = GetComponentInChildren<Crystal>();
            // The crystal is this lifeform's HEART while it lives: joustable by a faster vessel
            // (destroys opposing-domain lifeforms; Space-5 levels up allies) but never
            // skim-collectable until death drops it. Cleared by ActivateCrystal in Die.
            if (crystal) crystal.SetEmbeddedIn(this);

            // The ELEMENT gets the last word on this lifeform's FORM, and it has to get it
            // here: the crystal that carries the element was resolved two lines up, and
            // BindEmbeddedParts on the next line stamps the prefab's own prisms. A form
            // applied after that leaves the SEED prism at the pre-element size while
            // everything grown afterwards expresses the element - the same ordering argument
            // Flora.ApplyCellPrismScale records. See Flora.OnElementResolved.
            OnElementResolved();

            BindEmbeddedParts();

            // The ELEMENT gets the last word on the cadence - after the prefab, after the
            // config's variant block, and after the cell's overrides, because it is the only
            // point where every one of them has already been applied AND the crystal that
            // carries the element has been resolved (two lines up). See
            // Flora.ResolveShieldPeriod: Mass armours its mass, and a config must not be
            // able to author that away by leaving the field at 0 (nor armour a Charge plant, whose prisms are danger).
            shieldPeriod = ResolveShieldPeriod(shieldPeriod);

            if (shieldPeriod > 0)
                StartCoroutine(ShieldRegenCoroutine());

            if (cell != null)
                onLifeFormCreated?.Raise(cell.ID);
        }

        void BindEmbeddedParts()
        {
            foreach (var sp in GetComponentsInChildren<Spindle>(true))
            {
                if (!sp) continue;
                AddSpindle(sp);
            }

            foreach (var hp in GetComponentsInChildren<HealthPrism>(true))
            {
                if (!hp) continue;
                hp.LifeForm = this;
                hp.ChangeTeam(domain);
                hp.Initialize("FaunaPrefab");
                AddHealthBlock(hp);
            }
        }

        // --- Health Block Management (delegates to HealthBlockTracker) ---

        public virtual void AddHealthBlock(HealthPrism healthPrism)
        {
            if (!healthPrism) return;
            healthTracker.Add(healthPrism, this, NewBlockDomain);
        }

        /// <summary>The domain a prism this lifeform takes on is filed in (before the cell files it in its per-domain grids).
        /// Its own domain, except a lifeform built from several domains' mass (the bee hive's comb, Docs/ECOSYSTEM.md §66).</summary>
        protected virtual Domains NewBlockDomain => domain;

        public virtual void RemoveHealthBlock(HealthPrism healthPrism, string killerName = "")
        {
            if (!healthPrism) return;
            healthTracker.Remove(healthPrism, killerName);
            spindleTracker.CleanupDeadRefs();
            CheckIfDead(killerName);
        }

        /// <summary>Drops a prism from this lifeform's tracker with NO death check - the prism
        /// is leaving for the pool (<see cref="HealthPrism.DetachForPool"/>), not dying. A
        /// retired world's lifeforms must not later act on mass that already belongs to
        /// somebody else.</summary>
        public void ForgetHealthBlock(HealthPrism healthPrism)
        {
            if (healthPrism) healthTracker?.Remove(healthPrism);
        }

        /// <summary>True once <see cref="RetireWithWorld"/> ran: this lifeform's whole world is going, so its limbs
        /// take the scene unload's short way out (<c>Spindle.GoingWithWorld</c>).</summary>
        public bool IsRetiringWithWorld { get; private set; }

        /// <summary>
        /// The world this lifeform lives in is being retired as a whole (an Arkway cell strike):
        /// no death, no crystal drop, no death sound - the world goes, and the lifeform with it.
        /// Without this every plant in a struck cell ran the full <c>Die</c> path as its root
        /// was destroyed, one creature-death SFX each.
        /// </summary>
        public void RetireWithWorld()
        {
            IsRetiringWithWorld = true;
            isCleaningUp = true;
            dying = true;
            StopAllCoroutines();
        }

        // --- Spindle Management (delegates to SpindleTracker) ---

        public void AddSpindle(Spindle spindle)
        {
            spindleTracker.Add(spindle, this);
        }

        public Spindle AddSpindle()
        {
            Spindle newSpindle = spindleTracker.Instantiate(spindle, transform);
            spindleTracker.Add(newSpindle, this);
            return newSpindle;
        }

        public virtual void RemoveSpindle(Spindle spindle)
        {
            spindleTracker.Remove(spindle);

            // Spindle.OnDisable skips ITS OWN CheckIfDead during scene unload "so the death
            // cascade doesn't spawn GameObjects during teardown" - but this call ran it anyway,
            // so unloading a scene killed every plant: explosions, SFX, and the lazily created
            // [PrismTimerManager] / [PrismDebris] hosts that Unity then reports as "objects not
            // cleaned up when closing the scene". Teardown is not a death.
            if (!gameObject.scene.isLoaded) return;

            CheckIfDead();
        }

        // --- Death / Lifecycle ---

        public void CheckIfDead(string killerName = "")
        {
            if (dying) return;

            healthTracker.CleanupDeadRefs();
            spindleTracker.CleanupDeadRefs();

            if (healthTracker.IsLethal())
            {
                dying = true;
                Die(killerName);
                return;
            }

            if (DiesWithoutSpindles && spindleTracker.IsEmpty())
            {
                dying = true;
                Die();
            }
        }

        /// <summary>A lifeform with no spindle left is dead: its limbs are what hold it together. False only for a
        /// species that grows no limbs at all and stands on its health prisms alone (the breathing crystal,
        /// Docs/ECOSYSTEM.md 37.15), which would otherwise die the moment it was planted.</summary>
        protected virtual bool DiesWithoutSpindles => true;

        /// <summary>
        /// Die exactly once, from a path that did not come through <see cref="CheckIfDead"/> or <see cref="Jousted"/>
        /// (a replicated mirror, a plant that never grew a leaf). Those two latch <c>dying</c> before they call
        /// <see cref="Die"/>; a bare <c>Die()</c> does not, and <see cref="Die"/> itself re-enters: its destruction
        /// damages every remaining prism and withers every spindle, each of which reports back through
        /// <see cref="RemoveHealthBlock"/> / <see cref="RemoveSpindle"/> to <see cref="CheckIfDead"/>, which, finding
        /// <c>dying</c> still false, ran the whole death a SECOND time: the death event again (attributed to the
        /// destruction's "Guy Fawkes"), the heart again, the cell's unregister and destroyed-lifeform event again.
        /// </summary>
        protected void DieOnce(string killerName = "")
        {
            if (dying || isCleaningUp) return;
            dying = true;
            Die(killerName);
        }

        protected virtual void Die(string killerName = "")
        {
            if (isCleaningUp) return;

            audioSystem?.PlayGameplaySFX(GameplaySFXCategory.CreatureDeath, transform.position);

            if (crystal && crystal.gameObject.activeInHierarchy && !isCleaningUp)
                crystal.ActivateCrystal();

            int cellId = cell ? cell.ID : -1;

            if (!string.IsNullOrEmpty(killerName))
                OnLifeFormDeath?.Invoke(killerName, cellId);

            if (cell)
                cell.UnregisterSpawnedObject(gameObject);

            // Before the destruction step, so the ordered wither it may start survives.
            StopAllCoroutines();

            if (deathStyle == LifeformDeathStyle.Jousted)
                WitherToSkeleton();
            else
                DestroyStructure();

            if (gameObject.activeInHierarchy)
                StartCoroutine(DieCoroutine(cellId));
            else if (!isCleaningUp)
                Destroy(gameObject);
        }

        /// <summary>The ordinary flora death: the remaining structure blows apart where it stood.</summary>
        void DestroyStructure()
        {
            healthTracker.DamageAll(Domains.Blue);
            spindleTracker.ForceWitherAll(gameObject);
        }

        /// <summary>
        /// The JOUSTED death (Docs/ECOSYSTEM.md §26): a vessel took this lifeform's heart, so
        /// the plant does not detonate. Its prisms are left standing as a skeleton - the frame
        /// of the thing that grew here, now ordinary cell mass the food web can graze - while
        /// the soft tissue withers spindle by spindle FROM THE MISSING CRYSTAL TO THE LEAVES
        /// along the spindle tree (<see cref="Spindle.OrderHeartOutward"/>), unravelling around
        /// the hole the joust left. This is the ONE sanctioned exception to "every standing limb
        /// has a path to its crystal" (Docs/ECOSYSTEM.md §26.10): every other death and every
        /// graze spends a lifeform outside-in. The mirror of the starvation wither a creature
        /// does (see <see cref="LightFauna"/>).
        ///
        /// <see cref="DieCoroutine"/> is what waits for it: the husk is destroyed only once
        /// every spindle has finished evaporating, so this needs no completion callback.
        /// </summary>
        void WitherToSkeleton()
        {
            // Where the wither starts. Read now — the heart was freed a few lines above and is
            // already on its way to whoever took it.
            Vector3 heart = crystal ? crystal.transform.position : transform.position;

            // Ordered BEFORE isolation, because the order is read off the spindle tree and
            // isolation is what severs it. The joust exception: crystal-adjacent limbs first.
            var spindles = Spindle.OrderHeartOutward(GetComponentsInChildren<Spindle>(true), heart);

            // Isolate: ForceWither recurses into child spindles and destroying a spindle
            // destroys its children, either of which would collapse the plant in one step.
            foreach (var sp in spindles)
                sp.IsolateForOrderedWither(transform);

            // The frame stays. Must precede the wither: a health prism is parented to a
            // spindle, so evaporating spindles first would destroy the mass this conserves.
            Transform skeletonParent = cell ? cell.transform : null;
            foreach (var hp in GetComponentsInChildren<HealthPrism>(true))
                if (hp && !hp.destroyed) hp.LeaveAsSkeleton(skeletonParent, recycleWhenDestroyed: true);

            // Can't animate while inactive (scene teardown) - the skeleton above already
            // conserved the mass, so collapse what's left in one step rather than throwing.
            if (!gameObject.activeInHierarchy)
            {
                foreach (var sp in spindles)
                    if (sp) sp.ForceWither();
                return;
            }

            for (int i = 0; i < spindles.Count; i++)
                if (spindles[i]) spindles[i].ForceWither(i * witherRingInterval);
        }

        IEnumerator DieCoroutine(int cellId)
        {
            while (true)
            {
                spindleTracker.CleanupDeadRefs();
                if (spindleTracker.IsEmpty()) break;
                yield return null;
            }

            if (!isCleaningUp)
            {
                onLifeFormDestroyed?.Raise(cellId);
                Destroy(gameObject);
            }
        }

        // --- Team Assignment ---

        public GameObject GetGameObject() => gameObject;

        public void SetTeam(Domains domain)
        {
            this.domain = domain;
            healthTracker?.SetTeam(domain);

            var allHealthPrisms = GetComponentsInChildren<HealthPrism>(true);
            foreach (var hp in allHealthPrisms)
                if (hp) hp.ChangeTeam(domain);
        }

        // --- Shield Regeneration ---

        /// <summary>
        /// The last word on this lifeform's shield cadence, asked once at
        /// <see cref="Initialize"/> with whatever the prefab + config + cell overrides
        /// resolved to. The base keeps it exactly as authored; a subclass overrides only to
        /// express an ELEMENTAL law that must hold on every spawn path
        /// (<c>Flora.ResolveShieldPeriod</c> - Mass armours its leaves, Charge never does; <c>ElementalArmour</c>).
        ///
        /// <para>It is a hook rather than a line in <see cref="ApplyVariantTuning"/> because
        /// the element is not known there: the crystal is resolved in Initialize, and the
        /// variant block itself arrives BEFORE it and would be overwritten by the cell's
        /// overrides afterwards.</para>
        /// </summary>
        protected virtual float ResolveShieldPeriod(float authored) => authored;

        /// <summary>True when this lifeform re-armours its own prisms on a cadence (Mass by law, or an authored
        /// period). Its shields are the law's to keep, so nothing ambient may raise or drop them.</summary>
        public bool RunsShieldRegen => shieldPeriod > 0;

        // Scratch + cached yield for ShieldRegenCoroutine. This runs forever on every SHIELDED
        // lifeform, and Mass floors every Mass plant at a 1 s period (ElementalArmour.ShieldPeriod),
        // so the old body allocated a fresh List per cycle AND a WaitForSeconds PER PRISM - on a
        // plant with dozens of prisms, dozens of allocations a second, times the population.
        // Measured contribution in a boot-world spike frame: Docs/archive/PERFORMANCE_LOG_2026.md §0.8.
        //
        // The snapshot itself is load-bearing and is KEPT: the tracker mutates while this
        // coroutine yields between prisms (grazing, growth), so iterating it directly would
        // throw. Reusing one list preserves the snapshot and drops the garbage. It is a
        // `List` rather than the tracker's own `HashSet` on purpose - AddRange over an
        // ICollection is a straight array copy, so the refill allocates nothing once the
        // capacity has settled.
        //
        // Hoisting the wait OUT of the per-prism loop is unobservable: `shieldPeriod` is
        // written only by `ApplyVariantTuning` and by `ResolveShieldPeriod` on the line above
        // the StartCoroutine, and has no runtime writer at all - so it cannot change between
        // two prisms of one cycle. The per-cycle re-mint covers it if one is ever added.
        readonly List<HealthPrism> _shieldRegenScratch = new();
        WaitForSeconds _shieldWait;
        float _shieldWaitFor = float.NaN;

        /// <summary>
        /// Called once during <see cref="Initialize"/>, after the crystal carrying this
        /// lifeform's ELEMENT has been resolved and BEFORE the prefab's own prisms are bound
        /// and stamped. The hook for anything whose value is a function of the element and has
        /// to be in place before the first prism exists - today, the flora leaf form
        /// (<c>Flora.OnElementResolved</c> -> <c>FloraElementalForm</c>).
        ///
        /// <para>Base does nothing, deliberately: <b>fauna are not plants.</b> The elemental
        /// FORM laws are written about the food web's mass, and a creature's body prisms are
        /// not that - the same reason <see cref="ResolveShieldPeriod"/> is overridden on
        /// <c>Flora</c> rather than here.</para>
        /// </summary>
        protected virtual void OnElementResolved() { }

        IEnumerator ShieldRegenCoroutine()
        {
            while (shieldPeriod > 0)
            {
                if (_shieldWait == null || shieldPeriod != _shieldWaitFor)
                {
                    _shieldWaitFor = shieldPeriod;
                    _shieldWait = new WaitForSeconds(shieldPeriod);
                }

                _shieldRegenScratch.Clear();
                _shieldRegenScratch.AddRange(healthTracker.All);

                if (_shieldRegenScratch.Count > 0)
                {
                    for (int i = 0; i < _shieldRegenScratch.Count; i++)
                    {
                        var block = _shieldRegenScratch[i];
                        // A danger prism is never armoured over: a shield CLEARS danger (PrismStateManager.ApplyShieldState),
                        // so the regen used to strip every authored danger prism of an armoured plant within a cycle -
                        // a Charge gyroid's octagon ring was danger for its first few seconds only (Docs/ECOSYSTEM.md §65).
                        if (block && block.prismProperties is not { IsDangerous: true }) block.ActivateShield();
                        yield return _shieldWait;
                    }
                }
                else
                {
                    yield return _shieldWait;
                }
            }
        }

        // --- Turn End Cleanup ---

        protected virtual void HandleTurnEnded()
        {
            isCleaningUp = true;
            StopAllCoroutines();
            // Drain still-living blocks to the cell counter - turn-end Destroys the
            // gameObject without running Die()/RemoveHealthBlock, so without this
            // Cell.LiveBlockCount drifts upward across rounds.
            if (cell != null && healthTracker != null)
                foreach (var hp in healthTracker.All)
                    if (hp) cell.RemoveBlock(hp);
            if (gameObject) Destroy(gameObject);
        }
    }
}
