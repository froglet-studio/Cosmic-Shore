using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Treeline's field, kept pure so the edit-mode tests and the generator's twin hold it without a scene
    /// (TREELINE.md).
    ///
    /// <para><b>A field is AVENUES.</b> An avenue is two to four straight (or, at I4, gently curved) RAILS of neutral
    /// prisms round an open bore, standing in the shell between the nucleus and the membrane. A rail prism is a FIN:
    /// its inner face stands <see cref="BoreHalfWidth"/> from the bore's centre line (just inside the Boost Ring's own
    /// bore) and it reaches <see cref="FinDepth"/> outward, so a hull flown down the middle touches nothing while its
    /// skimmer reaches every rail: one clean pass steals the whole avenue and pays skim boost for every prism. That
    /// line is the game. The fin's depth is what makes an avenue worth more than the trail a pilot lays getting to
    /// it (TREELINE.md, "The numbers").</para>
    ///
    /// <para>Laid by the mode on every peer from the intensity alone: avenue centres sit on a golden-angle spiral, each
    /// avenue lies in the plane tangent to the cell there, and nothing is drawn from a random stream, so every machine
    /// lays the same prisms. The prisms are <c>Domains.Blue</c> (no team), so a skim STEALS them (the Squirrel's Space
    /// verb) and the volume books credit the thief.</para>
    /// </summary>
    public static class TreelineGrove
    {
        /// <summary>A fin's size across the bore's circumference, in units.</summary>
        public const float FinWidth = 8f;

        /// <summary>A fin's reach outward from the bore, in units.</summary>
        public const float FinDepth = 15f;

        /// <summary>A fin's size along the avenue, in units.</summary>
        public const float FinLength = 6f;

        /// <summary>A rail prism's scale in its own frame: x across, y outward from the bore, z along the avenue
        /// (720 volume).</summary>
        public static Vector3 PrismScale => new Vector3(FinWidth, FinDepth, FinLength);

        /// <summary>Distance between two prism centres along a rail.</summary>
        public const float Pitch = 7f;

        /// <summary>A fin's inner face from the bore's centre line. The Boost Ring's bore is 6
        /// (<c>SquirrelTubeAction.asset</c>: radius 8, prisms of 4), the resting skimmer reaches 7.5, the hull is
        /// about 4 across.</summary>
        public const float BoreHalfWidth = 5.5f;

        /// <summary>A rail prism's centre from the bore's centre line.</summary>
        public const float RailOffset = BoreHalfWidth + 0.5f * FinDepth;

        /// <summary>The avenues keep this far outside the nucleus and inside the membrane.</summary>
        public const float NucleusMargin = 60f;
        public const float MembraneMargin = 140f;

        const float GoldenAngle = 2.39996323f;

        /// <summary>One intensity's field.</summary>
        public readonly struct Rung
        {
            /// <summary>How many avenues stand in the cell.</summary>
            public readonly int Avenues;
            /// <summary>Rails round each bore: 2 (left and right), 3 (a triangle) or 4 (a square).</summary>
            public readonly int Rails;
            /// <summary>An avenue's length along its bore, in units.</summary>
            public readonly float Length;
            /// <summary>The bore's turn radius in units; 0 is a straight avenue.</summary>
            public readonly float ArcRadius;
            /// <summary>Where the avenues stand between the nucleus (0) and the membrane (1).</summary>
            public readonly float Band;
            /// <summary>Of every <see cref="ShieldCycle"/> avenues, this many are shielded (0: none).</summary>
            public readonly int ShieldCount;
            public readonly int ShieldCycle;

            public Rung(int avenues, int rails, float length, float arcRadius, float band, int shieldCount, int shieldCycle)
            {
                Avenues = avenues;
                Rails = rails;
                Length = length;
                ArcRadius = arcRadius;
                Band = band;
                ShieldCount = shieldCount;
                ShieldCycle = shieldCycle;
            }

            /// <summary>Prisms on one rail.</summary>
            public int PrismsPerRail => Mathf.FloorToInt(Length / Pitch) + 1;

            /// <summary>Prisms in the whole field.</summary>
            public int PrismCount => Avenues * Rails * PrismsPerRail;

            /// <summary>Whether avenue <paramref name="avenue"/> is laid shielded.</summary>
            public bool IsShielded(int avenue) => ShieldCycle > 0 && avenue % ShieldCycle < ShieldCount;
        }

        /// <summary>One rail prism.</summary>
        public struct Piece
        {
            public Vector3 Position;
            public Quaternion Rotation;
            public int Avenue;
            public bool Shielded;
        }

        /// <summary>I1 Orchard, I2 Grove, I3 Ironwood, I4 Wildwood (TREELINE.md). The generator mirrors this table.</summary>
        public static Rung ForIntensity(int intensity) => Mathf.Clamp(intensity, 1, 4) switch
        {
            1 => new Rung(8, 2, 252f, 0f, 0.35f, 0, 0),
            2 => new Rung(10, 3, 252f, 0f, 0.45f, 0, 0),
            3 => new Rung(12, 4, 252f, 0f, 0.50f, 1, 4),
            _ => new Rung(14, 4, 252f, 360f, 0.55f, 1, 3),
        };

        /// <summary>The radius the avenue centres stand at.</summary>
        public static float ShellRadius(in Rung rung, float nucleusRadius, float membraneRadius)
        {
            float inner = nucleusRadius + NucleusMargin;
            float outer = Mathf.Max(inner, membraneRadius - MembraneMargin);
            return inner + (outer - inner) * Mathf.Clamp01(rung.Band);
        }

        /// <summary>
        /// The bore of avenue <paramref name="avenue"/> at arc length <paramref name="s"/> from its middle
        /// (-Length/2 to Length/2), relative to the cell's centre, with the frame the rails hang on:
        /// <paramref name="forward"/> along the bore and <paramref name="up"/> away from the cell's centre.
        /// </summary>
        public static Vector3 BorePoint(in Rung rung, int avenue, float s, float nucleusRadius, float membraneRadius,
                                        out Vector3 forward, out Vector3 up)
        {
            // Golden-angle spiral: no two avenue centres close, the same on every peer.
            int n = Mathf.Max(1, rung.Avenues);
            float y = 1f - 2f * (avenue + 0.5f) / n;
            float ring = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y));
            float theta = avenue * GoldenAngle;
            up = new Vector3(ring * Mathf.Cos(theta), y, ring * Mathf.Sin(theta));
            Vector3 centre = up * ShellRadius(rung, nucleusRadius, membraneRadius);

            // The avenue lies in the tangent plane, turned by a second golden step so neighbours do not line up.
            Vector3 a = Vector3.Cross(up, Mathf.Abs(up.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
            Vector3 b = Vector3.Cross(up, a);
            float turn = avenue * GoldenAngle * 1.7f;
            Vector3 along = a * Mathf.Cos(turn) + b * Mathf.Sin(turn);
            Vector3 side = Vector3.Cross(up, along);

            if (rung.ArcRadius <= 0f)
            {
                forward = along;
                return centre + along * s;
            }

            // A circular arc in the tangent plane, bending toward `side`; odd avenues bend the other way.
            float r = rung.ArcRadius;
            float sign = (avenue & 1) == 0 ? 1f : -1f;
            float phi = s / r;
            forward = along * Mathf.Cos(phi) + side * (sign * Mathf.Sin(phi));
            return centre + along * (r * Mathf.Sin(phi)) + side * (sign * r * (1f - Mathf.Cos(phi)));
        }

        /// <summary>Every prism of the rung, avenue by avenue (cleared first). Pure: the same list on every peer.</summary>
        public static void Lay(int intensity, float nucleusRadius, float membraneRadius, List<Piece> into)
        {
            if (into == null) return;
            into.Clear();
            var rung = ForIntensity(intensity);
            int perRail = rung.PrismsPerRail;
            float start = -0.5f * (perRail - 1) * Pitch;

            for (int avenue = 0; avenue < rung.Avenues; avenue++)
            {
                bool shielded = rung.IsShielded(avenue);
                for (int j = 0; j < perRail; j++)
                {
                    Vector3 bore = BorePoint(rung, avenue, start + j * Pitch, nucleusRadius, membraneRadius,
                                             out var forward, out var up);
                    Vector3 side = Vector3.Cross(up, forward);
                    for (int k = 0; k < rung.Rails; k++)
                    {
                        // Two rails stand left and right; three and four are spread evenly round the bore. Each
                        // fin's own up points away from the bore, so its depth reaches outward.
                        float angle = 2f * Mathf.PI * k / rung.Rails;
                        Vector3 outward = side * Mathf.Cos(angle) + up * Mathf.Sin(angle);
                        into.Add(new Piece
                        {
                            Position = bore + outward * RailOffset,
                            Rotation = Quaternion.LookRotation(forward, outward),
                            Avenue = avenue,
                            Shielded = shielded,
                        });
                    }
                }
            }
        }

        /// <summary>
        /// The line an AI flies through avenue <paramref name="avenue"/>: <paramref name="samples"/> points down the
        /// bore with a lead-in of <paramref name="runUp"/> units before the first mouth and the same run-out after the
        /// last, relative to the cell's centre (cleared first).
        /// </summary>
        public static void BoreLine(in Rung rung, int avenue, float nucleusRadius, float membraneRadius, int samples,
                                    float runUp, List<Vector3> into)
        {
            if (into == null) return;
            into.Clear();
            samples = Mathf.Max(2, samples);
            float half = 0.5f * rung.Length;

            Vector3 first = BorePoint(rung, avenue, -half, nucleusRadius, membraneRadius, out var firstForward, out _);
            into.Add(first - firstForward * runUp);
            for (int i = 0; i < samples; i++)
            {
                float s = Mathf.Lerp(-half, half, i / (float)(samples - 1));
                into.Add(BorePoint(rung, avenue, s, nucleusRadius, membraneRadius, out _, out _));
            }
            Vector3 last = BorePoint(rung, avenue, half, nucleusRadius, membraneRadius, out var lastForward, out _);
            into.Add(last + lastForward * runUp);
        }
    }
}
