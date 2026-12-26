using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// What every shapeshifter in the game shares: the library of forms (<see cref="ShapeshifterLibrary"/>, one binary
    /// written by <c>Tools/Build/fauna_kit/shapeshifter/unity_export.py</c> from the repository's corpus of mesh
    /// genomes), the decoder, one skin mesh for each form at rest, the prism a body is made of, and the species a
    /// shapeshifter held in just the right state can be converted to (Docs/Studios/SHAPESHIFTERS.md).
    ///
    /// <para>One asset, authored by <c>Tools/Build/author_shapeshifter_cell.py</c>. A body at rest draws the form's
    /// shared mesh, so a cell of resting shapeshifters uploads no vertex; only a body that is changing owns a mesh and
    /// decodes into it (<see cref="ShapeshifterBody"/>).</para>
    /// </summary>
    [CreateAssetMenu(fileName = "ShapeshifterLibrary", menuName = "ScriptableObjects/LifeForms/FaunaPrefab/Shapeshifter Library")]
    public sealed class ShapeshifterLibraryAsset : ScriptableObject
    {
        /// <summary>A species a shapeshifter can be converted to: the form it must hold, and the fauna to restore.</summary>
        [Serializable]
        public struct Species
        {
            [Tooltip("The form's name in the library (a body of the fauna ladder that is also a fauna of the game).")]
            public string Form;
            [Tooltip("The species' config for each element, in the order Charge, Mass, Space, Time. A missing one cannot be restored.")]
            public FaunaConfigurationSO Charge, Mass, Space, Time;

            public FaunaConfigurationSO For(Element element) => element switch
            {
                Element.Charge => Charge,
                Element.Mass => Mass,
                Element.Space => Space,
                Element.Time => Time,
                _ => null,
            };
        }

        [Header("The library (generated: unity_export.py)")]
        [Tooltip("ShapeshifterLibrary.bytes: every form's genome, prisms and lines, and every colony's stations.")]
        [SerializeField] TextAsset library;

        [Header("What a body is made of")]
        [Tooltip("The health prism a shapeshifter's body is built from at run time (HealthBlock.prefab). A sting seat's prism is this one made dangerous.")]
        [SerializeField] HealthPrism prism;

        [Header("Cost")]
        [Tooltip("The most bodies that may decode a changing skin in one frame (about 0.2 ms each). A body that is not " +
                 "granted a decode waits: its change takes longer, it never skips.")]
        [SerializeField, Min(1)] int decodesAFrame = 8;

        [Header("Turns (Garrett, 2026-12-17: \"the ragdoll chain is perfect for the shapeshifters\")")]
        [Tooltip("A body at rest answers its own turning with the ragdoll chain (ShapeshifterRagdoll): the head leads, " +
                 "every strand follows through and springs back. Off: the skin turns rigidly, as before.")]
        [SerializeField] bool ragdollTurns = true;
        [Tooltip("How stiff the chain is: 0 a rope, 1 rigid. The lab's page, which Garrett picked, is 0.5.")]
        [SerializeField, Range(0f, 1f)] float ragdollStiffness = ShapeshifterRagdoll.LabStiffness;
        [Tooltip("The most bodies whose chain steps in one frame (about 0.2 ms each). A body not granted a step keeps the " +
                 "skin it showed and steps the time it missed when it next is.")]
        [SerializeField, Min(1)] int bendsAFrame = 10;
        [Tooltip("Bodies farther than this from the camera turn rigidly (their bend is too small to see).")]
        [SerializeField, Min(10f)] float bendReach = 700f;

        [Header("Mimic murmuration (Garrett, 2026-12-17: a swarm swims as a mimic of the larger form, then becomes it)")]
        [Tooltip("ShapeshifterMurmurationFields.bytes (generated: murmuration/bake_fields.py): each colony's solid shape per " +
                 "phase and its learned recipe. A converging swarm whose colony has one schools in its shape before it " +
                 "merges; one without converges on a point as before.")]
        [SerializeField] TextAsset murmurationFields;
        [Tooltip("Off: every swarm converges on a point and merges, as before.")]
        [SerializeField] bool mimicMurmuration = true;
        [Tooltip("Steps of the murmuration a second (the lab's page runs one a frame). Its speeds and its swim cycle " +
                 "(240 steps) are in steps, so this sets how fast the mimic moves.")]
        [SerializeField, Range(5f, 60f)] float mimicStepsPerSecond = 20f;
        [Tooltip("How long a swarm holds the larger form's shape before it becomes it, from when its field is ready. The " +
                 "lab's swarms take shape in 120 to 240 steps.")]
        [SerializeField, Min(2f)] float mimicSeconds = 16f;
        [Tooltip("Off (the default): every colony's mimic as shipped. On: a colony whose bank holds a fold recipe (the " +
                 "lionfish, 2026-12-26) swims it: its thinnest members patrol its spines, fold into needles along the " +
                 "turning line and lean along the spine they patrol. Drawing only. Lab, fresh 6-10 body swarms: loss " +
                 "0.848 -> 0.818, spine coverage +50%. Garrett's call (draft PR 3401).")]
        [SerializeField] bool foldThinSpines;

        [Header("Ecology (Garrett, 2026-12-17: \"the ecology test was great\")")]
        [Tooltip("In a cell that grows flora, its shapeshifters meet the cell's demand (ShapeshifterEcology): eating too " +
                 "fast closes the grow gate, splits later and sends a swarm to become a colony; too slowly splits sooner " +
                 "and breaks a colony apart. A cell with no flora is untouched. Off: the lifecycle as before.")]
        [SerializeField] bool ecology = true;
        [Tooltip("The flora stock the cell's shapeshifters hold, a share of the cell's planting budget (its Frenzy volume).")]
        [SerializeField, Range(0.1f, 0.9f)] float ecologyTarget = 0.5f;
        [Tooltip("Steps of the lab's ecology a game second: its time constants (how fast it measures, how long it waits " +
                 "before a merge or a break) are in steps, learned on the lab's page at about 20 a second.")]
        [SerializeField, Range(1f, 60f)] float ecologyStepsPerSecond = 20f;
        [Tooltip("On (the default since Garrett's yes, 2026-12-24): the transitions model's controller search under the " +
                 "game's rules (meadow error 0.149 vs 0.163, more merges and Kaiju). Off: the controller as first tuned on " +
                 "the lab's page, kept as the A/B control.")]
        [SerializeField] bool ecologyTuned20261224 = true;

        [Header("Elements")]
        [Tooltip("How wide a Space body's strands are, a share of the genome's own (Garrett, 2026-12-13, decision 4B: " +
                 "Space forms are thinned in the decoder). Every other element is 1.")]
        [SerializeField, Range(0.2f, 1f)] float spaceStrandWidth = 0.6f;

        [Header("Conversion (generated: author_shapeshifter_cell.py)")]
        [Tooltip("The fauna a shapeshifter can become: one row for each form of the library that is a fauna of the game.")]
        [SerializeField] List<Species> species = new();

        [Header("Colonies (generated: author_shapeshifter_cell.py)")]
        [Tooltip("ShapeshifterRecipes.bytes: the element and domain of every station of every colony (unity_export.py, " +
                 "from the lab's ladder/recipes.py). A swarm merges into a colony only when it holds the colony's recipe.")]
        [SerializeField] TextAsset recipes;
        [Tooltip("The config a colony a swarm merged into is born under (the Big, Giant and Kaiju colonies are one prefab).")]
        [SerializeField] FaunaConfigurationSO colonyConfig;
        [Tooltip("The free shapeshifter's config for each element, in the order Charge, Mass, Space, Time: a colony " +
                 "member that no form of its colony has room for goes free as one of these.")]
        [SerializeField] FaunaConfigurationSO[] freeConfigs = new FaunaConfigurationSO[4];

        [Header("The hearts of the largest (Garrett, 2026-12-13)")]
        [Tooltip("The omni crystal a Giant carries as its heart, and the one at the centre of a Kaiju's little cell.")]
        [SerializeField] Crystal omniCrystal;
        [Tooltip("The little cell's membrane (a plain sphere mesh of radius 1 at scale 1).")]
        [SerializeField] GameObject seedMembrane;
        [Tooltip("The little cell's nucleus (a plain sphere mesh of radius 1 at scale 1).")]
        [SerializeField] GameObject seedNucleus;
        [Tooltip("The radius of a Kaiju's little cell, in units.")]
        [SerializeField, Min(1f)] float seedCellRadius = 120f;

        ShapeshifterLibrary _library;
        ShapeshifterRecipes _recipes;
        bool _recipesFailed;
        ShapeshifterGenome _genome;
        Mesh[] _formMeshes, _thinMeshes;

        /// <summary>The strand width a body of <paramref name="element"/> decodes at (1 but for Space).</summary>
        public float StrandWidth(Element element) => element == Element.Space ? spaceStrandWidth : 1f;
        int[] _triangles;
        Vector2[] _uvs;
        Vector4[] _tangents;
        int[] _speciesOfForm;
        float[] _positions, _normals;
        Vector3[] _v3, _n3;

        public HealthPrism Prism => prism;

        /// <summary>The parsed library. Null (and one error) when the asset names no library or it does not parse.</summary>
        public ShapeshifterLibrary Library
        {
            get
            {
                if (_library != null) return _library;
                if (!library)
                {
                    CSDebug.LogError($"{name}: no library is assigned (ShapeshifterLibrary.bytes).");
                    return null;
                }
                try
                {
                    _library = ShapeshifterLibrary.Parse(library.bytes);
                }
                catch (FormatException e)
                {
                    CSDebug.LogError($"{name}: the shapeshifter library does not parse ({e.Message}). Run unity_export.py.");
                    return null;
                }
                _genome = new ShapeshifterGenome(_library);
                _formMeshes = new Mesh[_library.Forms.Length];
                _thinMeshes = new Mesh[_library.Forms.Length];
                int nv = _library.VertexCount;
                _positions = new float[nv * 3];
                _normals = new float[nv * 3];
                _v3 = new Vector3[nv];
                _n3 = new Vector3[nv];
                return _library;
            }
        }

        int _decodeFrame = -1, _decodesTaken;

        /// <summary>One of this frame's decodes, if any is left (<see cref="decodesAFrame"/>).</summary>
        public bool TakeDecode()
        {
            int frame = Time.frameCount;
            if (frame != _decodeFrame)
            {
                _decodeFrame = frame;
                _decodesTaken = 0;
            }
            if (_decodesTaken >= decodesAFrame) return false;
            _decodesTaken++;
            return true;
        }

        int _bendFrame = -1, _bendAsked, _bendsTaken, _bendAskersLast = 1, _bendStart;

        public bool MimicMurmuration => mimicMurmuration && murmurationFields;
        public float MimicStepsPerSecond => mimicStepsPerSecond;
        public float MimicSeconds => mimicSeconds;

        System.Threading.Tasks.Task<ShapeshifterMurmuration.Bank> _bankTask;
        bool _bankFailReported;
        readonly Dictionary<string, System.Threading.Tasks.Task<ShapeshifterMurmuration.Field>> _fields = new();
        readonly List<string> _fieldOrder = new();
        /// <summary>The most built fields kept between swarms (a Giant's is up to about 56 MB while it is built).</summary>
        const int FieldsKept = 2;

        /// <summary>
        /// Starts reading the baked murmuration bank on a worker thread (it unpacks to about 13 MB, which took a frame-long
        /// hitch on the main thread at a cell's first converge). Called when a mimicking shapeshifter is born; repeat calls do
        /// nothing.
        /// </summary>
        public void WarmMurmurations()
        {
            if (_bankTask != null || !MimicMurmuration) return;
            var gz = murmurationFields.bytes;                 // TextAsset is main-thread only: copy here, unpack there
            _bankTask = System.Threading.Tasks.Task.Run(() => ShapeshifterMurmuration.Bank.Parse(gz));
        }

        /// <summary>The baked murmuration bank, or null without one or while it is still being read.</summary>
        public ShapeshifterMurmuration.Bank Murmurations
        {
            get
            {
                WarmMurmurations();
                if (_bankTask == null || !_bankTask.IsCompleted) return null;
                if (_bankTask.Status == System.Threading.Tasks.TaskStatus.RanToCompletion) return _bankTask.Result;
                if (!_bankFailReported)
                {
                    _bankFailReported = true;
                    CSDebug.LogError($"{name}: the murmuration bank does not read ({_bankTask.Exception?.GetBaseException().Message}); swarms converge on a point.");
                }
                return null;
            }
        }

        /// <summary>True when <paramref name="colonyKey"/> has a baked murmuration field.</summary>
        public bool HasMimic(string colonyKey) => MimicMurmuration && Murmurations != null && Murmurations.TryGet(colonyKey, out _);

        /// <summary>
        /// The colony's built murmuration field and recipe. The first ask starts building it on a worker thread (blur
        /// levels and local maxima, 0.2 to 2.5 s) and answers false; ask again each frame until it is ready. The last
        /// <see cref="FieldsKept"/> fields stay built for the next swarm. <paramref name="bodies"/>: the swarm's size, which
        /// picks a recipe learned for swarms that large where the colony has one (<see cref="ShapeshifterMurmuration.Bank.Entry.NewSettings"/>).
        /// </summary>
        public bool TryMimicField(string colonyKey, out ShapeshifterMurmuration.Field field, out ShapeshifterMurmuration.Settings settings,
                                  int bodies = 0)
        {
            field = null; settings = null;
            if (!HasMimic(colonyKey)) return false;
            Murmurations.TryGet(colonyKey, out var entry);
            if (!_fields.TryGetValue(colonyKey, out var task))
            {
                // never drop a build a swarm still waits on: dropping it restarts it next frame, and three colonies
                // converging at once would evict each other forever (endless worker builds, no mimic)
                for (int i = 0; _fieldOrder.Count >= FieldsKept && i < _fieldOrder.Count;)
                {
                    if (!_fields[_fieldOrder[i]].IsCompleted) { i++; continue; }
                    _fields.Remove(_fieldOrder[i]);
                    _fieldOrder.RemoveAt(i);
                }
                // the local maxima are read by any recipe of it with Rel (the plain one, or one for a larger swarm)
                bool localMax = entry.NewSettings().Rel > 0f || entry.NewSettings(int.MaxValue).Rel > 0f ||
                                entry.NewSettings(0, foldThinSpines).Rel > 0f;
                bool patrol = entry.UsesPatrol;
                task = System.Threading.Tasks.Task.Run(() =>
                {
                    var f = entry.NewField();
                    f.Build();
                    if (localMax) f.BuildLocalMax();
                    if (patrol) f.BuildParts();
                    return f;
                });
                _fields[colonyKey] = task;
                _fieldOrder.Add(colonyKey);
                return false;
            }
            if (!task.IsCompleted) return false;
            if (task.IsFaulted)
            {
                CSDebug.LogError($"{name}: the murmuration field of {colonyKey} did not build ({task.Exception?.GetBaseException().Message}).");
                return false;
            }
            field = task.Result;
            settings = entry.NewSettings(bodies, foldThinSpines);
            return true;
        }

        /// <summary>True when the field of <paramref name="colonyKey"/> failed to build (the swarm stops waiting for it).</summary>
        public bool MimicFailed(string colonyKey) => _fields.TryGetValue(colonyKey, out var t) && t.IsFaulted;

        /// <summary>A new ecology controller for a cell that grows flora, or null with the ecology off.</summary>
        public ShapeshifterEcology NewEcology() => ecology
            ? new ShapeshifterEcology(ecologyTuned20261224
                ? ShapeshifterEcology.Settings.Tuned20261224(ecologyTarget, ecologyStepsPerSecond)
                : new ShapeshifterEcology.Settings { Target = ecologyTarget, StepsPerSecond = ecologyStepsPerSecond })
            : null;

        public bool RagdollTurns => ragdollTurns;
        public bool FoldThinSpines => foldThinSpines;
        public float RagdollStiffness => ragdollStiffness;
        public float BendReach => bendReach;

        /// <summary>
        /// One of this frame's chain steps (<see cref="bendsAFrame"/>). The steps go round: each frame the window of
        /// askers allowed moves on by the budget, so with more bodies in reach than steps every body still bends in turn
        /// (it steps its owed time when its turn comes) instead of the same first few taking every step.
        /// </summary>
        public bool TakeBend()
        {
            int frame = Time.frameCount;
            if (frame != _bendFrame)
            {
                _bendFrame = frame;
                _bendAskersLast = Mathf.Max(_bendAsked, 1);
                _bendStart = (_bendStart + bendsAFrame) % _bendAskersLast;
                _bendAsked = 0;
                _bendsTaken = 0;
            }
            int turn = _bendAsked++;
            if (_bendsTaken >= bendsAFrame) return false;
            bool mine = _bendAskersLast <= bendsAFrame
                || ((turn - _bendStart) % _bendAskersLast + _bendAskersLast) % _bendAskersLast < bendsAFrame;
            if (mine) _bendsTaken++;
            return mine;
        }

        /// <summary>The rest skin of <paramref name="form"/> at a strand width into the caller's arrays: its vertices
        /// (VertexCount x 3) and every strand's centre line (strands x rings x 3), in the body's space (the ragdoll
        /// chain's rest).</summary>
        public void RestSkin(int form, float strandWidth, float[] positions, float[] centres)
        {
            var lib = Library;
            var f = lib.Forms[form];
            _genome.Decode(lib.Genomes, form * lib.Dim, f.Cx, f.Cy, f.Cz, f.Scale, positions, _normals, strandWidth, centres);
        }

        /// <summary>A body's own mesh shows the rest skin of <paramref name="form"/> (vertices and normals), ready to be
        /// bent with <see cref="UploadVertices"/>.</summary>
        public void ShowRest(Mesh mesh, int form, float strandWidth)
        {
            var lib = Library;
            var f = lib.Forms[form];
            _genome.Decode(lib.Genomes, form * lib.Dim, f.Cx, f.Cy, f.Cz, f.Scale, _positions, _normals, strandWidth);
            Upload(mesh, f.Cx, f.Cy, f.Cz, f.Scale);
        }

        /// <summary>How far toward the needle the folded form goes (the lab's GF): the whole way.</summary>
        public const float FoldShare = 1f;

        /// <summary>The fold levels a member is drawn at: 0 (its form) to this (its needle), evenly along the turning line.</summary>
        public const int FoldLevels = 4;

        readonly Dictionary<int, Mesh> _foldMeshes = new();
        readonly Dictionary<int, float[]> _foldVertices = new();
        readonly Dictionary<int, float[]> _foldGenomes = new();
        float[] _foldState;

        /// <summary>
        /// The shared skin of <paramref name="form"/> a share <paramref name="level"/> / <see cref="FoldLevels"/> along the
        /// turning line toward its needle (<see cref="ShapeshifterGenome.Fold"/>), at the form's own centre and scale, and
        /// its vertices in the body's space (a prism's seat rides them). Built once per form, level and width, inside the
        /// frame's decode budget: false while it waits for one. Never write to either.
        /// </summary>
        public bool TryFoldSkin(int form, int level, float strandWidth, out Mesh mesh, out float[] vertices)
        {
            mesh = null; vertices = null;
            var lib = Library;
            if (lib == null || form < 0 || form >= lib.Forms.Length || level <= 0) return false;
            level = Mathf.Min(level, FoldLevels);
            bool thin = strandWidth < 0.999f;
            int key = (form * (FoldLevels + 1) + level) * 2 + (thin ? 1 : 0);
            if (_foldMeshes.TryGetValue(key, out mesh) && mesh) { vertices = _foldVertices[key]; return true; }
            if (!TakeDecode()) return false;
            if (!_foldGenomes.TryGetValue(form, out var folded))
            {
                folded = new float[lib.Dim];
                _genome.Fold(lib.Genomes, form * lib.Dim, FoldShare, folded);
                _foldGenomes[form] = folded;
            }
            _foldState ??= new float[lib.Dim];
            _genome.Shift(lib.Genomes, form * lib.Dim, folded, 0, level / (float)FoldLevels, _foldState);
            var f = lib.Forms[form];
            _genome.Decode(_foldState, 0, f.Cx, f.Cy, f.Cz, f.Scale, _positions, _normals, thin ? spaceStrandWidth : 1f);
            mesh = NewSkin($"{f.Name} (fold {level})");
            Upload(mesh, f.Cx, f.Cy, f.Cz, f.Scale);
            mesh.UploadMeshData(false);
            vertices = (float[])_positions.Clone();
            _foldMeshes[key] = mesh;
            _foldVertices[key] = vertices;
            return true;
        }

        /// <summary>New vertices for a body's own mesh (a bend: the normals stay the rest skin's).</summary>
        public void UploadVertices(Mesh mesh, float[] positions)
        {
            for (int i = 0, k = 0; i < _v3.Length; i++, k += 3)
                _v3[i] = new Vector3(positions[k], positions[k + 1], positions[k + 2]);
            // keep Upload's padded box (three scales wide, holds the sway): recalculated tight bounds cull the bend at screen edges
            mesh.SetVertices(_v3, 0, _v3.Length, UnityEngine.Rendering.MeshUpdateFlags.DontRecalculateBounds);
        }

        /// <summary>What every colony member is made of, and which colony a swarm can become; null (logged once) when
        /// the table is missing or does not fit the library.</summary>
        public ShapeshifterRecipes Recipes
        {
            get
            {
                if (_recipes != null || _recipesFailed) return _recipes;
                var lib = Library;
                if (lib == null || !recipes)
                {
                    _recipesFailed = true;
                    CSDebug.LogError($"{name}: no recipe table is assigned (ShapeshifterRecipes.bytes); swarms cannot merge into colonies.");
                    return null;
                }
                try
                {
                    _recipes = ShapeshifterRecipes.Parse(recipes.bytes, lib);
                }
                catch (FormatException e)
                {
                    _recipesFailed = true;
                    CSDebug.LogError($"{name}: the recipe table does not fit the library ({e.Message}). Run unity_export.py.");
                }
                return _recipes;
            }
        }

        public Crystal OmniCrystal => omniCrystal;
        public GameObject SeedMembrane => seedMembrane;
        public GameObject SeedNucleus => seedNucleus;
        public float SeedCellRadius => seedCellRadius;

        /// <summary>The config a merged colony is born under.</summary>
        public FaunaConfigurationSO ColonyConfig => colonyConfig;

        /// <summary>The free shapeshifter's config for an element, or null.</summary>
        public FaunaConfigurationSO FreeConfig(Element element)
        {
            int i = (int)element - 1;
            return freeConfigs != null && i >= 0 && i < freeConfigs.Length ? freeConfigs[i] : null;
        }

        /// <summary>The decoder, shared: it holds scratch, so it is for the main thread only.</summary>
        public ShapeshifterGenome Genome => Library != null ? _genome : null;

        void OnDisable()
        {
            // meshes built at run time do not outlive the asset's session (domain reload off keeps statics and SO state)
            foreach (var meshes in new[] { _formMeshes, _thinMeshes })
                if (meshes != null)
                    for (int i = 0; i < meshes.Length; i++)
                        if (meshes[i]) DestroyMesh(meshes[i]);
            foreach (var m in _foldMeshes.Values) if (m) DestroyMesh(m);
            _foldMeshes.Clear();
            _foldVertices.Clear();
            _foldGenomes.Clear();
            _foldState = null;
            _library = null;
            _genome = null;
            _formMeshes = null;
            _thinMeshes = null;
            _speciesOfForm = null;
            _recipes = null;
            _bankTask = null;
            _bankFailReported = false;
            _fields.Clear();
            _fieldOrder.Clear();
            _recipesFailed = false;
        }

        static void DestroyMesh(Mesh mesh)
        {
            if (Application.isPlaying) Destroy(mesh);
            else DestroyImmediate(mesh);
        }

        /// <summary>The skin of <paramref name="form"/> at rest, in the body's own space, at a strand width of 1 or the
        /// Space width (<see cref="StrandWidth"/>). Shared: never write to it.</summary>
        public Mesh FormMesh(int form, float strandWidth = 1f)
        {
            var lib = Library;
            if (lib == null || form < 0 || form >= lib.Forms.Length) return null;
            bool thin = strandWidth < 0.999f;
            var cache = thin ? _thinMeshes : _formMeshes;
            if (cache[form]) return cache[form];
            var f = lib.Forms[form];
            var mesh = NewSkin(f.Name);
            _genome.Decode(lib.Genomes, form * lib.Dim, f.Cx, f.Cy, f.Cz, f.Scale, _positions, _normals, thin ? spaceStrandWidth : 1f);
            Upload(mesh, f.Cx, f.Cy, f.Cz, f.Scale);
            mesh.UploadMeshData(false);
            return cache[form] = mesh;
        }

        /// <summary>A skin mesh of a body's own, for a change (same topology as every form's, marked dynamic).</summary>
        public Mesh NewChangingSkin()
        {
            if (Library == null) return null;
            var mesh = NewSkin("Shapeshifter (changing)");
            mesh.MarkDynamic();
            return mesh;
        }

        Mesh NewSkin(string meshName)
        {
            var lib = _library;
            _triangles ??= _genome.BuildTriangles();
            if (_uvs == null)
            {
                var flat = _genome.BuildUvs();
                _uvs = new Vector2[lib.VertexCount];
                for (int i = 0; i < _uvs.Length; i++) _uvs[i] = new Vector2(flat[i * 2], flat[i * 2 + 1]);
                _tangents = new Vector4[lib.VertexCount];
                for (int i = 0; i < _tangents.Length; i++) _tangents[i] = new Vector4(1f, 0f, 0f, 1f);   // as every shipped spindle mesh
            }
            var mesh = new Mesh { name = meshName, hideFlags = HideFlags.DontSave };
            mesh.SetVertices(_v3);
            mesh.SetNormals(_n3);
            mesh.SetTangents(_tangents);
            mesh.SetUVs(0, _uvs);
            mesh.SetTriangles(_triangles, 0, false);
            return mesh;
        }

        /// <summary>
        /// Decode the state a share <paramref name="t"/> along the turning line between two genomes into
        /// <paramref name="mesh"/> (a body's own, from <see cref="NewChangingSkin"/>), placed at a centre and scale.
        /// </summary>
        public void DecodeInto(Mesh mesh, float[] genome, float cx, float cy, float cz, float scale, float strandWidth = 1f)
        {
            _genome.Decode(genome, 0, cx, cy, cz, scale, _positions, _normals, strandWidth);
            Upload(mesh, cx, cy, cz, scale);
        }

        /// <summary>The body-space place of a skin vertex in the skin decoded LAST (a prism's seat rides it).</summary>
        public Vector3 LastVertex(int vertex) => _v3[vertex];

        void Upload(Mesh mesh, float cx, float cy, float cz, float scale)
        {
            for (int i = 0, k = 0; i < _v3.Length; i++, k += 3)
            {
                _v3[i] = new Vector3(_positions[k], _positions[k + 1], _positions[k + 2]);
                _n3[i] = new Vector3(_normals[k], _normals[k + 1], _normals[k + 2]);
            }
            mesh.SetVertices(_v3);
            mesh.SetNormals(_n3);
            // a skin is about one unit long at scale 1, round its centre: a box three scales wide holds it and its sway
            mesh.bounds = new Bounds(new Vector3(cx, cy, cz), Vector3.one * (3f * scale));
        }

        /// <summary>The species config a shapeshifter of <paramref name="element"/> holding <paramref name="form"/>
        /// can be converted to, or null when that form is no fauna of the game (or its config is not authored).</summary>
        public FaunaConfigurationSO SpeciesFor(int form, Element element)
        {
            var lib = Library;
            if (lib == null || form < 0 || form >= lib.Forms.Length) return null;
            if (_speciesOfForm == null)
            {
                _speciesOfForm = new int[lib.Forms.Length];
                for (int i = 0; i < _speciesOfForm.Length; i++) _speciesOfForm[i] = -1;
                for (int s = 0; s < species.Count; s++)
                {
                    int at = lib.FindForm(species[s].Form);
                    if (at >= 0) _speciesOfForm[at] = s;
                }
            }
            int row = _speciesOfForm[form];
            return row < 0 ? null : species[row].For(element);
        }
    }
}
