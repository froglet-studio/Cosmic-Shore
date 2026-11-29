using System.Collections.Generic;
using System.Globalization;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// Crew morale, the page the Ark's PILOTS tab opens with its Crew morale button (Frogma v2 Rev 154 A "Roster and
    /// file", picked by Shombith 2026-11-29, behind a button as Rev 155; Docs/MENU_REDESIGN_B.md sections 246 and 247).
    /// It stands in the Pilots page's own room, on the Ark's ground, in the frame the voyage pick screens share
    /// (<see cref="VoyagePickScreen"/>):
    /// <list type="bullet">
    /// <item>tabs Crew, Requests and Former crew (LB / RB);</item>
    /// <item>Crew: every pilot a card, lowest morale first: their face, a tag (Thinking of leaving, New, Resting,
    /// Captain), their name, callsign, drive and temper, and a ten-step morale meter with its band in words;</item>
    /// <item>the focused pilot's file at the right: drive and temper in words, morale, the leaving warning, and the last
    /// voyages with each change and why;</item>
    /// <item>the bar: Rest next voyage (X), Let go (Y, the commit Ruby, pressed twice), Back (B), Full profile (A);</item>
    /// <item>Requests: who asks for a bunk, Welcome aboard (A, needs a free bunk) and Turn away (Y);</item>
    /// <item>Former crew: who left or was let go, and after which voyage.</item>
    /// </list>
    /// The numbers are <see cref="CrewMoraleStore"/>'s and the rules <see cref="CrewMorale"/>'s. Every word is a field
    /// here (Tools/Build/author_menu_ark.py writes them); an empty one shows nothing.
    /// </summary>
    public class CrewMoraleScreen : MonoBehaviour
    {
        [Tooltip("Each callsign's scene and close-up (Tools/Build/author_pilot_scene_assets.py).")]
        [SerializeField] private PilotSceneCatalogSO scenes;

        [Header("Heading and tabs (empty shows nothing)")]
        [Tooltip("Over the heading: {crew} pilots of {bunks} bunks.")]
        [SerializeField] private string kicker;
        [SerializeField] private string heading;
        [Tooltip("{count} is how many the tab holds.")]
        [SerializeField] private string tabCrew;
        [SerializeField] private string tabRequests;
        [SerializeField] private string tabFormer;
        [SerializeField] private string prevTabKey;
        [SerializeField] private string nextTabKey;
        [Tooltip("Under the bar's left: how the crew is ordered.")]
        [SerializeField] private string crewHint;
        [SerializeField] private string requestsEmpty;
        [SerializeField] private string formerEmpty;

        [Header("Buttons")]
        [SerializeField] private string backKey;
        [SerializeField] private string back;
        [SerializeField] private string profileKey;
        [SerializeField] private string profile;
        [SerializeField] private string restKey;
        [SerializeField] private string rest;
        [Tooltip("Rest's words while the pilot is already asked to rest (a press takes it back).")]
        [SerializeField] private string restCancel;
        [SerializeField] private string letGoKey;
        [SerializeField] private string letGo;
        [Tooltip("Let go after its first press: a second press lets {name} go.")]
        [SerializeField] private string letGoConfirm;
        [SerializeField] private string welcome;
        [SerializeField] private string turnAway;

        [Header("A pilot")]
        [Tooltip("Index = MoraleBand: Gone, Restless, Uneasy, Content, Devoted.")]
        [SerializeField] private string[] bandNames;
        [Tooltip("Index = PilotDrive: None, Glory, Plunder, Duty, Wanderlust, Kinship, Vendetta.")]
        [SerializeField] private string[] driveNames;
        [SerializeField] private string[] driveLines;
        [Tooltip("Index = PilotTemper: None, Steadfast, Fickle, Cautious, Proud, Hothead, Easygoing.")]
        [SerializeField] private string[] temperNames;
        [SerializeField] private string[] temperLines;
        [SerializeField] private string tagLeaving;
        [SerializeField] private string tagNew;
        [SerializeField] private string tagResting;
        [SerializeField] private string tagCaptain;
        [Tooltip("A card's line: {callsign}, {drive}, {temper}.")]
        [SerializeField] private string cardLine;
        [Tooltip("{morale} of ten.")]
        [SerializeField] private string moraleOf;
        [Tooltip("The file's line under the name: {callsign}, {house}.")]
        [SerializeField] private string pilotTag;
        [SerializeField] private string driveLabel;
        [SerializeField] private string temperLabel;
        [Tooltip("The warning on a Restless pilot's file: {name}.")]
        [SerializeField] private string leavingNote;
        [SerializeField] private string historyLabel;
        [Tooltip("One past change: {voyage}, {why}.")]
        [SerializeField] private string historyLine;
        [Tooltip("One word or two per MoraleReason bit, lowest first: Keen, Reluctant, Won, Failed, ArkLost, DriveMet, " +
                 "Rested, BenchedTwice, TooEasy, Shaken, Joined.")]
        [SerializeField] private string[] reasonWords;
        [SerializeField] private string reasonJoin;

        [Header("Requests and former crew")]
        [Tooltip("{from} is the voyage that impressed them.")]
        [SerializeField] private string requestImpressed;
        [Tooltip("{from} is the rival crew they left.")]
        [SerializeField] private string requestDefector;
        [Tooltip("{band} and {morale} they come aboard with.")]
        [SerializeField] private string requestStarts;
        [Tooltip("{count} voyages they still wait.")]
        [SerializeField] private string requestWaits;
        [SerializeField] private string noBunk;
        [Tooltip("{voyage} they left after.")]
        [SerializeField] private string formerLeft;
        [SerializeField] private string formerLetGo;
        [Tooltip("The same two lines for a pilot who went before any voyage was sailed.")]
        [SerializeField] private string formerLeftAtDock;
        [SerializeField] private string formerLetGoAtDock;

        const int Columns = 4, TabCrew = 0, TabRequests = 1, TabFormer = 2, Steps = CrewMorale.Max;
        const float CardWidth = 287f, CardHeight = 334f, CardFace = 204f, StepX = 298f, StepY = 346f;
        const float SceneHeight = 230f, Pad = 28f, RestWidth = 330f, LetGoWidth = 300f;

        struct Item
        {
            public string Id, Name, Callsign, House, Seed;
            public PilotRecord Pilot;
            public PilotMorale Morale;
            public JoinRequest Request;
            public FormerPilot Former;
            public PilotSceneCatalogSO.Entry Scene;
        }

        sealed class CardParts
        {
            public Image Face;
            public Image[] Meter;
            public Image Plate;
            public TMP_Text Band, Of;
        }

        VoyageKit _kit;
        VoyagePickScreen _screen;
        ScreenSwitcher _switcher;
        PaintedCrewSO _painted;
        readonly List<GameObject> _hidden = new();
        readonly List<VoyagePickScreen.Card> _cards = new();
        readonly List<CardParts> _parts = new();
        readonly List<Item> _items = new();
        readonly List<PilotRecord> _crew = new();

        RawImage _scene;
        Image _portrait, _noteBar;
        Texture2D _sceneTexture;
        string _sceneResource;
        TMP_Text _name, _tag, _driveLabel, _driveWords, _temperLabel, _temperWords, _band, _of, _note, _historyLabel, _lineA, _lineB;
        RectTransform _traits, _moraleRow, _noteBox;
        Image[] _meter;
        readonly List<(RectTransform row, TMP_Text delta, TMP_Text words)> _history = new();
        Button _restButton, _letGoButton;
        TMP_Text _restWords, _letGoWords;

        int _tab;
        string _focused, _confirming;

        public bool IsOpen => _screen != null && _screen.IsOpen;

        Color Threat => ColorTrace.Retrace(ColorTrace.Ui, VoyageHudColors.ThreatAuthored);

        // ── Opening ──────────────────────────────────────────────────────────

        /// <summary>Open in the Pilots page's room: the page's own cells and caption are switched off until it closes.</summary>
        /// <summary>Opens the page in its room. <paramref name="under"/> is what the tab drew there (hidden until the
        /// page closes); the tab's own ground stays, so the page stands on it.</summary>
        public void Open(ScreenSwitcher switcher, params GameObject[] under)
        {
            _switcher = switcher;
            if (!Build()) return;
            if (!IsOpen)
            {
                _hidden.Clear();
                foreach (var child in under)
                {
                    if (!child || !child.activeSelf) continue;
                    child.SetActive(false);
                    _hidden.Add(child);
                }
                CrewMoraleStore.Changed += Refresh;
                AccountInventoryStore.Changed += Refresh;
            }
            _tab = TabCrew;
            _focused = _confirming = null;
            _screen.Show();
            _screen.Tick(_tab);
            Refresh();
        }

        /// <summary>The frame the page last closed on, so the tab under it does not also take that frame's Back.</summary>
        public int ClosedFrame { get; private set; } = -1;

        /// <summary>A morale band's authored name.</summary>
        public string BandName(MoraleBand band) => Word(bandNames, (int)band);

        public void Close()
        {
            if (!IsOpen) return;
            ClosedFrame = Time.frameCount;
            CrewMoraleStore.Changed -= Refresh;
            AccountInventoryStore.Changed -= Refresh;
            _screen.Close();
            ReleaseScene();
            foreach (var child in _hidden)
                if (child) child.SetActive(true);
            _hidden.Clear();
        }

        void OnDestroy()
        {
            CrewMoraleStore.Changed -= Refresh;
            AccountInventoryStore.Changed -= Refresh;
            ReleaseScene();
        }

        void Update()
        {
            if (!IsOpen) return;
            _screen.Tick(_tab, PressLetGo);
            var pad = Gamepad.current;
            if (pad != null && pad.buttonWest.wasPressedThisFrame) PressRest();
        }

        bool Build()
        {
            if (_screen != null) return true;
            var style = VoyageBoardStyleSO.Load();
            if (!style) return false;
            var content = VoyageContentSO.Load();
            _kit = new VoyageKit(style, content ? content.Lines : new VoyageLines(), null);
            _painted = PaintedCrewSO.Load();
            _screen = new VoyagePickScreen(_kit, (RectTransform)transform, "CrewMorale", backKey, back, Close, profileKey, PressCta);
            _screen.TabPicked = ShowTab;
            _screen.BuildTabs(prevTabKey, nextTabKey, 3);
            _screen.ViewHeight(2f * StepY - 12f);

            // The bar: Rest and Let go left of Back.
            float backX = VoyagePickScreen.Screen.x - VoyagePickScreen.CtaWidth - 24f - VoyagePickScreen.BackWidth;
            float letGoX = backX - 16f - LetGoWidth, restX = letGoX - 16f - RestWidth;
            var frame = _screen.Frame;
            (_letGoButton, _letGoWords) = _kit.Commit(At("LetGo", frame, letGoX, VoyagePickScreen.BarY, LetGoWidth, VoyagePickScreen.BarHeight),
                letGoKey, letGo, PressLetGo);
            _restButton = _kit.Quiet(At("Rest", frame, restX, VoyagePickScreen.BarY, RestWidth, VoyagePickScreen.BarHeight),
                restKey, rest, PressRest, out _restWords);
            VoyageKit.At((RectTransform)_screen.BarLeft.rectTransform.parent, 0f, VoyagePickScreen.BarY, restX - 24f, VoyagePickScreen.BarHeight);
            BuildPanel();
            return true;
        }

        static RectTransform At(string name, RectTransform parent, float x, float y, float w, float h) =>
            VoyagePickScreen.At(name, parent, x, y, w, h);

        TMP_Text Caps(RectTransform parent, string name, float x, float y, float w, float size, Color color)
        {
            var t = _kit.Label(At(name, parent, x, y, w, size + 8f), size, color);
            VoyageKit.Stretch(t.rectTransform);
            t.overflowMode = TextOverflowModes.Ellipsis;
            return t;
        }

        Image[] Meter(RectTransform parent, float x, float y, float segment, float height)
        {
            var steps = new Image[Steps];
            for (int i = 0; i < Steps; i++)
                steps[i] = VoyageKit.Block(At("Step" + i, parent, x + i * (segment + 2f), y, segment, height), _kit.Light);
            return steps;
        }

        void DrawMeter(Image[] steps, int morale)
        {
            var on = CrewMorale.ThinkingOfLeaving(morale) ? Threat : _kit.Light;
            var off = VoyageKit.Fade(_kit.Outline, 0.9f);
            for (int i = 0; i < steps.Length; i++) steps[i].color = i < morale ? on : off;
        }

        void BuildPanel()
        {
            var p = _screen.Panel;
            float w = VoyagePickScreen.PanelWidth, tw = w - 2f * Pad;
            var picture = At("Scene", p, 0f, 0f, w, SceneHeight);
            picture.gameObject.AddComponent<RectMask2D>();
            _scene = At("Render", picture, 0f, 0f, w, SceneHeight).gameObject.AddComponent<RawImage>();
            _scene.raycastTarget = false;
            _portrait = VoyageKit.CoverBox(At("Portrait", picture, 0f, 0f, w, SceneHeight));
            var fade = At("Fade", picture, 0f, SceneHeight - 90f, w, 90f).gameObject.AddComponent<VoyageGradient>();
            fade.raycastTarget = false;
            fade.Set(VoyageKit.Fade(_kit.Popup, 0f), VoyageKit.Fade(_kit.Popup, 0.4f), VoyageKit.Fade(_kit.Popup, 0.88f), 0.5f);

            _name = _screen.Text(p, "Name", Pad, 0f, tw, 38f, 28f, _kit.Light);
            _tag = _screen.Text(p, "Tag", Pad, 0f, tw, 22f, 15f, _kit.Sub);

            _traits = At("Traits", p, Pad, 0f, tw, 84f);
            float half = (tw - 10f) * 0.5f;
            var drive = At("Drive", _traits, 0f, 0f, half, 84f);
            _kit.Box(drive, VoyageKit.Clear, _screen.Line);
            _driveLabel = Caps(drive, "Label", 12f, 8f, half - 24f, 13f, _kit.Sub);
            _driveWords = _screen.Wrap(drive, "Words", 12f, 32f, half - 24f, 46f, 14f, _kit.Sub);
            var temper = At("Temper", _traits, half + 10f, 0f, half, 84f);
            _kit.Box(temper, VoyageKit.Clear, _screen.Line);
            _temperLabel = Caps(temper, "Label", 12f, 8f, half - 24f, 13f, _kit.Sub);
            _temperWords = _screen.Wrap(temper, "Words", 12f, 32f, half - 24f, 46f, 14f, _kit.Sub);

            _moraleRow = At("Morale", p, Pad, 0f, tw, 28f);
            _band = _screen.Text(_moraleRow, "Band", 0f, 0f, 130f, 28f, 20f, _kit.Light);
            _meter = Meter(_moraleRow, 136f, 9f, 30f, 10f);
            _of = _screen.Text(_moraleRow, "Of", 136f + Steps * 32f + 14f, 3f, 100f, 22f, 15f, _kit.Sub);

            _noteBox = At("Leaving", p, Pad, 0f, tw, 80f);
            VoyageKit.Block(_noteBox, VoyageKit.Fade(Threat, 0.1f));
            _noteBar = VoyageKit.Block(At("Bar", _noteBox, 0f, 0f, 3f, 80f), Threat);
            _note = _screen.Wrap(_noteBox, "Words", 14f, 10f, tw - 28f, 60f, 15f, _kit.Light);

            _historyLabel = Caps(p, "HistoryLabel", Pad, 0f, tw, 13f, _kit.Sub);
            for (int i = 0; i < CrewMorale.HistoryKept; i++)
            {
                var row = At("History" + i, p, Pad, 0f, tw, 22f);
                var delta = _screen.Text(row, "Delta", 0f, 0f, 36f, 22f, 14f, _kit.Light);
                var words = _screen.Text(row, "Words", 36f, 0f, tw - 36f, 22f, 14f, _kit.Sub);
                _history.Add((row, delta, words));
            }
            _lineA = _screen.Wrap(p, "LineA", Pad, 0f, tw, 22f, 15f, _kit.Light);
            _lineB = _screen.Wrap(p, "LineB", Pad, 0f, tw, 22f, 15f, _kit.Sub);
        }

        // ── Drawing ──────────────────────────────────────────────────────────

        void ShowTab(int tab)
        {
            _tab = tab;
            _focused = _confirming = null;
            _screen.Scroll.verticalNormalizedPosition = 1f;
            Refresh();
        }

        static string Word(string[] words, int index) => words != null && index >= 0 && index < words.Length ? words[index] : null;

        static string Count(int n) => n.ToString(CultureInfo.InvariantCulture);

        PilotSceneCatalogSO.Entry SceneOf(string paintedKey, PilotVision callsign)
        {
            if (!scenes) return null;
            if (scenes.TryGet(paintedKey, out var own)) return own;
            return scenes.TryGet(callsign, out var shared) ? shared : null;
        }

        void Gather(CrewMoraleState state)
        {
            _items.Clear();
            switch (_tab)
            {
                case TabCrew:
                    PilotLoadoutStore.GetCrew(_crew);
                    foreach (var pilot in _crew)
                    {
                        var m = state.Of(pilot.Id);
                        if (m == null) continue;
                        _items.Add(new Item
                        {
                            Id = pilot.Id, Name = pilot.DisplayName(), Callsign = pilot.CallsignWord(), Pilot = pilot, Morale = m,
                            House = !string.IsNullOrEmpty(pilot.FactionId) ? FactionCatalog.NameOf(pilot.FactionId) : pilot.FactionName,
                            Seed = string.IsNullOrEmpty(pilot.PaintedKey) ? pilot.Id : pilot.PaintedKey,
                            Scene = SceneOf(pilot.PaintedKey, pilot.Vision()),
                        });
                    }
                    // Lowest morale first; the crew's order inside a morale (List.Sort is not stable, so the index decides).
                    var at = new Dictionary<string, int>();
                    for (int i = 0; i < _items.Count; i++) at[_items[i].Id] = i;
                    _items.Sort((a, b) => a.Morale.Morale != b.Morale.Morale ? a.Morale.Morale.CompareTo(b.Morale.Morale) : at[a.Id].CompareTo(at[b.Id]));
                    break;
                case TabRequests:
                    foreach (var r in state.Requests)
                    {
                        if (r == null || !_painted || !_painted.TryGet(r.Key, out var person)) continue;
                        _items.Add(new Item
                        {
                            Id = r.Key, Request = r, Seed = r.Key, House = person.factionName, Callsign = Callsigns.WordOf(person.callsign),
                            Name = string.IsNullOrEmpty(person.family) ? person.given : person.given + " " + person.family,
                            Scene = SceneOf(r.Key, person.callsign),
                        });
                    }
                    break;
                default:
                    foreach (var f in state.Former)
                    {
                        if (f == null) continue;
                        var vision = Callsigns.TryParse(f.CallsignId, out var v) ? v : PilotVision.None;
                        _items.Add(new Item
                        {
                            Id = f.Id, Former = f, Name = f.Name, Callsign = Callsigns.WordOf(vision), House = f.House,
                            Seed = string.IsNullOrEmpty(f.PaintedKey) ? f.Id : f.PaintedKey, Scene = SceneOf(f.PaintedKey, vision),
                        });
                    }
                    break;
            }
        }

        void Refresh()
        {
            if (!IsOpen) return;
            var state = CrewMoraleStore.State;
            int crew = CrewMoraleStore.CrewCount;
            Gather(state);
            if (_items.Count > 0 && _items.FindIndex(i => i.Id == _focused) < 0) _focused = _items[0].Id;
            if (_items.Count == 0) _focused = null;
            if (_confirming != _focused) _confirming = null;

            VoyageKit.Set(_screen.Kicker, TemplateText.Fill(kicker, "crew", Count(crew), "bunks", Count(state.Bunks)));
            VoyageKit.Set(_screen.Heading, heading);
            _screen.DrawTab(TabCrew, TemplateText.Fill(tabCrew, "count", Count(crew)), _tab == TabCrew);
            _screen.DrawTab(TabRequests, TemplateText.Fill(tabRequests, "count", Count(state.Requests.Count)), _tab == TabRequests);
            _screen.DrawTab(TabFormer, TemplateText.Fill(tabFormer, "count", Count(state.Former.Count)), _tab == TabFormer);

            Item focused = default;
            for (int i = 0; i < _items.Count; i++)
            {
                if (_items[i].Id == _focused) focused = _items[i];
                DrawCard(i, _items[i]);
            }
            for (int i = _items.Count; i < _cards.Count; i++) _cards[i].Root.gameObject.SetActive(false);
            _screen.SizeGrid((_items.Count + Columns - 1) / Columns, StepY);
            VoyageKit.Set(_screen.Hint, null);
            VoyageKit.Set(_screen.BarLeft, _tab == TabCrew ? crewHint
                : _items.Count > 0 ? null : _tab == TabRequests ? requestsEmpty : formerEmpty);
            DrawFile(focused, state);
            DrawBar(focused);
        }

        string TagOf(in Item item, out Color color)
        {
            color = _kit.Light;
            if (item.Morale == null) return null;
            if (CrewMorale.ThinkingOfLeaving(item.Morale.Morale))
            {
                color = Threat;
                return tagLeaving;
            }
            if (item.Morale.Rest)
            {
                color = _kit.Cyan;
                return tagResting;
            }
            if (item.Morale.New) return tagNew;
            return PilotLoadoutStore.Captain?.Id == item.Id ? tagCaptain : null;
        }

        void SetTag(VoyagePickScreen.Card card, CardParts parts, string words, Color color)
        {
            VoyageKit.Set(card.Corner, words);
            card.Corner.color = color;
            bool any = !string.IsNullOrEmpty(words);
            parts.Plate.enabled = any;
            if (!any) return;
            float w = Mathf.Min(CardWidth - 20f, Mathf.Ceil(card.Corner.GetPreferredValues(words).x) + 16f);
            VoyageKit.At((RectTransform)card.Corner.rectTransform.parent, 10f, 10f, w, 22f);
        }

        void DrawCard(int i, Item item)
        {
            while (_cards.Count <= i)
            {
                var c = _screen.NewCard(_screen.Grid, "Pilot" + _cards.Count, CardWidth, CardHeight, CardFace, 18f, null);
                var parts = new CardParts
                {
                    Face = VoyageKit.CoverBox(At("Face", c.Picture, 0f, 0f, CardWidth, CardFace)),
                    Meter = Meter(c.Root, 12f, CardFace + 70f, 24f, 8f),
                    Band = _screen.Text(c.Root, "Band", 12f, CardFace + 88f, 150f, 22f, 14f, _kit.Light),
                    Of = _screen.Text(c.Root, "Of", CardWidth - 112f, CardFace + 88f, 100f, 22f, 14f, _kit.Sub, TextAlignmentOptions.Right),
                };
                // The tag sits on the picture, on a plate as wide as its words, so it reads over any scene.
                parts.Plate = VoyageKit.Block((RectTransform)c.Corner.rectTransform.parent, VoyageKit.Fade(_kit.Popup, 0.82f));
                c.Corner.fontSize = 14f;
                c.Corner.alignment = TextAlignmentOptions.Center;
                _cards.Add(c);
                _parts.Add(parts);
            }
            var card = _cards[i];
            var extra = _parts[i];
            card.Root.gameObject.SetActive(true);
            VoyageKit.At(card.Root, i % Columns * StepX, i / Columns * StepY, CardWidth, CardHeight);
            VoyageKit.ShowCover(extra.Face, item.Scene?.closeUp, new Vector2(CardWidth, CardFace), VoyageKit.FaceFocus);
            VoyageKit.Set(card.Name, item.Name);
            string drive = Word(driveNames, (int)CrewMorale.DriveOf(item.Seed)), temper = Word(temperNames, (int)CrewMorale.TemperOf(item.Seed));

            bool crew = item.Morale != null;
            foreach (var step in extra.Meter) step.gameObject.SetActive(crew);
            if (crew)
            {
                int m = item.Morale.Morale;
                SetTag(card, extra, TagOf(item, out var tagColor), tagColor);
                VoyageKit.Set(card.Line, TemplateText.Fill(cardLine, "callsign", item.Callsign, "drive", drive, "temper", temper));
                DrawMeter(extra.Meter, m);
                VoyageKit.Set(extra.Band, Word(bandNames, (int)CrewMorale.Band(m)));
                extra.Band.color = CrewMorale.ThinkingOfLeaving(m) ? Threat : _kit.Light;
                VoyageKit.Set(extra.Of, TemplateText.Fill(moraleOf, "morale", Count(m)));
            }
            else if (item.Request != null)
            {
                SetTag(card, extra, TemplateText.Fill(item.Request.Defector ? requestDefector : requestImpressed, "from", item.Request.From), _kit.Light);
                VoyageKit.Set(card.Line, TemplateText.Fill(cardLine, "callsign", item.Callsign, "drive", drive, "temper", temper));
                VoyageKit.Set(extra.Band, TemplateText.Fill(requestWaits, "count", Count(item.Request.Waits)));
                extra.Band.color = _kit.Sub;
                VoyageKit.Set(extra.Of, null);
            }
            else
            {
                SetTag(card, extra, null, _kit.Light);
                VoyageKit.Set(card.Line, item.Callsign);
                VoyageKit.Set(extra.Band, FormerLine(item.Former));
                extra.Band.color = _kit.Sub;
                VoyageKit.Set(extra.Of, null);
            }
            _screen.Mark(card, item.Id == _focused, false, item.Former == null, false);
            string id = item.Id;
            card.Button.onClick.RemoveAllListeners();
            card.Button.onClick.AddListener(() =>
            {
                _focused = id;
                Refresh();
            });
        }

        string FormerLine(FormerPilot former)
        {
            if (former == null) return null;
            if (string.IsNullOrEmpty(former.After)) return former.LetGo ? formerLetGoAtDock : formerLeftAtDock;
            return TemplateText.Fill(former.LetGo ? formerLetGo : formerLeft, "voyage", former.After);
        }

        string Reasons(MoraleReason why)
        {
            var words = new List<string>();
            for (int bit = 0; reasonWords != null && bit < reasonWords.Length; bit++)
                if (((int)why & (1 << bit)) != 0 && !string.IsNullOrEmpty(reasonWords[bit])) words.Add(reasonWords[bit]);
            return string.Join(reasonJoin ?? string.Empty, words);
        }

        void DrawFile(Item item, CrewMoraleState state)
        {
            bool any = !string.IsNullOrEmpty(item.Id);
            ShowScene(item.Scene);
            float y = SceneHeight - 24f;
            y = VoyagePickScreen.Place(_name, y, any ? item.Name : null, 4f);
            y = VoyagePickScreen.Place(_tag, y, !any ? null : string.IsNullOrEmpty(item.House) ? item.Callsign
                : TemplateText.Fill(pilotTag, "callsign", item.Callsign, "house", item.House), 14f);

            bool person = any && item.Former == null;
            _traits.gameObject.SetActive(person);
            if (person)
            {
                var drive = CrewMorale.DriveOf(item.Seed);
                var temper = CrewMorale.TemperOf(item.Seed);
                VoyageKit.Set(_driveLabel, TemplateText.Fill(driveLabel, "drive", Word(driveNames, (int)drive)));
                VoyageKit.Set(_driveWords, Word(driveLines, (int)drive));
                VoyageKit.Set(_temperLabel, TemplateText.Fill(temperLabel, "temper", Word(temperNames, (int)temper)));
                VoyageKit.Set(_temperWords, Word(temperLines, (int)temper));
                VoyageKit.At(_traits, Pad, y, _traits.sizeDelta.x, 84f);
                y += 84f + 16f;
            }

            bool crew = item.Morale != null;
            _moraleRow.gameObject.SetActive(crew);
            bool leaving = crew && CrewMorale.ThinkingOfLeaving(item.Morale.Morale);
            if (crew)
            {
                int m = item.Morale.Morale;
                VoyageKit.Set(_band, Word(bandNames, (int)CrewMorale.Band(m)));
                _band.color = leaving ? Threat : _kit.Light;
                DrawMeter(_meter, m);
                VoyageKit.Set(_of, TemplateText.Fill(moraleOf, "morale", Count(m)));
                VoyageKit.At(_moraleRow, Pad, y, _moraleRow.sizeDelta.x, 28f);
                y += 28f + 14f;
            }

            string note = leaving ? TemplateText.Fill(leavingNote, "name", item.Pilot?.GivenName ?? item.Name) : null;
            _noteBox.gameObject.SetActive(!string.IsNullOrEmpty(note));
            if (!string.IsNullOrEmpty(note))
            {
                float width = _noteBox.sizeDelta.x;
                VoyageKit.Set(_note, note);
                float h = Mathf.Ceil(_note.GetPreferredValues(note, width - 28f, 1000f).y) + 22f;
                VoyageKit.At(_noteBox, Pad, y, width, h);
                VoyageKit.At((RectTransform)_note.rectTransform.parent, 14f, 10f, width - 28f, h - 20f);
                VoyageKit.At(_noteBar.rectTransform, 0f, 0f, 3f, h);
                y += h + 16f;
            }

            int shown = 0;
            if (crew)
                foreach (var change in item.Morale.History)
                {
                    if (change == null || shown >= _history.Count) continue;
                    var (row, delta, words) = _history[shown++];
                    row.gameObject.SetActive(true);
                    VoyageKit.Set(delta, change.Delta > 0 ? "+" + Count(change.Delta) : Count(change.Delta));
                    delta.color = change.Delta < 0 ? Threat : _kit.Light;
                    VoyageKit.Set(words, TemplateText.Fill(historyLine, "voyage", change.Name, "why", Reasons(change.Why)));
                }
            y = VoyagePickScreen.Place(_historyLabel, y, shown > 0 ? historyLabel : null, 4f);
            for (int i = 0; i < _history.Count; i++)
            {
                var row = _history[i].row;
                if (i >= shown)
                {
                    row.gameObject.SetActive(false);
                    continue;
                }
                VoyageKit.At(row, Pad, y, row.sizeDelta.x, 22f);
                y += 24f;
            }

            string a = null, b = null;
            if (item.Request != null)
            {
                a = TemplateText.Fill(requestStarts, "band", Word(bandNames, (int)CrewMorale.Band(item.Request.Morale)),
                    "morale", Count(item.Request.Morale));
                b = TemplateText.Fill(requestWaits, "count", Count(item.Request.Waits));
                if (CrewMoraleStore.FreeBunks <= 0 && !string.IsNullOrEmpty(noBunk)) a = noBunk;
            }
            else if (item.Former != null)
                a = FormerLine(item.Former);
            _lineA.color = item.Request != null && CrewMoraleStore.FreeBunks <= 0 ? Threat : _kit.Light;
            y = VoyagePickScreen.Place(_lineA, y, a, 6f);
            VoyagePickScreen.Place(_lineB, y, b, 0f);
        }

        void DrawBar(Item item)
        {
            bool crew = item.Morale != null, request = item.Request != null;
            _restButton.gameObject.SetActive(crew);
            _letGoButton.gameObject.SetActive(crew || request);
            if (crew)
            {
                VoyageKit.Set(_restWords, item.Morale.Rest ? restCancel : rest);
                bool can = CrewMoraleStore.CanLetGo(item.Id);
                _letGoButton.interactable = can;
                VoyageKit.Set(_letGoWords, _confirming == item.Id
                    ? TemplateText.Fill(letGoConfirm, "name", item.Pilot?.GivenName ?? item.Name) : letGo);
                _screen.SetCta(profile, true);
            }
            else if (request)
            {
                _letGoButton.interactable = true;
                VoyageKit.Set(_letGoWords, turnAway);
                _screen.SetCta(welcome, CrewMoraleStore.FreeBunks > 0);
            }
            else _screen.SetCta(null, false);
            _screen.Cta.gameObject.SetActive(crew || request);
        }

        // ── Presses ──────────────────────────────────────────────────────────

        bool TryFocused(out Item item)
        {
            foreach (var i in _items)
                if (i.Id == _focused)
                {
                    item = i;
                    return true;
                }
            item = default;
            return false;
        }

        void PressCta()
        {
            if (!TryFocused(out var item)) return;
            if (item.Request != null)
            {
                CrewMoraleStore.Welcome(item.Request);
                Refresh();
                return;
            }
            if (item.Morale == null) return;
            if (!_switcher) _switcher = FindFirstObjectByType<ScreenSwitcher>(FindObjectsInactive.Include);
            if (_switcher) _switcher.OpenPilotProfile(item.Id);
        }

        void PressRest()
        {
            if (!TryFocused(out var item) || item.Morale == null) return;
            CrewMoraleStore.SetRest(item.Id, !item.Morale.Rest);
            Refresh();
        }

        // Let go is pressed twice: the first press asks, a second on the same pilot lets them go.
        void PressLetGo()
        {
            if (!TryFocused(out var item)) return;
            if (item.Request != null)
            {
                CrewMoraleStore.Decline(item.Request);
                Refresh();
                return;
            }
            if (item.Morale == null || !CrewMoraleStore.CanLetGo(item.Id)) return;
            if (_confirming != item.Id)
            {
                _confirming = item.Id;
                Refresh();
                return;
            }
            _confirming = null;
            CrewMoraleStore.LetGo(item.Id);
            Refresh();
        }

        // ── The focused pilot's scene (loaded only while shown) ──────────────

        void ShowScene(PilotSceneCatalogSO.Entry entry)
        {
            if (entry != null && LoadScene(entry.resource))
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
            VoyageKit.ShowCover(_portrait, entry?.closeUp, new Vector2(VoyagePickScreen.PanelWidth, SceneHeight), VoyageKit.FaceFocus);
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
    }
}
