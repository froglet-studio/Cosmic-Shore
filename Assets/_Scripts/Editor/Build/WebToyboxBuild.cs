using System;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Text;
using CosmicShore.Core;
using CosmicShore.Editor.Froglet;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// The browser Toybox build: a WebGL player of Menu_Main's freestyle toybox with every toy, single
    /// player, no Unity Gaming Services (<c>Docs/WEBGL_TOYBOX.md</c>). This script IS the build: Unity
    /// Build Automation, the command line and the menu all run it, so the same commit always produces
    /// the same player.
    ///
    /// <para><b>What it sets, for this build only.</b> The four scenes the toybox needs
    /// (<see cref="Scenes"/>, whatever the global Build Settings list holds) and the
    /// <see cref="WebToybox.Define"/> scripting define, passed through
    /// <see cref="BuildPlayerOptions.extraScriptingDefines"/> so it never lands in
    /// <c>ProjectSettings.asset</c> and no other build can carry it. The WebGL player settings
    /// (compression, memory, template, file hashing) are committed in <c>ProjectSettings.asset</c>
    /// and only read here, into the manifest.</para>
    ///
    /// <para><b>Nothing persists.</b> <c>-buildVersion</c> is put back after the build. A BUILD tool, not an asset writer: it writes no assets and records
    /// nothing in the tool ledger. Its only output is under the git-ignored <c>Builds/</c>, so it
    /// draws no ship panel (<c>Docs/TOOLING.md</c> §6).</para>
    ///
    /// Batchmode (what Unity Build Automation runs; exits non-zero on failure):
    /// <code>
    /// Unity -quit -batchmode -nographics -buildTarget WebGL -projectPath &lt;proj&gt; \
    ///       -executeMethod CosmicShore.Editor.WebToyboxBuild.Build \
    ///       [-buildOutput Builds/WebGLToybox] [-buildVersion 0.2.1] [-buildCommit &lt;sha&gt;] \
    ///       [-development [-developmentCompression brotli|gzip] [-il2cppFasterRuntime]] -logFile -
    /// </code>
    /// The output folder holds <c>index.html</c> (the <c>FrogletToybox</c> template), <c>Build/</c>,
    /// <c>StreamingAssets/</c> (the FMOD banks) and <c>build_manifest.txt</c>.
    ///
    /// <para><b>A compressed development build.</b> Unity never compresses a development build: the Web
    /// Compression Format setting applies to release builds only, so a development Toybox is about 600 MB.
    /// <c>-developmentCompression brotli</c> (or <c>gzip</c>) compresses the development build's files after
    /// the build, the way a release build ships them (<c>.br</c> / <c>.gz</c> suffix, decompression fallback
    /// off), and points <c>index.html</c> at the new names. It is still a development build: logging, the
    /// profiler hook and the dev overlay stay in. Like a release build, it must be served with
    /// <c>Content-Encoding</c> set (<c>publish_toybox.py serve</c> and R2 both do).</para>
    ///
    /// <para><b>A faster C# rebuild (the default for development builds, Yash, 2026-12-20).</b> Every development
    /// build uses IL2CPP Code Generation "Faster (smaller) builds" instead of the project's (Faster runtime), and puts
    /// the setting back after the build only when it changed it. <c>-il2cppFasterRuntime</c> keeps the project's
    /// setting for one development build; <c>-il2cppOptimizeSize</c> is still accepted and changes nothing. A release
    /// build never uses it. It shares generic code, which shrinks the generic
    /// method table that costs a generics-touching C# rebuild about 38 minutes (<c>Docs/WEBGL_TOYBOX.md</c>
    /// §6.2): a full C++ recompile went from about 41 minutes to 6.5. The game runs different code in such a build,
    /// so its frame rate does not count. Putting the setting back writes it out explicitly, so the checkout's
    /// <c>ProjectSettings.asset</c> then shows <c>il2cppCodeGeneration: WebGL: 0</c> (the same value): discard it.</para>
    ///
    /// <para><b>Unity Build Automation</b> builds with its own pipeline, so it does not call
    /// <see cref="Build"/>: its WebGL target names <see cref="PreExport"/> as the Pre-Export Method,
    /// which makes UBA's throwaway checkout build exactly what <see cref="Build"/> builds.</para>
    /// </summary>
    public static class WebToyboxBuild
    {
        /// <summary>The toybox's scenes, in build-index order. Bootstrap must stay first. The voyage scene rides along
        /// because the app shell's Voyage window sets sail into it (<c>VoyageLaunch</c>); the sim farm's player
        /// (<c>SimFarmBuild</c>) builds this same list, so its escort sims load it too.</summary>
        public static readonly string[] Scenes =
        {
            "Assets/_Scenes/Bootstrap.unity",
            "Assets/_Scenes/Authentication.unity",
            "Assets/_Scenes/Menu_Main.unity",
            "Assets/_Scenes/Voyage.unity",
        };

        /// <summary>Default output folder, relative to the project root. Git-ignored (<c>/[Bb]uilds/</c>).</summary>
        public const string DefaultOutputFolder = "Builds/WebGLToybox";

        /// <summary>The WebGL template the website's loader page expects (<c>Assets/WebGLTemplates/</c>).</summary>
        public const string Template = "PROJECT:FrogletToybox";

        /// <summary>
        /// How a development build's files are compressed after the build (<c>-developmentCompression</c>).
        /// Unity compresses release builds only; a release build ignores this.
        /// </summary>
        public enum DevelopmentCompression
        {
            None = 0,
            Brotli = 1,
            Gzip = 2,
        }

        /// <summary>Brotli quality for a compressed development build (0-11, <c>-compressionQuality</c>
        /// overrides). Measured on the 2026-12-19 development build (<c>Docs/WEBGL_TOYBOX.md</c> §6.2): quality 5
        /// compresses its .wasm and .data in 8 s, 9 takes 90 s and 11 takes 15.5 min for 3% and 9% less in all. A test
        /// build is rebuilt often, so it takes 5.</summary>
        public const int DefaultBrotliQuality = 5;

        // The build files Unity itself would compress in a release build. The loader stays plain: the page
        // loads it with a script tag.
        static readonly string[] CompressedSuffixes = { ".data", ".wasm", ".framework.js", ".symbols.json" };

        // ──────────────────────────────────────────────
        //  Entry points
        // ──────────────────────────────────────────────

        [MenuItem("FrogletTools/Build/WebGL Toybox", false, 123)]
        [FrogletTool(FrogletToolCategory.Build, Importance = 3,
            Description = "Browser Toybox WebGL build: four scenes, FROGLET_WEB_TOYBOX, Builds/WebGLToybox.",
            DocPath = "Docs/WEBGL_TOYBOX.md")]
        public static void Build()
        {
            bool development = HasFlag("-development");
            // A development build shares generic code unless asked not to; an explicit -il2cppOptimizeSize on a
            // release build reaches Run, which warns that it is ignored.
            bool optimizeSize = HasFlag("-il2cppOptimizeSize") || (development && !HasFlag("-il2cppFasterRuntime"));
            Run(development, ParseCompression(GetArg("-developmentCompression")), optimizeSize);
        }

        [MenuItem("FrogletTools/Build/WebGL Toybox (Development)", false, 124)]
        [FrogletTool(FrogletToolCategory.Build, Importance = 2,
            Description = "Development WebGL build of the browser Toybox (logging FMOD, profiler).",
            DocPath = "Docs/WEBGL_TOYBOX.md")]
        public static void BuildDevelopment() => Run(development: true, optimizeSize: true);

        [MenuItem("FrogletTools/Build/WebGL Toybox (Development, Brotli)", false, 125)]
        [FrogletTool(FrogletToolCategory.Build, Importance = 2,
            Description = "Development WebGL Toybox build, Brotli-compressed after the build (Unity leaves dev builds uncompressed).",
            DocPath = "Docs/WEBGL_TOYBOX.md")]
        public static void BuildDevelopmentCompressed() =>
            Run(development: true, DevelopmentCompression.Brotli, optimizeSize: true);

        /// <summary>
        /// Unity Build Automation's Pre-Export Method (<c>CosmicShore.Editor.WebToyboxBuild.PreExport</c>)
        /// for the WebGL Toybox target. UBA builds with its own pipeline and reads the GLOBAL settings, so
        /// on its throwaway checkout this rewrites them to match <see cref="Build"/>: the Build Settings
        /// scene list becomes exactly <see cref="Scenes"/> (enabled, in order), and
        /// <see cref="WebToybox.Define"/> is appended to the WebGL scripting defines.
        ///
        /// <para><b>UBA only. Never run it in a developer's editor:</b> it rewrites
        /// <c>EditorBuildSettings.asset</c> and <c>ProjectSettings.asset</c>, which would put the toybox's
        /// define and scene list into every later build from that checkout. No menu item calls it, and it
        /// refuses to run outside batchmode. It throws when a scene is missing, so UBA fails the build
        /// rather than silently building the full game.</para>
        /// </summary>
        public static void PreExport()
        {
            if (!Application.isBatchMode)
                throw new InvalidOperationException(
                    "WebToyboxBuild.PreExport is Unity Build Automation's pre-export step and rewrites the " +
                    "global scene list and scripting defines. It refuses to run in an interactive editor; use " +
                    "FrogletTools > Build > WebGL Toybox there.");

            string[] scenes = RequireScenes();
            EditorBuildSettings.scenes = scenes.Select(path => new EditorBuildSettingsScene(path, true)).ToArray();

            var webGL = NamedBuildTarget.WebGL;
            var defines = PlayerSettings.GetScriptingDefineSymbols(webGL)
                .Split(new[] { ';' }, StringSplitOptions.RemoveEmptyEntries).ToList();
            if (!defines.Contains(WebToybox.Define))
            {
                defines.Add(WebToybox.Define);
                PlayerSettings.SetScriptingDefineSymbols(webGL, string.Join(";", defines));
            }

            Debug.Log($"[Build] UBA pre-export: WebGL Toybox scene list ({string.Join(", ", scenes)}) and " +
                      $"WebGL defines '{PlayerSettings.GetScriptingDefineSymbols(webGL)}'.");
        }

        // ──────────────────────────────────────────────
        //  Build
        // ──────────────────────────────────────────────

        static void Run(bool development, DevelopmentCompression compression = DevelopmentCompression.None,
            bool optimizeSize = false)
        {
            bool batch = Application.isBatchMode;
            bool ok = false;
            string savedVersion = PlayerSettings.bundleVersion;
            Il2CppCodeGeneration savedCodeGeneration = PlayerSettings.GetIl2CppCodeGeneration(NamedBuildTarget.WebGL);
            bool codeGenerationChanged = false;

            try
            {
                if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.WebGL, BuildTarget.WebGL))
                    throw new InvalidOperationException(
                        "Web Build Support is not installed for this editor. Unity Hub > Installs > this " +
                        "version > Add modules > Web Build Support.");

                // Switching platform reimports every asset, so it is a deliberate step done once per
                // machine, never a side effect of a build menu. Batchmode passes -buildTarget WebGL.
                if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.WebGL)
                    throw new InvalidOperationException(
                        "The editor is not on Web. File > Build Profiles > Web > Switch Platform (it reimports " +
                        "assets once), then build again. Batchmode: pass -buildTarget WebGL.");

                string outputFolder = GetArg("-buildOutput") ?? DefaultOutputFolder;
                string version = GetArg("-buildVersion");
                string[] scenes = RequireScenes();

                if (PlayerSettings.WebGL.template != Template)
                    Debug.LogWarning($"[Build] WebGL template is '{PlayerSettings.WebGL.template}', not '{Template}'. " +
                                     "The website's loader page needs the FrogletToybox template's canvas and messages.");

                if (!string.IsNullOrWhiteSpace(version))
                    PlayerSettings.bundleVersion = version;

                Directory.CreateDirectory(outputFolder);
                var options = new BuildPlayerOptions
                {
                    scenes = scenes,
                    locationPathName = outputFolder,
                    target = BuildTarget.WebGL,
                    targetGroup = BuildTargetGroup.WebGL,
                    options = development ? BuildOptions.Development : BuildOptions.None,
                    extraScriptingDefines = new[] { WebToybox.Define },
                };

                Debug.Log($"[Build] WebGL Toybox {(development ? "Development" : "Release")} " +
                          $"{PlayerSettings.bundleVersion} -> {Path.GetFullPath(outputFolder)}  " +
                          $"({scenes.Length} scenes, define {WebToybox.Define})");

                if (optimizeSize && development && savedCodeGeneration != Il2CppCodeGeneration.OptimizeSize)
                {
                    PlayerSettings.SetIl2CppCodeGeneration(NamedBuildTarget.WebGL, Il2CppCodeGeneration.OptimizeSize);
                    codeGenerationChanged = true;
                }
                else if (optimizeSize && !development)
                    Debug.LogWarning("[Build] -il2cppOptimizeSize is ignored on a release build.");

                BuildReport build;
                using (UnityPipelineReleaseGuard.DeclareBuildScenes(scenes))
                    build = BuildPipeline.BuildPlayer(options);

                BuildSummary summary = build.summary;
                if (summary.result != BuildResult.Succeeded)
                    throw new Exception($"Build {summary.result}. {summary.totalErrors} error(s). See the log above.");

                Debug.Log($"[Build] Succeeded in {summary.totalTime:hh\\:mm\\:ss}. " +
                          $"Size: {summary.totalSize / (1024f * 1024f):F1} MB. Output: {Path.GetFullPath(outputFolder)}");

                if (development && compression != DevelopmentCompression.None)
                    CompressDevelopmentBuild(outputFolder, compression);
                else if (compression != DevelopmentCompression.None)
                    Debug.LogWarning("[Build] -developmentCompression is ignored on a release build: Unity compresses " +
                                     "it with the committed Compression Format.");

                WriteBuildManifest(outputFolder, development, scenes,
                    development ? compression : DevelopmentCompression.None);
                AppendManifestLine(outputFolder,
                    $"il2cppCodeGeneration={PlayerSettings.GetIl2CppCodeGeneration(NamedBuildTarget.WebGL)}");
                ok = true;
            }
            catch (Exception ex)
            {
                Debug.LogError($"[Build] WebGL Toybox FAILED: {ex.Message}\n{ex}");
                if (!batch) EditorUtility.DisplayDialog("WebGL Toybox build stopped", ex.Message, "OK");
            }
            finally
            {
                PlayerSettings.bundleVersion = savedVersion;
                // Put back only what this build changed, so a plain build leaves ProjectSettings.asset untouched.
                if (codeGenerationChanged)
                    PlayerSettings.SetIl2CppCodeGeneration(NamedBuildTarget.WebGL, savedCodeGeneration);
            }

            if (batch) EditorApplication.Exit(ok ? 0 : 1);
        }

        /// <summary>Every toybox scene, checked to exist; throws naming the missing one.</summary>
        static string[] RequireScenes()
        {
            foreach (string path in Scenes)
                if (AssetDatabase.LoadAssetAtPath<SceneAsset>(path) == null)
                    throw new FileNotFoundException(
                        $"The browser Toybox needs {path}, and there is no scene there. Update WebToyboxBuild.Scenes.");
            return Scenes.ToArray();
        }

        // ──────────────────────────────────────────────
        //  Development compression
        // ──────────────────────────────────────────────

        static DevelopmentCompression ParseCompression(string value)
        {
            if (string.IsNullOrWhiteSpace(value) || value.Equals("none", StringComparison.OrdinalIgnoreCase))
                return DevelopmentCompression.None;
            if (value.Equals("brotli", StringComparison.OrdinalIgnoreCase) || value.Equals("br", StringComparison.OrdinalIgnoreCase))
                return DevelopmentCompression.Brotli;
            if (value.Equals("gzip", StringComparison.OrdinalIgnoreCase) || value.Equals("gz", StringComparison.OrdinalIgnoreCase))
                return DevelopmentCompression.Gzip;
            throw new ArgumentException($"-developmentCompression '{value}': use brotli, gzip or none.");
        }

        /// <summary>
        /// Compresses a finished development build's files in place, as a release build ships them: each of
        /// <see cref="CompressedSuffixes"/> becomes <c>name.br</c> (Brotli, the editor's own brotli tool) or
        /// <c>name.gz</c> (gzip), the original is deleted, and <c>index.html</c> is pointed at the new names.
        /// Throws when <c>index.html</c> does not name a file, since that page would never load.
        /// </summary>
        static void CompressDevelopmentBuild(string outputFolder, DevelopmentCompression compression)
        {
            var clock = System.Diagnostics.Stopwatch.StartNew();
            string buildDir = Path.Combine(outputFolder, "Build");
            string indexPath = Path.Combine(outputFolder, "index.html");
            string extension = compression == DevelopmentCompression.Brotli ? ".br" : ".gz";

            // A development build writes its files uncompressed, so any .br or .gz already here is an earlier
            // build's under an older hash. Left in place, Build/ would hold two .data files and the page and
            // publish_toybox.py could not tell which is current.
            foreach (string stale in Directory.GetFiles(buildDir)
                         .Where(f => f.EndsWith(".br", StringComparison.OrdinalIgnoreCase) ||
                                     f.EndsWith(".gz", StringComparison.OrdinalIgnoreCase)))
                File.Delete(stale);

            string[] files = Directory.GetFiles(buildDir)
                .Where(f => CompressedSuffixes.Any(s => f.EndsWith(s, StringComparison.OrdinalIgnoreCase)))
                .ToArray();
            if (files.Length == 0)
                throw new FileNotFoundException($"{buildDir} holds no .data, .wasm or .framework.js to compress.");

            string index = File.ReadAllText(indexPath);
            foreach (string file in files)
                if (!index.Contains(Path.GetFileName(file)))
                    throw new InvalidOperationException(
                        $"index.html does not name {Path.GetFileName(file)}, so it cannot be pointed at the compressed " +
                        "file. Check the FrogletToybox template's *_FILENAME tags.");

            long before = files.Sum(f => new FileInfo(f).Length);
            if (compression == DevelopmentCompression.Brotli)
                CompressBrotli(files, extension, ReadQuality());
            else
                foreach (string file in files)
                    CompressGzip(file, file + extension);

            foreach (string file in files)
            {
                string name = Path.GetFileName(file);
                index = index.Replace(name, name + extension);
                File.Delete(file);
            }
            File.WriteAllText(indexPath, index);

            long after = files.Sum(f => new FileInfo(f + extension).Length);
            Debug.Log($"[Build] Development build compressed ({compression}) in {clock.Elapsed:mm\\:ss}: " +
                      $"{before / (1024f * 1024f):F1} MB -> {after / (1024f * 1024f):F1} MB. Serve it with Content-Encoding " +
                      "(publish_toybox.py serve does).");
        }

        static int ReadQuality()
        {
            string value = GetArg("-compressionQuality");
            if (value == null) return DefaultBrotliQuality;
            if (int.TryParse(value, out int quality) && quality >= 0 && quality <= 11) return quality;
            throw new ArgumentException($"-compressionQuality '{value}': Brotli quality is 0 to 11.");
        }

        /// <summary>Runs the brotli tool that ships with Web Build Support, one process per file at once (the
        /// tool is single-threaded, and the .data and .wasm are each about 300 MB in a development build).</summary>
        static void CompressBrotli(string[] files, string extension, int quality)
        {
            string tool = BrotliToolPath();
            var processes = files.Select(file => System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
            {
                FileName = tool,
                // Web Build Support's brotli is an old build: long flags only, no positional input.
                Arguments = $"--force --quality {quality} --input \"{file}\" --output \"{file + extension}\"",
                UseShellExecute = false,
                CreateNoWindow = true,
                RedirectStandardError = true,
            })).ToArray();

            for (int i = 0; i < processes.Length; i++)
            {
                using var process = processes[i];
                string errors = process.StandardError.ReadToEnd();
                process.WaitForExit();
                if (process.ExitCode != 0 || !File.Exists(files[i] + extension))
                    throw new Exception($"brotli failed on {Path.GetFileName(files[i])} (exit {process.ExitCode}): {errors}");
            }
        }

        static string BrotliToolPath()
        {
            string platform = Application.platform switch
            {
                RuntimePlatform.WindowsEditor => "win_x86_64/brotli.exe",
                RuntimePlatform.OSXEditor => "macos/brotli",
                _ => "linux_x86_64/brotli",
            };
            string root = BuildPipeline.GetPlaybackEngineDirectory(BuildTarget.WebGL, BuildOptions.None);
            string tool = Path.Combine(root, "BuildTools", "Brotli", platform);
            if (!File.Exists(tool))
                throw new FileNotFoundException(
                    $"No brotli tool at {tool} (it ships with Web Build Support). Use -developmentCompression gzip.");
            return tool;
        }

        static void CompressGzip(string source, string destination)
        {
            using var input = File.OpenRead(source);
            using var output = File.Create(destination);
            using var gzip = new GZipStream(output, System.IO.Compression.CompressionLevel.Optimal);
            input.CopyTo(gzip);
        }

        // ──────────────────────────────────────────────
        //  Manifest
        // ──────────────────────────────────────────────

        // Read by name, so the manifest names whatever this editor has without the script depending on
        // API newer than the editor it compiles in (the memory settings arrived in 2021.2).
        static readonly string[] ManifestSettings =
        {
            "compressionFormat", "decompressionFallback", "nameFilesAsHashes", "dataCaching",
            "exceptionSupport", "template", "initialMemorySize", "maximumMemorySize", "memoryGrowthMode",
            "powerPreference", "threadsSupport",
        };

        /// <summary>
        /// Drops a manifest next to the player, recording what was built and with which WebGL settings,
        /// so a deployed build can be traced to its commit and configuration.
        /// </summary>
        static void WriteBuildManifest(string outputFolder, bool development, string[] scenes,
            DevelopmentCompression compression)
        {
            try
            {
                var text = new StringBuilder()
                    .Append($"version={PlayerSettings.bundleVersion}\n")
                    .Append($"unity={Application.unityVersion}\n")
                    .Append("target=WebGL\n")
                    .Append($"configuration={(development ? "development" : "release")}\n")
                    .Append($"developmentCompression={compression.ToString().ToLowerInvariant()}\n")
                    .Append($"define={WebToybox.Define}\n")
                    .Append($"scenes={string.Join(",", scenes)}\n");

                foreach (string name in ManifestSettings)
                {
                    var property = typeof(PlayerSettings.WebGL).GetProperty(name, BindingFlags.Public | BindingFlags.Static);
                    text.Append($"webgl.{name}={(property != null ? property.GetValue(null) : "n/a")}\n");
                }

                text.Append($"webgl.codeOptimization={CodeOptimization()}\n")
                    .Append($"commit={GetArg("-buildCommit") ?? "unknown"}\n")
                    .Append($"builtAtUtc={DateTime.UtcNow:o}\n");

                File.WriteAllText(Path.Combine(outputFolder, "build_manifest.txt"), text.ToString());
            }
            catch (Exception ex)
            {
                // A missing manifest is not worth failing a good build over.
                Debug.LogWarning($"[Build] Could not write build manifest: {ex.Message}");
            }
        }

        static void AppendManifestLine(string outputFolder, string line)
        {
            string path = Path.Combine(outputFolder, "build_manifest.txt");
            if (File.Exists(path)) File.AppendAllText(path, line + "\n");
        }

        // UnityEditor.WebGL.UserBuildSettings lives in the Web module's editor extension, which exists only
        // where Web Build Support is installed, so it is reached by reflection (as the Android build
        // reaches its debug-symbol settings).
        static string CodeOptimization()
        {
            var type = AppDomain.CurrentDomain.GetAssemblies()
                .Select(a => a.GetType("UnityEditor.WebGL.UserBuildSettings", false))
                .FirstOrDefault(t => t != null);
            var property = type?.GetProperty("codeOptimization", BindingFlags.Public | BindingFlags.Static);
            return property != null ? property.GetValue(null)?.ToString() ?? "n/a" : "n/a";
        }

        // ──────────────────────────────────────────────
        //  CLI args
        // ──────────────────────────────────────────────

        static string GetArg(string name)
        {
            string[] args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++)
                if (string.Equals(args[i], name, StringComparison.OrdinalIgnoreCase))
                    return args[i + 1];
            return null;
        }

        static bool HasFlag(string name) =>
            Environment.GetCommandLineArgs().Any(a => string.Equals(a, name, StringComparison.OrdinalIgnoreCase));
    }
}
