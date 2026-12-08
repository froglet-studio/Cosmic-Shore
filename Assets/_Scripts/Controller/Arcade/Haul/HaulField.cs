using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Haul's field (HAUL.md): HOOPS of neutral prisms, laid by <see cref="HaulController"/> on every peer from the
    /// intensity. A hoop is a few concentric rings of 7 u cubes in one plane, facing the core.
    ///
    /// <para><b>Why hoops, not bales</b> (2026-12-01, measured in <c>Tools/Build/thresher_arcade_lab</c> with the shipped
    /// chain solver). In a turn the Thresher's ball rides OUTSIDE the hull's lap: a steady
    /// <see cref="WinchReach"/> outside it with the Winch held, a whole chain outside it with the chain slack. And the
    /// chain cuts whatever it touches that is not its pilot's colour, in Mass Mode too. So a pilot who circles a bale
    /// keeps the ball away from it (0 prisms stolen a bale in the lab, about 20 cut or rammed), and one who flies
    /// through it cuts the loot before the ball arrives. A hoop is loot on the OUTSIDE of a lap: lap inside it with the
    /// Winch held and the ball rides the ring and steals it (about 9 in 10 of a ring in the lab), and the chain behind
    /// it only meets prisms the ball has already turned, which it armours. Work the rings from the inside out: an
    /// outer ring first drags the chain through the inner ones.</para>
    ///
    /// <para>Pure and deterministic: every peer lays the same field. The generator
    /// (<c>Tools/Build/author_haul_assets.py</c>) mirrors the ladder and the counts.</para>
    /// </summary>
    public static class HaulField
    {
        /// <summary>A field prism is a cube of this many units (343 volume).</summary>
        public const float PrismSize = 7f;

        /// <summary>Units between two rings of a hoop, and between two prisms round a ring. Wider than the ball's
        /// reach on a prism (9.2 u), so a ball on one ring never touches the next.</summary>
        public const float RingSpacing = 15f;

        /// <summary>The first ring's radius. A hull laps inside it at <c>InnerRadius - WinchReach</c> (89 u), which the
        /// Thresher holds at cruise with turn to spare (its tightest lap at 125 u/s is 60 u).</summary>
        public const float InnerRadius = 110f;

        /// <summary>How far outside the hull's own lap the ball rides with the Winch held (the chain's rest length,
        /// 22 u, less the lap's curve; 19 to 22 u in the lab at 70 to 125 u/s).</summary>
        public const float WinchReach = 21f;

        /// <summary>Clear water (u) kept between a hoop's hull lap and the nucleus, and between its outer ring and
        /// the membrane.</summary>
        public const float NucleusClearance = 60f, MembraneClearance = 40f;

        /// <summary>One rung of the ladder.</summary>
        public readonly struct Rung
        {
            public readonly int HoopCount;
            public readonly int Rings;
            /// <summary>Where the hoops hang between the nucleus (0) and the membrane (1).</summary>
            public readonly float BandFraction;
            /// <summary>The INNER ring is laid shielded: a steal only sheds a shield, so it takes two laps.</summary>
            public readonly bool Rind;

            public Rung(int hoopCount, int rings, float bandFraction, bool rind)
            {
                HoopCount = hoopCount;
                Rings = rings;
                BandFraction = bandFraction;
                Rind = rind;
            }
        }

        /// <summary>A hoop: its centre (relative to the cell's) and the axle its rings turn round.</summary>
        public readonly struct Hoop
        {
            public readonly Vector3 Centre;
            public readonly Vector3 Axis;

            public Hoop(Vector3 centre, Vector3 axis)
            {
                Centre = centre;
                Axis = axis;
            }
        }

        /// <summary>One prism of the field.</summary>
        public readonly struct Piece
        {
            public readonly Vector3 Position;
            public readonly Quaternion Rotation;
            public readonly int Hoop;
            public readonly int Ring;
            public readonly bool Shielded;

            public Piece(Vector3 position, Quaternion rotation, int hoop, int ring, bool shielded)
            {
                Position = position;
                Rotation = rotation;
                Hoop = hoop;
                Ring = ring;
                Shielded = shielded;
            }
        }

        /// <summary>The ladder: more hoops and farther out each rung, a third ring and the rind from I3.</summary>
        public static Rung ForIntensity(int intensity) => Mathf.Clamp(intensity, 1, 4) switch
        {
            1 => new Rung(8, 2, 0.30f, false),
            2 => new Rung(12, 2, 0.45f, false),
            3 => new Rung(12, 3, 0.45f, true),
            _ => new Rung(16, 3, 0.60f, true),
        };

        public static float RingRadius(int ring) => InnerRadius + Mathf.Max(0, ring) * RingSpacing;

        public static int RingCount(int ring) => Mathf.RoundToInt(2f * Mathf.PI * RingRadius(ring) / RingSpacing);

        public static int HoopPrisms(int rings)
        {
            int n = 0;
            for (int k = 0; k < rings; k++) n += RingCount(k);
            return n;
        }

        public static int TotalPrisms(Rung rung) => rung.HoopCount * HoopPrisms(rung.Rings);

        /// <summary>The radius a hull holds so its winched ball rides ring <paramref name="ring"/>.</summary>
        public static float LapRadius(int ring) => RingRadius(ring) - WinchReach;

        /// <summary>Hoop <paramref name="index"/> of <paramref name="rung"/>: on a golden-angle shell between the
        /// nucleus and the membrane, its axle along the line from the core, so it faces a pilot flying out.</summary>
        public static Hoop HoopAt(Rung rung, int index, float nucleusRadius, float membraneRadius)
        {
            float outerRing = RingRadius(rung.Rings - 1) + PrismSize;
            float inner = nucleusRadius + NucleusClearance;
            float farthest = Mathf.Max(outerRing + 1f, membraneRadius - MembraneClearance);
            float outer = Mathf.Max(inner, Mathf.Sqrt(farthest * farthest - outerRing * outerRing));
            float r = Mathf.Lerp(inner, outer, Mathf.Clamp01(rung.BandFraction));
            Vector3 direction = ChumReef.SpiralDirection(index, rung.HoopCount);
            return new Hoop(direction * r, direction);
        }

        /// <summary>The whole field for <paramref name="intensity"/>, relative to the cell's centre.</summary>
        public static void Lay(int intensity, float nucleusRadius, float membraneRadius, List<Piece> into)
        {
            into.Clear();
            Rung rung = ForIntensity(intensity);
            for (int h = 0; h < rung.HoopCount; h++)
            {
                Hoop hoop = HoopAt(rung, h, nucleusRadius, membraneRadius);
                Vector3 helper = Mathf.Abs(hoop.Axis.y) < 0.9f ? Vector3.up : Vector3.right;
                Vector3 u = Vector3.Cross(hoop.Axis, helper).normalized;
                Vector3 v = Vector3.Cross(hoop.Axis, u);
                for (int ring = 0; ring < rung.Rings; ring++)
                {
                    int n = RingCount(ring);
                    float radius = RingRadius(ring);
                    // Odd rings start half a step round, so the rings' prisms do not line up into spokes.
                    float phase = (ring & 1) * Mathf.PI / n;
                    bool shielded = rung.Rind && ring == 0;
                    for (int i = 0; i < n; i++)
                    {
                        float a = phase + 2f * Mathf.PI * i / n;
                        Vector3 radial = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                        into.Add(new Piece(hoop.Centre + radial * radius, Quaternion.LookRotation(hoop.Axis, radial),
                                           h, ring, shielded));
                    }
                }
            }
        }
    }
}
