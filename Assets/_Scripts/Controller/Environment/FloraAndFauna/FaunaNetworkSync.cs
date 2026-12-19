using CosmicShore.Data;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The fauna replication SEAM: who simulates (<see cref="IsSimAuthority"/>), and the one call every producer of a
    /// creature reaches after its lineage bind (<see cref="ServerSpawn"/>). Docs/ECOSYSTEM_NETWORK_SYNC.md.
    ///
    /// The TRANSPORT is <see cref="FaunaPopulationSync"/>: one batched stream per cell. Until 2026-12-12 this was also a
    /// per-creature NetworkBehaviour (one NetworkObject + NetworkTransform + this component on each creature); that rig
    /// is retired (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md §1 decision 1, "keep ONE path"), and no creature prefab carries
    /// a NetworkObject any more. The name stays because every producer and every authority gate already calls it.
    /// </summary>
    public static class FaunaNetworkSync
    {
        // ------------------------------------------------------------------
        //  Authority - the one rule every ecology decision site checks
        // ------------------------------------------------------------------

        /// <summary>
        /// True when THIS peer runs ecology decisions (spawning, feeding, death, reproduction).
        /// Under the locked EAGER-Relay design the NetworkManager is always listening and the
        /// local player is the server unless they joined a party - so solo play, offline/tool
        /// scenes and party hosts all simulate exactly as today; only party CLIENTS become
        /// puppet renderers.
        /// </summary>
        public static bool IsSimAuthority
        {
            get
            {
                var nm = NetworkManager.Singleton;
                return ComputeIsSimAuthority(nm != null && nm.IsListening, nm != null && nm.IsServer);
            }
        }

        /// <summary>Pure rule behind <see cref="IsSimAuthority"/> (unit-testable): a peer
        /// simulates unless a network session is live and it is not the server.</summary>
        public static bool ComputeIsSimAuthority(bool networkSessionLive, bool isServer) =>
            !networkSessionLive || isServer;

        /// <summary>
        /// Pure rule: the SERVER puts a creature on its cell's stream when its species is networked, its cell is not a
        /// peer-local satellite, a session is live with this peer as its server, and the cell carries a stream.
        /// </summary>
        public static bool ComputeShouldStream(bool speciesNetworked, bool satelliteCell, bool liveServer, bool cellHasStream) =>
            speciesNetworked && !satelliteCell && liveServer && cellHasStream;

        /// <summary>
        /// Pure rule, the mirror of <see cref="ComputeShouldStream"/>: a CLIENT skips seeding a species exactly when the
        /// server streams it to that client - networked, not a satellite, this peer not the authority, and the cell
        /// carries a stream. Anything else every peer seeds for itself. The two must agree, or a species is shown twice
        /// (both seed) or never (neither does); FaunaStreamAuthorityTests holds that.
        /// </summary>
        public static bool ComputeClientSkipsSeeding(bool speciesNetworked, bool isSimAuthority, bool satelliteCell, bool cellHasStream) =>
            speciesNetworked && !isSimAuthority && !satelliteCell && cellHasStream;

        /// <summary>True when a session is live and this peer is its server: the only peer that puts creatures on a stream.</summary>
        static bool IsLiveServer
        {
            get
            {
                var nm = NetworkManager.Singleton;
                return nm != null && nm.IsListening && nm.IsServer;
            }
        }

        // ------------------------------------------------------------------
        //  Spawn seam (server)
        // ------------------------------------------------------------------

        /// <summary>
        /// Puts a freshly-born creature on its cell's stream when this peer is the live server and the species is
        /// networked. Safe to call from ANY spawn path, on any peer: it no-ops on a client, offline, for a species that
        /// is not opted in (<see cref="CosmicShore.Utility.FaunaConfigurationSO.NetworkSynced"/>), for a creature with
        /// no config (a manager-spawned drone), for a peer-local satellite cell, and for a cell with no stream - which
        /// is the honest reading of each: a creature that is not streamed is simulated by every peer for itself.
        ///
        /// Call it AFTER <see cref="Fauna.AssignLineage"/>, never before: the lineage bind rolls this individual's
        /// element, and the identity the birth carries is the result of that roll.
        /// </summary>
        public static void ServerSpawn(Fauna spawned)
        {
            if (!spawned) return;

            // No creature prefab carries a NetworkObject since the stream (the rig is retired). A prefab that still
            // does - an old variant, a mod - must not leave an un-spawned one behind: Netcode adopts it as an
            // IN-SCENE object and a second instance of one prefab breaks every later join (Docs/PartySystem/BUGS.md B16).
            if (spawned.TryGetComponent(out NetworkObject _))
                NetworkSceneObjectGuard.NeutralizeStray(spawned.gameObject, "a creature carries a NetworkObject; fauna replicate through FaunaPopulationSync", deferred: true);

            var cfg = spawned.SourceConfig;
            if (!cfg || !cfg.NetworkSynced) return;

            // A satellite cell (a voyage corridor's world) is stood by every peer for itself, at that peer's own
            // coordinates and with its own creatures: the host's copy must not reach the friends' machines.
            var home = spawned.HostCell ? spawned.HostCell : spawned.HomeCell;
            if (!home) return;
            var stream = FaunaPopulationSync.ForCell(home);
            if (ComputeShouldStream(cfg.NetworkSynced, home.IsSatellite, IsLiveServer, stream))
                stream.ServerRegister(spawned);
        }

        /// <summary>
        /// The creature classes the stream flies today: a <see cref="LightFauna"/> (the grown bodies included) and a
        /// <see cref="Boid"/> (the bee included), whose body is its prefab's own hierarchy and whose pose is one
        /// transform; a <see cref="ShapeshifterFauna"/>, whose FORM rides channel 16; the two colonies, the
        /// shapeshifter kaiju (<see cref="ShapeshifterColony"/>) and the worm (<see cref="WormFauna"/>), whose TOPOLOGY
        /// (members, layout, the kaiju's orbit) rides channel 17 (S4), and whose members never fly alone; and (S5) the
        /// two virtual bodies that carry their body state on channel 18 - a <see cref="SwarmFauna"/> (its anchor + its
        /// census) and an <see cref="NcaCreatureFauna"/> (its pose + its wounds). Kept local: a builder colony and a
        /// substrate population (Docs/ECOSYSTEM_NETWORK_SYNC.md §3.8 says why). An opt-in on any other class is a DEAD
        /// opt-in - the client would skip seeding a species its puppets cannot show - and the Audit Stray Network
        /// Objects tool reports it as an error. A slice that teaches the stream a new class widens this, in the same
        /// commit as its opt-ins.
        /// </summary>
        public static bool StreamFlies(Fauna prefab) =>
            prefab && (prefab is LightFauna || prefab is Boid || prefab is ShapeshifterColony || prefab is WormFauna ||
                       StreamFliesVirtualBody(prefab));

        /// <summary>S5: the virtual-body classes the stream flies.</summary>
        static bool StreamFliesVirtualBody(Fauna prefab) => prefab is SwarmFauna || prefab is NcaCreatureFauna;

        // ------------------------------------------------------------------
        //  The leash's mark on the wire (FaunaExtraChannel.LeashMark)
        // ------------------------------------------------------------------

        /// <summary>The mark on the wire: the domain in bits 16-23, the glow in <see cref="Spindle.GlowQuantum"/> steps in
        /// bits 8-15, the lean x 255 in bits 0-7; no lean and no glow is 0 (wild).</summary>
        public static uint PackLeashMark(Domains domain, float lean, float glow)
        {
            uint amount = (uint)Mathf.RoundToInt(Mathf.Clamp01(lean) * 255f);
            uint lit = Spindle.QuantizeGlow(glow);
            return amount == 0 && lit == 0 ? 0u : ((uint)domain & 0xFF) << 16 | lit << 8 | amount;
        }

        public static void UnpackLeashMark(uint packed, out Domains domain, out float lean, out float glow)
        {
            domain = (Domains)((packed >> 16) & 0xFF);
            glow = ((packed >> 8) & 0xFF) * Spindle.GlowQuantum;
            lean = (packed & 0xFF) / 255f;
        }
    }
}
