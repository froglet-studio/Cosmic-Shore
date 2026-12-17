using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The 2D flipbooks of the vessels on the Ark's Squads pads (Shombith, 2026-11-29: "I want it in 2D", "the tiger moth
    /// starting to flap its wings", "the vessels are not respective the domain or the color set"). Each hull's frames are
    /// rendered from its own model (`Tools/Build/ark_squad_flipbooks/`, written by `author_ark_squad_flipbooks.py`) in two
    /// layers of the same frames: the HULL in greys without its domain parts, and the DOMAIN parts alone in white, which
    /// <see cref="ArkHangarMotion"/> tints with the squad domain's colour from the worn colour set. The frames: an idle
    /// loop (the authored wingbeat takes where a hull has them), then one clip per element in <see cref="ClipOrder"/>
    /// (the hull's own element morph and the take that goes with it), in rows of <see cref="Columns"/>.
    /// </summary>
    [CreateAssetMenu(fileName = "ArkSquadFlipbooks", menuName = "CosmicShore/UI/Ark Squad Flipbooks")]
    public sealed class ArkSquadFlipbooksSO : ScriptableObject
    {
        /// <summary>The element clips, in the order they follow the idle loop.</summary>
        public static readonly Element[] ClipOrder = { Element.Mass, Element.Charge, Element.Space, Element.Time };

        [System.Serializable]
        public sealed class Entry
        {
            public VesselClassType vessel = VesselClassType.Any;
            [Tooltip("The hull in greys, its domain parts cut out (they hide what is behind them).")]
            public Texture2D hull;
            [Tooltip("The domain parts alone, white: tinted with the squad's domain colour.")]
            public Texture2D domain;
        }

        [Header("Layout (as the renderer writes it)")]
        [Min(1)] public int columns = 8;
        [Min(1)] public int cellWidth = 256;
        [Min(1)] public int cellHeight = 192;
        [Min(1)] public int idleFrames = 12;
        [Min(1)] public int clipFrames = 8;

        [Header("Playback")]
        [Tooltip("Frames per second of the idle loop and the clips.")]
        [Min(1f)] public float framesPerSecond = 12f;

        [SerializeField] private List<Entry> entries = new();

        public IReadOnlyList<Entry> Entries => entries;

        /// <summary>The hull's flipbook, if it has one (a hull without one shows its still).</summary>
        public bool TryGet(VesselClassType vessel, out Entry entry)
        {
            foreach (var e in entries)
                if (e != null && e.vessel == vessel && e.hull)
                {
                    entry = e;
                    return true;
                }
            entry = null;
            return false;
        }

        /// <summary>Frame <paramref name="frame"/>'s rectangle in the atlas, in uv (the atlas's top row is frame 0).</summary>
        public Rect Uv(Texture texture, int frame)
        {
            if (!texture) return new Rect(0f, 0f, 1f, 1f);
            float w = (float)cellWidth / texture.width, h = (float)cellHeight / texture.height;
            int col = frame % columns, row = frame / columns;
            return new Rect(col * w, 1f - (row + 1) * h, w, h);
        }

        /// <summary>The first frame of <paramref name="element"/>'s clip, or -1.</summary>
        public int ClipStart(Element element)
        {
            int i = System.Array.IndexOf(ClipOrder, element);
            return i < 0 ? -1 : idleFrames + i * clipFrames;
        }
    }
}
