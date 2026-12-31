using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal (Docs/REFACTOR_BACKLOG.md M13): the remembered launch setup - what a card
    // re-opens on (the host's roster and domain count, each pilot's own domain) and what a launch writes back. Moved
    // here verbatim from ArcadeGameConfigureModal.cs on 2026-12-13, with two fixes in RestoreRememberedRoster (the
    // remembered bots declare their domains before the seats are counted, and a bot remembered on a team the card
    // does not seat comes back as a default seat).
    public partial class ArcadeGameConfigureModal
    {
        /// <summary>
        /// Re-place the bots the host launched this card with last time, and re-widen the domain
        /// count to what they launched with - the host half of <see cref="LaunchPreference"/>.
        /// Host only, never for the weekly challenge (its terms are pinned), never while the
        /// FTUE quest funnel is shaping this card (same reason - see below), and every value is
        /// re-clamped against the card and the party on the ground: a party that grew since
        /// gets fewer of its bots back, a prefix the seat count cannot stretch to is clamped the
        /// way a live placement is.
        ///
        /// <para>The funnel guard is not optional. This runs AFTER the card-open pin that
        /// <see cref="QuestArcadeConstraints"/> applies to the seat and domain counts, so without
        /// it a remembered roster silently re-places bots and re-widens the domain count over an
        /// authored tutorial's terms - one authority accepting an input and a later one
        /// overriding it. <see cref="QuestArcadeConstraints.AppliesTo"/> resolves through
        /// <c>Active</c>, so the master developer unlock lifts this with the rest of the
        /// funnel.</para>
        /// </summary>
        void RestoreRememberedRoster()
        {
            if (IsClientMode || _weeklyChallengeLocked || config == null || _selectedGame == null) return;
            if (QuestArcadeConstraints.AppliesTo(_selectedGame.Mode)) return;
            if (!LaunchPreferenceStore.TryGet(_selectedGame.Mode, out var remembered)) return;
            if (!remembered.HasHostTerms) return;

            // The remembered bots declare their domains before the seats are counted, as a live placement does
            // (AddAiToDomain). Both the seat ceiling and the seat count are capped at three a team of the domain count
            // they FIND (TeamSeatCap), and a solo card opens on one domain: a remembered four-seat roster on three
            // teams was cut to three seats here and lost its last bot (the fidelity run, 2026-12-13: Skim Race
            // launched with AI on Ruby, Jade and Gold re-opened with Ruby and Jade). The count they launched on is declared
            // too: three AI all on Jade against a pilot on Ruby name one team between them (Rampage, 2026-12-30). Never
            // past the card's own teams.
            config.DomainCount = Mathf.Max(config.DomainCount,
                Mathf.Min(Mathf.Max(remembered.DomainCount, LaunchPreferenceRules.DomainPrefixCount(remembered.AIDomains)),
                          TeamsOnCard));

            // Held to the teams the card seats, as the pilot's own remembered domain is (RestoreRememberedDomain): a
            // record an older build wrote can hold a bot on a team this card no longer offers, and it comes back as a
            // default seat (LaunchPreferenceRules.ResolveAiPlacements).
            int ceiling = MatchSeatCeiling;
            var placements = LaunchPreferenceRules.ResolveAiPlacements(
                remembered.AIDomains, remembered.AIPlacedByHand, ceiling - BaseSeats, TeamsOnCard, out var placedByHand);

            // A solo host's roster that stands exactly where default seats would for the colour they flew names no seat
            // the host chose, however it was built: it comes back as default seats. (Records written before 2026-12-30
            // flag every Add AI seat as placed by hand.)
            if (CurrentPartyHumanCount == 1 && remembered.HasPilotChoice &&
                ArcadeSeatTerms.IsDefaultRoster(placements, new[] { remembered.Domain },
                    Mathf.Max(remembered.DomainCount, LaunchPreferenceRules.DomainPrefixCount(placements))))
                for (int i = 0; i < placedByHand.Count; i++) placedByHand[i] = false;

            // Only the bots the host placed BY HAND come back where they stood. A default seat comes back as a
            // default seat and ReconcileAiPlacements (RefreshRoster, after the pilot's own domain is restored)
            // re-derives it from where the humans stand now - replaying it where it stood last launch is how a pilot
            // who came back on another domain shared it with a bot (Yash, 2026-12-12, Slingshot).
            config.AIDomains.Clear();
            config.AIVessels.Clear();       // ally hulls are picked per session, not remembered
            config.AIDifficulties.Clear();  // nor is each AI's own difficulty
            config.AIPlacedByHand.Clear();
            for (int i = 0; i < placements.Count; i++)
                config.AddAISeat(placements[i], placedByHand[i]);
            // Unless another team is better now, a default seat comes back where it launched.
            _reopenedSeats = new List<Domains>(placements);

            // Seat count first (it bounds the domain count), then the domain count against the
            // new bound - the same order a live placement takes through AddAiToDomain.
            HandlePlayerCountSelected(BaseSeats + config.AIDomains.Count);
            config.DomainCount = LaunchPreferenceRules.ResolveDomainCount(
                remembered.DomainCount, config.DomainCount, MinDomainsForGame,
                ComputeMaxDomainCount(), placements);
            if (dcStepper)
                dcStepper.Initialize(MinDomainsForGame, ComputeMaxDomainCount(), config.DomainCount);

            RefreshTileVisibility();
            BroadcastRosterToClients();

            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                $"[ArcadeLaunch] Restored {_selectedGame.Mode}: {placements.Count} placed AI, " +
                $"domains={config.DomainCount}, seats={config.PlayerCount}.");
        }

        /// <summary>
        /// Re-pick the domain this pilot pressed ready with on this card last time - the pilot
        /// half of <see cref="LaunchPreference"/>, and the one restore both the host and a guest
        /// perform, since each pilot's colour is their own. Routed through
        /// <see cref="HandleDomainSelected"/> so it is a real server request: a tile lit without
        /// the round trip is the "UI claims a domain the server never got" case that method
        /// exists to refuse. Jade is skipped because the commit already put everyone there.
        ///
        /// <para>A squad going in wins over that memory (Docs/MENU_REDESIGN_B.md section 96): the squad the player took in
        /// from the Ark (<see cref="SquadLaunchIntent"/>), or, for a guest, their active squad when the party holds one of
        /// its mates. A squad domain the card does not seat (TeamsOnCard) falls back to Jade, as a remembered one does.
        /// The player can still press another tile.</para>
        /// </summary>
        void RestoreRememberedDomain()
        {
            if (DomainSetByChallenge || config == null || _selectedGame == null) return;
            if (TryGetSquadDomain(out var squadDomain))
            {
                var squad = LaunchPreferenceRules.ResolvePilotDomain(squadDomain, TeamsOnCard);
                if (squad != Domains.Jade) HandleDomainSelected(squad, OwnDomainPick.Squad);
                return;
            }
            if (!LaunchPreferenceStore.TryGet(_selectedGame.Mode, out var remembered)) return;
            if (!remembered.HasPilotChoice) return;

            var domain = LaunchPreferenceRules.ResolvePilotDomain(remembered.Domain, TeamsOnCard);
            if (domain == Domains.Jade) return;

            HandleDomainSelected(domain, OwnDomainPick.Remembered);
        }

        bool TryGetSquadDomain(out Domains domain)
        {
            var active = ugsData != null ? ugsData.SquadRepo?.Data?.Book?.GetActive() : null;
            var party = new List<string>();
            if (hostConnectionData && hostConnectionData.PartyMembers != null)
                foreach (var member in hostConnectionData.PartyMembers) party.Add(member.PlayerId);
            string me = hostConnectionData ? hostConnectionData.LocalPlayerId : null;
            return SquadMembership.TryLaunchDomain(SquadLaunchIntent.Squad, IsClientMode, active, me, party, out domain);
        }

        /// <summary>
        /// Write this card's launch setup to <see cref="LaunchPreferenceStore"/>. Called once per
        /// launch on every instance: the launch authority writes the host terms (intensity, domain
        /// count, placed AI) and its own pilot choice; a guest writes only its own domain and
        /// hull, so the host terms this machine last launched with are not clobbered by a match
        /// it merely joined. Never for the weekly challenge, and never for a card the FTUE quest
        /// funnel is pinning - in both cases the terms on screen were authored rather than
        /// chosen, and writing them would hand the next free launch of that mode the tutorial's
        /// setup as if the host had picked it.
        /// </summary>
        void RememberLaunchPreference(bool launchAuthority)
        {
            if (DomainSetByChallenge || config == null || _selectedGame == null) return;
            if (QuestArcadeConstraints.AppliesTo(_selectedGame.Mode)) return;

            var vessel = config.SelectedShip ? config.SelectedShip.Class : VesselClassType.Random;
            var domain = config.SelectedDomain;

            if (launchAuthority)
            {
                config.SyncAIVesselSlots();   // one by-hand flag per seat
                LaunchPreferenceStore.SaveHostTerms(_selectedGame.Mode, config.Intensity,
                                                    config.DomainCount, config.AIDomains,
                                                    config.AIDifficulty, domain, vessel,
                                                    config.AIPlacedByHand);
            }
            else
                LaunchPreferenceStore.SavePilotChoice(_selectedGame.Mode, domain, vessel);
        }
    }
}
