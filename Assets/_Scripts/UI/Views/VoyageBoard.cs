using System;
using System.Collections.Generic;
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
    /// The Voyages tab as Shombith picked it on Frogma (Docs/MENU_REDESIGN_B.md sections 201-203): three pages under one
    /// header of steps, replacing the voyage screen and squad deck of section 184.
    /// <list type="number">
    /// <item><b>The HyperSea</b> (<see cref="VoyageSeaPage"/>, Rev 111 Full on Rev 108's table): the live map lying back as a
    /// 50 degree table on the moving sea lines, its side view joined to its front edge and sliding with it, the zoom row
    /// and + / - above it, Full screen (the table animates flat to a borderless full-screen map; both zoom down to Neighbourhood
    /// and Cell), the crew's portraits down the right with a sliding Crew / Hide toggle, and the picked
    /// voyage with Open voyage.</item>
    /// <item><b>The voyage</b> (<see cref="VoyageBriefPage"/>, Rev 100 P2A Briefing): the offering pilot's portrait and
    /// story, the route drawing itself stop by stop, the difficulty 1-9 with the pilot's recommendation marked, the
    /// rewards arriving, Back and Ready your Ark.</item>
    /// <item><b>Your Ark</b> (<see cref="VoyageArkPage"/>, Rev 100 P3A as Rev 108 drew it): your lobby first as glass seat
    /// cards on sea lines, Fly a squad instead, and the seat popup (<see cref="VoyageSeatPicker"/>: tabs, quick kits, the
    /// Sees filter, one press), Back and Set sail.</item>
    /// </list>
    /// <see cref="VoyageJobsView"/> feeds it the voyages on offer (<see cref="Offer"/>) and lends it the window's map.
    /// Every word is the voyage content's (<see cref="VoyageLines"/>) or the game's data; every colour and sprite is
    /// <see cref="VoyageBoardStyleSO"/>'s, read through the worn colour set.
    /// </summary>
    public class VoyageBoard : MonoBehaviour
    {
        public enum Page
        {
            Sea = 0,
            Voyage = 1,
            Ark = 2,
        }

        /// <summary>A stop on a voyage's route: its name, its line and its point on the map.</summary>
        public sealed class Stop
        {
            public string Name, Line;
            public Vector2 At;
        }

        /// <summary>A voyage on offer: a job a pilot of the crew recommends (or the Ark escort, or a voyage under way).</summary>
        public sealed class Offer
        {
            /// <summary>The voyage's key for the seats it sails with (<see cref="VoyageSeatRecord"/>).</summary>
            public string Key;
            /// <summary>The named voyage it sails (<c>NamedVoyage.Id</c>), or empty for unnamed work: a named voyage may ask
            /// for its own archetypes (<c>VoyageArchetypesSO.AskOf</c>).</summary>
            public string VoyageId;
            /// <summary>The job's kind in words (Bounty hunt, Piracy...).</summary>
            public string Kind;
            /// <summary>The faction type of the pilot who brings it (the crew popup groups by it); None for the escort.</summary>
            public FactionType House;
            /// <summary>The card's picture when it has no pilot (the Ark for the escort).</summary>
            public Sprite Picture;
            public string Title, Place;
            /// <summary>The place it sails from (the quay's chart draws the lane from it).</summary>
            public string From;
            /// <summary>The cells it crosses (a named voyage's own; else its stops).</summary>
            public int Cells;
            /// <summary>Who recommends it, their house and their portrait; empty for the escort.</summary>
            public string Pilot, Faction, Story;
            public Sprite Portrait;
            /// <summary>The callsign id of the pilot who brings it (their scene on the crew screen); empty for the escort.</summary>
            public string Callsign;
            /// <summary>Its numbers: light years and minutes (empty when the course is not charted).</summary>
            public string Ly, Minutes;
            /// <summary>The squad's role on it, already in words.</summary>
            public string Role;
            /// <summary>The crystals it pays at <see cref="Recommended"/> and their element.</summary>
            public int Pay;
            public bool Pays;
            public Element Element;
            /// <summary>The difficulty its pilot recommends (1-9).</summary>
            public int Recommended = 5;
            /// <summary>The course on the map (map points) and its stops.</summary>
            public readonly List<Vector2> Course = new();
            public readonly List<Stop> Stops = new();
            /// <summary>Sails it at a difficulty; null when it cannot sail (it is under way).</summary>
            public Action<int> SetSail;
            /// <summary>Set sail's words when not the content's own (Under way).</summary>
            public string SailLabel;
            /// <summary>Pilots (callsign ids) and vessels the seat popup suggests for it.</summary>
            public readonly List<string> SuggestedPilots = new();
            public readonly List<VesselClassType> SuggestedVessels = new();

            /// <summary>True when it is shown but cannot sail (Milestone 1's lock: no Set sail and not under way).</summary>
            public bool Locked => SetSail == null && string.IsNullOrEmpty(SailLabel);

            /// <summary>The other path of the same lore (Frogma Rev 180 A, The Lamplighter at Lastlight; <c>NamedVoyage.Fork</c>):
            /// the quay shows one card for the two, and the briefing's fork switches between them. Null for one path.</summary>
            public Offer Fork;
            /// <summary>This path's button words ("Mend her") and what it means; empty without a fork.</summary>
            public string Path, PathLine;

            /// <summary>The offer the quay's card stands for: of a fork's two paths, the one listed first.</summary>
            public static bool IsForkSecond(IReadOnlyList<Offer> offers, int index)
            {
                if (offers == null || index < 0 || index >= offers.Count || offers[index]?.Fork == null) return false;
                for (int i = 0; i < index; i++)
                    if (ReferenceEquals(offers[i], offers[index].Fork)) return true;
                return false;
            }

            /// <summary>Tie each offer that names a fork (<paramref name="forkOf"/>: its voyage id to the other path's) to
            /// the other path's offer, when both are on offer.</summary>
            public static void LinkForks(IReadOnlyList<Offer> offers, Func<string, string> forkOf)
            {
                if (offers == null || forkOf == null) return;
                foreach (var a in offers)
                {
                    if (a == null || string.IsNullOrEmpty(a.VoyageId)) continue;
                    string other = forkOf(a.VoyageId);
                    a.Fork = null;
                    if (string.IsNullOrEmpty(other)) continue;
                    foreach (var b in offers)
                        if (b != null && b != a && b.VoyageId == other) { a.Fork = b; break; }
                }
            }
        }

        /// <summary>The squad changed (another squad picked, a seat changed): the pilots bring the voyages, so the window
        /// redraws.</summary>
        public event Action SquadChanged;

        /// <summary>The page on show changed, or the table went full screen and back.</summary>
        public event Action ScreenChanged;

        /// <summary>The page on show.</summary>
        public Page Shown => _page;

        /// <summary>True on the Ark page (the map behind is the course alone).</summary>
        public bool OnSquadScreen => _page == Page.Ark;

        /// <summary>True while the locked Saga and Episodes strip belongs at the page's foot. Never in the Milestone 2 shell:
        /// Rev 138 Board gives the quay the whole page (Docs/MENU_REDESIGN_B.md section 231).</summary>
        public bool ShowsStrip => false;

        /// <summary>The difficulty the open voyage sails at: its pilot's recommendation, which nobody changes (Shombith,
        /// 2026-11-29: "the recommended difficulty will only take effect, we cannot change it"). A friend holds the
        /// host's (<see cref="Follow"/>).</summary>
        public int Difficulty => _difficulty;

        /// <summary>The voyage open now, or null.</summary>
        public Offer Open => _open >= 0 && _open < _offers.Count ? _offers[_open] : null;

        public VoyageSeaPage Sea => _sea;
        public VoyageBriefPage Brief => _brief;
        public VoyageArkPage Ark => _ark;

        /// <summary>The voyages on offer, in the board's order.</summary>
        public IReadOnlyList<Offer> Offers => _offers;

        /// <summary>The galaxy as the crew knows it (rival crews, wrecks, blooms for the full screen's map); may be null.</summary>
        public VoyageState State { get; set; }

        /// <summary>The port the Ark is docked at (the quay's first line names it); may be empty.</summary>
        public string Here { get; set; }

        /// <summary>The lock the window's tabs use (the crew popup marks locked voyages with it); may be null.</summary>
        public Sprite LockSprite { get; set; }

        /// <summary>True while the crew popup is open over the HyperSea page.</summary>
        public bool CrewOpen => _crew != null && _crew.IsOpen;

        public const float HeaderHeight = 64f;

        VoyageKit _kit;
        VoyageLines _lines;
        VoyageSeats _rules;
        RectTransform _root, _pages;
        VoyageSeaPage _sea;
        VoyageBriefPage _brief;
        VoyageArkPage _ark;
        VoyageCrewPopup _crew;
        Page _page;
        readonly List<Offer> _offers = new();
        int _open = -1;
        int _difficulty = 5;
        string _difficultyFor;
        Action<int> _pick;

        // The header: the three steps (each page has its own Back at its foot, as the board draws it).
        readonly TMP_Text[] _steps = new TMP_Text[3];
        readonly Image[] _stepBars = new Image[3];

        // ── Building ─────────────────────────────────────────────────────────

        /// <summary>The board, built once over <paramref name="host"/> (the Voyages page), its text in
        /// <paramref name="font"/>'s face. <paramref name="party"/> is who is in the player's lobby (may be null).</summary>
        public static VoyageBoard Create(RectTransform host, TMP_Text font, SO_VesselList vessels, VoyageLines lines,
            HostConnectionDataSO party = null)
        {
            var rt = VoyageKit.Node("VoyageBoard", host);
            rt.SetAsLastSibling();
            VoyageKit.Stretch(rt);
            var board = rt.gameObject.AddComponent<VoyageBoard>();
            board._root = rt;
            board._lines = lines;
            var style = VoyageBoardStyleSO.Load();
            board._kit = new VoyageKit(style, lines, font);
            board._rules = new VoyageSeats(style, lines, vessels);
            board._rules.Changed += () => board.SquadChanged?.Invoke();
            board.BuildHeader();
            board._pages = VoyageKit.Node("Pages", rt);
            VoyageKit.Stretch(board._pages);
            board._pages.offsetMax = new Vector2(0f, -HeaderHeight);
            board._sea = new VoyageSeaPage(board, board._kit, board._rules, board._pages);
            board._brief = new VoyageBriefPage(board, board._kit, board._pages);
            board._ark = new VoyageArkPage(board, board._kit, board._rules, board._pages, party);
            board._crew = new VoyageCrewPopup(board, board._kit, board._pages);
            board.BuildEpisodes();
            board.ShowPage(Page.Sea);
            return board;
        }

        void BuildHeader()
        {
            var head = VoyageKit.Node("Steps", _root);
            VoyageKit.Top(head, 0f, HeaderHeight);
            var row = VoyageKit.Node("Row", head);
            row.anchorMin = row.anchorMax = row.pivot = new Vector2(0.5f, 0.5f);
            row.sizeDelta = new Vector2(760f, 44f);
            VoyageKit.Row(row, 28f, TextAnchor.MiddleCenter);
            string[] words = { _lines?.StepSea, _lines?.StepVoyage, _lines?.StepArk };
            for (int i = 0; i < 3; i++)
            {
                if (i > 0)
                {
                    // A hairline between the steps.
                    var line = VoyageKit.Node("Between", row);
                    var le = VoyageKit.Le(line);
                    le.preferredWidth = 56f;
                    le.preferredHeight = 1f;
                    VoyageKit.Block(line, VoyageKit.Fade(_kit.Outline, 0.9f));
                }
                int page = i;
                var step = VoyageKit.Node("Step" + i, row);
                VoyageKit.Column(step, 8f, TextAnchor.MiddleCenter);
                var hit = VoyageKit.Block(step, VoyageKit.Clear, hit: true);
                var t = _kit.Label(step, 15, _kit.Sub, TextAlignmentOptions.Center);
                VoyageKit.Set(t, words[i]);
                var bar = VoyageKit.Node("Bar", step);
                VoyageKit.Le(bar).preferredHeight = 2f;
                _stepBars[i] = VoyageKit.Block(bar, _kit.Cyan);
                _steps[i] = t;
                // A step already reached can be pressed to go back to it; a later one needs its call to action.
                var b = step.gameObject.AddComponent<Button>();
                b.targetGraphic = hit;
                b.transition = Selectable.Transition.None;
                b.onClick.AddListener(() => { if (page < (int)_page) ShowPage((Page)page); });
            }

        }

        // ── Episodes (Frogma Rev 191 A, put here by Shombith 2026-12-22: "it should be inside a Voyages screen") ─────────

        const float EpisodesWidth = 220f, EpisodesHeight = 44f;
        VoyageEpisodesPage _episodes;
        RectTransform _episodesDoor;
        Button _episodesButton;
        ModalWindowManager _window;
        float _doorLaidFor = -1f;

        /// <summary>True while the Episodes screen covers the window.</summary>
        public bool EpisodesOpen => _episodes is { IsOpen: true };

        /// <summary>The Episodes button on the quay and the screen it opens, over the whole window. Neither is built when
        /// there is nothing to announce (<see cref="EpisodesRules.Shows"/>).</summary>
        void BuildEpisodes()
        {
            var data = UpcomingEpisodesSO.Load();
            if (!EpisodesRules.Shows(data, WebToybox.IsBuild)) return;
            _window = GetComponentInParent<ModalWindowManager>(true);
            var over = _window ? _window.transform as RectTransform : _root;
            _episodes = new VoyageEpisodesPage(_kit, data, over, EpisodesClosed);
            _episodesDoor = VoyageKit.Node("Episodes", _root);
            _episodesDoor.sizeDelta = new Vector2(EpisodesWidth, EpisodesHeight);
            _episodesButton = _kit.Quiet(_episodesDoor, null, data.ButtonLabel, OpenEpisodes, out var words);
            if (words) words.fontSize = 15f;
            if (!_window) return;
            _window.BackInside = CloseEpisodes;
            _window.OnModalClosed += WindowClosed;
        }

        /// <summary>Open the Episodes screen. Its Back, B, the window closing or a host's voyage takes it away.</summary>
        public void OpenEpisodes()
        {
            if (_episodes == null || _episodes.IsOpen) return;
            _sea.ExitFull(instant: true);
            // LB / RB would slide the hub behind it.
            HubShoulders.Claim(this);
            _episodes.Open();
        }

        /// <summary>Close the Episodes screen; false when it was not open.</summary>
        public bool CloseEpisodes()
        {
            if (!EpisodesOpen) return false;
            _episodes.Close();
            return true;
        }

        void WindowClosed() => CloseEpisodes();

        void EpisodesClosed()
        {
            if (_page != Page.Voyage) HubShoulders.Release(this);
            var events = UnityEngine.EventSystems.EventSystem.current;
            if (events && _episodesButton && _episodesButton.isActiveAndEnabled)
                events.SetSelectedGameObject(_episodesButton.gameObject);
        }

        // At the right of the steps, or at the window's foot where the steps fill their row.
        void LayEpisodesDoor()
        {
            if (!_episodesDoor) return;
            float width = _root.rect.width;
            if (Mathf.Approximately(width, _doorLaidFor)) return;
            _doorLaidFor = width;
            bool beside = EpisodesRules.FitsBesideSteps(width);
            var at = beside ? Vector2.one : new Vector2(0.5f, 0f);
            _episodesDoor.anchorMin = _episodesDoor.anchorMax = _episodesDoor.pivot = at;
            _episodesDoor.anchoredPosition = beside ? new Vector2(0f, -(HeaderHeight - EpisodesHeight) * 0.5f) : Vector2.zero;
        }

        // ── Pages ────────────────────────────────────────────────────────────

        /// <summary>Show <paramref name="page"/>. The voyage and Ark pages need an open voyage.</summary>
        public void ShowPage(Page page)
        {
            // A locked voyage (no Set sail and not under way) stays on the HyperSea page: it shows but never opens.
            if (page != Page.Sea && (Open == null || Open.Locked)) page = Page.Sea;
            bool changed = _page != page;
            _page = page;
            if (changed) CloseEpisodes();
            if (_episodesDoor) _episodesDoor.gameObject.SetActive(page == Page.Sea);
            if (page != Page.Sea) _sea.ExitFull(instant: true);
            // The voyage page borrows the live map (Frogma Rev 152 B); any other page gives it back to the table.
            if (page != Page.Voyage) _sea.Reclaim();
            // Its LB / RB step the stops, so the hub leaves the shoulders to it there.
            if (page == Page.Voyage) HubShoulders.Claim(this);
            else HubShoulders.Release(this);
            _sea.Root.gameObject.SetActive(page == Page.Sea);
            _brief.Root.gameObject.SetActive(page == Page.Voyage);
            _ark.Root.gameObject.SetActive(page == Page.Ark);
            for (int i = 0; i < 3; i++)
            {
                bool on = i == (int)page;
                _steps[i].color = on ? _kit.Light : i < (int)page ? VoyageKit.Fade(_kit.Light, 0.75f) : _kit.Sub;
                _stepBars[i].enabled = on;
            }
            if (changed) Rise(PageRoot(page));
            if (page == Page.Voyage) _brief.Show(Open, _difficulty, replay: changed);
            if (page == Page.Ark) _ark.Show(Open, _difficulty);
            if (changed) ScreenChanged?.Invoke();
        }

        /// <summary>One step back: a picker open on the Ark page closes first.</summary>
        public void StepBack()
        {
            if (CloseEpisodes()) return;
            if (CrewOpen)
            {
                _crew.Close();
                return;
            }
            if (_ark.PickerOpen)
            {
                _ark.ClosePicker();
                return;
            }
            // Each page steps back to the one before it: Your Ark to The voyage, The voyage to the quay.
            if (_page > Page.Sea) ShowPage(_page - 1);
        }

        /// <summary>Take the job (A) on the quay or the full screen: the open voyage goes to The voyage (02), whose call
        /// to action goes on to Your Ark (Shombith, 2026-11-26: "not straight to the ark screen").</summary>
        public void TakeJob() => ShowPage(Page.Voyage);

        /// <summary>See every class (Y) on the quay: Vessels over the quay, on your seat of the open voyage.</summary>
        public void BrowseVessels()
        {
            if (Open == null) return;
            _ark.BrowseVessels(Open, _difficulty);
        }

        /// <summary>Open Every archetype over the quay (See every archetype) for your seat of the open voyage.</summary>
        public void BrowseArchetypes()
        {
            if (Open == null) return;
            _ark.BrowseArchetypes(Open, _difficulty);
        }

        /// <summary>The words the board's pages share.</summary>
        internal VoyageLines Lines => _lines;

        /// <summary>Open Crew recommends over the HyperSea page (Rev 113 Crew).</summary>
        public void OpenCrew() => _crew.Open(_offers, LockSprite);

        /// <summary>Open the picked voyage on the voyage page (Open voyage, or Open on the crew popup).</summary>
        public void OpenPicked() => ShowPage(Page.Voyage);

        /// <summary>Take the window's map column (the map over its edge view, built by <see cref="VoyageJobsView"/>) into
        /// the HyperSea page's table.</summary>
        public void AdoptMap(RectTransform column, RectTransform mapHost, RectTransform edgeHost) =>
            _sea.Adopt(column, mapHost, edgeHost);

        // ── Showing ──────────────────────────────────────────────────────────

        /// <summary>
        /// Show <paramref name="offers"/> with offer <paramref name="open"/> open (-1: none) on <paramref name="map"/>.
        /// <paramref name="message"/> stands where the voyages would when none is offered.
        /// </summary>
        public void Show(IReadOnlyList<Offer> offers, int open, Action<int> pick, VoyageMapGraphic map, string message)
        {
            _offers.Clear();
            if (offers != null) _offers.AddRange(offers);
            _open = open >= 0 && open < _offers.Count ? open : -1;
            _pick = pick;
            var shown = Open;
            // The difficulty is the pilot's recommendation; a friend following a host keeps the host's until another opens.
            string key = shown == null ? null : shown.Title + "|" + shown.Pilot;
            if (key != _difficultyFor)
            {
                _difficultyFor = key;
                _difficulty = shown?.Recommended ?? 5;
            }
            _sea.Show(_offers, _open, map, message);
            if (CrewOpen) _crew.Show(_offers);
            if (_page != Page.Sea && shown == null) ShowPage(Page.Sea);
            else if (_page == Page.Voyage) _brief.Show(shown, _difficulty, replay: false);
            else if (_page == Page.Ark) _ark.Show(shown, _difficulty);
        }

        /// <summary>
        /// A friend's menu follows the host into its voyage (<see cref="CosmicShore.Gameplay.VoyageLobbyLink"/>; Shombith, 2026-11-21: "just like
        /// arcade the client should be pulled inside that screen"): open the offer with the host's seat key, else this
        /// board's offer of the same job template (a friend's board can send the same job somewhere else), on the host's
        /// page at the host's difficulty. False when this board offers nothing like it.
        /// </summary>
        public bool Follow(string key, Page page, int difficulty)
        {
            int index = IndexOfKey(_offers, key);
            if (index < 0) return false;
            if (index != _open) Pick(index);
            if (_open != index) return false;
            HoldDifficulty(difficulty);
            ShowPage(page);
            return true;
        }

        /// <summary>The offer whose seat key is <paramref name="key"/>, else the first of the same job template (the key's
        /// part before its first '|', <see cref="VoyageSeatRecord.JobKey"/>); -1 for none.</summary>
        public static int IndexOfKey(IReadOnlyList<Offer> offers, string key)
        {
            if (offers == null || string.IsNullOrEmpty(key)) return -1;
            for (int i = 0; i < offers.Count; i++)
                if (offers[i] != null && offers[i].Key == key) return i;
            int bar = key.IndexOf('|');
            if (bar <= 0) return -1;
            string template = key.Substring(0, bar + 1);
            for (int i = 0; i < offers.Count; i++)
                if (offers[i]?.Key != null && offers[i].Key.StartsWith(template, StringComparison.Ordinal)) return i;
            return -1;
        }

        /// <summary>Pick offer <paramref name="index"/> (a portrait, a crew card, a place on the map).</summary>
        public void Pick(int index) => _pick?.Invoke(index);

        /// <summary>Sail the open voyage at the host's difficulty (1-9): a friend's board follows the host's, which is the
        /// host's recommendation. Nobody picks one.</summary>
        void HoldDifficulty(int difficulty)
        {
            _difficulty = VoyageDifficulty.Clamp(difficulty);
            if (_page == Page.Voyage) _brief.Show(Open, _difficulty, replay: false);
            _sea.Redraw();
        }

        /// <summary>Set sail with the open voyage at its recommended difficulty.</summary>
        public void SetSail()
        {
            var open = Open;
            if (open?.SetSail == null) return;
            _ark.RememberSeat();
            open.SetSail(_difficulty);
        }

        /// <summary>
        /// The squad "Fly with squad" sails <paramref name="offer"/> with: the Ark's active squad (Your Ark builds it), or
        /// null when it cannot: no voyage picked, the voyage cannot sail (locked or under way), no squad, or the player is a
        /// friend in someone else's lobby (the host sails for them).
        /// </summary>
        public static SavedSquad FlyWithSquadOf(Offer offer)
        {
            if (offer?.SetSail == null || string.IsNullOrEmpty(offer.Key) || VoyageLaunch.IsPartyGuest) return null;
            return VoyageSeats.Active;
        }

        /// <summary>
        /// Fly with squad (Shombith, 2026-11-29, Milestone 3's first step: "voyages respect the Ark and its squads"): set
        /// sail with the open voyage at once, its seats a copy of the Ark's active squad exactly as Your Ark built it. No
        /// seat picking, and the line-up the voyage page remembers is left alone.
        /// </summary>
        public void FlyWithSquad()
        {
            var open = Open;
            var squad = FlyWithSquadOf(open);
            if (squad == null) return;
            VoyageSeatRecord.Set(open.Key, SquadMembership.Copy(squad));
            open.SetSail(_difficulty);
        }

        /// <summary>The map the HyperSea page shows (the voyage page draws its route on the same water).</summary>
        public VoyageMapGraphic Map => _sea.Map;

        /// <summary>The crystals the open voyage pays at <paramref name="difficulty"/>.</summary>
        public static int PayAt(Offer offer, int difficulty) =>
            offer == null || !offer.Pays ? 0 : VoyageDifficulty.PayAt(offer.Pay, offer.Recommended, difficulty);

        internal string KindLine(Offer offer) => offer?.Kind ?? string.Empty;

        internal string ElementName(Element e) => _rules.ElementName(e);

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            LayEpisodesDoor();
            // Nothing behind the Episodes screen is seen.
            if (EpisodesOpen)
            {
                _episodes.Tick(dt);
                return;
            }
            _crew.Tick(dt);
            if (_page == Page.Sea)
            {
                _sea.Tick(dt);
                // Vessels opened from the quay (See every class) still fits and takes the shoulders.
                _ark.TickOverlays(dt);
            }
            else if (_page == Page.Voyage) _brief.Tick(dt);
            else _ark.Tick(dt);
            StepRise(dt);
        }

        // ── Page motion (Frogma's "rise": opacity 0 to 1 and 16 up, .7s cubic-bezier(.2,.7,.2,1)) ─────────────

        const float RiseSeconds = 0.7f, RiseLift = 16f;
        RectTransform _rising;
        CanvasGroup _risingGroup;
        float _riseT = 1f;

        RectTransform PageRoot(Page page) => page == Page.Sea ? _sea.Root : page == Page.Voyage ? _brief.Root : _ark.Root;

        void Rise(RectTransform root)
        {
            if (_rising && _rising != root) Settle();
            _rising = root;
            if (!root.TryGetComponent(out _risingGroup)) _risingGroup = root.gameObject.AddComponent<CanvasGroup>();
            _riseT = 0f;
            StepRise(0f);
        }

        void StepRise(float dt)
        {
            if (!_rising || _riseT >= 1f) return;
            _riseT = Mathf.Min(1f, _riseT + dt / RiseSeconds);
            float e = VoyageKit.Rise(_riseT);
            _risingGroup.alpha = e;
            // Only a page standing in the window's slot lifts; the map in full screen is placed by its own sweep.
            if (_rising.parent == _pages && !(_rising == _sea.Root && _sea.IsFull))
            {
                var lift = new Vector2(0f, -RiseLift * (1f - e));
                _rising.offsetMin = lift;
                _rising.offsetMax = lift;
            }
            if (_riseT >= 1f) Settle();
        }

        void Settle()
        {
            if (_risingGroup) _risingGroup.alpha = 1f;
            if (_rising && _rising.parent == _pages && !(_rising == _sea.Root && _sea.IsFull))
                _rising.offsetMin = _rising.offsetMax = Vector2.zero;
            _riseT = 1f;
        }

        void OnEnable()
        {
            if (_page == Page.Voyage) HubShoulders.Claim(this);
        }

        void OnDisable()
        {
            CloseEpisodes();
            // The window closed: a full-screen map comes home at once, and a picker closes.
            if (_sea != null) _sea.ExitFull(instant: true);
            if (_ark != null && _ark.PickerOpen) _ark.ClosePicker();
            if (CrewOpen) _crew.Close();
            HubShoulders.Release(this);
        }

        void OnDestroy()
        {
            _sea?.Dispose();
            _ark?.Dispose();
            _crew?.Dispose();
            _episodes?.Dispose();
            if (!_window) return;
            _window.OnModalClosed -= WindowClosed;
            _window.BackInside = null;
        }

        internal void RaiseScreenChanged() => ScreenChanged?.Invoke();
    }
}
