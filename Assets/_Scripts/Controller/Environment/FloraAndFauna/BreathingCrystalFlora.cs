using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ECS;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Unity.Mathematics;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The BREATHING CRYSTAL (Docs/ECOSYSTEM.md 37.15): one quasicrystal, grown about its heart with full
    /// icosahedral symmetry, that then rearranges itself for good. Its struts change place in fives about a
    /// five-fold axis, then in threes about a three-fold, then in twos about a two-fold, and wear a state for the
    /// polyhedral cage they complete. Each element answers to one kind of cage (Garrett, 2026-12-12): Mass
    /// shields the edges of complete thin rhombohedra, Charge makes the edges of complete rhombic icosahedra
    /// dangerous, Space shields complete rhombic dodecahedra, Time makes complete rhombic triacontahedra
    /// dangerous; the rest are bare. As struts move, cages break and others complete.
    ///
    /// <para><b>How it is cheap.</b> The crystal's whole life is baked once, offline, as a list of timed events
    /// (<see cref="BreathingCrystalTable"/>) that every crystal shares. A crystal is a cursor into that list
    /// (<see cref="BreathingCrystalPlayer"/>) and one prism per strut. A strut that glides is posed at its
    /// destination once and stamped with a flight the GPU plays (the trail prism's own flight stamp); a strut
    /// that goes back into a heart is stamped with the cell-swap suction and returned to the pool when it lands.
    /// No strut is touched in a frame in which the timeline has nothing for it, and nothing is allocated per
    /// frame. <see cref="BreathingCrystals"/> shares one frame budget among every crystal.</para>
    ///
    /// <para><b>What it is not.</b> It is a separate species from the quasicrystal flora
    /// (<see cref="AssembledFlora"/> with a QuasicrystalAssembler), which is untouched. It is one lifeform with
    /// one heart, at the founder, and it grows no limbs, so its struts do not sway. The element chooses the
    /// strut's size, the lattice's scale and the kind of cage; the cages decide which struts wear the element's
    /// state, so Charge does not arm every strut and Mass does not armour itself.</para>
    ///
    /// <para><b>How it reproduces.</b> A grown crystal BUDS: every few loops (BreathingCrystalConfigSO.lapsPerBud)
    /// it plants one new crystal of its species beside it, turned to a new orientation and kept a clear gap from
    /// every other breathing crystal, so each stays its own ball and no two share a lattice. The quasicrystal
    /// flora is the other way about: its plants bud on one lattice into a single growing crystal.</para>
    /// </summary>
    public class BreathingCrystalFlora : Flora, IBreathingCrystalBody
    {
        [Tooltip("World length of one lattice edge at lattice scale 1. The quasicrystal flora's own (24), so a " +
                 "breathing crystal and a quasicrystal colony of one element are the same lattice at the same size.")]
        [SerializeField] float edgeLength = 24f;

        [Tooltip("Uniform scale on the lattice. Overridden per element by FloraVariantTuning.LatticeScale " +
                 "(sentinel -1 keeps this).")]
        [SerializeField] float latticeScale = 1f;

        const int RegrowScan = 512;
        const int SettleMisses = 4;

        BreathingCrystalTable _table;
        BreathingCrystalPlayer _player;
        Element _element;
        int _lapsAtLastBud;

        // Per place: the prism that stands there now (the timeline may say a strut does while a pilot has
        // destroyed the prism), and its state manager, looked up once.
        HealthPrism[] _strut;
        PrismStateManager[] _stateOf;
        readonly Dictionary<HealthPrism, int> _placeOf = new();
        readonly Quaternion[] _axisRotation = new Quaternion[QuasicrystalLatticeData.AxisCount];

        // Places whose prism does not yet show what the timeline says: a ring, each place in it at most once.
        int[] _unsettled;
        bool[] _unsettledFlag;
        bool[] _rising;
        int _unsettledHead, _unsettledCount;

        // Struts on their way into a heart, to be returned to the pool when they land.
        HealthPrism[] _leaving = new HealthPrism[64];
        float[] _leavingDue = new float[64];
        int _leavingHead, _leavingCount;

        float _edge;
        float _glideSeconds = 0.55f;
        int _regrowCursor;

        protected override int PrismBudget => _table != null ? _table.StrutCount : 0;

        // The lattice is in absolute units: no cell or element may resize a strut it was fitted to.
        protected override bool PrismSizeFixedByGrowthRule => true;

        // The cages decide what a strut wears. The element's own laws would overwrite them.
        protected override bool ElementArmsLeaves => false;
        protected override float ResolveShieldPeriod(float authored) => 0f;

        // It grows no limbs: it stands on its struts and its heart.
        protected override bool DiesWithoutSpindles => false;

        public bool IsGrown => _player != null && _player.Grown;
        public int Laps => _player != null ? _player.Laps : 0;
        public int LiveStrutCount => _placeOf.Count;
        public int UnsettledCount => _unsettledCount;
        /// <summary>World length of one lattice edge of this crystal.</summary>
        public float EdgeLength => edgeLength * latticeScale;
        /// <summary>World distance from the founder that no strut reaches past.</summary>
        public float WorldRadius => (_table != null ? _table.Reach : 0f) * EdgeLength;
        /// <summary>The timeline's view of this crystal, for tests and the console.</summary>
        public BreathingCrystalPlayer Player => _player;

        public override void ApplyVariantTuning(FloraVariantTuning tuning)
        {
            base.ApplyVariantTuning(tuning);
            if (tuning == null) return;
            if (tuning.LatticeScale > 0f) latticeScale = tuning.LatticeScale;
        }

        public override void Initialize(Cell cell)
        {
            if (_player == null)
            {
                // The element is on the heart by now (the spawn path applies the variant before Initialize).
                _element = Element;
                _table = BreathingCrystalTable.For(_element);
                if (_table != null)
                {
                    int places = _table.PlaceCount;
                    _player = new BreathingCrystalPlayer(_table);
                    _strut = new HealthPrism[places];
                    _stateOf = new PrismStateManager[places];
                    _unsettled = new int[places];
                    _unsettledFlag = new bool[places];
                    _rising = new bool[places];
                    for (int axis = 0; axis < _axisRotation.Length; axis++)
                        _axisRotation[axis] = QuasicrystalLatticeData.StrutRotationLocal(axis);
                    _glideSeconds = _table.MoveTime;
                }
            }
            _edge = EdgeLength;

            base.Initialize(cell);

            if (_player != null) BreathingCrystals.Register(this);
        }

        public override void Plant()
        {
            transform.position = TryGetPlantPositionOverride(out var pinned)
                ? pinned
                : ResolveDispersalPoint(legacyRadius: 200f);

            // A crystal spawned already turned keeps that turn: a bud's new orientation, or the pose another
            // peer's copy of this crystal stands in. Only those two spawn a plant with a rotation. The replicated
            // pose is read explicitly too, so a server crystal that happened to stand at identity stays there.
            if (TryGetPlantRotationOverride(out var replicated))
            {
                transform.rotation = replicated;
                return;
            }
            if (transform.rotation != Quaternion.identity) return;

            // The five-fold axis it breathes along first points away from the cell's centre (or along a spawn
            // station's up), so a pilot flying out from the nucleus looks straight down it.
            Vector3 ray = _table != null ? _table.Rays[0] : Vector3.forward;
            transform.rotation = Quaternion.FromToRotation(ray, GrowthUp);
        }

        // ── The driver's one call a frame ─────────────────────────────────────

        /// <summary>
        /// Carries this crystal forward by <paramref name="seconds"/> of real time at the pace given for the
        /// part of its life it is in, and returns the events played. <see cref="BreathingCrystals"/> calls it.
        /// </summary>
        internal int Play(float seconds, float loopPace, float growthPace, BreathingCrystalConfigSO config,
                          int maxEvents, System.Func<bool> outOfTime)
        {
            if (_player == null || !isActiveAndEnabled || IsRetiringWithWorld) return 0;

            ReleaseLanded();
            Settle(config.SettlePerFrame);

            float pace = _player.Grown ? loopPace : growthPace;
            if (pace <= 0f || seconds <= 0f) return 0;
            _glideSeconds = Mathf.Clamp(_table.MoveTime / pace, 0.1f, 4f);
            int played = _player.Advance(seconds * pace, this, maxEvents, outOfTime);

            int every = config.LapsPerBud;
            if (every > 0 && _player.Laps - _lapsAtLastBud >= every)
            {
                // Whether or not there was room, it waits its loops again: a crowded crystal asks rarely.
                _lapsAtLastBud = _player.Laps;
                TryBud();
            }
            return played;
        }

        // ── Budding ───────────────────────────────────────────────────────────

        /// <summary>Plants one new crystal of this species beside this one, if the species is under its cap and
        /// there is room. True when a bud was planted. The console's <c>breathe bud</c> calls it too.</summary>
        public bool TryBud() => _player != null && _player.Grown && !IsDying && TrySpawnOneOffspring();

        /// <summary>A bud stands one diameter and a gap from its parent in a direction drawn at random, turned to
        /// an orientation drawn at random, clear of every other breathing crystal and inside the cell.</summary>
        protected override bool TryResolveOffspringPlacement(out Vector3 position, out Quaternion rotation, out Vector3? up)
        {
            position = transform.position;
            rotation = UnityEngine.Random.rotationUniform;
            up = null;

            var config = BreathingCrystals.Config;
            float radius = WorldRadius, gap = config.BudGapEdges * EdgeLength;
            if (radius <= 0f) return false;
            for (int n = config.BudTries; n > 0; n--)
            {
                Vector3 at = transform.position + UnityEngine.Random.onUnitSphere * (2f * radius + gap);
                if (!InsideCell(at, radius) || !BreathingCrystals.IsClear(at, radius, gap)) continue;
                position = at;
                return true;
            }
            return false;
        }

        bool InsideCell(Vector3 at, float radius)
        {
            if (!cell || cell.MembraneRadius <= 0f) return true;
            float d = Vector3.Distance(at, cell.transform.position);
            float floor = cell.NucleusIsControlZone ? cell.ExpectedNucleusWorldRadius : 0f;
            return d + radius <= cell.MembraneRadius && d - radius >= floor;
        }

        // ── What the timeline asks (IBreathingCrystalBody) ────────────────────

        void IBreathingCrystalBody.StandUp(int place, bool fromHeart)
        {
            Lay(place, fromHeart);
        }

        void IBreathingCrystalBody.DrawIn(int place)
        {
            var prism = _strut[place];
            _strut[place] = null;
            _stateOf[place] = null;
            if (!prism) return;
            _placeOf.Remove(prism);
            Retire(prism, place);
        }

        void IBreathingCrystalBody.Glide(int from, int to)
        {
            var prism = _strut[from];
            var manager = _stateOf[from];
            _strut[from] = null;
            _stateOf[from] = null;
            if (!prism) return;

            // A strut a pilot is carrying is no longer the crystal's to move: it is let go, and regrown.
            if (prism.destroyed || prism.IsCarried)
            {
                _placeOf.Remove(prism);
                return;
            }

            // The timeline says the place is empty. If a prism is somehow standing there, it leaves first.
            var squatter = _strut[to];
            if (squatter && squatter != prism)
            {
                _placeOf.Remove(squatter);
                Retire(squatter, to);
            }

            _strut[to] = prism;
            _stateOf[to] = manager;
            _placeOf[prism] = to;
            // What the strut still owes (a rise out of its heart, a state) travels with it; the place it left owes nothing.
            if (_unsettledFlag[from]) Unsettle(to, _rising[from]);
            _rising[from] = false;

            // Gameplay moves at once: the transform and the spatial index are at the destination from this frame,
            // so projectiles and fauna meet the strut there. The picture travels on the GPU, and the box and shell
            // a vessel touches travel with it (PrismContactGlide, 37.18).
            Vector3 start = prism.transform.position;
            Vector3 end = PlaceWorld(to);
            prism.transform.SetPositionAndRotation(end, PlaceRotation(to));
            prism.NotifyPositionChanged();
            StampGlide(prism, end - start, _glideSeconds);
        }

        void IBreathingCrystalBody.Wear(int place, int cageClass) => Show(place);

        // ── Struts ────────────────────────────────────────────────────────────

        Vector3 PlaceWorld(int place) => transform.TransformPoint(_table.PlaceMid[place] * _edge);

        Quaternion PlaceRotation(int place) => transform.rotation * _axisRotation[_table.PlaceAxis[place]];

        Vector3 HeartWorld(int place) => transform.TransformPoint(_table.Hearts[_table.PlaceHeart[place]] * _edge);

        bool Lay(int place, bool fromHeart)
        {
            if (_strut[place]) return true;

            HealthPrism prism = EnvironmentPrismPool.Get(healthPrism, PlaceWorld(place), PlaceRotation(place));
            if (!prism) return false;
            BreathingCrystals.NoteStrutLaid();

            AddHealthBlock(prism);
            prism.transform.SetParent(transform, true);
            prism.LifeForm = this;
            prism.Initialize("flora");

            _strut[place] = prism;
            _placeOf[prism] = place;
            prism.TryGetComponent(out _stateOf[place]);

            // A new prism has no picture until its creation completes, so what it should look like is set then:
            // the flight out of its heart, and whatever the timeline says it wears.
            if (fromHeart || _player.ClassOf(place) != BreathingCrystalTable.NoCage) Unsettle(place, fromHeart);
            return true;
        }

        /// <summary>A strut goes back into the heart that owns its place: gameplay ends for it now, the GPU draws
        /// it in, and it returns to the pool when it lands.</summary>
        void Retire(HealthPrism prism, int place)
        {
            if (prism.destroyed) return;
            prism.StampSuctionToward(HeartWorld(place), _glideSeconds);

            if (_leavingCount == _leaving.Length) GrowLeaving();
            int slot = (_leavingHead + _leavingCount) % _leaving.Length;
            _leaving[slot] = prism;
            _leavingDue[slot] = Time.time + _glideSeconds;
            _leavingCount++;
        }

        void GrowLeaving()
        {
            int length = _leaving.Length;
            var prisms = new HealthPrism[length * 2];
            var due = new float[length * 2];
            for (int i = 0; i < _leavingCount; i++)
            {
                prisms[i] = _leaving[(_leavingHead + i) % length];
                due[i] = _leavingDue[(_leavingHead + i) % length];
            }
            _leaving = prisms;
            _leavingDue = due;
            _leavingHead = 0;
        }

        void ReleaseLanded()
        {
            float now = Time.time;
            while (_leavingCount > 0 && _leavingDue[_leavingHead] <= now)
            {
                var prism = _leaving[_leavingHead];
                _leaving[_leavingHead] = null;
                _leavingHead = (_leavingHead + 1) % _leaving.Length;
                _leavingCount--;
                // A strut destroyed on its way in goes back to the pool by the game's own path, and the pool may
                // already have handed it out again - to another plant, or to this one as a standing strut. It is
                // this crystal's to return only while it is still the sinking strut it was.
                if (!prism || prism.destroyed || prism.LifeForm != this || _placeOf.ContainsKey(prism)) continue;
                if (!EnvironmentPrismPool.TryRelease(prism)) Destroy(prism.gameObject);
            }
        }

        internal static void StampGlide(Prism prism, Vector3 travelled, float duration)
        {
            if (duration <= 1e-3f || travelled.sqrMagnitude < 1e-4f) return;
            // The flight stamp eases out on a quarter sine: this is the velocity that covers `travelled` in `duration`.
            Vector3 v = travelled * (Mathf.PI / (2f * duration));
            var velocity = new float3(v.x, v.y, v.z);
            if (!PrismRenderService.StampFlight(in prism.RenderHandle, PrismClock.Now, duration, velocity))
                PrismMeshRendererStamps.StampFlight(prism.StampRenderer, PrismClock.Now, duration, in velocity);
            // Vessels meet the strut where they see it; projectiles and fauna meet it at its destination,
            // where the transform and the spatial index already are (37.18).
            PrismContactGlide.Begin(prism, travelled, duration);
        }

        // ── States ────────────────────────────────────────────────────────────

        void Show(int place)
        {
            var prism = _strut[place];
            if (!prism || prism.destroyed) return;
            var want = BreathingCrystals.Config.StateFor(_element, _player.ClassOf(place));
            if (!TryShow(prism, _stateOf[place], want)) Unsettle(place, false);
        }

        /// <summary>Sets the state a strut wears. False when it cannot be set yet and must be looked at again.</summary>
        internal static bool TryShow(Prism prism, PrismStateManager manager, BreathingCrystalStrutState want)
        {
            var props = prism.prismProperties;
            if (props == null || !manager) return true;
            // A forming prism has no state to change; a super shield, a carry and a seal are someone else's hold.
            if (!prism.IsCreationComplete || props.IsSuperShielded || prism.IsCarried || prism.IsSealed) return false;

            switch (want)
            {
                case BreathingCrystalStrutState.Danger:
                    if (!props.IsDangerous) manager.SetAmbientDanger(true);
                    break;
                case BreathingCrystalStrutState.Shield:
                    if (props.IsShielded) break;
                    if (props.IsDangerous)
                    {
                        props.IsDangerous = false;
                        props.speedDebuffAmount = 0f;
                    }
                    manager.SetAmbientShield(true);
                    break;
                default:
                    if (props.IsDangerous) manager.SetAmbientDanger(false);
                    else if (props.IsShielded) manager.SetAmbientShield(false);
                    break;
            }
            return true;
        }

        void Unsettle(int place, bool rising)
        {
            if (rising) _rising[place] = true;
            if (_unsettledFlag[place]) return;
            _unsettledFlag[place] = true;
            _unsettled[(_unsettledHead + _unsettledCount) % _unsettled.Length] = place;
            _unsettledCount++;
        }

        /// <summary>Looks again at a few struts whose picture is behind the timeline: oldest first, and it stops
        /// early once the oldest are still forming, since the rest are younger.</summary>
        void Settle(int budget)
        {
            int misses = 0;
            for (int n = Mathf.Min(budget, _unsettledCount); n > 0 && misses < SettleMisses; n--)
            {
                int place = _unsettled[_unsettledHead];
                _unsettledHead = (_unsettledHead + 1) % _unsettled.Length;
                _unsettledCount--;
                _unsettledFlag[place] = false;
                bool rising = _rising[place];
                _rising[place] = false;

                var prism = _strut[place];
                if (!prism || prism.destroyed) continue;
                if (!prism.IsCreationComplete)
                {
                    Unsettle(place, rising);
                    misses++;
                    continue;
                }

                if (rising) StampGlide(prism, prism.transform.position - HeartWorld(place), _glideSeconds);
                var want = BreathingCrystals.Config.StateFor(_element, _player.ClassOf(place));
                if (!TryShow(prism, _stateOf[place], want))
                {
                    Unsettle(place, false);
                    misses++;
                }
            }
        }

        // ── Growth tick: only ever regrowth ───────────────────────────────────

        /// <summary>The timeline lays every strut itself. The growth tick only puts back struts that a pilot or a
        /// creature destroyed: a few a tick, out of the heart, wearing what the timeline says.</summary>
        public override void Grow()
        {
            if (_player == null) return;
            if (cell && !cell.FloraGrowingEnabled) return;
            int ration = BreathingCrystals.Config.RegrowPerTick;
            if (ration <= 0) return;

            int places = _strut.Length;
            int scan = Mathf.Min(places, RegrowScan);
            for (int i = 0; i < scan && ration > 0; i++)
            {
                int place = _regrowCursor;
                _regrowCursor = (place + 1) % places;
                if (_strut[place] || !_player.IsOccupied(place)) continue;
                if (!Lay(place, fromHeart: true)) break;
                ration--;
            }
        }

        public override void RemoveHealthBlock(HealthPrism healthPrism, string killerName = "")
        {
            if (healthPrism && _placeOf.TryGetValue(healthPrism, out int place))
            {
                _placeOf.Remove(healthPrism);
                if (_strut != null && _strut[place] == healthPrism)
                {
                    _strut[place] = null;
                    _stateOf[place] = null;
                }
            }
            base.RemoveHealthBlock(healthPrism, killerName);
        }

        protected override void Die(string killerName = "")
        {
            BreathingCrystals.Unregister(this);
            base.Die(killerName);
        }

        protected override void OnDestroy()
        {
            BreathingCrystals.Unregister(this);
            base.OnDestroy();
        }

        // ── Spawn Matrix icon ─────────────────────────────────────────────────

        /// <summary>The crystal at rest, innermost struts first: the timeline's resting places, no simulation.</summary>
        public override bool TryPreviewGrowth(int budget, int seed, List<SpawnPoint> into)
        {
            var table = _table ?? BreathingCrystalTable.For(Element);
            if (table == null || into == null || budget <= 0) return false;
            float edge = EdgeLength;
            int count = Mathf.Min(budget, table.Home.Length);
            for (int i = 0; i < count; i++)
            {
                int place = table.Home[i];
                into.Add(new SpawnPoint(table.PlaceMid[place] * edge,
                                        QuasicrystalLatticeData.StrutRotationLocal(table.PlaceAxis[place]), LeafSize));
            }
            return count > 0;
        }
    }
}
