using System;
using System.Collections.Generic;

namespace CosmicShore.Data
{
    /// <summary>
    /// What a Leviathan voyage asks at one difficulty (Docs/Voyages/HEIST_AND_LEVIATHAN.md section 2; Shombith,
    /// 2026-11-29: "I want the kaiju the leviathan one too"): how much the Leviathan grows each cell it follows the Ark
    /// into, and how long it stands at the destination before it sinks back into the deep.
    /// </summary>
    [Serializable]
    public struct VoyageLeviathanPlan
    {
        /// <summary>The Leviathan's growth each time the Ark enters a new cell (1 = it stays the size it was born).</summary>
        public float GrowPerCell;
        /// <summary>Seconds it stands at the destination, cornered, before it escapes into the deep.</summary>
        public float StandSeconds;

        static VoyageLeviathanPlan P(float grow, float stand) => new() { GrowPerCell = grow, StandSeconds = stand };

        /// <summary>Difficulty 1 to 9: it barely grows and stands long at 1; it grows fast and stands briefly at 9.</summary>
        public static VoyageLeviathanPlan[] Defaults() => new[]
        {
            P(1.04f, 150f), P(1.05f, 140f),
            P(1.06f, 130f), P(1.07f, 120f),
            P(1.08f, 115f), P(1.09f, 110f),
            P(1.10f, 100f), P(1.11f, 95f), P(1.12f, 90f),
        };

        /// <summary>The row for <paramref name="difficulty"/> (clamped to 1-9; a short table repeats its last row).</summary>
        public static VoyageLeviathanPlan At(IReadOnlyList<VoyageLeviathanPlan> table, int difficulty)
        {
            if (table == null || table.Count == 0) table = Defaults();
            int i = Math.Min(table.Count, VoyageDifficulty.Clamp(difficulty)) - 1;
            var p = table[i];
            p.GrowPerCell = Math.Max(1f, Math.Min(1.5f, p.GrowPerCell));
            p.StandSeconds = Math.Max(20f, p.StandSeconds);
            return p;
        }
    }

    /// <summary>
    /// The Leviathan that shadows the Ark (pure; the run feeds it). The rules Shombith asked for on 2026-11-29:
    /// <list type="bullet">
    /// <item>It wakes as the Ark sets sail and <see cref="Phase.Shadowing"/> follows her through every cell, growing as
    /// it goes, and eats her hull. The squad lures it off her with their own trails: it goes for a trail within its
    /// lure reach before her plates.</item>
    /// <item>At the destination it is <see cref="Phase.Cornered"/>: it stands and fights on a clock.</item>
    /// <item>Felled anywhere, it is <see cref="Phase.Felled"/> and the voyage is done. When the clock at the destination
    /// runs out it <see cref="Phase.Escaped"/> into the deep. The Ark falling ends it as it ends every voyage.</item>
    /// </list>
    /// </summary>
    public sealed class VoyageLeviathan
    {
        public enum Phase { Shadowing = 0, Cornered = 1, Felled = 2, Escaped = 3 }

        public VoyageLeviathanPlan Plan { get; }
        public Phase State { get; private set; }
        /// <summary>Seconds it has stood at the destination.</summary>
        public float Stood { get; private set; }
        /// <summary>Seconds it chased a trail instead of the Ark, and seconds it went for her hull.</summary>
        public float LuredSeconds { get; private set; }
        public float HullSeconds { get; private set; }
        /// <summary>Cells it has grown into.</summary>
        public int Grown { get; private set; }

        readonly Dictionary<string, float> _lured = new();

        public VoyageLeviathan(VoyageLeviathanPlan plan) => Plan = plan;

        public bool Decided => State is Phase.Felled or Phase.Escaped;

        /// <summary>Seconds before it escapes (the full stand until it is cornered).</summary>
        public float Left => Math.Max(0f, Plan.StandSeconds - Stood);

        /// <summary>The share of its hunting spent on the squad's trails, 0-1 (1 before it has hunted at all).</summary>
        public float LuredShare => LuredSeconds + HullSeconds > 0f ? LuredSeconds / (LuredSeconds + HullSeconds) : 1f;

        /// <summary>The Ark entered another cell with it following: the growth it takes now (1 once it is decided or
        /// cornered).</summary>
        public float EnterCell()
        {
            if (State != Phase.Shadowing) return 1f;
            Grown++;
            return Plan.GrowPerCell;
        }

        /// <summary>The Ark reached the destination: it turns to fight.</summary>
        public void Corner()
        {
            if (State == Phase.Shadowing) State = Phase.Cornered;
        }

        /// <summary>It died: felled.</summary>
        public bool Fell()
        {
            if (Decided) return false;
            State = Phase.Felled;
            return true;
        }

        /// <summary>
        /// Advance by <paramref name="dt"/> seconds. <paramref name="luredBy"/> is the seat whose trail it chases now
        /// (empty when it goes for the Ark, null when it hunts nothing). Returns true on the tick it escapes.
        /// </summary>
        public bool Tick(float dt, string luredBy)
        {
            if (Decided) return false;
            dt = Math.Max(0f, dt);
            if (luredBy != null)
            {
                if (luredBy.Length == 0) HullSeconds += dt;
                else
                {
                    LuredSeconds += dt;
                    _lured.TryGetValue(luredBy, out float s);
                    _lured[luredBy] = s + dt;
                }
            }
            if (State != Phase.Cornered) return false;
            Stood += dt;
            if (Stood < Plan.StandSeconds) return false;
            State = Phase.Escaped;
            return true;
        }

        /// <summary><paramref name="seat"/>'s share of the luring, 0-1 (the end board's Lure).</summary>
        public float LureShare(string seat)
        {
            if (string.IsNullOrEmpty(seat) || LuredSeconds <= 0f) return 0f;
            return _lured.TryGetValue(seat, out float s) ? s / LuredSeconds : 0f;
        }
    }
}
