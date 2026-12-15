using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace CosmicShore.Editor.Diagnostics
{
    /// <summary>
    /// TEMPORARY reader (magenta UI pictures, 2026-12-10): reports the UI materials' shader state and renders the card
    /// art and a pilot portrait through each one, so a magenta picture can be traced to its shader, its texture or the
    /// colour-grade path. Writes nothing into the project. Delete after use.
    /// </summary>
    public static class MagentaProbe
    {
        static readonly string[] Materials =
        {
            "Assets/_Graphics/Materials/Shaders/UI/Card_ArtDrift.mat",
            "Assets/_Graphics/Materials/Shaders/UI/Card_PortraitBob.mat",
            "Assets/Resources/ColorGrades/GradedUI.mat",
            "Assets/_Graphics/Materials/Shaders/UI/Hull_Lit.mat",
        };

        static readonly string[] Textures =
        {
            "Assets/_Graphics/ARCADE/CardBackgrounds/Blastline.png",
            "Assets/_Graphics/Pilots/PilotPortrait_01.png",
        };

        public static void Run()
        {
            var sb = new StringBuilder();
            string outPath = System.Environment.GetEnvironmentVariable("MAGENTA_PROBE_OUT") ?? "magenta_probe.txt";
            try { Probe(sb); }
            catch (System.Exception e) { sb.AppendLine("EXCEPTION " + e); }
            File.WriteAllText(outPath, sb.ToString());
            Debug.Log("[MagentaProbe]\n" + sb);
            EditorApplication.Exit(0);
        }

        static void Probe(StringBuilder sb)
        {
            sb.AppendLine($"device {SystemInfo.graphicsDeviceType} '{SystemInfo.graphicsDeviceName}' sm{SystemInfo.graphicsShaderLevel}");
            var rp = GraphicsSettings.currentRenderPipeline;
            sb.AppendLine($"pipeline {(rp ? rp.name : "built-in")} quality '{QualitySettings.names[QualitySettings.GetQualityLevel()]}'");
            ShaderUtil.allowAsyncCompilation = false;
            Shader.SetGlobalFloat("unity_GUIZTestMode", (float)CompareFunction.Always);
            sb.AppendLine($"COSMIC_COLOR_GRADE global at start: {Shader.IsKeywordEnabled("COSMIC_COLOR_GRADE")}");
            foreach (var f in new[] { UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8_SRGB,
                         UnityEngine.Experimental.Rendering.GraphicsFormat.RGBA_DXT5_SRGB,
                         UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_SRGB })
                sb.AppendLine($"format {f} sample-supported {SystemInfo.IsFormatSupported(f, UnityEngine.Experimental.Rendering.FormatUsage.Sample)}");

            // The cell membrane's material (MembraneBase.prefab), also magenta on screen.
            string membranePath = AssetDatabase.GUIDToAssetPath("d570f2818d940c04cb5282e32de7f434");
            var membrane = AssetDatabase.LoadAssetAtPath<Material>(membranePath);
            if (membrane && membrane.shader)
            {
                var ms = membrane.shader;
                sb.AppendLine($"MEMBRANE {membranePath}: shader '{ms.name}' supported {ms.isSupported} hasError {ShaderUtil.ShaderHasError(ms)} " +
                              $"keywords [{string.Join(",", membrane.shaderKeywords)}]");
                foreach (var msg in ShaderUtil.GetShaderMessages(ms))
                    sb.AppendLine($"   {msg.severity} {msg.platform} {msg.file}:{msg.line}: {msg.message}");
            }
            else sb.AppendLine($"MEMBRANE {membranePath}: not loaded");

            foreach (var path in Textures)
            {
                var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(path);
                if (!tex)
                {
                    sb.AppendLine($"TEX {path}: NOT LOADED (importer {AssetImporter.GetAtPath(path)})");
                    continue;
                }
                sb.AppendLine($"TEX {path}: {tex.width}x{tex.height} {tex.format} {tex.graphicsFormat} mips {tex.mipmapCount}");
                sb.AppendLine($"   plain blit: {Sample(tex, null)}");
            }

            foreach (var path in Materials)
            {
                var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (!mat)
                {
                    sb.AppendLine($"MAT {path}: NOT LOADED");
                    continue;
                }
                var sh = mat.shader;
                sb.AppendLine($"MAT {path}: shader '{(sh ? sh.name : "null")}' supported {(sh && sh.isSupported)} " +
                              $"hasError {(sh && ShaderUtil.ShaderHasError(sh))} passes {mat.passCount}");
                if (sh)
                    foreach (var msg in ShaderUtil.GetShaderMessages(sh))
                        sb.AppendLine($"   {msg.severity} {msg.platform} {msg.file}:{msg.line}: {msg.message} {msg.messageDetails}");

                var copy = new Material(mat);
                if (copy.HasProperty("_Seconds")) copy.SetFloat("_Seconds", 0f);
                foreach (var texPath in Textures)
                {
                    var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(texPath);
                    if (tex) sb.AppendLine($"   blit {Path.GetFileName(texPath)}: {Sample(tex, copy)}");
                }
                sb.AppendLine($"   blit white: {Sample(Texture2D.whiteTexture, copy)}");

                // The clipped variant every card in a scroll view (RectMask2D) draws with.
                copy.EnableKeyword("UNITY_UI_CLIP_RECT");
                copy.SetVector("_ClipRect", new Vector4(-1e4f, -1e4f, 1e4f, 1e4f));
                var clipped = AssetDatabase.LoadAssetAtPath<Texture2D>(Textures[0]);
                if (clipped) sb.AppendLine($"   CLIP_RECT blit card: {Sample(clipped, copy)}");
                copy.DisableKeyword("UNITY_UI_CLIP_RECT");

                // The grade path with no lookup texture bound: what a graded shader draws if the keyword is on alone.
                Shader.EnableKeyword("COSMIC_COLOR_GRADE");
                var card = AssetDatabase.LoadAssetAtPath<Texture2D>(Textures[0]);
                if (card) sb.AppendLine($"   grade ON, no table, blit card: {Sample(card, copy)}");
                sb.AppendLine($"   grade ON, no table, blit white: {Sample(Texture2D.whiteTexture, copy)}");
                Shader.DisableKeyword("COSMIC_COLOR_GRADE");
                Object.DestroyImmediate(copy);
            }

            // The quality level Play runs at on this PC (gfx.Preset 0 = Very Low), at both mipmap limits.
            QualitySettings.SetQualityLevel(0, true);
            foreach (int limit in new[] { 0, 1 })
            {
                QualitySettings.globalTextureMipmapLimit = limit;
                var p = GraphicsSettings.currentRenderPipeline;
                sb.AppendLine($"-- quality '{QualitySettings.names[QualitySettings.GetQualityLevel()]}' mipLimit {limit} pipeline {(p ? p.name : "built-in")}");
                var art = AssetDatabase.LoadAssetAtPath<Material>(Materials[0]);
                var graded = AssetDatabase.LoadAssetAtPath<Material>(Materials[2]);
                foreach (var texPath in Textures)
                {
                    var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(texPath);
                    if (!tex) continue;
                    sb.AppendLine($"   {Path.GetFileName(texPath)} plain: {Sample(tex, null)}");
                    if (art)
                    {
                        var c = new Material(art);
                        c.SetFloat("_Seconds", 0f);
                        sb.AppendLine($"   {Path.GetFileName(texPath)} CardDrift: {Sample(tex, c)}");
                        Object.DestroyImmediate(c);
                    }
                    if (graded) sb.AppendLine($"   {Path.GetFileName(texPath)} GradedDefault: {Sample(tex, graded)}");
                }
            }
        }

        // ---- Live Play: once per Play session, 60 s after Menu_Main is up, the report writes itself. ----

        static double s_next, s_menuAt = -1;
        static bool s_done;

        [InitializeOnLoadMethod]
        static void Install()
        {
            EditorApplication.update -= AutoTick;
            EditorApplication.update += AutoTick;
            EditorApplication.playModeStateChanged -= OnPlayMode;
            EditorApplication.playModeStateChanged += OnPlayMode;
        }

        static void OnPlayMode(PlayModeStateChange change)
        {
            if (change != PlayModeStateChange.EnteredPlayMode) return;
            s_menuAt = -1;
            s_done = false;
        }

        static void AutoTick()
        {
            if (s_done || !EditorApplication.isPlaying) return;
            double now = EditorApplication.timeSinceStartup;
            if (now < s_next) return;
            s_next = now + 1;
            if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().name != "Menu_Main") { s_menuAt = -1; return; }
            if (s_menuAt < 0) { s_menuAt = now; return; }
            if (now - s_menuAt < 60) return;
            s_done = true;
            WriteReport();
        }

        /// <summary>Also by hand, in Play while the pink is on screen.</summary>
        [MenuItem("FrogletTools/Diagnostics/Magenta Report (temporary)")]
        static void MenuReport()
        {
            if (!EditorApplication.isPlaying)
            {
                Debug.LogWarning("Magenta Report: press Play first, then run it while the pink pictures are on screen.");
                return;
            }
            WriteReport();
        }

        static void WriteReport()
        {
            string dir = Path.GetFullPath("Logs");
            Directory.CreateDirectory(dir);
            ScreenCapture.CaptureScreenshot(Path.Combine(dir, "MagentaReport.png"));
            var sb = new StringBuilder();
            sb.AppendLine($"written {System.DateTime.Now:yyyy-MM-dd HH:mm:ss}");
            try { LiveReport(sb); }
            catch (System.Exception e) { sb.AppendLine("EXCEPTION " + e); }
            File.WriteAllText(Path.Combine(dir, "MagentaReport.txt"), sb.ToString());
            Debug.Log($"Magenta Report written to {dir}\\MagentaReport.txt");
        }

        static string PathOf(Transform tr)
        {
            var s = tr.name;
            for (var p = tr.parent; p && s.Length < 160; p = p.parent) s = p.name + "/" + s;
            return s;
        }

        static void LiveReport(StringBuilder sb)
        {
            sb.AppendLine($"device {SystemInfo.graphicsDeviceType} quality '{QualitySettings.names[QualitySettings.GetQualityLevel()]}' " +
                          $"mipLimit {QualitySettings.globalTextureMipmapLimit} grade {Shader.IsKeywordEnabled("COSMIC_COLOR_GRADE")}");
            var defaultUi = Canvas.GetDefaultCanvasMaterial();
            sb.AppendLine($"canvas default material '{(defaultUi ? defaultUi.name : "null")}' shader '{(defaultUi && defaultUi.shader ? defaultUi.shader.name : "null")}'");
            sb.AppendLine($"global keywords [{string.Join(",", System.Array.ConvertAll(Shader.enabledGlobalKeywords, k => k.name))}] maxLOD {Shader.globalMaximumLOD}");

            // World renderers drawn with the membrane's or a skybox's material (the cell membrane was magenta too).
            int world = 0;
            foreach (var r in Object.FindObjectsByType<Renderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
            {
                if (world >= 12 || !r.enabled) continue;
                var m = r.sharedMaterial;
                if (!m || !m.shader) continue;
                if (!m.name.Contains("Membrane") && !m.name.Contains("Skybox") && !m.shader.name.Contains("Skybox")) continue;
                world++;
                sb.AppendLine($"WORLD {PathOf(r.transform)}: material '{m.name}' shader '{m.shader.name}' supported {m.shader.isSupported} " +
                              $"keywords [{string.Join(",", m.shaderKeywords)}] mainTex '{(m.mainTexture ? m.mainTexture.name : "none")}'");
            }

            var byShader = new System.Collections.Generic.Dictionary<string, int>();
            int bad = 0;
            foreach (var g in Object.FindObjectsByType<UnityEngine.UI.Graphic>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
            {
                if (!g.isActiveAndEnabled) continue;
                var m = g.materialForRendering;
                var sh = m ? m.shader : null;
                string key = sh ? sh.name : "(no shader)";
                byShader[key] = byShader.TryGetValue(key, out var n) ? n + 1 : 1;
                if (!sh || !sh.isSupported || sh.name.Contains("Error"))
                {
                    if (bad++ < 40) sb.AppendLine($"BAD UI {PathOf(g.transform)}: material '{(m ? m.name : "null")}' shader '{key}'");
                }
            }
            sb.AppendLine($"UI graphics with an undrawable shader: {bad}");
            foreach (var kv in byShader) sb.AppendLine($"   {kv.Value,5} x {kv.Key}");

            int badR = 0;
            foreach (var r in Object.FindObjectsByType<Renderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
            {
                if (!r.enabled || !r.gameObject.activeInHierarchy) continue;
                foreach (var m in r.sharedMaterials)
                {
                    var sh = m ? m.shader : null;
                    if (sh && sh.isSupported && !sh.name.Contains("Error")) continue;
                    if (badR++ < 30) sb.AppendLine($"BAD RENDERER {PathOf(r.transform)}: material '{(m ? m.name : "null")}' shader '{(sh ? sh.name : "null")}'");
                }
            }
            sb.AppendLine($"renderers with an undrawable shader: {badR}");

            // The pictures that drew magenta: sample their texture plain and through their own material.
            int sampled = 0;
            foreach (var img in Object.FindObjectsByType<UnityEngine.UI.Image>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            {
                if (sampled >= 8 || !img.sprite) continue;
                string n = img.name;
                if (n != "Art" && n != "Avatar" && !n.Contains("Portrait") && !n.Contains("Avatar")) continue;
                sampled++;
                var tex = img.sprite.texture;
                var mat = img.material;
                sb.AppendLine($"IMG {PathOf(img.transform)} active {img.isActiveAndEnabled} color {img.color} sprite '{img.sprite.name}' " +
                              $"tex '{(tex ? tex.name : "null")}' {(tex ? tex.graphicsFormat.ToString() : "")} material '{(mat ? mat.name : "null")}' " +
                              $"shader '{(mat && mat.shader ? mat.shader.name : "null")}' supported {(mat && mat.shader && mat.shader.isSupported)}");
                var drawn = img.mainTexture;
                var mfr = img.materialForRendering;
                var canvas = img.canvas;
                sb.AppendLine($"   canvas '{(canvas ? canvas.name : "null")}' {(canvas ? canvas.renderMode.ToString() : "")} " +
                              $"drawnTex '{(drawn ? drawn.name : "null")}' id {(drawn ? drawn.GetInstanceID() : 0)} spriteTex id {(tex ? tex.GetInstanceID() : 0)} " +
                              $"materialForRendering '{(mfr ? mfr.name : "null")}' shader '{(mfr && mfr.shader ? mfr.shader.name : "null")}' " +
                              $"keywords [{(mfr ? string.Join(",", mfr.shaderKeywords) : "")}] cull {img.canvasRenderer.cull}");
                if (!tex) continue;
                sb.AppendLine($"   plain: {Sample(tex, null)}");
                if (mat)
                {
                    var c = new Material(mat);
                    if (c.HasProperty("_Seconds")) c.SetFloat("_Seconds", 0f);
                    sb.AppendLine($"   own material: {Sample(tex, c)}");
                    Object.DestroyImmediate(c);
                }
                if (mfr && drawn)
                {
                    var c = new Material(mfr);
                    if (c.HasProperty("_Seconds")) c.SetFloat("_Seconds", 0f);
                    if (c.HasProperty("_StencilComp")) c.SetFloat("_StencilComp", 8f);
                    c.DisableKeyword("UNITY_UI_CLIP_RECT");
                    sb.AppendLine($"   as drawn (no mask): {Sample(drawn, c)}");
                    Object.DestroyImmediate(c);
                }
            }
        }

        static string Sample(Texture src, Material mat)
        {
            const int n = 64;
            var rt = RenderTexture.GetTemporary(n, n, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            var prev = RenderTexture.active;
            RenderTexture.active = rt;
            GL.Clear(true, true, Color.black);
            if (mat) Graphics.Blit(src, rt, mat, 0);
            else Graphics.Blit(src, rt);
            RenderTexture.active = rt;
            var read = new Texture2D(n, n, TextureFormat.RGBA32, false);
            read.ReadPixels(new Rect(0, 0, n, n), 0, 0);
            read.Apply();
            RenderTexture.active = prev;
            RenderTexture.ReleaseTemporary(rt);

            int magenta = 0;
            foreach (var c in read.GetPixels32())
                if (c.r > 250 && c.g < 5 && c.b > 250) magenta++;
            var sb = new StringBuilder();
            foreach (var p in new[] { new Vector2Int(16, 16), new Vector2Int(32, 32), new Vector2Int(48, 48) })
            {
                Color32 c = read.GetPixel(p.x, p.y);
                sb.Append($"#{c.r:X2}{c.g:X2}{c.b:X2} ");
            }
            Object.DestroyImmediate(read);
            return sb + $"magenta {magenta}/{n * n}";
        }
    }
}
