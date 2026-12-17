using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>What this cell's Frenzy changes about the vessels inside it (<see cref="FrenzyVesselRules"/>).</summary>
    public partial class Cell
    {
        [Header("Frenzy: what it changes for vessels")]
        [SerializeField, Tooltip("While this cell is in a Frenzy: StopTrails = no vessel lays trail; StealsDestroy = a pilot's " +
                                 "steal destroys the prism; FriendlyFire = a pilot's weapons hit their own domain's prisms. " +
                                 "Together they let a squad bring a Frenzy down (Garrett, 2026-12-17).")]
        FrenzyVesselRule frenzyVesselRules = FrenzyVesselRule.All;

        /// <summary>True while this cell is in a Frenzy and applies <paramref name="rule"/>.</summary>
        public bool AppliesFrenzyRule(FrenzyVesselRule rule) => IsInFrenzy && (frenzyVesselRules & rule) != 0;

        /// <summary>The rules this cell's Frenzy applies to vessels.</summary>
        public FrenzyVesselRule VesselRulesInFrenzy { get => frenzyVesselRules; set => frenzyVesselRules = value; }
    }
}
