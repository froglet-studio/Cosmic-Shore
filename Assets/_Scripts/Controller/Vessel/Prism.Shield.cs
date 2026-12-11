namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Read-only questions about a prism's shield, kept out of Prism.cs (over its size budget).
    /// </summary>
    public partial class Prism
    {
        /// <summary>Shielded with no deactivation pending, so another untimed <see cref="ActivateShield()"/> would
        /// change nothing but replay the shield's sound and material swap (a seed wall's crystal ripple passes such a
        /// brick over: <see cref="SerpentWallAssembler"/>).</summary>
        public bool HoldsUntimedShield => stateManager != null && stateManager.HoldsUntimedShield;
    }
}
