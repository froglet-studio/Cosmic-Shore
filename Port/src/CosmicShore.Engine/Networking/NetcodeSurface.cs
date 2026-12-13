using System;
using System.Collections.Generic;

namespace CosmicShore.Engine.Networking
{
    /// <summary>
    /// Original-contract NetworkConfig, laid out with Netcode's serialized field names so the
    /// NetworkManager prefab deserializes whole (player prefab, transport, prefab lists, tick
    /// rate, approval). <see cref="ConnectionData"/> is the payload the local client presents
    /// to connection approval.
    /// </summary>
    [Serializable]
    public sealed class NetworkConfig
    {
        public ushort ProtocolVersion;
        public NetworkTransport NetworkTransport;
        public GameObject PlayerPrefab;
        public NetworkPrefabs Prefabs = new();
        public uint TickRate = 30;
        public int ClientConnectionBufferTimeout = 10;
        public bool ConnectionApproval = true;
        [NonSerialized] public byte[] ConnectionData = Array.Empty<byte>();
        public bool EnableTimeResync;
        public int TimeResyncInterval = 30;
        public bool EnsureNetworkVariableLengthSafety;
        public bool EnableSceneManagement = true;
        public bool ForceSamePrefabs = true;
        public bool RecycleNetworkIds = true;
        public float NetworkIdRecycleDelay = 120f;
        public int LoadSceneTimeOut = 120;
        public float SpawnTimeout = 10f;
        public bool EnableNetworkLogs = true;
        public NetworkTopologyTypes NetworkTopology = NetworkTopologyTypes.ClientServer;
        public bool UseCMBService;
        public bool AutoSpawnPlayerPrefabClientSide = true;
        /// <summary>Netcode's metrics switches (present with com.unity.multiplayer.tools). The port gathers no Netcode metrics; recorded only.</summary>
        public bool NetworkMessageMetrics = true;
        public bool NetworkProfilingMetrics = true;

        /// <summary>
        /// A 64-bit fingerprint of what peers must agree on to connect (original: <c>NetworkConfig.GetConfig</c>): the
        /// protocol version, the registered prefab keys when <see cref="ForceSamePrefabs"/> (sorted), the tick rate and
        /// the approval / scene-management / variable-safety switches, in Netcode's order. FNV-1a here, not Netcode's
        /// XXHash64, so the number is stable across Amoebius peers but not equal to a Unity build's; the game only logs it.
        /// </summary>
        public ulong GetConfig(bool cache = true)
        {
            const ulong offset = 14695981039346656037UL, prime = 1099511628211UL;
            ulong h = offset;
            void Mix(ulong v) { for (int i = 0; i < 8; i++) { h ^= (byte)(v >> (8 * i)); h *= prime; } }
            Mix(ProtocolVersion);
            if (ForceSamePrefabs && Prefabs != null)
            {
                var keys = new List<uint>(Prefabs.NetworkPrefabOverrideLinks.Keys);
                keys.Sort();
                foreach (var k in keys) Mix(k);
            }
            Mix(TickRate);
            Mix(ConnectionApproval ? 1UL : 0UL);
            Mix(EnableSceneManagement ? 1UL : 0UL);
            Mix(EnsureNetworkVariableLengthSafety ? 1UL : 0UL);
            return h;
        }
    }

    public enum NetworkTopologyTypes { ClientServer = 0, DistributedAuthority = 1 }

    public enum NetworkPrefabOverride { None = 0, Prefab = 1, Hash = 2 }

    /// <summary>One registered network prefab (original: <c>NetworkPrefab</c>, serialized field names).</summary>
    [Serializable]
    public sealed class NetworkPrefab
    {
        public NetworkPrefabOverride Override;
        public GameObject Prefab;
        public GameObject SourcePrefabToOverride;
        public uint SourceHashToOverride;
        public GameObject OverridingTargetPrefab;
    }

    /// <summary>
    /// A prefab list asset (original: <c>NetworkPrefabsList</c> ScriptableObject — the
    /// "DefaultNetworkPrefabs" asset the NetworkManager references).
    /// </summary>
    public class NetworkPrefabsList : ScriptableObject
    {
        [SerializeField] internal bool IsDefault;
        [SerializeField] internal List<NetworkPrefab> List = new();

        public IReadOnlyList<NetworkPrefab> PrefabList => List;

        public void Add(NetworkPrefab prefab) { if (prefab != null && !List.Contains(prefab)) List.Add(prefab); }
        public void Remove(NetworkPrefab prefab) => List.Remove(prefab);
        public bool Contains(GameObject prefab) { foreach (var p in List) if (p.Prefab == prefab) return true; return false; }
    }

    /// <summary>
    /// The prefab registry (original: <c>NetworkPrefabs</c>): prefabs added at runtime plus
    /// every entry of the referenced <see cref="NetworkPrefabsLists"/>.
    /// </summary>
    [Serializable]
    public sealed class NetworkPrefabs
    {
        public List<NetworkPrefabsList> NetworkPrefabsLists = new();
        [NonSerialized] readonly List<NetworkPrefab> _prefabs = new();

        public IReadOnlyList<NetworkPrefab> Prefabs
        {
            get
            {
                if (NetworkPrefabsLists == null || NetworkPrefabsLists.Count == 0) return _prefabs;
                var all = new List<NetworkPrefab>(_prefabs);
                foreach (var list in NetworkPrefabsLists)
                    if (list != null)
                        foreach (var p in list.PrefabList)
                            if (p?.Prefab != null && !all.Exists(e => e.Prefab == p.Prefab)) all.Add(p);
                return all;
            }
        }

        public bool Add(NetworkPrefab prefab)
        {
            if (prefab?.Prefab == null || Contains(prefab.Prefab)) return false;
            _prefabs.Add(prefab);
            return true;
        }

        public bool Contains(GameObject prefab)
        {
            foreach (var p in Prefabs)
                if (p.Prefab == prefab) return true;
            return false;
        }

        public void Remove(GameObject prefab) => _prefabs.RemoveAll(p => p.Prefab == prefab);
        public void Remove(NetworkPrefab prefab) => _prefabs.Remove(prefab);

        /// <summary>
        /// Every registered prefab by the hash a peer names it with (original: <c>NetworkPrefabOverrideLinks</c>): the
        /// prefab's own <c>GlobalObjectIdHash</c>, or for an override the hash (or source prefab's hash) it replaces.
        /// Built on read, from <see cref="Prefabs"/>.
        /// </summary>
        public Dictionary<uint, NetworkPrefab> NetworkPrefabOverrideLinks
        {
            get
            {
                var links = new Dictionary<uint, NetworkPrefab>();
                foreach (var p in Prefabs)
                {
                    if (p == null) continue;
                    uint key = p.Override switch
                    {
                        NetworkPrefabOverride.Hash => p.SourceHashToOverride,
                        NetworkPrefabOverride.Prefab => HashOf(p.SourcePrefabToOverride),
                        _ => HashOf(p.Prefab),
                    };
                    if (key != 0) links[key] = p;
                }
                return links;
            }
        }

        static uint HashOf(GameObject prefab)
            => prefab != null && prefab.GetComponent<NetworkObject>() is { } no ? no.GlobalObjectIdHash : 0u;
    }

    /// <summary>Custom prefab spawn handler hook (original: <c>INetworkPrefabInstanceHandler</c>).</summary>
    public interface INetworkPrefabInstanceHandler
    {
        NetworkObject Instantiate(ulong ownerClientId, Vector3 position, Quaternion rotation);
        void Destroy(NetworkObject networkObject);
    }

    /// <summary>Prefab handler registry. Offline nothing is spawned remotely, so it is a recorder.</summary>
    public sealed class NetworkPrefabHandler
    {
        readonly Dictionary<GameObject, INetworkPrefabInstanceHandler> _handlers = new();

        public bool AddHandler(GameObject prefab, INetworkPrefabInstanceHandler handler)
        {
            if (prefab == null || handler == null) return false;
            _handlers[prefab] = handler;
            return true;
        }

        public bool AddHandler(NetworkObject prefab, INetworkPrefabInstanceHandler handler)
            => prefab != null && AddHandler(prefab.gameObject, handler);

        /// <summary>Client spawn: a registered handler instantiates the prefab (null = no handler).</summary>
        internal GameObject Instantiate(GameObject prefab, ulong owner, Vector3 position, Quaternion rotation)
            => _handlers.TryGetValue(prefab, out var h) && h.Instantiate(owner, position, rotation) is { } no ? no.gameObject : null;

        public bool RemoveHandler(GameObject prefab) => prefab != null && _handlers.Remove(prefab);
        public bool RemoveHandler(NetworkObject prefab) => prefab != null && RemoveHandler(prefab.gameObject);
        public bool ContainsHandler(GameObject prefab) => prefab != null && _handlers.ContainsKey(prefab);
    }

    /// <summary>Named-message surface. Offline a message sent to the server is delivered locally.</summary>
    public sealed class CustomMessagingManager
    {
        public delegate void HandleNamedMessageDelegate(ulong senderClientId, FastBufferReader messagePayload);

        readonly Dictionary<string, HandleNamedMessageDelegate> _named = new();

        public void RegisterNamedMessageHandler(string name, HandleNamedMessageDelegate callback) => _named[name] = callback;
        public void UnregisterNamedMessageHandler(string name) => _named.Remove(name);

        public void SendNamedMessage(string name, ulong clientId, FastBufferWriter writer,
            NetworkDelivery delivery = NetworkDelivery.ReliableSequenced)
        {
            var nm = NetworkManager.Singleton;
            ulong local = nm != null ? nm.LocalClientId : 0;
            if (clientId != local && NetDriver.SendNamed(name, clientId, writer.ToArray(), toAll: false)) return;
            if (_named.TryGetValue(name, out var handler))
                handler(local, new FastBufferReader(writer.ToArray()));
        }

        /// <summary>The same payload to each listed client (Netcode's IReadOnlyList overload).</summary>
        public void SendNamedMessage(string name, IReadOnlyList<ulong> clientIds, FastBufferWriter writer,
            NetworkDelivery delivery = NetworkDelivery.ReliableSequenced)
        {
            if (clientIds == null) throw new ArgumentNullException(nameof(clientIds));
            for (int i = 0; i < clientIds.Count; i++) SendNamedMessage(name, clientIds[i], writer, delivery);
        }

        public void SendNamedMessageToAll(string name, FastBufferWriter writer,
            NetworkDelivery delivery = NetworkDelivery.ReliableSequenced)
        {
            if (NetDriver.IsServer) NetDriver.SendNamed(name, 0, writer.ToArray(), toAll: true);
            var nm = NetworkManager.Singleton;
            if ((nm == null || nm.IsClient) && _named.TryGetValue(name, out var handler))
                handler(0, new FastBufferReader(writer.ToArray()));
        }

        /// <summary>A named message arrived from <paramref name="sender"/>.</summary>
        internal void Deliver(string name, ulong sender, byte[] body)
        {
            if (_named.TryGetValue(name, out var handler)) handler(sender, new FastBufferReader(body));
        }
    }

    public enum NetworkDelivery { Unreliable, UnreliableSequenced, Reliable, ReliableSequenced, ReliableFragmentedSequenced }

    /// <summary>
    /// Byte writer with Netcode's FastBufferWriter contract, as far as the game uses it: a COPY of the struct writes
    /// into the same buffer (the game passes writers by value), a fixed-size writer refuses to grow past its
    /// <c>maxSize</c> (an <see cref="OverflowException"/>, which the game's budgeting relies on), every unmanaged
    /// value is written at its own width, and a string is a 4-byte length plus one or two bytes per char.
    /// </summary>
    public struct FastBufferWriter : IDisposable
    {
        sealed class State { public List<byte> Bytes; public int Max; }
        State _s;

        public FastBufferWriter(int size, CosmicShore.Engine.Collections.Allocator allocator, int maxSize = -1)
        {
            _s = new State { Bytes = new List<byte>(Math.Max(0, size)), Max = maxSize < 0 ? Math.Max(0, size) : Math.Max(size, maxSize) };
        }

        // A default(FastBufferWriter) has no capacity limit: nothing in the game builds one, and the engine's own
        // callers that did (before this type had a limit) keep working.
        State S => _s ??= new State { Bytes = new List<byte>(), Max = int.MaxValue };

        public int Length => _s?.Bytes.Count ?? 0;
        public int Position => Length;
        public int Capacity => _s?.Bytes.Capacity ?? 0;
        public int MaxCapacity => _s?.Max ?? int.MaxValue;
        public bool IsInitialized => _s != null;

        void Reserve(int bytes)
        {
            var s = S;
            if (s.Bytes.Count + bytes > s.Max) throw new OverflowException("Writing past the end of the buffer");
        }

        /// <summary>True when <paramref name="bytes"/> more bytes fit; never throws.</summary>
        public bool TryBeginWrite(int bytes) { var s = S; return s.Bytes.Count + bytes <= s.Max; }

        /// <summary>Drop everything from <paramref name="where"/> on (default: empty the buffer).</summary>
        public void Truncate(int where = -1)
        {
            if (_s == null) return;
            int keep = where < 0 ? 0 : Math.Min(where, _s.Bytes.Count);
            _s.Bytes.RemoveRange(keep, _s.Bytes.Count - keep);
        }

        public void WriteByteSafe(byte value) { Reserve(1); _s.Bytes.Add(value); }

        public void WriteBytesSafe(byte[] value, int size = -1, int offset = 0)
        {
            int n = size < 0 ? value.Length : size;
            Reserve(n);
            for (int i = 0; i < n; i++) _s.Bytes.Add(value[offset + i]);
        }

        /// <summary>Any unmanaged value (a primitive, an enum, a blittable struct) at its own width, little-endian.</summary>
        public void WriteValueSafe<T>(in T value) where T : unmanaged
        {
            int n = System.Runtime.CompilerServices.Unsafe.SizeOf<T>();
            Reserve(n);
            Span<byte> tmp = stackalloc byte[n];
            System.Runtime.InteropServices.MemoryMarshal.Write(tmp, in value);
            for (int i = 0; i < n; i++) _s.Bytes.Add(tmp[i]);
        }

        public void WriteValueSafe(in bool value) => WriteByteSafe(value ? (byte)1 : (byte)0);
        public void WriteValueSafe(in Vector3 value) { WriteValueSafe(value.x); WriteValueSafe(value.y); WriteValueSafe(value.z); }
        public void WriteValueSafe(in Quaternion value) { WriteValueSafe(value.x); WriteValueSafe(value.y); WriteValueSafe(value.z); WriteValueSafe(value.w); }

        public void WriteValueSafe(string value, bool oneByteChars = false)
        {
            value ??= string.Empty;
            Reserve(GetWriteSize(value, oneByteChars));
            WriteValueSafe((uint)value.Length);
            foreach (char c in value)
            {
                if (oneByteChars) _s.Bytes.Add((byte)c);
                else { _s.Bytes.Add((byte)c); _s.Bytes.Add((byte)(c >> 8)); }
            }
        }

        /// <summary>The bytes <see cref="WriteValueSafe(string, bool)"/> writes for <paramref name="s"/>.</summary>
        public static int GetWriteSize(string s, bool oneByteChars = false) => sizeof(uint) + (s?.Length ?? 0) * (oneByteChars ? 1 : 2);
        public static int GetWriteSize<T>(in T value) where T : unmanaged => System.Runtime.CompilerServices.Unsafe.SizeOf<T>();
        public static int GetWriteSize<T>() where T : unmanaged => System.Runtime.CompilerServices.Unsafe.SizeOf<T>();

        /// <summary>A struct's own NetworkSerialize, written into this buffer field by field.</summary>
        public void WriteNetworkSerializable<T>(in T value) where T : INetworkSerializable
        {
            var copy = value;
            copy.NetworkSerialize(new BufferSerializer<FastBufferRW>(new FastBufferRW(this)));
        }

        public byte[] ToArray() => _s?.Bytes.ToArray() ?? Array.Empty<byte>();
        public void Dispose() { }
    }

    /// <summary>The <see cref="IReaderWriter"/> behind Write/ReadNetworkSerializable: one buffer, one direction.</summary>
    public readonly struct FastBufferRW : IReaderWriter
    {
        readonly FastBufferWriter _w;
        readonly FastBufferReader _r;
        readonly bool _reading;
        public FastBufferRW(FastBufferWriter w) { _w = w; _r = default; _reading = false; }
        public FastBufferRW(FastBufferReader r) { _w = default; _r = r; _reading = true; }
        public bool IsReader => _reading;
        public bool IsWriter => !_reading;
        public void SerializeValue<T>(ref T value) where T : unmanaged
        {
            if (_reading) _r.ReadValueSafe(out value);
            else _w.WriteValueSafe(in value);
        }
    }

    /// <summary>
    /// Byte reader matching <see cref="FastBufferWriter"/>. Like Netcode's, a COPY of the struct reads from the same
    /// position (the game passes readers by value and expects the caller's reader to have advanced), and a read past
    /// the end is an <see cref="OverflowException"/>.
    /// </summary>
    public struct FastBufferReader : IDisposable
    {
        sealed class State { public byte[] Bytes; public int Pos; }
        State _s;

        public FastBufferReader(byte[] bytes) { _s = new State { Bytes = bytes ?? Array.Empty<byte>(), Pos = 0 }; }
        public FastBufferReader(byte[] bytes, CosmicShore.Engine.Collections.Allocator allocator, int length = -1, int offset = 0)
        {
            bytes ??= Array.Empty<byte>();
            int n = length < 0 ? bytes.Length - offset : length;
            var copy = new byte[n];
            Array.Copy(bytes, offset, copy, 0, n);
            _s = new State { Bytes = copy, Pos = 0 };
        }
        public FastBufferReader(FastBufferWriter writer, CosmicShore.Engine.Collections.Allocator allocator, int length = -1, int offset = 0)
            : this(writer.ToArray(), allocator, length, offset) { }

        State S => _s ??= new State { Bytes = Array.Empty<byte>(), Pos = 0 };

        public int Length => _s?.Bytes.Length ?? 0;
        public int Position => _s?.Pos ?? 0;
        public bool IsInitialized => _s != null;

        public void Seek(int where) { var s = S; s.Pos = Math.Clamp(where, 0, s.Bytes.Length); }
        public bool TryBeginRead(int bytes) { var s = S; return s.Pos + bytes <= s.Bytes.Length; }

        int Take(int bytes)
        {
            var s = S;
            if (bytes < 0 || s.Pos + bytes > s.Bytes.Length) throw new OverflowException("Reading past the end of the buffer");
            int at = s.Pos;
            s.Pos += bytes;
            return at;
        }

        public void ReadByteSafe(out byte value) { int at = Take(1); value = _s.Bytes[at]; }

        public void ReadBytesSafe(ref byte[] value, int size, int offset = 0)
        {
            int at = Take(size);
            Array.Copy(_s.Bytes, at, value, offset, size);
        }

        public void ReadValueSafe<T>(out T value) where T : unmanaged
        {
            int n = System.Runtime.CompilerServices.Unsafe.SizeOf<T>();
            int at = Take(n);
            value = System.Runtime.InteropServices.MemoryMarshal.Read<T>(new ReadOnlySpan<byte>(_s.Bytes, at, n));
        }

        /// <summary>A struct read back through its own NetworkSerialize.</summary>
        public void ReadNetworkSerializable<T>(out T value) where T : INetworkSerializable, new()
        {
            value = new T();
            value.NetworkSerialize(new BufferSerializer<FastBufferRW>(new FastBufferRW(this)));
        }

        public void ReadValueSafe(out bool value) { ReadByteSafe(out byte b); value = b != 0; }
        public void ReadValueSafe(out Vector3 value) { ReadValueSafe(out float x); ReadValueSafe(out float y); ReadValueSafe(out float z); value = new Vector3(x, y, z); }
        public void ReadValueSafe(out Quaternion value)
        {
            ReadValueSafe(out float x); ReadValueSafe(out float y); ReadValueSafe(out float z); ReadValueSafe(out float w);
            value = new Quaternion(x, y, z, w);
        }

        public void ReadValueSafe(out string value, bool oneByteChars = false)
        {
            ReadValueSafe(out uint len);
            int at = Take(checked((int)len * (oneByteChars ? 1 : 2)));
            var chars = new char[len];
            for (int i = 0; i < len; i++)
                chars[i] = oneByteChars ? (char)_s.Bytes[at + i] : (char)(_s.Bytes[at + 2 * i] | (_s.Bytes[at + 2 * i + 1] << 8));
            value = new string(chars);
        }

        public void Dispose() { }
    }

    public enum ConnectionEvent
    {
        ClientConnected,
        PeerConnected,
        ClientDisconnected,
        PeerDisconnected,
    }

    public struct ConnectionEventData
    {
        public ConnectionEvent EventType;
        public ulong ClientId;
        public IReadOnlyList<ulong> PeerClientIds;
    }

    /// <summary>Tick system (original: <c>NetworkTickSystem</c>). Offline the tick rate is a record.</summary>
    public sealed class NetworkTickSystem
    {
        readonly NetworkManager _nm;
        public NetworkTickSystem(NetworkManager nm) { _nm = nm; }
        public uint TickRate => _nm?.NetworkConfig?.TickRate ?? 30;
        public event Action Tick;
        internal void RaiseTick() => Tick?.Invoke();
    }

    /// <summary>Transport base (original: <c>NetworkTransport</c>). Offline no transport runs.</summary>
    public abstract class NetworkTransport : MonoBehaviour
    {
        public virtual ulong ServerClientId => 0;
        public virtual bool IsSupported => true;
        public event Action<NetworkEvent, ulong, ArraySegment<byte>, float> OnTransportEvent;
        protected void InvokeOnTransportEvent(NetworkEvent evt, ulong clientId, ArraySegment<byte> payload, float time)
            => OnTransportEvent?.Invoke(evt, clientId, payload, time);
        public virtual bool StartClient() => true;
        public virtual bool StartServer() => true;
        public virtual void Shutdown() { }
        public virtual void DisconnectRemoteClient(ulong clientId) { }
        public virtual void DisconnectLocalClient() { }
        public virtual ulong GetCurrentRtt(ulong clientId) => 0;
    }

    public enum NetworkEvent { Data, Connect, Disconnect, TransportFailure, Nothing }

    /// <summary>Universal RPC target set (original: <c>RpcTarget</c>). Offline every target is local.</summary>
    public sealed class RpcTarget
    {
        public BaseRpcTarget Everyone { get; } = new BaseRpcTarget(RpcTargetUse.Everyone);
        public BaseRpcTarget Server { get; } = new BaseRpcTarget(RpcTargetUse.Server);
        public BaseRpcTarget NotServer { get; } = new BaseRpcTarget(RpcTargetUse.NotServer);
        public BaseRpcTarget Owner { get; } = new BaseRpcTarget(RpcTargetUse.Owner);
        public BaseRpcTarget NotOwner { get; } = new BaseRpcTarget(RpcTargetUse.NotOwner);
        public BaseRpcTarget Me { get; } = new BaseRpcTarget(RpcTargetUse.Me);
        public BaseRpcTarget NotMe { get; } = new BaseRpcTarget(RpcTargetUse.NotMe);
        public BaseRpcTarget ClientsAndHost { get; } = new BaseRpcTarget(RpcTargetUse.ClientsAndHost);
        public BaseRpcTarget SpecifiedInParams { get; } = new BaseRpcTarget(RpcTargetUse.SpecifiedInParams);

        public BaseRpcTarget Single(ulong clientId, RpcTargetUse use) => new BaseRpcTarget(use, clientId);
        public BaseRpcTarget Group(IEnumerable<ulong> clientIds, RpcTargetUse use) => new BaseRpcTarget(use);
        public BaseRpcTarget Not(ulong excludedClientId, RpcTargetUse use) => new BaseRpcTarget(use);
    }

    public class BaseRpcTarget
    {
        public RpcTargetUse Use { get; }
        public ulong ClientId { get; }
        public BaseRpcTarget(RpcTargetUse use, ulong clientId = 0) { Use = use; ClientId = clientId; }
    }

    public enum RpcTargetUse
    {
        Temp,
        Persistent,
        Everyone,
        Server,
        NotServer,
        Owner,
        NotOwner,
        Me,
        NotMe,
        ClientsAndHost,
        SpecifiedInParams,
    }

    public enum RpcDelivery { Unreliable, Reliable }
    public enum RpcInvokePermission { Everyone, Owner, Server }

}
