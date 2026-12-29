using System;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// Device-local settings store for Display, Graphics, and the CPU/simulation "Performance" tab.
    /// Sibling to <see cref="GameSetting"/> (which owns the cloud-roaming audio/input prefs); this
    /// one is PlayerPrefs-only by design - resolution / quality / framerate are per-device and must
    /// not roam. Auto-instantiating <see cref="SingletonPersistent{T}"/>, so it needs no DI wiring.
    ///
    /// On first run it seeds from <see cref="SettingsAutoDetector"/>; thereafter it loads the saved
    /// snapshot and applies it via <see cref="GraphicsSettingsApplier"/>. The settings UI reads
    /// <see cref="Current"/> and calls the typed setters, which persist + apply + raise the change
    /// event for the matching consumer.
    /// </summary>
    public class DisplayGraphicsSettings : SingletonPersistent<DisplayGraphicsSettings>
    {
        const string P = "gfx.";

        /// <summary>
        /// Schema version of the persisted snapshot. Bump it whenever a saved value needs a
        /// one-time fix-up, and handle that bump in <see cref="Migrate"/>.
        /// </summary>
        const int SettingsVersion = 5;

        GraphicsSettingsData _data = new();

        /// <summary>Live snapshot. Treat as read-only; mutate through the setters so changes persist + apply.</summary>
        public GraphicsSettingsData Current => _data;

        /// <summary>
        /// Zero-wire bootstrap: ensure the settings manager exists and applies saved prefs at startup
        /// even if no one placed it in a scene (SingletonPersistent does not auto-instantiate). Guards
        /// on a live <see cref="Instance"/> so an inspector-placed one wins.
        /// </summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void EnsureExists()
        {
            if (Instance == null)
                new GameObject("[DisplayGraphicsSettings]").AddComponent<DisplayGraphicsSettings>();
        }

        // ── Change events (so consumers react without polling) ──
        public static event Action<GraphicsSettingsData> OnAnySettingChanged;
        public static event Action<EcosystemDensitySetting> OnEcosystemDensityChanged;
        public static event Action<PhysicsDetailSetting> OnPhysicsDetailChanged;
        public static event Action<AdaptivePerformanceSetting> OnAdaptivePerformanceChanged;
        public static event Action<int> OnAiCrowdSizeChanged;
        public static event Action<int> OnVfxDensityChanged;
        public static event Action<float> OnFieldOfViewChanged;

        public override void Awake()
        {
            base.Awake();
            if (Instance != this) return; // duplicate destroyed by base

            if (PlayerPrefs.GetInt(P + "Initialized", 0) == 1)
            {
                Load();
                Migrate();
            }
            else
            {
                _data = SettingsAutoDetector.RecommendSettings();
            }

            GraphicsSettingsApplier.ApplyAll(_data);
            Save(); // persists the first-run auto-detect snapshot too
        }

        #region Apply / persistence

        void Save()
        {
            PlayerPrefs.SetInt(P + "DisplayMode", (int)_data.DisplayMode);
            PlayerPrefs.SetInt(P + "ResW", _data.ResolutionWidth);
            PlayerPrefs.SetInt(P + "ResH", _data.ResolutionHeight);
            PlayerPrefs.SetInt(P + "Refresh", _data.RefreshRateHz);
            PlayerPrefs.SetInt(P + "VSync", (int)_data.VSync);
            PlayerPrefs.SetInt(P + "Fps", _data.TargetFrameRate);
            PlayerPrefs.SetFloat(P + "Fov", _data.FieldOfView);

            PlayerPrefs.SetInt(P + "Preset", (int)_data.QualityPreset);
            PlayerPrefs.SetInt(P + "BasePreset", (int)_data.BasePreset);
            PlayerPrefs.SetInt(P + "AA", (int)_data.AntiAliasing);
            PlayerPrefs.SetInt(P + "RenderScale", _data.RenderScalePercent);
            PlayerPrefs.SetInt(P + "Upscale", (int)_data.Upscaling);
            PlayerPrefs.SetInt(P + "FitScale", _data.FitRenderScaleToScreen ? 1 : 0);
            PlayerPrefs.SetInt(P + "Texture", _data.TextureQuality);

            PlayerPrefs.SetInt(P + "Adaptive", (int)_data.AdaptivePerformance);
            PlayerPrefs.SetInt(P + "Ecosystem", (int)_data.EcosystemDensity);
            PlayerPrefs.SetInt(P + "Physics", (int)_data.PhysicsDetail);
            PlayerPrefs.SetInt(P + "AiCrowd", _data.AiCrowdSize);
            PlayerPrefs.SetInt(P + "Vfx", _data.VfxDensityPercent);

            PlayerPrefs.SetInt(P + "Initialized", 1);
            PlayerPrefs.SetInt(P + "Version", SettingsVersion);
            PlayerPrefs.Save();
        }

        void Load()
        {
            var d = new GraphicsSettingsData();
            d.DisplayMode = (DisplayModeSetting)PlayerPrefs.GetInt(P + "DisplayMode", (int)d.DisplayMode);
            d.ResolutionWidth = PlayerPrefs.GetInt(P + "ResW", d.ResolutionWidth);
            d.ResolutionHeight = PlayerPrefs.GetInt(P + "ResH", d.ResolutionHeight);
            d.RefreshRateHz = PlayerPrefs.GetInt(P + "Refresh", d.RefreshRateHz);
            d.VSync = (VSyncSetting)PlayerPrefs.GetInt(P + "VSync", (int)d.VSync);
            d.TargetFrameRate = PlayerPrefs.GetInt(P + "Fps", d.TargetFrameRate);
            d.FieldOfView = PlayerPrefs.GetFloat(P + "Fov", d.FieldOfView);

            d.QualityPreset = (QualityPresetSetting)PlayerPrefs.GetInt(P + "Preset", (int)d.QualityPreset);
            // Saved before BasePreset existed: a picked preset is its own base, and a Custom one
            // started from the quality level Unity is running (the platform default).
            int basePreset = d.QualityPreset != QualityPresetSetting.Custom
                ? (int)d.QualityPreset
                : QualitySettings.GetQualityLevel();
            d.BasePreset = (QualityPresetSetting)Mathf.Clamp(PlayerPrefs.GetInt(P + "BasePreset", basePreset),
                (int)QualityPresetSetting.VeryLow, (int)QualityPresetSetting.Ultra);
            d.AntiAliasing = (AntiAliasingSetting)PlayerPrefs.GetInt(P + "AA", (int)d.AntiAliasing);
            d.RenderScalePercent = PlayerPrefs.GetInt(P + "RenderScale", d.RenderScalePercent);
            d.Upscaling = (UpscalingSetting)PlayerPrefs.GetInt(P + "Upscale", (int)d.Upscaling);
            d.FitRenderScaleToScreen = PlayerPrefs.GetInt(P + "FitScale", 0) == 1;
            d.TextureQuality = PlayerPrefs.GetInt(P + "Texture", d.TextureQuality);

            d.AdaptivePerformance = (AdaptivePerformanceSetting)PlayerPrefs.GetInt(P + "Adaptive", (int)d.AdaptivePerformance);
            d.EcosystemDensity = (EcosystemDensitySetting)PlayerPrefs.GetInt(P + "Ecosystem", (int)d.EcosystemDensity);
            d.PhysicsDetail = (PhysicsDetailSetting)PlayerPrefs.GetInt(P + "Physics", (int)d.PhysicsDetail);
            d.AiCrowdSize = PlayerPrefs.GetInt(P + "AiCrowd", d.AiCrowdSize);
            d.VfxDensityPercent = PlayerPrefs.GetInt(P + "Vfx", d.VfxDensityPercent);

            _data = d;
        }

        /// <summary>
        /// One-time fix-ups for a snapshot written by an older build. Every install persists the
        /// WHOLE snapshot on first run (see <see cref="Awake"/>), so once a shipped default is on
        /// disk it is indistinguishable from a deliberate pick — a changed default therefore has
        /// to be carried forward explicitly or existing players keep the old value forever.
        /// Mutates <see cref="_data"/> only; the version stamp is written by <see cref="Save"/>,
        /// which <see cref="Awake"/> always calls afterwards.
        /// </summary>
        void Migrate()
        {
            int version = PlayerPrefs.GetInt(P + "Version", 0);
            if (version >= SettingsVersion) return;

            // v1: the default field of view moved 60° → 90°. Only a saved value still sitting on
            // the OLD default was moved — anything else was treated as a lens the player picked.
            if (version < 1 &&
                Mathf.Approximately(_data.FieldOfView, GraphicsSettingsData.LegacyDefaultFieldOfView))
            {
                _data.FieldOfView = GraphicsSettingsData.DefaultFieldOfView;
            }

            // v2: put EVERY player on 90°, by product decision — v1's "a saved value is a
            // deliberate pick" rule did not hold, because the settings panel's own slider shipped
            // authored at 71° (a copy of an audio row), so a value that looks chosen is usually
            // just what the mis-authored control wrote. This deliberately overrides a genuine pick
            // once; the slider still owns it from here, and re-narrowing the lens is one drag away.
            if (version < 2)
            {
                _data.FieldOfView = GraphicsSettingsData.DefaultFieldOfView;
            }

            // v3: device tiers. A device whose profile has its own recommendation (MobileLow) was
            // seeded on first run by the desktop-shaped capability score, which ranked a budget
            // 8-core phone above an iPhone. Re-seed it - but only while the graphics fields still
            // hold exactly what that old auto-detect wrote, i.e. the player never touched them.
            if (version < 3)
                ReseedUntouchedTierGraphics();

            // v4: a GPU built into the CPU was seeded like a graphics card (1080p at 4x MSAA). Same rule as
            // v3: only while the fields still hold exactly what that auto-detect wrote.
            if (version < 4)
                ReseedUntouchedIntegratedGpuGraphics();

            // v5: that fit saw the display once, and in the editor "the display" was the Game view's size at that
            // moment. From here a built-in GPU's scale follows the screen (Update), unless the player set it.
            if (version < 5)
                FollowScreenOnIntegratedGpu();
        }

        /// <summary>
        /// Lets the render scale of a PC whose GPU is built into the CPU follow the screen's size. FXAA on a named preset
        /// is what <see cref="SettingsAutoDetector.FitToPixels"/> wrote there; anything else was picked by the player.
        /// </summary>
        void FollowScreenOnIntegratedGpu()
        {
            if (!UsesHeuristicOnIntegratedGpu()) return;
            if (_data.QualityPreset == QualityPresetSetting.Custom || _data.AntiAliasing != AntiAliasingSetting.FXAA) return;
            _data.FitRenderScaleToScreen = true;
        }

        /// <summary>False for a tier with its own recommendation, which never used the heuristic, and for a simulated
        /// tier, which must not rewrite this machine's saved graphics (<see cref="ReseedUntouchedTierGraphics"/>).</summary>
        static bool UsesHeuristicOnIntegratedGpu()
        {
            if (!SettingsAutoDetector.IsIntegratedGpu(SystemInfo.graphicsDeviceName)) return false;
            var profile = PlatformProfile.Current;
            if (profile && !profile.AutoDetect.UseCapabilityHeuristic) return false;
            return !PlatformProfile.TierOverride.HasValue;
        }

        // The screen size last fitted, and since when (unscaled time) the current one has held still.
        long _fittedPixels, _seenPixels;
        float _seenSince;

        /// <summary>Seconds a new screen size holds before the scale follows it: dragging a window makes one a frame.</summary>
        const float ScreenSettleSeconds = 0.5f;

        void Update()
        {
            if (!_data.FitRenderScaleToScreen) return;

            long pixels = (long)Screen.width * Screen.height;
            if (pixels != _seenPixels)
            {
                _seenPixels = pixels;
                _seenSince = Time.unscaledTime;
            }
            if (pixels == _fittedPixels || Time.unscaledTime - _seenSince < ScreenSettleSeconds) return;

            _fittedPixels = pixels;
            int ceiling = GraphicsCuts.For(_data.EffectivePreset)?.MaxRenderScalePercent ?? 100;
            if (!SettingsAutoDetector.RefitRenderScale(_data, pixels, ceiling)) return;
            Commit(reapplyQuality: true);
            CSDebug.LogVerbose(CSLogChannel.Boot,
                $"[Settings] {Screen.width}x{Screen.height} on a built-in GPU: render scale {_data.RenderScalePercent}% {_data.Upscaling}.");
        }

        /// <summary>
        /// Moves a PC whose GPU is built into the CPU from the old auto-detected render scale, upscaler and AA to the
        /// ones <see cref="SettingsAutoDetector.FitToPixels"/> gives it now. The preset stays, and a machine whose
        /// player changed any of the four keeps all of them.
        /// </summary>
        void ReseedUntouchedIntegratedGpuGraphics()
        {
            if (!UsesHeuristicOnIntegratedGpu()) return;

            var old = SettingsAutoDetector.RecommendByCapability(integratedGpu: false);
            bool untouched = _data.QualityPreset == old.QualityPreset
                             && _data.AntiAliasing == old.AntiAliasing
                             && _data.RenderScalePercent == old.RenderScalePercent
                             && _data.Upscaling == old.Upscaling;
            if (!untouched) return;

            SettingsAutoDetector.FitToPixels(_data, SettingsAutoDetector.NativePixelCount(), integratedGpu: true);

            CSDebug.LogVerbose(CSLogChannel.Boot,
                $"[Settings] Re-seeded graphics for the built-in GPU '{SystemInfo.graphicsDeviceName}': " +
                $"{_data.QualityPreset}, {_data.RenderScalePercent}% {_data.Upscaling}, {_data.AntiAliasing}.");
        }

        /// <summary>
        /// The v3 migration: on a device whose <c>PlatformProfile</c> carries its own recommendation,
        /// replace a still-untouched first-run graphics snapshot (preset, AA, render scale and
        /// upscaler all equal to the capability heuristic's output on this device) with the tier's
        /// recommendation. The frame cap moves with it only if it, too, was never changed. Desktop
        /// and MobileHigh keep the heuristic, so this is a no-op for them.
        /// </summary>
        void ReseedUntouchedTierGraphics()
        {
            var profile = PlatformProfile.Current;
            if (!profile || profile.AutoDetect.UseCapabilityHeuristic) return;

            // A SIMULATED tier (FrogletTools ▸ Performance ▸ Device Tier) must not rewrite this
            // machine's saved graphics: clearing the override would not bring them back, because the
            // migration stamps the settings version and never runs again.
            if (PlatformProfile.TierOverride.HasValue) return;

            var old = SettingsAutoDetector.RecommendByCapability(integratedGpu: false);
            bool untouched = _data.QualityPreset == old.QualityPreset
                             && _data.AntiAliasing == old.AntiAliasing
                             && _data.RenderScalePercent == old.RenderScalePercent
                             && _data.Upscaling == old.Upscaling;
            if (!untouched) return;

            var tier = SettingsAutoDetector.RecommendSettings();
            if (_data.TargetFrameRate == old.TargetFrameRate)
                _data.TargetFrameRate = tier.TargetFrameRate;
            _data.QualityPreset = tier.QualityPreset;
            _data.AntiAliasing = tier.AntiAliasing;
            _data.RenderScalePercent = tier.RenderScalePercent;
            _data.Upscaling = tier.Upscaling;

            CSDebug.LogVerbose(CSLogChannel.Boot,
                $"[Settings] Re-seeded first-run graphics for device tier {PlatformProfile.Tier}: " +
                $"{_data.QualityPreset}, {_data.RenderScalePercent}% {_data.Upscaling}, {_data.AntiAliasing}, " +
                $"{_data.TargetFrameRate} fps cap.");
        }

        void Commit(bool reapplyDisplay = false, bool reapplyQuality = false, bool reapplyFrameRate = false)
        {
            if (reapplyDisplay) GraphicsSettingsApplier.ApplyDisplay(_data);
            if (reapplyQuality) GraphicsSettingsApplier.ApplyQuality(_data);
            if (reapplyFrameRate) GraphicsSettingsApplier.ApplyFrameRate(_data);
            Save();
            OnAnySettingChanged?.Invoke(_data);
        }

        /// <summary>Any individual graphics override flips the preset label to Custom; the preset it
        /// started from stays the base whose GPU cuts remain in force.</summary>
        void MarkCustomPreset()
        {
            if (_data.QualityPreset != QualityPresetSetting.Custom)
                _data.BasePreset = _data.QualityPreset;
            _data.QualityPreset = QualityPresetSetting.Custom;
        }

        #endregion

        #region Display setters

        public void SetDisplayMode(DisplayModeSetting mode) { _data.DisplayMode = mode; Commit(reapplyDisplay: true); }

        public void SetResolution(int width, int height, int refreshHz = 0)
        {
            _data.ResolutionWidth = width;
            _data.ResolutionHeight = height;
            _data.RefreshRateHz = refreshHz;
            Commit(reapplyDisplay: true);
        }

        public void SetVSync(VSyncSetting v) { _data.VSync = v; Commit(reapplyFrameRate: true); }

        public void SetTargetFrameRate(int fps) { _data.TargetFrameRate = fps; Commit(reapplyFrameRate: true); }

        public void SetFieldOfView(float fov)
        {
            _data.FieldOfView = fov;
            Save();
            OnFieldOfViewChanged?.Invoke(fov);
            OnAnySettingChanged?.Invoke(_data);
        }

        #endregion

        #region Graphics setters

        /// <summary>
        /// Pick a quality preset: Unity's quality level, plus the preset's "on pick" settings from
        /// <c>QualityPresetCutsSO</c> (Low turns anti-aliasing off and lowers render scale), which the
        /// player can then change by hand. Its render cuts apply in <c>GraphicsSettingsApplier</c>.
        /// </summary>
        public void SetQualityPreset(QualityPresetSetting preset)
        {
            _data.QualityPreset = preset;
            if (preset != QualityPresetSetting.Custom)
            {
                _data.BasePreset = preset;
                GraphicsCuts.For(preset)?.ApplyPickTo(_data);
                _fittedPixels = 0;   // another preset, another pixel budget
            }
            Commit(reapplyQuality: true);
        }

        public void SetAntiAliasing(AntiAliasingSetting aa) { _data.AntiAliasing = aa; MarkCustomPreset(); Commit(reapplyQuality: true); }
        public void SetRenderScalePercent(int pct) { _data.RenderScalePercent = Mathf.Clamp(pct, 25, 200); _data.FitRenderScaleToScreen = false; MarkCustomPreset(); Commit(reapplyQuality: true); }
        public void SetUpscaling(UpscalingSetting u) { _data.Upscaling = u; _data.FitRenderScaleToScreen = false; MarkCustomPreset(); Commit(reapplyQuality: true); }
        public void SetTextureQuality(int mipLimit) { _data.TextureQuality = Mathf.Clamp(mipLimit, 0, 3); MarkCustomPreset(); Commit(reapplyQuality: true); }

        #endregion

        #region Performance (CPU) setters

        public void SetAdaptivePerformance(AdaptivePerformanceSetting a)
        {
            _data.AdaptivePerformance = a; Save();
            OnAdaptivePerformanceChanged?.Invoke(a);
            OnAnySettingChanged?.Invoke(_data);
        }

        public void SetEcosystemDensity(EcosystemDensitySetting e)
        {
            _data.EcosystemDensity = e; Save();
            OnEcosystemDensityChanged?.Invoke(e);
            OnAnySettingChanged?.Invoke(_data);
        }

        public void SetPhysicsDetail(PhysicsDetailSetting p)
        {
            _data.PhysicsDetail = p; Save();
            OnPhysicsDetailChanged?.Invoke(p);
            OnAnySettingChanged?.Invoke(_data);
        }

        public void SetAiCrowdSize(int count)
        {
            _data.AiCrowdSize = Mathf.Max(0, count); Save();
            OnAiCrowdSizeChanged?.Invoke(_data.AiCrowdSize);
            OnAnySettingChanged?.Invoke(_data);
        }

        public void SetVfxDensityPercent(int pct)
        {
            _data.VfxDensityPercent = Mathf.Clamp(pct, 25, 100); Save();
            OnVfxDensityChanged?.Invoke(_data.VfxDensityPercent);
            OnAnySettingChanged?.Invoke(_data);
        }

        #endregion

        #region Bulk operations

        /// <summary>Apply the instant SystemInfo heuristic and persist it.</summary>
        public void ApplyAutoDetect()
        {
            _data = SettingsAutoDetector.RecommendSettings();
            GraphicsSettingsApplier.ApplyAll(_data);
            Save();
            OnAnySettingChanged?.Invoke(_data);
            CSDebug.LogVerbose(CSLogChannel.CloudData, $"[Settings] Auto-detect -> {_data.QualityPreset} on device tier {PlatformProfile.Tier} (capability score {SettingsAutoDetector.CapabilityScore()}/7).");
        }

        /// <summary>Adopt a whole snapshot (e.g. the preset the benchmark sweep settled on).</summary>
        public void ApplySnapshot(GraphicsSettingsData data)
        {
            if (data == null) return;
            _data = data.Clone();
            GraphicsSettingsApplier.ApplyAll(_data);
            Save();
            OnAnySettingChanged?.Invoke(_data);
        }

        public void ResetToDefaults()
        {
            _data = new GraphicsSettingsData();
            GraphicsSettingsApplier.ApplyAll(_data);
            Save();
            OnAnySettingChanged?.Invoke(_data);
        }

        #endregion
    }
}
