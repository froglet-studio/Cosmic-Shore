using System.Collections.Generic;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using CosmicShore.Utility.PerformanceBenchmark;
using Unity.Netcode;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: who writes the launch, and the record each launch leaves of what the panel
    // showed (Bidipta, 2026-12-30, Slingshot: "I choose intensity 4, it played intensity 1").
    public partial class ArcadeGameConfigureModal
    {
        /// <summary>
        /// Whether this machine writes the launch into GameDataSO. The machine that LOADS the match must: a Netcode
        /// server always loads it (<c>SceneLoader.LaunchGame</c> defers only on a connected client), so a server
        /// writes the launch even when its party list still says it is somebody's guest (a party that was left, a
        /// join that failed). It used to follow the party list alone, and such a host started the match on the AI
        /// seats left over from the match before.
        /// </summary>
        bool IsLaunchAuthority()
        {
            var nm = NetworkManager.Singleton;
            return (nm && nm.IsServer) || ShouldLocalPlayerLaunch(hostConnectionData, arcadeConfigSyncManager != null);
        }

        ArcadeLaunchTerms LaunchedTerms()
        {
            var humans = new List<Player>();
            foreach (var ip in gameData.Players)
                if (ip is Player p && p && !p.NetIsAI.Value) humans.Add(p);
            return ArcadeLaunchTerms.Launched(gameData, humans);
        }

        /// <summary>
        /// Write what the panel showed at Start, and what it launched, into the load report the launch just opened
        /// (a play test uploads it), and report a difference between the two as an error. A match whose load report
        /// carries no "Panel at Start" line was not started from this panel.
        /// </summary>
        /// <param name="launched">Null on a guest, whose machine launches nothing.</param>
        void RecordLaunch(ArcadeLaunchTerms shown, ArcadeLaunchTerms launched)
        {
            LoadInsights.Mark($"Panel at Start: {shown}");
            if (launched == null) return;

            LoadInsights.Mark($"Launched: {launched}");
            if (_lineupSeats.Count == 0) return;   // a panel without a lineup shows no seats to compare
            var difference = ArcadeLaunchTerms.FirstDifference(shown, launched);
            if (difference != null)
                CSDebug.LogError($"[ArcadeLaunch] The match launched on other terms than the panel showed: {difference}. " +
                                 $"Shown {shown}. Launched {launched}.");
        }
    }
}
