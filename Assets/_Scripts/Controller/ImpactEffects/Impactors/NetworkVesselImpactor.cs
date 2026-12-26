using Unity.Collections;
using Unity.Netcode;
using UnityEngine;
using CosmicShore.Data;
namespace CosmicShore.Gameplay
{
    [RequireComponent(typeof(VesselImpactor))]
    public partial class NetworkVesselImpactor : NetworkBehaviour, IElementalLossRelay, ISilenceRelay
    {
        [SerializeField] VesselImpactor vesselImpactor;

        public VesselImpactor VesselImpactor => vesselImpactor;

        private void Awake()
        {
            vesselImpactor ??= GetComponent<VesselImpactor>();
        }

        /// <summary>
        /// Owner-side entry point for a validated joust: this vessel (the impactee, whose
        /// skimmer a slower opponent just swept through) scored a joust point against
        /// <paramref name="impactorNetImpactor"/>'s vessel. Routed through the server and
        /// broadcast so every machine runs the confirmed effects exactly once - the
        /// server's SOAP raise is the one StatsManager records. Mirrors the crystal
        /// impact round-trip below.
        /// </summary>
        public void ReportJoust(NetworkVesselImpactor impactorNetImpactor)
        {
            ExecuteJoust_ServerRpc(impactorNetImpactor);
        }

        [ServerRpc(RequireOwnership = false)] // the owner's check is ours, silent (B59): OwnerOnlyRpc
        void ExecuteJoust_ServerRpc(NetworkBehaviourReference impactorRef, ServerRpcParams rpc = default)
        {
            if (!OwnerOnlyRpc.Accept(this, rpc)) return;
            ExecuteJoust_ClientRpc(impactorRef);
        }

        // The confirmed joust reads BOTH pilots (the local-player audio, the toast's names and
        // domains), so it keeps the crystal broadcasts' rule below for both hulls: a client still
        // loading the scene can hold either hull before its pilot is paired here, and the effects
        // then threw NullReferenceException in IVesselStatus.IsLocalUser (an "Unhandled RPC
        // exception" on Yash's guest, a Maelstrom Skim Race launch, 2026-12-02). The point itself is
        // the server's (its OnJoustCollision raise is the one StatsManager records), so a client
        // that skips here only misses its own copy of the blast.
        [ClientRpc]
        void ExecuteJoust_ClientRpc(NetworkBehaviourReference impactorRef)
        {
            if (!impactorRef.TryGet(out NetworkVesselImpactor impactorNetImpactor))
                return;

            var impactor = impactorNetImpactor.VesselImpactor;
            if (!PilotPairedHere || !impactor || !impactor.IsInitializedForImpact)
                return;

            vesselImpactor.ExecuteJoustImpact(impactor);
        }


        public void ExecuteOnHitOmniCrystal(CrystalImpactData data)
        {
            ExecuteCrystalImpact_ServerRpc(data);
        }
        
        [ServerRpc(RequireOwnership = false)] // B59: OwnerOnlyRpc
        void ExecuteCrystalImpact_ServerRpc(CrystalImpactData data, ServerRpcParams rpc = default)
        {
            if (!OwnerOnlyRpc.Accept(this, rpc)) return;
            ExecuteCrystalImpact_ClientRpc(data);
        }

        // A joining client can hold this hull before its pilot is paired with it
        // (ClientPlayerVesselInitializer's pending pairs). The local trigger path already keeps a
        // pilotless hull out of every impact (ImpactorBase's isInitialized gate); a broadcast pickup
        // keeps the same rule here, or its effects read the hull's domain off no pilot (Bug Ledger
        // E-6e925c3b8b: the Squirrel's crystal morph, and the ring laid in the Jade fallback).
        [ClientRpc]
        void ExecuteCrystalImpact_ClientRpc(CrystalImpactData data)
        {
            if (!PilotPairedHere) return;
            vesselImpactor.ExecuteOmniCrystalImpact(data);
        }
        
        public void ExecuteOnHitElementalCrystal(CrystalImpactData data)
        {
            ExecuteElementalCrystalImpact_ServerRpc(data);
        }

        [ServerRpc(RequireOwnership = false)] // B59: OwnerOnlyRpc
        void ExecuteElementalCrystalImpact_ServerRpc(CrystalImpactData data, ServerRpcParams rpc = default)
        {
            if (!OwnerOnlyRpc.Accept(this, rpc)) return;
            ExecuteElementalCrystalImpact_ClientRpc(data);
        }

        [ClientRpc]
        void ExecuteElementalCrystalImpact_ClientRpc(CrystalImpactData data)
        {
            if (!PilotPairedHere) return;   // same rule as the omni pickup above
            vesselImpactor.ExecuteElementalCrystalImpact(data);
        }

        // ── Combat petal transfer (IElementalLossRelay) ──────────────────────
        //
        // Element levels are OWNER state: NetElementLevels is owner-write, and a take from any
        // other copy of this hull changes nothing anybody reads. So a combat take is settled
        // here, on the owner, as the attacker's owner saw the hit (ElementalTransfer type doc):
        //
        //   attacker's owner ──RelayTakeToOwner──> [owner here?] settle
        //                    └─CombatTake_ServerRpc─> [server owns it?] settle
        //                                          └─CombatTake_ClientRpc ─(owner only)─> settle
        //   EJECT: settle ── mint locally ── PublishEject_ServerRpc ── PublishEject_ClientRpc ─(not owner)─> mint
        //   STEAL: settle ── payee.RelayGrantToOwner ──> [payee owned here?] grant
        //                                            └─GrantSteal_ServerRpc─> [server owns it?] grant
        //                                                                  └─GrantSteal_ClientRpc ─(owner only)─> grant
        //
        // The ServerRpc + targeted ClientRpc pair is the ExecuteJoust shape above, narrowed to one
        // recipient with ClientRpcParams (MultiplayerMiniGameControllerBase does the same). Every
        // hop runs on the main thread, as every NGO RPC does.

        public bool IsNetworked => IsSpawned;
        public bool IsOwnedHere => IsSpawned && IsOwner;

        public int RelayTakeToOwner(ElementalTransferForm form, int elementMask, float normalizedAmountPerElement,
                                    Vector3 impactVelocity, ElementalDebuffSources source, IElementalLossRelay payee,
                                    string attackerName)
        {
            if (normalizedAmountPerElement <= 0f || elementMask == 0) return 0;

            // A steal pays a hull that this relay can name on the wire. Anything else - an eject, or
            // a steal whose payee is not a network hull - ejects, the conserving fallback
            // ElementalTransfer.Apply also takes when a steal has nobody to pay.
            var payeeImpactor = form == ElementalTransferForm.Steal ? payee as NetworkVesselImpactor : null;
            bool steal = payeeImpactor != null && payeeImpactor.IsSpawned;

            if (IsOwner)
                return SettleTakeAsOwner(steal, elementMask, normalizedAmountPerElement, impactVelocity, source,
                                         steal ? payeeImpactor : null, attackerName);

            // The attacker's name rides along so the victim's owner can credit the settled take in the
            // petal ledger (ElementalTransfer.CreditTake): the owner is the only machine that knows
            // how many petals came loose, and it has no other way to know whose hit it was.
            var wireName = WireName(attackerName);
            if (steal)
                CombatSteal_ServerRpc(elementMask, normalizedAmountPerElement, source, payeeImpactor, wireName);
            else
                CombatEject_ServerRpc(elementMask, normalizedAmountPerElement, impactVelocity, source, wireName);
            return 0;
        }

        // RequireOwnership = false on every forwarding ServerRpc here: the CALLER is the attacker's
        // owner (or, for a grant, the victim's), which by construction does not own this hull. The
        // server only forwards; the owner's AccrueElementalLoss still clamps the take to what is
        // held and honours a ward.
        [ServerRpc(RequireOwnership = false)]
        void CombatEject_ServerRpc(int elementMask, float normalizedAmountPerElement, Vector3 impactVelocity,
                                   ElementalDebuffSources source, FixedString128Bytes attackerName)
        {
            // The server owns every AI hull and the host's own; settle without a further hop.
            if (IsOwner)
            {
                SettleTakeAsOwner(false, elementMask, normalizedAmountPerElement, impactVelocity, source, null,
                                  attackerName.ToString());
                return;
            }

            CombatEject_ClientRpc(elementMask, normalizedAmountPerElement, impactVelocity, source, attackerName,
                                  ToOwner());
        }

        [ClientRpc]
        void CombatEject_ClientRpc(int elementMask, float normalizedAmountPerElement, Vector3 impactVelocity,
                                   ElementalDebuffSources source, FixedString128Bytes attackerName,
                                   ClientRpcParams rpcParams = default)
        {
            // Ownership can move while the RPC is in flight (Hijack's swap). The pilot who was
            // shot no longer flies this hull, and its levels are no longer this machine's to publish.
            if (!IsOwner) return;
            SettleTakeAsOwner(false, elementMask, normalizedAmountPerElement, impactVelocity, source, null,
                              attackerName.ToString());
        }

        [ServerRpc(RequireOwnership = false)]
        void CombatSteal_ServerRpc(int elementMask, float normalizedAmountPerElement, ElementalDebuffSources source,
                                   NetworkBehaviourReference payeeRef, FixedString128Bytes attackerName)
        {
            if (IsOwner)
            {
                SettleStealFromWire(elementMask, normalizedAmountPerElement, source, payeeRef, attackerName);
                return;
            }

            CombatSteal_ClientRpc(elementMask, normalizedAmountPerElement, source, payeeRef, attackerName, ToOwner());
        }

        [ClientRpc]
        void CombatSteal_ClientRpc(int elementMask, float normalizedAmountPerElement, ElementalDebuffSources source,
                                   NetworkBehaviourReference payeeRef, FixedString128Bytes attackerName,
                                   ClientRpcParams rpcParams = default)
        {
            if (!IsOwner) return;   // ownership moved in flight, as above
            SettleStealFromWire(elementMask, normalizedAmountPerElement, source, payeeRef, attackerName);
        }

        void SettleStealFromWire(int elementMask, float normalizedAmountPerElement, ElementalDebuffSources source,
                                 NetworkBehaviourReference payeeRef, FixedString128Bytes attackerName)
        {
            // A payee that despawned in flight cannot be paid; the take then ejects so the petals
            // stay in play rather than vanishing. It is still the attacker's take in the ledger.
            payeeRef.TryGet(out NetworkVesselImpactor payee);
            SettleTakeAsOwner(payee != null, elementMask, normalizedAmountPerElement, Vector3.zero, source, payee,
                              attackerName.ToString());
        }

        int SettleTakeAsOwner(bool steal, int elementMask, float normalizedAmountPerElement, Vector3 impactVelocity,
                              ElementalDebuffSources source, NetworkVesselImpactor payee, string attackerName)
        {
            var victim = VesselStatusHere;
            if (victim == null) return 0;

            uint packed = ElementalTransfer.SettleTake(victim, elementMask, normalizedAmountPerElement, source,
                                                       attackerName);
            if (packed == 0u) return 0;   // warded, empty, or still accruing toward a whole petal

            if (steal && payee != null)
            {
                payee.RelayGrantToOwner(packed);
            }
            else
            {
                ElementalTransfer.EjectSettled(victim, packed, impactVelocity);
                PublishEject_ServerRpc(packed, impactVelocity);
            }
            return ElementalTransfer.TotalPetals(packed);
        }

        // Owner-only (the default): only the owner settled anything, so only the owner may
        // announce crystals. The levels themselves travel on NetElementLevels, not here.
        [ServerRpc(RequireOwnership = false)] // B59: OwnerOnlyRpc
        void PublishEject_ServerRpc(uint packedPetals, Vector3 impactVelocity, ServerRpcParams rpc = default)
        {
            if (!OwnerOnlyRpc.Accept(this, rpc)) return;
            PublishEject_ClientRpc(packedPetals, impactVelocity);
        }

        [ClientRpc]
        void PublishEject_ClientRpc(uint packedPetals, Vector3 impactVelocity)
        {
            if (IsOwner) return;   // the owner minted its own when it settled
            ElementalTransfer.EjectSettled(VesselStatusHere, packedPetals, impactVelocity);
        }

        /// <summary>The PAY half of a relayed steal: this hull is the thief, and the victim's owner
        /// has settled what came loose. Granted on this hull's owner only, because a grant to any
        /// other copy is overwritten by the owner's NetElementLevels.</summary>
        public void RelayGrantToOwner(uint packedPetals)
        {
            if (packedPetals == 0u) return;
            if (IsOwner)
            {
                ElementalTransfer.GrantSettled(VesselStatusHere, packedPetals);
                return;
            }
            GrantSteal_ServerRpc(packedPetals);
        }

        [ServerRpc(RequireOwnership = false)]
        void GrantSteal_ServerRpc(uint packedPetals)
        {
            if (IsOwner)
            {
                ElementalTransfer.GrantSettled(VesselStatusHere, packedPetals);
                return;
            }
            GrantSteal_ClientRpc(packedPetals, ToOwner());
        }

        [ClientRpc]
        void GrantSteal_ClientRpc(uint packedPetals, ClientRpcParams rpcParams = default)
        {
            // Ownership moved in flight (Hijack's swap): the pilot who stole no longer flies this
            // hull. The petals already left the victim, so this is the one case that does not
            // conserve; it needs an ownership swap inside one round trip.
            if (!IsOwner) return;
            ElementalTransfer.GrantSettled(VesselStatusHere, packedPetals);
        }

        // ── Petal ledger (ElementalTransfer.CreditTake, PetalLedger) ─────────────────
        //
        // A take is credited on the victim's OWNER, the one machine that knows how many petals came
        // loose. The ledger StatsManager scores from is the server's, so a client owner forwards it.
        // Owner-only RPC: a client can only report what its OWN hull lost.

        public void ReportPetalsTaken(string attackerName, int petals)
        {
            if (petals <= 0 || string.IsNullOrEmpty(attackerName)) return;
            if (!IsSpawned || IsServer)
            {
                PetalLedger.Record(attackerName, VesselStatusHere?.PlayerName, petals);
                return;
            }
            PetalsTaken_ServerRpc(WireName(attackerName), petals);
        }

        [ServerRpc(RequireOwnership = false)] // B59: OwnerOnlyRpc
        void PetalsTaken_ServerRpc(FixedString128Bytes attackerName, int petals, ServerRpcParams rpc = default)
        {
            if (!OwnerOnlyRpc.Accept(this, rpc)) return;
            PetalLedger.Record(attackerName.ToString(), VesselStatusHere?.PlayerName, petals);
        }

        /// <summary>A player name on the wire, the width <c>Player.NetName</c> carries; an over-long
        /// name is cut rather than throwing inside a hit.</summary>
        static FixedString128Bytes WireName(string name)
        {
            var wire = new FixedString128Bytes();
            if (!string.IsNullOrEmpty(name)) wire.CopyFromTruncated(name);
            return wire;
        }

        // ── Silence (ISilenceRelay, Docs/ElementalAbilitySystem/SILENCE.md) ─────────
        //
        // A scored hit silences its victim when it is ADMITTED, and only the machine that decides
        // the hit admits it - the attacker's owner, which usually does not own this hull. Every peer
        // has to refuse the same hits (prism damage is simulated on every peer), so the decider sends
        // the EXTENSION it applied, and each other peer extends its own copy of the window by the
        // same amount. An extension rather than an absolute time: two attackers on two machines can
        // each land one inside the same window, and both must count.

        public void PublishSilence(float addSeconds)
        {
            if (!IsSpawned || addSeconds <= 0f) return;
            PublishSilence_ServerRpc(addSeconds);
        }

        // RequireOwnership = false: the sender is the hit's decider, not this hull's owner.
        [ServerRpc(RequireOwnership = false)]
        void PublishSilence_ServerRpc(float addSeconds, ServerRpcParams rpcParams = default) =>
            PublishSilence_ClientRpc(addSeconds, rpcParams.Receive.SenderClientId);

        [ClientRpc]
        void PublishSilence_ClientRpc(float addSeconds, ulong decidedBy)
        {
            // The decider extended its own copy when it admitted the hit.
            if (NetworkManager != null && NetworkManager.LocalClientId == decidedBy) return;
            // With no pilot paired here the window would be kept under no name ("No-name", in the Jade
            // fallback) and log "No Player found to get domain!" (Bug Ledger E-6e925c3b8b, a guest still
            // loading a Maelstrom, 2026-12-02). This peer's copy of the window then starts with the next
            // hit it hears of once the pilot is paired.
            if (!PilotPairedHere) return;
            var status = VesselStatusHere;
            if (status != null) VesselSilence.ExtendBy(status, addSeconds);
        }

        IVesselStatus VesselStatusHere => vesselImpactor ? vesselImpactor.Vessel?.VesselStatus : null;

        /// <summary>
        /// True once this hull's pilot is paired on THIS machine. A client still loading a scene can hold
        /// the hull before then (ClientPlayerVesselInitializer's pending pairs), and anything that reads
        /// the pilot - its name, its domain, whether it is the local player - then reads no pilot. Every
        /// ClientRpc sent to all peers that reads the pilot returns early while this is false;
        /// NetworkVesselImpactorRpcTests fails on one that does not.
        /// </summary>
        bool PilotPairedHere => vesselImpactor && vesselImpactor.IsInitializedForImpact;

        ClientRpcParams ToOwner() => new ClientRpcParams
        {
            Send = new ClientRpcSendParams { TargetClientIds = new[] { OwnerClientId } }
        };

        void OnValidate()
        {
            vesselImpactor ??= GetComponent<VesselImpactor>();
        }
    }
}