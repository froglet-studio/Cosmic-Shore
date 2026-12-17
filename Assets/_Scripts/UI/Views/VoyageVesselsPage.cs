using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// Vessels, what flies a seat (Frogma v2 Rev 149 Vessels: Rev 148 B "Cards and detail", picked and approved by
    /// Shombith 2026-11-29; Docs/MENU_REDESIGN_B.md section 241). It opens over Your Ark when a seat's hull is pressed:
    /// <list type="bullet">
    /// <item>the seat and the voyage over "Choose the vessel"; top right, the archetype the seat is asked for (a press, or
    /// Y, opens Every archetype);</item>
    /// <item>tabs Meets the ask, All, then the three roles (LB / RB);</item>
    /// <item>every vessel a card, four to a row: its hangar picture, the met ring (full when its primary is the ask, half
    /// when its secondary or tertiary is), its name and archetypes; owned first, the rest dimmed with a lock; the vessel in
    /// the seat now outlined cyan and marked "In this seat";</item>
    /// <item>the focused vessel in full at the right: its picture, name, each archetype with its ring and the word
    /// primary, secondary or tertiary, how it meets the ask, its primary archetype's line and its counters;</item>
    /// <item>the bar: the squad fit meter and how the pick changes it, Back (B) and Take &lt;vessel&gt; (A).</item>
    /// </list>
    /// A press on a card focuses it; Take saves it to the seat for THIS voyage (<see cref="VoyageSeats.PickVoyage"/>) and
    /// closes. Archetypes are labels only (<see cref="VoyageArchetypesSO"/>); nothing here changes a vessel.
    /// </summary>
    public sealed class VoyageVesselsPage
    {
        const int Columns = 4;
        const float CardWidth = 285f, CardHeight = 200f, CardPicture = 140f, StepX = 299f, StepY = 212f;
        const float PicHeight = 348f, NameY = 360f, RanksY = 414f, RankStep = 30f, FitWidth = 180f;
        const int TabMeets = 0, TabAll = 1;

        readonly VoyageBoard _board;
        readonly VoyageKit _kit;
        readonly VoyageSeats _rules;
        readonly VoyageArchetypesSO _archetypes;
        readonly PickWords _words;
        readonly VoyagePickScreen _screen;

        readonly List<VoyagePickScreen.Card> _cards = new();
        readonly List<VoyageMetMark> _cardMets = new();
        readonly List<VoyageSeats.HullView> _cardHulls = new();
        readonly List<VoyageSeats.Option> _offered = new();
        readonly List<VoyageSeats.Option> _shown = new();
        readonly List<VesselRole> _roles = new();
        readonly List<IReadOnlyList<VesselArchetype>> _squadArchetypes = new();
        readonly List<VesselClassType> _fitScratch = new();

        VoyageSeats.HullView _hull;
        TMP_Text _name, _fit, _line, _counters, _why, _cost, _askLabel, _askName, _fitText;
        VoyageGlyph _askGlyph;
        readonly List<(VoyageMetMark met, TMP_Text words)> _ranks = new();
        readonly Image[] _fitSegments = new Image[3];
        RectTransform _fitRow;

        VoyageBoard.Offer _offer;
        string _key;
        int _seat, _difficulty, _tab = TabAll;
        VesselArchetype _ask;
        VesselClassType _focused;

        /// <summary>Opens Every archetype on the archetype given (the ask's tag, or Y).</summary>
        public Action<VesselArchetype> OpenArchetypes;
        /// <summary>A vessel was taken into the seat (whatever opened Vessels closes too).</summary>
        public Action Taken;

        public bool IsOpen => _screen.IsOpen;

        public VoyageVesselsPage(VoyageBoard board, VoyageKit kit, VoyageSeats rules, RectTransform parent)
        {
            _board = board;
            _kit = kit;
            _rules = rules;
            _archetypes = VoyageArchetypesSO.Load();
            _words = _archetypes ? _archetypes.Pick : new PickWords();
            _screen = new VoyagePickScreen(kit, parent, "Vessels", _archetypes ? _archetypes.BackKey : null,
                _archetypes ? _archetypes.Back : null, Close, _archetypes ? _archetypes.TakeKey : null, Take);
            _screen.TabPicked = ShowTab;

            if (_archetypes)
                foreach (var r in _archetypes.Roles)
                    if (r != null) _roles.Add(r.Role);
            _screen.BuildTabs(_words.PrevTabKey, _words.NextTabKey, 2 + _roles.Count);
            BuildAsk();
            BuildPanel();
            BuildFit();
        }

        static RectTransform At(string name, RectTransform parent, float x, float y, float w, float h) =>
            VoyagePickScreen.At(name, parent, x, y, w, h);

        void BuildAsk()
        {
            // Top right: "This seat is asked for" (caps 14, Sub), the role glyph (16) and the archetype (16, Light).
            var right = _screen.Right;
            var row = VoyageKit.Row(right, 12f, TextAnchor.MiddleRight);
            row.childForceExpandWidth = false;
            row.childForceExpandHeight = true;
            var hit = VoyageKit.Block(right, VoyageKit.Clear, hit: true);
            var b = right.gameObject.AddComponent<Button>();
            b.targetGraphic = hit;
            b.transition = Selectable.Transition.None;
            b.onClick.AddListener(() => OpenArchetypes?.Invoke(_ask));
            _askLabel = _kit.Label(right, 14, _kit.Sub, TextAlignmentOptions.Right);
            _askLabel.overflowMode = TextOverflowModes.Overflow;
            var box = VoyageKit.Node("GlyphBox", right);
            var le = VoyageKit.Le(box);
            le.minWidth = le.preferredWidth = 16f;
            _askGlyph = VoyagePickScreen.Glyph(box, 0f, 7f, 16f);
            _askName = _kit.Text(right, 16, _kit.Light, TextAlignmentOptions.Left);
            _askName.overflowMode = TextOverflowModes.Overflow;
        }

        void BuildPanel()
        {
            var p = _screen.Panel;
            var pic = At("Picture", p, 0f, 0f, VoyagePickScreen.PanelWidth, PicHeight);
            _hull = VoyageSeats.HullBox(pic);
            float w = VoyagePickScreen.PanelWidth - 60f;
            _name = _screen.Text(p, "Name", 30f, NameY, w, 42f, 32f, _kit.Light);
            for (int i = 0; i < 3; i++)
            {
                var met = VoyagePickScreen.Met(p, 30f, RanksY + i * RankStep + 3f, 18f);
                var words = _screen.Text(p, "Archetype" + i, 58f, RanksY + i * RankStep, w - 28f, 24f, 16f, _kit.Light);
                words.richText = true;
                _ranks.Add((met, words));
            }
            _fit = _screen.Wrap(p, "Fit", 30f, 0f, w, 26f, 16f, _kit.Light);
            _line = _screen.Wrap(p, "Line", 30f, 0f, w, 48f, 15f, _kit.Sub);
            _counters = _screen.Wrap(p, "Counters", 30f, 0f, w, 44f, 14f, _kit.Sub);
            _why = _screen.Text(p, "Why", 30f, 0f, w, 22f, 14f, _screen.Muted);
            _cost = _screen.Text(p, "Cost", 30f, 0f, w, 22f, 14f, _kit.Light);
        }

        void BuildFit()
        {
            // The fit meter (three 8 high segments, 4 apart) and how the pick changes it (15) at the bar's left.
            _fitRow = At("Fit", _screen.Frame, 0f, VoyagePickScreen.BarY, 900f, VoyagePickScreen.BarHeight);
            float seg = (FitWidth - 8f) / 3f;
            for (int i = 0; i < _fitSegments.Length; i++)
                _fitSegments[i] = VoyageKit.Block(At("Segment" + i, _fitRow, i * (seg + 4f), 24f, seg, 8f), _kit.Light);
            _fitText = _screen.Text(_fitRow, "Words", FitWidth + 14f, 0f, 700f, VoyagePickScreen.BarHeight, 15f, _kit.Light);
            _fitText.overflowMode = TextOverflowModes.Overflow;
        }

        // ── Opening ──────────────────────────────────────────────────────────

        /// <summary>Open on <paramref name="seat"/> of <paramref name="offer"/>'s seats (the record under
        /// <paramref name="key"/>), on All with the vessel in the seat focused.</summary>
        public void Open(VoyageBoard.Offer offer, int seat, string key, int difficulty) =>
            Open(offer, seat, key, difficulty, VesselArchetype.None);

        /// <summary>Open on <paramref name="archetype"/>'s role, its first takeable primary vessel focused (Every
        /// archetype's See &lt;archetype&gt; vessels); <see cref="VesselArchetype.None"/> opens on All.</summary>
        public void Open(VoyageBoard.Offer offer, int seat, string key, int difficulty, VesselArchetype archetype)
        {
            _offer = offer;
            _difficulty = difficulty;
            _key = string.IsNullOrEmpty(key) ? offer?.Key : key;
            _seat = seat;
            var squad = VoyageSeatRecord.Get(_key);
            _focused = squad != null ? squad.GetSlot(seat).Vessel : default;
            _ask = SeatAsk(squad);
            _tab = TabAll;
            if (archetype != VesselArchetype.None && _archetypes)
            {
                int role = _roles.IndexOf(VesselArchetypes.RoleOf(archetype));
                if (role >= 0) _tab = 2 + role;
                _rules.OfferEvery(squad, _seat, _offered);
                VesselClassType first = default;
                foreach (var o in _offered)
                {
                    if (_archetypes.PrimaryOf(o.Vessel) != archetype) continue;
                    if (first == default) first = o.Vessel;
                    if (!CanTake(squad, o.Vessel)) continue;
                    first = o.Vessel;
                    break;
                }
                if (first != default) _focused = first;
            }
            _screen.Show();
            Tick(0f);
            Refresh();
        }

        public void Close() => _screen.Close();

        /// <summary>Nothing to remove: the page lives in the board's page slot.</summary>
        public void Dispose()
        {
        }

        public void Tick(float dt) => _screen.Tick(_tab, () => OpenArchetypes?.Invoke(_ask));

        void ShowTab(int tab)
        {
            _tab = tab;
            _screen.Scroll.verticalNormalizedPosition = 1f;
            Refresh();
        }

        string Job => VoyageArchetypesSO.JobOf(_key);

        VoyageSeatFill.Filled[] Filled(SavedSquad squad) =>
            VoyageQuay.FillOf(_archetypes, Job, _offer?.VoyageId, squad, _squadArchetypes);

        /// <summary>The archetype the seat is asked for: its own in the squad's best assignment, else the first asked seat
        /// nobody meets; none when the voyage asks for nothing.</summary>
        VesselArchetype SeatAsk(SavedSquad squad)
        {
            if (!_archetypes || squad == null) return VesselArchetype.None;
            var filled = Filled(squad);
            int at = VoyageSeatFill.SeatOf(filled, _seat);
            if (at >= 0) return filled[at].Archetype;
            foreach (var f in filled)
                if (f.Meets <= 0f) return f.Archetype;
            return VesselArchetype.None;
        }

        /// <summary>Whether the seat can take <paramref name="vessel"/>: any you own, yours or an AI's (every hull has a
        /// voyage AI, <see cref="ArkEscortRoles.AiCanFly"/>: a tuned role or the beginner AI).</summary>
        bool CanTake(SavedSquad squad, VesselClassType vessel) =>
            squad != null && Owned(vessel) && (VoyageOpenCard.IsMySeat(squad, _seat) || ArkEscortRoles.AiCanFly(vessel));

        bool Owned(VesselClassType vessel) => _rules.VesselOf(vessel) is { } v && !v.IsLocked;

        float Meets(VesselClassType v) =>
            _ask == VesselArchetype.None ? 0f : VesselArchetypes.Meets(_archetypes.ArchetypesOf(v), _ask);

        /// <summary>Every vessel of the fleet on the open tab: owned first, then how fully it meets the ask, then by name.</summary>
        void Gather(SavedSquad squad)
        {
            _rules.OfferEvery(squad, _seat, _offered);
            _shown.Clear();
            foreach (var o in _offered)
            {
                bool on = _tab switch
                {
                    TabMeets => Meets(o.Vessel) > 0f,
                    TabAll => true,
                    _ => _tab - 2 < _roles.Count && VesselArchetypes.RoleOf(_archetypes.PrimaryOf(o.Vessel)) == _roles[_tab - 2],
                };
                if (on) _shown.Add(o);
            }
            _shown.Sort((a, b) =>
            {
                int owned = Owned(b.Vessel).CompareTo(Owned(a.Vessel));
                if (owned != 0) return owned;
                int meets = Meets(b.Vessel).CompareTo(Meets(a.Vessel));
                return meets != 0 ? meets : string.CompareOrdinal(a.Name, b.Name);
            });
        }

        int CountMeets()
        {
            int n = 0;
            foreach (var o in _offered)
                if (Meets(o.Vessel) > 0f) n++;
            return n;
        }

        // ── Drawing ──────────────────────────────────────────────────────────

        public void Refresh()
        {
            if (!IsOpen) return;
            var squad = VoyageSeatRecord.Get(_key);
            if (squad == null || !VoyageSeats.CanEdit(squad, _seat) || !_archetypes)
            {
                Close();
                return;
            }
            Gather(squad);
            if (_shown.Count > 0 && _shown.FindIndex(o => o.Vessel == _focused) < 0) _focused = _shown[0].Vessel;
            var current = squad.GetSlot(_seat).Vessel;

            VoyageKit.Set(_screen.Kicker, TemplateText.Fill(_words.Kicker, "seat", _rules.Role(_seat), "voyage", _offer?.Title));
            VoyageKit.Set(_screen.Heading, _words.VesselsHeading);
            bool asked = _ask != VesselArchetype.None;
            _screen.Right.gameObject.SetActive(asked);
            VoyageKit.Set(_askLabel, _words.SeatAsked);
            _askGlyph.Form = VoyageGlyph.Of(_ask);
            _askGlyph.color = _kit.Light;
            VoyageKit.Set(_askName, asked ? _archetypes.NameOf(_ask) : null);

            _screen.DrawTab(TabMeets, TemplateText.Fill(_words.TabMeets, "count", CountMeets().ToString()), _tab == TabMeets);
            _screen.DrawTab(TabAll, TemplateText.Fill(_words.TabAll, "count", _offered.Count.ToString()), _tab == TabAll);
            for (int i = 0; i < _roles.Count; i++) _screen.DrawTab(2 + i, _archetypes.NameOf(_roles[i]), _tab == 2 + i);

            for (int i = 0; i < _shown.Count; i++) DrawCard(i, _shown[i], squad, current);
            for (int i = _shown.Count; i < _cards.Count; i++) _cards[i].Root.gameObject.SetActive(false);
            int rows = (_shown.Count + Columns - 1) / Columns;
            _screen.SizeGrid(rows, StepY);
            int fits = 3 * Columns;
            VoyageKit.Set(_screen.Hint, _shown.Count > fits
                ? TemplateText.Fill(_words.ScrollHint, "shown", fits.ToString(), "total", _shown.Count.ToString())
                : null);

            DrawFocused(squad);
            DrawFit(squad);
        }

        void DrawCard(int i, VoyageSeats.Option o, SavedSquad squad, VesselClassType current)
        {
            while (_cards.Count <= i)
            {
                var c = _screen.NewCard(_screen.Grid, "Vessel" + _cards.Count, CardWidth, CardHeight, CardPicture, 18f, _board?.LockSprite);
                _cardHulls.Add(VoyageSeats.HullBox(c.Picture));
                _cardMets.Add(VoyagePickScreen.Met(c.Root, CardWidth - 28f, 10f, 18f));
                _cards.Add(c);
            }
            var card = _cards[i];
            card.Root.gameObject.SetActive(true);
            VoyageKit.At(card.Root, i % Columns * StepX, i / Columns * StepY, CardWidth, CardHeight);
            bool can = CanTake(squad, o.Vessel), now = o.Vessel == current, owned = Owned(o.Vessel);
            _rules.SetHull(_cardHulls[i], VoyageSeats.HullOf(_rules.VesselOf(o.Vessel)));
            VoyageKit.Set(card.Name, o.Name);
            VoyageKit.Set(card.Line, ArchetypeList(o.Vessel));
            // The corner: "In this seat" on the vessel in it; on a dimmed one its price, beside the lock.
            bool priced = !owned && !now;
            VoyageKit.At((RectTransform)card.Corner.rectTransform.parent, priced ? 34f : 10f, 8f, CardWidth - (priced ? 74f : 50f), 18f);
            card.Corner.color = now ? _kit.Cyan : _kit.Light;
            VoyageKit.Set(card.Corner, now ? _words.InSeat : priced ? PriceWords(o.Vessel) : null);
            _cardMets[i].gameObject.SetActive(_ask != VesselArchetype.None);
            _cardMets[i].Set(Meets(o.Vessel), _kit.Light);
            _screen.Mark(card, o.Vessel == _focused, now, can || now, !owned && !now);
            var vessel = o.Vessel;
            card.Button.onClick.RemoveAllListeners();
            card.Button.onClick.AddListener(() =>
            {
                _focused = vessel;
                Refresh();
            });
        }

        void DrawFocused(SavedSquad squad)
        {
            var vessel = _rules.VesselOf(_focused);
            _rules.SetHull(_hull, VoyageSeats.HullOf(vessel));
            VoyageKit.Set(_name, vessel ? vessel.CardName : null);
            var all = _archetypes.ArchetypesOf(_focused);
            string rankColor = "#" + ColorUtility.ToHtmlStringRGBA(_kit.Sub);
            for (int i = 0; i < _ranks.Count; i++)
            {
                bool on = i < all.Count;
                _ranks[i].met.gameObject.SetActive(on);
                _ranks[i].words.gameObject.SetActive(on);
                if (!on) continue;
                _ranks[i].met.Set(i == 0 ? 1f : 0.5f, _kit.Light);
                VoyageKit.Set(_ranks[i].words,
                    $"{_archetypes.NameOf(all[i])}   <size=14><color={rankColor}>{_archetypes.RankOf(i)}</color></size>");
            }
            float y = RanksY + Mathf.Max(1, all.Count) * RankStep + 10f;
            y = VoyagePickScreen.Place(_fit, y, FitWords(all), 14f);
            var primary = all.Count > 0 ? all[0] : VesselArchetype.None;
            y = VoyagePickScreen.Place(_line, y, _archetypes.EntryOf(primary)?.Line, 12f);
            string counters = primary == VesselArchetype.None ? null
                : TemplateText.Fill(_archetypes.CountersLine, "list", NameList(_archetypes.Counters(primary))) + "  " +
                  TemplateText.Fill(_archetypes.CounteredByLine, "list", NameList(_archetypes.CounteredBy(primary)));
            y = VoyagePickScreen.Place(_counters, y, counters, 14f);
            bool can = CanTake(squad, _focused), locked = Locked(_focused);
            y = VoyagePickScreen.Place(_why, y, can || _focused == default ? null : Owned(_focused) ? _archetypes.NeedsPerson : _archetypes.NotOwned, 4f);
            // A vessel not in your hangar yet: its price and your crystals, and the call opens it in the Hangar.
            VoyagePickScreen.Place(_cost, y, locked ? ProgressWords(vessel) : null, 0f);
            string upper = vessel ? vessel.CardName.ToUpperInvariant() : string.Empty;
            if (locked) _screen.SetCta(TemplateText.Fill(_archetypes.SeeInHangar, "vessel", upper), true);
            else _screen.SetCta(TemplateText.Fill(_archetypes.Take, "vessel", upper), can);
        }

        /// <summary>A vessel of the fleet that is not in your hangar yet (the dimmed cards).</summary>
        bool Locked(VesselClassType vessel) => vessel != default && _rules.VesselOf(vessel) && !Owned(vessel);

        // "1200 crystals": the Hangar's price for the vessel; nothing when it has none.
        string PriceWords(VesselClassType cls)
        {
            var v = _rules.VesselOf(cls);
            return v && v.UnlockCost > 0
                ? TemplateText.Fill(_archetypes.NotOwnedPrice, "price", v.UnlockCost.ToString(System.Globalization.CultureInfo.InvariantCulture))
                : null;
        }

        // "1200 crystals  ·  you have 340": the price and the crystals you hold now.
        string ProgressWords(SO_Vessel v)
        {
            if (!v || v.UnlockCost <= 0) return null;
            var inv = System.Globalization.CultureInfo.InvariantCulture;
            return TemplateText.Fill(_archetypes.NotOwnedProgress, "price", v.UnlockCost.ToString(inv),
                "have", VesselUnlockSystem.GetCurrencyBalance().ToString(inv));
        }

        // Open the focused vessel in the Hangar, where its spend-crystals button is (the Voyage window closes).
        void OpenInHangar()
        {
            var vessel = _rules.VesselOf(_focused);
            var switcher = UnityEngine.Object.FindFirstObjectByType<ScreenSwitcher>(FindObjectsInactive.Include);
            if (vessel && switcher) switcher.OpenHangarOn(vessel);
        }


        // "Harraser is its primary: meets the ask."; nothing when the seat is asked for nothing.
        string FitWords(IReadOnlyList<VesselArchetype> all)
        {
            if (_ask == VesselArchetype.None || _focused == default) return null;
            string name = _archetypes.NameOf(_ask);
            int at = -1;
            for (int i = 0; i < all.Count; i++)
                if (all[i] == _ask) at = i;
            return at == 0 ? TemplateText.Fill(_words.FitPrimary, "archetype", name)
                : at > 0 ? TemplateText.Fill(_words.FitHalf, "archetype", name, "rank", _archetypes.RankOf(at))
                : TemplateText.Fill(_words.FitNone, "archetype", name);
        }

        // "Harraser · Sapper": the vessel's archetypes, primary first.
        string ArchetypeList(VesselClassType vessel)
        {
            var quay = VoyageQuaySO.Load();
            string join = quay ? quay.ArchetypeJoin : "  ·  ";
            var all = _archetypes.ArchetypesOf(vessel);
            var b = new System.Text.StringBuilder();
            for (int i = 0; i < all.Count; i++)
            {
                if (i > 0) b.Append(join);
                b.Append(_archetypes.NameOf(all[i]));
            }
            return b.ToString();
        }

        string NameList(List<VesselArchetype> list)
        {
            if (list.Count == 0) return _archetypes.Nothing;
            var b = new System.Text.StringBuilder();
            for (int i = 0; i < list.Count; i++)
            {
                if (i > 0) b.Append(_archetypes.ListJoin);
                b.Append(_archetypes.NameOf(list[i]));
            }
            return b.ToString();
        }

        // The squad fit now and with the focused vessel in this seat; nothing for a voyage that asks for nothing.
        void DrawFit(SavedSquad squad)
        {
            string job = Job;
            bool shown = _archetypes.AskOf(job, _offer?.VoyageId).Count > 0;
            _fitRow.gameObject.SetActive(shown);
            if (!shown) return;
            _fitScratch.Clear();
            for (int s = 0; s < SavedSquad.SlotCount; s++) _fitScratch.Add(squad.GetSlot(s).Vessel);
            float from = _archetypes.Fit(job, _offer?.VoyageId, _fitScratch);
            if (_focused != default && CanTake(squad, _focused)) _fitScratch[_seat] = _focused;
            float to = _archetypes.Fit(job, _offer?.VoyageId, _fitScratch);
            for (int i = 0; i < _fitSegments.Length; i++)
                _fitSegments[i].color = VoyageKit.FitSegment(_kit, to, i);
            string fit = Mathf.Approximately(to, from)
                ? TemplateText.Fill(_archetypes.FitSame, "fit", VoyageArchetypesSO.FitText(to))
                : TemplateText.Fill(_archetypes.FitChange, "from", VoyageArchetypesSO.FitText(from), "to", VoyageArchetypesSO.FitText(to));
            // "Pay 33" after the fit, as the quay's foot and Your Ark's bar.
            var quay = VoyageQuaySO.Load();
            string pay = _offer != null && _offer.Pays && quay
                ? TemplateText.Fill(quay.ArkPay, "pay", VoyageBoard.PayAt(_offer, _difficulty).ToString(System.Globalization.CultureInfo.InvariantCulture))
                : null;
            VoyageKit.Set(_fitText, string.IsNullOrEmpty(pay) ? fit : fit + "    " + pay);
        }

        // Take the vessel: the focused one goes in the seat for this voyage, and Your Ark shows it.
        void Take()
        {
            if (Locked(_focused))
            {
                OpenInHangar();
                return;
            }
            var squad = VoyageSeatRecord.Get(_key);
            if (squad != null && _focused != default && squad.GetSlot(_seat).Vessel != _focused && CanTake(squad, _focused))
                foreach (var o in _offered)
                    if (o.Vessel == _focused)
                    {
                        _rules.PickVoyage(_key, _seat, VoyageSeats.Vessel, o);
                        break;
                    }
            Close();
            Taken?.Invoke();
        }
    }
}
