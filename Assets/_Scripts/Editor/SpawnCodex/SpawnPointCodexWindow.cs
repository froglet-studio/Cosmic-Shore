using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using CosmicShore.Editor.Froglet;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace CosmicShore.Editor.SpawnCodex
{
    /// <summary>
    /// FrogletTools &gt; Game Modes &gt; Spawn Point Codex - see, judge and set where pilots start in
    /// the open game-mode scene, in the editor and in Play mode, and hand the result to Claude as
    /// JSON.
    ///
    /// <list type="bullet">
    /// <item><b>Edit mode</b>: every seat the server would use at the chosen intensity and player
    /// count is drawn in the Scene view with its facing, the crystal anchors (or the crystal zone),
    /// the nucleus and the membrane. Seats that start with a crystal in the face, inside the
    /// nucleus or outside the membrane are flagged. A scene-point seat has move and rotate handles;
    /// "Look through seat" puts the Scene view where that vessel's chase camera starts.</item>
    /// <item><b>Play mode</b>: the poses the server really handed out (<c>GameDataSO.SpawnPoses</c>),
    /// your own vessel's pose with the same checks against the live crystals, "Capture my vessel as
    /// seat N" to set a seat by flying there, and "Fly to seat N" to try a seat. Captures survive
    /// leaving Play mode and are applied to the scene with one button.</item>
    /// <item><b>JSON</b>: Export writes <c>Docs/SpawnCodex/&lt;Scene&gt;.json</c> (and copies it), in the
    /// same schema as the web Spawn Point Codex artifact; Import applies a file exported from either.
    /// The file is recorded for Validate &amp; Push, so pushing it is how Claude receives it.</item>
    /// </list>
    ///
    /// Spawn rules it reads, never changes on its own: <see cref="ServerPlayerVesselInitializer"/>,
    /// <see cref="CellSpawnFormation"/>, <see cref="IPlayerSpawnLine"/>.
    /// </summary>
    public class SpawnPointCodexWindow : EditorWindow
    {
        const string ToolName = "Spawn Point Codex";
        const string ExportFolder = "Docs/SpawnCodex";
        const string PendingKey = "SpawnPointCodex.Pending";

        static readonly Color[] SeatColours =
        {
            new(0.07f, 1f, 0.95f), new(1f, 0f, 0.98f), new(1f, 0.65f, 0f), new(0f, 0.83f, 1f),
            new(0.6f, 1f, 0.5f), new(0.78f, 0.49f, 1f),
        };

        static readonly FrogletToolShipContext Ship = new FrogletToolShipContext(ToolName)
        {
            CommitType = "feat",
            CommitScope = "spawns",
            CommitSubject = _ => "feat(spawns): spawn seats set in the Spawn Point Codex",
        };

        SpawnCodexModel _m;
        int _intensity = 2, _players = 4, _seat, _camIndex = -1;
        string _flagNote = "", _modeNote = "";
        Vector2 _scroll;
        CameraSettingsSO[] _cams = Array.Empty<CameraSettingsSO>();
        string[] _camNames = Array.Empty<string>();
        readonly Dictionary<Transform, Pose> _baseline = new();
        CodexFile _pending = new();
        string _status = "";

        [MenuItem("FrogletTools/Game Modes/Spawn Point Codex", false, 162)]
        [FrogletTool(FrogletToolCategory.GameModes, Importance = 4,
            Description = "See every start seat of the open mode, flag the bad ones, move them in the editor or by flying there, and export JSON for Claude.")]
        static void Open()
        {
            var w = GetWindow<SpawnPointCodexWindow>(ToolName);
            w.minSize = new Vector2(380, 480);
            w.Show();
        }

        void OnEnable()
        {
            SceneView.duringSceneGui += OnSceneGUI;
            EditorSceneManager.activeSceneChangedInEditMode += OnSceneChanged;
            EditorApplication.playModeStateChanged += OnPlayMode;
            LoadPending();
            Refresh();
        }

        void OnDisable()
        {
            SceneView.duringSceneGui -= OnSceneGUI;
            EditorSceneManager.activeSceneChangedInEditMode -= OnSceneChanged;
            EditorApplication.playModeStateChanged -= OnPlayMode;
        }

        void OnSceneChanged(Scene a, Scene b) => Refresh();
        void OnPlayMode(PlayModeStateChange s) { if (s is PlayModeStateChange.EnteredEditMode or PlayModeStateChange.EnteredPlayMode) Refresh(); }

        void Refresh()
        {
            _m = SpawnCodexModel.Read(FindModeScene());
            _cams = SpawnCodexModel.CameraSettings().ToArray();
            _camNames = _cams.Select(c => c.name.Replace("CameraSettingsSO", "")).ToArray();
            if (_camIndex < 0 || _camIndex >= _cams.Length)
            {
                string want = _m.Card && _m.Card.Vessels is { Count: > 0 } && _m.Card.Vessels[0]
                    ? _m.Card.Vessels[0].Class.ToString() : "Squirrel";
                _camIndex = Mathf.Max(0, Array.FindIndex(_camNames, n => n == want));
            }
            _baseline.Clear();
            foreach (var t in _m.Points) if (t) _baseline[t] = new Pose(t.position, t.rotation);
            _modeNote = Pending()?.note ?? "";
            if (Application.isPlaying && GameData() is { } gd)
            {
                if (gd.SelectedIntensity != null && gd.SelectedIntensity.Value > 0) _intensity = gd.SelectedIntensity.Value;
                if (gd.SelectedPlayerCount != null && gd.SelectedPlayerCount.Value > 0) _players = gd.SelectedPlayerCount.Value;
            }
            Repaint();
            SceneView.RepaintAll();
        }

        /// <summary>The loaded scene that holds a spawner - a game scene opened additively next to
        /// the bootstrap is still found.</summary>
        static Scene FindModeScene()
        {
            for (int i = 0; i < SceneManager.sceneCount; i++)
            {
                var s = SceneManager.GetSceneAt(i);
                if (!s.isLoaded) continue;
                foreach (var root in s.GetRootGameObjects())
                    if (root.GetComponentInChildren<ServerPlayerVesselInitializer>(true)) return s;
            }
            return SceneManager.GetActiveScene();
        }

        static GameDataSO GameData()
        {
            var guid = AssetDatabase.FindAssets("t:GameDataSO").FirstOrDefault();
            return guid == null ? null : AssetDatabase.LoadAssetAtPath<GameDataSO>(AssetDatabase.GUIDToAssetPath(guid));
        }

        Vector3 ChaseOffset => _cams.Length > 0 && _cams[_camIndex] ? _cams[_camIndex].followOffset : new Vector3(0, 10, -20);

        // ── GUI ─────────────────────────────────────────────────────────────────

        void OnGUI()
        {
            FrogletEditorPalette.Banner(ToolName, "Where pilots start, what their camera sees, and the fix.", FrogletEditorPalette.Info);
            if (_m == null || !_m.Initializer)
            {
                EditorGUILayout.HelpBox("Open a game-mode scene (one with a ServerPlayerVesselInitializer).", MessageType.Info);
                if (GUILayout.Button("Look again")) Refresh();
                return;
            }

            _scroll = EditorGUILayout.BeginScrollView(_scroll);
            DrawHeader();
            var res = _m.Resolve(_intensity, _players);
            if (_seat >= res.Seats.Count) _seat = 0;
            DrawSeats(res);
            if (Application.isPlaying) DrawPlay(res);
            else DrawEdit(res);
            DrawJson();
            EditorGUILayout.EndScrollView();
            FrogletToolShipPanel.Draw(Ship, this);
        }

        void DrawHeader()
        {
            GUILayout.Label($"{_m.DisplayName}  ({_m.Scene.name})", FrogletEditorPalette.Title);
            var cfg = _m.ConfigAt(_intensity);
            GUILayout.Label(
                $"Source: {_m.Kind}   Cell: {(cfg ? cfg.name : "none")} ({_m.Configs.Count} config{(_m.Configs.Count == 1 ? "" : "s")}" +
                $"{(_m.ConfigRolls ? ", rolled at random" : "")}), nucleus {_m.NucleusAt(_intensity):0}u, membrane {_m.MembraneAt(_intensity):0}u",
                FrogletEditorPalette.CardBodyWrapped);
            var anchors = _m.AnchorsAt(_intensity);
            GUILayout.Label(!_m.Crystals ? "Crystals: no CrystalManager in the scene."
                : anchors.Count > 0 ? $"Crystals: {anchors.Count} anchors at I{_intensity}, ±{_m.Jitter:0}u jitter."
                : $"Crystals: random in a ball of {_m.CrystalZoneAt(_intensity):0}u around the cell.", FrogletEditorPalette.CardBodyWrapped);

            using (new EditorGUILayout.HorizontalScope())
            {
                GUILayout.Label("Intensity", GUILayout.Width(60));
                _intensity = GUILayout.Toolbar(_intensity - 1, new[] { "I1", "I2", "I3", "I4" }) + 1;
            }
            using (new EditorGUILayout.HorizontalScope())
            {
                GUILayout.Label("Players", GUILayout.Width(60));
                _players = GUILayout.Toolbar(_players - 1, new[] { "1", "2", "3", "4" }) + 1;
            }
            if (_cams.Length > 0)
                _camIndex = EditorGUILayout.Popup(new GUIContent("Chase camera", "Which vessel's CameraSettingsSO followOffset the spawn camera uses."), _camIndex, _camNames);
            if (GUI.changed) SceneView.RepaintAll();
        }

        void DrawSeats(SpawnCodexModel.Resolution res)
        {
            FrogletEditorPalette.HorizontalRule();
            GUILayout.Label(Application.isPlaying ? "Seats in the scene (the server's real poses are below)" : $"Seats at I{_intensity}, {_players} players", FrogletEditorPalette.SectionHeader);
            EditorGUILayout.HelpBox(res.Why, res.FellBack ? MessageType.Warning : MessageType.None);
            for (int i = 0; i < res.Seats.Count; i++)
            {
                var s = res.Seats[i];
                var issues = _m.Check(s.Pose, ChaseOffset, _intensity);
                using (new EditorGUILayout.HorizontalScope())
                {
                    var prev = GUI.color;
                    GUI.color = SeatColours[i % SeatColours.Length];
                    if (GUILayout.Toggle(_seat == i, $" {i + 1}", "Button", GUILayout.Width(36))) _seat = i;
                    GUI.color = prev;
                    var e = s.Pose.rotation.eulerAngles;
                    GUILayout.Label($"{s.Name}   ({s.Pose.position.x:0}, {s.Pose.position.y:0}, {s.Pose.position.z:0})  yaw {e.y:0}  pitch {-Mathf.DeltaAngle(0, e.x):0}" +
                                    (s.Authored && Moved(s.Authored) ? "   moved" : ""), FrogletEditorPalette.CardBody);
                }
                foreach (var iss in issues)
                    EditorGUILayout.HelpBox(iss.Text, iss.Bad ? MessageType.Error : MessageType.Warning);
            }
        }

        bool Moved(Transform t) => _baseline.TryGetValue(t, out var b) &&
                                   (Vector3.Distance(b.position, t.position) > 0.01f || Quaternion.Angle(b.rotation, t.rotation) > 0.1f);

        void DrawEdit(SpawnCodexModel.Resolution res)
        {
            FrogletEditorPalette.HorizontalRule();
            if (res.Seats.Count > 0)
            {
                var s = res.Seats[_seat];
                GUILayout.Label($"Seat {_seat + 1}", FrogletEditorPalette.SectionHeader);
                using (new EditorGUILayout.HorizontalScope())
                {
                    if (GUILayout.Button("Look through seat camera")) LookThrough(s.Pose);
                    if (s.Authored && GUILayout.Button("Select transform")) Selection.activeTransform = s.Authored;
                }
                if (s.Authored)
                {
                    using (new EditorGUILayout.HorizontalScope())
                    {
                        if (GUILayout.Button("Aim at cell centre")) SetSeat(s.Authored, s.Authored.position, Quaternion.LookRotation(_m.CellCentre - s.Authored.position, Vector3.up));
                        if (GUILayout.Button("Turn away from crystals")) TurnAway(s.Authored);
                        if (Moved(s.Authored) && GUILayout.Button("Reset")) SetSeat(s.Authored, _baseline[s.Authored].position, _baseline[s.Authored].rotation);
                    }
                    EditorGUILayout.HelpBox("Drag the seat with the handles in the Scene view, or fly there in Play mode and capture it.", MessageType.None);
                }
                FlagRow(s.Pose, _seat, s.Slot, captured: false);
            }

            if (_m.Kind == SpawnCodexModel.Source.CellRing || _m.Bool("arrangeSpawnPointsAroundCell"))
            {
                FrogletEditorPalette.HorizontalRule();
                GUILayout.Label("Ring settings (ServerPlayerVesselInitializer)", FrogletEditorPalette.SectionHeader);
                _m.InitSO.Update();
                EditorGUI.BeginChangeCheck();
                foreach (var f in new[] { "arrangeSpawnPointsAroundCell", "spawnDistanceOutsideNucleus", "spawnRingRadiusFloor", "spawnRingRadiusFloorByIntensity", "spawnFormation" })
                    EditorGUILayout.PropertyField(_m.InitSO.FindProperty(f), true);
                if (EditorGUI.EndChangeCheck()) { _m.InitSO.ApplyModifiedProperties(); Dirty(); }

                using (new EditorGUILayout.HorizontalScope())
                {
                    if (GUILayout.Button(new GUIContent("Set ring floor from the nucleus",
                            "Fills Spawn Ring Radius Floor By Intensity with each intensity's real nucleus + Spawn Distance Outside Nucleus, so the ring is built even when the cell has several configs.")))
                        FloorFromNucleus();
                    if (GUILayout.Button(new GUIContent("Bake ring into scene points", "Writes the ring seats onto the scene's spawn transforms and turns the ring off, so you can move each seat by hand.")))
                        BakeRing(res);
                }
            }
        }

        void DrawPlay(SpawnCodexModel.Resolution res)
        {
            var gd = GameData();
            FrogletEditorPalette.HorizontalRule();
            GUILayout.Label("Play mode", FrogletEditorPalette.SectionHeader);
            var live = LiveCrystals(out _);
            if (gd != null && gd.SpawnPoses is { Length: > 0 })
            {
                GUILayout.Label($"The server handed out these {gd.SpawnPoses.Length} poses:", FrogletEditorPalette.CardBody);
                for (int i = 0; i < gd.SpawnPoses.Length; i++)
                {
                    var p = gd.SpawnPoses[i];
                    GUILayout.Label($"  {i + 1}: ({p.position.x:0}, {p.position.y:0}, {p.position.z:0}), {Vector3.Distance(p.position, _m.CellCentre):0}u from the cell centre", FrogletEditorPalette.CardBody);
                    foreach (var iss in _m.Check(p, ChaseOffset, _intensity, live))
                        EditorGUILayout.HelpBox(iss.Text, iss.Bad ? MessageType.Error : MessageType.Warning);
                }
            }

            var vessel = gd?.LocalPlayer?.Vessel?.Transform;
            if (!vessel)
            {
                EditorGUILayout.HelpBox("Your vessel has not spawned yet.", MessageType.Info);
                return;
            }
            var here = new Pose(vessel.position, vessel.rotation);
            GUILayout.Label($"Your vessel: ({here.position.x:0}, {here.position.y:0}, {here.position.z:0})", FrogletEditorPalette.CardBody);
            foreach (var iss in _m.Check(here, ChaseOffset, _intensity, live))
                EditorGUILayout.HelpBox(iss.Text, iss.Bad ? MessageType.Error : MessageType.Warning);

            int seats = Mathf.Max(_m.Points.Count, 1);
            using (new EditorGUILayout.HorizontalScope())
            {
                GUILayout.Label("Seat", GUILayout.Width(36));
                _seat = GUILayout.Toolbar(Mathf.Clamp(_seat, 0, seats - 1), Enumerable.Range(1, seats).Select(i => i.ToString()).ToArray());
            }
            using (new EditorGUILayout.HorizontalScope())
            {
                if (FrogletEditorPalette.ColorButton($"Capture my vessel as seat {_seat + 1}", FrogletEditorPalette.Ok, 220f)) Capture(here, _seat);
                if (_seat < res.Seats.Count && GUILayout.Button($"Fly to seat {_seat + 1}"))
                    gd.LocalPlayer.SetPoseOfVessel(res.Seats[_seat].Pose);
            }
            if (gd.SpawnPoses is { Length: > 0 } && GUILayout.Button($"Fly to the server's pose {Mathf.Min(_seat, gd.SpawnPoses.Length - 1) + 1}"))
                gd.LocalPlayer.SetPoseOfVessel(gd.SpawnPoses[Mathf.Min(_seat, gd.SpawnPoses.Length - 1)]);
            FlagRow(here, _seat, _seat, captured: true);
            EditorGUILayout.HelpBox("Captures and flags are kept when you stop playing; apply them to the scene or export them from Edit mode.", MessageType.None);
        }

        void FlagRow(Pose pose, int seat, int slot, bool captured)
        {
            _flagNote = EditorGUILayout.TextField(new GUIContent("Flag note", "What is wrong with this start? e.g. spawns right before a crystal"), _flagNote);
            if (GUILayout.Button(captured ? "Flag where my vessel is" : $"Flag seat {seat + 1}"))
            {
                var m = Pending(create: true);
                m.flags.Add(new CodexFlag
                {
                    seat = seat + 1, slot = slot, intensity = _intensity, players = _players, note = _flagNote.Trim(),
                    pose = new CodexPose { p = SpawnCodexModel.P(pose.position), q = SpawnCodexModel.Q(pose.rotation) },
                    autoChecks = _m.Check(pose, ChaseOffset, _intensity).Select(x => x.Text).ToArray(),
                    at = DateTime.UtcNow.ToString("o"), captured = captured,
                });
                _flagNote = "";
                SavePending();
            }
            var mine = Pending()?.flags;
            if (mine is { Count: > 0 })
            {
                GUILayout.Label($"{mine.Count} flag(s) waiting to export:", FrogletEditorPalette.CardBody);
                foreach (var f in mine) GUILayout.Label($"  seat {f.seat}, I{f.intensity}: {(string.IsNullOrEmpty(f.note) ? "(no note)" : f.note)}", FrogletEditorPalette.CardBodyWrapped);
            }
        }

        void DrawJson()
        {
            FrogletEditorPalette.HorizontalRule();
            GUILayout.Label("Send to Claude", FrogletEditorPalette.SectionHeader);
            var pm = Pending();
            int captures = pm?.seats.Count ?? 0;
            if (captures > 0 && !Application.isPlaying)
                if (FrogletEditorPalette.ColorButton($"Apply {captures} captured seat(s) to the scene", FrogletEditorPalette.Ok, 260f)) ApplyCaptures();
            EditorGUI.BeginChangeCheck();
            _modeNote = EditorGUILayout.TextField(new GUIContent("Note for Claude"), _modeNote);
            if (EditorGUI.EndChangeCheck()) { Pending(create: true).note = _modeNote; SavePending(); }
            using (new EditorGUILayout.HorizontalScope())
            {
                if (FrogletEditorPalette.ColorButton("Export JSON", FrogletEditorPalette.Info, 120f)) Export();
                if (GUILayout.Button("Import JSON")) Import();
                if (pm != null && GUILayout.Button("Clear flags and captures")) { _pending.modes.Remove(pm); _modeNote = ""; SavePending(); }
            }
            if (!string.IsNullOrEmpty(_status)) EditorGUILayout.HelpBox(_status, MessageType.Info);
        }

        // ── Scene view ──────────────────────────────────────────────────────────

        void OnSceneGUI(SceneView sv)
        {
            if (_m == null || !_m.Initializer) return;
            var res = _m.Resolve(_intensity, _players);
            Vector3 c = _m.CellCentre;
            float mem = _m.MembraneAt(_intensity), nuc = _m.NucleusAt(_intensity), zone = _m.CrystalZoneAt(_intensity);
            Handles.color = new Color(0.35f, 0.42f, 1f, 0.35f);
            if (mem > 0f) Handles.DrawWireDisc(c, Vector3.up, mem);
            Handles.color = new Color(0.3f, 0.4f, 1f, 0.8f);
            if (nuc > 0f) { Handles.DrawWireDisc(c, Vector3.up, nuc); Handles.DrawWireDisc(c, Vector3.right, nuc); Handles.DrawWireDisc(c, Vector3.forward, nuc); }
            Handles.color = new Color(0.6f, 1f, 0.5f, 0.9f);
            if (zone > 0f && Mathf.Abs(zone - nuc) > 1f) { Handles.DrawWireDisc(c, Vector3.up, zone); Handles.DrawWireDisc(c, Vector3.right, zone); }
            foreach (var a in _m.AnchorsAt(_intensity))
            {
                Handles.color = Color.white;
                Handles.SphereHandleCap(0, a, Quaternion.identity, 8f, EventType.Repaint);
                Handles.color = new Color(0.6f, 1f, 0.5f, 0.5f);
                Handles.DrawWireDisc(a, sv.camera.transform.forward, _m.Jitter);
            }

            for (int i = 0; i < res.Seats.Count; i++)
            {
                var s = res.Seats[i];
                bool bad = _m.Check(s.Pose, ChaseOffset, _intensity).Any(x => x.Bad);
                var col = bad ? new Color(1f, 0.3f, 0.23f) : SeatColours[i % SeatColours.Length];
                float size = HandleUtility.GetHandleSize(s.Pose.position);
                Handles.color = col;
                Handles.ConeHandleCap(0, s.Pose.position, s.Pose.rotation, size * 0.5f, EventType.Repaint);
                Handles.DrawLine(s.Pose.position, s.Pose.position + s.Pose.rotation * Vector3.forward * SpawnCodexModel.NearDistance, 2f);
                Handles.color = new Color(col.r, col.g, col.b, 0.4f);
                Handles.DrawDottedLine(s.Pose.position, s.Pose.position + s.Pose.rotation * ChaseOffset, 3f);
                Handles.Label(s.Pose.position + Vector3.up * size * 0.6f, $"{i + 1}{(bad ? " !" : "")}", EditorStyles.whiteLargeLabel);
                if (Handles.Button(s.Pose.position, s.Pose.rotation, size * 0.25f, size * 0.3f, Handles.SphereHandleCap)) { _seat = i; Repaint(); }

                if (i == _seat && s.Authored && !Application.isPlaying)
                {
                    EditorGUI.BeginChangeCheck();
                    var p = Handles.PositionHandle(s.Authored.position, s.Authored.rotation);
                    var r = Handles.RotationHandle(s.Authored.rotation, s.Authored.position);
                    if (EditorGUI.EndChangeCheck()) SetSeat(s.Authored, p, r);
                }
            }
        }

        void LookThrough(Pose seat)
        {
            var sv = SceneView.lastActiveSceneView;
            if (!sv) return;
            Vector3 cam = seat.position + seat.rotation * ChaseOffset;
            Vector3 aim = seat.position + seat.rotation * Vector3.forward * 60f;
            var rot = Quaternion.LookRotation(aim - cam, seat.rotation * Vector3.up);
            float dist = Mathf.Max(1f, Vector3.Distance(cam, aim));
            float fov = _cams.Length > 0 && _cams[_camIndex] && _cams[_camIndex].framingFieldOfView > 0 ? _cams[_camIndex].framingFieldOfView : 60f;
            sv.cameraSettings.fieldOfView = fov;
            sv.LookAt(aim, rot, dist * Mathf.Tan(fov * 0.5f * Mathf.Deg2Rad), false, false);
        }

        // ── writes (every one undoable and recorded for Validate & Push) ────────

        void Dirty()
        {
            EditorSceneManager.MarkSceneDirty(_m.Scene);
            if (!string.IsNullOrEmpty(_m.Scene.path)) FrogletToolChangeLedger.Record(ToolName, _m.Scene.path);
            SceneView.RepaintAll();
            Repaint();
        }

        void SetSeat(Transform t, Vector3 p, Quaternion r)
        {
            Undo.RecordObject(t, "Move spawn seat");
            t.SetPositionAndRotation(p, r);
            Dirty();
        }

        void TurnAway(Transform t)
        {
            var anchors = _m.AnchorsAt(_intensity);
            Vector3 c = anchors.Count > 0 ? anchors.Aggregate(Vector3.zero, (a, b) => a + b) / anchors.Count : _m.CellCentre;
            Vector3 away = t.position - c;
            if (away.sqrMagnitude < 1f) away = t.forward;
            SetSeat(t, t.position, Quaternion.LookRotation(away, Vector3.up));
        }

        void FloorFromNucleus()
        {
            _m.InitSO.Update();
            var list = _m.InitSO.FindProperty("spawnRingRadiusFloorByIntensity");
            list.arraySize = 4;
            float dist = _m.Float("spawnDistanceOutsideNucleus");
            for (int i = 0; i < 4; i++) list.GetArrayElementAtIndex(i).floatValue = Mathf.Round(_m.NucleusAt(i + 1) + dist);
            _m.InitSO.ApplyModifiedProperties();
            Dirty();
            _status = "Ring floor set from the nucleus at I1-I4. The ring is now built for every intensity.";
        }

        void BakeRing(SpawnCodexModel.Resolution res)
        {
            if (res.FellBack || res.Seats.Count == 0) { _status = "The ring is not built at this intensity, so there is nothing to bake. Set the floor first."; return; }
            int n = Mathf.Min(res.Seats.Count, _m.Points.Count(t => t));
            var pts = _m.Points.Where(t => t).ToList();
            for (int i = 0; i < n; i++) SetSeat(pts[i], res.Seats[i].Pose.position, res.Seats[i].Pose.rotation);
            _m.InitSO.Update();
            _m.InitSO.FindProperty("arrangeSpawnPointsAroundCell").boolValue = false;
            _m.InitSO.ApplyModifiedProperties();
            Dirty();
            Refresh();
            _status = $"Baked {n} ring seats into the scene points and turned the ring off.";
        }

        List<Vector3> LiveCrystals(out int count)
        {
            var list = new List<Vector3>();
            if (_m.Crystals && new SerializedObject(_m.Crystals).FindProperty("cellData")?.objectReferenceValue is CellRuntimeDataSO cd && cd.Crystals != null)
                foreach (var c in cd.Crystals) if (c) list.Add(c.transform.position);
            count = list.Count;
            return list;
        }

        // ── pending captures and flags (kept across leaving Play mode) ──────────

        CodexMode Pending(bool create = false)
        {
            var m = _pending.modes.FirstOrDefault(x => x.scene == _m?.Scene.path);
            if (m == null && create && _m != null)
            {
                m = new CodexMode { mode = _m.ModeName, name = _m.DisplayName, scene = _m.Scene.path, source = _m.Kind.ToString() };
                _pending.modes.Add(m);
            }
            return m;
        }

        void Capture(Pose pose, int slot)
        {
            var m = Pending(create: true);
            m.seats.RemoveAll(s => s.slot == slot);
            var t = slot < _m.Points.Count ? _m.Points[slot] : null;
            m.seats.Add(new CodexSeat
            {
                slot = slot, name = t ? t.name : $"seat {slot + 1}", fileID = SpawnCodexModel.FileIdOf(t), parent = t && t.parent ? t.parent.name : null,
                from = t ? new CodexPose { p = SpawnCodexModel.P(t.position), q = SpawnCodexModel.Q(t.rotation) } : null,
                to = new CodexPose { p = SpawnCodexModel.P(pose.position), q = SpawnCodexModel.Q(pose.rotation) },
            });
            SavePending();
            _status = $"Captured your vessel as seat {slot + 1}. Stop playing, then apply it to the scene.";
        }

        void ApplyCaptures()
        {
            var m = Pending();
            if (m == null) return;
            int applied = 0;
            foreach (var s in m.seats)
            {
                var t = s.slot < _m.Points.Count ? _m.Points[s.slot] : null;
                if (!t) continue;
                SetSeat(t, SpawnCodexModel.V(s.to.p), SpawnCodexModel.Qt(s.to.q));
                applied++;
            }
            m.seats.Clear();
            SavePending();
            _status = applied > 0 ? $"Applied {applied} captured seat(s). Save the scene, then Validate & Push." : "No scene transform matched the captured seats.";
            if (_m.Bool("arrangeSpawnPointsAroundCell"))
                _status += " The ring is still on: these points are only used when it falls back. Turn the ring off to use them.";
        }

        void LoadPending()
        {
            try { _pending = JsonUtility.FromJson<CodexFile>(SessionState.GetString(PendingKey, "")) ?? new CodexFile(); }
            catch (ArgumentException) { _pending = new CodexFile(); }
        }

        void SavePending() => SessionState.SetString(PendingKey, JsonUtility.ToJson(_pending));

        // ── JSON ────────────────────────────────────────────────────────────────

        CodexMode BuildEntry()
        {
            var pm = Pending();
            var e = new CodexMode
            {
                mode = _m.ModeName, name = _m.DisplayName, scene = _m.Scene.path, source = _m.Kind.ToString(),
                note = pm?.note, flags = pm?.flags.ToList() ?? new List<CodexFlag>(),
            };
            for (int i = 0; i < _m.Points.Count; i++)
            {
                var t = _m.Points[i];
                if (!t) continue;
                var from = _baseline.TryGetValue(t, out var b) ? b : new Pose(t.position, t.rotation);
                bool moved = Moved(t);
                var cap = pm?.seats.FirstOrDefault(s => s.slot == i);
                if (!moved && cap == null) continue;
                e.seats.Add(new CodexSeat
                {
                    slot = i, name = t.name, fileID = SpawnCodexModel.FileIdOf(t), parent = t.parent ? t.parent.name : null,
                    from = new CodexPose { p = SpawnCodexModel.P(from.position), q = SpawnCodexModel.Q(from.rotation) },
                    to = cap?.to ?? new CodexPose { p = SpawnCodexModel.P(t.position), q = SpawnCodexModel.Q(t.rotation) },
                });
            }
            e.ring = new CodexRing
            {
                to = new CodexRingFields
                {
                    on = _m.Bool("arrangeSpawnPointsAroundCell"), distanceOutsideNucleus = _m.Float("spawnDistanceOutsideNucleus"),
                    floor = _m.Float("spawnRingRadiusFloor"), floorByIntensity = _m.FloorByIntensity.ToArray(), formation = _m.Formation,
                },
            };
            return e;
        }

        void Export()
        {
            var file = new CodexFile { readFromCommit = SpawnCodexModel.GitHead(), exportedAt = DateTime.UtcNow.ToString("o") };
            file.modes.Add(BuildEntry());
            string json = JsonUtility.ToJson(file, true);
            Directory.CreateDirectory(ExportFolder);
            string path = $"{ExportFolder}/{_m.Scene.name}.json";
            File.WriteAllText(path, json);
            FrogletToolChangeLedger.Record(ToolName, path);
            EditorGUIUtility.systemCopyBuffer = json;
            _status = $"Wrote {path} and copied it. Validate & Push sends it to the branch, or paste it to Claude.";
        }

        void Import()
        {
            string path = EditorUtility.OpenFilePanel("Spawn Point Codex JSON", ExportFolder, "json");
            if (string.IsNullOrEmpty(path)) return;
            CodexFile file;
            try { file = JsonUtility.FromJson<CodexFile>(File.ReadAllText(path)); }
            catch (ArgumentException ex) { _status = "Could not read that file: " + ex.Message; return; }
            var entry = file?.modes?.FirstOrDefault(x => x.scene == _m.Scene.path || x.mode == _m.ModeName);
            if (entry == null) { _status = $"That file has no entry for {_m.ModeName} ({_m.Scene.path})."; return; }

            int moved = 0;
            foreach (var s in entry.seats ?? new List<CodexSeat>())
            {
                var t = _m.Points.FirstOrDefault(p => p && SpawnCodexModel.FileIdOf(p) == s.fileID)
                        ?? (s.slot < _m.Points.Count ? _m.Points[s.slot] : null);
                if (!t || s.to?.p == null) continue;
                SetSeat(t, SpawnCodexModel.V(s.to.p), SpawnCodexModel.Qt(s.to.q));
                moved++;
            }
            var to = entry.ring?.to;
            if (to != null && entry.ring.from != null) // the web codex writes a ring block only when its ring was edited
            {
                _m.InitSO.Update();
                _m.InitSO.FindProperty("spawnDistanceOutsideNucleus").floatValue = to.distanceOutsideNucleus;
                _m.InitSO.FindProperty("spawnRingRadiusFloor").floatValue = to.floor;
                var l = _m.InitSO.FindProperty("spawnRingRadiusFloorByIntensity");
                l.arraySize = to.floorByIntensity?.Length ?? 0;
                for (int i = 0; i < l.arraySize; i++) l.GetArrayElementAtIndex(i).floatValue = to.floorByIntensity[i];
                _m.InitSO.FindProperty("spawnFormation").enumValueIndex = to.formation;
                if (entry.ring.turnRingOff) _m.InitSO.FindProperty("arrangeSpawnPointsAroundCell").boolValue = false;
                _m.InitSO.ApplyModifiedProperties();
                Dirty();
            }
            if (entry.flags is { Count: > 0 })
            {
                var pm = Pending(create: true);
                pm.flags.AddRange(entry.flags);
                SavePending();
            }
            _status = $"Imported {moved} seat(s){(to != null && entry.ring.from != null ? " and the ring settings" : "")} and {entry.flags?.Count ?? 0} flag(s). Save the scene to keep them.";
        }
    }
}
