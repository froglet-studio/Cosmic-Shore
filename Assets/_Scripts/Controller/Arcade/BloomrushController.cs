using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Bloomrush, the Manta's Mass-Space game: Brood Rush's rule in the Manta's cactus reefs
    /// (Garrett, 2026-11-17, Docs/ArcadeRestructure/PLAN.md; built on Yash's decision, 2026-12-01). Every 30 s wave
    /// that hatches under a team's nucleus claim scores it a brood and the first team to the wave target wins. The
    /// Manta lays trail inside the nucleus to claim it and blooms rival mass out of it.
    ///
    /// <para>The race, the results and the VC + VD books are <see cref="BroodRushController"/>'s, unchanged. This class
    /// adds only what is Bloomrush's: the I3 team crystals of BOTH its elements (the platform's ladder lays one element
    /// and stands down for a two-element game) and where the AI seats steer. The four reefs, their wave clock
    /// (<see cref="SpawnProfileSO.ScoredWaveClock"/>) and the I4 creatures are the cell's own configs. Nothing here
    /// touches the vessel: the per-intensity fuse this mode used to set is gone.</para>
    /// </summary>
    public class BloomrushController : BroodRushController
    {
        [Header("Arena")]
        [Tooltip("The reef cell: its nucleus is what the AI seats steer into.")]
        [SerializeField] Cell arenaCell;

        [Header("AI seats (steering only)")]
        [Tooltip("How far out from the nucleus centre an AI picks its next laying point, as a fraction of the nucleus " +
                 "radius. Below 1 keeps every point inside the claim.")]
        [SerializeField, Range(0.1f, 0.95f)] float aiLayRadiusFraction = 0.7f;

        [Tooltip("An AI picks a new laying point once it is this close to the last one, in units.")]
        [SerializeField, Min(1f)] float aiLayArriveDistance = 60f;

        [Tooltip("An AI also picks a new laying point after this many seconds, so a wide turn never orbits one point.")]
        [SerializeField, Min(0.5f)] float aiLayRepickSeconds = 5f;

        readonly BloomrushTeamCrystals _teamCrystals = new();
        readonly BloomrushPilots _pilots = new();

        /// <summary>Two elements, so this mode lays its own (<see cref="BloomrushTeamCrystals"/>).</summary>
        public override bool LaysOwnLadderCrystals => true;

        public override void OnNetworkSpawn()
        {
            base.OnNetworkSpawn();
            gameData.OnMiniGameTurnStarted.OnRaised += HandleBloomrushTurnStarted;
            gameData.OnMiniGameTurnEnd.OnRaised += HandleBloomrushTurnEnded;
        }

        public override void OnNetworkDespawn()
        {
            gameData.OnMiniGameTurnStarted.OnRaised -= HandleBloomrushTurnStarted;
            gameData.OnMiniGameTurnEnd.OnRaised -= HandleBloomrushTurnEnded;
            _teamCrystals.Clear();
            _pilots.Disarm();
            base.OnNetworkDespawn();
        }

        void HandleBloomrushTurnStarted()
        {
            // Every peer lays the same crystals: they are local objects at seeded places.
            _teamCrystals.Lay(this, gameData);
            if (IsServer)
                _pilots.Arm(gameData, arenaCell, aiLayRadiusFraction, aiLayArriveDistance, aiLayRepickSeconds);
        }

        void HandleBloomrushTurnEnded() => _pilots.Disarm();

        void Update() => _teamCrystals.Regrow(LadderCrystalRegrowSeconds);
    }
}
