#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

namespace CosmicShore.Tests
{
    // Part of ArcadeLaunchFidelityMatrixTests: the ways into a match other than an ordinary card press - the weekly
    // challenge, a squad taken in, the arena's dealt and drafted hulls, the Maelstrom's rounds and the end screen's
    // breath button. Each is driven through the game's own code on the rig and held to the same chain.
    public partial class ArcadeLaunchFidelityMatrixTests
    {
        IEnumerable<SO_ArcadeGame> AllCards()
        {
            foreach (var card in _rig.ArcadeGames.Games) if (card) yield return card;
            foreach (var card in _rig.ArenaGames.Games) if (card) yield return card;
        }

        // ── The weekly challenge ────────────────────────────────────────────

        /// <summary>
        /// Every card opened as the weekly challenge: the panel shows the challenge's terms (its intensity, its
        /// domain, the card's opening seat count, the default AI level), no control moves them, and they are what
        /// launches and what is seated.
        /// </summary>
        [Test]
        public void WeeklyChallenge_EveryCard_ShowsLaunchesAndSeatsTheChallengesTerms()
        {
            var failures = new List<string>();
            int n = 0;
            foreach (var card in AllCards())
            {
                _rig.ForgetLaunches();
                // Every other card with a new player's ceiling: the challenge keeps its pinned level regardless.
                if (n++ % 2 == 0) _rig.SetUnlockCeiling(card.Mode, _rig.NewPlayerCeiling);
                var failure = WeeklyChallenge(card, card.MaxIntensity, Domains.Ruby, null);
                if (failure == null && _rig.TakeErrors() is { Count: > 0 } errors) failure = "logged an error: " + errors[0];
                if (failure != null) failures.Add($"{card.name} [weekly challenge I{card.MaxIntensity} Ruby] {failure}");
                Recover();
            }
            Assert.IsEmpty(failures, $"{failures.Count} mismatch(es):\n" + string.Join("\n", failures));

            // Negative control: a challenge whose pinned intensity is changed behind the panel is caught.
            var slingshot = Card(_rig.ArcadeGames, GameModes.Slingshot);
            LogAssert.ignoreFailingMessages = true;
            Caught("SHOWN -> LAUNCHED intensity: 4 -> 1",
                                  WeeklyChallenge(slingshot, 4, Domains.Ruby, () => _rig.Config.Intensity = 1));
        }

        string WeeklyChallenge(SO_ArcadeGame card, int intensity, Domains domain, Action beforeStart)
        {
            _rig.OpenWeeklyChallenge(card, intensity, domain);
            var shown = _rig.Shown();

            int pinned = card.ArenaRules ? SO_ArcadeGame.ArenaIntensity
                : Mathf.Clamp(intensity, card.MinIntensity, card.MaxIntensity);
            if (shown.intensity != pinned) return $"CHALLENGE -> SHOWN intensity: {pinned} -> {shown.intensity}";
            if (shown.humans.Count != 1 || shown.humans[0].domain != domain)
                return $"CHALLENGE -> SHOWN humans[0].domain: {domain} -> {(shown.humans.Count > 0 ? shown.humans[0].domain.ToString() : "nobody")}";
            if (shown.seatCount != Mathf.Max(1, card.MinPlayersAllowed))
                return $"CHALLENGE -> SHOWN seatCount: {Mathf.Max(1, card.MinPlayersAllowed)} -> {shown.seatCount}";

            // Its terms are pinned: nothing a player can press moves them.
            _rig.PressIntensity(card.MinIntensity);
            _rig.TapDomainTile(Domains.Gold);
            _rig.TapOwnSeat();
            _rig.TapSeatCardTeam(Domains.Jade);
            _rig.TapAddAiOnLineup();
            _rig.TapAddAiOnTile(Domains.Jade);
            _rig.PressDifficulty(AIDifficulty.Hard);
            if (_rig.AiSeatCount > 0) _rig.TapKickAi(0);
            _rig.Frame();
            var pressed = _rig.Shown();
            var moved = ArcadeLaunchTerms.FirstDifference(shown, pressed) ?? ArcadeLaunchTerms.FirstDifference(pressed, shown);
            if (moved != null) return $"a press moved a pinned term: {moved}";

            var failure = StartAndCheck(card, beforeStart, null);
            if (failure == null && _launches > 0 && _rig.GameData.RequestedAIDifficulty != AIDifficultyRules.Default)
                return $"LAUNCHED level: {_rig.GameData.RequestedAIDifficulty} on a challenge";
            return failure;
        }

        /// <summary>
        /// The challenge's lock ends with the challenge. An ordinary card lets the host move the intensity and their
        /// domain whatever came before it: a challenge closed with the X, or a challenge card tapped as a party guest
        /// (that tap opens nothing, and its arm used to pin the next card this machine hosted).
        /// </summary>
        [Test]
        public void WeeklyChallenge_TheLockNeverReachesAnOrdinaryCard()
        {
            var card = Card(_rig.ArcadeGames, GameModes.SkimRace);
            _rig.ForgetLaunches();
            _rig.Open(card);
            AssertHostCanChangeTerms("a card opened first");
            _rig.Close();

            _rig.OpenWeeklyChallenge(card, 1, Domains.Jade);
            Assert.IsTrue(_rig.Modal.IsWeeklyChallengeSession, "the challenge's own card is locked");
            _rig.Close();
            Assert.IsFalse(_rig.Modal.IsWeeklyChallengeSession, "closing the challenge ends its lock");
            _rig.ForgetLaunches();
            _rig.Open(card);
            AssertHostCanChangeTerms("a card opened after the challenge");
            _rig.Close();

            _rig.AsPartyGuest(() => _rig.OpenWeeklyChallenge(card, 1, Domains.Jade));
            _rig.ForgetLaunches();
            _rig.Open(card);
            AssertHostCanChangeTerms("a card opened after tapping the challenge as a guest");
            _rig.Close();
        }

        void AssertHostCanChangeTerms(string when)
        {
            Assert.IsFalse(_rig.Modal.IsWeeklyChallengeSession, when + ": not the weekly challenge");
            Assert.IsTrue(_rig.PressIntensity(2), when + ": intensity 2 is offered");
            _rig.TapSeatCardTeam(Domains.Gold);
            var shown = _rig.Shown();
            Assert.AreEqual(2, shown.intensity, when + ": the host's intensity");
            Assert.AreEqual(Domains.Gold, shown.humans[0].domain, when + ": the host's domain");
        }

        /// <summary>A guest drawn into a host's lobby carries nothing of a challenge it opened itself earlier.</summary>
        [Test]
        public void WeeklyChallenge_AGuestDoesNotCarryItsOwnEarlierLockIntoAHostsLobby()
        {
            var card = Card(_rig.ArcadeGames, GameModes.SkimRace);
            _rig.OpenWeeklyChallenge(card, 1, Domains.Jade);
            _rig.HostOpensOnThisGuest(card, 2);
            Assert.IsFalse(_rig.Modal.IsWeeklyChallengeSession);
            _rig.TapSeatCardTeam(Domains.Gold);
            Assert.AreEqual(Domains.Gold, _rig.Shown().humans[0].domain);
        }

        /// <summary>A guest in the host's challenge is held to its domain and told so; the next ordinary lobby lets go.</summary>
        [Test]
        public void WeeklyChallenge_AGuestIsHeldToTheHostsDomain()
        {
            var card = Card(_rig.ArcadeGames, GameModes.SkimRace);
            _rig.HostOpensOnThisGuest(card, 1, (int)Domains.Jade);
            Assert.IsFalse(_rig.Modal.IsWeeklyChallengeSession, "the attempt stays the host's");
            _rig.TapSeatCardTeam(Domains.Gold);
            _rig.TapDomainTile(Domains.Ruby);
            Assert.AreEqual(Domains.Jade, _rig.Shown().humans[0].domain);
            Assert.Less(_rig.SeatCardTeamAlpha(Domains.Gold), 0.9f, "the other teams are dimmed");
            var said = _rig.SeatCardRole;

            _rig.HostOpensOnThisGuest(card, 2);
            Assert.AreNotEqual(said, _rig.SeatCardRole);
            _rig.TapSeatCardTeam(Domains.Gold);
            Assert.AreEqual(Domains.Gold, _rig.Shown().humans[0].domain, "an ordinary lobby leaves the domain to the guest");
        }

        /// <summary>On the host, every card: the party flies the challenge's domain whatever a guest asks for or
        /// whenever they join, and the challenge can always be started.</summary>
        [Test]
        public void WeeklyChallenge_ThePartyFliesTheChallengesDomain_AndCanStart()
        {
            var failures = new List<string>();
            foreach (var card in _rig.ArcadeGames.Games)
            {
                if (!card || card.Mode == GameModes.Maelstrom) continue;
                _rig.ForgetLaunches();
                _rig.SetHumanCount(2);
                _rig.OpenWeeklyChallenge(card, card.MinIntensity, Domains.Ruby);
                _rig.GuestPicksDomain(1, Domains.Jade);
                _rig.SetHumanCount(3);   // a late joiner
                _rig.Frame();
                _rig.Frame();
                var shown = _rig.Shown();
                if (shown.humans.Count != 3) failures.Add($"{card.name}: {shown.humans.Count} humans shown");
                foreach (var human in shown.humans)
                    if (human.domain != Domains.Ruby) failures.Add($"{card.name}: human {human.clientId} on {human.domain}");
                if (_rig.StartHeldByOneTeam) failures.Add($"{card.name}: one team holds Start");
                var failure = StartAndCheck(card, null, null);
                if (failure != null) failures.Add($"{card.name}: {failure}");
                Recover();
            }
            Assert.IsEmpty(failures, string.Join("\n", failures));
        }

        /// <summary>The seat card shows the lock: the teams not flown are dimmed and the authored line says why, and
        /// both go again on an ordinary card.</summary>
        [Test]
        public void WeeklyChallenge_TheSeatCardShowsTheTeamIsSet()
        {
            var card = Card(_rig.ArcadeGames, GameModes.SkimRace);
            _rig.OpenWeeklyChallenge(card, 1, Domains.Jade);
            Assert.AreEqual(1f, _rig.SeatCardTeamAlpha(Domains.Jade), 0.001f, "the team flown stays lit");
            Assert.Less(_rig.SeatCardTeamAlpha(Domains.Ruby), 0.9f);
            Assert.Less(_rig.SeatCardTeamAlpha(Domains.Gold), 0.9f);
            var said = _rig.SeatCardRole;
            _rig.Close();

            _rig.Open(card);
            Assert.AreEqual(1f, _rig.SeatCardTeamAlpha(Domains.Gold), 0.001f);
            Assert.AreNotEqual(said, _rig.SeatCardRole, "the challenge's line goes with the challenge");
            _rig.Close();
        }

        // ── A squad taken in ────────────────────────────────────────────────

        /// <summary>A squad taken in from the Ark puts the pilot on the squad's domain, on the panel and in the match;
        /// on a card that does not seat that team, on Jade.</summary>
        [Test]
        public void ASquadTakenIn_PutsThePilotOnTheSquadsDomain()
        {
            try
            {
                foreach (var card in new[]
                         {
                             Card(_rig.ArcadeGames, GameModes.SkimRace), Card(_rig.ArcadeGames, GameModes.Slingshot),
                             Card(_rig.ArenaGames, GameModes.Regatta), Card(_rig.ArenaGames, GameModes.AstroLeague),
                         })
                {
                    SquadLaunchIntent.Set(new SavedSquad { Id = "rig", Name = "Rig", Domain = Domains.Gold });
                    _rig.ForgetLaunches();
                    _rig.Open(card);
                    var expected = card.MaxDomainsAllowed >= 3 ? Domains.Gold : Domains.Jade;
                    Assert.AreEqual(expected, _rig.Shown().humans[0].domain, $"{card.name}: the panel shows the squad's domain");
                    Assert.IsNull(StartAndCheck(card), card.name);

                    // Negative control: with no squad going in, the same card opens on Jade.
                    SquadLaunchIntent.Clear();
                    _rig.ForgetLaunches();
                    _rig.Open(card);
                    Assert.AreEqual(Domains.Jade, _rig.Shown().humans[0].domain, $"{card.name}: no squad, no squad domain");
                    _rig.Close();
                }
            }
            finally
            {
                SquadLaunchIntent.Clear();
            }
        }

        // ── The arena's dealt and drafted hulls ─────────────────────────────

        /// <summary>
        /// Every arena card, with one, two and three humans and an AI, under each mode of the Vessels row: the
        /// selection runs to its end, and every pilot and AI flies the hull its seat shows - one pilot a hull.
        /// </summary>
        [Test]
        public void ArenaVesselSelection_EveryMode_SeatsTheHullsTheLineupShows()
        {
            var failures = new List<string>();
            foreach (var card in _rig.ArenaGames.Games)
            foreach (var mode in new[] { VesselSelectionMode.Pick, VesselSelectionMode.Random, VesselSelectionMode.Draft, VesselSelectionMode.Squad })
                for (int humans = 1; humans <= Math.Min(3, card.MaxSeats); humans++)
                {
                    _rig.SetHumanCount(humans);
                    _rig.ReturnToMenu();
                    _rig.ForgetLaunches();
                    _rig.Open(card);
                    _rig.TapAddAiOnLineup();
                    for (int step = 0; step < 4 && _rig.VesselSelection != mode; step++) _rig.StepVesselSelection(1);

                    string failure = _rig.VesselSelection != mode
                        ? $"the Vessels row never reached {mode} (it shows {_rig.VesselSelection})"
                        : StartAndCheck(card);
                    if (failure == null && _rig.TakeErrors() is { Count: > 0 } errors) failure = "logged an error: " + errors[0];
                    if (failure != null) failures.Add($"{card.name} [{mode}, {humans} human(s)] {failure}");
                    Recover();
                }
            Assert.IsEmpty(failures, $"{failures.Count} mismatch(es):\n" + string.Join("\n", failures));
        }

        // ── The Maelstrom ───────────────────────────────────────────────────

        /// <summary>
        /// The Maelstrom: what its panel shows (the intensity ceiling, the seats, each pilot's domain, each AI's
        /// domain and level) against the launch of every round its controller deals - three rounds, scores recorded
        /// between them. Every round is the dealt game at the intensity the hub names, at most the ceiling, seating
        /// the panel's field on the panel's domains at the panel's levels, inside the dealt game's own limits.
        /// </summary>
        [Test]
        public void Maelstrom_EveryRoundItDeals_SeatsThePanelsField()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Maelstrom);
            var failures = new List<string>();
            for (int seed = 0; seed < 12; seed++)
            {
                var failure = MaelstromTournament(card, seed, null);
                if (failure == null && _rig.TakeErrors() is { Count: > 0 } errors) failure = "logged an error: " + errors[0];
                if (failure != null) failures.Add($"Maelstrom [seed {seed}] {failure}");
                Recover();
            }
            Assert.IsEmpty(failures, $"{failures.Count} mismatch(es):\n" + string.Join("\n", failures));

            // Negative control: a round launched with an AI moved off its dealt domain is caught.
            LogAssert.ignoreFailingMessages = true;
            Caught("ai[0].domain", MaelstromTournament(card, 1, round =>
            {
                var seat = _rig.Maelstrom.MaelstromAISeats[0];
                seat.Domain = seat.Domain == Domains.Jade ? Domains.Ruby : Domains.Jade;
            }));
            Recover();
        }

        string MaelstromTournament(SO_ArcadeGame card, int seed, Action<int> beforeSeating)
        {
            var random = new System.Random(seed);
            _rig.ForgetLaunches();
            _rig.SetHumanCount(seed % 3 == 2 ? 2 : 1);
            _rig.ReturnToMenu();
            _rig.Open(card);
            if (seed > 0) Press(random, random.Next(6));
            _rig.GuestsCommitTheirHulls();
            _rig.Frame();
            var shown = _rig.Shown();
            bool held = _rig.StartHeldByOneTeam;
            if (!_rig.PressStart()) return held ? null : "Start launched nothing, and no rule on the panel holds it";
            var difference = ArcadeLaunchTerms.FirstDifference(shown, _rig.Launched());
            if (difference != null) return $"SHOWN -> LAUNCHED {difference}";

            var tournament = _rig.Maelstrom;
            var controller = new MaelstromController(_rig.GameData, tournament, null);
            try
            {
                controller.StartMaelstrom();   // the hub scene loaded, fresh from the arcade
                int field = tournament.EffectiveSeatCount;
                if (field != shown.seatCount)
                    return $"SHOWN -> TOURNAMENT seatCount: {shown.seatCount} -> {field} (the tournament seats at most {tournament.SeatCount})";

                for (int round = 1; round <= 3; round++)
                {
                    if (!controller.PrepareNextRound()) return $"round {round}: nothing was drawn";
                    var game = tournament.PendingGame;
                    int named = tournament.NextGameIntensity;
                    controller.ApplyRoster(_rig.GameData.Players);
                    controller.BeginNextRound();

                    string at = $"round {round} ({game.name})";
                    if (_rig.GameData.GameMode != game.Mode) return $"{at} mode: {game.Mode} -> {_rig.GameData.GameMode}";
                    int intensity = _rig.GameData.SelectedIntensity.Value;
                    if (intensity != named) return $"{at} intensity: the hub names {named}, the round launches {intensity}";
                    if (intensity < 1 || intensity > shown.intensity) return $"{at} intensity: {intensity} is outside 1..{shown.intensity}, the panel's ceiling";
                    if (intensity < game.MinIntensity || intensity > game.MaxIntensity) return $"{at} intensity: {intensity} is outside the game's {game.MinIntensity}..{game.MaxIntensity}";

                    beforeSeating?.Invoke(round);
                    _rig.LoadGameScene();
                    var seated = _rig.Seated();
                    var expected = new ArcadeLaunchTerms
                    {
                        intensity = intensity, seatCount = shown.seatCount, domainCount = seated.domainCount,
                        humans = shown.humans,
                    };
                    foreach (var ai in shown.ai)
                        expected.ai.Add(new ArcadeLaunchTerms.Ai { ordinal = ai.ordinal, domain = ai.domain, level = ai.level });
                    // A human's hull is the dealt game's, not the Maelstrom card's.
                    for (int i = 0; i < expected.humans.Count; i++)
                        expected.humans[i] = new ArcadeLaunchTerms.Human { clientId = expected.humans[i].clientId, domain = expected.humans[i].domain };
                    difference = ArcadeLaunchTerms.FirstDifference(expected, seated);
                    if (difference != null) return $"SHOWN -> {at} SEATED {difference}\n  shown  {shown}\n  seated {seated}";
                    var limits = CardLimitsMismatch(game, seated);
                    if (limits != null) return $"{at} SEATED {limits}\n  seated {seated}";

                    // The round is played: its results are recorded and the hub comes back for the next.
                    _rig.GameData.Results.Clear();
                    int rank = 1;
                    foreach (var human in seated.humans)
                        _rig.GameData.Results.Add(new ScoreResult(rank, _rig.Humans[(int)human.clientId].Name, human.domain, 10 - rank++, "", ""));
                    foreach (var ai in seated.ai)
                        _rig.GameData.Results.Add(new ScoreResult(rank, tournament.MaelstromAISeats[ai.ordinal].Name, ai.domain, 10 - rank++, "", ""));
                    _rig.GameData.OnMiniGameEnd.Raise();
                    if (tournament.IsShuffleComplete) break;
                }
                return null;
            }
            finally
            {
                controller.EndMaelstrom();
                typeof(MaelstromController).GetMethod("Teardown", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic)
                    .Invoke(controller, null);
                tournament.ResetRuntime();
            }
        }

        /// <summary>What <paramref name="card"/> itself can seat, held against a match seated on it: its seats, its
        /// teams, its hulls, one pilot a hull on an arena card, and two teams where the mode cannot end with one.</summary>
        static string CardLimitsMismatch(SO_ArcadeGame card, ArcadeLaunchTerms seated, bool pilotsClaimedHulls = true)
        {
            if (seated.seatCount > card.MaxSeats) return $"seatCount: {seated.seatCount} pilots on a card that seats {card.MaxSeats}";
            var teams = new HashSet<Domains>();
            foreach (var human in seated.humans)
            {
                teams.Add(human.domain);
                if (Array.IndexOf(Teams, human.domain) >= card.MaxDomainsAllowed) return $"humans[{human.clientId}].domain: {human.domain} on a card that seats {card.MaxDomainsAllowed} teams";
                if (!OnCard(card, human.hull)) return $"humans[{human.clientId}].hull: {human.hull} is not a hull of this card";
            }
            foreach (var ai in seated.ai)
            {
                teams.Add(ai.domain);
                if (Array.IndexOf(Teams, ai.domain) >= card.MaxDomainsAllowed) return $"ai[{ai.ordinal}].domain: {ai.domain} on a card that seats {card.MaxDomainsAllowed} teams";
                if (!OnCard(card, ai.hull)) return $"ai[{ai.ordinal}].hull: {ai.hull} is not a hull of this card";
            }
            if (ArcadeGameConfigureModal.NeedsTwoTeams(card.Mode) && teams.Count < 2)
                return $"teams: every pilot is on {string.Join(",", teams)}, and {card.Mode} cannot end with one team";
            // Two pilots who walk in wearing one hull are settled by the spawn against the live vessels
            // (ResolveArenaUniqueHull), which no rig seating runs; only a lobby's claims can be held here.
            return pilotsClaimedHulls ? UniqueHullMismatch(card, seated) : null;
        }

        // ── The end screen's breath button ──────────────────────────────────

        /// <summary>
        /// The scoreboard's breath button (<c>ScoreboardBreath</c>): "next rung" launches the card just played one
        /// intensity up, "crossing" launches the arena card the round's element trains for. Both launch from the
        /// game scene with the match's roster still in the launch data. From a match on every arcade card: the next
        /// rung seats exactly the match just played at the named intensity, and the crossing launches the named card
        /// at the arena intensity with the same pilots, domains and AI levels, inside what that card can seat.
        /// </summary>
        [Test]
        public void BreathButton_FromEveryCard_LaunchesWhatItNamesWithTheMatchJustPlayed()
        {
            var arenas = new[]
            {
                Card(_rig.ArenaGames, GameModes.Regatta), Card(_rig.ArenaGames, GameModes.Broadside),
                Card(_rig.ArenaGames, GameModes.BroodRush),
            };
            var failures = new List<string>();
            int index = 0;
            foreach (var card in _rig.ArcadeGames.Games)
            {
                if (!card || card.Mode == GameModes.Maelstrom) continue;
                var arena = arenas[index++ % arenas.Length];
                for (int n = 0; n < 3; n++)
                {
                    int seed = unchecked(Seed * 7 + StableHash(card.name) + n);
                    _rig.ForgetLaunches();
                    _rig.Open(card);
                    if (n > 0) Press(new System.Random(seed), 4);
                    var failure = StartAndCheck(card, null, null, null, seated => Breath(card, arena, seated));
                    if (failure == null && _rig.TakeErrors() is { Count: > 0 } errors) failure = "logged an error: " + errors[0];
                    if (failure != null) failures.Add($"{card.name} [breath {n}, seed {seed}] {failure}");
                    Recover();
                }
            }
            Assert.IsEmpty(failures, $"{failures.Count} mismatch(es):\n" + string.Join("\n", failures));
        }

        /// <summary>The breath check reads the roster the button really launches: held against another, it fails.</summary>
        [Test]
        public void Control_ABreathLaunchHeldAgainstAnotherRoster_IsCaught()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            var arena = Card(_rig.ArenaGames, GameModes.Regatta);
            LogAssert.ignoreFailingMessages = true;

            _rig.Open(card);
            Caught("MATCH -> NEXT RUNG ai[0].domain", StartAndCheck(card, null, null, null, seated =>
            {
                var other = With(seated, seated.domainCount);
                other.ai = new List<ArcadeLaunchTerms.Ai> { new() { ordinal = 0, domain = Domains.Gold, level = seated.ai[0].level } };
                return Breath(card, arena, other);
            }));
            Recover();

            // And a crossing that launched at another intensity than the one its line names.
            _rig.Open(card);
            _rig.PressIntensity(4);
            Caught("CROSSING intensity", StartAndCheck(card, null, null, null, seated =>
            {
                _rig.BreathLaunch(arena, 3);
                _rig.LoadGameScene();
                var crossed = _rig.Seated();
                int rung = Mathf.Clamp(SO_ArcadeGame.ArenaIntensity, arena.MinIntensity, arena.MaxIntensity);
                return crossed.intensity != rung ? $"CROSSING intensity: {rung} -> {crossed.intensity}" : null;
            }));
        }

        string Breath(SO_ArcadeGame card, SO_ArcadeGame arena, ArcadeLaunchTerms match)
        {
            if (match.intensity < card.MaxIntensity)
            {
                _rig.BreathLaunch(card, match.intensity + 1);
                if (_rig.GameData.GameMode != card.Mode) return $"NEXT RUNG mode: {card.Mode} -> {_rig.GameData.GameMode}";
                _rig.LoadGameScene();
                var next = _rig.Seated();
                var expected = With(match, match.domainCount);
                expected.intensity = match.intensity + 1;
                var difference = ArcadeLaunchTerms.FirstDifference(expected, next) ?? ArcadeLaunchTerms.FirstDifference(next, expected);
                if (difference != null) return $"MATCH -> NEXT RUNG {difference}\n  match     {match}\n  next rung {next}";
            }

            int rung = Mathf.Clamp(SO_ArcadeGame.ArenaIntensity, arena.MinIntensity, arena.MaxIntensity);
            var teamsPlayed = new HashSet<Domains>();
            foreach (var human in match.humans) teamsPlayed.Add(human.domain);
            foreach (var ai in match.ai) teamsPlayed.Add(ai.domain);
            int seats = Mathf.Max(match.seatCount, arena.MinPlayersAllowed);
            // Humans alone on one team, with no AI to move, cannot field a card that needs two teams: the button does
            // not offer that crossing (ScoreboardBreath.CanField). Every other roster is offered it.
            bool unfieldable = ArcadeGameConfigureModal.NeedsTwoTeams(arena.Mode) && teamsPlayed.Count == 1 &&
                               seats == match.humans.Count;
            bool offered = ScoreboardBreath.CanField(_rig.GameData, arena);
            if (offered == unfieldable)
                return $"CROSSING to {arena.name} offered: {!unfieldable} -> {offered}\n  match    {match}";
            if (!offered) return null;

            _rig.BreathLaunch(arena, rung);
            if (_rig.GameData.GameMode != arena.Mode) return $"CROSSING mode: {arena.Mode} -> {_rig.GameData.GameMode}";
            _rig.LoadGameScene();
            var crossed = _rig.Seated();
            if (crossed.intensity != rung) return $"CROSSING intensity: {rung} -> {crossed.intensity}";
            // The match's pilots, domains and AI levels carry over. A card the roster is too small for seats its own
            // opening count (the added AI are the spawn's to balance), and a one-team roster's last AI changes team
            // on a card that cannot end with one team (ScoreboardBreath.SeatAtLeastTheCardsOpening).
            if (crossed.seatCount != seats) return $"MATCH -> CROSSING to {arena.name} seatCount: {seats} -> {crossed.seatCount}";
            bool lastAiMoves = ArcadeGameConfigureModal.NeedsTwoTeams(arena.Mode) && teamsPlayed.Count == 1 &&
                               match.ai.Count > 0 && crossed.ai.Count == match.ai.Count;
            var carried = new ArcadeLaunchTerms { intensity = rung, seatCount = seats, domainCount = crossed.domainCount };
            foreach (var human in match.humans) carried.humans.Add(new ArcadeLaunchTerms.Human { clientId = human.clientId, domain = human.domain });
            foreach (var ai in crossed.ai)
            {
                bool played = ai.ordinal < match.ai.Count && !(lastAiMoves && ai.ordinal == match.ai.Count - 1);
                carried.ai.Add(played
                    ? new ArcadeLaunchTerms.Ai { ordinal = ai.ordinal, domain = match.ai[ai.ordinal].domain, level = match.ai[ai.ordinal].level }
                    : new ArcadeLaunchTerms.Ai { ordinal = ai.ordinal, domain = ai.domain });
            }
            var moved = ArcadeLaunchTerms.FirstDifference(carried, crossed);
            if (moved != null) return $"MATCH -> CROSSING to {arena.name} {moved}\n  match    {match}\n  crossing {crossed}";
            var limits = CardLimitsMismatch(arena, crossed, pilotsClaimedHulls: false);
            return limits == null ? null : $"CROSSING to {arena.name} {limits}\n  match    {match}\n  crossing {crossed}";
        }
    }
}
#endif
