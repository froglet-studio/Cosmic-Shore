using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Loom in the world (TAPESTRY.md "The Loom"): every peer lays <see cref="TapestryArena"/>'s spools for the
    /// rung round the cell's centre when the countdown ends, with the crystal scatter. The slabs are neutral
    /// (<see cref="Domains.Blue"/>), so they are in nobody's standing volume until a Tiger Moth's dust steals them.
    /// An AI's spool run is steering and the mode switch, nothing else. Nothing here reads or writes a vessel.
    /// </summary>
    public partial class TapestryController
    {
        const string ArenaOwnerId = "TapestryLoom";

        readonly DustTubeField _spools = new(ArenaOwnerId);

        Vector3 ArenaCentre => arenaCell ? arenaCell.transform.position : Vector3.zero;

        /// <summary>Peer-local and identical everywhere: the layout is a pure function of the rung.</summary>
        void LayArena()
        {
            var prefab = settings ? settings.arenaPrism : null;
            if (!prefab)
            {
                _spools.Clear();
                CSDebug.LogWarning("[TapestryController] TapestrySettings has no arena prism; the Loom is not laid.");
                return;
            }

            int intensity = gameData.SelectedIntensity != null ? gameData.SelectedIntensity.Value : 1;
            _spools.Lay(prefab, TapestryArena.ForIntensity(intensity), ArenaCentre);
        }

        void ClearArena() => _spools.Clear();

        /// <summary>One line when the match ends, on the [Arcade] channel (off unless switched on in FrogletTools >
        /// Toolbox > Logging): standing and stolen volume by team, and what became of the spools.</summary>
        void LogMatchSummary(Domains winner, float seconds)
        {
            if (!CSDebug.IsVerbose(CSLogChannel.ArcadeMatch)) return;
            int intensity = gameData.SelectedIntensity != null ? gameData.SelectedIntensity.Value : 1;
            var scores = new System.Text.StringBuilder();
            int dc = Mathf.Clamp(gameData.RequestedDomainCount, 1, GameDataSO.ActiveDomains.Length);
            for (int i = 0; i < dc; i++)
            {
                var d = GameDataSO.ActiveDomains[i];
                float stolen = 0f;
                var list = gameData.RoundStatsList;
                for (int s = 0; s < list.Count; s++)
                    if (list[s] != null && list[s].Domain == d) stolen += list[s].VolumeStolen;
                scores.Append(i == 0 ? "" : ", ").Append(d).Append(" standing ").Append(rule.DomainValue(gameData, d))
                      .Append(" (stolen ").Append(Mathf.RoundToInt(stolen)).Append(')');
            }
            float slab = TapestryArena.SlabVolume(TapestryArena.ForIntensity(intensity));
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[Tapestry] I{intensity} ended at {seconds:F0} s, {winner} won: volume {scores}; " +
                $"pilots {gameData.Players.Count}; a slab is {slab:F0}; spools {_spools.Summary()}.");
        }

        /// <summary>
        /// A painting AI's spool run: true with the point to fly for while it is on one. A run is due every
        /// <see cref="TapestrySettingsSO.aiClaimEverySeconds"/> of painting, and at GO; <paramref name="nextClaim"/>
        /// is that bot's clock. False when no run is due, or no spool has cloth left for its team.
        /// </summary>
        bool TryClaimTarget(IPlayer pilot, int seat, Vector3 position, Vector3 forward, ref float nextClaim,
            out Vector3 target)
        {
            target = default;
            if (settings.aiClaimEverySeconds <= 0f || _spools.TubeCount == 0 || Time.time < nextClaim) return false;

            if (_spools.TryRunTarget(pilot, seat, position, forward, pilot.Domain, settings.aiClaimMinStanding,
                    settings.aiTubeArriveDistance, settings.aiTubeLegSeconds, out target, out _))
                return true;

            // The run ended (out of the bore, given up, or nothing left to take): paint until the next one is due.
            nextClaim = Time.time + settings.aiClaimEverySeconds;
            return false;
        }
    }
}
