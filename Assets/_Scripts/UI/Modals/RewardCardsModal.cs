using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The REWARD popup, the Cards (Frogma Rev 169 C, picked by Shombith on 2026-12-08; its cards Rev 173, approved the
    /// same day; Docs/MENU_REDESIGN_B.md section 264, spec Docs/UI/specs/rev173-reward-cards.md). Over the menu: the
    /// deal's header ("Skim Race · First place", "Rewards"), up to four cards dealt face down with their rarity on the
    /// back, turned one by one (Turn, or a press on a card) or all at once (Turn all), each with its rarity's reveal
    /// (<see cref="RewardCardView"/>, <see cref="RewardReveal"/>). Once every card is up, Continue closes it.
    ///
    /// <para>It only shows: whatever grants the rewards grants them itself (Shombith, 2026-12-08: "Auto granted on close or
    /// continue"). Deals come through <see cref="RewardCardsQueue"/>; <see cref="ScreenSwitcher"/> opens the popup when
    /// the menu is at rest. Built in code with the Voyage window's kit (<see cref="VoyageKit"/>), as the What's new
    /// window is; every word is a <see cref="RewardCardsSO"/> field.</para>
    /// </summary>
    public class RewardCardsModal : ModalWindowManager
    {
        // The board's measures (Rev 169 C / Rev 173, at 1920 x 1080).
        static readonly Vector2 Design = new(1920f, 1080f);
        const float HeadTop = 118f, CardsTop = 250f, CardsH = 530f, CardGap = 48f, CountTop = 820f;
        const float Pad = 64f, FootY = 40f, ButtonH = 56f;
        // A deal with its own button (Rev 190): Later and the deal's button, centred under the card.
        const float GoFootY = 94f, LaterW = 220f, GoW = 300f, GoGap = 20f, TitleSize = 40f, HeadlineSize = 60f;

        VoyageKit _kit;
        RewardCardsSO _words;
        bool _built;

        RectTransform _frame, _cards;
        TMP_Text _kicker, _title, _sub, _count;
        Button _turn, _turnAll, _continue, _go, _later;
        RectTransform _goFoot;
        RewardDeal _deal;
        readonly List<RewardCardView> _views = new();
        RewardCardView _legendary;

        /// <summary>The kit and the words the popup is built with. Called by <see cref="ScreenSwitcher"/> before the
        /// window's first frame.</summary>
        public void Setup(VoyageKit kit, RewardCardsSO words)
        {
            _kit = kit;
            _words = words;
        }

        protected override void Start()
        {
            base.Start();
            Build();
        }

        void OnRectTransformDimensionsChange()
        {
            if (_frame) VoyageKit.Fit(_frame, Design);
        }

        /// <summary>Deals <paramref name="deal"/> face down and opens the popup.</summary>
        public void Show(RewardDeal deal)
        {
            if (deal == null || deal.Cards.Count == 0) return;
            Build();
            if (!_built) return;
            VoyageKit.Fit(_frame, Design);
            Deal(deal);
            ModalWindowIn();
            Select(Shown() < _views.Count ? _turn : HasGo ? _go : _continue);
        }

        // ── Building ───────────────────────────────────────────────────────

        void Build()
        {
            if (_built || _kit == null || !_words) return;
            _built = true;
            var root = (RectTransform)transform;

            // The dim over the menu: lighter at the middle, as the board's radial scrim; it takes the presses behind.
            var dim = VoyageKit.Node("Dim", root);
            VoyageKit.Stretch(dim);
            VoyageKit.Block(dim, VoyageKit.Fade(_kit.Popup, 0.9f), hit: true);
            var lift = VoyageKit.Node("Lift", dim);
            VoyageKit.Stretch(lift);
            VoyageKit.Glow(lift, VoyageKit.Fade(_kit.Outline, 0.5f));

            _frame = VoyageKit.Node("Frame", root);
            VoyageKit.Fit(_frame, Design);

            var head = VoyageKit.Node("Header", _frame);
            VoyageKit.At(head, 0f, HeadTop, Design.x, 150f);
            VoyageKit.Column(head, 8f, TextAnchor.UpperCenter);
            _kicker = _kit.Label(head, 14, _kit.Sub, TextAlignmentOptions.Center);
            _title = _kit.Text(head, TitleSize, _kit.Light, TextAlignmentOptions.Center);
            _sub = _kit.Text(head, 18, _kit.Sub, TextAlignmentOptions.Center);

            _cards = VoyageKit.Node("Cards", _frame);
            VoyageKit.At(_cards, 0f, CardsTop, Design.x, CardsH);
            var row = VoyageKit.Row(_cards, CardGap, TextAnchor.LowerCenter);
            row.childControlWidth = row.childControlHeight = true;

            var count = VoyageKit.Node("Count", _frame);
            VoyageKit.At(count, 0f, CountTop, Design.x, 24f);
            _count = _kit.Label(count, 14, _kit.Sub, TextAlignmentOptions.Center);
            VoyageKit.Stretch(_count.rectTransform);

            var foot = VoyageKit.Node("Buttons", _frame);
            foot.anchorMin = foot.anchorMax = foot.pivot = new Vector2(1f, 0f);
            foot.sizeDelta = new Vector2(480f, ButtonH);
            foot.anchoredPosition = new Vector2(-Pad, FootY);
            _turnAll = _kit.Quiet(Slot(foot, "TurnAll", 0f, 240f), _words.TurnAllKey, _words.TurnAllLabel, TurnAll);
            _turn = _kit.Quiet(Slot(foot, "Turn", 1f, 220f), _words.TurnKey, _words.TurnLabel, TurnNext);
            (_continue, _) = _kit.Cta(Slot(foot, "Continue", 1f, 260f), _words.ContinueKey, _words.ContinueLabel, ModalWindowOut);
        }

        // The deal's own buttons (Frogma Rev 190: Later, Wear it), built per deal because their words are the deal's.
        void BuildGoFoot(RewardDeal deal)
        {
            if (_goFoot) Destroy(_goFoot.gameObject);
            _goFoot = null;
            _go = _later = null;
            if (deal.GoTo == RewardDealGoTo.None) return;

            _goFoot = VoyageKit.Node("GoButtons", _frame);
            _goFoot.anchorMin = _goFoot.anchorMax = _goFoot.pivot = new Vector2(0.5f, 0f);
            _goFoot.sizeDelta = new Vector2(LaterW + GoGap + GoW, ButtonH);
            _goFoot.anchoredPosition = new Vector2(0f, GoFootY);
            _later = _kit.Quiet(Slot(_goFoot, "Later", 0f, LaterW), deal.LaterKey, deal.LaterLabel, ModalWindowOut);
            var goTo = deal.GoTo;
            (_go, _) = _kit.Cta(Slot(_goFoot, "Go", 1f, GoW), deal.GoKey, deal.GoLabel, () =>
            {
                ModalWindowOut();
                if (Switcher) Switcher.GoFromReward(goTo);
            });
        }

        bool HasGo => _go && _deal != null && _deal.GoTo != RewardDealGoTo.None;

        static RectTransform Slot(RectTransform foot, string name, float side, float width)
        {
            var rt = VoyageKit.Node(name, foot);
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(side, 0.5f);
            rt.sizeDelta = new Vector2(width, ButtonH);
            rt.anchoredPosition = Vector2.zero;
            return rt;
        }

        void Deal(RewardDeal deal)
        {
            foreach (var v in _views)
                if (v) Destroy(v.gameObject);
            _views.Clear();
            _legendary = null;
            _deal = deal;

            VoyageKit.Set(_kicker, Header(deal));
            bool headline = !string.IsNullOrEmpty(deal.Headline);
            _title.fontSize = headline ? HeadlineSize : TitleSize;
            VoyageKit.Set(_title, headline ? deal.Headline : _words.Title);
            VoyageKit.Set(_sub, deal.Subline);
            BuildGoFoot(deal);

            int n = Mathf.Min(deal.Cards.Count, RewardCardsQueue.MaxCards);
            for (int i = 0; i < n; i++)
            {
                var view = RewardCardView.Create(_cards, _kit, _words, deal.Cards[i]);
                view.Turned += Redraw;
                _views.Add(view);
                if (view.Tier == RewardTier.Legendary && !_legendary) _legendary = view;
            }
            // A title reward is dealt face up: the player's card is the reward (Rev 190).
            foreach (var v in _views)
                if (v.IsTitle) v.Turn();
            LayoutRebuilder.ForceRebuildLayoutImmediate(_cards);
            Redraw();
        }

        string Header(RewardDeal deal)
        {
            bool k = !string.IsNullOrEmpty(deal.Kicker), r = !string.IsNullOrEmpty(deal.Result);
            return k && r ? deal.Kicker + _words.HeaderJoin + deal.Result : k ? deal.Kicker : r ? deal.Result : null;
        }

        // ── Turning ────────────────────────────────────────────────────────

        void TurnNext()
        {
            foreach (var v in _views)
                if (!v.IsUp)
                {
                    v.Turn();
                    return;
                }
        }

        void TurnAll()
        {
            foreach (var v in _views) v.Turn();
        }

        int Shown()
        {
            int n = 0;
            foreach (var v in _views) if (v.IsUp) n++;
            return n;
        }

        protected override void Update()
        {
            base.Update();
            if (!_built) return;
            // X turns every card still face down (the board's keycap on Turn all).
            if (IsOpen && _turnAll.gameObject.activeSelf && !ModePreviewWindow.AnyHasFocus
                && Gamepad.current != null && Gamepad.current.buttonWest.wasPressedThisFrame)
                TurnAll();
            // A Legendary turning dims the others.
            float dim = _legendary ? RewardReveal.DimOthers(_legendary.RevealTime) : 1f;
            foreach (var v in _views) v.SetDim(v == _legendary ? 1f : dim);
        }

        void Redraw()
        {
            if (!_built) return;
            int shown = Shown(), total = _views.Count;
            // One card needs no count ("1 of 1 turned" says nothing).
            VoyageKit.Set(_count, total > 1
                ? TemplateText.Fill(_words.CountLine, "shown", shown.ToString(), "total", total.ToString()) : null);
            bool more = shown < total;
            bool wasOnTurn = EventSystem.current && (EventSystem.current.currentSelectedGameObject == _turn.gameObject
                                                     || EventSystem.current.currentSelectedGameObject == _turnAll.gameObject);
            _turn.gameObject.SetActive(more);
            _turnAll.gameObject.SetActive(more);
            _continue.gameObject.SetActive(!more && !HasGo);
            if (_goFoot) _goFoot.gameObject.SetActive(!more);
            Navigate();
            if (!more && (wasOnTurn || HasGo)) Select(HasGo ? _go : _continue);
        }

        // The pad: left and right along the cards, down from a card to the buttons, up from the buttons to the first
        // card still face down (or the first card).
        void Navigate()
        {
            Selectable firstButton = HasGo && _goFoot.gameObject.activeSelf ? _go
                : _continue.gameObject.activeSelf ? _continue : _turnAll;
            RewardCardView up = null;
            foreach (var v in _views)
                if (!v.IsUp) { up = v; break; }
            var upTarget = (up ? up : _views.Count > 0 ? _views[0] : null)?.Button;

            for (int i = 0; i < _views.Count; i++)
            {
                var nav = new Navigation { mode = Navigation.Mode.Explicit };
                nav.selectOnLeft = i > 0 ? _views[i - 1].Button : null;
                nav.selectOnRight = i < _views.Count - 1 ? _views[i + 1].Button : null;
                nav.selectOnDown = firstButton;
                _views[i].Button.navigation = nav;
            }
            _turnAll.navigation = new Navigation { mode = Navigation.Mode.Explicit, selectOnRight = _turn, selectOnUp = upTarget };
            _turn.navigation = new Navigation { mode = Navigation.Mode.Explicit, selectOnLeft = _turnAll, selectOnUp = upTarget };
            _continue.navigation = new Navigation { mode = Navigation.Mode.Explicit, selectOnUp = upTarget };
            if (HasGo)
            {
                _go.navigation = new Navigation { mode = Navigation.Mode.Explicit, selectOnLeft = _later, selectOnUp = upTarget };
                _later.navigation = new Navigation { mode = Navigation.Mode.Explicit, selectOnRight = _go, selectOnUp = upTarget };
            }
        }

        static void Select(Selectable s)
        {
            if (s && s.gameObject.activeInHierarchy && EventSystem.current)
                EventSystem.current.SetSelectedGameObject(s.gameObject);
        }
    }
}
