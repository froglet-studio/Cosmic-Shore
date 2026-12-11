using CosmicShore.Gameplay;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The race screen's rival calls (Frogma Rev 181 HUD C, picked by Shombith 2026-12-08: "use C's HUD ... for the in game
    /// hud"): a short feed on the right of what the other Arks do ("Gold Ark banked 6", "Ruby Ark passed you"), newest on
    /// top, each line edged in her colour and a threat to your Ark in the threat colour; the standings' route line carries
    /// how many people race for each Ark when squads race (<c>VoyageRaceHud.cs</c> DrawRows). Words from
    /// <see cref="VoyageObjective.RaceCalls"/>, worded by the run from the authored RaceCall* lines.
    /// </summary>
    public sealed partial class VoyageRaceHud
    {
        const float CallsX = 1440f, CallsY = 196f, CallsW = 440f, CallsHeadH = 24f, CallH = 40f, CallGap = 4f;

        RectTransform _calls, _callRows;
        int _callsVersion = -1;

        void BuildCalls()
        {
            _calls = VoyageKit.Node("RivalCalls", _frame);
            VoyageKit.At(_calls, CallsX, CallsY, CallsW, CallsHeadH + 4f * (CallH + CallGap));
            var head = Place(_kit.Label(_calls, 14, VoyageHudColors.Second, TextAlignmentOptions.Left), 0f, 0f, CallsW, CallsHeadH - 4f);
            head.text = _lines.RaceCallsHead ?? string.Empty;
            _callRows = VoyageKit.Node("Calls", _calls);
            VoyageKit.At(_callRows, 0f, CallsHeadH, CallsW, 4f * (CallH + CallGap));
            _calls.gameObject.SetActive(false);
        }

        void DrawCalls()
        {
            var calls = _o.RaceCalls;
            bool any = calls is { Count: > 0 };
            if (_calls.gameObject.activeSelf != any) _calls.gameObject.SetActive(any);
            if (!any || _o.RaceCallsVersion == _callsVersion) return;
            _callsVersion = _o.RaceCallsVersion;
            Clear(_callRows);
            float y = 0f;
            for (int k = 0; k < calls.Count; k++, y += CallH + CallGap)
            {
                var c = calls[k];
                var row = VoyageKit.Node("Call", _callRows);
                VoyageKit.At(row, 0f, y, CallsW, CallH);
                VoyageKit.Block(row, Panel());
                var edge = VoyageKit.Node("Colour", row);
                VoyageKit.At(edge, 0f, 0f, 3f, CallH);
                VoyageKit.Block(edge, c.Color);
                // Older lines fade, so the newest reads first.
                var ink = c.Threat ? VoyageHudColors.Threat : _kit.Light;
                var words = Place(_kit.Text(row, 15, VoyageKit.Fade(ink, 1f - 0.18f * k), TextAlignmentOptions.Left),
                    16f, 9f, CallsW - 28f, 22f);
                words.text = c.Line ?? string.Empty;
            }
        }
    }
}
