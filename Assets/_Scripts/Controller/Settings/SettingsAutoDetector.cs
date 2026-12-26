using System.Text.RegularExpressions;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// First-pass "Auto-Detect Best Settings" - an instant <see cref="SystemInfo"/> heuristic that
    /// recommends a quality preset (and sensible display/perf defaults) for this machine. CPU core
    /// count is weighted heavily and VRAM lightly, then the result is scaled against how many
    /// PIXELS this display actually asks us to fill. For an accurate result the player can follow
    /// up with the in-scene Benchmark, which measures real frame cost.
    ///
    /// The pixel term is not cosmetic. A machine's capability score says nothing about its display,
    /// and the two are wildly decoupled: a Retina MacBook and a 1080p desktop can score identically
    /// while the Mac is asked to render ~4x the pixels every frame. Since the rendering frontier on
    /// this title was suspected to be transparent-prism overdraw (Docs/archive/PERFORMANCE_LOG_2026.md §0.6, capture #4; never confirmed),
    /// pixel count is a first-order framerate term - so the recommendation budgets it explicitly
    /// via render scale and MSAA rather than pretending every display is 1080p.
    ///
    /// <para><b>Device tiers.</b> The capability score is desktop-shaped: it counts CORES, and a
    /// budget Android phone has more of them (8 slow) than an iPhone (2 fast + 4 efficiency), so it
    /// ranked a 4 GB Samsung above an iPhone. <see cref="RecommendSettings"/> therefore asks the
    /// device's <see cref="PlatformProfileSO"/> first (<c>PlatformProfile.Current</c>): a profile that
    /// keeps <c>useCapabilityHeuristic</c> (Desktop, MobileHigh) gets exactly the heuristic below, and
    /// one that turns it off (MobileLow) gets its own authored recommendation
    /// (<see cref="RecommendFromProfile"/>). <c>Docs/PLATFORM_UNIFICATION.md</c> §1.3, §3.</para>
    /// </summary>
    public static class SettingsAutoDetector
    {
        // ── Pixel budgets ──────────────────────────────────────────────
        // Rendered pixels per frame each tier is willing to pay for, BEFORE upscaling to the
        // display. Anything above its budget gets a render-scale reduction; anything below renders
        // native (we never supersample by default). Reference points: 1080p = 2.07M,
        // 1440p = 3.69M, 4K = 8.29M, 16" MacBook Pro native = 7.72M, 5K = 14.75M.
        const long PixelBudgetVeryLow = 1_300_000;
        const long PixelBudgetLow = 2_100_000;
        const long PixelBudgetMedium = 2_100_000;
        const long PixelBudgetHigh = 3_700_000;
        const long PixelBudgetVeryHigh = 5_500_000;
        const long PixelBudgetUltra = 8_300_000;

        /// <summary>
        /// Ceiling on any tier's budget when the GPU is built into the CPU. The capability score counts cores and
        /// RAM, so a 12-thread laptop with no graphics card scores High and was told to draw 1080p at 4x MSAA: on a
        /// Ryzen 5 7530U that is 31.4 ms of GPU for 4.0 ms of CPU in Skim Race (31 fps, bugledger/bidipta,
        /// 2026-12-24). Same number as the low device tier's budget; 1080p lands at 79%.
        /// </summary>
        const long PixelBudgetIntegratedGpu = 1_300_000;

        /// <summary>Never drop render scale below this - past it the neon/prism edges fall apart.</summary>
        const int MinRenderScalePercent = 50;

        // MSAA cost scales with the pixels it resolves, so the AA choice reads the EFFECTIVE
        // (post-render-scale) pixel count rather than the tier alone.
        const long MsaaModeratePixels = 3_700_000;  // above 1440p-equivalent: 4x -> 2x
        const long MsaaHeavyPixels = 5_500_000;     // well above that: drop to post-process AA

        /// <summary>Rough capability score 0..7 from cores (CPU-bound → heaviest), RAM, then VRAM.</summary>
        public static int CapabilityScore()
        {
            int cores = SystemInfo.processorCount;
            long ram = SystemInfo.systemMemorySize;     // MB
            long vram = SystemInfo.graphicsMemorySize;  // MB

            int score = 0;
            if (cores >= 12) score += 3;
            else if (cores >= 8) score += 2;
            else if (cores >= 4) score += 1;

            if (ram >= 16000) score += 2;
            else if (ram >= 8000) score += 1;

            if (vram >= 8000) score += 2;
            else if (vram >= 4000) score += 1;

            return Mathf.Clamp(score, 0, 7);
        }

        public static QualityPresetSetting RecommendPreset()
        {
            return CapabilityScore() switch
            {
                <= 1 => QualityPresetSetting.VeryLow,
                2 => QualityPresetSetting.Low,
                3 => QualityPresetSetting.Medium,
                4 or 5 => QualityPresetSetting.High,
                6 => QualityPresetSetting.VeryHigh,
                _ => QualityPresetSetting.Ultra,
            };
        }

        /// <summary>
        /// Native pixels this machine will be asked to fill. Reads the same source
        /// <see cref="GraphicsSettingsApplier.ApplyDisplay"/> resolves "native" from, so the budget
        /// below and the resolution actually set can never disagree. Returns 0 when no display is
        /// available (batch mode / CI), which callers treat as "no pixel information".
        /// </summary>
        public static long NativePixelCount()
        {
            long w = Display.main != null ? Display.main.systemWidth : Screen.currentResolution.width;
            long h = Display.main != null ? Display.main.systemHeight : Screen.currentResolution.height;
            return w > 0 && h > 0 ? w * h : 0L;
        }

        /// <summary>Pixels-per-frame this tier is willing to render before upscaling.</summary>
        public static long PixelBudgetFor(QualityPresetSetting preset) => preset switch
        {
            QualityPresetSetting.VeryLow => PixelBudgetVeryLow,
            QualityPresetSetting.Low => PixelBudgetLow,
            QualityPresetSetting.Medium => PixelBudgetMedium,
            QualityPresetSetting.High => PixelBudgetHigh,
            QualityPresetSetting.VeryHigh => PixelBudgetVeryHigh,
            _ => PixelBudgetUltra,
        };

        // Matched against the name with (R), (TM) and repeated spaces removed. Intel's cards are Arc A/B + three digits
        // and Iris Xe MAX; every other Intel GPU is built in. AMD's built-in ones are "Radeon Graphics", "Radeon (RX)
        // Vega <n> Graphics", "Radeon R2-R7 Graphics" and "Radeon 6xxM-8xxM"; its cards say RX, Pro or HD.
        static readonly Regex IntelGpu = new(@"\bintel\b", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);
        static readonly Regex IntelCard = new(@"\barc (pro )?[ab]\d{2,3}|\biris xe max\b",
            RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);
        static readonly Regex AmdBuiltIn = new(
            @"\bradeon (graphics\b|(rx )?vega \d{1,2} (mobile )?graphics\b|r[2-7] graphics\b|[678]\d0m\b)",
            RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);

        /// <summary>
        /// True when <paramref name="graphicsDeviceName"/> (<c>SystemInfo.graphicsDeviceName</c>) is a PC GPU built into
        /// the CPU, which shares the CPU's memory: MSAA and full-resolution HDR cost it far more than a card. Judged by
        /// name because Unity reports no such flag. An unknown name is taken for a card, so it changes nothing.
        /// </summary>
        public static bool IsIntegratedGpu(string graphicsDeviceName)
        {
            if (string.IsNullOrEmpty(graphicsDeviceName)) return false;
            string name = Regex.Replace(graphicsDeviceName, @"\((r|tm)\)", " ", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);
            name = Regex.Replace(name, @"\s+", " ");
            if (IntelGpu.IsMatch(name)) return !IntelCard.IsMatch(name);
            return AmdBuiltIn.IsMatch(name);
        }

        /// <summary>
        /// Render scale (percent) that brings <paramref name="nativePixels"/> down to the tier's
        /// budget. Render scale is a LINEAR factor on each axis, so the area ratio is square-rooted.
        /// Clamped to [<see cref="MinRenderScalePercent"/>, 100] - we downscale to protect the
        /// framerate but never supersample uninvited. A pixel count of 0 (no display) means
        /// "unknown", which yields 100 rather than a guess.
        /// </summary>
        public static int RecommendRenderScalePercent(QualityPresetSetting preset, long nativePixels) =>
            RecommendRenderScalePercent(PixelBudgetFor(preset), nativePixels, MinRenderScalePercent);

        /// <summary>
        /// Render scale (percent) that brings <paramref name="nativePixels"/> down to
        /// <paramref name="pixelBudget"/>, clamped to [<paramref name="minPercent"/>, 100]. The
        /// tier-agnostic core of <see cref="RecommendRenderScalePercent(QualityPresetSetting, long)"/>.
        /// </summary>
        public static int RecommendRenderScalePercent(long pixelBudget, long nativePixels, int minPercent)
        {
            if (nativePixels <= 0) return 100;
            if (nativePixels <= pixelBudget) return 100;

            int percent = Mathf.RoundToInt(Mathf.Sqrt((float)pixelBudget / nativePixels) * 100f);
            return Mathf.Clamp(percent, minPercent, 100);
        }

        /// <summary>
        /// AA mode for a tier that is actually rendering <paramref name="effectivePixels"/> per
        /// frame (i.e. native pixels already reduced by render scale). MSAA resolves every one of
        /// those pixels, so a high-DPI panel steps down the sample count instead of paying 4x
        /// on 4x the pixels.
        /// </summary>
        public static AntiAliasingSetting RecommendAntiAliasing(QualityPresetSetting preset, long effectivePixels)
        {
            if (preset < QualityPresetSetting.Medium) return AntiAliasingSetting.FXAA;
            if (preset < QualityPresetSetting.High) return AntiAliasingSetting.SMAA;

            if (effectivePixels > MsaaHeavyPixels) return AntiAliasingSetting.SMAA;
            if (effectivePixels > MsaaModeratePixels) return AntiAliasingSetting.MSAA2x;
            return AntiAliasingSetting.MSAA4x;
        }

        /// <summary>
        /// Full recommended snapshot for THIS device: the device tier's authored recommendation when
        /// its profile has one, otherwise the capability heuristic (<see cref="RecommendByCapability"/>,
        /// which is also what every device got before tiers existed, and what Desktop and MobileHigh
        /// still get).
        /// </summary>
        public static GraphicsSettingsData RecommendSettings() => RecommendSettings(NativePixelCount());

        /// <summary><see cref="RecommendSettings()"/> for a display of <paramref name="nativePixels"/>.</summary>
        public static GraphicsSettingsData RecommendSettings(long nativePixels)
        {
            var profile = PlatformProfile.Current;
            bool integratedGpu = IsIntegratedGpu(SystemInfo.graphicsDeviceName);
            if (!profile) return RecommendByCapability(integratedGpu, nativePixels);

            var auto = profile.AutoDetect;
            return auto.UseCapabilityHeuristic
                ? RecommendByCapability(integratedGpu, nativePixels)
                : RecommendFromProfile(auto, nativePixels, MonitorRefreshHz(), SystemInfo.processorCount);
        }

        /// <summary>
        /// A profile's authored recommendation: its preset, AA and frame cap, and a render scale that
        /// fits <paramref name="nativePixels"/> into its pixel budget, upscaled with the profile's
        /// filter when scaled. Display and CPU knobs follow the same rules as the heuristic.
        /// </summary>
        public static GraphicsSettingsData RecommendFromProfile(in PlatformAutoDetect auto, long nativePixels,
                                                                int monitorHz, int cores)
        {
            var d = new GraphicsSettingsData
            {
                QualityPreset = auto.Preset,
                DisplayMode = DisplayModeSetting.Borderless,
                VSync = VSyncSetting.On,
                ResolutionWidth = 0,   // native
                ResolutionHeight = 0,
                RefreshRateHz = 0,     // native
                AntiAliasing = auto.AntiAliasing,
            };

            int cap = Mathf.Max(1, auto.MaxTargetFrameRate);
            d.TargetFrameRate = monitorHz > 0 ? Mathf.Min(monitorHz, cap) : Mathf.Min(60, cap);

            ApplyCpuKnobs(d, cores);

            d.RenderScalePercent = RecommendRenderScalePercent(auto.PixelBudget, nativePixels,
                auto.MinRenderScalePercent);
            d.Upscaling = d.RenderScalePercent < 100 ? auto.UpscalingWhenScaled : UpscalingSetting.Auto;
            return d;
        }

        /// <summary>True when the two draw the picture equally finely: the same render scale, upscaler and AA, the three
        /// values that are fitted to the display.</summary>
        public static bool SameFit(GraphicsSettingsData a, GraphicsSettingsData b) =>
            a.RenderScalePercent == b.RenderScalePercent && a.Upscaling == b.Upscaling && a.AntiAliasing == b.AntiAliasing;

        /// <summary>Gives <paramref name="to"/> the render scale, upscaler and AA of <paramref name="from"/>.</summary>
        public static void CopyFit(GraphicsSettingsData from, GraphicsSettingsData to)
        {
            to.RenderScalePercent = from.RenderScalePercent;
            to.Upscaling = from.Upscaling;
            to.AntiAliasing = from.AntiAliasing;
        }

        /// <summary>The display's refresh rate in Hz, or 0 when unknown.</summary>
        static int MonitorRefreshHz() =>
            Mathf.RoundToInt((float)Screen.currentResolution.refreshRateRatio.value);

        /// <summary>
        /// The capability-score heuristic: preset + native display + a refresh-rate-aware cap + CPU
        /// knobs. Every device's recommendation before tiers existed; still Desktop's and
        /// MobileHigh's (their profiles keep <c>useCapabilityHeuristic</c>).
        /// </summary>
        public static GraphicsSettingsData RecommendByCapability() =>
            RecommendByCapability(IsIntegratedGpu(SystemInfo.graphicsDeviceName));

        /// <summary><see cref="RecommendByCapability()"/> for a GPU that is, or is not, built into the CPU.</summary>
        public static GraphicsSettingsData RecommendByCapability(bool integratedGpu) =>
            RecommendByCapability(integratedGpu, NativePixelCount());

        static GraphicsSettingsData RecommendByCapability(bool integratedGpu, long nativePixels)
        {
            var d = new GraphicsSettingsData
            {
                QualityPreset = RecommendPreset(),
                DisplayMode = DisplayModeSetting.Borderless,
                VSync = VSyncSetting.On,
                ResolutionWidth = 0,   // native
                ResolutionHeight = 0,
                RefreshRateHz = 0,     // native
            };

            // Frame cap follows the monitor (clamped to a sane 120 ceiling for a CPU-bound title).
            int monitorHz = MonitorRefreshHz();
            d.TargetFrameRate = monitorHz > 0 ? Mathf.Min(monitorHz, 120) : 60;

            ApplyCpuKnobs(d, SystemInfo.processorCount);

            // Pixel budget: a high-DPI panel (any Retina Mac, any 4K monitor) renders far more
            // pixels than the capability score knows about. Scale down to the tier's budget and
            // pick an upscaler when we do, so the display still gets a full-resolution image.
            FitToPixels(d, nativePixels, integratedGpu);
            return d;
        }

        /// <summary>
        /// Writes the render scale, upscaler and AA that fit <paramref name="nativePixels"/> into the budget of
        /// <paramref name="d"/>'s preset. A built-in GPU gets a smaller budget, the plain upscaler and FXAA. Only how
        /// finely the picture is drawn: the preset, and so everything that is IN the picture, is untouched.
        /// </summary>
        public static void FitToPixels(GraphicsSettingsData d, long nativePixels, bool integratedGpu)
        {
            long budget = PixelBudgetFor(d.QualityPreset);
            if (integratedGpu) budget = System.Math.Min(budget, PixelBudgetIntegratedGpu);

            d.RenderScalePercent = RecommendRenderScalePercent(budget, nativePixels, MinRenderScalePercent);
            d.Upscaling = d.RenderScalePercent >= 100 ? UpscalingSetting.Auto
                : integratedGpu ? UpscalingSetting.Linear : UpscalingSetting.FSR;

            // Match AA to what we will actually be resolving, not to the tier in the abstract.
            long scale = d.RenderScalePercent;
            long effectivePixels = nativePixels > 0 ? nativePixels * scale * scale / 10_000L : 0L;
            d.AntiAliasing = integratedGpu ? AntiAliasingSetting.FXAA : RecommendAntiAliasing(d.QualityPreset, effectivePixels);
        }

        /// <summary>CPU knobs scale with core count - the real lever on this engine.</summary>
        static void ApplyCpuKnobs(GraphicsSettingsData d, int cores)
        {
            if (cores >= 8)
            {
                d.EcosystemDensity = EcosystemDensitySetting.Lush;
                d.PhysicsDetail = PhysicsDetailSetting.High;
                d.AiCrowdSize = 4;
                d.AdaptivePerformance = AdaptivePerformanceSetting.Balanced;
            }
            else if (cores >= 4)
            {
                d.EcosystemDensity = EcosystemDensitySetting.Normal;
                d.PhysicsDetail = PhysicsDetailSetting.High;
                d.AiCrowdSize = 3;
                d.AdaptivePerformance = AdaptivePerformanceSetting.Balanced;
            }
            else
            {
                d.EcosystemDensity = EcosystemDensitySetting.Sparse;
                d.PhysicsDetail = PhysicsDetailSetting.Low;
                d.AiCrowdSize = 1;
                d.AdaptivePerformance = AdaptivePerformanceSetting.Aggressive;
            }
        }
    }
}
