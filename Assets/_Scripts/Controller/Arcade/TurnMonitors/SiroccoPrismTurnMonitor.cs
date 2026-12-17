using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Unity.Netcode;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Turn monitor for Sirocco. The prism TARGET - how many hostile prisms a domain must
    /// destroy with the dust to win (default 60 for a one-pilot team, more for a larger one:
    /// <see cref="SiroccoArena.TargetFor"/>) - is resolved at <see cref="StartMonitor"/> from
    /// <see cref="EndConditionOverridesSO"/> (FrogletTools > Game Modes > End Game Conditions;
    /// never a per-scene field), synced to every client via NetworkVariable, and published to
    /// <see cref="GameDataSO.PrismTargetCount"/>. The turn ends (server-side) when the mode's
    /// <see cref="ScoringRuleSO.IsObjectiveReached"/> reports an active domain's destruction sum
    /// has reached the target. Structurally RampagePrismTurnMonitor with a different target
    /// getter - the same shape Salvo's monitor takes.
    /// </summary>
    public class SiroccoPrismTurnMonitor : TurnMonitor
    {
        [UnityEngine.Header("Team size")]
        [UnityEngine.Tooltip("Each pilot after the first on the LARGEST team adds this share of the prism target " +
                             "(End Game Conditions), so a 1v1 and a 3v3 last about as long. 0 = one target for " +
                             "every lobby.")]
        [UnityEngine.SerializeField, UnityEngine.Range(0f, 1f)] float extraPilotShare = 0.75f;

        readonly NetworkVariable<int> _netPrismTarget = new(0);

        void OnEnable()  => _netPrismTarget.OnValueChanged += OnPrismTargetSynced;
        void OnDisable() => _netPrismTarget.OnValueChanged -= OnPrismTargetSynced;

        void OnPrismTargetSynced(int previousValue, int newValue)
        {
            if (newValue > 0)
                gameData.PrismTargetCount = newValue;
        }

        public override void StartMonitor()
        {
            base.StartMonitor();

            if (IsServer)
            {
                var overrides = EndConditionOverridesSO.Instance;
                int baseTarget = overrides != null
                    ? overrides.GetSiroccoPrismTarget()
                    : EndConditionOverridesSO.DefaultSiroccoPrismTarget;
                int target = SiroccoArena.TargetFor(baseTarget, LargestTeam(), extraPilotShare);

                _netPrismTarget.Value = target;
                gameData.PrismTargetCount = target;

                CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, $"[SiroccoPrismMonitor] Server set prism target: {target}");
            }
            else if (_netPrismTarget.Value > 0)
            {
                // Late start on a client that already replicated the value.
                gameData.PrismTargetCount = _netPrismTarget.Value;
            }

            UpdateRemainingUI();
        }

        /// <summary>Pilots on the largest team in the match (1 when the roster is not known yet).</summary>
        int LargestTeam()
        {
            var players = gameData.Players;
            if (players == null) return 1;
            int best = 1;
            for (int i = 0; i < players.Count; i++)
            {
                var a = players[i];
                if (a == null || a.Domain == Domains.Blue) continue;
                int n = 0;
                for (int j = 0; j < players.Count; j++)
                    if (players[j] != null && players[j].Domain == a.Domain) n++;
                if (n > best) best = n;
            }
            return best;
        }

        public override bool CheckForEndOfTurn()
        {
            if (!IsServer) return false;
            return gameData.ScoringRule.IsObjectiveReached(gameData, out _);
        }

        protected override void RestrictedUpdate()
        {
            // Destruction is bursty (a pass through a stand takes dozens in a second), but the 1s display
            // tick is plenty - no per-stat event subscriptions to leak (BUGS.md B15 class).
            UpdateRemainingUI();
        }

        void UpdateRemainingUI()
        {
            if (!onUpdateTurnMonitorDisplay || gameData.ScoringRule == null) return;

            int remaining = gameData.ScoringRule.Remaining(
                gameData, gameData.LocalPlayer?.Domain ?? Domains.Blue);
            onUpdateTurnMonitorDisplay.Raise(remaining.ToString());
        }
    }
}
