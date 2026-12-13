using CosmicShore.Data;
using CosmicShore.Utility;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    // FaunaPopulationSync, part: S5's requests (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S5; Docs/ECOSYSTEM_NETWORK_SYNC.md
    // §3.8, §3.9). Two client -> server requests on the stream's own request channel, the cell-level "server RPC" of the
    // ecology: a loss a guest dealt to a virtual body it renders (a swarm member, an NCA creature's bite), and a toy
    // release a guest asked for (the Spawn Matrix, the freestyle conveyor). Kept in its own file so S2's stream and S4's
    // shapeshifter work never collide with it.
    public partial class FaunaPopulationSync
    {
        /// <summary>The species catalog this stream names creatures by (also the flora sync's fallback).</summary>
        public EcologySpeciesCatalog Catalog => catalog;

        /// <summary>The cell this stream belongs to.</summary>
        public Cell HostCell => cell;

        /// <summary>True when this peer is a client of a spawned stream: the only peer that asks.</summary>
        public bool IsLiveClient => IsSpawned && !IsServer;

        /// <summary>A world point as the wire carries it: relative to the cell, 16 bits an axis over the pose cube.</summary>
        void QuantizeLocal(Vector3 world, out ushort x, out ushort y, out ushort z)
        {
            var local = cell ? world - cell.transform.position : world;
            x = FaunaPoseQuantizer.QuantizeAxis(local.x, poseExtent);
            y = FaunaPoseQuantizer.QuantizeAxis(local.y, poseExtent);
            z = FaunaPoseQuantizer.QuantizeAxis(local.z, poseExtent);
        }

        Vector3 DequantizeLocal(ushort x, ushort y, ushort z)
        {
            var local = new Vector3(FaunaPoseQuantizer.DequantizeAxis(x, poseExtent),
                FaunaPoseQuantizer.DequantizeAxis(y, poseExtent), FaunaPoseQuantizer.DequantizeAxis(z, poseExtent));
            return cell ? cell.transform.position + local : local;
        }

        // ═════════════════════════════════════════════════════════════════════════════════════════════════════════
        //  Client: asking
        // ═════════════════════════════════════════════════════════════════════════════════════════════════════════

        /// <summary>
        /// Client: a part of a streamed virtual body (<paramref name="anchor"/>) was lost here - a swarm member this
        /// peer's weapon killed, an NCA creature's segment it bit. The server resolves it against ITS body
        /// (<see cref="IReplicatedVirtualBody"/>). False (nothing sent) off a client or for a creature not on the stream.
        /// </summary>
        public bool ClientReportVirtualLoss(Fauna anchor, byte part, Vector3 world, string killer)
        {
            if (!IsLiveClient || !anchor || anchor.Stream != this || anchor.StreamId == 0) return false;
            QuantizeLocal(world, out var x, out var y, out var z);
            var loss = new FaunaVirtualLoss { NetId = anchor.StreamId, Part = part, X = x, Y = y, Z = z, Killer = killer };
            SendRequest(FaunaStreamRequest.VirtualLoss, 1 + loss.SizeOf, w => loss.Write(w));
            return true;
        }

        /// <summary>Client: ask the host to release life a toy released here (<see cref="EcologyToyRelay"/>). False off a client.</summary>
        public bool ClientRequestToyRelease(EcologyToyReleaseKind kind, ushort species, Domains domain, Vector3? at, bool population)
        {
            if (!IsLiveClient || species == EcologySpeciesCatalog.None) return false;
            var release = new EcologyToyRelease { Kind = kind, Species = species, Domain = (byte)domain };
            if (population) release.Flags |= EcologyToyRelease.Population;
            if (at.HasValue)
            {
                release.Flags |= EcologyToyRelease.HasPosition;
                QuantizeLocal(at.Value, out release.X, out release.Y, out release.Z);
            }
            SendRequest(FaunaStreamRequest.ToyRelease, 1 + EcologyToyRelease.Size, w => release.Write(w));
            return true;
        }

        void SendRequest(FaunaStreamRequest kind, int size, System.Action<FastBufferWriter> body)
        {
            var writer = new FastBufferWriter(size, Allocator.Temp, size + 64);
            try
            {
                writer.WriteValueSafe((byte)kind);
                body(writer);
                NetworkManager.CustomMessagingManager.SendNamedMessage(_requestChannel, NetworkManager.ServerClientId,
                    writer, NetworkDelivery.ReliableSequenced);
            }
            finally
            {
                writer.Dispose();
            }
        }

        // ═════════════════════════════════════════════════════════════════════════════════════════════════════════
        //  Server: answering
        // ═════════════════════════════════════════════════════════════════════════════════════════════════════════

        void ServerOnS5Request(ulong sender, FaunaStreamRequest kind, FastBufferReader reader)
        {
            switch (kind)
            {
                case FaunaStreamRequest.VirtualLoss:
                {
                    var loss = FaunaVirtualLoss.Read(reader);
                    if (_records.TryGetValue(loss.NetId, out var record) && record.Fauna is IReplicatedVirtualBody body)
                        body.ApplyReplicatedVirtualLoss(loss.Part, DequantizeLocal(loss.X, loss.Y, loss.Z), loss.Killer);
                    break;
                }
                case FaunaStreamRequest.ToyRelease:
                {
                    var release = EcologyToyRelease.Read(reader);
                    Vector3? at = (release.Flags & EcologyToyRelease.HasPosition) != 0
                        ? DequantizeLocal(release.X, release.Y, release.Z) : null;
                    EcologyToyRelay.ServerRelease(cell, catalog, release, at);
                    break;
                }
                // An unknown request from a newer build: ignored (the reader is not read further).
            }
        }
    }
}
