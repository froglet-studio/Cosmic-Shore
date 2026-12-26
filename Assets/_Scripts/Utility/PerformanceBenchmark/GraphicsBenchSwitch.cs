#if UNITY_EDITOR || DEVELOPMENT_BUILD
using CosmicShore.Core;
using CosmicShore.Data;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace CosmicShore.Utility.PerformanceBenchmark
{
    /// <summary>
    /// The DiagnosticsHUD <c>gfxbench scale70 | medium | msaa-off | shipped</c> console command: draw with one graphics
    /// setting changed, or with this device's own saved settings again. It lets the phone bench read the GPU cost of
    /// render scale, the Medium preset (baked sky) and MSAA in one grown world, as A/Bs whose B arm is "shipped"
    /// (<c>Tools/Perf/phone_bench/fold8_gpu_settings.json</c>, Docs/perf/PHONE_BENCH.md section 4).
    ///
    /// It goes through <see cref="GraphicsSettingsApplier"/>, never the <see cref="DisplayGraphicsSettings"/> setters:
    /// those save to PlayerPrefs, so a run that died half-way would leave the phone on the bench's settings. The answer
    /// of every command names what is drawn (screen, render scale, AA), and the A/B file keeps it per recording.
    /// </summary>
    public static class GraphicsBenchSwitch
    {
        public const string CommandName = "gfxbench";
        const string Usage = "usage: gfxbench <scale70 | medium | msaa-off | shipped>";

        /// <summary>Unity's quality level before the first change, or -1 while nothing is changed. A saved Custom
        /// preset never sets the level itself, so the way back from Medium has to.</summary>
        static int s_shippedLevel = -1;

        public static string Handle(string[] args)
        {
            var settings = DisplayGraphicsSettings.Instance;
            if (!settings) return "no DisplayGraphicsSettings yet";
            if (args is not { Length: 1 }) return $"{Describe(settings.Current)} | {Usage}";

            string name = args[0].ToLowerInvariant();
            if (name == "shipped")
            {
                Restore();
                return $"shipped: {Describe(settings.Current)}";
            }

            var changed = Variant(settings.Current, name);
            if (changed == null) return Usage;
            Hold();
            QualitySettings.SetQualityLevel(s_shippedLevel, true); // each variant starts from the shipped level
            GraphicsSettingsApplier.ApplyQuality(changed);
            return $"{name}: {Describe(changed)}";
        }

        /// <summary>A copy of <paramref name="shipped"/> with one change, built as the settings panel's own setters
        /// would; null for an unknown name. <paramref name="shipped"/> is never written.</summary>
        public static GraphicsSettingsData Variant(GraphicsSettingsData shipped, string name)
        {
            var d = shipped.Clone();
            switch (name)
            {
                case "scale70":
                    d.RenderScalePercent = 70;
                    break;
                case "msaa-off":
                    d.AntiAliasing = AntiAliasingSetting.Off;
                    break;
                case "medium":
                    d.QualityPreset = d.BasePreset = QualityPresetSetting.Medium;
                    GraphicsCuts.For(QualityPresetSetting.Medium)?.ApplyPickTo(d);
                    return d;
                default:
                    return null;
            }
            d.BasePreset = shipped.EffectivePreset; // a hand change keeps the cuts of the preset it started from
            d.QualityPreset = QualityPresetSetting.Custom;
            return d;
        }

        /// <summary>This device's saved settings again, if they were changed here (the HUD going down, a scene change,
        /// the bench finishing).</summary>
        public static void Restore()
        {
            if (s_shippedLevel < 0) return;
            SceneManager.activeSceneChanged -= OnActiveSceneChanged;
            QualitySettings.SetQualityLevel(s_shippedLevel, true);
            s_shippedLevel = -1;
            if (DisplayGraphicsSettings.Instance)
                GraphicsSettingsApplier.ApplyQuality(DisplayGraphicsSettings.Instance.Current);
        }

        static void Hold()
        {
            if (s_shippedLevel >= 0) return;
            s_shippedLevel = QualitySettings.GetQualityLevel();
            SceneManager.activeSceneChanged += OnActiveSceneChanged;
        }

        static void OnActiveSceneChanged(Scene from, Scene to) => Restore();

        static string Describe(GraphicsSettingsData d) =>
            $"screen {Screen.width}x{Screen.height}, render scale {d.RenderScalePercent}% {d.Upscaling}, AA {d.AntiAliasing}, " +
            $"preset {d.QualityPreset} (cuts of {d.EffectivePreset}), quality level {QualitySettings.GetQualityLevel()}";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            SceneManager.activeSceneChanged -= OnActiveSceneChanged;
            s_shippedLevel = -1;
        }
    }
}
#endif
