using System;
using System.Collections.Generic;

namespace CosmicShore.Data
{
    /// <summary>What a pilot wants from a voyage (Docs/Voyages/CREW_MORALE.md). Fixed for a pilot; values are fixed for
    /// serialization.</summary>
    public enum PilotDrive
    {
        None = 0,
        /// <summary>Hard fights won: met by a win at <see cref="CrewMorale.GloryDifficulty"/> or more.</summary>
        Glory = 1,
        /// <summary>A haul: met by a won Salvage or Heist.</summary>
        Plunder = 2,
        /// <summary>The Ark and its people safe: met by a won Escort or Hold.</summary>
        Duty = 3,
        /// <summary>Somewhere new: met by a win at a place the last voyage did not go.</summary>
        Wanderlust = 4,
        /// <summary>Their own people: met by a win beside a pilot of their faction type.</summary>
        Kinship = 5,
        /// <summary>A rival beaten: met by a won Bounty.</summary>
        Vendetta = 6,
    }

    /// <summary>How a pilot takes what happens (Docs/Voyages/CREW_MORALE.md). Values are fixed for serialization.</summary>
    public enum PilotTemper
    {
        None = 0,
        /// <summary>Every loss is halved.</summary>
        Steadfast = 1,
        /// <summary>Every gain and loss is doubled.</summary>
        Fickle = 2,
        /// <summary>A voyage that is not won costs 1 more.</summary>
        Cautious = 3,
        /// <summary>Two voyages on the bench in a row cost 1 (never below Uneasy).</summary>
        Proud = 4,
        /// <summary>A voyage of difficulty 1 to 3 costs 1.</summary>
        Hothead = 5,
        /// <summary>Rests on the bench every voyage, not every second.</summary>
        Easygoing = 6,
    }

    /// <summary>A morale's name: Restless 1-3, Uneasy 4-5, Content 6-8, Devoted 9-10. Values are fixed.</summary>
    public enum MoraleBand
    {
        Gone = 0,
        Restless = 1,
        Uneasy = 2,
        Content = 3,
        Devoted = 4,
    }

    /// <summary>The kind of work a voyage was, as the crew's drives read it. Values are fixed for serialization.</summary>
    public enum CrewWork
    {
        None = 0,
        Salvage = 1,
        Escort = 2,
        Hold = 3,
        Bounty = 4,
        Heist = 5,
        Leviathan = 6,
        /// <summary>The Lamplighter at Lastlight, mended (Salvage): <see cref="VoyageLamplighter.MoraleShift"/>.</summary>
        LampMend = 7,
        /// <summary>The Lamplighter at Lastlight, stripped (Piracy): <see cref="VoyageLamplighter.MoraleShift"/>.</summary>
        LampStrip = 8,
    }

    /// <summary>Why a pilot's morale moved at the dock; several at once. Values are fixed for serialization.</summary>
    [Flags]
    public enum MoraleReason
    {
        None = 0,
        Keen = 1,
        Reluctant = 2,
        Won = 4,
        Failed = 8,
        ArkLost = 16,
        DriveMet = 32,
        Rested = 64,
        BenchedTwice = 128,
        TooEasy = 256,
        Shaken = 512,
        Joined = 1024,
        /// <summary>What was done to the Lamplighter, felt by the whole Ark (<see cref="VoyageLamplighter.MoraleShift"/>).</summary>
        Conscience = 2048,
    }

    /// <summary>One change in a pilot's morale, kept for their file.</summary>
    [Serializable]
    public class MoraleChange
    {
        public int Voyage;
        public string Name;
        public int Delta;
        public MoraleReason Why;
    }

    /// <summary>One crew pilot's morale.</summary>
    [Serializable]
    public class PilotMorale
    {
        public string Id;
        public int Morale = CrewMorale.Start;
        /// <summary>Voyages in a row spent on the bench.</summary>
        public int Bench;
        /// <summary>The captain asked them to rest the next voyage: on the bench it rests them at once.</summary>
        public bool Rest;
        /// <summary>Came aboard since the last voyage docked.</summary>
        public bool New;
        public List<MoraleChange> History = new();
    }

    /// <summary>A pilot who left the Ark, or was let go.</summary>
    [Serializable]
    public class FormerPilot
    {
        public string Id;
        public string PaintedKey;
        public string Name;
        public string CallsignId;
        /// <summary>The house they flew for, as the crew page names it.</summary>
        public string House;
        /// <summary>The voyage after which they went.</summary>
        public string After;
        /// <summary>True when the captain let them go; false when they left of their own will.</summary>
        public bool LetGo;
        /// <summary>The pilot's record as JSON, so the same person can be met again.</summary>
        public string Record;
    }

    /// <summary>A pilot asking for a bunk.</summary>
    [Serializable]
    public class JoinRequest
    {
        /// <summary>The painted pilot's key (<see cref="PilotRecord.PaintedKey"/>).</summary>
        public string Key;
        /// <summary>True for one who left a beaten rival crew; false for one a voyage impressed.</summary>
        public bool Defector;
        /// <summary>The voyage that impressed them, or the rival crew they left.</summary>
        public string From;
        /// <summary>The morale they come aboard with.</summary>
        public int Morale = CrewMorale.JoinMorale;
        /// <summary>Voyages they still wait for an answer.</summary>
        public int Waits = CrewMorale.RequestWaits;
    }

    /// <summary>The crew's morale as this device knows it (kept by <c>CrewMoraleStore</c>).</summary>
    [Serializable]
    public class CrewMoraleState
    {
        public int Version = 1;
        /// <summary>Voyages decided since the record began.</summary>
        public int Voyages;
        /// <summary>How many pilots the Ark sleeps. 0 until the crew is first seen.</summary>
        public int Bunks;
        /// <summary>Where the last decided voyage went (a display name).</summary>
        public string LastTo;
        public List<PilotMorale> Pilots = new();
        public List<FormerPilot> Former = new();
        public List<JoinRequest> Requests = new();

        public PilotMorale Of(string id)
        {
            if (string.IsNullOrEmpty(id) || Pilots == null) return null;
            foreach (var p in Pilots)
                if (p != null && p.Id == id) return p;
            return null;
        }

        public void Normalize()
        {
            Pilots ??= new List<PilotMorale>();
            Former ??= new List<FormerPilot>();
            Requests ??= new List<JoinRequest>();
            Pilots.RemoveAll(p => p == null || string.IsNullOrEmpty(p.Id));
            foreach (var p in Pilots)
            {
                p.History ??= new List<MoraleChange>();
                p.Morale = Math.Clamp(p.Morale, 1, CrewMorale.Max);
            }
        }
    }

    /// <summary>One seat of a decided voyage.</summary>
    public struct CrewMoraleSeat
    {
        public string PilotId;
        public PilotMood Mood;
        public FactionType Faction;
    }

    /// <summary>A decided voyage, as the crew's morale reads it.</summary>
    public struct CrewVoyage
    {
        public string Name;
        public string To;
        public int Difficulty;
        public bool Won;
        public bool ArkLost;
        public CrewWork Work;
        /// <summary>The rival crew beaten (a Bounty), for a defector's line.</summary>
        public string Rival;
    }

    /// <summary>
    /// The crew morale rules (Docs/Voyages/CREW_MORALE.md; Shombith, 2026-11-29: "They should leave if they are used in
    /// voyages where they are reluctant to go, they should have personalities ... some pilot can be impressed by you and
    /// send you an request to join your ark at the end of the voyages"). Morale is 1 to 10 and moves only when a voyage is
    /// decided (<see cref="Settle"/>): never mid-voyage. Pure: no Unity, no stores.
    /// </summary>
    public static class CrewMorale
    {
        public const int Max = 10, Start = 6, RestTo = 6, ProudFloor = 4, JoinMorale = 7, DefectorMorale = 4;
        public const int MaxGain = 2, MaxLoss = 4, GloryDifficulty = 7, EasyDifficulty = 3, ImpressDifficulty = 5;
        public const int RequestWaits = 3, MaxRequests = 3, HistoryKept = 3, CrewFloor = 3, MinBunks = 8, SpareBunks = 2;

        public static MoraleBand Band(int morale) =>
            morale <= 0 ? MoraleBand.Gone : morale <= 3 ? MoraleBand.Restless : morale <= 5 ? MoraleBand.Uneasy
            : morale <= 8 ? MoraleBand.Content : MoraleBand.Devoted;

        /// <summary>One more reluctant voyage and they leave.</summary>
        public static bool ThinkingOfLeaving(int morale) => Band(morale) == MoraleBand.Restless;

        // FNV-1a: the same person has the same drive and temper on every device.
        static uint Hash(string s)
        {
            uint h = 2166136261;
            if (s != null)
                foreach (char c in s)
                {
                    h ^= c;
                    h *= 16777619;
                }
            return h;
        }

        static string SeedOf(PilotRecord pilot) =>
            pilot == null ? null : string.IsNullOrEmpty(pilot.PaintedKey) ? pilot.Id : pilot.PaintedKey;

        public static PilotDrive DriveOf(string seed) => (PilotDrive)(1 + Hash(seed) % 6);
        public static PilotTemper TemperOf(string seed) => (PilotTemper)(1 + Hash(seed) / 7 % 6);
        public static PilotDrive DriveOf(PilotRecord pilot) => pilot == null ? PilotDrive.None : DriveOf(SeedOf(pilot));
        public static PilotTemper TemperOf(PilotRecord pilot) => pilot == null ? PilotTemper.None : TemperOf(SeedOf(pilot));

        /// <summary>The bunks an Ark first seen with <paramref name="crew"/> pilots has: room for two more, eight at least.</summary>
        public static int BunksFor(int crew) => Math.Max(MinBunks, crew + SpareBunks);

        /// <summary>Whether <paramref name="voyage"/>, won, gave a pilot of <paramref name="drive"/> what they want.</summary>
        public static bool DriveMet(PilotDrive drive, in CrewVoyage voyage, FactionType own, IReadOnlyList<CrewMoraleSeat> seats,
            string pilotId, string lastTo)
        {
            if (!voyage.Won) return false;
            switch (drive)
            {
                case PilotDrive.Glory: return voyage.Difficulty >= GloryDifficulty;
                case PilotDrive.Plunder: return voyage.Work is CrewWork.Salvage or CrewWork.Heist or CrewWork.LampStrip;
                case PilotDrive.Duty: return voyage.Work is CrewWork.Escort or CrewWork.Hold;
                case PilotDrive.Vendetta: return voyage.Work == CrewWork.Bounty;
                case PilotDrive.Wanderlust: return !string.IsNullOrEmpty(voyage.To) && voyage.To != lastTo;
                case PilotDrive.Kinship:
                    if (own == FactionType.None || seats == null) return false;
                    foreach (var s in seats)
                        if (s.PilotId != pilotId && s.Faction == own) return true;
                    return false;
                default: return false;
            }
        }

        /// <summary>What a seated pilot's morale moves by, and why.</summary>
        public static int SeatDelta(PilotDrive drive, PilotTemper temper, PilotMood mood, in CrewVoyage voyage, bool driveMet,
            out MoraleReason why)
        {
            int gain = 0, loss = 0;
            why = MoraleReason.None;
            if (mood == PilotMood.Keen) { gain++; why |= MoraleReason.Keen; }
            if (mood is PilotMood.Reluctant or PilotMood.Refuses) { loss += 2; why |= MoraleReason.Reluctant; }
            if (voyage.ArkLost) { loss += 2; why |= MoraleReason.ArkLost; }
            else if (voyage.Won) { gain++; why |= MoraleReason.Won; }
            else { loss++; why |= MoraleReason.Failed; }
            if (driveMet) { gain++; why |= MoraleReason.DriveMet; }
            if (temper == PilotTemper.Hothead && voyage.Difficulty <= EasyDifficulty) { loss++; why |= MoraleReason.TooEasy; }
            if (temper == PilotTemper.Cautious && !voyage.Won) { loss++; why |= MoraleReason.Shaken; }
            if (temper == PilotTemper.Fickle) { gain *= 2; loss *= 2; }
            if (temper == PilotTemper.Steadfast) loss /= 2;
            return Math.Clamp(gain - loss, -MaxLoss, MaxGain);
        }

        /// <summary>What a won Lamplighter does to a pilot of <paramref name="faction"/> on top of their seat or bench
        /// (0 for any other voyage, and for a lost one).</summary>
        public static int ConscienceShift(in CrewVoyage voyage, FactionType faction)
        {
            if (!voyage.Won) return 0;
            return voyage.Work switch
            {
                CrewWork.LampMend => VoyageLamplighter.MoraleShift(LampPath.Mend, faction),
                CrewWork.LampStrip => VoyageLamplighter.MoraleShift(LampPath.Strip, faction),
                _ => 0,
            };
        }

        /// <summary>What a benched pilot's morale moves by: rest brings them up to <see cref="RestTo"/>, pride wears.</summary>
        public static int BenchDelta(PilotTemper temper, int morale, int benchInARow, bool asked, out MoraleReason why)
        {
            why = MoraleReason.None;
            bool second = benchInARow > 0 && benchInARow % 2 == 0;
            if (temper == PilotTemper.Proud && second && morale > ProudFloor && !asked)
            {
                why = MoraleReason.BenchedTwice;
                return -1;
            }
            if (morale < RestTo && (asked || second || temper == PilotTemper.Easygoing))
            {
                why = MoraleReason.Rested;
                return 1;
            }
            return 0;
        }

        /// <summary>One pilot's line of a settled voyage.</summary>
        public struct Line
        {
            public string PilotId;
            public int Delta;
            public MoraleReason Why;
            public bool Left;
        }

        /// <summary>
        /// A voyage was decided: move every crew pilot's morale and say who leaves. A seated pilot who was Restless and
        /// sailed Reluctant leaves, and so does one whose morale reaches 0; never the captain, and never when the crew
        /// would fall under <see cref="CrewFloor"/>. Requests wait one voyage less, and a won voyage may bring a new one
        /// from <paramref name="pool"/> (painted pilots' keys not in the crew). The caller takes who left out of the crew.
        /// </summary>
        public static List<Line> Settle(CrewMoraleState state, IReadOnlyList<PilotRecord> crew, IReadOnlyList<CrewMoraleSeat> seats,
            in CrewVoyage voyage, string captainId, IReadOnlyList<string> pool)
        {
            var lines = new List<Line>();
            if (state == null || crew == null) return lines;
            state.Normalize();
            state.Voyages++;
            int aboard = crew.Count;
            foreach (var pilot in crew)
            {
                if (pilot == null || string.IsNullOrEmpty(pilot.Id)) continue;
                var m = state.Of(pilot.Id);
                if (m == null)
                {
                    m = new PilotMorale { Id = pilot.Id };
                    state.Pilots.Add(m);
                }
                var drive = DriveOf(pilot);
                var temper = TemperOf(pilot);
                int seat = -1;
                if (seats != null)
                    for (int i = 0; i < seats.Count; i++)
                        if (seats[i].PilotId == pilot.Id) seat = i;
                int delta;
                MoraleReason why;
                bool leaves = false;
                if (seat >= 0)
                {
                    var s = seats[seat];
                    bool met = DriveMet(drive, voyage, s.Faction, seats, pilot.Id, state.LastTo);
                    delta = SeatDelta(drive, temper, s.Mood, voyage, met, out why);
                    leaves = (ThinkingOfLeaving(m.Morale) && s.Mood is PilotMood.Reluctant or PilotMood.Refuses) || m.Morale + delta <= 0;
                    m.Bench = 0;
                }
                else
                {
                    m.Bench++;
                    delta = BenchDelta(temper, m.Morale, m.Bench, m.Rest, out why);
                }
                // The Lamplighter: the whole Ark hears what was done to her, seated or benched (Docs/Voyages/LAMPLIGHTER.md
                // section 4). A pilot it brings to 0 leaves at the dock.
                int conscience = ConscienceShift(voyage, pilot.FactionType);
                if (conscience != 0)
                {
                    delta += conscience;
                    why |= MoraleReason.Conscience;
                    leaves |= m.Morale + delta <= 0;
                }
                m.Rest = false;
                m.New = false;
                if (leaves && (pilot.Id == captainId || aboard <= CrewFloor)) leaves = false;
                int before = m.Morale;
                m.Morale = Math.Clamp(before + delta, 1, Max);
                delta = m.Morale - before;
                if (leaves) aboard--;
                if (delta != 0 || leaves)
                {
                    m.History.Insert(0, new MoraleChange { Voyage = state.Voyages, Name = voyage.Name ?? string.Empty, Delta = delta, Why = why });
                    if (m.History.Count > HistoryKept) m.History.RemoveRange(HistoryKept, m.History.Count - HistoryKept);
                    lines.Add(new Line { PilotId = pilot.Id, Delta = delta, Why = why, Left = leaves });
                }
            }

            for (int i = state.Requests.Count - 1; i >= 0; i--)
                if (state.Requests[i] == null || --state.Requests[i].Waits <= 0) state.Requests.RemoveAt(i);
            if (voyage.Won && pool != null && pool.Count > 0)
            {
                bool defector = voyage.Work == CrewWork.Bounty;
                if ((defector || voyage.Difficulty >= ImpressDifficulty) && state.Requests.Count < MaxRequests)
                {
                    string key = Pick(pool, state, voyage.Name);
                    if (key != null)
                        state.Requests.Add(new JoinRequest
                        {
                            Key = key,
                            Defector = defector,
                            From = defector && !string.IsNullOrEmpty(voyage.Rival) ? voyage.Rival : voyage.Name ?? string.Empty,
                            Morale = defector ? DefectorMorale : JoinMorale,
                        });
                }
            }
            if (!string.IsNullOrEmpty(voyage.To)) state.LastTo = voyage.To;
            return lines;
        }

        // One of the pool nobody has asked from and who never left, picked by the voyage's number and name.
        static string Pick(IReadOnlyList<string> pool, CrewMoraleState state, string name)
        {
            int start = (int)(Hash(name + state.Voyages) % (uint)pool.Count);
            for (int i = 0; i < pool.Count; i++)
            {
                string key = pool[(start + i) % pool.Count];
                if (string.IsNullOrEmpty(key)) continue;
                bool taken = false;
                foreach (var r in state.Requests) taken |= r != null && r.Key == key;
                foreach (var f in state.Former) taken |= f != null && f.PaintedKey == key;
                if (!taken) return key;
            }
            return null;
        }
    }
}
