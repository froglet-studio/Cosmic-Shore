// Stand-ins for the slice of Unity.Netcode the ecology sync's real sources touch, over an IN-MEMORY network the
// harness controls (SimNet): reliable lanes keep their order and arrive late, the unreliable lane loses, delays and
// reorders. Written from the public API's documented behaviour; nothing is copied from the Netcode package.
using System;
using System.Collections.Generic;
using System.Reflection;
using System.Text;
using UnityEngine;

namespace Unity.Collections
{
    public enum Allocator { Temp, TempJob, Persistent }
}

namespace Unity.Netcode
{
    public enum NetworkDelivery { Unreliable, UnreliableSequenced, Reliable, ReliableSequenced, ReliableFragmentedSequenced }

    public interface IReaderWriter { }
    public interface INetworkSerializable { void NetworkSerialize<T>(BufferSerializer<T> serializer) where T : IReaderWriter; }
    public struct BufferSerializerReader : IReaderWriter { }
    public struct BufferSerializerWriter : IReaderWriter { }

    sealed class Buf { public byte[] Data; public int Length; public int Max; public bool Disposed; }

    public struct FastBufferWriter : IDisposable
    {
        public struct ForNetworkSerializable { }
        internal Buf B;
        public FastBufferWriter(int size, Unity.Collections.Allocator allocator, int maxSize = -1)
        {
            B = new Buf { Data = new byte[Math.Max(1, size)], Max = maxSize < 0 ? size : maxSize };
        }
        public int Length => B.Length;
        public int Capacity => B.Data.Length;
        public int MaxCapacity => B.Max;
        public bool IsInitialized => B != null && !B.Disposed;
        public void Truncate(int length = 0) { Check(); B.Length = Math.Min(B.Length, length); }
        public void Dispose() { if (B != null) B.Disposed = true; }
        public byte[] ToArray() { var a = new byte[B.Length]; Array.Copy(B.Data, a, B.Length); return a; }

        void Check() { if (B == null || B.Disposed) throw new ObjectDisposedException("FastBufferWriter", "the writer was used after Dispose (or never allocated)"); }
        Span<byte> Take(int n)
        {
            Check();
            if (B.Length + n > B.Max) throw new OverflowException("Writing past the end of the buffer");
            if (B.Length + n > B.Data.Length) Array.Resize(ref B.Data, Math.Min(B.Max, Math.Max(B.Data.Length * 2, B.Length + n)));
            var s = B.Data.AsSpan(B.Length, n);
            B.Length += n;
            return s;
        }
        public void WriteValueSafe(byte v) => Take(1)[0] = v;
        public void WriteValueSafe(sbyte v) => Take(1)[0] = (byte)v;
        public void WriteValueSafe(bool v) => Take(1)[0] = (byte)(v ? 1 : 0);
        public void WriteValueSafe(short v) => BitConverter.TryWriteBytes(Take(2), v);
        public void WriteValueSafe(ushort v) => BitConverter.TryWriteBytes(Take(2), v);
        public void WriteValueSafe(int v) => BitConverter.TryWriteBytes(Take(4), v);
        public void WriteValueSafe(uint v) => BitConverter.TryWriteBytes(Take(4), v);
        public void WriteValueSafe(long v) => BitConverter.TryWriteBytes(Take(8), v);
        public void WriteValueSafe(ulong v) => BitConverter.TryWriteBytes(Take(8), v);
        public void WriteValueSafe(float v) => BitConverter.TryWriteBytes(Take(4), v);
        public void WriteValueSafe(string s, bool oneByteChars = false)
        {
            s ??= string.Empty;
            WriteValueSafe((uint)s.Length);
            if (oneByteChars) foreach (char c in s) WriteValueSafe((byte)c);
            else foreach (char c in s) WriteValueSafe((ushort)c);
        }
        public void WriteBytesSafe(byte[] bytes, int size = -1, int offset = 0)
        {
            if (size < 0) size = bytes.Length;
            bytes.AsSpan(offset, size).CopyTo(Take(size));
        }
        public void WriteValueSafe<T>(in T value, ForNetworkSerializable unused = default) where T : INetworkSerializable
        {
            var copy = value;
            copy.NetworkSerialize(new BufferSerializer<BufferSerializerWriter>(this));
        }
        public void WriteNetworkSerializable<T>(in T value) where T : INetworkSerializable => WriteValueSafe(value);
        public static int GetWriteSize(string s, bool oneByteChars = false) => 4 + (s ?? string.Empty).Length * (oneByteChars ? 1 : 2);
    }

    /// <summary>A handle, as Netcode's is: a copy of the struct reads on from the same position (the wire's static
    /// Read methods take the reader by value and the caller's position still moves).</summary>
    public struct FastBufferReader : IDisposable
    {
        sealed class State { public byte[] Data; public int Pos, Len; }
        readonly State _s;
        public FastBufferReader(FastBufferWriter writer, Unity.Collections.Allocator allocator, int length = -1, int offset = 0)
            : this(writer.ToArray(), allocator, length, offset) { }
        public FastBufferReader(byte[] data, Unity.Collections.Allocator allocator, int length = -1, int offset = 0)
        {
            _s = new State { Data = data, Pos = offset, Len = length < 0 ? data.Length : Math.Min(data.Length, offset + length) };
        }
        public int Position => _s.Pos;
        public int Length => _s.Len;
        public void Dispose() { }
        ReadOnlySpan<byte> Take(int n)
        {
            if (n < 0 || _s.Pos + n > _s.Len) throw new OverflowException("Reading past the end of the buffer");
            var span = _s.Data.AsSpan(_s.Pos, n);
            _s.Pos += n;
            return span;
        }
        public void ReadValueSafe(out byte v) => v = Take(1)[0];
        public void ReadValueSafe(out sbyte v) => v = (sbyte)Take(1)[0];
        public void ReadValueSafe(out bool v) => v = Take(1)[0] != 0;
        public void ReadValueSafe(out short v) => v = BitConverter.ToInt16(Take(2));
        public void ReadValueSafe(out ushort v) => v = BitConverter.ToUInt16(Take(2));
        public void ReadValueSafe(out int v) => v = BitConverter.ToInt32(Take(4));
        public void ReadValueSafe(out uint v) => v = BitConverter.ToUInt32(Take(4));
        public void ReadValueSafe(out long v) => v = BitConverter.ToInt64(Take(8));
        public void ReadValueSafe(out ulong v) => v = BitConverter.ToUInt64(Take(8));
        public void ReadValueSafe(out float v) => v = BitConverter.ToSingle(Take(4));
        public void ReadValueSafe(out string s, bool oneByteChars = false)
        {
            ReadValueSafe(out uint n);
            // The length is the peer's word: a string longer than what is left of the message is refused, not allocated.
            if (n > (uint)(_s.Len - _s.Pos)) throw new OverflowException("Reading past the end of the buffer");
            var sb = new StringBuilder((int)n);
            for (uint i = 0; i < n; i++)
            {
                if (oneByteChars) { ReadValueSafe(out byte b); sb.Append((char)b); }
                else { ReadValueSafe(out ushort c); sb.Append((char)c); }
            }
            s = sb.ToString();
        }
        public void ReadBytesSafe(ref byte[] bytes, int size, int offset = 0) => Take(size).CopyTo(bytes.AsSpan(offset, size));
        public void ReadValueSafe<T>(out T value, FastBufferWriter.ForNetworkSerializable unused = default) where T : INetworkSerializable, new()
        {
            value = new T();
            value.NetworkSerialize(new BufferSerializer<BufferSerializerReader>(this));
        }
        public void ReadNetworkSerializable<T>(out T value) where T : INetworkSerializable, new() => ReadValueSafe(out value);
    }

    public struct BufferSerializer<TReaderWriter> where TReaderWriter : IReaderWriter
    {
        FastBufferWriter _w; FastBufferReader _r;
        public bool IsWriter { get; }
        public bool IsReader => !IsWriter;
        internal BufferSerializer(FastBufferWriter w) { _w = w; _r = default; IsWriter = true; }
        internal BufferSerializer(FastBufferReader r) { _w = default; _r = r; IsWriter = false; }
        public void SerializeValue(ref byte v) { if (IsWriter) _w.WriteValueSafe(v); else _r.ReadValueSafe(out v); }
        public void SerializeValue(ref sbyte v) { if (IsWriter) _w.WriteValueSafe(v); else _r.ReadValueSafe(out v); }
        public void SerializeValue(ref bool v) { if (IsWriter) _w.WriteValueSafe(v); else _r.ReadValueSafe(out v); }
        public void SerializeValue(ref short v) { if (IsWriter) _w.WriteValueSafe(v); else _r.ReadValueSafe(out v); }
        public void SerializeValue(ref ushort v) { if (IsWriter) _w.WriteValueSafe(v); else _r.ReadValueSafe(out v); }
        public void SerializeValue(ref int v) { if (IsWriter) _w.WriteValueSafe(v); else _r.ReadValueSafe(out v); }
        public void SerializeValue(ref uint v) { if (IsWriter) _w.WriteValueSafe(v); else _r.ReadValueSafe(out v); }
        public void SerializeValue(ref ulong v) { if (IsWriter) _w.WriteValueSafe(v); else _r.ReadValueSafe(out v); }
        public void SerializeValue(ref float v) { if (IsWriter) _w.WriteValueSafe(v); else _r.ReadValueSafe(out v); }
    }

    public struct NetworkTime { public double Time; }

    public delegate void HandleNamedMessageDelegate(ulong senderClientId, FastBufferReader messagePayload);

    public sealed class CustomMessagingManager
    {
        readonly NetworkManager _nm;
        internal readonly Dictionary<string, HandleNamedMessageDelegate> Handlers = new();
        internal CustomMessagingManager(NetworkManager nm) { _nm = nm; }
        public void RegisterNamedMessageHandler(string name, HandleNamedMessageDelegate handler) => Handlers[name] = handler;
        public void UnregisterNamedMessageHandler(string name) => Handlers.Remove(name);
        public void SendNamedMessage(string name, ulong clientId, FastBufferWriter writer, NetworkDelivery delivery = NetworkDelivery.ReliableSequenced)
            => _nm.Net.SendNamed(_nm, clientId, name, writer.ToArray(), delivery);
        public void SendNamedMessage(string name, IReadOnlyList<ulong> clientIds, FastBufferWriter writer, NetworkDelivery delivery = NetworkDelivery.ReliableSequenced)
        {
            var bytes = writer.ToArray();
            for (int i = 0; i < clientIds.Count; i++) _nm.Net.SendNamed(_nm, clientIds[i], name, bytes, delivery);
        }
    }

    /// <summary>What the harness's network implements (Sim/SimNet.cs).</summary>
    public interface ISimNet
    {
        void SendNamed(NetworkManager from, ulong toClientId, string name, byte[] payload, NetworkDelivery delivery);
        double ServerTimeFor(NetworkManager peer);
    }

    public class NetworkManager : MonoBehaviour
    {
        public const ulong ServerClientId = 0;
        /// <summary>The peer whose code is running NOW. The harness sets it before it runs anything of a peer's (one
        /// process holds every peer, as MPPM's virtual players share one).</summary>
        public static NetworkManager Singleton;
        public bool IsListening, IsServer, IsClient;
        public bool IsHost => IsServer && IsClient;
        public ulong LocalClientId;
        public ISimNet Net;
        public CustomMessagingManager CustomMessagingManager { get; private set; }
        public event Action<ulong> OnClientDisconnectCallback;
        public NetworkTime ServerTime => new() { Time = Net != null ? Net.ServerTimeFor(this) : 0.0 };
        public NetworkManager() { CustomMessagingManager = new CustomMessagingManager(this); }
        public void RaiseClientDisconnected(ulong id) => OnClientDisconnectCallback?.Invoke(id);
        public void StopListening() { IsListening = false; CustomMessagingManager = null; }
        public void StartListening(bool server) { IsListening = true; IsServer = server; IsClient = true; CustomMessagingManager = new CustomMessagingManager(this); }
    }

    public class NetworkObject : MonoBehaviour
    {
        public bool IsSpawned;
        public ulong NetworkObjectId;
    }

    public class ServerRpcAttribute : Attribute { public bool RequireOwnership = true; }
    public struct ServerRpcReceiveParams { public ulong SenderClientId; }
    public struct ServerRpcParams { public ServerRpcReceiveParams Receive; }

    public abstract class NetworkVariableBase
    {
        internal bool Dirty;
        internal abstract void WriteFull(FastBufferWriter w);
        internal abstract void ReadFull(ref FastBufferReader r, bool raise);
        internal virtual void WriteDelta(FastBufferWriter w) => WriteFull(w);
        internal virtual void ReadDelta(ref FastBufferReader r) => ReadFull(ref r, raise: true);
        internal virtual void ClearDirty() => Dirty = false;
    }

    static class ValueCodec<T>
    {
        public static void Write(FastBufferWriter w, T v)
        {
            switch (v)
            {
                case INetworkSerializable s: s.NetworkSerialize(new BufferSerializer<BufferSerializerWriter>(w)); break;
                case int i: w.WriteValueSafe(i); break;
                case bool b: w.WriteValueSafe(b); break;
                case float f: w.WriteValueSafe(f); break;
                default:
                    if (typeof(T).IsEnum) w.WriteValueSafe(Convert.ToInt32(v));
                    else throw new NotSupportedException(typeof(T).Name);
                    break;
            }
        }
        public static T Read(ref FastBufferReader r)
        {
            if (typeof(INetworkSerializable).IsAssignableFrom(typeof(T)))
            {
                object boxed = Activator.CreateInstance<T>();
                ((INetworkSerializable)boxed).NetworkSerialize(new BufferSerializer<BufferSerializerReader>(r));
                return (T)boxed;
            }
            if (typeof(T) == typeof(int)) { r.ReadValueSafe(out int i); return (T)(object)i; }
            if (typeof(T) == typeof(bool)) { r.ReadValueSafe(out bool b); return (T)(object)b; }
            if (typeof(T) == typeof(float)) { r.ReadValueSafe(out float f); return (T)(object)f; }
            if (typeof(T).IsEnum) { r.ReadValueSafe(out int e); return (T)Enum.ToObject(typeof(T), e); }
            throw new NotSupportedException(typeof(T).Name);
        }
    }

    public class NetworkVariable<T> : NetworkVariableBase
    {
        public delegate void OnValueChangedDelegate(T previousValue, T newValue);
        public OnValueChangedDelegate OnValueChanged;
        T _value;
        public NetworkVariable(T value = default) { _value = value; }
        public T Value
        {
            get => _value;
            set
            {
                if (EqualityComparer<T>.Default.Equals(_value, value)) return;
                var prev = _value; _value = value; Dirty = true;
                OnValueChanged?.Invoke(prev, value);
            }
        }
        internal override void WriteFull(FastBufferWriter w) => ValueCodec<T>.Write(w, _value);
        internal override void ReadFull(ref FastBufferReader r, bool raise)
        {
            var prev = _value; _value = ValueCodec<T>.Read(ref r);
            if (raise && !EqualityComparer<T>.Default.Equals(prev, _value)) OnValueChanged?.Invoke(prev, _value);
        }
    }

    public struct NetworkListEvent<T>
    {
        public enum EventType : byte { Add, Insert, Remove, RemoveAt, Value, Clear, Full }
        public EventType Type; public T Value; public T PreviousValue; public int Index;
    }

    public class NetworkList<T> : NetworkVariableBase where T : unmanaged, IEquatable<T>
    {
        public delegate void OnListChangedDelegate(NetworkListEvent<T> changeEvent);
        public event OnListChangedDelegate OnListChanged;
        readonly List<T> _list = new();
        readonly List<NetworkListEvent<T>> _pending = new();
        public int Count => _list.Count;
        public T this[int i]
        {
            get => _list[i];
            set { var prev = _list[i]; _list[i] = value; Push(new NetworkListEvent<T> { Type = NetworkListEvent<T>.EventType.Value, Index = i, Value = value, PreviousValue = prev }); }
        }
        public void Add(T v) { _list.Add(v); Push(new NetworkListEvent<T> { Type = NetworkListEvent<T>.EventType.Add, Index = _list.Count - 1, Value = v }); }
        public void Clear() { _list.Clear(); Push(new NetworkListEvent<T> { Type = NetworkListEvent<T>.EventType.Clear }); }
        void Push(NetworkListEvent<T> e) { _pending.Add(e); Dirty = true; OnListChanged?.Invoke(e); }

        internal override void WriteFull(FastBufferWriter w)
        {
            w.WriteValueSafe((ushort)_list.Count);
            foreach (var v in _list) ValueCodec<T>.Write(w, v);
        }
        internal override void ReadFull(ref FastBufferReader r, bool raise)
        {
            _list.Clear();
            r.ReadValueSafe(out ushort n);
            for (int i = 0; i < n; i++) _list.Add(ValueCodec<T>.Read(ref r));
        }
        internal override void WriteDelta(FastBufferWriter w)
        {
            w.WriteValueSafe((ushort)_pending.Count);
            foreach (var e in _pending)
            {
                w.WriteValueSafe((byte)e.Type);
                w.WriteValueSafe(e.Index);
                if (e.Type != NetworkListEvent<T>.EventType.Clear) ValueCodec<T>.Write(w, e.Value);
            }
        }
        internal override void ReadDelta(ref FastBufferReader r)
        {
            r.ReadValueSafe(out ushort n);
            for (int k = 0; k < n; k++)
            {
                r.ReadValueSafe(out byte type);
                r.ReadValueSafe(out int index);
                var e = new NetworkListEvent<T> { Type = (NetworkListEvent<T>.EventType)type, Index = index };
                if (e.Type != NetworkListEvent<T>.EventType.Clear) e.Value = ValueCodec<T>.Read(ref r);
                switch (e.Type)
                {
                    case NetworkListEvent<T>.EventType.Add: _list.Add(e.Value); break;
                    case NetworkListEvent<T>.EventType.Value: if (index < _list.Count) { e.PreviousValue = _list[index]; _list[index] = e.Value; } break;
                    case NetworkListEvent<T>.EventType.Clear: _list.Clear(); break;
                }
                OnListChanged?.Invoke(e);
            }
        }
        internal override void ClearDirty() { base.ClearDirty(); _pending.Clear(); }
    }

    public abstract class NetworkBehaviour : MonoBehaviour
    {
        public NetworkManager NetworkManager { get; internal set; }
        public bool IsSpawned { get; internal set; }
        public bool IsServer { get; internal set; }
        public bool IsClient { get; internal set; }
        public bool IsHost => IsServer && IsClient;
        public ulong NetworkObjectId { get; internal set; }
        public virtual void OnNetworkSpawn() { }
        public virtual void OnNetworkDespawn() { }
        public virtual void OnDestroy() { }

        /// <summary>This behaviour's NetworkVariables and NetworkLists, in declaration order (the order Netcode indexes them in).</summary>
        public List<NetworkVariableBase> NetVars()
        {
            var found = new List<NetworkVariableBase>();
            var chain = new List<Type>();
            for (var t = GetType(); t != null && t != typeof(NetworkBehaviour); t = t.BaseType) chain.Insert(0, t);
            foreach (var t in chain)
                foreach (var f in t.GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly))
                    if (typeof(NetworkVariableBase).IsAssignableFrom(f.FieldType) && f.GetValue(this) is NetworkVariableBase v) found.Add(v);
            return found;
        }

        public void SimSpawn(NetworkManager nm, ulong objectId)
        {
            NetworkManager = nm; NetworkObjectId = objectId; IsServer = nm.IsServer; IsClient = nm.IsClient; IsSpawned = true;
            OnNetworkSpawn();
        }
        public void SimDespawn()
        {
            if (!IsSpawned) return;
            OnNetworkDespawn();
            IsSpawned = false;
        }
    }
}
