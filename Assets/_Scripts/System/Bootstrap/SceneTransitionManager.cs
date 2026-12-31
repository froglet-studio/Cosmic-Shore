using System;
using System.Threading;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace CosmicShore.Core
{
    /// <summary>
    /// Persistent scene transition service. Manages a full-screen overlay for
    /// fade transitions between scenes.
    ///
    /// Supports two overlay modes:
    ///   1. External splash overlay - use the Bootstrap scene's branded Canvas
    ///      (background image + "LOADING" text). Wire to _splashOverlay.
    ///   2. Programmatic fallback - auto-creates a solid-color overlay if no
    ///      splash is wired.
    ///
    /// Also supports:
    ///   - Local async scene loading with fade in/out
    ///   - Network scene loading (server-authoritative via Netcode)
    ///   - Manual fade control for custom sequences
    ///
    /// Place on the Bootstrap persistent root. Registered in Reflex DI via AppManager.
    /// </summary>
    [DefaultExecutionOrder(-50)]
    public class SceneTransitionManager : MonoBehaviour
    {
        [Header("Splash Overlay (Optional)")]
        [SerializeField, Tooltip("External CanvasGroup to use as the scene transition overlay " +
            "(e.g., the Bootstrap splash screen). If set, the programmatic overlay is not created. " +
            "The referenced Canvas is made persistent and given highest sort order.")]
        CanvasGroup _splashOverlay;

        [Header("Fade Settings")]
        [SerializeField, Tooltip("Duration of the fade-to-black and fade-from-black transitions.")]
        float _fadeDuration = 0.4f;

        [SerializeField, Tooltip("Color of the full-screen fade overlay (only used when no splash overlay is wired).")]
        Color _fadeColor = Color.black;

        [SerializeField, Tooltip("Duration of the reveal into the menu world (the boot splash dissolving into the Toy " +
            "Box, and the cover lifting on a return to the menu). Longer than a plain fade and eased at both ends, so " +
            "the world arrives instead of popping open.")]
        float _revealDuration = 1.2f;

        [SerializeField, Min(0.001f), Tooltip("The longest frame a fade advances by, in seconds. A hitch frame (a " +
            "garbage collection, a first render) then lengthens the fade a little instead of swallowing it whole, " +
            "which is what made the menu bang open after the splash.")]
        float _maxFadeStep = 1f / 30f;

        [Header("Timing")]
        [SerializeField, Tooltip("Brief pause after scene load before fading in, letting the new scene's Awake/Start run.")]
        float _postLoadSettleDelay = 0.1f;

        CanvasGroup _fadeCanvasGroup;
        Canvas _fadeCanvas;
        bool _isTransitioning;
        bool _holdingOrientation;
        CancellationTokenSource _cts;

        /// <summary>
        /// True while a scene transition is in progress.
        /// </summary>
        public bool IsTransitioning => _isTransitioning;

        /// <summary>True while the overlay covers any of the screen (the splash is up or fading).</summary>
        public bool IsCovering => _fadeCanvasGroup != null && _fadeCanvasGroup.alpha > 0.01f;

        /// <summary>
        /// Fired after a scene finishes loading and the fade-in begins.
        /// </summary>
        public event Action<string> OnSceneLoadComplete;

        #region Unity Lifecycle

        void Awake()
        {
            _cts = new CancellationTokenSource();

            if (_splashOverlay != null)
                AdoptSplashOverlay();
            else
                CreateFadeOverlay();
            HoldOrientationWhileCovering();
        }

        static readonly Unity.Profiling.ProfilerMarker s_lateUpdateMarker = new("SceneTransitionManager.LateUpdate");

        // Whatever raised or lowered the cover (a fade, SetFadeImmediate, the boot's own splash), the screen follows it.
        void LateUpdate()
        {
            using var stallScope = s_lateUpdateMarker.Auto();
            HoldOrientationWhileCovering();
        }

        /// <summary>
        /// While the cover is up something heavy is loading under it, so the screen keeps the orientation it has
        /// (<see cref="CosmicShore.Gameplay.ScreenOrientationPolicy.HoldForLoading"/>): turning the phone mid-load
        /// rebuilt the surface and every canvas while the load held the main thread, and the phone froze. The turn waits
        /// and happens once, when the cover has fully lifted.
        /// </summary>
        void HoldOrientationWhileCovering()
        {
            if (_holdingOrientation == IsCovering) return;
            _holdingOrientation = IsCovering;
            CosmicShore.Gameplay.ScreenOrientationPolicy.HoldForLoading(_holdingOrientation);
        }

        void OnDestroy()
        {
            // only the instance that holds lets go (a stale duplicate going away must not lift a live cover's hold)
            if (_holdingOrientation) CosmicShore.Gameplay.ScreenOrientationPolicy.HoldForLoading(false);
            _cts?.Cancel();
            _cts?.Dispose();
            _cts = null;
        }

        #endregion

        #region Public API - Scene Loading

        /// <summary>
        /// Load a scene locally with fade transitions.
        /// </summary>
        public async UniTask LoadSceneAsync(string sceneName, bool fadeOut = true, bool fadeIn = true)
        {
            if (_isTransitioning)
            {
                Debug.LogWarning($"[SceneTransition] Already transitioning. Ignoring request for '{sceneName}'.");
                return;
            }

            _isTransitioning = true;

            // Guard against _cts being null (e.g. if OnDestroy ran on a stale instance
            // during shutdown). Without this, _cts.Token below would NRE and leave the
            // fade overlay stuck opaque with the scene never loading.
            if (_cts == null)
                _cts = new CancellationTokenSource();

            try
            {
                var ct = _cts.Token;

                if (fadeOut)
                    await FadeAsync(0f, 1f, ct);

                var op = SceneManager.LoadSceneAsync(sceneName);
                if (op == null)
                {
                    // Unity returns null when the scene isn't in build settings or when
                    // called at a disallowed lifecycle moment. Fall back to a synchronous
                    // load so we never leave the player staring at a black overlay.
                    Debug.LogError($"[SceneTransition] SceneManager.LoadSceneAsync('{sceneName}') " +
                                   "returned null. Falling back to synchronous load.");
                    SceneManager.LoadScene(sceneName);
                }
                else
                {
                    await op.ToUniTask(cancellationToken: ct);
                }

                // Let the new scene's Awake/Start complete.
                if (_postLoadSettleDelay > 0f)
                {
                    await UniTask.Delay(
                        TimeSpan.FromSeconds(_postLoadSettleDelay),
                        DelayType.UnscaledDeltaTime,
                        cancellationToken: ct);
                }

                OnSceneLoadComplete?.Invoke(sceneName);

                if (fadeIn)
                    await FadeAsync(1f, 0f, ct);
            }
            catch (OperationCanceledException) { }
            catch (Exception ex)
            {
                Debug.LogError($"[SceneTransition] LoadSceneAsync failed for '{sceneName}': {ex}. " +
                               "Clearing overlay and attempting direct load.");

                // Clear the overlay so the user isn't stuck on a black screen.
                SetFadeImmediate(0f);

                // If the target scene hasn't loaded yet, try a plain synchronous load.
                if (SceneManager.GetActiveScene().name != sceneName)
                {
                    try { SceneManager.LoadScene(sceneName); }
                    catch (Exception loadEx)
                    {
                        Debug.LogError($"[SceneTransition] Synchronous fallback also failed for " +
                                       $"'{sceneName}': {loadEx}");
                    }
                }
            }
            finally
            {
                _isTransitioning = false;
            }
        }

        /// <summary>
        /// Load a scene through the Netcode SceneManager (server-authoritative).
        /// Falls back to local load if NetworkManager isn't available.
        /// </summary>
        public async UniTask LoadNetworkSceneAsync(string sceneName)
        {
            if (_isTransitioning)
            {
                Debug.LogWarning($"[SceneTransition] Already transitioning. Ignoring request for '{sceneName}'.");
                return;
            }

            _isTransitioning = true;

            if (_cts == null)
                _cts = new CancellationTokenSource();

            try
            {
                var ct = _cts.Token;

                await FadeAsync(0f, 1f, ct);

                var nm = NetworkManager.Singleton;

                if (nm != null && nm.IsServer && nm.SceneManager != null)
                {
                    CSDebug.LogVerbose(CSLogChannel.Boot, $"[SceneTransition] Server loading network scene: {sceneName}");
                    nm.SceneManager.LoadScene(sceneName, LoadSceneMode.Single);

                    // Network scene loads are asynchronous on the server.
                    // Wait until the active scene name matches the target.
                    await UniTask.WaitUntil(
                        () => SceneManager.GetActiveScene().name == sceneName,
                        cancellationToken: ct);
                }
                else if (nm != null && nm.IsClient)
                {
                    // Clients don't initiate network scene loads - the server drives them.
                    // We can still show the fade; the server will trigger the actual load.
                    Debug.LogWarning("[SceneTransition] Client cannot initiate network scene load. Waiting for server.");
                    await UniTask.WaitUntil(
                        () => SceneManager.GetActiveScene().name == sceneName,
                        cancellationToken: ct);
                }
                else
                {
                    // No NetworkManager - fall back to local load.
                    Debug.LogWarning("[SceneTransition] No NetworkManager. Falling back to local load.");
                    await SceneManager.LoadSceneAsync(sceneName).ToUniTask(cancellationToken: ct);
                }

                if (_postLoadSettleDelay > 0f)
                {
                    await UniTask.Delay(
                        TimeSpan.FromSeconds(_postLoadSettleDelay),
                        DelayType.UnscaledDeltaTime,
                        cancellationToken: ct);
                }

                OnSceneLoadComplete?.Invoke(sceneName);

                await FadeAsync(1f, 0f, ct);
            }
            catch (OperationCanceledException) { }
            finally
            {
                _isTransitioning = false;
            }
        }

        #endregion

        #region Public API - Manual Fade Control

        /// <summary>
        /// Fade the overlay to fully opaque (black screen).
        /// </summary>
        public async UniTask FadeToBlack()
            => await FadeAsync(0f, 1f, EnsureCtsToken());

        /// <summary>
        /// Fade the overlay to fully transparent (reveal scene).
        /// </summary>
        public async UniTask FadeFromBlack()
            => await FadeAsync(1f, 0f, EnsureCtsToken());

        /// <summary>
        /// The overlay dissolves into the menu world: <see cref="_revealDuration"/> long, eased at both ends, and
        /// hitch-proof like every fade. Raises <see cref="RevealStarted"/> first, so the menu's own entrances play as
        /// the world appears rather than behind the opaque splash.
        /// </summary>
        public async UniTask RevealAsync()
        {
            RevealStarted?.Invoke();
            await FadeAsync(1f, 0f, EnsureCtsToken(), _revealDuration, eased: true);
        }

        /// <summary>Raised when <see cref="RevealAsync"/> begins: the splash starts to dissolve into the menu.</summary>
        public static event Action RevealStarted;

        /// <summary>
        /// How far one frame moves a fade: the frame's time, never negative, never more than
        /// <paramref name="maxStep"/>. Pure, so the hitch rule is testable without a scene.
        /// </summary>
        public static float FadeStep(float unscaledDeltaTime, float maxStep) =>
            Mathf.Clamp(unscaledDeltaTime, 0f, Mathf.Max(0.0001f, maxStep));

        /// <summary>Smoothstep: a fade that starts and ends at rest. 0 and 1 map to themselves.</summary>
        public static float EaseInOut(float t)
        {
            t = Mathf.Clamp01(t);
            return t * t * (3f - 2f * t);
        }

        CancellationToken EnsureCtsToken()
        {
            if (_cts == null)
                _cts = new CancellationTokenSource();
            return _cts.Token;
        }

        /// <summary>
        /// Set the overlay alpha immediately without animation.
        /// 0 = fully transparent, 1 = fully opaque.
        /// </summary>
        public void SetFadeImmediate(float alpha)
        {
            // Defensive guard: a UGS-SDK await resuming on the ThreadPool can land here,
            // and any UnityEngine.Object access (incl. `== null`) throws
            // EnsureRunningOnMainThread. Bail loudly instead of crashing the scene flow.
            if (!MainThreadDispatcher.IsOnMainThread)
            {
                Debug.LogError(
                    "[SceneTransitionManager] SetFadeImmediate called off main thread - " +
                    "caller forgot `.AsMainThread()` on a UGS / Netcode Task await " +
                    "(see UniTaskExtensions.cs). Ignoring to avoid EnsureRunningOnMainThread.");
                return;
            }

            if (_fadeCanvasGroup == null) return;
            _fadeCanvasGroup.alpha = alpha;
            _fadeCanvasGroup.blocksRaycasts = alpha > 0.01f;
            _fadeCanvasGroup.interactable = alpha > 0.01f;
        }

        #endregion

        #region Internal - Fade Animation

        UniTask FadeAsync(float from, float to, CancellationToken ct) => FadeAsync(from, to, ct, _fadeDuration, eased: false);

        async UniTask FadeAsync(float from, float to, CancellationToken ct, float duration, bool eased)
        {
            if (_fadeCanvasGroup == null) return;

            _fadeCanvasGroup.alpha = from;
            _fadeCanvasGroup.blocksRaycasts = true;
            _fadeCanvasGroup.interactable = true;

            if (duration <= 0f)
            {
                _fadeCanvasGroup.alpha = to;
                _fadeCanvasGroup.blocksRaycasts = to > 0.01f;
                _fadeCanvasGroup.interactable = to > 0.01f;
                return;
            }

            float elapsed = 0f;
            while (elapsed < duration)
            {
                ct.ThrowIfCancellationRequested();
                elapsed += FadeStep(Time.unscaledDeltaTime, _maxFadeStep);
                float t = Mathf.Clamp01(elapsed / duration);
                _fadeCanvasGroup.alpha = Mathf.Lerp(from, to, eased ? EaseInOut(t) : t);
                await UniTask.Yield(ct);
            }

            _fadeCanvasGroup.alpha = to;
            _fadeCanvasGroup.blocksRaycasts = to > 0.01f;
            _fadeCanvasGroup.interactable = to > 0.01f;
        }

        #endregion

        #region Internal - Overlay Construction

        /// <summary>
        /// Uses an existing scene Canvas (e.g., the Bootstrap splash screen) as the
        /// persistent transition overlay. Makes it DontDestroyOnLoad and sets highest
        /// sort order so it renders on top of all game content.
        /// </summary>
        void AdoptSplashOverlay()
        {
            _fadeCanvasGroup = _splashOverlay;

            var canvas = _splashOverlay.GetComponentInParent<Canvas>();
            if (canvas != null)
            {
                canvas.sortingOrder = 32767;
                DontDestroyOnLoad(canvas.gameObject);
                _fadeCanvas = canvas;
            }

            // interactable mirrors blocksRaycasts everywhere this group is driven:
            // the adopted splash hosts the BootStatusPanel retry button, which must
            // be tappable while the overlay is visible. The only Selectable under
            // either overlay variant is that button, and BootStatusPanel keeps it
            // inactive outside of BootStatusMode.Retry.
            _fadeCanvasGroup.alpha = 1f;
            _fadeCanvasGroup.blocksRaycasts = true;
            _fadeCanvasGroup.interactable = true;
        }

        void CreateFadeOverlay()
        {
            // Root canvas - screen-space overlay, highest sort order.
            var canvasGO = new GameObject("[SceneTransition_Overlay]");
            canvasGO.transform.SetParent(transform, false);

            _fadeCanvas = canvasGO.AddComponent<Canvas>();
            _fadeCanvas.renderMode = RenderMode.ScreenSpaceOverlay;
            _fadeCanvas.sortingOrder = 32767;

            var scaler = canvasGO.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920, 1080);

            canvasGO.AddComponent<GraphicRaycaster>();

            // Full-screen image with CanvasGroup for alpha control.
            var imageGO = new GameObject("FadeImage");
            imageGO.transform.SetParent(canvasGO.transform, false);

            var rt = imageGO.AddComponent<RectTransform>();
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = Vector2.zero;
            rt.offsetMax = Vector2.zero;

            var image = imageGO.AddComponent<Image>();
            image.color = _fadeColor;
            image.raycastTarget = true;

            _fadeCanvasGroup = imageGO.AddComponent<CanvasGroup>();
            _fadeCanvasGroup.alpha = 0f;
            _fadeCanvasGroup.blocksRaycasts = false;
            _fadeCanvasGroup.interactable = false;
        }

        #endregion
    }
}
