using CosmicShore.ScriptableObjects;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Jackstraw's end condition: the shared combat-point monitor, with the target read from
    /// <see cref="EndConditionOverridesSO.GetJackstrawStrikeTarget"/> (FrogletTools > Game Modes >
    /// End Game Conditions) - never a per-scene field.
    /// </summary>
    public class JackstrawStrikeTurnMonitor : CombatPointTurnMonitorBase
    {
        protected override string LogTag => "JackstrawStrikeMonitor";

        protected override int ResolvePointTarget()
        {
            // Per intensity: from I2 every hull starts at Charge 5 (the Magnet), and strikes come far faster.
            int intensity = gameData != null && gameData.SelectedIntensity != null
                ? gameData.SelectedIntensity.Value : 1;
            var overrides = EndConditionOverridesSO.Instance;
            return overrides != null
                ? overrides.GetJackstrawStrikeTarget(intensity)
                : EndConditionOverridesSO.DefaultJackstrawStrikeTarget;
        }
    }
}
