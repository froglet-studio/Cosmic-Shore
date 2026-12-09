using System;
using CosmicShore.Titles;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// One earned title in the Profile's CUSTOMIZE list (Frogma Rev 186 Custom, Docs/MENU_REDESIGN_B.md §268.11): the
    /// title in its family's type (<see cref="TitleLineView"/>, the title foundation's one-line renderer), its rarity as
    /// lit pips and in words with its kind, and a note on the right while it is on the card in the open slot.
    /// <see cref="ProfileCustomisePanel"/> clones the template row once per earned title. Every word is the panel's
    /// (empty shows nothing).
    /// </summary>
    public class ProfileTitleRowView : MonoBehaviour
    {
        [Tooltip("The card: its press picks the title for the open slot.")]
        [SerializeField] private KitTile tile;
        [Tooltip("Where the title is drawn in its family's type (a TitleLineView is added here at run time if missing).")]
        [SerializeField] private RectTransform lineMount;
        [Tooltip("Where the title's badge is drawn (a TitleBadgeView is added here at run time if missing).")]
        [SerializeField] private RectTransform badgeMount;
        [Tooltip("Rarity and kind under the title, filled from the panel's template.")]
        [SerializeField] private TMP_Text rarityText;
        [Tooltip("The four rarity pips' lit marks, Common first: one lit for Common, four for Legendary.")]
        [SerializeField] private GameObject[] pipsLit = Array.Empty<GameObject>();
        [Tooltip("On the right, while the title is on the card in the open slot (\"On the card\").")]
        [SerializeField] private TMP_Text noteText;

        TitleLineView _line;
        TitleBadgeView _badge;

        public KitTile Tile => tile;

        /// <summary>The title key this row shows, or empty.</summary>
        public string Key { get; private set; } = string.Empty;

        public TitleRarity Rarity { get; private set; }

        public void Show(TitleRef title, string rarityLine, string note)
        {
            Key = title.Key ?? string.Empty;
            Rarity = title.Rarity;
            if (lineMount)
            {
                if (!_line && !lineMount.TryGetComponent(out _line)) _line = lineMount.gameObject.AddComponent<TitleLineView>();
                _line.Show(title);
            }
            if (badgeMount)
            {
                if (!_badge && !badgeMount.TryGetComponent(out _badge)) _badge = badgeMount.gameObject.AddComponent<TitleBadgeView>();
                _badge.Show(title);
            }
            if (rarityText) rarityText.text = rarityLine ?? string.Empty;
            for (int i = 0; i < pipsLit.Length; i++)
                if (pipsLit[i]) pipsLit[i].SetActive(i <= (int)title.Rarity);
            SetNote(note);
        }

        public void SetNote(string note)
        {
            if (!noteText) return;
            noteText.text = note ?? string.Empty;
            noteText.gameObject.SetActive(!string.IsNullOrEmpty(note));
            if (tile) tile.IsSelected = !string.IsNullOrEmpty(note);
        }
    }
}
