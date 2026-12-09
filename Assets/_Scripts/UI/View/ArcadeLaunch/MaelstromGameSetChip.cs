using CosmicShore.Data;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// One choice in the Maelstrom launch panel's Games row (the Rev 147 A board): a game set, its name and how many
    /// games it holds, with a thin mark under it while it is the set the Maelstrom deals from.
    /// <see cref="MaelstromLaunchPanel"/> wires the click and draws the count.
    /// </summary>
    public class MaelstromGameSetChip : MonoBehaviour
    {
        [SerializeField, Tooltip("The game set this chip picks.")]
        MaelstromGameSet set;

        [SerializeField, Tooltip("The chip's button. MaelstromLaunchPanel adds the click; the prefab carries none.")]
        Button button;

        [SerializeField, Tooltip("The set's name where the panel names it (the Games value, the summary chip, " +
                                 "the pool line): \"Time\". Empty names nothing.")]
        string displayName = "Time";

        [SerializeField, Tooltip("The count under the caption.")]
        TMP_Text countText;

        [SerializeField, Tooltip("The count's line. {games} is how many games the set holds. Empty shows nothing.")]
        string countLine = "{games} games";

        [SerializeField, Tooltip("The thin line under the chip, shown while it is the picked set.")]
        CanvasGroup selectedMark;

        public MaelstromGameSet Set => set;
        public Button Button => button;
        public string DisplayName => displayName;

        /// <summary>Draw the set's size and whether it is the picked one.</summary>
        public void Draw(int games, bool selected)
        {
            if (countText) countText.text = TemplateText.Fill(countLine, "games", games.ToString());
            KitVisibility.SetShown(selectedMark, selected);
        }
    }
}
