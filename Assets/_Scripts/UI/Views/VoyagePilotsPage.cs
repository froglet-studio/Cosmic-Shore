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
    /// Pilots, who flies a seat's vessel (Frogma v2 Rev 149 Pilots: Rev 148 B "Cards and detail", picked and approved by
    /// Shombith 2026-11-29; Docs/MENU_REDESIGN_B.md section 241). It opens over Your Ark when a seat's pilot is pressed
    /// (or Change wingmate):
    /// <list type="bullet">
    /// <item>the seat and the voyage over "Who flies the &lt;vessel&gt;"; top right, the archetype the seat is asked for;</item>
    /// <item>tabs For this job (the keen), All, then what a pilot sees: Crystals, Prisms, Life, Vessels, Paths (LB / RB);</item>
    /// <item>every pilot who can fly the hull a card, six to a row: their face, name and mood for this job; keen first, who
    /// refuses last and dimmed; the pilot in the seat outlined cyan and marked "In this seat", one in another seat marked
    /// with it and dimmed (taking them swaps);</item>
    /// <item>the focused pilot at the right: their scene, name, callsign and house, what they say of the job, their mood
    /// and why, and what their callsign sees;</item>
    /// <item>the bar: how the pilots are ordered, Back (B) and Seat &lt;name&gt; (A).</item>
    /// </list>
    /// Seat saves the focused pilot to the seat for THIS voyage (<see cref="VoyageSeats.PickVoyage"/>) and closes.
    /// </summary>
    public sealed class VoyagePilotsPage
    {
        const int Columns = 6, TabJob = 0, TabAll = 1, SightTabs = 5;
        const float CardWidth = 186f, CardHeight = 212f, CardFace = 150f, StepX = 199f, StepY = 222f;
        const float SceneHeight = 360f, FactsY = 380f;

        readonly VoyageKit _kit;
        readonly VoyageSeats _rules;
        readonly VoyageQuaySO _quay = VoyageQuaySO.Load();
        readonly VoyageArchetypesSO _archetypes = VoyageArchetypesSO.Load();
        readonly PickWords _words;
        readonly PilotArtifactCatalogSO _catalog = PilotArtifactCatalogSO.Load();
        readonly VoyagePickScreen _screen;

        readonly List<VoyagePickScreen.Card> _cards = new();
        readonly List<(Image face, VoyageMoodMark mark, TMP_Text mood)> _faces = new();
        readonly List<VoyageSeats.Option> _offered = new();
        readonly List<VoyageSeats.Option> _shown = new();
        readonly List<IReadOnlyList<VesselArchetype>> _squadArchetypes = new();

        RawImage _scene;
        Image _portrait;
        Texture2D _sceneTexture;
        string _sceneResource;
        TMP_Text _name, _tag, _quote, _mood, _why, _sees, _askLabel, _askName;
        VoyageMoodMark _mark;
        VoyageGlyph _askGlyph;

        VoyageBoard.Offer _offer;
        string _key, _focused;
        int _seat, _tab = TabAll;

        public bool IsOpen => _screen.IsOpen;

        public VoyagePilotsPage(VoyageBoard board, VoyageKit kit, VoyageSeats rules, RectTransform pages)
        {
            _kit = kit;
            _rules = rules;
            _words = _archetypes ? _archetypes.Pick : new PickWords();
            _screen = new VoyagePickScreen(kit, pages, "Pilots", _archetypes ? _archetypes.BackKey : null,
                _archetypes ? _archetypes.Back : null, Close, _quay ? _quay.TakeSeatKey : null, Take);
            _screen.TabPicked = ShowTab;
            _screen.BuildTabs(_words.PrevTabKey, _words.NextTabKey, 2 + SightTabs);
            _screen.ViewHeight(3 * StepY - 10f);
            _lock = board != null ? board.LockSprite : null;
            BuildAsk();
            BuildPanel();
        }

        readonly Sprite _lock;

        static RectTransform At(string name, RectTransform parent, float x, float y, float w, float h) =>
            VoyagePickScreen.At(name, parent, x, y, w, h);

        void BuildAsk()
        {
            var right = _screen.Right;
            var row = VoyageKit.Row(right, 12f, TextAnchor.MiddleRight);
            row.childForceExpandWidth = false;
            row.childForceExpandHeight = true;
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
            // The scene over the panel's top 360 (a fade to the panel at its foot), then the pilot's facts.
            var p = _screen.Panel;
            float w = VoyagePickScreen.PanelWidth;
            var picture = At("Scene", p, 0f, 0f, w, SceneHeight);
            picture.gameObject.AddComponent<KitRectMask2D>();
            _scene = At("Render", picture, 0f, 0f, w, SceneHeight).gameObject.AddComponent<RawImage>();
            _scene.raycastTarget = false;
            _portrait = VoyageKit.CoverBox(At("Portrait", picture, 0f, 0f, w, SceneHeight));
            var fade = At("Fade", picture, 0f, SceneHeight - 100f, w, 100f).gameObject.AddComponent<VoyageGradient>();
            fade.raycastTarget = false;
            fade.Set(VoyageKit.Fade(_kit.Popup, 0f), VoyageKit.Fade(_kit.Popup, 0.4f), VoyageKit.Fade(_kit.Popup, 0.85f), 0.5f);
            float tw = w - 60f;
            _name = _screen.Text(p, "Name", 30f, 0f, tw, 38f, 28f, _kit.Light);
            _tag = _screen.Text(p, "Tag", 30f, 0f, tw, 22f, 15f, _kit.Sub);
            _quote = _screen.Wrap(p, "Quote", 30f, 0f, tw, 28f, 18f, _kit.Light);
            var moodRow = At("MoodRow", p, 30f, 0f, tw, 22f);
            _mark = At("Mark", moodRow, 0f, 3f, 16f, 16f).gameObject.AddComponent<VoyageMoodMark>();
            _mark.raycastTarget = false;
            _mood = _screen.Text(moodRow, "Mood", 26f, 0f, tw - 26f, 22f, 15f, _kit.Light);
            _why = _screen.Wrap(p, "Why", 30f, 0f, tw, 22f, 15f, _kit.Sub);
            _sees = _screen.Wrap(p, "Sees", 30f, 0f, tw, 44f, 15f, _kit.Sub);
        }

        // ── Opening ──────────────────────────────────────────────────────────

        /// <summary>Open on <paramref name="seat"/> of <paramref name="offer"/>'s seats (the record under
        /// <paramref name="key"/>), on the pilot in it.</summary>
        public void Open(VoyageBoard.Offer offer, int seat, string key)
        {
            _offer = offer;
            _key = string.IsNullOrEmpty(key) ? offer?.Key : key;
            _seat = seat;
            _focused = null;
            _tab = TabAll;
            _screen.Show();
            Tick(0f);
            Refresh();
        }

        public void Close()
        {
            _screen.Close();
            ReleaseScene();
        }

        public void Tick(float dt) => _screen.Tick(_tab);

        void ShowTab(int tab)
        {
            _tab = tab;
            _screen.Scroll.verticalNormalizedPosition = 1f;
            Refresh();
        }

        PilotMood MoodOf(VoyageTypeInfo info, string id) =>
            info != null && !string.IsNullOrEmpty(id) ? VoyageMood.Of(info, VoyageQuay.FactionOf(id)) : PilotMood.None;

        PilotVision VisionOf(string id) =>
            _catalog && !string.IsNullOrEmpty(id) && _catalog.TryGetPilot(id, out var p) && p ? p.Vision : PilotVision.None;

        // Keen first, who refuses last; the crew's order inside a mood.
        static int Order(PilotMood m) => m == PilotMood.None ? 2 : (int)m;

        /// <summary>The other seat a pilot flies in this squad, or -1.</summary>
        static int SeatOfPilot(SavedSquad squad, int seat, string personId)
        {
            for (int other = 0; other < SavedSquad.SlotCount; other++)
            {
                if (other == seat) continue;
                var slot = squad.GetSlot(other);
                string id = PilotLoadoutStore.TryGetPilot(slot.PilotId, out var p) ? p.Id : slot.PilotId;
                if (id == personId) return other;
            }
            return -1;
        }

        public void Refresh()
        {
            if (!IsOpen) return;
            var squad = VoyageSeatRecord.Get(_key);
            if (squad == null || !VoyageSeats.CanEdit(squad, _seat) || !_quay)
            {
                Close();
                return;
            }
            var vessel = _rules.VesselOf(squad.GetSlot(_seat).Vessel);
            var info = VoyageQuay.TypeOf(_offer);
            _rules.Offer(VoyageSeats.Pilot, squad, _seat, _offered);
            var order = new List<(VoyageSeats.Option o, int at)>();
            for (int i = 0; i < _offered.Count; i++) order.Add((_offered[i], i));
            order.Sort((a, b) =>
            {
                int m = Order(MoodOf(info, a.o.Id)).CompareTo(Order(MoodOf(info, b.o.Id)));
                return m != 0 ? m : a.at.CompareTo(b.at);
            });
            _shown.Clear();
            foreach (var (o, _) in order)
            {
                bool on = _tab switch
                {
                    TabJob => MoodOf(info, o.Id) == PilotMood.Keen,
                    TabAll => true,
                    _ => VoyageSeatPicker.SeesGroup(VisionOf(o.Id)) == _tab - 1,
                };
                if (on) _shown.Add(o);
            }
            if (string.IsNullOrEmpty(_focused))
                foreach (var o in _offered)
                    if (o.Picked) _focused = o.Id;
            if (_shown.Count > 0 && _shown.FindIndex(o => o.Id == _focused) < 0) _focused = _shown[0].Id;

            VoyageKit.Set(_screen.Kicker, TemplateText.Fill(_words.Kicker, "seat", _rules.Role(_seat), "voyage", _offer?.Title));
            VoyageKit.Set(_screen.Heading, TemplateText.Fill(_quay.PilotsHeading, "vessel", vessel ? vessel.CardName : null));
            DrawAsk(squad);
            var lines = _kit.Lines;
            string[] sights = { lines?.PickSeesCrystals, lines?.PickSeesPrisms, lines?.PickSeesLife, lines?.PickSeesVessels, lines?.PickSeesPaths };
            _screen.DrawTab(TabJob, _words.TabForJob, _tab == TabJob);
            _screen.DrawTab(TabAll, TemplateText.Fill(_words.TabAll, "count", _offered.Count.ToString()), _tab == TabAll);
            for (int i = 0; i < sights.Length; i++) _screen.DrawTab(2 + i, sights[i], _tab == 2 + i);

            var refuse = ColorTrace.Retrace(ColorTrace.Ui, VoyageHudColors.ThreatAuthored);
            VoyageSeats.Option focused = default;
            for (int i = 0; i < _shown.Count; i++)
            {
                var o = _shown[i];
                if (o.Id == _focused) focused = o;
                DrawCard(i, o, squad, info, refuse);
            }
            for (int i = _shown.Count; i < _cards.Count; i++) _cards[i].Root.gameObject.SetActive(false);
            _screen.SizeGrid((_shown.Count + Columns - 1) / Columns, StepY);
            VoyageKit.Set(_screen.Hint, null);
            VoyageKit.Set(_screen.BarLeft, _words.PilotsOrder);
            DrawFocused(focused, info, refuse);
        }

        void DrawAsk(SavedSquad squad)
        {
            var ask = VesselArchetype.None;
            if (_archetypes)
            {
                var filled = VoyageQuay.FillOf(_archetypes, VoyageArchetypesSO.JobOf(_key), _offer?.VoyageId, squad, _squadArchetypes);
                int at = VoyageSeatFill.SeatOf(filled, _seat);
                if (at >= 0) ask = filled[at].Archetype;
            }
            _screen.Right.gameObject.SetActive(ask != VesselArchetype.None);
            VoyageKit.Set(_askLabel, _words.SeatAsked);
            _askGlyph.Form = VoyageGlyph.Of(ask);
            _askGlyph.color = _kit.Light;
            VoyageKit.Set(_askName, ask != VesselArchetype.None ? _archetypes.NameOf(ask) : null);
        }

        void DrawCard(int i, VoyageSeats.Option o, SavedSquad squad, VoyageTypeInfo info, Color refuse)
        {
            while (_cards.Count <= i)
            {
                var c = _screen.NewCard(_screen.Grid, "Pilot" + _cards.Count, CardWidth, CardHeight, CardFace, 15f, _lock);
                var face = VoyageKit.CoverBox(At("Face", c.Picture, 0f, 0f, CardWidth, CardFace));
                var mark = At("Mark", c.Root, 12f, CardFace + 37f, 14f, 14f).gameObject.AddComponent<VoyageMoodMark>();
                mark.raycastTarget = false;
                var moodWords = _screen.Text(c.Root, "Mood", 34f, CardFace + 33f, CardWidth - 46f, 20f, 13f, _kit.Sub);
                c.Line.gameObject.SetActive(false);
                _faces.Add((face, mark, moodWords));
                _cards.Add(c);
            }
            var card = _cards[i];
            var (img, m, moodText) = _faces[i];
            card.Root.gameObject.SetActive(true);
            VoyageKit.At(card.Root, i % Columns * StepX, i / Columns * StepY, CardWidth, CardHeight);
            VoyageKit.ShowCover(img, o.Picture, new Vector2(CardWidth, CardFace), VoyageKit.FaceFocus);
            VoyageKit.Set(card.Name, o.Name);
            var mood = MoodOf(info, o.Id);
            bool moody = mood != PilotMood.None, refuses = mood == PilotMood.Refuses;
            m.gameObject.SetActive(moody);
            if (moody) m.Set(mood, _kit.Light, VoyageKit.Fade(_kit.Outline, 0.8f), refuse);
            VoyageKit.Set(moodText, moody ? _quay.MoodName(mood) : null);
            moodText.color = refuses ? refuse : _kit.Sub;
            int other = SeatOfPilot(squad, _seat, o.Id);
            VoyageKit.Set(card.Corner, o.Picked ? _words.InSeat
                : other >= 0 ? TemplateText.Fill(_words.InOther, "seat", _rules.Role(other)) : null);
            card.Corner.color = o.Picked ? _kit.Cyan : _kit.Sub;
            _screen.Mark(card, o.Id == _focused, o.Picked, !refuses && other < 0, false);
            if (refuses) card.Name.color = _screen.Muted;
            string id = o.Id;
            card.Button.onClick.RemoveAllListeners();
            card.Button.onClick.AddListener(() =>
            {
                _focused = id;
                Refresh();
            });
        }

        void DrawFocused(VoyageSeats.Option o, VoyageTypeInfo info, Color refuse)
        {
            bool any = !string.IsNullOrEmpty(o.Id);
            PilotRecord person = null;
            if (any) PilotLoadoutStore.TryGetPilot(o.Id, out person);
            ShowScene(person, o.Picture);
            float y = FactsY;
            y = VoyagePickScreen.Place(_name, y, o.Name, 8f);
            var vision = VisionOf(o.Id);
            string house = person != null && !string.IsNullOrEmpty(person.FactionId)
                ? FactionCatalog.NameOf(person.FactionId)
                : FactionCatalog.TypeName(VoyageQuay.FactionOf(o.Id));
            y = VoyagePickScreen.Place(_tag, y, any ? TemplateText.Fill(_words.PilotTag, "callsign", Callsigns.WordOf(vision), "house", house) : null, 12f);
            var mood = MoodOf(info, o.Id);
            bool moody = mood != PilotMood.None;
            var said = mood == PilotMood.Refuses ? refuse : _kit.Light;
            y = VoyagePickScreen.Place(_quote, y, moody ? TemplateText.Fill(_quay.CrewQuote, "say", _quay.Say(mood)) : null, 12f);
            _quote.color = said;
            var row = (RectTransform)_mark.transform.parent;
            row.gameObject.SetActive(moody);
            if (moody)
            {
                _mark.Set(mood, _kit.Light, VoyageKit.Fade(_kit.Outline, 0.8f), refuse);
                VoyageKit.Set(_mood, _quay.MoodName(mood));
                _mood.color = said;
                VoyageKit.At(row, 30f, y, row.sizeDelta.x, 22f);
                y += 22f + 8f;
            }
            y = VoyagePickScreen.Place(_why, y, moody ? _quay.Why(mood) : null, 12f);
            string sees = any && PilotSight.Set is { } set ? set.For(vision)?.meaning : null;
            VoyagePickScreen.Place(_sees, y, string.IsNullOrEmpty(sees) ? null : TemplateText.Fill(_words.Sees, "sees", sees), 0f);

            string given = person != null && !string.IsNullOrEmpty(person.GivenName) ? person.GivenName
                : string.IsNullOrEmpty(o.Name) ? string.Empty : o.Name.Split(' ')[0];
            bool can = any && mood != PilotMood.Refuses;
            _screen.SetCta(TemplateText.Fill(_words.SeatPilot, "name", given.ToUpperInvariant()), can);
        }


        // The pilot's scene cut around their face (loaded only while shown), else their portrait.
        void ShowScene(PilotRecord person, Sprite portrait)
        {
            var scenes = VoyageBoardStyleSO.Load() is { } style ? style.PilotScenes : null;
            if (scenes && scenes.TryGetFor(person, out var entry) && LoadScene(entry.resource))
            {
                _portrait.enabled = false;
                _scene.enabled = true;
                _scene.texture = _sceneTexture;
                _scene.uvRect = VoyageCrewPopup.Crop(_sceneTexture.width, _sceneTexture.height,
                    VoyagePickScreen.PanelWidth / SceneHeight, entry.face);
                return;
            }
            ReleaseScene();
            _scene.enabled = false;
            VoyageKit.ShowCover(_portrait, portrait, new Vector2(VoyagePickScreen.PanelWidth, SceneHeight), VoyageKit.FaceFocus);
        }

        bool LoadScene(string resource)
        {
            if (string.IsNullOrEmpty(resource)) return false;
            if (_sceneTexture && resource == _sceneResource) return true;
            var next = Resources.Load<Texture2D>(resource);
            ReleaseScene();
            _sceneTexture = next;
            _sceneResource = next ? resource : null;
            return next;
        }

        void ReleaseScene()
        {
            var old = _sceneTexture;
            _sceneTexture = null;
            _sceneResource = null;
            if (_scene) _scene.texture = null;
            if (old) Resources.UnloadAsset(old);
        }

        // Seat: the focused pilot flies the seat for this voyage (one from another seat swaps), and Your Ark shows it.
        void Take()
        {
            var squad = VoyageSeatRecord.Get(_key);
            if (squad != null && !string.IsNullOrEmpty(_focused))
                foreach (var o in _offered)
                    if (o.Id == _focused && !o.Picked)
                    {
                        _rules.PickVoyage(_key, _seat, VoyageSeats.Pilot, o);
                        break;
                    }
            Close();
        }
    }
}
