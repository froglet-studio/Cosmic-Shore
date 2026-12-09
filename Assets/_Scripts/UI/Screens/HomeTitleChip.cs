using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Titles;
using Reflex.Attributes;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// Home's pilot chip on the player's title card (Rev 187 A, Docs/MENU_REDESIGN_B.md section 269): the chip keeps
    /// today's 600 x 112 and its avatar, name, lamp and crystals, and sits on the card's own frame (the family's halo,
    /// the rarity's band, the Depth ground with the rarity's effect: <see cref="TitleCardFrame"/>), with the banner title
    /// on one line under the name (<see cref="TitleLineView"/>) after the rarity's pips and name. Pressing the title
    /// opens the profile, where the title and card are changed. A player who holds no title keeps today's plain chip.
    /// Follows the profile (the display picks) and the held titles live.
    /// </summary>
    public sealed class HomeTitleChip : MonoBehaviour
    {
        [Header("Card")]
        [Tooltip("The card's frame, filling the chip.")]
        [SerializeField] TitleCardFrame frame;
        [Tooltip("The chip's own plain plate (fill and border), shown while the player holds no title.")]
        [SerializeField] GameObject[] plainPlate;

        [Header("Title row")]
        [Tooltip("The row under the name: pips, rarity name and the title. Hidden while the player holds no title.")]
        [SerializeField] GameObject titleRow;
        [SerializeField] TitleLineView titleLine;
        [Tooltip("The rarity's name, from the title catalog.")]
        [SerializeField] TMP_Text rarityLabel;
        [Tooltip("Four pips, lit up to the rarity in the rarity's rim colour.")]
        [SerializeField] Image[] pips;

        [Header("Name row")]
        [Tooltip("The name and status row; it rides higher when the title row is shown.")]
        [SerializeField] RectTransform nameRow;
        [SerializeField] float nameRowYWithTitle = -14f;
        [SerializeField] float nameRowYAlone = -38f;

        [Inject] PlayerDataService playerDataService;

        bool _subscribed;

        void OnEnable()
        {
            TitleDataService.Changed += Refresh;
            ThemeManager.ColorSetApplied += HandleColorSet;
            Subscribe();
            Refresh();
        }

        void Start()
        {
            // Injection can land after OnEnable on the first frame.
            Subscribe();
            Refresh();
        }

        void OnDisable()
        {
            TitleDataService.Changed -= Refresh;
            ThemeManager.ColorSetApplied -= HandleColorSet;
            if (_subscribed && playerDataService != null)
                playerDataService.OnProfileChanged -= HandleProfile;
            _subscribed = false;
        }

        void Subscribe()
        {
            if (_subscribed || playerDataService == null) return;
            playerDataService.OnProfileChanged += HandleProfile;
            _subscribed = true;
        }

        void HandleProfile(PlayerProfileData _) => Refresh();
        void HandleColorSet(SO_ColorSet _) => Refresh();

        void Refresh()
        {
            var card = TitleCardData.ForLocalPlayer();
            var catalog = TitleCatalogSO.Load();
            bool has = !card.Banner.IsEmpty && catalog && catalog.TryDescribe(card.Banner, out _);
            Show(has, card, catalog);
        }

        void Show(bool has, in TitleCardData card, TitleCatalogSO catalog)
        {
            foreach (var go in plainPlate)
                if (go) go.SetActive(!has);
            titleRow.SetActive(has);
            if (nameRow)
                nameRow.anchoredPosition = new Vector2(nameRow.anchoredPosition.x, has ? nameRowYWithTitle : nameRowYAlone);
            if (!has)
            {
                frame.Clear();
                titleLine.Clear();
                return;
            }

            var words = catalog.Describe(card.Banner);
            var rarity = card.Banner.Rarity;
            frame.Show(rarity, card.HaloFamily(catalog));
            titleLine.Show(card.Banner);
            rarityLabel.text = words.RarityName;

            var style = TitleCardStyleSO.Load();
            var theme = TitleCardKit.Theme(style);
            var rim = TitleCardColors.Rim(TitleCardKit.ColorSet(style), rarity);
            Color rule = theme ? theme.surfaceLight : rim;
            for (int i = 0; i < pips.Length; i++)
                pips[i].color = i <= (int)rarity ? rim : new Color(rule.r, rule.g, rule.b, 0.6f);
        }
    }
}
