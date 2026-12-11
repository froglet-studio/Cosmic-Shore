using CosmicShore.ScriptableObjects;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Treeline's end condition: the platform's networked round clock, with its length read from
    /// <see cref="EndConditionOverridesSO.GetTreelineRoundSeconds"/> (FrogletTools > Game Modes > End Game Conditions) at
    /// <see cref="StartMonitor"/> rather than from the scene's serialized <c>duration</c> - Haul's shape.
    /// </summary>
    public class TreelineTimeTurnMonitor : NetworkTimeBasedTurnMonitor
    {
        public override void StartMonitor()
        {
            var overrides = EndConditionOverridesSO.Instance;
            SetDuration(overrides != null
                ? overrides.GetTreelineRoundSeconds()
                : EndConditionOverridesSO.DefaultTreelineRoundSeconds);
            base.StartMonitor();
        }
    }
}
