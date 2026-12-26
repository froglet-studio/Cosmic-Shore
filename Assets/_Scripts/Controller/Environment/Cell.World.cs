using CosmicShore.Data;
using CosmicShore.Utility;
using Unity.Netcode;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The world a match is PLAYED in, when the host picked one on the launch panel (<see cref="WorldLibrarySO"/>,
    /// Docs/WORLDS_IN_MODES.md): the cell of a mode the library lists builds that world in place of the arena its scene
    /// authors. With no pick, and in every scene the library does not list, nothing here answers and the cell chooses as
    /// it always has.
    /// </summary>
    public partial class Cell
    {
        bool _worldModeLooked;
        WorldLibrarySO.Mode _worldMode;

        /// <summary>The library's entry for the mode whose scene this cell stands in, or null. By scene, not by
        /// <c>GameDataSO.GameMode</c>: a guest learns the mode in the same message that carries the world. Never a
        /// satellite, which is handed its config.</summary>
        WorldLibrarySO.Mode WorldMode
        {
            get
            {
                if (IsSatellite) return null;
                if (_worldModeLooked) return _worldMode;
                _worldModeLooked = true;
                var library = WorldLibrarySO.Load();
                _worldMode = library ? library.ModeForScene(gameObject.scene.name) : null;
                return _worldMode;
            }
        }

        /// <summary>
        /// May this cell choose its config as far as the match's world goes? Yes in every scene the library does not
        /// list, on the server (which draws the world the moment it is asked), and with no network running. A guest waits
        /// for the game config, because the choice is made once and a guest that made it early would build the mode's own
        /// arena under a host playing somewhere else.
        /// </summary>
        bool WorldChoiceReady =>
            WorldMode == null || gameData == null || gameData.World != null || DecidesWorld;

        static bool DecidesWorld
        {
            get
            {
                var network = NetworkManager.Singleton;
                return network == null || !network.IsListening || network.IsServer;
            }
        }

        /// <summary>The world this match is played in, or null for the mode's own arena (or while it is not known).</summary>
        WorldLibrarySO.World PickedWorld()
        {
            if (WorldMode == null || gameData == null) return null;
            string name = gameData.World ?? (DecidesWorld ? gameData.DrawWorld() : null);
            if (string.IsNullOrEmpty(name)) return null;
            var world = WorldLibrarySO.FindWorld(name);
            if (world == null)
                CSDebug.LogWarning($"[Cell {ID}] The match is played in '{name}', which this build's world library does " +
                                   "not hold - building the mode's own arena.");
            return world;
        }

        /// <summary>The config to build for the picked world, or null for the mode's own arena.</summary>
        CellConfigDataSO PickedWorldConfig()
        {
            var world = PickedWorld();
            if (world == null) return null;
            var own = CellConfigs is { Count: > 0 } ? CellConfigs[0] : null;
            return WorldLibrarySO.Load().ConfigFor(WorldMode, world, own);
        }

        /// <summary>Where <paramref name="count"/> pilots start when this match is played in a picked world: the spawn
        /// ring's radius and its turn about the vertical, in degrees. False = the mode's own ring stands.</summary>
        public bool TryGetWorldStart(int count, out float radius, out float turn) =>
            WorldLibrarySO.TryGetStart(PickedWorld(), count, out radius, out turn);
    }
}
