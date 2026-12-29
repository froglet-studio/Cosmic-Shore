using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Carries the Stoat's latch BITE to the machines that must decide or apply it (<c>R_VesselActions/STOAT_LATCH.md</c>
    /// §6). The lunge is flown by the machine that simulates the hull (its owner; the server for an AI seat), which alone
    /// knows what the pilot aimed at. But:
    /// <list type="bullet">
    /// <item>a <b>creature or a giant</b> dies only on the machine that simulates fauna (the server,
    /// <see cref="FaunaNetworkSync.IsSimAuthority"/>), so the owner sends the bite point there and the server checks it
    /// and kills; every peer then sees the death through the existing fauna replication;</item>
    /// <item>a <b>rival</b>'s petals are simulated per peer, so the bite is relayed to every peer and each takes the
    /// petals off its own copy (the retired Ripple's stance); the scored hit is decided once, on the Stoat's owner.</item>
    /// </list>
    /// One message per bite, nothing per frame. Lives on the Stoat's root beside its NetworkObject. Off the network (never
    /// spawned) the executor resolves the bite itself and this is inert.
    /// </summary>
    public sealed class StoatLatchNetworkRelay : NetworkBehaviour
    {
        [Tooltip("This hull's latch (under Ship Actions). Found in children when unset.")]
        [SerializeField] StoatLatchExecutor executor;

        void Awake()
        {
            if (!executor) executor = GetComponentInChildren<StoatLatchExecutor>(true);
        }

        /// <summary>True while the hull is spawned on a network (so a bite has to travel).</summary>
        public bool IsNetworked => IsSpawned;

        /// <summary>The hull's simulating machine bit a creature or a giant at <paramref name="point"/>.</summary>
        public void SendFaunaBite(StoatLatchMath.Prey prey, Vector3 point)
        {
            if (!IsSpawned) return;
            BiteFauna_ServerRpc((byte)prey, point);
        }

        /// <summary>The hull's simulating machine bit the rival <paramref name="victim"/>.</summary>
        public void SendRivalBite(NetworkObject victim)
        {
            if (!IsSpawned || !victim) return;
            BiteRival_ServerRpc(victim);
        }

        [ServerRpc(RequireOwnership = false)] // the owner's check is ours, silent (B59): OwnerOnlyRpc
        void BiteFauna_ServerRpc(byte prey, Vector3 point, ServerRpcParams rpc = default)
        {
            if (!OwnerOnlyRpc.Accept(this, rpc)) return;
            if (executor) executor.ResolveFaunaBite((StoatLatchMath.Prey)prey, point, checkStoatIsNear: true);
        }

        [ServerRpc(RequireOwnership = false)] // B59: OwnerOnlyRpc
        void BiteRival_ServerRpc(NetworkObjectReference victim, ServerRpcParams rpc = default)
        {
            if (!OwnerOnlyRpc.Accept(this, rpc)) return;
            BiteRival_ClientRpc(victim);
        }

        [ClientRpc]
        void BiteRival_ClientRpc(NetworkObjectReference victim)
        {
            if (!executor || !victim.TryGet(out var victimObject)) return;
            var status = victimObject.GetComponentInChildren<VesselStatus>(true);
            if (status) executor.ApplyRivalBite(status);
        }
    }
}
