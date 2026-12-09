using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The ELEMENTAL CONVERTER, on the Ark screen: the four elemental crystals idle with their own effects
    /// and, on CONVERT, fly in one after another and become one omni crystal, which wakes with all four of
    /// its effects (<see cref="OmniCombinePlayer"/>, the Omni Combine Lab's round-2 choreography). Every press
    /// draws a fresh choreography from <see cref="OmniCombineConfigSO"/>'s ranges, so no two plays are alike.
    ///
    /// <para><b>Garrett's live combine is back on the CONVERTER tab</b> (Shombith, 2026-11-24, after Rev 139 C's pad was built:
    /// "No no bring back garretts older design where the crystals in the 3d view animates"; Docs/MENU_REDESIGN_B.md section
    /// 223.2). With <see cref="livePier"/> on (the default) the converter's picture is the stage camera's, as on
    /// bleeding-edge, while the other tabs keep their backdrop clips; the overlay is one line at the foot (the four
    /// balances, CONVERT, the omni wallet) and follows the combine player's own timing. With it off the pier clip plays
    /// and the overlay keeps the clip's clock (<see cref="landSeconds"/>).</para>
    ///
    /// <para><b>It converts the player's real crystals</b> (Shombith, 2026-11-13: "the elemental converter should show the
    /// actual elemental crystals balance the user has"; Docs/MENU_REDESIGN_B.md sections 195-196, Rev 104 A). The four
    /// balances and the omni wallet stand in one row at the foot of the pier (<see cref="ConverterBalance"/>); CONVERT
    /// takes one crystal of each element and gives one omni crystal (<see cref="PlayerDataService.TrySpendElementalCrystals"/>,
    /// <see cref="PlayerDataService.AddCrystals"/>), and is off while any element is at 0. Both are booked the moment it
    /// is pressed, so leaving mid-run loses nothing; the row lags them to the picture, each count stepping down as its
    /// crystal flies in and the omni count stepping up as the omni forms.</para>
    ///
    /// <para><b>Its picture is an off-screen stage</b>, the Toy Box preview's pattern
    /// (<see cref="ToyPreviewCamera"/>): the crystals stand far outside every gameplay camera's far clip, a
    /// hand-stepped camera adopts the game camera's image settings (post-processing is what makes the HDR
    /// crystals read as crystals - <see cref="OffscreenCameraSetup"/>) and renders into a RenderTexture this
    /// screen shows. It renders only while the Ark screen is the active one (<see cref="IScreen"/>), on
    /// UNSCALED time, because <c>ScreenSwitcher</c> pauses the game on every screen but HOME.</para>
    ///
    /// <para><b>Its picture is built in code</b> under this object's rect, behind everything else. The overlay (the
    /// balance row, its line and CONVERT; the title band, recipe panel and converter bar of section 16 were retired in
    /// section 196) is an authored prefab (<c>Tools/Build/author_menu_ark.py</c>) this view drives through the
    /// fields under "Style-B overlay"; with no CONVERT button wired it falls back to the first cut's
    /// code-built title and button (<c>Tools/Build/author_elemental_converter.py</c>).</para>
    ///
    /// <para><b>The converter is one of the Ark's tabs</b> (CONVERTER, SQUADS, DECOR: <see cref="ArkTabsView"/>, in the
    /// overlay). This view is still the screen's one <see cref="IScreen"/>, so it forwards enter and exit to the tabs, and
    /// while another tab is up it hides the picture and stops rendering it, as it does when the player leaves the
    /// screen.</para>
    /// </summary>
    [RequireComponent(typeof(RectTransform))]
    public sealed class ElementalConverterView : MonoBehaviour, IScreen
    {
        /// <summary>
        /// Below the menu cell, past the menu camera's far clip (8000), and NOT far: a GPU computes positions in
        /// floats, and at y −150000 (the first cut) a float resolves only 1/64 of a unit, so every vertex snapped
        /// as the camera circled and the whole picture shimmered. At −30000 it resolves 1/512 - on an omni 40
        /// units across (<see cref="OmniCombineConfigSO"/>), well under a pixel.
        /// </summary>
        static readonly Vector3 StageOrigin = new(0f, -30000f, 0f);

        [Header("Combine")]
        [Tooltip("What the converter plays: the combine data, the crystals' materials and the per-play ranges.")]
        [SerializeField] OmniCombineConfigSO config;

        [Header("Picture")]
        [Tooltip("Rendered pixels per SCREEN pixel along each edge. The picture is rendered at the size it is shown on " +
                 "screen times this, then filtered down: 2 = four samples per pixel before MSAA.")]
        [SerializeField, Range(1, 3)] int supersampling = 2;
        [Tooltip("Hardware multisampling on top of the supersampling: 1 (off), 2, 4 or 8. Memory grows with it. Off at 3x supersampling (a mipped target cannot be multisampled).")]
        [SerializeField] int msaaSamples = 4;
        [Tooltip("The render target's longest edge never exceeds this many pixels (a 4K screen at 2x would be 7680).")]
        [SerializeField, Range(1024, 8192)] int maxTextureSize = 6144;
        [Tooltip("Vertical field of view of the stage camera, degrees.")]
        [SerializeField, Range(15f, 70f)] float fieldOfView = 34f;
        [Tooltip("Degrees per second the camera circles the combine.")]
        [SerializeField, Range(0f, 30f)] float orbitDegreesPerSecond = 5f;
        [Tooltip("Degrees the camera looks down on the combine.")]
        [SerializeField, Range(-60f, 60f)] float pitchDegrees = 18f;
        [Tooltip("Camera distance as a multiple of the distance that just fits what is on stage now (the four spread out, then fewer as each lands, then the omni).")]
        [SerializeField, Range(0.5f, 3f)] float framing = 1.15f;
        [Tooltip("Seconds the camera takes to ease onto a new framing: the dolly in as each crystal lands.")]
        [SerializeField, Range(0.1f, 5f)] float framingEaseSeconds = 1.6f;
        [Tooltip("The part of the picture the combine stays inside, as fractions of it from the bottom left: clear of the " +
                 "tab row above and the Combine panel on the right (Round 2, Docs/MENU_REDESIGN_B.md section 248: \"None of " +
                 "the crystals should clip in the UI\"). The camera centres the combine in it and stands back until all of " +
                 "it fits. Centred on the screen (Shombith, 2026-11-29: \"it should be happening on the middle of the screen\"), " +
                 "so its right edge stops where the panel starts and its left edge mirrors it.")]
        [SerializeField] Rect clearArea = new(0.28f, 0.07f, 0.44f, 0.74f);
        [Tooltip("The least the camera frames, in omni radii: the woken omni's plates and effects reach past the radius " +
                 "the player measures, so the dolly in stops here and the omni never fills the screen.")]
        [SerializeField, Range(1f, 4f)] float omniFrameRadii = 2.2f;

        [Header("Layout")]
        [Tooltip("Title shown above the picture.")]
        [SerializeField] string title = "ELEMENTAL CONVERTER";
        [Tooltip("Caption on the button (and CONVERT's resting label in the style-B overlay).")]
        [SerializeField] string buttonLabel = "CONVERT";
        [Tooltip("Font for the title and the button. Empty uses TextMeshPro's default.")]
        [SerializeField] TMP_FontAsset font;
        [Tooltip("The button's size in canvas units.")]
        [SerializeField] Vector2 buttonSize = new(420f, 110f);
        [Tooltip("How far the button sits above the bottom of this rect (the nav bar is at the TOP of the screen, above this rect).")]
        [SerializeField] float buttonBottomOffset = 56f;
        [Tooltip("How far the title sits below the top of this rect.")]
        [SerializeField] float titleTopOffset = 36f;
        [Tooltip("The button's fill.")]
        [SerializeField] Color buttonColor = new(0.6f, 1f, 0.5f, 0.9f);
        [Tooltip("The button's and the title's text colour.")]
        [SerializeField] Color textColor = new(0.04f, 0.08f, 0.04f, 1f);
        [Tooltip("The title's colour.")]
        [SerializeField] Color titleColor = new(0.6f, 1f, 0.5f, 1f);

        [Header("Style-B overlay (optional)")]
        [Tooltip("CONVERT. Wiring it switches the code-built title and button off.")]
        [SerializeField] KitButton convertButton;
        [Tooltip("CONVERT's label: \"Convert\", \"Converting...\", \"Convert again\".")]
        [SerializeField] TMP_Text convertLabel;
        [Tooltip("The four balances, in fly-in order: Space, Charge, Mass, Time.")]
        [SerializeField] ConverterBalance[] balances = { };
        [Tooltip("The omni wallet's count, beside the four.")]
        [SerializeField] KitText omniCountText;
        [Tooltip("The line over the row: the recipe, or why CONVERT is off.")]
        [SerializeField] KitText balanceLineText;
        [Tooltip("The Combine panel's Make amount: how many omni crystals one CONVERT makes (one of each element apiece).")]
        [SerializeField] KitText amountText;
        [Tooltip("Make one fewer.")]
        [SerializeField] KitButton minusButton;
        [Tooltip("Make one more, up to what the shortest balance allows.")]
        [SerializeField] KitButton plusButton;

        [Header("Words (empty shows nothing)")]
        [Tooltip("The line when CONVERT can run. {count} is the Make amount.")]
        [SerializeField] string recipeLine = "{count} of each element makes {count} Omni";
        [Tooltip("The line while a conversion plays.")]
        [SerializeField] string convertingLine = "Converting";
        [Tooltip("The line when one element is short of the Make amount. {element} is its name (Element names, below), " +
                 "{count} the amount.")]
        [SerializeField] string shortLine = "Short of {element} for {count}";
        [Tooltip("The line when the player holds no elemental crystal at all.")]
        [SerializeField] string emptyLine = "No elemental crystals yet. Matches earn them.";
        [Tooltip("The elements' names for {element}, in fly-in order: Space, Charge, Mass, Time.")]
        [SerializeField] string[] elementNames = { "Space", "Charge", "Mass", "Time" };
        [Tooltip("CONVERT's label during a run (before one it reads the Layout's button label).")]
        [SerializeField] string convertingButtonLine = "Converting...";
        [Tooltip("CONVERT's label after a run.")]
        [SerializeField] string convertAgainButtonLine = "Convert again";
        [Tooltip("Pops the omni count in as the omni forms (ceremony). Optional.")]
        [SerializeField] KitEntrance omniPop;
        [Tooltip("The ring that swells off the pier's pad as each crystal lands and as the omni forms (Rev 139 C). Optional.")]
        [SerializeField] Image padPulse;
        [Tooltip("Seconds one pad pulse takes to swell and fade.")]
        [SerializeField, Range(0.2f, 2f)] float padPulseSeconds = 0.8f;
        [Tooltip("How far a pad pulse swells, as a multiple of the pad's ring.")]
        [SerializeField, Range(1f, 3f)] float padPulseScale = 1.9f;

        [Header("Convert clip timing (with backdrops)")]
        [Tooltip("Seconds after CONVERT at which each crystal lands in the convert clip, in fly-in order (Space, Charge, " +
                 "Mass, Time). The overlay counts each one down as it leaves (the previous landing, or the press for the " +
                 "first) and pulses the pad as it lands. Measured on converter_Nocturne_convert.mp4 as trimmed for Rev 139 " +
                 "(Docs/MENU_REDESIGN_B.md section 223): it starts where the crystals leave.")]
        [SerializeField] float[] landSeconds = { 1.6f, 2.6f, 3.4f, 4.2f };
        [Tooltip("Seconds after CONVERT at which the omni has formed in the convert clip: the omni count steps up, CONVERT " +
                 "reads its after-a-run label.")]
        [SerializeField, Min(0.1f)] float omniFormedSeconds = 4.6f;

        [Header("Ark tabs (optional)")]
        [Tooltip("The Ark's tab row. Empty finds the one in the overlay; with none, the converter is the whole screen.")]
        [SerializeField] ArkTabsView arkTabs;
        [Tooltip("The converter's own tab in that row.")]
        [SerializeField, Min(0)] int converterTab;

        [Header("Ark backdrops")]
        [Tooltip("The Ark screen's backdrops: the Frogma renders played as video behind each tab (Docs/MENU_REDESIGN_B.md " +
                 "section 190) - the hangar with the squad behind SQUADS, the pier with Garrett's combine behind CONVERTER, the " +
                 "artifacts room behind ARTIFACTS, the hangar's workbench and its crew PDA behind PILOTS (section 191); " +
                 "a tab with none (DECOR) shows none. Empty uses the shipped " +
                 "Resources/ArkBackdropConfig; with neither, the converter plays the combine live on its own stage as before.")]
        [SerializeField] ArkBackdropConfigSO backdrops;
        [Tooltip("The CONVERTER tab plays Garrett's combine LIVE on its own stage (the crystals in 3D, the camera circling), " +
                 "not the pier clip, while the other tabs keep their backdrops (Shombith, 2026-11-24: \"bring back garretts " +
                 "older design where the crystals in the 3d view animates\"). Off plays the pier clip again.")]
        [SerializeField] bool livePier = true;

        const int Elements = 4;
        const string ConvertSource = "ark_convert";

        /// <summary>The fly-in order (<c>OmniCombineCore.Order</c>), as the profile's elements.</summary>
        static readonly Element[] FlyIn = { Element.Space, Element.Charge, Element.Mass, Element.Time };

        enum Phase { None = -1, Ready = 0, Converting = 1, Converted = 2 }

        Phase _phase = Phase.None;
        bool _omniShown;
        // The run that was paid for: its crystals left the balances when CONVERT was pressed, and the row shows them
        // until each flies in (and the omni until it forms).
        bool _paidRun;
        int _omniShownCount = -1, _lineState = -1;
        bool _canShown;
        int _amount = 1, _paidAmount, _amountShown = -1, _stepShown = -1;

        RawImage _surface;
        Button _button;
        Transform _stage;
        Camera _camera;
        RenderTexture _target;
        OmniCombinePlayer _player;
        bool _active;
        bool _pageShown = true;
        float _orbit, _frame;
        ArkBackdropConfigSO _backdropConfig;
        ArkBackdrop _backdrop;
        ArkRoom _room = ArkRoom.Pier;
        ArkBackdropRun _pierRun = ArkBackdropRun.Loop;
        int _lastTab = -1;
        // Seconds since CONVERT on the clip's clock, while the picture is the backdrop clip; -1 with no run on screen.
        float _runClock = -1f;
        int _landedShown;
        float _pulse = -1f;
        bool _fadingOut;   // the picture is passing into a tab with no room; hidden once it is dark
        Transform _pierStill;          // the CONVERTER's still behind the live combine (section 247)
        Material _pierStillMaterial;

        void Awake()
        {
            // The tabs first: the picture BuildUi makes starts hidden when another tab is already up.
            if (!arkTabs) arkTabs = GetComponentInChildren<ArkTabsView>(true);
            _backdropConfig = backdrops ? backdrops : ArkBackdropConfigSO.LoadDefault();
            if (arkTabs)
            {
                arkTabs.Changed += HandleTabChanged;
                _pageShown = arkTabs.Current < 0 || PictureFor(arkTabs.Current);
                _room = arkTabs.Current < 0 ? ArkRoom.Pier : RoomFor(arkTabs.Current);
                _lastTab = arkTabs.Current;
            }
            BuildUi();
        }

        public void OnScreenEnter()
        {
            _active = true;
            if (arkTabs) arkTabs.OnScreenEnter();
            if (!_pageShown) return;
            if (!EnsureStage()) return;
            // Arriving shows the four idling, waiting to be converted; a finished combine plays again.
            _player.Begin(convert: false);
            _runClock = -1f;
            _pierRun = ArkBackdropRun.Loop;
            ShowBackdrop(ArkPassKind.Cut);   // arriving: the screen switcher has its own transition
            _frame = 0f;   // snap to the first framing rather than easing in from the last visit's
            // No Select() here: the switcher's Refocus lands on CONVERT, the screen's first live control,
            // and a second owner of first focus is how the pad lost track of it on other screens.
            _phase = Phase.None;
            DrawOverlay();
        }

        // Leaving lets the picture go: at screen pixels x2 with MSAA it is hundreds of MB on a phone, and nothing
        // shows it until the Ark is entered again (LateUpdate rebuilds it). The stage itself is small and stays.
        public void OnScreenExit()
        {
            _active = false;
            if (arkTabs) arkTabs.OnScreenExit();
            if (_backdrop) _backdrop.Release();
            ReleaseTarget();
        }

        /// <summary>The converter's own tab in the Ark's row (for tools that open it: the look sheet).</summary>
        public int ConverterTab => converterTab;

        bool UsesBackdrops => _backdropConfig;
        // The converter's own picture is the live combine: always without backdrops, and with them while livePier is on.
        bool PierLive => livePier || !UsesBackdrops;
        bool LivePicture => PierLive && _room == ArkRoom.Pier;

        /// <summary>The tab's backdrop clip, in the worn colour set (and, for the hangar, the squad's domain), shown in the
        /// picture: by <paramref name="kind"/> from what is showing, in direction <paramref name="dir"/> along the tab row
        /// (the HyperSea pass, Docs/MENU_REDESIGN_B.md section 197). A no-op when there is no backdrop config or the Ark is
        /// not the screen.</summary>
        void ShowBackdrop(ArkPassKind kind, int dir = 1, Vector2? origin = null)
        {
            if (!UsesBackdrops || !_active || !_pageShown || _room == ArkRoom.None)
            {
                return;
            }
            if (LivePicture)
            {
                // The live combine is the picture: the stage camera's target, drawn plain (no pass material).
                if (_backdrop) _backdrop.Release();
                if (_surface)
                {
                    _surface.material = null;
                    _surface.texture = _target;
                }
                return;
            }
            EnsureBackdrop();
            if (_surface && _backdrop.Material && _surface.material != _backdrop.Material) _surface.material = _backdrop.Material;
            // A room with a still shows it (Round 2, Docs/MENU_REDESIGN_B.md section 247): no clip, nothing to decode.
            var still = _backdropConfig.FindStill(_room);
            if (still)
            {
                _backdrop.ShowStill(still, kind, dir, origin);
                if (_surface) _surface.texture = _backdrop.Texture;
                return;
            }
            var run = _room switch
            {
                ArkRoom.Pier => _pierRun,
                _ => ArkBackdropRun.Loop,
            };
            var set = ColorTrace.Worn ? ColorTrace.Worn.name : string.Empty;
            var domain = Domains.Jade;
            var clip = _backdropConfig.Find(_room, run, set, domain);
            if (!clip) return;
            _backdrop.Show(clip, !PlaysOnce(run), _backdropConfig.TextureSize, kind, dir, origin);
            if (_surface) _surface.texture = _backdrop.Texture;
        }

        static bool PlaysOnce(ArkBackdropRun run) =>
            run is ArkBackdropRun.Convert or ArkBackdropRun.PickUp or ArkBackdropRun.PutDown;

        /// <summary>Where tab <paramref name="tab"/>'s word sits on the picture, 0-1 across it (the ripple starts there); null
        /// without the picture or the word.</summary>
        Vector2? TabOrigin(int tab)
        {
            var word = arkTabs ? arkTabs.ButtonRect(tab) : null;
            if (!word || !_surface) return null;
            var picture = _surface.rectTransform;
            Vector2 local = picture.InverseTransformPoint(word.TransformPoint(word.rect.center));
            var r = picture.rect;
            if (r.width <= 0f || r.height <= 0f) return null;
            return new Vector2((local.x - r.xMin) / r.width, (local.y - r.yMin) / r.height);
        }

        void EnsureBackdrop()
        {
            if (_backdrop) return;
            _backdrop = ArkBackdrop.Create(transform, _backdropConfig.PassShader, _backdropConfig.PassSeconds,
                                           _backdropConfig.DissolveSeconds, _backdropConfig.PassStyles);
            if (_surface && _backdrop.Material) _surface.material = _backdrop.Material;
        }

        /// <summary>Which part of the Ark tab <paramref name="tab"/> looks at: chosen by what the tab HOLDS (its page), never
        /// by its place in the row.</summary>
        ArkRoom RoomFor(int tab)
        {
            if (tab == converterTab) return ArkRoom.Pier;
            return (arkTabs ? arkTabs.PageLogic(tab) : null) switch
            {
                ArkArtifactsPage => ArkRoom.Artifacts,
                ArkSquadsScreen => ArkRoom.Hangar,
                ArkLockedRoom locked => locked.Room,
                _ => ArkRoom.None,
            };
        }

        /// <summary>Whether the picture shows behind tab <paramref name="tab"/>: every tab with a backdrop, or the
        /// converter alone when there are no backdrops.</summary>
        bool PictureFor(int tab) => UsesBackdrops ? _backdropConfig.Has(RoomFor(tab)) : tab == converterTab;

        // Another tab is up: its room shows (the hangar, the pier, the artifacts room), or, for a tab with none, the picture
        // goes and its target is let go as on exit.
        // The picture passes through the Ark's membrane toward the tab pressed: a tab to the right comes in from the right.
        void HandleTabChanged(int tab)
        {
            int dir = _lastTab < 0 || tab >= _lastTab ? 1 : -1;
            _lastTab = tab;
            var origin = TabOrigin(tab);
            bool wasLive = LivePicture;
            _room = UsesBackdrops ? RoomFor(tab) : ArkRoom.Pier;
            if (wasLive && !LivePicture) ReleaseTarget();   // the live stage's target is the bulk of this screen's memory
            bool shown = PictureFor(tab);
            if (shown == _pageShown)
            {
                ShowBackdrop(ArkPassKind.Pass, dir, origin);
                return;
            }
            _pageShown = shown;
            if (!shown)
            {
                // Into the dark of a tab with no room (Pilots draws its pilot's own scene), then the picture hides (LateUpdate).
                if (!wasLive && _backdrop && _backdrop.Material && _active && _surface && _surface.enabled)
                {
                    _backdrop.ShowDark(ArkPassKind.Pass, dir, origin);
                    _fadingOut = true;
                }
                else if (_surface) _surface.enabled = false;
                ReleaseTarget();
                return;
            }
            _fadingOut = false;
            if (_surface) _surface.enabled = true;
            if (_active && EnsureStage())
            {
                _frame = 0f;
                _phase = Phase.None;
                ShowBackdrop(ArkPassKind.Pass, dir, origin);
                DrawOverlay();
            }
        }

        void OnDisable()
        {
            _active = false;
            ReleaseTarget();
        }

        void OnDestroy()
        {
            if (arkTabs) arkTabs.Changed -= HandleTabChanged;
            ReleaseStage();
        }

        /// <summary>The CONVERT button: sends the four idling crystals in, or plays the whole combine again.</summary>
        public void Convert()
        {
            if (!EnsureStage()) return;
            // A press mid-run used to restart the whole sequence; the run finishes first now (CONVERT reads
            // "Converting..." and is inactive meanwhile).
            if (RunRunning) return;
            if (convertButton && !TryPay()) return;
            _player.Convert();
            _runClock = 0f;
            _landedShown = 0;
            _pierRun = ArkBackdropRun.Convert;   // the conversion's clip plays once, then the Omni made loops
            ShowBackdrop(ArkPassKind.Dissolve);
            DrawOverlay();
        }

        /// <summary>The Make amount of each element out, as many omni crystals in; nothing moves unless the player holds
        /// that many of all four.</summary>
        bool TryPay()
        {
            var data = PlayerDataService.Instance;
            int amount = Mathf.Max(1, _amount);
            if (!data || Affordable(data) < amount) return false;
            foreach (var e in FlyIn)
                if (!data.TrySpendElementalCrystals(e, amount, ConvertSource))
                    return false;   // Affordable just said each holds that many; nothing else spends between
            data.AddCrystals(amount, ConvertSource);
            _paidRun = true;
            _paidAmount = amount;
            return true;
        }

        /// <summary>How many omni crystals the player's balances make: the shortest of the four.</summary>
        static int Affordable(PlayerDataService data)
        {
            int least = int.MaxValue;
            foreach (var e in FlyIn) least = Mathf.Min(least, data.GetElementalCrystalsHeld(e));
            return Mathf.Max(0, least);
        }

        /// <summary>The Combine panel's - and +: the Make amount, from 1 up to what the shortest balance allows.</summary>
        void StepAmount(int by)
        {
            var data = PlayerDataService.Instance;
            int most = data ? Mathf.Max(1, Affordable(data)) : 1;
            _amount = Mathf.Clamp(_amount + by, 1, most);
            DrawOverlay();
        }

        void LateUpdate()
        {
            if (_fadingOut && _backdrop && _surface)
            {
                _surface.texture = _backdrop.Texture;
                if (_backdrop.RestingDark || !_active)
                {
                    _fadingOut = false;
                    _surface.enabled = false;
                }
            }
            if (!_active || !_pageShown || !_player) return;
            float dt = Time.unscaledDeltaTime;
            if (UsesBackdrops && !LivePicture)
            {
                // The backdrop plays the picture; the combine is still stepped (never drawn) because the recipe, the bar
                // and CONVERT read its progress.
                if (_room == ArkRoom.Pier) _player.Tick(dt, _stage.position + Vector3.back * 1000f);
                if (_runClock >= 0f && _runClock < omniFormedSeconds + 1f) _runClock += dt;
                TickPulse(dt);
                if (_pierRun == ArkBackdropRun.Convert && _backdrop && _backdrop.Finished)
                {
                    _pierRun = ArkBackdropRun.Done;
                    ShowBackdrop(ArkPassKind.Dissolve);
                }
                if (_surface && _backdrop && _surface.texture != _backdrop.Texture) _surface.texture = _backdrop.Texture;
                DrawOverlay();
                return;
            }
            // Pose first (the Mass depth effect reads last frame's camera, which nothing can see), then frame it.
            _player.Tick(dt, _camera.transform.position);
            _orbit += orbitDegreesPerSecond * dt;
            var centre = _stage.position;
            // Frame what is on stage NOW, eased: a slow dolly in as each crystal lands and the omni forms.
            float want = Mathf.Max(_player.StageRadius, 1e-3f);
            _frame = _frame <= 0f ? want : Mathf.Lerp(_frame, want, 1f - Mathf.Exp(-dt / framingEaseSeconds));
            var dir = Quaternion.Euler(pitchDegrees, _orbit, 0f) * Vector3.back;
            var look = Quaternion.LookRotation(-dir, Vector3.up);
            float distance = Frame(out var shift);
            _camera.transform.SetPositionAndRotation(centre + dir * distance + look * shift, look);
            // Near hugs the stage (nothing on it comes closer than distance - FramingRadius): a far-out near plane is
            // what keeps the depth buffer's precision for the crystals themselves.
            _camera.nearClipPlane = Mathf.Max(0.5f, 0.5f * (distance - _player.FramingRadius));
            _camera.farClipPlane = distance + 2f * _player.FramingRadius;
            _camera.fieldOfView = fieldOfView;
            RenderPicture();
        }

        /// <summary>
        /// The camera's distance from the combine and its sideways shift (camera space), so that a sphere of
        /// <see cref="framing"/> times what is on stage stands whole inside <see cref="clearArea"/>, centred in it. The shift
        /// moves the camera parallel to the picture, so the combine moves off the middle without turning the view.
        /// </summary>
        float Frame(out Vector3 shift)
        {
            float tan = Mathf.Tan(fieldOfView * 0.5f * Mathf.Deg2Rad);
            var r = _target && _target.height > 0 ? new Vector2(_target.width, _target.height)
                : _surface ? _surface.rectTransform.rect.size : new Vector2(16f, 9f);
            float aspect = r.y > 0f ? r.x / r.y : 16f / 9f;
            var area = clearArea;
            // The half-size the sphere may take, in the picture's height: the tighter of the two sides.
            float k = 2f * tan * Mathf.Max(0.05f, Mathf.Min(area.height * 0.5f, area.width * 0.5f * aspect));
            float radius = framing * Mathf.Max(_frame, config ? config.OmniWorldRadius * omniFrameRadii : 0f);
            // A sphere's outline is wider than its radius at its distance: r / sqrt(d^2 - r^2) <= k.
            float distance = radius * Mathf.Sqrt(1f + 1f / (k * k));
            var c = area.center;
            shift = new Vector3((0.5f - c.x) * 2f * distance * tan * aspect, (0.5f - c.y) * 2f * distance * tan, 0f);
            return distance;
        }

        void RenderPicture()
        {
            EnsureTarget();
            if (_target && _target.height > 0) _camera.aspect = (float)_target.width / _target.height;
            PlacePierStill();
            _camera.Render();
            DrawOverlay();
        }

        /// <summary>
        /// The overlay's live state: each element's balance (a paid run's crystal still counted until it flies in), the
        /// omni wallet (its new crystal counted once the omni forms), the line, the omni pop and CONVERT. Text and
        /// colours are written only when they change.
        /// </summary>
        void DrawOverlay()
        {
            if (!_player) return;
            var data = PlayerDataService.Instance;
            bool running = RunRunning;
            if (_paidRun && !running && !RunDone) _paidRun = false;   // the run was dropped (screen left, replayed)

            int most = data ? Affordable(data) : 0;
            if (!running && most >= 1 && _amount > most) _amount = most;   // a run (or a spend elsewhere) left fewer
            int shortest = -1, empty = 0;
            for (int k = 0; k < Elements; k++)
            {
                int held = data ? data.GetElementalCrystalsHeld(FlyIn[k]) : 0;
                float p = RunProgress(k);
                if (_paidRun && running && p <= 0f) held += _paidAmount;   // still waiting on the pier
                if (held < _amount && shortest < 0) shortest = k;
                if (held < 1) empty++;
                if (k < balances.Length && balances[k]) balances[k].Draw(held, running && p > 0f && p < 1f, running && p > 0f);
            }

            bool formed = RunOmniFormed;
            int landed = 0;
            for (int k = 0; k < Elements; k++)
                if (RunProgress(k) >= 1f) landed++;
            if (running && landed > _landedShown) Pulse();
            if (!running) landed = 0;
            _landedShown = landed;
            int omni = data ? data.GetCrystalBalance() : 0;
            if (_paidRun && !formed) omni -= _paidAmount;
            if (omniCountText && omni != _omniShownCount)
            {
                _omniShownCount = omni;
                omniCountText.SetText(omni.ToString("N0"));
            }
            if (formed != _omniShown || _phase == Phase.None)
            {
                if (formed && !_omniShown && omniPop && isActiveAndEnabled) omniPop.Play();
                if (formed && !_omniShown && _paidRun) Pulse();
                _omniShown = formed;
                if (omniCountText) omniCountText.SetColorToken(formed && _paidRun ? UIColorToken.Cta : UIColorToken.TextLight);
            }

            // 0 recipe, 1 converting, 2 short, 3 empty; the short element is part of the state.
            int line = running ? 1 : empty == Elements ? 3 : shortest >= 0 ? 2 : 0;
            int lineState = (line * 8 + Mathf.Max(0, shortest)) * 100000 + _amount;
            if (balanceLineText && lineState != _lineState)
            {
                _lineState = lineState;
                balanceLineText.SetText(line switch
                {
                    1 => convertingLine,
                    3 => emptyLine,
                    2 => TemplateText.Fill(shortLine, "element", shortest < elementNames.Length ? elementNames[shortest] : string.Empty,
                        "count", _amount.ToString()),
                    _ => TemplateText.Fill(recipeLine, "count", _amount.ToString()),
                });
            }

            if (amountText && _amount != _amountShown)
            {
                _amountShown = _amount;
                amountText.SetText(_amount.ToString());
            }
            int stepState = running ? -2 : most;
            if (stepState != _stepShown || _amountShown != _amount)
            {
                _stepShown = stepState;
                if (minusButton) minusButton.interactable = !running && _amount > 1;
                if (plusButton) plusButton.interactable = !running && _amount < most;
            }

            bool can = !running && data && shortest < 0;
            var phase = running ? Phase.Converting : RunDone ? Phase.Converted : Phase.Ready;
            if (phase != _phase || can != _canShown)
            {
                _phase = phase;
                _canShown = can;
                if (convertLabel)
                    convertLabel.text = phase switch { Phase.Converting => convertingButtonLine, Phase.Converted when can => convertAgainButtonLine, _ => buttonLabel };
                if (convertButton)
                {
                    // Converting spends crystals: gold (Purchase), and gold means nothing else (Docs/UI_COLOR_RULES.md).
                    convertButton.Variant = can ? KitButtonVariant.Purchase : KitButtonVariant.Inactive;
                    convertButton.interactable = can;
                }
            }
        }

        // The run the overlay shows. With backdrops the picture is the convert clip, so the overlay keeps the clip's clock
        // (landSeconds, omniFormedSeconds); the combine player runs its own randomised choreography that no one sees, and
        // following it is how the counts stepped while the picture stood still (Rev 139, section 223).
        bool ClipTimed => UsesBackdrops && !PierLive;
        bool RunRunning => ClipTimed ? _runClock >= 0f && _runClock < omniFormedSeconds : _player && _player.IsRunning;
        bool RunDone => ClipTimed ? _runClock >= omniFormedSeconds : _player && _player.IsDone;
        bool RunOmniFormed => ClipTimed ? _runClock >= omniFormedSeconds : _player && _player.OmniFormed;

        /// <summary>Element <paramref name="k"/>'s flight, 0 waiting to 1 landed: on the clip's clock it leaves when the one
        /// before it lands (the first on the press) and lands at its <see cref="landSeconds"/>.</summary>
        float RunProgress(int k)
        {
            if (!ClipTimed) return _player ? _player.ElementProgress(k) : 0f;
            if (_runClock < 0f) return 0f;
            if (k >= landSeconds.Length) return RunOmniFormed ? 1f : 0f;
            float from = k == 0 ? 0f : landSeconds[k - 1], to = landSeconds[k];
            if (_runClock >= to) return 1f;
            if (_runClock <= from) return 0f;
            return Mathf.Clamp01((_runClock - from) / Mathf.Max(1e-3f, to - from));
        }

        void Pulse()
        {
            if (!padPulse) return;
            _pulse = 0f;
            padPulse.enabled = true;
            TickPulse(0f);
        }

        void TickPulse(float dt)
        {
            if (!padPulse || _pulse < 0f) return;
            _pulse += dt / padPulseSeconds;
            if (_pulse >= 1f)
            {
                _pulse = -1f;
                padPulse.enabled = false;
                return;
            }
            float e = 1f - (1f - _pulse) * (1f - _pulse);   // ease out
            padPulse.rectTransform.localScale = Vector3.one * Mathf.Lerp(1f, padPulseScale, e);
            var c = UITheme.Resolve(null, UIColorToken.Cta);
            c.a *= 0.95f * (1f - _pulse);
            padPulse.color = c;
        }

        /// <summary>"01:05" - minutes and seconds.</summary>
        public static string Clock(int seconds)
        {
            seconds = Mathf.Max(0, seconds);
            return $"{seconds / 60:00}:{seconds % 60:00}";
        }

        bool EnsureStage()
        {
            if (_player) return true;
            if (!config)
            {
                CSDebug.LogError("[ElementalConverterView] No OmniCombineConfig assigned: the converter has nothing to play.", this);
                return false;
            }
            var stage = new GameObject("ElementalConverterStage") { hideFlags = HideFlags.DontSave };
            stage.transform.position = StageOrigin;
            _stage = stage.transform;
            var combineParent = _stage;
            _player = OmniCombinePlayer.Create(combineParent, config);
            if (!_player)
            {
                ReleaseStage();
                return false;
            }

            // With backdrops the picture is a video: no camera and no render target (at screen pixels x2 with MSAA they
            // are the bulk of this screen's memory). The combine is stepped for the overlay and drawn by no camera.
            if (!PierLive) return true;

            var go = new GameObject("ElementalConverterCamera") { hideFlags = HideFlags.DontSave };
            go.transform.SetParent(_stage, false);
            _camera = go.AddComponent<Camera>();
            _camera.enabled = false;                       // stepped by hand in LateUpdate
            _camera.clearFlags = CameraClearFlags.Skybox;
            _camera.cullingMask = ~LayerMask.GetMask("UI");
            _camera.useOcclusionCulling = false;
            // The picture is the whole screen and the point of it, so it takes every quality the game camera has and
            // more: its post AA (SMAA High when the game has none), HDR, MSAA on the target and supersampling.
            OffscreenCameraSetup.AdoptGameCameraImage(_camera, postProcessing: true, antiAliasing: true, shadows: false);
            _camera.allowHDR = true;
            _camera.allowMSAA = msaaSamples > 1;
            var data = _camera.GetUniversalAdditionalCameraData();
            if (data)
            {
                data.requiresColorOption = CameraOverrideOption.Off;
                data.requiresDepthOption = CameraOverrideOption.Off;
                if (data.antialiasing == AntialiasingMode.None) data.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
                data.antialiasingQuality = AntialiasingQuality.High;
            }
            EnsureTarget();
            BuildPierStill();
            return true;
        }

        /// <summary>The CONVERTER's still (Round 2, section 247) behind the live combine: a plane parented to the stage
        /// camera just inside its far plane, sized to fill the frame, so the combine orbits and the room never moves.</summary>
        void BuildPierStill()
        {
            var still = _backdropConfig ? _backdropConfig.FindStill(ArkRoom.Pier) : null;
            var shader = _backdropConfig ? _backdropConfig.StillShader : null;
            if (!still || !shader || !shader.isSupported || !_camera) return;
            var go = GameObject.CreatePrimitive(PrimitiveType.Quad);
            go.name = "PierStill";
            go.hideFlags = HideFlags.DontSave;
            if (go.TryGetComponent<Collider>(out var collider)) Destroy(collider);
            go.transform.SetParent(_camera.transform, false);
            _pierStillMaterial = new Material(shader) { name = "Ark pier still (runtime)", mainTexture = still };
            var r = go.GetComponent<MeshRenderer>();
            r.sharedMaterial = _pierStillMaterial;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            _pierStill = go.transform;
        }

        /// <summary>Fits the pier still to the camera's frame at its far end (called before each render).</summary>
        void PlacePierStill()
        {
            if (!_pierStill) return;
            float d = Mathf.Lerp(_camera.nearClipPlane, _camera.farClipPlane, 0.98f);
            float h = 2f * d * Mathf.Tan(_camera.fieldOfView * 0.5f * Mathf.Deg2Rad);
            _pierStill.localPosition = new Vector3(0f, 0f, d);
            _pierStill.localRotation = Quaternion.identity;
            // Cover the frame at the still's own 16:9: wider screens crop its top and foot, narrower its sides.
            float aspect = _pierStillMaterial && _pierStillMaterial.mainTexture
                ? (float)_pierStillMaterial.mainTexture.width / Mathf.Max(1, _pierStillMaterial.mainTexture.height)
                : 16f / 9f;
            float w = h * _camera.aspect;
            if (w / h > aspect) h = w / aspect;
            else w = h * aspect;
            _pierStill.localScale = new Vector3(w, h, 1f);
        }

        /// <summary>
        /// A render target at the picture's on-screen PIXEL size times <see cref="supersampling"/> (never a fixed
        /// resolution stretched over the screen), at the picture's own aspect. At 2x the RawImage's bilinear
        /// sampling lands between four texels for every screen pixel, which is an exact box filter; above 2x the
        /// target carries mips so the downsample stays filtered.
        /// </summary>
        void EnsureTarget()
        {
            var r = _surface ? _surface.rectTransform.rect : new Rect(0, 0, 1, 1);
            var canvas = _surface ? _surface.canvas : null;
            float toPixels = canvas ? canvas.scaleFactor : 1f;
            float w = Mathf.Max(1f, r.width * toPixels) * supersampling, h = Mathf.Max(1f, r.height * toPixels) * supersampling;
            float k = Mathf.Min(1f, maxTextureSize / Mathf.Max(w, h));
            int tw = Mathf.Max(64, Mathf.RoundToInt(w * k)), th = Mathf.Max(64, Mathf.RoundToInt(h * k));
            // A multisampled target cannot carry mips, and above 2x the supersampling is the anti-aliasing anyway.
            bool mips = supersampling > 2;
            int msaa = mips ? 1 : msaaSamples >= 8 ? 8 : msaaSamples >= 4 ? 4 : msaaSamples >= 2 ? 2 : 1;
            if (_target && _target.width == tw && _target.height == th && _target.antiAliasing == msaa) return;
            ReleaseTarget();
            _target = new RenderTexture(tw, th, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB)
            {
                name = "ElementalConverter",
                antiAliasing = msaa,
                useMipMap = mips,
                autoGenerateMips = mips,
                filterMode = mips ? FilterMode.Trilinear : FilterMode.Bilinear,
            };
            _target.Create();
            if (_camera) _camera.targetTexture = _target;
            if (_surface) _surface.texture = _target;
        }

        void ReleaseTarget()
        {
            if (!_target) return;
            if (_camera) _camera.targetTexture = null;
            if (_surface) _surface.texture = null;
            _target.Release();
            Destroy(_target);
            _target = null;
        }

        void ReleaseStage()
        {
            ReleaseTarget();
            if (_stage) Destroy(_stage.gameObject);   // the player, the camera and the pier still are its children
            if (_pierStillMaterial) Destroy(_pierStillMaterial);
            _pierStillMaterial = null;
            _pierStill = null;
            _stage = null;
            _player = null;
            _camera = null;
        }

        void BuildUi()
        {
            var picture = NewChild("Picture");
            Stretch(picture);
            // Behind the authored overlay: a child added in Awake would otherwise draw over it.
            picture.SetAsFirstSibling();
            _surface = picture.gameObject.AddComponent<RawImage>();
            _surface.raycastTarget = false;
            _surface.color = Color.white;
            _surface.enabled = _pageShown;

            if (convertButton)
            {
                convertButton.onClick.AddListener(Convert);
                if (minusButton) minusButton.onClick.AddListener(() => StepAmount(-1));
                if (plusButton) plusButton.onClick.AddListener(() => StepAmount(1));
                return;
            }

            var heading = NewChild("Title");
            heading.anchorMin = new Vector2(0f, 1f);
            heading.anchorMax = new Vector2(1f, 1f);
            heading.pivot = new Vector2(0.5f, 1f);
            heading.sizeDelta = new Vector2(0f, 90f);
            heading.anchoredPosition = new Vector2(0f, -titleTopOffset);
            Label(heading, title, 54f, titleColor);

            var button = NewChild("Convert");
            button.anchorMin = button.anchorMax = new Vector2(0.5f, 0f);
            button.pivot = new Vector2(0.5f, 0f);
            button.sizeDelta = buttonSize;
            button.anchoredPosition = new Vector2(0f, buttonBottomOffset);
            var fill = button.gameObject.AddComponent<Image>();
            fill.color = buttonColor;
            _button = button.gameObject.AddComponent<Button>();
            _button.targetGraphic = fill;
            _button.onClick.AddListener(Convert);
            var caption = NewChild("Label", button);
            Stretch(caption);
            Label(caption, buttonLabel, 46f, textColor);
        }

        RectTransform NewChild(string name, Transform parent = null)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.layer = gameObject.layer;
            var rt = (RectTransform)go.transform;
            rt.SetParent(parent ? parent : transform, false);
            return rt;
        }

        static void Stretch(RectTransform rt)
        {
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = rt.offsetMax = Vector2.zero;
        }

        void Label(RectTransform rt, string text, float size, Color color)
        {
            var label = rt.gameObject.AddComponent<TextMeshProUGUI>();
            if (font) label.font = font;
            label.text = text;
            label.fontSize = size;
            label.color = color;
            label.alignment = TextAlignmentOptions.Center;
            label.raycastTarget = false;
        }
    }
}
