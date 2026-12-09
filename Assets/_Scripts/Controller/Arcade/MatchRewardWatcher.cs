using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.UI;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Tells the generic rewards (<see cref="GenericRewards"/>, Frogma Rev 186) each time an arcade or arena match ends on
    /// this machine, and whether this player won: First win and On a roll are earned here, and open in the app shell
    /// after the scoreboard, once the menu is at rest. Attached by <see cref="MultiplayerMiniGameControllerBase"/> on
    /// every peer, as <see cref="MatchReporter"/> is. A match counts once, however often its winner is announced.
    /// </summary>
    public sealed class MatchRewardWatcher : MonoBehaviour
    {
        GameDataSO _gameData;
        bool _subscribed;
        bool _counted;

        public static void Attach(GameObject host, GameDataSO gameData)
        {
            if (!gameData) return;
            if (!host.TryGetComponent(out MatchRewardWatcher watcher))
                watcher = host.AddComponent<MatchRewardWatcher>();
            watcher.Bind(gameData);
        }

        void Bind(GameDataSO gameData)
        {
            _gameData = gameData;
            if (_subscribed) return;
            _gameData.OnMiniGameTurnStarted.OnRaised += HandleTurnStarted;
            _gameData.OnWinnerCalculated.OnRaised += HandleWinnerCalculated;
            _gameData.OnResetForReplay.OnRaised += HandleTurnStarted;
            _subscribed = true;
        }

        void OnDestroy()
        {
            if (!_subscribed) return;
            _gameData.OnMiniGameTurnStarted.OnRaised -= HandleTurnStarted;
            _gameData.OnWinnerCalculated.OnRaised -= HandleWinnerCalculated;
            _gameData.OnResetForReplay.OnRaised -= HandleTurnStarted;
            _subscribed = false;
        }

        void HandleTurnStarted() => _counted = false;

        void HandleWinnerCalculated()
        {
            if (_counted) return;
            _counted = true;
            GenericRewards.NoteMatchFinished(DidLocalPlayerWin());
        }

        /// <summary>The same local-win check as <see cref="GameModeProgressionService"/>'s and the end-game reveal's:
        /// a domain mode's server-set winning domain, else the per-domain stats winner.</summary>
        bool DidLocalPlayerWin()
        {
            if (_gameData.LocalPlayer == null) return false;
            if (_gameData.WinnerDomain != Domains.Blue)
                return _gameData.LocalPlayer.Domain == _gameData.WinnerDomain;
            return _gameData.IsLocalDomainWinner(out _);
        }
    }
}
