using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The shapes of Skim Race's set pieces (SKIMRACE.md §5d): what each one is built of. Where they stand and what
    /// they keep clear of is <see cref="SkimRaceSetPieces"/>' other file. Every shape lays its prisms apart from each
    /// other (beams end short of their neighbours, spikes start outside the core they share), in the piece's main
    /// colour with the accent on its crown, tips, fins and leaves.
    /// </summary>
    public static partial class SkimRaceSetPieces
    {
        const float GoldenAngle = 2.39996323f;
        const float Tau = Mathf.PI * 2f;

        /// <summary>A sculpture's whole reach: nothing of it stands farther than <see cref="Radius"/> from <see cref="Centre"/>.</summary>
        readonly struct Ball
        {
            public readonly Vector3 Centre;
            public readonly float Radius;

            public Ball(Vector3 centre, float radius)
            {
                Centre = centre;
                Radius = radius;
            }
        }

        // ── On the track ─────────────────────────────────────────────────

        /// <summary>Lay one track shape over <paramref name="slot"/>. Returns how far (u) it reaches from the
        /// ribbon's centre line.</summary>
        static float LayTrackShape(Course course, in Rung rung, in Slot slot, int shape, int seed, int k, Builder build)
        {
            switch (shape)
            {
                case Arch: return LayArch(course, rung, slot, seed, k, build);
                case Canopy: return LayCanopy(course, rung, slot, seed, k, build);
                case RibTunnel: return LayRibTunnel(course, rung, slot, seed, k, build);
                case Vine: return LayVine(course, rung, slot, seed, k, build);
                case Fence: return LayFence(course, rung, slot, seed, k, build);
                case Jaws: return LayJaws(course, rung, slot, seed, k, build);
                default: return LaySlalom(course, rung, slot, seed, k, build);
            }
        }

        /// <summary>A ring of beams round the ribbon to fly through, with a crown of three spikes.</summary>
        static float LayArch(Course course, in Rung rung, in Slot slot, int seed, int k, Builder build)
        {
            int i = course.Wrap(slot.First + slot.Count / 2);
            Vector3 centre = course.P[i], up = course.Up[i], side = course.Side[i], along = course.T[i];
            float radius = rung.ArchRadius * (0.92f + 0.16f * H(seed, 30, k, 0));
            float thick = 2.5f + radius * 0.05f;
            build.Lane = radius - thick;
            int beams = Mathf.Max(7, Mathf.RoundToInt(Tau * radius / (0.45f * radius + 8f)));
            float chord = 2f * radius * Mathf.Sin(Mathf.PI / beams);
            float crown = H(seed, 30, k, 1) < 0.5f ? 0f : Mathf.PI;
            for (int b = 0; b < beams; b++)
            {
                float a = crown + (b + 0.5f) * Tau / beams;
                Vector3 radial = up * Mathf.Cos(a) + side * Mathf.Sin(a);
                Vector3 tangent = side * Mathf.Cos(a) - up * Mathf.Sin(a);
                build.Add(centre + radial * radius, tangent, radial, new Vector3(thick, thick * 0.7f, chord * 0.9f));
            }
            float longest = radius * 0.45f;
            for (int s = -1; s <= 1; s++)
            {
                float a = crown + s * 0.42f;
                Vector3 radial = up * Mathf.Cos(a) + side * Mathf.Sin(a);
                float length = s == 0 ? longest : longest * 0.62f;
                build.Add(centre + radial * (radius + thick * 0.35f + 1.2f + 0.5f * length), radial, along,
                          new Vector3(thick * 0.7f, thick * 0.7f, length), accent: true);
            }
            return radius + thick + longest + 2f;
        }

        /// <summary>A roof of slats over one face of the ribbon, with eaves down each side and a ridge along the
        /// top: a second surface to skim, close enough to skim with the plate. Which face it hangs over is the rung's
        /// question (<see cref="RoofFace"/>), and its live slats are the pay.</summary>
        static float LayCanopy(Course course, in Rung rung, in Slot slot, int seed, int k, Builder build)
        {
            float height = rung.CanopyHeight;
            build.Lane = height - 3.5f;
            float ring = course.NextRingFace(slot.First + slot.Count, rung.Intensity);
            bool away = rung.Roof == RoofFace.AwayFromNextRing;
            float face = rung.Roof == RoofFace.Drawn ? (H(seed, 31, k, 0) < 0.5f ? 1f : -1f) : away ? -ring : ring;
            int blocks = Mathf.Min(rung.CanopyBlocks, slot.Count - (away ? CrossBlocks : 2));
            // Away from the ring's face the roof stands early in its slot: what is left is the room to change face.
            int first = away ? slot.First : slot.First + (slot.Count - blocks) / 2;
            LayRoof(course, rung, first, blocks, face, 0, build);
            if (rung.Roof == RoofFace.Both) LayRoof(course, rung, first, blocks, -face, 2, build);
            return Mathf.Sqrt(12.5f * 12.5f + height * height) + 3f;
        }

        /// <summary>One roof over one face; <paramref name="shift"/> moves its live slats along, so two roofs take turns.</summary>
        static void LayRoof(Course course, in Rung rung, int first, int blocks, float face, int shift, Builder build)
        {
            float height = rung.CanopyHeight;
            Vector3 roofBefore = Vector3.zero;
            for (int j = 0; j < blocks; j++)
            {
                int i = course.Wrap(first + j);
                Vector3 up = course.Up[i] * face, side = course.Side[i], along = course.T[i];
                Vector3 roof = course.P[i] + up * height;
                build.Add(roof, along, up, new Vector3(12f, 1.2f, 3.6f), accent: j % 4 == 3,
                          kind: Live(j + shift, rung.LiveSlatEvery));
                if (j % 2 == 0)
                    for (int s = -1; s <= 1; s += 2)
                    {
                        Vector3 down = (side * (s * 0.8f) - up * 0.6f).normalized;
                        build.Add(roof + side * (s * 6.3f) - up * 0.3f + down * 3.5f, down, along,
                                  new Vector3(1.6f, 1.6f, 7f), accent: true);
                    }
                if (j > 0)
                {
                    Vector3 a = roofBefore + up * 1.9f, b = roof + up * 1.9f;
                    build.Add(0.5f * (a + b), b - a, up, new Vector3(1.4f, 1.4f, (b - a).magnitude * 0.8f), accent: true);
                }
                roofBefore = roof;
            }
        }

        /// <summary>The ribs, spine and skull of a great creature the ribbon runs through, narrowing to its tail.
        /// The ribs are open on the side away from the spine.</summary>
        static float LayRibTunnel(Course course, in Rung rung, in Slot slot, int seed, int k, Builder build)
        {
            float top = H(seed, 32, k, 0) < 0.5f ? 1f : -1f;
            build.Lane = rung.RibTail - 3f;
            int blocks = Mathf.Min(14, slot.Count - 2);
            int first = slot.First + (slot.Count - blocks) / 2;
            int ribs = Mathf.Max(2, (blocks - 2) / 2);
            const float HalfArc = 130f * Mathf.Deg2Rad;

            // The skull: a whole ring and two horns.
            {
                int i = course.Wrap(first);
                Vector3 up = course.Up[i] * top, side = course.Side[i];
                float radius = rung.RibHead * 1.12f, thick = 2.6f + radius * 0.05f;
                const int Beams = 8;
                float chord = 2f * radius * Mathf.Sin(Mathf.PI / Beams);
                for (int b = 0; b < Beams; b++)
                {
                    float a = (b + 0.5f) * Tau / Beams;
                    Vector3 radial = up * Mathf.Cos(a) + side * Mathf.Sin(a);
                    Vector3 tangent = side * Mathf.Cos(a) - up * Mathf.Sin(a);
                    build.Add(course.P[i] + radial * radius, tangent, radial, new Vector3(thick, thick * 0.7f, chord * 0.9f));
                }
                float horn = rung.RibHead * 0.5f;
                for (int s = -1; s <= 1; s += 2)
                {
                    float a = s * 0.62f;
                    Vector3 radial = up * Mathf.Cos(a) + side * Mathf.Sin(a);
                    Vector3 sweep = (radial + course.T[i] * 0.45f).normalized;
                    build.Add(course.P[i] + radial * (radius + thick * 0.35f + 1.2f) + sweep * (0.5f * horn), sweep, course.T[i],
                              new Vector3(thick * 0.75f, thick * 0.75f, horn), accent: true);
                }
            }

            Vector3 spineBefore = Vector3.zero;
            float thickBefore = 0f;
            for (int r = 0; r < ribs; r++)
            {
                int i = course.Wrap(first + 2 + r * 2);
                Vector3 up = course.Up[i] * top, side = course.Side[i];
                float radius = Mathf.Lerp(rung.RibHead, rung.RibTail, ribs > 1 ? r / (float)(ribs - 1) : 0f);
                float thick = 2.2f + radius * 0.04f;
                int beams = radius >= 40f ? 9 : 7;
                float step = 2f * HalfArc / beams;
                float chord = 2f * radius * Mathf.Sin(0.5f * step);
                for (int b = 0; b < beams; b++)
                {
                    float a = -HalfArc + (b + 0.5f) * step;
                    Vector3 radial = up * Mathf.Cos(a) + side * Mathf.Sin(a);
                    Vector3 tangent = side * Mathf.Cos(a) - up * Mathf.Sin(a);
                    build.Add(course.P[i] + radial * radius, tangent, radial, new Vector3(thick, thick * 0.7f, chord * 0.88f),
                              accent: b == 0 || b == beams - 1);
                }
                Vector3 spine = course.P[i] + up * (radius + thick * 0.35f + 0.65f * thick + 1f);
                if (r > 0)
                    build.Add(0.5f * (spineBefore + spine), spine - spineBefore, up,
                              new Vector3(thickBefore * 1.3f, thickBefore * 1.3f, (spine - spineBefore).magnitude * 0.8f));
                spineBefore = spine;
                thickBefore = thick;
            }

            // The tail: two more spine bones, each smaller.
            for (int t = 1; t <= 2; t++)
            {
                int i = course.Wrap(first + 2 + (ribs - 1) * 2 + t * 2);
                if (first + 2 + (ribs - 1) * 2 + t * 2 >= slot.First + slot.Count) break;
                Vector3 up = course.Up[i] * top;
                float thick = thickBefore * (1f - 0.25f * t);
                Vector3 spine = course.P[i] + up * (rung.RibTail + thickBefore + 1f);
                build.Add(0.5f * (spineBefore + spine), spine - spineBefore, up,
                          new Vector3(thick * 1.3f, thick * 1.3f, (spine - spineBefore).magnitude * 0.8f), accent: t == 2);
                spineBefore = spine;
            }
            return rung.RibHead * 1.12f + rung.RibHead * 0.5f + 8f;
        }

        /// <summary>Three strands wound round the ribbon, with leaves standing off them.</summary>
        static float LayVine(Course course, in Rung rung, in Slot slot, int seed, int k, Builder build)
        {
            const int Strands = 3;
            float radius = rung.VineRadius;
            build.Lane = radius - 5f;
            int blocks = Mathf.Min(12, slot.Count - 2);
            int first = slot.First + (slot.Count - blocks) / 2;
            float turns = (1.1f + 0.5f * H(seed, 33, k, 0)) * (H(seed, 33, k, 1) < 0.5f ? 1f : -1f);
            float phase = H(seed, 33, k, 2) * Tau;
            for (int s = 0; s < Strands; s++)
            {
                Vector3 before = Vector3.zero, axisBefore = Vector3.zero;
                for (int j = 0; j < blocks; j++)
                {
                    int i = course.Wrap(first + j);
                    float a = phase + s * Tau / Strands + turns * Tau * j / (blocks - 1);
                    Vector3 point = course.P[i] + (course.Up[i] * Mathf.Cos(a) + course.Side[i] * Mathf.Sin(a)) * radius;
                    if (j > 0)
                    {
                        Vector3 mid = 0.5f * (before + point);
                        Vector3 radial = mid - 0.5f * (axisBefore + course.P[i]);
                        build.Add(mid, point - before, radial, new Vector3(2.4f, 2.4f, (point - before).magnitude * 0.86f));
                        if (j % 2 == 0 && radial.sqrMagnitude > 1e-4f)
                        {
                            radial.Normalize();
                            build.Add(mid + radial * 5.2f, radial, course.T[i], new Vector3(3.5f, 0.8f, 6.5f), accent: true);
                        }
                    }
                    before = point;
                    axisBefore = course.P[i];
                }
            }
            return radius + 10f;
        }

        /// <summary>Spires standing through the ribbon's plane close beside the plate, on one side then the other:
        /// a pilot who holds the plate's edge skims them, and one who drifts strikes them.</summary>
        static float LaySlalom(Course course, in Rung rung, in Slot slot, int seed, int k, Builder build)
        {
            const float Height = 40f, Gem = 3.4f;
            build.Lane = rung.SlalomSide - 2.5f;
            int blocks = Mathf.Min(12, slot.Count - 2);
            int first = slot.First + (slot.Count - blocks) / 2;
            float lead = H(seed, 34, k, 0) < 0.5f ? 1f : -1f;
            int spire = 0;
            for (int j = 0; j < blocks; j += 2, spire++)
            {
                int i = course.Wrap(first + j);
                Vector3 up = course.Up[i], along = course.T[i];
                Vector3 foot = course.P[i] + course.Side[i] * (rung.SlalomSide * ((spire & 1) == 0 ? lead : -lead));
                build.Add(foot, up, along, new Vector3(3f, 3f, Height), kind: Live(spire, rung.LiveSpireEvery));
                for (int s = -1; s <= 1; s += 2)
                    build.Add(foot + up * (s * (0.5f * Height + 0.5f * Gem + 0.9f)), along, up, new Vector3(Gem, Gem, Gem), accent: true);
            }
            return Mathf.Sqrt(rung.SlalomSide * rung.SlalomSide + 25f * 25f) + 3f;
        }

        // ── Beside the track ─────────────────────────────────────────────

        /// <summary>Lay one sculpture off ribbon block <paramref name="block"/>: <paramref name="around"/> is the angle
        /// round the ribbon it stands at, <paramref name="near"/> how far (u) its near edge is from the centre line.
        /// Returns its whole reach.</summary>
        static Ball LaySculpture(Course course, in Rung rung, int block, float around, float size, float near, int shape,
                                 int seed, int key, Builder build)
        {
            int i = block;
            Vector3 along = course.T[i];
            Vector3 away = course.Up[i] * Mathf.Cos(around) + course.Side[i] * Mathf.Sin(around);
            Vector3 across = Vector3.Cross(away, along).normalized;
            near = Mathf.Max(near, course.ClaimedNear(i, 6) + BesideGap + 2f);
            Vector3 foot = course.P[i] + away * near;
            build.Lane = rung.Lane;
            switch (shape)
            {
                case Jellyfish: return LayJellyfish(foot, away, along, across, size, rung, seed, key, build);
                case FishSchool: return LayFishSchool(foot, away, along, across, size, seed, key, build);
                case CoralFan: return LayCoralFan(foot, away, along, across, size, seed, key, build);
                case Shell: return LayShell(foot, away, along, across, size, build);
                default: return LayCluster(foot, away, along, across, size, rung, seed, key, build);
            }
        }

        /// <summary>A burst of crystal spikes from a core gem, some carrying a gem on the tip.</summary>
        static Ball LayCluster(Vector3 foot, Vector3 away, Vector3 along, Vector3 across, float size, in Rung rung,
                               int seed, int key, Builder build)
        {
            float span = 24f * size, core = 0.34f * span;
            Vector3 centre = foot + away * (0.45f * span + 3f);
            int spikes = 10 + (int)(H(seed, 50, key, 0) * 4f);
            float lowest = Mathf.Cos(105f * Mathf.Deg2Rad);
            build.Add(centre, away, Turn(along, away, 0.6f), Vector3.one * (core * 0.9f), accent: true);
            for (int s = 0; s < spikes; s++)
            {
                float z = 1f - (s + 0.5f) / spikes * (1f - lowest);
                float ring = Mathf.Sqrt(Mathf.Max(0f, 1f - z * z)), a = s * GoldenAngle;
                Vector3 dir = away * z + (along * Mathf.Cos(a) + across * Mathf.Sin(a)) * ring;
                float length = span * (0.6f + 0.8f * H(seed, 51, key, s)) * (0.7f + 0.3f * z);
                float thick = 2.4f + 0.11f * length;
                Vector3 roll = Turn(Square(dir), dir, H(seed, 52, key, s) * Mathf.PI);
                build.Add(centre + dir * (core + 0.5f * length), dir, roll, new Vector3(thick, thick, length));
                if (H(seed, 53, key, s) >= 0.4f) continue;
                float gem = thick * 0.75f;
                bool live = H(seed, 54, key, s) < rung.LiveTips;
                build.Add(centre + dir * (core + length + 0.5f * gem + 0.9f), dir, roll, Vector3.one * gem, accent: true,
                          kind: live ? PrismKind.Danger : PrismKind.Plain);
            }
            return new Ball(centre, core + 1.4f * span + 5f);
        }

        /// <summary>A bell of plates with a rim, and tentacles of linked prisms trailing toward the track.</summary>
        static Ball LayJellyfish(Vector3 foot, Vector3 away, Vector3 along, Vector3 across, float size, in Rung rung,
                                 int seed, int key, Builder build)
        {
            const int Plates = 30, RimBeams = 10, Tentacles = 5, Links = 7;
            float bell = 20f * size, trail = 60f * size;
            Vector3 centre = foot + away * (trail * 0.85f);
            float capDepth = 1f - Mathf.Cos(78f * Mathf.Deg2Rad);
            float plate = 0.78f * bell * Mathf.Sqrt(Tau * capDepth / Plates);
            for (int p = 0; p < Plates; p++)
            {
                float z = 1f - (p + 0.5f) / Plates * capDepth;
                float ring = Mathf.Sqrt(Mathf.Max(0f, 1f - z * z)), a = p * GoldenAngle;
                Vector3 dir = away * z + (along * Mathf.Cos(a) + across * Mathf.Sin(a)) * ring;
                Vector3 flat = Vector3.Cross(dir, away);
                if (flat.sqrMagnitude < 1e-4f) flat = along;
                build.Add(centre + dir * bell, flat, dir, new Vector3(plate, 1.2f, plate));
            }
            float rimAngle = 86f * Mathf.Deg2Rad, rimRadius = bell * Mathf.Sin(rimAngle);
            float rimChord = 2f * rimRadius * Mathf.Sin(Mathf.PI / RimBeams);
            for (int b = 0; b < RimBeams; b++)
            {
                float a = (b + 0.5f) * Tau / RimBeams;
                Vector3 radial = along * Mathf.Cos(a) + across * Mathf.Sin(a);
                Vector3 tangent = across * Mathf.Cos(a) - along * Mathf.Sin(a);
                build.Add(centre + away * (bell * Mathf.Cos(rimAngle) - 1.5f) + radial * rimRadius, tangent, radial,
                          new Vector3(2f, 2f, rimChord * 0.85f), accent: true);
            }
            float phase = H(seed, 60, key, 0) * Tau;
            for (int t = 0; t < Tentacles; t++)
            {
                float around = phase + t * Tau / Tentacles;
                Vector3 radial = along * Mathf.Cos(around) + across * Mathf.Sin(around);
                Vector3 before = centre - away * 3f + radial * (0.6f * bell);
                Vector3 last = -away;
                for (int l = 1; l <= Links; l++)
                {
                    float sway = around + l * 0.6f + H(seed, 61, key, t) * 2f;
                    Vector3 point = centre - away * (3f + l * trail / Links) + radial * (0.6f * bell)
                                    + (along * Mathf.Cos(sway) + across * Mathf.Sin(sway)) * (l * 0.035f * trail);
                    last = point - before;
                    build.Add(0.5f * (before + point), last, radial, new Vector3(1.7f, 1.7f, last.magnitude * 0.84f));
                    before = point;
                }
                bool live = H(seed, 62, key, t) < rung.LiveTips;
                build.Add(before + last.normalized * 2.4f, last, radial, Vector3.one * 2.6f, accent: true,
                          kind: live ? PrismKind.Danger : PrismKind.Plain);
            }
            return new Ball(centre - away * (0.5f * (trail - bell)), 0.5f * (trail + bell) + 0.15f * trail + 6f);
        }

        /// <summary>A school of small fish, each a body and two tail fins, swimming along the track.</summary>
        static Ball LayFishSchool(Vector3 foot, Vector3 away, Vector3 along, Vector3 across, float size, int seed,
                                  int key, Builder build)
        {
            int fish = 8 + (int)(H(seed, 70, key, 0) * 5f);
            int rows = (fish + 2) / 3;
            Vector3 centre = foot + away * (12f * size + 4f);
            Vector3 heading = H(seed, 70, key, 1) < 0.5f ? along : -along;
            for (int f = 0; f < fish; f++)
            {
                int row = f / 3, col = f % 3;
                float a = col * (Tau / 3f) + row * 0.9f;
                Vector3 at = centre + heading * ((row - 0.5f * (rows - 1)) * 13f * size + col * 4f * size)
                                    + (away * Mathf.Cos(a) + across * Mathf.Sin(a)) * (7f * size);
                Vector3 back = Turn(across, heading, (H(seed, 71, key, f) - 0.5f) * 0.6f);
                build.Add(at, heading, back, new Vector3(2.2f, 4.4f, 8.5f) * size);
                for (int s = -1; s <= 1; s += 2)
                {
                    Vector3 fin = (-heading + back * (s * 0.75f)).normalized;
                    build.Add(at - heading * (4.25f * size + 0.6f) + fin * (2.3f * size + 0.4f), fin, Vector3.Cross(heading, back),
                              new Vector3(1.1f, 2.4f, 4.6f) * size, accent: true);
                }
            }
            return new Ball(centre, 0.5f * rows * 13f * size + 16f * size + 6f);
        }

        /// <summary>A coral fan: a trunk that forks three times in one plane, with a leaf on every last twig.</summary>
        static Ball LayCoralFan(Vector3 foot, Vector3 away, Vector3 along, Vector3 across, float size, int seed, int key,
                                Builder build)
        {
            float trunk = 22f * size;
            float lean = H(seed, 80, key, 0) < 0.5f ? 1f : -1f;
            Vector3 grow = (away * 0.55f + across * (0.83f * lean)).normalized;
            Vector3 face = Vector3.Cross(grow, along).normalized;
            Vector3 root = foot + away * 3f;
            int twig = 0;
            Fork(root, grow, face, trunk, 3.4f * size, 0, seed, key, ref twig, build);
            return new Ball(root + grow * (1.3f * trunk), 1.5f * trunk + 6f);
        }

        static void Fork(Vector3 from, Vector3 dir, Vector3 face, float length, float thick, int depth, int seed, int key,
                         ref int twig, Builder build)
        {
            build.Add(from + dir * (0.5f * length), dir, face, new Vector3(thick, thick * 0.6f, length * 0.92f));
            Vector3 tip = from + dir * length;
            if (depth == 3)
            {
                build.Add(tip + dir * 2.6f, dir, face, new Vector3(thick * 1.8f, 0.8f, 4f), accent: true);
                return;
            }
            int forks = depth == 0 ? 3 : 2;
            for (int f = 0; f < forks; f++)
            {
                int id = twig++;
                float bend = (f - 0.5f * (forks - 1)) * (0.55f + 0.2f * H(seed, 81, key, id))
                             + (H(seed, 82, key, id) - 0.5f) * 0.2f;
                Vector3 next = Turn(dir, face, bend);
                next = Turn(next, Vector3.Cross(next, face).normalized, (H(seed, 83, key, id) - 0.5f) * 0.3f);
                Fork(tip + next * (thick * 0.7f), next, face, length * 0.72f, thick * 0.76f, depth + 1, seed, key, ref twig, build);
            }
        }

        /// <summary>A spiral shell: plates along a spiral that widens as it opens.</summary>
        static Ball LayShell(Vector3 foot, Vector3 away, Vector3 along, Vector3 across, float size, Builder build)
        {
            const float Growth = 0.211f, Step = 0.38f, End = 3.2f * Mathf.PI;
            float span = 20f * size;
            Vector3 centre = foot + away * (span + 2f);
            int plate = 0;
            for (float t = 0f; t < End; t += Step, plate++)
            {
                float radius = 0.12f * span * Mathf.Exp(Growth * t);
                float c = Mathf.Cos(t), s = Mathf.Sin(t);
                Vector3 radial = along * c + away * s;
                Vector3 tangent = along * (Growth * c - s) + away * (Growth * s + c);
                build.Add(centre + radial * radius, tangent, radial,
                          new Vector3(0.5f + 0.8f * radius, 1f + 0.04f * radius, Mathf.Max(1f, radius * Step * 0.86f)),
                          accent: plate % 5 == 4);
            }
            return new Ball(centre, 1.45f * span + 4f);
        }
    }
}
