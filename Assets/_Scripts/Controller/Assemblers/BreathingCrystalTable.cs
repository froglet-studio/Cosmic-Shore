using System;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A BREATHING CRYSTAL's whole life, read once from a table Tools/Build/breathing_crystal_bake.py bakes
    /// (Docs/ECOSYSTEM.md 37.15): where a strut can stand, and a list of timed events that grows the crystal and
    /// then carries it round one breathing loop, which ends exactly where it began.
    ///
    /// <para>There is one table per element (<see cref="For"/>). The struts stand and move the same way in all
    /// four; what differs is which kind of cage the element answers to, and so which struts are caged when:
    /// Mass the thin rhombohedron, Charge the rhombic icosahedron, Space the rhombic dodecahedron, Time the
    /// rhombic triacontahedron.</para>
    ///
    /// <para>Every crystal of an element plays that element's table with a cursor of its own
    /// (<see cref="BreathingCrystalPlayer"/>). Nothing here is per crystal, nothing is written after
    /// <see cref="Parse"/>, and no lattice arithmetic happens at run time.</para>
    ///
    /// <para>Lengths are in lattice edges with the founder at the origin; a crystal multiplies them by its own
    /// edge length. Pure data: no scene object, so it loads and is tested outside play mode.</para>
    /// </summary>
    public sealed class BreathingCrystalTable
    {
        public const int Version = 2;

        /// <summary>The Resources name of an element's table. An element with no cage of its own plays Time's.</summary>
        public static string ResourcePathFor(Element element) => element switch
        {
            Element.Mass => "BreathingCrystalTable_Mass",
            Element.Charge => "BreathingCrystalTable_Charge",
            Element.Space => "BreathingCrystalTable_Space",
            _ => "BreathingCrystalTable_Time",
        };

        // ── The kind of cage a table was baked for (the bake's family codes) ──
        public const byte ThinRhombohedron = 0;
        public const byte RhombicIcosahedron = 1;
        public const byte RhombicDodecahedron = 2;
        public const byte RhombicTriacontahedron = 3;

        // ── What an event does (the bake's kind codes) ──
        /// <summary>Growth: a strut forms in place.</summary>
        public const byte Appear = 0;
        /// <summary>A strut comes out of the heart that owns its place.</summary>
        public const byte Rise = 1;
        /// <summary>A strut is drawn back into the heart that owns its place.</summary>
        public const byte Sink = 2;
        /// <summary>A strut glides from place a to place b, without turning.</summary>
        public const byte Move = 3;
        /// <summary>The strut on place a now belongs to cage class b.</summary>
        public const byte State = 4;

        // ── Cage classes (what a State event carries) ──
        /// <summary>The strut is an edge of no complete cage of this table's kind.</summary>
        public const byte NoCage = 0;
        /// <summary>The strut is an edge of at least one complete cage of this table's kind.</summary>
        public const byte Caged = 1;

        /// <summary>One list of events, in time order; a symmetric set's members share one time exactly.</summary>
        public sealed class Timeline
        {
            public float[] Time;
            public ushort[] A;
            public ushort[] B;
            public byte[] Kind;
            public int Count => Time.Length;
        }

        /// <summary>The kind of cage this table was baked for (<see cref="ThinRhombohedron"/> ..).</summary>
        public byte Family { get; private set; }
        public int PlaceCount { get; private set; }
        public int HeartCount { get; private set; }
        /// <summary>Struts the crystal holds at rest: the number it grows to, and returns to every loop.</summary>
        public int StrutCount => Home.Length;

        /// <summary>Seconds one loop takes at pace 1.</summary>
        public float Period { get; private set; }
        /// <summary>Seconds growth takes at pace 1; the loop's clock starts from zero after it.</summary>
        public float GrownAt { get; private set; }
        /// <summary>Seconds a glide, a rise or a sink takes at pace 1.</summary>
        public float MoveTime { get; private set; }
        /// <summary>Seconds after a strut forms before the bake lets it change state.</summary>
        public float BornTime { get; private set; }
        public float BlendTime { get; private set; }
        /// <summary>The crystal's radius, in edges: no place's midpoint is farther from the founder.</summary>
        public float Reach { get; private set; }

        /// <summary>The five-, three- and two-fold axes the window slides along, unit vectors.</summary>
        public Vector3[] Rays { get; private set; }
        /// <summary>The lattice's six strut directions, unit vectors (QuasicrystalLatticeData.AxisUnit's).</summary>
        public Vector3[] Axes { get; private set; }
        public Vector3[] Hearts { get; private set; }
        public Vector3[] PlaceMid { get; private set; }
        public byte[] PlaceAxis { get; private set; }
        public ushort[] PlaceHeart { get; private set; }
        public ushort[] Home { get; private set; }
        public Timeline Growth { get; private set; }
        public Timeline Loop { get; private set; }

        // One table per element, read the first time a crystal of that element asks.
        static readonly BreathingCrystalTable[] s_tables = new BreathingCrystalTable[6];
        static readonly bool[] s_resolved = new bool[6];

        /// <summary>The table a crystal of an element plays, or null (with an error) if it is missing or damaged.</summary>
        public static BreathingCrystalTable For(Element element)
        {
            // An element with no rule of its own (None, Omni) breathes as Time does, on Time's one table.
            if (element != Element.Mass && element != Element.Charge && element != Element.Space) element = Element.Time;
            int slot = (int)element;
            if (s_resolved[slot]) return s_tables[slot];
            s_resolved[slot] = true;
            string path = ResourcePathFor(element);
            var asset = Resources.Load<TextAsset>(path);
            if (asset == null)
            {
                Debug.LogError($"BreathingCrystalTable: Resources/{path}.bytes is missing - run " +
                               "Tools/Build/author_breathing_crystal_assets.py");
                return null;
            }
            if (!TryParse(asset.bytes, out s_tables[slot], out string problem))
                Debug.LogError($"BreathingCrystalTable: Resources/{path}.bytes {problem}");
            return s_tables[slot];
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        internal static void ResetStatics()
        {
            Array.Clear(s_tables, 0, s_tables.Length);
            Array.Clear(s_resolved, 0, s_resolved.Length);
        }

        /// <summary>Reads a table. Returns false with the reason when the bytes are not one this build can play.</summary>
        public static bool TryParse(byte[] bytes, out BreathingCrystalTable table, out string problem)
        {
            table = null;
            problem = null;
            if (bytes == null || bytes.Length < 64) { problem = "is too short to be a table"; return false; }
            if (!BitConverter.IsLittleEndian) { problem = "is little-endian and this platform is not"; return false; }
            if (bytes[0] != 'B' || bytes[1] != 'R' || bytes[2] != 'X' || bytes[3] != 'L')
            {
                problem = "does not start with BRXL";
                return false;
            }
            int version = BitConverter.ToUInt16(bytes, 4);
            if (version != Version) { problem = $"is version {version}; this build reads {Version}"; return false; }
            int family = BitConverter.ToUInt16(bytes, 6);
            if (family > RhombicTriacontahedron) { problem = $"names a kind of cage ({family}) this build does not know"; return false; }

            uint sum = 0;
            int body = bytes.Length - 4;
            for (int i = 0; i < body; i++) sum += bytes[i];
            if (sum != BitConverter.ToUInt32(bytes, body)) { problem = "fails its checksum"; return false; }

            var r = new Reader(bytes, 8, body);
            var t = new BreathingCrystalTable();
            int places = r.Count(), hearts = r.Count(), home = r.Count(), growth = r.Count(), loop = r.Count();
            if (r.Failed || places <= 0 || places > ushort.MaxValue || hearts <= 0 || hearts > ushort.MaxValue)
            {
                problem = "has a damaged header";
                return false;
            }
            t.Family = (byte)family;
            t.PlaceCount = places;
            t.HeartCount = hearts;
            t.Period = r.Single();
            t.GrownAt = r.Single();
            t.MoveTime = r.Single();
            t.BornTime = r.Single();
            t.BlendTime = r.Single();
            t.Reach = r.Single();
            t.Rays = r.Vectors(3);
            t.Axes = r.Vectors(6);
            t.Hearts = r.Vectors(hearts);
            t.PlaceMid = r.Vectors(places);
            t.PlaceAxis = r.Bytes(places);
            t.PlaceHeart = r.Shorts(places);
            t.Home = r.Shorts(home);
            t.Growth = r.Events(growth);
            t.Loop = r.Events(loop);
            if (r.Failed || r.Position != body) { problem = "is not the length its header says"; return false; }
            if (!(t.Period > 0f) || !(t.MoveTime > 0f)) { problem = "has no loop"; return false; }

            // Every index is checked here, once, so the player never has to.
            for (int i = 0; i < places; i++)
                if (t.PlaceAxis[i] >= 6 || t.PlaceHeart[i] >= hearts) { problem = $"place {i} is out of range"; return false; }
            for (int i = 0; i < home; i++)
                if (t.Home[i] >= places) { problem = "names a resting place that does not exist"; return false; }
            if (!Sound(t.Growth, places, out problem) || !Sound(t.Loop, places, out problem)) return false;

            table = t;
            return true;
        }

        static bool Sound(Timeline line, int places, out string problem)
        {
            problem = null;
            float last = float.NegativeInfinity;
            for (int i = 0; i < line.Count; i++)
            {
                byte kind = line.Kind[i];
                bool ok = kind <= State && line.A[i] < places && line.Time[i] >= last &&
                          (kind == Move ? line.B[i] < places : kind != State || line.B[i] <= Caged);
                if (!ok) { problem = $"has a damaged event at {i}"; return false; }
                last = line.Time[i];
            }
            return true;
        }

        struct Reader
        {
            readonly byte[] _bytes;
            readonly int _end;
            public int Position;
            public bool Failed;

            public Reader(byte[] bytes, int start, int end)
            {
                _bytes = bytes;
                _end = end;
                Position = start;
                Failed = false;
            }

            bool Take(int length, out int at)
            {
                at = Position;
                if (Failed || length < 0 || Position + length > _end) { Failed = true; return false; }
                Position += (length + 3) & ~3;   // every block is padded to four bytes
                if (Position > _end) Position = _end;
                return true;
            }

            public int Count() => Take(4, out int at) ? (int)BitConverter.ToUInt32(_bytes, at) : 0;

            public float Single() => Take(4, out int at) ? BitConverter.ToSingle(_bytes, at) : 0f;

            public float[] Singles(int count)
            {
                if (count < 0 || count > _end || !Take(count * 4, out int at)) { Failed = true; return Array.Empty<float>(); }
                var values = new float[count];
                Buffer.BlockCopy(_bytes, at, values, 0, count * 4);
                return values;
            }

            public ushort[] Shorts(int count)
            {
                if (count < 0 || count > _end || !Take(count * 2, out int at)) { Failed = true; return Array.Empty<ushort>(); }
                var values = new ushort[count];
                Buffer.BlockCopy(_bytes, at, values, 0, count * 2);
                return values;
            }

            public byte[] Bytes(int count)
            {
                if (count < 0 || count > _end || !Take(count, out int at)) { Failed = true; return Array.Empty<byte>(); }
                var values = new byte[count];
                Buffer.BlockCopy(_bytes, at, values, 0, count);
                return values;
            }

            public Vector3[] Vectors(int count)
            {
                var flat = Singles(count * 3);
                if (Failed) return Array.Empty<Vector3>();
                var values = new Vector3[count];
                for (int i = 0; i < count; i++)
                    values[i] = new Vector3(flat[3 * i], flat[3 * i + 1], flat[3 * i + 2]);
                return values;
            }

            public Timeline Events(int count) => new Timeline
            {
                Time = Singles(count),
                A = Shorts(count),
                B = Shorts(count),
                Kind = Bytes(count),
            };
        }
    }
}
