using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.UI;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Ark Race's screens (Frogma Rev 157, picked by Shombith 2026-12-01: "A for the strip, B for the race map and the
    /// orders tab and also the left tabs showing three lanes"; the map confirmed on the plan page, "this in the game should
    /// be vertical"): the race map every screen draws (<see cref="VoyageRaceChart"/>), the race strip's line and clock, and the
    /// order the squad can give with its hold prompt near Hookwater. Every word is a <see cref="VoyageLines"/> Race* line.
    /// </summary>
    public sealed partial class VoyageRun
    {
        readonly VoyageRaceChart _raceChart = new();
        readonly List<Vector3> _chartHoops = new();
        float _raceChartAt = -1f;

        /// <summary>The race map, refilled at most four times a second: the cells where the corridor stood them (or reckons
        /// them), each lane through its three routes' hoops (the same <see cref="LayHoops"/> the world raises), the hoops
        /// still to sail, and every Ark where she is.</summary>
        VoyageRaceChart FillRaceChart()
        {
            var c = _raceChart;
            if (_arkRace == null) return c;
            if (Time.unscaledTime < _raceChartAt) return c;
            _raceChartAt = Time.unscaledTime + RaceTickSeconds;
            c.Clear();

            Vector3 origin = RaceCentre(0);
            Vector3 along = RaceCentre(VoyageArkRace.FinishCell) - origin;
            along = along.sqrMagnitude > 1f ? along.normalized : (Ark ? Ark.Forward : Vector3.forward);
            Vector3 side = RaceSide(along);
            c.CellRadius = RaceMembrane;
            for (int k = 0; k < VoyageRaceChart.Cells; k++)
            {
                c.CellAt[k] = VoyageRaceChart.Project(RaceCentre(k), origin, along, side);
                c.CellName[k] = RaceCellName(k);
            }
            for (int r = 0; r < ArkRaceRoutes.Routes; r++) c.RouteNames[r] = RouteName((ArkRaceRoute)r);

            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                var e = _arkRace.Arks[i];
                var lane = c.Lanes[i];
                for (int leg = 0; leg < ArkRaceRoutes.Legs; leg++)
                {
                    Vector3 c0 = RaceCentre(leg), c1 = RaceCentre(leg + 1);
                    Vector3 offset = RaceSide(c1 - c0) * _raceLateral[i];
                    Vector3 a = c0 + offset, b = c1 + offset;
                    var route = _arkRace.RouteOf(i, leg);
                    LayHoops(route, a, b, _chartHoops, Outward(i));
                    if (leg == 0) lane.Add(VoyageRaceChart.Project(a, origin, along, side));
                    int passed = HoopsPassed(i, leg);
                    for (int k = 0; k < _chartHoops.Count; k++)
                    {
                        var at = VoyageRaceChart.Project(_chartHoops[k], origin, along, side);
                        lane.Add(at);
                        if (k < passed || e.Out) continue;
                        c.Hoops.Add(new VoyageRaceChart.Hoop { At = at, Ark = i, Next = false });
                    }
                    lane.Add(VoyageRaceChart.Project(b, origin, along, side));
                    c.Zones.Add(new VoyageRaceChart.Zone
                    {
                        At = VoyageRaceChart.Project((a + b) * 0.5f, origin, along, side),
                        Length = Vector3.Distance(a, b),
                        Route = route,
                        Ark = i,
                    });
                }

                var ark = _raceArks[i];
                c.ArkAt[i] = ark ? VoyageRaceChart.Project(ark.Position, origin, along, side) : c.CellAt[0];
                var heading = ark ? new Vector2(Vector3.Dot(ark.Forward, along), Vector3.Dot(ark.Forward, side)) : Vector2.right;
                c.ArkHeading[i] = heading.sqrMagnitude > 1e-4f ? heading.normalized : Vector2.right;
                c.ArkColor[i] = ToyFactory.DomainAccentColor(ToyFactory.Theme(_context), e.Domain);
                c.ArkYou[i] = i == _raceYou;
                c.ArkOut[i] = e.Out;
            }

            var standings = _arkRace.Standings();
            for (int k = 0; k < standings.Count; k++) c.ArkPlace[standings[k].Index] = standings[k].Out ? 0 : k + 1;

            // The squad's next hoop: the first of its own still standing.
            for (int h = 0; h < c.Hoops.Count; h++)
            {
                if (c.Hoops[h].Ark != _raceYou) continue;
                var hoop = c.Hoops[h];
                hoop.Next = true;
                c.Hoops[h] = hoop;
                break;
            }
            c.Version++;
            return c;
        }

        /// <summary>How many of Ark <paramref name="i"/>'s hoops on <paramref name="leg"/> she has threaded: all of a leg she
        /// has sailed, those behind her on the leg she sails, none ahead.</summary>
        int HoopsPassed(int i, int leg)
        {
            var e = _arkRace.Arks[i];
            if (e.Finished || leg < e.Cell) return ArkRaceRoutes.HoopsPerLeg;
            if (leg > e.Cell) return 0;
            if (i == _raceYou) return _ownHoopLeg == leg ? _ownHoopNext : leg <= _ownLegDone ? ArkRaceRoutes.HoopsPerLeg : 0;
            if (_raceLeg[i] != leg || _raceCourse[i].Count == 0) return 0;
            return Mathf.Clamp(_raceNext[i] - (leg == 0 ? 1 : 0), 0, ArkRaceRoutes.HoopsPerLeg);
        }

        string RaceCellName(int cell)
        {
            if (Lines == null) return string.Empty;
            return cell switch
            {
                0 => PlaceName(_def ? _def.RaceStart : null),
                VoyageArkRace.StopCell => Lines.RaceCellStop,
                VoyageArkRace.ChoiceCell => Lines.RaceCellChoice,
                _ => PlaceName(_arkRaceJob?.To ?? _state?.Current?.To),
            };
        }

        /// <summary>The race strip's line and clock, the order the squad can give, and its hold prompt near Hookwater.</summary>
        void FillRaceStrip(ref VoyageObjective objective)
        {
            objective.RaceChart = FillRaceChart();
            var e = _arkRace.Arks[_raceYou];
            string clock = VoyageHudColors.Clock(_arkRace.Clock);
            string line;
            objective.RaceHeld = false;
            if (_arkRace.State is VoyageArkRace.Phase.Held or VoyageArkRace.Phase.Countdown)
            {
                line = TemplateText.Fill(Lines.RaceStripStart, "route", RouteName(_arkRace.RouteOf(_raceYou, 0)),
                    "other1", RouteName(_arkRace.RouteOf((_raceYou + 1) % ArkRaceRoutes.Arks, 0)).ToLowerInvariant(),
                    "other2", RouteName(_arkRace.RouteOf((_raceYou + 2) % ArkRaceRoutes.Arks, 0)).ToLowerInvariant());
                clock = string.Empty;
                objective.RaceHeld = true;
            }
            else if (e.Out) line = Lines.RaceStripOut;
            else if (e.Finished || _arkRace.State == VoyageArkRace.Phase.Banking)
            {
                line = TemplateText.Fill(Lines.RaceStripBank, "place", RaceCellName(VoyageArkRace.FinishCell));
                clock = VoyageHudColors.Clock(_arkRace.BankLeft);
            }
            else if (e.StopLeft > 0f)
            {
                line = TemplateText.Fill(Lines.RaceStripStop, "place", Lines.RaceCellStop);
                clock = VoyageHudColors.Clock(e.StopLeft);
            }
            else if (e.Anchored) line = TemplateText.Fill(Lines.RaceStripAnchored, "place", Lines.RaceCellChoice);
            else if (RaceRunningIn(_raceYou)) line = TemplateText.Fill(Lines.RaceStripRunIn, "place", RaceCellName(0));
            else if (e.Cell == VoyageArkRace.StopCell && _ownHoopLeg == e.Cell && _ownHoopNext >= ArkRaceRoutes.HoopsPerLeg)
                line = TemplateText.Fill(Lines.RaceStripHookwater, "place", Lines.RaceCellChoice);
            else
            {
                int leg = Mathf.Clamp(e.Leg, 0, ArkRaceRoutes.Legs - 1);
                int hoop = Mathf.Clamp((_ownHoopLeg == leg ? _ownHoopNext : 0) + 1, 1, ArkRaceRoutes.HoopsPerLeg);
                line = TemplateText.Fill(Lines.RaceStripLeg, "leg", (leg + 1).ToString(),
                    "route", RouteName(_arkRace.RouteOf(_raceYou, leg)), "hoop", hoop.ToString());
            }
            objective.RaceStrip = line;
            objective.RaceClock = clock;
            objective.RaceBankClock = _arkRace.State == VoyageArkRace.Phase.Banking && !e.Out
                ? VoyageHudColors.Clock(_arkRace.BankLeft) : string.Empty;

            // The order (the pause menu's own, Stop at Hookwater or Sail on) and its prompt: offered on the screen once the
            // squad's Ark has threaded its last hoop before Hookwater, while she is ordered to stop, or stopped there.
            objective.RaceOrder = ArkRacePauseLabel;
            objective.RaceOrderPrompt = string.Empty;
            objective.RaceOrderLine = string.Empty;
            if (string.IsNullOrEmpty(objective.RaceOrder)) return;
            string place = Lines.RaceCellChoice;
            if (e.Anchored)
            {
                objective.RaceOrderPrompt = Lines.RaceHoldSailOn;
                objective.RaceOrderLine = TemplateText.Fill(Lines.RaceHoldSailOnLine, "place", place);
            }
            else if (_raceHookOrder)
            {
                objective.RaceOrderPrompt = TemplateText.Fill(Lines.RaceHoldCancel, "place", place);
                objective.RaceOrderLine = TemplateText.Fill(Lines.RaceHoldCancelLine, "place", place);
            }
            else if (_ownHoopLeg == VoyageArkRace.StopCell && _ownHoopNext >= ArkRaceRoutes.HoopsPerLeg - 1)
            {
                objective.RaceOrderPrompt = TemplateText.Fill(Lines.RaceHoldStop, "place", place);
                objective.RaceOrderLine = TemplateText.Fill(Lines.RaceHoldStopLine, "place", place);
            }
        }

        /// <summary>What Ark <paramref name="i"/>'s standings row says under her name: her route now, or where she lies.</summary>
        string RaceRouteWord(int i)
        {
            if (Lines == null) return string.Empty;
            var e = _arkRace.Arks[i];
            if (e.Out || e.Finished || e.StopLeft > 0f || e.Anchored || !_arkRace.Moving || RaceRunningIn(i))
                return RaceWhere(i, _arkRaceJob);
            return RouteName(_arkRace.RouteNow(i));
        }
    }
}
