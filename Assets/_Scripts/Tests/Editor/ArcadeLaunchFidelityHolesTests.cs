#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using Object = UnityEngine.Object;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The setups and readings the mutation audit asked for (<c>Tools/Build/arcade_fidelity_mutations.py</c>,
    /// Docs/Reports/ARCADE_FIDELITY_MUTATIONS.md): each one exists because a one-line break of the game's launch
    /// chain left every card of the matrix green. Each names the mutation that proves it.
    ///
    /// <para>Per card (<see cref="HoleSetups"/>, run by the matrix for every Arcade and Arena card):</para>
    /// <list type="bullet">
    /// <item>"a pilot moved after Start": a domain write lands between Start and the spawn and the match must still
    /// seat the pilot where the panel showed them (<c>launch.domains-not-held</c>, <c>spawn.humans-not-reseated</c>).</item>
    /// <item>"the pilot's hull overwritten while the card is open": Start must commit the hull on show
    /// (<c>launch.hull-not-committed</c>).</item>
    /// <item>"what was pressed is what is shown": PRESSED -> SHOWN for the intensity, the pilot's team, the card's AI
    /// level and each AI's own level; comparing stages cannot see a rule the panel and the match both read
    /// (<c>spawn.for-seat-rule-ignores-seat</c>).</item>
    /// <item>"a hull picked for each AI": an arena card's AI seats each put in a hull of their own
    /// (<c>launch.ai-hulls-not-written</c>, <c>spawn.ai-hull-pick-ignored</c>, <c>panel.ai-seat-hull-of-seat-0</c>,
    /// which one card and one seed reached before).</item>
    /// </list>
    ///
    /// <para>On every launch (<see cref="DrawnMismatch"/>, called by <c>StartAndCheck</c>): DRAWN = SHOWN. SHOWN is the
    /// modal's seat model; DRAWN is what the lineup's pedestals draw from it: the team tint, the AI's level line and
    /// the hull icon (<c>view.pedestal-drawn-on-another-team</c>, <c>view.ai-level-label-is-the-cards</c>,
    /// <c>view.hull-icon-of-seat-0</c>).</para>
    ///
    /// <para>And once, for every scoring rule in the game: the rows a mode's own <see cref="ScoringRuleSO"/> builds
    /// carry each pilot's own team (<c>rule.skim-race-row-team</c>; REPORTED builds its rows itself).</para>
    /// </summary>
    public partial class ArcadeLaunchFidelityMatrixTests
    {
        // ── Per-card setups ─────────────────────────────────────────────────

        IEnumerable<Setup> HoleSetups(SO_ArcadeGame card)
        {
            yield return new Setup { Name = "a pilot moved after Start", Run = () => PilotMovedAfterStart(card) };
            yield return new Setup { Name = "the pilot's hull overwritten while the card is open", Run = () => HullOverwrittenWhileOpen(card) };
            yield return new Setup { Name = "what was pressed is what is shown", Run = () => PressedIsShown(card) };
            if (card.ArenaRules)
                yield return new Setup { Name = "a hull picked for each AI", Run = () => AHullPickedForEachAi(card) };
        }

        /// <summary>
        /// Every pilot is written onto another team between Start and the match's spawn (the 2026-12 Slingshot bug: a
        /// late write moved the pilot). The launch holds where each pilot stood and the spawn seats them back, so
        /// SHOWN = SEATED still. The spawn reports the move it repaired; that report is expected here and nothing else.
        /// </summary>
        string PilotMovedAfterStart(SO_ArcadeGame card)
        {
            _rig.Open(card);
            _rig.TapDomainTile(Domains.Ruby);

            // The repair is reported as an error, on purpose. LogAssert judges a test's logs when the test ends, so
            // it is told to stand down for the rest of this card's case; nothing is lost: every setup's errors are
            // taken from the rig and fail the card by name (RunCards, "logged an error"), this one's own included.
            LogAssert.ignoreFailingMessages = true;
            bool moved = false;
            string failure = StartAndCheck(card, null, () =>
            {
                foreach (var human in _rig.Humans)
                    human.NetDomain.Value = human.NetDomain.Value == Domains.Jade ? Domains.Ruby : Domains.Jade;
                moved = true;
            });

            if (moved) Bump("launches with every pilot moved after Start");
            foreach (var error in _rig.TakeErrors())
            {
                bool theRepair = moved && error.Contains("[ArcadeLaunch]") &&
                                 (error.Contains("pressed Start on") || error.Contains("was moved to"));
                if (!theRepair && failure == null) failure = "logged an error: " + error;
            }
            return failure;
        }

        /// <summary>
        /// The pilot's own hull is overwritten after the card drew it and before Start (the menu's own seed, a Player
        /// that spawned after the card opened): Start is the commit, so the hull on show is the hull that launches.
        /// </summary>
        string HullOverwrittenWhileOpen(SO_ArcadeGame card)
        {
            _rig.Open(card);
            return StartAndCheck(card, () =>
            {
                var shown = _rig.Shown().humans[0].hull;
                var other = shown == VesselClassType.Dolphin ? VesselClassType.Manta : VesselClassType.Dolphin;
                if (card.Vessels != null)
                    foreach (var vessel in card.Vessels)
                        if (vessel && vessel.Class != shown) { other = vessel.Class; break; }
                _rig.Humans[0].NetDefaultVesselType.Value = other;
                Bump("launches with the pilot's hull overwritten before Start");
            }, null);
        }

        /// <summary>
        /// PRESSED -> SHOWN: each control is pressed and the panel must show what was pressed, then the launch is held
        /// to the panel as usual. A control the card does not offer (a team it cannot seat, a level row it has not)
        /// is not pressed and nothing is expected of it.
        /// </summary>
        string PressedIsShown(SO_ArcadeGame card)
        {
            _rig.Open(card);
            while (_rig.AiSeatCount < 2 && _rig.TapAddAiOnLineup()) { }

            int intensity = card.MaxIntensity;
            bool intensityPressed = intensity != _rig.Shown().intensity && _rig.PressIntensity(intensity);
            bool teamPressed = _rig.TapDomainTile(Domains.Ruby);

            // The card's level with the pilot's own seat picked, then each AI's own with its seat picked.
            bool levels = _rig.SeatDifficultyAvailable();
            var own = new Dictionary<int, AIDifficulty>();
            if (levels)
            {
                _rig.TapOwnSeat();
                _rig.PressDifficulty(AIDifficulty.Hard);
                for (int k = 0; k < _rig.AiSeatCount; k++)
                {
                    _rig.TapAiSeat(k);
                    if (_rig.PickedAiSeat() != k) continue;   // a seat this pilot may not pick
                    own[k] = k % 2 == 0 ? AIDifficulty.Legendary : AIDifficulty.Easy;
                    _rig.PressDifficulty(own[k]);
                }
                _rig.TapOwnSeat();
            }
            _rig.Frame();

            var shown = _rig.Shown();
            if (intensityPressed && shown.intensity != intensity)
                return $"PRESSED -> SHOWN intensity: {intensity} -> {shown.intensity}";
            if (teamPressed && shown.humans[0].domain != Domains.Ruby)
                return $"PRESSED -> SHOWN humans[0].domain: Ruby -> {shown.humans[0].domain}";
            foreach (var ai in shown.ai)
            {
                if (!levels) break;
                var pressed = own.TryGetValue(ai.ordinal, out var mine) ? mine : AIDifficulty.Hard;
                if (ai.level != pressed) return $"PRESSED -> SHOWN ai[{ai.ordinal}].level: {pressed} -> {ai.level}";
            }
            if (levels) Bump("AI levels held to what was pressed", shown.ai.Count);
            return StartAndCheck(card);
        }

        /// <summary>
        /// An arena card: each AI seat the pilot may pick is put in a hull of its own, taken from the END of the
        /// card's hull list (the spawn's draw for a seat nobody decided takes the first free hull, so a pick that is
        /// dropped anywhere on the way flies another hull than its pedestal shows).
        /// </summary>
        string AHullPickedForEachAi(SO_ArcadeGame card)
        {
            _rig.Open(card);
            while (_rig.AiSeatCount < 2 && _rig.TapAddAiOnLineup()) { }
            if (!_rig.AllyHullPickerAvailable() || card.Vessels == null) return StartAndCheck(card);

            var taken = new HashSet<VesselClassType> { _rig.Shown().humans[0].hull };
            int picked = 0;
            for (int k = 0; k < _rig.AiSeatCount; k++)
            {
                var target = VesselClassType.Random;
                for (int v = card.Vessels.Count - 1; v >= 0; v--)
                    if (card.Vessels[v] && !taken.Contains(card.Vessels[v].Class)) { target = card.Vessels[v].Class; break; }
                if (target == VesselClassType.Random) break;

                _rig.TapAiSeat(k);
                if (_rig.PickedAiSeat() != k) continue;
                for (int press = 0; press <= card.Vessels.Count && _rig.Config.AIVesselAt(k) != target; press++)
                    _rig.PressVesselArrow(1);
                var hull = _rig.Config.AIVesselAt(k);
                if (!AIHullSeating.IsConcrete(hull)) continue;
                taken.Add(hull);
                picked++;
            }
            _rig.TapOwnSeat();
            Bump("AI seats put in a picked hull", picked);
            return StartAndCheck(card);
        }

        // ── DRAWN = SHOWN ───────────────────────────────────────────────────

        /// <summary>
        /// What the lineup's pedestals DRAW against what the modal's seat model says (<paramref name="shown"/>): each
        /// seat's team tint, an AI's level line and the hull icon. Null when they agree. A pedestal that cannot be
        /// read (no tint to match, no level named, no icon) is counted as unread, never as a match;
        /// <see cref="Drawn_IsReadOnEveryKindOfPanel"/> fails when a reading goes blind.
        /// </summary>
        string DrawnMismatch(SO_ArcadeGame card, ArcadeLaunchTerms shown)
        {
            var lineup = _rig.Panel ? _rig.Panel.SeatLineup : null;
            if (!lineup) return null;

            int seats = Math.Min(shown.humans.Count + shown.ai.Count, lineup.PedestalCount);
            for (int i = 0; i < seats; i++)
            {
                var pedestal = lineup.Pedestal(i);
                if (!pedestal) continue;
                bool isAi = i >= shown.humans.Count;
                var ai = isAi ? shown.ai[i - shown.humans.Count] : default;
                string seat = isAi ? $"ai[{ai.ordinal}]" : $"humans[{i}]";
                var domain = isAi ? ai.domain : shown.humans[i].domain;
                var hull = isAi ? ai.hull : shown.humans[i].hull;

                if (!pedestal.IsTaken) return $"SHOWN -> DRAWN {seat}: the pedestal is drawn with no pilot on it";
                if (pedestal.IsAi != isAi) return $"SHOWN -> DRAWN {seat}: drawn as {(pedestal.IsAi ? "an AI" : "a pilot")}";

                if (!pedestal.TryReadShownDomain(out var drawnDomain)) Bump("pedestals unread: team");
                else
                {
                    Bump("pedestals read: team");
                    if (drawnDomain != domain) return $"SHOWN -> DRAWN {seat}.domain: {domain} -> {drawnDomain}";
                }

                if (isAi && ai.level != 0)
                {
                    if (!lineup.TryReadShownLevel(pedestal.ShownStatus, out var drawnLevel)) Bump("pedestals unread: AI level");
                    else
                    {
                        Bump("pedestals read: AI level");
                        if (drawnLevel != ai.level) return $"SHOWN -> DRAWN {seat}.level: {ai.level} -> {drawnLevel}";
                    }
                }

                var icon = IconOf(card, hull);
                if (!icon || !pedestal.ShownHull) Bump("pedestals unread: hull");
                else
                {
                    Bump("pedestals read: hull");
                    if (pedestal.ShownHull != icon)
                        return $"SHOWN -> DRAWN {seat}.hull: {hull} -> {ClassOf(card, pedestal.ShownHull)}";
                }
            }
            return null;
        }

        static Sprite IconOf(SO_ArcadeGame card, VesselClassType hull)
        {
            if (!AIHullSeating.IsConcrete(hull)) return null;
            if (card.OpponentAIVessel && card.OpponentAIVessel.Class == hull) return card.OpponentAIVessel.IconActive;
            if (card.Vessels != null)
                foreach (var vessel in card.Vessels)
                    if (vessel && vessel.Class == hull) return vessel.IconActive;
            return null;
        }

        static string ClassOf(SO_ArcadeGame card, Sprite icon)
        {
            if (card.Vessels != null)
                foreach (var vessel in card.Vessels)
                    if (vessel && vessel.IconActive == icon) return vessel.Class.ToString();
            return card.OpponentAIVessel && card.OpponentAIVessel.IconActive == icon
                ? card.OpponentAIVessel.Class.ToString()
                : "another icon";
        }

        /// <summary>
        /// Bidipta, 2026-12-30, Slingshot: three pilots meant for three teams launched as two on Jade and one on Gold.
        /// The host puts an AI on Jade by hand, then takes Gold: the seat the card filled by itself stays on Ruby,
        /// because Jade already holds the AI the host put there. It used to hop onto Jade.
        /// </summary>
        [Test]
        public void Slingshot_AnAiPutOnJade_ThenThePilotTakesGold_ThreePilotsStandOnThreeTeams()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            _rig.ForgetLaunches();
            _rig.Open(card);
            Assert.AreEqual(Domains.Ruby, _rig.Shown().ai[0].domain, "the card fills its own seat on Ruby");
            Assert.IsTrue(_rig.TapAddAiOnTile(Domains.Jade), "+ AI on Jade");
            Assert.IsTrue(_rig.TapDomainTile(Domains.Gold), "the pilot takes Gold");

            var shown = _rig.Shown();
            Assert.AreEqual(Domains.Gold, shown.humans[0].domain, shown.ToString());
            CollectionAssert.AreEqual(new[] { Domains.Ruby, Domains.Jade },
                new[] { shown.ai[0].domain, shown.ai[1].domain }, shown.ToString());
            Assert.IsNull(StartAndCheck(card));
        }

        /// <summary>
        /// A default AI that stayed beside one placed by hand comes back beside it: the card re-opens on the roster it
        /// launched (found by the matrix, The Bends, random 11, while the tie rule above was written).
        /// </summary>
        [Test]
        public void Slingshot_ADefaultSeatBesideAnAiPlacedByHand_ReopensWhereItLaunched()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            _rig.ForgetLaunches();
            _rig.Open(card);
            _rig.TapDomainTile(Domains.Ruby);
            Assert.IsTrue(_rig.TapAddAiOnTile(Domains.Gold), "+ AI on Gold, which opens the third team");
            Assert.IsTrue(_rig.TapKickAi(1));
            Assert.IsTrue(_rig.TapAddAiOnTile(_rig.Shown().ai[0].domain), "+ AI beside the default one");
            var shown = _rig.Shown();
            Assert.AreEqual(shown.ai[0].domain, shown.ai[1].domain, shown.ToString());
            Assert.IsNull(StartAndCheck(card));

            _rig.ReturnToMenu();
            _rig.Open(card);
            var again = _rig.Shown();
            CollectionAssert.AreEqual(new[] { shown.ai[0].domain, shown.ai[1].domain },
                new[] { again.ai[0].domain, again.ai[1].domain }, $"launched {shown}, re-opened {again}");
        }

        /// <summary>
        /// A host whose party list still says it is somebody's guest launches what its panel shows. The launch used to
        /// be written only when the party list named this machine the host, while the server loads the match either
        /// way: the second match below started on the first one's AI seats.
        /// </summary>
        [Test]
        public void Slingshot_AHostWithAStalePartyList_StillLaunchesWhatThePanelShows()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            _rig.ForgetLaunches();
            _rig.Open(card);
            _rig.TapDomainTile(Domains.Ruby);
            _rig.TapAddAiOnTile(Domains.Gold);
            Assert.IsNull(StartAndCheck(card), "the first match");
            _rig.ReturnToMenu();
            _rig.ForgetLaunches();

            _rig.HoldAStalePartyList();
            _rig.Open(card);
            _rig.TapDomainTile(Domains.Gold);
            _rig.TapAddAiOnTile(Domains.Ruby);
            _rig.PressIntensity(4);
            Assert.IsNull(StartAndCheck(card), "the second match, with the party list stale");
        }

        /// <summary>
        /// Scarab Rally re-opens on the intensity 4 it last flew and is started with nothing touched (Bidipta and
        /// Yash, 2026-12-31: "we just clicked Start, we saw our intensities were set to 4 by default, yet it loaded
        /// intensity 1"). The menu seeds the shared intensity with 1 before the card opens and again while it is
        /// open; Start must write the 4 the card shows, also on a host whose party list is stale.
        /// </summary>
        [TestCase(false, false)]
        [TestCase(true, false)]
        [TestCase(false, true)]
        [TestCase(true, true)]
        public void ScarabRally_ReopenedOnFour_AndStartedUntouched_LaunchesFour(bool menuSeedsWhileOpen, bool stalePartyList)
        {
            var card = Card(_rig.ArcadeGames, GameModes.ScarabRally);
            _rig.DropPartyList();
            _rig.ForgetLaunches();
            _rig.Open(card);
            _rig.PressIntensity(4);
            Assert.IsNull(StartAndCheck(card), "the match that made 4 the card's default");
            _rig.ReturnToMenu();
            Assert.AreEqual(1, _rig.GameData.SelectedIntensity.Value, "control: the menu seeds 1");

            if (stalePartyList) _rig.HoldAStalePartyList();
            _rig.Open(card);
            Assert.AreEqual(4, _rig.LitIntensity(), "the card re-opens on 4");
            if (menuSeedsWhileOpen) _rig.MenuSeedsWhileCardOpen();

            // Read inside the match and its rematches: StartAndCheck goes back to the menu, which seeds 1 again.
            var read = new List<int>();
            Assert.IsNull(StartAndCheck(card, null, () => read.Add(_rig.GameData.SelectedIntensity.Value),
                                        () => read.Add(_rig.GameData.SelectedIntensity.Value)), "started untouched");
            Assert.Greater(read.Count, 1, "the match and a rematch were read");
            CollectionAssert.AreEqual(Enumerable.Repeat(4, read.Count), read, "the match and its rematches read 4");
        }

        /// <summary>
        /// The DRAWN reading reads: on an arcade card and on an arena card with two AI, every pedestal's team is read,
        /// every AI's level is read and a hull icon is read. If the panel's art changes so that a reading goes blind
        /// (a tint no longer matched against the palette, a level line re-worded), this fails instead of the matrix
        /// quietly comparing nothing.
        /// </summary>
        [Test]
        public void Drawn_IsReadOnEveryKindOfPanel()
        {
            foreach (var card in new[] { Card(_rig.ArcadeGames, GameModes.Slingshot), Card(_rig.ArenaGames, GameModes.Broadside) })
            {
                _rig.ForgetLaunches();
                _rig.Open(card);
                while (_rig.AiSeatCount < 2) Assert.IsTrue(_rig.TapAddAiOnLineup(), $"{card.name}: a second AI can be added");
                _rig.PressSelectVessel();
                _rig.Frame();

                var shown = _rig.Shown();
                int teams = Read("pedestals read: team"), levels = Read("pedestals read: AI level"), hulls = Read("pedestals read: hull");
                Assert.IsNull(DrawnMismatch(card, shown), card.name);
                int seats = shown.humans.Count + shown.ai.Count;
                Assert.AreEqual(seats, Read("pedestals read: team") - teams, $"{card.name}: every pedestal's team tint is read");
                if (_rig.OffersDifficulty)
                    Assert.AreEqual(shown.ai.Count, Read("pedestals read: AI level") - levels, $"{card.name}: every AI's level line is read");
                Assert.GreaterOrEqual(Read("pedestals read: hull") - hulls, 1, $"{card.name}: the pilot's hull icon is read");
                _rig.Close();
            }

            static int Read(string what) => Coverage.TryGetValue(what, out var n) ? n : 0;
        }

        /// <summary>Negative control: a pedestal re-drawn behind the model's back is caught, field by field.</summary>
        [Test]
        public void Control_APedestalDrawnOffItsSeat_IsCaught()
        {
            var card = Card(_rig.ArcadeGames, GameModes.Slingshot);
            _rig.ForgetLaunches();
            _rig.Open(card);
            while (_rig.AiSeatCount < 2) Assert.IsTrue(_rig.TapAddAiOnLineup());
            _rig.Frame();
            var shown = _rig.Shown();
            Assert.IsNull(DrawnMismatch(card, shown), "the untouched panel agrees");

            var lineup = _rig.Panel.SeatLineup;
            int first = shown.humans.Count;
            var pedestal = lineup.Pedestal(first);
            var seat = shown.ai[0];
            var other = seat.domain == Domains.Jade ? Domains.Ruby : Domains.Jade;

            pedestal.ShowPilot(pedestal.ShownName, null, other, pedestal.ShownStatus, true, false, seat.ordinal);
            StringAssert.Contains($"SHOWN -> DRAWN ai[0].domain: {seat.domain} -> {other}", DrawnMismatch(card, shown));

            if (_rig.OffersDifficulty)
            {
                var another = seat.level == AIDifficulty.Easy ? AIDifficulty.Hard : AIDifficulty.Easy;
                string line = null;
                foreach (var candidate in new[] { "Easy AI", "Hard AI" })
                    if (lineup.TryReadShownLevel(candidate, out var level) && level == another) line = candidate;
                Assert.IsNotNull(line, "the authored level line still reads '<level> AI' (else re-word this control)");
                pedestal.ShowPilot(pedestal.ShownName, null, seat.domain, line, true, false, seat.ordinal);
                StringAssert.Contains($"SHOWN -> DRAWN ai[0].level: {seat.level} -> {another}", DrawnMismatch(card, shown));
            }
        }

        // ── A mode's own scoring rule ───────────────────────────────────────

        /// <summary>
        /// REPORTED builds its scoreboard rows from the seated pilots itself, so a mode whose own scoring rule builds a
        /// pilot's row under another team was green on every card (<c>rule.skim-race-row-team</c>). Every
        /// <see cref="ScoringRuleSO"/> in the game is run here over three pilots on three teams, and each row it
        /// returns must carry its pilot's own team. A rule that cannot build results from round stats alone is listed,
        /// and the list may only shrink.
        /// </summary>
        [Test]
        public void EveryScoringRule_BuildsEachPilotsRowUnderTheirOwnTeam()
        {
            var pilots = new (string name, Domains domain)[]
                { ("Host", Domains.Gold), ("AI 0", Domains.Jade), ("AI 1", Domains.Ruby) };

            var wrong = new List<string>();
            var notRun = new List<string>();
            int ran = 0;
            foreach (var type in typeof(ScoringRuleSO).Assembly.GetTypes())
            {
                if (type.IsAbstract || !typeof(ScoringRuleSO).IsAssignableFrom(type)) continue;

                var rule = (ScoringRuleSO)ScriptableObject.CreateInstance(type);
                var gameData = ScriptableObject.CreateInstance<GameDataSO>();
                gameData.RequestedDomainCount = 3;
                float score = 10f;
                foreach (var (name, domain) in pilots)
                    gameData.RoundStatsList.Add(new ScoringRuleFieldedDomainTests.FakeStats
                        { Name = name, Domain = domain, Score = score += 10f });

                List<ScoreResult> results = null;
                LogAssert.ignoreFailingMessages = true;
                try { results = rule.BuildResults(gameData); }
                catch (Exception e) { notRun.Add($"{type.Name} ({e.GetType().Name})"); }
                finally { LogAssert.ignoreFailingMessages = false; }

                if (results != null)
                {
                    ran++;
                    int rows = 0;
                    foreach (var result in results)
                        foreach (var (name, domain) in pilots)
                        {
                            if (result.Name != name) continue;
                            rows++;
                            if (result.Domain != domain) wrong.Add($"{type.Name}: {name} is on {domain}, their row says {result.Domain}");
                        }
                    if (rows != pilots.Length) wrong.Add($"{type.Name}: {rows} of {pilots.Length} pilots have a row");
                }
                Object.DestroyImmediate(rule);
                Object.DestroyImmediate(gameData);
            }
            _rig.TakeErrors();

            TestContext.Out.WriteLine($"{ran} scoring rules run; not run: {(notRun.Count == 0 ? "none" : string.Join(", ", notRun))}");
            Assert.IsEmpty(wrong, "a scoring rule builds a pilot's row under another team:\n" + string.Join("\n", wrong));
            Assert.GreaterOrEqual(ran, 40, "most scoring rules build their results from round stats alone");
            Assert.LessOrEqual(notRun.Count, ScoringRulesNotRunFromStatsAlone,
                               "a scoring rule that used to run from round stats alone no longer does: " + string.Join(", ", notRun));
        }

        /// <summary>Scoring rules whose BuildResults needs more than round stats (a scene object, an authored asset).
        /// Lower it when one becomes runnable; never raise it without saying which rule and why.</summary>
        const int ScoringRulesNotRunFromStatsAlone = 0;
    }

    /// <summary>What the hole setups read off the configure modal that <see cref="ArcadeLaunchRig"/> does not expose.</summary>
    internal static class ArcadeLaunchRigHoles
    {
        const BindingFlags Members = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;

        /// <summary>The AI seat picked on the lineup now, -1 while the pilot's own seat is.</summary>
        public static int PickedAiSeat(this ArcadeLaunchRig rig) =>
            (int)typeof(ArcadeGameConfigureModal).GetField("_vesselSeat", Members).GetValue(rig.Modal);

        /// <summary>Whether the open card lets an AI seat carry a level of its own.</summary>
        public static bool SeatDifficultyAvailable(this ArcadeLaunchRig rig) => Flag(rig, "SeatDifficultyAvailable");

        /// <summary>Whether the open card lets an AI seat be put in a hull (an arena card with more than one).</summary>
        public static bool AllyHullPickerAvailable(this ArcadeLaunchRig rig) => Flag(rig, "AllyHullPickerAvailable");

        static bool Flag(ArcadeLaunchRig rig, string property) =>
            (bool)typeof(ArcadeGameConfigureModal).GetProperty(property, Members).GetValue(rig.Modal);
    }
}
#endif
