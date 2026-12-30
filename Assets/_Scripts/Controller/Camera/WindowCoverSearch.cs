using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Finds one open menu window's (or screen's) backing and holds it with <see cref="HiddenWorldCrop"/> while the window
    /// is open. The backing is found by what it is - a plain Image across the screen, solid or nearly so - so every window
    /// gets it with nothing to wire. It is looked for in the first seconds after <see cref="Begin"/>, and again when the
    /// one found goes away (the configure window swaps its panels).
    /// </summary>
    public sealed class WindowCoverSearch
    {
        const float Seconds = 2f;
        const float Interval = 0.25f;

        static readonly List<Image> s_images = new();

        Image _cover;
        float _until;
        float _next;

        /// <summary>The window has just opened.</summary>
        public void Begin() => _until = Time.unscaledTime + Seconds;

        /// <summary>Once a frame while the window under <paramref name="root"/> is open.</summary>
        public void Tick(Component root)
        {
            float now = Time.unscaledTime;
            if (_cover && !_cover.isActiveAndEnabled)
            {
                Drop();
                _until = now + Seconds;
            }

            if (_cover || !root || now > _until || now < _next) return;
            _next = now + Interval;

            root.GetComponentsInChildren(false, s_images);
            Image found = null;
            foreach (var image in s_images)
            {
                if (image.sprite || image.material != image.defaultMaterial || !HiddenWorldCrop.Covers(image)) continue;
                if (!found) found = image;
                if (!HiddenWorldCrop.IsSolid(image)) continue;
                found = image;
                break;
            }
            s_images.Clear();
            if (!found) return;

            _cover = found;
            HiddenWorldCrop.AddCover(found);
        }

        /// <summary>The window is closing: the world is drawn whole again from this frame on.</summary>
        public void Drop()
        {
            if (_cover is null) return;
            HiddenWorldCrop.RemoveCover(_cover);
            _cover = null;
        }
    }
}
