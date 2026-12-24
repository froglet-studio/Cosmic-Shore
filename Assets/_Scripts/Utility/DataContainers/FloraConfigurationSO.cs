using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using Unity.Entities.UI;
using UnityEngine;
using Random = UnityEngine.Random;

namespace CosmicShore.Utility
{
    [CreateAssetMenu(
        fileName = "Flora Configuration",
        menuName = "ScriptableObjects/DataContainers/" + nameof(FloraConfigurationSO))]
    public class FloraConfigurationSO : ScriptableObject
    {
        public Flora FloraPrefab;

        [Tooltip("Replicate this species' PLANTING decisions - which species, where, which " +
                 "domain, which element - so every peer's forest stands in the same places. " +
                 "GROWTH stays LOCAL and is expected to differ per peer: a plant's shape is " +
                 "emergent from the local spatial index (it reserves against this peer's own " +
                 "occupancy, trails included), so a shared seed could not make the shapes match " +
                 "and is deliberately not attempted.\n\n" +
                 "ON BY DEFAULT since 2026-12-12 (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S3): every " +
                 "flora family passes the replication audit (Docs/ECOSYSTEM_NETWORK_SYNC.md §4), so a " +
                 "config that says nothing replicates. Turn it OFF only with a reason written in " +
                 "Tools/Build/author_flora_sync_assets.py's OPT_OUT table, whose --check fails on an " +
                 "unexplained off.\n\n" +
                 "Replication rides the CELL's FloraNetworkSync (flora carry no NetworkObject of their " +
                 "own). Every networked scene's Cell carries one; a party CLIENT plants none of a synced " +
                 "species itself (CellLifeSpawnerBase's client gate), so a networked cell without it " +
                 "would leave a guest's forest bare.")]
        public bool NetworkSynced = true;
        [MinMax(0f, 1f)]
        public float SpawnProbability;
        public int InitialSpawnCount;
        public bool OverrideDefaultPlantPeriod;
        public int NewPlantPeriod = int.MaxValue;

        [Header("Population (the flora twin of the fauna pipeline - Docs/ECOSYSTEM.md §32)")]
        [Tooltip("SEED FLOOR for this species: the periodic spawner only tops the live plant " +
                 "count back up to this (bootstrap + extinction recovery). Above the floor the " +
                 "population is driven by the plants' own REPRODUCTION and bounded by grazing - " +
                 "the food web, not the spawner.\n\n" +
                 "0 (the default) keeps the LEGACY behaviour: the spawner plants one every plant " +
                 "period forever, bounded only by the cell's Frenzy gate. Authoring it is how a " +
                 "species opts into the population model.")]
        [Min(0)] public int PopulationSize = 0;

        [Tooltip("Hard per-cell cap on this species' live PLANT count. A PERFORMANCE backstop - " +
                 "each plant is a lifeform, so it carries a heart crystal whose collider is " +
                 "always on (Docs/ECOSYSTEM.md §21.6). Size it to the collider budget, not to " +
                 "where you want the forest to sit; grazing is the real control. 0 = uncapped.\n\n" +
                 "Scaled together with the seed floor by SpawnProfileSO.FloraPopulationScale - a " +
                 "scalar that moved only the floor would be clamped away by the cap and read as " +
                 "doing nothing.")]
        [Min(0)] public int MaxLivePopulation = 0;

        [Header("Reproduction - a plant funds its own offspring out of GROWTH")]
        [Tooltip("Prisms this plant must GROW per offspring. Growth is a plant's feeding: it " +
                 "converts the space it managed to grow into into population, exactly as a " +
                 "creature converts prey. 0 = this species does not reproduce; the seed floor is " +
                 "then its only source.\n\n" +
                 "Set it at (or near) the plant's own live-prism budget and the species reads as " +
                 "a colonizer: a plant completes itself, seeds one neighbour, and only funds " +
                 "another after grazing forces it to regrow. Lower converts growth to population " +
                 "faster.\n\n" +
                 "This is the SPECIES baseline, not the final number: THE TIME LAW scales it by " +
                 "the plant's own ELEMENT at spawn (Time x1.25 rate, so a smaller quota; the " +
                 "other three x0.8). It has to be code rather than data because this field is " +
                 "authored per CONFIG while the element is ROLLED per plant - see " +
                 "Flora.ResolveGrowthPerOffspring and Docs/ECOSYSTEM.md \u00a738. A LATTICE " +
                 "species ignores this field entirely: its births are a population event on the " +
                 "cell's fauna-wave clock (\u00a732.7).")]
        [Min(0)] public int GrowthPerOffspring = 0;

        [Tooltip("Offspring seeded per birth.")]
        [Min(1)] public int OffspringPerBirth = 1;

        [Tooltip("Minimum seconds between births per plant. Throttles a burst when a heavily " +
                 "grazed plant regrows quickly.")]
        [Min(0f)] public float ReproductionCooldownSeconds = 5f;

        [Tooltip("Fraction of its OWN live-prism budget a plant must currently hold before it " +
                 "may seed. Guards the case a pure growth quota cannot see: a plant grazed to a " +
                 "stub has still ACCUMULATED its quota across several regrow cycles, and a " +
                 "near-dead plant seeding a child reads wrong. 0 (default) = no maturity gate.")]
        [Range(0f, 1f)] public float MaturityFraction = 0f;

        [Tooltip("How far from its parent an offspring is planted, in world units, for species " +
                 "whose growth rule has no opinion about where the next plant goes.\n\n" +
                 "A LATTICE species ignores this: AssembledFlora hands the daughter the exact " +
                 "bond site its own growth would have filled next, which is what makes many " +
                 "small plants add up to one continuous gyroid (Docs/ECOSYSTEM.md §32.2).")]
        [Min(0f)] public float OffspringSpread = 60f;

        [Tooltip("Ground this species prefers when the cell's authored environment prepared " +
                 "planting sites (a garden's beds, trellis feet, hanging baskets, pool rim). " +
                 "A preference, not a requirement: a garden with none of the preferred kinds " +
                 "falls back to any prepared site, and a cell with no prepared ground at all " +
                 "disperses the flora across the membrane exactly as before. Leave as Any " +
                 "for a species with no opinion.")]
        public FloraSiteKind PreferredSites = FloraSiteKind.Any;

        [Header("Elemental contract (element as data - one base prefab, variants from config)")]
        [Tooltip("The element this flora config spawns as. None = keep the prefab-authored " +
                 "crystal element (the legacy per-element prefab-variant path, e.g. the four " +
                 "GyroidFlora prefabs). Setting it provisions the crystal from " +
                 "ElementalCrystalSet at spawn, before Initialize.")]
        public Element Element = Element.None;

        [Tooltip("Per-variant expression applied on top of the base prefab at spawn - the " +
                 "fields that differ between the authored Charge/Mass/Space/Time GyroidFlora " +
                 "prefabs. Leave Enabled off to keep the prefab as authored.")]
        public FloraVariantTuning Variant = new();

        [Header("Variant spread - one config spans all four of a species' elements")]
        [Tooltip("Roll the ELEMENT per spawn instead of planting this config's single element. " +
                 "The element's identity (leaf prism shape, growth tempo, shield cadence, prism " +
                 "budget) comes from the palette below, so a rolled element is expressed as " +
                 "authored - not just a recoloured crystal. Empty palette = roll the element " +
                 "alone and keep this config's own Variant tuning.")]
        public bool SpreadElements = false;

        [Tooltip("Per-element sibling configs that define each element's identity (normally the " +
                 "four canonical assets in _SO_Assets/Lifeforms for this species). Only Element " +
                 "and Variant are read from them - planting counts, periods and probability stay " +
                 "on THIS config, so the cell keeps its own density tuning.")]
        public List<FloraConfigurationSO> ElementPalette = new();

        // THERE IS NO LEVEL, and there is no field here for one. A plant is its species and
        // its element; the four elemental variations ARE its whole variation, and each states
        // its own leaf shape, growth tempo, shield cadence, prism budget and HEART SIZE exactly
        // once (Docs/ECOSYSTEM.md §40, which retires §33 and §17's level half). A rolled seed
        // level (the retired LifeformLevelSpread) and an earned one (LeafScalePerLevel, spent
        // per reproduction) are BOTH gone: the first handed a plant a life it had not lived,
        // and the second made a species' leaf a hidden per-individual history — which the three
        // LATTICE species could never honour anyway, because two prism sizes cannot tile one
        // lattice. Element spread above is untouched - an element is an identity.

        [Header("Cell-level overrides - applied AFTER the rolled variant, so they survive SpreadElements")]
        [Tooltip("OUTER edge of the planting band this cell wants for this species, as a fraction " +
                 "of the membrane radius, overriding whatever the rolled variant carries. -1 = off.\n\n" +
                 "This exists because planting radius is a CELL fact, not an element fact - " +
                 "'Space coral grows 20x1x1 needles' is an identity, 'coral fills this arena from " +
                 "the nucleus out to 0.95 R' is a layout decision - yet both live in the same " +
                 "Variant block, and with SpreadElements on the palette sibling's whole Variant " +
                 "replaces this config's. Without these fields a cell cannot use the canonical " +
                 "per-element assets AND choose where they grow.")]
        [Min(-1f)] public float PlantRadiusCellFractionMaxOverride = -1f;

        [Tooltip("INNER edge of the planting band, as a fraction of the membrane radius. 0 " +
                 "collapses the band to a single shell at the outer fraction. -1 = off. The " +
                 "runtime clamps it outside the cell's nucleus regardless, so authoring 0 here " +
                 "means 'from the nucleus outward', not 'from the cell centre'.")]
        [Min(-1f)] public float PlantRadiusCellFractionMinOverride = -1f;

        [Tooltip("HOW BIG one plant of this species may get in this cell (live-prism budget), " +
                 "overriding the rolled variant. -1 = off. The cell-level half of the same split: " +
                 "an arena sizes its plants to its own phase ladder and collider budget, and it " +
                 "must be able to do that without forking the species' element assets.")]
        [Min(-1)] public int MaxTotalSpawnedObjectsOverride = -1;

        [Tooltip("Round 11-10 (Docs/SWARM_FAUNA.md §27): a dispersed plant of this species roots at the best of several " +
                 "random points of its planting band - the one farthest from every living plant of the same species in " +
                 "the cell (Mitchell's best candidate) - so a forest of a few plants covers its band instead of clumping. " +
                 "The Swarm cell pens grazers to sectors of a 6-10 plant shell: drawn at random, one sector in two held no " +
                 "plant at all, and its herd starved. Off = one random point, as before. An offspring is unaffected (it " +
                 "roots beside its parent).")]
        public bool SpreadPlanting = false;

        [Tooltip("Round 11-10 (Docs/SWARM_FAUNA.md §27): the PENS a dispersed plant of this species may root in. Empty = " +
                 "anywhere in its planting band, as before. Non-empty: each new plant goes to the pen holding the FEWEST " +
                 "living plants of the species (ties at random) and roots in it (best of several points when " +
                 "SpreadPlanting is set), so every pen keeps a plant once the forest has as many plants as it has pens. " +
                 "The Swarm cell pens the Middle forest to the three grazer sectors and the mobbers' roost gap: drawn over " +
                 "the whole band, a sector or the gap still came up empty in one seed in four, and its population starved. " +
                 "An offspring is unaffected (it roots beside its parent).")]
        public List<FloraPlantingPen> PlantingPens = new();

        /// <summary>
        /// The cell-level override block, expressed as an ordinary <see cref="FloraVariantTuning"/>
        /// so it applies through the one existing path (<see cref="Flora.ApplyVariantTuning"/>) with
        /// its established "sentinel = keep what you have" semantics - no second application
        /// mechanism, and it reaches every flora family for free. Applied AFTER the rolled variant,
        /// so it wins over both the palette sibling and the prefab.
        /// </summary>
        public bool TryBuildCellOverrideTuning(out FloraVariantTuning tuning)
        {
            tuning = null;
            if (PlantRadiusCellFractionMaxOverride < 0f &&
                PlantRadiusCellFractionMinOverride < 0f &&
                MaxTotalSpawnedObjectsOverride < 0)
                return false;

            tuning = new FloraVariantTuning
            {
                Enabled = true,
                LeafSize = Vector3.zero,          // sentinel: keep
                GrowPeriod = -1f,                 // sentinel: keep
                ShieldPeriod = -1f,               // sentinel: keep
                WitherRingInterval = -1f,         // sentinel: keep
                HeartWorldScale = 0f,             // sentinel: keep (heart size is the ELEMENT's)
                MaxTotalSpawnedObjects = MaxTotalSpawnedObjectsOverride,
                MaxTotalSpawnedObjectsScale = -1f,   // sentinel: keep (the SpawnProfile writes it)
                PlantRadiusCellFraction = PlantRadiusCellFractionMaxOverride,
                PlantRadiusCellFractionMin = PlantRadiusCellFractionMinOverride,
            };
            return true;
        }

        /// <summary>
        /// The cell-level override block a plant should be spawned with, with the owning cell's
        /// <see cref="SpawnProfileSO.FloraPlantBudgetScale"/> folded in. Returns false when there
        /// is nothing to apply.
        ///
        /// The density scalar rides the SAME application path as the per-species overrides
        /// (<see cref="Flora.ApplyVariantTuning"/>, sentinel = keep) rather than getting a second
        /// mechanism of its own - so it reaches every flora family for free and cannot drift from
        /// the overrides it composes with.
        /// </summary>
        public bool TryBuildCellOverrideTuning(float plantBudgetScale, out FloraVariantTuning tuning)
        {
            bool scales = plantBudgetScale > 0f && !Mathf.Approximately(plantBudgetScale, 1f);
            bool hasOverrides = TryBuildCellOverrideTuning(out tuning);

            if (!scales) return hasOverrides;

            tuning ??= new FloraVariantTuning
            {
                Enabled = true,
                LeafSize = Vector3.zero,
                GrowPeriod = -1f,
                ShieldPeriod = -1f,
                WitherRingInterval = -1f,
                HeartWorldScale = 0f,
                MaxTotalSpawnedObjects = -1,
                PlantRadiusCellFraction = -1f,
                PlantRadiusCellFractionMin = -1f,
            };
            tuning.MaxTotalSpawnedObjectsScale = plantBudgetScale;
            return true;
        }

        /// <summary>
        /// What a single plant of this species is: which element it carries and the variant
        /// block expressing that element. Pass <paramref name="inherit"/> to keep an existing
        /// lineage's identity (a re-plant of the same flora) instead of rolling a fresh one.
        /// </summary>
        public LifeformVariantPick<FloraVariantTuning> RollVariant(
            LifeformVariantPick<FloraVariantTuning>? inherit = null)
        {
            if (inherit.HasValue) return inherit.Value;

            var element = Element;
            var tuning = Variant;

            if (SpreadElements)
            {
                var sibling = RollPaletteSibling();
                if (sibling)
                {
                    element = sibling.Element;
                    tuning = sibling.Variant;
                }
                else
                {
                    // No palette authored: still spread the element, expressed with this
                    // config's own Variant tuning.
                    element = CosmicShore.ScriptableObjects.ElementalCrystalSetSO.RandomElement();
                }
            }

            return new LifeformVariantPick<FloraVariantTuning>(element, tuning);
        }

        FloraConfigurationSO RollPaletteSibling()
        {
            if (ElementPalette is not { Count: > 0 }) return null;

            // Uniform over the authored palette - richness comes from what a biome authors into
            // it, not from a weight table nobody tunes.
            for (int attempt = 0; attempt < ElementPalette.Count; attempt++)
            {
                var candidate = ElementPalette[Random.Range(0, ElementPalette.Count)];
                if (candidate && candidate.Element != CosmicShore.Data.Element.None) return candidate;
            }
            return null;
        }
    }

    /// <summary>
    /// One planting PEN of a <see cref="FloraConfigurationSO.PlantingPens"/> list: a shell about the cell centre between two
    /// fractions of the membrane radius, optionally narrowed to a cone about an axis (a SECTOR, as a substrate species'
    /// sector pen - SubstrateCore.SetSector).
    /// </summary>
    [System.Serializable]
    public struct FloraPlantingPen
    {
        [Tooltip("Sector axis in the cell's frame (need not be normalised). Zero = the whole shell, no sector.")]
        public Vector3 Axis;

        [Tooltip("Sector half-angle in degrees about Axis. Ignored when Axis is zero.")]
        [Range(0f, 180f)] public float HalfAngle;

        [Tooltip("INNER edge of the pen, as a fraction of the cell's membrane radius (clamped outside a control-zone " +
                 "nucleus, as the planting band is).")]
        [Min(0f)] public float InnerFraction;

        [Tooltip("OUTER edge of the pen, as a fraction of the cell's membrane radius.")]
        [Min(0f)] public float OuterFraction;
    }

    /// <summary>
    /// The data that differs between per-element prefab VARIANTS of the same flora species,
    /// hoisted into config so ONE base prefab serves all of them. Sentinels keep the prefab's
    /// authored value: floats/ints -1, vectors zero. Captured from the real
    /// Charge/Mass/Space/Time GyroidFlora diff: leaf PRISM size (9x3.4x1.5 / 7x4.5x3.5 /
    /// 20x1x1 / 9x3.4x1.5), grow period (0.5 / 0.3 / 0.8 / 0.15), shield period
    /// (1 / 0 / 0 / 0), live-prism budget (1000 / 1500 / 800 / 1000), plant radius fraction.
    /// </summary>
    [System.Serializable]
    public class FloraVariantTuning
    {
        [Tooltip("Master switch - off means this block changes nothing (legacy prefab-variant path).")]
        public bool Enabled = false;

        [Tooltip("Per-leaf PRISM target scale - the per-element leaf shape (the Space gyroid " +
                 "grows 20x1x1 needles, Mass 7x4.5x3.5 slabs). Zero = keep the prefab's size.")]
        public Vector3 LeafSize = Vector3.zero;

        [Tooltip("Seconds between growth steps - the element's tempo (Time gyroid: 0.15, " +
                 "Space: 0.8). -1 = keep prefab.")]
        public float GrowPeriod = -1f;

        [Tooltip("LATTICE species only: scales this element's whole lattice - every distance " +
                 "between prisms, and so between their spindles - while keeping the plant's " +
                 "TOPOLOGY and PRISM COUNT identical to its elemental peers. Only the spacings " +
                 "change, so a longer prism gains room without the plant becoming a different " +
                 "plant. The Space element uses it to be skeletal: a long thin strut on a lattice " +
                 "widened to match. -1 = keep prefab. See Docs/ECOSYSTEM.md 34.7.")]
        public float LatticeScale = -1f;

        [Tooltip("QUASICRYSTAL only: the clear radius, in ABSOLUTE world units, the struts touching a heart hold back " +
                 "to (the prefab's heartSeatInset, 2.6). An armoured (Mass) plant's struts are drawn as octahedra 3x their " +
                 "reach, so its seat is fitted until those clear the heart's full swing - authored by " +
                 "Tools/Build/fit_quasicrystal_strut_sizes.py (Docs/ECOSYSTEM.md 65). -1 = keep prefab.")]
        public float HeartSeatInset = -1f;

        [Tooltip("QUASICRYSTAL only: a colony founded from this config wears the STAR SHIELDS (Docs/ECOSYSTEM.md 37.12) " +
                 "whether or not the global switch in Resources/QuasicrystalStarShieldConfig is on. The founder stamps it " +
                 "on the colony's lattice, so every daughter has it too. Off = follow the global switch.")]
        public bool QuasicrystalStarShields = false;

        [Tooltip("QUASICRYSTAL only: a colony founded from this config re-tiles under the PHASON DRIFT " +
                 "(Docs/ECOSYSTEM.md 37.13) whether or not the global switch in Resources/QuasicrystalPhasonDriftConfig " +
                 "is on. Stamped on the colony's lattice by the founder. Off = follow the global switch.")]
        public bool QuasicrystalPhasonDrift = false;

        [Tooltip("QUASICRYSTAL only: a colony founded from this config BREATHES BY ITS CAGES (Docs/ECOSYSTEM.md 37.17). " +
                 "Its plants hop struts across dodecahedra and back, and a strut wears the element's state while a cage " +
                 "it is on is complete (Mass: thin rhombohedra, shield; Charge: icosahedra, danger; Space: dodecahedra, " +
                 "shield; Time: triacontahedra, danger). The element's own armour laws are off for such a colony, and it " +
                 "takes no part in the star shields or the phason drift. Stamped on the colony's lattice by the founder.")]
        public bool QuasicrystalCageBreath = false;

        [Tooltip("QUASICRYSTAL only: a colony founded from this config buds its NEAREST open heart first, so it fills in " +
                 "from its founder as one solid crystal (Docs/ECOSYSTEM.md 37.17). Same hearts, same spacing; off is the " +
                 "shipped order, a draw among every open heart, which leaves the large cages of Charge and Time open " +
                 "for a long while.")]
        public bool QuasicrystalPackedBirths = false;

        [Tooltip("PHYLLOTACTIC and LIMB MAP species only (a limb map plant never goes under 1): scales the WHOLE plant uniformly - every segment, every whorl " +
                 "and every prism's cross-section - so its shape and prism count are identical and its volume is " +
                 "x PlantScale^3. It is how a cell grows more food without more plants or colliders (Docs/ECOSYSTEM.md " +
                 "64.6; Borromean's LatticeScale means the same for that family). -1 = keep prefab.")]
        public float PlantScale = -1f;

        [Tooltip("Seconds between shield refreshes on the health prisms. Mass is floored at 1 and Charge is never " +
                 "shielded whatever this says (ElementalArmour, Docs/ECOSYSTEM.md 65). -1 = keep prefab.")]
        public float ShieldPeriod = -1f;

        [Tooltip("Seconds between spindle rings on a JOUSTED death, where the structure unravels " +
                 "from the heart outward instead of detonating (Docs/ECOSYSTEM.md §26). A denser " +
                 "plant wants a shorter ring so the whole wither still reads at flight speed. " +
                 "-1 = keep prefab.")]
        public float WitherRingInterval = -1f;

        [Tooltip("Live-prism budget - the cap on how many prisms ONE plant of this species may " +
                 "hold at once (consumption frees budget, so a grazed plant regrows toward it). " +
                 "Honoured by every flora family: assembled (Mass gyroid 1500, Space 800), " +
                 "branching and phyllotactic. -1 = keep prefab.")]
        public int MaxTotalSpawnedObjects = -1;

        [Tooltip("Multiplier applied to the live-prism budget AFTER MaxTotalSpawnedObjects, so it " +
                 "scales whatever budget survived - the prefab's, the element's, or the cell's " +
                 "absolute override. Written by the cell's SpawnProfileSO.FloraPlantBudgetScale, " +
                 "never authored per species. -1 (the sentinel) = keep; 0 is treated as keep too, " +
                 "because a nested serialized class can zero-initialize and 'budget 0' must never " +
                 "be something an absent key can mean.")]
        public float MaxTotalSpawnedObjectsScale = -1f;

        [Tooltip("Growth decisions per grow tick (AssembledFlora.itemsPerGrow) - how many " +
                 "children a plant may decide in one tick. A pacing guard on the prefab; " +
                 "exposed here so a cell that WANTS a different pace can author it " +
                 "without re-pacing every other biome's plants. -1 = keep prefab.")]
        public int ItemsPerGrow = -1;

        [Tooltip("Random skips per grow tick (AssembledFlora.randomItems) - stochastic " +
                 "raggedness in the growth front. 0 = deterministic, every branch advances " +
                 "every tick. -1 = keep prefab.")]
        public int RandomItems = -1;

        [Tooltip("Seconds the youngest prism must have been alive before a LATTICE plant may " +
                 "reproduce - 'fully grown' includes the grow-in BLOOM, which takes seconds, " +
                 "while the frontier-idle test alone settles in fractions of one. This is what " +
                 "makes a colony read as fully-formed plants begetting fully-formed plants " +
                 "instead of generations cascading mid-bloom. -1 = the code default (4s).")]
        public float MaturationSeconds = -1f;

        [Tooltip("Grow-order instantiations executed per frame (AssembledFlora." +
                 "maxSpawnsPerFrame) - the frame-cost throttle on the decided-order drain. " +
                 "-1 = keep prefab.")]
        public int MaxSpawnsPerFrame = -1;

        [Tooltip("RETIRED, not read (2026-10-26). Every elemental crystal, a lifeform's heart " +
                 "included, is one size (ElementalCrystalSetSO.CrystalWorldScale) and worth one " +
                 "petal. Still written by Tools/Build/author_lifeform_heart_sizes.py; nothing in " +
                 "the game reads it.")]
        [Min(0f)] public float HeartWorldScale = 0f;

        [Tooltip("OUTER edge of the planting band, as a fraction of the cell membrane radius. " +
                 "-1 = keep prefab.")]
        public float PlantRadiusCellFraction = -1f;

        [Tooltip("INNER edge of the planting band, as a fraction of the cell membrane radius. " +
                 "0 collapses the band to a single shell at the outer fraction (legacy). " +
                 "-1 = keep prefab.")]
        public float PlantRadiusCellFractionMin = -1f;
    }
}
