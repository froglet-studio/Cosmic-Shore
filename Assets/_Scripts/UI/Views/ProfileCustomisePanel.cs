using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Titles;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Profile's CUSTOMIZE tab (Frogma v2, Profile Cards tab, Rev 186 Custom; Docs/MENU_REDESIGN_B.md §268.11): the
    /// player's title card as everyone else sees it (Friends, the faction, the match intro), the five slots it is made of
    /// (banner title, badges, theme, pilot and vessel, trackers) and the player's earned titles, rarest first, with All /
    /// Common / Rare / Epic / Legendary filters.
    ///
    /// <para>Pressing a slot opens it: the slot takes the selection ring and the list's line says what a press does
    /// ("press one to set it as the banner"). Pressing a title then sets the banner or the theme, or adds or takes off a
    /// badge or a tracker (<see cref="ProfileCardDraft"/>), and the card previews it at once. SAVE writes the picks to the
    /// profile; RESET puts the saved ones back; leaving the tab without saving drops the draft. The pilot slot goes to
    /// the Record tab's favourite-pilot picker (<see cref="PilotRequested"/>), which already owns that choice.</para>
    ///
    /// <para>The card is the title foundation's <see cref="TitleCardView"/> (added on <see cref="cardMount"/> if the
    /// prefab does not carry it); the data comes through <see cref="ProfileCustomiseSource"/>. Every word is a field.
    /// <see cref="ProfileColorSetsPanel"/> owns the Profile's three tabs and shows or hides this page.</para>
    /// </summary>
    public class ProfileCustomisePanel : MonoBehaviour
    {
        [Header("Page")]
        [Tooltip("The page's group: shown only while the Customize tab is.")]
        [SerializeField] private CanvasGroup group;

        [Header("The card")]
        [Tooltip("Where the player's title card is drawn, at the board's 400 x 648.")]
        [SerializeField] private RectTransform cardMount;

        [Header("Slots, in ProfileCardDraft.Slot order: Banner, Badges, Theme, Pilot, Trackers")]
        [SerializeField] private KitTile[] slots = new KitTile[5];
        [Tooltip("The banner title in its family's type.")]
        [SerializeField] private RectTransform bannerLine;
        [Tooltip("The badges, each as the title foundation's badge (TitleBadgeView, added at run time if missing).")]
        [SerializeField] private RectTransform[] badgeLines = new RectTransform[ProfileCardDraft.MaxBadges];
        [Tooltip("The theme: the family's name (a title's press sets the card's halo to its family).")]
        [SerializeField] private TMP_Text themeText;
        [SerializeField] private TMP_Text pilotText;
        [Tooltip("The Hangar's roster: the vessel's name for the pilot slot.")]
        [SerializeField] private SO_VesselList vessels;
        [Tooltip("{pilot} the favourite pilot, {vessel} the vessel on the card.")]
        [SerializeField] private string pilotTemplate = "{pilot}  ·  {vessel}";
        [Tooltip("The three tracker chips; a chip with no tracker hides.")]
        [SerializeField] private GameObject[] trackerChips = new GameObject[ProfileCardDraft.MaxTrackers];
        [SerializeField] private TMP_Text[] trackerLabels = new TMP_Text[ProfileCardDraft.MaxTrackers];
        [SerializeField] private TMP_Text[] trackerValues = new TMP_Text[ProfileCardDraft.MaxTrackers];

        [Header("Buttons")]
        [SerializeField] private Button resetButton;
        [Tooltip("Shown always, pressable only while the draft differs from the saved picks.")]
        [SerializeField] private Button saveButton;

        [Header("Your titles")]
        [Tooltip("Under the heading. {earned} titles earned, {total} in the codex, {hint} the open slot's hint.")]
        [SerializeField] private TMP_Text subText;
        [SerializeField] private string subTemplate = "{earned} of {total} earned  ·  {hint}";
        [Tooltip("What a press does, per slot (Banner, Badges, Theme, Pilot, Trackers).")]
        [SerializeField] private string[] slotHints =
        {
            "press one to set it as the banner", "press one to add or take off a badge", "press one to wear its theme", "",
            "press one to add or take off a tracker",
        };
        [Tooltip("All, Common, Rare, Epic, Legendary.")]
        [SerializeField] private KitTextTab[] filters = new KitTextTab[5];
        [Tooltip("The filters' words, each filled from filterTemplate.")]
        [SerializeField] private TMP_Text[] filterLabels = new TMP_Text[5];
        [SerializeField] private string[] filterNames = { "All", "Common", "Rare", "Epic", "Legendary" };
        [Tooltip("{name} the filter, {count} how many earned titles it shows.")]
        [SerializeField] private string filterTemplate = "{name} {count}";
        [SerializeField] private ScrollRect scroll;
        [SerializeField] private RectTransform content;
        [Tooltip("Cloned once per earned title; kept inactive.")]
        [SerializeField] private ProfileTitleRowView rowTemplate;

        [Header("Row words")]
        [Tooltip("Common, Rare, Epic, Legendary.")]
        [SerializeField] private string[] rarityNames = { "Common", "Rare", "Epic", "Legendary" };
        [SerializeField] private string lifetimeWord = "Lifetime";
        [SerializeField] private string matchWord = "Match title";
        [Tooltip("{rarity} and {kind}.")]
        [SerializeField] private string rarityLineTemplate = "{rarity}  ·  {kind}";
        [Tooltip("On a row while its title is on the card in the open slot.")]
        [SerializeField] private string onCardNote = "On the card";
        [Tooltip("A gift title's kind on its row (\"Common · Gift\").")]
        [SerializeField] private string giftWord = "Gift";

        [Header("First-time guide (Frogma Rev 190): three steps, shown the first time the page opens")]
        [Tooltip("The guide's group. It takes no presses; it hides once the player picks, saves or leaves.")]
        [SerializeField] private CanvasGroup guide;
        [Tooltip("The PlayerPrefs key that remembers the guide was shown on this device.")]
        [SerializeField] private string guideSeenKey = "cs.titles.customise.guide";

        /// <summary>The pilot slot was pressed: the Profile shows the Record tab's favourite-pilot picker.</summary>
        public event Action PilotRequested;

        public bool Showing { get; private set; }

        readonly ProfileCardDraft _draft = new();
        readonly List<ProfileTitleRowView> _rows = new();
        readonly TitleBadgeView[] _badgeViews = new TitleBadgeView[ProfileCardDraft.MaxBadges];
        TitleCardView _card;
        TitleLineView _bannerView;
        ProfileCardDraft.Slot _slot = ProfileCardDraft.Slot.Banner;
        int _filter;   // 0 All, then 1 + (int)TitleRarity
        int _used;     // rows in use: the first _used of _rows, in list order

        void Awake()
        {
            for (int i = 0; i < slots.Length; i++)
            {
                var slot = (ProfileCardDraft.Slot)i;
                if (slots[i]) slots[i].onClick.AddListener(() => OpenSlot(slot));
            }
            for (int i = 0; i < filters.Length; i++)
            {
                int f = i;
                if (filters[i]) filters[i].onClick.AddListener(() => SetFilter(f));
            }
            if (resetButton) resetButton.onClick.AddListener(ResetDraft);
            if (saveButton) saveButton.onClick.AddListener(Save);
            if (rowTemplate) rowTemplate.gameObject.SetActive(false);
            SetShown(false);
        }

        void OnEnable() => ProfileCustomiseSource.Changed += OnTitlesChanged;
        void OnDisable() => ProfileCustomiseSource.Changed -= OnTitlesChanged;

        void OnTitlesChanged()
        {
            if (!Showing) return;
            BuildList();
            Refresh();
        }

        /// <summary>Shows the page on the saved picks, the banner slot open.</summary>
        public void Show()
        {
            ProfileCustomiseSource.LoadInto(_draft);
            _slot = ProfileCardDraft.Slot.Banner;
            _filter = 0;
            BuildList();
            SetShown(true);
            ShowGuide(!string.IsNullOrEmpty(guideSeenKey) && PlayerPrefs.GetInt(guideSeenKey, 0) == 0);
            Refresh();
            if (EventSystem.current && slots.Length > 0 && slots[0]) EventSystem.current.SetSelectedGameObject(slots[0].gameObject);
        }

        /// <summary>Hides the page; an unsaved draft is dropped.</summary>
        public void Hide()
        {
            if (Showing) _draft.Reset();
            SetShown(false);
            DismissGuide();
        }

        void ShowGuide(bool shown)
        {
            if (!guide) return;
            guide.alpha = shown ? 1f : 0f;
            guide.interactable = guide.blocksRaycasts = false;
        }

        // Once read (a pick, a save, or leaving the page), the guide is not shown again on this device.
        void DismissGuide()
        {
            if (!guide || guide.alpha <= 0f) return;
            ShowGuide(false);
            if (string.IsNullOrEmpty(guideSeenKey)) return;
            PlayerPrefs.SetInt(guideSeenKey, 1);
            PlayerPrefs.Save();
        }

        void SetShown(bool shown)
        {
            Showing = shown;
            if (!group) return;
            group.alpha = shown ? 1f : 0f;
            group.interactable = group.blocksRaycasts = shown;
        }

        void OpenSlot(ProfileCardDraft.Slot slot)
        {
            if (!ProfileCardDraft.PicksTitles(slot))
            {
                PilotRequested?.Invoke();
                return;
            }
            _slot = slot;
            Refresh();
            // The pad goes to the list: the first visible title.
            foreach (var row in _rows)
                if (row && row.gameObject.activeSelf && row.Tile && EventSystem.current)
                {
                    EventSystem.current.SetSelectedGameObject(row.Tile.gameObject);
                    break;
                }
        }

        void SetFilter(int filter)
        {
            _filter = filter;
            Refresh();
        }

        // The theme is a family (ProfileDisplay.Theme), so a title's press gives its family.
        string PickValue(string key) => _slot == ProfileCardDraft.Slot.Theme ? ProfileCustomiseSource.ThemeOf(key) : key;

        void Pick(string key)
        {
            DismissGuide();
            if (_draft.Pick(_slot, PickValue(key))) Refresh();
        }

        void ResetDraft()
        {
            _draft.Reset();
            Refresh();
        }

        void Save()
        {
            DismissGuide();
            if (!_draft.IsDirty) return;
            if (ProfileCustomiseSource.Save(_draft)) _draft.MarkSaved();
            Refresh();
        }

        void BuildList()
        {
            if (!rowTemplate || !content) return;
            var order = ProfileCustomiseSource.ByRarity(ProfileCustomiseSource.Earned());
            while (_rows.Count < order.Count)
            {
                var row = Instantiate(rowTemplate, content);
                row.name = $"Title{_rows.Count}";
                if (row.Tile)
                {
                    var r = row;
                    row.Tile.onClick.AddListener(() => Pick(r.Key));
                }
                _rows.Add(row);
            }
            _used = order.Count;
            for (int i = 0; i < _rows.Count; i++)
            {
                bool used = i < order.Count;
                _rows[i].gameObject.SetActive(used);
                if (used) _rows[i].Show(order[i], RarityLine(order[i]), null);
            }
        }

        string RarityLine(TitleRef title) => TemplateText.Fill(rarityLineTemplate,
            "rarity", Word(rarityNames, (int)title.Rarity),
            "kind", ProfileCustomiseSource.IsGift(title) ? giftWord
                : ProfileCustomiseSource.IsLifetime(title) ? lifetimeWord : matchWord);

        void Refresh()
        {
            RefreshCard();
            RefreshSlots();

            var counts = new int[5];
            for (int i = 0; i < _used; i++)
            {
                counts[0]++;
                counts[1 + Mathf.Clamp((int)_rows[i].Rarity, 0, 3)]++;
            }
            for (int i = 0; i < _rows.Count; i++)
            {
                var row = _rows[i];
                bool has = i < _used;
                bool shows = has && (_filter == 0 || (int)row.Rarity == _filter - 1);
                row.gameObject.SetActive(shows);
                if (shows) row.SetNote(_draft.Uses(_slot, PickValue(row.Key)) ? onCardNote : null);
            }
            for (int f = 0; f < filters.Length; f++)
            {
                if (filters[f]) filters[f].IsSelected = f == _filter;
                if (f < filterLabels.Length && filterLabels[f])
                    filterLabels[f].text = TemplateText.Fill(filterTemplate, "name", Word(filterNames, f), "count", counts[f].ToString("N0"));
            }
            if (subText)
                subText.text = TemplateText.Fill(subTemplate, "earned", counts[0].ToString("N0"),
                    "total", ProfileCustomiseSource.CatalogueCount().ToString("N0"), "hint", Word(slotHints, (int)_slot));
            if (saveButton) saveButton.interactable = _draft.IsDirty;
            if (resetButton) resetButton.interactable = _draft.IsDirty;
        }

        void RefreshCard()
        {
            if (!cardMount) return;
            if (!_card && !cardMount.TryGetComponent(out _card)) _card = cardMount.gameObject.AddComponent<TitleCardView>();
            var data = ProfileCustomiseSource.Card(_draft);
            _card.Show(in data);

            if (pilotText)
            {
                var profile = PlayerDataService.Instance ? PlayerDataService.Instance.CurrentProfile : null;
                pilotText.text = TemplateText.Fill(pilotTemplate,
                    "pilot", ProfileCustomiseSource.PilotName(profile?.Identity.FavouritePilot),
                    "vessel", ProfileCustomiseSource.VesselName(vessels, data.Vessel));
            }
            int n = data.Trackers?.Length ?? 0;
            for (int i = 0; i < ProfileCardDraft.MaxTrackers; i++)
            {
                bool has = i < n;
                if (i < trackerChips.Length && trackerChips[i]) trackerChips[i].SetActive(has);
                if (!has) continue;
                if (i < trackerLabels.Length && trackerLabels[i]) trackerLabels[i].text = data.Trackers[i].Label ?? string.Empty;
                if (i < trackerValues.Length && trackerValues[i]) trackerValues[i].text = data.Trackers[i].Value ?? string.Empty;
            }
        }

        void RefreshSlots()
        {
            for (int i = 0; i < slots.Length; i++)
                if (slots[i]) slots[i].IsSelected = i == (int)_slot;
            ShowLine(bannerLine, ref _bannerView, _draft.Banner);
            if (themeText) themeText.text = ProfileCustomiseSource.ThemeName(_draft.Theme);
            for (int i = 0; i < badgeLines.Length && i < _badgeViews.Length; i++)
                ShowBadge(badgeLines[i], ref _badgeViews[i], i < _draft.Badges.Count ? _draft.Badges[i] : null);
        }

        static void ShowBadge(RectTransform mount, ref TitleBadgeView view, string key)
        {
            if (!mount) return;
            bool has = !string.IsNullOrEmpty(key) && ProfileCustomiseSource.TryEarned(key, out _);
            mount.gameObject.SetActive(has);
            if (!has) return;
            if (!view && !mount.TryGetComponent(out view)) view = mount.gameObject.AddComponent<TitleBadgeView>();
            ProfileCustomiseSource.TryEarned(key, out var title);
            view.Show(title);
        }

        static void ShowLine(RectTransform mount, ref TitleLineView view, string key)
        {
            if (!mount) return;
            bool has = !string.IsNullOrEmpty(key) && ProfileCustomiseSource.TryEarned(key, out _);
            mount.gameObject.SetActive(has);
            if (!has) return;
            if (!view && !mount.TryGetComponent(out view)) view = mount.gameObject.AddComponent<TitleLineView>();
            ProfileCustomiseSource.TryEarned(key, out var title);
            view.Show(title);
        }

        static string Word(string[] words, int i) => words != null && i >= 0 && i < words.Length ? words[i] ?? string.Empty : string.Empty;
    }
}
