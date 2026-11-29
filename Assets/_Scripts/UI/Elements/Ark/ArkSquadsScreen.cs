using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Reflex.Attributes;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Ark's SQUADS tab after the quick rework (Shombith, 2026-11-29: "scrap the converter, squads and artifact screen
    /// ... the voyages need the ark and the squad quick"; Docs/MENU_REDESIGN_B.md section 246). No clip and no authored
    /// layout: the page is the window's ground, and this builds its screen at runtime with the Voyage window's kit
    /// (<see cref="VoyageKit"/>) and seat rules (<see cref="VoyageSeats"/>), so the Ark and the Voyages tab change a seat
    /// the same way.
    /// <list type="bullet">
    /// <item><b>The squads</b>, a column on the left: each saved squad (up to <see cref="SquadBook.MaxSquads"/>), the one
    /// that sails next marked; New squad and Remove squad under them.</item>
    /// <item><b>The three seats</b> of the squad that sails: role, who flies it, the hull, its vessel, pilot, element and
    /// artifact. Pressing a seat you may change opens the pick strip.</item>
    /// <item><b>The pick strip</b> under the seats: Vessel, Pilot, Element and Artifact, the seat's choices as tiles. One
    /// press saves the pick into the squad (<see cref="VoyageSeats.Pick"/>), which is what the Voyages tab sails and fills
    /// its AI seats from.</item>
    /// </list>
    /// Every word is a field here or a line of <see cref="VoyageLines"/>; an empty one shows nothing.
    /// </summary>
    public sealed class ArkSquadsScreen : MonoBehaviour, IArkTabPage, IArkTabBack
    {
        // The screen in the board's 1920 x 1080 units, under the Ark's tab row (its foot is y 160).
        static readonly Vector2 Design = new(1920f, 1080f);
        const float Top = 196f, ListX = 40f, ListW = 380f, RowH = 64f, RowStep = 74f;
        const float SeatsX = 460f, SeatW = 440f, SeatStep = 470f, SeatH = 470f, HullY = 64f, HullH = 220f;
        const float StripY = 700f, StripH = 340f, TabW = 180f, CellW = 160f, CellH = 136f, CellGap = 14f;

        [Header("Data")]
        [Tooltip("The fleet the seats pick from (the Hangar's roster).")]
        [SerializeField] private SO_VesselList vessels;
        [Tooltip("Any text in the Ark whose face the screen's words take (the tab row's label).")]
        [SerializeField] private TMP_Text font;

        [Header("Timing")]
        [Tooltip("Seconds after a squad is made or removed before the public squad record is published (friends read it).")]
        [SerializeField, Min(0f)] private float publishDelaySeconds = 2f;
        [Tooltip("Seconds the second press of Remove squad has to land in.")]
        [SerializeField, Min(0.5f)] private float confirmSeconds = 3f;

        [Header("Words")]
        [SerializeField] private string titleWord = "Squads";
        [SerializeField] private string newSquadWord = "New squad";
        [SerializeField] private string removeWord = "Remove squad";
        [SerializeField] private string removeConfirmWord = "Press again to remove";
        [Tooltip("Under the squad that sails next.")]
        [SerializeField] private string sailsWord = "Sails next";
        [Tooltip("Shown while there is no squad.")]
        [SerializeField] private string emptyLine = "No squad yet. Make one, and the Voyages tab sails it.";
        [Tooltip("Refused New squad: the book is full.")]
        [SerializeField] private string fullLine = "You have 4 squads. Remove one first.";
        [Tooltip("A seat that is not yours to change ({owner}).")]
        [SerializeField] private string readOnlyLine = "Only {owner} changes this seat.";
        [Tooltip("Over a seat you may change.")]
        [SerializeField] private string changeWord = "Change";
        [Tooltip("Your name on your own seat while the game does not know it yet.")]
        [SerializeField] private string youName = "You";
        [Tooltip("A new squad's name ({n}: its number). Empty takes the book's default.")]
        [SerializeField] private string newSquadName = "Squad {n}";

        [Inject] HostConnectionDataSO _host;
        [Inject] GameDataSO _gameData;

        VoyageKit _kit;
        VoyageLines _lines;
        VoyageSeats _rules;
        RectTransform _frame;
        Vector2 _fitFor = new(-1f, -1f);

        readonly List<RowView> _rows = new();
        readonly SeatView[] _seats = new SeatView[SavedSquad.SlotCount];
        readonly (TMP_Text text, Image bar)[] _tabs = new (TMP_Text, Image)[4];
        readonly List<CellView> _cells = new();
        readonly List<VoyageSeats.Option> _options = new();
        readonly List<PilotRecord> _crew = new();
        readonly List<string> _ids = new();
        Button _newButton, _removeButton;
        TMP_Text _removeLabel, _status, _stripNote;
        RectTransform _strip, _grid;

        bool _shown;
        int _seat = -1, _kind = VoyageSeats.Vessel;
        float _confirmUntil = -1f, _publishAt = -1f;

        sealed class RowView
        {
            public RectTransform Root;
            public Button Button;
            public TMP_Text Name, Sails;
            public Image Mark;
        }

        sealed class SeatView
        {
            public RectTransform Root;
            public Button Button;
            public TMP_Text Role, Who, Vessel, Pilot, ElementName, Artifact, Change;
            public VoyageSeats.HullView Hull;
            public Image Face, Line;
            public RectTransform Flower;
            public Element FlowerFor = Element.None;
        }

        sealed class CellView
        {
            public RectTransform Root;
            public Button Button;
            public Image Picture, Edge;
            public RectTransform Flower;
            public TMP_Text Name;
        }

        static SquadBook Book => VoyageSeats.Book;
        static SavedSquad Active => Book?.GetActive();
        string MyId => _host && !string.IsNullOrEmpty(_host.LocalPlayerId) ? _host.LocalPlayerId : SquadDirectory.LocalPlayerId;
        string MyName => _host && !string.IsNullOrEmpty(_host.LocalDisplayName) ? _host.LocalDisplayName : youName;

        // ── The tab ──────────────────────────────────────────────────────────

        public void SetPageShown(bool shown)
        {
            _shown = shown;
            if (!shown)
            {
                CloseStrip();
                _confirmUntil = -1f;
                return;
            }
            if (!Build()) return;
            Draw();
        }

        public bool TryBack()
        {
            if (_seat < 0) return false;
            CloseStrip();
            Draw();
            return true;
        }

        void Update()
        {
            if (_frame && transform is RectTransform room && room.rect.size != _fitFor)
            {
                _fitFor = room.rect.size;
                VoyageKit.Fit(_frame, Design);
            }
            // The menu is paused on every screen but Home: unscaled time.
            float now = Time.unscaledTime;
            if (_publishAt >= 0f && now >= _publishAt)
            {
                _publishAt = -1f;
                Publish().Forget();
            }
            if (_confirmUntil >= 0f && now >= _confirmUntil)
            {
                _confirmUntil = -1f;
                if (_shown) Draw();
            }
        }

        void OnDestroy()
        {
            if (_rules != null) _rules.Changed -= Redraw;
        }

        // ── Building ─────────────────────────────────────────────────────────

        bool Build()
        {
            if (_kit != null) return true;
            var content = VoyageContentSO.Load();
            var style = VoyageBoardStyleSO.Load();
            if (!content || !style)
            {
                CSDebug.LogWarning("[ArkSquadsScreen] The voyage content or board style is missing from Resources: no squad screen.");
                return false;
            }
            _lines = content.Lines;
            _kit = new VoyageKit(style, _lines, font);
            _rules = new VoyageSeats(style, _lines, vessels);
            _rules.Changed += Redraw;

            _frame = VoyageKit.Node("SquadsScreen", transform);
            VoyageKit.Fit(_frame, Design);
            BuildList();
            for (int i = 0; i < _seats.Length; i++) _seats[i] = BuildSeat(i);
            BuildStrip();
            return true;
        }

        RectTransform At(string name, float x, float y, float w, float h, Transform parent)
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

        void BuildList()
        {
            var title = _kit.Label(_frame, 18, _kit.Sub);
            VoyageKit.At(title.rectTransform, ListX, Top, ListW, 24f);
            title.text = titleWord ?? string.Empty;
            for (int i = 0; i < SquadBook.MaxSquads; i++)
            {
                int index = i;
                var root = At($"Squad{i}", ListX, Top + 40f + i * RowStep, ListW, RowH, _frame);
                var b = _kit.Plated(root, VoyageKit.Fade(_kit.Popup, 0.78f), true, out _, out _);
                b.onClick.AddListener(() => PickSquad(index));
                var row = new RowView { Root = root, Button = b };
                row.Mark = VoyageKit.Block(At("Mark", 0f, 10f, 3f, RowH - 20f, root), _kit.Cyan);
                row.Name = TextAt(root, 18f, 8f, ListW - 36f, 28f, 22, _kit.Light);
                row.Sails = _kit.Label(root, 12, _kit.Cyan);
                VoyageKit.At(row.Sails.rectTransform, 18f, 38f, ListW - 36f, 18f);
                _rows.Add(row);
            }
            float y = Top + 40f + SquadBook.MaxSquads * RowStep + 12f;
            _newButton = _kit.Quiet(At("New", ListX, y, ListW, 52f, _frame), null, newSquadWord, MakeSquad);
            _removeButton = _kit.Quiet(At("Remove", ListX, y + 64f, ListW, 52f, _frame), null, removeWord, RemoveSquad,
                out _removeLabel);
            _status = TextAt(_frame, ListX, y + 132f, ListW, 72f, 16, _kit.Sub);
            _status.textWrappingMode = TextWrappingModes.Normal;
        }

        SeatView BuildSeat(int seat)
        {
            var root = At($"Seat{seat}", SeatsX + seat * SeatStep, Top, SeatW, SeatH, _frame);
            var v = new SeatView { Root = root };
            // The whole seat is the press: a clear hit area, no card (Shombith: no noisy cards on top of a screen).
            var hit = VoyageKit.Block(root, VoyageKit.Clear, hit: true);
            v.Button = root.gameObject.AddComponent<Button>();
            v.Button.targetGraphic = hit;
            v.Button.onClick.AddListener(() => PressSeat(seat));
            v.Role = _kit.Label(root, 14, _kit.Sub, TextAlignmentOptions.Center);
            VoyageKit.At(v.Role.rectTransform, 0f, 0f, SeatW, 20f);
            v.Who = TextAt(root, 0f, 24f, SeatW, 30f, 22, _kit.Light, TextAlignmentOptions.Center);
            v.Hull = VoyageSeats.HullBox(At("Hull", 20f, HullY, SeatW - 40f, HullH, root));
            v.Vessel = TextAt(root, 0f, HullY + HullH + 10f, SeatW, 34f, 26, _kit.Light, TextAlignmentOptions.Center);
            v.Face = VoyageKit.Picture(At("Face", 60f, HullY + HullH + 54f, 48f, 48f, root));
            v.Pilot = TextAt(root, 120f, HullY + HullH + 62f, SeatW - 140f, 30f, 18, _kit.Light);
            v.Flower = At("FlowerAt", 72f, HullY + HullH + 112f, 24f, 24f, root);
            v.ElementName = TextAt(root, 120f, HullY + HullH + 108f, SeatW - 140f, 28f, 18, _kit.Sub);
            v.Artifact = TextAt(root, 120f, HullY + HullH + 140f, SeatW - 140f, 28f, 16, _kit.Sub);
            v.Line = VoyageKit.Block(At("Line", 40f, SeatH - 4f, SeatW - 80f, 2f, root), _kit.Outline);
            v.Change = _kit.Label(root, 12, _kit.Cyan, TextAlignmentOptions.Center);
            VoyageKit.At(v.Change.rectTransform, 0f, SeatH - 30f, SeatW, 18f);
            return v;
        }

        void BuildStrip()
        {
            _strip = At("Strip", SeatsX, StripY, SeatStep * 2f + SeatW, StripH, _frame);
            VoyageKit.Block(At("Rule", 0f, 0f, SeatStep * 2f + SeatW, 1f, _strip), _kit.Outline);
            string[] words = { _lines?.CardSettingVessel, _lines?.CardSettingPilot, _lines?.CardSettingElement, _lines?.CardSettingArtifact };
            for (int i = 0; i < 4; i++)
            {
                int kind = i;
                var tab = At($"Tab{i}", i * (TabW + 12f), 14f, TabW, 40f, _strip);
                var hit = VoyageKit.Block(tab, VoyageKit.Clear, hit: true);
                var b = tab.gameObject.AddComponent<Button>();
                b.targetGraphic = hit;
                b.onClick.AddListener(() => PickKind(kind));
                _tabs[i] = _kit.Underlined(tab, 18);
                VoyageKit.Stretch((RectTransform)_tabs[i].text.transform.parent.parent);
                _tabs[i].text.text = words[i] ?? string.Empty;
            }
            _stripNote = TextAt(_strip, 4f * (TabW + 12f), 20f, SeatStep * 2f + SeatW - 4f * (TabW + 12f), 30f, 16, _kit.Sub,
                TextAlignmentOptions.Right);

            // The seat's choices: a scrolling grid of tiles.
            var view = At("Choices", 0f, 66f, SeatStep * 2f + SeatW, StripH - 70f, _strip);
            view.gameObject.AddComponent<RectMask2D>();
            VoyageKit.Block(view, VoyageKit.Clear, hit: true);
            var scroll = view.gameObject.AddComponent<ScrollRect>();
            scroll.horizontal = false;
            scroll.movementType = ScrollRect.MovementType.Clamped;
            scroll.scrollSensitivity = 30f;
            _grid = VoyageKit.Node("Grid", view);
            _grid.anchorMin = new Vector2(0f, 1f);
            _grid.anchorMax = Vector2.one;
            _grid.pivot = new Vector2(0.5f, 1f);
            _grid.sizeDelta = Vector2.zero;
            var g = _grid.gameObject.AddComponent<GridLayoutGroup>();
            g.cellSize = new Vector2(CellW, CellH);
            g.spacing = new Vector2(CellGap, CellGap);
            var fit = _grid.gameObject.AddComponent<ContentSizeFitter>();
            fit.verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            scroll.viewport = view;
            scroll.content = _grid;
            _strip.gameObject.SetActive(false);
        }

        CellView Cell(int i)
        {
            while (_cells.Count <= i)
            {
                int index = _cells.Count;
                var root = VoyageKit.Node($"Cell{index}", _grid);
                var c = new CellView { Root = root };
                c.Button = _kit.Plated(root, VoyageKit.Fade(_kit.Popup, 0.78f), true, out _, out c.Edge);
                c.Button.onClick.AddListener(() => PickOption(index));
                c.Picture = VoyageKit.Picture(At("Picture", 10f, 8f, CellW - 20f, CellH - 46f, root));
                c.Flower = At("FlowerAt", (CellW - 48f) / 2f, 22f, 48f, 48f, root);
                c.Name = TextAt(root, 6f, CellH - 34f, CellW - 12f, 28f, 15, _kit.Light, TextAlignmentOptions.Center);
                _cells.Add(c);
            }
            return _cells[i];
        }

        // ── Drawing ──────────────────────────────────────────────────────────

        void Redraw()
        {
            if (_shown) Draw();
        }

        void Draw()
        {
            if (_kit == null) return;
            var book = Book;
            int count = book?.Squads?.Count ?? 0;
            var active = Active;
            for (int i = 0; i < _rows.Count; i++)
            {
                var row = _rows[i];
                bool has = i < count;
                row.Root.gameObject.SetActive(has);
                if (!has) continue;
                var squad = book.Squads[i];
                bool sails = i == book.ActiveIndex;
                VoyageKit.Set(row.Name, _rules.SquadName(squad));
                VoyageKit.Set(row.Sails, sails ? sailsWord : string.Empty);
                row.Mark.enabled = sails;
                row.Name.color = sails ? _kit.Light : _kit.Sub;
            }
            _newButton.interactable = book != null && book.CanAdd();
            bool removable = active != null;
            _removeButton.gameObject.SetActive(removable);
            bool confirming = _confirmUntil >= 0f && Time.unscaledTime < _confirmUntil;
            if (_removeLabel) _removeLabel.text = confirming ? removeConfirmWord : removeWord;
            VoyageKit.Set(_status, active == null ? emptyLine : string.Empty);

            for (int seat = 0; seat < _seats.Length; seat++) DrawSeat(seat, active);
            DrawStrip(active);
        }

        void DrawSeat(int seat, SavedSquad squad)
        {
            var v = _seats[seat];
            v.Root.gameObject.SetActive(squad != null);
            if (squad == null) return;
            var slot = squad.GetSlot(seat);
            var vessel = _rules.VesselOf(slot.Vessel);
            var pilot = _rules.PilotOf(slot, vessel);
            bool editable = VoyageSeats.CanEdit(squad, seat);
            VoyageKit.Set(v.Role, _rules.Role(seat));
            VoyageKit.Set(v.Who, _rules.Who(squad, seat, slot));
            _rules.SetHull(v.Hull, VoyageSeats.HullOf(vessel));
            VoyageKit.Set(v.Vessel, vessel ? vessel.CardName : string.Empty);
            VoyageKit.Show(v.Face, pilot ? pilot.Portrait : null);
            VoyageKit.Set(v.Pilot, VoyageSeats.PilotName(slot, pilot, editable));
            if (v.FlowerFor != slot.Element)
            {
                for (int i = v.Flower.childCount - 1; i >= 0; i--) Destroy(v.Flower.GetChild(i).gameObject);
                VoyageKit.Stretch(VoyageKit.Flower(v.Flower, slot.Element, _kit.Light));
                v.FlowerFor = slot.Element;
            }
            VoyageKit.Set(v.ElementName, _rules.ElementName(slot.Element));
            VoyageKit.Set(v.Artifact, _rules.ArtifactName(slot, vessel, editable));
            bool picked = seat == _seat;
            v.Line.color = picked ? _kit.Cyan : _kit.Outline;
            v.Line.rectTransform.sizeDelta = new Vector2(v.Line.rectTransform.sizeDelta.x, picked ? 3f : 1f);
            VoyageKit.Set(v.Change, editable && !picked ? changeWord : string.Empty);
            v.Button.interactable = true;
        }

        void DrawStrip(SavedSquad squad)
        {
            bool open = squad != null && _seat >= 0;
            _strip.gameObject.SetActive(open);
            if (!open) return;
            bool editable = VoyageSeats.CanEdit(squad, _seat);
            for (int i = 0; i < _tabs.Length; i++)
            {
                _tabs[i].bar.enabled = i == _kind;
                _tabs[i].text.color = i == _kind ? _kit.Light : _kit.Sub;
            }
            VoyageKit.Set(_stripNote, editable ? _rules.Role(_seat)
                : TemplateText.Fill(readOnlyLine, "owner", string.IsNullOrEmpty(squad.OwnerName) ? MyName : squad.OwnerName));
            if (editable) _rules.Offer(_kind, squad, _seat, _options);
            else _options.Clear();
            for (int i = 0; i < _options.Count; i++)
            {
                var o = _options[i];
                var c = Cell(i);
                c.Root.gameObject.SetActive(true);
                VoyageKit.Set(c.Name, o.Name);
                bool element = _kind == VoyageSeats.ElementKind;
                c.Picture.enabled = !element && o.Picture;
                if (c.Picture.enabled) VoyageKit.Show(c.Picture, o.Picture);
                for (int k = c.Flower.childCount - 1; k >= 0; k--) Destroy(c.Flower.GetChild(k).gameObject);
                if (element) VoyageKit.Stretch(VoyageKit.Flower(c.Flower, o.Element, _kit.Light));
                if (c.Edge) c.Edge.color = o.Picked ? _kit.Cyan : _kit.Outline;
                c.Button.interactable = !o.Locked;
            }
            for (int i = _options.Count; i < _cells.Count; i++) _cells[i].Root.gameObject.SetActive(false);
        }

        // ── Presses ──────────────────────────────────────────────────────────

        void PickSquad(int index)
        {
            CloseStrip();
            _confirmUntil = -1f;
            if (!_rules.PickSquad(index)) Draw();   // PickSquad redraws through Changed when it changes the squad
        }

        void PressSeat(int seat)
        {
            if (Active == null) return;
            if (_seat == seat)
            {
                CloseStrip();
            }
            else
            {
                _seat = seat;
                _kind = VoyageSeats.Vessel;
            }
            Draw();
        }

        void PickKind(int kind)
        {
            _kind = kind;
            Draw();
        }

        void PickOption(int index)
        {
            if (_seat < 0 || index < 0 || index >= _options.Count) return;
            var option = _options[index];
            if (option.Locked) return;
            if (!_rules.Pick(_seat, _kind, option)) Draw();
        }

        void CloseStrip()
        {
            _seat = -1;
            _kind = VoyageSeats.Vessel;
        }

        /// <summary>New squad: you in the leader's seat on your last hull, and two AI wingmates on the next hulls of the
        /// fleet; it becomes the squad that sails and the strip opens on Rogue One.</summary>
        void MakeSquad()
        {
            var book = Book;
            if (book == null) return;
            if (!book.CanAdd())
            {
                Refuse(fullLine);
                return;
            }
            var offered = new List<SO_Vessel>();
            if (vessels && vessels.VesselList != null)
                foreach (var v in vessels.VesselList)
                    if (v && !v.IsLocked) offered.Add(v);
            SO_Vessel mine = null;
            if (_gameData && _gameData.selectedVesselClass)
                mine = offered.Find(v => v.Class == _gameData.selectedVesselClass.Value);
            if (!mine && offered.Count > 0) mine = offered[0];
            var cls = mine ? mine.Class : VesselClassType.Squirrel;
            var leader = new SquadSlot(cls, ElementOf(mine, Element.Charge), PilotLoadoutStore.GetPilot(cls))
                .WithMember(MyId, MyName);
            SquadSlot Wingmate(int n)
            {
                int at = offered.Count == 0 ? -1 : (Mathf.Max(0, offered.IndexOf(mine)) + n) % offered.Count;
                var v = at >= 0 ? offered[at] : null;
                return new SquadSlot(v ? v.Class : cls, ElementOf(v, Element.Mass)).WithSeat(SquadSeat.Ai);
            }
            string name = string.IsNullOrEmpty(newSquadName) ? null
                : TemplateText.Fill(newSquadName, "n", (book.Squads.Count + 1).ToString());
            var squad = new SavedSquad(SquadBook.SanitizeName(name, book.Squads.Count), leader, Wingmate(1), Wingmate(2));
            PilotLoadoutStore.GetCrew(_crew);
            _ids.Clear();
            foreach (var p in _crew) if (!string.IsNullOrEmpty(p.Id)) _ids.Add(p.Id);
            squad.FillPilots(_ids);
            book.Add(squad);
            book.TrySetActive(book.Squads.Count - 1);
            Saved();
            _confirmUntil = -1f;
            _seat = 1;
            _kind = VoyageSeats.Vessel;
            Draw();
        }

        /// <summary>Remove squad: the first press asks, a second within <see cref="confirmSeconds"/> removes the squad that
        /// sails.</summary>
        void RemoveSquad()
        {
            var book = Book;
            if (book == null || book.GetActive() == null) return;
            float now = Time.unscaledTime;
            if (_confirmUntil < 0f || now > _confirmUntil)
            {
                _confirmUntil = now + confirmSeconds;
                Draw();
                return;
            }
            _confirmUntil = -1f;
            book.RemoveAt(book.ActiveIndex);
            CloseStrip();
            Saved();
            Draw();
        }

        void Saved()
        {
            UGSDataService.Instance?.SquadRepo?.MarkDirty();
            _publishAt = Time.unscaledTime + publishDelaySeconds;
        }

        async UniTaskVoid Publish()
        {
            var book = Book;
            if (book == null || !SquadDirectory.IsReady) return;
            await SquadDirectory.PublishAsync(SquadMembership.BuildPublicRecord(book, MyName));
        }

        static Element ElementOf(SO_Vessel v, Element fallback) =>
            v && v.PrimaryElement != Element.None && v.PrimaryElement != Element.Omni ? v.PrimaryElement : fallback;

        static void Refuse(string line)
        {
            if (!string.IsNullOrWhiteSpace(line)) ToastNotificationAPI.Show(line, ToastKind.Refusal);
        }
    }
}
