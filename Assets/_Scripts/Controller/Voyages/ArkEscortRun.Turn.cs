using CosmicShore.UI;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// THE TURN (play test, 2026-12-24): a hostile world changing hands, told as it happens. Taking a world was a
    /// checklist the player could not see (<see cref="TryPacify"/>: a share of the core, a volume, seconds worked) that
    /// ended in a nucleus flare and no words; leaving a world untaken said nothing at all. Now the feed under the objective
    /// chip tells the contest in the current world: the core turning (the squad passed <see cref="ArkEscortSO.TurningShare"/>),
    /// the last seconds of the hold, the rivals taking it back, the world taken, and the world kept by the rivals when the
    /// Ark sails on. Each beat is told once per swing, so a contested core rises and falls on screen without spamming it.
    /// Facts from the run; words from the escort's authored lines (an empty line shows nothing).
    /// </summary>
    public sealed partial class ArkEscortRun
    {
        int _turnLeg = -1;
        bool _turnTold, _holdTold;

        /// <summary>The current world's contest, from <see cref="TryPacify"/>'s sample (share and volume already read).</summary>
        void TellTurn(int leg, ArkEscortReport.LegReport r, float share, float mine)
        {
            if (!_escort || leg != _leg || r.Pacified || r.EnteredAt <= 0f) return;
            if (_turnLeg != leg) { _turnLeg = leg; _turnTold = false; _holdTold = false; }
            float line = _escort.PacifyShare;
            float turning = Mathf.Min(_escort.TurningShare, line);
            if (!_turnTold && share >= turning && mine >= _escort.PacifyMinVolume * 0.5f)
            {
                _turnTold = true;
                Say(ArkwayVoyageHud.Mood.Event, TemplateText.Fill(_escort.TurningLine, "name", r.Name,
                    "share", Percent(share), "need", Percent(line)));
                return;
            }
            if (_turnTold && share < turning * 0.85f)
            {
                _turnTold = false;
                _holdTold = false;
                Say(ArkwayVoyageHud.Mood.Threat, TemplateText.Fill(_escort.SlippingLine, "name", r.Name, "share", Percent(share)));
                return;
            }
            float left = _escort.PacifyNucleusSeconds - r.NucleusSeconds;
            if (!_holdTold && share >= line && mine >= _escort.PacifyMinVolume && left > 0f)
            {
                _holdTold = true;
                Say(ArkwayVoyageHud.Mood.Event, TemplateText.Fill(_escort.HoldLine, "name", r.Name,
                    "seconds", Mathf.CeilToInt(left).ToString()));
            }
        }

        /// <summary>The squad took the world (<see cref="TryPacify"/>).</summary>
        void TellTaken(ArkEscortReport.LegReport r)
        {
            if (!_escort) return;
            Say(ArkwayVoyageHud.Mood.Good, TemplateText.Fill(_escort.TakenLine, "name", r.Name,
                "turned", Mathf.Max(0, r.FaunaTurned).ToString()));
        }

        /// <summary>The Ark sailed out of a hostile world the squad did not take (<see cref="CloseLeg"/>).</summary>
        void TellKept(ArkEscortReport.LegReport r)
        {
            if (!_escort || !r.Hostile || r.Pacified || !_active || _survived || _fallen) return;
            Say(ArkwayVoyageHud.Mood.Threat, TemplateText.Fill(_escort.KeptLine, "name", r.Name,
                "share", Percent(r.SquadShareAtExit)));
        }

        void Say(ArkwayVoyageHud.Mood mood, string line)
        {
            if (!string.IsNullOrEmpty(line)) Banner(mood, line);
        }

        static string Percent(float share) => Mathf.RoundToInt(Mathf.Clamp01(share) * 100f).ToString();
    }
}
