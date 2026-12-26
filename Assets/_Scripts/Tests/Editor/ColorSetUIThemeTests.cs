#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The UI theme a worn colour set gives (<see cref="ColorSetUITheme"/>) is the analytics console's and the Fleet
    /// Codex's theme for that set: every shipped set's tokens match <c>Tools/Analytics/console/themes.css</c>
    /// (written by <c>make_themes.py</c> from the same assets) to within an 8-bit step; and the live theme answers
    /// <see cref="UITheme.Resolve"/> while worn and leaves it authored once cleared.
    /// </summary>
    public class ColorSetUIThemeTests
    {
        const string CatalogPath = "Assets/_SO_Assets/Color Palettes/ColorSetCatalog.asset";
        const string ThemePath = "Assets/_SO_Assets/UI/UITheme.asset";
        const string ContainerPath = "Assets/_SO_Assets/ThemeManagerDataContainer.asset";

        // The console's token for each Unity role it themes.
        static readonly (UIColorToken token, string css)[] Pairs =
        {
            (UIColorToken.SurfaceVeryDark, "--fs-ground"), (UIColorToken.SurfaceBlack, "--fs-ground-deep"),
            (UIColorToken.SurfaceDark, "--fs-surface"), (UIColorToken.SurfaceLight, "--fs-surface-raised"),
            (UIColorToken.TextLight, "--fs-text"), (UIColorToken.NeutralLightest, "--fs-text-soft"),
            (UIColorToken.InactiveLight, "--fs-text-off"), (UIColorToken.Cta, "--fs-cta"),
            (UIColorToken.Danger, "--fs-danger"), (UIColorToken.Selection, "--fs-selection"),
            (UIColorToken.ControlActive, "--fs-control"), (UIColorToken.Purchase, "--fs-purchase"),
        };

        static string ThemesCss => Path.Combine(Path.GetDirectoryName(Application.dataPath)!, "Tools", "Analytics", "console", "themes.css");

        static Dictionary<string, string> Block(string css, string id)
        {
            var m = Regex.Match(css, "\\[data-fs-theme=\"" + Regex.Escape(id) + "\"\\] \\{([^}]*)\\}");
            Assert.IsTrue(m.Success, $"themes.css has no theme {id}: run python3 Tools/Analytics/console/make_themes.py");
            var vars = new Dictionary<string, string>();
            foreach (Match v in Regex.Matches(m.Groups[1].Value, "(--[\\w-]+): (#[0-9A-Fa-f]{6});"))
                vars[v.Groups[1].Value] = v.Groups[2].Value;
            return vars;
        }

        [Test]
        public void EveryShippedSet_GivesTheConsolesTheme()
        {
            var catalog = AssetDatabase.LoadAssetAtPath<ColorSetCatalogSO>(CatalogPath);
            var theme = AssetDatabase.LoadAssetAtPath<UIThemeSO>(ThemePath);
            Assert.IsNotNull(catalog);
            Assert.IsTrue(File.Exists(ThemesCss), ThemesCss);
            var css = File.ReadAllText(ThemesCss);
            for (int i = 0; i < catalog.Count; i++)
            {
                var entry = catalog.Get(i);
                var vars = Block(css, entry.id);
                var palette = ColorSetUITheme.Build(theme, entry.colorSet);
                foreach (var (token, name) in Pairs)
                {
                    Assert.IsTrue(vars.ContainsKey(name), $"{entry.id}: themes.css has no {name}");
                    Assert.IsTrue(ColorUtility.TryParseHtmlString(vars[name], out var want));
                    var got = palette[token];
                    float off = Mathf.Max(Mathf.Abs(got.r - want.r), Mathf.Max(Mathf.Abs(got.g - want.g), Mathf.Abs(got.b - want.b)));
                    Assert.LessOrEqual(off, 1.01f / 255f,
                        $"{entry.id} {token}: #{ColorUtility.ToHtmlStringRGB(got)} in the game, {vars[name]} on the console");
                }
            }
        }

        const string SeaMaterialPath = "Assets/_Graphics/Materials/Shaders/UI/Sea_Window.mat";

        static float Off(Color a, Color b) => Mathf.Max(Mathf.Abs(a.r - b.r), Mathf.Max(Mathf.Abs(a.g - b.g), Mathf.Abs(a.b - b.b)));

        // Garrett, 2026-11-10 (LOCKED): every colour comes from the colour set. Every set gives every UI token and the
        // sea's four colours (TracedColors ui-token ids), and the theme it gives is exactly those; Photic, the set the
        // game was authored in, gives the authored theme (its selection Jade as the style guide decided, D3) and the sea
        // material's own colours.
        [Test]
        public void EveryToken_IsTheSetsOwn_AndPhoticsAreTheAuthored()
        {
            var theme = AssetDatabase.LoadAssetAtPath<UIThemeSO>(ThemePath);
            var container = AssetDatabase.LoadAssetAtPath<ThemeManagerDataContainerSO>(ContainerPath);
            var catalog = AssetDatabase.LoadAssetAtPath<ColorSetCatalogSO>(CatalogPath);
            Assert.AreSame(theme, container.UITheme, "ThemeManagerDataContainer names no UI theme to re-hue");
            for (int i = 0; i < catalog.Count; i++)
            {
                var entry = catalog.Get(i);
                var palette = ColorSetUITheme.Build(theme, entry.colorSet);
                for (int t = 0; t < ColorSetUITheme.TokenCount; t++)
                {
                    var token = (UIColorToken)t;
                    Assert.IsTrue(entry.colorSet.TryGetTracedColor(ColorSetUITheme.TokenId(token), out var given),
                        $"{entry.id} carries no {token}: run python3 Tools/Build/author_colour_set_assets.py");
                    Assert.AreEqual(new Color(given.r, given.g, given.b, 1f), palette[token], $"{entry.id} {token} is not the set's own");
                }
                foreach (var (id, got) in new[] { (ColorSetUITheme.SeaLineId, palette.SeaLine), (ColorSetUITheme.SeaMidId, palette.SeaMid),
                                                 (ColorSetUITheme.SeaEndId, palette.SeaEnd), (ColorSetUITheme.SeaGlowId, palette.SeaGlow) })
                {
                    Assert.IsTrue(entry.colorSet.TryGetTracedColor(id, out var given), $"{entry.id} carries no {id}");
                    Assert.AreEqual(new Color(given.r, given.g, given.b, 1f), got, $"{entry.id} {id} is not the set's own");
                }
            }
            var photic = catalog.Get(catalog.IndexOfId(ColorTrace.AuthoredSetId));
            Assert.IsNotNull(photic, "the catalog names no Photic");
            var authored = ColorSetUITheme.Build(theme, photic.colorSet);
            for (int t = 0; t < ColorSetUITheme.TokenCount; t++)
            {
                var token = (UIColorToken)t;
                var want = UITheme.ResolveAuthored(theme, token == UIColorToken.Selection ? UIColorToken.ControlActive : token);
                Assert.LessOrEqual(Off(authored[token], want), 1e-5f, $"Photic's {token} is not the authored colour");
            }
            var sea = AssetDatabase.LoadAssetAtPath<Material>(SeaMaterialPath);
            Assert.IsNotNull(sea, SeaMaterialPath);
            Assert.LessOrEqual(Off(authored.SeaLine, sea.GetColor("_LineColor")), 1e-5f, "Photic's sea line is not the material's");
            Assert.LessOrEqual(Off(authored.SeaMid, sea.GetColor("_LineColorMid")), 1e-5f, "Photic's sea middle is not the material's");
            Assert.LessOrEqual(Off(authored.SeaEnd, sea.GetColor("_LineColorEnd")), 1e-5f, "Photic's sea end is not the material's");
            Assert.LessOrEqual(Off(authored.SeaGlow, sea.GetColor("_GlowColor")), 1e-5f, "Photic's sea glow is not the material's");
        }

        [Test]
        public void Resolve_FollowsTheWornTheme_UntilCleared()
        {
            var theme = AssetDatabase.LoadAssetAtPath<UIThemeSO>(ThemePath);
            var catalog = AssetDatabase.LoadAssetAtPath<ColorSetCatalogSO>(CatalogPath);
            var dartFrog = catalog.Get(catalog.IndexOfId("dartfrog"));
            Assert.IsNotNull(dartFrog);
            var palette = ColorSetUITheme.Build(theme, dartFrog.colorSet);
            try
            {
                UIThemeLive.Wear(palette, theme);
                Assert.AreEqual(palette[UIColorToken.SurfaceDark], UITheme.Resolve(theme, UIColorToken.SurfaceDark));
                Assert.AreNotEqual(theme.surfaceDark, UITheme.Resolve(theme, UIColorToken.SurfaceDark), "Dart Frog's panels are bronze");
                Assert.IsTrue(UIThemeLive.TokenOf(theme.textLight, ColorSetUITheme.Authored(theme), out var token));
                Assert.AreEqual(UIColorToken.TextLight, token, "a raw colour typed from the theme is found as its token");
            }
            finally
            {
                UIThemeLive.Clear();
            }
            Assert.AreEqual(theme.surfaceDark, UITheme.Resolve(theme, UIColorToken.SurfaceDark));
        }

        // What Tick does when a canvas gains a row: the row is painted at once, and what the canvas already held is checked
        // by the slices that follow, until every changed colour is caught.
        [Test]
        public void SweepChanged_PaintsTheNewRowNow_AndTheRestInSlices()
        {
            var theme = AssetDatabase.LoadAssetAtPath<UIThemeSO>(ThemePath);
            var catalog = AssetDatabase.LoadAssetAtPath<ColorSetCatalogSO>(CatalogPath);
            var palette = ColorSetUITheme.Build(theme, catalog.Get(catalog.IndexOfId("dartfrog")).colorSet);
            var root = new GameObject("SweepRoot", typeof(RectTransform));
            UnityEngine.UI.Image Row()
            {
                var image = new GameObject("Row", typeof(RectTransform), typeof(UnityEngine.UI.Image)).GetComponent<UnityEngine.UI.Image>();
                image.transform.SetParent(root.transform, false);
                image.color = theme.textLight;
                return image;
            }
            try
            {
                const int rows = 300;   // several slices' worth
                var held = new UnityEngine.UI.Image[rows];
                for (int i = 0; i < rows; i++) held[i] = Row();
                UIThemeLive.Wear(palette, theme);
                UIThemeLive.SweepChanged(root);
                Assert.AreEqual(rows, UIThemeLive.LastSweepPainted, "a first sweep paints everything at once");
                Assert.IsFalse(UIThemeLive.ContinueSweeps(0), "and leaves nothing to check");

                held[0].color = held[rows - 1].color = theme.surfaceLight;   // code wrote an authored colour
                var added = Row();
                UIThemeLive.SweepChanged(root);
                Assert.AreEqual(1, UIThemeLive.LastSweepPainted, "only the new row is painted in the sweep's own frame");
                Assert.AreEqual(palette[UIColorToken.TextLight], added.color);

                int frames = 1;
                while (UIThemeLive.ContinueSweeps(0) && frames < rows) frames++;
                Assert.Greater(frames, 1, "the rest is spread over frames");
                Assert.Less(frames, rows, "and it ends");
                Assert.AreEqual(palette[UIColorToken.SurfaceLight], held[0].color);
                Assert.AreEqual(palette[UIColorToken.SurfaceLight], held[rows - 1].color);
            }
            finally
            {
                UIThemeLive.Clear();
                Object.DestroyImmediate(root);
            }
        }

        // A canvas sweep paints what needs it; a second sweep of the unchanged canvas skips what the first settled (it
        // fails on a sweep that paints everything every time) and changes nothing; and a settled graphic whose colour code changed since is swept again (the record never hides
        // a change). The sweep is what UIThemeLive.Tick runs for a root canvas whose hierarchy changed.
        [Test]
        public void Sweep_PaintsWhatNeedsIt_AndASecondSweepChangesNothing()
        {
            var theme = AssetDatabase.LoadAssetAtPath<UIThemeSO>(ThemePath);
            var catalog = AssetDatabase.LoadAssetAtPath<ColorSetCatalogSO>(CatalogPath);
            var dartFrog = catalog.Get(catalog.IndexOfId("dartfrog"));
            Assert.IsNotNull(dartFrog);
            var palette = ColorSetUITheme.Build(theme, dartFrog.colorSet);
            var root = new GameObject("SweepRoot", typeof(RectTransform));
            try
            {
                var panel = new GameObject("Panel", typeof(RectTransform), typeof(UnityEngine.UI.Image)).GetComponent<UnityEngine.UI.Image>();
                panel.transform.SetParent(root.transform, false);
                var label = new GameObject("Label", typeof(RectTransform), typeof(UnityEngine.UI.Image)).GetComponent<UnityEngine.UI.Image>();
                label.transform.SetParent(root.transform, false);
                label.gameObject.SetActive(false);   // an inactive window's graphic is swept too
                var authoredDark = theme.surfaceDark;
                panel.color = new Color(authoredDark.r, authoredDark.g, authoredDark.b, 0.5f);
                label.color = theme.textLight;

                UIThemeLive.Wear(palette, theme);
                UIThemeLive.Sweep(root);
                Assert.AreEqual(2, UIThemeLive.LastSweepPainted, "the first sweep paints both graphics");
                var dark = palette[UIColorToken.SurfaceDark];
                Assert.AreEqual(new Color(dark.r, dark.g, dark.b, 0.5f), panel.color, "an authored token takes the worn one, alpha kept");
                Assert.AreEqual(palette[UIColorToken.TextLight], label.color, "an inactive graphic is swept");

                var panelAfter = panel.color;
                UIThemeLive.Sweep(root);
                Assert.AreEqual(panelAfter, panel.color, "a second sweep changes nothing");
                Assert.AreEqual(0, UIThemeLive.LastSweepPainted, "a second sweep skips what the first settled");

                label.color = theme.surfaceLight;   // code wrote an authored colour after the sweep settled the label
                UIThemeLive.Sweep(root);
                Assert.AreEqual(palette[UIColorToken.SurfaceLight], label.color, "a settled graphic whose colour changed is swept again");
                Assert.AreEqual(1, UIThemeLive.LastSweepPainted, "only the changed graphic is painted");
            }
            finally
            {
                UIThemeLive.Clear();
                Object.DestroyImmediate(root);
            }
        }
    }
}
#endif
