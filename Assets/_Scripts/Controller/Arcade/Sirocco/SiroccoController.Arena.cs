using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The flues in the world (SIROCCO.md "The flues"): every peer lays <see cref="SiroccoArena"/>'s tubes for the
    /// rung at the cell's centre when the countdown ends. The slabs are neutral (<see cref="Domains.Blue"/>), hostile
    /// to every team's dust, so a slab destroyed scores like any hostile prism. An AI's flue run is steering only; its
    /// dust is already on for the whole turn. Nothing here reads or writes a vessel, and Rampage's cell is not edited.
    /// </summary>
    public partial class SiroccoController
    {
        const string ArenaOwnerId = "SiroccoFlues";

        readonly DustTubeField _flues = new(ArenaOwnerId);

        /// <summary>Peer-local and identical everywhere: the layout is a pure function of the rung.</summary>
        void LayArena()
        {
            var prefab = settings ? settings.arenaPrism : null;
            if (!prefab)
            {
                _flues.Clear();
                CSDebug.LogWarning("[SiroccoController] SiroccoSettings has no arena prism; the flues are not laid.");
                return;
            }

            int intensity = gameData.SelectedIntensity != null ? gameData.SelectedIntensity.Value : 1;
            _flues.Lay(prefab, SiroccoArena.ForIntensity(intensity),
                arenaCell ? arenaCell.transform.position : Vector3.zero);
        }

        void ClearArena() => _flues.Clear();

        /// <summary>One line when the match ends, on the [Arcade] channel (off unless switched on in FrogletTools >
        /// Toolbox > Logging): the numbers the target and the flues were sized on paper against.</summary>
        void LogMatchSummary(Domains winner, float seconds)
        {
            if (!CSDebug.IsVerbose(CSLogChannel.ArcadeMatch)) return;
            int intensity = gameData.SelectedIntensity != null ? gameData.SelectedIntensity.Value : 1;
            var scores = new System.Text.StringBuilder();
            int dc = Mathf.Clamp(gameData.RequestedDomainCount, 1, GameDataSO.ActiveDomains.Length);
            for (int i = 0; i < dc; i++)
            {
                var d = GameDataSO.ActiveDomains[i];
                scores.Append(i == 0 ? "" : ", ").Append(d).Append(' ').Append(rule.DomainValue(gameData, d));
            }
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[Sirocco] I{intensity} ended at {seconds:F0} s, {winner} won: target {gameData.PrismTargetCount}, " +
                $"prisms destroyed {scores}; pilots {gameData.Players.Count}; flues {_flues.Summary()}.");
        }

        /// <summary>The point an AI flies for on a flue run, or false when no flue has enough left for its team
        /// (it then flies the forest, as before).</summary>
        bool TryFlueTarget(IPlayer pilot, int seat, Vector3 position, Vector3 forward, out Vector3 target)
        {
            target = default;
            if (settings.aiTubeLegSeconds <= 0f || _flues.TubeCount == 0) return false;

            // A run that ended this frame (out of the bore, or given up) starts the next flue at once.
            for (int attempt = 0; attempt < 2; attempt++)
            {
                if (_flues.TryRunTarget(pilot, seat, position, forward, pilot.Domain, settings.aiFlueMinStanding,
                        settings.aiTubeArriveDistance, settings.aiTubeLegSeconds, out target, out bool finished))
                    return true;
                if (!finished) return false;
            }
            return false;
        }
    }
}
