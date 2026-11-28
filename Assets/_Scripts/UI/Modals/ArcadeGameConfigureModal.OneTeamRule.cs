using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using UnityEngine;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: the Maelstrom's one-team rule. RefreshStartAvailability keeps Start off
    // while it holds, and RefreshRoster re-asks it on every roster change.
    public partial class ArcadeGameConfigureModal
    {
        [Header("Maelstrom one-team rule")]
        [SerializeField, Tooltip("Why Start is off in the Maelstrom while every pilot is on one team. Empty shows " +
                                 "no reason (Start still stays off).")]
        private string oneTeamStartReason = "Put a pilot on a second team to start.";

        /// <summary>
        /// True when this is the Maelstrom and every pilot in the lobby (humans and the AI placed)
        /// sits on ONE domain. The Maelstrom draws versus modes (Corona scores only by hitting an
        /// opponent), so a one-team field can never clear them and the tournament never ends
        /// (Shombith, 2026-11-28). Every other card keeps its one-team lobbies: a solo race is fine.
        /// </summary>
        bool IsOneTeamMaelstrom()
        {
            if (_selectedGame == null || _selectedGame.Mode != GameModes.Maelstrom || gameData == null) return false;

            var domains = new HashSet<Domains>();
            foreach (var ip in gameData.Players)
                if (ip is Player p && p && !p.NetIsAI.Value) domains.Add(p.NetDomain.Value);
            if (config != null)
                foreach (var d in config.AIDomains) domains.Add(d);
            return domains.Count < 2;
        }
    }
}
