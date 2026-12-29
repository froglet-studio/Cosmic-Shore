// The harness's network and its peers: one process, several NetworkManagers, every message a byte[] that waits in a
// queue until its delivery time. Reliable lanes keep their order (named messages and NetworkVariable deltas are two
// lanes, because Netcode queues them apart and nothing orders one against the other); the unreliable lane loses,
// delays and so reorders.
using System;
using System.Collections.Generic;
using System.Reflection;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;

namespace EcologySyncHarness
{
    public sealed class Peer
    {
        public string Name;
        public SimNet Net;
        public NetworkManager Nm;
        public ulong ClientId;
        public bool Connected;
        public double ClockError;          // this peer's ServerTime estimate is off by this much
        public Cell Cell;
        public CellNetworkSync CellSync;
        public FloraNetworkSync Flora;
        public FaunaPopulationSync Fauna;
        public NetworkBehaviour[] Behaviours => new NetworkBehaviour[] { CellSync, Flora, Fauna };

        public void Enter() => NetworkManager.Singleton = Nm;

        public List<Fauna> FaunaHere()
        {
            var list = new List<Fauna>();
            foreach (var go in GameObject.All.ToArray())
                foreach (var c in go.Components)
                    if (c is Fauna f && f && f is not null && (f.HomeCell == Cell || f.HostCell == Cell) && !list.Contains(f)) list.Add(f);
            return list;
        }

        public List<Flora> FloraHere()
        {
            var list = new List<Flora>();
            foreach (var go in GameObject.All.ToArray())
                foreach (var c in go.Components)
                    if (c is Flora f && f && f.Host == Cell) list.Add(f);
            return list;
        }
    }

    public sealed class SimNet : ISimNet
    {
        public double Now;
        public System.Random Rng = new(7);
        public float ReliableDelayMin = 0.03f, ReliableDelayMax = 0.09f;
        public float UnreliableDelayMin = 0.02f, UnreliableDelayMax = 0.25f, UnreliableLoss = 0.15f;
        /// <summary>The largest message a non-fragmented delivery may carry before Netcode refuses it. Unity Transport's
        /// default payload is 1,400 bytes less its headers; the stream promises to stay under ~1,280 (FaunaPopulationSync's
        /// maxMessageBytes tooltip), so the harness holds it to that promise rather than to the transport's real edge.</summary>
        public int NonFragmentedLimit = 1280;
        public readonly List<Peer> Peers = new();
        public Peer Host;

        // Fault injection (the self-test's planted defects).
        public Func<string, byte[], byte[]> CorruptNamed;
        public Func<string, bool> DropReliableNamed;

        // What crossed.
        public int NamedSent, NamedDelivered, UnreliableLost, VarDeltas;
        public long BytesSent;
        public readonly Dictionary<string, int> LargestByChannel = new();
        public readonly List<string> HandlerErrors = new();

        sealed class Packet
        {
            public double At; public long Seq; public Peer To; public ulong From;
            public string Name; public byte[] Data;
            public int Behaviour = -1, Var;       // a NetworkVariable delta when Behaviour >= 0
        }
        readonly List<Packet> _queue = new();
        readonly Dictionary<(ulong, ulong, int), double> _laneTail = new();
        long _seq;

        public double ServerTimeFor(NetworkManager peer)
        {
            foreach (var p in Peers) if (p.Nm == peer) return Now + (p == Host ? 0.0 : p.ClockError);
            return Now;
        }

        double Lane(ulong from, ulong to, int lane, double at)
        {
            var key = (from, to, lane);
            if (_laneTail.TryGetValue(key, out double tail) && tail > at) at = tail + 1e-6;
            _laneTail[key] = at;
            return at;
        }

        float Range(float a, float b) => a + (b - a) * (float)Rng.NextDouble();

        public void SendNamed(NetworkManager from, ulong toClientId, string name, byte[] payload, NetworkDelivery delivery)
        {
            Peer sender = Peers.Find(p => p.Nm == from), to = Peers.Find(p => p.ClientId == toClientId && p.Nm.IsListening);
            if (delivery != NetworkDelivery.ReliableFragmentedSequenced && payload.Length > NonFragmentedLimit)
                throw new OverflowException($"'{name}': {payload.Length} bytes on a non-fragmented delivery (limit {NonFragmentedLimit})");
            string kind = name.Substring(name.LastIndexOf('.') + 1);
            if (!LargestByChannel.TryGetValue(kind, out int big) || payload.Length > big) LargestByChannel[kind] = payload.Length;
            NamedSent++;
            BytesSent += payload.Length;
            if (to == null || sender == null) return;   // nobody there: Netcode drops it

            bool reliable = delivery != NetworkDelivery.Unreliable && delivery != NetworkDelivery.UnreliableSequenced;
            if (!reliable && Rng.NextDouble() < UnreliableLoss) { UnreliableLost++; return; }
            if (reliable && DropReliableNamed != null && DropReliableNamed(kind)) return;
            var data = (byte[])payload.Clone();
            if (CorruptNamed != null) data = CorruptNamed(kind, data);
            double at = reliable
                ? Lane(sender.ClientId, to.ClientId, 0, Now + Range(ReliableDelayMin, ReliableDelayMax))
                : Now + Range(UnreliableDelayMin, UnreliableDelayMax);
            _queue.Add(new Packet { At = at, Seq = _seq++, To = to, From = sender.ClientId, Name = name, Data = data });
        }

        /// <summary>The server's dirty NetworkVariables and NetworkLists go to every connected client (one lane, in order).</summary>
        public void ReplicateVars()
        {
            if (Host == null || !Host.Nm.IsListening) return;
            var behaviours = Host.Behaviours;
            for (int b = 0; b < behaviours.Length; b++)
            {
                if (!behaviours[b].IsSpawned) continue;
                var vars = behaviours[b].NetVars();
                for (int v = 0; v < vars.Count; v++)
                {
                    if (!vars[v].Dirty) continue;
                    var w = new FastBufferWriter(256, Allocator.Temp, 1 << 20);
                    vars[v].WriteDelta(w);
                    var data = w.ToArray();
                    vars[v].ClearDirty();
                    foreach (var p in Peers)
                    {
                        if (p == Host || !p.Connected) continue;
                        VarDeltas++;
                        double at = Lane(Host.ClientId, p.ClientId, 1, Now + Range(ReliableDelayMin, ReliableDelayMax));
                        _queue.Add(new Packet { At = at, Seq = _seq++, To = p, From = Host.ClientId, Data = data, Behaviour = b, Var = v });
                    }
                }
            }
        }

        public void Deliver(Peer to)
        {
            _queue.Sort((a, b) => a.At != b.At ? a.At.CompareTo(b.At) : a.Seq.CompareTo(b.Seq));
            for (int i = 0; i < _queue.Count;)
            {
                var p = _queue[i];
                if (p.To != to || p.At > Now) { i++; continue; }
                _queue.RemoveAt(i);
                if (!to.Nm.IsListening) continue;
                to.Enter();
                try
                {
                    if (p.Behaviour >= 0)
                    {
                        if (!to.Connected) continue;
                        var target = to.Behaviours[p.Behaviour];
                        if (!target.IsSpawned) continue;
                        var r = new FastBufferReader(p.Data, Allocator.Temp);
                        target.NetVars()[p.Var].ReadDelta(ref r);
                    }
                    else if (to.Nm.CustomMessagingManager != null &&
                             to.Nm.CustomMessagingManager.Handlers.TryGetValue(p.Name, out var handler))
                    {
                        NamedDelivered++;
                        handler(p.From, new FastBufferReader(p.Data, Allocator.Temp));
                    }
                }
                catch (Exception e)
                {
                    // Netcode logs a handler's exception and carries on; the harness keeps it as a finding.
                    HandlerErrors.Add($"{to.Name} <- {(p.Behaviour >= 0 ? "var" : p.Name)}: {e.GetType().Name}: {e.Message}");
                }
            }
        }

        public void DropQueuedFor(Peer to) => _queue.RemoveAll(p => p.To == to);
    }

    /// <summary>One "build": the species, the cell configs and the catalog every peer shares, and the peers themselves.</summary>
    public sealed class World
    {
        public readonly SimNet Net = new();
        public readonly List<FaunaConfigurationSO> FaunaSpecies = new();
        public readonly List<FloraConfigurationSO> FloraSpecies = new();
        public readonly List<CellConfigDataSO> CellConfigs = new();
        public EcologySpeciesCatalog Catalog;
        public FaunaConfigurationSO Fish, Shark, Local, Shifter, Swarm, Nca;
        public FloraConfigurationSO Cactus, Gyroid, Toy;
        public const float Dt = 1f / 60f;
        ulong _nextClient = 1;

        static void Set(object o, string field, object value)
        {
            for (var t = o.GetType(); t != null; t = t.BaseType)
            {
                var f = t.GetField(field, BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.DeclaredOnly);
                if (f == null) continue;
                f.SetValue(o, value);
                return;
            }
            throw new MissingFieldException(o.GetType().Name, field);
        }

        public World(int seed = 1)
        {
            GameObject.All.Clear();
            CSDebug.Lines.Clear();
            UnityEngine.Random.Rng = new System.Random(seed);
            Net.Rng = new System.Random(seed * 31 + 5);
            Time.time = Time.unscaledTime = 0f;
            NetworkManager.Singleton = null;

            FaunaConfigurationSO F<T>(string name, bool synced, int prisms) where T : Fauna
            {
                var prefab = new GameObject(name + " prefab").AddComponent<T>();
                prefab.BodyPrismCount = prisms;
                GameObject.All.Remove(prefab.gameObject);      // a prefab is an asset, not a scene object
                var cfg = new FaunaConfigurationSO { name = name, NetworkSynced = synced, FaunaPrefab = prefab };
                FaunaSpecies.Add(cfg);
                return cfg;
            }
            FloraConfigurationSO P(string name, bool synced = true)
            {
                var prefab = new GameObject(name + " prefab").AddComponent<Flora>();
                GameObject.All.Remove(prefab.gameObject);
                var cfg = new FloraConfigurationSO { name = name, NetworkSynced = synced, FloraPrefab = prefab };
                FloraSpecies.Add(cfg);
                return cfg;
            }
            Fish = F<LightFauna>("Fish", true, 3);
            Shark = F<GrownFauna>("Shark", true, 5);
            Local = F<LightFauna>("LocalOnly", false, 2);
            Shifter = F<ShapeshifterFauna>("Shapeshifter", true, 20);
            Swarm = F<SwarmFauna>("Swarm", true, 0);
            Nca = F<NcaCreatureFauna>("NcaCreature", true, 0);
            Cactus = P("Cactus"); Gyroid = P("Gyroid"); Toy = P("ToyPlant");

            Catalog = new EcologySpeciesCatalog { name = "catalog" };
            Catalog.SetFaunas(FaunaSpecies);   // named by key in the shipped asset; a list built here is already in memory
            Set(Catalog, "floras", new List<FloraConfigurationSO>(FloraSpecies));

            // Two worlds whose profiles list the SAME species at DIFFERENT indices, and neither lists the toy plant.
            var a = new CellConfigDataSO { name = "Garland", SpawnProfile = new SpawnProfileSO() };
            a.SpawnProfile.SupportedFloras.AddRange(new[] { Cactus, Gyroid });
            var b = new CellConfigDataSO { name = "Lattice", SpawnProfile = new SpawnProfileSO() };
            b.SpawnProfile.SupportedFloras.AddRange(new[] { Gyroid, Cactus });
            var c = new CellConfigDataSO { name = "Bare", SpawnProfile = new SpawnProfileSO() };
            CellConfigs.AddRange(new[] { a, b, c });
        }

        /// <summary>A peer with a freshly loaded Menu_Main: a Cell carrying CellNetworkSync (host decides the config),
        /// FloraNetworkSync and FaunaPopulationSync, in the scene's component order. Nothing has run yet.</summary>
        public Peer NewPeer(string name, bool networkedCell = true, bool hostDecidesConfig = true)
        {
            var nm = new GameObject(name + " NetworkManager").AddComponent<NetworkManager>();
            nm.Net = Net;
            var go = new GameObject(name + " Cell");
            var peer = new Peer { Name = name, Net = Net, Nm = nm };
            peer.Cell = go.AddComponent<Cell>();
            peer.Cell.ID = Net.Peers.Count + 1;
            peer.Cell.CellConfigs.AddRange(CellConfigs);
            if (networkedCell)
            {
                peer.CellSync = go.AddComponent<CellNetworkSync>();
                Set(peer.CellSync, "hostDecidesConfig", hostDecidesConfig);
                peer.Flora = go.AddComponent<FloraNetworkSync>();
                peer.Fauna = go.AddComponent<FaunaPopulationSync>();
                Set(peer.Fauna, "catalog", Catalog);
            }
            Net.Peers.Add(peer);
            return peer;
        }

        /// <summary>NetworkManager.StartHost in the scene that is already loaded: its in-scene objects spawn now.</summary>
        public void StartHost(Peer host)
        {
            Net.Host = host;
            host.ClientId = NetworkManager.ServerClientId;
            host.Nm.StartListening(server: true);
            host.Nm.LocalClientId = host.ClientId;
            host.Connected = true;
            host.Enter();
            if (host.CellSync) foreach (var b in host.Behaviours) b.SimSpawn(host.Nm, 77);
        }

        /// <summary>StartClient, connection approval and scene sync: the guest's in-scene objects take the host's
        /// NetworkVariable values and spawn, in component order. The guest's Cell has not run Start unless the caller ran it.</summary>
        public void Join(Peer guest)
        {
            guest.ClientId = _nextClient++;
            guest.Nm.StartListening(server: false);
            guest.Nm.LocalClientId = guest.ClientId;
            guest.Enter();
            var from = Net.Host.Behaviours;
            var to = guest.Behaviours;
            for (int b = 0; b < from.Length; b++)
            {
                var src = from[b].NetVars();
                var dst = to[b].NetVars();
                for (int v = 0; v < src.Count; v++)
                {
                    var w = new FastBufferWriter(256, Allocator.Temp, 1 << 20);
                    src[v].WriteFull(w);
                    var bytes = w.ToArray();
                    // The self-test's planted defect "corrupt-slot": the first flora slot's species index is flipped in transit.
                    if (Program.FloraFullStateCorruption && b == 1 && bytes.Length > 2 + 17) bytes[2 + 16] ^= 1;
                    var r = new FastBufferReader(bytes, Allocator.Temp);
                    dst[v].ReadFull(ref r, raise: false);
                }
            }
            guest.Connected = true;
            foreach (var b in to) b.SimSpawn(guest.Nm, 77);
        }

        /// <summary>The guest leaves (or the host shuts down, for every guest): the server hears the disconnect, the
        /// guest's objects despawn and its NetworkManager stops.</summary>
        public void Leave(Peer guest)
        {
            if (!guest.Connected) return;
            Net.Host.Enter();
            if (Net.Host.Nm.IsListening) Net.Host.Nm.RaiseClientDisconnected(guest.ClientId);
            guest.Enter();
            foreach (var b in guest.Behaviours) b.SimDespawn();
            guest.Connected = false;
            guest.Nm.StopListening();
            Net.DropQueuedFor(guest);
        }

        public void StopHost(Peer host)
        {
            foreach (var p in Net.Peers.ToArray()) if (p != host && p.Connected) Leave(p);
            host.Enter();
            foreach (var b in host.Behaviours) b.SimDespawn();
            host.Connected = false;
            host.Nm.StopListening();
            Net.Host = null;
        }

        /// <summary>The peer's scene is unloaded (a guest reloading Menu_Main, a return from a minigame).</summary>
        public void Unload(Peer peer)
        {
            peer.Enter();
            foreach (var go in GameObject.All.ToArray())
            {
                bool mine = go == peer.Cell.gameObject;
                foreach (var c in go.Components)
                    if ((c is Fauna f && (f.HomeCell == peer.Cell || f.HostCell == peer.Cell)) || (c is Flora fl && fl.Host == peer.Cell)) mine = true;
                if (mine && go != peer.Cell.gameObject) UnityEngine.Object.Destroy(go);
            }
            UnityEngine.Object.Destroy(peer.Cell.gameObject);
            Net.Peers.Remove(peer);
        }

        public void Step()
        {
            Net.Now += Dt;
            Time.time = Time.unscaledTime = (float)Net.Now;
            Time.deltaTime = Time.unscaledDeltaTime = Dt;
            Time.frameCount++;
            foreach (var p in Net.Peers.ToArray())
            {
                if (!p.Cell) continue;
                p.Enter();
                Net.Deliver(p);
                p.Enter();
                p.Cell.StepFrame();
                if (p.Fauna) p.Fauna.RunUpdate();              // DefaultExecutionOrder(-100): before the creatures
                foreach (var f in p.FaunaHere()) if (f) f.Tick(Dt);
                if (p.CellSync) p.CellSync.RunUpdate();
                if (p.Fauna) p.Fauna.RunLateUpdate();
                if (p == Net.Host) Net.ReplicateVars();
            }
        }

        public void Run(float seconds) { int n = (int)MathF.Ceiling(seconds / Dt); for (int i = 0; i < n; i++) Step(); }
    }
}
