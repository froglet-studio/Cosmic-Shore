using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// Every archetype (Frogma v2 Rev 149 Archetypes: Rev 148 B "Cards and detail", picked and approved by Shombith
    /// 2026-11-29; Docs/MENU_REDESIGN_B.md section 241). It opens from Vessels (Y, or the seat's asked tag) and from the
    /// quay's See every archetype:
    /// <list type="bullet">
    /// <item>the seat and the voyage over "Every archetype"; top right, that each vessel has a primary archetype, a
    /// secondary, sometimes a tertiary;</item>
    /// <item>the three roles down the left, each its glyph, name and goal, beside its three archetypes as cards: the name,
    /// its line, how many vessels have it as primary and as secondary or tertiary, and the pictures of its primary
    /// vessels (or that no vessel has it as primary yet);</item>
    /// <item>the focused archetype at the right: its role, name and line, what it counters and what counters it, its
    /// primary vessels (the ones not in the hangar marked) and the vessels that have it as secondary or tertiary;</item>
    /// <item>the bar: Back (B) and See &lt;archetype&gt; vessels (A), which opens Vessels on it.</item>
    /// </list>
    /// An archetype is a label only (<see cref="VoyageArchetypesSO"/>); nothing here changes a vessel or a seat.
    /// </summary>
    public sealed class VoyageArchetypesPage
    {
        const float RowsY = 74f, RowStep = 220f, RoleWidth = 170f, CardX = 184f, CardStep = 334f, CardWidth = 320f,
            CardHeight = 196f, ThumbWidth = 88f, ThumbHeight = 50f, PrimaryWidth = 270f, PrimaryHeight = 152f;
        const int Thumbs = 3, PrimaryShown = 2;

        readonly VoyageKit _kit;
        readonly VoyageSeats _rules;
        readonly VoyageArchetypesSO _archetypes;
        readonly PickWords _words;
        readonly VoyagePickScreen _screen;

        sealed class CardView
        {
            public VesselArchetype Archetype;
            public VoyagePickScreen.Card Card;
            public TMP_Text Count, None, More;
            public readonly List<(RectTransform box, VoyageSeats.HullView hull, CanvasGroup group)> Thumbs = new();
        }

        readonly List<CardView> _cards = new();
        readonly List<(RectTransform box, VoyageSeats.HullView hull, CanvasGroup group, TMP_Text name, TMP_Text note)> _primary = new();
        readonly List<VesselClassType> _lead = new();
        readonly List<IReadOnlyList<VesselArchetype>> _squadArchetypes = new();

        VoyageGlyph _roleGlyph;
        TMP_Text _role, _name, _line, _counters, _countered, _primaryTitle, _alsoTitle, _also;
        RectTransform _primaryRow;

        VoyageBoard.Offer _offer;
        string _key;
        int _seat, _difficulty;
        VesselArchetype _focused = VesselArchetype.Pumper;

        /// <summary>See &lt;archetype&gt; vessels: Vessels on the seat, on that archetype.</summary>
        public Action<VoyageBoard.Offer, int, string, int, VesselArchetype> OpenVessels;

        public bool IsOpen => _screen.IsOpen;

        public VoyageArchetypesPage(VoyageKit kit, VoyageSeats rules, RectTransform parent)
        {
            _kit = kit;
            _rules = rules;
            _archetypes = VoyageArchetypesSO.Load();
            _words = _archetypes ? _archetypes.Pick : new PickWords();
            _screen = new VoyagePickScreen(kit, parent, "Archetypes", _archetypes ? _archetypes.BackKey : null,
                _archetypes ? _archetypes.Back : null, Close, _archetypes ? _archetypes.TakeKey : null, SeeVessels);
            // Nine cards in three rows fit without scrolling: no tabs, no scrolling grid.
            _screen.Scroll.gameObject.SetActive(false);
            var note = _screen.Text(_screen.Right, "Note", 0f, 0f, _screen.Right.sizeDelta.x, 26f, 15f, kit.Sub,
                TextAlignmentOptions.Right);
            VoyageKit.Set(note, _words.ArchetypesNote);
            BuildRows();
            BuildPanel();
        }

        static RectTransform At(string name, RectTransform parent, float x, float y, float w, float h) =>
            VoyagePickScreen.At(name, parent, x, y, w, h);

        void BuildRows()
        {
            if (!_archetypes) return;
            int row = 0;
            foreach (var role in _archetypes.Roles)
            {
                if (role == null) continue;
                float y = RowsY + row * RowStep;
                // The role: its glyph (30), name (20) and goal (14, Sub).
                var g = VoyagePickScreen.Glyph(_screen.Frame, 0f, y, 30f);
                g.Form = VoyageGlyph.Of(role.Role);
                g.color = _kit.Light;
                VoyageKit.Set(_screen.Text(_screen.Frame, "Role" + row, 0f, y + 40f, RoleWidth, 28f, 20f, _kit.Light), role.Name);
                VoyageKit.Set(_screen.Wrap(_screen.Frame, "Goal" + row, 0f, y + 72f, RoleWidth, 44f, 14f, _kit.Sub), role.Line);
                int col = 0;
                foreach (var a in _archetypes.Archetypes)
                {
                    if (VesselArchetypes.RoleOf(a) != role.Role) continue;
                    _cards.Add(BuildCard(a, CardX + col * CardStep, y));
                    col++;
                }
                row++;
            }
        }

        CardView BuildCard(VesselArchetype a, float x, float y)
        {
            var view = new CardView { Archetype = a };
            var c = _screen.NewCard(_screen.Frame, "Archetype" + (int)a, CardWidth, CardHeight, 0f, 20f, null);
            VoyageKit.At(c.Root, x, y, CardWidth, CardHeight);
            view.Card = c;
            // Name (20) at the top, its line (14, Sub) under it, the count (13, Sub), then the primary vessels' pictures.
            VoyageKit.At((RectTransform)c.Name.rectTransform.parent, 16f, 14f, CardWidth - 32f, 26f);
            VoyageKit.At((RectTransform)c.Line.rectTransform.parent, 16f, 48f, CardWidth - 32f, 40f);
            c.Line.fontSize = 14f;
            c.Line.textWrappingMode = TextWrappingModes.Normal;
            c.Line.alignment = TextAlignmentOptions.TopLeft;
            view.Count = _screen.Text(c.Root, "Count", 16f, 96f, CardWidth - 32f, 20f, 13f, _kit.Sub);
            for (int i = 0; i < Thumbs; i++)
            {
                var box = At("Thumb" + i, c.Root, 16f + i * (ThumbWidth + 8f), 124f, ThumbWidth, ThumbHeight);
                box.gameObject.AddComponent<KitRectMask2D>();
                view.Thumbs.Add((box, VoyageSeats.HullBox(box), box.gameObject.AddComponent<CanvasGroup>()));
            }
            view.More = _screen.Text(c.Root, "More", 16f + Thumbs * (ThumbWidth + 8f), 138f, 40f, 20f, 13f, _kit.Sub);
            view.None = _screen.Text(c.Root, "None", 16f, 124f, CardWidth - 32f, 20f, 13f, _screen.Muted);
            c.Button.onClick.AddListener(() =>
            {
                _focused = a;
                Refresh();
            });
            return view;
        }

        void BuildPanel()
        {
            var p = _screen.Panel;
            float w = VoyagePickScreen.PanelWidth - 60f;
            _roleGlyph = VoyagePickScreen.Glyph(p, 30f, 28f, 22f);
            _role = _kit.Label(At("Role", p, 62f, 30f, w - 32f, 20f), 14, _kit.Sub);
            VoyageKit.Stretch(_role.rectTransform);
            _name = _screen.Text(p, "Name", 30f, 64f, w, 42f, 32f, _kit.Light);
            _line = _screen.Wrap(p, "Line", 30f, 0f, w, 26f, 17f, _kit.Light);
            _counters = _screen.Text(p, "Counters", 30f, 0f, w, 24f, 15f, _kit.Light);
            _countered = _screen.Text(p, "CounteredBy", 30f, 0f, w, 24f, 15f, _kit.Light);
            _counters.richText = _countered.richText = true;
            _primaryTitle = _kit.Label(At("PrimaryTitle", p, 30f, 0f, w, 20f), 14, _kit.Sub);
            VoyageKit.Stretch(_primaryTitle.rectTransform);
            _primaryRow = At("Primary", p, 30f, 0f, w, PrimaryHeight + 52f);
            for (int i = 0; i < PrimaryShown; i++)
            {
                var box = At("Vessel" + i, _primaryRow, i * (PrimaryWidth + 14f), 0f, PrimaryWidth, PrimaryHeight);
                box.gameObject.AddComponent<KitRectMask2D>();
                var hull = VoyageSeats.HullBox(box);
                var group = box.gameObject.AddComponent<CanvasGroup>();
                var name = _screen.Text(_primaryRow, "Name" + i, i * (PrimaryWidth + 14f), PrimaryHeight + 6f, PrimaryWidth, 22f, 16f, _kit.Light);
                var note = _screen.Text(_primaryRow, "Note" + i, i * (PrimaryWidth + 14f), PrimaryHeight + 30f, PrimaryWidth, 18f, 13f, _screen.Muted);
                _primary.Add((box, hull, group, name, note));
            }
            _alsoTitle = _kit.Label(At("AlsoTitle", p, 30f, 0f, w, 20f), 14, _kit.Sub);
            VoyageKit.Stretch(_alsoTitle.rectTransform);
            _also = _screen.Wrap(p, "Also", 30f, 0f, w, 44f, 15f, _kit.Light);
        }

        // ── Opening ──────────────────────────────────────────────────────────

        /// <summary>Open for <paramref name="seat"/> of <paramref name="offer"/>'s seats, focused on
        /// <paramref name="focus"/> (none: the seat's ask, else the voyage's first ask, else the first archetype).</summary>
        public void Open(VoyageBoard.Offer offer, int seat, string key, int difficulty, VesselArchetype focus)
        {
            _offer = offer;
            _key = string.IsNullOrEmpty(key) ? offer?.Key : key;
            _seat = seat;
            _difficulty = difficulty;
            _focused = focus != VesselArchetype.None ? focus : SeatAsk();
            _screen.Show();
            Tick(0f);
            Refresh();
        }

        VesselArchetype SeatAsk()
        {
            if (!_archetypes) return VesselArchetype.Pumper;
            var squad = VoyageSeatRecord.Get(_key);
            string job = VoyageArchetypesSO.JobOf(_key);
            if (squad != null)
            {
                var filled = VoyageQuay.FillOf(_archetypes, job, _offer?.VoyageId, squad, _squadArchetypes);
                int at = VoyageSeatFill.SeatOf(filled, _seat);
                if (at >= 0) return filled[at].Archetype;
            }
            var asks = _archetypes.AskOf(job, _offer?.VoyageId);
            return asks.Count > 0 ? asks[0] : VesselArchetype.Pumper;
        }

        public void Close() => _screen.Close();

        public void Tick(float dt) => _screen.Tick(0);

        bool Owned(VesselClassType v) => _rules.VesselOf(v) is { } vessel && !vessel.IsLocked;

        public void Refresh()
        {
            if (!IsOpen) return;
            if (!_archetypes)
            {
                Close();
                return;
            }
            VoyageKit.Set(_screen.Kicker, TemplateText.Fill(_words.Kicker, "seat", _rules.Role(_seat), "voyage", _offer?.Title));
            VoyageKit.Set(_screen.Heading, _words.ArchetypesHeading);
            VoyageKit.Set(_screen.Hint, null);
            VoyageKit.Set(_screen.BarLeft, null);
            foreach (var view in _cards) DrawCard(view);
            DrawFocused();
            _screen.SetCta(TemplateText.Fill(_words.SeeVessels, "archetype", _archetypes.NameOf(_focused).ToUpperInvariant()), true);
        }

        /// <summary>The vessels that have <paramref name="a"/> as primary (owned first), and how many as secondary or
        /// tertiary.</summary>
        int Gather(VesselArchetype a, List<VesselClassType> lead)
        {
            lead.Clear();
            int other = 0;
            foreach (var v in _archetypes.Vessels)
            {
                var all = _archetypes.ArchetypesOf(v);
                if (all.Count > 0 && all[0] == a) lead.Add(v);
                else
                    for (int i = 1; i < all.Count; i++)
                        if (all[i] == a) other++;
            }
            lead.Sort((x, y) => Owned(y).CompareTo(Owned(x)));
            return other;
        }

        void DrawCard(CardView view)
        {
            var a = view.Archetype;
            int other = Gather(a, _lead);
            VoyageKit.Set(view.Card.Name, _archetypes.NameOf(a));
            VoyageKit.Set(view.Card.Line, _archetypes.EntryOf(a)?.Line);
            VoyageKit.Set(view.Count, TemplateText.Fill(_words.ArchetypeCount, "primary", _lead.Count.ToString(), "other", other.ToString()));
            for (int i = 0; i < view.Thumbs.Count; i++)
            {
                var (box, hull, group) = view.Thumbs[i];
                bool on = i < _lead.Count;
                box.gameObject.SetActive(on);
                if (!on) continue;
                _rules.SetHull(hull, VoyageSeats.HullOf(_rules.VesselOf(_lead[i])));
                group.alpha = Owned(_lead[i]) ? 1f : 0.45f;
            }
            VoyageKit.Set(view.More, _lead.Count > Thumbs ? TemplateText.Fill(_words.More, "count", (_lead.Count - Thumbs).ToString()) : null);
            VoyageKit.Set(view.None, _lead.Count == 0 ? _words.NoPrimary : null);
            _screen.Mark(view.Card, a == _focused, false, true, false);
        }

        void DrawFocused()
        {
            var a = _focused;
            var role = VesselArchetypes.RoleOf(a);
            _roleGlyph.Form = VoyageGlyph.Of(role);
            _roleGlyph.color = _kit.Sub;
            VoyageKit.Set(_role, _archetypes.NameOf(role));
            VoyageKit.Set(_name, _archetypes.NameOf(a));
            float y = VoyagePickScreen.Place(_line, 120f, _archetypes.EntryOf(a)?.Line, 16f);
            string sub = "#" + ColorUtility.ToHtmlStringRGBA(_kit.Sub);
            y = VoyagePickScreen.Place(_counters, y, $"<color={sub}>{_words.Counters}</color>   {NameList(_archetypes.Counters(a))}", 8f);
            y = VoyagePickScreen.Place(_countered, y, $"<color={sub}>{_words.CounteredBy}</color>   {NameList(_archetypes.CounteredBy(a))}", 28f);

            int other = Gather(a, _lead);
            y = VoyagePickScreen.Place(_primaryTitle, y, _lead.Count > 0 ? _words.PrimaryTitle : null, 12f);
            _primaryRow.gameObject.SetActive(_lead.Count > 0);
            for (int i = 0; i < _primary.Count; i++)
            {
                var (box, hull, group, name, note) = _primary[i];
                bool on = i < _lead.Count;
                box.gameObject.SetActive(on);
                name.gameObject.SetActive(on);
                note.gameObject.SetActive(on);
                if (!on) continue;
                var vessel = _rules.VesselOf(_lead[i]);
                _rules.SetHull(hull, VoyageSeats.HullOf(vessel));
                bool owned = Owned(_lead[i]);
                group.alpha = owned ? 1f : 0.45f;
                VoyageKit.Set(name, vessel ? vessel.CardName : _lead[i].ToString());
                VoyageKit.Set(note, owned ? null : _archetypes.NotOwned);
            }
            if (_lead.Count > 0)
            {
                VoyageKit.At(_primaryRow, 30f, y, _primaryRow.sizeDelta.x, _primaryRow.sizeDelta.y);
                y += _primaryRow.sizeDelta.y + 20f;
            }
            y = VoyagePickScreen.Place(_alsoTitle, y, other > 0 ? TemplateText.Fill(_archetypes.AlsoTitle, "archetype", _archetypes.NameOf(a)) : null, 12f);
            // The last line may wrap to three: it keeps room for them.
            VoyagePickScreen.Place(_also, y, other > 0 ? AlsoList(a) : null, 0f, 66f);
        }

        // The vessels that have the archetype as secondary or tertiary, by name.
        string AlsoList(VesselArchetype a)
        {
            var b = new System.Text.StringBuilder();
            foreach (var v in _archetypes.Vessels)
            {
                var all = _archetypes.ArchetypesOf(v);
                for (int i = 1; i < all.Count; i++)
                {
                    if (all[i] != a) continue;
                    if (b.Length > 0) b.Append(_archetypes.ListJoin);
                    var vessel = _rules.VesselOf(v);
                    b.Append(vessel ? vessel.CardName : v.ToString());
                }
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


        void SeeVessels()
        {
            var a = _focused;
            OpenVessels?.Invoke(_offer, _seat, _key, _difficulty, a);
        }
    }
}
