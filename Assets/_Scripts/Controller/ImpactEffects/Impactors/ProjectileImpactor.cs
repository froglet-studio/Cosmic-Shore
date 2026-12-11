using CosmicShore.Gameplay;
using UnityEngine;
using CosmicShore.Data;
namespace CosmicShore.Gameplay
{
    [RequireComponent(typeof(Projectile))]
    public class ProjectileImpactor : ImpactorBase
    {
        [SerializeField] private ProjectileImpactorDataContainerSO projectileImpactorDataContainer;

        public Projectile Projectile { get; private set; }
        public override Domains OwnDomain => Projectile.OwnDomain;


        private void Awake()
        { 
            Projectile ??= GetComponent<Projectile>();
            
        }

        public void ExecuteEndEffects()
        {
            if (projectileImpactorDataContainer.ProjectileEndEffects.Length <= 0)
                return;
            
            foreach (var effect in projectileImpactorDataContainer.ProjectileEndEffects)
            {
                var e = effect; // capture per iteration - the lambda outlives the loop variable
                try { e.Execute(this, this); } catch (System.Exception ex) { ReportEffectThrow(ex, e); }   // impactee = self: end effects have none
            }
        }
        
        protected override void AcceptImpactee(IImpactor impactee)
        {    
            switch (impactee)
            {
                case VesselImpactor shipImpactee:
                    // Same ownership rule as the prism arm below: when this projectile sweeps
                    // for vessels, the swept segment query OWNS hull contact and the PhysX
                    // trigger is suppressed for it. Letting both run would double-dispatch
                    // every hull the sweep already found - and the trigger cannot stand in for
                    // the sweep anyway, because it samples one point per FIXED step (0.04 s
                    // here), which at 375 u/s is a 15 u stride across a ~6 u hull window.
                    if (Projectile.UsesSweptVesselDetection && !IsSweepDispatch)
                        break;
                    // A hull inside a Soliton Tunnel is in another dimension: a round from outside passes through it,
                    // swept or not (SolitonIsolation). Before the struck event, so a round does not stop on it either.
                    if (SolitonIsolation.Apart(Projectile.VesselStatus, shipImpactee.Vessel?.VesselStatus))
                        break;
                    // Every hull, before the domain rule below: that rule is about what the
                    // EFFECTS may hit, and a listener (the Grizzly bomb stopping on a hull) filters
                    // for itself. A listener that freezes the round halts the rest of the sweep.
                    Projectile.RaiseVesselStruck(shipImpactee);
                    if (Projectile.DisallowImpactOnVessel(shipImpactee.Vessel.VesselStatus.Domain))
                        break;
                    // The camera following the struck vessel takes the round (Docs/CAMERA_FEEL.md).
                    VesselCameraFeel.Struck(shipImpactee.Vessel.VesselStatus, transform.position);
                    if(!DoesEffectExist(projectileImpactorDataContainer.ProjectileShipEffects)) return;
                    foreach (var effect in projectileImpactorDataContainer.ProjectileShipEffects)
                    {
                        var e = effect;
                        try { e.Execute(shipImpactee, this); } catch (System.Exception ex) { ReportEffectThrow(ex, e); }
                    }
                    break;
                
                case PrismImpactor prismImpactee:
                    // When this projectile sweeps, the swept segment query OWNS prism
                    // contact and the PhysX trigger is suppressed for it. The trigger is
                    // not a second chance — it samples one point per physics step, so at
                    // these muzzle speeds it sees a few percent of the path — and letting
                    // both run would double-dispatch every prism the sweep already found.
                    if (Projectile.UsesSweptPrismDetection && !IsSweepDispatch)
                        break;
                    if (Projectile.DisallowImpactOnPrism(prismImpactee.Prism))
                        break;
                    // a prism a Soliton Tunnel carries is not in the world: the round passes through it (Prism.SetSealed)
                    if (prismImpactee.Prism && prismImpactee.Prism.IsSealed)
                        break;
                    if(!DoesEffectExist(projectileImpactorDataContainer.ProjectilePrismEffects)) return;
                    // Isolated per effect: the Urchin spike's list is [Embed, Steal, ChainFire]
                    // and the order is load-bearing, so one throwing effect must name itself
                    // loudly and let the rest of the chain run rather than silently killing it.
                    foreach (var effect in projectileImpactorDataContainer.ProjectilePrismEffects)
                    {
                        var e = effect;
                        try { e.Execute(this, prismImpactee); } catch (System.Exception ex) { ReportEffectThrow(ex, e); }
                    }

                    // SPACE < 5 default: the bullet is destroyed on its first prism impact.
                    // The level-5 'Piercing Bullets' upgrade clears the per-shot flag at fire
                    // time (restoring pierce-through). Detonating projectiles leave the flag
                    // false — their detonator owns the pool return.
                    if (Projectile.StopOnFirstPrismImpact)
                    {
                        // Death point #2. Signal BEFORE the return so a host that leaves
                        // something behind (the Sparrow turret prism's anchor) sees the
                        // impact position — this is the other half of "wherever the bullet
                        // would be destroyed".
                        Projectile.RaiseFlightEnded(stoppedByImpact: true);
                        Projectile.ReturnToFactory();
                    }
                    break;
                case OmniCrystalImpactor crystalImpactee:
                    if (!DoesEffectExist(projectileImpactorDataContainer.ProjectileCrystalEffects)) return;
                    foreach (var effect in projectileImpactorDataContainer.ProjectileCrystalEffects)
                    {
                        var e = effect;
                        try { e.Execute(this, crystalImpactee); } catch (System.Exception ex) { ReportEffectThrow(ex, e); }
                    }
                    break;
                case MineImpactor mineImpactee:
                    if(!DoesEffectExist(projectileImpactorDataContainer.ProjectileMineEffect)) return;
                    foreach (var effect in projectileImpactorDataContainer.ProjectileMineEffect)
                    {
                        var e = effect;
                        try { e.Execute(this, mineImpactee); } catch (System.Exception ex) { ReportEffectThrow(ex, e); }
                    }
                    break;
            }
        }

        private void OnValidate()
        { 
            Projectile ??= GetComponent<Projectile>();
        }
    }
}