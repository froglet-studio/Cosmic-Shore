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
    /// <item>After the intro every Ark and every vessel this machine flies is held still; the pilot presses Ready
    /// (<see cref="VoyageArkRaceGun"/>, the arcade games' Ready), the count runs 3, 2, 1, GO, and they sail.</item>
    /// <item>Each Ark keeps its own lane and sails a different route on every leg (thicket, predator badlands, kaiju
    /// water), through that route's three hoops (<see cref="RaceGateRing"/>, in the Ark's colour; the same count and the
    /// same spacing for every Ark, <see cref="ArkRaceRoutes.HoopAlong"/>). Every Ark sails at the Ark's own open-water
    /// speed (Shombith, 2026-11-30: "we need the original ark speed"), times its hull's pace (85 % at the out line, 115 %
    /// whole); the route's shape makes the thicket the longest way and kaiju water the shortest.</item>
    /// <item>The squad's own route is real: predators on the badlands and the thicket, the kaiju in kaiju water (the
    /// voyage's own raiders and kaiju, <see cref="TickRaiders"/> and <see cref="TickKaiju"/>), flora walls and loose
    /// crystals in the thicket. The other two Arks fly real AI crews (<see cref="LaunchRaceCrew"/>) that collect loose
    /// crystals along their lanes and bank them at their own Ark; their routes' bites on their hulls are simulated. Their
    /// hulls are real prisms, so a pilot can still break them.</item>
    /// <item>Every ten crystals an Ark banks buy her five seconds of boost; every pass is called in a toast and pulsed on
    /// the minimap; the squad's hoops and boosts kick the camera, and Gullbone opens on a finish card
    /// (<c>VoyageRun.ArkRace.Feel.cs</c>).</item>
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
        /// <summary>Each cell of the race by its index (0 Tollmoor), as the corridor stands it.</summary>
        readonly Dictionary<int, Vector3> _raceCentres = new();
        readonly Dictionary<int, Cell> _raceCells = new();

        // The AI Arks' courses: the leg each sails, its waypoints (on the first leg the run in to its place in Tollmoor,
        // then the route's hoops, then its stop in the next cell) and the next waypoint.
        readonly int[] _raceLeg = { -1, -1, -1 };
        readonly List<Vector3>[] _raceCourse = { new(), new(), new() };
        readonly int[] _raceNext = new int[ArkRaceRoutes.Arks];
        // Each Ark's hoops standing now: raised as it leaves a cell, struck as it reaches the next.
        readonly List<RaceGateRing>[] _raceRingsOf = { new(), new(), new() };
        readonly float[] _raceNextBite = new float[ArkRaceRoutes.Arks];
        readonly bool[] _raceKaijuBit = new bool[ArkRaceRoutes.Arks];
        readonly bool[] _raceWalled = new bool[ArkRaceRoutes.Arks];
        readonly bool[] _raceOutToasted = new bool[ArkRaceRoutes.Arks];
        readonly bool[] _raceInToasted = new bool[ArkRaceRoutes.Arks];
        // Each Ark surges after a hoop until this time (Shombith, 2026-12-01: the Ark "too slow ... not at all interesting").
        readonly float[] _raceSurgeUntil = new float[ArkRaceRoutes.Arks];
        // The squad's Ark's own helm before the race's was put on her, given back when the race clears.
        ArkHelmSettings? _raceHelmSaved;

        // The squad's own Ark: the hoops of the leg it sails and the next one, and the last leg it finished (a leg is
        // laid once: the corridor still aims at the cell the Ark lies anchored in, and that leg is sailed).
        readonly List<Vector3> _ownHoops = new();
        int _ownHoopLeg = -1, _ownHoopNext, _ownLegDone = -1;

        // The vessels this machine flies, held still from the intro's end to GO, and whether an AI was flying each.
        readonly List<(IVesselStatus status, bool ai, ArkEscortPilot escort)> _raceHeld = new();
        readonly List<Prism> _racePlates = new();
        VoyageArkRaceGun _raceGun;
        readonly VoyageRaceArkFix[] _raceFixes = new VoyageRaceArkFix[ArkRaceRoutes.Arks];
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
            if (!cell || !IsArkRace(_state?.Current)) return;
            _raceCentres[routeIndex] = cell.transform.position;
            _raceCells[routeIndex] = cell;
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
            if (_def.RaceStartEmpty) QuietSceneShards(true);

            // The squad's colour is its Ark's (the lobby's pick). The three Arks stand in one order on every machine (Jade,
            // Ruby, Gold), so squads racing their own Arks in a party agree on every lane (Shombith, 2026-12-08).
            var own = ark.Domain is Domains.Jade or Domains.Ruby or Domains.Gold ? ark.Domain : Domains.Jade;
            var domains = new List<Domains>(ArkRaceRoutes.Order);
            _raceYou = ArkRaceRoutes.IndexOf(own);
            _arkRace = new VoyageArkRace(_def.ArkRace, domains, _raceYou,
                VoyageRules.Hash(_state.Day, job.VoyageId ?? string.Empty, "arkrace"));
            BeginRaceSquads(own);

            // Every Ark's lane follows its route (VoyageArkRace.SideOf): left, straight or right, a new one each leg.
            _raceArks[_raceYou] = ark;
            _raceHelmSaved = ark.Helm.Settings;
            RaceHelm(ark);
            ShowRaceStrikes(ark);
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

        /// <summary>The Ark Race starts in a quiet cell: Tollmoor grows no plants or creatures and has no shards (Shombith,
        /// 2026-12-07: "in the first cell itself there's too much noise ... We should start on an empty cell"). Production
        /// gating only, set before the cell's spawner starts. True when <paramref name="cell"/> is that cell.</summary>
        bool QuietRaceStart(Cell cell, int routeIndex)
        {
            if (routeIndex != 0 || !_def || !_def.RaceStartEmpty || !IsArkRace(_state?.Current)) return false;
            cell.SatelliteEcologyEnabled = false;
            cell.SatelliteCytoplasmEnabled = false;
            return true;
        }

        readonly List<GameObject> _quietedShards = new();

        /// <summary>The scene's own cell keeps its cytoplasm (about 4,000 drifting shards) round the race's start line: the
        /// race hides it while it runs, and gives it back when the race clears (Shombith, 2026-12-07: "too much noise. The
        /// shards are there and everything is there").</summary>
        void QuietSceneShards(bool quiet)
        {
            if (!quiet)
            {
                foreach (var go in _quietedShards)
                    if (go) go.SetActive(true);
                _quietedShards.Clear();
                return;
            }
            foreach (var cell in FindObjectsByType<Cell>(FindObjectsSortMode.None))
            {
                if (!cell || cell.IsSatellite || !cell.Cytoplasm || !cell.Cytoplasm.gameObject.activeSelf) continue;
                cell.Cytoplasm.gameObject.SetActive(false);
                _quietedShards.Add(cell.Cytoplasm.gameObject);
            }
        }

        /// <summary>One of the other two Arks, beside the squad's on its lane, at the squad's Ark's size times
        /// <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceArkScale"/>, in its own colour.</summary>
        async UniTaskVoid LayRaceArk(int index, Ark squad, CancellationToken ct)
        {
            if (_arkCfg == null || !_arkCfg.PrismPrefab) return;
            // Beside the squad's Ark by the difference of their first lanes (the squad's own may be a side lane).
            var at = squad.Position + RaceSide(squad.Forward)
                * ((_arkRace.SideOf(index, 0) - _arkRace.SideOf(_raceYou, 0)) * _def.RaceStartSpread);
            var rival = Ark.Create(_root, at, Quaternion.LookRotation(squad.Forward, Vector3.up));
            _raceArks[index] = rival;
            rival.UseModel(_arkCfg.ArkModel, ToyFactory.Theme(_context));
            RaceHelm(rival);
            try
            {
                await rival.LayHullAsync(_arkCfg.PrismPrefab, _arkRace.Arks[index].Domain,
                    Mathf.Max(30f, _arkCfg.ArkHullLength * _def.RaceArkScale), 0f, ct);
            }
            catch (System.OperationCanceledException)
            {
                return;
            }
            if (!rival) return;
            rival.SetUnderway(false);
            // Her prisms follow her hull at half rate while the camera is far from her (the race's two other Arks are most
            // of every frame's Ark.Update; 2026-12-04 capture).
            rival.FarSyncDistance = _def.RaceFarSyncDistance;
            ShowRaceStrikes(rival);
            LaunchRaceCrew(index, rival);
        }

        /// <summary>
        /// The race's helm on <paramref name="ark"/> (Shombith, 2026-12-01: "the ark is still too slow and their movement is
        /// not at all interesting to see"): she launches off the line and out of every stop at
        /// <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceLaunch"/>, swings her bow up to its turn rate and banks up to
        /// its bank into every hoop's bend. Her weave, swell and flinch stay her model's.
        /// </summary>
        void RaceHelm(Ark ark)
        {
            if (!ark || !_def) return;
            var s = ark.Helm.Settings;
            s.Acceleration = _def.RaceLaunch;
            s.Jerk = Mathf.Max(s.Jerk, _def.RaceLaunch * 2f);
            s.SpeedResponse = Mathf.Min(s.SpeedResponse, 0.8f);
            s.MaxTurnRate = _def.RaceTurnRate;
            s.TurnAcceleration = Mathf.Max(s.TurnAcceleration, _def.RaceTurnRate * 1.5f);
            s.MaxBank = _def.RaceBank;
            ark.Helm.Use(s);
        }

        /// <summary>The speed for an Ark at <paramref name="pace"/>: the race's, the surge's for a while after a hoop, or the
        /// boost's while her banked crystals have bought one (<see cref="TickRaceBoosts"/>).</summary>
        float RaceSpeedFor(int ark, float pace)
        {
            float v = RaceSpeed * Mathf.Max(0.1f, pace);
            if (_def && _def.RaceSurgeSpeed > 0f && Time.time < _raceSurgeUntil[ark])
                v = Mathf.Max(v, _def.RaceSurgeSpeed * Mathf.Max(0.1f, pace));
            if (_def && _def.RaceBoostSpeed > 0f && Time.time < _raceBoostUntil[ark])
                v = Mathf.Max(v, _def.RaceBoostSpeed * Mathf.Max(0.1f, pace));
            return Mathf.Max(1f, v);
        }

        /// <summary>Ark <paramref name="ark"/> threaded her hoop <paramref name="index"/> of the leg: it goes (as Regatta's and
        /// the arcade time games' do), she surges, and the squad's own next hoop lights lime.</summary>
        void ThreadedHoop(int ark, int index)
        {
            var rings = _raceRingsOf[ark];
            if (index >= 0 && index < rings.Count && rings[index]) rings[index].Retire(_def ? _def.RaceHoopRetire : 0.5f);
            if (_def && _def.RaceSurgeSeconds > 0f) _raceSurgeUntil[ark] = Time.time + _def.RaceSurgeSeconds;
            if (ark != _raceYou) return;
            LightNextHoop(index + 1);
            RaceKick(1f);
            if (_def) VoyageToasts.PlayUi(_def.RaceWhooshSound);
        }

        /// <summary>The squad's hoop <paramref name="index"/> goes lime (Regatta's next ring), every other one its colour.</summary>
        void LightNextHoop(int index)
        {
            var rings = _raceRingsOf[_raceYou];
            for (int k = 0; k < rings.Count; k++)
                if (rings[k]) rings[k].SetIsNextForLocalPilot(k == index);
        }

        /// <summary>How far off the line between the cells Ark <paramref name="ark"/> sails leg <paramref name="leg"/>: her
        /// route's side (<see cref="VoyageArkRace.SideOf"/>) times the lane spread. A route keeps its side and the Arks change
        /// lanes with their routes, so every Ark sails the left, the straight and the right way once (Shombith, 2026-12-07).</summary>
        float RaceLateral(int ark, int leg) =>
            _arkRace == null || !_def ? 0f : _arkRace.SideOf(ark, leg) * _def.RaceLaneSpread;

        /// <summary>The way a lane's bends turn on leg <paramref name="leg"/>: away from the centre line (the centre lane's to
        /// its right), so no two lanes' hoops lean toward each other.</summary>
        float Outward(int ark, int leg) => RaceLateral(ark, leg) < 0f ? -1f : 1f;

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

        /// <summary>
        /// Where Ark <paramref name="i"/> lies in race cell <paramref name="cell"/>: in Tollmoor at her lane's spread (the
        /// start stays wide), in every stop after it at her berth, <see cref="ScriptableObjects.VoyageToyDefinitionSO
        /// .RaceBerthSpread"/> to her side of the cell's middle, so all three Arks come in and stop inside the cell
        /// (Shombith, 2026-12-01: "None of the AI stopped at gullbone ... all arks should come stop somewhere").
        /// </summary>
        Vector3 RaceBerth(int i, int cell)
        {
            Vector3 along = cell <= 0 ? RaceCentre(1) - RaceCentre(0) : RaceCentre(cell) - RaceCentre(cell - 1);
            // The lane she comes in on (Tollmoor: her first leg's side, at the start's own spread).
            float off = cell <= 0 && _arkRace != null && _def
                ? _arkRace.SideOf(i, 0) * _def.RaceStartSpread
                : RaceLateral(i, cell <= 0 ? 0 : cell - 1);
            if (cell > 0 && _def && Mathf.Abs(off) > 1f) off = Mathf.Sign(off) * Mathf.Min(Mathf.Abs(off), _def.RaceBerthSpread);
            return RaceCentre(cell) + RaceSide(along) * off;
        }

        /// <summary>Race cell <paramref name="index"/>'s membrane radius once it stands (its world's own), else the corridor's.</summary>
        float RaceRadius(int index) =>
            _raceCells.TryGetValue(index, out var cell) && cell && cell.MembraneRadius > 1f ? cell.MembraneRadius : RaceMembrane;

        float RaceMembrane => CellConveyor.MembraneRadiusFloor * Mathf.Max(1f, _arkCfg?.CellScale ?? 1f);

        /// <summary>Every Ark's speed in the race at a pace of 1: the Ark's own open-water speed (the Arkway's cruise, its
        /// speed before a named voyage's cell clock slows it, times its cruise factor), the same for all three.</summary>
        float RaceSpeed
        {
            get
            {
                if (_def && _def.RaceSpeed > 0f) return _def.RaceSpeed;
                float speed = _baseArkSpeed > 0f ? _baseArkSpeed : _arkCfg?.ArkSpeed ?? 20f;
                return Mathf.Max(1f, speed * Mathf.Max(1f, _arkCfg?.ArkCruiseSpeedFactor ?? 1f));
            }
        }

        float HoopRadius => HullHalfLength * (_def ? _def.RaceHoopMouth : 2.2f);

        // ── Hoops ────────────────────────────────────────────────────────────

        /// <summary>A route's three hoops on the leg from <paramref name="a"/> to <paramref name="b"/> (each a cell's
        /// centre, or an Ark's place in it on its lane): a quarter, a half and three quarters of the way, off the lane by
        /// the route's shape (<see cref="ArkRaceRoutes.HoopSide"/>) times its bend, turned <paramref name="outward"/> (+1 to
        /// the right of the course, -1 to the left). The same for every Ark.</summary>
        void LayHoops(ArkRaceRoute route, Vector3 a, Vector3 b, List<Vector3> into, float outward)
        {
            into.Clear();
            Vector3 along = b - a;
            float length = along.magnitude;
            if (length < 1f) return;
            Vector3 side = RaceSide(along / length);
            float bend = _def.RaceBend(route);
            for (int k = 0; k < ArkRaceRoutes.HoopsPerLeg; k++)
                into.Add(a + along * ArkRaceRoutes.HoopAlong(k) + side * (outward * bend * ArkRaceRoutes.HoopSide(route, k)));
        }

        /// <summary>Ark <paramref name="ark"/>'s rings for a course, in its colour, each facing the way the course runs
        /// (the rings of its last leg struck first).</summary>
        void RaiseRings(int ark, List<Vector3> course, Vector3 from, Vector3 to)
        {
            StrikeRings(ark);
            var theme = ToyFactory.Theme(_context);
            var domain = _arkRace.Arks[ark].Domain;
            var rings = _raceRingsOf[ark];
            for (int k = 0; k < course.Count; k++)
            {
                Vector3 prev = k == 0 ? from : course[k - 1];
                Vector3 next = k + 1 < course.Count ? course[k + 1] : to;
                Vector3 axis = (next - prev).sqrMagnitude > 1f ? (next - prev).normalized : Vector3.forward;
                var go = new GameObject($"RaceHoop {domain} {k}");
                go.transform.SetParent(_root, false);
                var ring = go.AddComponent<RaceGateRing>();
                ring.Build(k, new RaceGate(course[k], axis, HoopRadius), theme, 0.6f, null, domain);
                // The hoops turn round their mouths, each the other way from the last (Shombith, 2026-12-01).
                var visual = go.transform.Find("Visual");
                if (visual && _def && _def.RaceHoopSpin > 0f)
                    visual.gameObject.AddComponent<RaceHoopSpin>().DegreesPerSecond = k % 2 == 0 ? _def.RaceHoopSpin : -_def.RaceHoopSpin;
                rings.Add(ring);
            }
            if (ark == _raceYou) LightNextHoop(0);
        }

        /// <summary>Ark <paramref name="ark"/>'s rings wither away (it reached the cell they led to).</summary>
        void StrikeRings(int ark, float seconds = 1.5f)
        {
            var rings = _raceRingsOf[ark];
            foreach (var ring in rings)
                if (ring) ring.Retire(seconds);
            rings.Clear();
        }

        /// <summary>Passed a hoop: beyond its plane (the way the course runs), or inside its mouth.</summary>
        bool PassedHoop(Vector3 at, Vector3 hoop, Vector3 from, Vector3 next)
        {
            Vector3 axis = next - from;
            if (axis.sqrMagnitude < 1f) return (at - hoop).sqrMagnitude < HoopRadius * HoopRadius;
            return Vector3.Dot(at - hoop, axis) > 0f || (at - hoop).sqrMagnitude < HoopRadius * HoopRadius * 0.25f;
        }

        /// <summary>The squad's Ark's course (<see cref="ArkwayRun.SteerVia"/>): through its route's hoops for the leg
        /// it sails, then on to the cell's centre, at the race's speed times its hull's pace. Null leaves the corridor's
        /// own aim (held, the race decided).</summary>
        (Vector3 at, float speed, bool arrives)? RaceSteer(Vector3 arkAt, Vector3 target)
        {
            if (!ArkRaceOn || !_arkRace.Moving || !_def) return null;
            int targetIndex = LegCell(out _) - 1;   // the cell the corridor sails for, from 0
            int leg = targetIndex - 1;
            float speed = RaceSpeedFor(_raceYou, _arkRace.PaceFor(_arkRace.Arks[_raceYou].Hull));
            // The run in to Tollmoor (the other two sail theirs at the same speed), and the cell she lies in once a leg is
            // done: straight for her berth there, on the lane she comes in on (the corridor counts her arrival there).
            Vector3 berth = RaceBerth(_raceYou, Mathf.Max(0, targetIndex));
            if (targetIndex <= 0 || leg <= _ownLegDone || leg >= ArkRaceRoutes.Legs)
                return (berth, targetIndex > 0 && StopsAt(targetIndex) ? IntoBerth(arkAt, berth, speed) : speed, true);
            if (leg != _ownHoopLeg) BeginOwnLeg(leg, RaceCentre(leg), target);
            while (_ownHoopNext < _ownHoops.Count)
            {
                Vector3 from = _ownHoopNext == 0 ? RaceBerth(_raceYou, leg) : _ownHoops[_ownHoopNext - 1];
                Vector3 next = _ownHoopNext + 1 < _ownHoops.Count ? _ownHoops[_ownHoopNext + 1] : berth;
                if (!PassedHoop(arkAt, _ownHoops[_ownHoopNext], from, next)) break;
                ThreadedHoop(_raceYou, _ownHoopNext);
                _ownHoopNext++;
            }
            speed = RaceSpeedFor(_raceYou, _arkRace.PaceFor(_arkRace.Arks[_raceYou].Hull));
            if (_ownHoopNext < _ownHoops.Count) return (_ownHoops[_ownHoopNext], speed, false);
            return (berth, StopsAt(targetIndex) ? IntoBerth(arkAt, berth, speed) : speed, true);
        }

        /// <summary>The squad's Ark stops in cell <paramref name="index"/>: Gullfold, Gullbone, and Hookwater when the squad
        /// ordered it.</summary>
        bool StopsAt(int index) => index == VoyageArkRace.StopCell || index == VoyageArkRace.FinishCell
                                   || index == VoyageArkRace.ChoiceCell && _raceHookOrder;

        /// <summary>The squad's Ark slows into a stop as the other two slow into their berths, instead of coming in flat out
        /// and coasting on past the cell's centre.</summary>
        float IntoBerth(Vector3 arkAt, Vector3 berth, float speed)
        {
            float t = Mathf.Clamp01(Vector3.Distance(arkAt, berth) / Mathf.Max(1f, _def.RaceBerthSlow));
            return Mathf.Lerp(Mathf.Min(speed, _def.RaceBerthSpeed), speed, t * t * (3f - 2f * t));
        }

        /// <summary>The squad's Ark leaves for its next cell: its route's three hoops are raised on the line from the cell
        /// it leaves to the next, and the thicket's walls planted.</summary>
        void BeginOwnLeg(int leg, Vector3 from, Vector3 to)
        {
            _ownHoopLeg = leg;
            _ownHoopNext = 0;
            var route = _arkRace.RouteOf(_raceYou, leg);
            // Her lane this leg, from the cell she leaves to the next, the way the other two lay theirs.
            Vector3 lane = RaceSide(to - from) * RaceLateral(_raceYou, leg);
            LayHoops(route, from + lane, to + lane, _ownHoops, Outward(_raceYou, leg));
            from = RaceBerth(_raceYou, leg);
            to = RaceBerth(_raceYou, leg + 1);
            RaiseRings(_raceYou, _ownHoops, from, to);
            // Every route has life and crystals on it, not only the thicket (Shombith, 2026-12-07: "spawn more flora and
            // fauna and give me some more elements. The player should get at least 50 elements by the end").
            if (route == ArkRaceRoute.Thicket) PlantThicket(_ownHoops, from, to, leg, _def.RaceThicketFlora, _def.RaceThicketCrystals);
            else PlantThicket(_ownHoops, from, to, leg, _def.RaceRouteFlora, 0);
            SpillOwnLane(from, to, leg);   // on every machine, as the thicket's crystals are
            if (Lines == null) return;
            VoyageToasts.Show(_sea, route == ArkRaceRoute.KaijuWater ? ArkwayVoyageHud.Mood.Threat : ArkwayVoyageHud.Mood.Event,
                TemplateText.Fill(Lines.ToastRaceLeg, "route", RouteName(route).ToUpperInvariant()), RouteSub(route));
        }

        /// <summary>The squad's lane for leg <paramref name="leg"/> strewn with <see cref="ScriptableObjects
        /// .VoyageToyDefinitionSO.RaceLegCrystals"/> loose crystals, from her berth through her hoops to the next, whatever
        /// the route.</summary>
        void SpillOwnLane(Vector3 from, Vector3 to, int leg)
        {
            if (!_def || _def.RaceLegCrystals <= 0) return;
            _ownLane.Clear();
            _ownLane.Add(from);
            _ownLane.AddRange(_ownHoops);
            _ownLane.Add(to);
            var rng = new System.Random(VoyageRules.Hash(_state.Day, _arkRaceJob?.VoyageId ?? string.Empty, "lane" + leg));
            SpillAlong(_ownLane, _def.RaceLegCrystals, rng);
        }

        readonly List<Vector3> _ownLane = new();

        /// <summary>A route's walls: <paramref name="walls"/> flora planted on the inside of the bends, clear of the hoops'
        /// mouths, and <paramref name="crystals"/> loose crystals among them for the squad to cut out (the thicket's are its
        /// walls; the other routes have a few plants too).</summary>
        void PlantThicket(List<Vector3> hoops, Vector3 from, Vector3 to, int leg, int walls, int crystals)
        {
            var job = _arkRaceJob;
            var rng = new System.Random(VoyageRules.Hash(_state.Day, job?.VoyageId ?? string.Empty, "thicket" + leg));
            var host = CurrentCell;
            var profile = host && host.Config ? host.Config.SpawnProfile : null;
            walls = Mathf.Min(walls, hoops.Count);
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
            if (crystals > 0 && hoops.Count > 0)
            {
                int per = Mathf.Max(1, crystals / hoops.Count);
                foreach (var h in hoops)
                    SpillLoose(_root, h, per, HoopRadius * 2f, rng, RaceSeekable(h));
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
            _arkRace.SetHold(_raceYou, RaceOwnHold());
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
            TickRaceCrews();
            TickRaceFeel();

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

        /// <summary>Held: the stick and every vessel this machine flies are held still from the first frame (a cutscene
        /// holds them itself while it plays), and once the intro is over the Ready button waits for the press (Shombith,
        /// 2026-12-01: "we can control the vessels as soon as we spawn, it should be only controllable after ready click").</summary>
        void TickRaceHeld()
        {
            if (_intro && _holdingForIntro) return;
            HoldRaceInput();
            HoldRaceVessels();
            if (_intro || _raceGun || Lines == null) return;
            _raceGun = VoyageArkRaceGun.Open(_root, Lines, PressReady);
        }

        void PressReady()
        {
            if (_arkRace == null) return;
            var you = LocalVessel();
            _arkRace.Ready(you?.PlayerName ?? "you");
            // A friend's Ready goes to the host, whose race starts every machine's (VoyageRun.ArkRace.Squads.cs).
            if (_following) VoyageRaceLink.SendReady();
            else _raceHostReadyAt = Time.unscaledTime;
            ShowRaceWaiting();
        }

        void ShowRaceCount()
        {
            int left = Mathf.CeilToInt(_arkRace.CountdownLeft);
            if (left == _raceCountShown) return;
            _raceCountShown = left;
            if (_raceGun && left > 0) _raceGun.Count(left.ToString(), go: false);
            if (_def) VoyageToasts.PlayUi(_def.ArkHornSound);
        }

        /// <summary>The count ran out: GO, the stick back, every Ark under way.</summary>
        void Go()
        {
            if (_raceGun)
            {
                _raceGun.Count(Lines?.RaceGo ?? string.Empty, go: true);
                var gun = _raceGun;
                _raceGun = null;
                Destroy(gun.gameObject, 1.1f);
            }
            ReleaseRaceInput();
            ReleaseRaceVessels();
            var own = Ark;
            if (own) own.SetUnderway(true);
        }

        /// <summary>
        /// Every vessel this machine flies (the pilot's own and, on the host, the AI wingmates) stays where the intro left
        /// it until GO (Shombith, 2026-11-30: "the vessel is moving before the ready button is pressed"): held stationary,
        /// an AI flying it waiting, the way the Ark's launch holds them (<see cref="ArkSortie"/>). Pausing the stick alone
        /// left the vessel flying on at its speed. A wingmate that joins later is held on the next tick.
        /// </summary>
        void HoldRaceVessels()
        {
            HoldRaceVessel(LocalVessel());
            foreach (var w in _wingmates) HoldRaceVessel(Alive(w));
            foreach (var crew in _raceCrews)
                foreach (var v in crew) HoldRaceVessel(Alive(v), aiAfter: true);
        }

        /// <summary>Hold <paramref name="status"/> still until GO. <paramref name="aiAfter"/> gives it its AI at GO whether or
        /// not one was flying it when it was held: a rival crew's vessel is held the frame it spawns, before its AI is on,
        /// and was released at GO with no AI at all (Shombith, 2026-12-07: "the opponent AI are doing nothing").</summary>
        void HoldRaceVessel(IVesselStatus status, bool aiAfter = false)
        {
            if (status?.Vessel == null || !status.Transform || !ArkSortie.Moves(status)) return;
            foreach (var held in _raceHeld)
                if (ReferenceEquals(held.status, status)) return;
            bool ai = status.AutoPilotEnabled || aiAfter;
            if (ai) status.Vessel.ToggleAIPilot(false);
            if (status.Transform.TryGetComponent(out ArkEscortPilot escort) && escort.enabled) escort.enabled = false;
            else escort = null;
            status.IsStationary = true;
            _raceHeld.Add((status, ai, escort));
        }

        /// <summary>GO (or the race cleared): every held vessel flies again, its AI and escort role back.</summary>
        void ReleaseRaceVessels()
        {
            foreach (var (status, ai, escort) in _raceHeld)
            {
                if (status?.Vessel == null || status is Object uo && !uo) continue;
                status.IsStationary = false;
                if (escort) escort.enabled = true;
                if (ai) status.Vessel.ToggleAIPilot(true);
            }
            _raceHeld.Clear();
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
        /// bites its route takes (its crew banks its crystals: <see cref="TickRaceCrews"/>).</summary>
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
                // Her lane, from her place in the cell she leaves to her place in the next; the first leg starts with the
                // run in to her place in Tollmoor.
                Vector3 a = c0 + RaceSide(c1 - c0) * RaceLateral(i, e.Leg);
                Vector3 b = c1 + RaceSide(c1 - c0) * RaceLateral(i, e.Leg);
                var route = _arkRace.RouteOf(i, e.Leg);
                LayHoops(route, a, b, _raceCourse[i], Outward(i, e.Leg));
                // Out of her berth, wide down her lane through the hoops, and in to her berth in the next cell.
                Vector3 from = RaceBerth(i, e.Leg), to = RaceBerth(i, e.Leg + 1);
                RaiseRings(i, _raceCourse[i], from, to);
                _raceCourse[i].Add(to);
                if (e.Leg == 0) _raceCourse[i].Insert(0, from);
                _raceNext[i] = 0;
                if (!_following) SpillRaceCrystals(i, _raceCourse[i], e.Leg);
                _raceKaijuBit[i] = false;
                _raceNextBite[i] = Time.time + BitePeriod(route) * Random.Range(0.5f, 1f);
            }
            var course = _raceCourse[i];
            if (_raceNext[i] >= course.Count) return;
            // Its berth in the next cell moves with the cell once the corridor has stood it.
            Vector3 c0n = RaceBerth(i, e.Leg);
            course[^1] = RaceBerth(i, e.Leg + 1);

            Vector3 at = ark.Position;
            int n = _raceNext[i];
            if (n < course.Count - 1)
            {
                Vector3 from = n == 0 ? c0n : course[n - 1];
                if (PassedHoop(at, course[n], from, course[n + 1]))
                {
                    // The first leg's course opens with the run in to her place in Tollmoor, before the hoops.
                    int hoop = e.Leg == 0 ? n - 1 : n;
                    if (hoop >= 0) ThreadedHoop(i, hoop);
                    _raceNext[i] = ++n;
                }
            }
            else if ((at - course[n]).sqrMagnitude <= _def.RaceArriveRadius * _def.RaceArriveRadius)
            {
                ArriveRaceArk(i, e.Leg + 1);
                return;
            }
            float v = RaceSpeedFor(i, pace);
            // On to her berth she slows and stops inside the cell; between hoops she runs flat out.
            if (n == course.Count - 1) ark.SetSpeedProfile(Mathf.Min(v, _def.RaceBerthSpeed), v, _def.RaceBerthSlow);
            else ark.SetSpeedProfile(v, v, 0f);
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
            StrikeRings(i);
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
            if (i != _raceYou) RaceCall(i, TemplateText.Fill(Lines.RaceCallOut, "ark", ArkName(i)), threat: false);
            VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Threat,
                TemplateText.Fill(Lines.ToastRaceArkOut, "ark", ArkName(i).ToUpperInvariant()),
                TemplateText.Fill(Lines.ToastRaceArkOutSub, "line", Mathf.RoundToInt(_arkRace.Plan.OutLine * 100f).ToString()));
        }

        void BankOpened(int first)
        {
            _raceInToasted[first] = true;
            if (Lines == null) return;
            if (first != _raceYou) RaceCall(first, TemplateText.Fill(Lines.RaceCallIn, "ark", ArkName(first)), threat: true);
            VoyageToasts.Show(_sea, first == _raceYou ? ArkwayVoyageHud.Mood.Good : ArkwayVoyageHud.Mood.Threat,
                Lines.ToastRaceBank, TemplateText.Fill(Lines.ToastRaceBankSub, "ark", ArkName(first)));
        }

        void ArkIn(int i)
        {
            if (_raceInToasted[i] || Lines == null) return;
            _raceInToasted[i] = true;
            if (i != _raceYou) RaceCall(i, TemplateText.Fill(Lines.RaceCallIn, "ark", ArkName(i)), threat: false);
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
            _ownLegDone = Mathf.Max(_ownLegDone, cell - 1);
            _ownHoopLeg = -1;
            _ownHoops.Clear();
            StrikeRings(_raceYou);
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
                    RaceFinishCard();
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
                Done = RaceOwnHold(),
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
            AddRaceArks(board, standings);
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
            ReleaseRaceVessels();
            ClearRaceCrews();
            ClearRaceFeel();
            ClearRaceSquads();
            QuietSceneShards(false);
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                foreach (var ring in _raceRingsOf[i])
                    if (ring) Destroy(ring.gameObject);
                _raceRingsOf[i].Clear();
                if (i == _raceYou && _raceArks[i] && _raceArks[i].TryGetComponent(out ArkStrikes strikes)) Destroy(strikes);
                if (i != _raceYou && _raceArks[i]) _raceArks[i].RetireAsync(this.GetCancellationTokenOnDestroy()).Forget();
                _raceArks[i] = null;
                _raceLeg[i] = -1;
                _raceCourse[i].Clear();
                _raceNext[i] = 0;
                _raceKaijuBit[i] = false;
                _raceWalled[i] = false;
                _raceOutToasted[i] = false;
                _raceInToasted[i] = false;
            }
            if (_sea) _sea.SteerVia = null;
            if (_raceHelmSaved is { } helm && Ark) Ark.Helm.Use(helm);
            _raceHelmSaved = null;
            System.Array.Clear(_raceSurgeUntil, 0, _raceSurgeUntil.Length);
            _ownHoops.Clear();
            _ownHoopLeg = -1;
            _ownHoopNext = 0;
            _ownLegDone = -1;
            _racePlates.Clear();
            _raceHookOrder = false;
            _raceHullWarned = false;
            _raceCountShown = -1;
            _arkRace = null;
            _arkRaceJob = null;
        }

        // ── The objective box, the race plate and the pause chart ────────────

        /// <summary>Ark <paramref name="i"/> as the race plate and the pause chart show it.</summary>
        VoyageRaceArkFix RaceFix(int i, VoyageJob job)
        {
            var e = _arkRace.Arks[i];
            string name = ArkName(i);
            if (i == _raceYou && Lines != null) name = TemplateText.Fill(Lines.RaceBoardYou, "ark", name);
            return new VoyageRaceArkFix
            {
                Name = name,
                Color = ToyFactory.DomainAccentColor(ToyFactory.Theme(_context), e.Domain),
                You = i == _raceYou,
                Out = e.Out,
                Finished = e.Finished,
                Hull = i == _raceYou && Ark ? Ark.HealthFraction : e.Hull,
                Hold = i == _raceYou ? RaceOwnHold() : e.Hold,
                Where = RaceWhere(i, job),
                Progress = RaceProgress(i),
                Route = RaceRouteWord(i),
                People = _racePeople[i],
            };
        }

        string RaceWhere(int i, VoyageJob job)
        {
            if (Lines == null) return string.Empty;
            var e = _arkRace.Arks[i];
            if (e.Out) return Lines.RaceBoardOut;
            if (!_arkRace.Moving && !e.Finished) return Lines.RaceBoardHeld;
            if (e.Finished) return TemplateText.Fill(Lines.RaceBoardIn, "place", PlaceName(job?.To));
            if (e.StopLeft > 0f)
                return TemplateText.Fill(Lines.RaceBoardStop, "place", Lines.RaceCellStop, "time", VoyageHudColors.Clock(e.StopLeft));
            if (e.Anchored) return TemplateText.Fill(Lines.RaceBoardAnchored, "place", Lines.RaceCellChoice);
            if (RaceRunningIn(i)) return TemplateText.Fill(Lines.RaceBoardRunIn, "place", PlaceName(_def ? _def.RaceStart : null));
            return TemplateText.Fill(Lines.RaceBoardLeg, "leg", Mathf.Clamp(e.Leg + 1, 1, ArkRaceRoutes.Legs).ToString(),
                "route", RouteName(_arkRace.RouteOf(i, Mathf.Min(e.Leg, ArkRaceRoutes.Legs - 1))));
        }

        /// <summary>Still sailing in to Tollmoor, before the first leg's hoops.</summary>
        bool RaceRunningIn(int i)
        {
            if (_arkRace.Arks[i].Leg != 0) return false;
            if (i == _raceYou) return LegCell(out _) - 1 <= 0;
            return _raceLeg[i] == 0 && _raceNext[i] == 0 && _raceCourse[i].Count > ArkRaceRoutes.HoopsPerLeg + 1;
        }

        /// <summary>How far along the course Ark <paramref name="i"/> is, as the course fix measures the squad's own: the
        /// cell it is bound for and how near its core.</summary>
        float RaceProgress(int i)
        {
            const int cells = ArkRaceRoutes.Legs + 1;
            if (i == _raceYou) return TryGetCourseFix(out var fix) ? fix.Progress : 0f;
            var e = _arkRace.Arks[i];
            var ark = _raceArks[i];
            if (e.Finished) return 1f;
            int target = e.Out || e.StopLeft > 0f || e.Anchored ? e.Cell
                : !_arkRace.Moving || RaceRunningIn(i) ? 0 : Mathf.Min(e.Leg + 1, ArkRaceRoutes.Legs);
            float within = 1f;
            if (ark && _arkCfg != null)
            {
                float spacing = CellConveyor.CellSpacingFor(CellConveyor.MembraneRadiusFloor, Mathf.Max(1f, _arkCfg.CellScale),
                    _arkCfg.CellGap);
                Vector3 c = RaceCentre(target);
                Vector3 along = target < ArkRaceRoutes.Legs ? RaceCentre(target + 1) - c : c - RaceCentre(target - 1);
                Vector3 lane = c + RaceSide(along) * RaceLateral(i, Mathf.Max(0, target - 1));
                within = 1f - Mathf.Clamp01(Vector3.Distance(ark.Position, lane) / Mathf.Max(1f, spacing));
            }
            return VoyageCourseFix.ProgressOf(target + 1, cells, within);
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
            {
                if (standings[k].Index == _raceYou) objective.RacePlace = k + 1;
                if (k < _raceFixes.Length) _raceFixes[k] = RaceFix(standings[k].Index, job);
            }
            objective.RaceStandings = _raceFixes;
            FillRaceStrip(ref objective);
            FillRaceFeel(ref objective);
            FillRaceSquads(ref objective);
            var e = _arkRace.Arks[_raceYou];
            string hold = RaceOwnHold().ToString();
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
