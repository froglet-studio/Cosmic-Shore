using System;
using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using CosmicShore.Titles;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// One reward card of the reward popup (Frogma Rev 173, approved by Shombith on 2026-12-08; Docs/MENU_REDESIGN_B.md
    /// section 264.1): dealt face down with its rarity on the back, turned over with its rarity's own reveal
    /// (<see cref="RewardReveal"/>). The frame climbs with the rarity: Common a plain edge; Rare a brighter edge, an inner
    /// line and corner ticks; Epic a light edge and rings behind the art; Legendary the brightest edge, rays, a crest of
    /// four pips and a second frame. Higher rarity is a taller card.
    ///
    /// <para>Built in code with the Voyage window's kit (<see cref="VoyageKit"/>) by <see cref="RewardCardsModal"/>; every
    /// colour is one of the kit's (the worn colour set's), never a literal. The card is a button: a press or Submit
    /// turns it.</para>
    /// </summary>
    public class RewardCardView : MonoBehaviour, ISelectHandler, IDeselectHandler
    {
        // The board's measures for one card (r173_reward_cards.py).
        const float TextFoot = 24f, TextSide = 26f, InfoH = 168f;
        static readonly float[] NameSize = { 24f, 25f, 27f, 30f };
        static readonly float[] ArtBox = { 140f, 156f, 172f, 188f };
        static readonly float[] GroundTint = { 0.12f, 0.24f, 0.42f, 0.62f };
        static readonly float[] GlowAlpha = { 0f, 0.16f, 0.24f, 0.32f };
        // A title reward is the player's own title card (Frogma Rev 190: 350 x 535 on the board, the card's 0.654 shape),
        // its rarity line and name under it.
        const float TitleCardH = 459f, TitleWordsGap = 12f;

        VoyageKit _kit;
        RewardCardsSO _words;
        RewardCard _card;
        float _h;

        RectTransform _motion, _back, _front, _sheen, _rays, _burst1, _burst2;
        Image _charge;
        RewardLineArt _trace, _raysArt, _burst1Art, _burst2Art;
        readonly List<Image> _crest = new();
        CanvasGroup _group;
        Image _focus;
        Button _button;

        float _startedAt = -1f;

        /// <summary>Raised once, when the card starts turning.</summary>
        public event Action Turned;

        public RewardTier Tier => _card != null ? _card.Tier : RewardTier.Common;

        /// <summary>True when the card is a title (<see cref="RewardCard.TitleKey"/>): the player's own title card.</summary>
        public bool IsTitle => !string.IsNullOrEmpty(_card?.TitleKey);
        public bool IsUp => _startedAt >= 0f;
        public Button Button => _button;

        /// <summary>Seconds since the card started turning; below 0 while face down.</summary>
        public float RevealTime => _startedAt < 0f ? -1f : Time.unscaledTime - _startedAt;

        public bool IsRevealing => IsUp && RevealTime < RewardReveal.Duration(Tier);

        /// <summary>Builds the card under <paramref name="parent"/>, <see cref="RewardReveal.CardWidth"/> wide and its
        /// rarity's height, standing on its foot.</summary>
        public static RewardCardView Create(Transform parent, VoyageKit kit, RewardCardsSO words, RewardCard card)
        {
            var root = VoyageKit.Node("Card", parent);
            var view = root.gameObject.AddComponent<RewardCardView>();
            view.Build(root, kit, words, card);
            return view;
        }

        /// <summary>Starts the card's reveal; nothing when it is already up.</summary>
        public void Turn()
        {
            if (IsUp) return;
            _startedAt = Time.unscaledTime;
            Turned?.Invoke();
            Apply(RewardReveal.Sample(Tier, 0f));
        }

        /// <summary>The card's opacity while a Legendary dims the others.</summary>
        public void SetDim(float alpha) => _group.alpha = alpha;

        void Update()
        {
            if (!IsUp) return;
            float t = RevealTime;
            if (t > RewardReveal.Duration(Tier) + 0.5f) return; // at rest; the last frame already drew Rest
            Apply(RewardReveal.Sample(Tier, t));
        }

        public void OnSelect(BaseEventData eventData) => _focus.enabled = true;
        public void OnDeselect(BaseEventData eventData) => _focus.enabled = false;

        // ── Building ───────────────────────────────────────────────────────

        void Build(RectTransform root, VoyageKit kit, RewardCardsSO words, RewardCard card)
        {
            _kit = kit;
            _words = words;
            _card = card ?? new RewardCard();
            int r = (int)Tier;
            _h = IsTitle ? TitleCardH : RewardReveal.CardHeight(Tier);
            root.sizeDelta = new Vector2(RewardReveal.CardWidth, _h);
            VoyageKit.Le(root).preferredWidth = RewardReveal.CardWidth;
            VoyageKit.Le(root).preferredHeight = _h;
            _group = root.gameObject.AddComponent<CanvasGroup>();

            // The press: the whole card, clear.
            var hit = VoyageKit.Block(root, VoyageKit.Clear, hit: true);
            _button = root.gameObject.AddComponent<Button>();
            _button.targetGraphic = hit;
            _button.transition = Selectable.Transition.None;
            _button.onClick.AddListener(Turn);

            // The focus mark: one thin line in the selection colour under the card.
            var focus = VoyageKit.Node("Focus", root);
            focus.anchorMin = new Vector2(0f, 0f);
            focus.anchorMax = new Vector2(1f, 0f);
            focus.pivot = new Vector2(0.5f, 1f);
            focus.sizeDelta = new Vector2(0f, 2f);
            focus.anchoredPosition = new Vector2(0f, -16f);
            _focus = VoyageKit.Block(focus, _kit.Cyan);
            _focus.enabled = false;

            _motion = VoyageKit.Node("Motion", root);
            VoyageKit.Stretch(_motion);

            // Behind the faces: the Legendary's rays, then the bursts.
            if (Tier == RewardTier.Legendary)
            {
                _rays = Centred("Rays", 900f);
                _raysArt = Lines(_rays, RewardLineArt.Shape.Rays, 1f, VoyageKit.Fade(_kit.Light, 0.45f));
                _raysArt.Count = 24;
                _raysArt.Inner = 200f / 450f;
            }
            if (r >= 2)
            {
                _burst1 = Centred("Burst", 520f);
                _burst1Art = Lines(_burst1, RewardLineArt.Shape.Ring, 2f, _kit.Light);
            }
            if (Tier == RewardTier.Legendary)
            {
                _burst2 = Centred("Burst2", 520f);
                _burst2Art = Lines(_burst2, RewardLineArt.Shape.Ring, 2f, _kit.Light);
            }

            _back = VoyageKit.Node("Back", _motion);
            VoyageKit.Stretch(_back);
            BuildBack(_back, r);

            _front = VoyageKit.Node("Face", _motion);
            VoyageKit.Stretch(_front);
            BuildFace(_front, r);

            if (r >= 2)
            {
                var trace = VoyageKit.Node("Trace", _motion);
                VoyageKit.Stretch(trace);
                trace.offsetMin = new Vector2(-3f, -3f);
                trace.offsetMax = new Vector2(3f, 3f);
                _trace = Lines(trace, RewardLineArt.Shape.Trace, 2.5f, _kit.Light);
                _trace.Progress = 0f;
            }

            Apply(RewardReveal.FaceDown);
        }

        RectTransform Centred(string name, float size)
        {
            var rt = VoyageKit.Node(name, _motion);
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f);
            rt.sizeDelta = new Vector2(size, size);
            rt.anchoredPosition = Vector2.zero;
            return rt;
        }

        static RewardLineArt Lines(RectTransform rt, RewardLineArt.Shape shape, float width, Color color)
        {
            var art = rt.gameObject.AddComponent<RewardLineArt>();
            art.Kind = shape;
            art.Width = width;
            art.color = color;
            return art;
        }

        Color Edge(int r) => r switch { 0 => _kit.Outline, 1 => _kit.Sub, 2 => VoyageKit.Fade(_kit.Light, 0.8f), _ => _kit.Light };

        Color Inner(int r) => r switch { 1 => _kit.Outline, 2 => _kit.Sub, 3 => VoyageKit.Fade(_kit.Light, 0.6f), _ => VoyageKit.Clear };

        // The cut-corner frame: a ground under a mask of the card's shape (so the art and the sheen keep inside it), the
        // edge over it, the inner line, and on a Legendary the second frame outside.
        RectTransform Shell(RectTransform face, int r, float tint)
        {
            if (r == 3)
            {
                var outer = VoyageKit.Node("SecondFrame", face);
                VoyageKit.Stretch(outer);
                outer.offsetMin = new Vector2(-9f, -9f);
                outer.offsetMax = new Vector2(9f, 9f);
                VoyageKit.Sliced(outer, _kit.Style.Sliver10Line, VoyageKit.Fade(_kit.Sub, 0.8f));
            }

            var plate = VoyageKit.Node("Plate", face);
            VoyageKit.Stretch(plate);
            VoyageKit.Sliced(plate, _kit.Style.Sliver10Fill, _kit.Popup);
            plate.gameObject.AddComponent<Mask>().showMaskGraphic = true;
            var ground = VoyageKit.Node("Ground", plate);
            VoyageKit.Stretch(ground);
            var g = ground.gameObject.AddComponent<VoyageGradient>();
            g.raycastTarget = false;
            g.Set(Color.Lerp(_kit.Popup, _kit.Outline, tint), Color.Lerp(_kit.Popup, _kit.Outline, tint * 0.35f), _kit.Popup, 0.45f);

            var edge = VoyageKit.Node("Edge", face);
            VoyageKit.Stretch(edge);
            VoyageKit.Sliced(edge, _kit.Style.Sliver10Line, Edge(r));
            if (r >= 1)
            {
                var inner = VoyageKit.Node("InnerLine", face);
                VoyageKit.Stretch(inner);
                inner.offsetMin = new Vector2(7f, 7f);
                inner.offsetMax = new Vector2(-7f, -7f);
                VoyageKit.Sliced(inner, _kit.Style.Sliver10Line, Inner(r));
            }
            if (r == 1)
            {
                Tick(face, new Vector2(1f, 1f));
                Tick(face, new Vector2(0f, 0f));
            }
            return plate;
        }

        // A corner tick (Rare): two short lines meeting 14 units in from the corner.
        void Tick(RectTransform face, Vector2 corner)
        {
            float sx = corner.x > 0.5f ? -1f : 1f, sy = corner.y > 0.5f ? -1f : 1f;
            for (int i = 0; i < 2; i++)
            {
                var line = VoyageKit.Node("Tick", face);
                line.anchorMin = line.anchorMax = corner;
                line.pivot = new Vector2(corner.x, corner.y);
                line.sizeDelta = i == 0 ? new Vector2(12f, 1.5f) : new Vector2(1.5f, 12f);
                line.anchoredPosition = new Vector2(14f * sx, 14f * sy);
                VoyageKit.Block(line, _kit.Sub);
            }
        }

        void BuildBack(RectTransform back, int r)
        {
            Shell(back, r, 0.25f);
            if (r == 2)
            {
                var charge = VoyageKit.Node("Charge", back);
                VoyageKit.Stretch(charge);
                _charge = VoyageKit.Sliced(charge, _kit.Style.Sliver10Line, VoyageKit.Fade(_kit.Light, 0f));
            }
            var mid = VoyageKit.Node("Mark", back);
            VoyageKit.Stretch(mid);
            VoyageKit.Column(mid, 24f, TextAnchor.MiddleCenter);
            float d = 56f + 6f * r;
            var holder = VoyageKit.Node("DiamondRoom", mid);
            var le = VoyageKit.Le(holder);
            le.preferredWidth = le.minWidth = d * 1.42f;
            le.preferredHeight = le.minHeight = d * 1.42f;
            var diamond = VoyageKit.Node("Diamond", holder);
            diamond.anchorMin = diamond.anchorMax = diamond.pivot = new Vector2(0.5f, 0.5f);
            diamond.sizeDelta = new Vector2(d, d);
            diamond.localRotation = Quaternion.Euler(0f, 0f, 45f);
            var line = diamond.gameObject.AddComponent<VoyageOutline>();
            line.Width = 1.5f;
            line.Solid(Edge(r));
            Pips(mid, r, 9f, 6f, null);
            var word = _kit.Label(mid, 14, _kit.Sub, TextAlignmentOptions.Center);
            VoyageKit.Set(word, _words ? _words.RarityName(Tier) : null);
        }

        void BuildFace(RectTransform front, int r)
        {
            if (IsTitle)
            {
                BuildTitleFace(front, r);
                return;
            }
            var plate = Shell(front, r, GroundTint[r]);
            float a = _h - InfoH;

            var artArea = VoyageKit.Node("ArtArea", plate);
            VoyageKit.At(artArea, 0f, 0f, RewardReveal.CardWidth, a);
            if (GlowAlpha[r] > 0f)
            {
                var glow = VoyageKit.Node("Glow", artArea);
                VoyageKit.Stretch(glow);
                VoyageKit.Glow(glow, VoyageKit.Fade(_kit.Sub, GlowAlpha[r] * 2f));
            }
            float cy = a * 0.5f + 8f;
            if (r == 3)
            {
                var rays = VoyageKit.Node("Rays", artArea);
                rays.anchorMin = rays.anchorMax = new Vector2(0.5f, 1f);
                rays.pivot = new Vector2(0.5f, 0.5f);
                rays.sizeDelta = new Vector2(352f, 352f);
                rays.anchoredPosition = new Vector2(0f, -cy);
                var art = Lines(rays, RewardLineArt.Shape.Rays, 1f, VoyageKit.Fade(_kit.Light, 0.4f));
                art.Inner = 128f / 176f;
            }
            if (r >= 2)
            {
                foreach (var (dia, alpha) in new[] { (192f, 0.32f), (236f, 0.2f) })
                {
                    var ring = VoyageKit.Node("Ring", artArea);
                    ring.anchorMin = ring.anchorMax = new Vector2(0.5f, 1f);
                    ring.pivot = new Vector2(0.5f, 0.5f);
                    ring.sizeDelta = new Vector2(dia, dia);
                    ring.anchoredPosition = new Vector2(0f, -cy);
                    Lines(ring, RewardLineArt.Shape.Ring, 1f, VoyageKit.Fade(_kit.Light, alpha));
                }
            }

            if (_card.Fit == RewardArtFit.Cover)
            {
                var box = VoyageKit.Node("Portrait", artArea);
                VoyageKit.Stretch(box);
                var pic = VoyageKit.CoverBox(box);
                box.GetComponent<RectMask2D>().softness = new Vector2Int(0, 60);
                VoyageKit.FillCover(pic, _card.Art, new Vector2(RewardReveal.CardWidth, a), VoyageKit.FaceFocus);
            }
            else
            {
                var pic = VoyageKit.Node("Art", artArea);
                pic.anchorMin = pic.anchorMax = new Vector2(0.5f, 1f);
                pic.pivot = new Vector2(0.5f, 0.5f);
                pic.sizeDelta = new Vector2(ArtBox[r], ArtBox[r]);
                pic.anchoredPosition = new Vector2(0f, -cy);
                VoyageKit.Show(VoyageKit.Picture(pic), _card.Art);
            }

            if (r == 3)
            {
                var crest = VoyageKit.Node("Crest", artArea);
                VoyageKit.Top(crest, 16f, 12f);
                VoyageKit.Row(crest, 10f, TextAnchor.MiddleCenter);
                Pips(crest, 3, 12f, 10f, _crest);
            }

            // The sheen (Rare): one soft band crossing the face, inside the card's shape.
            if (r == 1)
            {
                _sheen = VoyageKit.Node("Sheen", plate);
                _sheen.anchorMin = new Vector2(0f, 0f);
                _sheen.anchorMax = new Vector2(0f, 1f);
                _sheen.pivot = new Vector2(0f, 0.5f);
                _sheen.sizeDelta = new Vector2(90f, _h * 0.4f);
                _sheen.localRotation = Quaternion.Euler(0f, 0f, -18f);
                VoyageKit.Band(_sheen, VoyageKit.Fade(_kit.Light, 0.35f), 0.5f);
                _sheen.gameObject.SetActive(false);
            }

            var info = VoyageKit.Node("Words", front);
            info.anchorMin = new Vector2(0f, 0f);
            info.anchorMax = new Vector2(1f, 0f);
            info.pivot = new Vector2(0.5f, 0f);
            info.sizeDelta = new Vector2(-2f * TextSide, InfoH - TextFoot);
            info.anchoredPosition = new Vector2(0f, TextFoot);
            var col = VoyageKit.Column(info, 7f, TextAnchor.LowerLeft);
            col.childForceExpandHeight = false;
            var kind = _kit.Label(info, 12, _kit.Sub);
            string join = _words ? _words.KindJoin : null;
            VoyageKit.Set(kind, string.IsNullOrEmpty(_card.Amount) ? _card.Kind
                : string.IsNullOrEmpty(_card.Kind) ? _card.Amount : _card.Kind + join + _card.Amount);
            var name = _kit.Text(info, NameSize[r], _kit.Light, TextAlignmentOptions.Left);
            VoyageKit.Set(name, _card.Name);
            var line = _kit.Text(info, 14, _kit.Sub, TextAlignmentOptions.Left);
            VoyageKit.Set(line, _card.Line);
            var tierRow = VoyageKit.Node("Rarity", info);
            VoyageKit.Row(tierRow, 12f, TextAnchor.MiddleLeft);
            Pips(tierRow, r, 9f, 6f, null);
            var word = _kit.Label(tierRow, 12, r > 0 ? _kit.Light : _kit.Sub);
            VoyageKit.Set(word, _words ? _words.RarityName(Tier) : null);
        }

        // The title reward (Frogma Rev 190): the player's own title card wearing the title, which frames itself; under it
        // the rarity's pips and line ("Common · Gift title") and the title's name, from the title catalog.
        void BuildTitleFace(RectTransform front, int r)
        {
            TryTitle(_card.TitleKey, out var title);
            var mount = VoyageKit.Node("TitleCard", front);
            VoyageKit.Stretch(mount);
            var view = mount.gameObject.AddComponent<TitleCardView>();
            var profile = PlayerDataService.Instance ? PlayerDataService.Instance.CurrentProfile : null;
            var picks = profile?.Identity?.Display?.Clone() ?? new ProfileDisplay();
            picks.Banner = _card.TitleKey;
            var data = TitleCardData.ForLocalPlayer(picks);
            view.Show(in data);

            var catalog = TitleCatalogSO.Load();
            var words = catalog ? catalog.Describe(title) : default;
            var under = VoyageKit.Node("Words", front);
            under.anchorMin = new Vector2(0f, 0f);
            under.anchorMax = new Vector2(1f, 0f);
            under.pivot = new Vector2(0.5f, 1f);
            under.sizeDelta = new Vector2(120f, 70f);
            under.anchoredPosition = new Vector2(0f, -TitleWordsGap);
            var col = VoyageKit.Column(under, 6f, TextAnchor.UpperCenter);
            col.childForceExpandHeight = false;
            var tierRow = VoyageKit.Node("Rarity", under);
            VoyageKit.Row(tierRow, 12f, TextAnchor.MiddleCenter);
            Pips(tierRow, (int)title.Rarity, 9f, 6f, null);
            var kind = _kit.Label(tierRow, 14, _kit.Sub);
            string join = _words ? _words.KindJoin : null;
            string rarity = !string.IsNullOrEmpty(words.RarityName) ? words.RarityName : _words ? _words.RarityName(Tier) : null;
            VoyageKit.Set(kind, string.IsNullOrEmpty(_card.Kind) ? rarity
                : string.IsNullOrEmpty(rarity) ? _card.Kind : rarity + join + _card.Kind);
            var name = _kit.Text(under, NameSize[3], _kit.Light, TextAlignmentOptions.Center);
            VoyageKit.Set(name, !string.IsNullOrEmpty(_card.Name) ? _card.Name : words.Name);
        }

        /// <summary>The title a title reward shows: as held, or a gift title at its fixed rarity before it is held.</summary>
        static bool TryTitle(string key, out TitleRef title)
        {
            title = TitleDataService.Held(key);
            if (!title.IsEmpty) return true;
            var catalog = TitleCatalogSO.Load();
            if (catalog && catalog.TryGetGift(key, out var gift))
            {
                title = new TitleRef(gift.Key, gift.Rarity);
                return true;
            }
            title = new TitleRef(key, TitleRarity.Common);
            return false;
        }

        // Four small diamonds, the first r + 1 filled (the rarity's pips).
        void Pips(RectTransform parent, int r, float size, float gap, List<Image> keep)
        {
            var row = VoyageKit.Node("Pips", parent);
            VoyageKit.Row(row, gap + size * 0.42f, TextAnchor.MiddleCenter);
            for (int k = 0; k < 4; k++)
            {
                var room = VoyageKit.Node("Pip", row);
                var le = VoyageKit.Le(room);
                le.preferredWidth = le.minWidth = size * 1.42f;
                le.preferredHeight = le.minHeight = size * 1.42f;
                var pip = VoyageKit.Node("Diamond", room);
                pip.anchorMin = pip.anchorMax = pip.pivot = new Vector2(0.5f, 0.5f);
                pip.sizeDelta = new Vector2(size, size);
                pip.localRotation = Quaternion.Euler(0f, 0f, 45f);
                if (k <= r)
                {
                    var img = VoyageKit.Block(pip, _kit.Light);
                    keep?.Add(img);
                }
                else
                {
                    var o = pip.gameObject.AddComponent<VoyageOutline>();
                    o.Width = 1.5f;
                    o.Solid(_kit.Outline);
                }
            }
        }

        // ── Drawing a moment ───────────────────────────────────────────────

        void Apply(RevealPose p)
        {
            _motion.anchoredPosition = new Vector2(p.ShakeX, p.Lift);
            _motion.localScale = new Vector3(p.Scale, p.Scale, 1f);
            _motion.localRotation = Quaternion.Euler(0f, 0f, -p.ShakeAngle);

            _back.gameObject.SetActive(p.BackTurn < 1f);
            _back.localRotation = Quaternion.Euler(0f, 90f * p.BackTurn, 0f);
            _front.gameObject.SetActive(p.FrontTurn > 0f);
            _front.localRotation = Quaternion.Euler(0f, -90f * (1f - p.FrontTurn), 0f);

            if (_charge) _charge.color = VoyageKit.Fade(_kit.Light, 0.9f * p.Charge);

            if (_sheen)
            {
                _sheen.gameObject.SetActive(p.Sheen >= 0f);
                if (p.Sheen >= 0f) _sheen.anchoredPosition = new Vector2(Mathf.Lerp(-144f, 234f, VoyageKit.Bezier(0.42f, 0f, 0.58f, 1f, p.Sheen)), 0f);
            }

            Burst(_burst1, _burst1Art, p.Burst1);
            Burst(_burst2, _burst2Art, p.Burst2);

            if (_trace)
            {
                _trace.SetProgress(p.Trace);
                _trace.color = VoyageKit.Fade(_kit.Light, p.TraceAlpha);
            }

            if (_rays)
            {
                _rays.gameObject.SetActive(p.Rays > 0f);
                _rays.localRotation = Quaternion.Euler(0f, 0f, -p.RaysTurn);
                _rays.localScale = new Vector3(p.RaysScale, p.RaysScale, 1f);
                _raysArt.color = VoyageKit.Fade(_kit.Light, 0.45f * p.Rays);
            }

            for (int k = 0; k < _crest.Count; k++)
            {
                float lit = Mathf.Clamp01(p.Pips - k);
                _crest[k].color = VoyageKit.Fade(_kit.Light, Mathf.Lerp(0.1f, 1f, lit));
                float s = Mathf.Lerp(0.3f, 1f, VoyageKit.Pop(lit));
                _crest[k].rectTransform.localScale = new Vector3(s, s, 1f);
            }
        }

        // A ring thrown outward: from 0.55 to 1.9 of its size, brightest at 10 %, gone at the end.
        void Burst(RectTransform rt, RewardLineArt art, float k)
        {
            if (!rt) return;
            rt.gameObject.SetActive(k >= 0f);
            if (k < 0f) return;
            float e = VoyageKit.Rise(k);
            float s = Mathf.Lerp(0.55f, 1.9f, e);
            rt.localScale = new Vector3(s, s, 1f);
            float alpha = k < 0.1f ? 0.9f * k / 0.1f : Mathf.Lerp(0.9f, 0f, (k - 0.1f) / 0.9f);
            art.color = VoyageKit.Fade(_kit.Light, alpha);
        }
    }
}
