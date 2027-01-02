using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Game;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace CosmicShore.Editor.SpawnCodex
{
    /// <summary>
    /// What the Spawn Point Codex knows about the open game-mode scene: its spawner, where the
    /// server would put each pilot, the crystals and the nucleus near them, and the checks that
    /// flag a bad start. Read-only over the scene; the window does every write.
    ///
    /// <para>The pose resolution mirrors <see cref="ServerPlayerVesselInitializer"/>'s
    /// <c>EnsureSpawnPosesReady</c> line for line: a mode controller that is an
    /// <see cref="IPlayerSpawnLine"/> wins, then the cell ring, then the authored transforms. The
    /// ring reads the nucleus the way <c>Cell.ExpectedNucleusWorldRadius</c> does at spawn time, which
    /// is 0 for a cell with more than one config, and falls back to the authored points when there
    /// is also no radius floor. That fallback is the case this tool exists to make visible.</para>
    ///
    /// <para>The web twin is the Spawn Point Codex artifact; both read and write the same JSON
    /// (<see cref="CodexFile"/>), so an edit made on either side can be applied on the other.</para>
    /// </summary>
    public sealed class SpawnCodexModel
    {
        public const float NearDistance = 160f;
        public static readonly float ConeCos = Mathf.Cos(32f * Mathf.Deg2Rad);

        public enum Source { None, Authored, CellRing, StartLine }

        public Scene Scene;
        public ServerPlayerVesselInitializer Initializer;
        public SerializedObject InitSO;
        public MiniGameControllerBase Controller;
        public Cell Cell;
        public CrystalManager Crystals;
        public SO_ArcadeGame Card;
        public Source Kind;
        public readonly List<Transform> Points = new();
        public readonly List<CellConfigDataSO> Configs = new();
        public int ChoiceOption;
        public float NucleusScale = 1f;

        public string ModeName => Card ? Card.Mode.ToString() : Scene.name;
        public string DisplayName => Card && !string.IsNullOrEmpty(Card.DisplayName) ? Card.DisplayName : Scene.name;

        public static SpawnCodexModel Read(Scene scene)
        {
            var m = new SpawnCodexModel { Scene = scene };
            if (!scene.IsValid() || !scene.isLoaded) return m;

            foreach (var root in scene.GetRootGameObjects())
            {
                if (!m.Initializer) m.Initializer = root.GetComponentInChildren<ServerPlayerVesselInitializer>(true);
                if (!m.Controller) m.Controller = root.GetComponentInChildren<MiniGameControllerBase>(true);
                if (!m.Cell) m.Cell = root.GetComponentInChildren<Cell>(true);
                if (!m.Crystals) m.Crystals = root.GetComponentInChildren<CrystalManager>(true);
            }

            if (m.Initializer)
            {
                m.InitSO = new SerializedObject(m.Initializer);
                var pts = m.InitSO.FindProperty("playerSpawnPoints");
                for (int i = 0; pts != null && i < pts.arraySize; i++)
                    m.Points.Add(pts.GetArrayElementAtIndex(i).objectReferenceValue as Transform);
            }

            if (m.Cell)
            {
                var cso = new SerializedObject(m.Cell);
                var list = cso.FindProperty("CellConfigs");
                for (int i = 0; list != null && i < list.arraySize; i++)
                    if (list.GetArrayElementAtIndex(i).objectReferenceValue is CellConfigDataSO c) m.Configs.Add(c);
                // A freestyle scene's Cell names a catalog instead of listing configs (Cell.ConfigList.cs).
                var catalog = cso.FindProperty("cellCatalog")?.objectReferenceValue as CellCatalogSO;
                for (int i = 0; catalog && i < catalog.Count; i++)
                {
                    var listed = catalog.ConfigAt(i);
                    if (listed) m.Configs.Add(listed);
                }
                m.ChoiceOption = cso.FindProperty("cellTypeChoiceOptions")?.enumValueIndex ?? 0;
                m.NucleusScale = cso.FindProperty("nucleusScaleMultiplier")?.floatValue ?? 1f;
            }

            m.Card = FindCard(scene.name);
            m.Kind = !m.Initializer ? Source.None
                : m.Controller is IPlayerSpawnLine ? Source.StartLine
                : m.Bool("arrangeSpawnPointsAroundCell") ? Source.CellRing
                : Source.Authored;
            return m;
        }

        static SO_ArcadeGame FindCard(string sceneName)
        {
            foreach (var guid in AssetDatabase.FindAssets("t:SO_ArcadeGame"))
            {
                var card = AssetDatabase.LoadAssetAtPath<SO_ArcadeGame>(AssetDatabase.GUIDToAssetPath(guid));
                if (card && card.SceneName == sceneName) return card;
            }
            return null;
        }

        // ── the initializer's ring fields ───────────────────────────────────────

        public bool Bool(string field) => InitSO?.FindProperty(field)?.boolValue ?? false;
        public float Float(string field) => InitSO?.FindProperty(field)?.floatValue ?? 0f;
        public int Formation => InitSO?.FindProperty("spawnFormation")?.enumValueIndex ?? 0;

        public List<float> FloorByIntensity
        {
            get
            {
                var l = new List<float>();
                var p = InitSO?.FindProperty("spawnRingRadiusFloorByIntensity");
                for (int i = 0; p != null && i < p.arraySize; i++) l.Add(p.GetArrayElementAtIndex(i).floatValue);
                return l;
            }
        }

        public float FloorAt(int intensity)
        {
            var l = FloorByIntensity;
            float scalar = Float("spawnRingRadiusFloor");
            if (l.Count == 0) return scalar;
            float v = l[Mathf.Clamp(intensity - 1, 0, l.Count - 1)];
            return v > 0f ? v : scalar;
        }

        // ── the cell ────────────────────────────────────────────────────────────

        public Vector3 CellCentre => Cell ? Cell.transform.position : Vector3.zero;

        /// <summary>The config a match at <paramref name="intensity"/> latches: by intensity for an
        /// IntensityWise cell, otherwise the first (a Random cell rolls, so this is one example).</summary>
        public CellConfigDataSO ConfigAt(int intensity) =>
            Configs.Count == 0 ? null
            : ChoiceOption == 1 ? Configs[Mathf.Clamp(intensity - 1, 0, Configs.Count - 1)]
            : Configs[0];

        public bool ConfigRolls => Configs.Count > 1 && ChoiceOption != 1;

        /// <summary>The nucleus radius the match really has at <paramref name="intensity"/>.</summary>
        public float NucleusAt(int intensity)
        {
            var c = ConfigAt(intensity);
            return c ? Cell.MeasureNucleusRadius(c) * NucleusScale : 0f;
        }

        /// <summary>What <c>Cell.ExpectedNucleusWorldRadius</c> answers while pilots spawn: only a
        /// single-config cell is knowable then.</summary>
        public float NucleusAtSpawn(int intensity) => Configs.Count == 1 ? NucleusAt(intensity) : 0f;

        public float MembraneAt(int intensity)
        {
            var c = ConfigAt(intensity);
            if (!c || !c.MembranePrefab) return 0f;
            if (c.MembranePrefab.TryGetComponent<CapsuleMembrane>(out var cap))
            {
                var r = new SerializedObject(cap).FindProperty("radius");
                if (r != null && r.floatValue > 0f) return r.floatValue;
            }
            return c.MembranePrefab.transform.localScale.x;
        }

        // ── crystals ────────────────────────────────────────────────────────────

        public float Jitter => Crystals ? new SerializedObject(Crystals).FindProperty("anchorJitterRadius")?.floatValue ?? 35f : 0f;

        public List<Vector3> AnchorsAt(int intensity)
        {
            var list = new List<Vector3>();
            if (!Crystals) return list;
            var sets = new SerializedObject(Crystals).FindProperty("listOfCrystalPositions");
            if (sets == null || sets.arraySize == 0) return list;
            var set = sets.GetArrayElementAtIndex(Mathf.Clamp(intensity - 1, 0, sets.arraySize - 1)).FindPropertyRelative("positions");
            for (int i = 0; set != null && i < set.arraySize; i++) list.Add(set.GetArrayElementAtIndex(i).vector3Value);
            return list;
        }

        /// <summary>Anchorless crystals respawn in a ball: the nucleus, or noNucleusSpawnRadius.</summary>
        public float CrystalZoneAt(int intensity)
        {
            if (!Crystals || AnchorsAt(intensity).Count > 0) return 0f;
            float n = NucleusAt(intensity);
            if (n > 0f) return n;
            return new SerializedObject(Crystals).FindProperty("noNucleusSpawnRadius")?.floatValue ?? 0f;
        }

        // ── where pilots start ──────────────────────────────────────────────────

        public struct Seat
        {
            public int Slot;
            public string Name;
            public Pose Pose;
            public Transform Authored; // null for a computed ring seat
        }

        public sealed class Resolution
        {
            public readonly List<Seat> Seats = new();
            public string Why = "";
            public bool FellBack;
            public float RingRadius;
        }

        public Resolution Resolve(int intensity, int players)
        {
            var r = new Resolution();
            players = Mathf.Max(1, players);

            void Authored()
            {
                for (int i = 0; i < Points.Count; i++)
                    if (Points[i]) r.Seats.Add(new Seat { Slot = i, Name = Points[i].name, Authored = Points[i],
                        Pose = new Pose(Points[i].position, Points[i].rotation) });
            }

            switch (Kind)
            {
                case Source.None:
                    r.Why = "No ServerPlayerVesselInitializer in this scene.";
                    return r;
                case Source.StartLine:
                    Authored();
                    r.Why = $"{Controller.GetType().Name} builds its start line from the course while the match runs " +
                            "(a ring behind the first gate). The seats shown are the scene's fallback points; " +
                            "press Play to see the real line.";
                    return r;
                case Source.CellRing:
                {
                    float nuc = NucleusAtSpawn(intensity), floor = FloorAt(intensity);
                    if (nuc <= 0f && floor <= 0f)
                    {
                        Authored();
                        r.FellBack = true;
                        r.Why = $"Ring is on, but this cell has {Configs.Count} configs, so the nucleus reads 0 when pilots " +
                                "spawn and no radius floor is set: the server uses the scene points below. " +
                                "'Set ring floor from the nucleus' fixes it.";
                        return r;
                    }
                    float radius = Mathf.Max(nuc + Float("spawnDistanceOutsideNucleus"), floor);
                    var poses = CellSpawnFormation.Build(players, CellCentre, radius, (CellSpawnFormation.Formation)Formation);
                    for (int i = 0; i < poses.Length; i++) r.Seats.Add(new Seat { Slot = i, Name = $"ring {i + 1}", Pose = poses[i] });
                    r.RingRadius = radius;
                    r.Why = $"Ring radius max(nucleus {nuc:0} + {Float("spawnDistanceOutsideNucleus"):0}, floor {floor:0}) = {radius:0}u, " +
                            $"{(CellSpawnFormation.Formation)Formation}.";
                    return r;
                }
                default:
                    Authored();
                    r.Why = "Authored transforms in the scene, used as placed. Seats are handed out at random.";
                    return r;
            }
        }

        // ── the checks ──────────────────────────────────────────────────────────

        public struct Issue
        {
            public bool Bad;
            public string Text;
        }

        public List<Issue> Check(Pose seat, Vector3 chaseOffset, int intensity, IReadOnlyList<Vector3> liveCrystals = null)
        {
            var list = new List<Issue>();
            Vector3 p = seat.position, f = seat.rotation * Vector3.forward;

            void Ahead(Vector3 c, float radius, string what)
            {
                Vector3 d = c - p;
                float L = d.magnitude, surf = Mathf.Max(0f, L - radius), cos = L > 1e-3f ? Vector3.Dot(d, f) / L : 1f;
                if (surf < NearDistance && cos > ConeCos)
                    list.Add(new Issue { Bad = true, Text = $"{what} {L:0}u straight ahead: it fills the camera at the start." });
            }

            var anchors = AnchorsAt(intensity);
            for (int i = 0; i < anchors.Count; i++) Ahead(anchors[i], Jitter, $"Crystal anchor {i + 1} (±{Jitter:0}u)");
            if (liveCrystals != null)
                for (int i = 0; i < liveCrystals.Count; i++) Ahead(liveCrystals[i], 0f, "A live crystal");

            float zone = CrystalZoneAt(intensity), nuc = NucleusAt(intensity), mem = MembraneAt(intensity);
            float fromCentre = Vector3.Distance(p, CellCentre);
            if (zone > 0f)
            {
                if (fromCentre < zone)
                    list.Add(new Issue { Bad = true, Text = $"Inside the crystal zone (radius {zone:0}u): a crystal can appear on the nose." });
                else
                {
                    Vector3 d = CellCentre - p;
                    if (fromCentre - zone < NearDistance && Vector3.Dot(d.normalized, f) > ConeCos)
                        list.Add(new Issue { Text = $"Faces the crystal zone {fromCentre - zone:0}u away." });
                }
            }
            if (nuc > 0f && fromCentre < nuc && zone <= 0f)
                list.Add(new Issue { Bad = true, Text = $"Inside the nucleus ({fromCentre:0}u from centre, nucleus {nuc:0}u)." });
            if (mem > 0f && fromCentre > mem)
                list.Add(new Issue { Bad = true, Text = $"Outside the membrane ({fromCentre:0}u, membrane {mem:0}u)." });
            Vector3 cam = p + seat.rotation * chaseOffset;
            if (nuc > 0f && Vector3.Distance(cam, CellCentre) < nuc && fromCentre >= nuc)
                list.Add(new Issue { Text = "The chase camera starts inside the nucleus." });
            return list;
        }

        public static string GitHead()
        {
            try
            {
                var psi = new System.Diagnostics.ProcessStartInfo("git", "rev-parse --short HEAD")
                    { RedirectStandardOutput = true, UseShellExecute = false, CreateNoWindow = true };
                using var proc = System.Diagnostics.Process.Start(psi);
                string s = proc?.StandardOutput.ReadToEnd().Trim() ?? "";
                proc?.WaitForExit(2000);
                return s;
            }
            catch (Exception) { return ""; }
        }

        public static string FileIdOf(UnityEngine.Object o) =>
            o ? GlobalObjectId.GetGlobalObjectIdSlow(o).targetObjectId.ToString() : null;

        public static float[] P(Vector3 v) => new[] { R(v.x), R(v.y), R(v.z) };
        public static float[] Q(Quaternion q) => new[] { (float)Math.Round(q.x, 5), (float)Math.Round(q.y, 5), (float)Math.Round(q.z, 5), (float)Math.Round(q.w, 5) };
        public static Vector3 V(float[] a) => a is { Length: >= 3 } ? new Vector3(a[0], a[1], a[2]) : Vector3.zero;
        public static Quaternion Qt(float[] a) => a is { Length: >= 4 } ? new Quaternion(a[0], a[1], a[2], a[3]).normalized : Quaternion.identity;
        static float R(float f) => (float)Math.Round(f, 3);

        public static IEnumerable<CameraSettingsSO> CameraSettings() =>
            AssetDatabase.FindAssets("t:CameraSettingsSO")
                .Select(g => AssetDatabase.LoadAssetAtPath<CameraSettingsSO>(AssetDatabase.GUIDToAssetPath(g)))
                .Where(c => c && c.name.EndsWith("CameraSettingsSO"))
                .OrderBy(c => c.name);
    }

    // ── the JSON both the window and the web codex read and write ─────────────────────────────

    [Serializable] public class CodexFile
    {
        public string codex = "spawn-point-codex";
        public int version = 1;
        public string readFromCommit;
        public string exportedAt;
        public string exportedFrom = "unity";
        public string coordinateSpace = "Unity world, left-handed, quaternion [x,y,z,w]";
        public List<CodexMode> modes = new();
    }

    [Serializable] public class CodexMode
    {
        public string mode;
        public string name;
        public string scene;
        public string source;
        public string note;
        public List<CodexSeat> seats = new();
        public CodexRing ring;
        public List<CodexFlag> flags = new();
    }

    [Serializable] public class CodexPose { public float[] p; public float[] q; }

    [Serializable] public class CodexSeat
    {
        public int slot;
        public string name;
        public string fileID;
        public string parent;
        public CodexPose from;
        public CodexPose to;
    }

    [Serializable] public class CodexRingFields
    {
        public bool on;
        public float distanceOutsideNucleus;
        public float floor;
        public float[] floorByIntensity;
        public int formation;
    }

    [Serializable] public class CodexRing
    {
        public CodexRingFields from;
        public CodexRingFields to;
        public bool turnRingOff;
    }

    [Serializable] public class CodexFlag
    {
        public int seat;
        public int slot;
        public int intensity;
        public int players;
        public string note;
        public CodexPose pose;
        public string[] autoChecks;
        public string at;
        public bool captured; // true when the pose came from a vessel flown in Play mode
    }
}
