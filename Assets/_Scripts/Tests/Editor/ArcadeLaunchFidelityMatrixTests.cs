#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Text.RegularExpressions;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using NUnit.Framework;
using UnityEngine.TestTools;

namespace CosmicShore.Tests
{
    /// <summary>
    /// What the configure panel SHOWS is what the match FLIES and what the scoreboard REPORTS, for every card on the
    /// Arcade and Arena lists (Yash, 2026-12-13: "Whatever is there in the config panel should come in the game").
    ///
    /// <para>Each card is opened on the real modal and panel (<see cref="ArcadeLaunchRig"/>) and launched under the
    /// default setup (touch nothing, Start), the sequences that broke before, and
    /// <see cref="RandomSetupsPerCard"/> seeded random setups. Every launch is read at four stages as
    /// <see cref="ArcadeLaunchTerms"/> and they must agree: SHOWN (the panel's lit intensity and its lineup's seats)
    /// = LAUNCHED (what Start leaves in GameDataSO) = SEATED (what the match's spawn seats from that) = REPORTED
    /// (the domain each pilot's scoreboard row carries). A card added to either list is covered with no code here.</para>
    ///
    /// <para>A failure names the card, the setup and its seed, the pair of stages and the field. To run one card or
    /// more setups: ARCADE_FIDELITY_CARD=Slingshot ARCADE_FIDELITY_SETUPS=200 ARCADE_FIDELITY_SEED=7
    /// bash Tools/Build/prisma_edit_mode_tests/run.sh Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityMatrixTests.cs
    /// Assets/_Scripts/Tests/Editor/ArcadeLaunchRig.cs. Report: Docs/Reports/ARCADE_LAUNCH_FIDELITY.md.</para>
    /// </summary>
    public partial class ArcadeLaunchFidelityMatrixTests
    {
        /// <summary>Seeded random setups run per card, beside the default and the named sequences.</summary>
        const int RandomSetupsPerCard = 12;

        /// <summary>The base of every setup's seed; a failure prints the seed it ran.</summary>
        const int BaseSeed = 20261213;

        static readonly Domains[] Teams = { Domains.Jade, Domains.Ruby, Domains.Gold };
        static readonly AIDifficulty[] Levels =
            { AIDifficulty.Easy, AIDifficulty.Medium, AIDifficulty.Hard, AIDifficulty.Legendary };

        static int Setups => EnvInt("ARCADE_FIDELITY_SETUPS", RandomSetupsPerCard);
        static int Seed => EnvInt("ARCADE_FIDELITY_SEED", BaseSeed);
        static bool CheckReopen => EnvInt("ARCADE_FIDELITY_REOPEN", 1) != 0;
        static string CardFilter => Environment.GetEnvironmentVariable("ARCADE_FIDELITY_CARD");

        ArcadeLaunchRig _rig;
        int _launches, _held;
        // What the panel showed at the last launch of the running setup (null when its last Start was held).
        ArcadeLaunchTerms _lastShown;

        [OneTimeSetUp]
        public void StandUp()
        {
            if (!ArcadeLaunchRig.Supported)
                Assert.Ignore("Needs an engine in Play mode: run it with Tools/Build/prisma_edit_mode_tests/run.sh.");
            _rig = new ArcadeLaunchRig();
            _rig.StandProgression();
        }

        [OneTimeTearDown]
        public void TakeDown()
        {
            if (_rig == null) return;
            WriteCoverage();
            _rig.Dispose();
        }

        [SetUp]
        public void Reset()
        {
            _rig.SetHumanCount(1);
            _rig.ReturnToMenu();
            _rig.TakeErrors();
            _launches = _held = 0;
            LogAssert.ignoreFailingMessages = false;
        }

        // ── The matrix ──────────────────────────────────────────────────────

        /// <summary>One case per card on the Arcade list, named after the card.</summary>
        [TestCaseSource(nameof(ArcadeCards))]
        public void ArcadeCard_FliesAndReportsWhatThePanelShows(int index, string card) =>
            RunCards(_rig.ArcadeGames, index, card);

        /// <summary>One case per card on the Arena list, named after the card.</summary>
        [TestCaseSource(nameof(ArenaCards))]
        public void ArenaCard_FliesAndReportsWhatThePanelShows(int index, string card) =>
            RunCards(_rig.ArenaGames, index, card);

        /// <summary>The cases above are read from the list files before the assets load; this holds them to the
        /// lists as loaded, so a card can never be on a list and not in the matrix.</summary>
        [Test]
        public void EveryListedCardIsACase()
        {
            AssertCasesCover(_rig.ArcadeGames, new List<TestCaseData>(ArcadeCards()));
            AssertCasesCover(_rig.ArenaGames, new List<TestCaseData>(ArenaCards()));
        }

        static void AssertCasesCover(SO_GameList list, List<TestCaseData> cases)
        {
            if (cases.Count == 1 && (int)cases[0].Arguments[0] == EveryCard) return;
            Assert.AreEqual(list.Games.Count, cases.Count, $"{list.name}: cards on the list vs cases");
            for (int i = 0; i < cases.Count; i++)
                Assert.AreEqual(list.Games[i] ? list.Games[i].name : null, (string)cases[i].Arguments[1], $"{list.name}[{i}]");
        }

        const int EveryCard = -1;

        static IEnumerable<TestCaseData> ArcadeCards() => CardCases(ArcadeLaunchRig.ArcadeListPath);
        static IEnumerable<TestCaseData> ArenaCards() => CardCases(ArcadeLaunchRig.ArenaListPath);

        /// <summary>
        /// The cards a list names, in order, read from the list's YAML and the card assets' .meta files (NUnit builds
        /// its cases before any asset can be loaded). When the project folder cannot be read at that point, one case
        /// that runs every card.
        /// </summary>
        static IEnumerable<TestCaseData> CardCases(string listPath)
        {
            var names = new List<string>();
            try
            {
                string root = Environment.GetEnvironmentVariable("PORTTESTS_PROJECT_ROOT") ?? Directory.GetCurrentDirectory();
                var byGuid = new Dictionary<string, string>();
                foreach (var meta in Directory.GetFiles(Path.Combine(root, Path.GetDirectoryName(listPath), ".."), "*.asset.meta"))
                {
                    var guid = Regex.Match(File.ReadAllText(meta), @"^guid: ([0-9a-f]{32})", RegexOptions.Multiline);
                    if (guid.Success) byGuid[guid.Groups[1].Value] = Path.GetFileName(meta).Replace(".asset.meta", "");
                }
                string yaml = File.ReadAllText(Path.Combine(root, listPath));
                foreach (Match entry in Regex.Matches(yaml.Substring(yaml.IndexOf("Games:", StringComparison.Ordinal)),
                                                      @"guid: ([0-9a-f]{32})"))
                    names.Add(byGuid.TryGetValue(entry.Groups[1].Value, out var name) ? name : null);
                if (names.Count == 0 || names.Contains(null)) names.Clear();
            }
            catch (Exception)
            {
                names.Clear();
            }

            if (names.Count == 0)
            {
                yield return new TestCaseData(EveryCard, "every card");
                yield break;
            }
            for (int i = 0; i < names.Count; i++)
                yield return new TestCaseData(i, names[i]);
        }

        void RunCards(SO_GameList list, int index, string cardName)
        {
            var failures = new List<string>();
            var total = Stopwatch.StartNew();
            int cards = 0, setups = 0;

            for (int i = 0; i < list.Games.Count; i++)
            {
                if (index != EveryCard && i != index) continue;
                var card = list.Games[i];
                if (!card) { failures.Add($"{list.name}[{i}]: a null card on the list"); continue; }
                if (index != EveryCard) Assert.AreEqual(cardName, card.name, $"{list.name}[{i}] is not the card this case names");
                if (!string.IsNullOrEmpty(CardFilter) &&
                    card.name.IndexOf(CardFilter, StringComparison.OrdinalIgnoreCase) < 0) continue;

                cards++;
                foreach (var setup in SetupsFor(card, list))
                {
                    setups++;
                    _rig.ForgetLaunches();
                    string failure;
                    try { failure = setup.Run(); }
                    catch (Exception e) { failure = $"threw {e.GetType().Name}: {e.Message}\n{e.StackTrace}"; }
                    var errors = _rig.TakeErrors();
                    if (failure == null && errors.Count > 0) failure = "logged an error: " + errors[0];
                    if (failure != null) failures.Add($"{card.name} [{setup.Name}, seed {setup.Seed}] {failure}");
                    Recover();
                }
            }

            if (cards == 0) Assert.Ignore($"ARCADE_FIDELITY_CARD={CardFilter} leaves this case out.");
            TestContext.Out.WriteLine($"{cardName}: {setups} setups, {_launches} launches checked, {_held} Starts held " +
                                      $"by the one-team rule, {total.ElapsedMilliseconds} ms (seed {Seed}, {Setups} random)");
            Bump("setups", setups);
            Bump("Starts held by the one-team rule", _held);
            Assert.IsEmpty(failures, $"{failures.Count} mismatch(es):\n" + string.Join("\n", failures));
        }

        // ── The mismatches the matrix found, kept by name ───────────────────

        /// <summary>
        /// Astro League has two goals, and its panel let a pilot tap Gold: the tile lit, the launch held them on Gold
        /// and the match's spawn moved them to a team it seats ("pressed Start on Gold and was moved to Jade").
        /// Found by the matrix's "domain after the bots were drawn" setup; a team the card cannot seat is not offered.
        /// </summary>
        [Test]
        public void AstroLeague_ATeamTheCardCannotSeat_IsNotOffered()
        {
            var card = Card(_rig.ArenaGames, GameModes.AstroLeague);
            _rig.Open(card);

            Assert.IsFalse(_rig.TapDomainTile(Domains.Gold), "the Gold tile is offered on a two-team card");
            Assert.IsFalse(_rig.TapAddAiOnTile(Domains.Gold), "an AI can be placed on a team the mode never scores");
            _rig.TapOwnSeat();
            _rig.TapSeatCardTeam(Domains.Gold);
            Assert.AreEqual(Domains.Jade, _rig.Humans[0].NetDomain.Value, "the pilot left the teams the card seats");
            Assert.IsTrue(_rig.TapDomainTile(Domains.Ruby), "a team the card seats stays pickable");
            Assert.IsNull(StartAndCheck(card));

            // Negative control: a pilot who does reach the launch on Gold is moved by the spawn, and the chain says so.
            var broken = Broken(card, null, () =>
            {
                _rig.GameData.LaunchDomains.Hold(0, Domains.Gold);
                _rig.Humans[0].NetDomain.Value = Domains.Gold;
            }, null);
            Caught("humans[0].domain", broken);
        }

        /// <summary>
        /// A lineup an older build saved can hold an AI the host put, by hand, on a team the card does not seat: that
        /// build's panel offered Gold on Astro League. Opened again, the panel offers no Gold tile and still showed
        /// that AI on Gold, Start launched it and the spawn seated it there, on a team the mode never scores (review
        /// of pull request 2973). The seat comes back as a default seat, on a team the card seats
        /// (<c>LaunchPreferenceRules.ResolveAiPlacements</c>). The stages agreed with each other throughout, so every
        /// launch is also held to the card's own teams (<see cref="TeamMismatch"/>).
        /// </summary>
        [Test]
        public void AstroLeague_ARememberedAiOnATeamTheCardCannotSeat_ComesBackOnATeamItSeats()
        {
            var card = Card(_rig.ArenaGames, GameModes.AstroLeague);
            _rig.ForgetLaunches();
            try
            {
                // What the older panel's launch wrote: two AI placed by hand, the second on Gold, three domains.
                LaunchPreferenceStore.SaveHostTerms(card.Mode, card.MinIntensity, 3,
                    new List<Domains> { Domains.Ruby, Domains.Gold }, AIDifficultyRules.Default, Domains.Jade,
                    VesselClassType.Random, new List<bool> { true, true });

                _rig.Open(card);
                var shown = _rig.Shown();
                Assert.AreEqual(2, shown.ai.Count, "the remembered roster keeps both its AI seats");
                Assert.AreEqual(Domains.Ruby, shown.ai[0].domain,
                    "an AI on a team the card seats stands where the host put it");
                Assert.AreNotEqual(Domains.Gold, shown.ai[1].domain,
                    "the panel shows an AI on a team it does not offer");
                Assert.IsNull(StartAndCheck(card),
                    "started untouched, the remembered roster flies on the card's teams");

                // Negative control: the same seat put on Gold behind the panel's rules, as the old restore did. Every
                // stage would agree on Gold; the card's own teams are what catches it, at the first stage read.
                var broken = Broken(card, () =>
                {
                    if (_rig.AiSeatCount == 0) _rig.TapAddAiOnLineup();
                    _rig.ForceAiTeam(_rig.AiSeatCount - 1, Domains.Gold);
                }, null, null);
                Caught("].domain: Gold is not a team of this card", broken);
                StringAssert.StartsWith("SHOWN ai[", broken);
            }
            finally
            {
                // A failure above must not leave the old build's record in the store for the tests after it.
                _rig.ForgetLaunches();
            }
        }

        /// <summary>
        /// An arena card: the host put an AI in the hull on their own carousel and then claimed that hull. The panel
        /// showed both in it; the spawn seats the humans' hulls first and dealt the AI another (Broadside, seed
        /// 1930511517: shown Scarab, flown Stoat). A pilot's claim now releases the AI's pick, and its seat shows none.
        /// </summary>
        [Test]
        public void Broadside_AnAiPutInTheHullThePilotThenClaims_ShowsNoHullOfItsOwn()
        {
            var card = Card(_rig.ArenaGames, GameModes.Broadside);
            _rig.Open(card);
            if (_rig.AiSeatCount == 0) _rig.TapAddAiOnLineup();
            var mine = _rig.Shown().humans[0].hull;
            Assert.AreNotEqual(VesselClassType.Random, mine, "the carousel shows the pilot a hull");

            _rig.TapAiSeat(0);
            for (int i = 0; i < card.Vessels.Count && _rig.Config.AIVesselAt(0) != mine; i++) _rig.PressVesselArrow(1);
            Assert.AreEqual(mine, _rig.Config.AIVesselAt(0), "the AI can be put in the hull nobody has claimed yet");

            _rig.PressSelectVessel();
            Assert.AreEqual(mine, _rig.Humans[0].ArenaHullClaim, "the pilot holds the hull");
            Assert.AreEqual(VesselClassType.Random, _rig.Config.AIVesselAt(0), "the AI's pick of that hull is released");
            Assert.AreEqual(VesselClassType.Random, _rig.Shown().ai[0].hull, "and its seat shows no hull decided");
            Assert.IsNull(StartAndCheck(card));

            // Negative control: an AI that reaches the spawn with another hull than its seat showed is caught.
            _rig.Open(card);
            if (_rig.AiSeatCount == 0) _rig.TapAddAiOnLineup();
            mine = _rig.Shown().humans[0].hull;
            _rig.TapAiSeat(0);
            for (int i = 0; i < card.Vessels.Count; i++)
            {
                _rig.PressVesselArrow(1);
                if (_rig.Config.AIVesselAt(0) != mine && _rig.Config.AIVesselAt(0) != VesselClassType.Random) break;
            }
            var shown = _rig.Config.AIVesselAt(0);
            Assert.AreNotEqual(VesselClassType.Random, shown, "the AI shows a hull of its own");
            Assert.AreNotEqual(mine, shown, "and not the pilot's");
            var broken = StartAndCheck(card, null, () =>
            {
                var pilots = _rig.Humans[0].NetDefaultVesselType.Value;
                foreach (var vessel in card.Vessels)
                    if (vessel.Class != shown && vessel.Class != pilots) { _rig.GameData.RequestedAIVessels[0] = vessel.Class; break; }
            });
            Caught("LAUNCHED -> SEATED ai[0].hull: " + shown, broken);
        }

        /// <summary>
        /// An arena card: the second AI was put in a hull, the first was left to the draw. The spawn seats them in
        /// order and the first one's draw could take the hull picked for the second (Broadside, seed 1302414222:
        /// shown Meerkat, flown Angler). A draw now leaves the hulls picked for the seats still to come.
        /// </summary>
        [Test]
        public void Broadside_AHullPickedForALaterAi_IsNotDrawnByAnEarlierOne()
        {
            var card = Card(_rig.ArenaGames, GameModes.Broadside);
            _rig.Open(card);
            while (_rig.AiSeatCount < 2) Assert.IsTrue(_rig.TapAddAiOnLineup(), "a second AI can be added");
            var mine = _rig.Shown().humans[0].hull;

            // The hull the rig's draw gives the first unpicked AI: the card's first hull the pilot does not fly.
            var firstDrawn = VesselClassType.Random;
            foreach (var vessel in card.Vessels)
                if (vessel && vessel.Class != mine) { firstDrawn = vessel.Class; break; }

            _rig.TapAiSeat(1);
            for (int i = 0; i < card.Vessels.Count && _rig.Config.AIVesselAt(1) != firstDrawn; i++) _rig.PressVesselArrow(1);
            Assert.AreEqual(firstDrawn, _rig.Config.AIVesselAt(1), "the second AI is put in that hull");
            Assert.AreEqual(VesselClassType.Random, _rig.Config.AIVesselAt(0), "the first AI is left to the draw");

            Assert.IsNull(StartAndCheck(card), "the second AI flies the hull its pedestal shows");
        }

        /// <summary>
        /// An arena card, two pilots: the guest pressed SELECT VESSEL after the host had, and the host's lineup kept
        /// showing the guest in the hull they walked in with (every arena card: shown Squirrel, flown Meerkat).
        /// Nothing redrew the lineup when another pilot's claim landed; it is redrawn when a pilot's hull changes.
        /// </summary>
        [Test]
        public void Regatta_AGuestWhoClaimsAfterTheHost_StandsInTheirHullOnTheHostsLineup()
        {
            var card = Card(_rig.ArenaGames, GameModes.Regatta);
            _rig.SetHumanCount(2);
            _rig.ReturnToMenu();
            _rig.Open(card);
            _rig.PressSelectVessel();
            var walkedInWith = _rig.Shown().humans[1].hull;

            _rig.GuestsCommitTheirHulls();
            var claimed = _rig.Humans[1].ArenaHullClaim;
            Assert.AreNotEqual(VesselClassType.Random, claimed, "the guest holds a hull");
            Assert.AreNotEqual(walkedInWith, claimed, "and not the one the lineup drew them in (else this proves nothing)");
            Assert.AreEqual(claimed, _rig.Shown().humans[1].hull, "the host's lineup shows the hull the guest holds");
            Assert.IsNull(StartAndCheck(card));
        }

        /// <summary>
        /// A guest joined after the host opened the card: the lineup seated both, and the launch kept the seat count
        /// the card opened with (Skim Race, seed 2098106058: two pilots shown, a match sized for one).
        /// </summary>
        [Test]
        public void SkimRace_AGuestWhoJoinsAfterTheCardOpened_IsCountedInTheLaunch()
        {
            var card = Card(_rig.ArcadeGames, GameModes.SkimRace);
            _rig.Open(card);
            Assert.AreEqual(1, _rig.Config.PlayerCount, "the card opens on one seat for a solo host");

            _rig.SetHumanCount(2);
            Assert.AreEqual(2, _rig.Shown().seatCount, "the lineup seats the guest");
            Assert.AreEqual(2, _rig.Config.PlayerCount, "and the seat count follows the party");
            Assert.IsNull(StartAndCheck(card));

            // Negative control: the old launch - a match sized for the seat count the card opened with - is caught.
            // (Changing the count behind the panel before Start is not: Start redraws, and the count follows again.)
            _rig.Open(card);
            _rig.SetHumanCount(2);
            Assert.IsNull(StartAndCheck(card, () => _rig.Config.PlayerCount = 1, null), "Start redraws the roster");
            _rig.Open(card);
            _rig.SetHumanCount(2);
            var broken = StartAndCheck(card, null, () => _rig.GameData.SelectedPlayerCount.Value = 1);
            Caught("SEATED seatCount: the match is sized for 1, 2 pilots are seated", broken);
        }

        /// <summary>
        /// A solo pilot launched on Gold and the card re-opened showing them on Jade (Skim Race, seed 2098106073):
        /// the remembered pick was resolved against the launch's domain COUNT (1 for a solo launch) and fell back.
        /// It is resolved against the teams the card seats (<c>LaunchPreferenceRules.ResolvePilotDomain</c>).
        /// </summary>
        [Test]
        public void SkimRace_APilotWhoLaunchedOnGold_ReopensOnGold()
        {
            var card = Card(_rig.ArcadeGames, GameModes.SkimRace);
            _rig.ForgetLaunches();
            _rig.Open(card);
            Assert.IsTrue(_rig.TapDomainTile(Domains.Gold));
            Assert.AreEqual(1, _rig.Shown().domainCount, "a solo launch: the domain count the launch remembers is 1");
            Assert.IsNull(StartAndCheck(card));

            _rig.Open(card);
            Assert.AreEqual(Domains.Gold, _rig.Humans[0].NetDomain.Value, "the server holds the pilot on the remembered team");
            Assert.AreEqual(Domains.Gold, _rig.Shown().humans[0].domain, "and the panel shows them there");
            Assert.IsNull(StartAndCheck(card), "started untouched, they fly it");

            // Negative control: the old rule (the remembered count, 1) sends the same pick back to Jade, and a
            // team the card does not seat still falls back.
            Assert.AreEqual(Domains.Jade, LaunchPreferenceRules.ResolvePilotDomain(Domains.Gold, 1));
            Assert.AreEqual(Domains.Gold, LaunchPreferenceRules.ResolvePilotDomain(Domains.Gold, card.MaxDomainsAllowed));
            var twoTeams = Card(_rig.ArenaGames, GameModes.AstroLeague);
            Assert.AreEqual(Domains.Jade, LaunchPreferenceRules.ResolvePilotDomain(Domains.Gold, twoTeams.MaxDomainsAllowed));
        }

        /// <summary>
        /// What the player has unlocked: a new player's card (levels 3 and 4 locked) opens on its lowest level, a
        /// locked level refuses the press, a remembered level above the ceiling comes back as the ceiling, and a
        /// mode they have not unlocked at all still holds the card's lowest level - the rule answered 0 there, no
        /// button lit and a launch at intensity 0.
        /// </summary>
        [Test]
        public void IntensityLocks_ALockedLevelIsNeverLitOrLaunched()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            _rig.ForgetLaunches();

            _rig.SetUnlockCeiling(card.Mode, 4);
            _rig.Open(card);
            PressIntensityChecked(card, 4);
            Assert.AreEqual(4, _rig.LitIntensity());
            Assert.IsNull(StartAndCheck(card), "launched at 4 with 4 unlocked");

            int fresh = _rig.NewPlayerCeiling;   // 3 in the shipped config: level 4 is locked for a new player
            Assert.Less(fresh, 4);
            _rig.SetUnlockCeiling(card.Mode, fresh);
            _rig.Open(card);
            Assert.AreEqual(fresh, _rig.LitIntensity(), "the remembered 4 comes back as the highest level unlocked");
            PressIntensityChecked(card, 4);
            Assert.IsNull(_pressFailure);
            Assert.AreEqual(fresh, _rig.Config.Intensity, "the locked 4 refuses the press");
            Assert.IsNull(StartAndCheck(card));

            // A mode not unlocked at all: the rule, then the card.
            Assert.AreEqual(card.MinIntensity, LaunchPreferenceRules.ResolveIntensity(0, card.MinIntensity, card.MaxIntensity, 0));
            Assert.AreEqual(card.MinIntensity, LaunchPreferenceRules.ResolveIntensity(4, card.MinIntensity, card.MaxIntensity, 0));
            Assert.AreEqual(0, UnityEngine.Mathf.Clamp(card.MinIntensity, card.MinIntensity, 0),
                            "negative control: the old unwritten branch, Clamp(min, min, ceiling), answered the ceiling");
            _rig.ForgetLaunches();
            _rig.SetUnlockCeiling(card.Mode, 0);
            _rig.Open(card);
            Assert.AreEqual(card.MinIntensity, _rig.Config.Intensity, "a card of a mode not unlocked holds its lowest level, not 0");
            Assert.IsNull(StartAndCheck(card));
            Recover();

            // Negative controls: a button lit without the card being written, and a locked level launched.
            LogAssert.ignoreFailingMessages = true;
            _rig.SetUnlockCeiling(card.Mode, fresh);
            _rig.ForgetLaunches();
            _rig.Open(card);
            _rig.LightIntensityButtonOnly(2);
            Caught("SHOWN intensity: the row lights 2", StartAndCheck(card));
            Recover();
            _rig.SetUnlockCeiling(card.Mode, fresh);
            _rig.Open(card);
            _rig.Config.Intensity = 4;
            _rig.LightIntensityButtonOnly(4);
            // (A locked button cannot be lit at all, so the row reads as no button for the level the card holds.)
            Caught("the card holds 4", StartAndCheck(card));
        }

        /// <summary>Play Again seats from the launch data again; a launch value that moved in between is caught.</summary>
        [Test]
        public void Control_ARematchSeatedDifferently_IsCaught()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            LogAssert.ignoreFailingMessages = true;
            _rig.ForgetLaunches();

            _rig.Open(card);
            _rig.TapDomainTile(Domains.Ruby);
            Caught("SEATED -> PLAY AGAIN 1 humans[0].domain: Ruby -> Jade", StartAndCheck(card, null, null, () =>
            {
                _rig.GameData.LaunchDomains.Clear();
                _rig.Humans[0].NetDomain.Value = Domains.Jade;
            }));
            Recover();

            _rig.Open(card);
            _rig.TapAddAiOnTile(Domains.Gold);
            Caught("SEATED -> PLAY AGAIN 1 ai[1].domain: Gold -> Ruby", StartAndCheck(card, null, null,
                () => _rig.GameData.RequestedAIDomains[1] = Domains.Ruby));
            Recover();

            _rig.Open(card);
            _rig.PressIntensity(4);
            Caught("SEATED -> PLAY AGAIN 1 intensity: 4 -> 1", StartAndCheck(card, null, null,
                () => _rig.GameData.SelectedIntensity.Value = 1));
        }

        /// <summary>A mode that cannot end with one team holds Start, and a held Start writes nothing.</summary>
        [Test]
        public void AOneTeamLobby_HoldsStart_AndLaunchesNothing()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Joust);
            _rig.Open(card);
            Assert.AreEqual(1, _rig.AiSeatCount, "Joust opens with one AI opposite a solo host");
            _rig.TapAiSeat(0);
            _rig.TapSeatCardTeam(Domains.Jade);

            Assert.IsNull(StartAndCheck(card));
            Assert.AreEqual(1, _held, "Start was held");
            Assert.AreEqual(0, _launches, "and nothing launched");
            Assert.AreNotEqual(GameModes.Joust, _rig.GameData.GameMode, "the launch data was not written");
        }

        // ── Negative controls: each link of the chain, broken, is reported by its stage and field ──

        [Test]
        public void Control_TheMenusIntensityLandingAfterStart_IsCaught()
        {
            // Yash, 2026-12-13: "it defaulted to 4, I saw it in the UI, but when I'm playing it's intensity 1".
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            Assert.IsNull(Broken(card, () => _rig.PressIntensity(4), null, null), "the unbroken launch agrees");
            var broken = Broken(card, () => _rig.PressIntensity(4), null,
                                () => _rig.GameData.SelectedIntensity.Value = ArcadeLaunchRig.MenuIntensity);
            Caught("LAUNCHED -> SEATED intensity: 4 -> 1", broken);
        }

        [Test]
        public void Control_ARowThatWasNotRedrawn_IsCaught()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            var broken = Broken(card, () => _rig.PressIntensity(4), () => _rig.Config.Intensity = 2, null);
            Caught("SHOWN -> LAUNCHED intensity: 4 -> 2", broken);
        }

        [Test]
        public void Control_APilotMovedAfterStart_IsCaught()
        {
            // Yash, 2026-12-13, Slingshot: shown on Ruby, flown on another domain.
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            Assert.IsNull(Broken(card, () => _rig.TapDomainTile(Domains.Ruby), null, null), "the unbroken launch agrees");
            var broken = Broken(card, () => _rig.TapDomainTile(Domains.Ruby), null, () =>
            {
                _rig.GameData.LaunchDomains.Clear();   // without the launch's hold nothing seats them back
                _rig.Humans[0].NetDomain.Value = Domains.Jade;
            });
            Caught("LAUNCHED -> SEATED humans[0].domain: Ruby -> Jade", broken);
        }

        [Test]
        public void Control_AnAiSeatedOffItsShownDomain_IsCaught()
        {
            // Yash, 2026-12-05: an AI shown on Gold flew Jade.
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            var afterStart = Broken(card, () => _rig.TapAddAiOnTile(Domains.Gold), null,
                                    () => _rig.GameData.RequestedAIDomains[1] = Domains.Jade);
            Caught("LAUNCHED -> SEATED ai[1].domain: Gold -> Jade", afterStart);

            var staleLineup = Broken(card, () => _rig.TapAddAiOnTile(Domains.Gold),
                                     () => _rig.Config.AIDomains[1] = Domains.Jade, null);
            Caught("SHOWN -> LAUNCHED ai[1].domain: Gold -> Jade", staleLineup);
        }

        [Test]
        public void Control_AnAiFlyingAnotherLevelThanItsPedestal_IsCaught()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            Assert.IsNull(Broken(card, () => _rig.PressDifficulty(AIDifficulty.Hard), null, null), "the unbroken launch agrees");
            var afterStart = Broken(card, () => _rig.PressDifficulty(AIDifficulty.Hard), null,
                                    () => _rig.GameData.RequestedAIDifficulty = AIDifficulty.Easy);
            Caught("LAUNCHED -> SEATED ai[0].level: Hard -> Easy", afterStart);

            var stalePedestal = Broken(card, () => _rig.PressDifficulty(AIDifficulty.Hard),
                                       () => _rig.Config.AIDifficulty = AIDifficulty.Easy, null);
            Caught("SHOWN -> LAUNCHED ai[0].level: Hard -> Easy", stalePedestal);
        }

        [Test]
        public void Control_ASeatOrDomainCountThatMoves_IsCaught()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            var seats = Broken(card, null, null, () => _rig.GameData.RequestedAIBackfillCount++);
            Caught("LAUNCHED -> SEATED seatCount: 2 -> 3", seats);

            var domains = Broken(card, null, null, () => _rig.GameData.RequestedDomainCount = 1);
            Caught("LAUNCHED -> SEATED domainCount: 2 -> 1", domains);
        }

        [Test]
        public void Control_APilotInAnotherHullThanTheirSeatShows_IsCaught()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Scurry);   // a card with several hulls
            Assert.Greater(card.Vessels.Count, 1);
            VesselClassType Another()
            {
                var shown = _rig.Humans[0].NetDefaultVesselType.Value;
                foreach (var vessel in card.Vessels)
                    if (vessel.Class != shown) return vessel.Class;
                return shown;
            }

            // On the pilot alone it heals twice: Start commits the hull the panel shows onto the pilot, and the
            // scene re-reads the owner's hull from the shared selection (Player.PrepareForNewScene).
            Assert.IsNull(Broken(card, null, () => _rig.Humans[0].NetDefaultVesselType.Value = Another(), null));
            Assert.IsNull(Broken(card, null, null, () => _rig.Humans[0].NetDefaultVesselType.Value = Another()));
            // The shared selection moving after Start is what puts the pilot in another hull.
            Caught("LAUNCHED -> SEATED humans[0].hull",
                                  Broken(card, null, null, () => _rig.GameData.selectedVesselClass.Value = Another()));
        }

        [Test]
        public void Control_FirstDifference_NamesEveryField()
        {
            ArcadeLaunchTerms Terms() => new()
            {
                intensity = 3, seatCount = 3, domainCount = 3,
                humans = { new ArcadeLaunchTerms.Human { clientId = 0, domain = Domains.Jade, hull = VesselClassType.Squirrel } },
                ai =
                {
                    new ArcadeLaunchTerms.Ai { ordinal = 0, domain = Domains.Ruby, level = AIDifficulty.Hard, hull = VesselClassType.Manta },
                    new ArcadeLaunchTerms.Ai { ordinal = 1, domain = Domains.Gold, level = AIDifficulty.Easy, hull = VesselClassType.Random },
                },
            };
            string Difference(Action<ArcadeLaunchTerms> change)
            {
                var changed = Terms();
                change(changed);
                return ArcadeLaunchTerms.FirstDifference(Terms(), changed);
            }

            Assert.IsNull(Difference(_ => { }));
            StringAssert.StartsWith("intensity", Difference(t => t.intensity = 1));
            StringAssert.StartsWith("seatCount", Difference(t => t.seatCount = 2));
            StringAssert.StartsWith("domainCount", Difference(t => t.domainCount = 2));
            StringAssert.StartsWith("humans.Count", Difference(t => t.humans.Clear()));
            StringAssert.StartsWith("humans[0].domain", Difference(t => t.humans[0] = new ArcadeLaunchTerms.Human { domain = Domains.Gold, hull = VesselClassType.Squirrel }));
            StringAssert.StartsWith("humans[0].hull", Difference(t => t.humans[0] = new ArcadeLaunchTerms.Human { domain = Domains.Jade, hull = VesselClassType.Manta }));
            StringAssert.StartsWith("ai.Count", Difference(t => t.ai.RemoveAt(1)));
            StringAssert.StartsWith("ai[0].domain", Difference(t => t.ai[0] = new ArcadeLaunchTerms.Ai { domain = Domains.Jade, level = AIDifficulty.Hard, hull = VesselClassType.Manta }));
            StringAssert.StartsWith("ai[0].level", Difference(t => t.ai[0] = new ArcadeLaunchTerms.Ai { domain = Domains.Ruby, level = AIDifficulty.Easy, hull = VesselClassType.Manta }));
            StringAssert.StartsWith("ai[0].hull", Difference(t => t.ai[0] = new ArcadeLaunchTerms.Ai { domain = Domains.Ruby, level = AIDifficulty.Hard, hull = VesselClassType.Rhino }));
            Assert.IsNull(Difference(t => t.ai[1] = new ArcadeLaunchTerms.Ai { ordinal = 1, domain = Domains.Gold, level = AIDifficulty.Easy, hull = VesselClassType.Rhino }),
                          "a hull one stage does not decide matches any");
        }

        [Test]
        public void Control_AScoreboardRowUnderAnotherTeam_IsCaught()
        {
            var seated = new ArcadeLaunchTerms
            {
                intensity = 1, seatCount = 3, domainCount = 3,
                humans = { new ArcadeLaunchTerms.Human { clientId = 0, domain = Domains.Gold } },
                ai =
                {
                    new ArcadeLaunchTerms.Ai { ordinal = 0, domain = Domains.Jade },
                    new ArcadeLaunchTerms.Ai { ordinal = 1, domain = Domains.Ruby },
                },
            };
            // Yash, 2026-12-13: "I chose one gold, one jade, one ruby".
            Assert.IsNull(ArcadeLaunchTerms.FirstDifference(seated, Reported(seated)), "one pilot a team, reported so");

            // "...and here it shows I had a teammate of gold": the board built from a roster where the Jade AI was
            // seated on Gold reports it there, and against what was chosen that is the mismatch.
            var flown = new ArcadeLaunchTerms
            {
                intensity = 1, seatCount = 3, domainCount = 3, humans = seated.humans,
                ai =
                {
                    new ArcadeLaunchTerms.Ai { ordinal = 0, domain = Domains.Gold },
                    new ArcadeLaunchTerms.Ai { ordinal = 1, domain = Domains.Ruby },
                },
            };
            Caught("ai[0].domain: Jade -> Gold", ArcadeLaunchTerms.FirstDifference(seated, Reported(flown)));
        }

        /// <summary>Open <paramref name="card"/>, set it up, and run the chain with a break in it; expected error logs
        /// (the game's own tripwires fire on some breaks) do not fail the test.</summary>
        string Broken(SO_ArcadeGame card, Action setUp, Action beforeStart, Action afterLaunch)
        {
            LogAssert.ignoreFailingMessages = true;
            _rig.ForgetLaunches();
            _rig.Open(card);
            setUp?.Invoke();
            var result = StartAndCheck(card, beforeStart, afterLaunch);
            Recover();
            return result;
        }

        /// <summary>A control's verdict: the broken chain was reported, and by the stage and field expected. A chain
        /// that reports nothing fails here by this assertion, never by an exception.</summary>
        static void Caught(string expected, string failure)
        {
            Assert.IsNotNull(failure, $"the break was not caught: nothing was reported where '{expected}' was expected");
            StringAssert.Contains(expected, failure);
        }

        static SO_ArcadeGame Card(SO_GameList list, GameModes mode)
        {
            foreach (var card in list.Games)
                if (card && card.Mode == mode) return card;
            Assert.Fail($"{mode} is not on the {list.name} list");
            return null;
        }

        sealed class Setup
        {
            public string Name;
            public int Seed;
            public Func<string> Run;
        }

        IEnumerable<Setup> SetupsFor(SO_ArcadeGame card, SO_GameList list)
        {
            yield return new Setup { Name = "default", Run = () => Launch(card) };
            yield return new Setup { Name = "seat count after placing AI", Run = () => SeatCountAfterPlacingAi(card) };
            yield return new Setup { Name = "domain after the bots were drawn", Run = () => DomainAfterBots(card) };
            yield return new Setup { Name = "card A then card B", Run = () => CardAThenB(card, list) };
            yield return new Setup { Name = "launch, menu, launch untouched", Run = () => LaunchMenuLaunch(card) };
            yield return new Setup { Name = "the menu's seed lands before Start", Run = () => MenuSeedBeforeStart(card) };
            foreach (var setup in HoleSetups(card)) yield return setup;   // ArcadeLaunchFidelityHolesTests.cs

            for (int n = 0; n < Setups; n++)
            {
                int seed = unchecked(Seed * 31 + StableHash(card.name) * 17 + n);
                yield return new Setup { Name = "random " + n, Seed = seed, Run = () => RandomSetup(card, list, seed) };
            }
        }

        // ── Setups ──────────────────────────────────────────────────────────

        /// <summary>Open the card, touch nothing, Start.</summary>
        string Launch(SO_ArcadeGame card)
        {
            _rig.Open(card);
            return StartAndCheck(card);
        }

        /// <summary>Place AI, then move the seat count both ways (the roster that "moved at Start", 2026-12-05).</summary>
        string SeatCountAfterPlacingAi(SO_ArcadeGame card)
        {
            _rig.Open(card);
            _rig.TapAddAiOnTile(Domains.Gold);
            _rig.TapAddAiOnLineup();
            if (_rig.AiSeatCount > 0) _rig.TapKickAi(0);
            _rig.TapAddAiOnTile(Domains.Ruby);
            return StartAndCheck(card);
        }

        /// <summary>The pilot picks a domain after the card drew its default bots (Slingshot, 2026-12-12 and 12-13).</summary>
        string DomainAfterBots(SO_ArcadeGame card)
        {
            _rig.Open(card);
            _rig.TapDomainTile(Domains.Ruby);
            _rig.TapDomainTile(Domains.Gold);
            return StartAndCheck(card);
        }

        /// <summary>Another card is opened and set up first; nothing of it may reach this card's launch.</summary>
        string CardAThenB(SO_ArcadeGame card, SO_GameList list)
        {
            var other = list.Games[(list.Games.IndexOf(card) + 1) % list.Games.Count];
            _rig.Open(other);
            _rig.PressIntensity(other.MaxIntensity);
            _rig.TapDomainTile(Domains.Gold);
            _rig.TapAddAiOnLineup();
            _rig.PressDifficulty(AIDifficulty.Hard);
            _rig.Close();
            _rig.Open(card);
            return StartAndCheck(card);
        }

        /// <summary>The card is set off the menu's values, then the menu's own seed of the shared fields lands while
        /// the card is still open (it re-seeds on its own schedule); Start must still launch what the panel shows.</summary>
        string MenuSeedBeforeStart(SO_ArcadeGame card)
        {
            _rig.Open(card);
            _rig.PressIntensity(card.MaxIntensity);
            _rig.PressVesselArrow(1);
            _rig.TapAddAiOnLineup();
            _rig.PressSelectVessel();   // an arena card: the hull is claimed before the seed lands
            _rig.MenuSeedsWhileCardOpen();
            return StartAndCheck(card);
        }

        /// <summary>
        /// An arena card: the pilot claimed a hull, then the menu's seed of the shared hull landed before Start. Start
        /// wrote the pilot's own hull but not the shared one, and the scene re-reads the owner's hull from the shared
        /// one: claimed Dolphin, flew the menu's Squirrel (all four arena cards). Start writes the shared hull too.
        /// </summary>
        [Test]
        public void Regatta_TheMenusHullLandingAfterTheClaim_DoesNotReachTheMatch()
        {
            var card = Card(_rig.ArenaGames, GameModes.Regatta);
            _rig.ForgetLaunches();
            _rig.Open(card);
            for (int i = 0; i < card.Vessels.Count && _rig.Shown().humans[0].hull == ArcadeLaunchRig.MenuVesselClass; i++)
                _rig.PressVesselArrow(1);
            _rig.PressSelectVessel();
            var claimed = _rig.Humans[0].ArenaHullClaim;
            Assert.AreNotEqual(ArcadeLaunchRig.MenuVesselClass, claimed, "the pilot holds a hull that is not the menu's");

            _rig.MenuSeedsWhileCardOpen();
            Assert.IsNull(StartAndCheck(card), "the pilot flies the hull they claimed");

            // Negative control: the shared hull moving AFTER Start is what the scene would then read.
            _rig.Open(card);
            _rig.PressVesselArrow(1);
            LogAssert.ignoreFailingMessages = true;
            Caught("LAUNCHED -> SEATED humans[0].hull", StartAndCheck(card, null,
                () => _rig.GameData.selectedVesselClass.Value = ArcadeLaunchRig.MenuVesselClass == claimed ? VesselClassType.Manta : claimed));
        }

        /// <summary>A set-up launch, the way back through the menu (which re-seeds the shared fields), then the card
        /// re-opened on its remembered values and started untouched (Intensity 4 shown, 1 flown).</summary>
        string LaunchMenuLaunch(SO_ArcadeGame card)
        {
            _rig.Open(card);
            _rig.PressIntensity(card.MaxIntensity);
            _rig.TapDomainTile(Domains.Ruby);
            _rig.TapAddAiOnTile(Domains.Gold);
            _rig.PressDifficulty(AIDifficulty.Hard);
            _rig.Frame();
            var launchedWith = _rig.Shown();
            var first = StartAndCheck(card);
            if (first != null) return "first launch: " + first;

            _rig.Open(card);
            // The card re-opens on what it was last launched with (the remembered setup), nothing pressed.
            var reopened = ArcadeLaunchTerms.FirstDifference(launchedWith, _rig.Shown());
            if (reopened != null && _rig.OpenCard == card && !_rig.StartHeldByOneTeam && launchedWith.ai.Count > 0)
                return $"LAUNCHED -> RE-OPENED {reopened}\n  launched  {launchedWith}\n  re-opened {_rig.Shown()}";
            return StartAndCheck(card);
        }

        /// <summary>
        /// A seeded random party, another card opened first some of the time, then one or two launches of this card:
        /// each after a random run of what a player can press, or untouched on the remembered values.
        /// </summary>
        string RandomSetup(SO_ArcadeGame card, SO_GameList list, int seed)
        {
            var random = new Random(seed);
            // What this player has unlocked on this card: everything, or a new player's ceiling.
            int ceiling = random.Next(2) == 0 ? 4 : random.Next(_rig.NewPlayerCeiling, 5);
            _rig.SetUnlockCeiling(card.Mode, ceiling);
            int humans = random.Next(10) switch { < 7 => 1, < 9 => 2, _ => 3 };
            _rig.SetHumanCount(Math.Min(humans, card.MaxSeats));
            _rig.ReturnToMenu();

            if (random.Next(4) == 0)
            {
                _rig.Open(list.Games[random.Next(list.Games.Count)]);
                Press(random, random.Next(3));
                _rig.Close();
            }

            _lastShown = null;
            int rounds = 1 + random.Next(2);
            for (int round = 0; round < rounds; round++)
            {
                // A second launch can find less unlocked than the first was made with: the remembered level is above it.
                if (round > 0 && random.Next(3) == 0) _rig.SetUnlockCeiling(card.Mode, _rig.NewPlayerCeiling);
                _rig.Open(card);
                if (round > 0 && CheckReopen)
                {
                    var reopened = ReopenedDifference();
                    if (reopened != null) return reopened;
                }
                bool untouched = round > 0 && random.Next(2) == 0;
                if (!untouched) Press(random, random.Next(8));
                int launchesBefore = _launches;
                var failure = StartAndCheck(card);
                if (_launches == launchesBefore) _lastShown = null;
                if (failure != null) return $"launch {round + 1} of {rounds}: {failure}";
            }
            return null;
        }

        /// <summary>
        /// A solo host's card re-opens on the roster it was last launched with: the intensity (at most what is
        /// unlocked now), the seat and domain counts, the pilot's domain and every AI's domain. On by default;
        /// ARCADE_FIDELITY_REOPEN=0 turns it off.
        /// </summary>
        string ReopenedDifference()
        {
            if (_lastShown == null || _rig.Humans.Count != 1 || _lastShown.humans.Count != 1) return null;
            // A level above what the player has unlocked now comes back as the highest level unlocked.
            var card = _rig.OpenCard;
            int ceiling = card.ArenaRules ? _lastShown.intensity : Math.Max(card.MinIntensity, _rig.UnlockCeiling(card));
            var launched = new ArcadeLaunchTerms
            {
                intensity = Math.Min(_lastShown.intensity, ceiling), seatCount = _lastShown.seatCount,
                domainCount = _lastShown.domainCount, humans = _lastShown.humans,
            };
            // Each AI's own level and an ally's picked hull are per session by design; its domain is remembered.
            foreach (var ai in _lastShown.ai)
                launched.ai.Add(new ArcadeLaunchTerms.Ai { ordinal = ai.ordinal, domain = ai.domain });
            var now = _rig.Shown();
            var difference = ArcadeLaunchTerms.FirstDifference(launched, now);
            return difference == null
                ? null
                : $"LAUNCHED -> RE-OPENED {difference}\n  launched  {_lastShown}\n  re-opened {now}";
        }

        // A press that did what it must not (a locked level taking the press), reported at the next Start.
        string _pressFailure;

        /// <summary>Press a level of the intensity row: an unlocked one is lit and held, a locked one is refused and
        /// nothing moves.</summary>
        void PressIntensityChecked(SO_ArcadeGame card, int level)
        {
            int lit = _rig.LitIntensity(), held = _rig.Config.Intensity;
            bool locked = level > Math.Max(card.MinIntensity, _rig.UnlockCeiling(card));
            _rig.PressIntensity(level);
            if (card.ArenaRules || _rig.Modal.IsWeeklyChallengeSession) return;
            if (locked && (_rig.LitIntensity() != lit || _rig.Config.Intensity != held))
                _pressFailure ??= $"a press on locked level {level} moved the row: lit {lit} -> {_rig.LitIntensity()}, held {held} -> {_rig.Config.Intensity}";
            if (!locked && _rig.Panel && _rig.LitIntensity() != 0 && _rig.Config.Intensity != level)
                _pressFailure ??= $"a press on unlocked level {level} left the card on {_rig.Config.Intensity}";
        }

        /// <summary>Press <paramref name="count"/> random controls on the open card.</summary>
        void Press(Random random, int count)
        {
            var card = _rig.OpenCard;
            for (int i = 0; i < count && card; i++)
            {
                switch (random.Next(15))
                {
                    case 0: PressIntensityChecked(card, random.Next(card.MinIntensity, card.MaxIntensity + 1)); break;
                    case 1: _rig.TapDomainTile(Teams[random.Next(Teams.Length)]); break;
                    case 2: _rig.TapOwnSeat(); _rig.TapSeatCardTeam(Teams[random.Next(Teams.Length)]); break;
                    case 3: _rig.TapAddAiOnTile(Teams[random.Next(Teams.Length)]); break;
                    case 4: _rig.TapAddAiOnLineup(); break;
                    case 5: if (_rig.AiSeatCount > 0) _rig.TapKickAi(random.Next(_rig.AiSeatCount)); break;
                    case 6:
                        if (_rig.AiSeatCount == 0) break;
                        _rig.TapAiSeat(random.Next(_rig.AiSeatCount));
                        _rig.TapSeatCardTeam(Teams[random.Next(Teams.Length)]);
                        break;
                    case 7: _rig.PressDifficulty(Levels[random.Next(Levels.Length)]); break;
                    case 8:
                        if (_rig.AiSeatCount == 0) break;
                        _rig.TapAiSeat(random.Next(_rig.AiSeatCount));
                        _rig.PressDifficulty(Levels[random.Next(Levels.Length)]);
                        break;
                    case 9: _rig.GuestPicksDomain(random.Next(1, 3), Teams[random.Next(Teams.Length)]); break;
                    case 10: _rig.PressVesselArrow(random.Next(2) == 0 ? -1 : 1); break;
                    case 11: _rig.SetHumanCount(Math.Min(_rig.Humans.Count + 1, Math.Min(3, card.MaxSeats))); break;
                    case 12: _rig.SetHumanCount(_rig.Humans.Count - 1); break;
                    case 13: _rig.StepVesselSelection(random.Next(2) == 0 ? -1 : 1); break;
                    case 14: _rig.MenuSeedsWhileCardOpen(); break;
                }
            }
        }

        // ── The chain ───────────────────────────────────────────────────────

        /// <summary>
        /// Start the open card and hold its four stages together. Returns null when they agree (or when Start is
        /// rightly held), else the first mismatch as <c>STAGE -> STAGE field: expected -> actual</c>.
        /// </summary>
        string StartAndCheck(SO_ArcadeGame card) => StartAndCheck(card, null, null);

        string StartAndCheck(SO_ArcadeGame card, Action beforeStart, Action afterLaunch) =>
            StartAndCheck(card, beforeStart, afterLaunch, null);

        /// <summary>Rematches seated after every launch.</summary>
        const int Rematches = 2;

        /// <param name="beforeStart">Runs after the panel was read and before Start (a negative control changes
        /// something behind the panel's back here).</param>
        /// <param name="afterLaunch">Runs between Start and the match's spawn (a negative control breaks the chain here).</param>
        /// <param name="beforeRematch">Runs before each Play Again (a negative control changes the launch data here).</param>
        string StartAndCheck(SO_ArcadeGame card, Action beforeStart, Action afterLaunch, Action beforeRematch) =>
            StartAndCheck(card, beforeStart, afterLaunch, beforeRematch, null);

        /// <param name="afterMatch">Runs on the seated match after its rematches, before the way back to the menu:
        /// what the end screen can launch from here. Returns a mismatch or null.</param>
        string StartAndCheck(SO_ArcadeGame card, Action beforeStart, Action afterLaunch, Action beforeRematch,
                             Func<ArcadeLaunchTerms, string> afterMatch)
        {
            if (_rig.OpenCard != card) return $"the panel holds {(_rig.OpenCard ? _rig.OpenCard.name : "no card")}";

            // The guests' own panels commit their hulls; an arena card holds Start until the pilot has claimed the
            // hull on show.
            if (!_rig.SettleVesselSelection()) return $"the {_rig.VesselSelection} vessel selection never let Start go";
            _rig.PressSelectVessel();
            _rig.GuestsCommitTheirHulls();   // after the host's own: nothing the host presses redraws their seats
            _rig.Frame();

            var shown = _rig.Shown();
            bool heldByOneTeam = _rig.StartHeldByOneTeam;
            bool offersDifficulty = _rig.OffersDifficulty;
            if (_pressFailure != null) return _pressFailure;
            var lock_ = IntensityLockMismatch(card, shown);
            if (lock_ != null) return lock_;
            var drawn = DrawnMismatch(card, shown);   // the pedestals against the seat model (ArcadeLaunchFidelityHolesTests.cs)
            if (drawn != null) return drawn;
            var team = TeamMismatch(card, "SHOWN", shown);
            if (team != null) return team;
            beforeStart?.Invoke();


            if (!_rig.PressStart())
            {
                if (!heldByOneTeam) return "Start launched nothing, and no rule on the panel holds it";
                if (_rig.GameData.LaunchDomains.IsArmed) return "a held Start still wrote the launch";
                _held++;
                _rig.Close();
                return null;
            }
            if (heldByOneTeam) return "Start launched a lobby with every pilot on one team";
            _launches++;
            _lastShown = shown;
            Count(shown, offersDifficulty);

            // (a) SHOWN = (b) LAUNCHED.
            var launched = _rig.Launched();
            if (_rig.GameData.GameMode != card.Mode)
                return $"SHOWN -> LAUNCHED mode: {card.Mode} -> {_rig.GameData.GameMode}";
            if (_rig.GameData.SceneName != card.SceneName)
                return $"SHOWN -> LAUNCHED scene: {card.SceneName} -> {_rig.GameData.SceneName}";
            var difference = ArcadeLaunchTerms.FirstDifference(shown, launched);
            if (difference != null) return $"SHOWN -> LAUNCHED {difference}\n  shown    {shown}\n  launched {launched}";
            foreach (var ai in shown.ai)
                if (offersDifficulty && ai.level == 0) return $"SHOWN ai[{ai.ordinal}].level: the pedestal names no level";
            foreach (var ai in launched.ai)
                if (!offersDifficulty && ai.level != AIDifficultyRules.Default)
                    return $"LAUNCHED ai[{ai.ordinal}].level: {ai.level} on a card that offers no difficulty";

            afterLaunch?.Invoke();

            // (c) SEATED: the scene loads, the spawn seats everyone from the launch data.
            _rig.LoadGameScene();
            var seated = _rig.Seated();
            // A pilot's pick widens the match up to the mode's own limit; nothing else may move the count.
            int widened = WidenedDomainCount(launched, card);
            difference = ArcadeLaunchTerms.FirstDifference(With(launched, widened), seated);
            if (difference != null) return $"LAUNCHED -> SEATED {difference}\n  launched {launched}\n  seated   {seated}";
            difference = ArcadeLaunchTerms.FirstDifference(With(shown, widened), seated);
            if (difference != null) return $"SHOWN -> SEATED {difference}\n  shown  {shown}\n  seated {seated}";
            if (_rig.GameData.SelectedPlayerCount.Value != seated.seatCount)
                return $"SEATED seatCount: the match is sized for {_rig.GameData.SelectedPlayerCount.Value}, " +
                       $"{seated.seatCount} pilots are seated";
            var unique = UniqueHullMismatch(card, seated);
            if (unique != null) return "SEATED " + unique;
            foreach (var ai in seated.ai)
                if (!OnCard(card, ai.hull)) return $"SEATED ai[{ai.ordinal}].hull: {ai.hull} is not a hull of this card";
            foreach (var human in seated.humans)
                if (!OnCard(card, human.hull)) return $"SEATED humans[{human.clientId}].hull: {human.hull} is not a hull of this card";
            team = TeamMismatch(card, "SEATED", seated);
            if (team != null) return team;

            // (d) REPORTED: every pilot's scoreboard row carries the domain they were seated on.
            var reported = Reported(seated);
            difference = ArcadeLaunchTerms.FirstDifference(seated, reported);
            if (difference != null) return $"SEATED -> REPORTED {difference}\n  seated   {seated}\n  reported {reported}";

            // Play Again: the scene reloads and the spawn seats from the same launch data, after the first seating
            // already moved pilots and widened the domain count. Every rematch seats exactly as the first match did.
            for (int rematch = 1; rematch <= Rematches; rematch++)
            {
                beforeRematch?.Invoke();
                _rig.PlayAgain();
                var again = _rig.Seated();
                difference = ArcadeLaunchTerms.FirstDifference(seated, again) ?? ArcadeLaunchTerms.FirstDifference(again, seated);
                if (difference == null && _rig.GameData.SelectedPlayerCount.Value != again.seatCount)
                    difference = $"seatCount: the match is sized for {_rig.GameData.SelectedPlayerCount.Value}";
                if (difference != null)
                    return $"SEATED -> PLAY AGAIN {rematch} {difference}\n  seated     {seated}\n  play again {again}";
            }

            var crossing = afterMatch?.Invoke(seated);
            if (crossing != null) return crossing;

            _rig.ReturnToMenu();
            return null;
        }

        /// <summary>
        /// The intensity row against what the player has unlocked: the lit button is the level the card holds (and
        /// so the level Start writes); a locked level is never lit; an arena card always holds the arena intensity
        /// and a weekly challenge its pinned level, whatever is unlocked. A mode the player has not unlocked at all
        /// holds the card's lowest level (<c>LaunchPreferenceRules.ResolveIntensity</c>).
        /// </summary>
        string IntensityLockMismatch(SO_ArcadeGame card, ArcadeLaunchTerms shown)
        {
            int held = _rig.Config.Intensity;
            if (card.ArenaRules)
                return held == SO_ArcadeGame.ArenaIntensity ? null : $"SHOWN intensity: an arena card holds {held}";
            if (_rig.LitIntensity() != held)
                return $"SHOWN intensity: the row lights {_rig.LitIntensity()} (0 = no button), the card holds {held}";
            if (shown.intensity != held) return $"SHOWN intensity: read {shown.intensity}, the card holds {held}";
            if (held < card.MinIntensity || held > card.MaxIntensity)
                return $"SHOWN intensity: {held} is outside the card's {card.MinIntensity}..{card.MaxIntensity}";
            int ceiling = Math.Max(card.MinIntensity, _rig.UnlockCeiling(card));
            if (!_rig.Modal.IsWeeklyChallengeSession && held > ceiling)
                return $"SHOWN intensity: {held} is lit, and the player has unlocked {ceiling}";
            return null;
        }

        /// <summary>The domain count the spawn may reach: the launch's, raised to cover a human's domain where the
        /// mode allows that many (<c>ServerPlayerVesselInitializerWithAI.SeatHumansForMatch</c>).</summary>
        static int WidenedDomainCount(ArcadeLaunchTerms launched, SO_ArcadeGame card)
        {
            int count = launched.domainCount;
            int cap = Math.Clamp(card.MaxDomainsAllowed, 1, Teams.Length);
            foreach (var human in launched.humans)
            {
                int needed = Array.IndexOf(Teams, human.domain) + 1;
                if (needed > count && needed <= cap) count = needed;
            }
            return count;
        }

        static ArcadeLaunchTerms With(ArcadeLaunchTerms terms, int domainCount) => new()
        {
            intensity = terms.intensity, seatCount = terms.seatCount, domainCount = domainCount,
            humans = terms.humans, ai = terms.ai,
        };

        /// <summary>An arena card: every hull is flown by one pilot, while the card has a hull for every seat.</summary>
        static string UniqueHullMismatch(SO_ArcadeGame card, ArcadeLaunchTerms seated)
        {
            if (!card.ArenaRules || seated.seatCount > card.DistinctHullCount) return null;
            var flown = new HashSet<VesselClassType>();
            foreach (var human in seated.humans)
                if (!flown.Add(human.hull)) return $"humans[{human.clientId}].hull: {human.hull} is flown twice on an arena card";
            foreach (var ai in seated.ai)
                if (!flown.Add(ai.hull)) return $"ai[{ai.ordinal}].hull: {ai.hull} is flown twice on an arena card";
            return null;
        }

        /// <summary>
        /// Every pilot and AI at <paramref name="stage"/> stands on a team the card seats: one of its first
        /// <see cref="SO_ArcadeGame.MaxDomainsAllowed"/> of Jade, Ruby, Gold, the limit the spawn widens a match to
        /// (<see cref="WidenedDomainCount"/>). The stages can agree with each other on a team the mode never scores (a
        /// lineup an older build saved was shown, launched and seated on Gold on a two-team card), so the chain alone
        /// does not hold this.
        /// </summary>
        static string TeamMismatch(SO_ArcadeGame card, string stage, ArcadeLaunchTerms terms)
        {
            int teams = Math.Clamp(card.MaxDomainsAllowed, 1, Teams.Length);
            foreach (var human in terms.humans)
                if (!IsTeamOf(teams, human.domain))
                    return $"{stage} humans[{human.clientId}].domain: {human.domain} is not a team of this card";
            foreach (var ai in terms.ai)
                if (!IsTeamOf(teams, ai.domain))
                    return $"{stage} ai[{ai.ordinal}].domain: {ai.domain} is not a team of this card";
            return null;
        }

        static bool IsTeamOf(int teams, Domains domain)
        {
            int team = Array.IndexOf(Teams, domain);
            return team >= 0 && team < teams;
        }

        static bool OnCard(SO_ArcadeGame card, VesselClassType hull)
        {
            if (card.OpponentAIVessel && card.OpponentAIVessel.Class == hull) return true;
            if (card.Vessels == null || card.Vessels.Count == 0) return true;
            foreach (var vessel in card.Vessels)
                if (vessel && vessel.Class == hull) return true;
            return false;
        }

        /// <summary>
        /// REPORTED: the seated pilots through the scoreboard's own builders (<see cref="ScoreResultBuilder"/>,
        /// <see cref="ScoreboardLadder"/>), read back as the domain each pilot's row is drawn under - its own, and
        /// its team header's when the ladder groups teams.
        /// </summary>
        static ArcadeLaunchTerms Reported(ArcadeLaunchTerms seated)
        {
            var rows = new List<ScoreResultBuilder.Row>();
            foreach (var human in seated.humans)
                rows.Add(new ScoreResultBuilder.Row("H" + human.clientId, human.domain, 100 - rows.Count, "", ""));
            foreach (var ai in seated.ai)
                rows.Add(new ScoreResultBuilder.Row("A" + ai.ordinal, ai.domain, 100 - rows.Count, "", ""));
            var results = ScoreResultBuilder.Build(rows, golfRules: false);

            var drawnUnder = new Dictionary<string, Domains>();
            var header = Domains.Blue;
            bool grouped = false;
            foreach (var entry in ScoreboardLadder.Build(results, Domains.Blue))
            {
                if (entry.IsHeader) { header = entry.Domain; grouped = true; continue; }
                // A row under a team header is read as that team's, whatever its own colour says.
                var domain = grouped && header != entry.Domain ? header : entry.Domain;
                if (results[entry.ResultIndex].Domain != entry.Domain) domain = Domains.Blue;
                drawnUnder[results[entry.ResultIndex].Name] = domain;
            }

            var reported = new ArcadeLaunchTerms
            {
                intensity = seated.intensity, seatCount = drawnUnder.Count, domainCount = seated.domainCount,
            };
            foreach (var human in seated.humans)
                reported.humans.Add(new ArcadeLaunchTerms.Human
                {
                    clientId = human.clientId, hull = human.hull,
                    domain = drawnUnder.TryGetValue("H" + human.clientId, out var d) ? d : Domains.Blue,
                });
            foreach (var ai in seated.ai)
                reported.ai.Add(new ArcadeLaunchTerms.Ai
                {
                    ordinal = ai.ordinal, level = ai.level, hull = ai.hull,
                    domain = drawnUnder.TryGetValue("A" + ai.ordinal, out var d) ? d : Domains.Blue,
                });
            return reported;
        }

        /// <summary>After a setup, whatever it left: close an open card and go back to a solo party on the menu.</summary>
        void Recover()
        {
            try
            {
                if (_rig.OpenCard) _rig.Close();
                _pressFailure = null;
                foreach (var list in new[] { _rig.ArcadeGames, _rig.ArenaGames })
                    foreach (var listed in list.Games)
                        if (listed && _rig.UnlockCeiling(listed) != 4) _rig.SetUnlockCeiling(listed.Mode, 4);
                _rig.SetHumanCount(1);
                _rig.ReturnToMenu();
            }
            catch (Exception e)
            {
                TestContext.Out.WriteLine("recover: " + e.Message);
            }
            _rig.TakeErrors();
        }

        // What the launches of this run covered, so "it passed" can be read against what was pressed.
        static readonly SortedDictionary<string, int> Coverage = new();

        static void Count(ArcadeLaunchTerms shown, bool offersDifficulty)
        {
            Bump("launches");
            if (shown.intensity != ArcadeLaunchRig.MenuIntensity) Bump("launches off the menu's intensity");
            if (shown.humans.Count > 1) Bump("launches with guests");
            if (shown.ai.Count > 0) Bump("launches with AI");
            if (shown.ai.Count > 2) Bump("launches with 3+ AI");
            if (shown.domainCount == 3) Bump("launches on three domains");
            if (shown.humans.Count > 0 && shown.humans[0].domain != Domains.Jade) Bump("launches with the host off Jade");
            if (offersDifficulty) Bump("launches offering AI difficulty");
            bool ownLevel = false, pickedHull = false, shared = false;
            foreach (var ai in shown.ai)
            {
                ownLevel |= ai.level != 0 && ai.level != shown.ai[0].level;
                pickedHull |= AIHullSeating.IsConcrete(ai.hull);
                foreach (var human in shown.humans) shared |= human.domain == ai.domain;
            }
            if (ownLevel) Bump("launches with AI on different levels");
            if (pickedHull) Bump("launches with an AI hull shown");
            if (shared) Bump("launches with an AI on a human's team");
        }

        static void Bump(string what, int by = 1) => Coverage[what] = (Coverage.TryGetValue(what, out var n) ? n : 0) + by;

        static void WriteCoverage()
        {
            var text = new System.Text.StringBuilder();
            foreach (var kv in Coverage) text.AppendLine($"{kv.Value,7}  {kv.Key}");
            TestContext.Progress.WriteLine("Arcade launch fidelity, this run:\n" + text);
            string path = Environment.GetEnvironmentVariable("ARCADE_FIDELITY_SUMMARY");
            if (!string.IsNullOrEmpty(path)) File.WriteAllText(path, text.ToString());
        }

        static int EnvInt(string name, int fallback) =>
            int.TryParse(Environment.GetEnvironmentVariable(name), out var value) ? value : fallback;

        // string.GetHashCode differs per process; a seed must not.
        static int StableHash(string text)
        {
            unchecked
            {
                int hash = 23;
                foreach (char c in text) hash = hash * 31 + c;
                return hash & 0x7fffffff;
            }
        }
    }
}
#endif
