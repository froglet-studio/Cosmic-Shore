using System;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The arcade modal's preview window, in place of the pre-rendered video clip. It is a fixed
    /// frame that <b>never changes size</b> and shows exactly one of three things:
    ///
    /// <list type="number">
    /// <item><b>Unavailable</b> — "LEVEL PREVIEW NOT AVAILABLE". The honest state for the ~27
    /// modes with no preview definition and for any preview that failed to build. A labelled
    /// frame reads as absent; a white rectangle or a leaked background image reads as broken.</item>
    /// <item><b>Loading</b> — "LOADING PREVIEW…" while the mode's arena stands up.</item>
    /// <item><b>Live</b> — the real gameplay camera, following the real vessel flying the mode's
    /// own arena under AI, rendered into this same frame. The game is simply playing in there.</item>
    /// </list>
    ///
    /// <para><b>Focus, not full screen.</b> Tapping the live window moves input from the UI to the
    /// vessel (the AI hands over); tapping outside (unless the mouse flies the vessel or a flight scheme has locked the cursor),
    /// Escape, or gamepad Start hands it back and the AI resumes. Gamepad <b>B is deliberately NOT a release</b> — while flying, the pad belongs
    /// to the vessel, and B doubling as "close the modal" is exactly the input double-driving this
    /// platform's focus gating exists to prevent (see <see cref="AnyHasFocus"/>).</para>
    ///
    /// <para>The window owns the <see cref="RenderTexture"/> and lends it to the session; it never
    /// owns the arena or the vessel.</para>
    /// </summary>
    public class ModePreviewWindow : MonoBehaviour
    {
        [Header("Words (empty shows nothing)")]
        [Tooltip("Shown when there is no preview, or the build failed.")]
        [SerializeField] string unavailableLine = "LEVEL PREVIEW\nNOT AVAILABLE";

        [Header("Surface")]
        [SerializeField, Tooltip("The RawImage inside the modal's preview frame the live camera " +
                                 "renders into.")]
        RawImage surface;

        [SerializeField, Tooltip("Status text centred in the frame: 'preview not available' / " +
                                 "'loading'. Hidden while live.")]
        TMP_Text statusLabel;

        [SerializeField, Tooltip("Button covering the surface. Its click is what asks for focus - " +
                                 "a Button rather than a raw pointer handler, so the window is " +
                                 "reachable with a gamepad's Submit as well as a tap.")]
        Button focusButton;

        [SerializeField, Tooltip("'Tap to play' hint, shown while live and unfocused.")]
        GameObject focusHint;

        [Header("Render texture")]
        [SerializeField, Tooltip("FALLBACK render height, used only when the window's own on-screen " +
                                 "size cannot be measured. The live view normally renders at the " +
                                 "exact pixel size it is drawn at - see EnsureRenderTexture.")]
        int renderHeight = 360;

        [SerializeField, Tooltip("Ceiling on the measured render height, so a 4K display does not " +
                                 "hand a card's small window a needlessly large surface.")]
        [Min(64)] int maxRenderHeight = 1080;

        [SerializeField, Min(1f), Tooltip("The texture is this many times WIDER than the frame it starts in, and the " +
                                          "surface shows its centre. A frame that later grows sideways (the configure " +
                                          "window's FULL SCREEN, which extends the preview as a tray over the settings " +
                                          "column) then shows more of the world instead of stretching the picture: a " +
                                          "live texture cannot be swapped mid-session. 1 = the frame's own size.")]
        float textureWidthScale = 1f;

        [Header("Tap to fly")]
        [SerializeField, Tooltip("Take focus only on a DOUBLE tap of the surface. For a surface that fills the window " +
                                 "behind its settings, where a single stray tap would otherwise launch the player " +
                                 "into the game. A FLY control (RequestFocus) still goes in on one press.")]
        bool doubleTapToFocus;
        [SerializeField, Min(0.1f), Tooltip("Seconds between the two taps of a double tap.")]
        float doubleTapSeconds = 0.4f;

        [Header("Guided path")]
        [SerializeField, Tooltip("What a guided path spotlights to say 'fly here' (optional; empty = the surface). " +
                                 "A window whose surface fills the screen points this at its FLY control: a " +
                                 "full-screen spotlight hole dims nothing and leaves its caption nowhere to sit.")]
        RectTransform guideTarget;

        RenderTexture _renderTexture;
        RectTransform _surfaceRect;
        int _textureHeight;

        enum State { Hidden = 0, Unavailable = 1, Loading = 2, Live = 3 }
        State _state = State.Hidden;

        /// <summary>
        /// True while ANY preview window holds input focus. Static so UI that polls the gamepad
        /// directly (ModalWindowManager's B-to-close, most importantly) can decline to act while
        /// the pad belongs to the vessel — <c>EventSystem.sendNavigationEvents</c> only silences
        /// EventSystem-driven UI, and a direct device poll sails straight past it.
        /// </summary>
        public static bool AnyHasFocus { get; private set; }

        static ModePreviewWindow s_focused;

        /// <summary>
        /// Hand the stick back from whichever preview window holds it (no-op when none does). For a deliberate move
        /// elsewhere in the menu - a window opened over a flying preview - which must end the flight rather than be
        /// refused: the screens hide by alpha, so a preview on a screen the player leaves is never disabled and would
        /// otherwise hold the pad, and every modal behind it, forever (2026-10-19 play test).
        /// </summary>
        public static void ReleaseAnyFocus()
        {
            if (s_focused) s_focused.ReleaseFocus();
            else AnyHasFocus = false;
        }

        /// <summary>Raised when the player taps the live window to take control.</summary>
        public event Action OnFocusRequested;

        /// <summary>Raised when focus is given up (tap outside, Escape, gamepad Start).</summary>
        public event Action OnFocusReleased;

        /// <summary>True while input belongs to this window rather than the UI.</summary>
        public bool HasFocus { get; private set; }

        /// <summary>True while the focused vessel flies on the mouse (a one-thumb hull), so a
        /// mouse button is a flight control and never "tapped outside".</summary>
        bool _mouseFlies;

        /// <summary>True while the live gameplay camera is drawing here.</summary>
        public bool IsLive => _state == State.Live;

        /// <summary>The texture the live camera draws into. Created on demand.</summary>
        public RenderTexture LiveTexture
        {
            get
            {
                EnsureRenderTexture();
                return _renderTexture;
            }
        }

        // ── Lifecycle ────────────────────────────────────────────────────────

        void Awake()
        {
            _surfaceRect = surface ? surface.rectTransform : null;
            if (focusButton) focusButton.onClick.AddListener(HandleFocusButton);

            // Re-assert the CURRENT state, never force Hidden. On a party client the modal opens
            // in one burst (a ClientRpc arms the preview and then animates the modal in), so the
            // session can drive this window to Loading or Live BEFORE its first activation runs
            // Awake - and an unconditional Hidden here wiped that state after the fact, leaving
            // the client a blank frame while a live arena camera drew into a texture nobody
            // showed. A fresh window's _state is already Hidden, so the cold path is unchanged.
            Apply(_state);
        }

        void OnDestroy()
        {
            if (focusButton) focusButton.onClick.RemoveListener(HandleFocusButton);
            if (HasFocus) ReleaseFocus();
            ReleaseRenderTexture();
        }

        void OnDisable()
        {
            // The modal can be disabled out from under a focused window (scene transition,
            // external SetActive). Focus must never outlive the thing that granted it.
            if (HasFocus) ReleaseFocus();
        }

        void Update()
        {
            if (HasFocus && !HoldRelease && WantsRelease())
                ReleaseFocus();
        }

        /// <summary>
        /// While true, the player's own release gestures (Escape, gamepad Start, a tap outside)
        /// do nothing: the microgame's first Lesson is forced (Docs/ModePreview/TRAINING_PLAN.md
        /// D2). It holds ONLY those gestures - every other route out (the card changing, the modal
        /// closing, a launch, a scene change) still releases through <see cref="ReleaseFocus"/>,
        /// so the hold can delay a player and never trap them. Set by the session from
        /// <c>DrillRunner.HoldsExit</c>.
        /// </summary>
        public bool HoldRelease { get; set; }

        /// <summary>The live picture's rect - what an overlay drawn on the picture parents to.</summary>
        public RectTransform SurfaceRect => _surfaceRect ? _surfaceRect : transform as RectTransform;

        /// <summary>What a guided path spotlights to send the player into this preview: the authored
        /// <see cref="guideTarget"/> while it is on screen, otherwise the surface.</summary>
        public RectTransform GuideRect => guideTarget && guideTarget.gameObject.activeInHierarchy ? guideTarget : SurfaceRect;

        // ── States (driven by the session) ───────────────────────────────────

        /// <summary>
        /// Whether tapping the live window may hand the player the stick. False makes the window
        /// a LOOK-ONLY view: the arena still plays under AI, but the focus button is dead and the
        /// hint is hidden, so nothing offers a control the surface will not give.
        ///
        /// <para>The weekly challenge sets this: its whole point is one attempt at a fixed ask, and
        /// a free flight in the same arena on the way in is both a rehearsal and a way to
        /// accidentally spend the pad while the modal is still open.</para>
        /// </summary>
        public void SetFocusEnabled(bool enabled)
        {
            if (_focusEnabled == enabled) return;
            _focusEnabled = enabled;

            // Taking the affordance away mid-flight has to take the FLIGHT away too, or the
            // player keeps a stick the window no longer admits to offering.
            if (!enabled && HasFocus) ReleaseFocus();

            Apply(_state);
        }

        bool _focusEnabled = true;

        /// <summary>
        /// Build whatever this window needs and does not have: the render surface, the button
        /// that asks for focus, and the status label.
        ///
        /// <para>For a window AUTHORED in a prefab (the arcade modal's) every field is already set
        /// and this is a no-op - it only ever fills gaps. It exists for the Maelstrom hub, whose
        /// preview panel is a plain rect in a scene that is re-laid regularly: a window that
        /// silently renders nothing because one of three references was not dragged in is the
        /// failure mode this whole screen has already shipped once (its countdown component was
        /// never placed at all). Structural beats authored wherever the authored version has no
        /// art to preserve, and a render surface has none.</para>
        ///
        /// <para>Safe to call repeatedly.</para>
        /// </summary>
        public void EnsureSurface()
        {
            var host = transform as RectTransform;
            if (!host)
            {
                CSDebug.LogError("[ModePreviewWindow] EnsureSurface needs a RectTransform - this " +
                                 "window is not on a UI object, so it cannot build its surface.");
                return;
            }

            if (!surface)
            {
                var go = new GameObject("PreviewSurface", typeof(RectTransform), typeof(RawImage));
                var rect = (RectTransform)go.transform;
                rect.SetParent(host, false);
                Stretch(rect);

                surface = go.GetComponent<RawImage>();
                surface.color = Color.white;
                surface.enabled = false;   // nothing to draw until a camera says so
            }

            _surfaceRect = surface.rectTransform;

            if (!focusButton)
            {
                // On the surface itself, so the whole frame is the target. A RawImage is a
                // Graphic, so it raycasts - no extra transparent Image is needed.
                focusButton = surface.gameObject.GetComponent<Button>();
                if (!focusButton) focusButton = surface.gameObject.AddComponent<Button>();
                focusButton.targetGraphic = surface;
                focusButton.transition = Selectable.Transition.None;
                focusButton.onClick.RemoveListener(HandleFocusButton);
                focusButton.onClick.AddListener(HandleFocusButton);
            }

            if (!statusLabel)
            {
                var go = new GameObject("PreviewStatus", typeof(RectTransform));
                var rect = (RectTransform)go.transform;
                rect.SetParent(host, false);
                Stretch(rect);

                var label = go.AddComponent<TextMeshProUGUI>();
                label.alignment = TextAlignmentOptions.Center;
                label.raycastTarget = false;
                label.fontSize = 28f;
                label.color = new Color(1f, 1f, 1f, 0.65f);
                statusLabel = label;
            }

            // Re-assert whatever state the window is in, now that it has the pieces to show it.
            Apply(_state);
        }

        static void Stretch(RectTransform rect)
        {
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = Vector2.zero;
            rect.localScale = Vector3.one;
        }

        /// <summary>"LEVEL PREVIEW NOT AVAILABLE" — no definition, or the build failed.</summary>
        public void ShowUnavailable()
        {
            if (statusLabel) statusLabel.text = unavailableLine;
            Apply(State.Unavailable);
        }

        /// <summary>"LOADING PREVIEW…" while the arena stands up.</summary>
        public void ShowLoading(string modeName)
        {
            if (statusLabel)
                statusLabel.text = string.IsNullOrEmpty(modeName)
                    ? "LOADING PREVIEW…"
                    : $"LOADING {modeName.ToUpperInvariant()}…";
            Apply(State.Loading);
        }

        /// <summary>The live camera is rendering into <see cref="LiveTexture"/> — show it.</summary>
        public void GoLive()
        {
            EnsureRenderTexture();
            Apply(State.Live);
        }

        /// <summary>Stop showing anything. Safe to call when already hidden.</summary>
        public void Hide() => Apply(State.Hidden);

        void Apply(State state)
        {
            _state = state;
            if (HasFocus && state != State.Live) ReleaseFocus();

            bool live = state == State.Live;
            if (surface)
            {
                surface.texture = live ? _renderTexture : null;
                // Disabled, not tinted: a RawImage with a null texture renders its colour as a
                // solid rectangle — the "just a white image" every non-live state used to show.
                surface.enabled = live;
            }

            if (statusLabel)
                statusLabel.gameObject.SetActive(state is State.Unavailable or State.Loading);

            if (focusButton) focusButton.interactable = live && _focusEnabled;
            RefreshHint();
        }

        // ── Focus ────────────────────────────────────────────────────────────

        float _lastTap = -10f;

        void HandleFocusButton()
        {
            if (doubleTapToFocus)
            {
                float now = Time.unscaledTime;
                bool second = now - _lastTap <= doubleTapSeconds;
                _lastTap = second ? -10f : now;
                if (!second) return;
            }
            Request();
        }

        void Request()
        {
            if (!_focusEnabled || _state != State.Live || HasFocus) return;
            OnFocusRequested?.Invoke();
        }

        /// <summary>
        /// Ask for focus exactly as a tap on the surface does. For a separate "fly" control the pad
        /// can reach: the rev-3 configure window draws this surface full-bleed BEHIND its settings,
        /// where it cannot also be the first control in focus order.
        /// </summary>
        public void RequestFocus() => Request();

        /// <summary>
        /// Grant focus. Called by the session once it has actually handed input to the vessel —
        /// the window never grants its own focus.
        /// </summary>
        /// <param name="mouseFlies">The vessel flies on the mouse (a one-thumb hull). Its mouse
        /// buttons then never release focus, whichever input scheme holds the frame.</param>
        public void GrantFocus(bool mouseFlies = false)
        {
            if (HasFocus) return;
            HasFocus = true;
            _mouseFlies = mouseFlies;
            AnyHasFocus = true;
            s_focused = this;
            RefreshHint();
        }

        /// <summary>Give focus back to the UI. Idempotent.</summary>
        public void ReleaseFocus()
        {
            if (!HasFocus) return;
            HasFocus = false;
            AnyHasFocus = false;
            if (s_focused == this) s_focused = null;
            RefreshHint();
            OnFocusReleased?.Invoke();
        }

        /// <summary>
        /// Focus is given up by Escape, gamepad Select / View, or a tap outside the window. Read from
        /// the devices directly rather than through the EventSystem, because a focused window has
        /// navigation events switched off — that is the point of focus.
        ///
        /// Deliberately NOT gamepad B / East: while flying, every face button belongs to the
        /// vessel. Select mirrors the freestyle exit (OverviewGesture) and flight never uses it;
        /// it was Start until Start became Settings on the app shell (2026-10-21).
        /// </summary>
        bool WantsRelease()
        {
            var pad = Gamepad.current;
            if (pad != null && pad.selectButton.wasPressedThisFrame)
                return true;

            var keyboard = Keyboard.current;
            if (keyboard != null && keyboard.escapeKey.wasPressedThisFrame)
                return true;

            // Not while the mouse flies the ship. On a one-thumb hull the LEFT BUTTON is a flight
            // control (the Sparrow's guns) and a locked cursor sits mid-screen, so testing it here
            // read shots as "pressed outside the window" whenever the window sat off centre, and
            // ended the flight. The cursor lock alone was not enough: it lapses for a frame
            // whenever another scheme takes over (a connected pad's stick, a pause), and the click
            // that hands flight back to the mouse lands in that frame. Escape still releases.
            if (!_mouseFlies && Cursor.lockState == CursorLockMode.None &&
                PressedOutsideWindow(Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame,
                    Mouse.current?.position.ReadValue() ?? default))
                return true;

            var touch = Touchscreen.current;
            if (touch != null && PressedOutsideWindow(touch.primaryTouch.press.wasPressedThisFrame,
                    touch.primaryTouch.position.ReadValue()))
                return true;

            return false;
        }

        bool PressedOutsideWindow(bool pressed, Vector2 screenPosition)
        {
            if (!pressed || !_surfaceRect) return false;

            var canvas = _surfaceRect.GetComponentInParent<Canvas>();
            var cam = canvas && canvas.renderMode != RenderMode.ScreenSpaceOverlay
                ? canvas.worldCamera
                : null;
            return !RectTransformUtility.RectangleContainsScreenPoint(_surfaceRect, screenPosition, cam);
        }

        void RefreshHint()
        {
            if (focusHint) focusHint.SetActive(_focusEnabled && _state == State.Live && !HasFocus);
        }

        // ── Render texture ───────────────────────────────────────────────────

        /// <summary>
        /// The surface renders at <b>the pixel size it is actually drawn at</b>.
        ///
        /// <para>The height used to be a fixed authored 360, which is not a resolution — it is a
        /// resolution the window is only correct at by coincidence. The card's surface is ~625 px
        /// tall on a 1080p display, so every preview was being upscaled ~1.7x and read as soft;
        /// on a 4K display it would have been 3.5x. Measuring instead means the view is sharp at
        /// every resolution and never renders more pixels than it shows.</para>
        ///
        /// <para>Measured through the canvas scale factor, because a <c>RectTransform</c>'s rect
        /// is in CANVAS units and a <c>CanvasScaler</c> is the whole point of this project's UI —
        /// reading <c>rect.height</c> alone reports reference-resolution units, which is a
        /// different number from pixels on every display but the reference one.</para>
        ///
        /// <para>Anti-aliasing follows the pipeline's own MSAA rather than being pinned off, so
        /// the window matches what the game does with the same geometry.</para>
        /// </summary>
        void EnsureRenderTexture()
        {
            int height = MeasuredRenderHeight();
            if (_renderTexture && _textureHeight == height) return;

            // A LIVE texture is never swapped. Something is bound to it - the arena camera or the
            // borrowed gameplay camera - and neither is told, so replacing it here would leave a
            // camera drawing into a destroyed surface, which is the white rectangle the ordered
            // handover exists to make impossible. A resize therefore waits for the window to be
            // idle, which is exactly when a card is opened.
            if (_renderTexture)
            {
                if (_state is State.Loading or State.Live) return;
                ReleaseRenderTexture();
            }

            float aspect = 16f / 9f;
            if (_surfaceRect && _surfaceRect.rect.height > 1f)
                // 8:1, not 4:1: the configure window's preview is a wide banner (~6.3:1); a 4:1 texture
                // drawn into it stretched the arena sideways by 1.6x.
                aspect = Mathf.Clamp(_surfaceRect.rect.width / _surfaceRect.rect.height * Mathf.Max(1f, textureWidthScale),
                                     0.25f, 8f);

            _textureHeight = height;
            _renderTexture = new RenderTexture(Mathf.Max(64, Mathf.RoundToInt(height * aspect)), height, 24)
            {
                name = "ModePreviewRT",
                antiAliasing = Mathf.Max(1, QualitySettings.antiAliasing),
                filterMode = FilterMode.Bilinear,
                useMipMap = false,
            };
            _textureAspect = aspect;
            FitTextureToSurface();
        }

        float _textureAspect;

        /// <summary>The surface's frame changed size (the configure window's tray): show the matching part of the texture.</summary>
        void OnRectTransformDimensionsChange() => FitTextureToSurface();

        /// <summary>
        /// Shows the centre of a texture wider than the surface, never stretched: the visible width is the surface's aspect
        /// over the texture's (<see cref="VisibleWidth"/>). With <see cref="textureWidthScale"/> at 1 it is the whole texture.
        /// </summary>
        void FitTextureToSurface()
        {
            if (!surface || !_surfaceRect || _textureAspect <= 0f) return;
            var r = _surfaceRect.rect;
            float w = VisibleWidth(r.width, r.height, _textureAspect);
            surface.uvRect = new Rect(0.5f - w / 2f, 0f, w, 1f);
        }

        /// <summary>The share of the texture's width a surface of this size shows undistorted (0..1). Pure, for tests.</summary>
        internal static float VisibleWidth(float surfaceWidth, float surfaceHeight, float textureAspect)
        {
            if (surfaceHeight <= 1f || textureAspect <= 0f) return 1f;
            return Mathf.Clamp01(surfaceWidth / surfaceHeight / textureAspect);
        }

        /// <summary>
        /// The part of <see cref="LiveTexture"/> the surface shows (viewport 0..1), two texels wider on each side for the
        /// filter. A texture made wider for the tray (<see cref="textureWidthScale"/>) is about 1.6 times the width at rest.
        /// </summary>
        public Rect VisibleView
        {
            get
            {
                if (!surface || !_renderTexture) return new Rect(0f, 0f, 1f, 1f);
                float half = Mathf.Min(0.5f, surface.uvRect.width / 2f + 2f / _renderTexture.width);
                return new Rect(0.5f - half, 0f, half * 2f, 1f);
            }
        }

        /// <summary>The surface's height in real screen pixels, clamped to the authored ceiling.</summary>
        int MeasuredRenderHeight()
        {
            if (!_surfaceRect || _surfaceRect.rect.height <= 1f)
                return Mathf.Clamp(renderHeight, 64, maxRenderHeight);

            var canvas = _surfaceRect.GetComponentInParent<Canvas>();
            float scale = canvas ? canvas.scaleFactor : 1f;
            int measured = Mathf.RoundToInt(_surfaceRect.rect.height * Mathf.Max(0.01f, scale));
            return Mathf.Clamp(measured, 64, maxRenderHeight);
        }

        void ReleaseRenderTexture()
        {
            if (surface) surface.texture = null;
            if (!_renderTexture) return;
            _renderTexture.Release();
            Destroy(_renderTexture);
            _renderTexture = null;
            _textureHeight = 0;
        }
    }
}
