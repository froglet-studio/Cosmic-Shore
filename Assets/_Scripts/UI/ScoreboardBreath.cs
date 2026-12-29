using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The breath between rounds on the scoreboard (P5, Loop Atlas loop <c>breath</c>): ONE offered next step beside
    /// Play again - the next rung after a win, a crossing to the arena game the round trained for, or today's Tide job
    /// (<see cref="BreathRules"/>). A copy of the Play again button made in code, the way the voyage's pause action copies
    /// Resume, so no prefab carries a second button to keep in step. Host and solo only: a guest's buttons are votes.
    /// Words and destinations are authored on <c>Assets/Resources/BreathConfig.asset</c>.
    /// </summary>
    public sealed class ScoreboardBreath : MonoBehaviour
    {
        /// <summary>Today's Tide job, when one is waiting: its name and how to start it. Set by the Tide (era.tide); null
        /// when no job service runs.</summary>
        public static System.Func<(bool Waiting, string Name, System.Action Start)> DailyJob;

        /// <summary>Results seen this sitting (the app's run): the breath crosses only after a few rounds of one card.</summary>
        public static int RoundsThisSitting { get; private set; }

        GameObject _button;
        TMP_Text _label;
        System.Action _go;

        /// <summary>The breath under <paramref name="playAgain"/>, made once and reused. <paramref name="playAgainLabel"/>
        /// is the Play again button's own label: the copy's label is found at the same place in the copy, never as "the
        /// first text in the button" (that is the keycap's letter, which put the offer inside the A cap and left the copy
        /// reading "Play again" - two Play again buttons on the scoreboard).</summary>
        public static ScoreboardBreath Ensure(GameObject playAgain, TMP_Text playAgainLabel)
        {
            if (!playAgain || !playAgain.transform.parent) return null;
            var host = playAgain.transform.parent;
            var existing = host.GetComponentInChildren<ScoreboardBreath>(true);
            if (existing) return existing;

            var copy = Instantiate(playAgain, host);
            copy.name = "BreathButton";
            copy.transform.SetSiblingIndex(playAgain.transform.GetSiblingIndex() + 1);
            // The copy is an offer, not a vote: the rematch faces stay under Play again.
            foreach (var roster in copy.GetComponentsInChildren<RematchVoteRoster>(true)) Destroy(roster);
            // The pad's A press belongs to Play again alone. The copy kept its ControllerButtonPress, so one press fired
            // both buttons; and it kept the A keycap too, naming a press it no longer answers.
            foreach (var press in copy.GetComponentsInChildren<ControllerButtonPress>(true)) Destroy(press);
            var keycap = copy.transform.Find(KeycapSlotName);
            if (keycap) keycap.gameObject.SetActive(false);
            // Ruby is Play again's: a commitment. The offer beside it is a standard action, so it never reads as a second
            // Play again (Docs/UI_STYLE_GUIDE.md section 5).
            if (copy.TryGetComponent(out KitButton kit)) kit.Variant = KitButtonVariant.Default;

            var breath = copy.AddComponent<ScoreboardBreath>();
            breath._button = copy;
            breath._label = CounterpartIn(copy.transform, playAgain.transform, playAgainLabel);
            if (copy.TryGetComponent(out Button button))
            {
                button.onClick.RemoveAllListeners();
                button.onClick.AddListener(breath.Press);
            }
            copy.SetActive(false);
            return breath;
        }

        /// <summary>The button prefab's keycap holder (ScoreboardPanel.prefab).</summary>
        const string KeycapSlotName = "KeycapSlot";

        /// <summary>The text in <paramref name="copy"/> at the place <paramref name="label"/> has in <paramref name="original"/>.
        /// Null when the label is missing or not inside the original: the offer then shows no words rather than wrong ones.</summary>
        static TMP_Text CounterpartIn(Transform copy, Transform original, TMP_Text label)
        {
            if (!label) return null;
            if (label.transform == original) return copy.GetComponent<TMP_Text>();
            var path = new System.Collections.Generic.List<int>();
            for (var t = label.transform; t != original; t = t.parent)
            {
                if (!t) return null;
                path.Add(t.GetSiblingIndex());
            }
            var at = copy;
            for (int i = path.Count - 1; i >= 0; i--)
            {
                if (path[i] >= at.childCount) return null;
                at = at.GetChild(path[i]);
            }
            return at.GetComponent<TMP_Text>();
        }

        /// <summary>Choose and show the offer for the result on screen; hide it when there is none.</summary>
        public void Show(GameDataSO gameData, bool won)
        {
            RoundsThisSitting++;
            _go = null;
            var config = BreathConfigSO.Load();
            if (!config || gameData == null) { Hide(); return; }

            var card = config.Card(gameData.GameMode);
            int intensity = gameData.SelectedIntensity != null ? gameData.SelectedIntensity.Value : 1;
            var progression = GameModeProgressionService.Instance;
            int highest = card ? card.MaxIntensity : intensity;
            if (progression) highest = Mathf.Min(highest, progression.GetMaxUnlockedIntensity(gameData.GameMode));

            var crossing = CrossingFor(config, gameData);
            bool crossingOpen = crossing && (!progression || progression.IsGameModeUnlocked(crossing.Mode)) &&
                                CanField(gameData, crossing);
            var job = DailyJob?.Invoke() ?? default;

            var step = BreathRules.Choose(won, intensity, highest, crossingOpen, RoundsThisSitting,
                config.RoundsBeforeCrossing, job.Waiting && job.Start != null);
            string line = null;
            switch (step)
            {
                case BreathStep.NextRung when card:
                    int next = intensity + 1;
                    line = TemplateText.Fill(config.NextRungLine, "intensity", next.ToString());
                    _go = () => Launch(gameData, card, next);
                    break;
                case BreathStep.Crossing:
                    int rung = Mathf.Clamp(SO_ArcadeGame.ArenaIntensity, crossing.MinIntensity, crossing.MaxIntensity);
                    line = TemplateText.Fill(config.CrossingLine, "game", crossing.DisplayName);
                    _go = () => Launch(gameData, crossing, rung);
                    break;
                case BreathStep.DailyJob:
                    line = TemplateText.Fill(config.DailyJobLine, "job", job.Name);
                    _go = job.Start;
                    break;
            }

            if (string.IsNullOrEmpty(line) || _go == null) { Hide(); return; }
            if (_label)
            {
                if (_label.TryGetComponent(out KitText kitText)) kitText.SetText(line);
                else _label.text = line;
            }
            if (_button) _button.SetActive(true);
        }

        public void Hide()
        {
            _go = null;
            if (_button) _button.SetActive(false);
        }

        void Press()
        {
            var go = _go;
            Hide();
            go?.Invoke();
        }

        /// <summary>The arena card this round's element trains for, unless the round already is that card.</summary>
        static SO_ArcadeGame CrossingFor(BreathConfigSO config, GameDataSO gameData)
        {
            var metric = gameData.ScoringRule != null ? gameData.ScoringRule.Metric : (ScoringMetric?)null;
            if (!ModeGenre.TryElementsFor(gameData.GameMode, metric, out var primary, out _)) return null;
            var arena = BreathRules.ArenaFor(primary);
            if (arena == GameModes.Random || arena == gameData.GameMode || gameData.IsArenaMatch) return null;
            var card = config.Card(arena);
            return card && card.ArenaRules ? card : null;
        }

        /// <summary>
        /// Whether the roster of the match just played can field <paramref name="card"/>. False only for a card that
        /// cannot end with one team (<see cref="ArcadeGameConfigureModal.NeedsTwoTeams"/>), a roster with no AI (none
        /// played, none the card's opening seat count adds) and every human on one team: no AI can change sides and
        /// nothing in the launch data says which human would, so the button does not offer that crossing
        /// (Docs/Reports/ARCADE_LAUNCH_FIDELITY.md, section 6). A roster whose humans it cannot see is not held back.
        /// </summary>
        internal static bool CanField(GameDataSO gameData, SO_ArcadeGame card)
        {
            if (!ArcadeGameConfigureModal.NeedsTwoTeams(card.Mode) || gameData.SelectedPlayerCount == null) return true;
            int seats = gameData.SelectedPlayerCount.Value;
            int humans = Mathf.Max(0, seats - gameData.RequestedAIBackfillCount);
            if (Mathf.Max(seats, card.MinPlayersAllowed) > humans) return true;

            Domains? team = null;
            foreach (var player in gameData.Players)
            {
                if (player is not Player human || !human || human.NetIsAI.Value) continue;
                if (team.HasValue && human.NetDomain.Value != team.Value) return true;
                team = human.NetDomain.Value;
            }
            return !team.HasValue;
        }

        /// <summary>
        /// The roster of the match just played is still the launch data, and it launches the next card. A card it is
        /// too small for gets what that card itself opens with: at least its opening seat count
        /// (<see cref="SO_ArcadeGame.MinPlayersAllowed"/>; the seats added are AI the spawn balances) on at least its
        /// fewest teams. A solo round crossing to Broadside launched one pilot alone in a mode that cannot end with
        /// one team (found by ArcadeLaunchFidelityMatrixTests, BreathButton_FromEveryCard...). Never fewer seats or
        /// teams than were played.
        /// </summary>
        internal static void SeatAtLeastTheCardsOpening(GameDataSO gameData, SO_ArcadeGame card)
        {
            if (gameData.SelectedPlayerCount == null) return;
            int seats = gameData.SelectedPlayerCount.Value;
            int humans = Mathf.Max(0, seats - gameData.RequestedAIBackfillCount);
            if (seats < card.MinPlayersAllowed) gameData.ConfigurePlayerCounts(card.MinPlayersAllowed, humans);
            if (gameData.RequestedDomainCount < card.MinDomainsAllowed) gameData.RequestedDomainCount = card.MinDomainsAllowed;
            if (ArcadeGameConfigureModal.NeedsTwoTeams(card.Mode)) SpreadOneTeamRoster(gameData);
        }

        /// <summary>
        /// A roster with every pilot and every placed AI on one team cannot end a mode that needs two: its last AI
        /// flies for another team, as the Maelstrom does for a one-team field
        /// (<c>MaelstromController.SpreadOneTeamField</c>). An AI nobody placed is balanced by the spawn and needs
        /// nothing; a roster with no AI at all is left as it is.
        /// </summary>
        static void SpreadOneTeamRoster(GameDataSO gameData)
        {
            int ai = gameData.RequestedAIBackfillCount;
            if (ai <= 0 || gameData.RequestedAIDomains.Count < ai) return;

            var only = gameData.RequestedAIDomains[0];
            for (int i = 0; i < ai; i++)
                if (gameData.RequestedAIDomains[i] != only || only == Domains.Blue) return;
            foreach (var player in gameData.Players)
                if (player is Player human && human && !human.NetIsAI.Value && human.NetDomain.Value != only) return;

            for (int team = 0; team < GameDataSO.ActiveDomains.Length; team++)
            {
                if (GameDataSO.ActiveDomains[team] == only) continue;
                gameData.RequestedAIDomains[ai - 1] = GameDataSO.ActiveDomains[team];
                gameData.RequestedDomainCount = Mathf.Max(gameData.RequestedDomainCount, team + 1);
                return;
            }
        }

        /// <summary>Launch <paramref name="card"/> at <paramref name="intensity"/> from the game scene, the way the
        /// Maelstrom launches its next game: intensity first, then the card's identity, then the load.</summary>
        static void Launch(GameDataSO gameData, SO_ArcadeGame card, int intensity)
        {
            if (gameData.SelectedIntensity != null) gameData.SelectedIntensity.Value = intensity;
            bool crossing = gameData.GameMode != card.Mode;   // the next rung replays the match just played as it was
            gameData.SyncFromArcadeGame(card);
            if (crossing) SeatAtLeastTheCardsOpening(gameData, card);
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, $"[Breath] {card.DisplayName} at intensity {intensity}.");
            gameData.InvokeGameLaunch();
        }
    }
}
