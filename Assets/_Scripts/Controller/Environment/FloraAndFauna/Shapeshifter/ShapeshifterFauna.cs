using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A SHAPESHIFTER: one crystal, one to twenty prisms and a skin that is, at any moment, one body of the fauna
    /// ladder or on its way to another (Garrett, 2026-12-12; Docs/Studios/SHAPESHIFTERS.md). It swims, senses and
    /// eats as every <see cref="LightFauna"/> does; what is its own is that its BODY is a state:
    /// <list type="bullet">
    /// <item><b>Drift.</b> Left alone it rests at a form for a while (20 to 47 s: Garrett, 2026-12-13, "shift about 30%
    /// as often"), then changes toward the body of its prism count it has been longest away from, so a shapeshifter held
    /// at a count visits every fauna of that count in turn (<see cref="ShapeshifterTour"/>, item 21).</item>
    /// <item><b>Step down.</b> When a prism of its body is destroyed it becomes the body that has that many prisms
    /// (the size ladder: "as prisms are killed, a fauna morphs into the fauna that matches its prism count"). It dies
    /// when its last prism does, as every fauna does: nothing here survives the loss of its whole body.</item>
    /// <item><b>Step up.</b> What it eats is banked, and each <see cref="growthVolume"/> of it grows a prism and takes
    /// the body one rung up.</item>
    /// <item><b>Convert.</b> Held at a form that is a fauna of the game, it can be made that fauna
    /// (<see cref="TryConvert"/>): the species is born where it is and the shapeshifter is devoured into it.</item>
    /// <item><b>School.</b> Free shapeshifters swim together by their size, read every frame (Garrett, 2026-12-13: "know
    /// their size and follow appropriate swarm dynamics"): small bodies school tight and quick, large ones pod loose and
    /// slow, each keeps company with bodies near its size, and every pair keeps the larger one's room, so big bodies no
    /// longer shove into each other (<see cref="ShapeshifterSchool"/>).</item>
    /// </list>
    ///
    /// <para>The body is built at run time from the library (<see cref="ShapeshifterLibraryAsset"/>): the prefab holds
    /// a spindle with an empty mesh and no prism. Every number of the body (the skin, the prisms' seats and sizes, how
    /// long each change takes) comes from the library, which is generated from the repository's mesh genomes; nothing
    /// about a form is typed here. A change is never interrupted: what happens during one is queued.</para>
    ///
    /// <para><b>Networked</b> (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S4): on the fauna stream, the authority decides
    /// every drift, step down, step up and convert exactly as alone, and publishes each decision as a form event
    /// (<see cref="ShapeshifterFormState"/>, <see cref="FaunaExtraChannel.ShapeshifterForm"/>). A puppet applies each
    /// event through the same change code (<see cref="ApplyChange"/>, <see cref="AddGrownPrism"/>); no timer, rest or meal
    /// decides a puppet's form (<see cref="ShapeshifterFormReplica.MayDecide"/>). Every peer decodes the same genome
    /// from the same library, so no vertex crosses the wire.</para>
    /// </summary>
    public class ShapeshifterFauna : LightFauna
    {
        [Header("Shapeshifter")]
        [Tooltip("The library of forms, the prism a body is made of and the species it can become.")]
        [SerializeField] ShapeshifterLibraryAsset shapes;

        [Tooltip("The body's spindle: its mesh is the skin, and the prisms are made under it so they sway with it.")]
        [SerializeField] Spindle body;

        [Tooltip("The skin's mesh filter (on the spindle's rendered object).")]
        [SerializeField] MeshFilter skin;

        [Tooltip("How many prisms a newborn has: a body of the ladder with a count in this range, at random.")]
        [SerializeField] Vector2Int bornWithPrisms = new(1, 20);

        [Tooltip("Seconds it rests at a form before drifting to a neighbour of the same prism count (a range, rolled each rest).")]
        [SerializeField] Vector2 restSeconds = new(20f, 47f);

        [Tooltip("The least seconds any change takes. The library gives each change its own least time (no vertex " +
                 "crosses more than 6% of the body in a thirtieth of a second); this is the floor under it.")]
        [SerializeField, Min(0.1f)] float leastChangeSeconds = 0.8f;

        [Tooltip("The prism volume it must eat to grow one prism and step up a rung (16 is one nominal prism).")]
        [SerializeField, Min(1f)] float growthVolume = 16f;

        [Header("Lifecycle (Garrett, 2026-12-13: grow, starve, merge and split instead of breeding)")]
        [Tooltip("Seconds without a meal before it sheds one prism, and again after each such span while it goes " +
                 "hungry; each shed is a step down. It never sheds its last prism: a one-prism shapeshifter waits to " +
                 "eat. 0: it never starves.")]
        [SerializeField, Min(0f)] float starveSeconds = 45f;

        [Tooltip("Prism volume it must EAT to mint one new crystal (16 is one nominal prism). Mass it gains by a merge " +
                 "mints nothing. A split spends one minted crystal: the child's heart.")]
        [SerializeField, Min(1f)] float mintVolume = 64f;

        [Tooltip("Seconds between looks at its school for a merge or a split (ShapeshifterKin).")]
        [SerializeField, Min(0.5f)] float kinSeconds = 4f;

        [Tooltip("It merges with a like-sized companion when its like-sized company is more than this times the " +
                 "company its size keeps (ten small ones, two large).")]
        [SerializeField, Min(1f)] float crowdedAt = 1.5f;

        [Tooltip("It splits in two (spending a minted crystal; two prisms or more) when its like-sized company is less " +
                 "than this times the company its size keeps.")]
        [SerializeField, Range(0f, 1f)] float sparseAt = 0.5f;

        [Tooltip("How near a merge partner must be, a multiple of the two bodies' reaches added.")]
        [SerializeField, Min(1f)] float mergeReach = 2f;

        [Header("Moods (FaunaMood, one a school)")]
        [Tooltip("Swim in the school's moods (cruise, glide, dart, hover; FaunaMood): the school changes pace together, and the long-run mean speed is kept.")]
        [SerializeField] bool moods = true;
        [Tooltip("How much less a body of the largest size changes pace with its school's mood than the smallest (0 = as much, 1 = not at all).")]
        [SerializeField, Range(0f, 1f)] float largeMoodDamping = 0.5f;

        [Header("Colonies (Garrett, 2026-12-13, items 5 and 12: merge by subset, converge first)")]
        [Tooltip("Born in any of the four domains rather than the cell's, so a swarm can hold the many-domain recipes " +
                 "of the Big, Giant and Kaiju colonies. Off: the cell's domain, as every other fauna.")]
        [SerializeField] bool bornInAnyDomain;

        [Tooltip("How far round it a crowded shapeshifter counts its school's crystals when it looks for a colony they " +
                 "can make together, in units.")]
        [SerializeField, Min(1f)] float gatherReach = 600f;

        [Tooltip("Seconds a swarm converges (swims together to where it will merge) before it becomes the colony.")]
        [SerializeField, Min(0.5f)] float convergeSeconds = 6f;

        [Tooltip("The colony tiers a swarm may merge into: 1 Big, 2 Giant, 4 Kaiju, added (7: all three).")]
        [SerializeField, Range(0, 7)] int colonyTiers = 7;

        [Tooltip("The fewest bodies a swarm may be to become a Big colony (Garrett, 2026-12-18: \"Wait for about 6 bodies\"): " +
                 "fewer cannot draw the animal they mimic, so a smaller crowd waits until more have gathered. 0 = no floor.")]
        [SerializeField, Min(0)] int leastBigSwarm = 6;

        [Tooltip("DRAFT, off by default (thin-spined swarm study, round 3; Garrett's call): the fewest bodies a swarm may " +
                 "be to become one of the spiky colonies below. With 10 or more (smaller) bodies their spines and fins read: " +
                 "held-out loss 7-21% lower and 50-60% more spine covered than with 6-10. 0 = off (the Big floor alone).")]
        [SerializeField, Min(0)] int leastSpikySwarm;
        [Tooltip("The colonies the spiky floor applies to, by colony key.")]
        [SerializeField] string[] spikyColonies = { "lionfish", "mantis_shrimp", "seadragon" };

        [Tooltip("DRAFT, off by default (transitions study rec 2, not yet approved): when a swarm merges into a colony and " +
                 "brings more prisms than the colony's form seats, the extras stay in the cell as a skeleton (ordinary cell " +
                 "mass: grazed, shot, recycled; Docs/ECOSYSTEM.md 26.2) instead of imploding into nothing.")]
        [SerializeField] bool shedSkeletonOnMerge;

        ShapeshifterBody _body;
        ShapeshifterLibrary _lib;

        // The school: every free shapeshifter alive, the swimmers' snapshot one frame shares, and the school's size range
        // (from the library: every free body in every element).
        static readonly List<ShapeshifterFauna> s_school = new();
        static ShapeshifterSchool.Swimmer[] s_swimmers = new ShapeshifterSchool.Swimmer[32];
        static int s_snapshotFrame = -1, s_count;
        static ShapeshifterLibrary s_sizedFor;
        static float s_small, s_large;

        // A school's MOOD (FaunaMood: cruise, glide, dart, hover): one a school, ticked once a frame, so a school darts and
        // glides together and stays a school; each body keeps a small pace of its own and a large one changes pace less.
        static readonly Dictionary<int, FaunaMood> s_moods = new();
        static readonly List<int> s_moodsTicked = new();
        float _pace = 1f;
        int _seat = -1;
        Vector3 _swim;
        bool _schooling;
        readonly List<HealthPrism> _freed = new();
        readonly ShapeshifterFormReplica _replica = new();
        readonly byte[] _formBytes = new byte[ShapeshifterFormState.Size];
        float _restUntil, _bank;
        bool _leaving, _built, _published;

        // the lifecycle: when it last ate, what it has eaten toward its next crystal, the crystals it has minted and not
        // spent, its next look at its school, and (a split's child only) the parent's prisms it is born with
        const int MostMinted = 4;
        float _lastFed, _towardMint, _nextKin;
        // each minted crystal is a token (ShapeshifterRecipes.Token): its element and the domain of what it ate
        readonly List<int> _minted = new(MostMinted);
        bool _settle, _domainGiven;

        // converging: the swarm it is swimming with toward a merge, where they meet and when they merge (the lead
        // holds the list and the colony they converged to)
        ShapeshifterFauna _gatherLead;
        Vector3 _gatherAt;
        float _gatherUntil;
        List<ShapeshifterFauna> _gathered;
        // the mimic murmuration (the lead owns it; each member knows its place in it): the swarm schools in the shape of
        // the colony it converged to, then merges (ShapeshifterMimic)
        ShapeshifterMimic _mimic;
        int _mimicIndex = -1;
        float _mimicWaitUntil;

        // the ecology (ShapeshifterEcology): one controller for each cell that grows flora, ticked once a frame by the
        // first of its shapeshifters to rest; dropped with its cell (a destroyed cell's entry goes on the next look)
        sealed class CellEcology { public ShapeshifterEcology Eco; public int Frame = -1; public float At = -1f; }
        static readonly Dictionary<Cell, CellEcology> s_ecology = new();
        static readonly List<Cell> s_ecologyGone = new();
        float _nextEcoSplit;

        ShapeshifterEcology Ecology
        {
            get
            {
                var host = HostCell;
                if (!host || !shapes) return null;
                if (s_ecology.TryGetValue(host, out var e)) return e.Eco;
                // only a cell that grows flora has a demand to meet
                var floras = host.Config ? host.Config.SpawnProfile ? host.Config.SpawnProfile.SupportedFloras : null : null;
                e = new CellEcology { Eco = floras is { Count: > 0 } ? shapes.NewEcology() : null };
                s_ecologyGone.Clear();
                foreach (var c in s_ecology.Keys) if (!c) s_ecologyGone.Add(c);
                foreach (var c in s_ecologyGone) s_ecology.Remove(c);
                s_ecology[host] = e;
                return e.Eco;
            }
        }

        /// <summary>
        /// Once a frame for its cell: the controller measures what the cell's shapeshifters ate against the demand, and
        /// the levers only the cell can pull are pulled here: a swarm sent to converge into a colony, a colony broken apart.
        /// The grow gate and the split size are read by every body as it rests.
        /// </summary>
        void TickEcology(ShapeshifterEcology eco)
        {
            var host = HostCell;
            if (!s_ecology.TryGetValue(host, out var e) || e.Frame == Time.frameCount) return;
            e.Frame = Time.frameCount;
            // the time since its last tick (a frame in which none of its shapeshifters rested is not lost)
            float dt = e.At < 0f ? Time.deltaTime : Time.time - e.At;
            e.At = Time.time;
            eco.Tick(dt, host.LiveEnvironmentVolume, host.FrenzyEnterVolume);
            if (eco.WantsMerge)
            {
                Snapshot(); // s_count must match s_school: a death since the last snapshot shrinks it (else s_school[j] throws)
                int forming = 0;
                for (int j = 0; j < s_count; j++)
                    if (s_school[j] && s_school[j]._gathered != null && s_school[j].HostCell == host) forming++;
                if (forming < eco.P.MaxForming && ShapeshifterColony.MergedIn(host) < eco.P.MaxColonies)
                    eco.MergeTried(TryConverge());
            }
            if (eco.WantsBreak)
            {
                var colony = ShapeshifterColony.OldestMergedIn(host, eco.Seconds(eco.P.MinGiant));
                if (colony && colony.BreakApart()) eco.BreakDone();
            }
        }
        static readonly List<(ShapeshifterFauna who, float sq)> s_candidates = new();
        static readonly int[] s_need = new int[ShapeshifterRecipes.Tokens];
        static readonly List<ShapeshifterFauna> s_crowd = new();
        static readonly List<int> s_taken = new();
        static int[] s_tok = new int[64], s_pr = new int[64];
        static int[][] s_mint = new int[64][];
        // the colony the swarm it leads chose when it converged (kept unless one of the swarm is lost on the way)
        int _mergeColony = -1, _mergeCrystals;
        List<HealthPrism> _adopt;

        // the tour: when it last rested at each form (never: -infinity), and the search's scratch (shared, main thread)
        float[] _seen;
        static int[] s_tourQueue, s_tourFrom;

        float[] NewSeen()
        {
            var seen = new float[_lib.Forms.Length];
            for (int i = 0; i < seen.Length; i++) seen[i] = float.NegativeInfinity;
            return seen;
        }

        /// <summary>Crystals it has minted by eating and not yet spent on a split.</summary>
        public int Minted => _minted.Count;

        /// <summary>Its heart's token: its element and its domain (<see cref="ShapeshifterRecipes.Token"/>).</summary>
        public int Token => ShapeshifterRecipes.Token((int)Element, (int)domain);

        /// <summary>True while it swims with a swarm toward a merge.</summary>
        public bool IsConverging => _gatherLead && !_gatherLead._leaving;

        /// <summary>The nearest free shapeshifter in <paramref name="cell"/> whose heart is <paramref name="token"/> and
        /// that is free to be taken in (not converging, leaving or immune), and its squared distance; null when none.</summary>
        public static ShapeshifterFauna NearestFree(Vector3 at, int token, Cell cell, out float sq)
        {
            ShapeshifterFauna best = null;
            sq = float.MaxValue;
            for (int i = 0; i < s_school.Count; i++)
            {
                var o = s_school[i];
                if (!o || o._leaving || o._body == null || o._gatherLead || o.IsPredationImmune || o.HostCell != cell || o.Token != token) continue;
                float d = (o.transform.position - at).sqrMagnitude;
                if (d < sq) { sq = d; best = o; }
            }
            return best;
        }

        /// <summary>
        /// Frees one crystal it minted as an active lime crystal beside it (Garrett, 2026-12-19: "yes spare crystals
        /// drop as lime"). The <paramref name="nth"/> of a batch sits a little further round a ring, so a handful freed
        /// at once do not land inside each other. Only the simulating peer frees one.
        /// </summary>
        void FreeMinted(int token, int nth)
        {
            var host = HostCell;
            // a scene unloading takes its crystals with it: nothing is freed into a world that is going
            if (!host || token < 0 || !IsSimAuthority || !gameObject.scene.isLoaded) return;
            const float GoldenAngle = 2.39996f;
            float r = CosmicShore.ScriptableObjects.ElementalCrystalSetSO.CrystalWorldScale * (1f + 0.5f * nth);
            float a = nth * GoldenAngle;
            var at = transform.position + transform.right * (r * Mathf.Cos(a)) + transform.up * (r * Mathf.Sin(a));
            LifeFormCrystal.FreeLoose(host, (CosmicShore.Data.Element)ShapeshifterRecipes.ElementOf(token), at);
        }

        /// <summary>Frees every crystal it minted and still carries (see <see cref="FreeMinted"/>).</summary>
        void FreeAllMinted()
        {
            for (int i = 0; i < _minted.Count; i++) FreeMinted(_minted[i], i);
            _minted.Clear();
        }

        /// <summary>It is taken into a colony: its heart passes in (none drops, decision 3B) and its body implodes into
        /// <paramref name="into"/>. False when it cannot be taken (dying, immune).</summary>
        public bool PassInto(string byName, Transform into)
        {
            if (_leaving || IsPredationImmune) return false;
            PassHeartOn();
            FreeAllMinted();   // a colony takes in hearts only, so what it minted drops as lime (Garrett, 2026-12-19)
            return Predated(byName, into);
        }

        /// <summary>Add its crystals (its heart and every minted one) to token counts.</summary>
        public void CountTokens(int[] counts)
        {
            int t = Token;
            if (t >= 0) counts[t]++;
            for (int i = 0; i < _minted.Count; i++) counts[_minted[i]]++;
        }

        /// <summary>Its live body prisms.</summary>
        public int PrismCount => _body?.PrismCount ?? 0;

        /// <summary>What its body weighs: the world volume of its live prisms, each at its size.</summary>
        public float BodyVolume => _body?.VolumeAt(null, 1f) ?? 0f;

        /// <summary>A colony growing into its size ate <paramref name="volume"/> in <paramref name="host"/>: the cell's
        /// ecology counts it with every free shapeshifter's meals (consumption against demand).</summary>
        public static void ReportEaten(Cell host, float volume)
        {
            if (host && volume > 0f && s_ecology.TryGetValue(host, out var e)) e.Eco.Eat(volume);
        }

        /// <summary>The form it rests at or is leaving (an index into the library), -1 before it is built.</summary>
        public int Form => _body != null ? _body.Form : -1;

        /// <summary>The form it rests at or is going to.</summary>
        public int TargetForm => _body != null ? _body.Target : -1;

        public bool IsChanging => _body is { Changing: true };

        /// <summary>The library's name for the form it rests at or is leaving (for tools and tests; never shown to a player).</summary>
        public string FormName => _body != null && _lib != null ? _lib.Forms[_body.Form].Name : string.Empty;

        /// <summary>How near its state is to <paramref name="form"/> (1 at the form): the lab's match.</summary>
        public float Match(int form) => _body != null ? _body.Match(form) : 0f;

        /// <summary>The species it could be converted to right now (null unless it rests at a form that is a fauna of
        /// the game, its match is at least the library's bar and that species' config is authored for its element).</summary>
        public FaunaConfigurationSO ConvertibleTo =>
            _body == null || _leaving || _body.Changing || _body.Match(_body.Form) < _lib.MatchMin
                ? null
                : shapes.SpeciesFor(_body.Form, Element);

        public override void Initialize(Cell cell)
        {
            // The body exists before the base class looks for it: LightFauna.Initialize colours, initialises and
            // armours whatever HealthPrisms it finds under the root.
            // a shapeshifter of any domain (the many-domain colonies need them); a split's or a colony's child is given its own
            if (bornInAnyDomain && !_domainGiven) domain = (Domains)Random.Range(1, 5);
            if (!_built && !Build()) return;
            shapes.WarmMurmurations();                        // read the bank off the main thread long before a swarm needs it
            base.Initialize(cell);
            // The base seated each prism at its PREFAB's size (HealthBlock is one size); a seat has its own.
            for (int i = 0; i < _body.PrismCount; i++) Size(i);
            _restUntil = Time.time + Random.Range(restSeconds.x, restSeconds.y);
            _lastFed = Time.time;
            _nextKin = Time.time + kinSeconds * (1f + Random.value);
            JoinSchool();
            // a split's child seats the prisms it was given once its element is rolled (after Initialize)
            _settle = _body.PrismCount > 0 && _body.SeatSize(0) == Vector3.zero;
        }

        /// <summary>How far its body reaches from its heart right now, in world units: the form's reach at its
        /// element's size, eased with the skin during a change (<see cref="ShapeshifterLibrary.Form.Reach"/>).</summary>
        public float Reach
        {
            get
            {
                if (_body == null) return 0f;
                float r = _lib.Forms[_body.Form].Reach * _lib.Forms[_body.Form].ElementScale((int)Element);
                if (_body.Changing)
                {
                    float p = _body.Progress, e = p * p * (3f - 2f * p);
                    float to = _lib.Forms[_body.Target].Reach * _lib.Forms[_body.Target].ElementScale((int)Element);
                    if (r > 0f && to > 0f) r *= Mathf.Pow(to / r, e);
                }
                return r;
            }
        }

        public override float CurrentSpeed => _schooling ? _swim.magnitude : base.CurrentSpeed;

        /// <summary>The velocity it swam last frame (world units a second).</summary>
        public Vector3 SwimVelocity => _schooling ? _swim : transform.forward * Mathf.Max(0f, base.CurrentSpeed);

        /// <summary>True when its body's up extent is no larger than its side extent (the axis a mimic's roll lays
        /// along the shape's surface is then its up).</summary>
        public bool MimicThinUp
        {
            get
            {
                var mesh = skin ? skin.sharedMesh : null;
                if (!mesh) return true;
                var e = mesh.bounds.extents;
                return e.y <= e.x;
            }
        }

        /// <summary>In a mimic it faces its swim with the mimic's rolled up (lying along a fin or spine); else the world's.</summary>
        protected override Vector3 SwimUp(Vector3 swim) =>
            IsConverging && _mimicIndex >= 0 && _gatherLead && _gatherLead._mimic is { Running: true } mimic && _mimicIndex < mimic.Count
                ? mimic.Up(_mimicIndex)
                : Vector3.up;

        /// <summary>In a mimic whose recipe leans its patrol bodies, it faces along the spine it patrols; else its swim.</summary>
        protected override Vector3 SwimForward(Vector3 swim) =>
            MimicRunning(out var mimic) && mimic.Leans(_mimicIndex) && mimic.Forward(_mimicIndex) is var f && f.sqrMagnitude > 1e-6f
                ? f
                : swim;

        bool MimicRunning(out ShapeshifterMimic mimic)
        {
            mimic = null;
            if (!IsConverging || _mimicIndex < 0 || !_gatherLead) return false;
            var m = _gatherLead._mimic;
            if (m is not { Running: true } || _mimicIndex >= m.Count) return false;
            mimic = m;
            return true;
        }

        /// <summary>Its body's half length (along its heading) and half width in world units, from its skin as it is
        /// drawn now, and its prism count: what the mimic murmuration keeps room by.</summary>
        public void MimicSize(out float halfLength, out float halfWidth, out int prisms)
        {
            prisms = _body?.PrismCount ?? 1;
            float reach = Mathf.Max(0.5f, Reach);
            halfLength = reach; halfWidth = 0.35f * reach;
            var mesh = skin ? skin.sharedMesh : null;
            if (!mesh) return;
            var e = mesh.bounds.extents; float sc = skin.transform.lossyScale.x;
            if (e.z * sc < 1e-3f) return;
            halfLength = e.z * sc;
            halfWidth = Mathf.Max(1e-3f, Mathf.Sqrt(Mathf.Max(e.x, 1e-3f) * Mathf.Max(e.y, 1e-3f)) * sc);
        }

        void JoinSchool()
        {
            if (_schooling) return;
            s_school.Add(this);
            _schooling = true;
            _pace = FaunaGait.HashRange((uint)GetInstanceID() * 2654435761u, 7u, 0.94f, 1.06f);
            _swim = transform.forward * Mathf.Max(0f, base.CurrentSpeed);
            if (s_sizedFor != _lib)
            {
                ShapeshifterSchool.SizeRange(_lib, out s_small, out s_large);
                s_sizedFor = _lib;
            }
        }

        void LeaveSchool()
        {
            if (!_schooling) return;
            s_school.Remove(this);
            _schooling = false;
            s_snapshotFrame = -1;
            if (s_school.Count == 0) s_moods.Clear();   // a school's mood ends with its last swimmer
        }

        /// <summary>Every schooling shapeshifter's place, velocity and reach, read once a frame (the first to swim reads
        /// it), so each one steers against the same picture.</summary>
        static void Snapshot()
        {
            if (s_snapshotFrame == Time.frameCount) return;
            s_snapshotFrame = Time.frameCount;
            s_count = s_school.Count;
            if (s_swimmers.Length < s_count) s_swimmers = new ShapeshifterSchool.Swimmer[Mathf.NextPowerOfTwo(s_count)];
            for (int i = 0; i < s_count; i++)
            {
                var f = s_school[i];
                var p = f.transform.position;
                var v = f._swim;
                var host = f.HostCell;
                s_swimmers[i] = new ShapeshifterSchool.Swimmer
                {
                    X = p.x, Y = p.y, Z = p.z, Vx = v.x, Vy = v.y, Vz = v.z, Reach = f.Reach,
                    School = host ? host.GetInstanceID() : 0,
                };
                f._seat = i;
            }
            TickMoods(Time.deltaTime);
        }

        /// <summary>Every school's mood steps once a frame (the frame's first swimmer steps them). A school's mood starts
        /// from its school's id, so the same cell's school always starts the same way.</summary>
        static void TickMoods(float dt)
        {
            s_moodsTicked.Clear();
            for (int i = 0; i < s_count; i++)
            {
                int school = s_swimmers[i].School;
                if (s_moodsTicked.Contains(school)) continue;
                s_moodsTicked.Add(school);
                if (!s_moods.TryGetValue(school, out var mood)) mood.Start((uint)school * 2654435761u + 0x5bd1e995u);
                mood.Tick(dt, false);
                s_moods[school] = mood;
            }
        }

        /// <summary>This body's share of its school's mood: the school's pace, damped for a large body, times its own.</summary>
        float MoodSpeed(int school)
        {
            if (!moods || !s_moods.TryGetValue(school, out var mood)) return 1f;
            float share = ShapeshifterSchool.SizeShare(Reach, s_small, s_large);
            return (1f + (mood.Speed - 1f) * (1f - largeMoodDamping * share)) * _pace;
        }

        protected override bool SwimThisFrame(Vector3 intent, float dt, out Vector3 velocity)
        {
            velocity = intent;
            if (_leaving || _body == null || !IsSimAuthority) return false;
            // in a mimic: swim to its place in the larger form's shape (the murmuration keeps each one's room)
            if (IsConverging && _mimicIndex >= 0 && _gatherLead._mimic is { Running: true } mimic && _mimicIndex < mimic.Count)
            {
                var to = mimic.Place(_mimicIndex) - transform.position;
                velocity = Vector3.ClampMagnitude(to / Mathf.Max(dt, 1e-3f), Mathf.Max(3f * mimic.TopSpeed, 2f * LeashTopSpeed));
                if (!IsFinite(velocity)) velocity = intent;
                _swim = velocity;
                return true;
            }
            if (!_schooling) return false;
            Snapshot();
            if (_seat < 0 || _seat >= s_count || s_school[_seat] != this) return false;
            // the school's mood sets the pace; feeding keeps the meal's own pace (its brake is a hover already)
            if (!FeedingEngaged) intent *= MoodSpeed(s_swimmers[_seat].School);
            // the flock's speeds; an intent slower than the least is a brake (it hovers to eat), and a hover is not stalling
            float top = Mathf.Max(LeashTopSpeed, intent.magnitude), least = LeashMinSpeed;
            // converging: it swims for where its swarm meets (and the school still keeps each one's room)
            if (IsConverging) intent = Vector3.ClampMagnitude((_gatherAt - transform.position) / 1.5f, top);
            if (intent.magnitude < 0.99f * least) least = 0f;
            ShapeshifterSchool.Steer(s_swimmers, s_count, _seat, s_small, s_large, intent.x, intent.y, intent.z,
                top, least, dt, out float vx, out float vy, out float vz);
            _swim = new Vector3(vx, vy, vz);
            if (!IsFinite(_swim)) _swim = intent;
            velocity = _swim;
            return true;
        }

        static bool IsFinite(Vector3 v) => float.IsFinite(v.x) && float.IsFinite(v.y) && float.IsFinite(v.z);

        bool Build()
        {
            _lib = shapes ? shapes.Library : null;
            if (_lib == null || !body || !skin || !shapes.Prism)
            {
                CSDebug.LogError($"{nameof(ShapeshifterFauna)} on {name} is missing its library, body spindle, skin or prism prefab.");
                return false;
            }

            int lo = Mathf.Clamp(Mathf.Min(bornWithPrisms.x, bornWithPrisms.y), 1, 20);
            int hi = Mathf.Clamp(Mathf.Max(bornWithPrisms.x, bornWithPrisms.y), lo, 20);
            bool adopting = _adopt is { Count: > 0 };
            int form = RandomBody(adopting ? Mathf.Clamp(_adopt.Count, 1, 20) : Random.Range(lo, hi + 1));
            if (form < 0)
            {
                CSDebug.LogError($"{nameof(ShapeshifterFauna)} on {name}: the library has no body of {lo} to {hi} prisms.");
                return false;
            }

            _body = new ShapeshifterBody(shapes, skin, body);
            _body.Rest(form);
            if (adopting)
            {
                // a split's child: the parent's prisms, where they are; SettleAdopted rides them to their seats
                for (int i = 0; i < _adopt.Count; i++)
                    if (_adopt[i] && !_adopt[i].destroyed) _body.Adopt(_adopt[i]);
            }
            else
            {
                var seats = _lib.Forms[form].Prisms;
                for (int i = 0; i < seats.Length; i++)
                    _body.AddPrism(_body.SeatAt(form, i));
                _body.SeatAtRest();
            }
            _adopt = null;
            _built = true;
            return true;
        }

        int RandomBody(int prisms)
        {
            int n = 0, pick = -1;
            for (int i = 0; i < _lib.Forms.Length; i++)
            {
                var f = _lib.Forms[i];
                if (f.IsPart || f.PrismCount != prisms) continue;
                n++;
                if (Random.Range(0, n) == 0) pick = i;      // reservoir: every body of the count is as likely
            }
            return pick;
        }

        /// <summary>A prism takes its seat's size and, on a sting seat, becomes dangerous.</summary>
        void Size(int prism)
        {
            var hp = _body.PrismAt(prism);
            if (!hp || hp.destroyed) return;
            var size = _body.SeatSize(prism);
            if (size.x > 0f && size.y > 0f && size.z > 0f)
            {
                hp.AdmitTargetScale(size);
                hp.TargetScale = size;
            }
            // A sting: danger and shield are exclusive, and the element's armour (Mass) may have shielded it first.
            // Once it is dangerous the armour and its regen leave it alone (they skip a dangerous prism).
            if (_body.SeatIsSting(prism) && hp.prismProperties is { IsDangerous: false } props)
            {
                if (props.IsShielded || props.IsSuperShielded) hp.DeactivateShields();
                props.IsDangerous = true;
                hp.MakeDangerous();
            }
        }

        /// <summary>The lab's pace rule (no point of the body crosses more than 6% of its length in a thirtieth of a
        /// second, under a smoothstep ease whose peak speed is 1.5 times its mean) applied to a change of SIZE: the
        /// seconds one e-fold of size must take.</summary>
        const float SizePaceSeconds = 1.5f / (30f * 0.06f);

        /// <summary>The seconds a change to <paramref name="to"/> takes: the library's pace for the skin, never less
        /// than the floor, and never less than the same rule asks of the change of size between the two forms in
        /// this body's element (a Mass tadpole is 7.5 times the body one rung up).</summary>
        float ChangeSeconds(int to, float librarySeconds)
        {
            int element = (int)Element;
            float ratio = _lib.Forms[to].ElementScale(element) / _lib.Forms[_body.Form].ElementScale(element);
            float sizeSeconds = ratio > 0f ? SizePaceSeconds * Mathf.Abs(Mathf.Log(ratio)) : 0f;
            return MathfNoAlloc.Max(leastChangeSeconds, librarySeconds, sizeSeconds);
        }

        /// <summary>The authority's decision: the change to <paramref name="to"/>, then its form event.</summary>
        bool Change(int to, float librarySeconds)
        {
            float seconds = ChangeSeconds(to, librarySeconds);
            int from = _body.Form;
            if (!ApplyChange(to, seconds)) return false;
            _changeSeconds = seconds;
            Publish(from, to, ShapeshifterNetClock.Now, seconds);
            return true;
        }

        /// <summary>
        /// Start the change to <paramref name="to"/> over <paramref name="seconds"/>: the ONE code path a change takes,
        /// on the authority (its own decision) and on a puppet (the authority's, from a form event).
        /// </summary>
        bool ApplyChange(int to, float seconds)
        {
            _freed.Clear();
            if (!_body.Begin(to, seconds, _freed)) return false;
            for (int i = 0; i < _body.PrismCount; i++) Size(i);
            // a body's own lines never leave a prism over; the nearest-body fallback can
            for (int i = 0; i < _freed.Count; i++)
                if (_freed[i] && !_freed[i].destroyed)
                    _freed[i].LeaveAsSkeleton(cell ? cell.transform : null, recycleWhenDestroyed: true);
            // Re-index the body at every change, on every peer: a prism loss names an index of the body as the last
            // form event left it (the stream's PrismLoss, guarded by AcceptsReplicatedPrismLoss).
            CacheBodyPrisms();
            return true;
        }

        // ── The form on the stream (ECOLOGY_SYNC_PLAN S4; Docs/ECOSYSTEM_NETWORK_SYNC.md §3.7) ──────────────────────

        /// <summary>The authority's form event (sends nothing when this shapeshifter is not streamed).</summary>
        void Publish(int from, int to, float startTime, float seconds)
        {
            if (!_replica.MayDecide) return;
            // the live prisms of the body for this form: a puppet grows to it, and a loss indexed past it is dropped
            var state = _replica.Decide(from, to, _body.PrismCount, startTime, seconds);
            state.Write(_formBytes);
            _published |= PublishExtraState(FaunaExtraChannel.ShapeshifterForm, _formBytes);
        }

        /// <summary>The authority's first event, once the stream holds it (it is put on the stream after its birth).</summary>
        void PublishCurrent()
        {
            if (_body.Changing)
                Publish(_body.Form, _body.Target, ShapeshifterNetClock.Now - _body.Progress * _changeSeconds, _changeSeconds);
            else
                Publish(_body.Form, _body.Form, ShapeshifterNetClock.Now, 0f);
        }

        float _changeSeconds;

        /// <summary>Taken onto a stream (again): its form is published again on the next tick (<see cref="PublishCurrent"/>).</summary>
        protected internal override void OnStreamBound()
        {
            _published = false;
            base.OnStreamBound();
        }

        protected override void OnEnteredPuppetMode()
        {
            base.OnEnteredPuppetMode();
            _replica.EnterPuppet();
        }

        protected override void OnReplicatedExtraState(FaunaExtraChannel channel, System.ReadOnlySpan<byte> payload)
        {
            if (channel != FaunaExtraChannel.ShapeshifterForm)
            {
                base.OnReplicatedExtraState(channel, payload);
                return;
            }
            if (_body == null || _leaving || !ShapeshifterFormState.TryRead(payload, out var state)) return;
            Settle(_replica.Receive(state, _body.Changing, _body.Form), state);
        }

        /// <summary>A puppet carries out what the form event says (<see cref="ShapeshifterFormReplica"/> decided which).</summary>
        void Settle(ShapeshifterFormAction action, in ShapeshifterFormState state)
        {
            if (!IsValidForm(state.Form) || !IsValidForm(state.Target)) return;
            switch (action)
            {
                case ShapeshifterFormAction.Reseat:
                    Reseat(state.Form, state.Prisms);
                    if (state.IsChanging) JoinChange(state);
                    break;
                case ShapeshifterFormAction.Rest:
                    MatchPrismCount(state.Prisms);
                    CacheBodyPrisms();
                    break;
                case ShapeshifterFormAction.Begin:
                    MatchPrismCount(state.Prisms);
                    JoinChange(state);
                    break;
            }
        }

        bool IsValidForm(int form) => _lib != null && form >= 0 && form < _lib.Forms.Length;

        /// <summary>Start the event's change, as far along its turning line as the host is now.</summary>
        void JoinChange(in ShapeshifterFormState state)
        {
            float progress = state.ProgressAt(ShapeshifterNetClock.Now);
            if (!ApplyChange(state.Target, state.Seconds)) return;
            _changeSeconds = state.Seconds;
            if (progress > 0f) _body.Advance(progress);
        }

        /// <summary>
        /// Grow prisms at the heart until the body has <paramref name="prisms"/> (the host stepped up: its new prism was
        /// born at the heart before the change began). A puppet never sheds one here: a prism the host lost reached it
        /// as a PrismLoss, and the change's own seat assignment frees any the new form has no place for.
        /// </summary>
        void MatchPrismCount(int prisms)
        {
            int want = Mathf.Clamp(prisms, 0, 20);
            bool grew = false;
            while (_body.PrismCount < want) { AddGrownPrism(); grew = true; }
            if (grew) ArmourBody();
        }

        /// <summary>
        /// Become <paramref name="form"/> at rest with <paramref name="prisms"/> prisms, at once. Only for a puppet's
        /// FIRST event (it is born on the frame its event arrives, or one frame before it: the body it rolled for itself
        /// is replaced before it is seen) or a body that no longer matches the host's. Surplus prisms are removed
        /// outright: they were never the host's.
        /// </summary>
        void Reseat(int form, int prisms)
        {
            int want = Mathf.Clamp(prisms, 1, 20);
            while (_body.PrismCount > want)
            {
                var hp = _body.PrismAt(_body.PrismCount - 1);
                _body.Remove(hp);
                if (hp) Destroy(hp.gameObject);
            }
            while (_body.PrismCount < want) AddGrownPrism();
            _body.Rest(form);
            _body.SeatAtRest();
            for (int i = 0; i < _body.PrismCount; i++) Size(i);
            CacheBodyPrisms();
            ArmourBody();
            ApplyElementScale();
        }

        /// <summary>A loss aimed at an older body (an index past the last form event's prisms) is dropped (S2's warning).</summary>
        public override void ApplyReplicatedBodyPrismLoss(int prismIndex, string killerName)
        {
            if (!_replica.AcceptsPrismLoss(prismIndex)) return;
            base.ApplyReplicatedBodyPrismLoss(prismIndex, killerName);
        }

        /// <summary>The seconds the library gives the line from the body's form to <paramref name="to"/>, or 0 when it
        /// lists none (the floor applies).</summary>
        float LineSeconds(int to)
        {
            var f = _lib.Forms[_body.Form];
            if (f.Down == to) return f.DownSeconds;
            if (f.Up == to) return f.UpSeconds;
            for (int i = 0; i < f.Side.Length; i++)
                if (f.Side[i] == to) return f.SideSeconds[i];
            return 0f;
        }

        /// <summary>
        /// The element's law on a body that has no one size: each form is the size its species is in this element
        /// (the library's <see cref="ShapeshifterLibrary.Form.ElementScale"/>: Mass grown to hold its heart's swing,
        /// Space larger again), and during a change the size eases from one to the other with the skin. The root is
        /// scaled uniformly and the heart is given its one world size again after every step (it divides its
        /// parent's scale out). Read every frame, because the element is rolled after <see cref="Initialize"/>.
        /// </summary>
        void ApplyElementScale()
        {
            _body.StrandWidth = shapes.StrandWidth(Element);     // a Space body is thinned (decision 4B)
            int element = (int)Element;
            float s = _lib.Forms[_body.Form].ElementScale(element);
            if (_body.Changing)
            {
                float p = _body.Progress;
                s *= Mathf.Pow(_lib.Forms[_body.Target].ElementScale(element) / s, p * p * (3f - 2f * p));
            }
            if (s <= 0f || Mathf.Abs(transform.localScale.x - s) <= 1e-4f * s) return;
            transform.localScale = Vector3.one * s;
            ApplyHeartSize();
        }

        void LateUpdate()
        {
            if (_body == null || _leaving) return;
            ApplyElementScale();
            if (_replica.MayDecide && !_published && Stream) PublishCurrent();
            // the skin answers the body's own turning (the ragdoll chain); a change shows its own decode instead
            var eye = Camera.main;
            // a patrol body of a folding mimic is drawn along the turning line toward its needle (drawing only)
            _body.Fold(MimicRunning(out var mimic) ? mimic.FoldLevel(_mimicIndex) : 0);
            if (skin && eye) _body.Turn(skin.transform, Time.deltaTime, eye.transform.position);
            if (_body.Changing)
            {
                if (_body.Tick(Time.deltaTime))
                {
                    _restUntil = Time.time + Random.Range(restSeconds.x, restSeconds.y);
                    // a puppet: the event that came during the change is applied now (a change is never interrupted)
                    if (!_replica.MayDecide)
                    {
                        var action = _replica.TakePending(_body.Form, out var pending);
                        if (action != ShapeshifterFormAction.Ignore) Settle(action, pending);
                    }
                }
                return;
            }
            // A puppet decides nothing: no rest timer, no meal and no prism count moves its form. The host's events do.
            if (!IsSimAuthority || !_replica.MayDecide) return;
            // a swarm converging to a colony does nothing else until it merges (the lead merges it when the time is up)
            if (_gatherLead)
            {
                if (_gatherLead._leaving) EndConverging();
                else if (_gatherLead == this)
                {
                    if (_mimic != null)
                    {
                        // the colony's field builds on a worker thread; the swarm swims to its meeting point meanwhile,
                        // then schools in the colony's shape for the mimic's time before it becomes it
                        if (_mimic.Running) _mimic.Tick(Time.deltaTime);
                        else if (_mimic.TryStart(_gathered)) _gatherUntil = Time.time + shapes.MimicSeconds;
                        else if (_mimic.Failed || Time.time >= _mimicWaitUntil) _mimic = null;
                    }
                    if (Time.time >= _gatherUntil && (_mimic == null || _mimic.Running)) MergeIntoColony();
                }
                return;
            }
            if (_settle)
            {
                _settle = false;
                SettleAdopted();
                return;
            }

            // At rest. What happened during the last change comes first: the body must match its prism count.
            int live = _body.PrismCount;
            int form = _body.Form;
            if (_lib.Forms[form].PrismCount != live && live > 0)
            {
                int to = _lib.BodyOfCount(form, live);
                if (to >= 0 && to != form) Change(to, LineSeconds(to));
                return;
            }

            // The ecology, in a cell that grows flora: measured once a frame; its levers below.
            var eco = Ecology;
            if (eco != null) TickEcology(eco);

            // Grow: a banked meal is a new prism, and the body steps up a rung (not while the cell's shapeshifters eat
            // faster than its demand: the ecology's grow gate).
            if (_bank >= growthVolume && live < 20 && !(eco is { GrowBlocked: true }))
            {
                int up = _lib.BodyOfCount(form, live + 1);
                if (up >= 0)
                {
                    _bank -= growthVolume;
                    Grow(up);
                    return;
                }
            }

            // Starve: a long hunger sheds one prism, and the body steps down when it next rests.
            if (Starve(live)) return;

            // The ecology's split: at the size the demand asks for (smaller when the cell needs more mouths), it splits.
            if (eco != null && live > 1 && live >= eco.SplitSize && Time.time >= _nextEcoSplit)
            {
                _nextEcoSplit = Time.time + kinSeconds;
                if (TrySplit(live)) return;
            }

            // Merge or split, by how crowded its school is (with the ecology, its demand moves those levers instead).
            if (eco == null && Time.time >= _nextKin)
            {
                _nextKin = Time.time + kinSeconds;
                if (Kin(live)) return;
            }

            // Drift: the tour of every body of its count, longest-unseen first (Garrett, 2026-12-13, item 21).
            if (Time.time >= _restUntil)
            {
                _seen ??= NewSeen();
                _seen[form] = Time.time;
                s_tourQueue ??= new int[_lib.Forms.Length];
                s_tourFrom ??= new int[_lib.Forms.Length];
                int to = ShapeshifterTour.Next(_lib, form, _seen, s_tourQueue, s_tourFrom, out float seconds);
                if (to < 0 || !Change(to, seconds))
                    _restUntil = Time.time + Random.Range(restSeconds.x, restSeconds.y);
            }
        }

        void Grow(int up)
        {
            AddGrownPrism();
            Change(up, LineSeconds(up));
            ArmourBody();       // the element's law reaches the new prism (Mass shielded, Charge dangerous)
        }

        /// <summary>A new prism, born at the heart from nothing (continuity: it grows in, it does not pop); the next
        /// change carries it to its seat. The host's step up, and a puppet's copy of it.</summary>
        void AddGrownPrism()
        {
            var hp = _body.AddPrism(crystal ? body.transform.InverseTransformPoint(crystal.transform.position) : Vector3.zero);
            hp.ChangeTeam(domain);
            hp.Initialize("FaunaPrefab");
            CacheBodyPrisms();
        }

        protected override void OnFed(float volume)
        {
            // a puppet still grazes its own peer's mass (the movers contract), but its meals decide nothing: the host's do
            if (_leaving || !_replica.MayDecide) return;
            volume = Mathf.Max(0f, volume);
            _lastFed = Time.time;
            Ecology?.Eat(volume);
            // no more than a full ladder's worth is ever banked
            _bank = Mathf.Min(_bank + volume, growthVolume * 20f);
            // a crystal is minted only from what it eats (Garrett, 2026-12-13): its element, the domain of what it ate
            var ate = LastBiteFrame == Time.frameCount && LastBiteDomain >= Domains.Jade && LastBiteDomain <= Domains.Gold ? LastBiteDomain : domain;
            _towardMint += volume;
            while (_towardMint >= mintVolume && _minted.Count < MostMinted)
            {
                _towardMint -= mintVolume;
                int t = ShapeshifterRecipes.Token((int)Element, (int)ate);
                if (t >= 0) _minted.Add(t);
            }
            if (_minted.Count >= MostMinted) _towardMint = Mathf.Min(_towardMint, mintVolume);
        }

        // ── The lifecycle (Garrett, 2026-12-13) ──────────────────────────────────────────────────────────────────
        // "when shapeshifters starve they should only loose one prism at a time while starving, and grow prisms while
        // consuming. both of these triggering a shift to a new form. shape shifter grow instead of breeding. they can
        // split and merge as well. when their count is too high they merge, too low and they split ... new crystals are
        // only minted after consuming prisms. otherwise mergers and splits should result in the same or fewer crystals
        // on the new form which results in excess crystals becoming active lime crystals."

        /// <summary>A hunger of <see cref="starveSeconds"/> sheds one prism (left where it is, as a skeleton: its mass
        /// stays in the cell). True when it shed one.</summary>
        bool Starve(int live)
        {
            if (starveSeconds <= 0f || Time.time - _lastFed < starveSeconds) return false;
            _lastFed = Time.time;           // the next prism goes one more hunger from now
            if (live <= 1) return false;    // never the last: a one-prism shapeshifter waits to eat
            var hp = _body.PrismAt(live - 1);
            _body.Remove(hp);
            if (hp && !hp.destroyed) hp.LeaveAsSkeleton(cell ? cell.transform : null, recycleWhenDestroyed: true);
            CacheBodyPrisms();
            return true;
        }

        /// <summary>Merge or split, by how many like-sized companions its school holds (<see cref="ShapeshifterKin"/>).</summary>
        bool Kin(int live)
        {
            if (!_schooling) return false;
            Snapshot();
            if (_seat < 0 || _seat >= s_count || s_school[_seat] != this) return false;
            float reach = s_swimmers[_seat].Reach;
            int company = ShapeshifterKin.Company(s_swimmers, s_count, _seat, s_small, s_large);
            int wanted = ShapeshifterKin.Wanted(reach, s_small, s_large);
            return ShapeshifterKin.Judge(company, wanted, crowdedAt, sparseAt) switch
            {
                // a crowd first looks for a colony its swarm can make together, and only then fuses pairwise
                ShapeshifterKin.Verdict.Merge => TryConverge() || TryMerge(live),
                ShapeshifterKin.Verdict.Split => TrySplit(live),
                _ => false,
            };
        }

        /// <summary>
        /// Fuse with the nearest like-sized companion at rest whose prisms and this one's are twenty or fewer: the
        /// companion is devoured into this body (its prisms implode into this heart and are banked, so this body grows
        /// them back one rung at a time) and its heart, the crystal the new body has no use for, is freed as an active
        /// lime crystal. Its unspent minted crystals come with it. Mass gained this way mints nothing.
        /// </summary>
        bool TryMerge(int live)
        {
            if (live >= 20 || IsPredationImmune) return false;
            var me = s_swimmers[_seat];
            ShapeshifterFauna best = null;
            float bestSq = float.MaxValue;
            for (int j = 0; j < s_count; j++)
            {
                if (j == _seat) continue;
                var o = s_swimmers[j];
                var other = s_school[j];
                if (o.School != me.School || !other || other._leaving || other._body == null || other._body.Changing) continue;
                // only into a form the library holds (Garrett, 2026-12-13: "merger require the larger form")
                if (other.IsPredationImmune || live + other.PrismCount > 20 || _lib.BodyOfCount(_body.Form, live + other.PrismCount) < 0) continue;
                if (ShapeshifterSchool.Likeness(me.Reach, o.Reach) < ShapeshifterKin.LikeEnough) continue;
                float dx = o.X - me.X, dy = o.Y - me.Y, dz = o.Z - me.Z, sq = dx * dx + dy * dy + dz * dz;
                float r = mergeReach * (me.Reach + o.Reach);
                if (sq <= r * r && sq < bestSq) { bestSq = sq; best = other; }
            }
            if (!best) return false;

            int got = best.PrismCount;
            var minted = new List<int>(best._minted);
            best._minted.Clear();   // they come with it, so its death frees none of them
            // Predated drops its heart first (Fauna.Die: every lifeform drops its crystal), and its body implodes here
            if (!best.Predated(name, transform)) return false;
            _bank = Mathf.Min(_bank + got * growthVolume, growthVolume * 20f);
            for (int i = 0; i < minted.Count; i++)
            {
                if (_minted.Count < MostMinted) _minted.Add(minted[i]);
                else FreeMinted(minted[i], i);   // no room to carry it: it drops as lime
            }
            return true;
        }

        /// <summary>
        /// Split in two: half its prisms (rounded down) leave this body and are the body of a new shapeshifter born
        /// beside it, whose heart is one crystal this one minted by eating. Without a minted crystal it cannot split
        /// (a split never makes a crystal), and not past its species' cap in this cell.
        /// </summary>
        bool TrySplit(int live)
        {
            if (_minted.Count <= 0 || live < 2 || !IsSimAuthority) return false;
            var config = SourceConfig;
            var host = HostCell;
            if (!config || !host || host.IsFaunaAtCap(config) || config.FaunaPrefab is not ShapeshifterFauna prefab) return false;

            int k = live / 2;
            // "splits only form into what they can": both halves must be bodies the library holds
            if (_lib.BodyOfCount(_body.Form, live - k) < 0 || _lib.BodyOfCount(_body.Form, k) < 0) return false;
            var given = new List<HealthPrism>(k);
            for (int i = 0; i < k; i++)
            {
                var hp = _body.PrismAt(_body.PrismCount - 1);
                _body.Remove(hp);
                if (!hp || hp.destroyed) continue;
                // it stops being this body's tissue (spindle, lifeform and owner links dropped) before the child takes it
                hp.LeaveAsSkeleton(host.transform);
                given.Add(hp);
            }
            CacheBodyPrisms();
            if (given.Count == 0) return false;

            // the child's heart is the last crystal it minted: the domain of what it ate then
            int token = _minted[^1];
            _minted.RemoveAt(_minted.Count - 1);
            BornFrom(prefab, config, host, transform.position, transform.rotation, (Domains)ShapeshifterRecipes.DomainOf(token), given, Goal);
            return true;
        }

        /// <summary>
        /// A free shapeshifter born of another body (a split's child, or a colony member that went free): in
        /// <paramref name="bornDomain"/>, under <paramref name="config"/> (whose element it takes), with the prisms it is
        /// given ridden to its seats. Through the calls every birth makes.
        /// </summary>
        public static ShapeshifterFauna BornFrom(ShapeshifterFauna prefab, FaunaConfigurationSO config, Cell host, Vector3 at,
            Quaternion facing, Domains bornDomain, List<HealthPrism> given, Vector3 goal)
        {
            var born = Instantiate(prefab, at, facing);
            born._adopt = given;
            born.domain = bornDomain;
            born._domainGiven = true;
            born.Goal = goal;
            if (born is ISpeciesDataOverride worldData) worldData.BindSpeciesData(config);
            born.Initialize(host);
            born.AssignLineage(host, config);
            host.RegisterSpawnedObject(born.gameObject);
            FaunaNetworkSync.ServerSpawn(born);
            return born;
        }

        int[] _spikyFloors;
        int _spikyFloorsFor = -1;

        /// <summary>Per colony index, the spiky floor (<see cref="leastSpikySwarm"/>) or 0; null while it is off.</summary>
        int[] SpikyFloors()
        {
            if (leastSpikySwarm <= 0 || spikyColonies is not { Length: > 0 }) return null;
            if (_spikyFloors != null && _spikyFloorsFor == leastSpikySwarm) return _spikyFloors;
            _spikyFloors = new int[_lib.Colonies.Length];
            for (int ci = 0; ci < _lib.Colonies.Length; ci++)
                if (System.Array.IndexOf(spikyColonies, _lib.Colonies[ci].Key) >= 0) _spikyFloors[ci] = leastSpikySwarm;
            _spikyFloorsFor = leastSpikySwarm;
            return _spikyFloors;
        }

        // ── Converge, then merge into a colony (Garrett, 2026-12-13, decision sheet items 5 and 12) ─────────────────
        // "lets have merger require the larger form as a subset of the swarm. and splits only form into what they can as
        // well"; "we can have swarms converge before merging ... so the form they converge to has a connection to the
        // form they merge to". A crowded shapeshifter counts the crystals (element x domain) its school holds round it.
        // When they hold the recipe of a Big, Giant or Kaiju colony, the largest such colony, nearest their mix, is the
        // form they converge to: the nearest of them who between them hold that recipe swim together for
        // convergeSeconds, then merge into it. A used heart passes into the colony (decision 3B); a heart the recipe had
        // no room for is freed as an active crystal (Fauna.Die); every prism implodes into the new body.
        bool TryConverge()
        {
            var recipes = shapes.Recipes;
            var host = HostCell;
            if (recipes == null || colonyTiers == 0 || !host || !shapes.ColonyConfig || shapes.ColonyConfig.FaunaPrefab is not ShapeshifterColony) return false;

            s_candidates.Clear();
            var here = transform.position;
            float reachSq = gatherReach * gatherReach;
            for (int j = 0; j < s_count; j++)
            {
                var o = s_school[j];
                if (!o || o._leaving || o._body == null || o._gatherLead || o.IsPredationImmune || o.HostCell != host) continue;
                float sq = (o.transform.position - here).sqrMagnitude;
                if (sq <= reachSq) s_candidates.Add((o, sq));
            }
            // the crowd, nearest first, picks the colony whose prisms its bodies fit best (by its crystals, or by its
            // prisms) and who of it goes (ShapeshifterRecipes.Choose)
            s_candidates.Sort((a, b) => a.sq.CompareTo(b.sq));
            s_crowd.Clear();
            for (int i = 0; i < s_candidates.Count; i++) s_crowd.Add(s_candidates[i].who);
            if (!ChooseFrom(recipes, s_crowd, out int colony, out int crystals)) return false;
            _gathered = new List<ShapeshifterFauna>(s_taken.Count);
            var meet = Vector3.zero;
            for (int i = 0; i < s_taken.Count; i++)
            {
                var o = s_crowd[s_taken[i]];
                _gathered.Add(o);
                meet += o.transform.position;
            }
            meet /= _gathered.Count;
            float until = Time.time + convergeSeconds;
            for (int i = 0; i < _gathered.Count; i++)
            {
                var o = _gathered[i];
                o._gatherLead = this;
                o._gatherAt = meet;
                o._gatherUntil = until;
            }
            var leader = this;
            if (_gatherLead != this)
            {
                // the crowd that asked is not one of those it needs: one of them leads (the nearest)
                var lead = _gathered[0];
                lead._gathered = _gathered;
                _gathered = null;
                for (int i = 0; i < lead._gathered.Count; i++) lead._gathered[i]._gatherLead = lead;
                leader = lead;
            }
            leader._mergeColony = colony;
            leader._mergeCrystals = crystals;
            // the colony has a murmuration field: the swarm will school in its shape before it merges (its field starts
            // building now); the mimic stands where they meet, drawn in from the membrane once its size is known
            string key = _lib.Colonies[colony].Key;
            if (shapes.HasMimic(key) && shapes.Murmurations.TryGet(key, out _))
            {
                var centre = host.transform.position;
                leader._mimic = new ShapeshifterMimic(shapes, key, centre, meet, host.MembraneRadius);
                leader._mimicWaitUntil = until + convergeSeconds;
                shapes.TryMimicField(key, out _, out _);
                var swarm = leader._gathered;
                for (int i = 0; i < swarm.Count; i++)
                {
                    swarm[i]._mimicIndex = i;
                    swarm[i]._gatherAt = meet;
                }
            }
            return true;
        }

        /// <summary>The colony <paramref name="crowd"/> (nearest first) becomes and who of it goes (into s_taken, indices
        /// into the crowd); false when it makes none.</summary>
        bool ChooseFrom(ShapeshifterRecipes recipes, List<ShapeshifterFauna> crowd, out int colony, out int crystals)
        {
            int n = crowd.Count;
            if (s_tok.Length < n) { s_tok = new int[n]; s_pr = new int[n]; s_mint = new int[n][]; }
            for (int i = 0; i < n; i++)
            {
                var o = crowd[i];
                s_tok[i] = o.Token;
                s_pr[i] = o.PrismCount;
                s_mint[i] = o._minted.ToArray();
            }
            var route = recipes.Choose(n, s_tok, s_pr, s_mint, s_taken, out colony, out crystals, colonyTiers, leastBigSwarm, SpikyFloors());
            return route != ShapeshifterRecipes.Route.None && s_taken.Count > 0;
        }

        void EndConverging()
        {
            _gatherLead = null;
            _gathered = null;
            _mimic = null;
            _mimicIndex = -1;
        }

        void MergeIntoColony()
        {
            var swarm = _gathered;
            _gathered = null;
            // the size the swarm was as a share of the colony's own: the colony grows from there (its mimic's scale)
            float fromScale = _mimic is { Running: true } ran ? ran.Scale : 0f;
            int chosenColony = _mergeColony, chosenCrystals = _mergeCrystals;
            _mergeColony = -1;
            if (swarm == null) { EndConverging(); return; }
            // who is still here and still with it
            int gathered = swarm.Count;
            swarm.RemoveAll(o => !o || o._leaving || o._gatherLead != this || o._body == null || o.IsPredationImmune);
            for (int i = 0; i < swarm.Count; i++) swarm[i].EndConverging();
            EndConverging();

            var recipes = shapes.Recipes;
            var host = HostCell;
            var config = shapes.ColonyConfig;
            if (recipes == null || !host || !config || config.FaunaPrefab is not ShapeshifterColony prefab || swarm.Count == 0) return;
            var meet = Vector3.zero;
            for (int i = 0; i < swarm.Count; i++) meet += swarm[i].transform.position;
            meet /= swarm.Count;
            int colony = chosenColony, crystals = chosenCrystals;
            if (swarm.Count != gathered || colony < 0)
            {
                // one was lost on the way: the colony is what those left choose NOW (nearest the meeting point first),
                // and only the ones it takes go; the rest swim on free
                swarm.Sort((a, b) => (a.transform.position - meet).sqrMagnitude.CompareTo((b.transform.position - meet).sqrMagnitude));
                if (!ChooseFrom(recipes, swarm, out colony, out crystals)) return;
                s_crowd.Clear();
                for (int i = 0; i < s_taken.Count; i++) s_crowd.Add(swarm[s_taken[i]]);
                swarm.Clear();
                swarm.AddRange(s_crowd);
                meet = Vector3.zero;
                for (int i = 0; i < swarm.Count; i++) meet += swarm[i].transform.position;
                meet /= swarm.Count;
            }

            if (fromScale <= 0f)
            {
                // no mimic: the crowd's own spread against the colony's length
                float spread = 0f;
                for (int i = 0; i < swarm.Count; i++) spread = Mathf.Max(spread, (swarm[i].transform.position - meet).magnitude);
                ShapeshifterColonyPose.Extent(_lib, _lib.Colonies[colony], crystals, out float length, out _, out _);
                fromScale = length > 0f ? Mathf.Min(1f, 2f * spread / length) : 1f;
            }

            // the prisms the form has no seat for stay in the cell (before the swarm's mass is weighed for growth)
            if (shedSkeletonOnMerge) ShedSkeleton(swarm, recipes.Prisms(colony, crystals));

            var born = Instantiate(prefab, meet, transform.rotation);
            born.domain = domain;
            // a Big or Giant is born the size its swarm's mass pays for and eats the rest (Garrett, 2026-12-19); a Kaiju
            // leaves the cell, so it owes the cell nothing and grows to its size as it goes
            float brought = -1f;
            if (_lib.Colonies[colony].Tier != (int)ShapeshifterColonyTier.Kaiju)
            {
                brought = 0f;
                for (int i = 0; i < swarm.Count; i++) brought += swarm[i].BodyVolume;
            }
            born.Prepare(colony, crystals, meet, fromScale, brought);
            born.Initialize(host);
            born.AssignLineage(host, config);
            host.RegisterSpawnedObject(born.gameObject);
            FaunaNetworkSync.ServerSpawn(born);

            System.Array.Copy(recipes.Recipe(colony, crystals), s_need, s_need.Length);
            for (int i = 0; i < swarm.Count; i++)
            {
                var o = swarm[i];
                int t = o.Token;
                bool heartUsed = t >= 0 && s_need[t] > 0;
                if (heartUsed) s_need[t]--;
                for (int k = 0; k < o._minted.Count; k++)
                {
                    int m = o._minted[k];
                    if (s_need[m] > 0) s_need[m]--;
                    else o.FreeMinted(m, k);   // a spare: the colony has no room for it, so it drops as lime
                }
                o._minted.Clear();
                // a heart the colony takes passes into it, none drops (3B); one it has no room for is freed by the devour
                if (heartUsed) o.PassHeartOn();
                o.Predated(born.name, born.transform);
            }
        }

        static int[] s_shedHave = new int[64], s_shed = new int[64];

        /// <summary>
        /// DRAFT (<see cref="shedSkeletonOnMerge"/>): the swarm brings more prisms than the colony's form seats, so the
        /// extras are left where they are as a skeleton (<see cref="HealthPrism.LeaveAsSkeleton"/>, as a starving
        /// shapeshifter sheds one) instead of imploding into the colony and leaving the cell. The farthest bodies give
        /// first (<see cref="ShapeshifterRecipes.ShedPlan"/>). Only the simulating peer sheds.
        /// </summary>
        void ShedSkeleton(List<ShapeshifterFauna> swarm, int formPrisms)
        {
            if (!IsSimAuthority || formPrisms <= 0) return;
            int n = swarm.Count;
            if (s_shedHave.Length < n) { s_shedHave = new int[n * 2]; s_shed = new int[n * 2]; }
            for (int i = 0; i < n; i++) s_shedHave[i] = swarm[i].PrismCount;
            if (ShapeshifterRecipes.ShedPlan(formPrisms, n, s_shedHave, s_shed) <= 0) return;
            var parent = HostCell ? HostCell.transform : null;
            for (int i = 0; i < n; i++)
            {
                var o = swarm[i];
                if (s_shed[i] <= 0 || o._body == null) continue;
                for (int k = 0; k < s_shed[i] && o._body.PrismCount > 0; k++)
                {
                    var hp = o._body.PrismAt(o._body.PrismCount - 1);
                    o._body.Remove(hp);
                    if (hp && !hp.destroyed) hp.LeaveAsSkeleton(parent, recycleWhenDestroyed: true);
                }
                o.CacheBodyPrisms();
            }
        }

        /// <summary>A split's child rides the prisms it was given to the seats of its form: a change to a neighbour of
        /// the same count (nothing pops), or, with none, straight onto the seats.</summary>
        void SettleAdopted()
        {
            if (_body == null || _body.Changing) return;
            bool seated = true;
            for (int i = 0; i < _body.PrismCount && seated; i++) seated = _body.SeatSize(i) != Vector3.zero;
            if (seated) return;
            var f = _lib.Forms[_body.Form];
            if (f.Side.Length > 0) Change(f.Side[0], f.SideSeconds[0]);
            else _body.SeatAtRest();
            for (int i = 0; i < _body.PrismCount; i++) Size(i);
        }

        public override void OnBodyPrismExploded(HealthPrism prism, string killerName)
        {
            if (_body != null) _body.Remove(prism);
            // the platform's rule first: with no live prism left this dies, here as everywhere
            base.OnBodyPrismExploded(prism, killerName);
            // otherwise the body steps down when it next rests (LateUpdate): a change is never interrupted
        }

        /// <summary>
        /// Make this shapeshifter the fauna it is holding the form of (<see cref="ConvertibleTo"/>): the species is
        /// born where it is, in its domain, through the calls every birth makes, and the shapeshifter is devoured into
        /// it. False when it is not in the right state, the species is at its cap in this cell, or it is dying.
        /// </summary>
        public bool TryConvert()
        {
            var species = ConvertibleTo;
            var host = HostCell;
            if (!species || !species.FaunaPrefab || !host || !IsSimAuthority || IsPredationImmune || host.IsFaunaAtCap(species)) return false;

            var born = Instantiate(species.FaunaPrefab, transform.position, transform.rotation);
            born.domain = domain;
            born.Goal = Goal;
            if (born is ISpeciesDataOverride worldData) worldData.BindSpeciesData(species);
            born.Initialize(host);
            born.AssignLineage(host, species);
            host.RegisterSpawnedObject(born.gameObject);
            FaunaNetworkSync.ServerSpawn(born);
            // the shapeshifter's mass goes into the species it became, and so does its heart (Garrett, 2026-12-13,
            // decision 3B): the species' heart IS it, so this one is put out before the devour and no loose heart drops
            // (Fauna.ReleaseHeart frees only a heart that is still active)
            PassHeartOn();
            return Predated(born.name, born.transform);
        }

        protected override void OnDeath(string killerName = "")
        {
            // every crystal it carried leaves with its heart: what it minted and never spent drops as lime
            FreeAllMinted();
            _leaving = true;
            LeaveSchool();
            base.OnDeath(killerName);
        }

        protected override void OnDestroy()
        {
            LeaveSchool();
            _body?.Dispose();
            base.OnDestroy();
        }
    }
}
