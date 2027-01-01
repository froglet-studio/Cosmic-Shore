using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: the rules that keep what the panel shows equal to what the match flies
    // (Yash, 2026-12-13: "Whatever is there in the config panel should come in the game"). Each closes a mismatch
    // ArcadeLaunchFidelityMatrixTests found; the third, a team the card cannot seat, is CardSeatsTeam (SeatLineup.cs).
    public partial class ArcadeGameConfigureModal
    {
        /// <summary>
        /// HOST: the party outgrew the seat count - a guest joined after the card opened on fewer seats. The lineup
        /// already seats every human, so the count follows the party, through its one writer
        /// (<see cref="HandlePlayerCountSelected"/>, which re-bounds the domain count and redraws the roster).
        /// Returns whether it did. The launch used to keep the old count: two pilots shown, a match sized for one -
        /// its spawn ring and crystals read <c>GameDataSO.SelectedPlayerCount</c> (Skim Race, seed 2098106058).
        /// </summary>
        bool SeatCountFollowedTheParty()
        {
            if (IsClientMode || config == null || _selectedGame == null) return false;
            int humans = CurrentPartyHumanCount + ChallengeRivalSeats(_selectedGame);
            if (config.PlayerCount <= 0 || config.PlayerCount >= humans) return false;

            HandlePlayerCountSelected(humans);
            BroadcastRosterToClients();
            return true;
        }

        /// <summary>
        /// A weekly challenge pins the pilot's domain, and a pinned domain other than Jade has to be REQUESTED, not
        /// just shown selected: the tiles and the lineup reflect <c>Player.NetDomain</c>, and lighting one without
        /// the server round trip is the "UI claims a domain the server never got" case
        /// <see cref="HandleDomainSelected"/> refuses to create.
        /// <para>Asked for AFTER the card's commit. It was asked for in <see cref="InitializeDomainSelection"/>,
        /// before the commit, and the commit puts every human back on Jade: a challenge on Ruby lit the Ruby tile,
        /// kept the pilot on Jade and was flown on Jade, on every card (found by ArcadeLaunchFidelityMatrixTests,
        /// WeeklyChallenge_EveryCard_ShowsLaunchesAndSeatsTheChallengesTerms).</para>
        /// </summary>
        void RequestChallengeDomain()
        {
            if (!_weeklyChallengeLocked || _weeklyChallengeDomain == Domains.Jade) return;

            var player = ResolveLocalOwnedPlayer();
            if (player != null)
            {
                player.RequestSetDomain_ServerRpc(_weeklyChallengeDomain);
                NoteOwnDomainPick(OwnDomainPick.Challenge, _weeklyChallengeDomain);
            }
            else
                CSDebug.LogError($"[ArcadeConfigModal] Weekly challenge domain '{_weeklyChallengeDomain}' DROPPED " +
                                 "- no owned local Player resolved. The run would be flown on " +
                                 "whatever domain the player already had.");
        }

        /// <summary>Per frame, while an arena card is open, on every machine: the hulls the panel shows are the
        /// hulls held now.</summary>
        void KeepShownHullsTrue()
        {
            ReleaseAiHullsPilotsClaimed();
            RedrawLineupWhenAPilotsHullChanged();
        }

        // The pilots' hulls the lineup was last drawn with (each pilot's claim and own hull, in roster order).
        int _shownPilotHulls;

        /// <summary>
        /// Another pilot's hull lands on this machine as replicated state (their claim, their own hull) and nothing
        /// that redraws the lineup hears it, so the lineup kept the hull they had when it was last drawn: a guest who
        /// pressed SELECT VESSEL after the host stood on the host's panel in their old hull, and flew the new one
        /// (found by ArcadeLaunchFidelityMatrixTests, every arena card). The lineup is redrawn when any pilot's
        /// claim or hull differs from what it was drawn with.
        /// </summary>
        void RedrawLineupWhenAPilotsHullChanged()
        {
            if (gameData == null) return;
            int hulls = 17;
            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
                if (players[i] is Player p && p && p.IsSpawned && !p.NetIsAI.Value)
                    hulls = unchecked((hulls * 31 + (int)p.ArenaHullClaim) * 31 + (int)p.NetDefaultVesselType.Value);
            if (hulls == _shownPilotHulls) return;

            _shownPilotHulls = hulls;
            RefreshSeatLineup();
        }

        /// <summary>
        /// HOST, while an arena card is open: an AI whose picked hull a pilot has since claimed goes back to no pick,
        /// and its seat shows no hull decided - which is what flies, because the match's spawn seats the humans'
        /// hulls first and deals such an AI another (<c>ServerPlayerVesselInitializerWithAI.SeatAIHull</c>: "already
        /// flown"). An AI's pick was only checked against the claims standing when it was made
        /// (<see cref="TakenHullsForAiSeat"/>), so a pilot who put an AI in a hull and then took that hull themselves
        /// saw both in it until the match (Broadside, seed 1930511517: shown Scarab, flown Stoat).
        /// </summary>
        void ReleaseAiHullsPilotsClaimed()
        {
            if (IsClientMode || config == null || gameData == null || config.AIVessels.Count == 0) return;

            bool released = false;
            var players = gameData.Players;
            for (int i = 0; i < config.AIVessels.Count; i++)
            {
                var pick = config.AIVessels[i];
                if (!AIHullSeating.IsConcrete(pick)) continue;
                for (int p = 0; p < players.Count; p++)
                {
                    if (players[p] is not Player pilot || !pilot || !pilot.IsSpawned || pilot.ArenaHullClaim != pick) continue;
                    config.AIVessels[i] = VesselClassType.Random;
                    released = true;
                    CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                        $"[ArcadeLaunch] AI {i}'s pick of {pick} released: {pilot.NetName.Value} claimed that hull.");
                    break;
                }
            }
            if (!released) return;

            _aiChipSignature = null;   // the icon changed even though the seat did not
            RefreshRoster();
            BroadcastRosterToClients();
        }
    }
}
