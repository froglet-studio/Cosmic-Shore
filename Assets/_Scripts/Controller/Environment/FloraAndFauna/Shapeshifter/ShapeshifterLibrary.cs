using System;
using System.Text;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Every form a shapeshifter can take, read from the one binary <c>Tools/Build/fauna_kit/shapeshifter/unity_export.py</c>
    /// writes (<c>Assets/_SO_Assets/Shapeshifters/ShapeshifterLibrary.bytes</c>; the layout is in that tool's header).
    ///
    /// <para>A FORM is one body: a one-crystal body of the fauna ladder (1 to 20 prisms) or one member part of a colony.
    /// It is a GENOME (<see cref="Dim"/> numbers: 16 ribbons and 16 three-sided tubes, every body in the same
    /// correspondence), where its skin sits in its root (<see cref="Form.Centre"/>, <see cref="Form.Scale"/>), where each
    /// of its prisms sits (<see cref="PrismSeat"/>), and the LINES it may take to another form: one prism down, one up and
    /// sideways, each with the least seconds the change may take. A line is here only if it passed the lab's viability
    /// bar (no strand crumples, none leaves the body), so the game never asks whether a change is safe.</para>
    ///
    /// <para>A COLONY is a body of many crystals (a whale of 10, a kaiju of 100): for every crystal count it can have, a
    /// STATION for each member (which part it is, where it sits, how it moves).</para>
    ///
    /// <para>Pure C# on purpose (no Unity type): <c>Tools/Build/shapeshifter_harness</c> compiles this file as it ships and
    /// holds it to the lab's Python.</para>
    /// </summary>
    public sealed class ShapeshifterLibrary
    {
        public const int Version = 4;

        /// <summary>Where one prism of a form sits, in the form's root space.</summary>
        public struct PrismSeat
        {
            /// <summary>The skin vertex it rides (the nearest one to its designed place).</summary>
            public int Vertex;
            public float X, Y, Z;
            public float Qx, Qy, Qz, Qw;
            public float Sx, Sy, Sz;
            /// <summary>A sting: the body's danger prism.</summary>
            public bool Danger;
        }

        public sealed class Form
        {
            public string Name, Key;
            /// <summary>A colony member part (never taken by a free shapeshifter).</summary>
            public bool IsPart;
            /// <summary>One of the game's own shipped creatures.</summary>
            public bool Shipped;
            /// <summary>Root space: a skin vertex is Centre + Scale * (the decoded unit vertex).</summary>
            public float Cx, Cy, Cz, Scale;
            /// <summary>The body's size in each element, a multiple of root space: the element law as the species
            /// itself states it (a Mass body grown until its heart's swing clears its shields, a Space body 1.6477
            /// times that). A member part is 1 in every element: its station gives it its size.</summary>
            public float ChargeScale = 1f, MassScale = 1f, SpaceScale = 1f, TimeScale = 1f;
            public PrismSeat[] Prisms;
            /// <summary>The form one prism down / up (-1: none passed the bar), and the least seconds that change takes.</summary>
            public int Down, Up;
            public float DownSeconds, UpSeconds;
            /// <summary>Forms of the same prism count it may drift to, nearest first.</summary>
            public int[] Side;
            public float[] SideSeconds;
            public int PrismCount => Prisms.Length;

            float _reach = -1f;

            /// <summary>How far the body reaches from its root, in root space (before its element's size): the skin is
            /// about one unit long at scale 1 round its centre, and every prism seat reaches its place plus half its
            /// largest side. A school keeps bodies this far apart (<see cref="ShapeshifterSchool"/>).</summary>
            public float Reach
            {
                get
                {
                    if (_reach >= 0f) return _reach;
                    float r = MathF.Sqrt(Cx * Cx + Cy * Cy + Cz * Cz) + 0.5f * Scale;
                    if (Prisms != null)
                        foreach (var p in Prisms)
                            r = MathF.Max(r, MathF.Sqrt(p.X * p.X + p.Y * p.Y + p.Z * p.Z) +
                                             0.5f * MathF.Max(p.Sx, MathF.Max(p.Sy, p.Sz)));
                    return _reach = r;
                }
            }

            /// <summary>The body's size in an element (the game's Element ids: 1 Charge, 2 Mass, 3 Space, 4 Time);
            /// 1 for any other value (a body with no element yet).</summary>
            public float ElementScale(int element) => element switch
            {
                1 => ChargeScale,
                2 => MassScale,
                3 => SpaceScale,
                4 => TimeScale,
                _ => 1f,
            };
        }

        /// <summary>One member's place in a colony, and how it moves there.</summary>
        public struct Station
        {
            /// <summary>The member's identity across crystal counts (the same member one count down).</summary>
            public int Id;
            public int Form;
            public float Px, Py, Pz;
            public float Qx, Qy, Qz, Qw;
            public float S;
            /// <summary>Motion: the crystal swings by A sin(2 pi x), x = frequency * t - Lag.</summary>
            public float Ax, Ay, Az, Lag;
            /// <summary>Motion: it tilts by Tilt cos(2 pi y) radians about H (a unit axis in the colony's frame),
            /// y = frequency * t - TiltLag (TiltLag is Lag unless the colony gives the tilt its own phase).</summary>
            public float Tilt, Hx, Hy, Hz, TiltLag;
        }

        /// <summary>A serpent's S at one crystal count: x(z) = Ax sin(2 pi z / Wave + PhaseX) toward the orbit's centre and
        /// y(z) = Ay sin(2 pi z / Wave + PhaseY) along its axis, z along the path (<see cref="ShapeshifterSerpent"/>).</summary>
        public struct SerpentShape
        {
            public float Wave, Ax, Ay, PhaseX, PhaseY;
        }

        public sealed class Colony
        {
            public string Key, Name;
            /// <summary>1 Big (3 to 10 crystals), 2 Giant (20 to 30), 3 Kaiju (50 to 100).</summary>
            public int Tier;
            /// <summary>Its bracket; it lives on, hurt, down to <see cref="HurtTo"/>, then becomes <see cref="Becomes"/>.</summary>
            public int Lo, Hi, HurtTo;
            /// <summary>The colony it is once it has fewer than <see cref="HurtTo"/> crystals, or -1.</summary>
            public int Becomes;
            public float Frequency, SqueezeShare, RollHz;
            public Station[] Records;
            /// <summary>Layouts[c - HurtTo] = the records of the body at c crystals.</summary>
            public int[][] Layouts;
            /// <summary>A serpent swims along its own S (its stations are drawn straight and the S is its path's): the
            /// dragon. The swell is the slower wave the S rides, in u: its wavelength, rise and outward sway.</summary>
            public bool IsSerpent;
            public float SwellWave, SwellRise, SwellOut;
            /// <summary>Shapes[c - HurtTo] = the body's S at c crystals (a serpent only).</summary>
            public SerpentShape[] Shapes;

            public SerpentShape ShapeAt(int crystals) => Shapes[Math.Min(Math.Max(crystals, HurtTo), Hi) - HurtTo];

            public bool Has(int crystals) => crystals >= HurtTo && crystals <= Hi;
            public int[] Layout(int crystals) => Layouts[Math.Min(Math.Max(crystals, HurtTo), Hi) - HurtTo];
        }

        public int Strands, ControlPoints, Rings, Trunk, Dim, VertexCount;
        public int[] Sides, Parent, VertexBase;
        public float UW, WidthW, RollW;
        /// <summary>The genome distance that counts as "one body apart": a match is 1 - distance / StateD.</summary>
        public float StateD;
        /// <summary>The least match at which a shapeshifter is in the right state for a species.</summary>
        public float MatchMin;
        public float Heart;
        public Form[] Forms;
        public Colony[] Colonies;
        /// <summary>Forms x Dim, row-major.</summary>
        public float[] Genomes;

        // where each block of a genome starts
        public int OffTrunk => 0;
        public int OffU => ControlPoints * 3;
        public int OffOffsets => OffU + Strands;
        public int OffWidth => OffOffsets + Strands * (ControlPoints - 1) * 3;
        public int OffRoll => OffWidth + Strands * ControlPoints;
        public int OffLength => OffRoll + Strands * ControlPoints;

        /// <summary>The form of this name, or -1 (a probe: nothing is reported).</summary>
        public int FindForm(string name)
        {
            for (int i = 0; i < Forms.Length; i++)
                if (Forms[i].Name == name) return i;
            return -1;
        }

        /// <summary>The form of this ladder key that is a one-crystal body, or -1.</summary>
        public int FindBody(string key)
        {
            for (int i = 0; i < Forms.Length; i++)
                if (!Forms[i].IsPart && Forms[i].Key == key) return i;
            return -1;
        }

        /// <summary>The colony of this key, or -1.</summary>
        public int FindColony(string key)
        {
            for (int i = 0; i < Colonies.Length; i++)
                if (Colonies[i].Key == key) return i;
            return -1;
        }

        /// <summary>The colony a body of <paramref name="crystals"/> is, starting from <paramref name="colony"/> and
        /// following <see cref="Colony.Becomes"/> while it has too few crystals for the one it is. -1 when it has left
        /// every colony (the last member stands alone).</summary>
        public int ColonyAt(int colony, int crystals)
        {
            for (int guard = 0; guard < Colonies.Length && colony >= 0; guard++)
            {
                if (crystals >= Colonies[colony].HurtTo) return colony;
                colony = Colonies[colony].Becomes;
            }
            return colony;
        }

        /// <summary>How far a genome is from a form's, in genome units (<see cref="StateD"/> is one body apart).</summary>
        public float Distance(float[] genome, int offset, int form)
        {
            int o = form * Dim;
            double d = 0;
            for (int k = 0; k < Dim; k++)
            {
                double e = genome[offset + k] - Genomes[o + k];
                d += e * e;
            }
            return (float)Math.Sqrt(d);
        }

        /// <summary>
        /// The body a shapeshifter of <paramref name="prisms"/> prisms becomes, starting from <paramref name="from"/>:
        /// its own lines down or up while they lead there, else the body of that count nearest its genome (a line the
        /// lab found no viable way along is still taken, because a body must match its prism count). -1 when no body
        /// has that count.
        /// </summary>
        public int BodyOfCount(int from, int prisms)
        {
            int at = from;
            for (int guard = 0; guard < 32 && at >= 0 && Forms[at].PrismCount != prisms; guard++)
                at = Forms[at].PrismCount > prisms ? Forms[at].Down : Forms[at].Up;
            if (at >= 0 && Forms[at].PrismCount == prisms) return at;
            int best = -1;
            float bestD = float.MaxValue;
            for (int i = 0; i < Forms.Length; i++)
            {
                if (Forms[i].IsPart || Forms[i].PrismCount != prisms) continue;
                float d = Distance(Genomes, from * Dim, i);
                if (d < bestD) { bestD = d; best = i; }
            }
            return best;
        }

        /// <summary>Reads the library. Throws <see cref="FormatException"/> on anything that is not this version's file.</summary>
        public static ShapeshifterLibrary Parse(byte[] b)
        {
            if (b == null || b.Length < 8 || b[0] != (byte)'S' || b[1] != (byte)'S' || b[2] != (byte)'L' || b[3] != (byte)'1')
                throw new FormatException("not a shapeshifter library (run Tools/Build/fauna_kit/shapeshifter/unity_export.py)");
            int at = 4;
            int U16() { int v = b[at] | (b[at + 1] << 8); at += 2; return v; }
            int I16() { int v = (short)(b[at] | (b[at + 1] << 8)); at += 2; return v; }
            int U8() => b[at++];
            int I8() => (sbyte)b[at++];
            float F32() { float v = BitConverter.ToSingle(b, at); at += 4; return v; }
            string Str() { int n = b[at++]; string s = Encoding.UTF8.GetString(b, at, n); at += n; return s; }

            int version = U16();
            if (version != Version)
                throw new FormatException($"shapeshifter library version {version}, this build reads {Version}");
            var lib = new ShapeshifterLibrary { Strands = U8(), ControlPoints = U8(), Rings = U8(), Trunk = U8() };
            lib.Sides = new int[lib.Strands];
            lib.Parent = new int[lib.Strands];
            lib.VertexBase = new int[lib.Strands];
            for (int s = 0; s < lib.Strands; s++) lib.Sides[s] = U8();
            for (int s = 0; s < lib.Strands; s++) lib.Parent[s] = I8();
            for (int s = 0; s < lib.Strands; s++)
            {
                lib.VertexBase[s] = lib.VertexCount;
                lib.VertexCount += lib.Rings * lib.Sides[s];
            }
            lib.UW = F32(); lib.WidthW = F32(); lib.RollW = F32();
            lib.Dim = U16();
            lib.StateD = F32(); lib.MatchMin = F32(); lib.Heart = F32();
            if (lib.Dim != lib.OffLength + 1)
                throw new FormatException($"shapeshifter library: a genome of {lib.Dim} numbers does not fit {lib.Strands} strands of {lib.ControlPoints} points");

            lib.Forms = new Form[U16()];
            for (int i = 0; i < lib.Forms.Length; i++)
            {
                var f = new Form { Name = Str(), Key = Str(), IsPart = U8() != 0 };
                f.Prisms = new PrismSeat[U8()];
                f.Shipped = U8() != 0;
                f.Cx = F32(); f.Cy = F32(); f.Cz = F32(); f.Scale = F32();
                f.ChargeScale = F32(); f.MassScale = F32(); f.SpaceScale = F32(); f.TimeScale = F32();
                for (int p = 0; p < f.Prisms.Length; p++)
                {
                    var seat = new PrismSeat { Vertex = U16() };
                    seat.X = F32(); seat.Y = F32(); seat.Z = F32();
                    seat.Qx = F32(); seat.Qy = F32(); seat.Qz = F32(); seat.Qw = F32();
                    seat.Sx = F32(); seat.Sy = F32(); seat.Sz = F32();
                    seat.Danger = U8() != 0;
                    f.Prisms[p] = seat;
                }
                f.Down = I16(); f.DownSeconds = F32();
                f.Up = I16(); f.UpSeconds = F32();
                int sides = U8();
                f.Side = new int[sides];
                f.SideSeconds = new float[sides];
                for (int k = 0; k < sides; k++) { f.Side[k] = I16(); f.SideSeconds[k] = F32(); }
                lib.Forms[i] = f;
            }

            lib.Genomes = new float[lib.Forms.Length * lib.Dim];
            for (int k = 0; k < lib.Genomes.Length; k++) lib.Genomes[k] = HalfToFloat((ushort)U16());

            lib.Colonies = new Colony[U8()];
            for (int i = 0; i < lib.Colonies.Length; i++)
            {
                var c = new Colony { Key = Str(), Name = Str(), Tier = U8(), Lo = U8(), Hi = U8(), HurtTo = U8(), Becomes = I8() };
                c.Frequency = F32(); c.SqueezeShare = F32(); c.RollHz = F32();
                c.Records = new Station[U16()];
                for (int r = 0; r < c.Records.Length; r++)
                {
                    var s = new Station { Id = U16(), Form = I16() };
                    s.Px = F32(); s.Py = F32(); s.Pz = F32();
                    s.Qx = F32(); s.Qy = F32(); s.Qz = F32(); s.Qw = F32();
                    s.S = F32();
                    s.Ax = F32(); s.Ay = F32(); s.Az = F32(); s.Lag = F32();
                    s.Tilt = F32(); s.Hx = F32(); s.Hy = F32(); s.Hz = F32(); s.TiltLag = F32();
                    c.Records[r] = s;
                }
                c.Layouts = new int[c.Hi - c.HurtTo + 1][];
                for (int n = 0; n < c.Layouts.Length; n++)
                {
                    var row = new int[U8()];
                    for (int k = 0; k < row.Length; k++) row[k] = U16();
                    c.Layouts[n] = row;
                }
                c.IsSerpent = U8() != 0;
                if (c.IsSerpent)
                {
                    c.SwellWave = F32(); c.SwellRise = F32(); c.SwellOut = F32();
                    c.Shapes = new SerpentShape[c.Layouts.Length];
                    for (int n = 0; n < c.Shapes.Length; n++)
                        c.Shapes[n] = new SerpentShape { Wave = F32(), Ax = F32(), Ay = F32(), PhaseX = F32(), PhaseY = F32() };
                }
                lib.Colonies[i] = c;
            }
            if (at != b.Length)
                throw new FormatException($"shapeshifter library: {b.Length - at} bytes left over after the last colony");
            return lib;
        }

        /// <summary>An IEEE 754 half as a float (the genomes are stored as halves: the lab's page reads the same numbers).</summary>
        public static float HalfToFloat(ushort h)
        {
            int sign = (h >> 15) & 1, exp = (h >> 10) & 0x1f, man = h & 0x3ff;
            float v;
            if (exp == 0) v = man * (1f / 16777216f);                                  // subnormal: man * 2^-24
            else if (exp == 31) v = man == 0 ? float.PositiveInfinity : float.NaN;
            else v = (1f + man * (1f / 1024f)) * MathF.Pow(2f, exp - 15);
            return sign != 0 ? -v : v;
        }
    }
}
