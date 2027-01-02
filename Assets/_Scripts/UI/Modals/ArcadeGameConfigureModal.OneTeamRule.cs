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
        [Header("One-team rule (Maelstrom, Joust and the combat-point modes)")]
        [SerializeField, Tooltip("Why Start is off in a mode that needs an opponent while every pilot is on one team. " +
                                 "Empty shows no reason (Start still stays off).")]
        private string oneTeamStartReason = "Put a pilot on a second team to start.";

        [SerializeField, Tooltip("Why Start is off in an every-pilot-for-themselves mode while two pilots share a colour. " +
                                 "Empty shows no reason (Start still stays off).")]
        private string sharedColourStartReason = "Every pilot needs their own colour to start.";

        /// <summary>The modes with no teams: each pilot flies a colour of their own.</summary>
        public static bool IsEveryPilotForThemselves(GameModes mode) => mode is GameModes.Hotseat;

        /// <summary>True when <paramref name="mode"/> has no teams and two seats in <paramref name="seatDomains"/>
        /// (humans and placed AI) share a colour.</summary>
        public static bool SharedColourHoldsStart(GameModes mode, IReadOnlyCollection<Domains> seatDomains) =>
            IsEveryPilotForThemselves(mode) && new HashSet<Domains>(seatDomains).Count < seatDomains.Count;

        bool IsSharedColourLobby() =>
            _selectedGame != null && gameData != null && IsEveryPilotForThemselves(_selectedGame.Mode) &&
            SharedColourHoldsStart(_selectedGame.Mode, SeatDomains());

        /// <summary>
        /// The modes a one-team lobby can never finish. The Maelstrom draws versus modes (Corona scores only
        /// by hitting an opponent), so its tournament never ends (Shombith, 2026-11-28). Joust ends on jousts
        /// against a rival (<c>NetworkJoustCollisionTurnMonitor</c>), and every mode below it ends on its
        /// vessel-vs-vessel score (<c>CombatPointTurnMonitorBase</c>, <c>IRoundStats.CombatPoints</c>) with no
        /// clock, so none of them ends with one team (Riposte, Yash, 2026-12-01; the rest 2026-12-03, when the host
        /// could first remove every AI). <c>OneTeamStartRuleTests</c> reads every listed card's scene and fails when a
        /// mode on one of those monitors is missing here. Every other card keeps its one-team lobbies: a race, a
        /// clock, prisms, tolls or waves all end with one pilot.
        /// </summary>
        public static bool NeedsTwoTeams(GameModes mode) => mode is
            GameModes.Maelstrom or GameModes.Joust or
            GameModes.Bends or GameModes.Broadside or GameModes.Bullrush or GameModes.CleanerRam or
            GameModes.Corona or GameModes.DogFight or GameModes.Dustup or GameModes.Flatline or
            GameModes.Flitstrike or GameModes.GrizzlyCharge or GameModes.Jackstraw or GameModes.Kelpwood or
            GameModes.Larder or GameModes.Marionette or GameModes.PodHunt or GameModes.Railrush or
            GameModes.Riposte or GameModes.Sentry or GameModes.SerpentHood or GameModes.Shockfront or
            GameModes.Snap or GameModes.Standoff or GameModes.Stingherd or GameModes.Undertow;

        /// <summary>True when <paramref name="mode"/> needs an opponent and every seat in
        /// <paramref name="seatDomains"/> (humans and placed AI) is on one domain.</summary>
        public static bool OneTeamHoldsStart(GameModes mode, IEnumerable<Domains> seatDomains) =>
            NeedsTwoTeams(mode) && new HashSet<Domains>(seatDomains).Count < 2;

        bool IsOneTeamLobby()
        {
            if (_selectedGame == null || gameData == null || !NeedsTwoTeams(_selectedGame.Mode)) return false;

            return OneTeamHoldsStart(_selectedGame.Mode, SeatDomains());
        }

        /// <summary>The colour of every seat in the lobby: the humans, then the placed AI.</summary>
        List<Domains> SeatDomains()
        {
            var domains = new List<Domains>();
            foreach (var ip in gameData.Players)
                if (ip is Player p && p && !p.NetIsAI.Value) domains.Add(p.NetDomain.Value);
            if (config != null) domains.AddRange(config.AIDomains);
            return domains;
        }
    }
}
