using CosmicShore.ScriptableObjects;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Undermine's end condition: the platform's networked round clock, with its length read from
    /// <see cref="EndConditionOverridesSO.GetUndermineRoundSeconds"/> (FrogletTools > Game Modes > End Game Conditions)
    /// at <see cref="StartMonitor"/> rather than from the scene's serialized <c>duration</c> - Treeline's shape.
    /// </summary>
    public class UndermineTimeTurnMonitor : NetworkTimeBasedTurnMonitor
    {
        public override void StartMonitor()
        {
            var overrides = EndConditionOverridesSO.Instance;
            SetDuration(overrides != null
                ? overrides.GetUndermineRoundSeconds()
                : EndConditionOverridesSO.DefaultUndermineRoundSeconds);
            base.StartMonitor();
        }
    }
}
