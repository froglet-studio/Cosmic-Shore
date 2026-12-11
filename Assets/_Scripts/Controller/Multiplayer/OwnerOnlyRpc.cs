using Unity.Netcode;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The server's own "did the owner send this?" check for a vessel's ServerRpc, in place of Netcode's
    /// (B59, <c>Docs/PartySystem/BUGS.md</c>).
    ///
    /// <para>Why: at a scene exit the host takes each guest's vessel back before it despawns it
    /// (<see cref="SceneExitDespawn"/>, B53). The guest goes on pressing until that hand-over reaches it, so the
    /// presses it sent in the last round trip reach a host that now owns the ship. Netcode checks an owner-only
    /// RPC against the owner at ARRIVAL, drops each of those presses and logs an error for every one
    /// (<c>Rpc message received from a client without permission to perform this operation!</c>: 14 on one host
    /// in <c>yskha+belac+owner+gradi-20261205_194756</c>). Nothing is wrong: a late press for a ship that is
    /// leaving is expected and must simply be ignored.</para>
    ///
    /// <para>So such an RPC is declared <c>[ServerRpc(RequireOwnership = false)]</c>, takes a
    /// <see cref="ServerRpcParams"/>, and starts with <c>if (!OwnerOnlyRpc.Accept(this, rpc)) return;</c>. The rule
    /// is the same as before (only the owner's call runs); the drop is silent. The sender still checks
    /// <c>IsOwner</c> before it sends, as it did.</para>
    /// </summary>
    public static class OwnerOnlyRpc
    {
        /// <summary>True when the client that sent the RPC is the object's owner on the server right now.</summary>
        public static bool SentByOwner(ulong senderClientId, ulong ownerClientId) => senderClientId == ownerClientId;

        /// <summary>Server side, first line of the RPC body: false for a call from anyone but the owner.</summary>
        public static bool Accept(NetworkBehaviour behaviour, in ServerRpcParams rpc) =>
            SentByOwner(rpc.Receive.SenderClientId, behaviour.OwnerClientId);
    }
}
