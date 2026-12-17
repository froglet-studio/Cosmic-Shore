using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The other two Arks' crews (Shombith, 2026-12-03: "we need vessels for sure ... use the two selected squads we chose
    /// earlier (sparrow, squirrel and dolphin - thresher, swordfish, tigermoth). They should collect crystals and bank the AI
    /// should not get it automatically"). Each rival Ark flies a real AI squad (<see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceCrew"/>)
    /// with the voyage AI (<see cref="ArkEscortPilot"/> and the hull's own pilot), hosted by its own Ark through a
    /// <see cref="RaceCrewHost"/>. Its crystals are carried in its own tally and count for its Ark only once a vessel banks
    /// them beside her; nothing is credited any other way. Loose crystals are spilled along each rival lane every leg
    /// (the squad's own route has its thicket, predators and kaiju). Hosted on the server; a party friend sees the crews
    /// as networked vessels, and its race reads the rival Arks' holds and the crews' takes from the host's tally course
    /// (<see cref="SendRaceCrews"/>).
    /// </summary>
    public sealed partial class VoyageRun
    {
        /// <summary>One rival Ark as her crew's escort host: her hull, the race cell she is in, and her own context, so the
        /// escort roles guard her and the hull's pilot hunts the crystals of the cell she sails through.</summary>
        sealed class RaceCrewHost : IArkEscortHost
        {
            readonly VoyageRun _run;
            readonly int _ark;

            public RaceCrewHost(VoyageRun run, int ark)
            {
                _run = run;
                _ark = ark;
                Context = new ArkEscortContext(this);
            }

            public bool IsActive => _run.IsActive && _run.ArkRaceOn;
            public Ark Ark => _run._raceArks[_ark];
            public Cell CurrentCell => _run.RaceCellOf(_ark);
            public float HullHalfLength => _run.HullHalfLength;
            public ArkEscortContext Context { get; }
            public int CountThreats(Vector3 at, float radius, List<Fauna> into) => CountThreatsIn(CurrentCell, Ark, at, radius, into);
            public bool IsPacified(Cell cell) => false;
            public float PacifyMinVolume => 0f;
        }

        readonly List<IVessel>[] _raceCrews = { new(), new(), new() };
        readonly RaceCrewHost[] _raceCrewHosts = new RaceCrewHost[ArkRaceRoutes.Arks];
        readonly VoyageRaidTally[] _raceCrewTally = { new(), new(), new() };
        readonly Cell[] _raceCrewCell = new Cell[ArkRaceRoutes.Arks];
        float _raceCrewCheckAt;
        // A party friend's view of the host's crews (they fly only on the host): each rival Ark's banked hold (-1 not heard
        // yet) and every crew vessel's take with its Ark.
        readonly int[] _raceHostHold = { -1, -1, -1 };
        readonly List<(int ark, VoyageRaidTally.Seat seat, bool person)> _raceHostCrew = new();

        /// <summary>The race cell Ark <paramref name="i"/> is in or sailing for: the nearer of the cell she last reached and
        /// the next one.</summary>
        Cell RaceCellOf(int i)
        {
            if (_arkRace == null) return null;
            var ark = _raceArks[i];
            int at = Mathf.Clamp(_arkRace.Arks[i].Cell, 0, VoyageArkRace.FinishCell);
            _raceCells.TryGetValue(at, out var here);
            if (at >= VoyageArkRace.FinishCell || !ark) return here ? here : null;
            _raceCells.TryGetValue(at + 1, out var next);
            if (!here) return next ? next : null;
            if (!next) return here;
            return (ark.Position - here.transform.position).sqrMagnitude <= (ark.Position - next.transform.position).sqrMagnitude
                ? here : next;
        }

        /// <summary>Rival Ark <paramref name="i"/>'s crew, released beside her once her hull is laid (the server only).</summary>
        void LaunchRaceCrew(int i, Ark rival)
        {
            if (!_def || !rival || _following || i == _raceYou) return;
            var swapper = _context?.VesselInitializer;
            if (!swapper || NetworkManager.Singleton == null || !NetworkManager.Singleton.IsServer) return;
            int rivalIndex = i < _raceYou ? i : i - 1;
            var crew = _def.RaceCrew(rivalIndex);
            if (crew == null) return;
            _raceCrewHosts[i] ??= new RaceCrewHost(this, i);
            var domain = _arkRace.Arks[i].Domain;
            var prefabs = swapper.VesselPrefabContainer;
            // The people who race for her fly her first seats themselves: the AI takes only the seats nobody holds.
            int seats = Mathf.Max(0, crew.Length - _racePeople[i]);
            for (int seat = 0; seat < seats; seat++)
            {
                var type = crew[seat];
                if (!VesselRequirement.IsConcrete(type)) continue;
                if (prefabs && !prefabs.TryGetShipPrefab(type, out _, reportMissing: false))
                {
                    CSDebug.LogWarning($"[Voyage] The {domain} Ark's crew names {type}, which has no vessel prefab - that seat sails empty.");
                    continue;
                }
                int seated = seat;
                var pose = CrewSlot(rival, seat);
                swapper.RequestSpawnAiCompanion(type, domain, pose, vessel =>
                {
                    if (!_active || _arkRace == null || _raceArks[i] != rival) { swapper.DespawnAiCompanion(vessel); return; }
                    _raceCrews[i].Add(vessel);
                    ArmRaceCrew(i, vessel, seated);
                    // Held at the line with everyone else until GO; its AI flies again at GO whatever it read while held.
                    if (_arkRace.State is VoyageArkRace.Phase.Held or VoyageArkRace.Phase.Countdown)
                        HoldRaceVessel(vessel.VesselStatus, aiAfter: true);
                    else if (vessel.VesselStatus is { AutoPilotEnabled: false }) vessel.ToggleAIPilot(true);
                });
            }
        }

        /// <summary>Seat <paramref name="seat"/>'s place beside a rival Ark: abeam of her, clear of her hull.</summary>
        Pose CrewSlot(Ark ark, int seat)
        {
            float abeam = Mathf.Max(WingmateAbeam * 2f, HullHalfLength + EscortGeneRegistry.ArkLaneMargin + 60f);
            float side = seat % 2 == 0 ? -1f : 1f;
            var at = ark.Position + ark.transform.right * (side * abeam) - ark.Forward * (WingmateAbeam * (1 + seat));
            return new Pose(at, Quaternion.LookRotation(ark.Forward, Vector3.up));
        }

        void ArmRaceCrew(int i, IVessel vessel, int seat)
        {
            if (vessel?.VesselStatus is not Component c || !c) return;
            var pilot = c.GetComponent<ArkEscortPilot>();
            if (!pilot) pilot = c.gameObject.AddComponent<ArkEscortPilot>();
            pilot.SeatElement = Element.None;
            pilot.Arm(_raceCrewHosts[i], seat);
            pilot.Errand = p => CrewErrand(i, p);
            pilot.GoalOf = CrewHuntGoal;
            pilot.DutyOf = p => CrewHunting(i, p, out _) || CrewRaidingArk(i, p, out _) || CrewGuarding(i, p, out _)
                ? VoyageDuty.Hunt : VoyageDuty.Role;
        }

        /// <summary>A rival crew's errand: bank what it carries at its own Ark, else hunt crystals.</summary>
        ArkEscortErrand CrewErrand(int i, ArkEscortPilot pilot)
        {
            if (!pilot || !ArkRaceOn || !_def) return ArkEscortErrand.None;
            var name = pilot.Status?.PlayerName;
            if (string.IsNullOrEmpty(name)) return ArkEscortErrand.None;
            int carried = _raceCrewTally[i].CarriedBy(name);
            int bankAt = Mathf.Max(1, _def.WingmateBankAt);
            if (carried >= bankAt || carried > 0 && _arkRace.Safe(i)) return ArkEscortErrand.Bank;
            // A raider goes for the squad's pilots when one comes near (Shombith, 2026-12-07: "the AI ... are not attacking
            // my vessel"): it flies at them and its kit takes their petals (PvP is petals only).
            if (CrewHunting(i, pilot, out _) || CrewRaidingArk(i, pilot, out _) || CrewGuarding(i, pilot, out _))
                return ArkEscortErrand.Goal;
            return ArkEscortErrand.Seek;
        }

        /// <summary>
        /// Show every strike on <paramref name="ark"/>'s hull (Shombith's pick A, 2026-12-07, plan page "Hits on an Ark you
        /// can see"): shields crack a tier per hit, a flash and a flinch on the Ark, the strike sound (<see cref="ArkStrikes"/>).
        /// </summary>
        void ShowRaceStrikes(Ark ark)
        {
            if (!ark || !_def) return;
            ArkStrikes.Arm(ark, _def.RaceStrikeCracks, _def.RaceStrikeFlinch, _def.RaceStrikeLight,
                _def.RaceStrikeLightRange, _def.RaceStrikeLightSeconds, _def.RaceStrikeSound);
        }

        /// <summary>
        /// Is rival crew vessel <paramref name="pilot"/> one of its crew's Ark raiders (the first
        /// <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceCrewArkRaiders"/> seats), with none of the squad's pilots
        /// near it and the squad's Ark's hull within <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceCrewHuntRange"/>,
        /// out of the stops? <paramref name="at"/> is the point of the hull it flies at: the near side of the squad's Ark.
        /// </summary>
        bool CrewRaidingArk(int i, ArkEscortPilot pilot, out Vector3 at)
        {
            at = default;
            if (!pilot || !_def || _arkRace == null || !ArkRaceOn || _arkRace.State != VoyageArkRace.Phase.Racing) return false;
            if (pilot.Seat >= _def.RaceCrewArkRaiders || _arkRace.Safe(i) || _arkRace.Safe(_raceYou)) return false;
            var ark = _raceArks[_raceYou];
            if (!ark || ark.IsHullLost) return false;
            Vector3 from = pilot.transform.position;
            Vector3 off = from - ark.Position;
            float hull = Mathf.Max(30f, HullHalfLength);
            if (off.magnitude - hull > _def.RaceCrewHuntRange) return false;
            // Aim just inside the hull's surface on the raider's side, so its guns and blades meet the plates.
            at = ark.Position + (off.sqrMagnitude > 1e-4f ? off.normalized : ark.transform.right) * (hull * 0.9f);
            return true;
        }

        /// <summary>
        /// Is rival crew vessel <paramref name="pilot"/> one of its crew's raiders (the first
        /// <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceCrewHunters"/> seats) with a human pilot of the squad within
        /// <see cref="ScriptableObjects.VoyageToyDefinitionSO.RaceCrewHuntRange"/> of it, out of the stops where the race is
        /// safe? <paramref name="prey"/> is the nearest such pilot.
        /// </summary>
        bool CrewHunting(int i, ArkEscortPilot pilot, out IVesselStatus prey)
        {
            prey = null;
            if (!pilot || !_def || _arkRace == null || !ArkRaceOn || _arkRace.State != VoyageArkRace.Phase.Racing) return false;
            if (pilot.Seat >= _def.RaceCrewHunters || _arkRace.Safe(i) || _arkRace.Safe(_raceYou)) return false;
            Vector3 at = pilot.transform.position;
            float best = _def.RaceCrewHuntRange * _def.RaceCrewHuntRange;
            Nearer(LocalVessel(), at, ref best, ref prey);
            foreach (var (status, _) in OtherHumans()) Nearer(status, at, ref best, ref prey);
            return prey != null;
        }

        static void Nearer(IVesselStatus s, Vector3 at, ref float best, ref IVesselStatus pick)
        {
            if (s == null || !s.Transform) return;
            float d = (s.Transform.position - at).sqrMagnitude;
            if (d >= best) return;
            best = d;
            pick = s;
        }

        /// <summary>Where a hunting raider flies: at its prey, led along her course (the duties' hunt lead), else at the squad's
        /// Ark's hull (<see cref="CrewRaidingArk"/>).</summary>
        Vector3 CrewHuntGoal(ArkEscortPilot pilot)
        {
            Vector3 here = pilot ? pilot.transform.position : Vector3.zero;
            int i = pilot && pilot.Status != null ? RaceCrewOf(pilot.Status.PlayerName) : -1;
            if (i < 0) return here;
            if (CrewHunting(i, pilot, out var prey))
                return prey.Transform.position + prey.Course * (prey.Speed * EscortGeneRegistry.DutyHuntLead);
            if (CrewRaidingArk(i, pilot, out var plate)) return plate;
            return CrewGuarding(i, pilot, out var intruder)
                ? intruder.Transform.position + intruder.Course * (intruder.Speed * EscortGeneRegistry.DutyHuntLead)
                : here;
        }

        /// <summary>A crystal one of the rival crews picked up: carried in its Ark's tally until banked. True when it was
        /// a rival's (the squad's tally does not count it).</summary>
        bool RaceCrewCrystal(string playerName, Element element)
        {
            int i = RaceCrewOf(playerName);
            if (i < 0) return false;
            if (_arkRace != null && !_arkRace.Arks[i].Out && ArkRaceOn && _raceCrewTally[i].Carry(playerName, element))
                _tallyDirty = true;
            return true;
        }

        /// <summary>The rival Ark whose crew <paramref name="playerName"/> flies in, or -1.</summary>
        int RaceCrewOf(string playerName)
        {
            if (string.IsNullOrEmpty(playerName)) return -1;
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
                foreach (var v in _raceCrews[i])
                    if (Alive(v) is { } s && s.PlayerName == playerName) return i;
            return -1;
        }

        /// <summary>Every frame of the race: the crews' contexts, the cell each hunts in, and (a few times a second) their
        /// banking at their own Ark and the leash that brings a stray back beside her.</summary>
        void TickRaceCrews()
        {
            if (_following)
            {
                // A friend's rival Arks bank what the host's crews bank.
                for (int i = 0; i < ArkRaceRoutes.Arks; i++)
                    if (i != _raceYou && _raceHostHold[i] >= 0 && !_arkRace.Arks[i].Out) _arkRace.SetHold(i, _raceHostHold[i]);
                return;
            }
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                if (i == _raceYou || _raceCrews[i].Count == 0) continue;
                _raceCrewHosts[i]?.Context.Tick();
                var cell = RaceCellOf(i);
                if (cell == _raceCrewCell[i] || !cell) continue;
                _raceCrewCell[i] = cell;
                foreach (var v in _raceCrews[i])
                    if (Alive(v) is Component c && c && c.TryGetComponent(out ArkEscortPilot pilot)) pilot.OnLegChanged(cell);
            }
            if (Time.unscaledTime < _raceCrewCheckAt || !_def) return;
            _raceCrewCheckAt = Time.unscaledTime + BankCheckSeconds;
            float bank = _def.RaidBankRadius, leash = _def.RaceCrewLeash;
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                var ark = _raceArks[i];
                if (i == _raceYou || !ark) continue;
                var crew = _raceCrews[i];
                for (int k = crew.Count - 1; k >= 0; k--)
                {
                    var status = Alive(crew[k]);
                    if (status == null || !status.Transform) { crew.RemoveAt(k); continue; }
                    float d2 = (status.Transform.position - ark.Position).sqrMagnitude;
                    if (d2 <= bank * bank && _raceCrewTally[i].Bank(status.PlayerName) > 0 && !_arkRace.Arks[i].Out)
                    {
                        _arkRace.SetHold(i, _raceCrewTally[i].Total);
                        _tallyDirty = true;
                    }
                    if (d2 > leash * leash && _arkRace.State != VoyageArkRace.Phase.Held) crew[k].SetPose(CrewSlot(ark, k));
                }
            }
        }

        /// <summary>Loose crystals along a rival Ark's lane for the leg she starts, for her crew to pick up (anyone may).</summary>
        void SpillRaceCrystals(int i, List<Vector3> course, int leg)
        {
            if (!_def || _def.RaceCrewCrystals <= 0 || course.Count == 0 || i == _raceYou) return;
            var rng = new System.Random(VoyageRules.Hash(_state.Day, _arkRaceJob?.VoyageId ?? string.Empty, "crew" + i + "-" + leg));
            SpillAlong(course, _def.RaceCrewCrystals, rng);
        }

        /// <summary><paramref name="count"/> loose crystals strewn along a lane: in clusters at each of its points and halfway
        /// between each two, so there is something to pick up the whole way and not only at the hoops (Shombith,
        /// 2026-12-07: "I reached the last point and I did not find any elements whatsoever").</summary>
        void SpillAlong(List<Vector3> points, int count, System.Random rng)
        {
            if (count <= 0 || points == null || points.Count == 0) return;
            int clusters = points.Count * 2 - 1;
            int per = Mathf.Max(1, count / clusters);
            int left = count;
            for (int k = 0; k < points.Count && left > 0; k++)
            {
                int n = Mathf.Min(left, per);
                SpillLoose(_root, points[k], n, HoopRadius * 2f, rng, RaceSeekable(points[k]));
                left -= n;
                if (k + 1 >= points.Count || left <= 0) continue;
                Vector3 mid = (points[k] + points[k + 1]) * 0.5f;
                n = Mathf.Min(left, k + 2 >= points.Count ? left : per);
                SpillLoose(_root, mid, n, HoopRadius * 2.5f, rng, RaceSeekable(mid));
                left -= n;
            }
        }

        /// <summary>The crystals of the race cell nearest <paramref name="at"/>: a crystal spilled on a lane joins them, so
        /// the AI pilots hunting in that cell (the crews, the squad's wingmates) go after it. Loose crystals were never in a
        /// cell's list, so no AI ever went for one.</summary>
        CellRuntimeDataSO RaceSeekable(Vector3 at)
        {
            Cell best = null;
            float bestD = float.MaxValue;
            foreach (var cell in _raceCells.Values)
            {
                if (!cell) continue;
                float d = (cell.transform.position - at).sqrMagnitude;
                if (d >= bestD) continue;
                bestD = d;
                best = cell;
            }
            return best ? best.RuntimeData : null;
        }

        /// <summary>The scoreboard's rows for rival Ark <paramref name="i"/>: each vessel and what it banked.</summary>
        void AddRaceCrewRows(int i, List<VoyageScoreboard.RaceSeat> into)
        {
            if (_following)
            {
                string me = LocalVessel()?.PlayerName;
                foreach (var (ark, s, person) in _raceHostCrew)
                    if (ark == i && s != null)
                        into.Add(new VoyageScoreboard.RaceSeat
                        {
                            Vessel = (VesselClassType)s.Vessel,
                            Who = !person ? VoyageScoreboard.RaceSeatKind.Ai
                                : s.PlayerName == me ? VoyageScoreboard.RaceSeatKind.You : VoyageScoreboard.RaceSeatKind.Friend,
                            Name = person ? s.PlayerName : string.Empty,
                            Crystals = s.Total + s.CarriedTotal,
                        });
                return;
            }
            var named = new HashSet<string>();
            foreach (var v in _raceCrews[i])
            {
                var status = Alive(v);
                if (status == null || string.IsNullOrEmpty(status.PlayerName) || !named.Add(status.PlayerName)) continue;
                var seat = _raceCrewTally[i].SeatOf(status.PlayerName);
                into.Add(new VoyageScoreboard.RaceSeat
                {
                    Vessel = status.VesselType,
                    Who = VoyageScoreboard.RaceSeatKind.Ai,
                    Crystals = (seat?.Total ?? 0) + (seat?.CarriedTotal ?? 0),
                });
            }
            // The people of another squad who race for her (their banked crystals, reported to the host).
            foreach (var seat in _raceCrewTally[i].Seats)
                if (seat != null && !named.Contains(seat.PlayerName) && _raceSquadPeople.Contains(seat.PlayerName))
                    into.Add(new VoyageScoreboard.RaceSeat
                    {
                        Vessel = (VesselClassType)seat.Vessel,
                        Who = VoyageScoreboard.RaceSeatKind.Friend,
                        Name = seat.PlayerName,
                        Crystals = seat.Total + seat.CarriedTotal,
                    });
        }

        /// <summary>The host's course to its party carries the race's holds and every crew vessel's take, since the crews fly
        /// only on the host (Shombith, 2026-12-03: "On a party friend's screen the rival crystal counts stay at 0 ... fix
        /// this").</summary>
        void SendRaceCrews(VoyageCourse course)
        {
            if (_arkRace == null) return;
            for (int i = 0; i < ArkRaceRoutes.Arks; i++) course.RaceHolds.Add(_arkRace.Arks[i].Hold);
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
                foreach (var v in _raceCrews[i])
                {
                    var status = Alive(v);
                    if (status == null || string.IsNullOrEmpty(status.PlayerName)) continue;
                    var copy = new VoyageRaidTally.Seat { PlayerName = status.PlayerName, Vessel = (int)status.VesselType };
                    if (_raceCrewTally[i].SeatOf(status.PlayerName) is { } seat)
                    {
                        if (seat.Crystals != null)
                            System.Array.Copy(seat.Crystals, copy.Crystals, Mathf.Min(seat.Crystals.Length, copy.Crystals.Length));
                        if (seat.Carried != null)
                            System.Array.Copy(seat.Carried, copy.Carried, Mathf.Min(seat.Carried.Length, copy.Carried.Length));
                    }
                    course.RaceCrewTally.Add(copy);
                    course.RaceCrewArk.Add(i);
                    course.RaceCrewPerson.Add(false);
                }
            // The people of the other squads, as the host counts their banked crystals.
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
                foreach (var seat in _raceCrewTally[i].Seats)
                {
                    if (seat == null || !_raceSquadPeople.Contains(seat.PlayerName)) continue;
                    var copy = new VoyageRaidTally.Seat { PlayerName = seat.PlayerName, Vessel = seat.Vessel };
                    System.Array.Copy(seat.Crystals, copy.Crystals, Mathf.Min(seat.Crystals.Length, copy.Crystals.Length));
                    course.RaceCrewTally.Add(copy);
                    course.RaceCrewArk.Add(i);
                    course.RaceCrewPerson.Add(true);
                }
        }

        /// <summary>A party friend hears the host's race holds and crews (<see cref="SendRaceCrews"/>).</summary>
        void TakeRaceCrews(VoyageCourse course)
        {
            if (course.RaceHolds is not { Count: ArkRaceRoutes.Arks }) return;
            for (int i = 0; i < ArkRaceRoutes.Arks; i++) _raceHostHold[i] = course.RaceHolds[i];
            _raceHostCrew.Clear();
            if (course.RaceCrewTally == null || course.RaceCrewArk == null) return;
            for (int k = 0; k < course.RaceCrewTally.Count && k < course.RaceCrewArk.Count; k++)
                _raceHostCrew.Add((course.RaceCrewArk[k], course.RaceCrewTally[k],
                    course.RaceCrewPerson != null && k < course.RaceCrewPerson.Count && course.RaceCrewPerson[k]));
        }

        /// <summary>The crews go with the race: their roles disarmed and their vessels taken off the board.</summary>
        void ClearRaceCrews()
        {
            var swapper = _context?.VesselInitializer;
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                foreach (var v in _raceCrews[i])
                {
                    if (Alive(v) is Component c && c && c.TryGetComponent(out ArkEscortPilot pilot)) pilot.Disarm();
                    if (swapper && v != null) swapper.DespawnAiCompanion(v);
                }
                _raceCrews[i].Clear();
                _raceCrewTally[i].Clear();
                _raceCrewCell[i] = null;
                _raceCrewHosts[i]?.Context.Uninstall();
                _raceCrewHosts[i] = null;
                _raceHostHold[i] = -1;
            }
            _raceHostCrew.Clear();
            _raceSquadPeople.Clear();
        }
    }
}
