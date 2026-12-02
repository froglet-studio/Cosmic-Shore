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
