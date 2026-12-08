using CosmicShore.Gameplay;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The race screen's round 5 (Shombith, 2026-12-03; the plan page's "Round 5: what gets built"):
    /// <list type="bullet">
    /// <item>The boost bar over the standings: it fills as the squad banks toward its next boost ("Boost in 4"), and runs
    /// down lime while the Ark boosts.</item>
    /// <item>The speed lines: streaks round the screen's edge while the Ark boosts (full) or surges after a hoop (less),
    /// at <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceSpeedLines"/> (0 draws none).</item>
    /// <item>The finish card as the squad's Ark comes into Gullbone: the cell, her place in, and when, what she banked and
    /// the bank window.</item>
    /// </list>
    /// Every word comes from <see cref="VoyageObjective"/>, worded by the run from the authored Race* lines.
    /// </summary>
    public sealed partial class VoyageRaceHud
    {
        const float BoostX = 40f, BoostY = 168f, BoostW = 420f, BoostH = 6f, SpeedEase = 3f;

        RectTransform _boost, _boostFill, _finish;
        UnityEngine.UI.Image _boostFillImage;
        TMP_Text _boostText, _finishKicker, _finishTitle, _finishLine;
        VoyageSpeedLines _speedLines;
        float _speed;

        void BuildFeel()
        {
            var linesRt = VoyageKit.Node("SpeedLines", _frame);
            VoyageKit.At(linesRt, 0f, 0f, 1920f, 1080f);
            linesRt.SetAsFirstSibling();
            _speedLines = linesRt.gameObject.AddComponent<VoyageSpeedLines>();
            _speedLines.color = _kit.Light;
            _speedLines.raycastTarget = false;

            _boost = VoyageKit.Node("Boost", _frame);
            VoyageKit.At(_boost, BoostX, BoostY - 22f, BoostW, 22f + BoostH);
            _boostText = Place(_kit.Text(_boost, 14, VoyageHudColors.Second, TextAlignmentOptions.Right), 0f, 0f, BoostW, 20f);
            var track = VoyageKit.Node("Track", _boost);
            VoyageKit.At(track, 0f, 22f, BoostW, BoostH);
            VoyageKit.Block(track, VoyageKit.Fade(_kit.Outline, 0.6f));
            _boostFill = VoyageKit.Node("Fill", _boost);
            VoyageKit.At(_boostFill, 0f, 22f, 0f, BoostH);
            _boostFillImage = VoyageKit.Block(_boostFill, _kit.Light);
            _boost.gameObject.SetActive(false);

            _finish = VoyageKit.Node("Finish", _frame);
            VoyageKit.At(_finish, 0f, 0f, 1920f, 1080f);
            VoyageKit.Block(_finish, VoyageKit.Fade(_kit.Popup, 0.35f));
            _finishKicker = Place(_kit.Label(_finish, 30, VoyageHudColors.Gold, TextAlignmentOptions.Center), 0f, 430f, 1920f, 44f);
            _finishKicker.characterSpacing = 30f;
            _finishTitle = Place(_kit.Text(_finish, 150, _kit.Light, TextAlignmentOptions.Center), 0f, 470f, 1920f, 170f);
            _finishTitle.fontStyle = FontStyles.Bold;
            _finishLine = Place(_kit.Text(_finish, 22, VoyageHudColors.Second, TextAlignmentOptions.Center), 0f, 640f, 1920f, 32f);
            _finish.gameObject.SetActive(false);
        }

        /// <summary>Every frame: the speed lines ease toward how fast the Ark goes, and flow.</summary>
        void TickFeel(float dt)
        {
            if (!_speedLines) return;
            float scale = _def ? _def.RaceSpeedLines : 0f;
            float want = _shown && _o.Goal == VoyageObjective.Kind.ArkRace ? _o.RaceSpeed01 * scale : 0f;
            _speed = Mathf.MoveTowards(_speed, want, dt * SpeedEase);
            _speedLines.Strength = _speed;
            _speedLines.Tick(dt);
        }

        void DrawFeel()
        {
            bool bar = !string.IsNullOrEmpty(_o.RaceBoostLabel);
            if (_boost.gameObject.activeSelf != bar) _boost.gameObject.SetActive(bar);
            if (bar)
            {
                bool boosting = _o.RaceBoost01 > 0f;
                VoyageKit.Set(_boostText, _o.RaceBoostLabel);
                _boostText.color = boosting ? _kit.CtaFill : VoyageHudColors.Second;
                _boostFillImage.color = boosting ? _kit.CtaFill : _kit.Light;
                VoyageKit.At(_boostFill, 0f, 22f, BoostW * Mathf.Clamp01(boosting ? _o.RaceBoost01 : _o.RaceBoostToward), BoostH);
            }

            bool finish = !string.IsNullOrEmpty(_o.RaceFinishTitle);
            if (_finish.gameObject.activeSelf != finish) _finish.gameObject.SetActive(finish);
            if (!finish) return;
            VoyageKit.Set(_finishKicker, _o.RaceFinishKicker);
            VoyageKit.Set(_finishTitle, _o.RaceFinishTitle);
            VoyageKit.Set(_finishLine, _o.RaceFinishLine);
        }
    }
}
