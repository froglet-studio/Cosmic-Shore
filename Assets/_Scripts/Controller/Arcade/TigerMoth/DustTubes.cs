using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>What a field of dust tubes is made of on one rung. Every length is in world units.</summary>
    public struct DustTubeSpec
    {
        public int Tubes;            // tubes in the stack; 0 lays nothing
        public float Length;         // a tube's length along its axis
        public float RingSpacing;    // distance between two rings along the axis
        public int Shells;           // concentric shells of slabs round the bore
        public float InnerRadius;    // the bore: the innermost shell's inner face
        public float ShellStep;      // distance between two shells' inner faces
        public int Columns;          // slabs in an innermost ring; shell k has Columns * (k + 1)
        public float SlabRadial;     // a slab's thickness along the radius
        public float SlabAxial;      // a slab's length along the axis
        public int ShieldEvery;      // every Nth ring is shielded; 0 = none, 1 = every ring
        public bool DangerMouths;    // the innermost shell's first and last ring are danger
        public float StackGap;       // distance between two neighbouring tubes' axes, along the stack
        public float TwistDegrees;   // the turn between two neighbouring tubes' axes
    }

    /// <summary>One slab of a tube, relative to the arena's centre.</summary>
    public readonly struct DustTubePart
    {
        public readonly Vector3 Position, Forward, Up, Scale;
        public readonly PrismKind Kind;
        public readonly int Tube, Shell, Ring;

        public DustTubePart(Vector3 position, Vector3 forward, Vector3 up, Vector3 scale, PrismKind kind,
            int tube, int shell, int ring)
        {
            Position = position;
            Forward = forward;
            Up = up;
            Scale = scale;
            Kind = kind;
            Tube = tube;
            Shell = shell;
            Ring = ring;
        }
    }

    /// <summary>A tube's flight line, relative to the arena's centre: its two mouths, and the point outside each
    /// where an AI lines up for a run, <see cref="DustTubes.StageOut"/> from the mouth on the axis.</summary>
    public readonly struct DustTubeRun
    {
        public readonly Vector3 Centre, Axis;
        public readonly float Length;

        public DustTubeRun(Vector3 centre, Vector3 axis, float length)
        {
            Centre = centre;
            Axis = axis;
            Length = length;
        }

        public Vector3 MouthA => Centre - Axis * (Length * 0.5f);
        public Vector3 MouthB => Centre + Axis * (Length * 0.5f);
        public Vector3 StageA => MouthA - Axis * DustTubes.StageOut;
        public Vector3 StageB => MouthB + Axis * DustTubes.StageOut;
    }

    /// <summary>
    /// Dust tubes: the Tiger Moth's own piece of arena (TAPESTRY.md "The Loom", SIROCCO.md "The flues"). A tube is
    /// rings of slabs round an open bore the hull flies down. The Scale Dust is one capsule hanging along the hull's
    /// own down, so in open space it touches mass only when the belly faces it. Inside a tube the wall is below the
    /// hull whichever way it is rolled, so every metre of a run is in the dust. Extra shells stand behind the first:
    /// the dust reaches the first at rest (60 u), the second from Space 3 (87 u) and the third from Space 6 (114 u), so
    /// Space is how deep a run bites.
    ///
    /// <para>Pure: a layout is a function of its spec alone, with no random draw, so every peer lays the same tubes
    /// and nothing is sent. Nothing here reads or writes a vessel.</para>
    /// </summary>
    public static class DustTubes
    {
        /// <summary>How far outside a mouth, on the tube's axis, an AI lines up. Long on purpose: the Tiger Moth turns
        /// at 45 degrees a second (a circle of about 85 u at full speed), and the bore is 36 u.</summary>
        public const float StageOut = 300f;

        /// <summary>On a run an AI steers at the point this far ahead of it on the axis, so it closes onto the axis
        /// before the mouth instead of cutting across it.</summary>
        public const float Lookahead = 90f;

        /// <summary>A hull already inside this cone before a mouth (half-width = distance to the mouth times the
        /// slope, never under the minimum) and heading down the axis skips the line-up.</summary>
        public const float ConeSlope = 0.35f, ConeMin = 14f, ConeHeading = 0.8f;

        /// <summary>The share of a ring's arc its slabs fill; the rest is the gap between two slabs.</summary>
        public const float ArcFill = 0.9f;

        /// <summary>No slab is thinner than this on any axis (the environment prism's lit look needs it).</summary>
        public const float MinThickness = 8f;

        /// <summary>The Scale Dust's length at rest, and what one Space level adds (60 u to 150 u at Space 10).</summary>
        public const float DustReachAtRest = 60f, DustReachPerSpaceLevel = 9f;

        public static int RingsOf(in DustTubeSpec s) =>
            s.RingSpacing > 0f && s.Length > 0f ? Mathf.FloorToInt(s.Length / s.RingSpacing) + 1 : 0;

        public static int SlabsInRing(in DustTubeSpec s, int shell) => Mathf.Max(3, s.Columns) * (shell + 1);

        /// <summary>The inner face of <paramref name="shell"/>: how long the dust must be to touch it from the axis.</summary>
        public static float InnerFace(in DustTubeSpec s, int shell) => s.InnerRadius + shell * s.ShellStep;

        /// <summary>The outer face of the outermost shell: the tube's radius as an obstacle.</summary>
        public static float OuterRadius(in DustTubeSpec s) =>
            InnerFace(s, Mathf.Max(0, s.Shells - 1)) + s.SlabRadial;

        /// <summary>How many shells a dust of <paramref name="spaceLevel"/> reaches from the axis.</summary>
        public static int ShellsReached(in DustTubeSpec s, int spaceLevel)
        {
            float reach = DustReachAtRest + DustReachPerSpaceLevel * Mathf.Clamp(spaceLevel, 0, 10);
            int n = 0;
            for (int k = 0; k < s.Shells; k++) if (InnerFace(s, k) < reach) n++;
            return n;
        }

        /// <summary>The farthest any slab stands from the arena's centre.</summary>
        public static float Extent(in DustTubeSpec s)
        {
            if (s.Tubes <= 0) return 0f;
            float top = (s.Tubes - 1) * 0.5f * s.StackGap;
            float half = s.Length * 0.5f + s.SlabAxial * 0.5f;
            float r = OuterRadius(s);
            // The farthest corner of the top tube: out along its axis, out along the radius away from the centre.
            return Mathf.Sqrt(half * half + (top + r) * (top + r));
        }

        /// <summary>Tube <paramref name="k"/>'s flight line. The tubes are stacked along Y, each turned
        /// <see cref="DustTubeSpec.TwistDegrees"/> from the one below, every axis level and through the Y axis.</summary>
        public static DustTubeRun RunOf(in DustTubeSpec s, int k)
        {
            float y = (k - (s.Tubes - 1) * 0.5f) * s.StackGap;
            float angle = k * s.TwistDegrees * Mathf.Deg2Rad;
            var axis = new Vector3(Mathf.Cos(angle), 0f, Mathf.Sin(angle));
            return new DustTubeRun(new Vector3(0f, y, 0f), axis, s.Length);
        }

        /// <summary>Every slab of the field into <paramref name="parts"/> and every tube's flight line into
        /// <paramref name="runs"/> (both cleared first).</summary>
        public static void Lay(in DustTubeSpec s, List<DustTubePart> parts, List<DustTubeRun> runs)
        {
            parts.Clear();
            runs.Clear();
            int rings = RingsOf(s);
            if (s.Tubes <= 0 || s.Shells <= 0 || rings <= 0) return;

            float radial = Mathf.Max(MinThickness, s.SlabRadial);
            float axial = Mathf.Max(MinThickness, s.SlabAxial);
            for (int k = 0; k < s.Tubes; k++)
            {
                var run = RunOf(s, k);
                runs.Add(run);
                var u = Vector3.up;
                var v = Vector3.Cross(run.Axis, u).normalized;

                for (int i = 0; i < rings; i++)
                {
                    float along = (i - (rings - 1) * 0.5f) * s.RingSpacing;
                    bool shielded = s.ShieldEvery > 0 && i % s.ShieldEvery == s.ShieldEvery - 1;
                    bool mouth = i == 0 || i == rings - 1;

                    for (int shell = 0; shell < s.Shells; shell++)
                    {
                        int slabs = SlabsInRing(s, shell);
                        float mid = InnerFace(s, shell) + radial * 0.5f;
                        float width = Mathf.Max(MinThickness, 2f * Mathf.PI * mid / slabs * ArcFill);
                        var kind = s.DangerMouths && mouth && shell == 0 ? PrismKind.Danger
                            : shielded ? PrismKind.Shielded
                            : PrismKind.Plain;

                        for (int q = 0; q < slabs; q++)
                        {
                            // Alternate rings are turned half a slab, so no seam runs the length of the tube.
                            float a = 2f * Mathf.PI * (q + (i % 2) * 0.5f) / slabs;
                            var outward = Mathf.Cos(a) * u + Mathf.Sin(a) * v;
                            parts.Add(new DustTubePart(
                                run.Centre + run.Axis * along + outward * mid,
                                run.Axis, outward, new Vector3(width, radial, axial), kind, k, shell, i));
                        }
                    }
                }
            }
        }

        /// <summary>The distance from <paramref name="point"/> to tube <paramref name="run"/>'s axis segment.</summary>
        public static float DistanceToAxis(Vector3 point, in DustTubeRun run)
        {
            float t = Mathf.Clamp(Vector3.Dot(point - run.Centre, run.Axis), -run.Length * 0.5f, run.Length * 0.5f);
            return Vector3.Distance(point, run.Centre + run.Axis * t);
        }
    }
}
