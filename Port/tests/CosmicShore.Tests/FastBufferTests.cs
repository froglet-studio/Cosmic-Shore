using System;
using CosmicShore.Engine.Collections;
using CosmicShore.Engine.Networking;

namespace CosmicShore.Tests;

/// <summary>
/// The parts of Netcode's FastBufferWriter / FastBufferReader contract the game leans on (the fauna stream,
/// 2026-12-13): a copied struct shares its buffer and position, every unmanaged value keeps its own width, a
/// fixed-size writer refuses to overflow, and a read past the end throws instead of returning zeros.
/// </summary>
public class FastBufferTests
{
    static void WriteThree(FastBufferWriter w) { w.WriteValueSafe((ushort)7); w.WriteValueSafe((sbyte)-3); w.WriteValueSafe(9u); }
    static ushort ReadUShort(FastBufferReader r) { r.ReadValueSafe(out ushort v); return v; }

    [Fact]
    public void ACopiedWriter_WritesIntoTheSameBuffer_AtEachValuesOwnWidth()
    {
        var w = new FastBufferWriter(64, Allocator.Temp);
        WriteThree(w);                       // by value, as the game's Write(FastBufferWriter) methods take it
        Assert.Equal(2 + 1 + 4, w.Length);   // not 4 + 4 + 4: a ushort is not widened to an int
    }

    [Fact]
    public void ACopiedReader_AdvancesTheCallersPosition()
    {
        var w = new FastBufferWriter(64, Allocator.Temp);
        w.WriteValueSafe((ushort)11); w.WriteValueSafe((ushort)22);
        var r = new FastBufferReader(w.ToArray());
        Assert.Equal(11, ReadUShort(r));     // by value
        Assert.Equal(22, ReadUShort(r));     // the second read sees the first one's advance
        Assert.Equal(r.Length, r.Position);
    }

    [Fact]
    public void AFixedSizeWriter_Overflows_AndAGrowableOneStopsAtItsMax()
    {
        var fixedSize = new FastBufferWriter(4, Allocator.Temp);
        fixedSize.WriteValueSafe(1);
        Assert.Throws<OverflowException>(() => fixedSize.WriteValueSafe((byte)1));
        var growable = new FastBufferWriter(4, Allocator.Temp, 8);
        growable.WriteValueSafe(1); growable.WriteValueSafe(2);
        Assert.False(growable.TryBeginWrite(1));
        Assert.Throws<OverflowException>(() => growable.WriteValueSafe((byte)1));
    }

    struct Pair : INetworkSerializable
    {
        public ushort A; public float B;
        public void NetworkSerialize<T>(BufferSerializer<T> serializer) where T : IReaderWriter
        {
            serializer.SerializeValue(ref A);
            serializer.SerializeValue(ref B);
        }
    }

    [Fact]
    public void ANetworkSerializable_RoundTripsThroughItsOwnSerialize()
    {
        var w = new FastBufferWriter(16, Allocator.Temp);
        w.WriteNetworkSerializable(new Pair { A = 513, B = 2.5f });
        Assert.Equal(2 + 4, w.Length);
        var r = new FastBufferReader(w, Allocator.Temp);
        r.ReadNetworkSerializable(out Pair got);
        Assert.Equal((ushort)513, got.A);
        Assert.Equal(2.5f, got.B);
    }

    [Fact]
    public void ReadingPastTheEnd_Throws()
    {
        var r = new FastBufferReader(new byte[] { 1, 2 });
        r.ReadValueSafe(out ushort _);
        Assert.Throws<OverflowException>(() => r.ReadValueSafe(out byte _));
    }

    [Fact]
    public void Strings_Bytes_AndTruncate_RoundTrip_AndGetWriteSizeMatchesWhatIsWritten()
    {
        var w = new FastBufferWriter(256, Allocator.Temp);
        w.WriteValueSafe("héllo");
        Assert.Equal(FastBufferWriter.GetWriteSize("héllo"), w.Length);
        int mark = w.Length;
        w.WriteBytesSafe(new byte[] { 9, 8, 7, 6 }, 3);
        Assert.Equal(mark + 3, w.Length);
        var r = new FastBufferReader(w.ToArray());
        r.ReadValueSafe(out string s);
        var got = new byte[3];
        r.ReadBytesSafe(ref got, 3);
        Assert.Equal("héllo", s);
        Assert.Equal(new byte[] { 9, 8, 7 }, got);
        w.Truncate(mark);
        Assert.Equal(mark, w.Length);
        w.Truncate(0);
        Assert.Equal(0, w.Length);
    }
}
