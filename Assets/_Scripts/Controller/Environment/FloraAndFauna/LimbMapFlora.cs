using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A plant made in the plant maker (froglet-tools, <c>research/fractal-transform/flora</c>): a crystal and a few limb
    /// rules applied again and again, so the whole plant repeats in every part of it. The rules are run offline; the game
    /// grows the table they give (<see cref="LimbMapPlantSO"/>), one species a table, and holds no shape of its own.
    ///
    /// <para><b>It keeps the flora contract by the table's order.</b> A site's parent is always earlier in the list, a
    /// limb runs from its parent's limb to its own end, a prism hangs on its limb, and nothing is laid while its parent is
    /// missing. So the plant is one connected thing from its first prism, grown outward from the crystal, and a grazed
    /// plant regrows into its own vacancies.</para>
    ///
    /// <para><b>The elements are one table scaled</b> (Docs/ECOSYSTEM.md 65), at the numbers the Borromean settled:
    /// Time and Charge are the table, Mass lays 0.64 of the prism on 1.92 of the spread, Space a prism twice as long and
    /// half as deep on twice the spread. Each scaled prism, Mass's shield included, lies inside the table's own box
    /// scaled by the spread, so one clearance proof covers all four.</para>
    ///
    /// <para>Like the Borromean it is finished when its table is full, then only mends, and seeds an ordinary offspring
    /// out of its growth quota.</para>
    /// </summary>
    public class LimbMapFlora : Flora
    {
        [Tooltip("The species' own table, written by Tools/Build/author_limb_map_flora_assets.py.")]
        [SerializeField] LimbMapPlantSO plant;

        [Tooltip("Most live prisms this plant may hold. Never more than its table has. Fewer gives a smaller plant that is " +
                 "still whole, because the table is in growth order.")]
        [SerializeField, Min(1)] int maxTotalSpawnedObjects = 480;

        [Tooltip("Prisms laid at each grow tick.")]
        [SerializeField, Min(1)] int growthsPerTick = 6;

        /// <summary>The spread of each element's plant beside the table's.</summary>
        public static float SpreadOf(Element element) => element switch
        {
            Element.Mass => 1.92f,
            Element.Space => 2f,
            _ => 1f,
        };

        /// <summary>The size of each element's prism beside the table's.</summary>
        public static Vector3 SizeOf(Element element) => element switch
        {
            Element.Mass => Vector3.one * FloraElementalForm.MassAxisScale,
            Element.Space => new Vector3(1f, 0.5f, 2f),
            _ => Vector3.one,
        };

        protected override int PrismBudget => Budget;

        /// <summary>The table is in absolute units, so a cell's leaf scale would lay prisms it does not describe. A cell
        /// sizes this plant with <see cref="FloraVariantTuning.PlantScale"/>, which moves limbs and prisms together.</summary>
        protected override bool PrismSizeFixedByGrowthRule => true;

        int Budget => plant ? Mathf.Clamp(maxTotalSpawnedObjects, 1, Mathf.Max(1, plant.Count)) : 1;

        float _plantScale = 1f;
        float _spread = 1f;
        Vector3 _size = Vector3.one;

        // By site: a grazed prism leaves a null the next tick refills, and its limb stands while anything hangs from it.
        HealthPrism[] _occupant;
        Spindle[] _limb;
        readonly Dictionary<HealthPrism, int> _siteOf = new();

        // The size of the prism being laid. Flora.AddHealthBlock stamps one leaf size on every prism; here each has its own.
        Vector3? _pendingPrismScale;

        public override void ApplyVariantTuning(FloraVariantTuning tuning)
        {
            base.ApplyVariantTuning(tuning);
            if (tuning == null) return;
            // Never under 1: the crystal does not shrink with the plant, so a smaller plant would crowd it.
            if (tuning.PlantScale > 0f) _plantScale = Mathf.Max(1f, tuning.PlantScale);
            if (tuning.MaxTotalSpawnedObjects > 0) maxTotalSpawnedObjects = tuning.MaxTotalSpawnedObjects;
            if (tuning.MaxTotalSpawnedObjectsScale > 0f)
                maxTotalSpawnedObjects = Mathf.Max(1, Mathf.FloorToInt(
                    Budget * tuning.MaxTotalSpawnedObjectsScale + 0.5f));
        }

        public override void Initialize(Cell cell)
        {
            // Before the base call, which stamps the prefab's own prisms with LeafSize (BorromeanFlora.Initialize says why).
            ResolveForm();
            LeafSize = SizeAt(0);
            _occupant = new HealthPrism[plant.Count];
            _limb = new Spindle[plant.Count];
            base.Initialize(cell);
        }

        void ResolveForm()
        {
            // LifeForm.Element answers None until the base Initialize; the crystal is already the element's own.
            Crystal heart = crystal ? crystal : GetComponentInChildren<Crystal>(true);
            Element element = heart ? heart.crystalProperties.Element : Element.None;
            _spread = SpreadOf(element) * _plantScale;
            _size = SizeOf(element) * _plantScale;
        }

        Vector3 SizeAt(int site) => Vector3.Scale(plant[site].Size, _size);

        public override void Plant()
        {
            bool pinned = TryGetPlantPositionOverride(out var position);
            transform.position = pinned ? position : ResolveDispersalPoint(legacyRadius: 200f);

            // A replicated copy stands as its server's does. Ground with an up is grown away from, turned at random about
            // it; open space has no up, so a plant there takes any attitude.
            if (TryGetPlantRotationOverride(out var attitude))
                transform.rotation = attitude;
            else if (TryGetPlantUpOverride(out var up))
                transform.rotation = Quaternion.AngleAxis(Random.Range(0f, 360f), up) *
                                     Quaternion.FromToRotation(Vector3.up, up);
            else
                transform.rotation = Random.rotationUniform;
        }

        public override void Grow()
        {
            if (_occupant == null) return;
            if (cell && !cell.FloraGrowingEnabled) return;

            int budget = Budget;
            if (healthTracker != null && healthTracker.Count >= budget) return;

            int laid = 0;
            for (int i = 0; i < budget && laid < growthsPerTick; i++)
            {
                if (_occupant[i]) continue;
                int parent = plant[i].Parent;
                if (parent >= 0 && !_occupant[parent]) continue;
                if (!LayAt(i, parent)) break;
                laid++;
            }

            if (laid > 0) NotifyGrew(laid);
        }

        bool LayAt(int site, int parent)
        {
            ref readonly LimbMapPlantSO.Site s = ref plant[site];
            Quaternion turn = transform.rotation * s.Turn;

            Spindle limb = _limb[site];
            if (!limb)
            {
                Vector3 root = transform.TransformPoint(s.Start * _spread);
                Vector3 bond = transform.TransformPoint(s.End * _spread) - root;
                limb = AddSpindle();
                _limb[site] = limb;
                if (!SafeLookRotation.TrySet(limb.transform, bond, turn * Vector3.up, this))
                    limb.transform.rotation = turn;
                limb.transform.position = root;
                StretchFreshLimb(limb, bond.magnitude);
            }

            // Hung off its parent's limb, so an eaten prism never cuts off what grows beyond it.
            limb.AttachToParent(parent >= 0 ? _limb[parent] : null);

            HealthPrism prism = EnvironmentPrismPool.Get(healthPrism, transform.TransformPoint(s.At * _spread), turn);
            if (!prism) return false;

            _pendingPrismScale = SizeAt(site);
            AddHealthBlock(prism);
            // On the spindle, never on another prism: a prism's own scale would shear anything under it.
            prism.transform.SetParent(limb.transform, true);
            prism.LifeForm = this;
            prism.Initialize("flora");

            _occupant[site] = prism;
            _siteOf[prism] = site;
            return true;
        }

        public override void AddHealthBlock(HealthPrism healthPrism)
        {
            base.AddHealthBlock(healthPrism);
            if (healthPrism && _pendingPrismScale.HasValue)
            {
                // Admitted first: the size is stated by the table, and the animator would clamp it (Docs/ECOSYSTEM.md 34.9).
                healthPrism.AdmitTargetScale(_pendingPrismScale.Value);
                healthPrism.TargetScale = _pendingPrismScale.Value;
            }
            _pendingPrismScale = null;
        }

        public override void RemoveHealthBlock(HealthPrism healthPrism, string killerName = "")
        {
            // Before the base call, which may decide the plant is dead.
            if (healthPrism && _siteOf.TryGetValue(healthPrism, out int site))
            {
                _siteOf.Remove(healthPrism);
                if (_occupant != null && _occupant[site] == healthPrism) _occupant[site] = null;
            }
            base.RemoveHealthBlock(healthPrism, killerName);
        }

        public override void RemoveSpindle(Spindle limb)
        {
            if (_limb != null && limb)
                for (int i = 0; i < _limb.Length; i++)
                    if (_limb[i] == limb) { _limb[i] = null; break; }
            base.RemoveSpindle(limb);
        }

        /// <summary>The first <paramref name="budget"/> prisms of the table: the plant itself, not a likeness of it.</summary>
        public override bool TryPreviewGrowth(int budget, int seed, List<SpawnPoint> into)
        {
            if (into == null || budget <= 0 || !plant) return false;
            ResolveForm();
            int n = Mathf.Min(budget, Budget);
            for (int i = 0; i < n; i++)
                into.Add(new SpawnPoint(plant[i].At * _spread, plant[i].Turn, SizeAt(i)));
            return n > 0;
        }
    }
}
