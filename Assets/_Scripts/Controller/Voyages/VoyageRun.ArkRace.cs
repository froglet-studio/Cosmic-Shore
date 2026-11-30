using System.Collections.Generic;
using System.Threading;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.UI;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Ark Race (Docs/Voyages/ARK_RACE.md; Shombith, 2026-11-30, "Build it. Final."): The Tollmoor Crossing as a race of
    /// three Arks, Jade, Ruby and Gold, across four cells (Tollmoor, Gullfold, Hookwater, Gullbone). The rules are
    /// <see cref="VoyageArkRace"/>'s; this is the world they play in:
    /// <list type="bullet">
    /// <item>After the intro every Ark is held; the pilot presses Ready (<see cref="VoyageArkRaceGun"/>), the count runs
    /// 5 to 1, and the Arks sail.</item>
    /// <item>Each Ark keeps its own lane and sails a different route on every leg (thicket, predator badlands, kaiju
    /// water), through that route's hoops (<see cref="RaceGateRing"/>, in the Ark's colour). The route sets the leg's time
    /// (45 / 40 / 30 s) and the hull sets the pace on it (85 % at the out line, 115 % whole).</item>
    /// <item>The squad's own route is real: predators on the badlands and the thicket, the kaiju in kaiju water (the
    /// voyage's own raiders and kaiju, <see cref="TickRaiders"/> and <see cref="TickKaiju"/>), flora walls and loose
    /// crystals in the thicket. The other two Arks' squads are simulated: their hauls and the bites their routes take out
    /// of their hulls. Their hulls are real prisms, so a pilot can still break them.</item>
    /// <item>Gullfold stops every Ark for a minute, safe (every live plate super-shielded); Hookwater stops the squad's
    /// Ark only when ordered from the pause menu; Gullbone is safe, and the bank window opens at the first arrival.</item>
    /// <item>Below the out line an Ark stops dead and scores nothing; the squad's own going out ends its race.</item>
    /// </list>
    /// Every machine runs its own race from the same seed (a party friend's Ready is not shared yet).
    /// </summary>
    public sealed partial class VoyageRun
    {
        const float RaceTickSeconds = 0.25f;

        VoyageArkRace _arkRace;
        VoyageJob _arkRaceJob;
        int _raceYou;
        readonly Ark[] _raceArks = new Ark[ArkRaceRoutes.Arks];
        readonly float[] _raceLateral = new float[ArkRaceRoutes.Arks];
        /// <summary>Each cell of the race by its index (0 Tollmoor), as the corridor stands it.</summary>
        readonly Dictionary<int, Vector3> _raceCentres = new();

        // The AI Arks' courses: the leg each sails, its waypoints (the route's hoops, then its stop in the next cell), the
        // next waypoint, and the flat speed for the leg at a whole-hull pace.
        readonly int[] _raceLeg = { -1, -1, -1 };
        readonly List<Vector3>[] _raceCourse = { new(), new(), new() };
        readonly int[] _raceNext = new int[ArkRaceRoutes.Arks];
        readonly float[] _raceLegSpeed = new float[ArkRaceRoutes.Arks];
        // The first leg opens with the run in to Tollmoor (the corridor's first cell lies out of the home cell): that
        // waypoint is sailed at the Ark's own speed, the same for all three, before the route's hoops begin.
        readonly bool[] _raceRunIn = new bool[ArkRaceRoutes.Arks];
        readonly float[] _raceHaul = new float[ArkRaceRoutes.Arks];
        readonly float[] _raceNextBite = new float[ArkRaceRoutes.Arks];
        readonly bool[] _raceKaijuBit = new bool[ArkRaceRoutes.Arks];
        readonly bool[] _raceWalled = new bool[ArkRaceRoutes.Arks];
        readonly bool[] _raceOutToasted = new bool[ArkRaceRoutes.Arks];
        readonly bool[] _raceInToasted = new bool[ArkRaceRoutes.Arks];

        // The squad's own Ark: the hoops of the leg it sails, the next one, and the leg's flat speed at a whole-hull pace.
        readonly List<Vector3> _ownHoops = new();
        int _ownHoopLeg = -1, _ownHoopNext;
        float _ownLegSpeed;
        Vector3 _ownLegEnd;

        readonly List<RaceGateRing> _raceRings = new();
        readonly List<Prism> _racePlates = new();
        VoyageArkRaceGun _raceGun;
        CancellationTokenSource _raceCts;
        float _raceNextTick;
        int _raceCountShown = -1;
        bool _raceHookOrder, _raceInputHeld, _raceHullWarned, _raceEnded;

        /// <summary>A named voyage of the Ark Race type.</summary>
        static bool IsArkRace(VoyageJob job) =>
            job is { IsNamed: true, IsReturn: false } && job.TemplateId == ScriptableObjects.VoyageToyDefinitionSO.RaceJobId;

        /// <summary>The race is on (begun, not decided).</summary>
        bool ArkRaceOn => _arkRace is { State: not VoyageArkRace.Phase.Done } && !_raceEnded && !_fallen;

        /// <summary>The squad's Ark is sailing <paramref name="route"/> now (it gates the voyage's raiders and kaiju).</summary>
        bool ArkRaceOnRoute(ArkRaceRoute route) =>
            ArkRaceOn && _arkRace.State == VoyageArkRace.Phase.Racing && _ownHoopLeg >= 0
            && !_arkRace.Safe(_raceYou) && _arkRace.Pace(_raceYou) > 0f && _arkRace.RouteOf(_raceYou, _ownHoopLeg) == route;

        // ── Begin ────────────────────────────────────────────────────────────

        /// <summary>The corridor stood cell <paramref name="routeIndex"/>: where the race's cell of that index is.</summary>
        void NoteRaceCell(Cell cell, int routeIndex)
        {
            if (cell && IsArkRace(_state?.Current)) _raceCentres[routeIndex] = cell.transform.position;
        }

        /// <summary>The Ark is under way (from <see cref="OnUnderway"/>): every Ark is held, the other two are laid beside
        /// the squad's, and the Ready band waits for the intro to end.</summary>
        void BeginArkRace(VoyageJob job)
        {
            ClearArkRace();
            var ark = Ark;
            if (!_def || !ark || job == null) return;
            _raceEnded = false;
            _arkRaceJob = job;

            // The squad's colour is its Ark's (the lobby's pick); the other two Arks take the other two of the three.
            var own = ark.Domain is Domains.Jade or Domains.Ruby or Domains.Gold ? ark.Domain : Domains.Jade;
            var domains = new List<Domains> { own };
            foreach (var d in new[] { Domains.Jade, Domains.Ruby, Domains.Gold })
                if (d != own) domains.Add(d);
            _raceYou = 0;
            _arkRace = new VoyageArkRace(_def.ArkRace, domains, _raceYou,
                VoyageRules.Hash(_state.Day, job.VoyageId ?? string.Empty, "arkrace"));
            _arkRace.NeedReady(1);

            // The squad's Ark sails the corridor's line; the others a lane to each side of it.
            _raceLateral[0] = 0f;
            _raceLateral[1] = -_def.RaceLaneSpread;
            _raceLateral[2] = _def.RaceLaneSpread;
            _raceArks[_raceYou] = ark;
            ark.SetUnderway(false);
            if (_sea) _sea.SteerVia = RaceSteer;

            _raceCts = new CancellationTokenSource();
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                _raceLeg[i] = -1;
                _raceNextBite[i] = -1f;
                if (i != _raceYou) LayRaceArk(i, ark, _raceCts.Token).Forget();
            }
            _raceNextTick = 0f;
        }

        /// <summary>One of the other two Arks, beside the squad's on its lane, at the squad's Ark's size times
        /// <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceArkScale"/>, in its own colour.</summary>
        async UniTaskVoid LayRaceArk(int index, Ark squad, CancellationToken ct)
        {
            if (_arkCfg == null || !_arkCfg.PrismPrefab) return;
            var at = squad.Position + RaceSide(squad.Forward) * _raceLateral[index];
            var rival = Ark.Create(_root, at, Quaternion.LookRotation(squad.Forward, Vector3.up));
            _raceArks[index] = rival;
            rival.UseModel(_arkCfg.ArkModel, ToyFactory.Theme(_context));
            try
            {
                await rival.LayHullAsync(_arkCfg.PrismPrefab, _arkRace.Arks[index].Domain,
                    Mathf.Max(30f, _arkCfg.ArkHullLength * _def.RaceArkScale), 0f, ct);
            }
            catch (System.OperationCanceledException)
            {
                return;
            }
            if (rival) rival.SetUnderway(false);
        }

        /// <summary>The side a lane lies to, square to <paramref name="along"/> and level.</summary>
        static Vector3 RaceSide(Vector3 along)
        {
            var side = Vector3.Cross(Vector3.up, along);
            return side.sqrMagnitude > 0.01f ? side.normalized : Vector3.right;
        }

        /// <summary>Where cell <paramref name="index"/> of the race stands; a cell the corridor has not stood yet is
        /// reckoned one spacing on along the corridor's last heading.</summary>
        Vector3 RaceCentre(int index)
        {
            if (_raceCentres.TryGetValue(index, out var at)) return at;
            if (_raceCentres.TryGetValue(index - 1, out var prev))
            {
                var along = _raceCentres.TryGetValue(index - 2, out var before) && (prev - before).sqrMagnitude > 1f
                    ? (prev - before)
                    : (Ark ? Ark.Forward : Vector3.forward) * Mathf.Max(2000f, _arkCfg?.CellSpacing ?? 3200f);
                return prev + along;
            }
            return Ark ? Ark.Position : transform.position;
        }

        float RaceMembrane => CellConveyor.MembraneRadiusFloor * Mathf.Max(1f, _arkCfg?.CellScale ?? 1f);

        float RaceRunInSpeed => Mathf.Max(1f, _arkCfg?.ArkSpeed ?? 60f);

        float HoopRadius => HullHalfLength * (_def ? _def.RaceHoopMouth : 2.2f);

        // ── Hoops ────────────────────────────────────────────────────────────

        /// <summary>A route's hoops on the leg from <paramref name="a"/> to <paramref name="b"/>: spread through the open
        /// water between the two membranes, off the line by the route's bend on alternating sides (the thicket's wind
        /// round its flora walls, kaiju water's run nearly straight).</summary>
        void LayHoops(ArkRaceRoute route, Vector3 a, Vector3 b, List<Vector3> into)
        {
            into.Clear();
            var (n, bend) = _def.RaceHoops(route);
            Vector3 along = b - a;
            float length = along.magnitude;
            if (length < 1f || n <= 0) return;
            Vector3 dir = along / length;
            Vector3 side = RaceSide(dir);
            // Out of both membranes when the water between them is wide enough; else the middle of the leg.
            float t0 = (RaceMembrane * 0.9f) / length, t1 = 1f - t0;
            if (t1 - t0 < 0.2f) { t0 = 0.2f; t1 = 0.8f; }
            for (int k = 0; k < n; k++)
            {
                float t = n == 1 ? 0.5f : Mathf.Lerp(t0, t1, k / (float)(n - 1));
                float off = bend * (k % 2 == 0 ? -1f : 1f);
                into.Add(a + dir * (length * t) + side * off);
            }
        }

        /// <summary>The rings of a course, in <paramref name="domain"/>'s colour, each facing the way the course runs.</summary>
        void RaiseRings(List<Vector3> course, Vector3 from, Vector3 to, Domains domain)
        {
            var theme = ToyFactory.Theme(_context);
            for (int k = 0; k < course.Count; k++)
            {
                Vector3 prev = k == 0 ? from : course[k - 1];
                Vector3 next = k + 1 < course.Count ? course[k + 1] : to;
                Vector3 axis = (next - prev).sqrMagnitude > 1f ? (next - prev).normalized : Vector3.forward;
                var go = new GameObject($"RaceHoop {domain} {k}");
                go.transform.SetParent(_root, false);
                var ring = go.AddComponent<RaceGateRing>();
                ring.Build(_raceRings.Count, new RaceGate(course[k], axis, HoopRadius), theme, 0.6f, null, domain);
                _raceRings.Add(ring);
            }
        }

        static float PathLength(Vector3 from, List<Vector3> via, Vector3 to)
        {
            float d = 0f;
            Vector3 at = from;
            foreach (var p in via)
            {
                d += Vector3.Distance(at, p);
                at = p;
            }
            return d + Vector3.Distance(at, to);
        }

        /// <summary>Passed a hoop: beyond its plane (the way the course runs), or inside its mouth.</summary>
        bool PassedHoop(Vector3 at, Vector3 hoop, Vector3 from, Vector3 next)
        {
            Vector3 axis = next - from;
            if (axis.sqrMagnitude < 1f) return (at - hoop).sqrMagnitude < HoopRadius * HoopRadius;
            return Vector3.Dot(at - hoop, axis) > 0f || (at - hoop).sqrMagnitude < HoopRadius * HoopRadius * 0.25f;
        }

        /// <summary>The squad's Ark's course (<see cref="ArkwayRun.SteerVia"/>): through its route's hoops for the leg
        /// it sails, then on to the cell's centre, at the route's speed times its hull's pace. Null leaves the corridor's
        /// own aim (held, before Tollmoor, the race decided).</summary>
        (Vector3 at, float speed)? RaceSteer(Vector3 arkAt, Vector3 target)
        {
            if (!ArkRaceOn || !_arkRace.Moving || !_def) return null;
            int targetIndex = LegCell(out _) - 1;   // the cell the corridor sails for, from 0
            int leg = targetIndex - 1;
            float pace = Mathf.Max(0.1f, _arkRace.PaceFor(_arkRace.Arks[_raceYou].Hull));
            // The run in to Tollmoor, at the Ark's own speed (the other two sail theirs at the same).
            if (targetIndex == 0) return (target, Mathf.Max(1f, RaceRunInSpeed * pace));
            if (leg < 0 || leg >= ArkRaceRoutes.Legs) return null;
            if (leg != _ownHoopLeg) BeginOwnLeg(leg, arkAt, target);
            _ownLegEnd = target;
            while (_ownHoopNext < _ownHoops.Count)
            {
                Vector3 from = _ownHoopNext == 0 ? RaceCentre(leg) : _ownHoops[_ownHoopNext - 1];
                Vector3 next = _ownHoopNext + 1 < _ownHoops.Count ? _ownHoops[_ownHoopNext + 1] : target;
                if (!PassedHoop(arkAt, _ownHoops[_ownHoopNext], from, next)) break;
                _ownHoopNext++;
            }
            float speed = Mathf.Max(1f, _ownLegSpeed * pace);
            return (_ownHoopNext < _ownHoops.Count ? _ownHoops[_ownHoopNext] : target, speed);
        }

        /// <summary>The squad's Ark leaves for its next cell: its route's hoops are raised and the leg's speed is set so
        /// the route takes its own time (thicket 45 s, badlands 40 s, kaiju water 30 s) at a whole-hull pace of 1.</summary>
        void BeginOwnLeg(int leg, Vector3 from, Vector3 to)
        {
            _ownHoopLeg = leg;
            _ownHoopNext = 0;
            var route = _arkRace.RouteOf(_raceYou, leg);
            LayHoops(route, from, to, _ownHoops);
            RaiseRings(_ownHoops, from, to, _arkRace.Arks[_raceYou].Domain);
            _ownLegSpeed = PathLength(from, _ownHoops, to) / Mathf.Max(5f, _arkRace.Plan.SecondsOf(route));
            if (route == ArkRaceRoute.Thicket) PlantThicket(_ownHoops, from, to, leg);
            if (Lines == null) return;
            VoyageToasts.Show(_sea, route == ArkRaceRoute.KaijuWater ? ArkwayVoyageHud.Mood.Threat : ArkwayVoyageHud.Mood.Event,
                TemplateText.Fill(Lines.ToastRaceLeg, "route", RouteName(route).ToUpperInvariant()), RouteSub(route));
        }

        /// <summary>The thicket's walls: flora planted on the inside of the bends, clear of the hoops' mouths, and loose
        /// crystals among them for the squad to cut out.</summary>
        void PlantThicket(List<Vector3> hoops, Vector3 from, Vector3 to, int leg)
        {
            var job = _arkRaceJob;
            var rng = new System.Random(VoyageRules.Hash(_state.Day, job?.VoyageId ?? string.Empty, "thicket" + leg));
            var host = CurrentCell;
            var profile = host && host.Config ? host.Config.SpawnProfile : null;
            int walls = Mathf.Min(_def.RaceThicketFlora, hoops.Count);
            if (host && profile && profile.SupportedFloras is { Count: > 0 })
                for (int k = 0; k < walls; k++)
                {
                    var cfg = profile.SupportedFloras[rng.Next(profile.SupportedFloras.Count)];
                    if (!cfg || !cfg.FloraPrefab) continue;
                    Vector3 line = Vector3.Lerp(from, to, Vector3.Dot(hoops[k] - from, (to - from).normalized) / Mathf.Max(1f, (to - from).magnitude));
                    // The inside of the bend: from the hoop back toward the line and past it, beyond the hoop's mouth.
                    Vector3 inward = line - hoops[k];
                    if (inward.sqrMagnitude < 1f) inward = RaceSide(to - from);
                    Vector3 at = hoops[k] + inward.normalized * (HoopRadius * 2.5f);
                    CellLifeSpawnerBase.SpawnFlora(host, cfg.FloraPrefab, _arkRace.Arks[_raceYou].Domain, cfg, at);
                }
            if (_def.RaceThicketCrystals > 0 && hoops.Count > 0)
            {
                int per = Mathf.Max(1, _def.RaceThicketCrystals / hoops.Count);
                foreach (var h in hoops)
                    SpillLoose(_root, h, per, HoopRadius * 2f, rng);
            }
        }

        string RouteName(ArkRaceRoute route) => Lines == null ? string.Empty : route switch
        {
            ArkRaceRoute.Thicket => Lines.RaceRouteThicket,
            ArkRaceRoute.Badlands => Lines.RaceRouteBadlands,
            _ => Lines.RaceRouteKaiju,
        };

        string RouteSub(ArkRaceRoute route) => Lines == null ? string.Empty : route switch
        {
            ArkRaceRoute.Thicket => Lines.ToastRaceThicketSub,
            ArkRaceRoute.Badlands => Lines.ToastRaceBadlandsSub,
            _ => Lines.ToastRaceKaijuSub,
        };

        string ArkName(int index) => Lines == null || _arkRace == null ? string.Empty : _arkRace.Arks[index].Domain switch
        {
            Domains.Ruby => Lines.RaceArkRuby,
            Domains.Gold => Lines.RaceArkGold,
            _ => Lines.RaceArkJade,
        };

        // ── Every tick ───────────────────────────────────────────────────────

        /// <summary>Each frame of the race: the start, the AI Arks' courses, hulls and hauls, the walls, the end.</summary>
        void TickArkRace()
        {
            if (_arkRace == null || _raceEnded) return;
            if (_fallen)
            {
                ReleaseRaceInput();
                return;
            }
            float dt = Time.deltaTime;
            var phase = _arkRace.State;
            if (phase == VoyageArkRace.Phase.Held)
            {
                TickRaceHeld();
                return;
            }
            bool changed = _arkRace.Tick(dt);
            if (_arkRace.State == VoyageArkRace.Phase.Countdown)
            {
                ShowRaceCount();
                return;
            }
            if (changed && phase == VoyageArkRace.Phase.Countdown) Go();

            // The squad's hold is what it has banked at its Ark; its hull is the Ark's.
            var own = Ark;
            _arkRace.SetHold(_raceYou, _raid.Total);
            if (own && _arkRace.SetHull(_raceYou, own.HealthFraction))
            {
                ArkOut(_raceYou);
                EndArkRace();
                return;
            }
            WarnHull(own);
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
                if (i != _raceYou) TickRaceArk(i, dt);
            for (int i = 0; i < ArkRaceRoutes.Arks; i++) WallRaceArk(i);

            if (_arkRace.State == VoyageArkRace.Phase.Done)
            {
                EndArkRace();
                return;
            }
            if (Time.time >= _raceNextTick)
            {
                _raceNextTick = Time.time + RaceTickSeconds;
                if (own && !_arkRace.Moving) own.SetUnderway(false);
            }
        }

        /// <summary>Held: once the intro is over, the stick is held and the Ready band waits for the press.</summary>
        void TickRaceHeld()
        {
            if (_intro) return;
            HoldRaceInput();
            if (_raceGun || Lines == null) return;
            var job = _arkRaceJob;
            string routes = TemplateText.Fill(Lines.RaceGunRoutes,
                "first", RouteName(_arkRace.RouteOf(_raceYou, 0)), "second", RouteName(_arkRace.RouteOf(_raceYou, 1)),
                "third", RouteName(_arkRace.RouteOf(_raceYou, 2)));
            _raceGun = VoyageArkRaceGun.Open(_root, Lines,
                TemplateText.Fill(Lines.RaceGunKicker, "name", (job?.Title ?? string.Empty).ToUpperInvariant()),
                TemplateText.Fill(Lines.RaceGunLine, "to", PlaceName(job?.To)), routes, PressReady);
        }

        void PressReady()
        {
            if (_arkRace == null) return;
            var you = LocalVessel();
            _arkRace.Ready(you?.PlayerName ?? "you");
            if (_raceGun && Lines != null && _arkRace.State == VoyageArkRace.Phase.Held)
                _raceGun.Waiting(TemplateText.Fill(Lines.RaceReadyWaiting,
                    "count", Mathf.Max(0, _arkRace.ReadyNeeded - _arkRace.ReadyCount).ToString()));
        }

        void ShowRaceCount()
        {
            int left = Mathf.CeilToInt(_arkRace.CountdownLeft);
            if (left == _raceCountShown) return;
            _raceCountShown = left;
            if (_raceGun) _raceGun.Count(left.ToString());
            if (_def) VoyageToasts.PlayUi(_def.ArkHornSound);
        }

        /// <summary>The count ran out: GO, the stick back, every Ark under way.</summary>
        void Go()
        {
            if (_raceGun)
            {
                _raceGun.Count(Lines?.RaceGo ?? string.Empty);
                var gun = _raceGun;
                _raceGun = null;
                Destroy(gun.gameObject, 0.8f);
            }
            ReleaseRaceInput();
            var own = Ark;
            if (own) own.SetUnderway(true);
        }

        void HoldRaceInput()
        {
            if (_raceInputHeld) return;
            var input = _context?.GameData?.LocalPlayer?.InputController;
            if (!input) return;
            _raceInputHeld = true;
            input.SetPause(true);
        }

        void ReleaseRaceInput()
        {
            if (!_raceInputHeld) return;
            _raceInputHeld = false;
            var input = _context?.GameData?.LocalPlayer?.InputController;
            if (input) input.SetPause(false);
        }

        /// <summary>One of the other two Arks: its hull, its course through its route's hoops to its stop in each cell, the
        /// bites its route takes and the crystals its squad banks.</summary>
        void TickRaceArk(int i, float dt)
        {
            var ark = _raceArks[i];
            var e = _arkRace.Arks[i];
            if (ark && ark.TotalCount > 0 && _arkRace.SetHull(i, ark.HealthFraction)) ArkOut(i);
            if (!ark || ark.TotalCount <= 0 || e.Out)
            {
                if (ark && ark.IsUnderway) ark.SetUnderway(false);
                return;
            }

            // The simulated squad banks while the race runs, faster in Gullbone's window.
            if (_arkRace.Moving)
            {
                float rate = e.Finished ? _def.RaceAiBankPerMinute : e.StopLeft > 0f ? _def.RaceAiHaulPerMinute * 0.5f
                    : _def.RaceAiHaulPerMinute;
                _raceHaul[i] += rate / 60f * dt;
                if (_raceHaul[i] >= 1f)
                {
                    int whole = Mathf.FloorToInt(_raceHaul[i]);
                    _raceHaul[i] -= whole;
                    _arkRace.SetHold(i, e.Hold + whole);
                }
            }

            float pace = _arkRace.Pace(i);
            if (pace <= 0f)
            {
                if (ark.IsUnderway) ark.SetUnderway(false);
                return;
            }
            // A new leg: from where she lies to her stop in the next cell, through her route's hoops.
            if (_raceLeg[i] != e.Leg || _raceCourse[i].Count == 0)
            {
                _raceLeg[i] = e.Leg;
                if (e.Leg >= ArkRaceRoutes.Legs) return;
                Vector3 c0 = RaceCentre(e.Leg), c1 = RaceCentre(e.Leg + 1);
                // The first leg starts with the run in to her place in Tollmoor; a later one from where she lies.
                _raceRunIn[i] = e.Leg == 0;
                Vector3 a = _raceRunIn[i] ? c0 + RaceSide(c1 - c0) * _raceLateral[i] : ark.Position;
                Vector3 b = c1 + RaceSide(c1 - c0) * _raceLateral[i];
                var route = _arkRace.RouteOf(i, e.Leg);
                LayHoops(route, a, b, _raceCourse[i]);
                RaiseRings(_raceCourse[i], a, b, e.Domain);
                _raceLegSpeed[i] = PathLength(a, _raceCourse[i], b) / Mathf.Max(5f, _arkRace.Plan.SecondsOf(route));
                _raceCourse[i].Add(b);
                if (_raceRunIn[i]) _raceCourse[i].Insert(0, a);
                _raceNext[i] = 0;
                _raceKaijuBit[i] = false;
                _raceNextBite[i] = Time.time + BitePeriod(route) * Random.Range(0.5f, 1f);
            }
            var course = _raceCourse[i];
            if (_raceNext[i] >= course.Count) return;
            // Its stop in the next cell moves with the cell once the corridor has stood it.
            Vector3 c0n = RaceCentre(e.Leg), c1n = RaceCentre(e.Leg + 1);
            course[^1] = c1n + RaceSide(c1n - c0n) * _raceLateral[i];

            Vector3 at = ark.Position;
            int n = _raceNext[i];
            if (n < course.Count - 1)
            {
                Vector3 from = n == 0 ? c0n : course[n - 1];
                if (PassedHoop(at, course[n], from, course[n + 1])) _raceNext[i] = ++n;
            }
            else if ((at - course[n]).sqrMagnitude <= _def.RaceArriveRadius * _def.RaceArriveRadius)
            {
                ArriveRaceArk(i, e.Leg + 1);
                return;
            }
            if (n > 0) _raceRunIn[i] = false;
            float v = Mathf.Max(1f, (_raceRunIn[i] ? RaceRunInSpeed : _raceLegSpeed[i]) * pace);
            ark.SetSpeedProfile(v, v, 0f);
            ark.SetDestination(course[n]);
            if (!ark.IsUnderway) ark.SetUnderway(true);
            BiteRaceArk(i, ark, at);
        }

        float BitePeriod(ArkRaceRoute route) => route == ArkRaceRoute.Thicket
            ? Mathf.Max(1f, _def.RaceRaidSeconds * 2f)
            : Mathf.Max(1f, _def.RaceRaidSeconds);

        /// <summary>Her route takes its toll of her hull: predator waves on the badlands (and, slower, the thicket), and the
        /// kaiju once a crossing for three bites. Each bite breaks a share of her live plates, as a creature's would.</summary>
        void BiteRaceArk(int i, Ark ark, Vector3 at)
        {
            var e = _arkRace.Arks[i];
            if (_arkRace.Safe(i) || e.Leg >= ArkRaceRoutes.Legs) return;
            var route = _arkRace.RouteOf(i, e.Leg);
            float share;
            if (route == ArkRaceRoute.KaijuWater)
            {
                // Once, halfway across.
                if (_raceKaijuBit[i] || _raceNext[i] < Mathf.Max(1, (_raceCourse[i].Count - 1) / 2)) return;
                _raceKaijuBit[i] = true;
                share = _def.RaceAiBite * 3f;
            }
            else
            {
                if (Time.time < _raceNextBite[i]) return;
                _raceNextBite[i] = Time.time + BitePeriod(route);
                share = _def.RaceAiBite * Random.Range(0.5f, 1.5f);
            }
            int plates = Mathf.CeilToInt(share * ark.TotalCount);
            if (plates <= 0) return;
            ark.GetLiveHullPrisms(at + Random.onUnitSphere * HullHalfLength * 2f, _racePlates);
            var by = RaceBiter(e.Domain);
            for (int k = 0; k < plates && k < _racePlates.Count; k++)
                if (_racePlates[k]) _racePlates[k].Damage(Random.onUnitSphere * 10f, by, "Predator", byCreature: true);
            _racePlates.Clear();
        }

        /// <summary>A colour that is not <paramref name="domain"/>'s, for a creature's bite on her (the creatures of the
        /// routes are not hers).</summary>
        static Domains RaceBiter(Domains domain) => domain == Domains.Ruby ? Domains.Gold : Domains.Ruby;

        void ArriveRaceArk(int i, int cell)
        {
            var ark = _raceArks[i];
            bool opened = _arkRace.Arrive(i, cell);
            _raceCourse[i].Clear();
            if (ark) ark.SetUnderway(false);
            if (opened) BankOpened(i);
            else if (cell == VoyageArkRace.FinishCell) ArkIn(i);
        }

        /// <summary>A safe Ark (stopped over Gullfold's nucleus, or in Gullbone) wears a wall: every live plate
        /// super-shielded, so nothing can hit her; out of it the wall comes down.</summary>
        void WallRaceArk(int i)
        {
            var ark = _raceArks[i];
            if (!ark) return;
            bool safe = _arkRace.Safe(i) && !_arkRace.Arks[i].Out;
            // Re-laid every tick while safe: a plate the reactor grows back joins the wall.
            if (!safe && !_raceWalled[i]) return;
            if (safe && _raceWalled[i] && Time.time < _raceNextTick) return;
            _raceWalled[i] = safe;
            ark.GetLiveHullPrisms(ark.Position, _racePlates);
            foreach (var plate in _racePlates)
            {
                if (!plate) continue;
                if (safe) plate.ActivateSuperShield();
                else plate.DeactivateShields();
            }
            _racePlates.Clear();
        }

        void WarnHull(Ark own)
        {
            if (!own || Lines == null || _arkRace.Safe(_raceYou)) return;
            float line = _arkRace.Plan.OutLine;
            bool low = own.HealthFraction < line + 0.1f;
            if (!low)
            {
                _raceHullWarned = false;
                return;
            }
            if (_raceHullWarned) return;
            _raceHullWarned = true;
            string pct = Mathf.RoundToInt(line * 100f).ToString();
            VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Threat,
                TemplateText.Fill(Lines.ToastRaceHullLow, "hull", Mathf.RoundToInt(own.HealthFraction * 100f).ToString()),
                TemplateText.Fill(Lines.ToastRaceHullLowSub, "line", pct));
        }

        void ArkOut(int i)
        {
            var ark = _raceArks[i];
            if (ark) ark.SetUnderway(false);
            if (_raceOutToasted[i] || Lines == null) return;
            _raceOutToasted[i] = true;
            VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Threat,
                TemplateText.Fill(Lines.ToastRaceArkOut, "ark", ArkName(i).ToUpperInvariant()),
                TemplateText.Fill(Lines.ToastRaceArkOutSub, "line", Mathf.RoundToInt(_arkRace.Plan.OutLine * 100f).ToString()));
        }

        void BankOpened(int first)
        {
            _raceInToasted[first] = true;
            if (Lines == null) return;
            VoyageToasts.Show(_sea, first == _raceYou ? ArkwayVoyageHud.Mood.Good : ArkwayVoyageHud.Mood.Threat,
                Lines.ToastRaceBank, TemplateText.Fill(Lines.ToastRaceBankSub, "ark", ArkName(first)));
        }

        void ArkIn(int i)
        {
            if (_raceInToasted[i] || Lines == null) return;
            _raceInToasted[i] = true;
            VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Event,
                TemplateText.Fill(Lines.ToastRaceArkIn, "ark", ArkName(i).ToUpperInvariant()),
                TemplateText.Fill(Lines.ToastRaceArkInSub, "time", VoyageHudColors.Clock(_arkRace.BankLeft)));
        }

        // ── The squad's Ark at a cell ────────────────────────────────────────

        /// <summary>The squad's Ark reached a cell of the race (asked by the corridor on arrival): Gullfold stops her for
        /// the minute, Hookwater only on the squad's order, Gullbone takes her in. Seconds to hold there.</summary>
        float ArkRaceAnchorSeconds()
        {
            if (!ArkRaceOn || !_arkRace.Moving) return 0f;
            int cell = LegCell(out _) - 1;
            if (cell <= 0) return 0f;   // Tollmoor: the start
            bool opened = _arkRace.Arrive(_raceYou, cell);
            _ownHoopLeg = -1;
            _ownHoops.Clear();
            var mood = ArkwayVoyageHud.Mood.Event;
            switch (cell)
            {
                case VoyageArkRace.StopCell:
                    WallOwn(true);
                    if (Lines != null) VoyageToasts.Show(_sea, mood, Lines.ToastRaceStop, Lines.ToastRaceStopSub);
                    return _arkRace.Plan.StopSeconds;
                case VoyageArkRace.ChoiceCell:
                    if (_raceHookOrder && _arkRace.Anchor(_raceYou, true))
                    {
                        if (Lines != null) VoyageToasts.Show(_sea, mood, Lines.ToastRaceAnchored, Lines.ToastRaceAnchoredSub);
                        return 3600f;   // until the squad says sail on (OnArkRacePause)
                    }
                    if (Lines != null) VoyageToasts.Show(_sea, mood, Lines.ToastRaceHookwater, Lines.ToastRaceHookwaterSub);
                    return 0f;
                default:
                    if (opened) BankOpened(_raceYou);
                    else ArkIn(_raceYou);
                    return 0f;
            }
        }

        void WallOwn(bool on)
        {
            _raceWalled[_raceYou] = !on;   // force the next WallRaceArk to lay (or lift) it
            WallRaceArk(_raceYou);
        }

        /// <summary>The Ark weighed anchor (Gullfold's minute is over, or Hookwater's stop).</summary>
        void OnArkRaceWeighed()
        {
            if (!ArkRaceOn) return;
            _arkRace.Anchor(_raceYou, false);
            _raceHookOrder = false;
            if (Lines != null) VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Event, Lines.ToastRaceSailOn, Lines.ToastRaceSailOnSub);
        }

        // ── The pause menu's order ───────────────────────────────────────────

        /// <summary>The pause menu's one race order: on the way to Hookwater, stop there (or cancel it); stopped there,
        /// sail on. Empty elsewhere.</summary>
        string ArkRacePauseLabel
        {
            get
            {
                if (!ArkRaceOn || !_arkRace.Moving || Lines == null || _following) return string.Empty;
                var e = _arkRace.Arks[_raceYou];
                if (e.Anchored) return Lines.PauseRaceSailOn;
                if (e.Cell == VoyageArkRace.StopCell && !e.Out)
                    return _raceHookOrder ? Lines.PauseRaceStopCancel : Lines.PauseRaceStop;
                return string.Empty;
            }
        }

        void OnArkRacePause()
        {
            if (!ArkRaceOn) return;
            var e = _arkRace.Arks[_raceYou];
            if (e.Anchored)
            {
                if (_sea && _sea.IsAnchored) _sea.WeighAnchor();
                return;
            }
            if (e.Cell == VoyageArkRace.StopCell) _raceHookOrder = !_raceHookOrder;
        }

        // ── The end ──────────────────────────────────────────────────────────

        /// <summary>The race is decided (Gullbone's window shut, every Ark out, or the squad's own went out): the job
        /// resolves on it and the end board offers Finish or Race again.</summary>
        void EndArkRace()
        {
            if (_raceEnded || _arkRace == null) return;
            _raceEnded = true;
            ReleaseRaceInput();
            if (_raceGun) _raceGun.Close();
            _raceGun = null;
            var own = Ark;
            if (own) own.SetUnderway(false);
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
                if (_raceArks[i] && i != _raceYou) _raceArks[i].SetUnderway(false);

            var job = _state.Current ?? _arkRaceJob;
            int winner = _arkRace.Winner();
            bool won = winner == _raceYou;
            bool outOfIt = _arkRace.Arks[_raceYou].Out;
            if (_state.Current != null)
            {
                var r = VoyageRules.Resolve(_state, Content, won ? JobOutcome.Succeeded : JobOutcome.Failed);
                Chronicle(r);
                Relic(r);
                SaveState();
                VoyageHarbour.RaiseChanged();
            }

            var place = 1;
            var standings = _arkRace.Standings();
            var parts = new List<string>();
            for (int k = 0; k < standings.Count; k++)
            {
                var s = standings[k];
                if (s.Index == _raceYou) place = k + 1;
                if (Lines == null) continue;
                parts.Add(s.Out
                    ? TemplateText.Fill(Lines.ScoreRaceStandingOut, "ark", ArkName(s.Index))
                    : TemplateText.Fill(Lines.ScoreRaceStanding, "ark", ArkName(s.Index), "hold", s.Hold.ToString()));
            }

            var board = new VoyageScoreboard
            {
                Board = VoyageScoreboard.Kind.ArkRace,
                Succeeded = won,
                To = PlaceName(job?.To),
                Name = job?.Title ?? string.Empty,
                Done = _raid.Total,
                Cells = ArkRaceRoutes.Legs + 1,
                Difficulty = job != null ? VoyageSea.DifficultyOf(job) : 0,
                Seconds = _arkRace.Clock,
                Hull = own ? own.HealthFraction : 1f,
                Pay = won && job != null ? job.Pay : 0,
                Following = _following,
                RaceWinner = winner >= 0 ? ArkName(winner) : string.Empty,
                RaceOut = outOfIt,
                RaceStandings = Lines != null ? string.Join(Lines.ScoreRaceStandingSeparator, parts) : string.Empty,
                Quote = Lines != null ? PilotSays(won ? Lines.ScoreQuoteMet : Lines.ScoreQuoteMissed) : string.Empty,
                Wave = place,
            };
            foreach (var e in VoyageRaid.Elements) board.Crystals[(int)e] = _raid.Of(e);
            AddRows(board);
            if (job != null) TellScreens(board, job);
            if (!_following)
            {
                board.Close = () => GiveUp("finished the Ark Race");
                var again = _arkRaceJob ?? job;
                var squad = _squad;
                if (again != null) board.TryAgain = () => VoyageHarbour.Current?.SailAgain(again, squad);
            }
            VoyageScoreboard.Show(board);
        }

        /// <summary>The race is cleared (the voyage ends, or a new one begins): its Arks, hoops and band go.</summary>
        void ClearArkRace()
        {
            ReleaseRaceInput();
            if (_raceCts != null)
            {
                _raceCts.Cancel();
                _raceCts.Dispose();
                _raceCts = null;
            }
            if (_raceGun) _raceGun.Close();
            _raceGun = null;
            foreach (var ring in _raceRings)
                if (ring) Destroy(ring.gameObject);
            _raceRings.Clear();
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                if (i != _raceYou && _raceArks[i]) _raceArks[i].RetireAsync(this.GetCancellationTokenOnDestroy()).Forget();
                _raceArks[i] = null;
                _raceLeg[i] = -1;
                _raceCourse[i].Clear();
                _raceNext[i] = 0;
                _raceHaul[i] = 0f;
                _raceKaijuBit[i] = false;
                _raceRunIn[i] = false;
                _raceWalled[i] = false;
                _raceOutToasted[i] = false;
                _raceInToasted[i] = false;
            }
            if (_sea) _sea.SteerVia = null;
            _ownHoops.Clear();
            _ownHoopLeg = -1;
            _ownHoopNext = 0;
            _racePlates.Clear();
            _raceHookOrder = false;
            _raceHullWarned = false;
            _raceCountShown = -1;
            _arkRace = null;
            _arkRaceJob = null;
        }

        // ── The objective box ────────────────────────────────────────────────

        void FillArkRaceObjective(VoyageJob job, ref VoyageObjective objective)
        {
            objective.Goal = VoyageObjective.Kind.ArkRace;
            objective.To = PlaceName(job.To);
            objective.Name = job.Title;
            objective.RaceArks = ArkRaceRoutes.Arks;
            if (_arkRace == null || Lines == null) return;
            var standings = _arkRace.Standings();
            for (int k = 0; k < standings.Count; k++)
                if (standings[k].Index == _raceYou) objective.RacePlace = k + 1;
            var e = _arkRace.Arks[_raceYou];
            string hold = _raid.Total.ToString();
            objective.RaceThreat = false;
            switch (_arkRace.State)
            {
                case VoyageArkRace.Phase.Held:
                    objective.RaceLine = Lines.ObjectiveRaceHeld;
                    return;
                case VoyageArkRace.Phase.Countdown:
                    objective.RaceLine = TemplateText.Fill(Lines.ObjectiveRaceCount,
                        "seconds", Mathf.CeilToInt(_arkRace.CountdownLeft).ToString());
                    return;
            }
            float line = _arkRace.Plan.OutLine;
            if (!e.Out && !_arkRace.Safe(_raceYou) && e.Hull < line + 0.1f)
            {
                objective.RaceThreat = true;
                objective.RaceLine = TemplateText.Fill(Lines.ObjectiveRaceHull, "hull", Mathf.RoundToInt(e.Hull * 100f).ToString(),
                    "line", Mathf.RoundToInt(line * 100f).ToString());
                return;
            }
            if (e.Finished)
                objective.RaceLine = TemplateText.Fill(Lines.ObjectiveRaceBank, "time", VoyageHudColors.Clock(_arkRace.BankLeft),
                    "hold", hold);
            else if (_arkRace.State == VoyageArkRace.Phase.Banking)
            {
                objective.RaceThreat = true;
                objective.RaceLine = TemplateText.Fill(Lines.ObjectiveRaceWaitBank, "time", VoyageHudColors.Clock(_arkRace.BankLeft));
            }
            else if (e.StopLeft > 0f)
                objective.RaceLine = TemplateText.Fill(Lines.ObjectiveRaceStop, "time", VoyageHudColors.Clock(e.StopLeft));
            else if (e.Anchored)
                objective.RaceLine = Lines.ObjectiveRaceAnchored;
            else
                objective.RaceLine = TemplateText.Fill(Lines.ObjectiveRaceRoute, "route", RouteName(_arkRace.RouteNow(_raceYou)),
                    "leg", Mathf.Clamp(e.Leg + 1, 1, ArkRaceRoutes.Legs).ToString(), "hold", hold);
        }
    }
}
