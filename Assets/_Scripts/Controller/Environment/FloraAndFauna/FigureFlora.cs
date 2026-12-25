using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A plant that grows a DRAWN form: a mushroom, a cage, a trumpet. Its species is one <see cref="FloraFigure"/>
    /// table, drawn and proved flush offline, and this class lays that table outward from the crystal, one ring of
    /// limbs per grow tick. Use it where the form is the point; use <see cref="PhyllotacticFlora"/> where a rule
    /// (stem, whorl, leaf) already makes the shape.
    ///
    /// <para><b>It grows the way a flora withers, run backwards</b> (Docs/ECOSYSTEM.md §26.10): a site is laid only
    /// while the prism its limb grows from stands, so the plant is one connected object at every tick. A grazed site
    /// is regrown from the heart outward, and a finished plant stops.</para>
    ///
    /// <para><b>One drawing, four elements.</b> <see cref="FloraFigure.Spread"/> and <see cref="FloraFigure.Shape"/>
    /// turn the drawn (Time) form into the Mass and Space ones without letting two prisms meet, so the size is not
    /// tuned per element and no config may change the leaf alone (<see cref="PrismSizeFixedByGrowthRule"/>).
    /// <see cref="FloraVariantTuning.PlantScale"/> resizes the whole plant.</para>
    ///
    /// <para>Limbs are cloned, not taken from <see cref="SpindlePool"/>: each is stretched to its own bond on the
    /// branch mesh, which the pool does not undo.</para>
    /// </summary>
    public class FigureFlora : Flora
    {
        [Tooltip("The drawn form this species grows: a table written by Tools/Build/author_figure_flora_assets.py.")]
        [SerializeField] TextAsset figure;

        [Tooltip("The most LIVE prisms this plant can hold. Clamped to the figure's own count, so the default grows " +
                 "all of it. Lower it and the plant stops part grown, still connected.")]
        [SerializeField] int maxTotalSpawnedObjects = 10000;

        [Tooltip("The most prisms this plant may lay in one frame. A ring larger than this is spread over the next frames.")]
        [SerializeField] int maxSpawnsPerFrame = 3;

        FloraFigure _figure;
        float _plantScale = 1f;

        // Which prism stands on each site and the limb that carries it. A limb outlives its prism while anything
        // grows beyond it, and is used again when the prism grows back.
        HealthPrism[] _occupant;
        Spindle[] _limb;
        readonly Dictionary<HealthPrism, int> _siteOf = new();
        readonly Dictionary<Spindle, int> _siteOfLimb = new();
        readonly Queue<int> _pending = new();
        Vector3 _pendingSize;

        protected override int PrismBudget => Budget;

        /// <summary>The sites stand at drawn distances, so the leaf is never resized alone.</summary>
        protected override bool PrismSizeFixedByGrowthRule => true;

        int Budget => _figure == null ? 0 : Mathf.Clamp(maxTotalSpawnedObjects, 1, _figure.Count);

        float SiteScale => _plantScale * FloraFigure.Spread(ResolveElement());

        Vector3 SiteSize(int site) => FloraFigure.Shape(_figure.Sizes[site], ResolveElement()) * _plantScale;

        /// <summary>This plant's element read off its own crystal, which answers before
        /// <see cref="LifeForm.Initialize"/> has cached it.</summary>
        Element ResolveElement()
        {
            if (Element != Element.None) return Element;
            Crystal heart = crystal ? crystal : GetComponentInChildren<Crystal>(true);
            return heart ? heart.crystalProperties.Element : Element.None;
        }

        public override void ApplyVariantTuning(FloraVariantTuning tuning)
        {
            base.ApplyVariantTuning(tuning);
            if (tuning == null) return;
            if (tuning.PlantScale > 0f) _plantScale = tuning.PlantScale;
            if (tuning.MaxTotalSpawnedObjects >= 0) maxTotalSpawnedObjects = tuning.MaxTotalSpawnedObjects;
            // Half up, as every family rounds it (Mathf.RoundToInt rounds half to even).
            if (tuning.MaxTotalSpawnedObjectsScale > 0f)
                maxTotalSpawnedObjects = Mathf.Max(1, Mathf.FloorToInt(
                    maxTotalSpawnedObjects * tuning.MaxTotalSpawnedObjectsScale + 0.5f));
        }

        public override void Initialize(Cell cell)
        {
            _figure = FloraFigure.For(figure);
            if (_figure == null)
                CSDebug.LogError($"{name}: no readable figure, so this plant has nothing to grow.", this);
            else
            {
                _occupant = new HealthPrism[_figure.Count];
                _limb = new Spindle[_figure.Count];
            }
            base.Initialize(cell);
        }

        public override void Plant()
        {
            transform.position = TryGetPlantPositionOverride(out var pinned)
                ? pinned
                : ResolveDispersalPoint(legacyRadius: 150f);

            // A replicated copy is given the crystal's own pose, already lifted and turned by the server.
            if (TryGetPlantRotationOverride(out var stood))
            {
                transform.rotation = stood;
                return;
            }

            Vector3 up = GrowthUp;
            transform.rotation = _figure is { Faces: true }
                ? Quaternion.LookRotation(-PhyllotacticFlora.AcrossAxis(up), up)
                : Quaternion.AngleAxis(Random.Range(0f, 360f), up) * Quaternion.FromToRotation(Vector3.up, up);
            if (_figure != null) transform.position += up * (_figure.HeartHeight * SiteScale);
        }

        public override void Grow()
        {
            if (_figure == null || _pending.Count > 0) return;
            if (cell && !cell.FloraGrowingEnabled) return;

            int budget = Budget;
            if (healthTracker != null && healthTracker.Count >= budget) return;

            // The innermost ring with room. Its parents all stand, so nothing is laid on a limb that is not there.
            int wave = -1;
            for (int site = 0; site < budget; site++)
            {
                if (wave >= 0 && _figure.Wave[site] != wave) break;
                if (!CanLay(site)) continue;
                wave = _figure.Wave[site];
                _pending.Enqueue(site);
            }
            if (wave < 0) return;

            if (FloraGrowthPump.RequestDrain(this)) return;
            bool worked;
            do DrainQueuedGrowth(out worked); while (worked);
        }

        bool CanLay(int site)
        {
            if (_occupant[site]) return false;
            // A limb that is fading still stands in the hierarchy. The site waits for it to go.
            if (_limb[site] && _limb[site].IsLeaving) return false;
            int parent = _figure.Parents[site];
            return parent < 0 || (_occupant[parent] && _limb[parent] && !_limb[parent].IsLeaving);
        }

        internal override bool DrainQueuedGrowth(out bool worked)
        {
            worked = false;
            if (_pending.Count == 0 || IsDying || !isActiveAndEnabled) return false;
            if (Time.timeScale <= 0f) return true;
            if (cell && !cell.FloraGrowingEnabled) return true;

            int laid = 0;
            while (laid < maxSpawnsPerFrame && _pending.Count > 0)
            {
                // Asked again: the parent may have been eaten while this site waited.
                int site = _pending.Dequeue();
                if (CanLay(site) && LayAt(site)) laid++;
            }
            // Growth is this plant's feeding - see Flora.NotifyGrew.
            if (laid > 0) NotifyGrew(laid);
            worked = laid > 0;
            return _pending.Count > 0;
        }

        Vector3 SiteWorld(int site) => transform.TransformPoint(_figure.Positions[site] * SiteScale);

        bool LayAt(int site)
        {
            int parent = _figure.Parents[site];
            Vector3 position = SiteWorld(site);
            Quaternion rotation = transform.rotation * _figure.Rotations[site];

            HealthPrism prism = EnvironmentPrismPool.Get(healthPrism, position, rotation);
            if (!prism) return false;

            Spindle limb = _limb[site];
            if (!limb)
            {
                Vector3 root = parent >= 0 ? SiteWorld(parent) : transform.position;
                Vector3 bond = position - root;
                limb = AddSpindle();
                if (!SafeLookRotation.TrySet(limb.transform, bond, rotation * Vector3.up, this))
                    limb.transform.rotation = rotation;
                limb.transform.position = root;
                StretchFreshLimb(limb, bond.magnitude);
                _limb[site] = limb;
                _siteOfLimb[limb] = site;
            }
            // The limbs are flat siblings, so this link is what keeps one standing while anything grows beyond it.
            limb.AttachToParent(parent >= 0 ? _limb[parent] : null);

            _pendingSize = SiteSize(site);
            AddHealthBlock(prism);
            prism.transform.SetParent(limb.transform, true);
            prism.LifeForm = this;
            prism.ChangeTeam(domain);
            prism.Initialize("flora");

            _occupant[site] = prism;
            _siteOf[prism] = site;
            return true;
        }

        /// <summary>Every site has its own size, so the one leaf size the base stamps is replaced by the site's.</summary>
        public override void AddHealthBlock(HealthPrism healthPrism)
        {
            if (_pendingSize != Vector3.zero) LeafSize = _pendingSize;
            _pendingSize = Vector3.zero;
            base.AddHealthBlock(healthPrism);
        }

        public override void RemoveHealthBlock(HealthPrism healthPrism, string killerName = "")
        {
            // Free the site first: the base may decide this plant is dead.
            if (healthPrism && _siteOf.Remove(healthPrism, out int site) && _occupant[site] == healthPrism)
                _occupant[site] = null;
            base.RemoveHealthBlock(healthPrism, killerName);
        }

        /// <summary>Forgets a limb the tracker retired. Named <c>limb</c> because <see cref="LifeForm.spindle"/> is
        /// the prefab field.</summary>
        public override void RemoveSpindle(Spindle limb)
        {
            if (limb && _siteOfLimb.Remove(limb, out int site) && _limb[site] == limb) _limb[site] = null;
            base.RemoveSpindle(limb);
        }

        protected override void Die(string killerName = "")
        {
            // The drain is not a coroutine, so without this a dying plant would go on laying prisms.
            _pending.Clear();
            base.Die(killerName);
        }

        /// <summary>The figure itself: the growth rule has no chance in it, so the preview is exact.</summary>
        public override bool TryPreviewGrowth(int budget, int seed, List<SpawnPoint> into)
        {
            if (into == null || budget <= 0) return false;
            _figure ??= FloraFigure.For(figure);
            if (_figure == null) return false;
            float scale = SiteScale;
            int n = Mathf.Min(budget, Budget);
            for (int i = 0; i < n; i++)
                into.Add(new SpawnPoint(_figure.Positions[i] * scale, _figure.Rotations[i], SiteSize(i)));
            return n > 0;
        }
    }
}
