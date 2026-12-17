using System;
using System.Collections.Generic;
using System.Globalization;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.Serialization;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// Choose your favourite pilot (Docs/MENU_REDESIGN_B.md §56, the R10FavPilot board), over the pilot record. The
    /// pilots are the player's crew, the same people the Ark's Pilots tab and the Hangar's Pilots tab show
    /// (<see cref="PilotLoadoutStore.GetCrew"/>), each with their painted close-up (<see cref="PilotSceneCatalogSO.TryGetFor"/>),
    /// four to a page; LB / RB (or the arrows) page through them. A tile press marks it; SET AS FAVOURITE saves the
    /// person's <see cref="PilotRecord.Id"/> to the profile (ProfileIdentity.FavouritePilot) and closes.
    ///
    /// <para>2026-11-29 (Shombith): the picker listed the old elemental captains (SO_CaptainList: Tender, Damsel,
    /// Reaper, Astrofoil...); it now lists the crew. A favourite saved as a captain asset name names nobody in the crew,
    /// so the record shows "None picked" until the player picks again.</para>
    /// </summary>
    public class FavouritePilotPicker : MonoBehaviour
    {
        [Serializable]
        public struct PilotTile
        {
            public CanvasGroup group;
            public KitTile tile;
            public Image portrait;
            public TMP_Text nameText;
            public TMP_Text lineText;
            [Tooltip("Shown on the pilot that is the favourite now.")]
            public GameObject favouriteMark;
        }

        [SerializeField] CanvasGroup group;
        [Tooltip("Each painted pilot's close-up (Tools/Build/author_pilot_scene_assets.py). Empty shows no portrait.")]
        [SerializeField] PilotSceneCatalogSO scenes;
        [SerializeField] ProfileRecordWindow record;
        [Tooltip("Above the tiles: which page of the crew this is (pageTemplate). Empty on a single page.")]
        [FormerlySerializedAs("vesselText")]
        [SerializeField] TMP_Text pageText;
        [SerializeField] Button previousButton;
        [SerializeField] Button nextButton;
        [SerializeField] PilotTile[] tiles = new PilotTile[4];
        [SerializeField] Button setButton;
        [SerializeField] Button backButton;

        [Header("Words (empty shows nothing)")]
        [Tooltip("Above the tiles when the crew fills more than one page. {page} and {pages}.")]
        [SerializeField] string pageTemplate = "Crew {page} of {pages}";

        readonly List<PilotRecord> _crew = new();
        int _page;
        int _marked;
        GameObject _returnFocus;

        public bool IsOpen => group && group.alpha > 0f;

        void Awake()
        {
            for (int i = 0; i < tiles.Length; i++)
            {
                int index = i;
                if (tiles[i].tile) tiles[i].tile.onClick.AddListener(() => Mark(index));
            }
            if (previousButton) previousButton.onClick.AddListener(() => Page(-1));
            if (nextButton) nextButton.onClick.AddListener(() => Page(1));
            if (setButton) setButton.onClick.AddListener(SetFavourite);
            if (backButton) backButton.onClick.AddListener(Close);
            SetShown(false);
        }

        void OnDisable() => SetShown(false);

        public void Open()
        {
            PilotLoadoutStore.GetCrew(_crew);
            if (_crew.Count == 0) return;
            int at = FavouriteIndex();
            int per = PerPage;
            _page = at >= 0 ? at / per : 0;
            _marked = at >= 0 ? at % per : 0;
            var events = EventSystem.current;
            _returnFocus = events ? events.currentSelectedGameObject : null;
            Draw();
            SetShown(true);
            SelectMarked();
        }

        public void Close()
        {
            SetShown(false);
            var events = EventSystem.current;
            if (events && _returnFocus) events.SetSelectedGameObject(_returnFocus);
        }

        int PerPage => Mathf.Max(1, tiles.Length);
        int Pages => (_crew.Count + PerPage - 1) / PerPage;
        int CountOnPage => Mathf.Clamp(_crew.Count - _page * PerPage, 0, PerPage);

        /// <summary>Where the profile's favourite sits in the crew; -1 when it names nobody there.</summary>
        int FavouriteIndex()
        {
            string fav = PlayerDataService.Instance?.CurrentProfile?.Identity.FavouritePilot;
            if (!PilotLoadoutStore.TryGetPilot(fav, out var person)) return -1;
            return _crew.FindIndex(p => p.Id == person.Id);
        }

        void Page(int step)
        {
            int pages = Pages;
            if (pages == 0) return;
            _page = (_page + step + pages) % pages;
            _marked = 0;
            Draw();
            SelectMarked();
        }

        void Mark(int index)
        {
            _marked = index;
            Draw();
        }

        void SetFavourite()
        {
            int index = _page * PerPage + _marked;
            if (_marked >= CountOnPage || index >= _crew.Count) return;
            PlayerDataService.Instance?.SetFavouritePilot(_crew[index].Id);
            Close();
        }

        void Draw()
        {
            int fav = FavouriteIndex();
            int pages = Pages;
            bool several = pages > 1;
            if (previousButton) previousButton.gameObject.SetActive(several);
            if (nextButton) nextButton.gameObject.SetActive(several);
            if (pageText)
                pageText.text = several
                    ? TemplateText.Fill(pageTemplate, "page", (_page + 1).ToString(CultureInfo.InvariantCulture),
                        "pages", pages.ToString(CultureInfo.InvariantCulture))
                    : string.Empty;
            int first = _page * PerPage;
            for (int i = 0; i < tiles.Length; i++)
            {
                var t = tiles[i];
                int index = first + i;
                bool used = index < _crew.Count;
                KitVisibility.SetShown(t.group, used);
                if (!used) continue;
                var person = _crew[index];
                var face = scenes && scenes.TryGetFor(person, out var entry) ? entry.closeUp : null;
                if (t.portrait) { t.portrait.sprite = face; t.portrait.enabled = face; }
                if (t.nameText) t.nameText.text = person.DisplayName();
                if (t.lineText) t.lineText.text = record ? record.PilotLine(person) : string.Empty;
                if (t.favouriteMark) t.favouriteMark.SetActive(index == fav);
                if (t.tile) t.tile.IsSelected = i == _marked;
            }
        }

        void SelectMarked()
        {
            var events = EventSystem.current;
            if (events && _marked < tiles.Length && tiles[_marked].tile) events.SetSelectedGameObject(tiles[_marked].tile.gameObject);
        }

        void SetShown(bool on)
        {
            if (!group) return;
            group.alpha = on ? 1f : 0f;
            group.interactable = on;
            group.blocksRaycasts = on;
        }
    }
}
