using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Redline's garden ruins (REDLINE.md section 4b): Spearline's seven ruin kinds (<see cref="SpearlineRuins"/>, called,
    /// never copied) laid round Redline's own lap, one to a leg between gates. Plain prisms with the game's own rules:
    /// nothing here reads or writes a vessel, but a Manta that strays into one pays for the prism (since 2026-12-09 a hit
    /// also bleeds its Soar, <c>MantaVesselChangeSpeedByPrism.momentumRetained</c>), so the ruins are what make the line
    /// worth reading.
    ///
    /// <para><b>Every rung has its own garden (2026-12-09).</b> Before, only I4 had ruins and I1-I3 were the same open
    /// loop with a different corner mix. Now each rung adds kinds, and its lane is never narrower than its own mouth:</para>
    /// <code>
    ///   I1  the arbour   arches, a tunnel, vines (3 legs)      lane 110 u (the mouth)   they wrap the line: fly through flat out
    ///   I2  the garden   + flower head, wall (5 legs)          lane  88 u               the first doorway across the leg
    ///   I3  the maze     + the 3D maze of bars (6 legs)        lane  72 u               a lattice to hold the line through
    ///   I4  the ruins    + the turning wheel (all 7 legs)      lane  60 u               time the wheel's gap
    /// </code>
    ///
    /// <para>What Redline adds is <see cref="Hide"/>: a ruin prism is left out where it would stand on one of the
    /// lap's Time crystals (I4 sets them 70 u inside the apexes, just outside the lane) or inside the nucleus, or where it
    /// reaches within <see cref="ChordClearance"/> of the straight line between two mouths (the line the rivals aim
    /// down, and the one a pilot cuts); a wheel whose sweep reaches a crystal is left out whole, and so is every ruin of
    /// a kind the rung does not have. The parts list itself is never edited, so a wheel's part indices stay true.</para>
    ///
    /// <para>Pure: a function of the lap and the rung, so every peer lays the same ruins from the broadcast course and
    /// <c>RedlineRuinsTests</c> holds it (headless: <c>Tools/Build/redline_course_harness</c>).</para>
    /// </summary>
    public static class RedlineRuins
    {
        /// <summary>The kinds that wrap round the line and never cross it: arches, a tube, vines. I1's whole garden.</summary>
        static readonly int Wraps = Bit(SpearlineRuins.Pergola) | Bit(SpearlineRuins.Tunnel) | Bit(SpearlineRuins.Vines);

        static int Bit(int kind) => 1 << kind;

        /// <summary>The ruin kinds each rung stands, I1..I4, one bit a <see cref="SpearlineRuins"/> kind.</summary>
        static readonly int[] KindsByRung =
        {
            Wraps,
            Wraps | Bit(SpearlineRuins.FlowerHead) | Bit(SpearlineRuins.Wall),
            Wraps | Bit(SpearlineRuins.FlowerHead) | Bit(SpearlineRuins.Wall) | Bit(SpearlineRuins.Maze),
            (1 << SpearlineRuins.KindCount) - 1,
        };

        static int Rung(int intensity) => Mathf.Clamp(intensity, 1, KindsByRung.Length);

        /// <summary>Does rung <paramref name="intensity"/> stand ruins of <paramref name="kind"/>?</summary>
        public static bool RungHas(int intensity, int kind) => (KindsByRung[Rung(intensity) - 1] & Bit(kind)) != 0;

        /// <summary>The clear lane's radius at <paramref name="intensity"/>: Spearline's 60 u, widened to the rung's own
        /// mouth where that is wider (110 / 88 / 72 / 60 u), so no rung asks for a tighter pass between gates than its
        /// gates do.</summary>
        public static float LaneRadius(int intensity) =>
            Mathf.Max(SpearlineRuins.LaneRadius, RedlineCourse.ForIntensity(Rung(intensity)).RingRadius);

        /// <summary>No standing ruin prism reaches nearer than this (u) to the straight line between two mouths: a Manta
        /// that cuts a leg straight, as the rivals' race line does, flies clear. Wider than its own hull, narrower than
        /// the curve's lane, so the ruins still close in on a line that strays.</summary>
        public const float ChordClearance = 30f;

        /// <summary>Spearline's rung at Redline's own lane for <paramref name="intensity"/>.</summary>
        public static SpearlineRuinSettings Settings(int intensity) =>
            SpearlineRuins.ForIntensity(4).With(LaneRadius(intensity), SpearlineRuins.MinLegLength, SpearlineRuins.RingMargin);

        /// <summary>No ruin prism stands nearer than this (u) to a Time crystal's place: the crystal stays in the open
        /// and can be taken without touching a ruin.</summary>
        public const float CrystalClearance = 40f;

        /// <summary>No ruin prism stands nearer than this (u) to the cell's centre: the nucleus body is 392 u
        /// (Nucleus.prefab at scale 400), and a leg's chord may dip inside the course's 480 u keep-out.</summary>
        public const float NucleusClearance = 410f;

        /// <summary>Every ruin prism of <paramref name="lap"/> at <paramref name="intensity"/>, the turning ones named in
        /// <paramref name="wheels"/>, and for each part whether Redline leaves it out (<paramref name="hidden"/>, one entry
        /// a part). Clears all three lists first.</summary>
        public static void Lay(IReadOnlyList<RaceGate> lap, int intensity, IReadOnlyList<Vector3> crystals,
                               List<SpearlineRuinPart> parts, List<SpearlineRuinWheel> wheels, List<bool> hidden)
        {
            parts.Clear();
            wheels.Clear();
            hidden.Clear();
            if (lap == null || lap.Count < 3) return;
            SpearlineRuins.Lay(lap, Settings(intensity), parts, wheels);
            Hide(parts, wheels, crystals, hidden);
            HideForRung(lap, intensity, parts, wheels, hidden);
        }

        /// <summary>Which of <paramref name="parts"/> are left out: one flag a part, appended to <paramref name="hidden"/>.</summary>
        public static void Hide(IReadOnlyList<SpearlineRuinPart> parts, IReadOnlyList<SpearlineRuinWheel> wheels,
                                IReadOnlyList<Vector3> crystals, List<bool> hidden)
        {
            for (int i = 0; i < parts.Count; i++)
                hidden.Add(parts[i].Position.magnitude < NucleusClearance + Reach(parts[i])
                           || CrystalDistance(crystals, parts[i].Position) < CrystalClearance + Reach(parts[i]));

            // A wheel turns, so its prisms are judged by the ball it sweeps, and it stands whole or not at all.
            for (int w = 0; w < wheels.Count; w++)
            {
                var wheel = wheels[w];
                bool hide = wheel.Centre.magnitude < NucleusClearance + SpearlineRuins.WheelRadius
                            || CrystalDistance(crystals, wheel.Centre) < CrystalClearance + SpearlineRuins.WheelRadius;
                for (int i = wheel.First; i < wheel.First + wheel.Count && i < hidden.Count; i++) hidden[i] = hide;
            }
        }

        /// <summary>
        /// The rung's own cut, on top of <see cref="Hide"/>: every ruin of a kind <paramref name="intensity"/> does not
        /// stand (by <see cref="SpearlineRuins.KindOf"/>, so a wheel Spearline swapped for a pergola goes with its kind),
        /// and every standing prism within <see cref="ChordClearance"/> of a leg's straight chord. A wheel crosses the
        /// lane on purpose, so the chord rule leaves it alone.
        /// </summary>
        public static void HideForRung(IReadOnlyList<RaceGate> lap, int intensity, IReadOnlyList<SpearlineRuinPart> parts,
                                       IReadOnlyList<SpearlineRuinWheel> wheels, List<bool> hidden)
        {
            if (lap == null || lap.Count < 3) return;
            var turns = new bool[parts.Count];
            for (int w = 0; w < wheels.Count; w++)
                for (int i = wheels[w].First; i < wheels[w].First + wheels[w].Count && i < turns.Length; i++) turns[i] = true;

            for (int i = 0; i < parts.Count && i < hidden.Count; i++)
            {
                if (hidden[i]) continue;
                if (!RungHas(intensity, SpearlineRuins.KindOf(parts[i].Leg, lap[0].Position))) { hidden[i] = true; continue; }
                if (!turns[i] && ChordDistance(lap, parts[i].Position) < ChordClearance + Reach(parts[i])) hidden[i] = true;
            }
        }

        /// <summary>How far <paramref name="p"/> is from the nearest straight chord between two consecutive mouths of
        /// <paramref name="lap"/> (the closing leg included).</summary>
        public static float ChordDistance(IReadOnlyList<RaceGate> lap, Vector3 p)
        {
            float best = float.MaxValue;
            for (int leg = 0; leg < lap.Count; leg++)
            {
                Vector3 a = lap[leg].Position, ab = lap[(leg + 1) % lap.Count].Position - a;
                float len = ab.sqrMagnitude;
                float t = len > 1e-8f ? Mathf.Clamp01(Vector3.Dot(p - a, ab) / len) : 0f;
                best = Mathf.Min(best, (p - (a + ab * t)).magnitude);
            }
            return best;
        }

        /// <summary>How far a part reaches from its centre: half its longest side.</summary>
        public static float Reach(in SpearlineRuinPart part) =>
            0.5f * Mathf.Max(part.Scale.x, Mathf.Max(part.Scale.y, part.Scale.z));

        /// <summary>How far <paramref name="p"/> is from the nearest Time crystal's place (no crystals: very far).</summary>
        public static float CrystalDistance(IReadOnlyList<Vector3> crystals, Vector3 p)
        {
            float best = float.MaxValue;
            if (crystals == null) return best;
            for (int i = 0; i < crystals.Count; i++)
                best = Mathf.Min(best, (p - crystals[i]).magnitude);
            return best;
        }
    }
}
