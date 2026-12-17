using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The coop pair's rung on the scoreboard (Loop Atlas arc.social hole 4): after a won coop match - two people on
    /// one team against the AI - one authored line names the AI level the two just beat on this card and the one to beat
    /// next ("You two beat Easy. Next: Medium."). The ladder is the analytics' coop pair ladder
    /// (<see cref="CoopPairLadder"/>, commit 6a9c01c63), read from the same facts the analytics sends: the human ids,
    /// their domains, the opposing AI's level (<see cref="OpponentAiLevel.Label"/>) and
    /// the domain win. Kept on this device per pair and card (<see cref="CoopPairLadderStore"/>). Shown to both
    /// players, host and guest: the climb is the pair's.
    ///
    /// <para>The line is a copy of the board's mode line made in code, the way <see cref="ScoreboardBreath"/> copies
    /// Play again, so no prefab carries a second line to keep in step. Words are authored on
    /// <c>Assets/Resources/BreathConfig.asset</c>.</para>
    /// </summary>
    public sealed class ScoreboardCoopRung : MonoBehaviour
    {
        /// <summary>How far under the mode line the rung line sits (the header's banner and rule sit between them).</summary>
        const float DropBelowMode = 110f;

        TMP_Text _label;

        // One record per match: a board that is shown again (Joust, Crystal Capture) shows the same line, never a second climb.
        static string s_recordedMatch;
        static string s_recordedLine;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            s_recordedMatch = null;
            s_recordedLine = null;
        }

        /// <summary>The rung line under <paramref name="modeText"/>, made once and reused.</summary>
        public static ScoreboardCoopRung Ensure(TMP_Text modeText)
        {
            if (!modeText || !modeText.transform.parent) return null;
            var host = modeText.transform.parent;
            var existing = host.GetComponentInChildren<ScoreboardCoopRung>(true);
            if (existing) return existing;

            var copy = Instantiate(modeText.gameObject, host);
            copy.name = "CoopRungLine";
            copy.transform.SetSiblingIndex(modeText.transform.GetSiblingIndex() + 1);
            if (copy.transform is RectTransform rect && modeText.transform is RectTransform source)
                rect.anchoredPosition = source.anchoredPosition + new Vector2(0f, -DropBelowMode);

            var rung = copy.AddComponent<ScoreboardCoopRung>();
            rung._label = copy.GetComponent<TMP_Text>();
            if (rung._label) rung._label.text = string.Empty;
            copy.SetActive(false);
            return rung;
        }

        /// <summary>Show the line for the result on screen; hide it when the match was not a coop pair's win.</summary>
        public void Show(GameDataSO gameData)
        {
            string line = LineFor(gameData);
            if (string.IsNullOrEmpty(line) || !_label) { Hide(); return; }
            _label.text = line;
            gameObject.SetActive(true);
        }

        public void Hide() => gameObject.SetActive(false);

        /// <summary>Record this match's win on the pair's ladder (once per match) and return its authored line.</summary>
        static string LineFor(GameDataSO gameData)
        {
            if (gameData == null || string.IsNullOrEmpty(gameData.MatchId)) return null;
            if (gameData.MatchId == s_recordedMatch) return s_recordedLine;

            string line = null;
            try
            {
                line = Climb(gameData);
            }
            catch (System.Exception e)
            {
                // A roster being torn down must never cost the player the scoreboard: no line, said once.
                CSDebug.LogWarning($"[CoopLadder] Could not read the coop pair's rung: {e.Message}");
            }
            s_recordedMatch = gameData.MatchId;
            s_recordedLine = line;
            return line;
        }

        static string Climb(GameDataSO gameData)
        {
            var local = gameData.LocalPlayer;
            var players = gameData.Players;
            if (local == null || players == null) return null;

            var humans = new List<string>();
            var humanNames = new List<string>();
            int humansOther = 0, opponentAi = 0;
            foreach (var player in players)
            {
                if (!UnityLiveness.Alive(player)) continue;
                if (player.IsInitializedAsAI)
                {
                    if (player.Domain != local.Domain) opponentAi++;
                    continue;
                }
                string id = player.UgsPlayerId;
                if (string.IsNullOrEmpty(id) || humans.Contains(id)) continue;
                humans.Add(id);
                humanNames.Add(player.Name);
                if (player.Domain != local.Domain) humansOther++;
            }
            if (!CoopPairLadder.IsPair(humans.Count, humansOther, opponentAi)) return null;

            // The pair won (analytics: either partner's game_completed says player_won): the domain win in a team
            // mode, else a winner named among the two.
            bool won = gameData.WinnerDomain != Domains.Blue
                ? local.Domain == gameData.WinnerDomain
                : !string.IsNullOrEmpty(gameData.WinnerName) && humanNames.Contains(gameData.WinnerName);
            if (!won) return null;

            // The level the analytics names for this match; Mixed or unnamed opponents are off every ladder.
            if (!System.Enum.TryParse(OpponentAiLevel.Label(gameData), out AIDifficulty level)
                || !AIDifficultyRules.IsSet(level))
                return null;

            string pair = CoopPairLadder.PairKey(humans[0], humans[1]);
            var result = CoopPairLadderStore.RecordWin(pair, gameData.GameMode, (int)level, out int beaten);
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[CoopLadder] {gameData.GameMode}: the pair won at {level} -> {result}, highest beaten {beaten}.");

            var config = BreathConfigSO.Load();
            if (!config) return null;
            string levelName = config.CoopLevelName((int)level);
            string nextName = config.CoopLevelName(CoopPairLadder.Next(beaten));
            return result switch
            {
                CoopRungResult.Beat => TemplateText.Fill(config.CoopBeatLine, "level", levelName, "next", nextName),
                CoopRungResult.Top => TemplateText.Fill(config.CoopTopLine, "level", levelName),
                CoopRungResult.OffLadder => TemplateText.Fill(config.CoopOffLadderLine, "level", levelName, "next", nextName),
                _ => null,
            };
        }
    }
}
