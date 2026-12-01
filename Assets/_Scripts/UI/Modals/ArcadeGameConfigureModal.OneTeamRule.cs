using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using UnityEngine;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: the one-team rule, for the modes that cannot end without an opponent.
    // RefreshStartAvailability keeps Start off while it holds (RefreshRoster re-asks it on every roster change),
    // and OnStartGameClicked refuses it too.
    public partial class ArcadeGameConfigureModal
    {
        [Header("One-team rule (Maelstrom, Riposte)")]
        [SerializeField, Tooltip("Why Start is off in the Maelstrom or Riposte while every pilot is on one team. " +
                                 "Empty shows no reason (Start still stays off).")]
        private string oneTeamStartReason = "Put a pilot on a second team to start.";

        /// <summary>
        /// The modes a one-team lobby can never finish. The Maelstrom draws versus modes (Corona scores only
        /// by hitting an opponent), so its tournament never ends (Shombith, 2026-11-28). Riposte scores only
        /// sword strikes on a rival team and has no clock, so its match never ends (Yash, 2026-12-01). Every
        /// other card keeps its one-team lobbies: a solo race is fine.
        /// </summary>
        public static bool NeedsTwoTeams(GameModes mode) => mode is GameModes.Maelstrom or GameModes.Riposte;

        /// <summary>True when <paramref name="mode"/> needs an opponent and every seat in
        /// <paramref name="seatDomains"/> (humans and placed AI) is on one domain.</summary>
        public static bool OneTeamHoldsStart(GameModes mode, IEnumerable<Domains> seatDomains) =>
            NeedsTwoTeams(mode) && new HashSet<Domains>(seatDomains).Count < 2;

        bool IsOneTeamLobby()
        {
            if (_selectedGame == null || gameData == null || !NeedsTwoTeams(_selectedGame.Mode)) return false;

            var domains = new List<Domains>();
            foreach (var ip in gameData.Players)
                if (ip is Player p && p && !p.NetIsAI.Value) domains.Add(p.NetDomain.Value);
            if (config != null) domains.AddRange(config.AIDomains);
            return OneTeamHoldsStart(_selectedGame.Mode, domains);
        }
    }
}
