using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using Unity.Netcode;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Ends a Hotseat match when a pilot reaches the point target. The target is the End Game Conditions window's,
    /// resolved on the server at the start and replicated to <see cref="CosmicShore.Utility.GameDataSO.GoalTargetCount"/>.
    /// The display shows the points the local pilot still needs.
    /// </summary>
    public class HotseatTurnMonitor : TurnMonitor
    {
        readonly NetworkVariable<int> _netTarget = new(0);

        void OnEnable() => _netTarget.OnValueChanged += OnTargetSynced;
        void OnDisable() => _netTarget.OnValueChanged -= OnTargetSynced;

        void OnTargetSynced(int previousValue, int newValue)
        {
            if (newValue > 0) gameData.GoalTargetCount = newValue;
        }

        public override void StartMonitor()
        {
            base.StartMonitor();

            if (IsServer)
            {
                var overrides = EndConditionOverridesSO.Instance;
                _netTarget.Value = overrides != null
                    ? overrides.GetHotseatPointTarget()
                    : EndConditionOverridesSO.DefaultHotseatPointTarget;
            }
            if (_netTarget.Value > 0) gameData.GoalTargetCount = _netTarget.Value;

            RestrictedUpdate();
        }

        public override bool CheckForEndOfTurn() =>
            IsServer && gameData.ScoringRule.IsObjectiveReached(gameData, out _);

        protected override void RestrictedUpdate()
        {
            if (!onUpdateTurnMonitorDisplay || gameData.ScoringRule == null) return;
            int remaining = gameData.ScoringRule.Remaining(gameData, gameData.LocalPlayer?.Domain ?? Domains.Blue);
            onUpdateTurnMonitorDisplay.Raise(remaining.ToString());
        }
    }
}
