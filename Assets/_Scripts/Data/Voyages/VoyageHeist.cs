using System;
using System.Collections.Generic;

namespace CosmicShore.Data
{
    /// <summary>
    /// What a Heist asks at one difficulty (Docs/Voyages/HEIST_AND_LEVIATHAN.md section 1; Shombith, 2026-11-29, picked
    /// "Heist a rival Ark's heart" to replace the Crystal Run): how long her crew takes to sail off with her heart still
    /// in her, how long a dropped heart floats before it flies home to her, and how many crystals her hold spills when
    /// the heart is banked in the squad's Ark. The sea's own danger is <see cref="VoyageSeaDanger"/>'s.
    /// </summary>
    [Serializable]
    public struct VoyageHeistPlan
    {
        /// <summary>Seconds her heart may stay in her before her crew sails her off (the clock stops while it is out of
        /// her: without her heart she cannot run).</summary>
        public float Seconds;
        /// <summary>Seconds a dropped heart floats loose before it flies home to her.</summary>
        public float ReturnSeconds;
        /// <summary>Crystals her hold spills when her heart is banked (she goes dark and her hold bursts).</summary>
        public int Hold;

        static VoyageHeistPlan P(float seconds, float back, int hold) =>
            new() { Seconds = seconds, ReturnSeconds = back, Hold = hold };

        /// <summary>Difficulty 1 to 9: a long clock and a heart that floats a while at 1; a short clock, a heart that flies
        /// home fast and a richer hold at 9.</summary>
        public static VoyageHeistPlan[] Defaults() => new[]
        {
            P(150f, 14f, 12), P(145f, 13f, 14),
            P(140f, 12f, 18), P(130f, 11f, 20),
            P(125f, 10f, 24), P(120f, 9f, 26),
            P(110f, 8f, 30), P(105f, 7f, 32), P(100f, 6f, 36),
        };

        /// <summary>The row for <paramref name="difficulty"/> (clamped to 1-9; a short table repeats its last row).</summary>
        public static VoyageHeistPlan At(IReadOnlyList<VoyageHeistPlan> table, int difficulty)
        {
            if (table == null || table.Count == 0) table = Defaults();
            int i = Math.Min(table.Count, VoyageDifficulty.Clamp(difficulty)) - 1;
            var p = table[i];
            p.Seconds = Math.Max(20f, p.Seconds);
            p.ReturnSeconds = Math.Max(1f, p.ReturnSeconds);
            p.Hold = Math.Max(0, p.Hold);
            return p;
        }
    }

    /// <summary>
    /// The heist of a rival Ark's heart (pure; the run feeds it). The rules Shombith picked on 2026-11-29:
    /// <list type="bullet">
    /// <item>Her heart (the omni crystal in her reactor well) is <see cref="Phase.Guarded"/> in her while her crew walls
    /// her. Fly to it and it is <see cref="Phase.Carried"/> by that seat.</item>
    /// <item>A carrier who is silenced drops it: it floats <see cref="Phase.Loose"/> where it fell, for any seat to take,
    /// and flies home to her after <see cref="VoyageHeistPlan.ReturnSeconds"/>.</item>
    /// <item>Carried to the squad's own Ark, it is <see cref="Phase.Banked"/>: the heist is done and her hold bursts.</item>
    /// <item>Her clock runs only while her heart is in her. When it runs out her crew sails her off:
    /// <see cref="Phase.Escaped"/>.</item>
    /// </list>
    /// </summary>
    public sealed class VoyageHeist
    {
        public enum Phase { Guarded = 0, Carried = 1, Loose = 2, Banked = 3, Escaped = 4 }

        public VoyageHeistPlan Plan { get; }
        public Phase State { get; private set; }
        /// <summary>The seat carrying the heart (empty unless <see cref="Phase.Carried"/>).</summary>
        public string Carrier { get; private set; } = string.Empty;
        /// <summary>Seconds her clock has run (only while the heart is in her).</summary>
        public float Elapsed { get; private set; }
        /// <summary>Seconds the heart has floated loose since it was dropped.</summary>
        public float LooseFor { get; private set; }
        /// <summary>Times the heart was taken, dropped, and flew home to her.</summary>
        public int Grabs { get; private set; }
        public int Drops { get; private set; }
        public int Returns { get; private set; }

        readonly Dictionary<string, float> _carried = new();

        public VoyageHeist(VoyageHeistPlan plan) => Plan = plan;

        /// <summary>Seconds before her crew sails her off.</summary>
        public float Left => Math.Max(0f, Plan.Seconds - Elapsed);

        /// <summary>Seconds before a loose heart flies home (0 unless loose).</summary>
        public float ReturnLeft => State == Phase.Loose ? Math.Max(0f, Plan.ReturnSeconds - LooseFor) : 0f;

        /// <summary>The heist is decided (banked or escaped).</summary>
        public bool Decided => State is Phase.Banked or Phase.Escaped;

        /// <summary><paramref name="seat"/> may take the heart now (it is in her, or loose).</summary>
        public bool CanGrab => State is Phase.Guarded or Phase.Loose;

        /// <summary><paramref name="seat"/> takes the heart. False when it cannot be taken now.</summary>
        public bool Grab(string seat)
        {
            if (!CanGrab || string.IsNullOrEmpty(seat)) return false;
            State = Phase.Carried;
            Carrier = seat;
            LooseFor = 0f;
            Grabs++;
            return true;
        }

        /// <summary>The carrier is silenced (or gone): the heart floats loose where it fell. False when nobody carried it.</summary>
        public bool Drop()
        {
            if (State != Phase.Carried) return false;
            State = Phase.Loose;
            Carrier = string.Empty;
            LooseFor = 0f;
            Drops++;
            return true;
        }

        /// <summary>The carrier <paramref name="seat"/> reached the squad's Ark: the heart is banked. False otherwise.</summary>
        public bool Bank(string seat)
        {
            if (State != Phase.Carried || string.IsNullOrEmpty(seat) || seat != Carrier) return false;
            State = Phase.Banked;
            return true;
        }

        /// <summary>Advance by <paramref name="dt"/> seconds. Returns true on the tick the heist is decided by the clock,
        /// or the tick a loose heart flies home (<see cref="Returned"/> says which).</summary>
        public bool Tick(float dt)
        {
            Returned = false;
            if (Decided) return false;
            dt = Math.Max(0f, dt);
            switch (State)
            {
                case Phase.Guarded:
                    Elapsed += dt;
                    if (Elapsed >= Plan.Seconds)
                    {
                        State = Phase.Escaped;
                        return true;
                    }
                    return false;
                case Phase.Carried:
                    _carried.TryGetValue(Carrier, out float held);
                    _carried[Carrier] = held + dt;
                    return false;
                case Phase.Loose:
                    LooseFor += dt;
                    if (LooseFor < Plan.ReturnSeconds) return false;
                    State = Phase.Guarded;
                    LooseFor = 0f;
                    Returns++;
                    Returned = true;
                    return true;
            }
            return false;
        }

        /// <summary>True on the tick a loose heart flew home to her.</summary>
        public bool Returned { get; private set; }

        /// <summary>Seconds <paramref name="seat"/> carried the heart (the end board's Heart Runner).</summary>
        public float CarriedBy(string seat) =>
            !string.IsNullOrEmpty(seat) && _carried.TryGetValue(seat, out float s) ? s : 0f;

        /// <summary><paramref name="seat"/>'s share of all the carrying, 0-1.</summary>
        public float CarryShare(string seat)
        {
            float total = 0f;
            foreach (var s in _carried.Values) total += s;
            return total > 0f ? CarriedBy(seat) / total : 0f;
        }
    }
}
