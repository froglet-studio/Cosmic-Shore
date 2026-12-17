using System.Linq;
using CosmicShore.Editor.Froglet;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor.QA
{
    /// <summary>The small greeting window itself.</summary>
    public class TesterWhatsNewGreeting : EditorWindow
    {
        string _since;
        string _essentials;
        string _rest;

        public static void Present(TesterWhatsNewSource.Result r, TesterWhatsNewState s)
        {
            var fresh = r.Changes.Where(c => !s.Removed.Contains(c.Sha) && TesterWhatsNewFeed.IsNew(c, s.LastSeen, s.Marked)).ToList();
            var ess = fresh.Where(c => c.IsEssential).ToList();
            int fixes = fresh.Count(c => c.Kind == TesterChangeKind.Fix);
            int tools = fresh.Count(c => c.Kind == TesterChangeKind.Tools);

            var w = CreateInstance<TesterWhatsNewGreeting>();
            w.titleContent = new GUIContent("What's New");
            w._since = s.LastSeen > 0
                ? "since you last looked, " + System.DateTimeOffset.FromUnixTimeSeconds(s.LastSeen).LocalDateTime.ToString("ddd d MMM, HH:mm")
                : "in the last " + TesterWhatsNewSource.Days + " days";
            w._essentials = ess.Count == 0 ? "" :
                ess.Count + (ess.Count == 1 ? " new essential: " : " new essentials: ") +
                string.Join(", ", ess.Take(2).Select(c => c.Title)) + (ess.Count > 2 ? ", ..." : "");
            w._rest = fixes + (fixes == 1 ? " fix, " : " fixes, ") + tools + (tools == 1 ? " tool change" : " tool changes");
            var size = new Vector2(440f, 190f);
            var main = EditorGUIUtility.GetMainWindowPosition();
            w.position = new Rect(main.center.x - size.x * 0.5f, main.center.y - size.y * 0.5f, size.x, size.y);
            w.minSize = w.maxSize = size;
            w.ShowUtility();
        }

        void OnGUI()
        {
            FrogletEditorPalette.DrawRect(new Rect(0, 0, position.width, position.height), FrogletEditorPalette.Surface);
            FrogletEditorPalette.Banner("What's new on bleeding-edge", _since, FrogletEditorPalette.Info, 52f);
            GUILayout.Space(12f);
            var body = new GUIStyle(EditorStyles.label) { fontSize = 12, wordWrap = true, normal = { textColor = FrogletEditorPalette.BodyText } };
            using (new EditorGUILayout.HorizontalScope())
            {
                GUILayout.Space(16f);
                using (new EditorGUILayout.VerticalScope())
                {
                    if (!string.IsNullOrEmpty(_essentials))
                        GUILayout.Label(_essentials, new GUIStyle(body) { fontStyle = FontStyle.Bold, normal = { textColor = FrogletEditorPalette.HeaderText } });
                    GUILayout.Label(_rest, body);
                }
                GUILayout.Space(16f);
            }

            GUILayout.FlexibleSpace();
            using (new EditorGUILayout.HorizontalScope())
            {
                GUILayout.Space(16f);
                if (FrogletEditorPalette.ColorButton("Show me", FrogletEditorPalette.Info, 96f, 26f))
                {
                    FrogletSourceControlWindow.OpenWhatsNew();
                    Close();
                    GUIUtility.ExitGUI();
                }
                GUILayout.Space(8f);
                if (FrogletEditorPalette.ColorButton("Later", FrogletEditorPalette.Slate, 72f, 26f, null, true, true))
                {
                    Close();
                    GUIUtility.ExitGUI();
                }
                GUILayout.FlexibleSpace();
                GUILayout.Label("only when something is new", new GUIStyle(EditorStyles.miniLabel) { normal = { textColor = FrogletEditorPalette.Muted } });
                GUILayout.Space(14f);
            }
            GUILayout.Space(14f);
        }
    }
}
