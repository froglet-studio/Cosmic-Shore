using System.Collections;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Abstract base for plant-like lifeforms.
    /// Provides periodic growth cycles and planting behavior on top of LifeForm's
    /// health/spindle infrastructure.
    /// </summary>
    public abstract class Flora : LifeForm
    {
        [Header("Flora Settings")]
        [SerializeField] Vector3 leafSize = new Vector3(4f, 4f, 1f);
        [SerializeField] protected float growPeriod = 3f;
        [SerializeField] public float PlantPeriod = 15f;
        [SerializeField] float stunDuration = 1f;

        [Header("Planting")]
        [Tooltip("OUTER edge of this species' planting band, as a fraction of the cell's membrane " +
                 "radius. Flora disperse inside the band so domain clusters form in distinct " +
                 "locations - fauna schools of different domains then get directed at different " +
                 "clusters instead of comingling around the centre. 0 = use the flora's legacy " +
                 "fixed planting radius.")]
        [Range(0f, 1f)] [SerializeField] protected float plantRadiusCellFraction = 0.6f;

        [Tooltip("INNER edge of the planting band, as a fraction of the membrane radius. 0 (the " +
                 "default) collapses the band to a single SHELL at the outer fraction - the legacy " +
                 "behaviour every cell had before bands existed. Set it below the outer fraction " +
                 "and this species fills the whole shell of space between the two, which is what a " +
                 "cell needs when its plants are meant to read as a forest with depth rather than " +
                 "a soap bubble at one radius.\n\n" +
                 "The inner edge is clamped OUTSIDE the cell's nucleus WHILE THAT NUCLEUS IS A " +
                 "CONTROL ZONE: nucleus-interior mass is then the territorial claim and is " +
                 "excluded from the fauna targeting grids, so a plant rooted in there is mass the " +
                 "food web can never reach. A cell that has declared its nucleus play geometry " +
                 "rather than a claim (Cell.NucleusIsControlZone = false) has no such interior, " +
                 "and the clamp lifts - see ResolvePlantRadius.")]
        [Range(0f, 1f)] [SerializeField] protected float plantRadiusCellFractionMin = 0f;

        protected bool isGrowing = true;

        /// <summary>
        /// The prism size this species' leaves grow to, and the unit its lattice bonds at: the
        /// per-element leaf PRISM size (authored on the prefab, overridden by
        /// <c>FloraVariantTuning.LeafSize</c>, scaled by level). Exposed so a flora that shapes
        /// its prisms per ROLE - a stem segment is not a leaf - can derive those shapes from the
        /// element's identity instead of re-authoring it. See <see cref="PhyllotacticFlora"/>.
        ///
        /// <para><b>The setter is for a species whose leaf is a MEASUREMENT rather than a
        /// preference</b> - one whose <see cref="PrismSizeFixedByGrowthRule"/> is true because
        /// its geometry is an offline table in absolute units. There the size that fits is a
        /// function of the table and no config field can know it, so an authored leaf that
        /// disagrees is not a preference but a defect: <see cref="BorromeanFlora"/>'s plates are
        /// fitted offline to the largest that do not interpenetrate, which is a guarantee, and a
        /// guarantee any asset edit can break is not one. Same argument as
        /// <see cref="ResolveShieldPeriod"/>, one field over. Every other species authors its
        /// leaf and leaves this alone.</para>
        /// </summary>
        protected Vector3 LeafSize
        {
            get => leafSize;
            set => leafSize = value;
        }

        /// <summary>One leaf prism's volume - what a grazer's single bite of this plant is worth. A forager weighing
        /// plants of different species reads this (Tandava's director: TandavaController.SurveyFood).</summary>
        public float LeafVolume => Mathf.Abs(leafSize.x * leafSize.y * leafSize.z);

        public abstract void Grow();
        public abstract void Plant();

        /// <summary>
        /// A <b>pure preview of this species' growth pattern</b>: run the growth rule in local
        /// space and report where prisms WOULD land, spawning nothing at all.
        ///
        /// Flora have no art model - a species IS its growth rule - so this is the only honest way
        /// to draw one as an icon (the Lifeform bench's stations and its toy emblem). It is not a
        /// second implementation of growth for gameplay: no prism, no spindle, no GameObject, no
        /// cell, no spatial-index reservation, no config mutation, and it must never touch
        /// <c>UnityEngine.Random</c> (that would perturb a shared deterministic sequence) - the
        /// caller passes a seed and gets the same shape every time.
        ///
        /// Default is false = "this species has no preview", and the caller falls back. Overrides
        /// mirror their own <see cref="Grow"/> and are expected to drift only in ways a thumbnail
        /// cannot show.
        /// </summary>
        /// <param name="budget">Maximum prisms to report.</param>
        /// <param name="seed">Deterministic seed for any branching choices.</param>
        /// <param name="into">Receives local-space prism poses.</param>
        public virtual bool TryPreviewGrowth(int budget, int seed, List<SpawnPoint> into) => false;

        // Optional pinned planting spot. Plant() implementations normally disperse the flora
        // across the cell; a caller that needs it to root at a KNOWN spot (the Spawn Matrix
        // toy's spawn-here stations) sets this before Initialize and Plant() honors it.
        Vector3? _plantPositionOverride;

        /// <summary>
        /// The surface normal at the pinned spot, when one was supplied - an authored garden bed
        /// has an UP and a plant rooted in it should grow away from the bed, not toward the cell
        /// crystal. Vector3.zero when the caller pinned a position only.
        /// </summary>
        Vector3 _plantUpOverride;

        /// <summary>Pin where this flora plants itself. Call before Initialize.</summary>
        public void SetPlantPositionOverride(Vector3 position) => _plantPositionOverride = position;

        /// <summary>
        /// Pin where this flora plants itself AND which way is up there (an authored planting
        /// site - <see cref="FloraPlantingSite"/>). Call before Initialize.
        /// </summary>
        public void SetPlantPositionOverride(Vector3 position, Vector3 up)
        {
            _plantPositionOverride = position;
            _plantUpOverride = up;
        }

        /// <summary>True (with the spot) when a caller pinned the planting position.</summary>
        protected bool TryGetPlantPositionOverride(out Vector3 position)
        {
            position = _plantPositionOverride ?? default;
            return _plantPositionOverride.HasValue;
        }

        /// <summary>True (with the normal) when the planting spot came with an UP (an authored planting site). Read
        /// by <see cref="FloraNetworkSync"/>, which carries it: a plant rooted in a garden bed grows away from the
        /// bed on every peer, not toward the cell centre on the peers that were not told which way the bed faced.</summary>
        public bool TryGetPlantUpOverride(out Vector3 up)
        {
            up = _plantUpOverride;
            return _plantUpOverride.sqrMagnitude > 0.0001f;
        }

        // The ATTITUDE another peer's copy of this plant stands in (Docs/ECOSYSTEM_NETWORK_SYNC.md §4). A pinned
        // position does not pin the attitude: several families turn themselves on Plant() (the Borromean's one shape
        // many faces, the hive, the nested gyroid's frame, the snap trap's axis), and without this each peer turned
        // the same plant its own way. Only FloraNetworkSync sets it, and only on a client reconstructing a slot.
        Quaternion? _plantRotationOverride;

        /// <summary>True (with the attitude) when this plant is a replicated copy whose attitude was decided on the
        /// server. A family that turns itself on <see cref="Plant"/> stands in this attitude instead.</summary>
        protected bool TryGetPlantRotationOverride(out Quaternion rotation)
        {
            rotation = _plantRotationOverride ?? Quaternion.identity;
            return _plantRotationOverride.HasValue;
        }

        /// <summary>
        /// True when this plant was born of a parent (reproduction, a bud) rather than seeded by the cell. A birth
        /// and a seeding differ in where the plant's first mass comes from (a threat grove's daughter is paid from
        /// the colony's reserve; a seeded one brings her own), which is a planting fact, so it replicates.
        /// </summary>
        public bool IsOffspring { get; private set; }

        /// <summary>
        /// Pins the planting facts a CLIENT reads off a replicated slot that the ordinary spawn arguments cannot
        /// carry: the attitude and whether the plant was born of a parent. Called by <see cref="FloraNetworkSync"/>
        /// before Initialize (the spawn path's preInitialize window); nothing else calls it.
        /// </summary>
        public void ApplyReplicatedPlanting(Quaternion rotation, bool offspring)
        {
            _plantRotationOverride = rotation;
            if (!offspring) return;
            IsOffspring = true;
            OnReplicatedOffspring();
        }

        /// <summary>A replicated copy of a plant that was BORN (not seeded) on the server. A family whose daughter is
        /// set up by her parent (<see cref="ConfigureOffspring"/>) applies here the part of that set-up that is a
        /// planting fact, because on a client there is no parent to do it.</summary>
        protected virtual void OnReplicatedOffspring() { }

        /// <summary>
        /// The pinned growth axis: the site's normal when one was supplied, else the direction
        /// away from the cell centre (a plant on an unstructured cell still grows outward, which
        /// is what the legacy shell dispersal implies). Only meaningful after Plant().
        /// </summary>
        protected Vector3 GrowthUp
        {
            get
            {
                if (_plantUpOverride.sqrMagnitude > 0.0001f) return _plantUpOverride.normalized;
                if (cell)
                {
                    var radial = transform.position - cell.transform.position;
                    if (radial.sqrMagnitude > 0.0001f) return radial.normalized;
                }
                return Vector3.up;
            }
        }

        /// <summary>
        /// This species' planting band as fractions of the membrane radius, (inner, outer).
        ///
        /// <para>Read-only, and readable WITHOUT a cell - which is the point: an arcade card has to
        /// say where a species plants before anything has been planted and before any Cell exists
        /// to ask. <see cref="ResolvePlantRadius"/> stays the only thing that decides where an
        /// actual plant goes.</para>
        /// </summary>
        public Vector2 PlantingBandFractions =>
            new(Mathf.Min(plantRadiusCellFractionMin, plantRadiusCellFraction), plantRadiusCellFraction);

        /// <summary>
        /// Planting radius for <see cref="Plant"/>: a fraction of the owning cell's membrane
        /// radius when configured (disperses flora across the whole cell), falling back to the
        /// flora's legacy fixed radius when the outer fraction is 0 or the cell/membrane is
        /// unavailable.
        ///
        /// <para>With <see cref="plantRadiusCellFractionMin"/> set, this draws a radius from the
        /// BAND between the two fractions instead of returning the single outer shell. The draw is
        /// uniform by VOLUME (<c>r = cbrt(lerp(min³, max³, u))</c>), not by radius: a shell's
        /// available space grows as r², so a uniform-in-radius draw crowds plants onto the inner
        /// edge and leaves the outer band — most of the cell — looking empty. Volume-uniform gives
        /// an even spatial density through the whole band, which naturally puts most plants in the
        /// outer reaches (that is where the space is) while still landing some in close.</para>
        ///
        /// <para>The inner edge is clamped outside the nucleus — see the field tooltip.</para>
        /// </summary>
        protected float ResolvePlantRadius(float legacyRadius)
        {
            if (plantRadiusCellFraction <= 0f || !cell || cell.MembraneRadius <= 0f)
                return legacyRadius;

            float membrane = cell.MembraneRadius;
            float outer = membrane * plantRadiusCellFraction;

            // Not inside a nucleus that is a CONTROL ZONE: that mass is the territorial claim and
            // is kept out of the fauna targeting grids, so a plant rooted in there is mass the food
            // web can never reach. ExpectedNucleusWorldRadius (not NucleusWorldRadius) so the clamp
            // is correct even if a caller plants before the cell has instantiated its nucleus.
            //
            // The clamp reads NucleusIsControlZone rather than the nucleus's mere existence,
            // because both reasons for it ARE the control zone, and a cell that sets that flag
            // false has declared it has none (Cell.NucleusIsControlZone: "this nucleus is a wall,
            // not a claim" - herbivores eat opposing mass anywhere, DominantDomain reads the whole
            // cell). Testing the geometry instead is the §25.1 trap from the other side: Astro
            // League's food web silently did nothing because a mode borrowed the nucleus as play
            // geometry and inherited its SEMANTICS; here a mode that borrowed it as its court could
            // not seed a plant inside its own arena. The one reason that does survive - a standard
            // crystal respawns in the nucleus volume - is real and accepted: it is a matter of
            // clutter in a volume a court-mode has already filled with play, not of mass the
            // ecology cannot reach.
            float nucleusFloor = cell.NucleusIsControlZone ? cell.ExpectedNucleusWorldRadius : 0f;
            outer = LiftBandOutOfNucleus(outer, nucleusFloor, membrane);
            float inner = Mathf.Max(membrane * plantRadiusCellFractionMin, nucleusFloor);
            if (inner >= outer) return outer;

            float t = Random.value;
            float innerCubed = inner * inner * inner;
            float outerCubed = outer * outer * outer;
            return Mathf.Pow(Mathf.Lerp(innerCubed, outerCubed, t), 1f / 3f);
        }

        /// <summary>How far past a control-zone nucleus a band that fits wholly inside it is lifted.</summary>
        const float NucleusClearance = 1.1f;

        /// <summary>
        /// The band's outer edge, lifted just clear of a control-zone nucleus when the authored
        /// band lies wholly inside it.
        ///
        /// <para>The lattice prefabs (Gyroid, SchwarzP, Quasicrystal) author an outer fraction of
        /// 0.2 - 240u in a 1200u cell, inside the 392u nucleus. Clamping only the INNER edge left
        /// <c>inner &gt;= outer</c>, and the old answer to that was "root at the outer edge", which
        /// put every such plant inside the nucleus cage: the exact unreachable mass the clamp
        /// exists to prevent. Lifting the outer edge instead keeps the band's intent (as close in
        /// as the cell allows) and both <see cref="ResolvePlantRadius"/> and
        /// <see cref="ClampToPlantingBand"/> read it, so an offspring is not dragged back in.</para>
        /// </summary>
        static float LiftBandOutOfNucleus(float outer, float nucleusFloor, float membrane) =>
            nucleusFloor <= 0f || outer > nucleusFloor
                ? outer
                : Mathf.Min(nucleusFloor * NucleusClearance, membrane * 0.95f);

        /// <summary>Candidates a SPREAD planting draws (<see cref="FloraConfigurationSO.SpreadPlanting"/>).</summary>
        const int SpreadCandidates = 8;

        /// <summary>
        /// Where a dispersed plant roots: <see cref="ResolvePlantCenter"/> plus a radius from
        /// <see cref="ResolvePlantRadius"/> in a random direction - or, when the config lists
        /// <see cref="FloraConfigurationSO.PlantingPens"/>, a point inside the pen that holds the fewest living plants of
        /// this species - and, for a species whose config spreads its planting, the best of <see cref="SpreadCandidates"/>
        /// such points: the one farthest from every living plant of the same species in direction (Mitchell's best
        /// candidate, a blue-noise draw over the band's directions).
        /// </summary>
        protected Vector3 ResolveDispersalPoint(float legacyRadius)
        {
            var centre = ResolvePlantCenter();
            int pen = EmptiestPen(centre);
            var best = pen >= 0 ? PenPoint(centre, pen) : centre + ResolvePlantRadius(legacyRadius) * Random.onUnitSphere;
            if (!sourceConfig || !sourceConfig.SpreadPlanting) return best;
            float bestGap = NearestKinSqr(best);
            for (int k = 1; k < SpreadCandidates; k++)
            {
                var p = pen >= 0 ? PenPoint(centre, pen) : centre + ResolvePlantRadius(legacyRadius) * Random.onUnitSphere;
                float gap = NearestKinSqr(p);
                if (gap > bestGap) { bestGap = gap; best = p; }
            }
            return best;
        }

        /// <summary>The config's planting pen holding the fewest living plants of this species (ties broken at random), or
        /// -1 when the config lists none or there is no cell to measure the pens against.</summary>
        int EmptiestPen(Vector3 centre)
        {
            var pens = sourceConfig ? sourceConfig.PlantingPens : null;
            if (pens is not { Count: > 0 } || !cell || cell.MembraneRadius <= 0f) return -1;
            int start = Random.Range(0, pens.Count), best = -1, bestCount = int.MaxValue;
            var live = FloraHeartRegistry.Live;
            for (int k = 0; k < pens.Count; k++)
            {
                int j = (start + k) % pens.Count, count = 0;
                for (int i = 0; i < live.Count; i++)
                {
                    var f = live[i];
                    if (!f || f == this || f.IsDying || f.sourceConfig != sourceConfig || !f.HeartTransform) continue;
                    if (InPen(pens[j], f.HeartTransform.position - centre)) count++;
                }
                if (count < bestCount) { bestCount = count; best = j; }
            }
            return best;
        }

        bool InPen(FloraPlantingPen pen, Vector3 offset)
        {
            float m = cell.MembraneRadius, r = offset.magnitude;
            if (r < pen.InnerFraction * m || r > pen.OuterFraction * m) return false;
            if (pen.Axis.sqrMagnitude <= 0f || r <= 0f) return true;
            return Vector3.Dot(offset / r, pen.Axis.normalized) >= Mathf.Cos(pen.HalfAngle * Mathf.Deg2Rad);
        }

        /// <summary>A random point of pen <paramref name="index"/>: uniform by volume between its two radii (as
        /// <see cref="ResolvePlantRadius"/> draws, inner edge clamped outside a control-zone nucleus) and uniform over its
        /// cone of directions.</summary>
        Vector3 PenPoint(Vector3 centre, int index)
        {
            var pen = sourceConfig.PlantingPens[index];
            float m = cell.MembraneRadius;
            float outer = pen.OuterFraction * m;
            float inner = Mathf.Min(outer, Mathf.Max(pen.InnerFraction * m,
                cell.NucleusIsControlZone ? cell.ExpectedNucleusWorldRadius : 0f));
            float r = Mathf.Pow(Mathf.Lerp(inner * inner * inner, outer * outer * outer, Random.value), 1f / 3f);
            Vector3 dir;
            if (pen.Axis.sqrMagnitude <= 0f) dir = Random.onUnitSphere;
            else
            {
                var axis = pen.Axis.normalized;
                float cosT = Mathf.Lerp(1f, Mathf.Cos(pen.HalfAngle * Mathf.Deg2Rad), Random.value);
                float sinT = Mathf.Sqrt(Mathf.Max(0f, 1f - cosT * cosT));
                float phi = Random.value * 2f * Mathf.PI;
                var u = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
                var v = Vector3.Cross(axis, u);
                dir = cosT * axis + sinT * (Mathf.Cos(phi) * u + Mathf.Sin(phi) * v);
            }
            return centre + r * dir;
        }

        /// <summary>How far <paramref name="p"/> is, in DIRECTION from the planting centre, from the nearest living heart of
        /// this plant's species (squared chord between unit directions): a band's pens and a pilot's view are angular, so
        /// two plants on one radial a shell apart are as clumped as two side by side.</summary>
        float NearestKinSqr(Vector3 p)
        {
            var centre = ResolvePlantCenter();
            var u = (p - centre).normalized;
            float best = float.MaxValue;
            var live = FloraHeartRegistry.Live;
            for (int i = 0; i < live.Count; i++)
            {
                var f = live[i];
                if (!f || f == this || f.IsDying || f.sourceConfig != sourceConfig || !f.HeartTransform) continue;
                float d = ((f.HeartTransform.position - centre).normalized - u).sqrMagnitude;
                if (d < best) best = d;
            }
            return best;
        }

        /// <summary>
        /// The point <see cref="ResolvePlantRadius"/>'s shell is measured FROM: the owning
        /// cell's centre, which is what "a fraction of the cell's membrane radius" has always
        /// meant. Every <see cref="Plant"/> implementation used to measure from
        /// <c>cellData.CrystalTransform.position</c> instead - harmless while a mode's crystals
        /// sit in the cell core, and wrong the moment a mode lets its crystal roam: the whole
        /// planting shell then rides the crystal and a plant lands at
        /// <c>crystalRadius + fraction x membraneRadius</c>, i.e. OUTSIDE the membrane, where
        /// <c>Cell.ContainsPosition</c> rejects its prisms and neither the volume ladder nor
        /// the fauna density grids can see them. Rampage's contested crystal is the mode that
        /// exposed it.
        ///
        /// Falls back to the crystal (legacy) and then to this flora's own position, so a cell
        /// that never resolved is still a planting anchor rather than a
        /// <see cref="System.NullReferenceException"/> (<c>CrystalTransform</c> returns null
        /// when a cell holds no crystal at all).
        /// </summary>
        protected Vector3 ResolvePlantCenter()
        {
            if (cell) return cell.transform.position;

            var crystalTransform = cellData ? cellData.CrystalTransform : null;
            return crystalTransform ? crystalTransform.position : transform.position;
        }

        /// <summary>
        /// Flora layer of the variant expression: the per-element leaf PRISM shape, growth
        /// tempo, and planting radius (the fields that differ between the four GyroidFlora
        /// prefabs). Runs before Initialize, so every leaf grows to the variant's size.
        /// </summary>
        public override void ApplyVariantTuning(FloraVariantTuning tuning)
        {
            base.ApplyVariantTuning(tuning);
            if (tuning == null) return;

            if (tuning.LeafSize != Vector3.zero) leafSize = tuning.LeafSize;
            if (tuning.GrowPeriod >= 0f) growPeriod = tuning.GrowPeriod;
            if (tuning.PlantRadiusCellFraction >= 0f)
                plantRadiusCellFraction = Mathf.Clamp01(tuning.PlantRadiusCellFraction);
            if (tuning.PlantRadiusCellFractionMin >= 0f)
                plantRadiusCellFractionMin = Mathf.Clamp01(tuning.PlantRadiusCellFractionMin);
        }

        /// <summary>
        /// THE ARMOUR LAW (<see cref="ElementalArmour"/>, Docs/ECOSYSTEM.md §65): a MASS plant armours its leaves, a
        /// CHARGE plant never does. A shielded prism sheds its shield instead of being eaten (<c>Prism.Consume</c>), so a
        /// herbivore must strip a Mass plant before it can graze it, and the plant re-armours one leaf every
        /// <see cref="ElementalArmour.ShieldPeriod"/> seconds. Charge's identity is that every prism is DANGEROUS
        /// (<see cref="AddHealthBlock"/>), and a shield clears danger, so a Charge plant runs no shield at all.
        ///
        /// <para>Until 2026-10-28 this was Charge's law (§35). It moved to Mass with the "chunky" Mass plate (Garrett:
        /// "we are going to lose the chunky prisms now that we have these scaled up versions of mass. lets also shift
        /// the shielding affect from charge to mass"): Mass now has SIZE, and its plants are fitted for their octahedra.</para>
        ///
        /// <para>It is a rule here rather than a number on every asset because the cadence is authored per CONFIG while
        /// the element is ROLLED per plant (<c>FloraConfigurationSO.SpreadElements</c>) - a config with no element palette
        /// rolls an element and applies its OWN variant block to it, so no asset value reaches every Mass plant. The
        /// canonical per-element assets still author the number. An authored cadence still wins on Mass (faster or slower,
        /// never off). Fauna run the same law through their own body prisms (<c>Fauna</c>).</para>
        /// </summary>
        protected override float ResolveShieldPeriod(float authored) =>
            ElementalArmour.ResolveShieldPeriod(Element, authored);

        /// <summary>
        /// THE TIME LAW: a Time plant breeds faster, every other element a little slower
        /// (<see cref="FloraReproductionRules.ReproductionRateFor"/>). Reproduction is the one
        /// clock a plant owns, and the clock is Time's identity - the same kind of elemental
        /// expression as <see cref="ResolveShieldPeriod"/>, which is why it lives here rather
        /// than in the assets.
        ///
        /// <para>It CANNOT be authored per config: the quota is authored per CONFIG (by
        /// <c>Tools/Build/author_flora_populations.py</c>) while the element is ROLLED per
        /// plant (<c>FloraConfigurationSO.SpreadElements</c>) - and every species that actually
        /// spends this quota rolls its element, so there is no asset field that could express
        /// it. The authored number stays the SPECIES baseline and the element scales it at
        /// spawn, so the authoring script needs no per-element fork and cannot drift from
        /// this rule.</para>
        ///
        /// <para>An authored 0 stays 0: that is the species saying it does not reproduce at
        /// all, and no element may scale a species into breeding.</para>
        /// </summary>
        protected int ResolveGrowthPerOffspring(int authored)
            => FloraReproductionRules.ScaleGrowthQuota(
                authored, FloraReproductionRules.ReproductionRateFor(Element));

        /// <summary>
        /// THE MASS AND SPACE LAWS: the element redistributes this species' authored leaf -
        /// MASS into the most cumulative prism volume in the most CUBIC leaf, SPACE into the
        /// highest ASPECT RATIO, trading that volume for the bounding volume of the assembly.
        /// Charge and Time take the species' own form, because their identities are armour
        /// (<see cref="ResolveShieldPeriod"/>) and tempo (<see cref="ResolveGrowPeriod"/>).
        /// Full statement and the measurements behind the constants:
        /// <see cref="FloraElementalForm"/>, Docs/ECOSYSTEM.md §45.
        ///
        /// <para>It runs HERE - at <c>LifeForm.Initialize</c>'s element hook - for the reason
        /// every elemental law does: the leaf is authored per CONFIG while the element is
        /// ROLLED per plant, so no asset field could express it, and this is the one point
        /// where the prefab, the variant block, the cell's overrides and the crystal carrying
        /// the element have all landed. It runs BEFORE <c>BindEmbeddedParts</c>, so the seed
        /// prism wears the element's leaf like everything grown after it.</para>
        ///
        /// <para><b>A species whose prism size is dictated by its growth rule is exempt</b>
        /// (<see cref="PrismSizeFixedByGrowthRule"/>) and states the law in its own fitted
        /// data instead - a lattice bonds at offsets measured in absolute units, so a
        /// transformed leaf lays prisms the bond table no longer describes. Those species are
        /// checked against the law offline by
        /// <c>Tools/Build/measure_flora_elemental_form.py</c>, never transformed here.</para>
        /// </summary>
        protected override void OnElementResolved()
        {
            base.OnElementResolved();

            // THE CLOCK IS NOT EXEMPT. PrismSizeFixedByGrowthRule is a statement about
            // GEOMETRY - a lattice bonds at offsets in absolute units - and it says nothing
            // about tempo, so a Time lattice still grows fastest. Gating the whole method on
            // it would have made the exemption mean more than it says.
            growPeriod = ResolveGrowPeriod(growPeriod);

            if (PrismSizeFixedByGrowthRule) return;
            leafSize = FloraElementalForm.ShapeLeaf(leafSize, Element);
        }

        /// <summary>
        /// THE TIME LAW, applied to the clock a plant runs its own body on: seconds between
        /// growth steps. Time lays prisms faster, the other three a little slower, on the SAME
        /// constant that scales the growth quota and the lattice colony cycle
        /// (<see cref="FloraElementalForm.ScaleGrowPeriod"/>) - "Time grows and regenerates the
        /// fastest" is one number, not three that can drift apart.
        ///
        /// <para>It scales whatever the species authored rather than replacing it, so the
        /// eight Hesperides phyllotactics keep their own per-element tempo ladder and the
        /// element scales it - exactly how <see cref="ResolveGrowthPerOffspring"/> treats the
        /// number the authoring script wrote.</para>
        /// </summary>
        protected float ResolveGrowPeriod(float authored)
            => FloraElementalForm.ScaleGrowPeriod(authored, Element);

        /// <summary>
        /// How far this plant REACHES relative to its species' authored extent - the assembly
        /// half of the Mass/Space law (<see cref="FloraElementalForm.ReachScale"/>): a Space
        /// plant spends its material as a wider skeleton, a Mass plant draws in to a compact
        /// block. A family honours it on whatever field carries its extent; a family whose
        /// leaf IS its strut needs nothing, because the anisotropy already lengthened it.
        /// Returns 1 for a species exempt from the leaf law, so the exemption is total.
        /// </summary>
        protected float ElementalReachScale
            => PrismSizeFixedByGrowthRule ? 1f : FloraElementalForm.ReachScale(Element);

        /// <summary>
        /// True when this species' prism SIZE is dictated by its growth rule rather than being
        /// free, so <b>no per-individual scale curve may ever touch it</b>. A LATTICE species is
        /// the case (<see cref="AssembledFlora"/>): its neighbour offsets are a measured bond
        /// table in absolute local units (<see cref="OctagonNeighbor"/>,
        /// <c>SeparationDistance</c>), and <c>GyroidAssembler.Start</c> captures the prism's
        /// target scale once — so growing the leaf mid-life lays prisms the table no longer
        /// describes. It cannot be fixed by making the offsets scale-aware either: a plant's
        /// EARLIER prisms were laid at the old size, and two prism sizes cannot tile one lattice.
        ///
        /// <para><b>Its reader is <see cref="ApplyCellPrismScale"/>.</b> For a while it had none:
        /// the original reader was the per-individual LEVEL curve, retired in
        /// Docs/ECOSYSTEM.md §40, and this was kept with no caller precisely because <b>the RULE
        /// outlived the mechanism</b>. The per-CELL prism scale is the next thing that wanted to
        /// resize a leaf, and it was gated on this on arrival rather than rediscovering the
        /// hazard — which is what keeping a reader-less guard is for. Deleting it deletes the
        /// guard, not the hazard: <b>before adding anything that resizes a leaf, ask which
        /// species' geometry is authored in absolute units.</b></para>
        /// </summary>
        protected virtual bool PrismSizeFixedByGrowthRule => false;

        public override void AddHealthBlock(HealthPrism healthPrism)
        {
            base.AddHealthBlock(healthPrism);
            // leafSize is AUTHORED, not grown, so it must survive PrismScaleAnimator's per-axis
            // [minScale, maxScale] clamp - default [0.5, 10], which no flora prefab overrides.
            // Without this a config asking for 60 x 1 x 1 silently becomes 10 x 1 x 1.
            healthPrism.AdmitTargetScale(leafSize);
            healthPrism.TargetScale = leafSize;
            ArmLeaf(healthPrism);
        }

        /// <summary>Does this plant's ELEMENT arm its leaves (Charge: every prism danger)? False only for a species
        /// whose prism states are decided by something else entirely and would be overwritten by it: the breathing
        /// crystal's are its cages' (Docs/ECOSYSTEM.md 37.15).</summary>
        protected virtual bool ElementArmsLeaves => true;

        /// <summary>
        /// THE CHARGE LAW (<see cref="ElementalArmour.ArmsEveryPrism"/>, Docs/ECOSYSTEM.md §65): every prism a CHARGE
        /// plant lays is a danger prism - not only the few its species authors (a gyroid's octagon ring). Every family
        /// lays its prisms through <see cref="AddHealthBlock"/>, so this is the one place it is said. The flag is stated
        /// before the call so a prism that has not been initialised yet comes up dangerous on its own
        /// (<c>Prism.Initialize</c> re-applies a requested danger), and one that has is turned now.
        /// </summary>
        protected void ArmLeaf(HealthPrism healthPrism)
        {
            if (!ElementArmsLeaves) return;
            if (!healthPrism || !ElementalArmour.ArmsEveryPrism(Element)) return;
            if (healthPrism.prismProperties is null || healthPrism.prismProperties.IsDangerous) return;
            healthPrism.prismProperties.IsDangerous = true;
            healthPrism.MakeDangerous();
        }

        /// <summary>
        /// THE HEART'S CLEARANCE (Docs/ECOSYSTEM.md §65): true when a prism of this plant's element, at
        /// <paramref name="position"/> / <paramref name="rotation"/> with full size <paramref name="size"/> (all in the
        /// same space as <paramref name="heart"/>), would come nearer its heart than <see cref="ElementalArmour.HeartClearance"/>
        /// - the Mass crystal's full swing to an armoured plant's octahedra, the crystal's seat to anyone else's box.
        /// Measured to the box of <see cref="ElementalArmour.PrismReach"/> half-extents, which CONTAINS the shield, so a
        /// prism this passes is clear. A growth-rule family asks it where it decides a prism (a heart seat is a
        /// property of where the body starts, not of a prism the body happens to lay - but a frontier that curls back
        /// can still reach it).
        /// </summary>
        protected bool IntrudesOnHeart(Vector3 heart, Vector3 position, Quaternion rotation, Vector3 size)
        {
            Vector3 local = Quaternion.Inverse(rotation) * (heart - position);
            float reach = ElementalArmour.PrismReach(Element);
            var outside = new Vector3(
                Mathf.Max(0f, Mathf.Abs(local.x) - Mathf.Abs(size.x) * reach),
                Mathf.Max(0f, Mathf.Abs(local.y) - Mathf.Abs(size.y) * reach),
                Mathf.Max(0f, Mathf.Abs(local.z) - Mathf.Abs(size.z) * reach));
            return outside.sqrMagnitude < ElementalArmour.HeartClearance(Element) * ElementalArmour.HeartClearance(Element);
        }

        /// <summary>
        /// How far along its own long axis a BASE prism of full size <paramref name="size"/> (long axis local +z) must be
        /// centred from the heart so the heart's clearance holds: the clearance plus the prism's reach along that axis.
        /// Everything of the prism - box or shield - then lies beyond the plane at the clearance, whatever its offset
        /// across the axis, which is what lets a clump of several roots share one seat.
        /// </summary>
        protected float HeartSeatDistance(Vector3 size) =>
            ElementalArmour.HeartClearance(Element) + Mathf.Abs(size.z) * ElementalArmour.PrismReach(Element);

        /// <summary>
        /// Stretches a FRESHLY instantiated limb's branch geometry along its local +z to span <paramref name="bond"/>
        /// (the `/flora` limb contract, rule 3): the spindle's CHILDREN are scaled and never its root, so anything the
        /// limb later carries keeps its own size. Measured off the instance's mesh bounds, so no reach is authored. A
        /// limb whose branch does not run along +z is left unstretched - visible, never inverted.
        /// </summary>
        protected static void StretchFreshLimb(Spindle limb, float bond)
        {
            if (!limb || bond <= 0f) return;
            Transform root = limb.transform;
            float reach = 0f;
            foreach (var filter in limb.GetComponentsInChildren<MeshFilter>(true))
            {
                if (!filter || !filter.sharedMesh || filter.transform == root) continue;
                Bounds b = filter.sharedMesh.bounds;
                Matrix4x4 m = root.worldToLocalMatrix * filter.transform.localToWorldMatrix;
                for (int c = 0; c < 8; c++)
                {
                    Vector3 corner = m.MultiplyPoint3x4(new Vector3(
                        (c & 1) == 0 ? b.min.x : b.max.x,
                        (c & 2) == 0 ? b.min.y : b.max.y,
                        (c & 4) == 0 ? b.min.z : b.max.z));
                    if (corner.z > reach) reach = corner.z;
                }
            }
            if (reach <= 0f) return;
            float f = bond / reach;
            for (int i = 0; i < root.childCount; i++)
            {
                Transform child = root.GetChild(i);
                if (child.GetComponent<Prism>() || child.GetComponent<Spindle>()) continue;
                Vector3 s = child.localScale;
                s.z *= f;
                child.localScale = s;
            }
        }

        public override void Initialize(Cell cell)
        {
            ApplyCellPrismScale(cell);
            base.Initialize(cell);
            Plant();
            // A living plant's heart is a point of interest anything may build on
            // (FloraHeartRegistry). Registered AFTER Plant() so the entry's first read already
            // reports the planted position rather than the spawn origin, and after
            // base.Initialize() so the crystal has been seated.
            FloraHeartRegistry.Register(this);
            StartCoroutine(GrowCoroutine());
        }

        bool cellPrismScaleApplied;

        /// <summary>
        /// THE BIOME'S TAKE ON LEAF SIZE: <c>Cell.ResolveFloraPrismScale</c>, applied once, here.
        /// A cell that wants chunkier flora - bigger targets to shoot, bigger surfaces to skim -
        /// says so on its SpawnProfile rather than by forking every species asset it references
        /// (Rampage's five are shared across its four intensities; the two fauna it uses are
        /// shared with Menu_Main).
        ///
        /// <para><b>It runs BEFORE <c>base.Initialize</c>, and that ordering is load-bearing.</b>
        /// <c>LifeForm.Initialize</c> binds the prefab's own authored prisms through
        /// <c>BindEmbeddedParts</c> -> <c>AddHealthBlock</c>, which stamps <c>leafSize</c> onto
        /// each one. Apply the scale after it and a plant's SEED prism keeps the authored size
        /// while everything it grows afterwards is scaled - a discrepancy visible only on the one
        /// prism nobody looks at. It runs AFTER <c>ApplyVariantTuning</c> for free, because the
        /// spawner applies that before Initialize, so it composes on top of the element's own leaf
        /// identity instead of replacing it.</para>
        ///
        /// <para><b>Not a lifeform LEVEL.</b> The scale is a property of the CELL, so every plant
        /// of a species in it is the same size; nothing here is per-individual acquired growth and
        /// nothing reads a plant's history (Docs/ECOSYSTEM.md 40). It is applied exactly once - the
        /// guard flag matters because <c>Initialize</c> is not itself idempotent past
        /// <c>LifeForm</c>'s own early-out.</para>
        ///
        /// <para><b>A LATTICE species is exempt</b>, which is what
        /// <see cref="PrismSizeFixedByGrowthRule"/> was kept for. Its bond offsets are a measured
        /// table in absolute local units, so a scaled leaf lays prisms the table no longer
        /// describes - and scaling the lattice too drags a whole family of absolute-distance
        /// coherence tolerances with it (Docs/ECOSYSTEM.md 34.8). Rampage has no lattice species;
        /// the guard is for the cell that tries this next.</para>
        /// </summary>
        void ApplyCellPrismScale(Cell cell)
        {
            if (cellPrismScaleApplied || !cell || PrismSizeFixedByGrowthRule) return;
            cellPrismScaleApplied = true;

            Vector3 scaled = cell.ResolveFloraPrismScale(1f) * leafSize;
            if (scaled != leafSize) leafSize = scaled;
        }

        // -------------------------------------------------------------------
        //  Lineage + reproduction - the population driver (Docs/ECOSYSTEM.md §32).
        //  The plant-side mirror of Fauna.AssignLineage / TryReproduce: the periodic
        //  spawner is demoted to a SEEDER (it only tops a species back up to its floor)
        //  and the standing forest is grown by the plants themselves and grazed back
        //  down by the food web. A plant with no lineage (a toy clone, a microscene
        //  release) never reproduces - same rule a manager-spawned fauna follows.
        // -------------------------------------------------------------------

        Cell hostCell;
        FloraConfigurationSO sourceConfig;

        // This individual's rolled variant (element + the block expressing it + level).
        // Passed to offspring so a lineage breeds true instead of re-rolling per birth.
        LifeformVariantPick<FloraVariantTuning>? _variantPick;

        /// <summary>This plant's own rolled variant, for a subclass that records it with something
        /// it offers the population (the gyroid colony's frontier sites).</summary>
        protected LifeformVariantPick<FloraVariantTuning>? VariantPick => _variantPick;

        /// <summary>
        /// The variant the NEXT offspring is born with. This plant's own, so a lineage breeds
        /// true - except where the birth site already belongs to a lattice of another variant
        /// (<c>AssembledFlora</c>'s stand-in donor), which overrides this for that one birth.
        /// </summary>
        protected virtual LifeformVariantPick<FloraVariantTuning>? OffspringVariantPick => _variantPick;
        bool lineageRegistered;
        int _growthSinceBirth;
        float _lastBirthTime = float.NegativeInfinity;

        /// <summary>The species config this plant was spawned from (null for toy/microscene plants).</summary>
        public FloraConfigurationSO SourceConfig => sourceConfig;

        /// <summary>
        /// This plant's live-prism budget - what <see cref="FloraVariantTuning.MaxTotalSpawnedObjects"/>
        /// resolved to on this individual. Each flora family owns its own field (they ship very
        /// different budgets), so the base only needs to be able to READ it, for the maturity
        /// gate. 0 = "this family has no budget", which skips the gate.
        /// </summary>
        protected virtual int PrismBudget => 0;

        /// <summary>This plant's variant tuning block, or null if it rolled none. Read by
        /// <see cref="FloraNetworkSync"/> to record WHICH palette sibling supplied it - the half
        /// of the identity that the element alone does not name.</summary>
        public FloraVariantTuning VariantTuningForReplication => _variantPick?.Tuning;

        /// <summary>
        /// Wither this plant because the SERVER's copy of it died. Routes through the ordinary
        /// death path, so this peer drops its own crystal and evaporates its own spindles -
        /// continuity of existence and mass conservation hold per peer, exactly as they do for a
        /// local death. Attribution is deliberately empty: the kill was scored on the server,
        /// and a mirrored death must not score again.
        /// </summary>
        public void KillReplicated() => DieOnce();

        /// <summary>
        /// Publishes this plant's death to the replicated slot list before running it, so every
        /// peer withers the same plant. No-op for an unreplicated species, on a client (whose
        /// death is itself the mirror), and offline.
        /// </summary>
        protected override void Die(string killerName = "")
        {
            if (hostCell) FloraNetworkSync.ServerOnDied(hostCell, this);
            // Death RELEASES the heart (base.Die -> ActivateCrystal), so it stops being a heart
            // and becomes an ordinary collectable. Leave the registry before that happens rather
            // than waiting for OnDestroy: the husk stands through the wither, and an anchor on a
            // crystal anyone can now collect would be a lie about a fixture.
            FloraHeartRegistry.Unregister(this);
            base.Die(killerName);
        }

        /// <summary>
        /// Binds this plant to its species lineage: the cell whose population it belongs to and
        /// the config that defines the species. Registers it in the cell's per-species live
        /// count (unregistered in OnDestroy). Called by <c>CellLifeSpawnerBase.SpawnFlora</c> -
        /// the one canonical spawn path every producer already routes through - and by a parent
        /// for its offspring, since heredity is what lets reproduction recurse.
        /// </summary>
        public void AssignLineage(Cell host, FloraConfigurationSO config,
            LifeformVariantPick<FloraVariantTuning>? inherit = null)
        {
            hostCell = host;
            sourceConfig = config;
            _variantPick = inherit;

            if (host && config && !lineageRegistered)
            {
                host.RegisterLiveFlora(this);
                lineageRegistered = true;
            }
        }

        /// <summary>
        /// A subclass calls this each time it actually grows prisms. <b>Growth is a plant's
        /// feeding</b> (Docs/ECOSYSTEM.md §32): it is what converts space into population, the
        /// way prey converts into population for a creature - so every grown prism advances the
        /// birth counter. The decision itself is taken once per grow tick (see
        /// <see cref="GrowCoroutine"/>), not per prism.
        ///
        /// <para><b>A new flora family must call this</b> at the point it actually lays a prism,
        /// or its species can never reproduce. The consequence of forgetting is benign (that
        /// family is simply seeder-driven, as every flora was before) - but it is silent.</para>
        ///
        /// <para>This is also what keeps the population bounded with NO imposed death: a plant
        /// at its budget has stopped growing, so it has stopped funding children, and it only
        /// funds another one after the food web grazes it and it regrows.</para>
        /// </summary>
        protected void NotifyGrew(int prisms = 1)
        {
            if (prisms > 0) _growthSinceBirth += prisms;
        }

        void TryReproduce()
        {
            var cfg = sourceConfig;
            var host = hostCell;
            if (!cfg || !host || cfg.GrowthPerOffspring <= 0 || !cfg.FloraPrefab) return;

            // Reproduction is PRODUCTION, so it freezes with planting at Frenzy and resumes on
            // its own when an active force (grazing, a vessel ability) brings the cell back
            // under the hysteresis floor. Cell.FloraPlantingEnabled is the single source of
            // truth - a new plant is a planting, whichever producer asked for it.
            if (cell && !cell.FloraPlantingEnabled) return;

            // The cap is the CELL's, not the config's: a biome that scales its forest
            // (SpawnProfileSO.FloraPopulationScale) has to scale what reproduction may fill to,
            // or the seeder and the plants would be working to two different ceilings.
            if (!FloraReproductionRules.ShouldSeed(
                    _growthSinceBirth, ResolveGrowthPerOffspring(cfg.GrowthPerOffspring),
                    Time.time - _lastBirthTime, cfg.ReproductionCooldownSeconds,
                    healthTracker != null ? healthTracker.Count : 0, PrismBudget, cfg.MaturityFraction,
                    host.GetLiveFloraCount(cfg), host.ResolveFloraCap(cfg)))
                return;

            int offspring = Mathf.Max(1, cfg.OffspringPerBirth);
            int born = 0;
            for (int i = 0; i < offspring; i++)
            {
                // Re-check the cap per birth so a multi-offspring birth can't overshoot the
                // performance backstop.
                if (host.IsFloraAtCap(cfg)) break;
                if (!SpawnOffspring(host, cfg)) break;
                born++;
            }

            // The quota is spent only by a birth that actually happened. A plant blocked by the
            // cap - or by having nowhere to put a child - stays ARMED, which is the whole point:
            // a full plant has stopped growing, so it will never be re-armed by another growth
            // tick, and without this it could never fill the gap left when a neighbour is grazed
            // out. Staying armed makes that gap-filling automatic and costs nothing (the check
            // only re-runs when something grows).
            if (born <= 0) return;

            _lastBirthTime = Time.time;
            _growthSinceBirth = 0;
        }

        /// <summary>
        /// NOURISH: an own-domain pilot shepherded this plant (the Squirrel's Space-5 joust).
        /// A plant has no mouth, so the nourishment lands where a plant's own effort lands —
        /// its GROWTH QUOTA, the currency it funds children from — and then immediately tests
        /// for a seeding, so a shepherded plant pays out as another plant rather than as a
        /// bigger one (Docs/ECOSYSTEM.md §40.4).
        ///
        /// <para>The credit is one whole offspring's worth of growth, so shepherding is a
        /// meaningful act rather than a tap. It is bounded by every gate an ordinary birth
        /// passes: the Frenzy planting freeze, the cell's per-species cap, the reproduction
        /// cooldown and the maturity fraction — so it can accelerate a population, never
        /// exceed the ceiling the cell authored for it. A species that does not reproduce
        /// (GrowthPerOffspring 0) declines, because there is nothing to nourish.</para>
        ///
        /// <para>Unlike the LEVEL-UP it replaced, this has no ceiling of its OWN — levelling
        /// stopped at 5 and nourishing does not stop. What bounds the RATE is upstream and
        /// downstream of here rather than in it, so it is worth naming: the jouster must
        /// re-enter the heart's trigger and can only land one strike per crystal per 0.5 s
        /// (<c>VesselImpactor</c>'s per-crystal latch), and a plant still cannot birth faster
        /// than its own <c>ReproductionCooldownSeconds</c>. Banked credit above that is not
        /// lost and not compounded — a birth spends the quota back to zero, so a shepherd
        /// who parks on one plant gets that plant's cooldown, not a burst.</para>
        /// </summary>
        public override bool Nourish()
        {
            var cfg = sourceConfig;
            if (!cfg || cfg.GrowthPerOffspring <= 0) return false;
            NotifyGrew(ResolveGrowthPerOffspring(cfg.GrowthPerOffspring));
            TryReproduce();
            return true;
        }

        /// <summary>
        /// Spawns exactly ONE offspring right now, subject only to the universal production
        /// gates (the Frenzy planting freeze and the cell cap). This is the entry point for a
        /// POPULATION-coordinated reproduction model - the gyroid octagon colony's
        /// one-birth-per-cycle (Docs/ECOSYSTEM.md §32.7) - where WHEN and WHERE to reproduce
        /// is decided at the population level rather than by this plant's own growth quota.
        /// The per-plant quota path (<see cref="TryReproduce"/>) is untouched for species
        /// that reproduce individually.
        /// </summary>
        protected bool TrySpawnOneOffspring()
        {
            var cfg = sourceConfig;
            var host = hostCell;
            if (!cfg || !host || !cfg.FloraPrefab) return false;
            if (cell && !cell.FloraPlantingEnabled) return false;
            if (host.IsFloraAtCap(cfg)) return false;
            if (!SpawnOffspring(host, cfg)) return false;

            return true;
        }

        bool SpawnOffspring(Cell host, FloraConfigurationSO cfg)
        {
            if (!TryResolveOffspringPlacement(out var position, out var rotation, out var up))
                return false;

            // Same lifecycle as a spawner planting: the ONE canonical spawn path applies the
            // variant, the cell overrides and the level, then Initialize plants and starts
            // growth - so an offspring is an ordinary plant of its species in every respect,
            // including the bloom-in its prisms already animate (continuity of existence).
            //
            // The pinned position is what stops Plant() dispersing the child randomly across
            // the membrane: a daughter belongs NEXT TO ITS PARENT, and for a lattice species it
            // belongs at one exact bond site (see AssembledFlora.TryResolveOffspringPlacement).
            //
            // Heredity: the child inherits this plant's variant pick - its element and the level
            // it seeded at - rather than rolling a fresh identity. In-world level-ups (the
            // Shepherd joust) are NOT inherited: acquired growth is not heritable.
            // Offspring inherit the parent's domain rather than re-rolling, and it is passed IN
            // rather than applied after the fact: Initialize files the child's first prisms into
            // the cell's per-domain grids on its way through, so a SetTeam afterwards would have
            // binned them under a rolled colour first. Uniform seeding across the three domains
            // stays the SPAWNER's job (the no-domain-asymmetry invariant); within a lineage a
            // plant's children are its own colour, exactly as a creature's are.
            var child = CellLifeSpawnerBase.SpawnFlora(
                host, cfg.FloraPrefab, excludedDomain: null, config: cfg,
                spawnPosition: position, spawnUp: up, spawnRotation: rotation,
                inherit: OffspringVariantPick, preInitialize: PrepareOffspring, domainOverride: domain);

            if (!child) return false;
            return true;
        }

        /// <summary>
        /// Where this plant's next offspring goes. Default: a point at
        /// <see cref="FloraConfigurationSO.OffspringSpread"/> from the parent, kept inside this
        /// species' planting band (so a child can never be seeded into the nucleus, whose mass
        /// the food web is deliberately never steered to). Rotation is unconstrained.
        ///
        /// <para>A species whose growth rule DOES have an opinion about where the next plant
        /// belongs overrides this - <see cref="AssembledFlora"/> hands the daughter the exact
        /// bond site its own lattice would have grown into next, which is what makes many small
        /// plants add up to one continuous minimal surface.</para>
        /// </summary>
        /// <returns>False to skip this birth entirely (no site available).</returns>
        protected virtual bool TryResolveOffspringPlacement(
            out Vector3 position, out Quaternion rotation, out Vector3? up)
        {
            float spread = sourceConfig ? Mathf.Max(1f, sourceConfig.OffspringSpread) : 60f;
            position = ClampToPlantingBand(transform.position + Random.onUnitSphere * spread);
            rotation = transform.rotation;
            up = null;
            return true;
        }

        /// <summary>
        /// Optional per-family setup applied to an offspring AFTER its variant/level are applied
        /// and BEFORE <see cref="Initialize"/> - the window in which a plant's growth rule can be
        /// seeded (see <see cref="AssembledFlora"/>, which programs the daughter's first
        /// assembler so its lattice continues the parent's).
        /// </summary>
        protected virtual void ConfigureOffspring(Flora child) { }

        // Marks the child as BORN before its family's own set-up, so the replication seam (which runs after
        // Initialize) publishes the birth as a birth.
        void PrepareOffspring(Flora child)
        {
            child.IsOffspring = true;
            ConfigureOffspring(child);
        }

        /// <summary>
        /// Pulls a point back into this species' planting band around the cell centre: never
        /// inside the nucleus (that mass is the territorial claim, is excluded from the fauna
        /// targeting grids, and shares its volume with the crystal respawn) and never outside
        /// the band's outer edge, where <c>Cell.ContainsPosition</c> would reject the prisms.
        /// Returns the point untouched when the species has no band authored.
        /// </summary>
        protected Vector3 ClampToPlantingBand(Vector3 point)
        {
            if (!cell || cell.MembraneRadius <= 0f) return point;

            Vector3 centre = cell.transform.position;
            float outer = plantRadiusCellFraction > 0f
                ? cell.MembraneRadius * plantRadiusCellFraction
                : cell.MembraneRadius;
            // Same rule as ResolvePlantRadius: a nucleus is a floor only while it is a CONTROL
            // ZONE. Without this an offspring seeded inside a court-as-nucleus is ejected to the
            // court wall, so a colony would drain out of the arena one birth at a time.
            float nucleusFloor = cell.NucleusIsControlZone ? cell.ExpectedNucleusWorldRadius : 0f;
            outer = LiftBandOutOfNucleus(outer, nucleusFloor, cell.MembraneRadius);
            float inner = Mathf.Min(nucleusFloor, outer);

            Vector3 offset = point - centre;
            float d = offset.magnitude;
            if (d > inner && d < outer) return point;
            if (d < 0.001f) offset = Random.onUnitSphere * Mathf.Max(inner, 1f);
            else offset = offset / d * Mathf.Clamp(d, inner, outer);
            return centre + offset;
        }

        protected virtual void OnDestroy()
        {
            if (lineageRegistered && hostCell)
                hostCell.UnregisterLiveFlora(this);
            lineageRegistered = false;
            // Unconditional: a plant torn down with the scene never ran Die().
            FloraHeartRegistry.Unregister(this);
        }

        public override void RemoveHealthBlock(HealthPrism healthPrism, string killername = "")
        {
            // Forward the killer: dropping it here made every gun/blast/ram flora kill a
            // killerless death, which LifeForm.Die never raises OnLifeFormDeath for - so
            // no mode ever credited one (only jousts, which take a different path).
            base.RemoveHealthBlock(healthPrism, killername);
            isGrowing = false;
        }

        // Cached yield instructions for GrowCoroutine. This coroutine is `while (true)` and
        // there is ONE PER PLANT - 1,080 of them in the Lattice boot world - so a
        // `new WaitForSeconds(...)` per tick is 1,080 allocations per grow cycle for two values
        // that almost never change. Measured: the coroutine group allocates 18.2 KB/frame in a
        // boot-world spike frame (Docs/archive/PERFORMANCE_LOG_2026.md §0.8).
        //
        // Re-minted when the authored period changes rather than cached once. Today a lazy
        // first-use cache would also be correct - `ApplyVariantTuning` writes `growPeriod`
        // BEFORE `Initialize`, and the coroutine starts on Initialize's last line - but
        // `growPeriod` is `protected` and `stunDuration` has no writer at all, so the guard
        // is what keeps this honest if either ever becomes writable mid-life. It costs two
        // float compares per tick. What it must NOT become is a field initializer: that
        // would pin the prefab's value and silently ignore the species' own tuning.
        //
        // Reusing one instance across sequential yields is safe by construction - Unity reads
        // the duration when the instruction is yielded and tracks elapsed time in the
        // coroutine's own state, so the object is immutable data, not a running timer. The
        // CADENCE is therefore byte-for-byte what it was.
        WaitForSeconds _growWait;
        float _growWaitFor = float.NaN;
        WaitForSeconds _stunWait;
        float _stunWaitFor = float.NaN;

        WaitForSeconds GrowWait()
        {
            float period = EffectiveGrowPeriod;
            if (_growWait == null || period != _growWaitFor)
            {
                _growWaitFor = period;
                _growWait = new WaitForSeconds(period);
            }
            return _growWait;
        }

        // HASTE: an Angler's lure light makes the plants in it grow faster for a moment (the designer, 2026-10-17;
        // R_VesselActions/ANGLER.md §1d, Docs/ECOSYSTEM.md §61.6). It shortens the wait between grow ticks and nothing
        // else - each tick grows exactly what it always did, under the plant's own budgets - and it lapses on its own
        // unless the light keeps refreshing it. Its one caller is AnglerCommandExecutor.
        float _hasteFactor = 1f;
        float _hasteUntil;

        float EffectiveGrowPeriod => Time.time < _hasteUntil ? growPeriod / _hasteFactor : growPeriod;

        /// <summary>Grow <paramref name="factor"/> times as often for the next <paramref name="seconds"/> (an Angler's lure:
        /// the plant is in its light). A refresh extends the window; a stronger factor wins while both are live.</summary>
        public void Hasten(float factor, float seconds)
        {
            if (factor <= 1f || seconds <= 0f) return;
            float now = Time.time;
            _hasteFactor = now < _hasteUntil ? Mathf.Max(_hasteFactor, factor) : factor;
            _hasteUntil = Mathf.Max(_hasteUntil, now + seconds);
        }

        WaitForSeconds StunWait()
        {
            if (_stunWait == null || stunDuration != _stunWaitFor)
            {
                _stunWaitFor = stunDuration;
                _stunWait = new WaitForSeconds(stunDuration);
            }
            return _stunWait;
        }

        bool _growTickQueued;
        bool _growDrainQueued;

        internal bool TryMarkGrowTickQueued()
        {
            if (_growTickQueued) return false;
            return _growTickQueued = true;
        }

        internal bool TryMarkGrowDrainQueued()
        {
            if (_growDrainQueued) return false;
            return _growDrainQueued = true;
        }

        internal void ClearGrowDrainQueued() => _growDrainQueued = false;

        /// <summary>One grow tick, called by <see cref="FloraGrowthPump"/> when the frame has room for it.</summary>
        internal void RunGrowTick()
        {
            _growTickQueued = false;
            // Asked for while alive and growing; it may have been grazed, stunned or killed while it waited.
            if (!isGrowing || IsDying || !isActiveAndEnabled) return;

            Grow();

            // Reproduction is decided once per grow tick rather than once per grown
            // prism: the quota itself is EARNED by growth (NotifyGrew), so this only
            // chooses when the decision is re-evaluated - and re-evaluating on the tick
            // is what lets a plant that banked its quota while the species was at its
            // cap fill the gap the moment a neighbour is grazed out. A plant with no
            // banked growth fails on the first compare, so an unauthored species pays
            // two int reads per tick and nothing else.
            TryReproduce();
        }

        /// <summary>
        /// Carries out one frame's step of growth this plant has already decided on, for a species that
        /// queues its births (<c>PhyllotacticFlora</c>). Called by <see cref="FloraGrowthPump"/> in turn
        /// with every other such plant. Returns whether orders are still waiting; <paramref name="worked"/>
        /// says whether this call did anything.
        /// </summary>
        internal virtual bool DrainQueuedGrowth(out bool worked)
        {
            worked = false;
            return false;
        }

        IEnumerator GrowCoroutine()
        {
            // A seeder plants a whole forest in one frame, and plants that start their clocks together tick together
            // for the rest of the match: every plant's growth decisions and births land in ONE frame per period (the
            // 0.3-0.8 s Bloomrush spikes, Profiler capture 2026-11-21). Starting each clock at a random point in its
            // own period spreads that work over the period; the cadence and what each tick grows are unchanged.
            yield return new WaitForSeconds(Random.Range(0f, EffectiveGrowPeriod));
            while (true)
            {
                if (isGrowing)
                {
                    // The tick itself (RunGrowTick) runs inside the frame's shared growth budget: this
                    // frame while there is room, a later one when the garden is asking for more than a
                    // frame can take. The cadence below does not wait for it.
                    FloraGrowthPump.RequestTick(this);

                    yield return GrowWait();
                }
                else
                {
                    isGrowing = true;
                    yield return StunWait();
                }
            }
        }
    }
}
