using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// One voyage, played (Docs/Voyages/SLICE.md §1, DEPTH.md §10): the squad deployed, the leg the Ark sails to the job
    /// the player picked in the Voyage window, what stands at the stop, and how the voyage ends. The rules are
    /// <see cref="VoyageRules"/> (pure, tested headless); the sea is the Arkway's (<see cref="ArkwayRun"/> with a route);
    /// this class joins the two and owns nothing else.
    ///
    /// <list type="number">
    /// <item><b>Embark.</b> The active squad deploys (<see cref="SquadDeployment"/>): the pilot flies their seat's vessel,
    /// the host releases an AI wingmate for every other seat, each flying its hull's escort role
    /// (<see cref="IArkEscortHost"/>: the Sparrow destroys, the Squirrel cultivates, the Dolphin and Serpent and Scarab
    /// theirs, the rest chase hearts), and every seat starts levelled in its slot's element.</item>
    /// <item><b>The job.</b> Chosen in the app shell, never in the world: the Voyage window draws one card per job on
    /// offer (<see cref="VoyageRules.Board"/>, the seated pilots' first, the crew's after, and the way home) over the
    /// galaxy map, and its Set sail is <see cref="SetSail"/> (Garrett, 2026-10-28: "the jobs should be the different jobs").</item>
    /// <item><b>The leg.</b> The Ark sails the lane's cells, each at the lane's pacing (hardest in the middle), and holds
    /// at the destination's own world, which starts under the other colour where the place is hostile.</item>
    /// <item><b>The stop.</b> A vault field or hoard stands its shells, a wreck spills what it holds, a core, shrine,
    /// nursery or derelict must be held, a port takes the news aboard; rival crews standing there stand their hulls.
    /// The job's work is its verb (<see cref="VoyageRules.WorkDone"/>): what the squad stows, holds, gathers, fells,
    /// lays, razes or watches, counted from what the game already measures. The outcome writes the news the next jobs
    /// are made of, the pilot's chronicle, and the banner sends the player back to the Voyage window to choose one.</item>
    /// <item><b>The end.</b> Leaving freestyle at the stop anchors the squad there, finds still aboard and at stake
    /// (<see cref="VoyageRules.Anchor"/>); the next voyage sets out from it. Docking at home extracts: every find is the
    /// player's (a relic with its authored name), every crystal owed is paid. A fallen Ark loses everything aboard (to the
    /// raiders, who are remembered, or into a wreck that is news at the nearest port). Leaving freestyle mid-leg gives
    /// the voyage up and loses what was found.</item>
    /// </list>
    ///
    /// <para>Friends: each machine runs its own voyage today; the host's course reaching the party is SLICE.md §4
    /// step 5.</para>
    /// </summary>
    public sealed partial class VoyageRun : MonoBehaviour, IArkEscortHost, IArkStatusSource
    {
        const float BannerSeconds = 5f;
        const float LeashCheckSeconds = 2f;
        const float WingmateAbeam = 140f;
        const float WorkCheckSeconds = 0.5f;
        const float ProgressBannerSeconds = 1.5f;
        const float RivalRowSpacing = 70f;

        VoyageToyDefinitionSO _def;
        VoyageContentSO _content;
        ToyContext _context;
        Transform _root;
        System.Action _onEnded;

        ArkwayRun _sea;
        CellConveyor _corridor;
        ArkwayConfig _arkCfg;
        float _baseArkSpeed;
        int _worlds;
        /// <summary>The corridor's worlds by name, in route-index order (<see cref="CellConveyor.TraversalWorlds"/>), so a
        /// job can name the world each cell stands.</summary>
        readonly List<string> _worldNames = new();

        VoyageState _state;
        SavedSquad _squad;
        readonly List<VoyageVault> _vaults = new();
        readonly List<IVessel> _wingmates = new();
        readonly List<IVessel> _rivalVessels = new();
        readonly HashSet<IVesselStatus> _seeded = new();
        readonly List<string> _holdMirror = new();

        VoyageRules.Arrival _arrival;
        int _holdKnown;
        int _stowedHere;
        float _heldFor;
        bool _held;
        int _holdLineSecond = -1;
        int _progressBucket = -1;
        bool _active, _underway, _fallen, _fallTaken, _docked;
        /// <summary>Where this leg's worlds start on the waypoint's route: 0 for a new leg, the world reached for a resumed one.</summary>
        int _waypointBase;
        bool _following;
        VoyageCourse _pendingLeg;
        float _nextLeashCheck;
        float _nextWorkCheck;
        float _nextRivalOpen;

        // The escort's roles guard the Ark on a voyage too (DEPTH.md §10, phase D2): one shared context, a pilot per
        // wingmate, the roles the escort tuned.
        ArkEscortContext _escort;
        readonly List<ArkEscortPilot> _pilots = new();
        Cell _legCell;

        // The depth pass (DEPTH.md §10): the leg's pacing, the stop's hostility, and the verbs' tallies.
        List<float> _profile = new();
        bool _hostileWorld;
        bool _killHooked;
        int _culled, _kills;
        float _observed;
        struct StatMark { public int Crystals, Blocks, Lifeforms; public float Hostile; }
        readonly Dictionary<string, StatMark> _marks = new();

        /// <summary>True from embarking until the voyage ends (docked, fallen or given up).</summary>
        public bool IsActive => _active;

        /// <summary>The job this voyage sails, or null before one is taken.</summary>
        public VoyageJob CurrentJob => _state?.Current;

        /// <summary>The galaxy as this run knows it (null before embarking).</summary>
        public VoyageState State => _state;

        // ── IArkEscortHost: what the escort roles read ───────────────────────

        public Ark Ark => _sea ? _sea.Ark : null;
        public Cell CurrentCell => _corridor ? _corridor.CurrentCell : null;
        /// <summary>Half the Ark's length: its model's when it is drawn as one (the round Ark), else the spindle's.</summary>
        public float HullHalfLength => Ark ? Ark.HalfLengthOr(SpindleHalfLength) : SpindleHalfLength;

        float SpindleHalfLength => _arkCfg != null ? Mathf.Max(30f, _arkCfg.ArkHullLength) * 0.5f : 55f;
        public ArkEscortContext Context => _escort;
        /// <summary>A voyage pacifies nothing: its cultivators lay for the hold, not the escort's claim.</summary>
        public bool IsPacified(Cell cell) => false;
        public float PacifyMinVolume => 0f;

        /// <summary>Live hostile creatures (another domain than the Ark's) within <paramref name="radius"/> of
        /// <paramref name="at"/> in the world the Ark is in, nearest first into <paramref name="into"/> when given.</summary>
        public int CountThreats(Vector3 at, float radius, List<Fauna> into) => CountThreatsIn(CurrentCell, Ark, at, radius, into);

        /// <summary><see cref="CountThreats"/> for any Ark in any cell (a rival Ark's crew counts its own).</summary>
        static int CountThreatsIn(Cell cell, Ark ark, Vector3 at, float radius, List<Fauna> into)
        {
            into?.Clear();
            if (!ark || !cell) return 0;
            int n = 0;
            float r2 = radius * radius;
            var fauna = cell.LiveFauna;
            for (int i = 0; i < fauna.Count; i++)
            {
                var f = fauna[i];
                if (!f || f.Domain == ark.Domain || !f.IsAlivePrey) continue;
                if ((f.transform.position - at).sqrMagnitude > r2) continue;
                n++;
                into?.Add(f);
            }
            if (into is { Count: > 1 })
                into.Sort((a, b) => (a.transform.position - at).sqrMagnitude.CompareTo((b.transform.position - at).sqrMagnitude));
            return n;
        }

        public void Configure(VoyageToyDefinitionSO definition, ToyContext context, Transform toyboxRoot,
            System.Action onEnded)
        {
            _def = definition;
            _context = context;
            _root = toyboxRoot;
            _onEnded = onEnded;
            _content = definition ? definition.Content : VoyageContentSO.Load();
        }

        VoyageContent Content => _content ? _content.Content : null;
        VoyageLines Lines => _content ? _content.Lines : null;

        // ── Embark ───────────────────────────────────────────────────────────

        /// <summary>Deploy the squad and sail for <paramref name="job"/> (picked in the Voyage window from
        /// <see cref="VoyageHarbour.Board"/>).</summary>
        public void SetSail(IVesselStatus local, VoyageJob job, SavedSquad squad = null)
        {
            if (job == null || _active && _following) return;
            bool embarked = !_active;
            if (!_active) Embark(local, following: false, squad);
            if (!_active || TakeJob(job) || !embarked) return;
            // Nothing sailed: an embark with no leg is no voyage. Ending it here lets the voyage scene see that and go back
            // to the menu, instead of believing a voyage is out and holding its loading screen over an empty sea.
            CSDebug.LogWarning($"[Voyage] '{job.Title}' ({job.From} to {job.To}) could not set sail - the voyage ends.");
            Finish();
        }

        void Embark(IVesselStatus local, bool following, SavedSquad squad = null, VoyageCourse course = null)
        {
            if (_active || local?.Transform == null) return;
            if (!_def || Content == null)
            {
                CSDebug.LogWarning("[Voyage] No voyage content (Resources/Voyages/VoyageContent) - the voyage cannot set out.");
                return;
            }

            var domain = LiveDomain(_context);
            // A friend sails the seat they picked in the host's lobby (VoyageSeatRecord.PartyKey), else their active squad,
            // moved into the seat the host gave them (Docs/Voyages/PARTY.md §1).
            _squad = squad ?? (following ? VoyageSeatRecord.Get(VoyageSeatRecord.PartyKey) : null) ?? ActiveSquad(_context);
            if (following) _squad = VoyageRules.WithSeat(_squad, SeatIn(course));
            _state = LoadOrBegin(Content, domain);
            _following = following;
            _pendingLeg = null;
            SaveState();

            _active = true;
            _underway = _fallen = _fallTaken = _docked = _stickHanded = false;
            _seeded.Clear();
            _seatSwaps.Clear();
            _voyageRaid.Clear();
            EnsureSea();
            // The escort's roles, at their defaults (an escort sim's overrides never leak into a voyage).
            EscortGeneRegistry.ResetAll();
            _escort ??= new ArkEscortContext(this);
            _escort.Install();
            _legCell = null;
            _arkCfg = _def.BuildArkConfig(_content);
            _baseArkSpeed = _arkCfg.ArkSpeed;
            _sea.Configure(_arkCfg, _context, _context?.Container, _corridor, OnSeaEnded);
            _worlds = CountWorlds(local.Transform.position);
            BeginParty(course);

            Deploy(local, domain);
            VoyageObjective.Source = this;
            PauseMenuAction.Current = this;
            HookScreens(true);
            (_alarms ??= new ArkAlarmToasts(this, () => _sea)).Hook();
            if (!_attackerMarks) _attackerMarks = ArkAttackerMarks.Create(transform, this, () => Ark);
            if (!_plate) _plate = ArkHudPlate.Create(transform, () => Ark);

            ArkFall.Settled -= OnFallSettled;
            ArkFall.Settled += OnFallSettled;
            if (!_killHooked)
            {
                Fauna.Killed += OnFaunaKilled;
                _killHooked = true;
            }

            if (_following)
            {
                Banner(Lines.Following);
                return;
            }
            VoyageCourseLink.Send(Course(VoyageCourseKind.Embark));
        }

        // ── Friends: following the host's course (SLICE.md §4 step 5) ────────

        /// <summary>
        /// The host's course reached this machine. A friend deploys their own seat and sails each leg the host takes,
        /// with their own Ark, fauna and finds; the board and the news are the host's. A friend already on a voyage of
        /// their own keeps it.
        /// </summary>
        public void Follow(VoyageCourse course)
        {
            if (course == null || _active && !_following) return;
            switch (course.Kind)
            {
                case VoyageCourseKind.Embark:
                    if (!_active) Embark(LocalVessel(), following: true, course: course);
                    break;
                case VoyageCourseKind.Leg:
                    if (!_active) Embark(LocalVessel(), following: true, course: course);
                    if (!_active) return;
                    // Still sailing the last leg: the host has moved on (it reached its stop, or took "Complete and set
                    // sail"), so this leg ends where the friend's Ark is too. RouteEnded shows the stop and sails the
                    // pending leg, as on the host; otherwise the friend would trail by every remaining anchor window.
                    if (_sea.IsRunning && !_sea.IsHoldingAtRouteEnd)
                    {
                        _pendingLeg = course;
                        if (course.LegSerial > _legSerial) _sea.EndRouteHere();
                    }
                    else SailLeg(course);
                    break;
                case VoyageCourseKind.Tally:
                    TakeHostTally(course);
                    break;
                case VoyageCourseKind.End:
                    EndWithHost(course);
                    break;
            }
        }

        void SailLeg(VoyageCourse course)
        {
            var local = LocalVessel();
            if (local == null || course.State == null || course.Job == null || course.Route is not { Count: > 0 }) return;
            if (_state.Current != null && !_state.AtSea)
                Resolve(VoyageRules.WorkDone(_state.Current, Tally()) ? JobOutcome.Succeeded : JobOutcome.Failed);

            // The galaxy is the host's; what this machine found and is owed stays its own.
            var aboard = _state.Aboard;
            var owed = _state.Owed;
            _state = course.State;
            _state.Normalize();
            _state.Aboard = aboard ?? new List<string>();
            _state.Owed = owed ?? new List<int>();

            ClearStop();
            CloseStopBoard();
            _legSerial = course.LegSerial;
            PrepareLeg(course.Job);
            ArmIntro(course.Job, firstLeg: !_sea.IsRunning);
            if (_sea.IsRunning) _sea.ContinueRoute(course.Route);
            else
            {
                PlaceCorridor(local, course);
                _sea.SetRoute(course.Route);
                _sea.Begin(local);
            }
            // The same opening as the host's: a Crystal Run and the way home with their toast, other work its banner.
            if (course.Job.CountsUnderway || course.Job.IsReturn) ToastSetOff(course.Job);
            else Banner(Line(Lines.Depart, course.Job.To));
        }

        void SaveState()
        {
            // A friend's galaxy is their own: the host's, followed, is never written over it.
            if (_following || _state == null) return;
            _state.SavedAtMs = UniqueId.NowMs();
            VoyageStore.Save(_state);
        }

        /// <summary>The squad that sails: the player's active squad, else the one a party launch named, else the starter
        /// squad (Shombith, 2026-11-16): a player with no squad is given one, saved into their squad book so the Ark's
        /// Squads tab shows the same three pilots the board's jobs come from.</summary>
        public static SavedSquad ActiveSquad(ToyContext context) => ActiveSquad(context?.GameData);

        /// <inheritdoc cref="ActiveSquad(ToyContext)"/>
        public static SavedSquad ActiveSquad(GameDataSO gameData)
        {
            var repo = UGSDataService.Instance?.SquadRepo;
            var book = repo?.Data?.Book;
            var active = book?.GetActive();
            // The squad the Voyage window shows and edits is the book's active one, so that is the one that sails (a seat's
            // vessel picked there is the one flown). The Ark's Take into makes its squad active too, and holds only a COPY
            // (SquadLaunchIntent) that a later seat change does not reach, so the intent is read only with no book.
            if (active != null) return active;
            if (SquadLaunchIntent.Squad != null) return SquadLaunchIntent.Squad;

            var starter = StarterSquad(VoyageToyDefinitionSO.Load(), SquadDirectory.LocalPlayerId);
            if (starter == null)
            {
                // No starter authored: the hull the player is flying, in every seat.
                var hull = Alive(gameData ? gameData.LocalPlayer?.Vessel : null)?.VesselType ?? default;
                return new SavedSquad(string.Empty, new SquadSlot(hull, Element.None), new SquadSlot(hull, Element.None),
                    new SquadSlot(hull, Element.None));
            }
            // Before the squad record has loaded the starter sails unsaved; once it has, it is the book's first squad.
            if (book == null) return starter;
            var added = AddStarter(book, starter);
            if (added != null) repo.MarkDirty();
            return added ?? starter;
        }

        /// <summary>The starter squad from <paramref name="settings"/>' three seats, its leader held by
        /// <paramref name="memberId"/> (the local player) and the two rogues on AI; null when none is authored.</summary>
        public static SavedSquad StarterSquad(VoyageToyDefinitionSO settings, string memberId)
        {
            var seats = settings ? settings.StarterSeats : null;
            if (seats == null || seats.Count < SavedSquad.SlotCount) return null;
            var leader = string.IsNullOrEmpty(memberId) ? seats[0] : seats[0].WithMember(memberId, null);
            return new SavedSquad(settings.StarterSquadName, leader, seats[1].WithSeat(SquadSeat.Ai),
                seats[2].WithSeat(SquadSeat.Ai));
        }

        /// <summary>Puts <paramref name="starter"/> into an EMPTY <paramref name="book"/> as its active squad and returns it;
        /// null (and the book untouched) when the book already holds a squad.</summary>
        public static SavedSquad AddStarter(SquadBook book, SavedSquad starter)
        {
            if (book == null || starter == null || book.Squads is { Count: > 0 }) return null;
            var added = book.Add(starter);
            book.TrySetActive(0);
            return added;
        }

        /// <summary>The pilots seated in <paramref name="squad"/>, in seat order: they lead the board. Each is
        /// the crew's unique person in that seat (Docs/Pilots/INVENTORY.md §3.4), whose faction decides the work; a seat whose
        /// person the crew does not hold falls back to its callsign (the authored stand-in).</summary>
        public static List<string> SeatedPilots(SavedSquad squad)
        {
            var pilots = new List<string>();
            if (squad == null) return pilots;
            var catalog = PilotArtifactCatalogSO.Load();
            for (int seat = 0; seat < SavedSquad.SlotCount; seat++)
            {
                var slot = squad.GetSlot(seat);
                var pilot = catalog ? catalog.ResolvePilot(slot, null) : null;
                if (!pilot) continue;
                pilots.Add(PilotLoadoutStore.TryGetPilot(slot.PilotId, out var person) && UniqueId.TemplateOf(person.Id) == pilot.Id
                    ? person.Id
                    : PilotLoadoutStore.TryGetPilot(pilot.Id, out person) ? person.Id : pilot.Id);
            }
            return pilots;
        }

        /// <summary>The saved galaxy, ready to set out from where the last voyage left the Ark, the days away ticked
        /// (DEPTH.md §2); a new galaxy before the first voyage (not saved until one sets out).</summary>
        public static VoyageState LoadOrBegin(VoyageContent content, Domains home)
        {
            var state = VoyageStore.Load();
            if (state == null) return VoyageRules.NewGalaxy(content, home);
            VoyageRules.Resume(state, content, home, UniqueId.NowMs());
            // Every voyage sets out from home (Shombith, 2026-11-25: no saving for now, Set sail restarts the level): a record
            // left at sea (a waypoint, P13) or anchored at a far stop by an earlier build is brought home here.
            if (state.AtSea || !state.IsHome()) VoyageRules.Abandon(state, content);
            return state;
        }

        void Deploy(IVesselStatus local, Domains domain)
        {
            int mySeat = Mathf.Clamp(_squad.MySeat, 0, SavedSquad.SlotCount - 1);
            SquadDeployment.Deploy(_squad, mySeat);


            // The pilot sails in the vessel they are flying: no swap to the seat's hull on deploy (a swap mid-hand-off left
            // the player in a vessel they could not control, a Manta seat, 2026-10-31). The voyage scene spawns the hull
            // the pilot flew in the menu (VoyageLaunch).
            var swapper = _context?.VesselInitializer;

            // Every seat no friend flies is an AI wingmate, released by the host (a party client's voyage waits for step 5).
            if (!swapper || NetworkManager.Singleton == null || !NetworkManager.Singleton.IsServer) return;
            var t = local.Transform;
            var prefabs = swapper.VesselPrefabContainer;
            // The friends who came with the host fly the first seats after the host's, as in Arena; an AI wingmate flies
            // every seat left (VoyageRules.FriendAt; Shombith, 2026-11-16).
            int friends = Mathf.Max(0, NetworkManager.Singleton.ConnectedClientsIds.Count - 1);
            for (int seat = 0; seat < SavedSquad.SlotCount; seat++)
            {
                if (seat == mySeat || VoyageRules.FriendAt(seat, mySeat, friends) >= 0) continue;
                var slot = _squad.GetSlot(seat);
                if (!VesselRequirement.IsConcrete(slot.Vessel)) continue;
                // A hull with no registered prefab (Falcon, Termite, Shrike) cannot be released: the seat sails empty.
                if (prefabs && !prefabs.TryGetShipPrefab(slot.Vessel, out _, reportMissing: false))
                {
                    CSDebug.LogWarning($"[Voyage] Seat {seat + 1} names {slot.Vessel}, which has no vessel prefab - it sails empty.");
                    continue;
                }
                int seated = seat;
                var pose = new Pose(t.position + t.right * (WingmateAbeam * (seat < mySeat ? -1f : 1f)) - t.forward * 60f,
                    t.rotation);
                swapper.RequestSpawnAiCompanion(slot.Vessel, domain, pose, vessel =>
                {
                    if (!_active) { swapper.DespawnAiCompanion(vessel); return; }
                    _wingmates.Add(vessel);
                    SquadDeployment.Seat(vessel.VesselStatus, seated);
                    // The seat stays with the hull through a seat swap (VoyageRun.Seats.cs).
                    _seatSwaps.Note(vessel.VesselStatus, seated);
                    Escort(vessel, seated);
                    // Released after the voyage opened: beside the Ark with the squad (or in the hangar, mid-intro).
                    FormUpLate(vessel.VesselStatus, seated);
                });
            }
        }

        /// <summary>Hand <paramref name="vessel"/>'s AI the escort's objective: its hull's role, the Ark to guard.</summary>
        void Escort(IVessel vessel, int seat)
        {
            if (vessel?.VesselStatus is not Component c || !c) return;
            var pilot = c.GetComponent<ArkEscortPilot>();
            if (!pilot) pilot = c.gameObject.AddComponent<ArkEscortPilot>();
            pilot.SeatElement = _squad != null && seat >= 0 && seat < SavedSquad.SlotCount ? _squad.GetSlot(seat).Element : Element.None;
            pilot.Arm(this, seat);
            pilot.Errand = WingmateErrand;
            pilot.GoalOf = DutyGoal;
            pilot.DutyOf = DutyOf;
            if (!_pilots.Contains(pilot)) _pilots.Add(pilot);
        }

        // ── Taking a job: the leg ────────────────────────────────────────────

        /// <summary>The squad's fit for the job's archetype ask (Docs/Voyages/ARCHETYPES.md §5) is recorded on the job and
        /// added to its pay once, as the voyage sets sail. A job that asks for nothing (the Crystal Run, a way home) is
        /// left as it is. Fit never touches a kit or the sea.</summary>
        void PayFit(VoyageJob job)
        {
            if (job == null || job.FitPaid || job.IsReturn || _squad == null) return;
            var archetypes = VoyageArchetypesSO.Load();
            if (!archetypes) return;
            var vessels = new List<VesselClassType>(SavedSquad.SlotCount);
            for (int s = 0; s < SavedSquad.SlotCount; s++) vessels.Add(_squad.GetSlot(s).Vessel);
            job.SquadFit = archetypes.Fit(job.TemplateId, job.VoyageId, vessels);
            job.Pay = archetypes.FitPay(job.Pay, job.SquadFit);
            job.FitPaid = true;
        }

        /// <summary>Sail <paramref name="job"/>; false when no leg was set (the caller ends the embark).</summary>
        bool TakeJob(VoyageJob job)
        {
            if (!_active || job == null) return false;
            var local = LocalVessel();
            if (local == null) return false;

            // Still at sea from an earlier sitting: that voyage is given up so this one can sail (no voyage is resumed for
            // now, Shombith 2026-11-25). VoyageRules.Take refuses any job while the record is at sea, so keeping it would
            // strand every launch, on every restart, behind the loading screen.
            if (_state.AtSea)
            {
                CSDebug.LogWarning($"[Voyage] '{_state.Current?.Title}' was still out at sea from an earlier sitting - " +
                                   $"it is given up so '{job.Title}' can sail.");
                VoyageRules.Abandon(_state, Content);
                SaveState();
            }

            // A job still open here ends now: done if its work is done, otherwise left undone.
            if (_state.Current != null && !_state.AtSea)
                Resolve(VoyageRules.WorkDone(_state.Current, Tally()) ? JobOutcome.Succeeded : JobOutcome.Failed);

            if (!VoyageRules.Take(_state, Content, job))
            {
                CSDebug.LogWarning($"[Voyage] '{job.Title}' cannot be taken from {_state.At} (it sets out from {job.From}) - " +
                                   "the job stays on the board.");
                return false;
            }
            PayFit(job);
            // A named voyage's sea (Milestone 2): its hostile cells, breach line and life from its difficulty, on the host, before
            // the leg is sent to the party.
            LaySea(job);
            var route = FitLeg(job, VoyageRules.Corridor(Content, job.From, job.To, _state.Day, _worlds, _state));
            if (route.Count == 0)
            {
                CSDebug.LogWarning($"[Voyage] No course from {job.From} to {job.To} ({_worlds} worlds to sail) - the job stays on the board.");
                _state.Current = null;
                _state.AtSea = false;
                return false;
            }

            ClearStop();
            _legSerial++;
            PrepareLeg(job);
            VoyageWaypoint.Begin(_state, route);
            _waypointBase = 0;
            SaveState();
            PlaceCorridor(local, null);
            var course = Course(VoyageCourseKind.Leg);
            course.State = _state;
            course.Job = job;
            course.Route = route;
            VoyageCourseLink.Send(course);

            ArmIntro(job, firstLeg: !_sea.IsRunning);
            if (_sea.IsRunning)
            {
                if (!_sea.ContinueRoute(route))
                    CSDebug.LogWarning("[Voyage] The Ark was not holding at a stop - the leg could not be set.");
            }
            else
            {
                _sea.SetRoute(route);
                _sea.Begin(local);
            }
            // A Crystal Run and the way home open with their toast (Rev 113); other work keeps its banner.
            if (job.CountsUnderway || job.IsReturn) ToastSetOff(job);
            else Banner(Line(Lines.Depart, job.To));
            if (job.HullFloor > 0f && !string.IsNullOrEmpty(Lines.Convoy))
                Banner(TemplateText.Fill(Lines.Convoy, "percent", Mathf.RoundToInt(job.HullFloor * 100f).ToString()));
            VoyageHarbour.RaiseChanged();
            return true;
        }

        /// <summary>Pick up a voyage left at sea (P13, voyage chapters): the same job, sailed from the last world the Ark
        /// reached, with what was aboard still aboard. False when no world is left to sail.</summary>
        bool ResumeWaypoint(IVesselStatus local, VoyageJob job)
        {
            var route = VoyageWaypoint.Remaining(_state);
            if (route.Count == 0) return false;
            _waypointBase = _state.WaypointReached;
            ClearStop();
            _legSerial++;
            PrepareLeg(job);
            SaveState();
            PlaceCorridor(local, null);
            var course = Course(VoyageCourseKind.Leg);
            course.State = _state;
            course.Job = job;
            course.Route = route;
            VoyageCourseLink.Send(course);
            if (_sea.IsRunning) _sea.ContinueRoute(route);
            else
            {
                _sea.SetRoute(route);
                _sea.Begin(local);
            }
            if (!string.IsNullOrEmpty(Lines.WaypointResumed)) Banner(Line(Lines.WaypointResumed, job.To));
            VoyageHarbour.RaiseChanged();
            return true;
        }

        /// <summary>The leg's pacing (each open cell's population, hardest in the middle) and whether the destination's
        /// world starts under the other colour (DEPTH.md §2, §10), read before the corridor stands its cells.</summary>
        void PrepareLeg(VoyageJob job)
        {
            _profile = VoyageRules.CorridorProfile(_state, Content, job.From, job.To);
            if (IsArkRace(job))
            {
                // The race's cells, as this leg's corridor stands them.
                _raceCentres.Clear();
                _raceCells.Clear();
            }
            // The way home sails faster (nothing is stolen on it; Voyage.asset, Homeward Ark Speed Factor); a named
            // voyage's Ark keeps the cell clock (VoyageRun.Sea.cs).
            if (_arkCfg != null && _baseArkSpeed > 0f)
                _arkCfg.ArkSpeed = job.IsNamed ? PacedArkSpeed()
                    : _baseArkSpeed * (job.IsReturn && _def ? Mathf.Max(1f, _def.HomewardArkSpeedFactor) : 1f);
            _hostileWorld = VoyageRules.HostileWorld(_state, Content, job.To);
            BeginSea();
            BeginLegAssaults();
            BeginLegCount(job);
        }

        /// <summary>The corridor stands a cell of the route: it takes the lane's pacing, and the destination its hostility
        /// (the escort's own two moves: <see cref="Cell.RuntimePopulationScale"/> and the replicated starting controller).</summary>
        void OnPrepareCell(Cell cell, int routeIndex)
        {
            if (!cell || !_active || routeIndex < 0 || _profile == null || routeIndex >= _profile.Count) return;
            NoteLegCell(cell, routeIndex);
            NoteRaceCell(cell, routeIndex);
            if (QuietRaceStart(cell, routeIndex)) return;   // the Ark Race's empty start cell (VoyageRun.ArkRace.cs)
            // The leg's pacing, times the voyage's own life scale (its cells are big: Shombith 2026-11-17, more fauna and
            // more crystals).
            float life = _def ? Mathf.Max(0.1f, _def.CellLifeScale) : 1f;
            float creatures = Mathf.Max(0.1f, _profile[routeIndex]) * life;
            if (_def) creatures = Mathf.Min(creatures, Mathf.Max(0.1f, _def.CellLifeMax));   // Cell Life Max
            cell.RuntimePopulationScale = creatures;
            // Plants at their own scale (Cell Flora Scale, with the leg's per-cell pacing): the cell's prism mass grows
            // with them.
            cell.RuntimeFloraShare = _def ? Mathf.Max(0.1f, _profile[routeIndex]) * Mathf.Max(0.1f, _def.CellFloraScale) / creatures : 1f;
            // A phone stills its creatures' rigs off screen (Voyage.asset, "Voyage - phones").
            cell.CullOffscreenAnimation = _def && _def.StillOffscreenCreatures;
            // Salvage's loose crystals drift through the cell (VoyageRun.Sea.cs).
            SeedDrift(cell, routeIndex);
            // The job's hostile cells (VoyageRun.Assault.cs); without a pattern, the destination when its place is hostile.
            if (PrepareAssaultCell(cell, routeIndex))
                cell.SetReplicatedStartingController(CellControlRules.Opposing(LiveDomain(_context)));
        }

        // ── The sea's events ─────────────────────────────────────────────────

        void OnUnderway()
        {
            var ark = _sea.Ark;
            if (!ark) return;

            // Each seat's artifact rides in the Ark: it is what that vessel's payloads become, and it is at stake.
            var hold = ark.Hold;
            if (hold)
                for (int seat = 0; seat < SavedSquad.SlotCount; seat++)
                {
                    var slot = _squad.GetSlot(seat);
                    if (slot.CarriesArtifact()) hold.Stow(slot.ArtifactId);
                }
            _holdKnown = hold ? hold.Artifacts.Count : 0;
            _underway = true;
            HandStickToPilot();
            // Every seat beside the Ark, side by side with it (VoyageRun.Formation.cs); the intro may stow them in the
            // hangar next, to launch them there.
            FormUp();
            OnAssaultUnderway();
            BeginIntro();
            // The Ark Race holds every Ark until the pilots are Ready (VoyageRun.ArkRace.cs).
            if (IsArkRace(_state.Current)) BeginArkRace(_state.Current);
        }

        void OnRouteEnded()
        {
            if (!_active) return;
            var job = _state.Current;
            _arrival = VoyageRules.Arrive(_state, Content);
            if (_arrival == null || job == null) return;
            var ark = _sea.Ark;
            Banner(Line(Lines.Arrived, _state.At));
            // The Ark Race is decided by its own rules (Gullbone's window), not by the stop (VoyageRun.ArkRace.cs).
            if (IsArkRace(job))
            {
                SaveState();
                VoyageHarbour.RaiseChanged();
                return;
            }

            if (_arrival.Extracts)
            {
                // A Crystal Run that ends at home: what it stole is owed, and docking banks it with everything else.
                if (job.CountsUnderway) VoyageRaid.Owe(_state, _raid);
                if (!job.IsReturn) Resolve(VoyageRules.WorkDone(job, Tally()) ? JobOutcome.Succeeded : JobOutcome.Failed);
                else VoyageRules.Resolve(_state, Content, JobOutcome.Succeeded);
                DockAfterOutro();   // the docking ending first, then the bank and the scoreboard
                return;
            }

            StandStop(ark ? ark.Position : transform.position);
            MarkSeats();
            // A Crystal Run counted its work on the way: it resolves now, and the scoreboard asks what next.
            if (job.CountsUnderway) ArriveRaid(job);
            // Work decided by arriving (a courier, a convoy's hull floor) is decided now.
            else if (job.Verb == WorkVerb.Arrive) Resolve(VoyageRules.WorkDone(job, Tally()) ? JobOutcome.Succeeded : JobOutcome.Failed);
            else if (IsBounty(job)) BeginBounty(job);
            else if (IsHeist(job)) BeginHeist(job);
            else if (IsLeviathan(job)) CornerLeviathan(job);
            else if (job.Verb == WorkVerb.Meet) CheckWork();
            else if (IsCoreHold(job)) BeginCore(job);
            SaveState();
            VoyageHarbour.RaiseChanged();
            if (!_following) return;
            Banner(Lines.Following);
            if (_pendingLeg == null) return;
            var leg = _pendingLeg;
            _pendingLeg = null;
            SailLeg(leg);
        }

        void OnArkFallen()
        {
            if (!_active) return;
            _fallen = true;
            StopIntro();
            string where = _state.AtSea && _state.Current != null ? _state.Current.To : _state.At;
            var stake = StakeByElement();
            var lost = _state.Current;
            var r = VoyageRules.ArkLost(_state, Content, where, _fallTaken || HostileRivalStands(), _holdMirror);
            SaveState();
            // A friend's own Ark fell in their own world: the host's sails on, and they rejoin it on its next leg.
            Banner(_following ? Join(Lines.ArkLost, Lines.FollowerArkLost) : Join(Lines.ArkLost, r.StoryLine, Join(r.StoryLines)));
            if (!_following) ShowLost(stake, lost);
        }

        /// <summary>A hostile crew standing at the stop is credited with a fall there (DEPTH.md §3): their hulls are
        /// what thinned the Ark.</summary>
        bool HostileRivalStands()
        {
            if (_arrival == null) return false;
            foreach (var m in _arrival.Rivals)
                if (m.Relation == RivalRelation.Hostile) return true;
            return false;
        }

        void OnFallSettled(ArkHold hold, ArkFall.Outcome outcome)
        {
            if (!_active || !_sea.Ark || hold != _sea.Ark.Hold) return;
            _fallTaken = outcome.Verdict == ArkFall.Verdict.Transfer;
        }

        /// <summary>The Arkway run ended: docked, fallen, or given up.</summary>
        void OnSeaEnded()
        {
            if (!_active) return;
            if (!_fallen && !_docked) EndAtStop();
            Finish();
        }

        // ── A stop ───────────────────────────────────────────────────────────

        void StandStop(Vector3 ark)
        {
            // Clear whatever an earlier stop left standing, but keep the arrival OnRouteEnded just read: ClearStop forgets
            // it, and reading it back as null here threw on every stop short of home, mid-RouteEnded, so the stop never
            // stood, the job's work never counted, the arrival was never saved and the Ark held at the core for good.
            var arrival = _arrival;
            ClearStop();
            _arrival = arrival;
            _stowedHere = 0;
            _heldFor = 0f;
            _held = false;
            _holdLineSecond = -1;
            _progressBucket = -1;
            _culled = _kills = 0;
            _observed = 0f;
            var here = _arrival.Location;
            var prefab = _arkCfg?.PrismPrefab;
            int n = _arrival.VaultFinds.Count;
            for (int i = 0; i < n; i++)
            {
                var at = ark + Around(i, n) * _def.FindDistance;
                _vaults.Add(VoyageVault.Create(_root, at, _arrival.VaultFinds[i], prefab, _def.VaultRadius,
                    _def.VaultPrisms, _def.VaultPrismScale, _def.VaultOpenShare));
            }

            int w = _arrival.WreckFinds.Count;
            if (w > 0)
            {
                var wreck = ark - Around(0, 1) * _def.FindDistance;
                var cfg = ArkHold.Config;
                for (int i = 0; i < w; i++)
                    ArtifactPickup.Spill(_arrival.WreckFinds[i], wreck + ArkFall.SpillOffset(i, w, cfg.SpillRadius));
            }

            // What the place is, in one authored line each; then what else stands here.
            var lines = new List<string>();
            Add(lines, here.Experience switch
            {
                VoyageExperience.Lair => Lines.Lair,
                VoyageExperience.Hoard => Lines.Hoard,
                VoyageExperience.Nursery => Lines.Nursery,
                VoyageExperience.Derelict => Lines.Derelict,
                VoyageExperience.Pen => Lines.Pen,
                VoyageExperience.Shrine => Lines.Shrine,
                _ => n > 0 ? Lines.Vaults : null,
            });
            if (w > 0) Add(lines, Lines.Wreck);
            if (_arrival.KaijuHere) Add(lines, Lines.KaijuHere);
            else if (_arrival.HostileWorld) Add(lines, Lines.HostileWater);
            if (_arrival.NewlyCharted) Add(lines, Line(Lines.Charted, _state.At));
            if (_arrival.Delivered.Count > 0) Add(lines, Line(Lines.Delivered, _state.At));
            if (_arrival.HoldSeconds > 0f && _state.Current is { Verb: WorkVerb.Hold }) Add(lines, Line(Lines.Hold, _state.At));
            foreach (var m in _arrival.Rivals)
            {
                Add(lines, string.IsNullOrEmpty(m.Line) ? VoyageRules.Fill(Lines.RivalHere, here, here, here, null, m.Crew.Name) : m.Line);
                Add(lines, m.RelationLine);
            }
            if (lines.Count > 0) Banner(string.Join("\n", lines));

            StandRivals(ark);
            _nextRivalOpen = Time.unscaledTime + Mathf.Max(5f, Content.World?.RivalVaultSeconds ?? 45f);
        }

        static void Add(List<string> lines, string line)
        {
            if (!string.IsNullOrEmpty(line)) lines.Add(line);
        }

        /// <summary>Spot <paramref name="i"/> of <paramref name="n"/> on a level ring round the Ark.</summary>
        static Vector3 Around(int i, int n) =>
            Quaternion.AngleAxis(360f * i / Mathf.Max(1, n) + 45f, Vector3.up) * Vector3.forward;

        /// <summary>
        /// A rival crew standing at the stop stands its hulls (DEPTH.md §3): AI vessels in the crew's domain, released
        /// by the host the way the Spawn Matrix and the wingmates are. Another domain's vessels fight the squad's mass by
        /// the rules the AI already plays, and the Ark's hull is that mass; a crew of the squad's own colour fights
        /// beside it. Nothing is scripted for them.
        /// </summary>
        void StandRivals(Vector3 arkAt)
        {
            if (_arrival == null || _arrival.Rivals.Count == 0) return;
            var swapper = _context?.VesselInitializer;
            if (!swapper || NetworkManager.Singleton == null || !NetworkManager.Singleton.IsServer) return;
            var ark = _sea.Ark;
            var right = ark ? ark.transform.right : Vector3.right;
            var forward = ark ? ark.Forward : Vector3.forward;
            var prefabs = swapper.VesselPrefabContainer;
            int row = 0;
            string hunted = IsBounty(_state?.Current) ? _state.Current.RivalId : null;
            foreach (var meeting in _arrival.Rivals)
            {
                // A Bounty's crew comes with its own fight (VoyageRun.Bounty.cs), not as the stop's rivals.
                if (meeting.Crew.Id == hunted) continue;
                float side = row % 2 == 0 ? 1f : -1f;
                int column = 0;
                foreach (var hullName in meeting.Crew.Hulls ?? new List<string>())
                {
                    if (!System.Enum.TryParse(hullName, true, out VesselClassType hull) || !VesselRequirement.IsConcrete(hull)) continue;
                    if (prefabs && !prefabs.TryGetShipPrefab(hull, out _, reportMissing: false)) continue;
                    var at = arkAt + right * (side * _def.RivalAbeam) + forward * (_def.FindDistance * 0.6f - column * RivalRowSpacing)
                             + Vector3.up * (row * 40f);
                    var pose = new Pose(at, Quaternion.LookRotation(-forward, Vector3.up));
                    swapper.RequestSpawnAiCompanion(hull, meeting.Crew.Domain, pose, vessel =>
                    {
                        if (!_active || _arrival == null) { swapper.DespawnAiCompanion(vessel); return; }
                        _rivalVessels.Add(vessel);
                    });
                    column++;
                }
                row++;
            }
        }

        /// <summary>The Ark sails on: the vaults go back to the pool, what nobody picked up stays behind (a wreck's
        /// unclaimed artifacts stay in the wreck's record), and the rival hulls are taken back.</summary>
        void ClearStop()
        {
            foreach (var v in _vaults)
                if (v) v.Retire();
            _vaults.Clear();
            var loose = ArtifactPickup.Loose;
            for (int i = loose.Count - 1; i >= 0; i--)
                if (loose[i] && !loose[i].Holder) loose[i].Strike();
            var swapper = _context?.VesselInitializer;
            foreach (var r in _rivalVessels)
                if (swapper && Alive(r) != null) swapper.DespawnAiCompanion(r);
            _rivalVessels.Clear();
            _marks.Clear();
            ClearCore();
            ClearBounty();
            ClearHeist();
            ClearLeviathan();
            _arrival = null;
        }

        void Update()
        {
            if (!_active) return;
            if (!_sea.IsRunning)
            {
                // Not sailing yet (the leg is being laid): leaving freestyle ends the voyage.
                if (_context?.IsFreestyleActive != null && !_context.IsFreestyleActive()) GiveUp("left freestyle");
                TickSeatSwaps();
                SeedSeats();
                return;
            }
            TickSeatSwaps();
            SeedSeats();
            TickParty();
            TickEscort();
            TickAssaults();
            if (!_active) return;
            TickLegToasts();
            TickRaidWindow();
            TickHullLeak();
            WatchHold();
            TickHold();
            TickBounty();
            TickHeist();
            TickLeviathan();
            TickArkRace();
            TickNeighbours();
            TickObserve();
            if (Time.unscaledTime >= _nextWorkCheck)
            {
                _nextWorkCheck = Time.unscaledTime + WorkCheckSeconds;
                TickWork();
                TickRace();
            }
            if (Time.unscaledTime >= _nextLeashCheck)
            {
                _nextLeashCheck = Time.unscaledTime + LeashCheckSeconds;
                BringWingmates(force: false);
            }
        }

        /// <summary>The escort roles' shared context ranks the threats once a frame; a new world retargets every seat's
        /// crystal list (<see cref="ArkEscortPilot.OnLegChanged"/>).</summary>
        void TickEscort()
        {
            _escort?.Tick();
            var cell = CurrentCell;
            if (cell == _legCell) return;
            _legCell = cell;
            if (!cell) return;
            // The Ark reached a world of the leg: the voyage can pick up from here if it is closed now (P13). A resumed
            // leg counts its worlds from where it picked up.
            if (!_following && _legIndexOf.TryGetValue(cell, out int reached) &&
                VoyageWaypoint.Mark(_state, _waypointBase + reached))
                SaveState();
            for (int i = _pilots.Count - 1; i >= 0; i--)
            {
                if (!_pilots[i]) { _pilots.RemoveAt(i); continue; }
                _pilots[i].OnLegChanged(cell);
            }
        }

        /// <summary>Every seat starts levelled in its slot's element, once per hull (a swapped hull is a new one).</summary>
        void SeedSeats()
        {
            var local = LocalVessel();
            if (local != null && _seeded.Add(local)) SquadDeployment.SeedElement(local, _def.SeedElementLevel);
            for (int i = _wingmates.Count - 1; i >= 0; i--)
            {
                var status = Alive(_wingmates[i]);
                if (status == null) { _wingmates.RemoveAt(i); continue; }
                if (_seeded.Add(status)) SquadDeployment.SeedElement(status, _def.SeedElementLevel);
            }
        }

        /// <summary>What came aboard: a find stowed here is the job's work (and the player's, once home).</summary>
        void WatchHold()
        {
            var hold = _sea.Ark ? _sea.Ark.Hold : null;
            if (!hold || _fallen || !_underway) return;
            var aboard = hold.Artifacts;
            if (aboard.Count != _holdMirror.Count)
            {
                _holdMirror.Clear();
                _holdMirror.AddRange(aboard);
            }
            if (aboard.Count <= _holdKnown)
            {
                _holdKnown = aboard.Count;
                return;
            }
            for (int i = _holdKnown; i < aboard.Count; i++)
            {
                VoyageRules.Stowed(_state, Content, aboard[i]);
                if (!_state.AtSea) _stowedHere++;
            }
            _holdKnown = aboard.Count;
            Banner(Lines.Stowed);
            CheckWork();
            SaveState();
        }

        /// <summary>A hold (a core, a shrine, a nursery, a derelict) is kept by staying with the Ark there.</summary>
        void TickHold()
        {
            var job = _state.Current;
            if (_arrival == null || job == null || job.Verb != WorkVerb.Hold || _held || _state.AtSea) return;
            if (IsCoreHold(job))
            {
                TickCore();
                return;
            }
            var ark = _sea.Ark;
            var t = LocalVessel()?.Transform;
            if (!ark || !t) return;
            if ((t.position - ark.Position).sqrMagnitude > _def.HoldRadius * _def.HoldRadius) return;
            _heldFor += Time.deltaTime;
            float goal = job.Goal > 0f ? job.Goal : _arrival.HoldSeconds;
            int left = Mathf.CeilToInt(Mathf.Max(0f, goal - _heldFor));
            if (left != _holdLineSecond)
            {
                _holdLineSecond = left;
                _sea.ShowBanner(TemplateText.Fill(Line(Lines.HoldProgress, _state.At), "seconds", left.ToString()), ProgressBannerSeconds);
            }
            if (_heldFor < goal) return;
            _held = true;
            CheckWork();
            SaveState();
        }

        /// <summary>A living creature kept within the pilot's reach is observed (a researcher's study).</summary>
        void TickObserve()
        {
            var job = _state.Current;
            if (_arrival == null || job == null || job.Verb != WorkVerb.Observe || _state.AtSea) return;
            var cell = _corridor ? _corridor.CurrentCell : null;
            var t = LocalVessel()?.Transform;
            if (!cell || !t) return;
            float r2 = _def.ObserveRadius * _def.ObserveRadius;
            var fauna = cell.LiveFauna;
            for (int i = 0; i < fauna.Count; i++)
            {
                var f = fauna[i];
                if (!f || !f.IsAlivePrey) continue;
                if ((f.transform.position - t.position).sqrMagnitude > r2) continue;
                _observed += Time.deltaTime;
                break;
            }
        }

        /// <summary>A creature fell: within the Ark's guard it is culled; by a seat's hand it is a kill (a tend undone).</summary>
        void OnFaunaKilled(Fauna fauna, string killer)
        {
            if (!_active || _arrival == null || _state == null || _state.AtSea || !fauna) return;
            var ark = _sea ? _sea.Ark : null;
            if (ark && (fauna.transform.position - ark.Position).sqrMagnitude <= _def.CullRadius * _def.CullRadius) _culled++;
            if (!string.IsNullOrEmpty(killer) && _marks.ContainsKey(killer)) _kills++;
        }

        /// <summary>Each seat's round stats as the squad arrived: what it gathers, lays and razes here is the difference.</summary>
        void MarkSeats()
        {
            _marks.Clear();
            var data = _context?.GameData;
            if (!data) return;
            void Mark(IVesselStatus status)
            {
                if (status == null || string.IsNullOrEmpty(status.PlayerName) || _marks.ContainsKey(status.PlayerName)) return;
                if (!data.TryGetRoundStats(status.PlayerName, out var stats) || stats == null)
                {
                    _marks[status.PlayerName] = default;
                    return;
                }
                _marks[status.PlayerName] = new StatMark
                {
                    Crystals = stats.CrystalsCollected, Blocks = stats.BlocksCreated, Lifeforms = stats.LifeformsKilled,
                    Hostile = stats.HostileVolumeDestroyed,
                };
            }
            Mark(LocalVessel());
            foreach (var w in _wingmates) Mark(Alive(w));
        }

        /// <summary>Everything the world has counted at this stop, for <see cref="VoyageRules.WorkDone"/>.</summary>
        VoyageRules.VoyageTally Tally()
        {
            var tally = new VoyageRules.VoyageTally
            {
                StowedHere = _stowedHere,
                HeldSeconds = _held ? float.MaxValue : _heldFor,
                Culled = _culled,
                Observed = _observed,
                Kills = _kills,
                MetRival = _arrival?.MetRival ?? false,
                HullFraction = _sea && _sea.Ark ? _sea.Ark.HealthFraction : 1f,
            };
            var data = _context?.GameData;
            if (data)
                foreach (var kv in _marks)
                {
                    if (!data.TryGetRoundStats(kv.Key, out var stats) || stats == null) continue;
                    tally.Gathered += Mathf.Max(0, stats.CrystalsCollected - kv.Value.Crystals);
                    tally.Laid += Mathf.Max(0, stats.BlocksCreated - kv.Value.Blocks);
                    tally.Razed += Mathf.Max(0f, stats.HostileVolumeDestroyed - kv.Value.Hostile);
                }
            // A Crystal Run counts what was stolen since the Ark set sail, not since it arrived.
            if (Raiding) tally.Gathered = _raid.Total;
            return tally;
        }

        /// <summary>The verbs the stats carry (gather, lay, raze, cull, observe): checked twice a second, with a progress
        /// line when the count moves.</summary>
        void TickWork()
        {
            var job = _state.Current;
            if (_arrival == null || job == null || _state.AtSea) return;
            if (job.Verb is WorkVerb.Arrive or WorkVerb.Hold or WorkVerb.Stow or WorkVerb.Meet) return;
            if (IsLeviathan(job) || IsArkRace(job)) return;   // the Leviathan's own end decides it (VoyageRun.Leviathan.cs), not the kill count
            var tally = Tally();
            int bucket = Mathf.FloorToInt(VoyageRules.Progress(job, tally) * 10f);
            if (bucket != _progressBucket)
            {
                _progressBucket = bucket;
                string template = job.Verb switch
                {
                    WorkVerb.Gather => Lines.ProgressGather,
                    WorkVerb.Cull => Lines.ProgressCull,
                    WorkVerb.Lay => Lines.ProgressLay,
                    WorkVerb.Raze => Lines.ProgressRaze,
                    WorkVerb.Observe => Lines.ProgressObserve,
                    _ => string.Empty,
                };
                float done = job.Verb switch
                {
                    WorkVerb.Gather => tally.Gathered,
                    WorkVerb.Cull => tally.Culled,
                    WorkVerb.Lay => tally.Laid,
                    WorkVerb.Raze => tally.Razed,
                    _ => tally.Observed,
                };
                string line = TemplateText.Fill(template, "done", Mathf.FloorToInt(Mathf.Min(done, job.Goal)).ToString(),
                    "goal", Mathf.CeilToInt(job.Goal).ToString());
                if (!string.IsNullOrEmpty(line)) _sea.ShowBanner(line, ProgressBannerSeconds);
            }
            if (VoyageRules.WorkDone(job, tally))
            {
                Resolve(JobOutcome.Succeeded);
                SaveState();
            }
        }

        /// <summary>A race is a race (DEPTH.md §3): every so many seconds a rival crew after the same finds opens a shell
        /// the squad has not, and the find is theirs.</summary>
        void TickRace()
        {
            if (_arrival == null || _state.AtSea || _vaults.Count == 0 || Time.unscaledTime < _nextRivalOpen) return;
            _nextRivalOpen = Time.unscaledTime + Mathf.Max(5f, Content.World?.RivalVaultSeconds ?? 45f);
            foreach (var m in _arrival.Rivals)
            {
                if (m.Relation != RivalRelation.Race) continue;
                // The shell farthest from being opened goes to them: a standing, unopened one.
                VoyageVault taken = null;
                for (int i = _vaults.Count - 1; i >= 0; i--)
                    if (_vaults[i] && !_vaults[i].IsOpen) { taken = _vaults[i]; break; }
                if (!taken) return;
                if (!VoyageRivals.RivalOpens(_state, Content, m.Crew.Id, null)) return;
                _vaults.Remove(taken);
                taken.Retire();
                Banner(VoyageRules.Fill(Lines.RivalOpened, _arrival.Location, _arrival.Location, _arrival.Location, null, m.Crew.Name));
                SaveState();
                return;
            }
        }

        void CheckWork()
        {
            var job = _state.Current;
            if (job == null || _state.AtSea) return;
            if (IsBounty(job)) return;   // a Bounty is decided by its fight (VoyageRun.Bounty.cs), not by arriving
            if (IsHeist(job) || IsLeviathan(job)) return;   // decided by the heart and by the Leviathan, not by arriving
            if (IsArkRace(job)) return;   // decided by the race (VoyageRun.ArkRace.cs)
            if (VoyageRules.WorkDone(job, Tally())) Resolve(JobOutcome.Succeeded);
        }

        void Resolve(JobOutcome outcome)
        {
            var r = VoyageRules.Resolve(_state, Content, outcome);
            string head = outcome == JobOutcome.Succeeded ? Lines.Done : Lines.Failed;
            string line = Join(head, r.StoryLine, Join(r.StoryLines));
            // The next job is chosen in the Voyage window, where the news this outcome wrote has made it.
            if (!_following && !string.IsNullOrEmpty(Lines.ChooseNext)) line = Join(line, Lines.ChooseNext);
            Banner(line);
            Chronicle(r);
            Relic(r);
            SaveState();
            VoyageHarbour.RaiseChanged();
        }

        /// <summary>The pilot who brought the job carries it in their chronicle (Docs/Pilots/INVENTORY.md §3.1).</summary>
        static void Chronicle(VoyageRules.Resolution r)
        {
            if (r == null || string.IsNullOrEmpty(r.ChronicleLine) || string.IsNullOrEmpty(r.PilotId)) return;
            if (!PilotLoadoutStore.TryGetPilot(r.PilotId, out var person) || person == null) return;
            person.AddChronicle(r.ChronicleLine);
            AccountInventoryStore.Save();
        }

        /// <summary>A relic that came aboard rides in the Ark's hold like any find (DEPTH.md §5): at stake until home.</summary>
        void Relic(VoyageRules.Resolution r)
        {
            if (r == null || string.IsNullOrEmpty(r.RelicId)) return;
            var hold = _sea && _sea.Ark ? _sea.Ark.Hold : null;
            if (hold) hold.Stow(r.RelicId);
            Banner(TemplateText.Fill(Lines.Relic, "relic", r.RelicName));
        }

        /// <summary>
        /// The voyage ends short of home: at the stop the squad anchors there (a job still open is done if its work is,
        /// left undone if not), and mid-leg the voyage is given up and what was found is lost.
        /// </summary>
        void EndAtStop()
        {
            bool atSea = _state.AtSea;
            VoyageRules.Anchor(_state, Content, VoyageRules.WorkDone(_state.Current, Tally()), keepWaypoint: false);
            // No voyage is kept for later (Shombith, 2026-11-25: "for now there is no saving, if they leave they leave. Set
            // sail restarts the level"): the squad is back at home, and the next Set sail starts a fresh voyage.
            if (!_following) VoyageRules.Abandon(_state, Content);
            SaveState();
            if (atSea) Banner(Lines.Failed);
        }

        /// <summary>Docked home: everything aboard and every crystal owed is banked, a relic with its authored name and
        /// lore, and the voyage ends at the dock. <paramref name="here"/> banks at the stop the Ark holds at instead (a Crystal Run finished where it met its goal) and ends the voyage there.</summary>
        void Dock(bool here = false)
        {
            var x = VoyageRules.Extract(_state, Content, anywhere: here);
            if (x != null)
            {
                foreach (var id in x.Artifacts)
                {
                    var granted = PilotLoadoutStore.Grant(id);
                    foreach (var relic in x.Relics)
                    {
                        if (granted == null || relic.Id != id) continue;
                        granted.Name = relic.Name;
                        granted.Lore = relic.Lore;
                        AccountInventoryStore.Save();
                    }
                }
                for (int e = 0; e < x.Crystals.Length; e++)
                    if (x.Crystals[e] > 0) PilotLoadoutStore.AddCrystals((Element)e, x.Crystals[e], "voyage");
                BankWalletCrystals(x);
                Banner(TemplateText.Fill(Line(Lines.Extracted, _state.At), "count", x.Artifacts.Count.ToString()));
            }
            SaveState();
            ShowDocked(x);
            _docked = true;
            // Home: every friend sailing home with this Ark docks with it (each banks what they carry).
            if (!_following)
            {
                var end = Course(VoyageCourseKind.End);
                end.Outcome = VoyageCourseEnd.Docked;
                VoyageCourseLink.Send(end);
            }
            _sea.End(returnToCell: true, "the voyage docked at home");
        }

        /// <summary>
        /// One currency (P10, Loop Atlas voyages hole): a docking also pays the crystals that buy vessels, for every job
        /// finished since the last dock (<see cref="RetentionTuningSO.CrystalsPerVoyageJob"/>), so "the voyage ended, buy
        /// a vessel" is a real path. The elemental crystals above still go to the Ark and the Hangar.
        /// </summary>
        public static int BankWalletCrystals(VoyageRules.Extraction x)
        {
            if (x == null) return 0;
            var tuning = RetentionTuningSO.Load();
            int pay = RetentionPay.VoyageWalletCrystals(x.JobsDone, tuning.CrystalsPerVoyageJob, tuning.VoyageDockCap);
            if (pay <= 0 || PlayerDataService.Instance == null) return 0;
            try
            {
                PlayerDataService.Instance.AddCrystals(pay, "voyage_dock");
            }
            catch (System.Exception e)
            {
                CSDebug.LogError($"[Voyage] Dock pay failed ({pay} crystals): {e}");
                return 0;
            }
            return pay;
        }

        /// <summary>End the voyage here (freestyle left, the host's voyage ended): anchored at a stop, given up at sea.</summary>
        public void GiveUp(string reason)
        {
            if (!_active) return;
            CSDebug.LogVerbose(CSLogChannel.ToyBox, $"[Voyage] Ended: {reason}.");
            if (_sea && _sea.IsRunning)
            {
                _sea.End(returnToCell: true, reason); // OnSeaEnded anchors or gives up, and finishes
                return;
            }
            EndAtStop();
            Finish();
        }

        void Finish()
        {
            if (!_following && !_docked)
            {
                var end = Course(VoyageCourseKind.End);
                end.Outcome = _fallen ? VoyageCourseEnd.Fallen : VoyageCourseEnd.Ended;
                VoyageCourseLink.Send(end);
            }
            EndParty();
            _active = false;
            _following = false;
            _pendingLeg = null;
            _underway = false;
            StopIntro();
            ClearArkRace();
            ArkFall.Settled -= OnFallSettled;
            if (_killHooked) Fauna.Killed -= OnFaunaKilled;
            _killHooked = false;
            ClearStop();
            SquadDeployment.Recall();
            foreach (var p in _pilots)
                if (p)
                {
                    p.Errand = null;
                    p.GoalOf = null;
                    p.DutyOf = null;
                    p.Disarm();
                }
            _pilots.Clear();
            _escort?.Uninstall();
            var swapper = _context?.VesselInitializer;
            foreach (var w in _wingmates)
                if (swapper && Alive(w) != null) swapper.DespawnAiCompanion(w);
            _wingmates.Clear();
            _seeded.Clear();
            _seatSwaps.Clear();
            _holdMirror.Clear();
            EndAssaults();
            EndRaid();
            // A stop's choice cannot be made once the voyage is over; the last board (docked, lost) stays up.
            if (VoyageScoreboard.Current is { Board: VoyageScoreboard.Kind.CrystalRun }) VoyageScoreboard.Hide();
            _onEnded?.Invoke();
        }

        // ── Wingmates ────────────────────────────────────────────────────────

        /// <summary>AI wingmates escort the Ark by the escort's roles; one that has ranged past the leash (its role may let
        /// it out: the Squirrel's nucleus run) is brought back to its flank, outside the hull.</summary>
        void BringWingmates(bool force)
        {
            var ark = _sea ? _sea.Ark : null;
            if (!ark || _sortie && _sortie.IsHolding) return;
            float leash = Mathf.Min(_def.WingmateLeash, ArkEscortPilot.GuardRadius * EscortGeneRegistry.LeashFactor);
            for (int i = 0; i < _wingmates.Count; i++)
            {
                var w = _wingmates[i];
                var status = Alive(w);
                if (status == null || !status.Transform) continue;
                float seatLeash = leash;
                if (status is Component sc && sc && sc.TryGetComponent(out ArkEscortPilot escortPilot))
                    seatLeash = escortPilot.Leash(leash);
                if (!force && (status.Transform.position - ark.Position).sqrMagnitude <= seatLeash * seatLeash) continue;
                // Back to its seat's slot beside the Ark (clear of the hull: a vessel set down in the plating destroys plates).
                if (TryWingmateSlot(status, out var slot))
                {
                    w.SetPose(slot);
                    continue;
                }
                var side = i % 2 == 0 ? -1f : 1f;
                float abeam = Mathf.Max(WingmateAbeam * 2f, (_escort?.HullRadius ?? HullHalfLength) + EscortGeneRegistry.ArkLaneMargin + 60f);
                var at = ark.Position + ark.transform.right * (side * abeam) - ark.Forward * (WingmateAbeam * (1 + i));
                w.SetPose(new Pose(at, Quaternion.LookRotation(ark.Forward, Vector3.up)));
            }
        }

        // ── Plumbing ─────────────────────────────────────────────────────────

        void EnsureSea()
        {
            if (_sea) return;
            var corridor = new GameObject("VoyageCellConveyor");
            corridor.transform.SetParent(_root, false);
            _corridor = corridor.AddComponent<CellConveyor>();
            _corridor.PrepareCell = OnPrepareCell;
            // A phone retires the cell behind the Ark sooner (Voyage.asset, "Voyage - phones").
            if (_def && _def.RetireMargin >= 0f) _corridor.RetireMargin = _def.RetireMargin;
            var sea = new GameObject("VoyageArkwayRun");
            sea.transform.SetParent(_root, false);
            _sea = sea.AddComponent<ArkwayRun>();
            // A toast never plays under the intro: it waits, and is read when the pilot has the stick.
            _sea.HoldBanners = () => VoyageIntro.IsPlaying;
            _sea.Underway += OnUnderway;
            _sea.RouteEnded += OnRouteEnded;
            _sea.ArkFallen += OnArkFallen;
            // A Crystal Run's Ark anchors at each cell for the squad to raid it (VoyageRun.Raid.cs); a detour the squad
            // voted for holds it longer (VoyageRun.Neighbours.cs).
            _sea.AnchorSeconds = AnchorAtCell;
            _sea.Anchored += OnRaidAnchored;
            _sea.Weighed += OnRaidWeighed;
            // A pilot who strays past the stray radius is warned 5-4-3-2-1, then recalled to their seat (VoyageRun.Stray.cs).
            HookStray(true);
        }

        /// <summary>How many worlds a route's indices count into: the corridor's own list, read from the cell it will
        /// clone (Garrett's Arkway decides which worlds those are).</summary>
        int CountWorlds(Vector3 at)
        {
            var cell = Cell.FindCellContaining(at, sceneCellsOnly: true);
            if (!cell) cell = Cell.FindNearestActiveCell(at, sceneCellsOnly: true);
            var worlds = new List<CellConfigDataSO>();
            CellConveyor.TraversalWorlds(_arkCfg?.Cells, cell, worlds);
            _worldNames.Clear();
            foreach (var w in worlds) _worldNames.Add(w ? w.CellName : string.Empty);
            if (worlds.Count == 0)
                CSDebug.LogWarning("[Voyage] No worlds to sail through (no cell pool and no host cell configs) - no leg can be set.");
            return worlds.Count;
        }

        public static Domains LiveDomain(ToyContext context) => LiveDomain(context?.GameData);

        /// <inheritdoc cref="LiveDomain(ToyContext)"/>
        public static Domains LiveDomain(GameDataSO gameData) =>
            // The Ark's one domain, the host's pick (VoyageLobbyLink.ArkDomain; Shombith, 2026-11-21): every seat, the
            // Ark's hull and model and the home harbour fly it. The voyage scene spawns every person's vessel in it
            // (MenuServerPlayerVesselInitializer), so the local player's domain agrees with it there. The Ark Race's squads
            // each fly their own Ark's (VoyageLobbyLink.MySquad, ArkDomain outside the race).
            VoyageLobbyLink.MySquad;

        IVesselStatus LocalVessel() => Alive(_context?.GameData?.LocalPlayer?.Vessel);

        bool _stickHanded;

        /// <summary>
        /// The voyage opens with the pilot's own seat in the pilot's hands. The scene's spawner parks every hull it spawns on
        /// autopilot with the stick held (<c>MenuServerPlayerVesselInitializer.ActivateAutopilot</c>, after its replication
        /// wait), which lands AFTER the voyage scene's hand-over has already taken the autopilot off - so the pilot's vessel
        /// flew itself beside the Ark and no input reached it. Only the intro's hand-over (<see cref="EndIntro"/>) used to
        /// drop it again, so a voyage with no intro (Hold the Core) was stuck on the AI for good (Shombith, 2026-11-28:
        /// "the pilot loses all control"). Escort the Ark does the same in its <c>SeedSeats</c>. The intro, when there is one,
        /// takes the stick next and hands it back as before.
        /// </summary>
        void HandStickToPilot()
        {
            // Once, as the voyage opens: later on the pilot may be in a crew seat whose hull the AI flies on purpose.
            if (_stickHanded) return;
            _stickHanded = true;
            var local = LocalVessel();
            if (local?.Vessel == null) return;
            if (local.AutoPilotEnabled) local.Vessel.ToggleAIPilot(false);
            var input = _context?.GameData?.LocalPlayer?.InputController;
            if (input) input.SetPause(false);
        }

        static IVesselStatus Alive(IVessel vessel)
        {
            if (vessel == null) return null;
            if (vessel is Object uo && !uo) return null;
            return vessel.VesselStatus;
        }

        string Line(string template, string locationId)
        {
            var at = Content.Location(locationId);
            return VoyageRules.Fill(template, at, at, at, null);
        }

        /// <summary>Lines joined on new lines, the empty ones left out.</summary>
        static string Join(params string[] lines)
        {
            var kept = new List<string>();
            foreach (var l in lines) if (!string.IsNullOrEmpty(l)) kept.Add(l);
            return string.Join("\n", kept);
        }

        static string Join(IReadOnlyList<string> lines) => lines == null ? string.Empty : Join(new List<string>(lines).ToArray());

        void Banner(string line)
        {
            if (!string.IsNullOrEmpty(line)) _sea?.ShowBanner(line, BannerSeconds);
        }

        /// <summary>The app goes to the background (a phone call, the home button): the voyage's record is written now, so
        /// whatever happens to the app next, the galaxy, the jobs and what is owed are as they were this moment.</summary>
        void OnApplicationPause(bool paused)
        {
            if (paused && _active) SaveState();
        }

        void OnDestroy()
        {
            _tearingDown = true;   // a docking ending cut short by the scene going never docks from here
            StopIntro();
            ClearArkRace();
            ArkFall.Settled -= OnFallSettled;
            if (_killHooked) Fauna.Killed -= OnFaunaKilled;
            _killHooked = false;
            if (_sea)
            {
                _sea.Underway -= OnUnderway;
                _sea.RouteEnded -= OnRouteEnded;
                _sea.ArkFallen -= OnArkFallen;
                _sea.Anchored -= OnRaidAnchored;
                _sea.Weighed -= OnRaidWeighed;
                _sea.AnchorSeconds = null;
                HookStray(false);
            }
            if (_active) SquadDeployment.Recall();
            // Destroyed while out: the escort context's static hooks (the crystal placement resolver) leave with it.
            _escort?.Uninstall();
            EndRaid();
            EndParty();
            _onEnded = null;
        }
    }
}
