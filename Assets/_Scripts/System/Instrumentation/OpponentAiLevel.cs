using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using Unity.Netcode;

namespace CosmicShore.Core
{
    /// <summary>
    /// <c>ai_difficulty</c>: the level the AI OPPONENTS (AI on another domain than the local player's) flew, or null when
    /// none opposed the player. One reader for every place that names it - game_completed / match_abandoned
    /// (<see cref="AnalyticsServiceFacade"/>) and the scoreboard's coop pair rung (<c>ScoreboardCoopRung</c>), so the rung
    /// a pair sees is the level the analytics' coop pair ladder counts. The seating machine reads each pilot's stamp
    /// (<see cref="GameDataSO.AIDifficultyFor"/>); a GUEST reads the level the server replicated on each pilot
    /// (<c>Player.NetAIDifficulty</c>) and names nothing when one has none.
    /// </summary>
    public static class OpponentAiLevel
    {
        public static string Label(GameDataSO gameData)
        {
            if (gameData == null)
                return null;
            bool authority = IsMatchAuthority();
            var local = gameData.LocalPlayer;
            var players = gameData.Players;
            if (players == null)
                return null;
            var levels = new List<AIDifficulty>();
            var stamped = new List<int>();
            foreach (var player in players)
            {
                if (!UnityLiveness.Alive(player) || !player.IsInitializedAsAI)
                    continue;
                if (local != null && player.Domain == local.Domain)
                    continue;
                if (authority)
                    levels.Add(gameData.AIDifficultyFor(player));
                else
                    stamped.Add(player is Player networked ? networked.NetAIDifficulty.Value : 0);
            }

            return authority ? MatchStanding.AiDifficultyLabel(levels) : MatchStanding.StampedAiDifficultyLabel(stamped);
        }

        /// <summary>True on the host or server, and in a game with no network session at all.</summary>
        static bool IsMatchAuthority()
        {
            var nm = NetworkManager.Singleton;
            return nm == null || !nm.IsListening || nm.IsServer;
        }
    }
}
