using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.UI;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Ark Race's round 5 (Shombith, 2026-12-03, on "why isn't it appealing"): what makes the race feel like one.
    /// <list type="bullet">
    /// <item>The boost: every <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceBoostEvery"/> crystals an Ark banks buy her
    /// <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceBoostSeconds"/> at the boost's speed ("10 crystals banked gives
    /// it a boost for 5 seconds"). A boost waits while she is stopped, and one runs at a time.</item>
    /// <item>The pass calls: the other Arks race their own far lanes ("Let the other arks race far away no problem but
    /// announce the passing etc in the toast and in the map"): every pass is a toast, and the Ark that passed pulses on the
    /// minimap.</item>
    /// <item>The speed: each of the squad's hoops and boosts kicks the camera, plays the whoosh and draws speed lines, and
    /// coming into Gullbone shows the finish card with the squad's place in.</item>
    /// <item>The end board's data: every Ark with her crew and what each vessel collected (<see cref="AddRaceArks"/>).</item>
    /// </list>
    /// Every word is a <see cref="ScriptableObjects.VoyageLines"/> Race* line.
    /// </summary>
    public sealed partial class VoyageRun
    {
        const float RacePulseSeconds = 2f;

        readonly int[] _raceBoostsGiven = new int[ArkRaceRoutes.Arks];
        readonly float[] _raceBoostUntil = new float[ArkRaceRoutes.Arks];
        // Each pair of Arks (0-1, 0-2, 1-2): which leads on the water (-1 not yet), and when the next pass may be called.
        readonly int[] _raceLead = { -1, -1, -1 };
        readonly float[] _racePassAt = new float[ArkRaceRoutes.Arks];
        readonly float[] _racePulseUntil = new float[ArkRaceRoutes.Arks];
        readonly float[] _raceAlong = new float[ArkRaceRoutes.Arks];
        float _racePassCheckAt;
        float _raceFinishUntil = -1f, _raceFinishAt;
        int _raceFinishPlace;

        /// <summary>Every frame the race runs: the boosts, and a few times a second the pass calls.</summary>
        void TickRaceFeel()
        {
            if (!_def || _arkRace == null || !_arkRace.Moving) return;
            TickRaceBoosts();
            TickRaceRepairs();
            if (Time.time < _racePassCheckAt) return;
            _racePassCheckAt = Time.time + RaceTickSeconds;
            TickRacePasses();
        }

        // ── The boost ────────────────────────────────────────────────────────

        /// <summary>An Ark under way whose banked crystals have bought a boost she has not had yet takes it now.</summary>
        void TickRaceBoosts()
        {
            int every = _def.RaceBoostEvery;
            float seconds = _def.RaceBoostSeconds;
            if (every <= 0 || seconds <= 0f) return;
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                var e = _arkRace.Arks[i];
                if (e.Out || e.Finished || Time.time < _raceBoostUntil[i] || _arkRace.Pace(i) <= 0f) continue;
                if (e.Hold / every <= _raceBoostsGiven[i]) continue;
                _raceBoostsGiven[i]++;
                _raceBoostUntil[i] = Time.time + seconds;
                if (i != _raceYou) continue;
                RaceKick(2f);
                VoyageToasts.PlayUi(_def.RaceWhooshSound);
                if (Lines != null)
                    VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Good, Lines.ToastRaceBoost,
                        TemplateText.Fill(Lines.ToastRaceBoostSub, "count", (_raceBoostsGiven[i] * every).ToString(),
                            "seconds", Mathf.RoundToInt(seconds).ToString()));
            }
        }

        // ── The pass calls ───────────────────────────────────────────────────

        /// <summary>Each pair of Arks still racing: when the one behind on the water gets ahead by the margin, it is a pass
        /// (at most one call a pair in <see cref="ScriptableObjects.VoyageToyDefinitionSO.RacePassSeconds"/>).</summary>
        void TickRacePasses()
        {
            // A finished Ark is ahead of every one still sailing, the earlier in the farther (her order never changes).
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                var e = _arkRace.Arks[i];
                _raceAlong[i] = e.Finished ? 2f - Mathf.Max(0f, e.FinishedAt) * 1e-5f : RaceProgress(i);
            }
            float margin = Mathf.Max(0f, _def.RacePassMargin);
            int pair = 0;
            for (int a = 0; a < ArkRaceRoutes.Arks; a++)
            for (int b = a + 1; b < ArkRaceRoutes.Arks; b++, pair++)
            {
                if (_arkRace.Arks[a].Out || _arkRace.Arks[b].Out) continue;
                float d = _raceAlong[a] - _raceAlong[b];
                int lead = d > margin ? a : d < -margin ? b : -1;
                if (lead < 0) continue;
                int was = _raceLead[pair];
                _raceLead[pair] = lead;
                if (was < 0 || was == lead || Time.time < _racePassAt[pair]) continue;
                _racePassAt[pair] = Time.time + _def.RacePassSeconds;
                CallPass(lead, lead == a ? b : a);
            }
        }

        void CallPass(int ahead, int behind)
        {
            _racePulseUntil[ahead] = Time.time + RacePulseSeconds;
            if (ahead == _raceYou) RaceKick(1f);
            if (Lines == null) return;
            // The rival feed calls every pass another Ark makes (HUD C); yours is the toast's.
            if (ahead != _raceYou)
                RaceCall(ahead, TemplateText.Fill(Lines.RaceCallPass, "ark", ArkName(ahead), "other",
                    behind == _raceYou ? Lines.RaceCallYou : ArkName(behind)), threat: behind == _raceYou);
            string line;
            var mood = ArkwayVoyageHud.Mood.Event;
            if (behind == _raceYou)
            {
                line = TemplateText.Fill(Lines.ToastRacePassYou, "ark", ArkName(ahead).ToUpperInvariant());
                mood = ArkwayVoyageHud.Mood.Threat;
            }
            else if (ahead == _raceYou)
            {
                line = TemplateText.Fill(Lines.ToastRaceYouPass, "ark", ArkName(behind).ToUpperInvariant());
                mood = ArkwayVoyageHud.Mood.Good;
            }
            else
                line = TemplateText.Fill(Lines.ToastRacePass, "ark", ArkName(ahead).ToUpperInvariant(),
                    "other", ArkName(behind).ToUpperInvariant());
            VoyageToasts.Show(_sea, mood, line, TemplateText.Fill(Lines.ToastRacePassSub, "place", PlaceWord(PlaceOnWater(_raceYou))));
        }

        /// <summary>Ark <paramref name="i"/>'s place on the water (1 the farthest along; 0 out).</summary>
        int PlaceOnWater(int i)
        {
            if (_arkRace.Arks[i].Out) return 0;
            int place = 1;
            for (int k = 0; k < ArkRaceRoutes.Arks; k++)
                if (k != i && !_arkRace.Arks[k].Out && _raceAlong[k] > _raceAlong[i]) place++;
            return place;
        }

        /// <summary>A place as its word ("1st", "Out"): the authored RacePlace lines.</summary>
        string PlaceWord(int place)
        {
            if (Lines == null) return string.Empty;
            return place switch
            {
                1 => Lines.RacePlace1,
                2 => Lines.RacePlace2,
                3 => Lines.RacePlace3,
                _ => Lines.RacePlaceOut,
            };
        }

        // ── The speed ────────────────────────────────────────────────────────

        /// <summary>The camera's kick: <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceKick"/> times
        /// <paramref name="scale"/> (a hoop 1, a boost or the finish 2).</summary>
        void RaceKick(float scale)
        {
            if (!_def || _def.RaceKick <= 0f || _def.RaceKickSeconds <= 0f) return;
            var cams = CameraManager.Instance;
            if (cams && cams.GetActiveController() is CustomCameraController cam && cam)
                cam.Shake(_def.RaceKick * scale, _def.RaceKickSeconds);
        }

        /// <summary>The squad's Ark came into Gullbone: the finish card with her place in (the order the Arks came in).</summary>
        void RaceFinishCard()
        {
            if (!_def || _arkRace == null) return;
            int place = 0;
            foreach (var e in _arkRace.Arks)
                if (e.Finished) place++;
            _raceFinishPlace = Mathf.Max(1, place);
            _raceFinishAt = _arkRace.Clock;
            _raceFinishUntil = Time.unscaledTime + _def.RaceFinishSeconds;
            RaceKick(2f);
            VoyageToasts.PlayUi(_def.RaceFinishSound);
        }

        /// <summary>The boost bar, the speed lines' strength and the finish card for the race screen.</summary>
        void FillRaceFeel(ref VoyageObjective objective)
        {
            objective.RaceBoostLabel = string.Empty;
            objective.RaceBoostToward = 0f;
            objective.RaceBoost01 = 0f;
            objective.RaceSpeed01 = 0f;
            objective.RaceFinishKicker = objective.RaceFinishTitle = objective.RaceFinishLine = string.Empty;
            if (_arkRace == null || !_def || Lines == null) return;
            var e = _arkRace.Arks[_raceYou];
            int every = _def.RaceBoostEvery;
            float seconds = _def.RaceBoostSeconds;
            if (every > 0 && seconds > 0f && !e.Out && !e.Finished)
            {
                float left = _raceBoostUntil[_raceYou] - Time.time;
                if (left > 0f)
                {
                    objective.RaceBoost01 = Mathf.Clamp01(left / seconds);
                    objective.RaceBoostLabel = Lines.RaceBoostOn;
                }
                else
                {
                    // Toward the next boost: what is banked past the boosts already had (a boost waiting fills the bar).
                    int past = Mathf.Max(0, e.Hold - _raceBoostsGiven[_raceYou] * every);
                    objective.RaceBoostToward = Mathf.Clamp01(past / (float)every);
                    objective.RaceBoostLabel = TemplateText.Fill(Lines.RaceBoostIn, "left", Mathf.Max(0, every - past).ToString());
                }
            }
            if (_arkRace.Moving && _arkRace.Pace(_raceYou) > 0f)
            {
                if (Time.time < _raceBoostUntil[_raceYou]) objective.RaceSpeed01 = 1f;
                else if (Time.time < _raceSurgeUntil[_raceYou]) objective.RaceSpeed01 = 0.55f;
            }
            if (Time.unscaledTime < _raceFinishUntil)
            {
                objective.RaceFinishKicker = TemplateText.Fill(Lines.RaceFinishKicker,
                    "cell", RaceCellName(VoyageArkRace.FinishCell).ToUpperInvariant());
                objective.RaceFinishTitle = TemplateText.Fill(Lines.RaceFinishTitle, "place", PlaceWord(_raceFinishPlace));
                objective.RaceFinishLine = TemplateText.Fill(Lines.RaceFinishLine, "time", VoyageHudColors.Clock(_raceFinishAt),
                    "hold", e.Hold.ToString(), "left", VoyageHudColors.Clock(_arkRace.BankLeft));
            }
        }

        /// <summary>The race map's extras: each Ark's pass pulse and every crew vessel (the squad's wingmates and the other
        /// Arks' crews) as a dot.</summary>
        void FillRaceChartCrews(VoyageRaceChart c)
        {
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
                c.ArkPulse[i] = Mathf.Clamp01((_racePulseUntil[i] - Time.time) / RacePulseSeconds);
            foreach (var w in _wingmates)
                if (Alive(w) is { Transform: { } t })
                    c.Crews.Add(new VoyageRaceChart.Crew { At = c.Project(t.position), Ark = _raceYou });
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
                foreach (var v in _raceCrews[i])
                    if (Alive(v) is { Transform: { } t })
                        c.Crews.Add(new VoyageRaceChart.Crew { At = c.Project(t.position), Ark = i });
        }

        // ── The end board ────────────────────────────────────────────────────

        /// <summary>Every Ark in finishing order with her crew and what each vessel collected (Shombith, 2026-12-03: "the end
        /// game scoreboard to be interesting about AI vessels as well how much they collected").</summary>
        void AddRaceArks(VoyageScoreboard board, List<VoyageArkRace.Entry> standings)
        {
            var theme = ToyFactory.Theme(_context);
            for (int k = 0; k < standings.Count; k++)
            {
                var e = standings[k];
                int i = e.Index;
                var ark = new VoyageScoreboard.RaceArk
                {
                    Name = ArkName(i),
                    Color = ToyFactory.DomainAccentColor(theme, e.Domain),
                    Place = e.Out ? 0 : k + 1,
                    Hold = e.Hold,
                    You = i == _raceYou,
                    Out = e.Out,
                    Finished = e.Finished,
                    At = e.Out ? e.OutAt : e.FinishedAt,
                    OutLeg = Mathf.Clamp(e.Leg + 1, 1, ArkRaceRoutes.Legs),
                    OutHull = e.Hull,
                };
                // A friend racing for another Ark than the host's reads her crew from the host, as it reads the rivals'.
                if (i == _raceYou && !RaceSplitSquad) AddSquadSeats(board, ark.Crew);
                else AddRaceCrewRows(i, ark.Crew);
                ark.People = _racePeople[i];
                ark.Crew.Sort((a, b) => b.Crystals.CompareTo(a.Crystals));
                board.RaceArks.Add(ark);
            }
        }

        /// <summary>The squad's own vessels on its Ark's card: you, your wingmates and any party friend, each with what it
        /// collected (banked and still carried).</summary>
        void AddSquadSeats(VoyageScoreboard board, List<VoyageScoreboard.RaceSeat> into)
        {
            var wingmates = new HashSet<string>();
            foreach (var w in _wingmates)
                if (Alive(w) is { } s && !string.IsNullOrEmpty(s.PlayerName)) wingmates.Add(s.PlayerName);
            foreach (var r in board.Rows)
            {
                var seat = _raid.SeatOf(r.Name);
                into.Add(new VoyageScoreboard.RaceSeat
                {
                    Vessel = r.Vessel,
                    Who = r.You ? VoyageScoreboard.RaceSeatKind.You
                        : wingmates.Contains(r.Name) ? VoyageScoreboard.RaceSeatKind.Wingmate : VoyageScoreboard.RaceSeatKind.Friend,
                    Crystals = (seat?.Total ?? r.Crystals) + (seat?.CarriedTotal ?? 0),
                    Name = wingmates.Contains(r.Name) ? string.Empty : r.Name ?? string.Empty,
                });
            }
        }

        /// <summary>The round's state goes with the race.</summary>
        void ClearRaceFeel()
        {
            System.Array.Clear(_raceBoostsGiven, 0, _raceBoostsGiven.Length);
            ClearRaceRaid();
            System.Array.Clear(_raceBoostUntil, 0, _raceBoostUntil.Length);
            System.Array.Clear(_racePassAt, 0, _racePassAt.Length);
            System.Array.Clear(_racePulseUntil, 0, _racePulseUntil.Length);
            for (int k = 0; k < _raceLead.Length; k++) _raceLead[k] = -1;
            _racePassCheckAt = 0f;
            _raceFinishUntil = -1f;
            _raceFinishPlace = 0;
        }
    }
}
