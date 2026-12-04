using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Reflex.Attributes;
using TMPro;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// Self-wiring controller for the 4-tab options panel. Drag each UI control into its serialized
    /// slot - the controller populates dropdown options (from the enums, so order can't drift), sets
    /// saved values, attaches listeners, and drives the ON/OFF highlight. No per-control UnityEvent
    /// wiring, no option authoring, no init step. Reopening the panel refreshes displayed values.
    ///
    /// ON/OFF rows are a separate ON button + OFF button (see <see cref="OnOffControl"/>): the controller
    /// wires ON→Set(true), OFF→Set(false) and tints each button's label selected/dimmed.
    ///
    /// Routes to <see cref="DisplayGraphicsSettings"/> (display/graphics/perf), <see cref="GameSetting"/>
    /// (audio/controls), <see cref="AccessibilitySettings"/>, <see cref="AnalyticsServiceFacade"/>
    /// (consent), <see cref="Application.OpenURL"/> (links). Needs a Reflex ContainerScope in the scene.
    /// </summary>
    public class GameSettingsPanelController : MonoBehaviour
    {
        /// <summary>A two-button ON/OFF row, each with an optional active-state underline. All fields null-tolerant.</summary>
        [Serializable]
        public class OnOffControl
        {
            public Button onButton;
            public GameObject onUnderline;
            public Button offButton;
            public GameObject offUnderline;
        }

        [Inject] GameSetting gameSetting;
        [Inject] AnalyticsServiceFacade analytics;
        [Inject] ApplicationStateDataVariable appState;

        [Header("Words (empty shows nothing)")]
        [Tooltip("The version line, filled from the build stamp: {version} version, {build} build number, " +
                 "{commit} short commit, {ref} branch or tag, {channel} release channel, {env} UGS environment. " +
                 "Empty shows nothing.")]
        [SerializeField] string versionLine = "Version {version} ({build}) {commit} {env}";
        [Tooltip("The credits row's label when the row is built in code.")]
        [SerializeField] string creditsLabel = "Credits";

        [Header("Panel")]
        [SerializeField, Tooltip("OptionsMenuContent root - enabled by Open(), disabled by Close(). Wire the settings modal's open event to Open() and its close event to Close().")]
        GameObject optionsMenuContent;
        [SerializeField, Tooltip("The ACCOUNT tab (Docs/MENU_REDESIGN_B.md §54). Its link / sign-out / delete actions follow the same main-menu-only lock as the GENERAL tab's exit actions.")]
        AccountSettingsView accountView;

        [SerializeField, Tooltip("Shown while the panel is open IN-GAME: Performance settings + Auto-Detect + Benchmark, plus the GENERAL tab's Bug Report / Privacy Policy / Delete Data / Quit Game buttons, are locked outside the main menu (big graphics changes and anything that leaves the game happen in the menu only).")]
        GameObject menuOnlyHint;
        [SerializeField, Tooltip("Shown when a renderer-level change (Quality / AA / Texture / Upscaling) is made - 'some changes apply after a restart'. Hidden on open.")]
        GameObject restartRequiredNotice;

        [Header("ON/OFF Highlight")]
        [SerializeField] Color selectedColor = Color.white;
        [SerializeField] Color unselectedColor = new Color(0.5f, 0.5f, 0.5f, 1f);
        [SerializeField, Tooltip("Scale of the selected ON/OFF button.")] float selectedScale = 1.1f;
        [SerializeField, Tooltip("Scale of the unselected ON/OFF button.")] float unselectedScale = 0.95f;

        [Header("General")]
        [SerializeField, Tooltip("Accessibility's breadcrumb to the colour sets: opens the Profile on its Colour sets " +
                                 "tab, where the sets made for colour blindness, low vision and contrast live beside " +
                                 "the others. Main menu only - see ApplyContextLock.")]
        Button colourSetsButton;
        [SerializeField] OnOffControl subtitles;
        [SerializeField] TMP_Dropdown subtitleScaleDropdown;
        [SerializeField] OnOffControl analyticsConsent;
        [SerializeField, Tooltip("Opens the support page in a browser. Main menu only - see ApplyContextLock.")]
        Button bugReportButton;
        [SerializeField, Tooltip("Opens the privacy policy in a browser. Main menu only - see ApplyContextLock.")]
        Button privacyPolicyButton;
        [SerializeField, Tooltip("Opens the delete-my-data form in a browser. Main menu only - see ApplyContextLock.")]
        Button deleteDataButton;
        [SerializeField, Tooltip("Opens the in-game CREDITS screen. Unlike the three buttons above " +
                                 "this does not leave the game - it is main-menu only because the modal " +
                                 "stack it opens into (ScreenSwitcher) exists only in Menu_Main.")]
        Button creditsButton;
        [SerializeField, Tooltip("Opens the WHAT'S NEW window (every update and what it brought; Docs/MENU_REDESIGN_B.md " +
                                 "section 216). Main menu only, and hidden in a match: the window lives in Menu_Main.")]
        Button whatsNewButton;
        [SerializeField, Tooltip("Leave empty to find the one in the scene. Only used by creditsButton.")]
        ScreenSwitcher screenSwitcher;
        [SerializeField, Tooltip("PC/Steam only: closes the game. Hidden automatically on mobile, where " +
             "the OS owns app exit and a quit button is a store-review flag. Main menu only - see ApplyContextLock.")]
        Button quitGameButton;
        [SerializeField] TMP_Text versionText;

        [Header("Display")]
        [SerializeField] TMP_Dropdown displayModeDropdown;
        [SerializeField] TMP_Dropdown resolutionDropdown;
        [SerializeField] TMP_Dropdown frameCapDropdown;
        [SerializeField] OnOffControl vsync;
        [SerializeField, Tooltip("Shows the FPS counter (FpsCounter) in every build, release included.")]
        OnOffControl showFps;
        [SerializeField] Slider fovSlider;
        [SerializeField] float fovMin = 60f, fovMax = 90f;

        [Header("Performance")]
        [SerializeField] TMP_Dropdown qualityDropdown;
        [SerializeField] TMP_Dropdown antiAliasingDropdown;
        [SerializeField] TMP_Dropdown textureQualityDropdown;
        [SerializeField] TMP_Dropdown upscalingDropdown;
        [SerializeField] TMP_Dropdown adaptivePerformanceDropdown;
        [SerializeField] TMP_Dropdown physicsDetailDropdown;
        [SerializeField] Button autoDetectButton;
        [SerializeField] Button benchmarkButton;
        [SerializeField] BenchmarkSceneLauncher benchmarkLauncher;

        [Header("Other")]
        [SerializeField] OnOffControl invertY;
        [SerializeField] OnOffControl invertThrottle;
        [SerializeField] OnOffControl music;
        [SerializeField] Slider musicSlider;
        [SerializeField] OnOffControl sfx;
        [SerializeField] Slider sfxSlider;
        [SerializeField] OnOffControl haptics;
        [SerializeField] Slider hapticsSlider;

        [Header("Slider readouts (optional)")]
        [SerializeField, Tooltip("The field of view beside its slider, in degrees.")] TMP_Text fovValueText;
        [SerializeField, Tooltip("The music level beside its slider, 0 - 100.")] TMP_Text musicValueText;
        [SerializeField, Tooltip("The effects level beside its slider, 0 - 100.")] TMP_Text sfxValueText;

        [Header("Links")]
        [SerializeField] string privacyPolicyUrl = "https://www.froglet.games/privacy";
        [SerializeField] string deleteDataUrl = "https://www.froglet.games/delete-my-data";
        [SerializeField] string bugReportUrl = "https://www.froglet.games/support";

        // Option labels (index == enum value - the controller fills these, never author them in the dropdown)
        static readonly string[] SubtitleScaleOpts = { "Small", "Medium", "Large" };
        static readonly string[] DisplayModeOpts = { "Fullscreen", "Borderless", "Windowed" };
        static readonly string[] FrameCapOpts = { "30", "60", "120", "144", "240", "Uncapped" };
        // "Custom" is the last row and display-only: DisplayGraphicsSettings marks the preset Custom
        // (-1) when anti-aliasing, texture or upscaling is changed by hand, and the dropdown used to
        // keep showing the preset that no longer applied.
        static readonly string[] QualityOpts = { "Very Low", "Low", "Medium", "High", "Very High", "Ultra", "Custom" };
        const int CustomQualityIndex = 6;
        static readonly string[] AntiAliasingOpts = { "Off", "FXAA", "SMAA", "MSAA 2x", "MSAA 4x", "MSAA 8x", "TAA" };
        static readonly string[] TextureOpts = { "Full", "Half", "Quarter", "Eighth" };
        static readonly string[] UpscalingOpts = { "Auto", "Linear", "FSR", "STP" };
        static readonly string[] AdaptiveOpts = { "Off", "Balanced", "Aggressive" };
        static readonly string[] PhysicsOpts = { "Low", "High" };

        static readonly int[] FrameCaps = { 30, 60, 120, 144, 240, -1 };
        static readonly float[] SubtitleScales = { 0.85f, 1.0f, 1.25f };
        readonly List<Resolution> _resolutions = new();

        bool _bound;
        DisplayGraphicsSettings S => DisplayGraphicsSettings.Instance;

        void Start()
        {
            BindAll();
            _bound = true;
        }

        void OnEnable()
        {
            // Refresh shown values when the panel is reopened (settings may have changed in the
            // benchmark scene or via auto-detect). Skip before the first Start (injection not ready).
            if (_bound) RefreshValues();
        }

        /// <summary>
        /// Shows the options panel by enabling OptionsMenuContent. Wire the settings modal's open
        /// event here. Safe to call while this component's GameObject is inactive (it activates the
        /// referenced content, which triggers binding on first show).
        /// </summary>
        public void Open()
        {
            if (optionsMenuContent != null) optionsMenuContent.SetActive(true);
            if (restartRequiredNotice != null) restartRequiredNotice.SetActive(false);
            if (_bound) RefreshValues();
        }

        /// <summary>Hides the options panel by disabling OptionsMenuContent. Wire the modal's close event here.</summary>
        public void Close()
        {
            if (optionsMenuContent != null) optionsMenuContent.SetActive(false);
        }

        // ───────────────────────── context lock (menu vs in-game) ─────────────────────────

        /// <summary>
        /// False only while a match is loading, running or ending, or paused / disconnected out of one - the
        /// only time <see cref="ApplyContextLock"/> locks anything. Every other state is the menu. The app state
        /// in the menu is not always exactly MainMenu: it is Paused while the app is unfocused, Disconnected
        /// during a network blip, and None / Authenticating when play starts without the boot chain. The old
        /// "MainMenu, else locked" test therefore showed the in-match lock in the main menu, with its banner
        /// and dead Performance dropdowns.
        /// </summary>
        bool InMainMenu => appState == null || appState.Value == null
                           || IsMenuState(appState.Value.State, appState.Value.PreviousState);

        /// <summary>The rule behind <see cref="InMainMenu"/>: everything but a match (GameSettingsContextLockTests).</summary>
        public static bool IsMenuState(ApplicationState state, ApplicationState previous)
        {
            if (state is ApplicationState.Paused or ApplicationState.Disconnected)
                state = previous;   // the state the interruption is around
            return state is not (ApplicationState.LoadingGame or ApplicationState.InGame or ApplicationState.GameOver);
        }

        /// <summary>
        /// Locks to the main menu everything that shouldn't be reachable mid-session:
        /// <list type="bullet">
        /// <item>Performance settings + Auto-Detect + Benchmark - real-game pattern, big graphics
        /// changes don't happen mid-session.</item>
        /// <item>The GENERAL tab's four exit actions - Bug Report, Privacy Policy, Delete Data and
        /// Quit Game. Each one either leaves the game (an external browser tab, or closing outright)
        /// or acts on the account, and doing that from a live session drops the player out of a
        /// running match - and, in multiplayer, out of a session other people are still in.</item>
        /// </list>
        /// Live-safe settings (audio, controls, FOV, VSync, frame cap) stay editable in-game.
        /// Shows <see cref="menuOnlyHint"/> while locked.
        /// </summary>
        void ApplyContextLock()
        {
            bool menu = InMainMenu;
            SetInteractable(qualityDropdown, menu);
            SetInteractable(antiAliasingDropdown, menu);
            SetInteractable(textureQualityDropdown, menu);
            SetInteractable(upscalingDropdown, menu);
            SetInteractable(adaptivePerformanceDropdown, menu);
            SetInteractable(physicsDetailDropdown, menu);
            SetInteractable(autoDetectButton, menu);
#if UNITY_EDITOR
            // BenchmarkStressTest is not in Build Settings; Run Benchmark is Editor-only (BH-5.3).
            SetInteractable(benchmarkButton, menu);
#endif

            // GENERAL tab exit actions - main menu only. quitGameButton may be hidden entirely here
            // (iOS and web, see BindQuitButton); SetInteractable is safe either way.
            SetInteractable(bugReportButton, menu);
            SetInteractable(privacyPolicyButton, menu);
            SetInteractable(deleteDataButton, menu);
            SetInteractable(quitGameButton, menu);
            if (accountView) accountView.SetMenuContext(menu);

            // Credits is NOT an exit action - it neither leaves the game nor touches the account -
            // but it opens a ScreenSwitcher modal, and the switcher only exists in Menu_Main. So it
            // is locked for a different reason from the four above: there is nothing to open here.
            SetInteractable(creditsButton, menu);
            // What's new is only ever reached from the menu, so in a match it is not shown at all.
            if (whatsNewButton) whatsNewButton.gameObject.SetActive(menu);
            // The colour sets live on the Profile, a Menu_Main screen: the same reason as Credits.
            SetInteractable(colourSetsButton, menu);

            UnlockLiveSafeControls();

            if (menuOnlyHint != null) menuOnlyHint.SetActive(!menu);
        }

        /// <summary>
        /// Asserts the OTHER side of <see cref="ApplyContextLock"/>: every control that is editable
        /// everywhere is positively re-enabled each time the panel refreshes.
        ///
        /// Without this the lock is one-directional - it only ever writes <c>false</c>, to the
        /// menu-only controls - so a live-safe control that arrives disabled for ANY other reason
        /// (authored that way, a prefab-instance override, a future caller) stays disabled for the
        /// life of the session, and the panel has no way back. That reads to a player as "this
        /// setting is locked in-game", which is exactly what the context lock is NOT supposed to say
        /// about the frame cap, VSync, FOV, audio or controls.
        /// </summary>
        void UnlockLiveSafeControls()
        {
            // DISPLAY - live everywhere (the frame cap in particular: a player capping FPS mid-match
            // is a normal thing to want, and it costs nothing to apply).
            SetInteractable(displayModeDropdown, true);
            SetInteractable(resolutionDropdown, true);
            SetInteractable(frameCapDropdown, true);
            SetOnOffInteractable(vsync, true);
            SetOnOffInteractable(showFps, true);
            SetInteractable(fovSlider, true);

            // GENERAL - accessibility + consent.
            SetInteractable(subtitleScaleDropdown, true);
            SetOnOffInteractable(subtitles, true);
            SetOnOffInteractable(analyticsConsent, true);

            // OTHER - controls + audio.
            SetOnOffInteractable(invertY, true);
            SetOnOffInteractable(invertThrottle, true);
            SetOnOffInteractable(music, true);
            SetInteractable(musicSlider, true);
            SetOnOffInteractable(sfx, true);
            SetInteractable(sfxSlider, true);
            SetOnOffInteractable(haptics, true);
            SetInteractable(hapticsSlider, true);
        }

        static void SetInteractable(Selectable s, bool on) { if (s != null) s.interactable = on; }

        static void SetOnOffInteractable(OnOffControl c, bool on)
        {
            if (c == null) return;
            SetInteractable(c.onButton, on);
            SetInteractable(c.offButton, on);
        }

        /// <summary>Shows the "some changes apply after a restart" notice for renderer-level changes.</summary>
        void FlagRestartNeeded()
        {
            if (restartRequiredNotice != null) restartRequiredNotice.SetActive(true);
        }

        // ───────────────────────── self-wiring ─────────────────────────

        void BindAll()
        {
            if (versionText) versionText.text = BuildStamp.Fill(versionLine, BuildStamp.Current);

            // GENERAL
            BindButton(colourSetsButton, OpenColourSets);
            BindDropdown(subtitleScaleDropdown, SubtitleScaleOpts, SetSubtitleScaleIndex);
            BindOnOff(subtitles, SetSubtitles, () => SubtitlesOn);
            BindOnOff(analyticsConsent, SetAnalyticsConsent, () => ConsentOn);
            BindButton(bugReportButton, OpenBugReport);
            BindButton(privacyPolicyButton, OpenPrivacyPolicy);
            BindButton(deleteDataButton, OpenDeleteDataForm);
            EnsureCreditsRow();
            BindButton(creditsButton, OpenCredits);
            BindButton(whatsNewButton, OpenWhatsNew);
            BindQuitButton();

            // DISPLAY
            BindDropdown(displayModeDropdown, DisplayModeOpts, SetDisplayModeIndex);
            PopulateResolutionDropdown();
            BindDropdown(frameCapDropdown, FrameCapOpts, SetFrameCapIndex);
            BindOnOff(vsync, SetVSync, () => VSyncOn);
            BindOnOff(showFps, SetShowFps, () => FpsCounter.Shown);
            BindSlider(fovSlider, fovMin, fovMax, true, SetFieldOfView, FieldOfView);
            BindReadout(fovSlider, fovValueText, DegreesReadout);

            // PERFORMANCE
            BindDropdown(qualityDropdown, QualityOpts, SetQualityPresetIndex);
            BindDropdown(antiAliasingDropdown, AntiAliasingOpts, SetAntiAliasingIndex);
            BindDropdown(textureQualityDropdown, TextureOpts, SetTextureQualityIndex);
            BindDropdown(upscalingDropdown, UpscalingOpts, SetUpscalingIndex);
            BindDropdown(adaptivePerformanceDropdown, AdaptiveOpts, SetAdaptivePerformanceIndex);
            BindDropdown(physicsDetailDropdown, PhysicsOpts, SetPhysicsDetailIndex);
            BindButton(autoDetectButton, AutoDetect);
            BindBenchmarkButton();

            // OTHER
            BindOnOff(invertY, SetInvertY, () => InvertYOn);
            BindOnOff(invertThrottle, SetInvertThrottle, () => InvertThrottleOn);
            BindOnOff(music, SetMusic, () => MusicOn);
            BindSlider(musicSlider, 0f, 1f, false, SetMusicLevel, MusicLevel);
            BindReadout(musicSlider, musicValueText, PercentReadout);
            BindOnOff(sfx, SetSFX, () => SFXOn);
            BindSlider(sfxSlider, 0f, 1f, false, SetSFXLevel, SFXLevel);
            BindReadout(sfxSlider, sfxValueText, PercentReadout);
            BindOnOff(haptics, SetHaptics, () => HapticsOn);
            BindSlider(hapticsSlider, 0f, 1f, false, SetHapticsLevel, HapticsLevel);

            RefreshValues();
        }

        /// <summary>Pushes current saved values into every assigned control (no listener changes).</summary>
        void RefreshValues()
        {
            SetDropdown(subtitleScaleDropdown, SubtitleScaleIndex);
            UpdateOnOff(subtitles, SubtitlesOn);
            UpdateOnOff(analyticsConsent, ConsentOn);

            SetDropdown(displayModeDropdown, DisplayModeIndex);
            SetDropdown(resolutionDropdown, ResolutionIndex);
            SetDropdown(frameCapDropdown, FrameCapIndex);
            UpdateOnOff(vsync, VSyncOn);
            UpdateOnOff(showFps, FpsCounter.Shown);
            SetSliderValue(fovSlider, FieldOfView);

            SetDropdown(qualityDropdown, QualityIndex);
            SetDropdown(antiAliasingDropdown, AntiAliasingIndex);
            SetDropdown(textureQualityDropdown, TextureQualityIndex);
            SetDropdown(upscalingDropdown, UpscalingIndex);
            SetDropdown(adaptivePerformanceDropdown, AdaptivePerformanceIndex);
            SetDropdown(physicsDetailDropdown, PhysicsDetailIndex);

            UpdateOnOff(invertY, InvertYOn);
            UpdateOnOff(invertThrottle, InvertThrottleOn);
            UpdateOnOff(music, MusicOn);
            SetSliderValue(musicSlider, MusicLevel);
            UpdateOnOff(sfx, SFXOn);
            SetSliderValue(sfxSlider, SFXLevel);
            UpdateOnOff(haptics, HapticsOn);
            SetSliderValue(hapticsSlider, HapticsLevel);

            DrawReadout(fovSlider, fovValueText, DegreesReadout);
            DrawReadout(musicSlider, musicValueText, PercentReadout);
            DrawReadout(sfxSlider, sfxValueText, PercentReadout);

            ApplyContextLock();
        }

        // ───────────────────────── ON/OFF button pairs ─────────────────────────

        void BindOnOff(OnOffControl c, Action<bool> setter, Func<bool> getter)
        {
            if (c == null) return;
            if (c.onButton) c.onButton.onClick.AddListener(() => { setter(true); UpdateOnOff(c, true); });
            if (c.offButton) c.offButton.onClick.AddListener(() => { setter(false); UpdateOnOff(c, false); });
            UpdateOnOff(c, getter());
        }

        void UpdateOnOff(OnOffControl c, bool isOn)
        {
            if (c == null) return;
            SetButtonVisual(c.onButton, c.onUnderline, isOn);
            SetButtonVisual(c.offButton, c.offUnderline, !isOn);
        }

        /// <summary>Tints the label, toggles the underline, and scales the button for the selected/unselected state.</summary>
        void SetButtonVisual(Button b, GameObject underline, bool selected)
        {
            // The style-B pair is two KitTextTabs: the tab draws its own word and underline from the
            // theme, so the legacy tint, scale and underline object are left alone.
            if (b is KitTextTab tab)
            {
                tab.IsSelected = selected;
                return;
            }

            SetLabelColor(b, ColorTrace.Retrace(ColorTrace.Ui, selected ? selectedColor : unselectedColor));
            if (underline != null) underline.SetActive(selected);
            if (b != null) b.transform.localScale = Vector3.one * (selected ? selectedScale : unselectedScale);
        }

        static void SetLabelColor(Button b, Color col)
        {
            if (b == null) return;
            var label = b.GetComponentInChildren<TMP_Text>(true);
            if (label) label.color = col;
        }

        // ───────────────────────── dropdown / slider / button binding ─────────────────────────

        static void BindDropdown(TMP_Dropdown dd, string[] options, UnityAction<int> onChange)
        {
            if (dd == null) return;
            dd.ClearOptions();
            dd.AddOptions(new List<string>(options));
            dd.onValueChanged.RemoveListener(onChange);
            dd.onValueChanged.AddListener(onChange);
            SettingsRowDropdownHitArea.Attach(dd);
        }

        /// <summary>
        /// Binds a slider to its setter, seating it on <paramref name="value"/> (the saved setting).
        /// The range goes on through <see cref="SliderRange"/> rather than by direct assignment,
        /// because assigning a narrower window CLAMPS whatever the prefab authored and broadcasts
        /// the clamped result to the slider's PERSISTENT inspector listeners - which, on the audio
        /// rows, are the listeners that persist the setting. Binding the panel therefore used to
        /// overwrite the player's saved level before it was ever displayed.
        /// </summary>
        static void BindSlider(Slider s, float min, float max, bool wholeNumbers, UnityAction<float> onChange, float value)
        {
            if (s == null) return;
            SliderRange.ApplyWithoutNotify(s, min, max, wholeNumbers, value);
            s.onValueChanged.RemoveListener(onChange);
            s.onValueChanged.AddListener(onChange);
        }

        static void BindButton(Button b, UnityAction onClick)
        {
            if (b == null) return;
            b.onClick.RemoveListener(onClick);
            b.onClick.AddListener(onClick);
        }

        static void SetDropdown(TMP_Dropdown dd, int index)
        {
            if (dd != null && index >= 0 && index < dd.options.Count) dd.SetValueWithoutNotify(index);
        }

        static void SetSliderValue(Slider s, float v) { if (s != null) s.SetValueWithoutNotify(v); }

        static string DegreesReadout(float v) => Mathf.RoundToInt(v).ToString();
        static string PercentReadout(float v) => Mathf.RoundToInt(v * 100f).ToString();

        static void BindReadout(Slider s, TMP_Text text, Func<float, string> format)
        {
            if (s == null || text == null) return;
            s.onValueChanged.AddListener(v => text.text = format(v));
            text.text = format(s.value);
        }

        static void DrawReadout(Slider s, TMP_Text text, Func<float, string> format)
        {
            if (s != null && text != null) text.text = format(s.value);
        }

        // ───────────────────────── setters (listeners call these) ─────────────────────────

        public void SetSubtitles(bool on) => AccessibilitySettings.Subtitles = on;
        public void SetSubtitleScaleIndex(int index) => AccessibilitySettings.SubtitleScale = SubtitleScales[Mathf.Clamp(index, 0, SubtitleScales.Length - 1)];
        public void SetAnalyticsConsent(bool granted) => analytics?.SetConsent(granted);
        public void OpenBugReport() => OpenUrl(bugReportUrl);
        public void OpenPrivacyPolicy() => OpenUrl(privacyPolicyUrl);
        public void OpenDeleteDataForm() => OpenUrl(deleteDataUrl);

        /// <summary>Closes the game. Desktop and Android - see <see cref="BindQuitButton"/>.</summary>
        public void QuitGame() => DesktopPlatformServices.Quit();

        /// <summary>
        /// Shows the quit button on desktop and Android, the same button in the same place, and hides
        /// it on iOS and the web. A PC player expects to close the game from its own UI, and so does an
        /// Android player in a full-screen game whose system bars are hidden; iOS review treats a
        /// self-quit control as a defect (<see cref="DesktopPlatformServices.CanQuitFromUI"/>).
        /// </summary>
        void BindQuitButton()
        {
            if (quitGameButton == null) return;

            bool canQuit = DesktopPlatformServices.CanQuitFromUI;
            quitGameButton.gameObject.SetActive(canQuit);
            if (canQuit) BindButton(quitGameButton, QuitGame);
        }

        public void SetDisplayModeIndex(int index) => S?.SetDisplayMode((DisplayModeSetting)index);
        public void SetResolutionIndex(int index)
        {
            if (S == null || index < 0 || index >= _resolutions.Count) return;
            var r = _resolutions[index];
            S.SetResolution(r.width, r.height);
        }
        public void SetFrameCapIndex(int index)
        {
            if (S == null || index < 0 || index >= FrameCaps.Length) return;
            S.SetTargetFrameRate(FrameCaps[index]);
        }
        public void SetVSync(bool on) => S?.SetVSync(on ? VSyncSetting.On : VSyncSetting.Off);
        public void SetFieldOfView(float fov) => S?.SetFieldOfView(fov);
        public void SetShowFps(bool on) => FpsCounter.Shown = on;

        public void AutoDetect()
        {
            if (!InMainMenu) { CSDebug.LogVerbose(CSLogChannel.MenuUI, "[Settings] Auto-Detect is available only in the main menu"); return; }
            S?.ApplyAutoDetect();
            RefreshValues();
            FlagRestartNeeded();
            CSDebug.LogVerbose(CSLogChannel.MenuUI, $"[Settings] Auto-Detect applied - quality preset index={QualityIndex}, AA index={AntiAliasingIndex}");
        }

        public void RunBenchmark()
        {
#if !UNITY_EDITOR
            return;
#else
            if (!InMainMenu) { CSDebug.LogVerbose(CSLogChannel.MenuUI, "[Settings] Benchmark is available only in the main menu"); return; }
            benchmarkLauncher?.LaunchBenchmark();
#endif
        }

        /// <summary>
        /// Shows and wires Run Benchmark in the Editor only. <c>BenchmarkStressTest</c> is not in
        /// Build Settings (handoff §5), so a player build cannot load it — hide the button rather
        /// than add the scene (BH-5.3).
        /// </summary>
        void BindBenchmarkButton()
        {
            if (benchmarkButton == null) return;
#if UNITY_EDITOR
            BindButton(benchmarkButton, RunBenchmark);
#else
            benchmarkButton.gameObject.SetActive(false);
#endif
        }

        public void SetQualityPresetIndex(int index)
        {
            // Custom is not a preset to apply - it names what hand changes left. Picking it changes
            // nothing, and the row snaps back to what is really set.
            if (index >= CustomQualityIndex)
            {
                SetDropdown(qualityDropdown, QualityIndex);
                return;
            }
            S?.SetQualityPreset((QualityPresetSetting)index);
            // A preset may write its members (Low turns AA off, QualityPresetCutsSO): show them.
            SetDropdown(antiAliasingDropdown, AntiAliasingIndex);
            SetDropdown(upscalingDropdown, UpscalingIndex);
            FlagRestartNeeded();
        }
        public void SetAntiAliasingIndex(int index) { S?.SetAntiAliasing((AntiAliasingSetting)index); OnPresetMemberChanged(); }
        public void SetTextureQualityIndex(int index) { S?.SetTextureQuality(index); OnPresetMemberChanged(); }
        public void SetUpscalingIndex(int index) { S?.SetUpscaling((UpscalingSetting)index); OnPresetMemberChanged(); }

        // A hand change to a preset member marks the preset Custom; the preset row says so at once.
        void OnPresetMemberChanged()
        {
            FlagRestartNeeded();
            SetDropdown(qualityDropdown, QualityIndex);
        }
        public void SetAdaptivePerformanceIndex(int index) => S?.SetAdaptivePerformance((AdaptivePerformanceSetting)index);
        public void SetPhysicsDetailIndex(int index) => S?.SetPhysicsDetail((PhysicsDetailSetting)index);

        public void SetInvertY(bool on) { if (gameSetting != null && gameSetting.InvertYEnabled != on) gameSetting.ChangeInvertYEnabledStatus(); }
        public void SetInvertThrottle(bool on) { if (gameSetting != null && gameSetting.InvertThrottleEnabled != on) gameSetting.ChangeInvertThrottleEnabledStatus(); }
        public void SetMusic(bool on) { if (gameSetting != null && gameSetting.MusicEnabled != on) gameSetting.ChangeMusicEnabledSetting(); }
        public void SetSFX(bool on) { if (gameSetting != null && gameSetting.SFXEnabled != on) gameSetting.ChangeSFXEnabledSetting(); }
        public void SetHaptics(bool on) { if (gameSetting != null && gameSetting.HapticsEnabled != on) gameSetting.ChangeHapticsEnabledSetting(); }
        public void SetMusicLevel(float level) => gameSetting?.SetMusicLevel(level);
        public void SetSFXLevel(float level) => gameSetting?.SetSFXLevel(level);
        public void SetHapticsLevel(float level) => gameSetting?.SetHapticsLevel(level);

        // ───────────────────────── getters ─────────────────────────

        public bool SubtitlesOn => AccessibilitySettings.Subtitles;
        public int SubtitleScaleIndex => NearestScaleIndex(AccessibilitySettings.SubtitleScale);
        public bool ConsentOn => analytics != null && analytics.ConsentGranted;
        public int DisplayModeIndex => S != null ? (int)S.Current.DisplayMode : 0;
        public int ResolutionIndex => CurrentResolutionIndex();
        public int FrameCapIndex => FrameCapToIndex(S != null ? S.Current.TargetFrameRate : 60);
        public bool VSyncOn => S != null && S.Current.VSync != VSyncSetting.Off;
        public float FieldOfView => S != null ? S.Current.FieldOfView : GraphicsSettingsData.DefaultFieldOfView;
        public int QualityIndex => S == null ? 0
            : S.Current.QualityPreset == QualityPresetSetting.Custom ? CustomQualityIndex
            : (int)S.Current.QualityPreset;
        public int AntiAliasingIndex => S != null ? (int)S.Current.AntiAliasing : 0;
        public int TextureQualityIndex => S != null ? S.Current.TextureQuality : 0;
        public int UpscalingIndex => S != null ? (int)S.Current.Upscaling : 0;
        public int AdaptivePerformanceIndex => S != null ? (int)S.Current.AdaptivePerformance : 0;
        public int PhysicsDetailIndex => S != null ? (int)S.Current.PhysicsDetail : 0;
        public bool InvertYOn => gameSetting != null && gameSetting.InvertYEnabled;
        public bool InvertThrottleOn => gameSetting != null && gameSetting.InvertThrottleEnabled;
        public bool MusicOn => gameSetting != null && gameSetting.MusicEnabled;
        public bool SFXOn => gameSetting != null && gameSetting.SFXEnabled;
        public bool HapticsOn => gameSetting != null && gameSetting.HapticsEnabled;
        public float MusicLevel => gameSetting != null ? gameSetting.MusicLevel : 1f;
        public float SFXLevel => gameSetting != null ? gameSetting.SFXLevel : 1f;
        public float HapticsLevel => gameSetting != null ? gameSetting.HapticsLevel : 1f;

        // ───────────────────────── helpers ─────────────────────────

        void PopulateResolutionDropdown()
        {
            if (resolutionDropdown == null) return;

            _resolutions.Clear();
            _resolutions.Add(new Resolution { width = 0, height = 0 }); // index 0 = Native

            var seen = new HashSet<(int, int)>();
            foreach (var r in Screen.resolutions)
                if (seen.Add((r.width, r.height)))
                    _resolutions.Add(r);

            resolutionDropdown.ClearOptions();
            var labels = new List<string> { "Native" };
            for (int i = 1; i < _resolutions.Count; i++)
                labels.Add($"{_resolutions[i].width} x {_resolutions[i].height}");
            resolutionDropdown.AddOptions(labels);
            resolutionDropdown.onValueChanged.RemoveListener(SetResolutionIndex);
            resolutionDropdown.onValueChanged.AddListener(SetResolutionIndex);
            SettingsRowDropdownHitArea.Attach(resolutionDropdown);
        }

        int CurrentResolutionIndex()
        {
            if (S == null) return 0;
            int w = S.Current.ResolutionWidth, h = S.Current.ResolutionHeight;
            if (w <= 0 || h <= 0) return 0;
            for (int i = 1; i < _resolutions.Count; i++)
                if (_resolutions[i].width == w && _resolutions[i].height == h) return i;
            return 0;
        }

        static int FrameCapToIndex(int fps)
        {
            if (fps <= 0) return FrameCaps.Length - 1;
            int idx = System.Array.IndexOf(FrameCaps, fps);
            return idx >= 0 ? idx : 1;
        }

        static int NearestScaleIndex(float scale)
        {
            int best = 1; float bestDiff = float.MaxValue;
            for (int i = 0; i < SubtitleScales.Length; i++)
            {
                float d = Mathf.Abs(SubtitleScales[i] - scale);
                if (d < bestDiff) { bestDiff = d; best = i; }
            }
            return best;
        }

        static void OpenUrl(string url)
        {
            if (!string.IsNullOrEmpty(url)) Application.OpenURL(url);
        }

        /// <summary>
        /// Guarantees there is a CREDITS row to press, by cloning the Privacy Policy row when no
        /// <c>creditsButton</c> is wired.
        ///
        /// <para><b>Why a fallback exists at all.</b> FMOD's EULA clause 3 requires an in-game
        /// credit, so the credits screen is a licence obligation rather than a feature — and a
        /// screen with no way in discharges nothing. <c>ScreenSwitcher</c> ensures the WINDOW for
        /// the same reason; this ensures the DOOR. Both stand down the moment the real thing is
        /// authored: wire <c>creditsButton</c> in the settings prefab and nothing here runs.</para>
        ///
        /// <para><b>The placement is MEASURED, not guessed.</b> The three link rows in this tab are
        /// absolutely positioned siblings with no layout group, so a clone dropped in unpositioned
        /// lands exactly on top of its source. It is offset by the source row's OWN height plus a
        /// gap, read off the live rect — so it stays correct if the row is ever resized, and it goes
        /// BELOW rather than beside because a fourth row in the strip would overhang the panel.</para>
        /// </summary>
        void EnsureCreditsRow()
        {
            if (creditsButton) return;                 // authored - leave it alone
            if (!privacyPolicyButton) return;          // nothing to measure against

            var source = privacyPolicyButton.GetComponent<RectTransform>();
            if (!source || !source.parent) return;

            // No Reflex injection here, and that is a MEASURED claim rather than an omission: the
            // Privacy Policy row is RectTransform + CanvasRenderer + Image + Button, carries no
            // [Inject] field and no persistent onClick call. If that row ever gains a component
            // with an [Inject] field (MenuAudio is the obvious one), this clone must be passed
            // through GameObjectInjector.InjectRecursive - an un-injected persistent listener
            // throws and eats every runtime listener behind it, which reads on screen as a dead
            // button. CLAUDE.md records that failure three times over.
            var clone = Instantiate(privacyPolicyButton.gameObject, source.parent);
            clone.name = "Credits";

            var rect = clone.GetComponent<RectTransform>();
            if (rect)
            {
                const float RowGap = 16f;
                rect.anchoredPosition = source.anchoredPosition -
                                        new Vector2(0f, source.rect.height + RowGap);
            }

            creditsButton = clone.GetComponent<Button>();
            if (creditsButton)
            {
                // Runtime listeners are not serialized, so Instantiate does not copy the binding
                // BindAll gave the source - but clearing is free and makes that independent of
                // when this runs relative to the rest of BindAll.
                creditsButton.onClick.RemoveAllListeners();
            }

            var label = clone.GetComponentInChildren<TMPro.TMP_Text>(true);
            if (label) label.text = creditsLabel;

            CSDebug.LogVerbose(CSLogChannel.MenuUI,
                $"{nameof(GameSettingsPanelController)} - no credits row was wired, so one was " +
                "cloned from the Privacy Policy row. Wire 'creditsButton' in SettingsModal.prefab " +
                "to replace it with an authored row.");
        }

        /// <summary>
        /// Opens the in-game CREDITS screen. Names the modal TYPE and lets <see cref="ScreenSwitcher"/>
        /// find the window, rather than holding a reference to it and calling
        /// <c>ModalWindowIn</c> - the switcher already owns the modal stack, the return-to-modal
        /// preference and the close sweeps, and a second authority over a modal's lifecycle is the
        /// shape <c>Docs/HomeHub/ARCHITECTURE.md</c> §1 rules out.
        ///
        /// <para>The screen is not optional chrome: FMOD's EULA clause 3 requires an in-game credit,
        /// so this row is what makes the obligation dischargeable at all. See
        /// <c>Docs/THIRD_PARTY_REGISTER.md</c> §7.</para>
        /// </summary>
        void OpenCredits()
        {
            if (!screenSwitcher)
                screenSwitcher = FindFirstObjectByType<ScreenSwitcher>(FindObjectsInactive.Include);

            if (!screenSwitcher)
            {
                CSDebug.LogWarningFormat(
                    "{0} - no ScreenSwitcher in the scene, so the credits screen cannot be opened.",
                    nameof(GameSettingsPanelController));
                return;
            }

            screenSwitcher.OpenModal(ScreenSwitcher.ModalWindows.CREDITS);
        }

        /// <summary>Opens the WHAT'S NEW window over Settings, through the switcher, as <see cref="OpenCredits"/> does.</summary>
        void OpenWhatsNew()
        {
            if (!screenSwitcher)
                screenSwitcher = FindFirstObjectByType<ScreenSwitcher>(FindObjectsInactive.Include);
            if (!screenSwitcher)
            {
                CSDebug.LogWarningFormat(
                    "{0} - no ScreenSwitcher in the scene, so the What's new window cannot be opened.",
                    nameof(GameSettingsPanelController));
                return;
            }
            screenSwitcher.OpenModal(ScreenSwitcher.ModalWindows.WHATS_NEW);
        }

        // The breadcrumb: close Settings and open the Profile on Colour sets, the one place a colour set is picked.
        void OpenColourSets()
        {
            if (!screenSwitcher)
                screenSwitcher = FindFirstObjectByType<ScreenSwitcher>(FindObjectsInactive.Include);
            var colourSets = FindFirstObjectByType<ProfileColorSetsPanel>(FindObjectsInactive.Include);
            if (!screenSwitcher || !colourSets)
            {
                CSDebug.LogWarningFormat(
                    "{0} - no ScreenSwitcher or ProfileColorSetsPanel in the scene, so the colour sets cannot be opened.",
                    nameof(GameSettingsPanelController));
                return;
            }

            var modal = GetComponentInParent<ModalWindowManager>();
            if (modal && modal.IsOpen) modal.ModalWindowOut();
            colourSets.ShowColourSetsWhenOpen();
            screenSwitcher.OnClickProfileNav();
        }
    }
}
