using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: the weekly challenge held by the whole party (Docs/WEEKLY_CHALLENGE.md). The
    // host's lobby says which domain the challenge flies (LobbySnapshot.ChallengeDomain) and everyone flies it.
    // The challenge's ATTEMPT stays the host's: a guest's own weekly run is neither started nor spent here.
    public partial class ArcadeGameConfigureModal
    {
        /// <summary>On a guest: the domain the host's weekly challenge flies; no domain (0) on an ordinary card.</summary>
        Domains _hostChallengeDomain;

        /// <summary>True while a weekly challenge sets this pilot's domain: the host's own, or, on a guest, the host's
        /// lobby.</summary>
        bool DomainSetByChallenge => _weeklyChallengeLocked || (IsClientMode && _hostChallengeDomain != default);

        /// <summary>One AI seat beyond the party on a challenge whose mode cannot end with one team
        /// (<see cref="NeedsTwoTeams"/>): the whole party flies one domain, so without a rival Start would be held for
        /// good.</summary>
        int ChallengeRivalSeats(SO_ArcadeGame game) =>
            _weeklyChallengeLocked && game && NeedsTwoTeams(game.Mode) ? 1 : 0;

        /// <summary>
        /// HOST, per frame while a challenge is open: every human stands on the challenge's domain. Read from the live
        /// state rather than set once, so a guest who joins late, or whose earlier pick lands late, is held too.
        /// </summary>
        void KeepThePartyOnTheChallengeDomain()
        {
            if (IsClientMode || !_weeklyChallengeLocked || _selectedGame == null || gameData == null) return;

            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
                if (players[i] is Player p && p && p.IsSpawned && p.IsServer && !p.NetIsAI.Value &&
                    p.NetDomain.Value != _weeklyChallengeDomain)
                    p.NetDomain.Value = _weeklyChallengeDomain;
        }
    }
}
