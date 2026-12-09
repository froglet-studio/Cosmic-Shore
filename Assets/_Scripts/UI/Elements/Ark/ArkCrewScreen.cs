using System.Collections.Generic;
using System.Globalization;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Ark's PILOTS tab, the LINE-UP (Frogma Rev 161 C, picked by Shombith 2026-12-02: "And lets create C, build it";
    /// Docs/MENU_REDESIGN_B.md section 256). Built at runtime with the Voyage window's kit (<see cref="VoyageKit"/>) and
    /// seat rules (<see cref="VoyageSeats"/>), like <see cref="ArkSquadsScreen"/>.
    /// <list type="bullet">
    /// <item><b>The scene.</b> The shown pilot's painted scene fills the screen, dimmed (<see cref="PilotSceneImage"/>).</item>
    /// <item><b>The line-up.</b> The crew stand in a row of portraits, the shown pilot big in the middle and up to three
    /// either side, smaller and fainter with distance; the row wraps once the crew is seven or more. A press on a side
    /// portrait, or the &lt; and &gt; at the edges, brings that pilot forward. A red dot marks one thinking of leaving.</item>
    /// <item><b>Under them</b>: name, faction and class in one line, their sight, the squad and seat they fly, their morale
    /// (a stub for a pilot the morale state does not hold), then Give to a seat and Full profile. The lore is on the
    /// profile page (Shombith 2026-12-02: "There doesnt need to be a button and a panel for lore, profile already shows
    /// that").</item>
    /// <item><b>Give to a seat</b> lists the three seats of the squad that sails next, in place of the facts; a seat whose
    /// hull their callsign cannot fly is shown and refused. A pick goes through <see cref="VoyageSeats.Pick"/>.</item>
    /// <item><b>The foot</b>: how many are thinking of leaving and asking for a bunk, Tumult pilots and Crew morale.</item>
    /// <item><b>Tumult pilots</b> (Shombith, 2026-12-02: "add a button to show pilots redeemed from tumult and when we
    /// redeem from that menu it gets added to our pilot list, this way we can confirm if it is working") lists the
    /// player's own Tumult pilots as <see cref="TumultPilotsService"/> last heard them, with where the link stands (not
    /// linked, not set up and why, Tumult unreachable), an Add to crew on each one the crew does not hold, and Refresh,
    /// which asks Tumult again. Docs/Pilots/TUMULT_PILOTS.md.</item>
    /// </list>
    /// Every word is a field here; an empty one shows nothing.
    /// </summary>
    public sealed class ArkCrewScreen : MonoBehaviour, IArkTabPage, IArkTabBack
    {
        // The screen in the board's 1920 x 1080 units; the Ark's tab row ends at y 160.
        static readonly Vector2 Design = new(1920f, 1080f);
        const float MidX = 960f, RowFoot = 676f, FactsY = 706f, FactsW = 1200f;
        const int Reach = 3;                                  // portraits either side of the shown pilot
        static readonly Vector2[] SlotSize = { new(360f, 470f), new(220f, 320f), new(170f, 250f), new(130f, 190f) };
        static readonly float[] SlotOffset = { 0f, 330f, 560f, 740f };
        static readonly float[] SlotAlpha = { 1f, 0.8f, 0.55f, 0.35f };
        const float BarW = 180f, BarH = 6f;

        [Header("Data")]
        [Tooltip("Each callsign's scene and close-up (Tools/Build/author_pilot_scene_assets.py).")]
        [SerializeField] private PilotSceneCatalogSO scenes;
        [Tooltip("The fleet the seats fly (the Hangar's roster).")]
        [SerializeField] private SO_VesselList vessels;
        [Tooltip("Any text in the Ark whose face the screen's words take (the tab row's label).")]
        [SerializeField] private TMP_Text font;
        [Tooltip("Opens the pilot's profile page. Leave empty to find the one in the scene.")]
        [SerializeField] private ScreenSwitcher screenSwitcher;

        [Header("Look")]
        [Tooltip("How dark the shown pilot's scene stands behind the line-up (Rev 161 C draws it at 0.78).")]
        [SerializeField, Range(0f, 1f)] private float sceneDim = 0.78f;

        [Header("Morale (a stub until morale exists)")]
        [Tooltip("How full the morale bar stands for a pilot the morale state does not hold.")]
        [SerializeField, Range(0f, 1f)] private float stubMorale = 0.6f;

        [Header("Crew morale (Docs/Voyages/CREW_MORALE.md)")]
        [Tooltip("The Crew morale page the button opens over this tab. Empty hides the button.")]
        [SerializeField] private CrewMoraleScreen morale;

        [Header("Words (empty shows nothing)")]
        [Tooltip("The line under the line-up. {name}, {given}, {family}, {species}, {faction}, {homeworld}, {class}.")]
        [SerializeField] private string identityTemplate = "{name}  ·  {faction}  ·  {class}";
        [Tooltip("{brief}: what the callsign shows, in a few words; {sight}: its whole line.")]
        [SerializeField] private string sightTemplate = "Sees {brief}.";
        [SerializeField] private string squadCaption = "Squad";
        [Tooltip("{squad}, {seat} (the seat's role) and {vessel}.")]
        [SerializeField] private string squadTemplate = "{squad}  ·  {seat}  ·  {vessel}";
        [Tooltip("When no saved squad seats this pilot.")]
        [SerializeField] private string noSquadLine = "Not in a squad";
        [SerializeField] private string moraleCaption = "Morale";
        [Tooltip("Beside the bar for a pilot the morale state does not hold.")]
        [SerializeField] private string moraleStubMark = "Not tracked yet";
        [Tooltip("Beside the bar for a crew pilot: {band} and {morale} (0 to 10).")]
        [SerializeField] private string moraleTemplate = "{band}";
        [Tooltip("Under the morale row for a pilot one reluctant voyage from leaving.")]
        [SerializeField] private string leavingMark = "Thinking of leaving";
        [Tooltip("At the foot while anyone is thinking of leaving. {count}.")]
        [SerializeField] private string leavingCountTemplate = "{count} thinking of leaving";
        [Tooltip("At the foot while anyone asks for a bunk. {count}.")]
        [SerializeField] private string requestsCountTemplate = "{count} asking for a bunk";
        [Tooltip("The button that opens the Crew morale page.")]
        [SerializeField] private string crewMoraleWord = "Crew morale";
        [SerializeField] private string giveWord = "Give to a seat";
        [Tooltip("Opens the pilot's full-screen profile page (Garrett's, section 92.1), which holds their lore.")]
        [SerializeField] private string profileWord = "Full profile";
        [Tooltip("The edge buttons that bring the next pilot forward.")]
        [SerializeField] private string previousWord = "<";
        [SerializeField] private string nextWord = ">";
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
        [Tooltip("Shown while the crew is empty.")]
        [SerializeField] private string emptyLine = "No pilots yet.";
        [Tooltip("The owner's name while the game does not know it.")]
        [SerializeField] private string ownerFallback = "the squad's owner";

        [Header("Words: Tumult pilots")]
        [SerializeField] private string tumultWord = "Tumult pilots";
        [SerializeField] private string tumultCaption = "Your pilots from Tumult";
        [Tooltip("Before UGS sign-in has finished.")]
        [SerializeField] private string tumultWaiting = "Waiting for sign-in.";
        [SerializeField] private string tumultAsking = "Asking Tumult...";
        [Tooltip("{count}: how many pilots Tumult sent.")]
        [SerializeField] private string tumultLinked = "Linked. Tumult sent {count}.";
        [SerializeField] private string tumultNone = "Linked, but you have no pilots on Tumult yet.";
        [SerializeField] private string tumultNotLinked = "Not linked. Sign in to Tumult with this Cosmic Shore username and password, then Refresh.";
        [Tooltip("{detail}: what the Secret Manager said.")]
        [SerializeField] private string tumultNotSetUp = "The link is not set up on this server ({detail}).";
        [Tooltip("{detail}: what Tumult answered.")]
        [SerializeField] private string tumultUnreachable = "Tumult did not answer ({detail}).";
        [Tooltip("{detail}: the error.")]
        [SerializeField] private string tumultFailed = "Could not ask Tumult ({detail}).";
        [Tooltip("{name}, {callsign}")]
        [SerializeField] private string tumultRowTemplate = "{name}  ·  {callsign}";
        [SerializeField] private string redeemWord = "Add to crew";
        [SerializeField] private string inCrewWord = "In crew";
        [SerializeField] private string crewFullWord = "Five already";
        [SerializeField] private string refreshWord = "Refresh";
        [SerializeField] private string closeWord = "Close";
        [Tooltip("The tag on a Tumult pilot's portrait in the line-up (Frogma Rev 168).")]
        [SerializeField] private string tumultTag = "From Tumult";
        [Tooltip("A Tumult pilot's facts line: {identity} is the identity line.")]
        [SerializeField] private string tumultIdentityTemplate = "{identity}  ·  from Tumult";

        [Header("Look")]
        [Tooltip("How strong the Jade glow round a side portrait is (the shown pilot's is twice this, Frogma Rev 168).")]
        [SerializeField, Range(0f, 1f)] private float glowStrength = 0.22f;

        VoyageKit _kit;
        VoyageLines _lines;
        VoyageSeats _rules;
        RectTransform _frame;
        Vector2 _fitFor = new(-1f, -1f);
        PilotSceneImage _scene;

        RectTransform _row, _facts, _actions, _give, _moraleShade;
        TMP_Text _identity, _sight, _squad, _band, _leaving, _empty, _leavingCount, _requestsCount, _giveCaption, _giveNone;
        Image _moraleFill;
        Button _prev, _next;
        readonly PortraitView[] _portraits = new PortraitView[2 * Reach + 1];
        readonly GiveRow[] _giveRows = new GiveRow[SavedSquad.SlotCount];
        readonly List<VoyageSeats.Option> _options = new();
        readonly List<PilotRecord> _crew = new();

        // The pilot shown, kept for the session: the tab opens on them again.
        static string s_shown;

        bool _shown, _giving, _tumultOpen;

        // The Tumult list: its panel, status line and one row a pilot Tumult may send.
        RectTransform _tumult;
        TMP_Text _tumultStatus;
        readonly TumultRow[] _tumultRows = new TumultRow[TumultCrew.Max];
        TumultPilotsService _tumultService;

        sealed class TumultRow
        {
            public RectTransform Root;
            public TMP_Text Words, Action;
            public Image Face;
            public Button Button;
        }

        sealed class PortraitView
        {
            public RectTransform Root;
            public CanvasGroup Group;
            public Image Face, Edge;
            public TMP_Text Word, Tag;
            public RectTransform TagRoot;
            public VoyageSoftFill Glow;
            public VoyageRing Leaving;
            public int CrewIndex;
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
            _giving = false;
            _tumultOpen = false;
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
            if (_tumultOpen)
            {
                CloseTumult();
                return true;
            }
            if (!_giving) return false;
            _giving = false;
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
            ListenToTumult(null);
        }

        /// <summary>Follows <paramref name="service"/>'s changes (the service is made after the menu at times, so this
        /// is called again whenever the list opens).</summary>
        void ListenToTumult(TumultPilotsService service)
        {
            if (_tumultService == service) return;
            if (_tumultService != null) _tumultService.Changed -= Redraw;
            _tumultService = service;
            if (_tumultService != null) _tumultService.Changed += Redraw;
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

            // The scene reaches the screen's edges, behind everything (PilotSceneImage stretches its own rect), dimmed so
            // the line-up stands out of it.
            var scene = VoyageKit.Node("Scene", transform);
            VoyageKit.Stretch(scene);
            scene.gameObject.AddComponent<RawImage>().raycastTarget = false;
            _scene = scene.gameObject.AddComponent<PilotSceneImage>();
            var dim = VoyageKit.Node("Dim", transform);
            VoyageKit.Stretch(dim);
            VoyageKit.Block(dim, VoyageKit.Fade(_kit.Popup, Mathf.Clamp01(sceneDim)));

            // What the Crew morale page stands on while it is open: the pilot's scene, shaded.
            _moraleShade = VoyageKit.Node("MoraleShade", transform);
            VoyageKit.Stretch(_moraleShade);
            VoyageKit.Block(_moraleShade, VoyageKit.Fade(_kit.Popup, 0.9f), hit: true);
            _moraleShade.gameObject.SetActive(false);

            _frame = VoyageKit.Node("CrewScreen", transform);
            VoyageKit.Fit(_frame, Design);

            BuildRow();
            BuildFacts();
            BuildGive();
            BuildTumult();
            BuildFoot();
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

        static int Distance(int slot) => Mathf.Abs(slot - Reach);

        /// <summary>The line-up: seven portrait slots, the middle one the shown pilot. Drawn far to near so the middle
        /// portrait sits over its neighbours.</summary>
        void BuildRow()
        {
            _row = At("LineUp", 0f, 0f, Design.x, Design.y, _frame);
            for (int far = Reach; far >= 0; far--)
            for (int side = -1; side <= 1; side += 2)
            {
                if (far == 0 && side > 0) continue;
                int slot = Reach + side * far;
                var size = SlotSize[far];
                float cx = MidX + side * SlotOffset[far];
                // A soft Jade light behind the card, a little larger than it (Frogma Rev 168: "glowy borders, of jade").
                const float halo = 48f;
                var glow = VoyageKit.Glow(At($"Glow{slot}", cx - size.x * 0.5f - halo, RowFoot - size.y - halo,
                    size.x + 2f * halo, size.y + 2f * halo, _row), Color.clear);
                var root = At($"Portrait{slot}", cx - size.x * 0.5f, RowFoot - size.y, size.x, size.y, _row);
                var view = new PortraitView { Root = root, Group = root.gameObject.AddComponent<CanvasGroup>(), Glow = glow };
                var b = _kit.Plated(root, VoyageKit.Fade(_kit.Popup, 0.9f), true, out _, out view.Edge);
                int s = slot;
                b.onClick.AddListener(() => PressPortrait(s));
                view.Face = VoyageKit.CoverBox(At("Face", 2f, 2f, size.x - 4f, size.y - 4f, root));
                var shade = At("Shade", 2f, size.y * 0.66f, size.x - 4f, size.y * 0.34f - 2f, root);
                shade.gameObject.AddComponent<VoyageGradient>().Set(VoyageKit.Fade(_kit.Popup, 0f),
                    VoyageKit.Fade(_kit.Popup, 0.6f), VoyageKit.Fade(_kit.Popup, 0.9f), 0.5f);
                float wordSize = far == 0 ? 22f : 13f;
                view.Word = LabelAt(root, 12f, size.y - wordSize - 14f, size.x - 24f, wordSize + 4f, wordSize, _kit.Light);
                view.TagRoot = At("Tumult", 10f, 10f, Mathf.Min(150f, size.x - 20f), 24f, root);
                VoyageKit.Block(view.TagRoot, VoyageKit.Fade(_kit.Popup, 0.86f));
                view.Tag = LabelAt(view.TagRoot, 8f, 4f, Mathf.Min(150f, size.x - 20f) - 16f, 16f, far == 0 ? 12f : 10f, _kit.Cyan);
                view.Tag.text = tumultTag ?? string.Empty;
                view.TagRoot.gameObject.SetActive(false);
                var dot = At("Leaving", size.x - 20f, 10f, 10f, 10f, root);
                view.Leaving = dot.gameObject.AddComponent<VoyageRing>();
                view.Leaving.raycastTarget = false;
                view.Leaving.Width = 5f;
                _portraits[slot] = view;
            }
            _prev = _kit.Quiet(At("Previous", 30f, 440f, 52f, 52f, _row), null, previousWord, () => Step(-1));
            _next = _kit.Quiet(At("Next", Design.x - 82f, 440f, 52f, 52f, _row), null, nextWord, () => Step(1));
        }

        void BuildFacts()
        {
            float x = MidX - FactsW * 0.5f;
            _facts = At("Facts", x, FactsY, FactsW, 130f, _frame);
            _identity = LabelAt(_facts, 0f, 0f, FactsW, 22f, 16, _kit.Sub, TextAlignmentOptions.Center);
            _sight = TextAt(_facts, 0f, 30f, FactsW, 34f, 24, _kit.Light, TextAlignmentOptions.Center);
            // The squad on the left of the middle, the morale on the right of it.
            var squadCap = LabelAt(_facts, 0f, 79f, 560f, 18f, 12, _kit.Sub, TextAlignmentOptions.Right);
            squadCap.text = squadCaption ?? string.Empty;
            _squad = TextAt(_facts, 0f, 98f, 560f, 26f, 18, _kit.Light, TextAlignmentOptions.Right);
            LabelAt(_facts, 640f, 79f, 200f, 18f, 12, _kit.Sub).text = moraleCaption ?? string.Empty;
            VoyageKit.Block(At("MoraleTrack", 640f, 108f, BarW, BarH, _facts), VoyageKit.Fade(_kit.Sub, 0.35f));
            _moraleFill = VoyageKit.Block(At("MoraleFill", 640f, 108f, BarW, BarH, _facts), VoyageKit.Fade(_kit.Light, 0.85f));
            _band = TextAt(_facts, 640f + BarW + 16f, 98f, 340f, 26f, 18, _kit.Light);
            _leaving = LabelAt(_frame, x, FactsY + 140f, FactsW, 18f, 12, ThreatColor, TextAlignmentOptions.Center);

            _actions = At("Actions", MidX - 258f, FactsY + 172f, 516f, 56f, _frame);
            _kit.Cta(At("Give", 0f, 0f, 296f, 56f, _actions), null, giveWord, OpenGive);
            _kit.Quiet(At("Profile", 316f, 2f, 200f, 52f, _actions), null, profileWord, OpenProfile);

            _empty = TextAt(_frame, x, 400f, FactsW, 40f, 24, _kit.Sub, TextAlignmentOptions.Center);
        }

        void BuildGive()
        {
            _give = At("Give", MidX - 260f, FactsY, 520f, 250f, _frame);
            var ground = VoyageKit.Node("Ground", _give);
            VoyageKit.Stretch(ground);
            VoyageKit.Block(ground, VoyageKit.Fade(_kit.Popup, 0.86f), hit: true);
            var caption = LabelAt(_give, 20f, 14f, 480f, 18f, 12, _kit.Sub);
            caption.name = "Caption";
            var none = TextAt(_give, 20f, 50f, 480f, 60f, 18, _kit.Sub);
            none.name = "None";
            none.textWrappingMode = TextWrappingModes.Normal;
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
            _giveCaption = caption;
            _giveNone = none;
        }

        /// <summary>The Tumult list, over the facts while it is open: caption, where the link stands, a row a pilot, then
        /// Refresh and Close.</summary>
        void BuildTumult()
        {
            const float W = 640f, H = 420f;
            _tumult = At("Tumult", MidX - W * 0.5f, 560f, W, H, _frame);
            var ground = VoyageKit.Node("Ground", _tumult);
            VoyageKit.Stretch(ground);
            VoyageKit.Block(ground, VoyageKit.Fade(_kit.Popup, 0.92f), hit: true);
            LabelAt(_tumult, 20f, 14f, W - 40f, 18f, 12, _kit.Sub).text = tumultCaption ?? string.Empty;
            _tumultStatus = TextAt(_tumult, 20f, 38f, W - 40f, 48f, 16, _kit.Light);
            _tumultStatus.textWrappingMode = TextWrappingModes.Normal;
            for (int i = 0; i < _tumultRows.Length; i++)
            {
                int at = i;
                var root = At($"Pilot{i}", 20f, 96f + i * 52f, W - 40f, 46f, _tumult);
                var row = new TumultRow { Root = root };
                var face = At("Face", 0f, 2f, 34f, 42f, root);
                VoyageKit.Block(face, VoyageKit.Fade(_kit.Cyan, 0.7f));
                row.Face = VoyageKit.CoverBox(At("Picture", 1f, 1f, 32f, 40f, face));
                row.Words = TextAt(root, 48f, 10f, W - 308f, 26f, 18, _kit.Light);
                row.Button = _kit.Quiet(At("Add", W - 240f, 2f, 200f, 42f, root), null, redeemWord, () => RedeemTumult(at),
                    out row.Action);
                _tumultRows[i] = row;
            }
            _kit.Quiet(At("Refresh", 20f, H - 54f, 160f, 40f, _tumult), null, refreshWord, RefreshTumult);
            _kit.Quiet(At("Close", W - 180f, H - 54f, 160f, 40f, _tumult), null, closeWord, CloseTumult);
        }

        void BuildFoot()
        {
            _leavingCount = LabelAt(_frame, 40f, 1012f, 300f, 20f, 14, ThreatColor);
            _requestsCount = LabelAt(_frame, 340f, 1012f, 300f, 20f, 14, _kit.Sub);
            if (morale && !string.IsNullOrEmpty(crewMoraleWord))
                _kit.Quiet(At("CrewMorale", Design.x - 280f, 996f, 240f, 48f, _frame), null, crewMoraleWord, OpenMorale);
            if (!string.IsNullOrEmpty(tumultWord))
                _kit.Quiet(At("TumultPilots", Design.x - 540f, 996f, 240f, 48f, _frame), null, tumultWord, OpenTumult);
        }

        static Color ThreatColor => ColorTrace.Retrace(ColorTrace.Ui, VoyageHudColors.ThreatAuthored);

        // ── Drawing ──────────────────────────────────────────────────────────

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
            else _giving = false;
            if (_tumultOpen) _giving = false;

            _row.gameObject.SetActive(any);
            _facts.gameObject.SetActive(any && !_giving && !_tumultOpen);
            _leaving.gameObject.SetActive(any && !_giving && !_tumultOpen);
            _actions.gameObject.SetActive(any && !_giving && !_tumultOpen);
            _give.gameObject.SetActive(any && _giving);
            _tumult.gameObject.SetActive(_tumultOpen);
            VoyageKit.Set(_empty, any || _tumultOpen ? string.Empty : emptyLine);
            DrawFoot();
            if (_tumultOpen) DrawTumult();
            if (!any)
            {
                _scene.Release();
                return;
            }

            var person = _crew[at];
            if (scenes && scenes.TryGetFor(person, out var entry)) _scene.Show(entry.resource, entry.face);
            else _scene.Release();

            DrawRow(at);
            if (_giving) DrawGive(person);
            else DrawFacts(person);
        }

        string Fill(string template, PilotRecord person, CallsignSetSO.Callsign row) =>
            TemplateText.Fill(template, "name", person.DisplayName(), "given", person.GivenName, "family", person.FamilyName,
                "species", person.SpeciesCombo(), "faction", person.FactionName, "homeworld", person.Homeworld,
                "class", FactionCatalog.TypeName(person.FactionType), "brief", row?.brief, "sight", row?.meaning);

        static CallsignSetSO.Callsign Row(PilotRecord person) => PilotSight.Set ? PilotSight.Set.For(person.Vision()) : null;

        static string Word(PilotRecord person, CallsignSetSO.Callsign row) =>
            !string.IsNullOrEmpty(row?.word) ? row.word : person.CallsignWord();

        /// <summary>A pilot copied from the player's Tumult pilots (<see cref="TumultCrew.Origin"/>).</summary>
        static bool IsTumult(PilotRecord person) => person != null && person.Origin == TumultCrew.Origin;

        static bool IsLeaving(PilotRecord person)
        {
            var mood = CrewMoraleStore.State.Of(person.Id);
            return mood != null && CrewMorale.ThinkingOfLeaving(mood.Morale);
        }

        /// <summary>How far either side the row reaches for a crew of <paramref name="count"/>: three each way once the
        /// crew is seven or more (the row then wraps), otherwise each pilot shown once.</summary>
        static void Span(int count, out int left, out int right)
        {
            left = Mathf.Min(Reach, (count - 1) / 2);
            right = Mathf.Min(Reach, count - 1 - left);
        }

        void DrawRow(int at)
        {
            int n = _crew.Count;
            Span(n, out int left, out int right);
            for (int slot = 0; slot < _portraits.Length; slot++)
            {
                var view = _portraits[slot];
                int d = slot - Reach;
                bool has = d >= -left && d <= right;
                view.Root.gameObject.SetActive(has);
                if (view.Glow) view.Glow.gameObject.SetActive(has);
                if (!has) continue;
                int index = ((at + d) % n + n) % n;
                view.CrewIndex = index;
                var person = _crew[index];
                int far = Distance(slot);
                view.Group.alpha = SlotAlpha[far];
                var face = scenes && scenes.TryGetFor(person, out var entry) ? entry.closeUp : null;
                VoyageKit.FillCover(view.Face, face, SlotSize[far] - new Vector2(4f, 4f), VoyageKit.FaceFocus);
                VoyageKit.Set(view.Word, Word(person, Row(person)));
                if (view.Edge) view.Edge.color = _kit.Cyan;
                if (view.Glow) view.Glow.color = VoyageKit.Fade(_kit.Cyan, glowStrength * (far == 0 ? 2f : SlotAlpha[far]));
                view.TagRoot.gameObject.SetActive(IsTumult(person) && !string.IsNullOrEmpty(tumultTag));
                bool leaving = far != 0 && IsLeaving(person);
                view.Leaving.gameObject.SetActive(leaving);
                if (leaving) view.Leaving.Set(ThreatColor, ThreatColor);
            }
            bool several = n > 1;
            _prev.gameObject.SetActive(several);
            _next.gameObject.SetActive(several);
        }

        void DrawFacts(PilotRecord person)
        {
            var row = Row(person);
            string identity = Fill(identityTemplate, person, row);
            VoyageKit.Set(_identity, IsTumult(person) && !string.IsNullOrEmpty(tumultIdentityTemplate)
                ? TemplateText.Fill(tumultIdentityTemplate, "identity", identity) : identity);
            VoyageKit.Set(_sight, string.IsNullOrEmpty(row?.brief) ? string.Empty : Fill(sightTemplate, person, row));
            VoyageKit.Set(_squad, SquadLine(person.Id));
            // Their own morale once the crew's is tracked; the stub for anyone the morale state does not hold.
            var mood = CrewMoraleStore.State.Of(person.Id);
            bool leaving = mood != null && CrewMorale.ThinkingOfLeaving(mood.Morale);
            VoyageKit.Set(_band, mood == null ? moraleStubMark
                : TemplateText.Fill(moraleTemplate, "band", morale ? morale.BandName(CrewMorale.Band(mood.Morale)) : null,
                    "morale", mood.Morale.ToString(CultureInfo.InvariantCulture)));
            _band.color = leaving ? ThreatColor : _kit.Light;
            VoyageKit.Set(_leaving, leaving ? leavingMark : string.Empty);
            float full = mood == null ? Mathf.Clamp01(stubMorale) : mood.Morale / (float)CrewMorale.Max;
            var fill = _moraleFill.rectTransform;
            fill.sizeDelta = new Vector2(BarW * full, fill.sizeDelta.y);
            _moraleFill.color = leaving ? ThreatColor : VoyageKit.Fade(_kit.Light, 0.85f);
        }

        void DrawFoot()
        {
            int leaving = CrewMoraleStore.ThinkingOfLeaving;
            int asking = CrewMoraleStore.State.Requests?.Count ?? 0;
            VoyageKit.Set(_leavingCount, leaving > 0
                ? TemplateText.Fill(leavingCountTemplate, "count", leaving.ToString(CultureInfo.InvariantCulture)) : string.Empty);
            VoyageKit.Set(_requestsCount, asking > 0
                ? TemplateText.Fill(requestsCountTemplate, "count", asking.ToString(CultureInfo.InvariantCulture)) : string.Empty);
        }

        void DrawTumult()
        {
            var service = TumultPilotsService.Current;
            ListenToTumult(service);
            var pilots = service?.Pilots;
            int count = pilots?.Count ?? 0;
            string detail = service?.Detail;
            string status = service == null ? tumultWaiting : service.State switch
            {
                TumultPilotsService.LinkState.Asking => tumultAsking,
                TumultPilotsService.LinkState.Linked => count == 0 ? tumultNone
                    : TemplateText.Fill(tumultLinked, "count", count.ToString(CultureInfo.InvariantCulture)),
                TumultPilotsService.LinkState.NotLinked => tumultNotLinked,
                TumultPilotsService.LinkState.NotSetUp => TemplateText.Fill(tumultNotSetUp, "detail", detail),
                TumultPilotsService.LinkState.Unreachable => TemplateText.Fill(tumultUnreachable, "detail", detail),
                TumultPilotsService.LinkState.Failed => TemplateText.Fill(tumultFailed, "detail", detail),
                _ => tumultWaiting,
            };
            VoyageKit.Set(_tumultStatus, status);

            int held = 0;
            if (AccountInventoryStore.IsCloudLoaded && AccountInventoryStore.Current?.Pilots != null)
                foreach (var p in AccountInventoryStore.Current.Pilots)
                    if (p != null && p.Origin == TumultCrew.Origin) held++;
            for (int i = 0; i < _tumultRows.Length; i++)
            {
                var row = _tumultRows[i];
                bool on = i < count;
                row.Root.gameObject.SetActive(on);
                if (!on) continue;
                var t = pilots[i];
                VoyageKit.Set(row.Words, TemplateText.Fill(tumultRowTemplate, "name", t.Name, "callsign", t.Callsign));
                var record = TumultCrew.ToRecord(t, 0);
                var close = record != null && scenes && scenes.TryGetFor(record, out var entry) ? entry.closeUp : null;
                VoyageKit.FillCover(row.Face, close, new Vector2(32f, 40f), VoyageKit.FaceFocus);
                bool inCrew = TumultPilotsService.InCrew(t);
                bool full = !inCrew && held >= TumultCrew.Max;
                VoyageKit.Set(row.Action, inCrew ? inCrewWord : full ? crewFullWord : redeemWord);
                row.Button.interactable = !inCrew && !full && AccountInventoryStore.IsCloudLoaded;
            }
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

        // ── Presses ──────────────────────────────────────────────────────────

        void Show(int index)
        {
            if (index < 0 || index >= _crew.Count) return;
            s_shown = _crew[index].Id;
            _giving = false;
            Draw();
        }

        void PressPortrait(int slot)
        {
            if (slot == Reach) return;                 // the shown pilot: their actions are under them
            PilotLoadoutStore.GetCrew(_crew);
            Show(_portraits[slot].CrewIndex);
        }

        /// <summary>Brings the next (or previous) pilot forward; the row wraps.</summary>
        void Step(int by)
        {
            PilotLoadoutStore.GetCrew(_crew);
            int n = _crew.Count;
            if (n == 0) return;
            Show(((ShownIndex() + by) % n + n) % n);
        }

        void OpenMorale()
        {
            if (!morale) return;
            _giving = false;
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

        void OpenTumult()
        {
            _giving = false;
            _tumultOpen = true;
            ListenToTumult(TumultPilotsService.Current);
            Draw();
        }

        void CloseTumult()
        {
            _tumultOpen = false;
            Draw();
        }

        void RefreshTumult()
        {
            var service = TumultPilotsService.Current;
            ListenToTumult(service);
            service?.Refresh();    // Changed redraws
            Draw();
        }

        /// <summary>Adds the listed pilot to the crew and shows them in the line-up.</summary>
        void RedeemTumult(int index)
        {
            var service = TumultPilotsService.Current;
            if (service == null || index < 0 || index >= service.Pilots.Count) return;
            var pilot = service.Pilots[index];
            if (service.Redeem(pilot) != AccountInventory.AddResult.Added) return;
            var record = TumultCrew.ToRecord(pilot, 0);
            if (record != null) s_shown = record.Id;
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
