using System.Collections.Generic;
using CosmicShore.Core;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The world behind a solid menu window is drawn only where it can still be seen.
    ///
    /// <para>The menu's scene camera draws the whole cell every frame, and a window whose veil is solid then paints over
    /// all of it but the strip behind the top bar (84 of 1080 units). The configure window also draws a second world in
    /// its preview, so a built-in GPU fell from 60 fps in the lava lamp to 33 with it open (Ryzen 5 7530U, 2026-12-24).
    /// The camera is narrowed to the strip with <see cref="WormholeGeometry.Crop"/>: every point it still draws lands on
    /// the pixel it had, and culling follows the crop. It stays enabled, so <c>Camera.main</c> holds.</para>
    ///
    /// <para>A veil at 95% (Arcade, Hangar, Toy Box...) still shows the world faintly. On a GPU built into the CPU one
    /// picture of the world stands behind it (<see cref="HiddenWorldStill"/>) and the camera is narrowed the same way;
    /// on any other GPU the live world stays. A thinner veil (Settings) always keeps the live world.</para>
    /// </summary>
    public static class HiddenWorldCrop
    {
        /// <summary>Extra share of the screen drawn past the visible edge, so bloom still bleeds in from below it.</summary>
        public const float Margin = 0.04f;

        /// <summary>The least the camera draws when nothing of the world shows.</summary>
        public const float MinHeight = 0.02f;

        /// <summary>The thinnest veil that counts as a menu window's backing: they are authored at 0.95.</summary>
        public const float VeilAlpha = 0.94f;

        const float SolidAlpha = 0.999f;
        const float PixelSlack = 0.5f;

        static readonly Rect Full = new(0f, 0f, 1f, 1f);
        static readonly List<Graphic> s_covers = new();
        static readonly Vector3[] s_corners = new Vector3[4];
        static Camera s_cropped;

        // Enter Play Mode keeps statics (domain reload is off).
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            s_covers.Clear();
            s_cropped = null;
        }

        /// <summary>A window's backing (solid, or a veil) is on screen. Its size and alpha are read again every frame.</summary>
        public static void AddCover(Graphic cover)
        {
            if (cover && !s_covers.Contains(cover)) s_covers.Add(cover);
        }

        /// <summary>The window is closing: the world is drawn whole again from this frame on.</summary>
        public static void RemoveCover(Graphic cover) => s_covers.Remove(cover);

        /// <summary>
        /// Once a frame, after the camera is posed. <paramref name="allowed"/> false always draws the whole view.
        /// </summary>
        public static void Apply(Camera cam, bool allowed)
        {
            if (!cam)
            {
                // The menu's scene is closing and its camera went first: the picture must not outlive it.
                HiddenWorldStill.Drop();
                s_cropped = null;
                return;
            }

            bool veiled = false;
            float veilTop = 0f;
            Rect visible = allowed ? VisibleNow(out veiled, out veilTop) : Full;
            if (visible.height >= 1f) HiddenWorldStill.Drop();
            // The frame a veil arrives the world is still drawn whole: that is the frame the picture is taken from.
            else if (veiled && !HiddenWorldStill.Show(cam, veilTop)) visible = Full;

            if (visible.height >= 1f)
            {
                if (s_cropped) Restore(s_cropped);
                s_cropped = null;
                return;
            }

            if (s_cropped && s_cropped != cam) Restore(s_cropped);
            s_cropped = cam;
            CropTo(cam, visible);
        }

        /// <summary>
        /// Draws only <paramref name="view"/> (viewport 0..1) of what <paramref name="cam"/> shows, in place. The
        /// projection is taken from the whole view each time, so a change of field of view or screen shape carries over.
        /// </summary>
        public static void CropTo(Camera cam, Rect view)
        {
            Restore(cam);
            Matrix4x4 whole = cam.projectionMatrix;
            cam.rect = view;
            cam.projectionMatrix = WormholeGeometry.Crop(whole, view);
        }

        static void Restore(Camera cam)
        {
            cam.rect = Full;
            cam.ResetProjectionMatrix();
        }

        // A solid cover wins over a veil, whichever opened last: behind it nothing shows, so no picture is needed.
        static Rect VisibleNow(out bool veiled, out float veilTop)
        {
            veiled = false;
            veilTop = 0f;
            Rect behindVeil = Full;
            for (int i = s_covers.Count - 1; i >= 0; i--)
            {
                var graphic = s_covers[i];
                if (!graphic) { s_covers.RemoveAt(i); continue; }
                if (!TryGetScreenRect(graphic, VeilAlpha, out var cover)) continue;

                Rect visible = VisibleStrip(cover, Screen.width, Screen.height);
                if (visible.height >= 1f) continue;
                if (IsSolid(graphic)) { veiled = false; return visible; }
                if (veiled || !GraphicsCuts.StillsWorldBehindMenus) continue;
                veiled = true;
                veilTop = Mathf.Min(1f, cover.yMax / Screen.height);
                behindVeil = visible;
            }
            return behindVeil;
        }

        /// <summary>
        /// True when <paramref name="graphic"/> covers most of the screen this frame as a window's backing: solid, or a
        /// veil of at least <see cref="VeilAlpha"/>.
        /// </summary>
        public static bool Covers(Graphic graphic) =>
            TryGetScreenRect(graphic, VeilAlpha, out var rect) && VisibleStrip(rect, Screen.width, Screen.height).height < 1f;

        /// <summary>True when nothing at all shows through <paramref name="graphic"/>'s own colour.</summary>
        public static bool IsSolid(Graphic graphic) => graphic.color.a >= SolidAlpha;

        /// <summary>
        /// True when an open window's solid backing is drawn over all of <paramref name="screenRect"/> (screen pixels), the
        /// area <paramref name="element"/> draws in on the same overlay canvas: nobody can see it. An element inside the
        /// window that owns the backing, or in a layer above it, is never behind it.
        /// </summary>
        public static bool IsBehindCover(Transform element, Rect screenRect)
        {
            for (int i = 0; i < s_covers.Count; i++)
            {
                var cover = s_covers[i];
                if (TryGetScreenRect(cover, SolidAlpha, out var solid) && Contains(solid, screenRect)
                    && !cover.canvas.overrideSorting && IsDrawnAfter(cover.transform, element))
                    return true;
            }
            return false;
        }

        /// <summary>True when <paramref name="outer"/> holds all of <paramref name="inner"/>, to half a pixel. Pure; unit-tested.</summary>
        public static bool Contains(Rect outer, Rect inner) =>
            inner.xMin >= outer.xMin - PixelSlack && inner.xMax <= outer.xMax + PixelSlack
            && inner.yMin >= outer.yMin - PixelSlack && inner.yMax <= outer.yMax + PixelSlack;

        /// <summary>
        /// True when <paramref name="later"/> sits on a branch after <paramref name="earlier"/>'s under their nearest common
        /// parent, which is what draws it on top inside one canvas. False when one holds the other. Unit-tested.
        /// </summary>
        public static bool IsDrawnAfter(Transform later, Transform earlier)
        {
            Transform earlierBranch = null, common = earlier;
            while (common && !later.IsChildOf(common))
            {
                earlierBranch = common;
                common = common.parent;
            }
            if (!common || !earlierBranch || later == common) return false;

            Transform laterBranch = later;
            while (laterBranch.parent != common) laterBranch = laterBranch.parent;
            return laterBranch.GetSiblingIndex() > earlierBranch.GetSiblingIndex();
        }

        static bool TryGetScreenRect(Graphic graphic, float leastAlpha, out Rect rect)
        {
            rect = default;
            if (!graphic || !graphic.isActiveAndEnabled || graphic.color.a < leastAlpha) return false;

            // Overlay canvases only: there a world corner IS a screen pixel, and the canvas is over every camera.
            var canvas = graphic.canvas;
            if (!canvas || !canvas.enabled || canvas.rootCanvas.renderMode != RenderMode.ScreenSpaceOverlay) return false;

            var renderer = graphic.canvasRenderer;
            if (renderer.cull || renderer.GetAlpha() * renderer.GetInheritedAlpha() < SolidAlpha) return false;

            graphic.rectTransform.GetWorldCorners(s_corners);
            rect = Rect.MinMaxRect(s_corners[0].x, s_corners[0].y, s_corners[2].x, s_corners[2].y);
            return true;
        }

        /// <summary>
        /// The part of the view (viewport 0..1) still seen past a solid <paramref name="cover"/> in screen pixels: the strip
        /// above it plus <see cref="Margin"/>, on whole pixels. The full view unless the cover reaches both sides and the
        /// bottom, because one camera can draw only one rectangle. Pure; unit-tested.
        /// </summary>
        public static Rect VisibleStrip(Rect cover, int screenWidth, int screenHeight)
        {
            if (screenWidth <= 0 || screenHeight <= 0) return Full;
            if (cover.xMin > PixelSlack || cover.yMin > PixelSlack || cover.xMax < screenWidth - PixelSlack) return Full;

            float shown = Mathf.Max(MinHeight, 1f - cover.yMax / screenHeight + Margin);
            if (shown >= 1f) return Full;

            float bottom = Mathf.Floor((1f - shown) * screenHeight) / screenHeight;
            return new Rect(0f, bottom, 1f, 1f - bottom);
        }
    }
}
