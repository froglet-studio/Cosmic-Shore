using CosmicShore.ScriptableObjects;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Ends a Hotseat match when its clock runs out. The length is the End Game Conditions window's
    /// (<see cref="EndConditionOverridesSO.GetHotseatRoundSeconds"/>), Haul's shape.
    /// </summary>
    public class HotseatTurnMonitor : NetworkTimeBasedTurnMonitor
    {
        public override void StartMonitor()
        {
            var overrides = EndConditionOverridesSO.Instance;
            SetDuration(overrides != null
                ? overrides.GetHotseatRoundSeconds()
                : EndConditionOverridesSO.DefaultHotseatRoundSeconds);
            base.StartMonitor();
        }
    }
}
