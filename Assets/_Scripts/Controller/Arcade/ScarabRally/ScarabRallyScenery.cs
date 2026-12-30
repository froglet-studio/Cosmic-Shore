using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Scarab Rally's scenery (SCARABRALLY.md "The scenery", Yash 2026-12-29: he is happy with Skim Race's layout of
    /// environmental objects at each intensity and wants the equivalent here). So this file makes no shape of its own:
    /// it CALLS <see cref="SkimRaceSetPieces.Lay"/>, Skim Race's own generator and ladder, with this lap's centre line
    /// as the ribbon, and then decides which of those pieces this race lays and how:
    ///
    /// <list type="bullet">
    /// <item><b>Sculptures and landmarks only.</b> Skim Race's pieces ON the track (arch, canopy, rib tunnel, vine,
    /// slalom, fence, jaws, cutoff) are things to skim, the Squirrel's verb; this race has a road of its own (<see cref="ScarabRallyRoad"/>).</item>
    /// <item><b>Moved out to the road's edge.</b> Skim Race stands a sculpture as near as its lane off a 10 u plate;
    /// this road is 80 to 168 u wide. Each piece is moved straight out from the centre line until the same lane is
    /// measured from the kerb (<see cref="RoadGap"/>), and is left out if it then reaches the road, another piece or
    /// a garden ruin.</item>
    /// <item><b>Fewer at I1</b> (<see cref="Density"/>): "a few environmental objects" on the beginner's circle.</item>
    /// <item><b>Blue, with a tint.</b> Skim Race lays each piece in one of Jade, Ruby and Gold with a second as its
    /// accent. Here the piece's main colour becomes Blue, the colour no team flies, and its accent keeps its Jade,
    /// Ruby or Gold (<see cref="Recolour"/>), so the scenery reads apart from the rings and the road's chevrons. Every
    /// colour is a domain's prism material from the colour set; nothing here makes a colour.</item>
    /// </list>
    ///
    /// <para>Pure: a function of the lap and the standing ruins, so every peer lays the same scenery
    /// (<c>ScarabRallyRoadTests</c>). Ordinary prism mass: a hull breaks it and nothing grows back.</para>
    /// </summary>
    public static class ScarabRallyScenery
    {
        /// <summary>The seed Skim Race's generator is given. Fixed: the scenery is part of the circuit.</summary>
        public const int Seed = 7229;

        static int Rung(int intensity) => Mathf.Clamp(intensity, 1, 4) - 1;

        /// <summary>How many of Skim Race's pieces are asked for: 0.2, 0.8, 1, 1.</summary>
        public static float Density(int intensity) => new[] { 0.2f, 0.8f, 1f, 1f }[Rung(intensity)];

        /// <summary>The clear water between the kerb and the nearest scenery prism (u): 40, 22, 14, 10.</summary>
        public static float RoadGap(int intensity) => new[] { 40f, 22f, 14f, 10f }[Rung(intensity)];

        /// <summary>u two pieces' bounding balls, or a piece and a ruin prism, keep apart after the move.</summary>
        public const float PieceGap = 4f;

        /// <summary>
        /// This lap's scenery into <paramref name="into"/> (appended), cell-local. <paramref name="ruins"/> and
        /// <paramref name="ruinLaid"/> are the garden ruins and which of them stand (null: none). Returns the number
        /// of pieces laid. <paramref name="recolour"/> false keeps Skim Race's own colours, for a caller that paints the
        /// scenery with a <c>SceneryLookSO</c> instead.
        /// </summary>
        public static int Lay(ScarabRallyLap lap, IReadOnlyList<SpearlineRuinPart> ruins, IReadOnlyList<bool> ruinLaid,
                              List<SkimRaceSetPiecePart> into, bool recolour = true)
        {
            if (lap == null || into == null || lap.Count < 24) return 0;
            int n = lap.Count;
            var markers = new bool[n];
            foreach (int s in lap.RingSamples) markers[s] = true;

            var raw = new List<SkimRaceSetPiecePart>(4096);
            SkimRaceSetPieces.Lay(lap.Points, lap.Ups, markers, Vector3.zero, lap.Intensity, Seed, null, null, raw,
                                  Density(lap.Intensity));

            float keep = lap.HalfWidth + RoadGap(lap.Intensity);
            float push = keep - SkimRaceSetPieces.ForIntensity(lap.Intensity).Lane;
            var balls = new List<Vector4>(256);   // centre.xyz, radius of every piece kept
            var piece = new List<SkimRaceSetPiecePart>(256);
            int pieces = 0;
            for (int first = 0; first < raw.Count;)
            {
                int end = first;
                while (end < raw.Count && raw[end].Piece == raw[first].Piece) end++;
                bool sculpture = raw[first].Shape is >= SkimRaceSetPieces.Cluster and <= SkimRaceSetPieces.Shell;
                if (sculpture && Place(lap, raw, first, end, push, keep, balls, ruins, ruinLaid, piece))
                {
                    if (recolour) Recolour(piece);
                    into.AddRange(piece);
                    pieces++;
                }
                first = end;
            }
            return pieces;
        }

        /// <summary>Unlays every garden-ruin prism that reaches the road or the scenery's gap beside it, then every ruin
        /// left with under <see cref="ScarabRallyRuins.MinRuinPrisms"/> prisms (a scrap is not a ruin). The ruins stand
        /// at <paramref name="centre"/> + their cell-local place (the controller lays them in world space). Returns the
        /// prisms still laid.</summary>
        public static int KeepRuinsOffTheRoad(ScarabRallyLap lap, Vector3 centre, IReadOnlyList<SpearlineRuinPart> ruins,
                                              List<bool> laid)
        {
            if (lap == null || ruins == null || laid == null) return 0;
            float keep = lap.HalfWidth + RoadGap(lap.Intensity);
            var left = new Dictionary<int, int>();
            for (int i = 0; i < ruins.Count; i++)
            {
                if (!laid[i]) continue;
                var part = ruins[i];
                if (ScarabRallyCircuit.DistanceToCentreLine(lap, part.Position - centre) < keep + 0.5f * part.Scale.magnitude)
                    laid[i] = false;
                else
                {
                    left.TryGetValue(part.Leg, out int n);
                    left[part.Leg] = n + 1;
                }
            }
            int standing = 0;
            for (int i = 0; i < ruins.Count; i++)
            {
                if (!laid[i]) continue;
                if (left[ruins[i].Leg] < ScarabRallyRuins.MinRuinPrisms) laid[i] = false;
                else standing++;
            }
            return standing;
        }

        /// <summary>The piece raw[first..end) moved out from the centre line by <paramref name="push"/> into
        /// <paramref name="piece"/>; false when it then reaches the road, a kept piece or a standing ruin.</summary>
        static bool Place(ScarabRallyLap lap, List<SkimRaceSetPiecePart> raw, int first, int end, float push, float keep,
                          List<Vector4> balls, IReadOnlyList<SpearlineRuinPart> ruins, IReadOnlyList<bool> ruinLaid,
                          List<SkimRaceSetPiecePart> piece)
        {
            piece.Clear();
            Vector3 centre = Vector3.zero;
            for (int i = first; i < end; i++) centre += raw[i].Position;
            centre /= end - first;

            // Straight out from the nearest point of the centre line.
            Vector3 nearest = lap.Points[0];
            float best = float.MaxValue;
            for (int i = 0; i < lap.Count; i++)
            {
                float d = (lap.Points[i] - centre).sqrMagnitude;
                if (d < best) { best = d; nearest = lap.Points[i]; }
            }
            Vector3 away = centre - nearest;
            if (away.sqrMagnitude < 1f) return false;
            Vector3 move = away.normalized * Mathf.Max(0f, push);

            float reach = 0f;
            for (int i = first; i < end; i++)
            {
                var p = raw[i];
                float size = 0.5f * Mathf.Max(p.Scale.x, Mathf.Max(p.Scale.y, p.Scale.z));
                Vector3 at = p.Position + move;
                if (ScarabRallyCircuit.DistanceToCentreLine(lap, at) - size < keep) return false;
                reach = Mathf.Max(reach, (p.Position - centre).magnitude + 0.5f * p.Scale.magnitude);
                piece.Add(new SkimRaceSetPiecePart(at, p.Forward, p.Up, p.Scale, p.Domain, p.Kind, p.Piece, p.Shape, keep));
            }
            centre += move;

            foreach (var ball in balls)
                if ((new Vector3(ball.x, ball.y, ball.z) - centre).magnitude < ball.w + reach + PieceGap) return false;
            for (int i = 0; ruins != null && i < ruins.Count; i++)
            {
                if (ruinLaid != null && !ruinLaid[i]) continue;
                if ((ruins[i].Position - centre).magnitude < reach + 0.5f * ruins[i].Scale.magnitude + PieceGap) return false;
            }
            balls.Add(new Vector4(centre.x, centre.y, centre.z, reach));
            return true;
        }

        /// <summary>The piece's main colour (the one with the most volume) becomes Blue; its accent keeps its own.</summary>
        public static void Recolour(List<SkimRaceSetPiecePart> piece)
        {
            float jade = 0f, ruby = 0f, gold = 0f;
            foreach (var p in piece)
            {
                float volume = p.Scale.x * p.Scale.y * p.Scale.z;
                if (p.Domain == Domains.Jade) jade += volume;
                else if (p.Domain == Domains.Ruby) ruby += volume;
                else if (p.Domain == Domains.Gold) gold += volume;
            }
            Domains main = jade >= ruby && jade >= gold ? Domains.Jade : ruby >= gold ? Domains.Ruby : Domains.Gold;
            for (int i = 0; i < piece.Count; i++)
            {
                var p = piece[i];
                if (p.Domain != main) continue;
                piece[i] = new SkimRaceSetPiecePart(p.Position, p.Forward, p.Up, p.Scale, Domains.Blue, p.Kind, p.Piece,
                                                    p.Shape, p.Lane);
            }
        }
    }
}
