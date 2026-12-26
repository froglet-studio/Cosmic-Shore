using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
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
    /// The Ark's SQUADS tab, in three levels over the hangar still (Shombith, 2026-11-29, Round 2: "I like the Levels idea
    /// of squads ... selecting elements or domain"; Docs/MENU_REDESIGN_B.md section 247). Built at runtime with the Voyage
    /// window's kit (<see cref="VoyageKit"/>) and seat rules (<see cref="VoyageSeats"/>), so the Ark and the Voyages tab
    /// change a seat the same way and every pick saves into the <see cref="SquadBook"/> Voyages sails.
    /// <list type="bullet">
    /// <item><b>Level 1, the squads</b>: one row per saved squad (its name, its domain, its three hulls and their pilots),
    /// and New squad. Opening a squad makes it the one that sails next; its row is solid cyan (Rev 156 C, section 252).</item>
    /// <item><b>Level 2, the seats</b>: the squad's domain (Jade, Ruby or Gold; Blue is not a domain) and its three seats
    /// standing on the hangar's three pads, whose rings take the domain's colour; each seat shows its hull, pilot and
    /// element. Remove squad lives here. Round 3 A (Shombith 2026-11-29, "A is good build A") makes it a live hangar
    /// (<see cref="ArkHangarMotion"/>): the hulls hover and take turns firing their own abilities, the squad chips on the
    /// left launch this squad off and drop the next one in, and a pressed hull lifts before its picker opens. Pressing a
    /// squad's tab is how the player picks the squad that sails: the active tab is solid cyan with "Active"
    /// (<see cref="ArkSquadTabLook"/>), and there is always exactly one.</item>
    /// <item><b>Level 3, one seat's picker</b>: the room veiled, the Vessel, Pilot and Element tabs (Artifact stays locked
    /// for now), the choices as tiles on the left and the seat as picked so far on the right.</item>
    /// </list>
    /// B on a pad, or Escape, steps one level back (<see cref="IArkTabBack"/>). Every word is a field here or a line of
    /// <see cref="VoyageLines"/>; an empty one shows nothing.
    /// </summary>
    public sealed class ArkSquadsScreen : MonoBehaviour, IArkTabPage, IArkTabBack
    {
        const int ListLevel = 1, SeatsLevel = 2, PickLevel = 3;

        // The screen in the board's 1920 x 1080 units, the room still's own frame; the Ark's tab row ends at y 160.
        static readonly Vector2 Design = new(1920f, 1080f);
        const float Left = 58f, Top = 196f;
        // Level 1: the squad rows, centred.
        const float RowX = 420f, RowW = 1080f, RowH = 150f, RowStep = 166f, RowTop = 250f;
        // Level 2: the hangar still's three pad rings (centre x, centre y, width, height), left, middle, right.
        static readonly Vector4[] Pads =
        {
            new(630f, 580f, 238f, 104f),
            new(954f, 699f, 261f, 108f),
            new(1290f, 591f, 238f, 104f),
        };
        const float SeatW = 340f, SeatAbovePad = 300f, SeatBelowPad = 200f;
        // Level 3: the tabs, the choices and the preview.
        const float TabY = 300f, TabW = 200f, TabGap = 24f;
        const float GridY = 364f, GridW = 880f, GridH = 660f, CellW = 205f, CellH = 170f, CellGap = 13f;
        const float PreviewX = 1000f, PreviewY = 230f, PreviewW = 860f;

        static readonly Domains[] SquadDomains = { Domains.Jade, Domains.Ruby, Domains.Gold };

        [Header("Data")]
        [Tooltip("The fleet the seats pick from (the Hangar's roster).")]
        [SerializeField] private SO_VesselList vessels;
        [Tooltip("Any text in the Ark whose face the screen's words take (the tab row's label).")]
        [SerializeField] private TMP_Text font;

        [Header("Live hangar")]
        [Tooltip("The fleet's prefabs: each hull's four ability icons come from its own HUD (as the Hangar's Abilities tab reads them).")]
        [SerializeField] private VesselPrefabContainer prefabs;
        [Tooltip("How the squad's hulls hover, fire their abilities, drop onto the pads and launch (Round 3 A).")]
        [SerializeField] private ArkHangarMotion.Tuning motion = new();
        [Tooltip("Each hull's 2D flipbook, rendered from its model: an idle loop (wings beat) and one clip per element " +
                 "ability; its domain layer takes the squad's domain colour from the worn colour set (Shombith, 2026-11-29).")]
        [SerializeField] private ArkSquadFlipbooksSO flipbooks;

        [Header("Timing")]
        [Tooltip("Seconds after a squad is made, removed or changes domain before the public squad record is published (friends read it).")]
        [SerializeField, Min(0f)] private float publishDelaySeconds = 2f;
        [Tooltip("Seconds the second press of Remove squad has to land in.")]
        [SerializeField, Min(0.5f)] private float confirmSeconds = 3f;

        [Header("Words")]
        [SerializeField] private string titleWord = "Squads";
        [Tooltip("Under the title on each level ({level} of {levels}).")]
        [SerializeField] private string levelLine = "Level {level} of {levels}";
        [Tooltip("Level 3's line under the seat ({level}, {levels}, {squad}).")]
        [SerializeField] private string pickLevelLine = "Level {level} of {levels} / {squad}";
        [Tooltip("Back from the seats to the squads.")]
        [SerializeField] private string backToSquadsWord = "< Squads";
        [Tooltip("Back from a seat's picker to the seats.")]
        [SerializeField] private string backToSeatsWord = "< Seats";
        [SerializeField] private string newSquadWord = "+ New squad";
        [SerializeField] private string removeWord = "Remove squad";
        [SerializeField] private string removeConfirmWord = "Press again to remove";
        [Tooltip("On the squad that sails next.")]
        [SerializeField] private string sailsWord = "Sails next";
        [Tooltip("On the active squad's tab, on the seats: pressing a squad's tab makes it the one that sails.")]
        [SerializeField] private string activeWord = "Active";
        [SerializeField] private string jadeWord = "Jade";
        [SerializeField] private string rubyWord = "Ruby";
        [SerializeField] private string goldWord = "Gold";
        [Tooltip("The Artifact tab while artifacts are locked.")]
        [SerializeField] private string artifactLockedWord = "Artifact (locked)";
        [Tooltip("Under the seat as picked so far, on the picker.")]
        [SerializeField] private string elementNote = "The element picks the seat's AI: one per vessel per element.";
        [Tooltip("Shown while there is no squad.")]
        [SerializeField] private string emptyLine = "No squad yet. Make one, and the Voyages tab sails it.";
        [Tooltip("Refused New squad: the book is full.")]
        [SerializeField] private string fullLine = "You have 4 squads. Remove one first.";
        [Tooltip("A seat that is not yours to change ({owner}).")]
        [SerializeField] private string readOnlyLine = "Only {owner} changes this seat.";
        [Tooltip("Refused domain change on a squad you joined ({owner}).")]
        [SerializeField] private string domainReadOnlyLine = "Only {owner} changes this squad's domain.";
        [Tooltip("Your name on your own seat while the game does not know it yet.")]
        [SerializeField] private string youName = "You";
        [Tooltip("A new squad's name ({n}: its number). Empty takes the book's default.")]
        [SerializeField] private string newSquadName = "Squad {n}";

        [Header("Starter squad")]
        [Tooltip("A second squad every player gets once, beside the one they made (Shombith, 2026-11-29: \"there should be " +
                 "two squads on default ... second with swordfish, tigermoth and thresher\"). Leader, Rogue One, Rogue Two.")]
        [SerializeField] private VesselClassType[] starterVessels =
            { VesselClassType.Swordfish, VesselClassType.TigerMoth, VesselClassType.Thresher };
        [Tooltip("The starter squad's name. Empty takes the book's default.")]
        [SerializeField] private string starterSquadName = "Strike Wing";

        [Inject] HostConnectionDataSO _host;
        [Inject] GameDataSO _gameData;

        VoyageKit _kit;
        VoyageLines _lines;
        VoyageSeats _rules;
        RectTransform _frame;
        Vector2 _fitFor = new(-1f, -1f);

        // Level 1.
        RectTransform _listLevel;
        TMP_Text _listLevelLine, _status;
        readonly List<RowView> _rows = new();
        RectTransform _newRoot;
        Button _newButton;

        // Level 2.
        RectTransform _seatsLevel;
        TMP_Text _squadName, _sailsMark, _seatsLevelLine, _removeLabel;
        readonly List<DomainChip> _chips = new();
        readonly SeatView[] _seats = new SeatView[SavedSquad.SlotCount];
        readonly List<SquadChip> _squadChips = new();
        readonly VesselClassType[] _onPads = new VesselClassType[SavedSquad.SlotCount];
        ArkHangarMotion _motion;
        Button _removeButton;

        // Level 3.
        RectTransform _pickLevel;
        TMP_Text _seatTitle, _pickLevelLine, _previewVessel, _previewPilot, _previewElement, _previewNote;
        readonly (TMP_Text text, Image bar, Button button)[] _tabs = new (TMP_Text, Image, Button)[4];
        RectTransform _grid, _previewFlower;
        VoyageSeats.HullView _previewHull;
        Image _previewFace;
        Element _previewFlowerFor = Element.None;
        readonly List<CellView> _cells = new();
        readonly List<VoyageSeats.Option> _options = new();

        readonly List<PilotRecord> _crew = new();
        readonly List<string> _ids = new();

        bool _shown;
        int _level = ListLevel, _seat = -1, _kind = VoyageSeats.Vessel;
        float _confirmUntil = -1f, _publishAt = -1f;

        sealed class RowView
        {
            public RectTransform Root;
            public Image Plate, Edge;
            public TMP_Text Name, Sails, DomainName;
            public VoyageRing Dot;
            public readonly VoyageSeats.HullView[] Hulls = new VoyageSeats.HullView[SavedSquad.SlotCount];
            public readonly Image[] Faces = new Image[SavedSquad.SlotCount];
        }

        sealed class DomainChip
        {
            public Domains Domain;
            public Image Edge;
            public VoyageRing Dot;
            public TMP_Text Words;
        }

        sealed class SquadChip
        {
            public RectTransform Root;
            public Image Plate, Edge;
            public VoyageRing Dot;
            public TMP_Text Name, Mark;
        }

        sealed class SeatView
        {
            public RectTransform Root;
            public VoyageRing Ring;
            public TMP_Text Vessel, Pilot, ElementName, Who;
            public VoyageSeats.HullView Hull;
            public Image Face;
            public RectTransform Flower;
            public Element FlowerFor = Element.None;
        }

        sealed class CellView
        {
            public RectTransform Root;
            public Button Button;
            public Image Picture, Edge;
            public RectTransform Flower;
            public TMP_Text Name, Note;
        }

        static SquadBook Book => VoyageSeats.Book;
        static SavedSquad Active => Book?.GetActive();

        Color RowPlate => VoyageKit.Fade(_kit.Popup, 0.62f);
        Color ChipPlate => VoyageKit.Fade(_kit.Popup, 0.78f);

        /// <summary>A squad's tab or row, active (solid cyan, Rev 156 C) or idle.</summary>
        ArkSquadTabLook Look(bool active, Color idlePlate, Color idleWords, Color domain, bool idleDotFilled) =>
            ArkSquadTabLook.For(active, idlePlate, idleWords, _kit.Cyan, _kit.CtaText, _kit.Outline, domain, idleDotFilled);
        string MyId => _host && !string.IsNullOrEmpty(_host.LocalPlayerId) ? _host.LocalPlayerId : SquadDirectory.LocalPlayerId;
        string MyName => _host && !string.IsNullOrEmpty(_host.LocalDisplayName) ? _host.LocalDisplayName : youName;

        // ── The tab ──────────────────────────────────────────────────────────

        public void SetPageShown(bool shown)
        {
            _shown = shown;
            if (!shown)
            {
                _level = ListLevel;
                _seat = -1;
                _confirmUntil = -1f;
                return;
            }
            if (!Build()) return;
            SeedStarters();
            Draw();
        }

        const string StarterSeededKey = "ark.squads.starter.v1";

        /// <summary>
        /// Once per player: with no squad, the first one (you and two wingmates, as New squad makes it); then the starter
        /// squad on <see cref="starterVessels"/>, when the book has room. Seeded once, so a squad the player removes stays
        /// removed.
        /// </summary>
        void SeedStarters()
        {
            var book = Book;
            if (book == null) return;
            bool changed = false;
            if (book.Squads == null || book.Squads.Count == 0)
            {
                MakeSquad();
                _level = ListLevel;
                changed = true;
            }
            bool seeded = false;
            try { seeded = PlayerPrefs.GetInt(StarterSeededKey, 0) == 1; } catch (System.Exception) { }
            if (!seeded && book.CanAdd() && starterVessels is { Length: SavedSquad.SlotCount })
            {
                int active = book.ActiveIndex;
                var slots = new SquadSlot[SavedSquad.SlotCount];
                for (int i = 0; i < slots.Length; i++)
                {
                    var v = _rules.VesselOf(starterVessels[i]);
                    var slot = new SquadSlot(starterVessels[i], ElementOf(v, i == 0 ? Element.Charge : Element.Mass));
                    slots[i] = i == 0 ? slot.WithMember(MyId, MyName) : slot.WithSeat(SquadSeat.Ai);
                }
                var squad = new SavedSquad(SquadBook.SanitizeName(starterSquadName, book.Squads.Count), slots[0], slots[1], slots[2]);
                PilotLoadoutStore.GetCrew(_crew);
                _ids.Clear();
                foreach (var p in _crew) if (!string.IsNullOrEmpty(p.Id)) _ids.Add(p.Id);
                squad.FillPilots(_ids);
                book.Add(squad);
                book.TrySetActive(active);   // the squad that sailed still sails
                PlayerPrefs.SetInt(StarterSeededKey, 1);
                changed = true;
            }
            if (changed) Saved();
        }

        public bool TryBack()
        {
            if (_level == PickLevel) GoTo(SeatsLevel);
            else if (_level == SeatsLevel) GoTo(ListLevel);
            else return false;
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
            if (_shown && _level == SeatsLevel) _motion?.Tick(now);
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
            _listLevel = Level("Squads");
            _seatsLevel = Level("Seats");
            _pickLevel = Level("Seat");
            _motion = new ArkHangarMotion(motion, prefabs, flipbooks, SavedSquad.SlotCount);
            BuildList();
            BuildSeats();
            BuildPicker();
            return true;
        }

        RectTransform Level(string name)
        {
            var rt = VoyageKit.Node(name, _frame);
            VoyageKit.Stretch(rt);
            return rt;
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
            return t;
        }

        /// <summary>A press with no plate: a clear hit area over <paramref name="rt"/>.</summary>
        static Button Hit(RectTransform rt, UnityEngine.Events.UnityAction onClick)
        {
            var hit = VoyageKit.Block(rt, VoyageKit.Clear, hit: true);
            var b = rt.gameObject.AddComponent<Button>();
            b.targetGraphic = hit;
            b.onClick.AddListener(onClick);
            return b;
        }

        /// <summary>A level's back word (top left), a press of its own.</summary>
        void BackWord(Transform parent, string words, int to)
        {
            var rt = At("Back", Left, Top - 40f, 260f, 32f, parent);
            Hit(rt, () => GoTo(to));
            var t = _kit.Label(rt, 14, _kit.Sub);
            VoyageKit.Stretch(t.rectTransform);
            t.text = words ?? string.Empty;
        }

        void BuildList()
        {
            TextAt(_listLevel, Left, Top, 600f, 52f, 40, _kit.Light).text = titleWord ?? string.Empty;
            _listLevelLine = LabelAt(_listLevel, Left, Top + 54f, 600f, 22f, 13, _kit.Sub);
            for (int i = 0; i < SquadBook.MaxSquads; i++)
            {
                int index = i;
                var root = At($"Squad{i}", RowX, RowTop + i * RowStep, RowW, RowH, _listLevel);
                var b = _kit.Plated(root, RowPlate, true, out var plate, out var edge);
                b.onClick.AddListener(() => OpenSquad(index));
                var row = new RowView { Root = root, Plate = plate, Edge = edge };
                row.Name = TextAt(root, 32f, 30f, 330f, 36f, 28, _kit.Light);
                row.Sails = _kit.Label(root, 12, _kit.Cyan, TextAlignmentOptions.Right);
                VoyageKit.At(row.Sails.rectTransform, RowW - 232f, 12f, 210f, 18f);
                var dot = At("Dot", 34f, 90f, 14f, 14f, root);
                row.Dot = dot.gameObject.AddComponent<VoyageRing>();
                row.Dot.raycastTarget = false;
                row.Dot.Width = 2f;
                row.DomainName = _kit.Label(root, 14, _kit.Sub);
                VoyageKit.At(row.DomainName.rectTransform, 58f, 86f, 200f, 22f);
                for (int s = 0; s < SavedSquad.SlotCount; s++)
                {
                    float x = 400f + s * 220f;
                    row.Hulls[s] = VoyageSeats.HullBox(At($"Hull{s}", x, 22f, 140f, 106f, root));
                    row.Faces[s] = VoyageKit.Picture(At($"Face{s}", x + 146f, 50f, 52f, 52f, root));
                }
                _rows.Add(row);
            }
            _newRoot = At("New", RowX, RowTop, RowW, 56f, _listLevel);
            _newButton = _kit.Quiet(_newRoot, null, newSquadWord, MakeSquad);
            _status = TextAt(_listLevel, RowX, RowTop, RowW, 40f, 18, _kit.Sub, TextAlignmentOptions.Center);
        }

        void BuildSeats()
        {
            BackWord(_seatsLevel, backToSquadsWord, ListLevel);
            _squadName = TextAt(_seatsLevel, Left, Top, 700f, 52f, 40, _kit.Light);
            _seatsLevelLine = LabelAt(_seatsLevel, Left, Top + 54f, 600f, 22f, 13, _kit.Sub);
            for (int i = 0; i < SquadDomains.Length; i++)
            {
                var domain = SquadDomains[i];
                var root = At("Domain" + domain, Left + i * 162f, Top + 90f, 150f, 44f, _seatsLevel);
                var b = _kit.Plated(root, VoyageKit.Fade(_kit.Popup, 0.78f), true, out _, out var edge);
                b.onClick.AddListener(() => PickDomain(domain));
                var chip = new DomainChip { Domain = domain, Edge = edge };
                var dot = At("Dot", 18f, 16f, 12f, 12f, root);
                chip.Dot = dot.gameObject.AddComponent<VoyageRing>();
                chip.Dot.raycastTarget = false;
                chip.Dot.Width = 2f;
                chip.Words = _kit.Label(root, 14, _kit.Light);
                VoyageKit.At(chip.Words.rectTransform, 40f, 11f, 104f, 22f);
                _chips.Add(chip);
            }
            _sailsMark = LabelAt(_seatsLevel, Left, Top + 148f, 400f, 20f, 12, _kit.Cyan);

            for (int seat = 0; seat < _seats.Length; seat++)
            {
                int index = seat;
                var pad = Pads[seat];
                var root = At($"Seat{seat}", pad.x - SeatW / 2f, pad.y - SeatAbovePad, SeatW, SeatAbovePad + SeatBelowPad,
                    _seatsLevel);
                Hit(root, () => PressSeat(index));
                var v = new SeatView { Root = root };
                // The pad's ring in the squad's domain, laid over the still's own ring.
                var ring = At("Ring", SeatW / 2f - pad.z / 2f, SeatAbovePad - pad.w / 2f, pad.z, pad.w, root);
                v.Ring = ring.gameObject.AddComponent<VoyageRing>();
                v.Ring.raycastTarget = false;
                v.Ring.Width = 5f;
                var hull = At("Hull", 30f, 40f, SeatW - 60f, 210f, root);
                v.Hull = VoyageSeats.HullBox(hull);
                float y = SeatAbovePad + pad.w / 2f + 8f;
                v.Vessel = TextAt(root, 0f, y, SeatW, 34f, 26, _kit.Light, TextAlignmentOptions.Center);
                v.Face = VoyageKit.Picture(At("Face", 40f, y + 40f, 40f, 40f, root));
                v.Pilot = TextAt(root, 90f, y + 46f, SeatW - 100f, 28f, 18, _kit.Light);
                v.Flower = At("FlowerAt", 48f, y + 90f, 24f, 24f, root);
                v.ElementName = TextAt(root, 90f, y + 88f, SeatW - 100f, 28f, 18, _kit.Sub);
                v.Who = _kit.Label(root, 12, _kit.Sub, TextAlignmentOptions.Center);
                VoyageKit.At(v.Who.rectTransform, 0f, y + 124f, SeatW, 18f);
                _seats[seat] = v;
                _motion.AddSeat(seat, hull, _kit);
            }

            // The squads, to switch between them without going back: the hulls on the pads launch and the next three drop in.
            for (int i = 0; i < SquadBook.MaxSquads; i++)
            {
                int index = i;
                var root = At($"Squad{i}", Left, Top + 190f + i * 54f, 300f, 44f, _seatsLevel);
                var b = _kit.Plated(root, ChipPlate, true, out var plate, out var edge);
                b.onClick.AddListener(() => SwitchSquad(index));
                var chip = new SquadChip { Root = root, Plate = plate, Edge = edge };
                var dot = At("Dot", 18f, 16f, 12f, 12f, root);
                chip.Dot = dot.gameObject.AddComponent<VoyageRing>();
                chip.Dot.raycastTarget = false;
                chip.Dot.Width = 2f;
                chip.Name = _kit.Label(root, 14, _kit.Light);
                VoyageKit.At(chip.Name.rectTransform, 40f, 11f, 170f, 22f);
                chip.Mark = _kit.Label(root, 12, _kit.Cyan, TextAlignmentOptions.Right);
                VoyageKit.At(chip.Mark.rectTransform, 200f, 12f, 86f, 20f);
                _squadChips.Add(chip);
            }

            _removeButton = _kit.Quiet(At("Remove", Left, Design.y - 100f, 300f, 52f, _seatsLevel), null, removeWord,
                RemoveSquad, out _removeLabel);
        }

        void BuildPicker()
        {
            // The room behind is veiled while a seat is picked, so the tiles read.
            var veil = VoyageKit.Node("Veil", _pickLevel);
            VoyageKit.Stretch(veil);
            VoyageKit.Block(veil, VoyageKit.Fade(_kit.Popup, 0.62f), hit: true);
            BackWord(_pickLevel, backToSeatsWord, SeatsLevel);
            _seatTitle = TextAt(_pickLevel, Left, Top, 700f, 52f, 40, _kit.Light);
            _pickLevelLine = LabelAt(_pickLevel, Left, Top + 54f, 800f, 22f, 13, _kit.Sub);

            string[] words =
            {
                _lines?.CardSettingVessel, _lines?.CardSettingPilot, _lines?.CardSettingElement, artifactLockedWord,
            };
            for (int i = 0; i < _tabs.Length; i++)
            {
                int kind = i;
                var tab = At($"Tab{i}", Left + i * (TabW + TabGap), TabY, TabW, 40f, _pickLevel);
                var b = Hit(tab, () => PickKind(kind));
                var (text, bar) = _kit.Underlined(tab, 18, TextAnchor.MiddleLeft);
                VoyageKit.Stretch((RectTransform)text.transform.parent.parent);
                text.text = words[i] ?? string.Empty;
                // Artifacts are locked for now: the tab shows, dimmed, and takes no press.
                b.interactable = i != VoyageSeats.Artifact;
                _tabs[i] = (text, bar, b);
            }

            // The seat's choices: a scrolling grid of tiles.
            var view = At("Choices", Left, GridY, GridW, GridH, _pickLevel);
            view.gameObject.AddComponent<KitRectMask2D>();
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

            // The seat as picked so far: a big hull, its name, the pilot and the element.
            var preview = At("Preview", PreviewX, PreviewY, PreviewW, 800f, _pickLevel);
            _previewHull = VoyageSeats.HullBox(At("Hull", 60f, 0f, PreviewW - 120f, 420f, preview));
            _previewVessel = TextAt(preview, 0f, 436f, PreviewW, 52f, 40, _kit.Light, TextAlignmentOptions.Center);
            _previewFace = VoyageKit.Picture(At("Face", 230f, 510f, 88f, 88f, preview));
            _previewPilot = TextAt(preview, 340f, 534f, 420f, 36f, 26, _kit.Light);
            _previewFlower = At("FlowerAt", 250f, 624f, 48f, 48f, preview);
            _previewElement = TextAt(preview, 340f, 630f, 420f, 36f, 24, _kit.Sub);
            _previewNote = TextAt(preview, 80f, 700f, PreviewW - 160f, 60f, 17, _kit.Sub, TextAlignmentOptions.Center);
            _previewNote.textWrappingMode = TextWrappingModes.Normal;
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
                c.Picture = VoyageKit.Picture(At("Picture", 12f, 10f, CellW - 24f, CellH - 64f, root));
                c.Flower = At("FlowerAt", (CellW - 56f) / 2f, 26f, 56f, 56f, root);
                c.Name = TextAt(root, 8f, CellH - 52f, CellW - 16f, 26f, 16, _kit.Light, TextAlignmentOptions.Center);
                c.Note = TextAt(root, 8f, CellH - 26f, CellW - 16f, 20f, 12, _kit.Sub, TextAlignmentOptions.Center);
                _cells.Add(c);
            }
            return _cells[i];
        }

        // ── Drawing ──────────────────────────────────────────────────────────

        void Redraw()
        {
            if (_shown) Draw();
        }

        void GoTo(int level)
        {
            if (level == SeatsLevel && _level == ListLevel) _motion?.Enter(Time.unscaledTime);
            _level = level;
            if (level != PickLevel) _kind = VoyageSeats.Vessel;
            if (level == ListLevel) _seat = -1;
            _confirmUntil = -1f;
            Draw();
        }

        string LevelLine(int level, string squad = null) => TemplateText.Fill(squad == null ? levelLine : pickLevelLine,
            "level", level.ToString(), "levels", PickLevel.ToString(), "squad", squad);

        void Draw()
        {
            if (_kit == null) return;
            var active = Active;
            if (_level != ListLevel && active == null) _level = ListLevel;
            _listLevel.gameObject.SetActive(_level == ListLevel);
            _seatsLevel.gameObject.SetActive(_level == SeatsLevel);
            _pickLevel.gameObject.SetActive(_level == PickLevel);
            if (_level == ListLevel) DrawList();
            else if (_level == SeatsLevel) DrawSeats(active);
            else DrawPicker(active);
        }

        Color DomainColor(Domains domain) =>
            ToyFactory.DomainAccentColor(_gameData ? _gameData.ThemeManagerData : null, domain);

        string DomainName(Domains domain) => domain switch
        {
            Domains.Ruby => rubyWord,
            Domains.Gold => goldWord,
            _ => jadeWord,
        };

        /// <summary>A squad's domain as this screen offers it: Jade, Ruby or Gold (an older squad on any other reads as Jade).</summary>
        static Domains SquadDomain(SavedSquad squad) =>
            squad != null && System.Array.IndexOf(SquadDomains, squad.Domain) >= 0 ? squad.Domain : Domains.Jade;

        void DrawList()
        {
            VoyageKit.Set(_listLevelLine, LevelLine(ListLevel));
            var book = Book;
            int count = book?.Squads?.Count ?? 0;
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
                var domain = SquadDomain(squad);
                var look = Look(sails, RowPlate, _kit.Light, DomainColor(domain), true);
                row.Plate.color = look.Plate;
                if (row.Edge) row.Edge.color = look.Edge;
                row.Name.color = look.Words;
                row.Sails.color = look.Mark;
                row.DomainName.color = sails ? look.Words : _kit.Sub;
                row.Dot.Set(look.DotLine, look.DotFill);
                VoyageKit.Set(row.DomainName, DomainName(domain));
                for (int s = 0; s < SavedSquad.SlotCount; s++)
                {
                    var slot = squad.GetSlot(s);
                    var vessel = _rules.VesselOf(slot.Vessel);
                    _rules.SetHull(row.Hulls[s], VoyageSeats.HullOf(vessel));
                    var pilot = _rules.PilotOf(slot, vessel);
                    VoyageKit.Show(row.Faces[s], pilot ? pilot.Portrait : null);
                }
            }
            float y = RowTop + count * RowStep;
            _newRoot.anchoredPosition = new Vector2(RowX, -y);
            _newRoot.gameObject.SetActive(book != null);
            _newButton.interactable = book != null && book.CanAdd();
            VoyageKit.At(_status.rectTransform, RowX, y + 72f, RowW, 40f);
            VoyageKit.Set(_status, count == 0 ? emptyLine : string.Empty);
        }

        void DrawSeats(SavedSquad squad)
        {
            VoyageKit.Set(_squadName, _rules.SquadName(squad));
            VoyageKit.Set(_seatsLevelLine, LevelLine(SeatsLevel));
            VoyageKit.Set(_sailsMark, sailsWord);
            var domain = SquadDomain(squad);
            foreach (var chip in _chips)
            {
                bool on = chip.Domain == domain;
                var color = DomainColor(chip.Domain);
                chip.Dot.Set(color, on ? color : VoyageKit.Fade(color, 0f));
                if (chip.Edge) chip.Edge.color = on ? _kit.Cyan : _kit.Outline;
                chip.Words.color = on ? _kit.Light : _kit.Sub;
                VoyageKit.Set(chip.Words, DomainName(chip.Domain));
            }
            var padColor = DomainColor(domain);
            var book = Book;
            int count = book?.Squads?.Count ?? 0;
            for (int i = 0; i < _squadChips.Count; i++)
            {
                var chip = _squadChips[i];
                bool has = i < count;
                chip.Root.gameObject.SetActive(has);
                if (!has) continue;
                var other = book.Squads[i];
                bool on = i == book.ActiveIndex;
                var look = Look(on, ChipPlate, _kit.Sub, DomainColor(SquadDomain(other)), false);
                chip.Plate.color = look.Plate;
                if (chip.Edge) chip.Edge.color = look.Edge;
                chip.Name.color = look.Words;
                chip.Mark.color = look.Mark;
                chip.Dot.Set(look.DotLine, look.DotFill);
                VoyageKit.Set(chip.Name, _rules.SquadName(other));
                VoyageKit.Set(chip.Mark, on ? activeWord : string.Empty);
            }
            for (int seat = 0; seat < _seats.Length; seat++)
                _onPads[seat] = squad.GetSlot(seat).Vessel;
            _motion.SetSquad(_onPads, padColor);
            for (int seat = 0; seat < _seats.Length; seat++)
            {
                var v = _seats[seat];
                var slot = squad.GetSlot(seat);
                var vessel = _rules.VesselOf(slot.Vessel);
                var pilot = _rules.PilotOf(slot, vessel);
                bool editable = VoyageSeats.CanEdit(squad, seat);
                v.Ring.Set(padColor, VoyageKit.Fade(padColor, 0.12f));
                if (!flipbooks || !flipbooks.TryGet(slot.Vessel, out _))   // a flipbook hull is drawn by the motion
                    _rules.SetHull(v.Hull, VoyageSeats.HullOf(vessel));
                VoyageKit.Set(v.Vessel, vessel ? vessel.CardName : string.Empty);
                VoyageKit.Show(v.Face, pilot ? pilot.Portrait : null);
                VoyageKit.Set(v.Pilot, VoyageSeats.PilotName(slot, pilot, editable));
                SetFlower(v.Flower, ref v.FlowerFor, slot.Element);
                VoyageKit.Set(v.ElementName, _rules.ElementName(slot.Element));
                VoyageKit.Set(v.Who, _rules.Who(squad, seat, slot));
            }
            bool confirming = _confirmUntil >= 0f && Time.unscaledTime < _confirmUntil;
            if (_removeLabel) _removeLabel.text = confirming ? removeConfirmWord : removeWord;
        }

        void DrawPicker(SavedSquad squad)
        {
            if (_seat < 0)
            {
                _level = SeatsLevel;
                Draw();
                return;
            }
            VoyageKit.Set(_seatTitle, _rules.Role(_seat));
            VoyageKit.Set(_pickLevelLine, LevelLine(PickLevel, _rules.SquadName(squad)));
            for (int i = 0; i < _tabs.Length; i++)
            {
                bool on = i == _kind;
                _tabs[i].bar.enabled = on;
                _tabs[i].text.color = on ? _kit.Light : i == VoyageSeats.Artifact ? _kit.Disabled : _kit.Sub;
            }

            var slot = squad.GetSlot(_seat);
            var vessel = _rules.VesselOf(slot.Vessel);
            var pilot = _rules.PilotOf(slot, vessel);
            _rules.SetHull(_previewHull, VoyageSeats.HullOf(vessel));
            VoyageKit.Set(_previewVessel, vessel ? vessel.CardName : string.Empty);
            VoyageKit.Show(_previewFace, pilot ? pilot.Portrait : null);
            VoyageKit.Set(_previewPilot, VoyageSeats.PilotName(slot, pilot, true));
            SetFlower(_previewFlower, ref _previewFlowerFor, slot.Element);
            VoyageKit.Set(_previewElement, _rules.ElementName(slot.Element));
            VoyageKit.Set(_previewNote, elementNote);

            _rules.Offer(_kind, squad, _seat, _options);
            bool element = _kind == VoyageSeats.ElementKind;
            for (int i = 0; i < _options.Count; i++)
            {
                var o = _options[i];
                var c = Cell(i);
                c.Root.gameObject.SetActive(true);
                VoyageKit.Set(c.Name, o.Name);
                VoyageKit.Set(c.Note, o.Note);
                c.Picture.enabled = !element && o.Picture;
                if (c.Picture.enabled) VoyageKit.Show(c.Picture, o.Picture);
                for (int k = c.Flower.childCount - 1; k >= 0; k--) Destroy(c.Flower.GetChild(k).gameObject);
                if (element) VoyageKit.Stretch(VoyageKit.Flower(c.Flower, o.Element, _kit.Light));
                if (c.Edge) c.Edge.color = o.Picked ? _kit.Cyan : _kit.Outline;
                c.Button.interactable = !o.Locked;
            }
            for (int i = _options.Count; i < _cells.Count; i++) _cells[i].Root.gameObject.SetActive(false);
        }

        void SetFlower(RectTransform host, ref Element shown, Element element)
        {
            if (shown == element) return;
            for (int i = host.childCount - 1; i >= 0; i--) Destroy(host.GetChild(i).gameObject);
            VoyageKit.Stretch(VoyageKit.Flower(host, element, _kit.Light));
            shown = element;
        }

        // ── Presses ──────────────────────────────────────────────────────────

        /// <summary>Level 1 to 2: the squad opened becomes the one that sails next (the seat rules change only that one).</summary>
        void OpenSquad(int index)
        {
            _confirmUntil = -1f;
            _rules.PickSquad(index);
            GoTo(SeatsLevel);
        }

        void PickDomain(Domains domain)
        {
            var squad = Active;
            if (squad == null || squad.Domain == domain) return;
            if (squad.IsJoined())
            {
                Refuse(TemplateText.Fill(domainReadOnlyLine, "owner", squad.OwnerName));
                return;
            }
            squad.Domain = domain;
            Saved();
            Draw();
        }

        void PressSeat(int seat)
        {
            var squad = Active;
            if (squad == null) return;
            if (!VoyageSeats.CanEdit(squad, seat))
            {
                Refuse(TemplateText.Fill(readOnlyLine, "owner", string.IsNullOrEmpty(squad.OwnerName) ? MyName : squad.OwnerName));
                return;
            }
            if (_motion == null || _motion.Busy) return;
            _motion.Lift(seat, Time.unscaledTime, () =>
            {
                if (_level != SeatsLevel) return;
                _seat = seat;
                _kind = VoyageSeats.Vessel;
                GoTo(PickLevel);
            });
        }

        /// <summary>A squad chip on the seats: the squad on the pads launches, and the one pressed (now the one that sails
        /// next) drops in.</summary>
        void SwitchSquad(int index)
        {
            var book = Book;
            if (book == null || index == book.ActiveIndex || index >= (book.Squads?.Count ?? 0)) return;
            if (_motion == null || _motion.Busy) return;
            _confirmUntil = -1f;
            _motion.Launch(Time.unscaledTime, () =>
            {
                _rules.PickSquad(index);
                Draw();
            });
        }

        void PickKind(int kind)
        {
            if (kind == VoyageSeats.Artifact) return;   // locked for now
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

        /// <summary>New squad: you in the leader's seat on your last hull, and two AI wingmates on the next hulls of the
        /// fleet; it becomes the squad that sails and opens on its seats.</summary>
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
            GoTo(SeatsLevel);
        }

        /// <summary>Remove squad: the first press asks, a second within <see cref="confirmSeconds"/> removes the squad
        /// open (the one that sails) and goes back to the squads.</summary>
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
            book.RemoveAt(book.ActiveIndex);
            Saved();
            GoTo(ListLevel);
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
