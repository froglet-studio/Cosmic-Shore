using System.Collections.Generic;
using System.Globalization;
using CosmicShore.Data;
using TMPro;
using CosmicShore.ScriptableObjects;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Voyages page's second step, the voyage, built to Frogma Rev 100 P2A "Briefing" (where Rev 111's Open voyage
    /// leads; Docs/MENU_REDESIGN_B.md sections 201 and 205), at the board's own numbers:
    /// <list type="bullet">
    /// <item><b>The pilot</b> who brings it, 520 x 748 on the left: their picture filling it, darkening from a quarter of
    /// the way down, their house, name and story at its foot.</item>
    /// <item><b>The voyage</b> in the middle: its kind and pilot, its name (36), its numbers; under them the live HyperSea
    /// map walked stop by stop (<see cref="VoyageBriefChart"/>, Frogma Rev 152 B, 880 x 560), Previous / Next stop under
    /// it.</item>
    /// <item><b>The difficulty</b> 1-9 on the right, a gauge with the voyage's own level filled (its pilot's
    /// recommendation, which nobody changes: Shombith, 2026-11-29, "we cannot change it", so the levels are not buttons),
    /// in three sections, Calm, Rough and Deadly, and what the HyperSea holds there (Rev 152 B: the same dangers stand on
    /// the map); the <b>rewards</b> arriving one by one under it, then Back and <b>Ready your Ark</b>.</item>
    /// </list>
    /// </summary>
    public sealed class VoyageBriefPage
    {
        // Frogma's timings: each reward rises (.7s, cubic-bezier(.2,.7,.2,1), 16 up) one after another, from 1.2s.
        const float RewardDelay = 1.2f, RewardStep = 0.35f, RewardFade = 0.7f, RewardLift = 16f;
        // Frogma Rev 152 B, in its own units: the page is x 40-1880, y 176-924 of the 1920 x 1080 board.
        static readonly Vector2 Design = new(1840f, 748f);
        const float PilotWidth = 440f, MidX = 480f, MidWidth = VoyageBriefChart.Width, RightX = 1400f, RightWidth = 440f;
        const float FigureY = 114f, StopButtonsY = 692f;
        const float SectionsY = 86f, MeetsY = 114f, MeetsHeight = 140f;
        const float RewardsY = 282f, RewardRow = 64f, RewardGap = 12f, ButtonsY = 684f;

        readonly VoyageBoard _board;
        readonly VoyageKit _kit;
        readonly VoyageLines _lines;

        public RectTransform Root { get; }
        readonly RectTransform _frame;
        Vector2 _fitFor = new(-1f, -1f);

        // The pilot.
        Image _portrait;
        TMP_Text _faction, _pilot, _story;
        // The voyage and its map.
        TMP_Text _kicker, _title, _stats;
        VoyageBriefChart _chart;
        // The difficulty, its sections and what the sea holds, and the rewards.
        TMP_Text _recommended, _meetsHead;
        readonly List<DifficultyView> _difficulty = new();
        readonly List<(Image bar, TMP_Text name)> _sections = new();
        readonly List<(RectTransform row, VoyageRing mark, TMP_Text text)> _meets = new();
        readonly List<RewardView> _rewards = new();
        RewardView _crystals, _standing, _role;
        Button _ready;
        // The fork (Frogma Rev 180 A): a forked lore's two paths under the map, in place of the stop buttons, and the crew's
        // mood on the open path under the rewards.
        RectTransform _stopButtons, _fork, _moodBox;
        TMP_Text _moodHead, _mood;
        readonly ForkView[] _paths = new ForkView[2];
        readonly List<CosmicShore.Core.CrewMoraleStore.ConscienceLine> _moods = new();

        sealed class ForkView
        {
            public Image Ground;
            public VoyageOutline Edge;
            public TMP_Text Name, Line;
            public VoyageBoard.Offer Offer;
        }

        VoyageBoard.Offer _offer;
        string _offerKey;
        float _t;

        sealed class DifficultyView
        {
            public Image Ground;
            public VoyageOutline Edge;
            public TMP_Text Text;
        }

        sealed class RewardView
        {
            public RectTransform Root;
            public CanvasGroup Group;
            public Vector2 Base;
            public RectTransform Flower;
            public TMP_Text Main, By;
        }

        public VoyageBriefPage(VoyageBoard board, VoyageKit kit, RectTransform pages)
        {
            _board = board;
            _kit = kit;
            _lines = kit.Lines;
            Root = VoyageKit.Node("TheVoyage", pages);
            VoyageKit.Stretch(Root);
            _frame = VoyageKit.Node("Frame", Root);
            VoyageKit.Fit(_frame, Design);
            BuildPilot();
            BuildVoyage();
            BuildDifficulty();
            BuildRewards();
            BuildMood();
            BuildButtons();
        }

        RectTransform At(string name, float x, float y, float w, float h, RectTransform parent = null)
        {
            var rt = VoyageKit.Node(name, parent ? parent : _frame);
            VoyageKit.At(rt, x, y, w, h);
            return rt;
        }

        void BuildPilot()
        {
            var rt = At("Pilot", 0f, 0f, PilotWidth, Design.y);
            VoyageKit.Block(rt, _kit.Popup);
            _portrait = VoyageKit.CoverBox(rt);
            // Clear to a quarter of the way down, near-black by 62%, black at the foot.
            var shade = VoyageKit.Node("Shade", rt);
            VoyageKit.Stretch(shade);
            var g = shade.gameObject.AddComponent<VoyageGradient>();
            g.raycastTarget = false;
            var dark = _kit.Popup;
            g.Set(VoyageKit.Fade(dark, 0f), VoyageKit.Fade(dark, 0.92f), dark, 0.49f);
            // The shade covers the lower three quarters: clear at its top (25% down), .92 at 62% of the whole, black at
            // the foot.
            shade.anchorMax = new Vector2(1f, 0.75f);

            var words = VoyageKit.Node("Words", rt);
            words.anchorMin = Vector2.zero;
            words.anchorMax = new Vector2(1f, 0f);
            words.pivot = new Vector2(0.5f, 0f);
            words.sizeDelta = new Vector2(-64f, 360f);
            words.anchoredPosition = new Vector2(0f, 32f);
            var col = VoyageKit.Column(words, 12f, TextAnchor.LowerLeft);
            col.childForceExpandHeight = false;
            _faction = _kit.Label(words, 14, _kit.Light);
            _pilot = _kit.Text(words, 28, _kit.Light, TextAlignmentOptions.Left);
            var gap = VoyageKit.Node("Gap", words);
            VoyageKit.Le(gap).preferredHeight = 2f;
            _story = _kit.Text(words, 18, _kit.Light, TextAlignmentOptions.BottomLeft);
            _story.textWrappingMode = TextWrappingModes.Normal;
            _story.overflowMode = TextOverflowModes.Ellipsis;
            _story.lineSpacing = 30f;
            VoyageKit.Le(_story).preferredHeight = 200f;
        }

        void BuildVoyage()
        {
            var head = At("Head", MidX, 0f, MidWidth, 100f);
            VoyageKit.Column(head, 8f, TextAnchor.UpperLeft);
            _kicker = _kit.Label(head, 14, _kit.Sub);
            _title = _kit.Text(head, 36, _kit.Light, TextAlignmentOptions.TopLeft);
            _title.enableAutoSizing = true;
            _title.fontSizeMin = 26f;
            _title.fontSizeMax = 36f;
            VoyageKit.Le(_title).preferredHeight = 46f;
            _stats = _kit.Text(head, 15, _kit.Sub, TextAlignmentOptions.Left);

            // The live map, walked stop by stop, a 1 unit outline round it; Previous / Next stop under it.
            var figure = At("Course", MidX, FigureY, MidWidth, VoyageBriefChart.Height);
            var buttons = At("StopButtons", MidX, StopButtonsY, MidWidth, 44f);
            _stopButtons = buttons;
            _chart = new VoyageBriefChart(_board, _kit, figure, buttons);
            var edge = At("Edge", MidX, FigureY, MidWidth, VoyageBriefChart.Height);
            edge.gameObject.AddComponent<VoyageOutline>().Solid(VoyageKit.Fade(_kit.Outline, 0.8f));
            BuildFork();
        }

        // The two paths side by side, 12 apart, each its name and what it means; the open one lit.
        void BuildFork()
        {
            _fork = At("Fork", MidX, FigureY + VoyageBriefChart.Height + 2f, MidWidth, Design.y - FigureY - VoyageBriefChart.Height - 2f);
            var head = _kit.Label(_fork, 12, _kit.Sub);
            VoyageKit.At(head.rectTransform, 0f, 0f, MidWidth, 14f);
            VoyageKit.Set(head, _lines?.BriefForkHead);
            const float Gap = 12f;
            float w = (MidWidth - Gap) / 2f, top = 18f, h = Design.y - FigureY - VoyageBriefChart.Height - 2f - top;
            for (int i = 0; i < 2; i++)
            {
                int k = i;
                var rt = VoyageKit.Node("Path" + i, _fork);
                VoyageKit.At(rt, i * (w + Gap), top, w, h);
                var view = new ForkView();
                (view.Ground, view.Edge) = _kit.Box(rt, VoyageKit.Fade(_kit.Popup, 0.7f), VoyageKit.Fade(_kit.Outline, 0.8f));
                view.Ground.raycastTarget = true;
                var button = rt.gameObject.AddComponent<Button>();
                button.targetGraphic = view.Ground;
                button.onClick.AddListener(() => TakePath(k));
                view.Name = _kit.Text(rt, 18, _kit.Light, TextAlignmentOptions.TopLeft);
                VoyageKit.At(view.Name.rectTransform, 14f, 6f, w - 28f, 22f);
                view.Line = _kit.Text(rt, 12, _kit.Sub, TextAlignmentOptions.TopLeft);
                view.Line.textWrappingMode = TextWrappingModes.Normal;
                view.Line.overflowMode = TextOverflowModes.Ellipsis;
                VoyageKit.At(view.Line.rectTransform, 14f, 28f, w - 28f, h - 32f);
                _paths[i] = view;
            }
            _fork.gameObject.SetActive(false);
        }

        // A path pressed: the board opens that path's offer (the page stays the voyage).
        void TakePath(int i)
        {
            var offer = _paths[i]?.Offer;
            if (offer == null || ReferenceEquals(offer, _offer)) return;
            int index = -1;
            for (int k = 0; k < _board.Offers.Count; k++)
                if (ReferenceEquals(_board.Offers[k], offer)) index = k;
            if (index >= 0) _board.Pick(index);
        }

        void BuildDifficulty()
        {
            var head = At("DifficultyHead", RightX, 0f, RightWidth, 20f);
            var label = _kit.Label(head, 14, _kit.Sub);
            VoyageKit.Stretch(label.rectTransform);
            VoyageKit.Set(label, _lines?.BriefDifficulty);
            _recommended = _kit.Text(head, 14, _kit.Sub, TextAlignmentOptions.Right);
            VoyageKit.Stretch(_recommended.rectTransform);

            // Nine levels across 460, 6 apart, 44 tall.
            const int Count = VoyageDifficulty.Max - VoyageDifficulty.Min + 1;
            const float Gap = 6f;
            float w = (RightWidth - Gap * (Count - 1)) / Count;
            for (int d = VoyageDifficulty.Min; d <= VoyageDifficulty.Max; d++)
            {
                int i = d - VoyageDifficulty.Min;
                var rt = At("Level" + d, RightX + i * (w + Gap), 32f, w, 44f);
                var view = new DifficultyView();
                // A gauge, not a picker: the voyage sails at its recommendation, so a level takes no press.
                var (ground, line) = _kit.Box(rt, VoyageKit.Fade(_kit.Popup, 0.7f), VoyageKit.Fade(_kit.Outline, 0.8f));
                view.Ground = ground;
                view.Edge = line;
                view.Text = _kit.Text(rt, 18, _kit.Sub, TextAlignmentOptions.Center);
                VoyageKit.Stretch(view.Text.rectTransform);
                view.Text.text = d.ToString(CultureInfo.InvariantCulture);
                _difficulty.Add(view);
            }

            // Three sections under the levels (Rev 152 B), each over its three: a 2 unit bar and its name.
            var words = VoyageQuaySO.Load();
            float sw = 3f * w + 2f * Gap;
            for (int i = 0; i < 3; i++)
            {
                var rt = At("Section" + i, RightX + i * (sw + Gap), SectionsY, sw, 22f);
                var bar = VoyageKit.Node("Bar", rt);
                VoyageKit.At(bar, 0f, 0f, sw, 2f);
                var img = VoyageKit.Block(bar, _kit.Outline);
                var name = _kit.Label(rt, 12, _kit.Outline);
                VoyageKit.At(name.rectTransform, 0f, 6f, sw, 16f);
                VoyageKit.Set(name, words ? words.SectionName(i) : null);
                _sections.Add((img, name));
            }

            // What the HyperSea holds at the pick: a quiet box, its head and a line per danger, each with its diamond.
            var box = At("Meets", RightX, MeetsY, RightWidth, MeetsHeight);
            _kit.Box(box, VoyageKit.Fade(_kit.Popup, 0.62f), VoyageKit.Fade(_kit.Outline, 0.7f));
            var col = VoyageKit.Node("Rows", box);
            VoyageKit.Stretch(col);
            var v = VoyageKit.Column(col, 8f, TextAnchor.UpperLeft);
            v.padding = new RectOffset(14, 14, 12, 12);
            _meetsHead = _kit.Label(col, 12, _kit.Sub);
            for (int i = 0; i < 3; i++)
            {
                var row = VoyageKit.Node("Meet" + i, col);
                VoyageKit.Row(row, 10f, TextAnchor.UpperLeft);
                var markBox = VoyageKit.Node("Mark", row);
                var le = VoyageKit.Le(markBox);
                le.preferredWidth = le.minWidth = 10f;
                le.preferredHeight = le.minHeight = 20f;
                var dot = VoyageKit.Node("Diamond", markBox);
                dot.anchorMin = dot.anchorMax = dot.pivot = new Vector2(0.5f, 0.5f);
                dot.sizeDelta = new Vector2(10f, 10f);
                var ring = dot.gameObject.AddComponent<VoyageRing>();
                ring.Diamond = true;
                ring.raycastTarget = false;
                var t = _kit.Text(row, 15, _kit.Light, TextAlignmentOptions.TopLeft);
                t.textWrappingMode = TextWrappingModes.Normal;
                VoyageKit.Le(t).flexibleWidth = 1f;
                _meets.Add((row, ring, t));
            }
        }

        void BuildRewards()
        {
            var label = _kit.Label(At("RewardsHead", RightX, RewardsY, RightWidth, 20f), 14, _kit.Sub);
            VoyageKit.Stretch(label.rectTransform);
            VoyageKit.Set(label, _lines?.BriefRewards);
            _crystals = Reward(flower: true);
            _standing = Reward(flower: false);
            _role = Reward(flower: false);
        }

        RewardView Reward(bool flower)
        {
            int i = _rewards.Count;
            var view = new RewardView { Root = At("Reward" + i, RightX, RewardsY + 20f + RewardGap + i * (RewardRow + RewardGap), RightWidth, RewardRow) };
            view.Group = view.Root.gameObject.AddComponent<CanvasGroup>();
            view.Base = view.Root.anchoredPosition;
            // Each row stands over a 1 unit line (rgba(67,76,137,.5)).
            var foot = VoyageKit.Node("Foot", view.Root);
            VoyageKit.Foot(foot, 0f, 1f);
            VoyageKit.Block(foot, VoyageKit.Fade(_kit.Outline, 0.5f));
            var words = VoyageKit.Node("Words", view.Root);
            VoyageKit.Stretch(words);
            words.offsetMin = new Vector2(flower ? 44f + 18f : 0f, 14f);
            VoyageKit.Column(words, 6f, TextAnchor.MiddleLeft);
            view.Main = _kit.Text(words, 18, _kit.Light, TextAlignmentOptions.Left);
            view.By = _kit.Text(words, 14, _kit.Sub, TextAlignmentOptions.Left);
            if (flower)
            {
                var box = VoyageKit.Node("Element", view.Root);
                box.anchorMin = box.anchorMax = box.pivot = new Vector2(0f, 0.5f);
                box.sizeDelta = new Vector2(44f, 44f);
                box.anchoredPosition = new Vector2(0f, 7f);
                view.Flower = VoyageKit.Flower(box, Element.Charge, _kit.Light);
                VoyageKit.Stretch(view.Flower);
            }
            _rewards.Add(view);
            return view;
        }

        // The crew's mood on a forked lore's open path, under the rewards (placed by StackRewards).
        void BuildMood()
        {
            _moodBox = At("Mood", RightX, ButtonsY - 120f, RightWidth, 108f);
            _moodHead = _kit.Label(_moodBox, 12, _kit.Sub);
            VoyageKit.At(_moodHead.rectTransform, 0f, 0f, RightWidth, 14f);
            _mood = _kit.Text(_moodBox, 15, _kit.Light, TextAlignmentOptions.TopLeft);
            _mood.textWrappingMode = TextWrappingModes.Normal;
            _mood.overflowMode = TextOverflowModes.Ellipsis;
            VoyageKit.At(_mood.rectTransform, 0f, 20f, RightWidth, 88f);
            _moodBox.gameObject.SetActive(false);
        }

        void BuildButtons()
        {
            var back = At("Back", RightX, ButtonsY, 150f, 56f);
            _kit.Quiet(back, _lines?.PageBackKey, _lines?.PageBack, _board.StepBack);
            var ready = At("ReadyYourArk", RightX + 150f + 16f, ButtonsY, 274f, 56f);
            (_ready, _) = _kit.Commit(ready, _lines?.BoardSailKey, _lines?.BriefReady,
                () => _board.ShowPage(VoyageBoard.Page.Ark));
        }

        // ── Showing ──────────────────────────────────────────────────────────

        /// <summary>Show <paramref name="offer"/> at <paramref name="difficulty"/>; <paramref name="replay"/> draws the
        /// route and brings the rewards in again (the page was just opened). The window rebuilds its offers on every
        /// refresh, so a voyage is known by its name and pilot, not by the object: a refresh never restarts the drawing.</summary>
        public void Show(VoyageBoard.Offer offer, int difficulty, bool replay)
        {
            string key = offer == null ? null : offer.Title + "|" + offer.Pilot;
            bool fresh = replay || key != _offerKey;
            _offerKey = key;
            _offer = offer;
            if (offer == null) return;

            // The same giver, kind and face the quay showed for this job (Shombith, 2026-11-26: the page named another
            // pilot and an old kind): the voyage type's giver from the Codex, else the pilot who brings it.
            var info = VoyageQuay.TypeOf(offer);
            var catalog = PilotArtifactCatalogSO.Load();
            string giver = VoyageQuay.GiverName(info, offer, catalog);
            var words = VoyageQuaySO.Load();
            string typeKind = words ? words.KindOf(VoyageArchetypesSO.JobOf(offer.Key)) : null;
            string kind = string.IsNullOrEmpty(typeKind) ? offer.Kind : typeKind;
            VoyageKit.ShowCover(_portrait, VoyageQuay.GiverFace(info, offer, catalog), new Vector2(PilotWidth, Design.y), new Vector2(0.5f, 0.2f));
            VoyageKit.Set(_faction, VoyageQuay.GiverFaction(info, offer));
            VoyageKit.Set(_pilot, giver);
            VoyageKit.Set(_story, offer.Story);

            VoyageKit.Set(_kicker, string.IsNullOrEmpty(giver) ? kind
                : TemplateText.Fill(_lines?.BriefKicker, "kind", kind, "pilot", giver));
            VoyageKit.Set(_title, offer.Title);
            VoyageKit.Set(_stats, string.IsNullOrEmpty(offer.Ly) ? null
                : TemplateText.Fill(_lines?.BriefStats, "ly", offer.Ly, "minutes", offer.Minutes,
                    "stops", offer.Stops.Count.ToString(CultureInfo.InvariantCulture)));

            if (fresh) _t = 0f;
            _chart.Show(offer, giver, VoyageQuay.GiverFace(info, offer, catalog), difficulty, fresh);
            if (fresh) Animate();

            VoyageKit.Set(_recommended, string.IsNullOrEmpty(giver) ? null
                : TemplateText.Fill(_lines?.BriefRecommended, "pilot", giver,
                    "difficulty", offer.Recommended.ToString(CultureInfo.InvariantCulture)));
            for (int i = 0; i < _difficulty.Count; i++)
            {
                var view = _difficulty[i];
                int level = i + VoyageDifficulty.Min;
                bool on = level == difficulty;
                view.Ground.color = on ? _kit.Light : VoyageKit.Fade(_kit.Popup, 0.7f);
                view.Edge.enabled = !on;
                view.Text.color = on ? _kit.Popup : level <= difficulty ? _kit.Light : _kit.Sub;
            }
            ShowMeets(offer, difficulty, giver);

            _crystals.Root.gameObject.SetActive(offer.Pays);
            if (offer.Pays)
            {
                VoyageKit.Set(_crystals.Main, TemplateText.Fill(_lines?.BriefCrystals,
                    "pay", VoyageBoard.PayAt(offer, difficulty).ToString(CultureInfo.InvariantCulture),
                    "element", _board.ElementName(offer.Element)));
                VoyageKit.Set(_crystals.By, TemplateText.Fill(_lines?.BriefCrystalsBy,
                    "difficulty", difficulty.ToString(CultureInfo.InvariantCulture)));
                VoyageSeaPage.Petals(_crystals.Flower, offer.Element);
            }
            _standing.Root.gameObject.SetActive(!string.IsNullOrEmpty(offer.Faction));
            VoyageKit.Set(_standing.Main, TemplateText.Fill(_lines?.BriefStanding, "faction", offer.Faction));
            VoyageKit.Set(_standing.By, _lines?.BriefStandingBy);
            // A voyage that asks for archetypes says so on the quay and Your Ark; the old squad role stays off it.
            _role.Root.gameObject.SetActive(info == null && !string.IsNullOrEmpty(offer.Role));
            VoyageKit.Set(_role.Main, TemplateText.Fill(_lines?.BriefRole, "role", offer.Role));
            VoyageKit.Set(_role.By, null);
            StackRewards();

            _ready.interactable = offer.SetSail != null;
            ShowFork(offer);
        }

        // A forked lore: the two paths in the content's order (the card's first), the open one lit, and the crew's mood on
        // the open path (Frogma Rev 180 A). One path: the stop buttons as before.
        void ShowFork(VoyageBoard.Offer offer)
        {
            bool forked = offer.Fork != null;
            _fork.gameObject.SetActive(forked);
            _stopButtons.gameObject.SetActive(!forked);
            _moodBox.gameObject.SetActive(false);
            if (!forked) return;
            bool first = !VoyageBoard.Offer.IsForkSecond(_board.Offers, IndexOf(offer));
            _paths[0].Offer = first ? offer : offer.Fork;
            _paths[1].Offer = first ? offer.Fork : offer;
            foreach (var view in _paths)
            {
                bool on = ReferenceEquals(view.Offer, offer);
                view.Ground.color = on ? VoyageKit.Fade(_kit.Light, 0.12f) : VoyageKit.Fade(_kit.Popup, 0.7f);
                view.Edge.Solid(on ? _kit.Light : VoyageKit.Fade(_kit.Outline, 0.8f));
                VoyageKit.Set(view.Name, view.Offer.Path);
                VoyageKit.Set(view.Line, view.Offer.PathLine);
                view.Name.color = on ? _kit.Light : _kit.Sub;
            }

            // The mood list: the pilots the open path moves, by their houses.
            var path = VoyageLamplighter.PathOf(VoyageArchetypesSO.JobOf(offer.Key));
            if (path == null) return;
            CosmicShore.Core.CrewMoraleStore.PreviewConscience(path.Value, _moods);
            if (_moods.Count == 0) return;
            var parts = new List<string>(_moods.Count);
            foreach (var m in _moods)
                parts.Add(TemplateText.Fill(_lines?.BriefForkMove, "name", m.Name,
                    "delta", m.Delta > 0 ? "+" + m.Delta : m.Delta.ToString(CultureInfo.InvariantCulture)));
            VoyageKit.Set(_moodHead, _lines?.BriefForkMood);
            VoyageKit.Set(_mood, string.Join("   ", parts));
            _moodBox.gameObject.SetActive(true);
        }

        int IndexOf(VoyageBoard.Offer offer)
        {
            for (int k = 0; k < _board.Offers.Count; k++)
                if (ReferenceEquals(_board.Offers[k], offer)) return k;
            return -1;
        }

        // The rewards shown stand one under another from the top, 16 apart.
        void StackRewards()
        {
            float y = RewardsY + 20f + RewardGap;
            foreach (var r in _rewards)
            {
                if (!r.Root.gameObject.activeSelf) continue;
                VoyageKit.At(r.Root, RightX, y, RightWidth, RewardRow);
                y += RewardRow + RewardGap;
            }
        }

        // The section the pick is in lit, and what the sea holds there (Rev 152 B): every section meets the herds, Rough
        // the packs at the stop before the destination, Deadly a rival Ark as well.
        void ShowMeets(VoyageBoard.Offer offer, int difficulty, string giver)
        {
            var words = VoyageQuaySO.Load();
            int section = VoyageQuaySO.Section(difficulty);
            for (int i = 0; i < _sections.Count; i++)
            {
                var c = i == section ? _kit.Light : _kit.Outline;
                _sections[i].bar.color = c;
                _sections[i].name.color = i == section ? _kit.Light : _kit.Sub;
            }
            if (!words) return;
            VoyageKit.Set(_meetsHead, TemplateText.Fill(words.MeetsHead,
                "difficulty", difficulty.ToString(CultureInfo.InvariantCulture), "section", words.SectionName(section)));
            string packs = offer.Stops.Count >= 2 ? offer.Stops[^2].Name : offer.Place;
            string rival = _chart.Rival;
            Meet(0, words.MeetCalm, VoyageHudColors.Second);
            Meet(1, section >= 1 ? TemplateText.Fill(words.MeetPacks, "place", packs) : null, VoyageHudColors.Gold);
            Meet(2, section >= 2 && !string.IsNullOrEmpty(rival)
                ? TemplateText.Fill(words.MeetRival, "rival", rival, "place", offer.Place) : null, VoyageHudColors.Threat);
        }

        void Meet(int i, string text, Color color)
        {
            var (row, ring, t) = _meets[i];
            row.gameObject.SetActive(!string.IsNullOrEmpty(text));
            VoyageKit.Set(t, text);
            t.color = color;
            ring.Set(color, color);
        }

        public void Tick(float dt)
        {
            var room = Root.rect.size;
            if (room != _fitFor)
            {
                _fitFor = room;
                VoyageKit.Fit(_frame, Design);
            }
            if (_offer == null) return;
            float end = RewardDelay + RewardStep * _rewards.Count + RewardFade;
            if (_t < end)
            {
                _t += dt;
                Animate();
            }
            _chart.Tick();
        }

        // The rewards come in one by one.
        void Animate()
        {
            for (int i = 0; i < _rewards.Count; i++)
            {
                var view = _rewards[i];
                float a = VoyageKit.Rise((_t - RewardDelay - RewardStep * i) / RewardFade);
                view.Group.alpha = a;
                view.Root.anchoredPosition = view.Base + new Vector2(0f, -RewardLift * (1f - a));
            }
        }
    }
}
