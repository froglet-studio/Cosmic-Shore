using CosmicShore.Gameplay;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor.Froglet
{
    /// <summary>
    /// The learned turn field's TRIAL (Garrett, 2026-12-20: "a way to compare both the advanced and simplified versions
    /// to make sure we don't lose quality in the pursuit of simplicity"). In Play mode it flips
    /// <see cref="FaunaTurnTrial"/>: which version bends the grown fauna (the trained network, its single-matrix twin, or
    /// every other creature on each so both are in one shot), and each of the audit's fixes on its own. It shows how many
    /// bodies use each version and, when measuring, how far apart the two would draw them.
    ///
    /// <para>Reader plus a runtime switch: it writes no assets, so it needs no ship panel (Docs/TOOLING.md). The switches
    /// are machine-local and live only in memory: every Play starts at the defaults (the matrix, no fixes) unless "Keep for next Play" is on
    /// (EditorPrefs). Guide: Tools/Build/fauna_kit/turn_field/TRIAL.md.</para>
    /// </summary>
    public class FaunaTurnTrialWindow : EditorWindow
    {
        const string KeepKey = "FaunaTurnTrial.Keep";
        const string StateKey = "FaunaTurnTrial.State";

        [MenuItem("FrogletTools/Ecology/Fauna/Turn Field Trial", false, 240)]
        [FrogletTool(FrogletToolCategory.Ecology, Importance = 3,
            Description = "In Play: compare the learned turn field's network with its single-matrix twin side by side, " +
                          "and switch each audit fix (blend, fade, cap, sample order, hitches) on and off.")]
        public static void Open()
        {
            var window = GetWindow<FaunaTurnTrialWindow>(false, "Turn Field Trial");
            window.minSize = new Vector2(420f, 420f);
            window.Show();
        }

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.playModeStateChanged += OnPlayMode;

        static void OnPlayMode(PlayModeStateChange change)
        {
            if (change != PlayModeStateChange.EnteredPlayMode) return;
            FaunaTurnTrial.ResetStats();
            if (EditorPrefs.GetBool(KeepKey, false)) Restore(EditorPrefs.GetInt(StateKey, 0));
            else Restore(0);
        }

        static int Pack() =>
            (int)FaunaTurnTrial.Field
            | (FaunaTurnTrial.BlendSamples ? 1 << 2 : 0) | (FaunaTurnTrial.KeepRowsThroughFades ? 1 << 3 : 0)
            | (FaunaTurnTrial.CapBend ? 1 << 4 : 0) | (FaunaTurnTrial.SampleAfterMove ? 1 << 5 : 0)
            | (FaunaTurnTrial.SmoothHitches ? 1 << 6 : 0) | (FaunaTurnTrial.Measure ? 1 << 7 : 0);

        static void Restore(int s)
        {
            FaunaTurnTrial.Field = (FaunaTurnTrial.Version)Mathf.Clamp(s & 3, 0, 2);
            FaunaTurnTrial.BlendSamples = (s & (1 << 2)) != 0;
            FaunaTurnTrial.KeepRowsThroughFades = (s & (1 << 3)) != 0;
            FaunaTurnTrial.CapBend = (s & (1 << 4)) != 0;
            FaunaTurnTrial.SampleAfterMove = (s & (1 << 5)) != 0;
            FaunaTurnTrial.SmoothHitches = (s & (1 << 6)) != 0;
            FaunaTurnTrial.Measure = (s & (1 << 7)) != 0;
        }

        Vector2 _scroll;

        void OnInspectorUpdate() { if (EditorApplication.isPlaying) Repaint(); }

        void OnGUI()
        {
            FrogletEditorPalette.Banner("Turn Field Trial", "Network vs single matrix, and each fix on its own",
                FrogletEditorPalette.Jade);
            _scroll = EditorGUILayout.BeginScrollView(_scroll);

            var pill = GUILayoutUtility.GetRect(GUIContent.none, FrogletEditorPalette.Pill,
                GUILayout.Height(20f), GUILayout.ExpandWidth(true));
            FrogletEditorPalette.StatusPill(pill, FaunaTurnTrial.AtDefaults ? "DEFAULTS" : "TRIAL ON",
                FaunaTurnTrial.AtDefaults ? FrogletEditorPalette.Ok : FrogletEditorPalette.Warn);
            if (!EditorApplication.isPlaying)
                EditorGUILayout.HelpBox("Enter Play mode and fly to grown fauna (the Shifting Sea cell has many). " +
                                        "Switches apply at once.", MessageType.Info);

            Section("Which version bends the fauna");
            using (new EditorGUILayout.HorizontalScope())
            {
                VersionButton(FaunaTurnTrial.Version.Matrix, "Matrix (default)");
                VersionButton(FaunaTurnTrial.Version.Network, "Network (old)");
                VersionButton(FaunaTurnTrial.Version.Split, "Split: every other");
            }
            Note("Split puts the network on every other creature, so both versions swim in the same shot. Look for: " +
                 "tails that lag or overshoot differently, ribbons that stretch more, shimmer while jostled.");

            Section("The fixes, one at a time");
            FaunaTurnTrial.BlendSamples = Toggle("Blend between 30 Hz samples", FaunaTurnTrial.BlendSamples,
                "Draw the bend between the last two samples instead of holding then stepping it. Watch thin ribbons " +
                "for a doubled edge or stepping at 60 fps and above. Costs 33 ms of lag.");
            FaunaTurnTrial.KeepRowsThroughFades = Toggle("Keep the bend through fades", FaunaTurnTrial.KeepRowsThroughFades,
                "Re-state the bend every frame while bent, so a spindle fade cannot drop it. Watch a turning creature " +
                "that is hit or dies: does it snap straight?");
            FaunaTurnTrial.CapBend = Toggle("Cap the bend at 0.4 body lengths", FaunaTurnTrial.CapBend,
                "Shrink the whole bend when any point would leave the mesh's culling margin. Watch hard turns at the " +
                "screen edge: does a creature blink out?");
            FaunaTurnTrial.SampleAfterMove = Toggle("Sample after the body moves", FaunaTurnTrial.SampleAfterMove,
                "Read the path in LateUpdate, after LightFauna moved it, not a frame early.");
            FaunaTurnTrial.SmoothHitches = Toggle("Smooth over hitches", FaunaTurnTrial.SmoothHitches,
                "After a long frame, place the owed samples along the frame's motion. Watch for a pop after a stall.");

            using (new EditorGUILayout.HorizontalScope())
            {
                if (FrogletEditorPalette.ColorButton("All fixes on", FrogletEditorPalette.Jade, 120f, outline: true))
                    FaunaTurnTrial.BlendSamples = FaunaTurnTrial.KeepRowsThroughFades = FaunaTurnTrial.CapBend =
                        FaunaTurnTrial.SampleAfterMove = FaunaTurnTrial.SmoothHitches = true;
                if (FrogletEditorPalette.ColorButton("Back to defaults", FrogletEditorPalette.Slate, 150f, outline: true))
                {
                    Restore(0);
                    FaunaTurnTrial.ResetStats();
                }
            }

            Section("Measure");
            FaunaTurnTrial.Measure = Toggle("Work out both versions and show the gap", FaunaTurnTrial.Measure,
                "Each body also computes the other version and reports how far apart the two would put its body " +
                "prisms, in body lengths. Costs one extra small matrix product per body per sample.");
            Row("Bodies on network", FaunaTurnTrial.OnNetwork.ToString());
            Row("Bodies on matrix", FaunaTurnTrial.OnMatrix.ToString());
            if (FaunaTurnTrial.Measure)
            {
                Row("Gap now (mean)", $"{FaunaTurnTrial.GapNow * 100f:0.00}% of body length");
                Row("Largest gap", $"{FaunaTurnTrial.GapWorst * 100f:0.00}% of body length");
            }
            if (FaunaTurnTrial.CapBend) Row("Samples capped", FaunaTurnTrial.Capped.ToString());
            if (FrogletEditorPalette.ColorButton("Reset counts", FrogletEditorPalette.Slate, 110f, outline: true))
                FaunaTurnTrial.ResetStats();
            Note("Bench reference (9 unseen bodies): matrix vs network gap on the page averaged 0.25% of body length, " +
                 "under 2% on 94% of steps; slip within 1-5%.");

            Section("Next Play");
            bool keep = EditorPrefs.GetBool(KeepKey, false);
            bool keepNow = Toggle("Keep these switches for the next Play", keep,
                "Off (default): every Play starts at the defaults.");
            if (keepNow != keep) EditorPrefs.SetBool(KeepKey, keepNow);
            if (keepNow) EditorPrefs.SetInt(StateKey, Pack());

            EditorGUILayout.EndScrollView();
        }

        static void VersionButton(FaunaTurnTrial.Version version, string label)
        {
            bool selected = FaunaTurnTrial.Field == version;
            if (FrogletEditorPalette.ColorButton(label, FrogletEditorPalette.Jade, 130f, outline: !selected))
                FaunaTurnTrial.Field = version;
        }

        static bool Toggle(string label, bool value, string tooltip) =>
            EditorGUILayout.ToggleLeft(new GUIContent(label, tooltip), value);

        static void Note(string text) => EditorGUILayout.LabelField(text, EditorStyles.wordWrappedMiniLabel);

        static void Section(string title)
        {
            FrogletEditorPalette.HorizontalRule();
            EditorGUILayout.LabelField(title, FrogletEditorPalette.SectionLabel);
        }

        static void Row(string label, string value)
        {
            using (new EditorGUILayout.HorizontalScope())
            {
                EditorGUILayout.LabelField(label, GUILayout.Width(140f));
                EditorGUILayout.LabelField(value);
            }
        }
    }
}
