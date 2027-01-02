using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>One obstacle prism of Scarab Rally, and the leg it stands on (its colour follows the leg).</summary>
    public readonly struct ScarabRallyObstacle
    {
        public readonly int Leg;
        public readonly SwitchbackFeaturePrism Prism;

        public ScarabRallyObstacle(int leg, in SwitchbackFeaturePrism prism)
        {
            Leg = leg;
            Prism = prism;
        }
    }

    /// <summary>One rung's obstacles (<see cref="ScarabRallyObstacles.ForIntensity"/>).</summary>
    public struct ScarabRallyObstacleSettings
    {
        /// <summary>Every n-th leg carries a group; 0 = none.</summary>
        public int LegEvery;
        /// <summary>Stations along a leg.</summary>
        public int Stations;
        /// <summary>u between the ring-to-ring line's clear bore and the nearest a stone may come.</summary>
        public float Margin;
        /// <summary>How far round the line a group closes, degrees either side of the wide side.</summary>
        public float HalfArcDegrees;
        /// <summary>Whether the stone on the wide side of each station is a Danger prism.</summary>
        public bool Danger;
    }

    /// <summary>
    /// Scarab Rally's obstacles at I1-I3 (SCARABRALLY.md "The obstacles"): what a leg asks once the ring behind is
    /// threaded. The straight line from ring to ring is always open, as wide as the mouths, so the next ring is never
    /// hidden (Garrett, 2026-11-14) and there is always a clean way through. The stones stand round that bore, on the side
    /// a WIDE line swings out to: a corner taken flat out carries the hull into them; a drift, a lift or a juke does not.
    ///
    /// <para>Three kinds take turns along the course: <see cref="Arch"/> (a curved wall round the wide side),
    /// <see cref="Fan"/> (spokes reaching outward) and <see cref="Slalom"/> (posts on alternating sides).</para>
    ///
    /// <para>I4 lays none: it keeps Switchback's block field and the garden ruins. Pure: a function of the rings and the
    /// rung, so every peer lays the same stones from the broadcast course (<c>ScarabRallyObstaclesTests</c>). Plain game
    /// prisms: a hull breaks one, nothing grows back, and nothing here reads or writes a vessel.</para>
    /// </summary>
    public static class ScarabRallyObstacles
    {
        public const int Arch = 0, Fan = 1, Slalom = 2;
        public const int KindCount = 3;

        /// <summary>u along the leg kept free after the ring you leave and before the ring you reach.</summary>
        public const float RingMargin = 110f;
        /// <summary>u behind the first ring kept free of stones: the start line's seats (<see cref="RaceStartGrid"/>).</summary>
        public const float StartKeep = 340f;
        /// <summary>A stone's thickness, u.</summary>
        public const float Thickness = 10f;
        /// <summary>Degrees between two stones of an arch or two spokes of a fan.</summary>
        const float ArcStepDegrees = 30f;
        const float SpokeStone = 24f;
        const int SpokeStones = 2;
        const float PostStone = 26f;
        const int PostStones = 3;
        const float Gap = 1.5f;

        public static ScarabRallyObstacleSettings ForIntensity(int intensity) => Mathf.Clamp(intensity, 1, 4) switch
        {
            1 => new ScarabRallyObstacleSettings { LegEvery = 1, Stations = 2, Margin = 8f, HalfArcDegrees = 30f },
            2 => new ScarabRallyObstacleSettings { LegEvery = 1, Stations = 3, Margin = 6f, HalfArcDegrees = 60f },
            3 => new ScarabRallyObstacleSettings { LegEvery = 1, Stations = 4, Margin = 4f, HalfArcDegrees = 90f, Danger = true },
            _ => default,
        };

        /// <summary>Which kind stands on a leg: they take turns.</summary>
        public static int KindOf(int leg) => leg % KindCount;

        /// <summary>The radius kept clear round the straight line between two rings: the bigger mouth and the margin.</summary>
        public static float ClearBore(in RaceGate a, in RaceGate b, in ScarabRallyObstacleSettings s) =>
            Mathf.Max(a.Radius, b.Radius) + s.Margin;

        /// <summary>The obstacles of <paramref name="course"/> on this rung, in leg order. <paramref name="centre"/> and
        /// <paramref name="nucleusClear"/> are the ball no stone may stand in (the nucleus and its margin).</summary>
        public static void Lay(IReadOnlyList<RaceGate> course, int intensity, Vector3 centre, float nucleusClear,
                               List<ScarabRallyObstacle> into)
        {
            into.Clear();
            var s = ForIntensity(intensity);
            if (course == null || course.Count < 2 || s.LegEvery <= 0) return;
            for (int leg = 0; leg + 1 < course.Count; leg += s.LegEvery)
            {
                var a = course[leg];
                var b = course[leg + 1];
                Vector3 along = b.Position - a.Position;
                float length = along.magnitude;
                float room = length - 2f * RingMargin;
                if (room <= 0f) continue;
                Vector3 dir = along / length;
                float bore = ClearBore(a, b, s);
                int kind = KindOf(leg / s.LegEvery);
                for (int k = 0; k < s.Stations; k++)
                {
                    float d = RingMargin + room * (k + 0.5f) / s.Stations;
                    Vector3 c = a.Position + dir * d;
                    Vector3 wide = WideSide(a, b, d / length, dir);
                    LayStation(course, s, leg, kind, k, c, dir, wide, bore, centre, nucleusClear, into);
                }
            }
        }

        /// <summary>Which way a wide line swings out at <paramref name="t"/> of a leg: from the straight line toward the
        /// curve a pilot flies leaving one ring along its axis and meeting the next along its own
        /// (<see cref="SpearlineRuins.LinePoint"/>, the generators' shared flown line).</summary>
        static Vector3 WideSide(in RaceGate a, in RaceGate b, float t, Vector3 dir)
        {
            Vector3 off = SpearlineRuins.LinePoint(a, b, t) - a.Position;
            off -= dir * Vector3.Dot(off, dir);
            if (off.sqrMagnitude > 1f) return off.normalized;
            Vector3 side = Vector3.Cross(dir, Mathf.Abs(dir.y) < 0.9f ? Vector3.up : Vector3.right);
            return side.normalized;
        }

        static void LayStation(IReadOnlyList<RaceGate> course, in ScarabRallyObstacleSettings s, int leg, int kind, int station,
                               Vector3 c, Vector3 dir, Vector3 wide, float bore, Vector3 centre, float nucleusClear,
                               List<ScarabRallyObstacle> into)
        {
            // The stone's inner face touches the bore; its corners are what the clearance test holds.
            float inner = bore + 0.5f * Thickness;
            if (kind == Slalom)
            {
                // Posts across the way out, on the wide side, then to one side of it, then the other.
                float turn = (station % 3) switch { 0 => 0f, 1 => 70f, _ => -70f };
                Vector3 radial = Quaternion.AngleAxis(turn, dir) * wide;
                Vector3 tangent = Vector3.Cross(dir, radial);
                for (int n = 0; n < PostStones; n++)
                {
                    float at = (n - 0.5f * (PostStones - 1)) * PostStone;
                    Add(course, s, leg, c + radial * inner + tangent * at, tangent, radial, PostStone - Gap,
                        s.Danger && n == PostStones / 2, centre, nucleusClear, into);
                }
                return;
            }

            int half = Mathf.RoundToInt(s.HalfArcDegrees / ArcStepDegrees);
            for (int n = -half; n <= half; n++)
            {
                Vector3 radial = Quaternion.AngleAxis(n * ArcStepDegrees, dir) * wide;
                bool danger = s.Danger && n == 0;
                if (kind == Arch)
                {
                    float chord = 2f * inner * Mathf.Tan(0.5f * ArcStepDegrees * Mathf.Deg2Rad);
                    Add(course, s, leg, c + radial * inner, Vector3.Cross(dir, radial), radial, chord - Gap, danger, centre,
                        nucleusClear, into);
                    continue;
                }
                for (int k = 0; k < SpokeStones; k++)
                    Add(course, s, leg, c + radial * (bore + Gap + SpokeStone * (k + 0.5f)), radial, dir, SpokeStone - Gap,
                        danger && k == 0, centre, nucleusClear, into);
            }
        }

        static void Add(IReadOnlyList<RaceGate> course, in ScarabRallyObstacleSettings s, int leg, Vector3 at, Vector3 longAxis,
                        Vector3 up, float length, bool danger, Vector3 centre, float nucleusClear, List<ScarabRallyObstacle> into)
        {
            var prism = new SwitchbackFeaturePrism(at, Quaternion.LookRotation(longAxis, up),
                new Vector3(Thickness, Thickness, length), danger ? PrismKind.Danger : PrismKind.Plain);
            if (Stands(course, s, prism, centre, nucleusClear)) into.Add(new ScarabRallyObstacle(leg, prism));
        }

        /// <summary>Whether a stone keeps every rule: outside the open bore of EVERY leg (the course crosses itself), off
        /// every ring's mouth, off the start line's seats and out of the nucleus.</summary>
        public static bool Stands(IReadOnlyList<RaceGate> course, in ScarabRallyObstacleSettings s, in SwitchbackFeaturePrism prism,
                                  Vector3 centre, float nucleusClear)
        {
            Vector3 along = prism.Rotation * Vector3.forward;
            float half = 0.5f * prism.Scale.x;
            int samples = 1 + Mathf.CeilToInt(prism.Scale.z / 6f);
            var first = course[0];
            for (int k = 0; k < samples; k++)
            {
                Vector3 p = prism.Position + along * ((k / (float)(samples - 1) - 0.5f) * prism.Scale.z);
                if ((p - centre).magnitude < nucleusClear + half) return false;
                Vector3 fromFirst = p - first.Position;
                if (Vector3.Dot(fromFirst, first.Axis) < 0f && fromFirst.magnitude < StartKeep) return false;
                for (int g = 0; g < course.Count; g++)
                {
                    if ((p - course[g].Position).magnitude < course[g].Radius + SwitchbackFeatures.MouthClearance + half) return false;
                    if (g + 1 >= course.Count) continue;
                    // 0.1 u: rounding, on a stone whose face lies exactly on its own leg's bore.
                    if (SwitchbackFeatures.DistanceToSegment(p, course[g].Position, course[g + 1].Position)
                        < ClearBore(course[g], course[g + 1], s) + half - 0.1f) return false;
                }
            }
            return true;
        }
    }
}
