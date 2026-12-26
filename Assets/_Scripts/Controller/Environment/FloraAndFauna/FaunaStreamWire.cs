using System;
using CosmicShore.Data;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    // =====================================================================================================================
    //  The fauna stream's WIRE (Docs/ECOSYSTEM_NETWORK_SYNC.md §3.1): every struct that crosses it, how each one is
    //  written and read, and the quantization of a pose. Pure data and pure functions - no NetworkBehaviour, no scene -
    //  so every struct round-trips in an edit-mode test (FaunaStreamWireTests) and the bytes per creature can be counted
    //  without a session. FaunaPopulationSync is the only caller at run time.
    //
    //  A field added to one of these structs lands in FOUR places, all in this file: the struct, its Write, its Read,
    //  and its size constant (or SizeOf) - plus the round-trip test. Anything missing reads as zero on every peer
    //  (Docs/claude/ANTI_PATTERNS.md:75), so the test compares every field.
    // =====================================================================================================================

    /// <summary>The stream's reliable event kinds (server -> clients). One byte on the wire, ahead of each event.</summary>
    public enum FaunaStreamEvent : byte
    {
        /// <summary>A creature joined the stream: its id, identity and pose (<see cref="FaunaBirth"/>).</summary>
        Birth = 1,
        /// <summary>The server's creature DIED: every peer runs its own wither in this style (<see cref="FaunaDeath"/>).</summary>
        Death = 2,
        /// <summary>The server's creature was removed WITHOUT dying (a teardown): the puppet goes with it.</summary>
        Remove = 3,
        /// <summary>A per-creature extra-state payload changed (<see cref="FaunaExtraState"/>).</summary>
        Extra = 4,
        /// <summary>A body prism was lost (<see cref="FaunaPrismLoss"/>), so a creature that survives a hit looks the same.</summary>
        PrismLoss = 5,
        /// <summary>Drop every puppet: a full snapshot follows (a (re)subscribe).</summary>
        Reset = 6,
    }

    /// <summary>The stream's requests (client -> server). One byte on the wire, ahead of each request.</summary>
    public enum FaunaStreamRequest : byte
    {
        /// <summary>The client's cell is ready: send it a full snapshot, then every event and pose after it.</summary>
        Subscribe = 1,
        /// <summary>The client shot a body prism (<see cref="FaunaPrismLoss"/>); the server decides what it did.</summary>
        PrismLoss = 2,
        /// <summary>S5: the client killed or bit a member of a virtual body (<see cref="FaunaVirtualLoss"/>).</summary>
        VirtualLoss = 3,
        /// <summary>S5: a guest's toy released life (<see cref="EcologyToyRelease"/>); the host releases it.</summary>
        ToyRelease = 4,
    }

    /// <summary>
    /// Per-creature extra-state CHANNELS: a small byte payload per creature with its own reliable event, kept by the
    /// server per creature so a late joiner gets the latest of each. One byte on the wire. Values are claimed numbers:
    /// never renumber, never reuse (an old build reads an unknown channel as "ignore").
    /// </summary>
    public enum FaunaExtraChannel : byte
    {
        /// <summary>The leash's mark: <see cref="FaunaNetworkSync.PackLeashMark"/>, 4 bytes (0 = wild).</summary>
        LeashMark = 1,
        /// <summary>A stolen creature's domain (<see cref="Fauna.StealInto"/>): 1 byte.</summary>
        StolenDomain = 2,
        /// <summary>The body was shielded (<see cref="Fauna.ShieldBody"/>): 0 bytes; its presence is the state.</summary>
        ShieldBody = 3,
        /// <summary>Its heart passed on (<see cref="Fauna.PassHeartOn"/>: into the colony it merged into, the member that
        /// took it in, the species it became): 0 bytes. The death that follows frees no crystal on any peer.</summary>
        HeartPassedOn = 4,
        /// <summary>A shapeshifter's form (<see cref="ShapeshifterFormState"/>, S4).</summary>
        ShapeshifterForm = 16,
        /// <summary>A colony's topology (<see cref="KaijuTopologyState"/>, <see cref="WormTopologyState"/>; S4).</summary>
        ColonyTopology = 17,
        /// <summary>A virtual-body fauna's state (S5): a swarm's census (<see cref="VirtualBodyCensus"/>), an NCA
        /// creature's open wounds (<see cref="NcaScarSet"/>). The payload's first byte names which.</summary>
        VirtualBody = 18,
        /// <summary>The crystals a free shapeshifter minted and still carries (<see cref="ShapeshifterMintedWire"/>,
        /// protocol 59): a puppet's death frees them as lime, as the host's does.</summary>
        ShapeshifterMinted = 19,
    }

    /// <summary>
    /// Everything a peer needs to rebuild ONE individual: the species (an index into
    /// <see cref="CosmicShore.Utility.EcologySpeciesCatalog"/>), which palette sibling supplied its tuning, its element
    /// and its domain. A lifeform is its species and its element (Docs/ECOSYSTEM.md §40), and the element states the
    /// body scale and the heart, so nothing here is cosmetic.
    /// </summary>
    public struct FaunaIdentity : IEquatable<FaunaIdentity>
    {
        public const int Size = 2 + 1 + 1 + 1;

        /// <summary>Index into the species catalog's faunas; <see cref="CosmicShore.Utility.EcologySpeciesCatalog.None"/> = unlisted.</summary>
        public ushort Species;
        /// <summary>Index into that config's <c>ElementPalette</c>; -1 = the config's own Variant.</summary>
        public sbyte PaletteIndex;
        public byte Element;
        public byte Domain;

        public void Write(FastBufferWriter w)
        {
            w.WriteValueSafe(Species);
            w.WriteValueSafe(PaletteIndex);
            w.WriteValueSafe(Element);
            w.WriteValueSafe(Domain);
        }

        public static FaunaIdentity Read(FastBufferReader r)
        {
            var id = new FaunaIdentity();
            r.ReadValueSafe(out id.Species);
            r.ReadValueSafe(out id.PaletteIndex);
            r.ReadValueSafe(out id.Element);
            r.ReadValueSafe(out id.Domain);
            return id;
        }

        public bool Equals(FaunaIdentity o) =>
            Species == o.Species && PaletteIndex == o.PaletteIndex && Element == o.Element && Domain == o.Domain;

        public override bool Equals(object obj) => obj is FaunaIdentity o && Equals(o);
        public override int GetHashCode() => (Species << 16) ^ (PaletteIndex << 12) ^ (Element << 8) ^ Domain;
    }

    /// <summary>A quantized pose: position relative to the cell in three 16-bit steps, rotation in 32 bits.</summary>
    public struct FaunaQuantizedPose : IEquatable<FaunaQuantizedPose>
    {
        public const int Size = 2 * 3 + 4;

        public ushort X, Y, Z;
        public uint Rotation;

        public void Write(FastBufferWriter w)
        {
            w.WriteValueSafe(X);
            w.WriteValueSafe(Y);
            w.WriteValueSafe(Z);
            w.WriteValueSafe(Rotation);
        }

        public static FaunaQuantizedPose Read(FastBufferReader r)
        {
            var p = new FaunaQuantizedPose();
            r.ReadValueSafe(out p.X);
            r.ReadValueSafe(out p.Y);
            r.ReadValueSafe(out p.Z);
            r.ReadValueSafe(out p.Rotation);
            return p;
        }

        public bool Equals(FaunaQuantizedPose o) => X == o.X && Y == o.Y && Z == o.Z && Rotation == o.Rotation;
        public override bool Equals(object obj) => obj is FaunaQuantizedPose o && Equals(o);
        public override int GetHashCode() => (X * 73856093) ^ (Y * 19349663) ^ (Z * 83492791) ^ (int)Rotation;
    }

    /// <summary>A creature joined the stream. Carries the server time so a stale pose of a recycled id is refused.</summary>
    public struct FaunaBirth : IEquatable<FaunaBirth>
    {
        public const int Size = 2 + FaunaIdentity.Size + FaunaQuantizedPose.Size + 4;

        public ushort NetId;
        public FaunaIdentity Identity;
        public FaunaQuantizedPose Pose;
        public float ServerTime;

        public void Write(FastBufferWriter w)
        {
            w.WriteValueSafe(NetId);
            Identity.Write(w);
            Pose.Write(w);
            w.WriteValueSafe(ServerTime);
        }

        public static FaunaBirth Read(FastBufferReader r)
        {
            var b = new FaunaBirth();
            r.ReadValueSafe(out b.NetId);
            b.Identity = FaunaIdentity.Read(r);
            b.Pose = FaunaQuantizedPose.Read(r);
            r.ReadValueSafe(out b.ServerTime);
            return b;
        }

        public bool Equals(FaunaBirth o) =>
            NetId == o.NetId && Identity.Equals(o.Identity) && Pose.Equals(o.Pose) && ServerTime.Equals(o.ServerTime);
    }

    /// <summary>The server's creature died; the style IS the animation (Docs/ECOSYSTEM.md §26).</summary>
    public struct FaunaDeath : IEquatable<FaunaDeath>
    {
        public const int Size = 2 + 1;

        public ushort NetId;
        public byte Style;

        public void Write(FastBufferWriter w)
        {
            w.WriteValueSafe(NetId);
            w.WriteValueSafe(Style);
        }

        public static FaunaDeath Read(FastBufferReader r)
        {
            var d = new FaunaDeath();
            r.ReadValueSafe(out d.NetId);
            r.ReadValueSafe(out d.Style);
            return d;
        }

        public bool Equals(FaunaDeath o) => NetId == o.NetId && Style == o.Style;
    }

    /// <summary>One body prism lost: the creature's net id and the prism's index in <c>Fauna.BodyPrisms</c>.</summary>
    public struct FaunaPrismLoss : IEquatable<FaunaPrismLoss>
    {
        public ushort NetId;
        public ushort PrismIndex;
        public string Killer;

        public int SizeOf => 2 + 2 + FastBufferWriter.GetWriteSize(Killer ?? string.Empty, oneByteChars: false);

        public void Write(FastBufferWriter w)
        {
            w.WriteValueSafe(NetId);
            w.WriteValueSafe(PrismIndex);
            w.WriteValueSafe(Killer ?? string.Empty);
        }

        public static FaunaPrismLoss Read(FastBufferReader r)
        {
            var p = new FaunaPrismLoss();
            r.ReadValueSafe(out p.NetId);
            r.ReadValueSafe(out p.PrismIndex);
            r.ReadValueSafe(out p.Killer);
            return p;
        }

        public bool Equals(FaunaPrismLoss o) =>
            NetId == o.NetId && PrismIndex == o.PrismIndex && (Killer ?? string.Empty) == (o.Killer ?? string.Empty);
    }

    /// <summary>A per-creature extra-state payload on one channel (<see cref="FaunaExtraChannel"/>).</summary>
    public struct FaunaExtraState
    {
        /// <summary>The largest payload a channel may carry. A colony topology that needs more splits across channels.</summary>
        public const int MaxPayload = 255;

        public ushort NetId;
        public FaunaExtraChannel Channel;
        public byte[] Payload;

        public int SizeOf => 2 + 1 + 1 + (Payload?.Length ?? 0);

        public void Write(FastBufferWriter w)
        {
            int n = Payload?.Length ?? 0;
            if (n > MaxPayload) throw new ArgumentOutOfRangeException(nameof(Payload), $"{n} bytes > {MaxPayload}");
            w.WriteValueSafe(NetId);
            w.WriteValueSafe((byte)Channel);
            w.WriteValueSafe((byte)n);
            if (n > 0) w.WriteBytesSafe(Payload, n);
        }

        public static FaunaExtraState Read(FastBufferReader r)
        {
            var e = new FaunaExtraState();
            r.ReadValueSafe(out e.NetId);
            r.ReadValueSafe(out byte channel);
            e.Channel = (FaunaExtraChannel)channel;
            r.ReadValueSafe(out byte n);
            e.Payload = new byte[n];
            if (n > 0) r.ReadBytesSafe(ref e.Payload, n);
            return e;
        }
    }

    /// <summary>One creature's pose in a batch: its net id and its quantized pose (12 bytes).</summary>
    public struct FaunaPoseRecord : IEquatable<FaunaPoseRecord>
    {
        public const int Size = 2 + FaunaQuantizedPose.Size;

        public ushort NetId;
        public FaunaQuantizedPose Pose;

        public void Write(FastBufferWriter w)
        {
            w.WriteValueSafe(NetId);
            Pose.Write(w);
        }

        public static FaunaPoseRecord Read(FastBufferReader r)
        {
            var p = new FaunaPoseRecord();
            r.ReadValueSafe(out p.NetId);
            p.Pose = FaunaQuantizedPose.Read(r);
            return p;
        }

        public bool Equals(FaunaPoseRecord o) => NetId == o.NetId && Pose.Equals(o.Pose);
    }

    /// <summary>A pose batch's header: the server time the poses were taken at, and how many records follow.</summary>
    public struct FaunaPoseBatchHeader : IEquatable<FaunaPoseBatchHeader>
    {
        public const int Size = 4 + 2;

        public float ServerTime;
        public ushort Count;

        public void Write(FastBufferWriter w)
        {
            w.WriteValueSafe(ServerTime);
            w.WriteValueSafe(Count);
        }

        public static FaunaPoseBatchHeader Read(FastBufferReader r)
        {
            var h = new FaunaPoseBatchHeader();
            r.ReadValueSafe(out h.ServerTime);
            r.ReadValueSafe(out h.Count);
            return h;
        }

        public bool Equals(FaunaPoseBatchHeader o) => ServerTime.Equals(o.ServerTime) && Count == o.Count;
    }

    /// <summary>
    /// Pose quantization. Position: relative to the cell's centre, each axis in 16 bits over
    /// [-<c>extent</c>, +<c>extent</c>], so the worst error is <c>extent / 65535</c> per axis (0.0625 u at the shipped
    /// 4096). Rotation: "smallest three" - the largest component is dropped (2 bits name it) and the other three, each
    /// within ±1/√2, take 10 bits each, so the worst error per component is (√2 / 1023) / 2 ≈ 0.00069: about a
    /// seventh of a degree of arc at worst (held by FaunaStreamWireTests).
    /// </summary>
    public static class FaunaPoseQuantizer
    {
        const float InvSqrt2 = 0.70710678f;
        const int RotBits = 10;
        const int RotMax = (1 << RotBits) - 1;

        /// <summary>The worst position error per axis for <paramref name="extent"/> (half a step).</summary>
        public static float PositionErrorBound(float extent) => extent / 65535f;

        /// <summary>The worst error per quaternion component (half a step of the 10-bit range ±1/√2).</summary>
        public static float RotationComponentErrorBound => InvSqrt2 / RotMax;

        public static ushort QuantizeAxis(float value, float extent)
        {
            float t = Mathf.Clamp01((value + extent) / (2f * extent));
            return (ushort)Mathf.FloorToInt(t * 65535f + 0.5f);
        }

        public static float DequantizeAxis(ushort q, float extent) => q / 65535f * (2f * extent) - extent;

        /// <summary>True when <paramref name="local"/> lies inside the quantizable cube (a pose outside is clamped).</summary>
        public static bool InRange(Vector3 local, float extent) =>
            Mathf.Abs(local.x) <= extent && Mathf.Abs(local.y) <= extent && Mathf.Abs(local.z) <= extent;

        public static FaunaQuantizedPose Quantize(Vector3 local, Quaternion rotation, float extent) => new()
        {
            X = QuantizeAxis(local.x, extent),
            Y = QuantizeAxis(local.y, extent),
            Z = QuantizeAxis(local.z, extent),
            Rotation = PackRotation(rotation),
        };

        public static Vector3 DequantizePosition(FaunaQuantizedPose q, float extent) =>
            new(DequantizeAxis(q.X, extent), DequantizeAxis(q.Y, extent), DequantizeAxis(q.Z, extent));

        public static uint PackRotation(Quaternion q)
        {
            float mag = Mathf.Sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w);
            if (mag < 1e-6f || float.IsNaN(mag)) q = Quaternion.identity;
            else { q.x /= mag; q.y /= mag; q.z /= mag; q.w /= mag; }

            float ax = Mathf.Abs(q.x), ay = Mathf.Abs(q.y), az = Mathf.Abs(q.z), aw = Mathf.Abs(q.w);
            int largest = 0;
            float max = ax;
            if (ay > max) { largest = 1; max = ay; }
            if (az > max) { largest = 2; max = az; }
            if (aw > max) { largest = 3; }

            // q and -q are one rotation: make the dropped component positive so it can be rebuilt as +sqrt(...).
            float sign = Component(q, largest) < 0f ? -1f : 1f;
            uint packed = (uint)largest << 30;
            int shift = 20;
            for (int i = 0; i < 4; i++)
            {
                if (i == largest) continue;
                float c = Component(q, i) * sign;
                float t = Mathf.Clamp01((c + InvSqrt2) / (2f * InvSqrt2));
                packed |= (uint)Mathf.FloorToInt(t * RotMax + 0.5f) << shift;
                shift -= RotBits;
            }
            return packed;
        }

        public static Quaternion UnpackRotation(uint packed)
        {
            int largest = (int)(packed >> 30);
            Span<float> c = stackalloc float[4];
            int shift = 20;
            float sum = 0f;
            for (int i = 0; i < 4; i++)
            {
                if (i == largest) continue;
                uint q = (packed >> shift) & RotMax;
                float v = q / (float)RotMax * (2f * InvSqrt2) - InvSqrt2;
                c[i] = v;
                sum += v * v;
                shift -= RotBits;
            }
            c[largest] = Mathf.Sqrt(Mathf.Max(0f, 1f - sum));
            var result = new Quaternion(c[0], c[1], c[2], c[3]);
            return Quaternion.Normalize(result);
        }

        static float Component(Quaternion q, int i) => i switch { 0 => q.x, 1 => q.y, 2 => q.z, _ => q.w };
    }

    /// <summary>
    /// A puppet's last few poses, sampled at a render time behind the newest so the puppet glides between snapshots
    /// instead of stepping at the pose rate. Out-of-order or stale samples (an unreliable batch overtaken by a later
    /// one, a pose of a recycled id older than the birth) are refused. Past the newest sample it extrapolates along the
    /// last segment for at most <see cref="MaxExtrapolationSeconds"/>, then holds.
    /// </summary>
    public struct FaunaPoseBuffer
    {
        public const float MaxExtrapolationSeconds = 0.5f;

        // The newest three samples, oldest first: [0] older, [1] old, [2] newest. Count says how many are real.
        float _t0, _t1, _t2;
        Vector3 _p0, _p1, _p2;
        Quaternion _r0, _r1, _r2;
        int _count;
        float _floor;

        public int Count => _count;
        public float NewestTime => _count > 0 ? _t2 : float.NegativeInfinity;

        /// <summary>Start over at a birth: one sample, and nothing older than <paramref name="time"/> is ever taken.</summary>
        public void Reset(float time, Vector3 position, Quaternion rotation)
        {
            _count = 0;
            _floor = time;
            Push(time, position, rotation);
        }

        /// <summary>Add a sample. False (and ignored) when it is not newer than the newest one or the birth.</summary>
        public bool Push(float time, Vector3 position, Quaternion rotation)
        {
            if (time < _floor) return false;
            if (_count > 0 && time <= _t2) return false;
            _t0 = _t1; _p0 = _p1; _r0 = _r1;
            _t1 = _t2; _p1 = _p2; _r1 = _r2;
            _t2 = time; _p2 = position; _r2 = rotation;
            if (_count < 3) _count++;
            return true;
        }

        /// <summary>The pose at <paramref name="time"/>. False when there is no sample yet.</summary>
        public bool Sample(float time, out Vector3 position, out Quaternion rotation)
        {
            position = default;
            rotation = Quaternion.identity;
            if (_count == 0) return false;
            if (_count == 1 || time >= _t2)
            {
                if (_count == 1)
                {
                    position = _p2;
                    rotation = _r2;
                    return true;
                }
                // Extrapolate along the newest segment, capped, then hold.
                float span = _t2 - _t1;
                float ahead = Mathf.Min(time - _t2, MaxExtrapolationSeconds);
                float k = span > 1e-5f ? ahead / span : 0f;
                position = _p2 + (_p2 - _p1) * k;
                rotation = _r2;
                return true;
            }
            if (_count == 3 && time < _t1)
            {
                if (time <= _t0) { position = _p0; rotation = _r0; return true; }
                float u = (time - _t0) / Mathf.Max(1e-5f, _t1 - _t0);
                position = Vector3.LerpUnclamped(_p0, _p1, u);
                rotation = Quaternion.Slerp(_r0, _r1, u);
                return true;
            }
            if (time <= _t1) { position = _p1; rotation = _r1; return true; }
            float s = (time - _t1) / Mathf.Max(1e-5f, _t2 - _t1);
            position = Vector3.LerpUnclamped(_p1, _p2, s);
            rotation = Quaternion.Slerp(_r1, _r2, s);
            return true;
        }
    }
}
