using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>One prism of a Skim Race set piece: where it stands, how it is turned (forward and up, as
    /// <c>Quaternion.LookRotation</c> takes them), its size, colour and kind.</summary>
    public readonly struct SkimRaceSetPiecePart
    {
        public readonly Vector3 Position, Forward, Up, Scale;
        public readonly Domains Domain;
        public readonly PrismKind Kind;

        /// <summary>Which set piece this prism belongs to (every prism of one piece shares it), and its shape
        /// (<see cref="SkimRaceSetPieces.Arch"/> and the rest).</summary>
        public readonly int Piece, Shape;

        /// <summary>The nearest this prism's surface may come to the ribbon's centre line (u).</summary>
        public readonly float Lane;

        public SkimRaceSetPiecePart(Vector3 position, Vector3 forward, Vector3 up, Vector3 scale, Domains domain,
                                    PrismKind kind, int piece, int shape, float lane)
        {
            Position = position;
            Forward = forward;
            Up = up;
            Scale = scale;
            Domain = domain;
            Kind = kind;
            Piece = piece;
            Shape = shape;
            Lane = lane;
        }
    }

    /// <summary>
    /// Skim Race's set pieces (SKIMRACE.md §5d): shapes built of prisms round the ribbon of each intensity, so the
    /// race is flown THROUGH something and a pilot can skim the shapes as well as the track (Yash, 2026-12-27: "more
    /// objects made out of prisms, whether it be fauna, flora or random object shapes ... that should cover up the
    /// track so we can use either the track or the objects to skim faster", "in intensity 2, 3, 4 things need to be
    /// more closer to the track", "beautiful colors using our jade, gold and ruby").
    ///
    /// <para><b>Three families.</b> Pieces ON the track stand round a stretch of the ribbon between two crystal
    /// markers: an <b>arch</b> (a ring to fly through), a <b>canopy</b> (a roof of slats over one face, low enough that
    /// a hull between plate and roof skims both), a <b>rib tunnel</b> (the ribs and spine of a great creature,
    /// narrowing to its tail), a <b>vine</b> (strands wound round the ribbon), a <b>slalom</b> (spires through the
    /// ribbon's plane, close beside the plate), a <b>fence</b> (posts along one edge) and <b>jaws</b> (a tunnel with
    /// live teeth). A CUTOFF is a row of stepping stones straight across a bend. Those three, and which face a canopy
    /// hangs over, are the race's choices (<c>SkimRaceSetPieceChoices.cs</c>, SKIMRACE.md §5e). SCULPTURES stand beside
    /// it: a <b>crystal cluster</b>, a <b>jellyfish</b> whose tentacles trail to the lane, a <b>fish school</b>
    /// swimming along the track, a <b>coral fan</b> and a <b>shell</b>. Every one is ordinary prism mass with the
    /// game's own rules: a skimmer reads it, a hull breaks it, a grazer may eat it, and nothing grows back.</para>
    ///
    /// <para><b>The ladder</b> (<see cref="ForIntensity"/>): from I1 to I4 the arches and tunnels tighten, the canopy
    /// comes down, the sculptures move in from 120 u to 13 u, and more is live (danger prisms, which pay a Time 5
    /// skimmer ten times over and stop any hull that touches them). I1 introduces the vessel, I2 and I3 ask the pilot to
    /// think, I4 is the boss (Bidipta, 2026-12-29).</para>
    ///
    /// <para><b>Rules every prism keeps.</b> No prism within <see cref="RingKeep"/> of the ribbon near a ring (<see
    /// cref="ZoneBlocks"/> blocks each way), so every ring is taken in open water. No prism nearer the ribbon's centre
    /// line than its own lane, on ANY pass of the ribbon. Sculptures also keep outside whatever stands on the track
    /// beside them, off each other, off the planting sites, off the garden ruins and (at I4) out of the nucleus.</para>
    ///
    /// <para><b>Colour.</b> Each piece is one of Jade, Ruby and Gold with a second as its accent: the colour with the
    /// least volume laid so far, so the three teams meet the same share of each colour round a lap. A hull is not
    /// slowed by a plain prism of its own colour (<c>VesselChangeSpeedByPrismEffectSO</c>).</para>
    ///
    /// <para><b>Landmarks.</b> A few sculptures two to three times the size stand out in the open water, spread
    /// evenly round the lap, so the cell round the course is not empty.</para>
    ///
    /// <para>Pure: a function of the ribbon, the rung and a seed, with no Unity randomness, no quaternions and no
    /// scene access, so every peer lays the same prisms and an EditMode test holds the contract
    /// (<c>SkimRaceSetPiecesTests</c>).</para>
    /// </summary>
    public static partial class SkimRaceSetPieces
    {
        public const int Arch = 0, Canopy = 1, RibTunnel = 2, Vine = 3, Slalom = 4,
                         Cluster = 5, Jellyfish = 6, FishSchool = 7, CoralFan = 8, Shell = 9,
                         Fence = 10, Jaws = 11, Cutoff = 12;
        public const int ShapeCount = 13;

        /// <summary>Ribbon blocks each way of a crystal marker that count as its ring's water: a ring is placed up
        /// to 30 u along the track from its anchor (<c>SkimRaceHoops</c>), and its mouth is up to 24 u across. Four
        /// blocks is 48 u; the I3 circles mark a waypoint every 240 u, so a wider zone would leave them bare.</summary>
        public const int ZoneBlocks = 4;

        /// <summary>No set piece prism within this distance (u) of the ribbon inside a marker's zone.</summary>
        public const float RingKeep = 42f;

        /// <summary>Ribbon blocks a piece on the track keeps clear at each end of a stretch between two zones.</summary>
        public const int EdgeBlocks = 1;

        /// <summary>A stretch with fewer usable blocks than this carries no piece.</summary>
        public const int MinSlotBlocks = 6;

        /// <summary>A sculpture keeps this far (u) outside whatever stands on the track beside it.</summary>
        public const float BesideGap = 4f;

        /// <summary>A sculpture's whole reach keeps this far (u) off a stepping stone, so the cut is flown in the open.</summary>
        public const float StoneClear = 16f;

        /// <summary>A sculpture's prisms keep this far (u) off a garden ruin's prisms, and its whole reach this far
        /// off a planting site.</summary>
        public const float RuinGap = 3f, SiteGap = 20f;

        static readonly Domains[] Palette = { Domains.Jade, Domains.Ruby, Domains.Gold };

        /// <summary>The shapes a landmark takes, in turn round the lap.</summary>
        static readonly int[] LandmarkShapes = { Jellyfish, Cluster, Shell, CoralFan };

        /// <summary>One intensity's set pieces.</summary>
        public struct Rung
        {
            /// <summary>Length of track (u) one slot covers: a slot carries at most one piece on the track.</summary>
            public float SlotLength;
            /// <summary>Share of slots that carry a piece on the track (0..1).</summary>
            public float OnTrack;
            /// <summary>The rung (1-4): the rings' faces are read from it (<see cref="SkimRaceHoops.FaceAt"/>).</summary>
            public int Intensity;
            /// <summary>How often each track shape is drawn, in the order arch, canopy, rib tunnel, vine, slalom, fence, jaws.</summary>
            public int ArchWeight, CanopyWeight, RibWeight, VineWeight, SlalomWeight, FenceWeight, JawsWeight;
            /// <summary>Which face a canopy hangs over, and every which slat of it is live; 0 = none.</summary>
            public RoofFace Roof;
            public int LiveSlatEvery;
            /// <summary>The fence changes to the other edge halfway along.</summary>
            public bool FenceSwaps;
            /// <summary>How near the ribbon's centre line the tips of the jaws' teeth come (u).</summary>
            public float ToothReach;
            /// <summary>A leg between two rings that the straight line shortens by at least this share carries stepping
            /// stones along it; 0 = no stones. With the stones' spacing (u) and every which one is live.</summary>
            public float CutoffSaving, StoneSpacing;
            public int LiveStoneEvery;
            /// <summary>Share of the lap, at its end, that carries only slaloms and jaws, on every slot.</summary>
            public float Finale;
            /// <summary>The arch's radius (u).</summary>
            public float ArchRadius;
            /// <summary>The rib tunnel's radius at its head and at its tail (u).</summary>
            public float RibHead, RibTail;
            /// <summary>The canopy's height over the plate (u) and its length in ribbon blocks. A hull rides about
            /// 6 u over the plate and a skimmer reaches 7.5 u, so at 13 u or lower it skims plate and roof at once.</summary>
            public float CanopyHeight;
            public int CanopyBlocks;
            /// <summary>The vine's radius round the ribbon (u).</summary>
            public float VineRadius;
            /// <summary>How far a slalom spire's centre stands from the ribbon's centre line, across the plate (u).
            /// The plate is 10 u wide.</summary>
            public float SlalomSide;
            /// <summary>Sculptures a slot, on average.</summary>
            public float Sculptures;
            /// <summary>How often each sculpture is drawn, in the order cluster, jellyfish, fish school, coral fan, shell.</summary>
            public int ClusterWeight, JellyfishWeight, FishWeight, CoralWeight, ShellWeight;
            /// <summary>No sculpture prism nearer the ribbon's centre line than this (u).</summary>
            public float Lane;
            /// <summary>A sculpture's near edge stands [NearMin, NearMin + NearSpan] u from the ribbon's centre line.</summary>
            public float NearMin, NearSpan;
            /// <summary>Sculptures are this many times their base size: far ones are larger, to read from the track.</summary>
            public float Size;
            /// <summary>Landmarks a lap: sculptures two to three times the size, standing [FarMin, FarMin + FarSpan] u
            /// from the ribbon, so the open water round the course is not empty.</summary>
            public int Landmarks;
            public float FarMin, FarSpan;
            /// <summary>Share of sculpture tips that are live (danger prisms), 0..1.</summary>
            public float LiveTips;
            /// <summary>Every this-many-th slalom spire or fence post is live; 0 = none.</summary>
            public int LiveSpireEvery;
            /// <summary>No prism within this distance (u) of the cell's centre; 0 = no such rule on this rung.</summary>
            public float CoreRadius;
        }

        /// <summary>The ladder, I1-I4 (clamped).</summary>
        public static Rung ForIntensity(int intensity)
        {
            switch (Mathf.Clamp(intensity, 1, 4))
            {
                case 1:
                    // The first race teaches the vessel, not the obstacles (Bidipta, 2026-12-29): half the set pieces,
                    // nothing over or round the track but a few wide arches, every sculpture well off it.
                    return new Rung
                    {
                        Intensity = 1,
                        SlotLength = 200f, OnTrack = 0.35f,
                        ArchWeight = 1,
                        ArchRadius = 90f,
                        Sculptures = 1f,
                        ClusterWeight = 4, JellyfishWeight = 2, FishWeight = 2, CoralWeight = 2, ShellWeight = 1,
                        Lane = 110f, NearMin = 120f, NearSpan = 130f, Size = 1.5f,
                        Landmarks = 3, FarMin = 250f, FarSpan = 220f,
                    };
                case 2:
                    // Read the track: the pay is on the side the next ring wants, and the other line is always open.
                    return new Rung
                    {
                        Intensity = 2,
                        SlotLength = 170f, OnTrack = 0.8f,
                        ArchWeight = 1, CanopyWeight = 3, FenceWeight = 3,
                        ArchRadius = 60f,
                        CanopyHeight = 12.5f, CanopyBlocks = 9, Roof = RoofFace.NextRing, LiveSlatEvery = 4,
                        SlalomSide = 12.5f, LiveSpireEvery = 3,
                        CutoffSaving = 0.045f, StoneSpacing = 24f, LiveStoneEvery = 4,
                        Sculptures = 1.2f,
                        ClusterWeight = 4, JellyfishWeight = 2, FishWeight = 2, CoralWeight = 3, ShellWeight = 1,
                        Lane = 50f, NearMin = 56f, NearSpan = 70f, Size = 1.15f,
                        Landmarks = 6, FarMin = 160f, FarSpan = 170f,
                    };
                case 3:
                    // Think two moves ahead: the pay is on the wrong side for the next ring.
                    return new Rung
                    {
                        Intensity = 3,
                        SlotLength = 150f, OnTrack = 0.9f,
                        ArchWeight = 1, CanopyWeight = 4, RibWeight = 1, FenceWeight = 4,
                        ArchRadius = 44f, RibHead = 42f, RibTail = 30f,
                        CanopyHeight = 12f, CanopyBlocks = 12, Roof = RoofFace.AwayFromNextRing, LiveSlatEvery = 3,
                        SlalomSide = 11.5f, LiveSpireEvery = 2, FenceSwaps = true,
                        CutoffSaving = 0.06f, StoneSpacing = 27f, LiveStoneEvery = 3,
                        Sculptures = 0.9f,
                        ClusterWeight = 5, JellyfishWeight = 2, FishWeight = 2, CoralWeight = 3, ShellWeight = 1,
                        Lane = 34f, NearMin = 38f, NearSpan = 50f, Size = 1f,
                        Landmarks = 10, FarMin = 130f, FarSpan = 140f,
                    };
                default:
                    // The boss: no face is free, everything near is live, and the end of the lap never lets go.
                    return new Rung
                    {
                        Intensity = 4,
                        SlotLength = 150f, OnTrack = 1f,
                        CanopyWeight = 3, VineWeight = 1, SlalomWeight = 3, JawsWeight = 4,
                        RibHead = 30f, RibTail = 20f, ArchRadius = 26f, ToothReach = 9.5f,
                        CanopyHeight = 10f, CanopyBlocks = 14, Roof = RoofFace.Both, LiveSlatEvery = 4,
                        VineRadius = 17f, SlalomSide = 10f, LiveSpireEvery = 1,
                        CutoffSaving = 0.06f, StoneSpacing = 30f, LiveStoneEvery = 2,
                        Finale = 0.25f,
                        Sculptures = 0.9f,
                        ClusterWeight = 5, JellyfishWeight = 2, FishWeight = 1, CoralWeight = 3, ShellWeight = 1,
                        Lane = 12f, NearMin = 13f, NearSpan = 30f, Size = 0.9f, LiveTips = 0.45f,
                        Landmarks = 8, FarMin = 110f, FarSpan = 130f,
                        CoreRadius = SkimRaceRuins.CoreRadius,
                    };
            }
        }

        /// <summary>
        /// Lay one lap's set pieces, in the ribbon's space, into <paramref name="into"/> (appended). Returns how many
        /// prisms were laid. <paramref name="ribbon"/> is the ribbon's blocks in lay order (closed),
        /// <paramref name="normals"/> each block's face normal and <paramref name="markers"/> which blocks the
        /// rings stand at (<see cref="RingBlocks"/>; at I1 the crystal markers); <paramref name="core"/> is the cell's
        /// centre. <paramref name="sites"/> (planting sites) and
        /// <paramref name="ruins"/> (the garden ruins' standing prisms) are kept clear of and may be null.
        /// <paramref name="density"/> scales how many pieces are laid, never where a laid one stands.
        /// </summary>
        public static int Lay(IReadOnlyList<Vector3> ribbon, IReadOnlyList<Vector3> normals, IReadOnlyList<bool> markers,
                              Vector3 core, int intensity, int seed, IReadOnlyList<FloraPlantingSite> sites,
                              IReadOnlyList<SpearlineRuinPart> ruins, List<SkimRaceSetPiecePart> into,
                              float density = 1f)
        {
            int n = ribbon?.Count ?? 0;
            if (into == null || n < 12 || normals == null || normals.Count != n || markers == null || markers.Count != n)
                return 0;
            var rung = ForIntensity(intensity);
            int before = into.Count;
            var course = new Course(ribbon, normals, markers, core, rung, sites, ruins);
            var slots = Slots(course, rung);

            var cutoffs = Cutoffs(course, rung);

            // On the track first: what stands there decides how near a sculpture may come.
            var build = new Builder();
            int lastShape = -1, pieces = 0;
            for (int k = 0; k < slots.Count; k++)
            {
                bool finale = course.LapShare(slots[k].First) >= 1f - rung.Finale;
                if (H(seed, 10, k, 0) >= (finale ? 1f : rung.OnTrack) * density) continue;
                int shape = PickTrackShape(finale ? Finale(rung) : course.InLeg(slots[k], cutoffs) ? Low(rung) : rung, seed, k, lastShape);
                if (shape < 0) continue;
                build.Begin(pieces, shape);
                float reach = LayTrackShape(course, rung, slots[k], shape, seed, k, build);
                if (!course.Keep(build, 0.5f, false)) continue;
                build.Flush(into);
                course.Claim(slots[k], reach);
                lastShape = shape;
                pieces++;
            }

            var placed = new List<Ball>();   // the reach of every sculpture and stepping stone laid so far

            // Stepping stones across the bends worth cutting, clear of what stands on the track.
            for (int c = 0; c < cutoffs.Count; c++)
            {
                if (H(seed, 12, c, 0) >= density) continue;
                build.Begin(pieces, Cutoff);
                LayCutoff(course, rung, cutoffs[c], build);
                if (!course.Keep(build, 0.3f, true)) continue;
                for (int s = 0; s < build.Parts.Count; s++) placed.Add(new Ball(build.Parts[s].Position, StoneClear));
                build.Flush(into);
                pieces++;
            }

            // Landmarks out in the open water, spread evenly round the lap.
            int landmarks = Mathf.RoundToInt(rung.Landmarks * density);
            for (int m = 0; m < landmarks; m++)
            {
                int block = course.Wrap((int)((m + H(seed, 25, m, 0)) * n / landmarks));
                int shape = LandmarkShapes[(m + (int)(H(seed, 25, 0, 1) * LandmarkShapes.Length)) % LandmarkShapes.Length];
                float size = Mathf.Min(shape == Cluster ? 2.6f : 3.2f, 2.2f + 0.9f * H(seed, 25, m, 2));
                for (int attempt = 0; attempt < 3; attempt++)
                {
                    float near = rung.FarMin + H(seed, 25, m, 3 + attempt) * rung.FarSpan;
                    float around = H(seed, 25, m, 8 + attempt) * Tau;
                    build.Begin(pieces, shape);
                    Ball ball = LaySculpture(course, rung, block, around, size, near, shape, seed, 4000 + m, build);
                    if (!course.Free(ball, placed) || !course.Keep(build, 0.8f, true)) continue;
                    build.Flush(into);
                    placed.Add(ball);
                    pieces++;
                    break;
                }
            }

            // Sculptures beside the track.
            for (int k = 0; k < slots.Count; k++)
            {
                float want = rung.Sculptures * density;
                int count = (int)want + (H(seed, 20, k, 0) < want - (int)want ? 1 : 0);
                for (int c = 0; c < count; c++)
                {
                    int key = k * 8 + c;
                    int shape = PickSculpture(rung, seed, key);
                    float size = rung.Size * (0.85f + 0.3f * H(seed, 40, key, 2));
                    for (int attempt = 0; attempt < 3; attempt++)
                    {
                        int channel = attempt * 16;
                        int block = course.Wrap(slots[k].First
                                                + Mathf.Min(slots[k].Count - 1, (int)(H(seed, 40, key, channel) * slots[k].Count)));
                        float around = H(seed, 40, key, channel + 1) * Tau;
                        float near = rung.NearMin + H(seed, 40, key, channel + 3) * rung.NearSpan
                                     + attempt * (10f + 0.5f * rung.NearMin);
                        build.Begin(pieces, shape);
                        Ball ball = LaySculpture(course, rung, block, around, size, near, shape, seed, key, build);
                        if (!course.Free(ball, placed) || !course.Keep(build, shape == Jellyfish ? 0.45f : 0.7f, true))
                            continue;
                        build.Flush(into);
                        placed.Add(ball);
                        pieces++;
                        break;
                    }
                }
            }
            return into.Count - before;
        }

        /// <summary>The nearest distance (u) from a part's surface to the closed ribbon, along its longest side.</summary>
        public static float Clearance(in SkimRaceSetPiecePart part, IReadOnlyList<Vector3> ribbon)
        {
            Span(part, out Vector3 a, out Vector3 b, out float half);
            int samples = Samples(a, b);
            float best = float.MaxValue;
            for (int s = 0; s < samples; s++)
                best = Mathf.Min(best, SkimRaceLifeformSites.DistanceToRibbon(Vector3.Lerp(a, b, s / (float)(samples - 1)), ribbon));
            return best - half;
        }

        // ── Slots ────────────────────────────────────────────────────────

        /// <summary>A run of ribbon blocks [First, First + Count) between two markers' zones (indices wrap).</summary>
        public readonly struct Slot
        {
            public readonly int First, Count;

            public Slot(int first, int count)
            {
                First = first;
                Count = count;
            }
        }

        static List<Slot> Slots(Course course, in Rung rung)
        {
            var slots = new List<Slot>();
            int n = course.N;
            int start = -1;
            for (int i = 0; i < n; i++)
                if (course.Zone[i] && !course.Zone[(i + 1) % n])
                {
                    start = (i + 1) % n;
                    break;
                }
            if (start < 0)
            {
                if (!course.Zone[0]) Cut(0, n, course.Spacing, rung.SlotLength, slots);
                return slots;
            }
            int at = start, walked = 0;
            while (walked < n)
            {
                int run = 0;
                while (walked + run < n && !course.Zone[(at + run) % n]) run++;
                if (run > 0) Cut(at, run, course.Spacing, rung.SlotLength, slots);
                at = (at + run) % n;
                walked += run;
                while (walked < n && course.Zone[at])
                {
                    at = (at + 1) % n;
                    walked++;
                }
            }
            return slots;
        }

        static void Cut(int first, int run, float spacing, float slotLength, List<Slot> slots)
        {
            int usable = run - 2 * EdgeBlocks;
            if (usable < MinSlotBlocks) return;
            int count = Mathf.Max(1, Mathf.RoundToInt(usable * spacing / slotLength));
            while (count > 1 && usable / count < MinSlotBlocks) count--;
            for (int s = 0; s < count; s++)
            {
                int a = first + EdgeBlocks + s * usable / count;
                int b = first + EdgeBlocks + (s + 1) * usable / count;
                slots.Add(new Slot(a, b - a));
            }
        }

        static int PickTrackShape(in Rung rung, int seed, int slot, int last)
        {
            int total = rung.ArchWeight + rung.CanopyWeight + rung.RibWeight + rung.VineWeight + rung.SlalomWeight
                        + rung.FenceWeight + rung.JawsWeight;
            if (total <= 0) return -1;
            int shape = -1;
            for (int roll = 0; roll < 4; roll++)
            {
                int pick = Mathf.Min(total - 1, (int)(H(seed, 11, slot, roll) * total));
                if (pick < rung.ArchWeight) shape = Arch;
                else if ((pick -= rung.ArchWeight) < rung.CanopyWeight) shape = Canopy;
                else if ((pick -= rung.CanopyWeight) < rung.RibWeight) shape = RibTunnel;
                else if ((pick -= rung.RibWeight) < rung.VineWeight) shape = Vine;
                else if ((pick -= rung.VineWeight) < rung.SlalomWeight) shape = Slalom;
                else if ((pick -= rung.SlalomWeight) < rung.FenceWeight) shape = Fence;
                else shape = Jaws;
                if (shape != last) break;
            }
            return shape;
        }

        /// <summary>The rung with only the shapes that hug the track: what may stand on a leg that is also cut, so the
        /// stones beside it have their water.</summary>
        static Rung Low(Rung rung)
        {
            rung.ArchWeight = rung.RibWeight = rung.VineWeight = rung.JawsWeight = 0;
            return rung;
        }

        /// <summary>The rung at the end of its lap: slaloms and jaws, nothing else.</summary>
        static Rung Finale(Rung rung)
        {
            rung.ArchWeight = rung.CanopyWeight = rung.RibWeight = rung.VineWeight = rung.FenceWeight = 0;
            return rung;
        }

        /// <summary>Mark in <paramref name="into"/> (cleared first) the ribbon block nearest each ring anchor: where a
        /// ring really stands. The crystal markers do not say: I3 marks 28 waypoints and rings 14 of them, and I2's
        /// rings stand five to nine blocks past their markers.</summary>
        public static void RingBlocks(IReadOnlyList<Vector3> ribbon, IReadOnlyList<Vector3> anchors, List<bool> into)
        {
            into.Clear();
            for (int i = 0; i < ribbon.Count; i++) into.Add(false);
            for (int a = 0; a < anchors.Count; a++)
            {
                int best = -1;
                float nearest = float.MaxValue;
                for (int i = 0; i < ribbon.Count; i++)
                {
                    float sqr = (ribbon[i] - anchors[a]).sqrMagnitude;
                    if (sqr >= nearest) continue;
                    nearest = sqr;
                    best = i;
                }
                if (best >= 0) into[best] = true;
            }
        }

        static int PickSculpture(in Rung rung, int seed, int key)
        {
            int total = rung.ClusterWeight + rung.JellyfishWeight + rung.FishWeight + rung.CoralWeight + rung.ShellWeight;
            if (total <= 0) return Cluster;
            int pick = Mathf.Min(total - 1, (int)(H(seed, 21, key, 0) * total));
            if (pick < rung.ClusterWeight) return Cluster;
            if ((pick -= rung.ClusterWeight) < rung.JellyfishWeight) return Jellyfish;
            if ((pick -= rung.JellyfishWeight) < rung.FishWeight) return FishSchool;
            if ((pick -= rung.FishWeight) < rung.CoralWeight) return CoralFan;
            return Shell;
        }

        // ── The course: frames, zones and the keep-clear rules ──────────

        sealed class Course
        {
            public readonly int N;
            public readonly IReadOnlyList<Vector3> P;
            public readonly Vector3[] T, Up, Side;
            public readonly bool[] Zone;
            public readonly float Spacing;
            /// <summary>The blocks the rings stand at, in lap order.</summary>
            public readonly List<int> Rings = new();
            readonly float[] _arc;       // the distance (u) along the ribbon to each block
            readonly float _lap;
            readonly float[] _claimed;   // how far (u) a piece on the track reaches from the centre line at each block
            readonly Vector3 _core;
            readonly Rung _rung;
            readonly IReadOnlyList<FloraPlantingSite> _sites;
            readonly IReadOnlyList<SpearlineRuinPart> _ruins;
            readonly List<int> _near = new(256), _nearRuins = new(64);

            public Course(IReadOnlyList<Vector3> ribbon, IReadOnlyList<Vector3> normals, IReadOnlyList<bool> markers,
                          Vector3 core, in Rung rung, IReadOnlyList<FloraPlantingSite> sites,
                          IReadOnlyList<SpearlineRuinPart> ruins)
            {
                N = ribbon.Count;
                P = ribbon;
                T = new Vector3[N];
                Up = new Vector3[N];
                Side = new Vector3[N];
                Zone = new bool[N];
                _claimed = new float[N];
                _arc = new float[N];
                _core = core;
                _rung = rung;
                _sites = sites;
                _ruins = ruins;
                float lap = 0f;
                for (int i = 0; i < N; i++)
                {
                    Vector3 t = ribbon[(i + 1) % N] - ribbon[(i - 1 + N) % N];
                    t = t.sqrMagnitude > 1e-8f ? t.normalized : Vector3.forward;
                    Vector3 up = Vector3.ProjectOnPlane(normals[i], t);
                    if (up.sqrMagnitude < 1e-6f) up = Vector3.ProjectOnPlane(Vector3.up, t);
                    if (up.sqrMagnitude < 1e-6f) up = Vector3.ProjectOnPlane(Vector3.right, t);
                    up.Normalize();
                    T[i] = t;
                    Up[i] = up;
                    Side[i] = Vector3.Cross(t, up).normalized;
                    _arc[i] = lap;
                    lap += (ribbon[(i + 1) % N] - ribbon[i]).magnitude;
                    if (!markers[i]) continue;
                    Rings.Add(i);
                    for (int z = -ZoneBlocks; z <= ZoneBlocks; z++) Zone[((i + z) % N + N) % N] = true;
                }
                Spacing = lap / N;
                _lap = lap;
            }

            public int Wrap(int i) => ((i % N) + N) % N;

            /// <summary>How far round the lap block <paramref name="i"/> is, 0..1.</summary>
            public float LapShare(int i) => _arc[Wrap(i)] / _lap;

            /// <summary>The face (+1 or -1) of the first ring at or after block <paramref name="i"/>.</summary>
            public float NextRingFace(int i, int intensity)
            {
                if (Rings.Count == 0) return 1f;
                i = Wrap(i);
                int ring = Rings[0];
                for (int r = 0; r < Rings.Count; r++)
                    if (Rings[r] >= i) { ring = Rings[r]; break; }
                return SkimRaceHoops.FaceAt(_arc[ring], _lap, intensity);
            }

            /// <summary>Which edge of the plate (+1 or -1 along <see cref="Side"/>) is on the inside of the bend at
            /// block <paramref name="i"/>; 0 where the track runs straight.</summary>
            public float InsideOfBend(int i)
            {
                float turn = Vector3.Dot(T[Wrap(i + 4)] - T[Wrap(i - 4)], Side[Wrap(i)]);
                return Mathf.Abs(turn) < 0.02f ? 0f : Mathf.Sign(turn);
            }

            /// <summary>The leg from the <paramref name="r"/>-th ring to the next.</summary>
            public Leg LegFrom(int r)
            {
                int from = Rings[r], to = Rings[(r + 1) % Rings.Count];
                float along = _arc[to] - _arc[from];
                if (along <= 0f) along += _lap;
                return new Leg(from, to, 1f - (P[to] - P[from]).magnitude / along);
            }

            /// <summary>Is <paramref name="slot"/> on one of these legs?</summary>
            public bool InLeg(in Slot slot, List<Leg> legs)
            {
                int middle = Wrap(slot.First + slot.Count / 2);
                for (int l = 0; l < legs.Count; l++)
                    if (Wrap(middle - legs[l].From) < Wrap(legs[l].To - legs[l].From)) return true;
                return false;
            }

            /// <summary>A piece on the track now reaches <paramref name="reach"/> u from the centre line over this slot.</summary>
            public void Claim(in Slot slot, float reach)
            {
                for (int i = -1; i <= slot.Count; i++)
                {
                    int j = Wrap(slot.First + i);
                    _claimed[j] = Mathf.Max(_claimed[j], reach);
                }
            }

            /// <summary>The farthest a piece on the track reaches from the centre line within <paramref name="blocks"/>
            /// blocks of block <paramref name="i"/>.</summary>
            public float ClaimedNear(int i, int blocks)
            {
                float reach = 0f;
                for (int d = -blocks; d <= blocks; d++) reach = Mathf.Max(reach, _claimed[Wrap(i + d)]);
                return reach;
            }

            /// <summary>Is a sculpture's whole reach clear of the sculptures laid so far, of the planting sites and of
            /// the nucleus?</summary>
            public bool Free(in Ball ball, List<Ball> placed)
            {
                if (_rung.CoreRadius > 0f && (ball.Centre - _core).magnitude < _rung.CoreRadius) return false;
                for (int s = 0; s < placed.Count; s++)
                {
                    float gap = ball.Radius + placed[s].Radius;
                    if ((ball.Centre - placed[s].Centre).sqrMagnitude < gap * gap) return false;
                }
                return OffGardens(ball.Centre, ball.Radius);
            }

            /// <summary>Is a ball of this radius clear of every planting site?</summary>
            public bool OffGardens(Vector3 centre, float radius)
            {
                if (_sites == null) return true;
                float gap = radius + SiteGap;
                for (int s = 0; s < _sites.Count; s++)
                    if ((centre - _sites[s].Position).sqrMagnitude < gap * gap) return false;
                return true;
            }

            /// <summary>Drop every prism of the piece being built that breaks a rule. False (and nothing kept) when
            /// fewer than <paramref name="share"/> of its prisms stand.</summary>
            public bool Keep(Builder build, float share, bool sculpture)
            {
                var parts = build.Parts;
                if (parts.Count == 0) return false;
                Vector3 centre = Vector3.zero;
                for (int i = 0; i < parts.Count; i++) centre += parts[i].Position;
                centre /= parts.Count;
                float reach = 0f;
                for (int i = 0; i < parts.Count; i++)
                    reach = Mathf.Max(reach, (parts[i].Position - centre).magnitude
                                             + 0.5f * Mathf.Max(parts[i].Scale.x, parts[i].Scale.z));

                float look = reach + 100f;
                _near.Clear();
                for (int j = 0; j < N; j++)
                    if ((P[j] - centre).sqrMagnitude < look * look) _near.Add(j);
                _nearRuins.Clear();
                if (_ruins != null)
                    for (int r = 0; r < _ruins.Count; r++)
                    {
                        float gap = reach + 0.5f * _ruins[r].Scale.z + 12f;
                        if ((_ruins[r].Position - centre).sqrMagnitude < gap * gap) _nearRuins.Add(r);
                    }

                int total = parts.Count, kept = 0;
                for (int i = 0; i < total; i++)
                    if (Stands(parts[i], sculpture)) parts[kept++] = parts[i];
                parts.RemoveRange(kept, total - kept);
                if (kept >= share * total) return true;
                parts.Clear();
                return false;
            }

            bool Stands(in SkimRaceSetPiecePart part, bool sculpture)
            {
                Span(part, out Vector3 a, out Vector3 b, out float half);
                int samples = Samples(a, b);
                for (int s = 0; s < samples; s++)
                {
                    Vector3 p = Vector3.Lerp(a, b, s / (float)(samples - 1));
                    if (_rung.CoreRadius > 0f && (p - _core).magnitude - half < _rung.CoreRadius) return false;
                    for (int k = 0; k < _near.Count; k++)
                    {
                        int j = _near[k], next = (j + 1) % N;
                        float lane = Zone[j] || Zone[next] ? Mathf.Max(part.Lane, RingKeep) : part.Lane;
                        if (sculpture) lane = Mathf.Max(lane, Mathf.Max(_claimed[j], _claimed[next]) + BesideGap);
                        if (SegmentDistance(p, P[j], P[next]) - half < lane) return false;
                    }
                    for (int k = 0; k < _nearRuins.Count; k++)
                    {
                        var ruin = _ruins[_nearRuins[k]];
                        Vector3 reach = ruin.Forward * (0.5f * ruin.Scale.z);
                        float thick = 0.5f * Mathf.Max(ruin.Scale.x, ruin.Scale.y);
                        if (SegmentDistance(p, ruin.Position - reach, ruin.Position + reach) - half - thick < RuinGap) return false;
                    }
                }
                return true;
            }
        }

        // ── Geometry helpers ─────────────────────────────────────────────

        /// <summary>A part's longest side as a line from <paramref name="a"/> to <paramref name="b"/>, and how far
        /// its surface is from that line at most.</summary>
        static void Span(in SkimRaceSetPiecePart part, out Vector3 a, out Vector3 b, out float half)
        {
            Vector3 s = part.Scale;
            Vector3 axis;
            float length;
            if (s.z >= s.x && s.z >= s.y)
            {
                axis = part.Forward;
                length = s.z;
                half = 0.5f * Mathf.Max(s.x, s.y);
            }
            else if (s.x >= s.y)
            {
                axis = Vector3.Cross(part.Up, part.Forward).normalized;
                length = s.x;
                half = 0.5f * Mathf.Max(s.y, s.z);
            }
            else
            {
                axis = part.Up;
                length = s.y;
                half = 0.5f * Mathf.Max(s.x, s.z);
            }
            // The line stops half a thickness short of each end, so the ends are not counted twice as far out.
            float run = Mathf.Max(0f, 0.5f * length - half);
            a = part.Position - axis * run;
            b = part.Position + axis * run;
        }

        static int Samples(Vector3 a, Vector3 b) => Mathf.Max(2, 1 + Mathf.CeilToInt((b - a).magnitude / 6f));

        static float SegmentDistance(Vector3 p, Vector3 a, Vector3 b)
        {
            Vector3 ab = b - a;
            float len = ab.sqrMagnitude;
            float t = len < 1e-8f ? 0f : Mathf.Clamp01(Vector3.Dot(p - a, ab) / len);
            return (p - (a + ab * t)).magnitude;
        }

        /// <summary><paramref name="v"/> turned by <paramref name="radians"/> about the unit <paramref name="axis"/>.</summary>
        static Vector3 Turn(Vector3 v, Vector3 axis, float radians)
        {
            float c = Mathf.Cos(radians), s = Mathf.Sin(radians);
            return v * c + Vector3.Cross(axis, v) * s + axis * (Vector3.Dot(axis, v) * (1f - c));
        }

        /// <summary>A unit vector square to <paramref name="v"/>.</summary>
        static Vector3 Square(Vector3 v)
        {
            Vector3 other = Mathf.Abs(v.y) < 0.9f ? Vector3.up : Vector3.right;
            return Vector3.Cross(v, other).normalized;
        }

        /// <summary>Order-independent hash in [0,1) of a seed, a family, an index and a channel.</summary>
        static float H(int seed, int family, int index, int channel)
        {
            unchecked
            {
                uint h = (uint)(seed * 92821 + family * 1000003 + index * 1031) * 0x9E3779B1u ^ (uint)channel * 0x85EBCA77u;
                h ^= h >> 16;
                h *= 0x7FEB352Du;
                h ^= h >> 15;
                h *= 0x846CA68Bu;
                h ^= h >> 16;
                return (h & 0xffffffu) / (float)0x1000000;
            }
        }

        /// <summary>The prisms of the piece being built, with the colours and lane they are laid in. Each new piece
        /// takes the colour with the least volume laid so far, and the next least as its accent, so the three colours
        /// hold an even share of the mass (a hull is not slowed by its own colour, and a cell is held by volume).</summary>
        sealed class Builder
        {
            public readonly List<SkimRaceSetPiecePart> Parts = new(160);
            public float Lane;
            readonly float[] _volume = new float[Palette.Length];
            int _piece, _shape, _main, _accent;

            public void Begin(int piece, int shape)
            {
                Parts.Clear();
                _piece = piece;
                _shape = shape;
                Lane = 0f;
                _main = 0;
                for (int c = 1; c < _volume.Length; c++)
                    if (_volume[c] < _volume[_main]) _main = c;
                _accent = (_main + 1) % _volume.Length;
                for (int c = 0; c < _volume.Length; c++)
                    if (c != _main && _volume[c] < _volume[_accent]) _accent = c;
            }

            public void Add(Vector3 position, Vector3 forward, Vector3 up, Vector3 scale, bool accent = false,
                            PrismKind kind = PrismKind.Plain)
            {
                if (forward.sqrMagnitude < 1e-8f) return;
                forward.Normalize();
                up = Vector3.ProjectOnPlane(up, forward);
                up = up.sqrMagnitude < 1e-8f ? Square(forward) : up.normalized;
                Parts.Add(new SkimRaceSetPiecePart(position, forward, up, scale, Palette[accent ? _accent : _main], kind,
                                                   _piece, _shape, Lane));
            }

            public void Flush(List<SkimRaceSetPiecePart> into)
            {
                for (int i = 0; i < Parts.Count; i++)
                {
                    Vector3 s = Parts[i].Scale;
                    _volume[System.Array.IndexOf(Palette, Parts[i].Domain)] += Mathf.Abs(s.x * s.y * s.z);
                }
                into.AddRange(Parts);
                Parts.Clear();
            }
        }
    }
}
