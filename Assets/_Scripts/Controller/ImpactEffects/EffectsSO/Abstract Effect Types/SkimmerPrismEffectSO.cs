
namespace CosmicShore.Gameplay
{
    public abstract class SkimmerPrismEffectSO : ImpactEffectSO
    {
        public abstract void Execute(SkimmerImpactor impactor, PrismImpactor prismImpactee);

        /// <summary>Whether running this effect makes the contact a SKIM the pilot feels: the camera's skim nudge
        /// and rumble, and the skim's start time. False for a quiet bookkeeping effect, so adding one to a skimmer
        /// that had no prism effects (the Serpent's wall wake) does not change how that vessel's skims feel.</summary>
        public virtual bool FeelsLikeASkim => true;
    }
}
