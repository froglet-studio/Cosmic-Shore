using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Ark Race's end board (Shombith, 2026-12-03: "I want the end game scoreboard to be interesting about AI vessels
    /// as well how much they collected"; drawn on the plan page's "Play test 5: the end board"): the race and its clock as a
    /// kicker, the squad's place and the winner as the title, the pilot's line, then one card per Ark in finishing order. A
    /// card holds her place, name and when she came in (or the leg she went out on), what she banked, and her crew: every
    /// vessel with who flew it (you, a wingmate, a friend, the other Arks' AI) and what it collected, as a number and a bar
    /// against the race's top haul. Your Ark's card is outlined and your row lit; the top haul of the race and your own best
    /// are called out. <see cref="VoyageScoreboardView"/> draws the buttons (Finish, Race again). Every word is a
    /// <see cref="VoyageLines"/> RaceEnd* or RacePlace* line; every colour comes from the colour set (the Arks' from their
    /// domains, through the run). Since Frogma Rev 181 End A (picked 2026-12-08) the cards stand as a podium: the winner in
    /// the middle and highest, second left, third right, each a step lower; a person is named on their row, and with squads
    /// racing each card says how many people raced for her.
    /// </summary>
    public sealed class VoyageRaceBoard
    {
        // The plan page's end board, on the 1920 x 1080 frame.
        const float KickerY = 70f, TitleY = 106f, QuoteY = 184f;
        const float CardsY = 240f, CardW = 520f, CardH = 600f, CardGap = 40f, Pad = 28f;
        const float RowsY = 262f, RowsH = 270f, MaxRowH = 92f, BarX = 180f, BarW = 260f, BarH = 6f;
        // Each podium step down (2nd, then 3rd) lowers the card by this much and shortens it by as much.
        const float PodiumStep = 36f;

        readonly VoyageKit _kit;
        readonly VoyageLines _lines;
        readonly SO_VesselList _vessels;

        public VoyageRaceBoard(VoyageKit kit, VoyageLines lines)
        {
            _kit = kit;
            _lines = lines;
            var intro = VoyageIntroSO.LoadCrystalRun();
            _vessels = intro ? intro.Vessels : null;
        }

        /// <summary>True for an Ark Race board that carries its Arks.</summary>
        public static bool Draws(VoyageScoreboard b) =>
            b != null && b.Board == VoyageScoreboard.Kind.ArkRace && b.RaceArks.Count > 0;

        // People raced on more than one Ark (squads): each card says how many raced for her.
        bool Squads;

        public void Build(RectTransform frame, VoyageScoreboard b)
        {
            int people = 0;
            foreach (var a in b.RaceArks) people += a.People;
            Squads = people > 1;
            Line(frame, 0f, KickerY, 1920f, 30f, VoyageHudColors.Gold, TextAlignmentOptions.Center, 22, label: true,
                TemplateText.Fill(_lines.RaceEndKicker, "name", b.Name, "time", VoyageHudColors.Clock(b.Seconds)));
            Line(frame, 0f, TitleY, 1920f, 76f, _kit.Light, TextAlignmentOptions.Center, 64, label: false, Title(b))
                .fontStyle = FontStyles.Bold;
            Line(frame, 0f, QuoteY, 1920f, 30f, VoyageHudColors.Second, TextAlignmentOptions.Center, 22, label: false, b.Quote);

            // The race's top haul, and the squad's own best.
            int top = 1, topArk = -1, topSeat = -1;
            for (int a = 0; a < b.RaceArks.Count; a++)
                for (int s = 0; s < b.RaceArks[a].Crew.Count; s++)
                {
                    int n = b.RaceArks[a].Crew[s].Crystals;
                    if (n < top || n == top && topArk >= 0) continue;
                    top = n;
                    topArk = a;
                    topSeat = s;
                }

            // The podium (Frogma Rev 181 End A, picked by Shombith 2026-12-08: "endgame scoreboard can use the A"): the
            // winner in the middle and highest, second on her left, third on her right, each a step lower, every crew
            // under her Ark.
            int count = Mathf.Min(3, b.RaceArks.Count);
            float left = 960f - (count * CardW + (count - 1) * CardGap) * 0.5f;
            for (int a = 0; a < count; a++)
            {
                int slot = count == 3 ? PodiumSlot[a] : a;
                float x = left + slot * (CardW + CardGap);
                Card(frame, x, a * PodiumStep, b.RaceArks[a], b.To, top, a == topArk ? topSeat : -1);
            }
        }

        // The finishing order's slot from the left on the podium: 1st in the middle, 2nd left, 3rd right.
        static readonly int[] PodiumSlot = { 1, 0, 2 };

        string Title(VoyageScoreboard b)
        {
            VoyageScoreboard.RaceArk you = null, winner = null;
            foreach (var a in b.RaceArks)
            {
                if (a.You) you = a;
                if (a.Place == 1) winner = a;
            }
            if (winner == null) return _lines.ScoreRaceNoneTitle;
            if (you == winner) return _lines.RaceEndTitleWon;
            if (you == null || you.Out) return TemplateText.Fill(_lines.RaceEndTitleOut, "ark", winner.Name);
            return TemplateText.Fill(_lines.RaceEndTitle, "place", PlaceWord(you.Place), "ark", winner.Name);
        }

        void Card(RectTransform frame, float x, float step, VoyageScoreboard.RaceArk ark, string finish, int top, int topSeat)
        {
            var card = VoyageKit.Node(ark.You ? "YourArk" : "Ark", frame);
            float cardH = CardH - step;
            VoyageKit.At(card, x, CardsY + step, CardW, cardH);
            VoyageKit.Block(card, VoyageKit.Fade(_kit.Popup, 0.86f));
            var col = ark.Color;
            Border(card, cardH, ark.You ? 3f : 1.5f, VoyageKit.Fade(col, ark.You ? 1f : 0.45f));
            Rule(card, 0f, 0f, CardW, 8f, VoyageKit.Fade(col, ark.Out ? 0.35f : 1f));

            // Her place, name and when she came in.
            Line(card, Pad, 26f, 200f, 76f, col, TextAlignmentOptions.Left, 64, label: false,
                PlaceWord(ark.Place).ToUpperInvariant()).fontStyle = FontStyles.Bold;
            Line(card, 200f, 40f, CardW - 200f - Pad, 32f, col, TextAlignmentOptions.Right, 26, label: true, ark.Name);
            Line(card, 160f, 74f, CardW - 160f - Pad, 26f, VoyageHudColors.Second, TextAlignmentOptions.Right, 18, label: false,
                Where(ark, finish));
            // How many people raced for her, when squads raced (the rest of her crew is AI).
            if (ark.People > 0 && Squads)
                Line(card, 160f, 100f, CardW - 160f - Pad, 24f, VoyageHudColors.Second, TextAlignmentOptions.Right, 16, label: false,
                    TemplateText.Fill(_lines.RaceEndPeople, "count", ark.People.ToString()));

            // What she banked.
            var held = Line(card, Pad, 110f, 150f, 104f, _kit.Light, TextAlignmentOptions.Left, 88, label: false, ark.Hold.ToString());
            held.fontStyle = FontStyles.Bold;
            if (ark.Out) held.color = VoyageKit.Fade(_kit.Light, 0.45f);
            float numberW = held.GetPreferredValues(ark.Hold.ToString()).x;
            Line(card, Pad + numberW + 16f, 160f, CardW - numberW - 2f * Pad - 16f, 28f, VoyageHudColors.Second,
                TextAlignmentOptions.Left, 20, label: false, ark.Out ? _lines.RaceEndBankedOut : _lines.RaceEndBanked);

            // The crew.
            Rule(card, Pad, 216f, CardW - 2f * Pad, 1f, _kit.Outline);
            Line(card, Pad, 230f, 200f, 22f, _kit.Sub, TextAlignmentOptions.Left, 15, label: true, _lines.RaceEndCrew);
            Line(card, CardW - Pad - 200f, 230f, 200f, 22f, _kit.Sub, TextAlignmentOptions.Right, 15, label: true,
                _lines.RaceEndCollected);
            int n = ark.Crew.Count;
            float rowH = n > 0 ? Mathf.Min(MaxRowH, (RowsH - step) / n) : MaxRowH;
            int best = -1;
            for (int s = 0; s < n; s++)
            {
                var seat = ark.Crew[s];
                if (seat.Who == VoyageScoreboard.RaceSeatKind.You) best = s;
                Seat(card, RowsY + s * rowH, rowH, seat, top, col, ark.Out);
            }

            // The race's top haul, or your own best, under the crew.
            if (topSeat >= 0)
                Line(card, Pad, cardH - 48f, CardW - 2f * Pad, 26f, VoyageHudColors.Gold, TextAlignmentOptions.Left, 18, label: false,
                    TemplateText.Fill(_lines.RaceEndTop, "vessel", VesselName(ark.Crew[topSeat]),
                        "count", ark.Crew[topSeat].Crystals.ToString()));
            else if (ark.You && n > 0)
            {
                // Your best: your own vessel's haul, or the squad's best when you are not on the card.
                int pick = best >= 0 ? best : 0;
                Line(card, Pad, cardH - 48f, CardW - 2f * Pad, 26f, _kit.CtaFill, TextAlignmentOptions.Left, 18, label: false,
                    TemplateText.Fill(_lines.RaceEndBest, "vessel", VesselName(ark.Crew[pick]),
                        "count", ark.Crew[pick].Crystals.ToString()));
            }
        }

        void Seat(RectTransform card, float y, float h, VoyageScoreboard.RaceSeat seat, int top, Color col, bool faded)
        {
            bool you = seat.Who == VoyageScoreboard.RaceSeatKind.You;
            if (you) Rule(card, Pad - 12f, y - 4f, CardW - 2f * Pad + 24f, h - 10f, VoyageKit.Fade(col, 0.12f));
            Line(card, Pad, y, 300f, 32f, _kit.Light, TextAlignmentOptions.Left, 26, label: false, VesselName(seat));
            // A person is named (you, a friend, a person of another squad); an AI seat says so.
            Line(card, Pad, y + 30f, 150f, 24f, you ? _kit.CtaFill : VoyageHudColors.Second, TextAlignmentOptions.Left, 18,
                label: false, you || string.IsNullOrEmpty(seat.Name) ? Who(seat.Who) : seat.Name);
            Line(card, CardW - Pad - 100f, y, 100f, 40f, _kit.Light, TextAlignmentOptions.Right, 34, label: false,
                seat.Crystals.ToString()).fontStyle = FontStyles.Bold;
            Rule(card, BarX, y + 40f, BarW, BarH, VoyageKit.Fade(_kit.Outline, 0.6f));
            float share = Mathf.Clamp01(seat.Crystals / (float)Mathf.Max(1, top));
            if (share > 0f) Rule(card, BarX, y + 40f, BarW * share, BarH, VoyageKit.Fade(col, faded ? 0.4f : 0.9f));
        }

        string Where(VoyageScoreboard.RaceArk ark, string finish)
        {
            string time = VoyageHudColors.Clock(Mathf.Max(0f, ark.At));
            if (ark.Out)
                return TemplateText.Fill(_lines.RaceEndOut, "leg", ark.OutLeg.ToString(),
                    "hull", Mathf.RoundToInt(Mathf.Clamp01(ark.OutHull) * 100f).ToString());
            if (!ark.Finished) return _lines.RaceEndSailing;
            return TemplateText.Fill(ark.You ? _lines.RaceEndInYou : _lines.RaceEndIn, "place", finish, "time", time);
        }

        string Who(VoyageScoreboard.RaceSeatKind who) => who switch
        {
            VoyageScoreboard.RaceSeatKind.You => _lines.RaceEndYou,
            VoyageScoreboard.RaceSeatKind.Wingmate => _lines.RaceEndWingmate,
            VoyageScoreboard.RaceSeatKind.Friend => _lines.RaceEndFriend,
            _ => _lines.RaceEndAi,
        };

        string PlaceWord(int place) => place switch
        {
            1 => _lines.RacePlace1,
            2 => _lines.RacePlace2,
            3 => _lines.RacePlace3,
            _ => _lines.RacePlaceOut,
        };

        string VesselName(VoyageScoreboard.RaceSeat seat) =>
            _vessels && _vessels.TryGetVesselByClass(seat.Vessel, out var v, reportMissing: false) && v ? v.CardName : seat.Vessel.ToString();

        // ── Drawing ─────────────────────────────────────────────────────────

        static void Rule(RectTransform parent, float x, float y, float w, float h, Color color)
        {
            var rt = VoyageKit.Node("Rule", parent);
            VoyageKit.At(rt, x, y, w, h);
            VoyageKit.Block(rt, color);
        }

        static void Border(RectTransform card, float height, float width, Color color)
        {
            Rule(card, 0f, 0f, CardW, width, color);
            Rule(card, 0f, height - width, CardW, width, color);
            Rule(card, 0f, 0f, width, height, color);
            Rule(card, CardW - width, 0f, width, height, color);
        }

        TMP_Text Line(RectTransform parent, float x, float y, float w, float h, Color color, TextAlignmentOptions align, float size,
            bool label, string words)
        {
            var t = label ? _kit.Label(parent, size, color, align) : _kit.Text(parent, size, color, align);
            VoyageKit.At(t.rectTransform, x, y, w, h);
            t.text = words ?? string.Empty;
            return t;
        }
    }
}
