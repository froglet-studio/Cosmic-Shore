using System;
using System.Buffers.Binary;
using CosmicShore.Data;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    // =====================================================================================================================
    //  S5's half of the fauna stream's wire (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S5, Docs/ECOSYSTEM_NETWORK_SYNC.md §3.8):
    //  the virtual-body payloads that ride extra-state channel 18 (FaunaExtraChannel.VirtualBody) and the two client
    //  requests S5 adds (FaunaStreamRequest.VirtualLoss, .ToyRelease). Pure data and pure functions, each round-tripped by
    //  VirtualBodyWireTests. FaunaPopulationSync (its S5 partial) and the virtual-body anchors are the only callers.
    //
    //  A field added to one of these structs lands in FOUR places in this file (the struct, its write, its read, its
    //  size) plus the round-trip test (Docs/claude/ANTI_PATTERNS.md:75).
    // =====================================================================================================================

    /// <summary>The first byte of a <see cref="FaunaExtraChannel.VirtualBody"/> payload: which body state follows.
    /// Claimed numbers, never reused; an unknown kind reads as nothing.</summary>
    public enum VirtualBodyKind : byte
    {
        /// <summary>A population body's census (<see cref="VirtualBodyCensus"/>): the swarm.</summary>
        Census = 1,
        /// <summary>An NCA creature's open wounds (<see cref="NcaScarSet"/>).</summary>
        NcaScars = 2,
    }

    /// <summary>
    /// A population body's census - what a puppet swarm follows (Docs/ECOSYSTEM_NETWORK_SYNC.md §3.8). The host's swarm
    /// decides every birth, death and plan; a guest's swarm runs its OWN members' motion (each peer's, like a plant's
    /// growth) and matches this census: it sheds a member when it holds more than the host, and is funded to lay one
    /// when it holds fewer. 13 bytes.
    /// </summary>
    public struct VirtualBodyCensus : IEquatable<VirtualBodyCensus>
    {
        public const int Size = 1 + 2 + 2 * 4 + 1 + 1;

        /// <summary>Live members (eggs included), less those already dying.</summary>
        public ushort Live;
        /// <summary>Live members per research element (0 Charge, 1 Mass, 2 Space, 3 Time - the swarm cores' order).</summary>
        public ushort E0, E1, E2, E3;
        /// <summary>The body plan (form) the swarm wears: an index into its plans.</summary>
        public byte Form;
        /// <summary>Reserved, written 0.</summary>
        public byte Flags;

        public ushort this[int element] => element switch { 0 => E0, 1 => E1, 2 => E2, 3 => E3, _ => (ushort)0 };

        public void Set(int element, int count)
        {
            ushort v = (ushort)Mathf.Clamp(count, 0, ushort.MaxValue);
            switch (element)
            {
                case 0: E0 = v; break;
                case 1: E1 = v; break;
                case 2: E2 = v; break;
                case 3: E3 = v; break;
            }
        }

        public int Write(Span<byte> to)
        {
            if (to.Length < Size) return 0;
            to[0] = (byte)VirtualBodyKind.Census;
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(1), Live);
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(3), E0);
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(5), E1);
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(7), E2);
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(9), E3);
            to[11] = Form;
            to[12] = Flags;
            return Size;
        }

        public static bool TryRead(ReadOnlySpan<byte> from, out VirtualBodyCensus census)
        {
            census = default;
            if (from.Length < Size || from[0] != (byte)VirtualBodyKind.Census) return false;
            census.Live = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(1));
            census.E0 = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(3));
            census.E1 = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(5));
            census.E2 = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(7));
            census.E3 = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(9));
            census.Form = from[11];
            census.Flags = from[12];
            return true;
        }

        public bool Equals(VirtualBodyCensus o) =>
            Live == o.Live && E0 == o.E0 && E1 == o.E1 && E2 == o.E2 && E3 == o.E3 && Form == o.Form && Flags == o.Flags;

        public override bool Equals(object obj) => obj is VirtualBodyCensus o && Equals(o);
        public override int GetHashCode() => HashCode.Combine(Live, E0, E1, E2, E3, Form, Flags);
    }

    /// <summary>One open wound of an NCA creature, in grid voxels: the centre at 1/256 voxel, the radius at 1/16.</summary>
    public struct NcaScarWire : IEquatable<NcaScarWire>
    {
        public const int Size = 2 * 3 + 1;
        public const float PositionStep = 1f / 256f;
        public const float RadiusStep = 1f / 16f;

        public ushort Z, Y, X;
        public byte R;

        public static NcaScarWire From(float z, float y, float x, float r) => new()
        {
            Z = QuantizePosition(z), Y = QuantizePosition(y), X = QuantizePosition(x),
            R = (byte)Mathf.Clamp(Mathf.FloorToInt(r / RadiusStep + 0.5f), 0, 255),
        };

        static ushort QuantizePosition(float v) => (ushort)Mathf.Clamp(Mathf.FloorToInt(v / PositionStep + 0.5f), 0, ushort.MaxValue);

        public float Gz => Z * PositionStep;
        public float Gy => Y * PositionStep;
        public float Gx => X * PositionStep;
        public float Radius => R * RadiusStep;

        public bool Equals(NcaScarWire o) => Z == o.Z && Y == o.Y && X == o.X && R == o.R;
        public override bool Equals(object obj) => obj is NcaScarWire o && Equals(o);
        public override int GetHashCode() => HashCode.Combine(Z, Y, X, R);
    }

    /// <summary>
    /// An NCA creature's open wounds, oldest first (the order they are paid off and heal), and the network's age in
    /// steps. The host decides every bite and every heal; a guest's creature runs its own network (the same trained
    /// rule growing the same animal), pre-grows to the host's age when it joins late, and holds exactly these wounds
    /// open. 4 + 7 a wound; up to <see cref="MaxScars"/> fit one payload.
    /// </summary>
    public static class NcaScarSet
    {
        public const int HeaderSize = 4;
        public const int MaxScars = (FaunaExtraState.MaxPayload - HeaderSize) / NcaScarWire.Size;

        public static int SizeOf(int count) => HeaderSize + Mathf.Clamp(count, 0, MaxScars) * NcaScarWire.Size;

        /// <summary>Writes the first <see cref="MaxScars"/> of <paramref name="scars"/> and the age (clamped to 65,535
        /// steps); returns the bytes written.</summary>
        public static int Write(ReadOnlySpan<NcaScarWire> scars, int steps, Span<byte> to)
        {
            int n = Mathf.Min(scars.Length, MaxScars);
            if (to.Length < SizeOf(n)) return 0;
            to[0] = (byte)VirtualBodyKind.NcaScars;
            to[1] = (byte)n;
            BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(2), (ushort)Mathf.Clamp(steps, 0, ushort.MaxValue));
            int o = HeaderSize;
            for (int i = 0; i < n; i++)
            {
                BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(o), scars[i].Z);
                BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(o + 2), scars[i].Y);
                BinaryPrimitives.WriteUInt16LittleEndian(to.Slice(o + 4), scars[i].X);
                to[o + 6] = scars[i].R;
                o += NcaScarWire.Size;
            }
            return o;
        }

        /// <summary>Reads into <paramref name="into"/> (at least <see cref="MaxScars"/> long); returns the count, -1 when
        /// the payload is not a scar set.</summary>
        public static int Read(ReadOnlySpan<byte> from, Span<NcaScarWire> into, out int steps)
        {
            steps = 0;
            if (from.Length < HeaderSize || from[0] != (byte)VirtualBodyKind.NcaScars) return -1;
            int n = Mathf.Min(from[1], Mathf.Min(MaxScars, into.Length));
            if (from.Length < SizeOf(n)) return -1;
            steps = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(2));
            int o = HeaderSize;
            for (int i = 0; i < n; i++)
            {
                into[i] = new NcaScarWire
                {
                    Z = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(o)),
                    Y = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(o + 2)),
                    X = BinaryPrimitives.ReadUInt16LittleEndian(from.Slice(o + 4)),
                    R = from[o + 6],
                };
                o += NcaScarWire.Size;
            }
            return n;
        }
    }

    /// <summary>
    /// A client killed (a swarm member) or bit (an NCA creature) a part of a virtual body it renders. A member of a
    /// guest's swarm is not the host's member of the same slot (each peer runs its own members' motion), so the loss is
    /// named by WHERE it happened and which part (the member's element, the creature's segment); the host resolves it against its own body
    /// (<see cref="IReplicatedVirtualBody.ApplyReplicatedVirtualLoss"/>).
    /// </summary>
    public struct FaunaVirtualLoss : IEquatable<FaunaVirtualLoss>
    {
        public ushort NetId;
        /// <summary>Which part: a swarm member's element (<see cref="CosmicShore.Data.Element"/>), an NCA creature's body segment.</summary>
        public byte Part;
        /// <summary>Where, relative to the cell, quantized as a pose position (<see cref="FaunaPoseQuantizer"/>).</summary>
        public ushort X, Y, Z;
        public string Killer;

        public int SizeOf => 2 + 1 + 6 + FastBufferWriter.GetWriteSize(Killer ?? string.Empty, oneByteChars: false);

        public void Write(FastBufferWriter w)
        {
            w.WriteValueSafe(NetId);
            w.WriteValueSafe(Part);
            w.WriteValueSafe(X);
            w.WriteValueSafe(Y);
            w.WriteValueSafe(Z);
            w.WriteValueSafe(Killer ?? string.Empty);
        }

        public static FaunaVirtualLoss Read(FastBufferReader r)
        {
            var v = new FaunaVirtualLoss();
            r.ReadValueSafe(out v.NetId);
            r.ReadValueSafe(out v.Part);
            r.ReadValueSafe(out v.X);
            r.ReadValueSafe(out v.Y);
            r.ReadValueSafe(out v.Z);
            r.ReadValueSafe(out v.Killer);
            return v;
        }

        public bool Equals(FaunaVirtualLoss o) =>
            NetId == o.NetId && Part == o.Part && X == o.X && Y == o.Y && Z == o.Z &&
            (Killer ?? string.Empty) == (o.Killer ?? string.Empty);

        public override bool Equals(object obj) => obj is FaunaVirtualLoss o && Equals(o);
        public override int GetHashCode() => HashCode.Combine(NetId, Part, X, Y, Z);
    }

    /// <summary>What a toy release names: a fauna or a flora species of the catalog.</summary>
    public enum EcologyToyReleaseKind : byte
    {
        Fauna = 1,
        Flora = 2,
    }

    /// <summary>
    /// A guest's toy released life (the Spawn Matrix, the freestyle conveyor). A guest never originates a streamed
    /// species, so it asks the host, which releases it through the same toy code and the same spawn seam: the life is
    /// the host's, and reaches every peer through the stream (fauna) or the slot list (flora). 11 bytes.
    /// </summary>
    public struct EcologyToyRelease : IEquatable<EcologyToyRelease>
    {
        public const int Size = 1 + 2 + 1 + 1 + 6;

        /// <summary><see cref="Flags"/> bit: <see cref="X"/>/<see cref="Y"/>/<see cref="Z"/> name where (else the host places it).</summary>
        public const byte HasPosition = 1;
        /// <summary><see cref="Flags"/> bit: a Spawn Matrix POPULATION release (count, lineage, banded placement), not one individual.</summary>
        public const byte Population = 2;

        public EcologyToyReleaseKind Kind;
        /// <summary>The species' index in <see cref="CosmicShore.Utility.EcologySpeciesCatalog"/> (faunas or floras by <see cref="Kind"/>).</summary>
        public ushort Species;
        /// <summary>The domain the release is born in (<see cref="Domains"/>).</summary>
        public byte Domain;
        public byte Flags;
        /// <summary>Where, relative to the cell, quantized as a pose position; meaningful with <see cref="HasPosition"/>.</summary>
        public ushort X, Y, Z;

        public void Write(FastBufferWriter w)
        {
            w.WriteValueSafe((byte)Kind);
            w.WriteValueSafe(Species);
            w.WriteValueSafe(Domain);
            w.WriteValueSafe(Flags);
            w.WriteValueSafe(X);
            w.WriteValueSafe(Y);
            w.WriteValueSafe(Z);
        }

        public static EcologyToyRelease Read(FastBufferReader r)
        {
            var t = new EcologyToyRelease();
            r.ReadValueSafe(out byte kind);
            t.Kind = (EcologyToyReleaseKind)kind;
            r.ReadValueSafe(out t.Species);
            r.ReadValueSafe(out t.Domain);
            r.ReadValueSafe(out t.Flags);
            r.ReadValueSafe(out t.X);
            r.ReadValueSafe(out t.Y);
            r.ReadValueSafe(out t.Z);
            return t;
        }

        public bool Equals(EcologyToyRelease o) =>
            Kind == o.Kind && Species == o.Species && Domain == o.Domain && Flags == o.Flags && X == o.X && Y == o.Y && Z == o.Z;

        public override bool Equals(object obj) => obj is EcologyToyRelease o && Equals(o);
        public override int GetHashCode() => HashCode.Combine((byte)Kind, Species, Domain, Flags, X, Y, Z);
    }

    /// <summary>
    /// A virtual-body anchor the host can apply a client's loss to (<see cref="FaunaVirtualLoss"/>): a swarm sheds its
    /// member nearest the point, an NCA creature takes the bite there. Called on the SERVER only, by the stream.
    /// </summary>
    public interface IReplicatedVirtualBody
    {
        /// <param name="part">The <see cref="FaunaVirtualLoss.Part"/>: a swarm member's element, an NCA segment.</param>
        void ApplyReplicatedVirtualLoss(byte part, Vector3 world, string killer);
    }

    /// <summary>
    /// The pure decisions a puppet population makes against its host's census (held by VirtualBodyWireTests): how many
    /// to shed, how much stomach to fund, and when a host re-publishes.
    /// </summary>
    public static class VirtualCensusRules
    {
        /// <summary>Members a puppet holds beyond the host's census (each is shed through a proxy's sealed death).</summary>
        public static int Excess(int localLive, int hostLive) => Mathf.Max(0, localLive - hostLive);

        /// <summary>
        /// Stomach volume a puppet must bank so its core lays the members of one element it lacks: the deficit at the
        /// egg's cost, less what is already banked. Zero when it holds enough (a puppet never lays beyond the host).
        /// </summary>
        public static float Funding(int hostCount, int localCount, float eggCost, float banked) =>
            hostCount > localCount ? Mathf.Max(0f, (hostCount - localCount) * Mathf.Max(0f, eggCost) - Mathf.Max(0f, banked)) : 0f;

        /// <summary>A host re-publishes a changed census at most every <paramref name="minInterval"/> seconds; an
        /// unchanged one never.</summary>
        public static bool ShouldPublish(bool changed, float now, float lastPublishedAt, float minInterval) =>
            changed && now - lastPublishedAt >= minInterval;
    }

    /// <summary>
    /// The losses a guest dealt to its own copy of a population and reported, which the host's census does not show yet.
    /// The guest's count drops at once; the host's census follows a round trip and up to a publish interval later. Until
    /// then the guest holds fewer than the census for a reason it knows, and must not lay a member to make up for it.
    ///
    /// <para>Kept per element and for the whole body, because the census's two halves move apart (a member on its way
    /// out leaves <see cref="VirtualBodyCensus.Live"/> at once and its element's count only once its body is ready).
    /// It only ever HOLDS BACK laying, never adds a shed, and every loss lets go by itself:</para>
    /// <list type="bullet">
    /// <item>confirmed (alone, late, or several together): a census that dropped by n lets go of the oldest n;</item>
    /// <item>rejected, lost, or hidden by a birth in the same census: let go after the wait given to
    /// <see cref="Expire"/>, and the guest then lays back to the host's count. No member is lost for good.</item>
    /// </list>
    /// Pure (time is passed in); held by VirtualBodyWireTests.
    /// </summary>
    public sealed class PendingVirtualLosses
    {
        const int Elements = 4;
        // when each unconfirmed loss was reported, oldest first: one list an element, and the last for the whole body
        readonly System.Collections.Generic.List<float>[] _reportedAt =
            { new(), new(), new(), new(), new() };

        /// <summary>Losses of the whole body still waiting for the host's census.</summary>
        public int Live => _reportedAt[Elements].Count;

        /// <summary>Losses of one research element (0-3) still waiting.</summary>
        public int Of(int element) => element >= 0 && element < Elements ? _reportedAt[element].Count : 0;

        /// <summary>A member of <paramref name="element"/> died here and the host was told.</summary>
        public void Report(int element, float now)
        {
            if (element >= 0 && element < Elements) _reportedAt[element].Add(now);
            _reportedAt[Elements].Add(now);
        }

        /// <summary>The host's census moved from <paramref name="was"/> to <paramref name="now"/>.</summary>
        public void Confirm(in VirtualBodyCensus was, in VirtualBodyCensus now)
        {
            for (int e = 0; e < Elements; e++) LetGo(_reportedAt[e], was[e] - now[e]);
            LetGo(_reportedAt[Elements], was.Live - now.Live);
        }

        /// <summary>Lets go of every loss reported <paramref name="wait"/> seconds ago or more.</summary>
        public void Expire(float now, float wait)
        {
            for (int l = 0; l < _reportedAt.Length; l++)
            {
                int old = 0;
                while (old < _reportedAt[l].Count && now - _reportedAt[l][old] >= wait) old++;
                LetGo(_reportedAt[l], old);
            }
        }

        static void LetGo(System.Collections.Generic.List<float> losses, int oldest)
        {
            if (oldest > 0) losses.RemoveRange(0, Mathf.Min(oldest, losses.Count));
        }
    }
}
