using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// "Which games will this Maelstrom deal?" - the launch panel's answer (the Rev 147 A board, "This Maelstrom
    /// deals"): the games dealt from the picked set, redrawn whenever the set, the intensity or the deal changes.
    ///
    /// <para>The deal lives in the data (<see cref="MaelstromDataSO.DealtGames"/>), not here: this view draws what
    /// it is handed, each row keeping its tier line (<see cref="MaelstromDataSO.UnlockIntensityOf"/>).</para>
    /// </summary>
    public class MaelstromPoolListView : MonoBehaviour
    {
        [Header("Rows")]
        [SerializeField, Tooltip("Container the rows are built under. Put a Vertical Layout Group " +
                                 "on it; this component writes no rects.")]
        RectTransform rowContainer;

        [SerializeField, Tooltip("Row prefab, one per dealt game.")]
        MaelstromPoolEntry rowPrefab;

        [Header("Source")]
        [SerializeField, Tooltip("The tournament asset holding the deal. Required - the list has nothing to draw " +
                                 "without it.")]
        MaelstromDataSO tournamentData;

        [Header("Header")]
        [SerializeField, Tooltip("Optional count line.")]
        TMP_Text summaryText;

        [SerializeField, Tooltip("The count line while a part of the set is dealt. {dealt} = games dealt, {total} = " +
                                 "games in the set, {set} = the set's name. Empty shows nothing.")]
        string summaryFormat = "{dealt} of {total} {set} games, dealt at random";

        [SerializeField, Tooltip("The count line while the whole set is dealt. Same tokens. Empty shows nothing.")]
        string allDealtFormat = "All {total} {set} games";

        readonly List<MaelstromPoolEntry> _rows = new();

        /// <summary>How many games the shown deal holds. 0 until <see cref="Show"/>.</summary>
        public int UnlockedCount { get; private set; }

        /// <summary>Draw the dealt games of a set named <paramref name="setName"/> holding <paramref name="setTotal"/>.</summary>
        public void Show(IReadOnlyList<SO_ArcadeGame> dealt, int setTotal, string setName)
        {
            if (!tournamentData)
            {
                CSDebug.LogWarning("[ArcadeLaunch] MaelstromPoolListView has no MaelstromDataSO - " +
                                   "the pool list cannot be drawn.", this);
                Clear();
                return;
            }

            int used = 0;
            if (dealt != null)
            {
                foreach (var game in dealt)
                {
                    if (!game) continue;

                    var row = RowAt(used);
                    if (!row) break;

                    row.Bind(game, tournamentData.UnlockIntensityOf(game), true);
                    used++;
                }
            }
            UnlockedCount = used;

            for (int i = used; i < _rows.Count; i++)
                if (_rows[i]) _rows[i].gameObject.SetActive(false);

            if (summaryText)
                summaryText.text = TemplateText.Fill(used >= setTotal ? allDealtFormat : summaryFormat,
                    "dealt", used.ToString(), "total", setTotal.ToString(), "set", setName ?? string.Empty);

            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                $"[ArcadeLaunch] Maelstrom deals {used} of {setTotal} {setName} games.");
        }

        /// <summary>Take every row down.</summary>
        public void Clear()
        {
            UnlockedCount = 0;
            foreach (var row in _rows)
                if (row) row.gameObject.SetActive(false);
            if (summaryText) summaryText.text = string.Empty;
        }

        MaelstromPoolEntry RowAt(int index)
        {
            while (_rows.Count <= index)
            {
                if (!rowPrefab || !rowContainer)
                {
                    CSDebug.LogWarning("[ArcadeLaunch] MaelstromPoolListView needs both a rowPrefab " +
                                       "and a rowContainer to draw anything.", this);
                    return null;
                }
                _rows.Add(Instantiate(rowPrefab, rowContainer));
            }
            return _rows[index];
        }
    }
}
