using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A toy that releases a whole POPULATION through its own placement (the Spawn Matrix: a lineage clone, the species'
    /// count, banded placement). The host runs it for a guest's press (<see cref="EcologyToyRelay"/>).
    /// </summary>
    public interface IEcologyPopulationRelease
    {
        /// <summary>The cell the toy releases into, or null.</summary>
        Cell ReleaseCell { get; }

        /// <summary>Release a population of <paramref name="authored"/> (a fauna or flora config) born in
        /// <paramref name="domain"/>, on THIS peer (the host). True when it released anything.</summary>
        bool ReleasePopulationOnHost(ScriptableObject authored, Domains domain);
    }

    /// <summary>
    /// Toy-released life in a party (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S5, Docs/ECOSYSTEM_NETWORK_SYNC.md §3.9). A
    /// guest never originates a streamed species: its creatures arrive on the cell's stream and its plants as replicated
    /// slots, and a locally-born one would be life the host does not have. So a guest's toy - a Spawn Matrix press, a
    /// freestyle conveyor scene's release - ASKS the host (the stream's request channel), and the host releases it
    /// through the same toy code and the same spawn seam, where the stream and the slot list carry it to every peer.
    ///
    /// The species is named by <see cref="EcologySpeciesCatalog"/> (a Spawn Matrix lineage clone by the config it was
    /// cloned from). Solo, offline, a host, a satellite cell and a cell with no stream release locally, exactly as before.
    /// </summary>
    public static class EcologyToyRelay
    {
        static readonly List<IEcologyPopulationRelease> s_populationHosts = new();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => s_populationHosts.Clear();

        public static void RegisterPopulationHost(IEcologyPopulationRelease host)
        {
            if (host != null && !s_populationHosts.Contains(host)) s_populationHosts.Add(host);
        }

        public static void UnregisterPopulationHost(IEcologyPopulationRelease host) => s_populationHosts.Remove(host);

        /// <summary>
        /// Pure rule: a toy on THIS peer asks the host instead of releasing, exactly when the life it would release is
        /// replicated in this cell and this peer does not simulate it - the species is networked, this peer is a party
        /// guest, the cell is not a peer-local satellite, and the cell replicates that kingdom (a stream for fauna, a
        /// live slot list that names the species for flora) - and the catalog can name it. Anything else releases locally.
        /// </summary>
        public static bool ComputeGuestAsksHost(bool speciesNetworked, bool isSimAuthority, bool satelliteCell,
                                                bool cellReplicates, bool catalogNames) =>
            speciesNetworked && !isSimAuthority && !satelliteCell && cellReplicates && catalogNames;

        /// <summary>
        /// Guest side, for a fauna release. True when the request went to the host (the caller then releases nothing
        /// itself); false when this peer should release locally as before.
        /// </summary>
        public static bool TryAskHost(Cell cell, FaunaConfigurationSO config, Domains domain, Vector3? at, bool population)
        {
            if (!cell || !config) return false;
            var stream = FaunaPopulationSync.ForCell(cell);
            var catalog = stream ? stream.Catalog : null;
            ushort species = catalog ? catalog.IndexOf(config) : EcologySpeciesCatalog.None;
            if (!ComputeGuestAsksHost(config.NetworkSynced, FaunaNetworkSync.IsSimAuthority, cell.IsSatellite,
                    stream && stream.IsLiveClient, species != EcologySpeciesCatalog.None)) return false;
            return stream.ClientRequestToyRelease(EcologyToyReleaseKind.Fauna, species, domain, at, population);
        }

        /// <summary>Guest side, for a flora release (see the fauna overload).</summary>
        public static bool TryAskHost(Cell cell, FloraConfigurationSO config, Domains domain, Vector3? at, bool population)
        {
            if (!cell || !config) return false;
            var stream = FaunaPopulationSync.ForCell(cell);
            var catalog = stream ? stream.Catalog : null;
            ushort species = catalog ? catalog.IndexOf(config) : EcologySpeciesCatalog.None;
            if (!ComputeGuestAsksHost(config.NetworkSynced, FloraNetworkSync.IsSimAuthority, cell.IsSatellite,
                    stream && stream.IsLiveClient && FloraNetworkSync.CanReplicate(cell, config),
                    species != EcologySpeciesCatalog.None)) return false;
            return stream.ClientRequestToyRelease(EcologyToyReleaseKind.Flora, species, domain, at, population);
        }

        /// <summary>
        /// Host side: a guest's toy asked for <paramref name="release"/>. A POPULATION release goes to a population toy in
        /// the cell (the Spawn Matrix); a single one is born through the canonical spawn calls at the guest's point,
        /// after the same cap the guest's toy checked (re-checked here: the host's count is the true one).
        /// </summary>
        internal static void ServerRelease(Cell cell, EcologySpeciesCatalog catalog, in EcologyToyRelease release, Vector3? at)
        {
            if (!cell || !catalog) return;
            var domain = (Domains)release.Domain;
            ScriptableObject authored = release.Kind switch
            {
                EcologyToyReleaseKind.Fauna => catalog.FaunaAt(release.Species),
                EcologyToyReleaseKind.Flora => catalog.FloraAt(release.Species),
                _ => null,
            };
            if (!authored) return;

            if ((release.Flags & EcologyToyRelease.Population) != 0)
            {
                for (int i = 0; i < s_populationHosts.Count; i++)
                {
                    var host = s_populationHosts[i];
                    if (host != null && host.ReleaseCell == cell && host.ReleasePopulationOnHost(authored, domain)) return;
                }
                return;
            }

            switch (authored)
            {
                case FaunaConfigurationSO fauna when fauna.FaunaPrefab && !cell.IsFaunaAtCap(fauna):
                {
                    Vector3 point = at ?? cell.transform.position;
                    CellLifeSpawnerBase.SpawnFaunaWithDomain(cell, fauna.FaunaPrefab, point, domain, point, fauna);
                    break;
                }
                case FloraConfigurationSO flora when flora.FloraPrefab && !cell.IsFloraAtCap(flora):
                    CellLifeSpawnerBase.SpawnFlora(cell, flora.FloraPrefab, null, flora);
                    break;
            }
        }
    }
}
