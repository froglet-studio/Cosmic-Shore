using System;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using Cysharp.Threading.Tasks;
using Unity.Netcode;
using UnityEngine;
using CosmicShore.Data;
namespace CosmicShore.Gameplay
{
    public class OmniCrystalImpactor : CrystalImpactor
    {
        [SerializeField]
        VesselCrystalEffectSO[] omniCrystalShipEffects;

        [SerializeField]
        ScriptableEventCrystalStats OnCrystalCollected;

        bool IsImpacting;

        /// <summary>
        /// Omni crystals are collectible by any vessel regardless of domain.
        /// Override in <see cref="TeamCrystalImpactor"/> for strict domain matching.
        /// </summary>
        protected virtual bool IsDomainMatching(Domains domain) => !IsTurned || domain == _turnedTo;

        Domains _turnedTo;
        float _turnedUntil;

        /// <summary>True while a <see cref="TurnCoat"/> holds this crystal for one team.</summary>
        public bool IsTurned => Time.time < _turnedUntil;

        /// <summary>
        /// Hold this omni crystal for <paramref name="domain"/>'s team for <paramref name="seconds"/>: only
        /// that team collects it, and it wears that team's crystal colour (<see cref="Crystal.ChangeDomain"/>,
        /// which turns it back free when the time is up). The Urchin's Turncoat (Space level 5).
        /// </summary>
        public void TurnCoat(Domains domain, float seconds)
        {
            if (!Crystal || Crystal.IsExploding || !(seconds > 0f)) return;
            _turnedTo = domain;
            _turnedUntil = Time.time + seconds;
            Crystal.ChangeDomain(domain, seconds);
        }

        /// <summary>
        /// May a vessel of <paramref name="domain"/> collect this crystal? The same predicate the
        /// impact path enforces, exposed so a collector that is NOT a physics contact (a
        /// <see cref="CrystalRaceRing"/> threaded by its mouth) can skip a pilot the crystal would
        /// refuse anyway - rather than running the vessel's half of a pickup that never happens.
        /// </summary>
        public bool AcceptsDomain(Domains domain) => IsDomainMatching(domain);

        // Null manager = a manager-less local mint (e.g. the freestyle conveyor toy's omni pickups):
        // treat it as a local single-machine collect, never a network client.
        bool IsNetworkClient() => Crystal.CrystalManager != null && Crystal.CrystalManager.IsSpawned && !Crystal.CrystalManager.IsServer;

        protected override void AcceptImpactee(IImpactor impactee)
        {
            if (IsNetworkClient())
                return;

            if (IsImpacting)
                return;

            if (Crystal.IsExploding)
                return;

            // a hull whose touch leaves crystals alone (the Jacks netting, IHullContactGate) does not collect by contact
            if (!IsSweepDispatch && impactee is VesselImpactor gated && !gated.TakesCrystalsByContact)
                return;

            // a crystal a Soliton Tunnel carries is not in the world: nobody collects it by touch (SolitonIsolation.Seal)
            if (!IsSweepDispatch && SolitonIsolation.Sealed(Crystal))
                return;

            // Always enforce domain matching - vessels can only collect
            // crystals that belong to their domain (or unowned crystals).
            if (!IsDomainMatching(impactee.OwnDomain))
                return;
                
            
            switch (impactee)
            {
                case VesselImpactor shipImpactee:
                {
                    IsImpacting = true;
                    WaitForImpact().Forget();
                    
                    ExecuteEffect(shipImpactee);
                    RunVesselEffects(shipImpactee);

                    // The collecting pilot must FEEL the pickup on their own machine. Collection
                    // resolves server-only (above), so for a remote client's vessel every vessel
                    // effect - the Dolphin's jaw blast, the resource spend, the elemental level -
                    // ran on the server and nowhere else: that pilot saw the crystal vanish, no
                    // cone, and a meter that never emptied. Replay them on the owner. The server
                    // stays the sole authority for collection, respawn and every stat.
                    ReplayOnRemoteOwner(shipImpactee);

                    _turnedUntil = 0f; // a Turncoat hold ends with the crystal it held
                    Crystal.Respawn();
                    break;
                }
            }
        }

        /// <summary>
        /// An omni crystal was collected by this vessel, raised wherever its vessel-side effects run: on the machine that
        /// resolves the collect, and on the collecting pilot's own machine when it replays them (<see cref="ReplayOnRemoteOwner"/>).
        /// A listener that acts on its own hull checks it is that hull's simulating machine. The Meerkat's Omnicrystal
        /// ability grows its roots from it (<c>MeerkatSolitonExecutor</c>, MEERKAT.md section 7).
        /// </summary>
        public static event Action<IVesselStatus, Vector3> CollectedByVessel;

        /// <summary>
        /// Runs this crystal's vessel-side effects against one vessel, locally. Split out so the
        /// owning client can run the identical list on its own machine (see
        /// <see cref="ReplayOnRemoteOwner"/>) instead of a second, drifting implementation.
        /// </summary>
        public void RunVesselEffects(VesselImpactor shipImpactee)
        {
            var status = shipImpactee ? shipImpactee.Vessel?.VesselStatus : null;
            if (status != null) CollectedByVessel?.Invoke(status, Crystal ? Crystal.transform.position : shipImpactee.transform.position);
            if (!DoesEffectExist(omniCrystalShipEffects)) return;

            CrystalImpactData data = CrystalImpactData.FromCrystal(Crystal);
            foreach (var effect in omniCrystalShipEffects)
                effect.Execute(shipImpactee, data);
        }

        void ReplayOnRemoteOwner(VesselImpactor shipImpactee)
        {
            var manager = Crystal.CrystalManager;
            if (manager == null || !manager.IsSpawned) return;

            var vesselObject = shipImpactee.GetComponentInParent<NetworkObject>();
            if (vesselObject == null || !vesselObject.IsSpawned) return;

            // Server-owned vessels (the host's own, and every AI) already ran the effects here.
            if (vesselObject.IsOwner) return;

            manager.ReplayVesselCrystalEffects(Crystal.Id, vesselObject.NetworkObjectId,
                                               vesselObject.OwnerClientId);
        }
        
        /// <summary>
        /// True when a blast of this domain may spend this crystal. Routes through the same
        /// <see cref="IsDomainMatching"/> predicate a vessel collect uses, so
        /// <see cref="TeamCrystalImpactor"/>'s strict domain rule holds for blasts too — a blast
        /// must not be a way around a gate a hull cannot pass.
        /// </summary>
        public bool CanBlastConsume(Domains blastDomain) =>
            !IsNetworkClient() && !IsImpacting
            && Crystal != null && !Crystal.IsExploding
            && IsDomainMatching(blastDomain);

        /// <summary>
        /// Spend this crystal because a BLAST engulfed it (the Scarab's cavitation punch forging
        /// a ball). Same retirement as a vessel collect — the crystal blooms out through its own
        /// explode path and respawns, rather than popping out of existence — and the same
        /// half-second impact latch, so a growing blast cannot collect it twice.
        ///
        /// It takes the blast's domain and position instead of a vessel's, because there is no
        /// collector here: the thing that consumed the crystal is a wavefront.
        /// </summary>
        public void ConsumeByBlast(Domains blastDomain, Vector3 blastOrigin)
        {
            if (!CanBlastConsume(blastDomain)) return;

            IsImpacting = true;
            WaitForImpact().Forget();

            OnCrystalCollected?.Raise(
                new CrystalStats()
                {
                    PlayerName = string.Empty,   // a blast has no pilot standing on the crystal
                    Element = Crystal.crystalProperties.Element,
                    Value = Crystal.crystalProperties.crystalValue,
                }
            );

            Vector3 away = Crystal.transform.position - blastOrigin;
            var explode = new Crystal.ExplodeParams
            {
                Course = away.sqrMagnitude > 1e-4f ? away.normalized : Vector3.forward,
                Speed = 0f,
                PlayerName = string.Empty,
            };
            if (Crystal.CrystalManager != null)
                Crystal.NotifyManagerToExplodeCrystal(explode);
            else
                Crystal.Explode(explode);

            Crystal.Respawn();
        }

        void ExecuteEffect(VesselImpactor vesselImpactee)
        {
            var shipStatus = vesselImpactee.Vessel.VesselStatus;

            OnCrystalCollected?.Raise(
                new CrystalStats()
                {
                    PlayerName = shipStatus.PlayerName,
                    Element =  Crystal.crystalProperties.Element,
                    Value =  Crystal.crystalProperties.crystalValue,
                }
            );

            // Every vessel plays the spent-crystal payoff. (A legacy guard used to skip it for
            // the Manta — a vestige of the pre-bomb flower design that muted the exact beat
            // KABLOOM is built on; retired with the Manta spec re-cut.)
            var explode = new Crystal.ExplodeParams
            {
                Course = shipStatus.Course,
                Speed = shipStatus.Speed,
                PlayerName = shipStatus.PlayerName,
                // A hull with its own retirement carries the crystal's body itself (the Squirrel
                // morphs it into its boost ring), so only the spray is withheld — the sound and the
                // latch belong to the pickup. That animation runs from
                // VesselImpactor.ExecuteOmniCrystalImpact on every peer; this flag reaches every peer
                // on the payload the manager already broadcasts.
                SuppressHusk = vesselImpactee.OmniCrystalRetirement != null,
            };
            // Manager-less local mint (conveyor toy): explode locally so the spent-crystal
            // VFX still plays (continuity of existence) instead of the crystal popping out.
            if (Crystal.CrystalManager != null)
                Crystal.NotifyManagerToExplodeCrystal(explode);
            else
                Crystal.Explode(explode);
        }
        
        /// <summary>
        /// This is to forbid multiple impacts due to multiple vessel colliders
        /// </summary>
        async UniTask WaitForImpact()
        {
            await UniTask.WaitForSeconds(0.5f);
            IsImpacting = false;
        }
    }
}