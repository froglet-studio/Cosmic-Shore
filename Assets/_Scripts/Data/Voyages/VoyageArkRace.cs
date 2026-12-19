using System;
using System.Collections.Generic;

namespace CosmicShore.Data
{
    /// <summary>The three routes of an Ark Race leg (Shombith, 2026-11-30): every Ark sails each of them once.</summary>
    public enum ArkRaceRoute
    {
        /// <summary>A flora wall with crystals grown into it and predators living in it.</summary>
        Thicket = 0,
        /// <summary>Open water with one kaiju roaming it.</summary>
        KaijuWater = 1,
        /// <summary>Open water crossed by packs of predators that go for the Ark.</summary>
        Badlands = 2,
    }

    /// <summary>
    /// The numbers of an Ark Race (Docs/Voyages/ARK_RACE.md; Shombith, 2026-11-30). One difficulty only, the voyage's
    /// recommended one, so there is one plan, not a table.
    /// </summary>
    [Serializable]
    public struct VoyageArkRacePlan
    {
        /// <summary>Seconds the count runs once everyone is ready (3, 2, 1, then GO, as the arcade games count).</summary>
        public float CountdownSeconds;
        /// <summary>Seconds each Ark stops over Gullfold's nucleus, safe, from its own arrival.</summary>
        public float StopSeconds;
        /// <summary>Seconds to bank at Gullbone, from the FIRST Ark's arrival, ending for everyone together.</summary>
        public float BankSeconds;
        /// <summary>Below this share of its hull an Ark stops dead and its squad is out of the race.</summary>
        public float OutLine;
        /// <summary>The Ark's pace (a share of the course speed) just above the out line, and at a full hull: speed
        /// follows the hull.</summary>
        public float PaceAtOutLine;
        public float PaceAtFull;

        public static VoyageArkRacePlan Default() => new()
        {
            CountdownSeconds = 3f, StopSeconds = 60f, BankSeconds = 60f, OutLine = 0.25f,
            PaceAtOutLine = 0.55f, PaceAtFull = 1.15f,   // raid war (2026-12-07): hull is speed; 0.85 before
        };

        /// <summary>This plan with every number kept in its sensible range.</summary>
        public VoyageArkRacePlan Clamped()
        {
            var p = this;
            p.CountdownSeconds = Math.Max(0f, p.CountdownSeconds);
            p.StopSeconds = Math.Max(0f, p.StopSeconds);
            p.BankSeconds = Math.Max(1f, p.BankSeconds);
            p.OutLine = Math.Clamp(p.OutLine, 0f, 0.95f);
            p.PaceAtOutLine = Math.Max(0.1f, p.PaceAtOutLine);
            p.PaceAtFull = Math.Max(p.PaceAtOutLine, p.PaceAtFull);
            return p;
        }
    }

    /// <summary>
    /// Who sails which route (pure; Shombith, 2026-11-30: "3 of them should experience same things, but not at the same
    /// time"). Three Arks, three legs, three routes: a Latin square. Each Ark starts at its own route and steps to the
    /// next every leg, so every Ark sails every route exactly once and no two Arks are ever on the same route in one leg.
    /// Which route each Ark starts on, and which side of the course each route lies on per leg, are dealt from a seed.
    /// </summary>
    public static class ArkRaceRoutes
    {
        public const int Arks = 3;
        public const int Legs = 3;
        public const int Routes = 3;

        /// <summary>
        /// The race's Arks in one order on every machine (Shombith, 2026-12-08: "3 squads controlling separate arks"):
        /// Jade 0, Ruby 1, Gold 2. Each squad's machine races as the Ark of its own domain, and the lanes and routes are dealt
        /// by this index, so every machine agrees which Ark sails where.
        /// </summary>
        public static readonly Domains[] Order = { Domains.Jade, Domains.Ruby, Domains.Gold };

        /// <summary>The race index of <paramref name="domain"/>'s Ark (<see cref="Order"/>); Jade's for any other domain.</summary>
        public static int IndexOf(Domains domain) => domain switch
        {
            Domains.Ruby => 1,
            Domains.Gold => 2,
            _ => 0,
        };

        /// <summary>Hoops on every leg, the same for every route and every Ark (Shombith, 2026-11-30: "just 3 hoops or
        /// same count of hoops for all domains of ark").</summary>
        public const int HoopsPerLeg = 3;

        /// <summary>Where hoop <paramref name="k"/> stands along its leg, as a share of the way from one cell's centre to
        /// the next: evenly spread, a quarter, a half and three quarters of the way.</summary>
        public static float HoopAlong(int k) => (k + 1f) / (HoopsPerLeg + 1f);

        /// <summary>
        /// How far hoop <paramref name="k"/> stands off its lane, as a share of the route's bend, and to which side (the
        /// plan's map): the thicket zigzags (out, across, out), the predator badlands bend in one arc, kaiju water runs
        /// straight. Every Ark sails the same shapes at the same speed, so the thicket is the longest way and kaiju water
        /// the shortest.
        /// </summary>
        public static float HoopSide(ArkRaceRoute route, int k) => route switch
        {
            ArkRaceRoute.Thicket => k % 2 == 0 ? -1f : 1f,
            ArkRaceRoute.Badlands => k == HoopsPerLeg / 2 ? 1f : 0.6f,
            _ => 0f,
        };

        /// <summary>The route each Ark starts on (a shuffle of 0, 1, 2) from <paramref name="seed"/>.</summary>
        public static int[] Offsets(int seed) => Shuffle(seed, "offsets");

        /// <summary>The route the Ark that starts at <paramref name="offset"/> sails on leg <paramref name="leg"/>.</summary>
        public static ArkRaceRoute RouteOf(int offset, int leg) =>
            (ArkRaceRoute)(((offset + leg) % Routes + Routes) % Routes);

        /// <summary>The lane (0 left, 1 centre, 2 right) each route lies on for the whole race (a shuffle of 0, 1, 2 from
        /// <paramref name="seed"/>, indexed by route).</summary>
        public static int[] Sides(int seed) => Shuffle(seed, "sides");

        /// <summary>
        /// The lane (0 left, 1 centre, 2 right) the Ark that starts at <paramref name="offset"/> sails on leg
        /// <paramref name="leg"/>: the lane its route lies on. A route keeps its side of the course and the Arks change
        /// lanes with their routes every leg, so every Ark sails the left, the straight and the right way once (Shombith,
        /// 2026-12-07: "the host is always getting the straight path only. I never got the left or the right path").
        /// </summary>
        public static int LaneOf(int[] sides, int offset, int leg)
        {
            int route = (int)RouteOf(offset, leg);
            return sides != null && route < sides.Length ? sides[route] : route;
        }

        /// <summary>The route on each lane, left to right (the same every leg: a route keeps its side).</summary>
        public static ArkRaceRoute[] Lanes(int[] sides)
        {
            var lanes = new ArkRaceRoute[Routes];
            for (int route = 0; route < Routes; route++)
                lanes[sides != null && route < sides.Length ? sides[route] : route] = (ArkRaceRoute)route;
            return lanes;
        }

        static int[] Shuffle(int seed, string salt)
        {
            var a = new[] { 0, 1, 2 };
            uint h = 2166136261u;
            unchecked
            {
                h = (h ^ (uint)seed) * 16777619u;
                foreach (char c in salt) h = (h ^ c) * 16777619u;
                for (int i = a.Length - 1; i > 0; i--)
                {
                    h ^= h << 13;
                    h ^= h >> 17;
                    h ^= h << 5;
                    int j = (int)(h % (uint)(i + 1));
                    (a[i], a[j]) = (a[j], a[i]);
                }
            }
            return a;
        }
    }

    /// <summary>
    /// An Ark Race (pure; the run feeds it). The rules Shombith decided on 2026-11-30:
    /// <list type="bullet">
    /// <item>Three Arks, Jade, Ruby and Gold, start <see cref="Phase.Held"/> at Tollmoor. Every player presses Ready; the
    /// count runs (<see cref="Phase.Countdown"/>) and the Arks move (<see cref="Phase.Racing"/>).</item>
    /// <item>Each Ark stops over Gullfold's nucleus for <see cref="VoyageArkRacePlan.StopSeconds"/> from its own arrival,
    /// and cannot be hit while it waits. At Hookwater it stops only when its squad orders it (<see cref="Anchor"/>), and
    /// sails on when ordered; it can be hit there.</item>
    /// <item>The first Ark into Gullbone opens the bank window (<see cref="Phase.Banking"/>) for everyone; when it closes
    /// the race is <see cref="Phase.Done"/>. An Ark inside Gullbone cannot be hit.</item>
    /// <item>An Ark whose hull falls below <see cref="VoyageArkRacePlan.OutLine"/> stops dead and is out: it scores
    /// nothing. Its pace otherwise follows its hull.</item>
    /// <item>The most crystals banked wins; a tie goes to the Ark that reached Gullbone first.</item>
    /// </list>
    /// </summary>
    public sealed class VoyageArkRace
    {
        public enum Phase { Held = 0, Countdown = 1, Racing = 2, Banking = 3, Done = 4 }

        /// <summary>Gullfold, the stop, is the route's second cell (index 1 of Tollmoor, Gullfold, Hookwater, Gullbone).</summary>
        public const int StopCell = 1;
        /// <summary>Hookwater, the stop the squad chooses, is the third cell.</summary>
        public const int ChoiceCell = 2;
        /// <summary>Gullbone, the bank, is the last cell.</summary>
        public const int FinishCell = 3;

        /// <summary>One Ark in the race.</summary>
        public sealed class Entry
        {
            public int Index;
            public Domains Domain;
            /// <summary>The local squad's Ark.</summary>
            public bool You;
            /// <summary>The route this Ark started on (<see cref="ArkRaceRoutes.RouteOf"/>).</summary>
            public int Offset;
            public float Hull = 1f;
            public int Hold;
            public bool Out;
            /// <summary>The furthest cell reached (-1 at Tollmoor before the gun counts as 0).</summary>
            public int Cell;
            public float StopLeft;
            /// <summary>Stopped at Hookwater by its squad's order.</summary>
            public bool Anchored;
            public bool Finished;
            /// <summary>Race clock seconds at its arrival in Gullbone (or at its knockout).</summary>
            public float FinishedAt = -1f;
            public float OutAt = -1f;
            /// <summary>The leg this Ark sails now (0-2), 3 once it is in Gullbone.</summary>
            public int Leg => Math.Min(ArkRaceRoutes.Legs, Math.Max(0, Cell));
            /// <summary>The crystals that count: none once out.</summary>
            public int Score => Out ? 0 : Hold;
        }

        public VoyageArkRacePlan Plan { get; }
        public Phase State { get; private set; } = Phase.Held;
        public readonly List<Entry> Arks = new();
        /// <summary>Seconds since the gun.</summary>
        public float Clock { get; private set; }
        public float CountdownLeft { get; private set; }
        public float BankLeft { get; private set; }

        readonly HashSet<string> _ready = new();
        readonly int[] _sides;
        int _needReady = 1;

        public VoyageArkRace(VoyageArkRacePlan plan, IReadOnlyList<Domains> domains, int you, int seed)
        {
            Plan = plan.Clamped();
            var offsets = ArkRaceRoutes.Offsets(seed);
            _sides = ArkRaceRoutes.Sides(seed);
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
                Arks.Add(new Entry
                {
                    Index = i, Domain = domains != null && i < domains.Count ? domains[i] : Domains.Blue, You = i == you,
                    Offset = offsets[i],
                });
            CountdownLeft = Plan.CountdownSeconds;
        }

        /// <summary>The route <paramref name="ark"/> sails on <paramref name="leg"/>.</summary>
        public ArkRaceRoute RouteOf(int ark, int leg) => ArkRaceRoutes.RouteOf(Arks[ark].Offset, leg);

        /// <summary>The lane (0 left, 1 centre, 2 right) <paramref name="ark"/> sails on <paramref name="leg"/>.</summary>
        public int LaneOf(int ark, int leg) => ArkRaceRoutes.LaneOf(_sides, Arks[ark].Offset, leg);

        /// <summary>The side of the course <paramref name="ark"/> sails on <paramref name="leg"/>: -1 left, 0 straight, +1 right.</summary>
        public int SideOf(int ark, int leg) => LaneOf(ark, Math.Clamp(leg, 0, ArkRaceRoutes.Legs - 1)) - 1;

        /// <summary>The route <paramref name="ark"/> sails now (its current leg; the last one once in Gullbone).</summary>
        public ArkRaceRoute RouteNow(int ark) => RouteOf(ark, Math.Min(ArkRaceRoutes.Legs - 1, Arks[ark].Leg));

        /// <summary>How many players must press Ready (the humans; AI seats are ready at once). At least one.</summary>
        public void NeedReady(int players) => _needReady = Math.Max(1, players);

        public int ReadyCount => _ready.Count;

        /// <summary>True once <paramref name="player"/> has pressed Ready.</summary>
        public bool IsReady(string player) => !string.IsNullOrEmpty(player) && _ready.Contains(player);
        public int ReadyNeeded => _needReady;

        /// <summary><paramref name="player"/> pressed Ready; the count starts when the last one has. False when the race is
        /// not holding, or that player was ready already.</summary>
        public bool Ready(string player)
        {
            if (State != Phase.Held || string.IsNullOrEmpty(player) || !_ready.Add(player)) return false;
            if (_ready.Count >= _needReady) State = Plan.CountdownSeconds > 0f ? Phase.Countdown : Phase.Racing;
            return true;
        }

        /// <summary>The host started the race (a party of squads, Docs/Voyages/ARK_RACE.md): a machine still holding starts
        /// its countdown now, whoever pressed Ready here. False when it was not holding.</summary>
        public bool StartNow()
        {
            if (State != Phase.Held) return false;
            State = Plan.CountdownSeconds > 0f ? Phase.Countdown : Phase.Racing;
            return true;
        }

        /// <summary>The Arks may move (racing or banking).</summary>
        public bool Moving => State is Phase.Racing or Phase.Banking;

        /// <summary>A share of the course speed for <paramref name="ark"/>: its hull's pace, 0 while held, stopped at
        /// Gullfold, out, or in Gullbone.</summary>
        public float Pace(int ark)
        {
            var e = Arks[ark];
            if (!Moving || e.Out || e.Finished || e.StopLeft > 0f || e.Anchored) return 0f;
            return PaceFor(e.Hull);
        }

        /// <summary>Speed follows the hull: <see cref="VoyageArkRacePlan.PaceAtOutLine"/> at the out line rising to
        /// <see cref="VoyageArkRacePlan.PaceAtFull"/> at a full hull.</summary>
        public float PaceFor(float hull)
        {
            float t = Plan.OutLine >= 1f ? 1f : (hull - Plan.OutLine) / (1f - Plan.OutLine);
            t = Math.Clamp(t, 0f, 1f);
            return Plan.PaceAtOutLine + (Plan.PaceAtFull - Plan.PaceAtOutLine) * t;
        }

        /// <summary><paramref name="ark"/> cannot be hit now: stopped over Gullfold's nucleus, or inside Gullbone.</summary>
        public bool Safe(int ark)
        {
            var e = Arks[ark];
            return e.StopLeft > 0f || e.Finished;
        }

        /// <summary><paramref name="ark"/>'s hull is now <paramref name="fraction"/>: below the out line it is out for good.
        /// True on the call it goes out. A safe Ark and a finished one are never knocked out.</summary>
        public bool SetHull(int ark, float fraction)
        {
            var e = Arks[ark];
            e.Hull = Math.Clamp(fraction, 0f, 1f);
            if (e.Out || e.Finished || e.StopLeft > 0f || State is Phase.Held or Phase.Countdown or Phase.Done) return false;
            if (e.Hull >= Plan.OutLine) return false;
            e.Out = true;
            e.OutAt = Clock;
            e.StopLeft = 0f;
            e.Anchored = false;
            if (AllSettled() && State == Phase.Racing) State = Phase.Done;
            return true;
        }

        /// <summary>The squad orders <paramref name="ark"/> to stop at Hookwater (true) or sail on (false). Only in
        /// Hookwater; false when the order changes nothing.</summary>
        public bool Anchor(int ark, bool stop)
        {
            var e = Arks[ark];
            if (e.Out || e.Finished || !Moving || e.Cell != ChoiceCell || e.Anchored == stop) return false;
            e.Anchored = stop;
            return true;
        }

        /// <summary><paramref name="ark"/>'s banked crystals (what its squad has flown home to it).</summary>
        public void SetHold(int ark, int crystals) => Arks[ark].Hold = Math.Max(0, crystals);

        /// <summary><paramref name="ark"/> reached cell <paramref name="cell"/> (1 Gullfold, 2 Hookwater, 3 Gullbone): the
        /// stop starts at Gullfold, the bank window at the first arrival in Gullbone. True when this call opened the bank
        /// window.</summary>
        public bool Arrive(int ark, int cell)
        {
            var e = Arks[ark];
            if (e.Out || e.Finished || !Moving || cell <= e.Cell) return false;
            e.Cell = Math.Min(FinishCell, cell);
            e.Anchored = false;
            if (e.Cell == StopCell) e.StopLeft = Plan.StopSeconds;
            if (e.Cell < FinishCell) return false;
            e.Finished = true;
            e.FinishedAt = Clock;
            e.StopLeft = 0f;
            if (State != Phase.Racing) return false;
            State = Phase.Banking;
            BankLeft = Plan.BankSeconds;
            return true;
        }

        /// <summary>Advance by <paramref name="dt"/> seconds. Returns true on the tick the phase changes.</summary>
        public bool Tick(float dt)
        {
            dt = Math.Max(0f, dt);
            var was = State;
            switch (State)
            {
                case Phase.Countdown:
                    CountdownLeft = Math.Max(0f, CountdownLeft - dt);
                    if (CountdownLeft <= 0f) State = Phase.Racing;
                    break;
                case Phase.Racing:
                case Phase.Banking:
                    Clock += dt;
                    foreach (var e in Arks)
                        if (e.StopLeft > 0f) e.StopLeft = Math.Max(0f, e.StopLeft - dt);
                    if (State == Phase.Banking)
                    {
                        BankLeft = Math.Max(0f, BankLeft - dt);
                        if (BankLeft <= 0f) State = Phase.Done;
                    }
                    break;
            }
            return State != was;
        }

        /// <summary>Every Ark is either out or in Gullbone.</summary>
        public bool AllSettled()
        {
            foreach (var e in Arks)
                if (!e.Out && !e.Finished) return false;
            return true;
        }

        /// <summary>The winning Ark's index: the most crystals among those not out, a tie to the first into Gullbone; -1
        /// when every Ark is out.</summary>
        public int Winner()
        {
            int best = -1;
            foreach (var e in Arks)
            {
                if (e.Out) continue;
                if (best < 0) { best = e.Index; continue; }
                var b = Arks[best];
                if (e.Score > b.Score || e.Score == b.Score && Earlier(e, b)) best = e.Index;
            }
            return best;
        }

        static bool Earlier(Entry a, Entry b)
        {
            if (a.Finished != b.Finished) return a.Finished;
            return a.Finished && a.FinishedAt < b.FinishedAt;
        }

        /// <summary>The Arks in finishing order: by score (out last), then by arrival.</summary>
        public List<Entry> Standings()
        {
            var list = new List<Entry>(Arks);
            list.Sort((a, b) =>
            {
                if (a.Out != b.Out) return a.Out ? 1 : -1;
                if (a.Score != b.Score) return b.Score.CompareTo(a.Score);
                if (Earlier(a, b)) return -1;
                if (Earlier(b, a)) return 1;
                return a.Index.CompareTo(b.Index);
            });
            return list;
        }
    }
}
