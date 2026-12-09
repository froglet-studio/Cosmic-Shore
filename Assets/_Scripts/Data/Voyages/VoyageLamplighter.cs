using System;
using System.Collections.Generic;

namespace CosmicShore.Data
{
    /// <summary>The two paths of The Lamplighter at Lastlight (Docs/Voyages/LAMPLIGHTER.md; Shombith, 2026-12-08): mend
    /// the broken merchant Ark (Salvage) or strip her (Piracy). Values are fixed for serialization.</summary>
    public enum LampPath
    {
        Mend = 0,
        Strip = 1,
    }

    /// <summary>
    /// What The Lamplighter asks at one difficulty (Docs/Voyages/LAMPLIGHTER.md section 2): how many crystals of each element
    /// a mend banks in her, how many her burst hold spilled across the cell, how much of her hull is gone when she is met;
    /// where a strip breaks her, what her hold bursts with then, and the seconds before the Dark takes her either way.
    /// </summary>
    [Serializable]
    public struct VoyageLamplighterPlan
    {
        /// <summary>Mend: crystals of each of the four elements to bank in her hold.</summary>
        public int AskPerElement;
        /// <summary>Mend: loose crystals her burst hold spilled across the cell when the squad arrives.</summary>
        public int Spill;
        /// <summary>Mend: the share of her hull already gone when the squad arrives (0-0.9); banking regrows it.</summary>
        public float BrokenShare;
        /// <summary>Strip: her hull share at which she breaks (her Lamp falls out of her well).</summary>
        public float BreakAt;
        /// <summary>Strip: crystals her hold bursts with when she breaks.</summary>
        public int Hold;
        /// <summary>Seconds at her before the Dark takes her (she sinks into it; the voyage is lost).</summary>
        public float Seconds;

        static VoyageLamplighterPlan P(int ask, int spill, float broken, float breakAt, int hold, float seconds) =>
            new() { AskPerElement = ask, Spill = spill, BrokenShare = broken, BreakAt = breakAt, Hold = hold, Seconds = seconds };

        /// <summary>Difficulty 1 to 9: a small ask and a long clock at 1; at 9 more of each element, a tougher hull to break
        /// and a short clock, with a richer hold. Difficulty 3 asks six of each (Frogma Rev 180's mend).</summary>
        public static VoyageLamplighterPlan[] Defaults() => new[]
        {
            P(4, 30, 0.6f, 0.45f, 16, 300f), P(5, 34, 0.6f, 0.42f, 18, 290f),
            P(6, 40, 0.6f, 0.40f, 20, 280f), P(6, 40, 0.65f, 0.38f, 22, 270f),
            P(7, 44, 0.65f, 0.35f, 26, 260f), P(8, 48, 0.65f, 0.32f, 28, 250f),
            P(9, 52, 0.7f, 0.30f, 32, 240f), P(10, 56, 0.7f, 0.28f, 34, 230f), P(11, 60, 0.7f, 0.25f, 38, 220f),
        };

        /// <summary>The row for <paramref name="difficulty"/> (clamped to 1-9; a short table repeats its last row), sane:
        /// her spill always holds at least the ask of every element.</summary>
        public static VoyageLamplighterPlan At(IReadOnlyList<VoyageLamplighterPlan> table, int difficulty)
        {
            if (table == null || table.Count == 0) table = Defaults();
            int i = Math.Min(table.Count, VoyageDifficulty.Clamp(difficulty)) - 1;
            var p = table[i];
            p.AskPerElement = Math.Max(1, p.AskPerElement);
            p.Spill = Math.Max(p.Spill, p.AskPerElement * VoyageLamplighter.Elements.Length);
            p.BrokenShare = Math.Clamp(p.BrokenShare, 0f, 0.9f);
            p.BreakAt = Math.Clamp(p.BreakAt, 0.05f, 0.95f);
            p.Hold = Math.Max(0, p.Hold);
            p.Seconds = Math.Max(30f, p.Seconds);
            return p;
        }
    }

    /// <summary>
    /// The Lamplighter at Lastlight (pure; the run feeds it). Shombith's rules of 2026-12-08, as Frogma Rev 180 drew them:
    /// <list type="bullet">
    /// <item><b>Mend her</b> (Salvage): her burst hold lies spilled across the cell. A seat carries what it collects, and
    /// flying to her banks it in her; each element counts up to the plan's ask. Every element full: she relights
    /// (<see cref="Phase.Relit"/>).</item>
    /// <item><b>Strip her</b> (Piracy): break her plates. At <see cref="VoyageLamplighterPlan.BreakAt"/> of her hull she
    /// breaks (<see cref="Phase.Broken"/>): her hold bursts and her Lamp floats free. A seat takes it, a silenced carrier
    /// drops it where it is, and the carrier who reaches the squad's Ark banks it (<see cref="Phase.Banked"/>).</item>
    /// <item>Either way, her clock runs from the moment she is met; when it runs out the Dark takes her
    /// (<see cref="Phase.Lost"/>).</item>
    /// </list>
    /// What the crew feels about it is <see cref="MoraleShift"/>'s, settled at the dock (<see cref="CrewMorale"/>).
    /// </summary>
    public sealed class VoyageLamplighter
    {
        public enum Phase
        {
            /// <summary>She lies dark: a mend banks into her, a strip breaks her plates.</summary>
            Waiting = 0,
            /// <summary>Strip: she broke and her Lamp floats loose.</summary>
            Broken = 1,
            /// <summary>Strip: a seat carries her Lamp.</summary>
            Carried = 2,
            /// <summary>Mend: every element is full; she relights. Won.</summary>
            Relit = 3,
            /// <summary>Strip: her Lamp is banked in the squad's Ark. Won.</summary>
            Banked = 4,
            /// <summary>Her clock ran out: the Dark took her. Lost.</summary>
            Lost = 5,
        }

        /// <summary>The four elements a mend banks, in the order the HUD's petals stand.</summary>
        public static readonly Element[] Elements = { Element.Space, Element.Time, Element.Charge, Element.Mass };

        public LampPath Path { get; }
        public VoyageLamplighterPlan Plan { get; }
        public Phase State { get; private set; }
        /// <summary>Seconds her clock has run.</summary>
        public float Elapsed { get; private set; }
        /// <summary>The seat carrying her Lamp (empty unless <see cref="Phase.Carried"/>).</summary>
        public string Carrier { get; private set; } = string.Empty;
        public int Grabs { get; private set; }
        public int Drops { get; private set; }
        /// <summary>Crystals banked in her beyond what an element asked (they count on the end board, not to the mend).</summary>
        public int Surplus { get; private set; }

        readonly int[] _banked = new int[6];
        readonly Dictionary<string, int[]> _carried = new();

        public VoyageLamplighter(LampPath path, VoyageLamplighterPlan plan)
        {
            Path = path;
            Plan = plan;
        }

        public bool Decided => State is Phase.Relit or Phase.Banked or Phase.Lost;
        public bool Won => State is Phase.Relit or Phase.Banked;
        public float Left => Math.Max(0f, Plan.Seconds - Elapsed);

        /// <summary>Crystals of <paramref name="element"/> banked in her toward the ask (never above it).</summary>
        public int Banked(Element element) => IsElement(element) ? _banked[(int)element] : 0;

        /// <summary>Crystals banked toward the mend, all four elements.</summary>
        public int BankedTotal
        {
            get
            {
                int n = 0;
                foreach (var e in Elements) n += _banked[(int)e];
                return n;
            }
        }

        /// <summary>What the mend asks in all: the ask times the four elements.</summary>
        public int Goal => Plan.AskPerElement * Elements.Length;

        public bool Full(Element element) => Banked(element) >= Plan.AskPerElement;

        /// <summary>The elements still short of the ask.</summary>
        public int Short
        {
            get
            {
                int n = 0;
                foreach (var e in Elements) if (!Full(e)) n++;
                return n;
            }
        }

        /// <summary>Her mend so far, 0-1 (her hull regrows with it).</summary>
        public float MendShare => Goal <= 0 ? 1f : Math.Clamp((float)BankedTotal / Goal, 0f, 1f);

        static bool IsElement(Element e) => e is Element.Space or Element.Time or Element.Charge or Element.Mass;

        /// <summary>Mend: <paramref name="seat"/> collected a crystal of <paramref name="element"/>; it is carried until
        /// banked in her. False when not counted (a strip, decided, no seat, not one of the four).</summary>
        public bool Carry(string seat, Element element)
        {
            if (Path != LampPath.Mend || Decided || string.IsNullOrEmpty(seat) || !IsElement(element)) return false;
            if (!_carried.TryGetValue(seat, out var c)) _carried[seat] = c = new int[6];
            c[(int)element]++;
            return true;
        }

        /// <summary>Crystals <paramref name="seat"/> carries and has not banked in her.</summary>
        public int CarriedBy(string seat)
        {
            if (string.IsNullOrEmpty(seat) || !_carried.TryGetValue(seat, out var c)) return 0;
            int n = 0;
            foreach (var e in Elements) n += c[(int)e];
            return n;
        }

        /// <summary>A seat's crystals are lost (it was silenced: they fall back into the sea). Returns how many.</summary>
        public int Spill(string seat)
        {
            int n = CarriedBy(seat);
            if (n > 0) Array.Clear(_carried[seat], 0, 6);
            return n;
        }

        /// <summary>Mend: <paramref name="seat"/> reached her hold and banks everything it carries. Returns how many were
        /// banked (surplus included); <paramref name="filled"/> gets each element this bank filled, in order.</summary>
        public int Bank(string seat, List<Element> filled = null)
        {
            filled?.Clear();
            if (Path != LampPath.Mend || Decided || string.IsNullOrEmpty(seat) || !_carried.TryGetValue(seat, out var c))
                return 0;
            int n = 0;
            foreach (var e in Elements)
            {
                int i = (int)e, have = c[i];
                if (have <= 0) continue;
                bool was = Full(e);
                int need = Math.Max(0, Plan.AskPerElement - _banked[i]);
                int take = Math.Min(need, have);
                _banked[i] += take;
                Surplus += have - take;
                n += have;
                c[i] = 0;
                if (!was && Full(e)) filled?.Add(e);
            }
            if (Short == 0) State = Phase.Relit;
            return n;
        }

        /// <summary>Strip: her hull now stands at <paramref name="share"/> (0-1). True on the call she breaks.</summary>
        public bool Hull(float share)
        {
            if (Path != LampPath.Strip || State != Phase.Waiting) return false;
            if (share > Plan.BreakAt) return false;
            State = Phase.Broken;
            return true;
        }

        /// <summary>Strip: <paramref name="seat"/> takes her loose Lamp. False when it is not loose.</summary>
        public bool Grab(string seat)
        {
            if (Path != LampPath.Strip || State != Phase.Broken || string.IsNullOrEmpty(seat)) return false;
            State = Phase.Carried;
            Carrier = seat;
            Grabs++;
            return true;
        }

        /// <summary>Strip: the carrier is silenced (or gone): the Lamp floats loose where it fell.</summary>
        public bool Drop()
        {
            if (State != Phase.Carried) return false;
            State = Phase.Broken;
            Carrier = string.Empty;
            Drops++;
            return true;
        }

        /// <summary>Strip: the carrier <paramref name="seat"/> reached the squad's Ark: the Lamp is banked. Won.</summary>
        public bool BankLamp(string seat)
        {
            if (State != Phase.Carried || string.IsNullOrEmpty(seat) || seat != Carrier) return false;
            State = Phase.Banked;
            return true;
        }

        /// <summary>Advance her clock by <paramref name="dt"/> seconds. True on the tick the Dark takes her.</summary>
        public bool Tick(float dt)
        {
            if (Decided) return false;
            Elapsed += Math.Max(0f, dt);
            if (Elapsed < Plan.Seconds) return false;
            State = Phase.Lost;
            Carrier = string.Empty;
            return true;
        }

        /// <summary>
        /// What a pilot of <paramref name="faction"/> feels at the dock about a WON Lamplighter, whether they flew or sat on
        /// the bench: the whole Ark hears what was done to her (Shombith, 2026-12-08: "Piracy mission gets you more pay but
        /// loses massive morale in the pilots who are not pirates but in the salvage mission pay is less and morale loss is
        /// also low"; Frogma Rev 180's mood list). A lost voyage moves nobody by this.
        /// <list type="bullet">
        /// <item>Mend: pirates and thieves grumble (-1, a fat purse left in the dark), merchants and the Ark's helpers are
        /// glad (+1), everyone else shrugs (0).</item>
        /// <item>Strip: pirates +2, thieves +1; every other house takes it hard: merchants -4 (she was one of theirs),
        /// aristocrats, priests, diplomats, first responders and preservationists -3, the rest -2.</item>
        /// </list>
        /// </summary>
        public static int MoraleShift(LampPath path, FactionType faction)
        {
            if (faction == FactionType.None) return 0;
            if (path == LampPath.Mend)
                return faction switch
                {
                    FactionType.Pirate or FactionType.Thief => -1,
                    FactionType.Merchant or FactionType.FirstResponder or FactionType.Diplomat => 1,
                    _ => 0,
                };
            return faction switch
            {
                FactionType.Pirate => 2,
                FactionType.Thief => 1,
                FactionType.Merchant => -4,
                FactionType.Aristocrat or FactionType.Priest or FactionType.Diplomat or FactionType.FirstResponder
                    or FactionType.Preservationist => -3,
                _ => -2,
            };
        }

        /// <summary>The path a voyage type sails (the job template id), or null when it is no Lamplighter type.</summary>
        public static LampPath? PathOf(string type) => type switch
        {
            MendJobId => LampPath.Mend,
            StripJobId => LampPath.Strip,
            _ => null,
        };

        /// <summary>The two paths' job templates (Docs/Voyages/voyage_slice.json).</summary>
        public const string MendJobId = "job.wreck.mend";
        public const string StripJobId = "job.wreck.strip";
    }
}
