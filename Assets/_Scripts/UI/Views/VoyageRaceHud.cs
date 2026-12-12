using System.Text;
using CosmicShore.Core;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Ark Race's screen while it runs (Frogma Rev 157, picked by Shombith 2026-12-01: "A for the strip, B for the race
    /// map and the orders tab and also the left tabs showing three lanes"; the map on its side, "this in the game should be
    /// vertical ... and all these can be slidden off"; drawn on the plan page's "The final race screen"):
    /// <list type="bullet">
    /// <item>The race strip, top centre (A): the leg, its route and hoop, the clock, and every Ark at her place between
    /// Tollmoor and Gullbone with her standing.</item>
    /// <item>The standings, left (B): a row per Ark in her colour: her place, name, route, hull (the out line marked) and the
    /// crystals she has banked.</item>
    /// <item>The race map under them (B, on its side): the whole race, Tollmoor at the bottom, every Ark where she is
    /// (<see cref="VoyageRaceChartGraphic"/>).</item>
    /// <item>The orders (B): the race's order key (held), the panels key and the pause.</item>
    /// <item>A tab on each panel's edge: tap it, or press the panels key, and the panel slides off; again and it slides back.</item>
    /// <item>Near Hookwater, the hold prompt: hold the order key (or the prompt) to stop there, or to sail on.</item>
    /// <item>Gullbone's window: its clock under the strip.</item>
    /// <item>Round 5 (<c>VoyageRaceHud.Feel.cs</c>): the boost bar, the speed lines and the finish card.</item>
    /// </list>
    /// It reads <see cref="VoyageObjective"/> ten times a second; its one action is the pause menu's own race order
    /// (<see cref="PauseMenuAction"/>). Every word is a <see cref="VoyageLines"/> Race* line.
    /// </summary>
    public sealed partial class VoyageRaceHud : MonoBehaviour
    {
        const int SortingOrder = 20002;
        const float RefreshSeconds = 0.1f, FadeSeconds = 0.25f, SlideSeconds = 0.3f;
        // The plan page's final race screen on the 1920 x 1080 frame.
        const float StripX = 560f, StripY = 28f, StripW = 800f, StripH = 104f, LineInset = 40f, LineY = 68f;
        const float StandX = 40f, StandY = 196f, StandW = 420f, RowH = 54f, RowGap = 4f;
        // The round minimap (Shombith, 2026-12-01: "inside a circular thing lets say like GTA"): its diameter, and the race
        // units from its middle to its rim.
        const float MapX = 40f, MapY = 384f, MapW = 300f, MapRange = 3400f, BlipSize = 16f;
        const float OrdX = 40f, OrdY = 712f, OrdW = 320f, OrdHead = 44f, OrdRow = 36f;
        const float TabW = 24f, TabH = 64f;
        const float PromptX = 660f, PromptY = 790f, PromptW = 640f, PromptH = 64f;
        const float BankY = 150f;
        const int Panels = 3;

        // Each panel slid off (standings, map, orders), kept for the session.
        static readonly bool[] s_hidden = new bool[Panels];

        VoyageKit _kit;
        VoyageLines _lines;
        VoyageToyDefinitionSO _def;
        CanvasGroup _group;
        RectTransform _frame, _strip, _stripLine, _pins, _rows, _mapContent, _nextStop, _ordRows, _prompt, _bank;
        readonly RectTransform[] _panel = new RectTransform[Panels];
        readonly float[] _slide = new float[Panels];
        readonly float[] _panelX = { StandX, MapX, OrdX };
        readonly float[] _panelW = { StandW, MapW, OrdW };
        readonly VoyageGlyph[] _tabArrow = new VoyageGlyph[Panels];
        TMP_Text _stripText, _stripClock, _promptHead, _promptLine, _bankClock;
        VoyageRaceChartGraphic _map;
        readonly RectTransform[] _blips = new RectTransform[VoyageRaceChart.Arks];
        readonly VoyageGlyph[] _blipGlyphs = new VoyageGlyph[VoyageRaceChart.Arks];
        VoyageCountdownRing _promptRing;
        VoyageHoldArea _promptHold;
        float _nextRefresh, _alpha, _hold;
        bool _shown, _holdSpent;
        string _rowsKey, _ordKey, _pinsKey;
        readonly TMP_Text[] _pinPlace = new TMP_Text[VoyageRaceChart.Arks];
        readonly VoyageGlyph[] _pinArk = new VoyageGlyph[VoyageRaceChart.Arks];
        VoyageObjective _o;
        readonly StringBuilder _key = new(160);

        public void Configure(VoyageHarbour harbour)
        {
            var content = harbour && harbour.Content ? harbour.Content : VoyageContentSO.Load();
            _lines = content ? content.Lines : new VoyageLines();
            _kit = new VoyageKit(VoyageBoardStyleSO.Load(), _lines, null);
            _def = VoyageToyDefinitionSO.Load();
            Build();
        }

        // ── Build ───────────────────────────────────────────────────────────

        void Build()
        {
            var go = new GameObject("VoyageRaceHud", typeof(RectTransform));
            go.transform.SetParent(transform, false);
            var root = VoyageHudColors.Overlay(go, SortingOrder, hits: true);
            _group = go.AddComponent<CanvasGroup>();
            _group.alpha = 0f;
            _group.blocksRaycasts = false;
            var safe = VoyageKit.Node("Safe", root);
            VoyageKit.Stretch(safe);
            safe.gameObject.AddComponent<SafeAreaFitter>().Apply();
            _frame = VoyageKit.Node("Frame", safe);
            VoyageKit.Fit(_frame, new Vector2(1920f, 1080f));

            BuildStrip();
            _panel[0] = Panel("Standings", StandX, StandY, StandW, RowH * 3f + RowGap * 2f, 0, fill: false);
            _rows = VoyageKit.Node("Rows", _panel[0]);
            VoyageKit.At(_rows, 0f, 0f, StandW, RowH * 3f + RowGap * 2f);
            BuildMap();
            BuildOrders();
            BuildPrompt();
            BuildBank();
            BuildFeel();
            BuildCalls();
        }

        void BuildStrip()
        {
            _strip = VoyageKit.Node("Strip", _frame);
            VoyageKit.At(_strip, StripX, StripY, StripW, StripH);
            VoyageKit.Block(_strip, Panel());
            _stripText = Place(_kit.Text(_strip, 15, _kit.Light, TextAlignmentOptions.Left), LineInset, 12f, StripW - 2f * LineInset - 120f, 22f);
            _stripClock = Place(_kit.Text(_strip, 15, VoyageHudColors.Second, TextAlignmentOptions.Right), StripW - LineInset - 120f, 12f, 120f, 22f);
            _stripLine = VoyageKit.Node("Line", _strip);
            float w = StripW - 2f * LineInset;
            VoyageKit.At(_stripLine, LineInset, LineY - 1f, w, 2f);
            VoyageKit.Block(_stripLine, VoyageKit.Fade(VoyageHudColors.Second, 0.45f));
            _pins = VoyageKit.Node("Pins", _strip);
            VoyageKit.At(_pins, 0f, 0f, StripW, StripH);
        }

        /// <summary>A panel that slides off to the left, with its tab on its right edge (the tab stays on the screen).</summary>
        RectTransform Panel(string name, float x, float y, float w, float h, int index, bool fill = true)
        {
            var rt = VoyageKit.Node(name, _frame);
            VoyageKit.At(rt, x, y, w, h);
            if (fill) VoyageKit.Block(rt, Panel());
            var tab = VoyageKit.Node("Tab", rt);
            VoyageKit.At(tab, w, h * 0.5f - TabH * 0.5f, TabW, TabH);
            VoyageKit.Block(tab, Panel(), hit: true);
            var edge = VoyageKit.Node("Edge", tab);
            VoyageKit.Stretch(edge);
            var outline = edge.gameObject.AddComponent<VoyageOutline>();
            outline.raycastTarget = false;
            outline.Solid(_kit.Outline);
            var button = tab.gameObject.AddComponent<Button>();
            button.transition = Selectable.Transition.None;
            button.navigation = new Navigation { mode = Navigation.Mode.None };
            int i = index;
            button.onClick.AddListener(() => Toggle(i));
            var arrow = VoyageKit.Node("Arrow", tab);
            VoyageKit.At(arrow, TabW * 0.5f - 6f, TabH * 0.5f - 7f, 12f, 14f);
            _tabArrow[index] = arrow.gameObject.AddComponent<VoyageGlyph>();
            _tabArrow[index].raycastTarget = false;
            _tabArrow[index].color = VoyageHudColors.Second;
            _tabArrow[index].Form = s_hidden[index] ? VoyageGlyph.Shape.Right : VoyageGlyph.Shape.Left;
            _slide[index] = s_hidden[index] ? 1f : 0f;
            return rt;
        }

        /// <summary>The round minimap: the race drawn at one scale under a round mask, centred on the pilot and turned with
        /// the camera every frame (<see cref="TickMap"/>); the other Arks and the next stop wait on its rim when they are
        /// off it, and the pilot is the arrow in its middle.</summary>
        void BuildMap()
        {
            _panel[1] = Panel("RaceMap", MapX, MapY, MapW, MapW, 1, fill: false);
            var disc = VoyageKit.Node("Disc", _panel[1]);
            VoyageKit.Stretch(disc);
            var ground = disc.gameObject.AddComponent<VoyageRing>();
            ground.raycastTarget = false;
            ground.Width = 0f;
            ground.Set(VoyageKit.Fade(_kit.Popup, 1f), VoyageKit.Fade(_kit.Popup, 0.84f));
            disc.gameObject.AddComponent<Mask>().showMaskGraphic = true;

            _mapContent = VoyageKit.Node("Course", disc);
            _mapContent.anchorMin = _mapContent.anchorMax = _mapContent.pivot = new Vector2(0.5f, 0.5f);
            _mapContent.sizeDelta = Vector2.zero;
            _map = _mapContent.gameObject.AddComponent<VoyageRaceChartGraphic>();
            _map.raycastTarget = false;
            _map.Radar = true;
            _map.PixelsPerUnit = MapW * 0.5f / MapRange;
            _map.Ink = _kit.Light;
            _map.Mute = VoyageHudColors.Second;
            _map.Ground = _kit.Popup;
            _map.Lime = _kit.CtaFill;   // Lime, the call to action: the hoop to fly next

            var rim = VoyageKit.Node("Rim", _panel[1]);
            VoyageKit.Stretch(rim);
            var ring = rim.gameObject.AddComponent<VoyageRing>();
            ring.raycastTarget = false;
            ring.Width = 2f;
            ring.Set(VoyageKit.Fade(_kit.Light, 0.55f), VoyageKit.Clear);

            // The other Arks and the next stop, on the rim while they are off the map.
            var blips = VoyageKit.Node("Blips", _panel[1]);
            blips.anchorMin = blips.anchorMax = blips.pivot = new Vector2(0.5f, 0.5f);
            blips.sizeDelta = Vector2.zero;
            for (int i = 0; i < VoyageRaceChart.Arks; i++)
            {
                var b = VoyageKit.Node("Ark", blips);
                b.anchorMin = b.anchorMax = b.pivot = new Vector2(0.5f, 0.5f);
                b.sizeDelta = new Vector2(BlipSize, BlipSize);
                _blipGlyphs[i] = b.gameObject.AddComponent<VoyageGlyph>();
                _blipGlyphs[i].Form = VoyageGlyph.Shape.Right;
                _blipGlyphs[i].raycastTarget = false;
                _blips[i] = b;
                b.gameObject.SetActive(false);
            }
            _nextStop = VoyageKit.Node("NextStop", blips);
            _nextStop.anchorMin = _nextStop.anchorMax = _nextStop.pivot = new Vector2(0.5f, 0.5f);
            _nextStop.sizeDelta = new Vector2(BlipSize, BlipSize);
            var stop = _nextStop.gameObject.AddComponent<VoyageRing>();
            stop.raycastTarget = false;
            stop.Diamond = true;
            stop.Width = 2f;
            stop.Set(_kit.Light, VoyageKit.Fade(_kit.Light, 0.35f));
            _nextStop.gameObject.SetActive(false);

            // The pilot: the arrow in the middle, always pointing up (the map turns under it).
            var you = VoyageKit.Node("You", _panel[1]);
            you.anchorMin = you.anchorMax = you.pivot = new Vector2(0.5f, 0.5f);
            you.sizeDelta = new Vector2(18f, 18f);
            you.localRotation = Quaternion.Euler(0f, 0f, 90f);
            var arrow = you.gameObject.AddComponent<VoyageGlyph>();
            arrow.Form = VoyageGlyph.Shape.Right;
            arrow.color = _kit.Light;
            arrow.raycastTarget = false;
        }

        void BuildOrders()
        {
            _panel[2] = Panel("Orders", OrdX, OrdY, OrdW, OrdHead + OrdRow * 3f + 4f, 2);
            var bar = VoyageKit.Node("Bar", _panel[2]);
            VoyageKit.At(bar, 0f, 0f, 2f, OrdHead + OrdRow * 3f + 4f);
            VoyageKit.Block(bar, _kit.Outline);
            var title = Place(_kit.Label(_panel[2], 14, VoyageHudColors.Second), 16f, 14f, OrdW - 32f, 20f);
            title.text = _lines.RaceOrdersTitle ?? string.Empty;
            _ordRows = VoyageKit.Node("Rows", _panel[2]);
            VoyageKit.At(_ordRows, 0f, OrdHead, OrdW, OrdRow * 3f);
        }

        void BuildPrompt()
        {
            _prompt = VoyageKit.Node("HoldPrompt", _frame);
            VoyageKit.At(_prompt, PromptX, PromptY, PromptW, PromptH);
            VoyageKit.Block(_prompt, Panel(), hit: true);
            _promptHold = _prompt.gameObject.AddComponent<VoyageHoldArea>();
            var top = VoyageKit.Node("Top", _prompt);
            VoyageKit.At(top, 0f, 0f, PromptW, 2f);
            VoyageKit.Block(top, _kit.Light);
            var ringRt = VoyageKit.Node("Ring", _prompt);
            VoyageKit.At(ringRt, 18f, PromptH * 0.5f - 17f, 34f, 34f);
            _promptRing = ringRt.gameObject.AddComponent<VoyageCountdownRing>();
            _promptRing.raycastTarget = false;
            _promptRing.color = _kit.Light;
            _promptRing.Thickness = 3f;
            _promptRing.Inner = VoyageKit.Clear;
            _promptRing.Fill = 0f;
            Keycap(_prompt, 66f, PromptH * 0.5f - 13f, _lines.RaceOrderKey);
            _promptHead = Place(_kit.Text(_prompt, 18, _kit.Light, TextAlignmentOptions.Left), 110f, 8f, PromptW - 130f, 26f);
            _promptLine = Place(_kit.Text(_prompt, 14, VoyageHudColors.Second, TextAlignmentOptions.Left), 110f, 34f, PromptW - 130f, 20f);
            _prompt.gameObject.SetActive(false);
        }

        void BuildBank()
        {
            _bank = VoyageKit.Node("Bank", _frame);
            VoyageKit.At(_bank, 860f, BankY, 200f, 80f);
            var kicker = Place(_kit.Label(_bank, 14, VoyageHudColors.Second, TextAlignmentOptions.Center), 0f, 0f, 200f, 20f);
            kicker.text = _lines.RaceBankKicker ?? string.Empty;
            _bankClock = Place(_kit.Text(_bank, 44, _kit.Light, TextAlignmentOptions.Center), 0f, 20f, 200f, 56f);
            _bankClock.fontStyle = FontStyles.Bold;
            _bank.gameObject.SetActive(false);
        }

        // ── Each frame ──────────────────────────────────────────────────────

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            _alpha = Mathf.MoveTowards(_alpha, _shown ? 1f : 0f, dt / FadeSeconds);
            _group.alpha = _alpha;
            _group.blocksRaycasts = _shown;
            for (int i = 0; i < Panels; i++) Slide(i, dt);
            TickFeel(dt);
            if (_shown)
            {
                TickKeys(dt);
                TickMap();
            }
            if (Time.unscaledTime < _nextRefresh) return;
            _nextRefresh = Time.unscaledTime + RefreshSeconds;
            var source = VoyageObjective.Source;
            bool race = source != null && source.TryGetObjective(out _o) && _o.Goal == VoyageObjective.Kind.ArkRace
                        && _o.RaceStandings is { Length: > 0 };
            _shown = race && !VoyageScoreboard.IsOpen && !VoyageIntro.IsPlaying && !VoyagePauseChart.Showing;
            if (!race) return;
            DrawStrip();
            DrawRows();
            DrawMap();
            DrawOrders();
            DrawPrompt();
            DrawBank();
            DrawFeel();
            DrawCalls();
        }

        void Slide(int i, float dt)
        {
            float want = s_hidden[i] ? 1f : 0f;
            if (Mathf.Approximately(_slide[i], want) && _panel[i].anchoredPosition.x == SlidX(i)) return;
            _slide[i] = Mathf.MoveTowards(_slide[i], want, dt / SlideSeconds);
            var p = _panel[i].anchoredPosition;
            _panel[i].anchoredPosition = new Vector2(SlidX(i), p.y);
            _tabArrow[i].Form = s_hidden[i] ? VoyageGlyph.Shape.Right : VoyageGlyph.Shape.Left;
        }

        /// <summary>Where panel <paramref name="i"/> stands now: home, or slid left until only its tab shows.</summary>
        float SlidX(int i) => _panelX[i] - VoyageKit.Sweep(_slide[i]) * (_panelX[i] + _panelW[i]);

        void Toggle(int i) => s_hidden[i] = !s_hidden[i];

        /// <summary>The panels key slides every panel off (or, when all are off, back); the order key held gives the order.</summary>
        void TickKeys(float dt)
        {
            var keys = Keyboard.current;
            var pad = Gamepad.current;
            if (keys != null && keys.mKey.wasPressedThisFrame)
            {
                bool anyShown = false;
                for (int i = 0; i < Panels; i++) anyShown |= !s_hidden[i];
                for (int i = 0; i < Panels; i++) s_hidden[i] = anyShown;
            }

            bool can = !string.IsNullOrEmpty(_o.RaceOrder) && PauseMenuAction.Current != null && !PauseSystem.Paused;
            bool held = can && (keys != null && keys.hKey.isPressed || pad != null && pad.dpad.up.isPressed || _promptHold.Held);
            if (!held)
            {
                _hold = 0f;
                _holdSpent = false;
            }
            else if (!_holdSpent)
            {
                _hold += dt;
                if (_hold >= (_def ? _def.RaceOrderHold : 1f))
                {
                    _holdSpent = true;
                    _hold = 0f;
                    PauseMenuAction.Current.OnPauseAction();
                    _nextRefresh = 0f;
                }
            }
            if (_promptRing) _promptRing.Fill = _hold / Mathf.Max(0.05f, _def ? _def.RaceOrderHold : 1f);
        }

        // ── The strip ───────────────────────────────────────────────────────

        void DrawStrip()
        {
            VoyageKit.Set(_stripText, _o.RaceStrip);
            VoyageKit.Set(_stripClock, _o.RaceClock);
            var chart = _o.RaceChart;
            if (chart == null) return;
            float w = StripW - 2f * LineInset;

            // The cells' marks and names: built once (and again only if the names change). The Arks' pins below move every
            // refresh, so they are kept and moved instead of rebuilt (the strip rebuilt every mark, name and pin with new
            // components ten times a second while the Arks sailed: 2026-12-04 capture, VoyageRaceHud.Update AddComponent).
            _key.Clear();
            for (int k = 0; k < VoyageRaceChart.Cells; k++) _key.Append(chart.CellName[k]).Append(';');
            string key = _key.ToString();
            if (key != _pinsKey)
            {
                _pinsKey = key;
                Clear(_pins);
                for (int i = 0; i < VoyageRaceChart.Arks; i++) { _pinPlace[i] = null; _pinArk[i] = null; }
                for (int k = 0; k < VoyageRaceChart.Cells; k++)
                {
                    float x = LineInset + w * k / (VoyageRaceChart.Cells - 1);
                    var mark = VoyageKit.Node("Place", _pins);
                    VoyageKit.At(mark, x - 7f, LineY - 7f, 14f, 14f);
                    var ring = mark.gameObject.AddComponent<VoyageRing>();
                    ring.raycastTarget = false;
                    ring.Diamond = k == 0 || k == VoyageRaceChart.Cells - 1;
                    ring.Width = 2f;
                    ring.Set(_kit.Light, _kit.Popup);
                    var name = Place(_kit.Text(_pins, 14, VoyageHudColors.Second, TextAlignmentOptions.Center), x - 70f, LineY + 10f, 140f, 20f);
                    name.text = chart.CellName[k] ?? string.Empty;
                }
                for (int i = 0; i < VoyageRaceChart.Arks; i++)
                {
                    var n = Place(_kit.Text(_pins, 14, _kit.Light, TextAlignmentOptions.Center), 0f, LineY - 44f, 24f, 18f);
                    n.fontStyle = FontStyles.Bold;
                    _pinPlace[i] = n;
                    var pin = VoyageKit.Node("Ark", _pins);
                    var g = pin.gameObject.AddComponent<VoyageGlyph>();
                    g.Form = VoyageGlyph.Shape.Right;
                    g.raycastTarget = false;
                    _pinArk[i] = g;
                }
            }

            for (int i = 0; i < VoyageRaceChart.Arks; i++)
            {
                var n = _pinPlace[i];
                var g = _pinArk[i];
                if (!n || !g) continue;
                bool shown = !chart.ArkOut[i];
                float x = LineInset + w * chart.Share(i);
                bool placed = shown && chart.ArkPlace[i] > 0;
                if (n.gameObject.activeSelf != placed) n.gameObject.SetActive(placed);
                if (placed)
                {
                    VoyageKit.At(n.rectTransform, x - 12f, LineY - 44f, 24f, 18f);
                    VoyageKit.Set(n, PlaceText(chart.ArkPlace[i]));
                }
                if (g.gameObject.activeSelf != shown) g.gameObject.SetActive(shown);
                if (!shown) continue;
                float sz = chart.ArkYou[i] ? 16f : 13f;
                VoyageKit.At(g.rectTransform, x - sz * 0.5f, LineY - 24f - sz * 0.5f, sz, sz);
                if (g.color != chart.ArkColor[i]) g.color = chart.ArkColor[i];
            }
        }

        static readonly string[] s_places = { "0", "1", "2", "3", "4", "5", "6", "7", "8", "9" };
        static string PlaceText(int place) => place >= 0 && place < s_places.Length ? s_places[place] : place.ToString();

        // ── The standings ───────────────────────────────────────────────────

        void DrawRows()
        {
            var arks = _o.RaceStandings;
            _key.Clear();
            foreach (var a in arks)
                _key.Append(a.Name).Append('|').Append(a.Hold).Append('|').Append(Mathf.RoundToInt(a.Hull * 100f)).Append('|')
                    .Append(a.Route).Append('|').Append(a.Out).Append('|').Append(a.People).Append(';');
            string key = _key.ToString();
            if (key == _rowsKey) return;
            _rowsKey = key;
            Clear(_rows);
            float outLine = _def ? _def.ArkRace.OutLine : 0.25f;
            // Squads racing their own Arks (HUD C): each row says how many people race for her.
            int people = 0;
            foreach (var a in arks) people += a.People;
            bool squads = people > 1;
            float y = 0f;
            for (int k = 0; k < arks.Length; k++)
            {
                var a = arks[k];
                var ink = a.Out ? VoyageKit.Fade(_kit.Sub, 0.7f) : _kit.Light;
                var row = VoyageKit.Node("Row", _rows);
                VoyageKit.At(row, 0f, y, StandW, RowH);
                VoyageKit.Block(row, a.You ? VoyageKit.Fade(_kit.Outline, 0.45f) : Panel());
                var stripe = VoyageKit.Node("Colour", row);
                VoyageKit.At(stripe, 0f, 0f, 3f, RowH);
                VoyageKit.Block(stripe, a.Out ? VoyageKit.Fade(a.Color, 0.35f) : a.Color);

                var place = Place(_kit.Text(row, 22, ink, TextAlignmentOptions.Left), 16f, 12f, 24f, 30f);
                place.fontStyle = FontStyles.Bold;
                place.text = a.Out ? string.Empty : (k + 1).ToString();
                var name = Place(_kit.Text(row, 15, ink, TextAlignmentOptions.Left), 46f, 7f, 180f, 20f);
                name.text = a.Name ?? string.Empty;
                if (a.You) name.fontStyle = FontStyles.Bold;
                Place(_kit.Text(row, 14, a.Out ? ink : VoyageHudColors.Second, TextAlignmentOptions.Left), 46f, 28f, 180f, 18f).text =
                    squads && a.People > 0
                        ? TemplateText.Fill(_lines.RaceBoardRoutePeople, "route", a.Route ?? string.Empty, "count", a.People.ToString())
                        : a.Route ?? string.Empty;

                // The hull, the out line marked on it.
                float hull = Mathf.Clamp01(a.Hull);
                var track = VoyageKit.Node("Hull", row);
                VoyageKit.At(track, 232f, 15f, 90f, 6f);
                VoyageKit.Block(track, VoyageKit.Fade(_kit.Outline, 0.6f));
                var fill = VoyageKit.Node("Fill", track);
                VoyageKit.At(fill, 0f, 0f, 90f * hull, 6f);
                VoyageKit.Block(fill, a.Out ? ink : hull < outLine + 0.1f ? VoyageHudColors.Threat : a.Color);
                var mark = VoyageKit.Node("OutLine", track);
                VoyageKit.At(mark, 90f * outLine - 1f, -4f, 2f, 14f);
                VoyageKit.Block(mark, VoyageHudColors.Threat);
                Place(_kit.Text(row, 14, VoyageHudColors.Second, TextAlignmentOptions.Left), 232f, 27f, 90f, 18f).text =
                    TemplateText.Fill(_lines.RaceBoardHull, "hull", Mathf.RoundToInt(hull * 100f).ToString());

                var gem = VoyageKit.Node("Gem", row);
                VoyageKit.At(gem, 340f, 19f, 12f, 16f);
                var g = gem.gameObject.AddComponent<VoyageGlyph>();
                g.Form = VoyageGlyph.Shape.Gem;
                g.color = ink;
                g.raycastTarget = false;
                var hold = Place(_kit.Text(row, 15, ink, TextAlignmentOptions.Left), 358f, 16f, 54f, 22f);
                hold.fontStyle = FontStyles.Bold;
                hold.text = TemplateText.Fill(_lines.RaceBoardHold, "hold", a.Hold.ToString());
                y += RowH + RowGap;
            }
        }

        // ── The race map ────────────────────────────────────────────────────

        void DrawMap()
        {
            var chart = _o.RaceChart;
            if (chart == null) return;
            _map.Chart = chart;
            _map.Refresh();
            for (int i = 0; i < VoyageRaceChart.Arks; i++)
                if (_blipGlyphs[i]) _blipGlyphs[i].color = chart.ArkOut[i] ? VoyageKit.Fade(chart.ArkColor[i], 0.4f) : chart.ArkColor[i];
        }

        /// <summary>Every frame: the map under the pilot, turned so the camera's way is up; what is off it, on its rim.</summary>
        void TickMap()
        {
            var chart = _o.RaceChart;
            if (chart == null || !_mapContent) return;
            var cam = Camera.main;
            int you = System.Array.IndexOf(chart.ArkYou, true);
            Vector2 at = cam ? chart.Project(cam.transform.position) : you >= 0 ? chart.ArkAt[you] : Vector2.zero;
            Vector2 heading = cam ? chart.Heading(cam.transform.forward) : you >= 0 ? chart.ArkHeading[you] : Vector2.right;
            var turn = Quaternion.Euler(0f, 0f, VoyageRaceChart.RadarTurn(heading));
            float ppu = _map.PixelsPerUnit;
            Vector2 middle = VoyageRaceChart.ToRadar(at, ppu);
            _mapContent.localRotation = turn;
            _mapContent.anchoredPosition = -(Vector2)(turn * middle);

            float rim = MapW * 0.5f - BlipSize * 0.5f - 2f;
            for (int i = 0; i < VoyageRaceChart.Arks; i++)
            {
                if (!_blips[i]) continue;
                var p = Vector2.zero;
                bool off = !chart.ArkYou[i] && Rim(turn * (VoyageRaceChart.ToRadar(chart.ArkAt[i], ppu) - middle), rim, out p);
                if (_blips[i].gameObject.activeSelf != off) _blips[i].gameObject.SetActive(off);
                if (!off) continue;
                _blips[i].anchoredPosition = p;
                _blips[i].localRotation = Quaternion.Euler(0f, 0f, Mathf.Atan2(p.y, p.x) * Mathf.Rad2Deg);
            }
            var stop = chart.CellAt[Mathf.Clamp(chart.NextCell, 0, VoyageRaceChart.Cells - 1)];
            bool far = Rim(turn * (VoyageRaceChart.ToRadar(stop, ppu) - middle), rim, out var sp);
            if (_nextStop.gameObject.activeSelf != far) _nextStop.gameObject.SetActive(far);
            if (far) _nextStop.anchoredPosition = sp;
        }

        /// <summary>Whether a point on the map lies past its rim, and where on the rim it shows.</summary>
        static bool Rim(Vector2 p, float rim, out Vector2 onRim)
        {
            onRim = p;
            if (p.sqrMagnitude <= rim * rim) return false;
            onRim = p.normalized * rim;
            return true;
        }

        // ── The orders ──────────────────────────────────────────────────────

        void DrawOrders()
        {
            bool start = _o.RaceHeld;
            string order = !string.IsNullOrEmpty(_o.RaceOrder) ? _o.RaceOrder : _lines.PauseRaceStop;
            bool orderOn = !string.IsNullOrEmpty(_o.RaceOrder);
            string key = (start ? "s" : "r") + order + orderOn;
            if (key == _ordKey) return;
            _ordKey = key;
            Clear(_ordRows);
            if (start) Row(0, _lines.RaceReadyKey, _lines.RaceReady, true);
            else Row(0, _lines.RaceOrderKey, order, orderOn);
            Row(1, _lines.RacePanelsKey, _lines.RacePanelsHide, true);
            Row(2, _lines.RaceMenuKey, _lines.RaceMenuOrders, true);
        }

        void Row(int index, string keyWord, string words, bool on)
        {
            float y = index * OrdRow;
            float w = Keycap(_ordRows, 16f, y + 4f, keyWord);
            Place(_kit.Text(_ordRows, 15, on ? _kit.Light : VoyageHudColors.Second, TextAlignmentOptions.Left), 28f + w, y + 6f,
                OrdW - 44f - w, 22f).text = words ?? string.Empty;
        }

        /// <summary>A keycap at (<paramref name="x"/>, <paramref name="y"/>): an outlined box round the key's word; its width.</summary>
        float Keycap(RectTransform parent, float x, float y, string keyWord)
        {
            keyWord ??= string.Empty;
            var box = VoyageKit.Node("Keycap", parent);
            var t = _kit.Text(box, 14, _kit.Light, TextAlignmentOptions.Center);
            t.fontStyle = FontStyles.Bold;
            t.text = keyWord;
            float w = Mathf.Max(28f, t.GetPreferredValues(keyWord).x + 14f);
            VoyageKit.At(box, x, y, w, 26f);
            VoyageKit.Stretch(t.rectTransform);
            var edge = box.gameObject.AddComponent<VoyageOutline>();
            edge.raycastTarget = false;
            edge.Solid(_kit.Outline);
            return w;
        }

        // ── The prompt and the bank clock ───────────────────────────────────

        void DrawPrompt()
        {
            bool on = !string.IsNullOrEmpty(_o.RaceOrderPrompt);
            if (_prompt.gameObject.activeSelf != on) _prompt.gameObject.SetActive(on);
            if (!on) return;
            VoyageKit.Set(_promptHead, _o.RaceOrderPrompt);
            VoyageKit.Set(_promptLine, _o.RaceOrderLine);
        }

        void DrawBank()
        {
            bool on = !string.IsNullOrEmpty(_o.RaceBankClock);
            if (_bank.gameObject.activeSelf != on) _bank.gameObject.SetActive(on);
            if (on) VoyageKit.Set(_bankClock, _o.RaceBankClock);
        }

        // ── Helpers ─────────────────────────────────────────────────────────

        Color Panel() => VoyageKit.Fade(_kit.Popup, 0.84f);

        static TMP_Text Place(TMP_Text t, float x, float y, float w, float h)
        {
            VoyageKit.At(t.rectTransform, x, y, w, h);
            t.overflowMode = TextOverflowModes.Ellipsis;
            return t;
        }

        static void Clear(RectTransform rt)
        {
            for (int i = rt.childCount - 1; i >= 0; i--) Destroy(rt.GetChild(i).gameObject);
        }
    }
}
