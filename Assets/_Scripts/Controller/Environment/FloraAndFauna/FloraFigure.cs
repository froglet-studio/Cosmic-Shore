using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A plant's finished form, drawn offline: every prism's pose and size, and the prism its limb grows from. The
    /// table is written by <c>Tools/Build/author_figure_flora_assets.py</c> and grown by <see cref="FigureFlora"/>.
    ///
    /// <para>The crystal stands at the figure's origin and local +y is up. A site's parent is always earlier in the
    /// table than the site (-1 = the crystal), and the sites are sorted by <see cref="Wave"/>, their hop count from
    /// the crystal: laying the table in order is growing outward from the heart.</para>
    /// </summary>
    public sealed class FloraFigure
    {
        const uint Magic = 0x47494646;   // "FFIG"
        const ushort Version = 1;
        const ushort FacesFlag = 1;
        const int HeaderBytes = 16;
        const int SiteBytes = 48;

        /// <summary>How far a Space plant's sites stand apart, and how much longer its prisms are, against the drawn
        /// figure. Its cross-section thins to keep the volume, so it out-spans the armoured Mass plant.</summary>
        const float SpaceSpread = 2f;

        public readonly Vector3[] Positions;
        public readonly Quaternion[] Rotations;
        public readonly Vector3[] Sizes;
        public readonly int[] Parents;
        public readonly int[] Wave;

        /// <summary>How far the crystal stands above the ground the plant is rooted in.</summary>
        public readonly float HeartHeight;

        /// <summary>True for a form with a front: it stands with its local z level and square to its axis, as a fan of
        /// <see cref="PhyllotacticFlora"/> does, and not turned at random. A cell can then lay a curtain along a ring.</summary>
        public readonly bool Faces;

        public int Count => Positions.Length;

        static readonly Dictionary<int, FloraFigure> Loaded = new();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => Loaded.Clear();

        FloraFigure(int count, float heartHeight, bool faces)
        {
            Positions = new Vector3[count];
            Rotations = new Quaternion[count];
            Sizes = new Vector3[count];
            Parents = new int[count];
            Wave = new int[count];
            HeartHeight = heartHeight;
            Faces = faces;
        }

        /// <summary>The figure an asset holds, read once and shared by every plant of the species. Null for a missing
        /// asset or one this version cannot read.</summary>
        public static FloraFigure For(TextAsset asset)
        {
            if (!asset) return null;
            int key = asset.GetInstanceID();
            if (Loaded.TryGetValue(key, out var figure)) return figure;
            TryRead(asset.bytes, out figure);
            Loaded[key] = figure;
            return figure;
        }

        /// <summary>Reads a figure's bytes. False when they are not one, or break the parent-first order.</summary>
        public static bool TryRead(byte[] data, out FloraFigure figure)
        {
            figure = null;
            if (data == null || data.Length < HeaderBytes) return false;
            if (BitConverter.ToUInt32(data, 0) != Magic || BitConverter.ToUInt16(data, 4) != Version) return false;
            int count = BitConverter.ToInt32(data, 8);
            if (count <= 0 || data.Length != HeaderBytes + (long)count * SiteBytes) return false;

            var read = new FloraFigure(count, BitConverter.ToSingle(data, 12),
                (BitConverter.ToUInt16(data, 6) & FacesFlag) != 0);
            for (int i = 0; i < count; i++)
            {
                int at = HeaderBytes + i * SiteBytes;
                float F(int k) => BitConverter.ToSingle(data, at + 4 * k);
                read.Positions[i] = new Vector3(F(0), F(1), F(2));
                read.Rotations[i] = new Quaternion(F(3), F(4), F(5), F(6));
                read.Sizes[i] = new Vector3(F(7), F(8), F(9));
                read.Parents[i] = BitConverter.ToInt32(data, at + 40);
                read.Wave[i] = BitConverter.ToInt32(data, at + 44);
                if (read.Parents[i] >= i || read.Parents[i] < -1) return false;
                if (i > 0 && read.Wave[i] < read.Wave[i - 1]) return false;
            }
            figure = read;
            return true;
        }

        /// <summary>
        /// How far apart this element spreads the figure's sites. One drawing serves all four elements because each
        /// change below keeps prisms that do not touch from touching: Mass spreads by exactly what its shields reach
        /// past its shrunken boxes, and a Space prism stays inside the drawn prism scaled whole.
        /// </summary>
        public static float Spread(Element element) => element switch
        {
            Element.Mass => 2f * ElementalArmour.ShieldReach * FloraElementalForm.MassAxisScale,
            Element.Space => SpaceSpread,
            _ => 1f,
        };

        /// <summary>A drawn prism's size as this element lays it (long axis = local z).</summary>
        public static Vector3 Shape(Vector3 drawn, Element element)
        {
            if (element == Element.Mass) return drawn * FloraElementalForm.MassAxisScale;
            if (element != Element.Space) return drawn;
            float thin = 1f / Mathf.Sqrt(SpaceSpread);
            return new Vector3(drawn.x * thin, drawn.y * thin, drawn.z * SpaceSpread);
        }
    }
}
