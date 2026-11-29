using System.Collections.Generic;
using System.Globalization;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Reflex.Attributes;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Ark's PILOTS tab, "the scene is the screen" (Round 2 design A, picked by Shombith 2026-11-29: "I do not want
    /// this PDA thing anymore ... show the pilot's lore full screen option too, the squad he is in right now, his morale
    /// (just stubs right now) his class"; Docs/MENU_REDESIGN_B.md section 248). Built at runtime with the Voyage window's
    /// kit (<see cref="VoyageKit"/>) and seat rules (<see cref="VoyageSeats"/>), like <see cref="ArkSquadsScreen"/>.
    /// <list type="bullet">
    /// <item><b>The pilot.</b> Their callsign's painted scene fills the screen (<see cref="PilotSceneImage"/>), shaded on the
    /// left and the foot. On the left: the callsign, their name, then Heritage (the human and two animals), Faction (with
    /// its domain's dot) and Class (the faction's type), Sight (what their callsign shows), Squad (the saved squad and
    /// seat they fly, or none) and Morale, a stub until morale exists.</item>
    /// <item><b>The crew</b> are cards along the foot, a page at a time; a press shows that pilot.</item>
    /// <item><b>Read lore</b> makes way for their story over the same scene; B or Escape goes back. <b>Full profile</b>
    /// opens Garrett's profile page (<see cref="ScreenSwitcher.OpenPilotProfile"/>).</item>
    /// <item><b>Give to a seat</b> lists the three seats of the squad that sails next; a seat whose hull their callsign
    /// cannot fly is shown and refused. A pick goes through <see cref="VoyageSeats.Pick"/>, so the Squads tab, the
    /// Voyages tab and this one change a seat the same way.</item>
    /// </list>
    /// Every word is a field here; an empty one shows nothing.
    /// </summary>
    public sealed class ArkCrewScreen : MonoBehaviour, IArkTabPage, IArkTabBack
    {
        // The screen in the board's 1920 x 1080 units; the Ark's tab row ends at y 160.
        static readonly Vector2 Design = new(1920f, 1080f);
        const float Left = 77f, Top = 186f, ColW = 600f;
        const float CardsY = 836f, CardW = 104f, CardH = 124f, CardGap = 14f, CardsPerPage = 12;
        const float BarW = 400f, BarH = 6f;

        [Header("Data")]
        [Tooltip("Each callsign's scene and close-up (Tools/Build/author_pilot_scene_assets.py).")]
        [SerializeField] private PilotSceneCatalogSO scenes;
        [Tooltip("The fleet the seats fly (the Hangar's roster).")]
        [SerializeField] private SO_VesselList vessels;
        [Tooltip("Any text in the Ark whose face the screen's words take (the tab row's label).")]
        [SerializeField] private TMP_Text font;
        [Tooltip("Opens the pilot's profile page. Leave empty to find the one in the scene.")]
        [SerializeField] private ScreenSwitcher screenSwitcher;

        [Header("Morale (a stub until morale exists)")]
        [Tooltip("How full the morale bar stands for every pilot while morale is not tracked.")]
        [SerializeField, Range(0f, 1f)] private float stubMorale = 0.6f;

        [Header("Crew morale (Docs/Voyages/CREW_MORALE.md)")]
        [Tooltip("The Crew morale page the button opens over this tab. Empty hides the button.")]
        [SerializeField] private CrewMoraleScreen morale;

        [Header("Words (empty shows nothing)")]
        [Tooltip("Under the callsign. {name}, {given}, {family}.")]
        [SerializeField] private string nameTemplate = "{name}";
        [SerializeField] private string heritageCaption = "Heritage";
        [Tooltip("{species}: the human and two animals.")]
        [SerializeField] private string heritageTemplate = "{species}";
        [SerializeField] private string factionCaption = "Faction";
        [Tooltip("{faction}; {homeworld} may follow it.")]
        [SerializeField] private string factionTemplate = "{faction}";
        [SerializeField] private string classCaption = "Class";
        [Tooltip("{class}: the faction's type.")]
        [SerializeField] private string classTemplate = "{class}";
        [SerializeField] private string sightCaption = "Sight";
        [Tooltip("{brief}: what the callsign shows, in a few words; {sight}: its whole line.")]
        [SerializeField] private string sightTemplate = "Sees {brief}";
        [SerializeField] private string squadCaption = "Squad";
        [Tooltip("{squad}, {seat} (the seat's role) and {vessel}.")]
        [SerializeField] private string squadTemplate = "{squad} / {seat} / {vessel}";
        [Tooltip("When no saved squad seats this pilot.")]
        [SerializeField] private string noSquadLine = "Not in a squad";
        [SerializeField] private string moraleCaption = "Morale";
        [Tooltip("Beside the morale caption while morale is a stub.")]
        [SerializeField] private string moraleStubMark = "Not tracked yet";
        [Tooltip("Beside Morale for a crew pilot: {band} and {morale} (0 to 10).")]
        [SerializeField] private string moraleTemplate = "{band}  /  {morale} of 10";
        [Tooltip("Beside Morale for a pilot one reluctant voyage from leaving.")]
        [SerializeField] private string leavingMark = "Thinking of leaving";
        [Tooltip("The button that opens the Crew morale page.")]
        [SerializeField] private string crewMoraleWord = "Crew morale";
        [SerializeField] private string readLoreWord = "Read lore";
        [SerializeField] private string giveWord = "Give to a seat";
        [Tooltip("Opens the pilot's full-screen profile page (Garrett's, section 92.1).")]
        [SerializeField] private string profileWord = "Full profile";
        [Tooltip("Over the seats. {squad}: the squad that sails next.")]
        [SerializeField] private string giveCaption = "Give to a seat in {squad}";
        [Tooltip("One seat. {seat} (its role), {vessel} and {pilot} (who flies it now).")]
        [SerializeField] private string giveSeatTemplate = "{seat} / {vessel} / {pilot}";
        [Tooltip("Under a seat whose hull the pilot's callsign cannot fly. {vessel}.")]
        [SerializeField] private string cannotFlyNote = "Cannot fly the {vessel}";
        [Tooltip("Under a seat the player does not own. {owner}.")]
        [SerializeField] private string notYoursNote = "Only {owner} changes this seat";
        [Tooltip("Shown instead of the seats while there is no squad.")]
        [SerializeField] private string noSquadToGive = "Make a squad on the Squads tab first.";
        [SerializeField] private string cancelWord = "Cancel";
        [Tooltip("Back from the lore.")]
        [SerializeField] private string backWord = "< Crew";
        [SerializeField] private string loreCaption = "Lore";
        [Tooltip("While the pilot has no story yet.")]
        [SerializeField] private string noLoreLine = "Their story is not written yet.";
        [Tooltip("Between the crew's page steps: {page} of {pages}. Shown only while the crew fills more than one page.")]
        [SerializeField] private string pageTemplate = "{page} / {pages}";
        [Tooltip("Shown while the crew is empty.")]
        [SerializeField] private string emptyLine = "No pilots yet.";
        [Tooltip("The owner's name while the game does not know it.")]
        [SerializeField] private string ownerFallback = "the squad's owner";

        [Inject] GameDataSO _gameData;

        VoyageKit _kit;
        VoyageLines _lines;
        VoyageSeats _rules;
        RectTransform _frame;
        Vector2 _fitFor = new(-1f, -1f);
        PilotSceneImage _scene;

        RectTransform _facts, _actions, _give, _lore, _cards, _moraleShade;
        TMP_Text _callsign, _name, _heritage, _faction, _class, _sight, _squad, _moraleMark, _empty, _page;
        TMP_Text _giveCaption, _giveNone, _loreCallsign, _loreName, _loreStory;
        VoyageRing _factionDot;
        Image _moraleFill;
        Button _prevPage, _nextPage;
        readonly List<CardView> _cardViews = new();
        readonly GiveRow[] _giveRows = new GiveRow[SavedSquad.SlotCount];
        readonly List<VoyageSeats.Option> _options = new();
        readonly List<PilotRecord> _crew = new();

        // The pilot shown, kept for the session: the tab opens on them again.
        static string s_shown;

        bool _shown, _reading, _giving;
        int _pageIndex;

        sealed class CardView
        {
            public RectTransform Root;
            public Image Face, Edge;
            public TMP_Text Word;
        }

        sealed class GiveRow
        {
            public Button Button;
            public Image Edge;
            public TMP_Text Words, Note;
        }

        static SquadBook Book => VoyageSeats.Book;

        // ── The tab ──────────────────────────────────────────────────────────

        public void SetPageShown(bool shown)
        {
            _shown = shown;
            _reading = false;
            _giving = false;
            if (!shown)
            {
                if (morale) morale.Close();     // another tab was picked: the page gives the room back
                if (_scene) _scene.Release();   // one widescreen picture: out of memory while the tab is not up
                return;
            }
            if (!Build()) return;
            Draw();
        }

        public bool TryBack()
        {
            if (!_shown) return false;
            if (morale && morale.IsOpen)
            {
                morale.Close();
                Draw();
                return true;
            }
            if (morale && morale.ClosedFrame == Time.frameCount) return true;   // its own Back closed it this frame
            if (_reading) _reading = false;
            else if (_giving) _giving = false;
            else return false;
            Draw();
            return true;
        }

        void OnEnable()
        {
            AccountInventoryStore.Changed += Redraw;
            CrewMoraleStore.Changed += Redraw;
        }

        void OnDisable()
        {
            AccountInventoryStore.Changed -= Redraw;
            CrewMoraleStore.Changed -= Redraw;
        }

        void OnDestroy()
        {
            if (_rules != null) _rules.Changed -= Redraw;
        }

        void Update()
        {
            if (_moraleShade && _moraleShade.gameObject.activeSelf && !(morale && morale.IsOpen))
                _moraleShade.gameObject.SetActive(false);
            if (_frame && transform is RectTransform room && room.rect.size != _fitFor)
            {
                _fitFor = room.rect.size;
                VoyageKit.Fit(_frame, Design);
            }
        }

        void Redraw()
        {
            if (_shown) Draw();
        }

        // ── Building ─────────────────────────────────────────────────────────

        bool Build()
        {
            if (_kit != null) return true;
            var content = VoyageContentSO.Load();
            var style = VoyageBoardStyleSO.Load();
            if (!content || !style)
            {
                CSDebug.LogWarning("[ArkCrewScreen] The voyage content or board style is missing from Resources: no crew screen.");
                return false;
            }
            _lines = content.Lines;
            _kit = new VoyageKit(style, _lines, font);
            _rules = new VoyageSeats(style, _lines, vessels);
            _rules.Changed += Redraw;

            // The scene reaches the screen's edges, behind everything (PilotSceneImage stretches its own rect).
            var scene = VoyageKit.Node("Scene", transform);
            VoyageKit.Stretch(scene);
            scene.gameObject.AddComponent<RawImage>().raycastTarget = false;
            _scene = scene.gameObject.AddComponent<PilotSceneImage>();

            // What the Crew morale page stands on while it is open: the pilot's scene, shaded.
            _moraleShade = VoyageKit.Node("MoraleShade", transform);
            VoyageKit.Stretch(_moraleShade);
            VoyageKit.Block(_moraleShade, VoyageKit.Fade(_kit.Popup, 0.9f), hit: true);
            _moraleShade.gameObject.SetActive(false);

            _frame = VoyageKit.Node("CrewScreen", transform);
            VoyageKit.Fit(_frame, Design);
            // The shades the words stand on: the left and the foot, reaching past the frame onto wider screens.
            var dark = VoyageKit.Fade(_kit.Popup, 0.94f);
            VoyageKit.Band(At("ShadeLeft", -1000f, -400f, 2000f + ColW + 320f, Design.y + 800f, _frame), dark, 0.5f);
            var foot = At("ShadeFoot", -1200f, CardsY - 180f, Design.x + 2400f, Design.y - CardsY + 580f, _frame);
            foot.gameObject.AddComponent<VoyageGradient>().Set(VoyageKit.Fade(dark, 0f), VoyageKit.Fade(dark, 0.7f), dark, 0.3f);

            BuildFacts();
            BuildGive();
            BuildCards();
            BuildLore();
            return true;
        }

        static RectTransform At(string name, float x, float y, float w, float h, Transform parent)
        {
            var rt = VoyageKit.Node(name, parent);
            VoyageKit.At(rt, x, y, w, h);
            return rt;
        }

        TMP_Text TextAt(Transform parent, float x, float y, float w, float h, float size, Color color,
            TextAlignmentOptions align = TextAlignmentOptions.Left)
        {
            var t = _kit.Text(parent, size, color, align);
            VoyageKit.At(t.rectTransform, x, y, w, h);
            return t;
        }

        TMP_Text LabelAt(Transform parent, float x, float y, float w, float h, float size, Color color,
            TextAlignmentOptions align = TextAlignmentOptions.Left)
        {
            var t = _kit.Label(parent, size, color, align);
            VoyageKit.At(t.rectTransform, x, y, w, h);
            t.text = string.Empty;
            return t;
        }

        void Caption(Transform parent, float x, float y, string words) =>
            LabelAt(parent, x, y, 280f, 18f, 12, _kit.Sub).text = words ?? string.Empty;

        void BuildFacts()
        {
            _facts = At("Facts", Left, Top, ColW, 520f, _frame);
            _callsign = TextAt(_facts, 0f, 0f, ColW, 70f, 56, _kit.Light);
            _name = TextAt(_facts, 0f, 70f, ColW, 32f, 24, _kit.Light);
            Caption(_facts, 0f, 128f, heritageCaption);
            _heritage = TextAt(_facts, 0f, 148f, ColW, 28f, 20, _kit.Light);
            Caption(_facts, 0f, 192f, factionCaption);
            var dot = At("FactionDot", 0f, 219f, 12f, 12f, _facts);
            _factionDot = dot.gameObject.AddComponent<VoyageRing>();
            _factionDot.raycastTarget = false;
            _factionDot.Width = 2f;
            _faction = TextAt(_facts, 22f, 212f, 330f, 28f, 20, _kit.Light);
            Caption(_facts, 380f, 192f, classCaption);
            _class = TextAt(_facts, 380f, 212f, ColW - 380f, 28f, 20, _kit.Light);
            Caption(_facts, 0f, 256f, sightCaption);
            _sight = TextAt(_facts, 0f, 276f, ColW, 28f, 20, _kit.Light);
            Caption(_facts, 0f, 320f, squadCaption);
            _squad = TextAt(_facts, 0f, 340f, ColW, 28f, 20, _kit.Light);
            Caption(_facts, 0f, 384f, moraleCaption);
            _moraleMark = LabelAt(_facts, 100f, 384f, 300f, 18f, 12, _kit.Cyan);
            VoyageKit.Block(At("MoraleTrack", 0f, 412f, BarW, BarH, _facts), VoyageKit.Fade(_kit.Sub, 0.35f));
            var fill = At("MoraleFill", 0f, 412f, BarW, BarH, _facts);
            _moraleFill = VoyageKit.Block(fill, VoyageKit.Fade(_kit.Light, 0.85f));
            if (morale && !string.IsNullOrEmpty(crewMoraleWord))
                _kit.Quiet(At("CrewMorale", BarW + 20f, 388f, 180f, 40f, _facts), null, crewMoraleWord, OpenMorale);

            _actions = At("Actions", Left, Top + 460f, ColW, 52f, _frame);
            _kit.Quiet(At("ReadLore", 0f, 0f, 200f, 52f, _actions), null, readLoreWord, OpenLore);
            _kit.Cta(At("Give", 216f, 0f, 280f, 52f, _actions), null, giveWord, OpenGive);
            _kit.Quiet(At("Profile", 512f, 0f, 200f, 52f, _actions), null, profileWord, OpenProfile);

            _empty = TextAt(_frame, Left, Top, ColW, 40f, 24, _kit.Sub);
        }

        void BuildGive()
        {
            _give = At("Give", Left, Top + 400f, 520f, 250f, _frame);
            var ground = VoyageKit.Node("Ground", _give);
            VoyageKit.Stretch(ground);
            VoyageKit.Block(ground, VoyageKit.Fade(_kit.Popup, 0.86f), hit: true);
            _giveCaption = LabelAt(_give, 20f, 14f, 480f, 18f, 12, _kit.Sub);
            _giveNone = TextAt(_give, 20f, 50f, 480f, 60f, 18, _kit.Sub);
            _giveNone.textWrappingMode = TextWrappingModes.Normal;
            for (int i = 0; i < _giveRows.Length; i++)
            {
                int seat = i;
                var root = At($"Seat{i}", 20f, 42f + i * 56f, 480f, 50f, _give);
                var b = _kit.Plated(root, VoyageKit.Fade(_kit.Popup, 0.78f), true, out _, out var edge);
                b.onClick.AddListener(() => GiveTo(seat));
                var row = new GiveRow { Button = b, Edge = edge };
                row.Words = TextAt(root, 14f, 4f, 452f, 26f, 17, _kit.Light);
                row.Note = LabelAt(root, 14f, 30f, 452f, 16f, 11, _kit.Sub);
                _giveRows[i] = row;
            }
            _kit.Quiet(At("Cancel", 20f, 210f, 140f, 34f, _give), null, cancelWord, CloseGive);
        }

        void BuildCards()
        {
            _cards = At("Cards", Left, CardsY, Design.x - 2f * Left, CardH + 26f, _frame);
            for (int i = 0; i < CardsPerPage; i++)
            {
                int index = i;
                var root = At($"Card{i}", i * (CardW + CardGap), 0f, CardW, CardH + 24f, _cards);
                var card = new CardView { Root = root };
                var plate = At("Plate", 0f, 0f, CardW, CardH, root);
                var b = _kit.Plated(plate, VoyageKit.Fade(_kit.Popup, 0.7f), true, out _, out card.Edge);
                b.onClick.AddListener(() => ShowCard(index));
                card.Face = VoyageKit.CoverBox(At("Face", 4f, 4f, CardW - 8f, CardH - 8f, plate));
                card.Word = LabelAt(root, -8f, CardH + 6f, CardW + 16f, 18f, 11, _kit.Sub, TextAlignmentOptions.Center);
                _cardViews.Add(card);
            }
            float x = CardsPerPage * (CardW + CardGap) + 10f;
            _prevPage = _kit.Quiet(At("PagePrev", x, 38f, 48f, 48f, _cards), null, "<", () => StepPage(-1));
            _page = TextAt(_cards, x + 52f, 48f, 80f, 28f, 16, _kit.Sub, TextAlignmentOptions.Center);
            _nextPage = _kit.Quiet(At("PageNext", x + 136f, 38f, 48f, 48f, _cards), null, ">", () => StepPage(1));
        }

        void BuildLore()
        {
            _lore = At("Lore", Left, Top - 40f, 700f, 640f, _frame);
            var back = At("Back", 0f, 0f, 260f, 32f, _lore);
            var hit = VoyageKit.Block(back, VoyageKit.Clear, hit: true);
            var bb = back.gameObject.AddComponent<Button>();
            bb.targetGraphic = hit;
            bb.onClick.AddListener(CloseLore);
            var t = _kit.Label(back, 14, _kit.Sub);
            VoyageKit.Stretch(t.rectTransform);
            t.text = backWord ?? string.Empty;
            Caption(_lore, 0f, 52f, loreCaption);
            _loreCallsign = TextAt(_lore, 0f, 72f, 700f, 70f, 56, _kit.Light);
            _loreName = TextAt(_lore, 0f, 142f, 700f, 32f, 24, _kit.Light);
            _loreStory = TextAt(_lore, 0f, 196f, 640f, 440f, 22, _kit.Light);
            _loreStory.textWrappingMode = TextWrappingModes.Normal;
            _loreStory.alignment = TextAlignmentOptions.TopLeft;
            _loreStory.lineSpacing = 18f;
        }

        // ── Drawing ──────────────────────────────────────────────────────────

        int Pages => Mathf.Max(1, (_crew.Count + (int)CardsPerPage - 1) / (int)CardsPerPage);

        int ShownIndex()
        {
            for (int i = 0; i < _crew.Count; i++)
                if (_crew[i].Id == s_shown) return i;
            return _crew.Count > 0 ? 0 : -1;
        }

        void Draw()
        {
            if (_kit == null) return;
            PilotLoadoutStore.GetCrew(_crew);
            int at = ShownIndex();
            bool any = at >= 0;
            if (any) s_shown = _crew[at].Id;
            if (!any) _reading = _giving = false;
            _pageIndex = any ? at / (int)CardsPerPage : 0;

            _facts.gameObject.SetActive(any && !_reading);
            _actions.gameObject.SetActive(any && !_reading && !_giving);
            _give.gameObject.SetActive(any && !_reading && _giving);
            _cards.gameObject.SetActive(any && !_reading);
            _lore.gameObject.SetActive(any && _reading);
            VoyageKit.Set(_empty, any ? string.Empty : emptyLine);
            if (!any)
            {
                _scene.Release();
                return;
            }

            var person = _crew[at];
            if (scenes && scenes.TryGetFor(person, out var entry)) _scene.Show(entry.resource, entry.face);
            else _scene.Release();

            if (_reading) DrawLore(person);
            else
            {
                DrawFacts(person);
                if (_giving) DrawGive(person);
                DrawCards(at);
            }
        }

        string Fill(string template, PilotRecord person, CallsignSetSO.Callsign row) =>
            TemplateText.Fill(template, "name", person.DisplayName(), "given", person.GivenName, "family", person.FamilyName,
                "species", person.SpeciesCombo(), "faction", person.FactionName, "homeworld", person.Homeworld,
                "class", FactionCatalog.TypeName(person.FactionType), "brief", row?.brief, "sight", row?.meaning);

        static CallsignSetSO.Callsign Row(PilotRecord person) => PilotSight.Set ? PilotSight.Set.For(person.Vision()) : null;

        static string Word(PilotRecord person, CallsignSetSO.Callsign row) =>
            !string.IsNullOrEmpty(row?.word) ? row.word : person.CallsignWord();

        void DrawFacts(PilotRecord person)
        {
            var row = Row(person);
            VoyageKit.Set(_callsign, Word(person, row));
            VoyageKit.Set(_name, Fill(nameTemplate, person, row));
            VoyageKit.Set(_heritage, Fill(heritageTemplate, person, row));
            VoyageKit.Set(_faction, Fill(factionTemplate, person, row));
            var domain = ToyFactory.DomainAccentColor(_gameData ? _gameData.ThemeManagerData : null,
                FactionCatalog.DomainOf(person.FactionType));
            _factionDot.Set(domain, domain);
            VoyageKit.Set(_class, Fill(classTemplate, person, row));
            VoyageKit.Set(_sight, string.IsNullOrEmpty(row?.brief) ? string.Empty : Fill(sightTemplate, person, row));
            VoyageKit.Set(_squad, SquadLine(person.Id));
            // Their own morale once the crew's is tracked; the stub for anyone the morale state does not hold.
            var mood = CrewMoraleStore.State.Of(person.Id);
            bool leaving = mood != null && CrewMorale.ThinkingOfLeaving(mood.Morale);
            VoyageKit.Set(_moraleMark, mood == null ? moraleStubMark
                : leaving ? leavingMark
                : TemplateText.Fill(moraleTemplate, "band", morale ? morale.BandName(CrewMorale.Band(mood.Morale)) : null,
                    "morale", mood.Morale.ToString(CultureInfo.InvariantCulture)));
            _moraleMark.color = leaving ? ColorTrace.Retrace(ColorTrace.Ui, VoyageHudColors.ThreatAuthored) : _kit.Cyan;
            var fill = _moraleFill.rectTransform;
            float full = mood == null ? Mathf.Clamp01(stubMorale) : mood.Morale / (float)CrewMorale.Max;
            fill.sizeDelta = new Vector2(BarW * full, fill.sizeDelta.y);
        }

        static string IdOf(SquadSlot slot) => PilotLoadoutStore.TryGetPilot(slot.PilotId, out var p) ? p.Id : slot.PilotId;

        /// <summary>The saved squad and seat this pilot flies (the first that seats them), or the no-squad line.</summary>
        string SquadLine(string personId)
        {
            var book = Book;
            if (book?.Squads == null) return noSquadLine;
            foreach (var squad in book.Squads)
            {
                if (squad == null) continue;
                for (int seat = 0; seat < SavedSquad.SlotCount; seat++)
                {
                    var slot = squad.GetSlot(seat);
                    if (IdOf(slot) != personId) continue;
                    var vessel = _rules.VesselOf(slot.Vessel);
                    return TemplateText.Fill(squadTemplate, "squad", _rules.SquadName(squad), "seat", _rules.Role(seat),
                        "vessel", vessel ? vessel.CardName : null);
                }
            }
            return noSquadLine;
        }

        void DrawGive(PilotRecord person)
        {
            var squad = Book?.GetActive();
            VoyageKit.Set(_giveCaption, squad == null ? string.Empty : TemplateText.Fill(giveCaption, "squad", _rules.SquadName(squad)));
            VoyageKit.Set(_giveNone, squad == null ? noSquadToGive : string.Empty);
            for (int seat = 0; seat < _giveRows.Length; seat++)
            {
                var row = _giveRows[seat];
                row.Button.gameObject.SetActive(squad != null);
                if (squad == null) continue;
                var slot = squad.GetSlot(seat);
                var vessel = _rules.VesselOf(slot.Vessel);
                var pilot = _rules.PilotOf(slot, vessel);
                bool editable = VoyageSeats.CanEdit(squad, seat);
                VoyageKit.Set(row.Words, TemplateText.Fill(giveSeatTemplate, "seat", _rules.Role(seat),
                    "vessel", vessel ? vessel.CardName : null, "pilot", VoyageSeats.PilotName(slot, pilot, editable)));
                bool seated = IdOf(slot) == person.Id;
                bool flies = TryOption(squad, seat, person.Id, out _);
                string note = !editable
                    ? TemplateText.Fill(notYoursNote, "owner", string.IsNullOrEmpty(squad.OwnerName) ? ownerFallback : squad.OwnerName)
                    : flies ? string.Empty
                    : TemplateText.Fill(cannotFlyNote, "vessel", vessel ? vessel.CardName : null);
                VoyageKit.Set(row.Note, note);
                row.Button.interactable = editable && flies && !seated;
                if (row.Edge) row.Edge.color = seated ? _kit.Cyan : _kit.Outline;
            }
        }

        /// <summary>The seat's pilot offer for <paramref name="personId"/>: present only when their callsign flies the hull
        /// (the seat rules' own test, <see cref="VoyageSeats.Offer"/>).</summary>
        bool TryOption(SavedSquad squad, int seat, string personId, out VoyageSeats.Option option)
        {
            _rules.Offer(VoyageSeats.Pilot, squad, seat, _options);
            foreach (var o in _options)
                if (o.Id == personId)
                {
                    option = o;
                    return true;
                }
            option = default;
            return false;
        }

        void DrawCards(int shown)
        {
            int first = _pageIndex * (int)CardsPerPage;
            for (int i = 0; i < _cardViews.Count; i++)
            {
                var card = _cardViews[i];
                int index = first + i;
                bool has = index < _crew.Count;
                card.Root.gameObject.SetActive(has);
                if (!has) continue;
                var person = _crew[index];
                var face = scenes && scenes.TryGetFor(person, out var entry) ? entry.closeUp : null;
                VoyageKit.ShowCover(card.Face, face, new Vector2(CardW - 8f, CardH - 8f), VoyageKit.FaceFocus);
                VoyageKit.Set(card.Word, Word(person, Row(person)));
                bool on = index == shown;
                if (card.Edge) card.Edge.color = on ? _kit.Cyan : _kit.Outline;
                card.Word.color = on ? _kit.Light : _kit.Sub;
            }
            int pages = Pages;
            bool several = pages > 1;
            _prevPage.gameObject.SetActive(several);
            _nextPage.gameObject.SetActive(several);
            VoyageKit.Set(_page, several
                ? TemplateText.Fill(pageTemplate, "page", (_pageIndex + 1).ToString(CultureInfo.InvariantCulture),
                    "pages", pages.ToString(CultureInfo.InvariantCulture))
                : string.Empty);
        }

        void DrawLore(PilotRecord person)
        {
            var row = Row(person);
            VoyageKit.Set(_loreCallsign, Word(person, row));
            VoyageKit.Set(_loreName, Fill(nameTemplate, person, row));
            VoyageKit.Set(_loreStory, string.IsNullOrWhiteSpace(person.Backstory) ? noLoreLine : person.Backstory);
        }

        // ── Presses ──────────────────────────────────────────────────────────

        void ShowCard(int i)
        {
            PilotLoadoutStore.GetCrew(_crew);
            int index = _pageIndex * (int)CardsPerPage + i;
            if (index < 0 || index >= _crew.Count) return;
            s_shown = _crew[index].Id;
            _giving = false;
            Draw();
        }

        /// <summary>A page step shows the first pilot of the next (or previous) page.</summary>
        void StepPage(int by)
        {
            PilotLoadoutStore.GetCrew(_crew);
            int pages = Pages;
            int page = ((_pageIndex + by) % pages + pages) % pages;
            int index = page * (int)CardsPerPage;
            if (index >= _crew.Count) return;
            s_shown = _crew[index].Id;
            _giving = false;
            Draw();
        }

        void OpenLore()
        {
            _reading = true;
            _giving = false;
            Draw();
        }

        void CloseLore()
        {
            _reading = false;
            Draw();
        }

        void OpenMorale()
        {
            if (!morale) return;
            _reading = _giving = false;
            if (!screenSwitcher) screenSwitcher = FindFirstObjectByType<ScreenSwitcher>(FindObjectsInactive.Include);
            if (_moraleShade) _moraleShade.gameObject.SetActive(true);
            morale.transform.SetAsLastSibling();    // over the scene and its shade
            morale.Open(screenSwitcher, _frame ? _frame.gameObject : null);
        }

        void OpenProfile()
        {
            if (string.IsNullOrEmpty(s_shown)) return;
            if (!screenSwitcher) screenSwitcher = FindFirstObjectByType<ScreenSwitcher>(FindObjectsInactive.Include);
            if (screenSwitcher) screenSwitcher.OpenPilotProfile(s_shown);
        }

        void OpenGive()
        {
            _giving = true;
            Draw();
        }

        void CloseGive()
        {
            _giving = false;
            Draw();
        }

        void GiveTo(int seat)
        {
            var squad = Book?.GetActive();
            if (squad == null || string.IsNullOrEmpty(s_shown) || !VoyageSeats.CanEdit(squad, seat)) return;
            if (!TryOption(squad, seat, s_shown, out var option)) return;
            if (!_rules.Pick(seat, VoyageSeats.Pilot, option)) return;   // Changed redraws
            UGSDataService.Instance?.SquadRepo?.MarkDirty();
            _giving = false;
            Draw();
        }
    }
}
