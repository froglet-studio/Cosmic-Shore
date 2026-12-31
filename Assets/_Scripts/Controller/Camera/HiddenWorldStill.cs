using System.Collections;
using CosmicShore.Core;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// One picture of the menu's world, standing behind a window whose veil lets 5% of it through, so the world itself
    /// need not be drawn there on every frame. Only where <see cref="GraphicsCuts.StillsWorldBehindMenus"/> says so.
    ///
    /// <para>The menu camera takes the picture itself, at half size, at the end of a frame it drew whole: everything
    /// queued for that camera this frame (creatures, plants, the membrane) is in it. It is shown on a canvas under every
    /// other one, so whatever the screens draw above the world is untouched. <see cref="HiddenWorldCrop"/> alone calls
    /// this, in the same step that narrows or restores the camera, so there is no frame with neither.</para>
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class HiddenWorldStill : MonoBehaviour
    {
        const int SizeDivisor = 2;

        static HiddenWorldStill s_instance;

        RenderTexture _picture;
        Canvas _canvas;
        RawImage _surface;
        Vector2Int _screen;
        bool _taken;
        bool _taking;
        bool _failed;

        // Enter Play Mode keeps statics (domain reload is off).
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => s_instance = null;

        /// <summary>
        /// True once the picture stands behind the menu up to <paramref name="top"/> (viewport 0..1). False while it is
        /// still to be taken (or the screen changed size): draw the world whole on that frame.
        /// </summary>
        public static bool Show(Camera cam, float top)
        {
            if (!s_instance)
            {
                s_instance = CreateIn(cam.gameObject.scene);
            }
            return s_instance.ShowUpTo(cam, top);
        }

        /// <summary>
        /// The picture's object, in the menu camera's scene and dying with it. No <c>HideFlags.DontSave</c>: Unity does not
        /// destroy such an object when a scene loads, so the menu's picture stood over the match (Bidipta, 2026-12-31).
        /// </summary>
        public static HiddenWorldStill CreateIn(Scene scene)
        {
            var go = new GameObject("[HiddenWorldStill]");
            SceneManager.MoveGameObjectToScene(go, scene);
            return go.AddComponent<HiddenWorldStill>();
        }

        /// <summary>No window covers the world: the picture and its memory go.</summary>
        public static void Drop()
        {
            if (!s_instance) return;
            var gone = s_instance;
            s_instance = null;
            gone.gameObject.SetActive(false);   // off this frame; Destroy waits for the end of it
            Destroy(gone.gameObject);
        }

        bool ShowUpTo(Camera cam, float top)
        {
            if (_failed) return false;

            var screen = new Vector2Int(Screen.width, Screen.height);
            if (_taken && screen == _screen && _picture.IsCreated())
            {
                _surface.rectTransform.anchorMax = new Vector2(1f, top);
                _surface.uvRect = new Rect(0f, 0f, 1f, top);
                _canvas.enabled = true;
                return true;
            }

            if (_canvas) _canvas.enabled = false;
            _taken = false;
            if (!_taking) StartCoroutine(Take(cam));
            return false;
        }

        IEnumerator Take(Camera cam)
        {
            _taking = true;
            yield return new WaitForEndOfFrame();
            _taking = false;
            if (!cam || !cam.isActiveAndEnabled) yield break;

            _screen = new Vector2Int(Screen.width, Screen.height);
            if (!Prepare(_screen)) { _failed = true; yield break; }

            var before = cam.targetTexture;
            cam.targetTexture = _picture;
            try { cam.Render(); }
            finally { cam.targetTexture = before; }
            _taken = true;
        }

        bool Prepare(Vector2Int screen)
        {
            int width = Mathf.Max(1, screen.x / SizeDivisor), height = Mathf.Max(1, screen.y / SizeDivisor);
            if (_picture && (_picture.width != width || _picture.height != height)) Release();
            if (!_picture)
            {
                // No alpha channel: the world can leave less than 1 there, and nothing is drawn behind the picture.
                if (!SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.RGB111110Float)) return false;
                _picture = new RenderTexture(width, height, 24, RenderTextureFormat.RGB111110Float, RenderTextureReadWrite.Linear)
                {
                    name = "HiddenWorldStill",
                    hideFlags = HideFlags.DontSave,
                };
            }
            if (!_picture.IsCreated() && !_picture.Create()) return false;

            if (!_canvas)
            {
                _canvas = gameObject.AddComponent<Canvas>();
                _canvas.renderMode = RenderMode.ScreenSpaceOverlay;
                _canvas.sortingOrder = short.MinValue;
                _canvas.enabled = false;

                _surface = new GameObject("Picture").AddComponent<RawImage>();
                _surface.raycastTarget = false;
                var rect = _surface.rectTransform;
                rect.SetParent(transform, false);
                rect.anchorMin = Vector2.zero;
                rect.anchorMax = Vector2.one;
                rect.offsetMin = rect.offsetMax = Vector2.zero;
            }
            _surface.texture = _picture;
            return true;
        }

        void OnDestroy() => Release();

        void Release()
        {
            if (!_picture) return;
            _picture.Release();
            Destroy(_picture);
            _picture = null;
        }
    }
}
