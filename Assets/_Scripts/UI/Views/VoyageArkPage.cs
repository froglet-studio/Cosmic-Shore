using System.Collections.Generic;
using System.Globalization;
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
    /// The Voyages page's third step, your Ark, lobby only, as the Hangar line-up (Frogma Rev 115 A, picked by Shombith
    /// 2026-11-16: "Lets go A."; Docs/MENU_REDESIGN_B.md section 211.1; on Rev 113 Lobby, section 209):
    /// <list type="bullet">
    /// <item><b>The voyage</b> top left: its picture, its name, then its kind, worlds and difficulty.</item>
    /// <item><b>Three seats standing as vessels in a row</b>, no boxes, over a faint hangar floor, filled in order: you,
    /// then the friends in your lobby, then AI wingmates (<see cref="VoyageRules.FriendAt"/>). Each: its role and state
    /// above; the hull render on a soft floor shadow; one thin line under it (cyan for your seat); the pilot's face, the
    /// vessel, "pilot - artifact" and the element's flower; and at the foot "Change your seat" (X) on yours, a line saying a
    /// friend picks their own, or Invite a friend and Change wingmate on an AI seat.</item>
    /// <item><b>The bar</b> at the foot: Fill the AI seats from a saved squad (Y) at the left; "You sail as" and Set sail
    /// (A) at the right.</item>
    /// </list>
    /// The seats are the voyage's own (<see cref="VoyageSeatRecord"/>, a copy of the active squad made when the page
    /// opens on a voyage): a pick never changes a saved squad, and Set sail sails exactly these seats. The seat picker
    /// slides in from the right and leaves the seats in view, so your seat changes behind it as you pick. Pressing a seat's
    /// hull opens Vessels (<see cref="VoyageVesselsPage"/>, Rev 136 E / Rev 138), and each vessel carries its archetype
    /// beside its name (Rev 134 seats), muted when the voyage does not want it.
    /// <para>On a friend's machine (<see cref="VoyageLaunch.IsPartyGuest"/>) the same page is their own seat in the host's
    /// lobby (section 209.2): they change their own seat, kept in <see cref="VoyageSeatRecord.PartyKey"/> and written to
    /// their player's replicated hull at once (<see cref="VoyageLaunch.SeatLocal"/>), so the host's page shows it and the
    /// voyage spawns them in it. The AI seats and Set sail stay the host's.</para>
    /// </summary>
    public sealed class VoyageArkPage
    {
        // Frogma Rev 138 Seats, in its own units: the page is x 40-1880, y 176-1046 of the 1920 x 1080 board (the bar's foot).
        static readonly Vector2 Design = new(1840f, 870f);
        // Rev 151 D (section 242): three seats 440 wide, the second and third apart for the crew's ghost card between them,
        // under the line-up fit bar; each seat's pilot speaks in a box under the vessel's line.
        static readonly float[] SeatXs = { 80f, 580f, 1320f };
        // With no ghost card between them (none offered, or Keep pressed) the seats stand evenly across the fit bar
        // (Shombith, 2026-11-29: "Once I select keep it the cards should automatically adjust"), moving there in
        // SettleSeconds.
        static readonly float[] EvenSeatXs = { 80f, 700f, 1320f };
        const float SettleSeconds = 0.35f;
        // The seat's borders and words, softer than the kit's (Shombith, 2026-11-29: "the texts and the borders in this
        // screen are also too hard"): the lines at these shares of the outline's light, the pilot's words of the light's.
        const float RuleLight = 0.45f, ChipLine = 0.5f, InsetLight = 0.35f, SaysGround = 0.7f, QuoteLight = 0.86f;
        const float SeatY = 114f, SeatWidth = 440f, SeatHeight = 700f;
        const float HullY = 50f, HullHeight = 220f, NamesY = 414f, LineY = 464f, FaceY = 484f, SaysHeight = 104f, MoodY = 600f,
            ReasonY = 626f, FootY = 714f, FootHeight = 44f;
        const float FloorY = 324f, FloorHeight = 546f, BarY = 814f, BarHeight = 56f;
        // Rev 146 A: the Fills chip stands over the hull's top left (Rev 151 D: the seat's 34).
        const float FillsY = 148f;
        // Rev 151 D: the fit's words at 56, its bar (12 tall) at 84, across the seats; the ghost card at 1070, 154.
        const float FitX = 80f, FitY = 56f, FitWidth = 1680f, FitBarY = 28f, FitBarHeight = 12f, SwapX = 1070f, SwapY = 154f;
        const float FillWidth = 560f, SailWidth = 300f, SailAsWidth = 640f, FillRow = 52f, PayWidth = 150f;
        const string LastKitKey = "Voyages.LastKit";

        readonly VoyageBoard _board;
        readonly VoyageKit _kit;
        readonly VoyageLines _lines;
        readonly VoyageSeats _rules;
        readonly HostConnectionDataSO _party;

        public RectTransform Root { get; }
        readonly RectTransform _frame;
        Vector2 _fitFor = new(-1f, -1f);
        TMP_Text _guestLine;
        readonly List<SeatView> _seatViews = new();
        Button _sail;
        TMP_Text _sailWords;
        RectTransform _fillButton;
        VoyageSeatPicker _picker;
        VoyageVesselsPage _vessels;
        VoyagePilotsPage _pilots;
        VoyageArchetypesPage _types;
        int _vesselsSeat;
        readonly VoyageArchetypesSO _archetypes = VoyageArchetypesSO.Load();
        readonly VoyageQuaySO _quayWords = VoyageQuaySO.Load();

        // The voyage, top left.
        VoyageJobHeader _header;

        // The line-up fit over the seats (Rev 151 D): its label, the fit, the pay it adds, how a seat is met, and the bar.
        RectTransform _fit, _fitFill;
        TMP_Text _fitLabel, _fitValue, _fitPay, _fitHow;

        // The crew's recommended swap (Rev 151 D): the ghost card, and which seat's pilot speaks of it.
        VoyageSwapCard _swapCard;
        // The swap made from the card (Undo swap puts it back while the seat still holds it), and the advice kept (Keep):
        // no card again for this voyage until its line-up changes.
        string _swapKey, _keptKey;
        int _swapSeat = -1, _keptSeat = -1, _keptSig;
        VesselClassType _swapFrom, _swapTo, _keptVessel;
        VesselArchetype _swapFills;
        VoyageSwapAdvice.Swap _advice;
        VesselClassType _adviceVessel;
        bool _offering;
        readonly List<VoyageSeats.Option> _owned = new();
        readonly List<VesselClassType> _candidates = new();
        readonly List<IReadOnlyList<VesselArchetype>> _candidateArchetypes = new();
        readonly List<int> _seatOrder = new();

        // The bar: the fill button and its list of saved squads, and "You sail as".
        RectTransform _fillList, _sailAsFlower;
        TMP_Text _sailAs;
        readonly List<(RectTransform root, TMP_Text words)> _fillRows = new();

        VoyageBoard.Offer _offer;
        int _difficulty;
        readonly List<string> _friends = new();
        readonly List<string> _friendIds = new();
        float _pollIn;
        int _partySig;
        const float PollSeconds = 0.5f;

        sealed class SeatView
        {
            public RectTransform Root, StateRoot, Flower, Change, AiButtons;
            public TMP_Text Role, State, Vessel, Pilot, Element, Line, Class, ClassRest, Mood, Quote, Reason, Fills, FillsHalf;
            public bool Friend;
            public RectTransform Chip;
            public VoyageMetMark FillsMet;
            public VesselClassType Shown;
            public VoyageMoodMark MoodMark;
            public RectTransform MoodRow;
            public PilotMood Feels;
            public string PilotName;
            public VoyageGlyph ClassGlyph;
            public VoyageRing StateDot;
            public VoyageSeats.HullView Hull;
            public Image Portrait, Rule;
            public Button ChangeButton, Invite, Wingmate, HullButton, PilotButton;
        }

        /// <summary>The seat picker or Vessels is open over the page (Back closes it first).</summary>
        public bool PickerOpen => (_picker != null && _picker.IsOpen) || (_vessels != null && _vessels.IsOpen) ||
                                  (_pilots != null && _pilots.IsOpen) || (_types != null && _types.IsOpen);

        /// <summary>Removes the seat popup's and Vessels' canvases with the board.</summary>
        public void Dispose()
        {
            _picker?.Dispose();
            _vessels?.Dispose();
        }

        public VoyageArkPage(VoyageBoard board, VoyageKit kit, VoyageSeats rules, RectTransform pages, HostConnectionDataSO party)
        {
            _board = board;
            _kit = kit;
            _lines = kit.Lines;
            _rules = rules;
            _party = party;
            Root = VoyageKit.Node("YourArk", pages);
            VoyageKit.Stretch(Root);
            _frame = VoyageKit.Node("Frame", Root);
            VoyageKit.Fit(_frame, Design);

            BuildFloor();
            BuildVoyage();
            BuildDomain();
            for (int seat = 0; seat < SavedSquad.SlotCount; seat++) _seatViews.Add(BuildSeat(seat));
            BuildBar();
            _picker = new VoyageSeatPicker(_board, _kit, _rules, Root);
            _vessels = new VoyageVesselsPage(_board, _kit, _rules, pages);
            _pilots = new VoyagePilotsPage(_board, _kit, _rules, pages);
            // Rev 149: Every archetype opens from Vessels (Y, the asked tag) and from the quay; its See vessels opens
            // Vessels over it, and a vessel taken there closes both.
            _types = new VoyageArchetypesPage(_kit, _rules, pages);
            _vessels.OpenArchetypes = a => _types.Open(_offer, _vesselsSeat, SeatKey, _difficulty, a);
            _vessels.Taken = _types.Close;
            _types.OpenVessels = (offer, seat, key, difficulty, a) =>
            {
                _vesselsSeat = seat;
                _vessels.Open(offer, seat, key, difficulty, a);
            };
            _rules.Changed += Refresh;
            _rules.VoyageChanged += SeatsChanged;
        }

        /// <summary>A friend's own machine: the host picks the voyage, the AI seats and sets sail.</summary>
        static bool Guest => VoyageLaunch.IsPartyGuest;

        /// <summary>The record the page changes: a friend's own seat in the host's lobby, else the open voyage's.</summary>
        string SeatKey => Guest ? VoyageSeatRecord.PartyKey : _offer?.Key;
        /// <summary>The named voyage open here (its own archetype ask), or null.</summary>
        string VoyageId => _offer?.VoyageId;
        /// <summary>The open voyage is an Ark Race (Docs/Voyages/ARK_RACE.md).</summary>
        bool IsArkRace => VoyageArchetypesSO.JobOf(SeatKey) == VoyageToyDefinitionSO.RaceJobId;

        void SeatsChanged()
        {
            // A friend's pick is theirs at once: the hull they spawn in, replicated to the host's page.
            if (Guest) VoyageLaunch.SeatLocal(VoyageLaunch.ResolveGameData(), VoyageSeatRecord.Get(VoyageSeatRecord.PartyKey));
            PublishSeat(force: true);
            Refresh();
        }

        /// <summary>
        /// A friend's machine tells the host the seat it picked (Docs/Voyages/PARTY.md §3): the hull reaches the host through
        /// their replicated player, the pilot, element and artifact only this way. Again every few seconds, so a host
        /// that opens the page later still sees it.
        /// </summary>
        void PublishSeat(bool force)
        {
            // The host publishes too: its seat rides the lobby to every friend (VoyagePartySeats.Snapshot).
            if (!Guest && !VoyageCourseLink.HostWithParty) return;
            var squad = Seats();
            if (squad == null) return;
            var slot = squad.GetSlot(VoyageLaunch.LocalSeat(squad));
            var vessel = _rules.VesselOf(slot.Vessel);
            var pilot = _rules.PilotOf(slot, vessel);
            var me = VoyageLaunch.ResolveGameData()?.LocalPlayer;
            VoyagePartySeats.Publish(slot, me?.Name, VoyageSeats.PilotName(slot, pilot, true), force);
        }

        RectTransform At(string name, float x, float y, float w, float h, RectTransform parent = null)
        {
            var rt = VoyageKit.Node(name, parent ? parent : _frame);
            VoyageKit.At(rt, x, y, w, h);
            return rt;
        }

        void BuildFloor()
        {
            // The hangar floor: a faint band across the whole board under the seats, its top
            // edge one muted line.
            var floor = At("Floor", -40f, FloorY, 1920f, FloorHeight);
            VoyageKit.Block(floor, VoyageKit.Fade(FloorLight, 0.015f));
            VoyageKit.Block(At("Edge", 0f, 0f, 1920f, 1f, floor), VoyageKit.Fade(_kit.Outline, 0.4f));
        }

        // The floor's and the shadows' soft blue light: the worn set's Light, toward Outline.
        Color FloorLight => Color.Lerp(_kit.Light, _kit.Outline, 0.35f);

        void BuildVoyage()
        {
            // The open voyage over the seats, its wanted classes at the right (Rev 138 Seats).
            _header = new VoyageJobHeader(_kit, _frame, 0f, 0f, Design.x);

            // On a friend's machine only: who picks what (15, Sub), at the right, under WANTED.
            _guestLine = _kit.Text(At("GuestLine", 960f, FitY, 800f, 22f), 15, _kit.Sub, TextAlignmentOptions.TopRight);
            VoyageKit.Stretch(_guestLine.rectTransform);
            _guestLine.textWrappingMode = TextWrappingModes.Normal;
        }

        SeatView BuildSeat(int seat)
        {
            var view = new SeatView { Root = At("Seat" + seat, SeatXs[seat], SeatY, SeatWidth, SeatHeight) };
            // The seat's rows below stand at page heights (Rev 138 Seats); the seat starts at SeatY.
            const float names = NamesY - SeatY, line = LineY - SeatY, faceY = FaceY - SeatY, moodY = MoodY - SeatY,
                reasonY = ReasonY - SeatY, footY = FootY - SeatY;
            var c = view.Root;
            float w = SeatWidth;

            // Above: its role (caps 14, Sub) at the left; its state, a dot and caps 14 in the state's colour, at the right.
            view.Role = _kit.Label(At("Role", 0f, 0f, w - 260f, 20f, c), 14, _kit.Sub);
            VoyageKit.Stretch(view.Role.rectTransform);
            view.StateRoot = At("State", w - 260f, 0f, 260f, 20f, c);
            VoyageKit.Row(view.StateRoot, 8f, TextAnchor.MiddleRight);
            var dot = VoyageKit.Node("Dot", view.StateRoot);
            var dle = VoyageKit.Le(dot);
            dle.preferredWidth = dle.minWidth = dle.preferredHeight = dle.minHeight = 8f;
            view.StateDot = dot.gameObject.AddComponent<VoyageRing>();
            view.StateDot.raycastTarget = false;
            view.StateDot.Width = 4f;
            view.State = _kit.Label(view.StateRoot, 14, _kit.Light, TextAlignmentOptions.Right);
            view.State.overflowMode = TextOverflowModes.Overflow;

            // The hull (480 x 260) standing on a soft floor shadow, and one thin line under it.
            VoyageKit.Glow(At("Shadow", 40f, HullY + HullHeight - 40f, w - 80f, 60f, c), VoyageKit.Fade(FloorLight, 0.1f));
            var hull = At("Hull", 20f, HullY, w - 40f, HullHeight, c);
            view.Hull = VoyageSeats.HullBox(hull);
            // Pressing the hull opens Vessels on this seat (Frogma Rev 138 Seats, mark 1).
            var hullHit = VoyageKit.Block(hull, VoyageKit.Clear, hit: true);
            view.HullButton = hull.gameObject.AddComponent<Button>();
            view.HullButton.targetGraphic = hullHit;
            view.HullButton.transition = Selectable.Transition.None;
            view.HullButton.onClick.AddListener(() => OpenVessels(seat));
            view.Rule = VoyageKit.Block(At("Line", 0f, line, w, 1f, c), VoyageKit.Fade(_kit.Outline, RuleLight));

            // Over the line: the vessel (26) with its voyage class beside it, the class's glyph (18) and name (16), Light when
            // this voyage wants the class, muted when it does not; the element's flower (20) and name (16) at the right.
            var vesselRow = At("VesselRow", 0f, names, w - 150f, 34f, c);
            VoyageKit.Row(vesselRow, 14f).childForceExpandHeight = true;
            view.Vessel = _kit.Text(vesselRow, 26, _kit.Light, TextAlignmentOptions.Left);
            view.Vessel.overflowMode = TextOverflowModes.Overflow;
            var glyph = VoyageKit.Node("ClassGlyph", vesselRow);
            var gle = VoyageKit.Le(glyph);
            gle.preferredWidth = gle.minWidth = gle.preferredHeight = gle.minHeight = 18f;
            view.ClassGlyph = glyph.gameObject.AddComponent<VoyageGlyph>();
            view.ClassGlyph.raycastTarget = false;
            view.Class = _kit.Text(vesselRow, 16, _kit.Light, TextAlignmentOptions.Left);
            view.Class.overflowMode = TextOverflowModes.Overflow;
            // Rev 146 A: the vessel's other archetypes after its primary, muted ("Sapper · Harraser · Builder").
            view.ClassRest = _kit.Text(vesselRow, 16, _kit.Sub, TextAlignmentOptions.Left);
            view.ClassRest.overflowMode = TextOverflowModes.Overflow;
            view.ClassGlyph.gameObject.SetActive(false);

            // Rev 146 A ("Seat asks", section 239): a chip over the hull's top left naming the asked archetype the vessel
            // fills, its met mark first ("Fills Sapper"; "Fills Harraser  half: its second").
            view.Chip = At("Fills", 0f, FillsY - SeatY, 300f, 30f, c);
            _kit.Box(view.Chip, VoyageKit.Fade(_kit.Popup, 0.92f), VoyageKit.Fade(_kit.Outline, ChipLine));
            view.FillsMet = At("Met", 12f, 7f, 16f, 16f, view.Chip).gameObject.AddComponent<VoyageMetMark>();
            view.Fills = _kit.Text(At("Words", 38f, 0f, 200f, 30f, view.Chip), 16, _kit.Light, TextAlignmentOptions.Left);
            VoyageKit.Stretch(view.Fills.rectTransform);
            view.Fills.overflowMode = TextOverflowModes.Overflow;
            view.FillsHalf = _kit.Text(At("Half", 0f, 0f, 200f, 30f, view.Chip), 14, _kit.Sub, TextAlignmentOptions.Left);
            VoyageKit.Stretch(view.FillsHalf.rectTransform);
            view.FillsHalf.overflowMode = TextOverflowModes.Overflow;
            view.Element = _kit.Text(At("Element", w - 120f, names + 4f, 120f, 26f, c), 16, _kit.Light, TextAlignmentOptions.Right);
            VoyageKit.Stretch(view.Element.rectTransform);
            var flowerBox = At("Flower", w - 150f, names + 7f, 20f, 20f, c);
            view.Flower = VoyageKit.Flower(flowerBox, Element.Charge, _kit.Light);
            VoyageKit.Stretch(view.Flower);

            // Under the line, the pilot speaks (Rev 151 D, B's dialogue box): a dark box with a light inset line at its left,
            // the pilot's portrait (64 x 76), "NAME  ·  SEAT" (caps 14) and what they say (17): of this voyage, or of the
            // crew's swap on the seat it would change.
            var says = At("Says", 0f, faceY, w, SaysHeight, c);
            VoyageKit.Block(says, VoyageKit.Fade(_kit.Popup, SaysGround));
            VoyageKit.Block(At("Inset", 0f, 0f, 2f, SaysHeight, says), VoyageKit.Fade(_kit.Light, InsetLight));
            var face = At("Pilot", 16f, 14f, FaceBox.x, FaceBox.y, says);
            VoyageKit.Block(face, VoyageKit.Fade(_kit.Popup, 0.6f));
            view.Portrait = VoyageKit.CoverBox(face);
            // Pressing the pilot opens Pilots on this seat (Frogma Rev 138 Seats, mark 2).
            var pilotHit = VoyageKit.Block(At("PilotHit", 0f, 0f, w, SaysHeight, says), VoyageKit.Clear, hit: true);
            view.PilotButton = pilotHit.gameObject.AddComponent<Button>();
            view.PilotButton.targetGraphic = pilotHit;
            view.PilotButton.transition = Selectable.Transition.None;
            view.PilotButton.onClick.AddListener(() => OpenPilots(seat));
            view.Pilot = _kit.Label(At("PilotName", 96f, 14f, w - 112f, 20f, says), 14, _kit.Sub);
            VoyageKit.Stretch(view.Pilot.rectTransform);
            view.Pilot.overflowMode = TextOverflowModes.Ellipsis;
            view.Quote = _kit.Text(At("Quote", 96f, 40f, w - 112f, 56f, says), 17, _kit.Light, TextAlignmentOptions.TopLeft);
            VoyageKit.Stretch(view.Quote.rectTransform);
            view.Quote.textWrappingMode = TextWrappingModes.Normal;
            // The pilot's press covers the face, the name and the words: over them, so no text takes it.
            pilotHit.transform.SetAsLastSibling();

            // The pilot's mood for this voyage (Rev 138 Seats): the mark (16) and the mood (16), then why (15, Sub) under it.
            view.MoodRow = At("Mood", 0f, moodY, w, 22f, c);
            VoyageKit.Row(view.MoodRow, 8f).childForceExpandHeight = false;
            var mark = VoyageKit.Node("Mark", view.MoodRow);
            var mle = VoyageKit.Le(mark);
            mle.preferredWidth = mle.minWidth = mle.preferredHeight = mle.minHeight = 16f;
            view.MoodMark = mark.gameObject.AddComponent<VoyageMoodMark>();
            view.MoodMark.raycastTarget = false;
            view.Mood = _kit.Text(view.MoodRow, 16, _kit.Light, TextAlignmentOptions.Left);
            view.Mood.overflowMode = TextOverflowModes.Ellipsis;
            VoyageKit.Le(view.Mood).flexibleWidth = 1f;
            view.Reason = _kit.Text(At("Reason", 0f, reasonY, w, 22f, c), 15, _kit.Sub, TextAlignmentOptions.Left);
            VoyageKit.Stretch(view.Reason.rectTransform);

            // The foot: Change your seat (X) on yours; a friend's line; Invite a friend and Change wingmate on an AI seat.
            view.Line = _kit.Text(At("Line", 0f, footY, w, FootHeight, c), 14, _kit.Sub, TextAlignmentOptions.Left);
            VoyageKit.Stretch(view.Line.rectTransform);
            view.Line.textWrappingMode = TextWrappingModes.Normal;
            view.Change = At("Change", 0f, footY, w, FootHeight, c);
            view.ChangeButton = _kit.Quiet(view.Change, _lines?.ArkChangeSeatKey, _lines?.ArkChangeSeat,
                () => OpenPicker(seat, VoyageSeats.Vessel));
            view.AiButtons = At("AiSeat", 0f, footY, w, FootHeight, c);
            VoyageKit.Row(view.AiButtons, 10f, TextAnchor.MiddleCenter, expandWidth: true);
            var invite = VoyageKit.Node("Invite", view.AiButtons);
            VoyageKit.Le(invite).preferredHeight = FootHeight;
            view.Invite = _kit.Quiet(invite, null, _lines?.ArkInvite, InviteFriend, out var inviteWords);
            inviteWords.fontSize = 14;
            var wingmate = VoyageKit.Node("Wingmate", view.AiButtons);
            VoyageKit.Le(wingmate).preferredHeight = FootHeight;
            view.Wingmate = _kit.Quiet(wingmate, null, _lines?.ArkChangeWingmate, () => OpenPilots(seat),
                out var wingmateWords);
            wingmateWords.fontSize = 14;
            return view;
        }

        void BuildBar()
        {
            var fill = At("FillFromSquad", 0f, BarY, FillWidth, BarHeight);
            _fillButton = fill;
            _kit.Quiet(fill, _lines?.ArkFillKey, _lines?.ArkFillSquad, ToggleFill, out var fillWords);
            // Its words are long: at the button's 18 they ran wider than the button, out past its line and over the Y
            // keycap (Shombith, 2026-11-21: "Fill the seats button is messed"). They shrink to fit, on one line.
            fillWords.textWrappingMode = TextWrappingModes.NoWrap;
            fillWords.enableAutoSizing = true;
            fillWords.fontSizeMax = 16f;
            fillWords.fontSizeMin = 10f;
            fillWords.characterSpacing = 4f;
            fillWords.overflowMode = TextOverflowModes.Ellipsis;
            VoyageKit.Le(fillWords.rectTransform).flexibleWidth = 1f;
            // The saved squads to fill from, over the button while it is open.
            _fillList = At("FillFrom", 0f, BarY, FillWidth, 0f);
            _kit.Box(_fillList, VoyageKit.Fade(_kit.Popup, 0.94f), _kit.Outline, hit: true);
            _fillList.gameObject.SetActive(false);

            BuildFit();
            _swapCard = new VoyageSwapCard(_kit, _frame, SwapX, SwapY, _quayWords ? _quayWords.SwapKeep : null,
                _quayWords ? _quayWords.SwapUndo : null, TakeSwap, KeepSeat, UndoSwap);

            // "You sail as Manta - Space" and the element's flower (16; the hull and element in Light), 24 left of Set sail.
            float sailX = Design.x - SailWidth;
            var sailAs = At("SailAs", sailX - 24f - SailAsWidth, BarY, SailAsWidth, BarHeight);
            VoyageKit.Row(sailAs, 10f, TextAnchor.MiddleRight);
            _sailAs = _kit.Text(sailAs, 18, Color.Lerp(_kit.Sub, _kit.Light, 0.6f), TextAlignmentOptions.Right);
            _sailAs.overflowMode = TextOverflowModes.Overflow;
            var flowerBox = VoyageKit.Node("Flower", sailAs);
            var fle = VoyageKit.Le(flowerBox);
            fle.preferredWidth = fle.minWidth = fle.preferredHeight = fle.minHeight = 20f;
            _sailAsFlower = VoyageKit.Flower(flowerBox, Element.Charge, _kit.Light);
            VoyageKit.Stretch(_sailAsFlower);

            var sail = At("SetSail", sailX, BarY, SailWidth, BarHeight);
            (_sail, _sailWords) = _kit.Commit(sail, _lines?.BoardSailKey, _lines?.CardSetSail, _board.SetSail);
        }

        // ── The seats this voyage sails with ─────────────────────────────────

        /// <summary>The open voyage's own seats (<see cref="VoyageSeatRecord"/>), made the first time the page opens on it
        /// from the active squad with the player's last line-up in it (the first line-up before they have picked one,
        /// <see cref="VoyageSeats.Seed"/>); with no voyage key, the squad a voyage would sail with, shown but not changed.
        /// A friend's seat in someone else's lobby starts from their squad as before.</summary>
        SavedSquad Seats()
        {
            string key = SeatKey;
            var made = VoyageSeatRecord.Get(key);
            if (made != null) return made;
            var from = VoyageSeats.Active ?? VoyageRun.ActiveSquad(VoyageLaunch.ResolveGameData());
            if (!Guest && !string.IsNullOrEmpty(key))
            {
                var settings = VoyageToyDefinitionSO.Load();
                from = _rules.Seed(from, settings ? settings.FirstLineUp : null) ?? from;
            }
            return VoyageSeatRecord.For(key, from) ?? from;
        }

        // ── The Ark's domain ─────────────────────────────────────────────────

        // Shombith, 2026-11-21: "one single domain for the Ark and the host can select it and the clients can vote, in
        // the In your Ark part of voyages". The host's pick (VoyageLobbyLink.ArkDomain) is what every seat's vessel and the
        // Ark's hull and model fly; a friend's press is a vote the host sees on the chip.
        static readonly Domains[] ArkDomains = { Domains.Jade, Domains.Ruby, Domains.Gold };
        const float DomainChipWidth = 150f, DomainChipHeight = 40f, DomainHeadWidth = 300f;

        sealed class DomainChip
        {
            public Domains Domain;
            public Image Edge;
            public VoyageRing Dot;
            public TMP_Text Words;
        }

        readonly List<DomainChip> _domainChips = new();
        TMP_Text _domainHead;
        int _domainSig;

        void BuildDomain()
        {
            // One row: the head (14, Sub), then Jade, Ruby and Gold, each a quiet plate with the domain's dot.
            // Rev 138 Seats keeps the top right for WANTED, so the Ark's domain stands in the bar, left of Pay and Set sail.
            float rowWidth = DomainHeadWidth + 3 * (DomainChipWidth + 10f);
            var row = At("ArkDomain", Design.x - SailWidth - 24f - PayWidth - rowWidth, BarY + (BarHeight - DomainChipHeight) * 0.5f,
                rowWidth, DomainChipHeight);
            VoyageKit.Row(row, 10f, TextAnchor.MiddleRight);
            _domainHead = _kit.Label(row, 14, _kit.Sub, TextAlignmentOptions.Right);
            _domainHead.overflowMode = TextOverflowModes.Overflow;
            var hle = VoyageKit.Le(_domainHead);
            hle.preferredWidth = hle.minWidth = DomainHeadWidth;
            foreach (var domain in ArkDomains)
            {
                var chip = VoyageKit.Node("Domain" + domain, row);
                var le = VoyageKit.Le(chip);
                le.preferredWidth = le.minWidth = DomainChipWidth;
                le.preferredHeight = le.minHeight = DomainChipHeight;
                var fill = VoyageKit.Sliced(chip, _kit.Style.Sliver10Fill, VoyageKit.Fade(_kit.Popup, 0.78f));
                fill.raycastTarget = true;
                var edge = VoyageKit.Node("Edge", chip);
                VoyageKit.Le(edge).ignoreLayout = true;
                VoyageKit.Stretch(edge);
                var view = new DomainChip { Domain = domain, Edge = VoyageKit.Sliced(edge, _kit.Style.Sliver10Line, _kit.Sub) };
                view.Edge.raycastTarget = false;
                var inner = VoyageKit.Node("Inner", chip);
                VoyageKit.Stretch(inner);
                VoyageKit.Row(inner, 8f, TextAnchor.MiddleCenter);
                var dot = VoyageKit.Node("Dot", inner);
                var dle = VoyageKit.Le(dot);
                dle.preferredWidth = dle.minWidth = dle.preferredHeight = dle.minHeight = 12f;
                view.Dot = dot.gameObject.AddComponent<VoyageRing>();
                view.Dot.raycastTarget = false;
                view.Dot.Width = 2f;
                view.Words = _kit.Text(inner, 15, _kit.Light, TextAlignmentOptions.Left);
                view.Words.overflowMode = TextOverflowModes.Overflow;
                var button = chip.gameObject.AddComponent<Button>();
                button.targetGraphic = fill;
                var picked = domain;
                button.onClick.AddListener(() => PickDomain(picked));
                _domainChips.Add(view);
            }
        }

        void PickDomain(Domains domain)
        {
            // The Ark Race (Frogma Rev 181 Lobby A, picked 2026-12-08): every person joins the Ark they race for.
            if (RaceSquadsHere) VoyageLobbyLink.PickSquad(domain);
            else if (Guest) VoyageLobbyLink.Vote(domain);
            else VoyageLobbyLink.SetArkDomain(domain);
            _domainSig = DomainSignature();
            DrawDomain();
            // "You sail as" and the seats read the domain too.
            Refresh();
        }

        // The Ark's domain and the votes, so the page redraws when the host picks or a friend votes.
        int DomainSignature()
        {
            int sig = (int)VoyageLobbyLink.ArkDomain * 7 + (int)VoyageLobbyLink.MyVote;
            foreach (var d in ArkDomains) sig = sig * 31 + DomainVotes(d);
            if (RaceSquadsHere)
            {
                sig = sig * 31 + (int)VoyageLobbyLink.MySquad;
                foreach (var d in ArkDomains) sig = sig * 31 + VoyageLobbyLink.PeopleIn(d);
            }
            return sig;
        }

        /// <summary>The open voyage is the Ark Race: the domain row picks the Ark you race for, and shows who races for
        /// each (Shombith, 2026-12-08: "3 squads controlling separate arks").</summary>
        bool RaceSquadsHere
        {
            get
            {
                if (!IsArkRace) return false;
                // The host's (or a solo pilot's) open window says so; a friend reads it from the host's lobby.
                if (!Guest) VoyageLobbyLink.RaceSquads = true;
                return VoyageLobbyLink.RaceSquads;
            }
        }

        // The votes for a domain: the host counts them; a friend reads the host's count.
        static int DomainVotes(Domains domain) => Guest
            ? VoyageLobbyLink.Latest?.VotesFor(domain) ?? 0
            : VoyageLobbyLink.VotesFor(domain);

        string DomainName(Domains domain) => domain switch
        {
            Domains.Jade => _lines?.ArkDomainJade,
            Domains.Ruby => _lines?.ArkDomainRuby,
            Domains.Gold => _lines?.ArkDomainGold,
            _ => null,
        };

        void DrawDomain()
        {
            bool guest = Guest;
            if (RaceSquadsHere)
            {
                DrawRaceSquads();
                return;
            }
            VoyageKit.Set(_domainHead, guest ? _lines?.ArkDomainHeadGuest : _lines?.ArkDomainHead);
            var ark = VoyageLobbyLink.ArkDomain;
            var gameData = VoyageLaunch.ResolveGameData();
            var theme = gameData ? gameData.ThemeManagerData : null;
            foreach (var chip in _domainChips)
            {
                bool on = chip.Domain == ark;
                bool myVote = guest && chip.Domain == VoyageLobbyLink.MyVote;
                int votes = DomainVotes(chip.Domain);
                string name = DomainName(chip.Domain);
                VoyageKit.Set(chip.Words, votes > 0
                    ? TemplateText.Fill(_lines?.ArkDomainVotes, "domain", name,
                        "votes", votes.ToString(CultureInfo.InvariantCulture))
                    : name);
                // The Ark's domain is the picked one (the selection's cyan line, as your seat's); a friend's own vote in
                // Light; the others idle.
                chip.Edge.color = on ? _kit.Cyan : myVote ? _kit.Light : VoyageKit.Fade(_kit.Outline, 0.9f);
                chip.Words.color = on ? _kit.Light : _kit.Sub;
                var color = ToyFactory.DomainAccentColor(theme, chip.Domain);
                chip.Dot.Set(color, on ? color : VoyageKit.Fade(color, 0f));
            }
        }

        /// <summary>
        /// The Ark Race's row (Frogma Rev 181 Lobby A): JOIN AN ARK, then Jade, Ruby and Gold with how many people race for
        /// each; the Ark you race for is selected, and a press joins another. Your squad's seats below are the people of
        /// your Ark (<see cref="ReadParty"/>); the AI flies the seats nobody holds.
        /// </summary>
        void DrawRaceSquads()
        {
            VoyageKit.Set(_domainHead, _lines?.RaceSquadHead);
            var mine = VoyageLobbyLink.MySquad;
            var gameData = VoyageLaunch.ResolveGameData();
            var theme = gameData ? gameData.ThemeManagerData : null;
            foreach (var chip in _domainChips)
            {
                bool on = chip.Domain == mine;
                int people = VoyageLobbyLink.PeopleIn(chip.Domain);
                if (on && people < 1) people = 1;
                VoyageKit.Set(chip.Words, TemplateText.Fill(_lines?.RaceSquadChip, "ark", DomainName(chip.Domain),
                    "count", people.ToString(CultureInfo.InvariantCulture)));
                chip.Edge.color = on ? _kit.Cyan : VoyageKit.Fade(_kit.Outline, 0.9f);
                chip.Words.color = on ? _kit.Light : _kit.Sub;
                var color = ToyFactory.DomainAccentColor(theme, chip.Domain);
                chip.Dot.Set(color, on ? color : VoyageKit.Fade(color, 0f));
            }
        }

        // ── Showing ──────────────────────────────────────────────────────────

        public void Show(VoyageBoard.Offer offer, int difficulty)
        {
            _offer = offer;
            _difficulty = difficulty;
            ReadParty();
            _partySig = PartySignature();
            // A friend sails the seat this page shows from the moment they open it, as Set sail fixes the host's.
            if (Guest) VoyageLaunch.SeatLocal(VoyageLaunch.ResolveGameData(), Seats());
            PublishSeat(force: true);
            Refresh();
        }

        void ReadParty()
        {
            _friends.Clear();
            _friendIds.Clear();
            var members = _party ? _party.PartyMembers : null;
            if (members == null) return;
            for (int i = 0; i < members.Count && _friends.Count < SavedSquad.SlotCount - 1; i++)
            {
                var m = members[i];
                if (string.IsNullOrEmpty(m.PlayerId) || m.PlayerId == _party.LocalPlayerId) continue;
                // The Ark Race's squads: a friend who joined another Ark is not in your squad's seats.
                if (IsArkRace && VoyageLobbyLink.RaceSquads && FriendPlayer(m.PlayerId, m.DisplayName) is { } p
                    && VoyageLobbyLink.SquadOf(p.OwnerClientId) != VoyageLobbyLink.MySquad)
                    continue;
                _friends.Add(m.DisplayName);
                _friendIds.Add(m.PlayerId);
            }
        }

        /// <summary>The friend's player in this session (by their UGS id, else their name), or null.</summary>
        static Player FriendPlayer(string id, string name)
        {
            var players = VoyageLaunch.ResolveGameData()?.Players;
            if (players == null) return null;
            Player byName = null;
            foreach (var p in players)
            {
                if (p is not Player player || !player || !player.IsSpawned || player.IsOwner) continue;
                if (!string.IsNullOrEmpty(id) && player.NetUgsPlayerId.Value.ToString() == id) return player;
                if (!byName && !string.IsNullOrEmpty(name) && player.NetName.Value.ToString() == name) byName = player;
            }
            return byName;
        }

        /// <summary>The hull a friend picked (their replicated hull), or none while they have no player here.</summary>
        static VesselClassType FriendHull(string id, string name)
        {
            var player = FriendPlayer(id, name);
            if (!player) return default;
            var hull = player.NetDefaultVesselType.Value;
            return VesselRequirement.IsConcrete(hull) ? hull : default;
        }

        // Who is in the lobby and the hull each friend picked, so the page redraws when a friend changes seat.
        int PartySignature()
        {
            // A friend's reported pilot, element and artifact redraw it too.
            int sig = _friends.Count * 7919 + VoyagePartySeats.Version;
            for (int i = 0; i < _friends.Count; i++)
                sig = sig * 31 + (int)FriendHull(_friendIds[i], _friends[i]) + 1;
            return sig;
        }

        void Refresh()
        {
            if (!Root.gameObject.activeInHierarchy && _offer == null) return;
            var squad = Seats();
            bool editable = squad != null && !string.IsNullOrEmpty(SeatKey);
            bool guest = Guest;

            VoyageKit.Set(_guestLine, guest ? _lines?.ArkLobbyLineGuest : null);
            DrawVoyage();
            DrawDomain();

            // You, then the friends in your lobby in the seats after yours (as the voyage seats them), then an AI wingmate
            // in each seat left.
            int mine = Mathf.Max(0, VoyageSeatRecord.MySeatOf(squad));
            for (int seat = 0; seat < _seatViews.Count; seat++)
            {
                int friend = VoyageRules.FriendAt(seat, mine, _friends.Count);
                if (friend >= 0) DrawFriend(_seatViews[seat], seat, _friendIds[friend], _friends[friend]);
                else DrawSeat(_seatViews[seat], squad, seat, you: seat == mine, editable);
            }
            DrawFills();
            DrawSwap(squad, mine, editable && !guest);
            DrawSailAs(squad);
            // A friend picks their seat; the host fills the AI seats and sets sail.
            // Fill from a saved squad is hidden for now (Shombith, 2026-11-21; VoyageToyDefinitionSO.offerFillFromSquad).
            bool fill = !guest && VoyageToyDefinitionSO.FillFromSquadOffered();
            _fillButton.gameObject.SetActive(fill);
            if (!fill) _fillList.gameObject.SetActive(false);
            if (_fillList.gameObject.activeSelf) DrawFill();
            // A pilot who refuses the voyage holds Set sail until their seat changes (Shombith, 2026-11-24: "refusals yes").
            int refusing = Refusing();
            _sail.interactable = !guest && _offer?.SetSail != null && refusing < 0;
            VoyageKit.Set(_sailWords, guest ? _lines?.ArkHostSails : _lines?.CardSetSail);
            if (refusing >= 0 && _quayWords)
                VoyageKit.Set(_sailAs, TemplateText.Fill(_quayWords.RefusesBlock, "pilot", _seatViews[refusing].PilotName));
            if (_picker.IsOpen) _picker.Refresh();
            if (_vessels.IsOpen) _vessels.Refresh();
            if (_pilots.IsOpen) _pilots.Refresh();
            if (_types.IsOpen) _types.Refresh();
        }

        void DrawVoyage() => _header.Draw(_offer, _difficulty, SeatKey);

        readonly List<IReadOnlyList<VesselArchetype>> _shownArchetypes = new();

        // Each seat's chip: the asked archetype its vessel fills in the squad's best assignment (VoyageSeatFill), the
        // vessels as the seats show them (a friend's own hull included); none for a voyage that asks for nothing.
        void DrawFills()
        {
            string job = VoyageArchetypesSO.JobOf(SeatKey);
            var seats = _archetypes ? _archetypes.AskOf(job, VoyageId) : System.Array.Empty<VesselArchetype>();
            _shownArchetypes.Clear();
            foreach (var view in _seatViews)
                _shownArchetypes.Add(_archetypes ? _archetypes.ArchetypesOf(view.Shown) : System.Array.Empty<VesselArchetype>());
            var filled = VoyageSeatFill.Assign(seats, _shownArchetypes);
            for (int i = 0; i < _seatViews.Count; i++)
            {
                var view = _seatViews[i];
                int at = VoyageSeatFill.SeatOf(filled, i);
                string none = _quayWords ? _quayWords.FillsNone : null;
                bool shown = seats.Count > 0 && _quayWords && view.Shown != default && (at >= 0 || !string.IsNullOrEmpty(none));
                view.Chip.gameObject.SetActive(shown);
                if (!shown) continue;
                var f = at >= 0 ? filled[at] : default;
                view.FillsMet.Set(f.Meets, f.Meets > 0f ? _kit.Light : VoyageKit.Fade(_kit.Sub, 0.8f));
                VoyageKit.Set(view.Fills, at >= 0 ? TemplateText.Fill(_quayWords.Fills, "archetype", _archetypes.NameOf(f.Archetype)) : none);
                view.Fills.color = at >= 0 ? _kit.Light : _kit.Sub;
                bool half = at >= 0 && f.Meets < 1f;
                VoyageKit.Set(view.FillsHalf, half
                    ? TemplateText.Fill(_quayWords.FillsHalf, "rank", _quayWords.Rank(f.Rank(_shownArchetypes)))
                    : null);
                float w = Mathf.Ceil(view.Fills.GetPreferredValues(view.Fills.text).x);
                float hw = half ? Mathf.Ceil(view.FillsHalf.GetPreferredValues(view.FillsHalf.text).x) : 0f;
                VoyageKit.At(view.FillsHalf.rectTransform.parent as RectTransform, 38f + w + 10f, 0f, hw, 30f);
                VoyageKit.At(view.Chip, 0f, FillsY - SeatY, 38f + w + (half ? 10f + hw : 0f) + 12f, 30f);
            }
        }

        // The line-up fit over the seats (Rev 151 D): "LINE-UP FIT  2 / 3  +20% pay", how a seat is met at the right, and
        // the bar under them lit to the fit's share of 3. Read from the seats as they are shown (a friend's own hull
        // included), the same vessels the Fills chips stand on.
        void BuildFit()
        {
            _fit = At("LineUpFit", FitX, FitY, FitWidth, FitBarY + FitBarHeight);
            var words = At("Words", 0f, 0f, FitWidth * 0.6f, 24f, _fit);
            VoyageKit.Row(words, 14f).childForceExpandHeight = true;
            _fitLabel = _kit.Label(words, 14, _kit.Sub);
            _fitLabel.overflowMode = TextOverflowModes.Overflow;
            _fitValue = _kit.Text(words, 18, _kit.Light, TextAlignmentOptions.Left);
            _fitValue.overflowMode = TextOverflowModes.Overflow;
            _fitPay = _kit.Text(words, 14, _kit.Sub, TextAlignmentOptions.Left);
            _fitPay.overflowMode = TextOverflowModes.Overflow;
            _fitHow = _kit.Text(At("How", FitWidth * 0.5f, 0f, FitWidth * 0.5f, 24f, _fit), 14, _kit.Sub, TextAlignmentOptions.Right);
            VoyageKit.Stretch(_fitHow.rectTransform);
            var bar = At("Bar", 0f, FitBarY, FitWidth, FitBarHeight, _fit);
            VoyageKit.Block(bar, VoyageKit.Fade(_kit.Outline, 0.45f));
            _fitFill = At("Fill", 0f, 0f, 0f, FitBarHeight, bar);
            VoyageKit.Block(_fitFill, _kit.Light);
        }

        void DrawFit()
        {
            string job = VoyageArchetypesSO.JobOf(SeatKey);
            var ask = _archetypes ? _archetypes.AskOf(job, VoyageId) : System.Array.Empty<VesselArchetype>();
            bool shown = _archetypes && _quayWords && ask.Count > 0;
            _fit.gameObject.SetActive(shown);
            if (!shown) return;
            float fit = VesselArchetypes.Fit(ask, _shownArchetypes);
            VoyageKit.Set(_fitLabel, _quayWords.LineUpFit);
            VoyageKit.Set(_fitValue, TemplateText.Fill(_quayWords.LineUpFitValue, "fit", VoyageArchetypesSO.FitText(fit)));
            int percent = Mathf.RoundToInt(_archetypes.FitPayPerPoint * fit * 100f);
            bool pays = _offer != null && _offer.Pays && percent > 0;
            VoyageKit.Set(_fitPay, pays
                ? TemplateText.Fill(_quayWords.LineUpFitPay, "percent", percent.ToString(CultureInfo.InvariantCulture))
                : null);
            // A friend's machine says who picks what at the right instead (the guest line).
            VoyageKit.Set(_fitHow, Guest ? null : _quayWords.LineUpFitHow);
            VoyageKit.At(_fitFill, 0f, 0f, FitWidth * Mathf.Clamp01(fit / ask.Count), FitBarHeight);
        }

        // ── The crew's swap (Rev 151 D) ──────────────────────────────────────

        /// <summary>"NAME  ·  SEAT" in a seat's pilot box: "You" on your own seat, else "Seat 2".</summary>
        string SaysLabel(string pilot, int seat, bool you)
        {
            if (string.IsNullOrEmpty(pilot) || !_quayWords) return pilot;
            string where = you ? _quayWords.SeatYou
                : TemplateText.Fill(_quayWords.SeatNumber, "n", (seat + 1).ToString(CultureInfo.InvariantCulture));
            return string.IsNullOrEmpty(where) ? pilot : TemplateText.Fill(_quayWords.SeatSays, "pilot", pilot, "seat", where);
        }

        // The seats' vessels as shown, as one number: Keep holds until it changes.
        int LineUpSignature()
        {
            int sig = 17;
            foreach (var view in _seatViews) sig = sig * 31 + (int)view.Shown;
            return sig;
        }

        /// <summary>
        /// The crew's one recommended swap (<see cref="VoyageSwapAdvice"/>) among the vessels in your hangar not flown
        /// already, for a seat yours to change (an AI seat takes any hull the voyage AI can fly,
        /// <see cref="ArkEscortRoles.AiCanFly"/>), the AI seats tried before yours. The seat's pilot speaks it and the
        /// ghost card offers it; once swapped they say so and Undo swap stands; once kept they agree, until the line-up
        /// changes. Nothing on a friend's machine (the host fills the AI seats) or for a voyage that asks for nothing.
        /// </summary>
        void DrawSwap(SavedSquad squad, int mine, bool editable)
        {
            _offering = false;
            string key = SeatKey;
            string job = VoyageArchetypesSO.JobOf(key);
            var ask = _archetypes ? _archetypes.AskOf(job, VoyageId) : System.Array.Empty<VesselArchetype>();
            if (!editable || squad == null || ask.Count == 0 || !_quayWords)
            {
                _swapCard.Hide();
                return;
            }

            // A swap made here, while its seat still holds it: the pilot takes it, and Undo swap stands.
            if (_swapKey == key && _swapSeat >= 0 && _swapSeat < _seatViews.Count && _seatViews[_swapSeat].Shown == _swapTo)
            {
                _swapCard.Swapped();
                Speak(_swapSeat, TemplateText.Fill(_quayWords.SwapTaken, "vessel", CardName(_swapTo), "archetype",
                    _archetypes.NameOf(_swapFills)));
                return;
            }
            _swapKey = null;
            _swapSeat = -1;

            // Kept: the pilot agrees, and no card until the line-up changes.
            if (_keptKey == key && _keptSig == LineUpSignature())
            {
                _swapCard.Hide();
                if (_keptSeat >= 0 && _seatViews[_keptSeat].Shown == _keptVessel)
                    Speak(_keptSeat, TemplateText.Fill(_quayWords.SwapKept, "vessel", CardName(_keptVessel)));
                return;
            }
            _keptKey = null;

            _rules.Offer(VoyageSeats.Vessel, squad, Mathf.Max(0, mine), _owned);
            _candidates.Clear();
            _candidateArchetypes.Clear();
            foreach (var o in _owned)
            {
                bool flown = false;
                foreach (var view in _seatViews) flown |= view.Shown == o.Vessel;
                if (flown) continue;
                _candidates.Add(o.Vessel);
                _candidateArchetypes.Add(_archetypes.ArchetypesOf(o.Vessel));
            }
            _seatOrder.Clear();
            for (int s = 0; s < _seatViews.Count; s++) if (s != mine) _seatOrder.Add(s);
            if (mine >= 0 && mine < _seatViews.Count) _seatOrder.Add(mine);
            bool Allowed(int seat, int c) =>
                !_seatViews[seat].Friend && VoyageSeats.CanEdit(squad, seat) && (seat == mine || ArkEscortRoles.AiCanFly(_candidates[c]));
            if (!VoyageSwapAdvice.Best(ask, _shownArchetypes, _candidateArchetypes, Allowed, _seatOrder, out _advice))
            {
                _swapCard.Hide();
                return;
            }
            _offering = true;
            _adviceVessel = _candidates[_advice.Candidate];
            var vessel = _rules.VesselOf(_adviceVessel);
            string fills = _archetypes.NameOf(_advice.Fills);
            _swapCard.Offer(_rules, VoyageSeats.HullOf(vessel), CardName(_adviceVessel),
                TemplateText.Fill(_quayWords.SwapGain, "archetype", fills, "gain", VoyageArchetypesSO.FitText(_advice.Gain)),
                _quayWords.SwapIn);
            Speak(_advice.Seat, TemplateText.Fill(_quayWords.SwapSay, "old", CardName(_seatViews[_advice.Seat].Shown),
                "vessel", CardName(_adviceVessel), "archetype", fills));
        }

        string CardName(VesselClassType cls) => _rules.VesselOf(cls) is { } v ? v.CardName : cls.ToString();

        // The seat's pilot says it, in Light, in their box (over what they say of the voyage).
        void Speak(int seat, string line)
        {
            if (seat < 0 || seat >= _seatViews.Count || string.IsNullOrEmpty(line)) return;
            var view = _seatViews[seat];
            view.Quote.gameObject.SetActive(true);
            VoyageKit.Set(view.Quote, TemplateText.Fill(_quayWords.CrewQuote, "say", line));
            view.Quote.color = VoyageKit.Fade(_kit.Light, QuoteLight);
        }

        /// <summary>The ghost card pressed: its vessel takes the seat the crew named.</summary>
        void TakeSwap()
        {
            if (!_offering || Guest) return;
            string key = SeatKey;
            int seat = _advice.Seat;
            _swapKey = key;
            _swapSeat = seat;
            _swapFrom = _seatViews[seat].Shown;
            _swapTo = _adviceVessel;
            _swapFills = _advice.Fills;
            if (!_rules.PickVoyage(key, seat, VoyageSeats.Vessel, new VoyageSeats.Option { Vessel = _swapTo }))
            {
                _swapKey = null;
                _swapSeat = -1;
                Refresh();
            }
        }

        /// <summary>Undo swap: the seat takes back the vessel it had.</summary>
        void UndoSwap()
        {
            if (_swapKey != SeatKey || _swapSeat < 0 || Guest) return;
            int seat = _swapSeat;
            var from = _swapFrom;
            _swapKey = null;
            _swapSeat = -1;
            if (!_rules.PickVoyage(SeatKey, seat, VoyageSeats.Vessel, new VoyageSeats.Option { Vessel = from })) Refresh();
        }

        /// <summary>Keep: the seat stays as it is; its pilot agrees and the card waits for another line-up.</summary>
        void KeepSeat()
        {
            if (!_offering) return;
            _keptKey = SeatKey;
            _keptSig = LineUpSignature();
            _keptSeat = _advice.Seat;
            _keptVessel = _seatViews[_advice.Seat].Shown;
            Refresh();
        }

        // "You sail as <vessel> - <element>": the hull the voyage spawns you in (VoyageLaunch.HullThatSails, the same
        // call Set sail makes) and your seat's element, from the seats Set sail sails.
        // "Pay 33" left of Set sail: what the job pays at this difficulty (the quay's number).
        void DrawSailAs(SavedSquad squad)
        {
            _sailAsFlower.parent.gameObject.SetActive(false);
            _sailAs.richText = false;
            bool pays = _offer != null && _offer.Pays && _quayWords;
            VoyageKit.Set(_sailAs, pays
                ? TemplateText.Fill(_quayWords.ArkPay, "pay", VoyageBoard.PayAt(_offer, _difficulty).ToString(CultureInfo.InvariantCulture))
                : null);
            DrawFit();
        }

        /// <summary>A seat's state over its hull (Rev 115 A): you, a friend in your lobby, or the AI.</summary>
        public enum SeatState
        {
            You = 0,
            Friend = 1,
            Ai = 2,
        }

        /// <summary>What a seat on the Ark page is: yours, a friend's (<see cref="VoyageRules.FriendAt"/>), else the AI's.</summary>
        public static SeatState StateOf(int seat, int mySeat, int friends) =>
            seat == mySeat ? SeatState.You : VoyageRules.FriendAt(seat, mySeat, friends) >= 0 ? SeatState.Friend : SeatState.Ai;

        void State(SeatView view, SeatState state)
        {
            // You in cyan, a friend in Lime (they are here and ready to sail with you), the AI in Sub.
            var (words, color) = state switch
            {
                SeatState.You => (_lines?.ArkYou, _kit.Cyan),
                SeatState.Friend => (_lines?.ArkInLobby, _kit.CtaFill),
                _ => (_lines?.ArkWingmate, _kit.Sub),
            };
            view.StateRoot.gameObject.SetActive(!string.IsNullOrEmpty(words));
            VoyageKit.Set(view.State, words);
            view.State.color = color;
            view.StateDot.Set(color, color);
            // One thin line under the hull: cyan under your seat, the muted line under the others.
            view.Rule.color = state == SeatState.You ? _kit.Cyan : VoyageKit.Fade(_kit.Outline, 0.6f);
        }

        void Foot(SeatView view, SeatState state, string line)
        {
            view.Change.gameObject.SetActive(state == SeatState.You && string.IsNullOrEmpty(line));
            view.AiButtons.gameObject.SetActive(state == SeatState.Ai && !Guest);
            // The Ark Race is raced against two AI Arks for now: no friend joins it (Shombith, 2026-11-30).
            if (view.Invite) view.Invite.gameObject.SetActive(!IsArkRace);
            VoyageKit.Set(view.Line, line);
        }

        /// <summary>The seat's pilot, whole inside its 84 x 100 face box (Rev 138 Seats) (<see cref="VoyageKit.ShowCover"/>). A bare
        /// <see cref="VoyageKit.Show"/> left the picture at its default 100 x 100, so the box's mask cut the face off
        /// (Shombith, 2026-11-21: "the pilots images are getting cropped").</summary>
        static void ShowFace(SeatView view, Sprite portrait) =>
            VoyageKit.ShowCover(view.Portrait, portrait, FaceBox, VoyageKit.FaceFocus);

        static readonly Vector2 FaceBox = new(64f, 76f);

        void DrawSeat(SeatView view, SavedSquad squad, int seat, bool you, bool editable)
        {
            view.Root.gameObject.SetActive(true);
            view.Friend = false;
            var state = you ? SeatState.You : SeatState.Ai;
            VoyageKit.Set(view.Role, _rules.Role(seat));
            State(view, state);
            if (squad == null)
            {
                _rules.SetHull(view.Hull, null);
                ShowFace(view, null);
                VoyageKit.Set(view.Vessel, null);
                view.Shown = default;
                DrawClass(view, null);
                RebuildNameRow(view);
                DrawMood(view, PilotMood.None, null);
                view.HullButton.interactable = false;
                VoyageKit.Set(view.Pilot, null);
                view.PilotButton.interactable = false;
                VoyageKit.Set(view.Element, null);
                view.Flower.parent.gameObject.SetActive(false);
                Foot(view, state, _lines?.CardNoSquad);
                return;
            }
            var slot = squad.GetSlot(seat);
            var vessel = _rules.VesselOf(slot.Vessel);
            var pilot = _rules.PilotOf(slot, vessel);
            bool canEdit = editable && VoyageSeats.CanEdit(squad, seat);
            _rules.SetHull(view.Hull, VoyageSeats.HullOf(vessel));
            ShowFace(view, pilot ? pilot.Portrait : null);
            VoyageKit.Set(view.Vessel, vessel ? vessel.CardName : null);
            view.Shown = vessel ? vessel.Class : default;
            DrawClass(view, vessel);
            RebuildNameRow(view);
            DrawMood(view, VoyageQuay.MoodOf(_offer, slot, pilot), VoyageSeats.PilotName(slot, pilot, true));
            // The pilot's name and seat in their box (Rev 151 D); the artifact is chosen in Pilots.
            VoyageKit.Set(view.Pilot, SaysLabel(VoyageSeats.PilotName(slot, pilot, canEdit), seat, you));
            view.Flower.parent.gameObject.SetActive(slot.Element != Element.None);
            VoyageSeatPicker.Petals(view.Flower, slot.Element);
            VoyageKit.Set(view.Element, _rules.ElementName(slot.Element));
            PlaceFlower(view);

            // Your seat changes here when it is yours to change; an AI seat keeps its two buttons.
            Foot(view, state, you && !canEdit ? _lines?.CardNoSquad : null);
            view.ChangeButton.interactable = canEdit;
            view.HullButton.interactable = canEdit;
            view.Wingmate.interactable = canEdit;
            view.PilotButton.interactable = canEdit;
        }

        void DrawFriend(SeatView view, int seat, string id, string name)
        {
            view.Root.gameObject.SetActive(true);
            view.Friend = true;
            VoyageKit.Set(view.Role, _rules.Role(seat));
            State(view, SeatState.Friend);
            // The hull the friend picked on their own page (their replicated hull); their pilot, element and artifact as
            // their machine reported them (VoyagePartySeats), once it has.
            var player = FriendPlayer(id, name);
            var reported = player ? VoyagePartySeats.Of(player.OwnerClientId) : null;
            // The seat they reported names their hull (the host's own seat comes only this way); else their replicated hull.
            var reportedHull = reported != null ? reported.Slot.Vessel : default;
            var vessel = _rules.VesselOf(VesselRequirement.IsConcrete(reportedHull) ? reportedHull : FriendHull(id, name));
            _rules.SetHull(view.Hull, VoyageSeats.HullOf(vessel));
            VoyageKit.Set(view.Vessel, vessel ? vessel.CardName : name);
            view.Shown = vessel ? vessel.Class : default;
            DrawClass(view, vessel);
            RebuildNameRow(view);
            // A friend's mood is theirs to show on their own page.
            DrawMood(view, PilotMood.None, null);
            // A friend picks their own vessel on their own page.
            view.HullButton.interactable = false;
            view.PilotButton.interactable = false;
            if (reported != null)
            {
                var slot = reported.Slot;
                var pilot = _rules.PilotOf(slot, vessel);
                ShowFace(view, pilot ? pilot.Portrait : null);
                VoyageKit.Set(view.Pilot, SaysLabel(!string.IsNullOrEmpty(reported.PilotName) ? reported.PilotName
                    : VoyageSeats.PilotName(slot, pilot, false), seat, false));
                view.Flower.parent.gameObject.SetActive(slot.Element != Element.None);
                VoyageSeatPicker.Petals(view.Flower, slot.Element);
                VoyageKit.Set(view.Element, _rules.ElementName(slot.Element));
                PlaceFlower(view);
            }
            else
            {
                ShowFace(view, null);
                VoyageKit.Set(view.Pilot, vessel ? SaysLabel(name, seat, false) : null);
                view.Flower.parent.gameObject.SetActive(false);
                VoyageKit.Set(view.Element, null);
            }
            Foot(view, SeatState.Friend, TemplateText.Fill(_lines?.ArkFriendLine, "name", name));
        }

        // The element's flower stands 8 left of its word, which is right-aligned to the seat's edge.
        static void PlaceFlower(SeatView view)
        {
            float w = Mathf.Ceil(view.Element.GetPreferredValues(view.Element.text).x);
            var box = (RectTransform)view.Flower.parent;
            box.anchoredPosition = new Vector2(SeatWidth - w - 8f - 20f, box.anchoredPosition.y);
        }

        /// <summary>The seat vessel's archetypes beside its name (Rev 146 A): the primary Light when the open voyage asks
        /// for one of the vessel's archetypes (or asks for nothing), muted when not, then its second and third muted;
        /// nothing for a vessel with none.</summary>
        void DrawClass(SeatView view, SO_Vessel vessel)
        {
            var all = _archetypes && vessel ? _archetypes.ArchetypesOf(vessel.Class) : null;
            bool any = all != null && all.Count > 0 && all[0] != VesselArchetype.None;
            view.Class.gameObject.SetActive(any);
            view.ClassRest.gameObject.SetActive(any && all.Count > 1);
            if (!any) return;
            string job = VoyageArchetypesSO.JobOf(SeatKey);
            bool lit = _archetypes.AskOf(job, VoyageId).Count == 0 || _archetypes.Meets(job, VoyageId, vessel.Class) > 0f;
            VoyageKit.Set(view.Class, _archetypes.NameOf(all[0]));
            view.Class.color = lit ? _kit.Light : VoyageKit.Fade(_kit.Sub, 0.6f);
            if (all.Count < 2) return;
            string join = _quayWords ? _quayWords.ArchetypeJoin : " ";
            var rest = new System.Text.StringBuilder();
            for (int i = 1; i < all.Count; i++) rest.Append(i == 1 ? join.TrimStart() : join).Append(_archetypes.NameOf(all[i]));
            VoyageKit.Set(view.ClassRest, rest.ToString());
        }

        // The name row laid by hand from each word's own width, 14 apart, so the archetypes always stand after the name
        // (the row's layout group kept an old width: "SparrowSapper", Shombith 2026-11-29).
        const float NameGap = 14f;

        static void RebuildNameRow(SeatView view)
        {
            if (!view.Vessel || view.Vessel.transform.parent is not RectTransform row) return;
            if (row.TryGetComponent(out HorizontalLayoutGroup group)) group.enabled = false;
            float x = 0f, h = row.rect.height;
            for (int i = 0; i < row.childCount; i++)
            {
                var child = (RectTransform)row.GetChild(i);
                if (!child.gameObject.activeSelf) continue;
                float w = child.TryGetComponent(out TMP_Text text)
                    ? Mathf.Ceil(text.GetPreferredValues(text.text ?? string.Empty).x)
                    : child.TryGetComponent(out LayoutElement le) ? le.preferredWidth : child.rect.width;
                if (w <= 0f) continue;
                child.anchorMin = child.anchorMax = new Vector2(0f, 0.5f);
                child.pivot = new Vector2(0f, 0.5f);
                child.anchoredPosition = new Vector2(x, 0f);
                child.sizeDelta = new Vector2(w, h);
                x += w + NameGap;
            }
        }

        /// <summary>The seat pilot's mood for the open voyage: the mark, the mood and why; nothing for a voyage with no
        /// giver (the Crystal Run).</summary>
        void DrawMood(SeatView view, PilotMood mood, string pilotName)
        {
            view.Feels = mood;
            view.PilotName = pilotName;
            bool any = mood != PilotMood.None && _quayWords;
            view.MoodRow.gameObject.SetActive(any);
            view.Reason.gameObject.SetActive(any);
            view.Quote.gameObject.SetActive(any);
            if (!any) return;
            var refuse = ColorTrace.Retrace(ColorTrace.Ui, VoyageHudColors.ThreatAuthored);
            view.MoodMark.Set(mood, _kit.Light, VoyageKit.Fade(_kit.Outline, 0.8f), refuse);
            var said = mood == PilotMood.Refuses ? refuse : _kit.Light;
            VoyageKit.Set(view.Mood, _quayWords.MoodName(mood));
            view.Mood.color = said;
            VoyageKit.Set(view.Reason, _quayWords.Why(mood));
            VoyageKit.Set(view.Quote, TemplateText.Fill(_quayWords.CrewQuote, "say", _quayWords.Say(mood)));
            view.Quote.color = mood == PilotMood.Refuses ? refuse : VoyageKit.Fade(_kit.Light, QuoteLight);
        }

        /// <summary>The first seat whose pilot refuses the open voyage, or -1 (Set sail waits until it is changed).</summary>
        int Refusing()
        {
            for (int i = 0; i < _seatViews.Count; i++)
                if (_seatViews[i].Root.gameObject.activeSelf && _seatViews[i].Feels == PilotMood.Refuses) return i;
            return -1;
        }

        // ── Invite a friend ──────────────────────────────────────────────────

        // The friends list Menu_Main already has (as the Arcade lobby's add-a-friend slot opens it).
        static void InviteFriend()
        {
            var panel = Object.FindFirstObjectByType<FriendsListPanel>(FindObjectsInactive.Include);
            if (!panel)
            {
                CSDebug.LogWarning("[Voyages] No friends list in this scene to invite from.");
                return;
            }
            if (panel.IsEmbedded) panel.FocusList();
            else panel.Show();
        }

        // ── Fill the AI seats from a saved squad ─────────────────────────────

        void ToggleFill()
        {
            bool open = !_fillList.gameObject.activeSelf;
            var squads = VoyageSeats.Book?.Squads;
            // One saved squad needs no list: it fills at once.
            if (open && squads is { Count: 1 })
            {
                Fill(squads[0]);
                return;
            }
            _fillList.gameObject.SetActive(open);
            if (open)
            {
                _fillList.SetAsLastSibling();
                DrawFill();
            }
        }

        void DrawFill()
        {
            var squads = VoyageSeats.Book?.Squads;
            int count = squads?.Count ?? 0;
            int rows = Mathf.Max(1, count);
            for (int i = 0; i < rows; i++)
            {
                while (_fillRows.Count <= i)
                {
                    int index = _fillRows.Count;
                    var row = At("Squad" + index, 0f, 0f, FillWidth, FillRow, _fillList);
                    var hit = VoyageKit.Block(row, VoyageKit.Clear, hit: true);
                    var b = row.gameObject.AddComponent<Button>();
                    b.targetGraphic = hit;
                    b.transition = Selectable.Transition.None;
                    b.onClick.AddListener(() => FillIndex(index));
                    var words = _kit.Text(row, 16, _kit.Light, TextAlignmentOptions.Left);
                    VoyageKit.Stretch(words.rectTransform);
                    words.rectTransform.offsetMin = new Vector2(18f, 0f);
                    _fillRows.Add((row, words));
                }
                var (root, text) = _fillRows[i];
                root.gameObject.SetActive(true);
                VoyageKit.At(root, 0f, i * FillRow, FillWidth, FillRow);
                VoyageKit.Set(text, count == 0 ? _lines?.ArkFillNone : _rules.SquadName(squads[i]));
                text.color = count == 0 ? _kit.Sub : _kit.Light;
            }
            for (int i = rows; i < _fillRows.Count; i++) _fillRows[i].root.gameObject.SetActive(false);
            // The list stands over the button, 12 above it.
            float h = rows * FillRow;
            VoyageKit.At(_fillList, 0f, BarY - 12f - h, FillWidth, h);
        }

        void FillIndex(int index)
        {
            var squads = VoyageSeats.Book?.Squads;
            if (squads == null || index < 0 || index >= squads.Count) return;
            Fill(squads[index]);
        }

        void Fill(SavedSquad preset)
        {
            _fillList.gameObject.SetActive(false);
            Seats();
            if (Guest) return;
            _rules.FillFromPreset(SeatKey, preset, _friends.Count);
        }

        // ── The seat popup ───────────────────────────────────────────────────

        void OpenPicker(int seat, int kind)
        {
            var squad = Seats();
            // A friend changes only their own seat.
            if (Guest && seat != VoyageSeatRecord.MySeatOf(squad)) return;
            _picker.Open(_offer, seat, kind, SeatKey);
        }

        /// <summary>Open Pilots on <paramref name="seat"/> (its pilot pressed, or Change wingmate).</summary>
        void OpenPilots(int seat)
        {
            var squad = Seats();
            // A friend changes only their own seat.
            if (Guest && seat != VoyageSeatRecord.MySeatOf(squad)) return;
            _picker.Close();
            _vessels.Close();
            _types.Close();
            _pilots.Open(_offer, seat, SeatKey);
        }

        /// <summary>Open Vessels on <paramref name="seat"/> (its hull pressed).</summary>
        void OpenVessels(int seat)
        {
            var squad = Seats();
            // A friend changes only their own seat.
            if (Guest && seat != VoyageSeatRecord.MySeatOf(squad)) return;
            _picker.Close();
            _pilots.Close();
            _types.Close();
            _vesselsSeat = seat;
            _vessels.Open(_offer, seat, SeatKey, _difficulty);
        }

        /// <summary>Vessels opened from the quay (See every class): your seat of <paramref name="offer"/>'s voyage, made
        /// now as Your Ark would make it.</summary>
        public void BrowseVessels(VoyageBoard.Offer offer, int difficulty)
        {
            _offer = offer;
            _difficulty = difficulty;
            var squad = Seats();
            if (squad == null || string.IsNullOrEmpty(SeatKey)) return;
            _picker.Close();
            _vesselsSeat = Mathf.Max(0, VoyageSeatRecord.MySeatOf(squad));
            _vessels.Open(offer, _vesselsSeat, SeatKey, difficulty);
        }

        /// <summary>Every archetype opened from the quay (See every archetype): for your seat of <paramref name="offer"/>'s
        /// voyage.</summary>
        public void BrowseArchetypes(VoyageBoard.Offer offer, int difficulty)
        {
            _offer = offer;
            _difficulty = difficulty;
            var squad = Seats();
            if (squad == null || string.IsNullOrEmpty(SeatKey)) return;
            _picker.Close();
            _vesselsSeat = Mathf.Max(0, VoyageSeatRecord.MySeatOf(squad));
            _types.Open(offer, _vesselsSeat, SeatKey, difficulty, VesselArchetype.None);
        }

        /// <summary>The overlays that can stand over another page (Vessels and Every archetype over the quay).</summary>
        public void TickOverlays(float dt)
        {
            _vessels.Tick(dt);
            _types.Tick(dt);
        }

        public void ClosePicker()
        {
            _picker.Close();
            // Back closes the top page first: Vessels opened from Every archetype goes back to it.
            if (_vessels.IsOpen)
            {
                _vessels.Close();
                return;
            }
            _types.Close();
            _pilots.Close();
        }

        public void Tick(float dt)
        {
            SettleSeats(dt);
            _picker.Tick(dt);
            _vessels.Tick(dt);
            _pilots.Tick(dt);
            _types.Tick(dt);
            // A friend joining, leaving or changing their hull redraws the seats.
            if ((_pollIn -= dt) <= 0f && _offer != null && Root.gameObject.activeInHierarchy)
            {
                _pollIn = PollSeconds;
                // The party's seat reports travel on the voyage's named messages: listen while the lobby is open, and a
                // friend's machine repeats its own seat now and then.
                VoyageCourseLink.EnsureListening();
                VoyageLobbyLink.EnsureListening();
                PublishSeat(force: false);
                int domainSig = DomainSignature();
                if (domainSig != _domainSig)
                {
                    _domainSig = domainSig;
                    DrawDomain();
                }
                ReadParty();
                int sig = PartySignature();
                if (sig != _partySig)
                {
                    _partySig = sig;
                    Refresh();
                }
            }
            var room = Root.rect.size;
            if (room == _fitFor) return;
            _fitFor = room;
            VoyageKit.Fit(_frame, Design);
        }

        // The seats leave room between the second and third for the ghost card while it (or Undo swap) stands, and close up
        // evenly when it goes (Keep, or nothing to offer), easing there.
        float _seatsOpen = 1f;

        void SettleSeats(float dt)
        {
            float goal = _swapCard != null && _swapCard.Standing ? 1f : 0f;
            if (Mathf.Approximately(_seatsOpen, goal) && _seatsLaid) return;
            _seatsOpen = Mathf.MoveTowards(_seatsOpen, goal, dt / SettleSeconds);
            _seatsLaid = true;
            float e = _seatsOpen * _seatsOpen * (3f - 2f * _seatsOpen);
            for (int i = 0; i < _seatViews.Count && i < SeatXs.Length; i++)
            {
                var rt = _seatViews[i].Root;
                var at = rt.anchoredPosition;
                rt.anchoredPosition = new Vector2(Mathf.Lerp(EvenSeatXs[i], SeatXs[i], e), at.y);
            }
        }

        bool _seatsLaid;

        /// <summary>Remember the player's own seat as it sails, for the popup's Last flown kit.</summary>
        public void RememberSeat()
        {
            var squad = VoyageSeatRecord.Get(SeatKey) ?? VoyageSeats.Active;
            // The line-up that sails is the one the next voyage opens on, even when no seat was changed.
            if (!Guest) VoyageSeatRecord.Remember(VoyageSeatRecord.Get(SeatKey));
            int seat = VoyageSeats.MySeat(squad);
            if (seat < 0) return;
            var slot = squad.GetSlot(seat);
            PlayerPrefs.SetString(LastKitKey, VoyageSeatPicker.Kit.Write(new VoyageSeatPicker.Kit
            {
                Vessel = slot.Vessel, PilotId = slot.PilotId, Element = slot.Element, ArtifactId = slot.ArtifactId,
            }));
        }
    }
}
