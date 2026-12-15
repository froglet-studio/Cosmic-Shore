using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Editor.Froglet;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor.Atlas
{
    /// <summary>
    /// The Froglet Atlas in Unity (<c>froglet-tools atlas/VIEWS.md</c> §5.9, roadmap station 9): the editor and the atlas
    /// speak the same ids both ways. <b>Unity to atlas:</b> the selected asset's atlas id (<see cref="AtlasIds"/>),
    /// with Open in atlas (the map's <c>#go/&lt;id&gt;</c> link) and Copy id. <b>Atlas to Unity:</b> a card's Unity
    /// button copies <c>atlas:&lt;id&gt; &lt;path&gt;</c>; while this window is open and following, it notices that on
    /// the clipboard and selects and pings the asset. An id can also be typed into Go.
    ///
    /// <para>READER: it writes no assets. Its two settings (follow the clipboard, the atlas link) are single scalars in
    /// <see cref="EditorPrefs"/>, per <c>Docs/TOOLING.md</c> §5. It reads the clipboard twice a second while open,
    /// one string compare, and logs nothing.</para>
    /// </summary>
    public sealed class FrogletAtlasWindow : EditorWindow
    {
        const string PrefFollow = "CosmicShore.Atlas.FollowClipboard";
        const string PrefUrl = "CosmicShore.Atlas.Url";
        const string DefaultUrl = "https://claude.ai/artifact/8XkvFKuTFeEpRoLfp8QQpw";
        const double PollSeconds = 0.5;
        const int RecentMax = 8;

        [MenuItem("FrogletTools/Utilities/Froglet Atlas", false, 900)]
        [FrogletTool(FrogletToolCategory.Utilities, Importance = 3,
            Description = "The Froglet Atlas and Unity speak the same ids: see the selected asset's atlas id and open " +
                          "it on the map, or press Unity on an atlas card and this window selects that asset.",
            DocPath = "https://github.com/froglet-studio/froglet-tools/blob/main/atlas/VIEWS.md#59-the-atlas-as-the-ide")]
        public static void Open()
        {
            var w = GetWindow<FrogletAtlasWindow>();
            w.titleContent = new GUIContent("Froglet Atlas");
            w.minSize = new Vector2(380f, 260f);
            w.Show();
        }

        readonly List<(string id, string path)> _recent = new();
        string _lastClip = "";
        string _goText = "";
        string _status = "";
        double _nextPoll;
        bool _follow;
        string _url;

        void OnEnable()
        {
            _follow = EditorPrefs.GetBool(PrefFollow, true);
            _url = EditorPrefs.GetString(PrefUrl, DefaultUrl);
            _lastClip = EditorGUIUtility.systemCopyBuffer ?? "";  // only a clip copied after opening counts
            EditorApplication.update += Poll;
            Selection.selectionChanged += Repaint;
        }

        void OnDisable()
        {
            EditorApplication.update -= Poll;
            Selection.selectionChanged -= Repaint;
        }

        void Poll()
        {
            if (!_follow || EditorApplication.timeSinceStartup < _nextPoll) return;
            _nextPoll = EditorApplication.timeSinceStartup + PollSeconds;
            var clip = EditorGUIUtility.systemCopyBuffer ?? "";
            if (clip == _lastClip) return;
            _lastClip = clip;
            if (AtlasIds.TryParseClip(clip, out var id, out var path)) Go(id, path);
        }

        void Go(string id, string path)
        {
            if (!AtlasIds.InProject(path)) path = AtlasIds.PathForId(id, Find);
            var obj = string.IsNullOrEmpty(path) ? null : AssetDatabase.LoadMainAssetAtPath(path);
            if (obj == null)
            {
                _status = $"{id}: nothing in this project" + (string.IsNullOrEmpty(path) ? "." : $" at {path}.");
                Repaint();
                return;
            }
            Selection.activeObject = obj;
            EditorGUIUtility.PingObject(obj);
            _recent.RemoveAll(r => r.id == id);
            _recent.Insert(0, (id, path));
            if (_recent.Count > RecentMax) _recent.RemoveAt(_recent.Count - 1);
            _status = $"Selected {path}";
            Repaint();
        }

        static IEnumerable<string> Find(string filter) =>
            AssetDatabase.FindAssets(filter).Select(AssetDatabase.GUIDToAssetPath);

        void OnGUI()
        {
            var accent = FrogletEditorPalette.ColorFor(FrogletToolCategory.Utilities);
            FrogletEditorPalette.Banner("Froglet Atlas",
                "The map and the editor share ids. Press Unity on a card to select it here.", accent);

            GUILayout.Space(6);
            using (new EditorGUILayout.HorizontalScope())
            {
                var follow = EditorGUILayout.ToggleLeft(new GUIContent("Follow the atlas",
                    "Select the asset when an atlas card's Unity button copies it."), _follow, GUILayout.Width(140));
                if (follow != _follow) { _follow = follow; EditorPrefs.SetBool(PrefFollow, follow); }
                GUILayout.FlexibleSpace();
                if (FrogletEditorPalette.ColorButton("Open the atlas", accent, 120f, 20f)) Application.OpenURL(_url);
            }

            FrogletEditorPalette.HorizontalRule();
            GUILayout.Label("Selected in Unity", FrogletEditorPalette.SectionHeader);
            var sel = Selection.activeObject;
            var selPath = sel ? AssetDatabase.GetAssetPath(sel) : "";
            if (string.IsNullOrEmpty(selPath))
                GUILayout.Label("Select an asset or a script to see its atlas id.", FrogletEditorPalette.CardBodyWrapped);
            else
            {
                var id = AtlasIds.IdForPath(selPath, AssetDatabase.IsValidFolder(selPath));
                EditorGUILayout.SelectableLabel(id, EditorStyles.textField, GUILayout.Height(18));
                using (new EditorGUILayout.HorizontalScope())
                {
                    if (FrogletEditorPalette.ColorButton("Open in atlas", FrogletEditorPalette.Ok, 110f, 20f))
                        Application.OpenURL(_url + "#go/" + Uri.EscapeDataString(id));
                    if (FrogletEditorPalette.ColorButton("Copy id", accent, 80f, 20f, outline: true))
                        EditorGUIUtility.systemCopyBuffer = _lastClip = id;
                }
            }

            FrogletEditorPalette.HorizontalRule();
            GUILayout.Label("Go to an atlas id", FrogletEditorPalette.SectionHeader);
            using (new EditorGUILayout.HorizontalScope())
            {
                _goText = EditorGUILayout.TextField(_goText);
                if (FrogletEditorPalette.ColorButton("Go", accent, 50f, 18f, enabled: !string.IsNullOrWhiteSpace(_goText)))
                {
                    var text = _goText.Trim();
                    if (AtlasIds.TryParseClip(text, out var id, out var path)) EditorApplication.delayCall += () => Go(id, path);
                    else EditorApplication.delayCall += () => Go(text, "");
                }
            }
            if (!string.IsNullOrEmpty(_status)) GUILayout.Label(_status, FrogletEditorPalette.CardBodyWrapped);

            if (_recent.Count == 0) return;
            FrogletEditorPalette.HorizontalRule();
            GUILayout.Label("From the atlas", FrogletEditorPalette.SectionHeader);
            foreach (var (id, path) in _recent.ToArray())
                if (GUILayout.Button(new GUIContent(id, path), EditorStyles.linkLabel))
                    EditorApplication.delayCall += () => Go(id, path);
        }
    }
}
