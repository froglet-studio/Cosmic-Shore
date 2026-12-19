namespace CosmicShore.Gameplay
{
    /// <summary>
    /// What a PROJECTILE does to an omni crystal it touches. Collection stays a vessel's (the crystal's
    /// own impactor ignores rounds); this row is for abilities that act on a crystal at range, such as
    /// the Urchin's Turncoat (Space level 5).
    /// </summary>
    public abstract class ProjectileCrystalEffectSO : ImpactEffectSO
    {
        public abstract void Execute(ProjectileImpactor impactor, OmniCrystalImpactor crystalImpactee);
    }
}
