using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Ark Race's course as the shell draws it (Shombith, 2026-11-30: "The lore screen the voyage screen should show the
    /// exact path and hypersea too"). A race job is made from the port the squad is at, so its own route ran from the
    /// harbour; the race itself is sailed from <see cref="VoyageToyDefinitionSO.RaceStart"/> (Tollmoor) to the voyage's end
    /// (Gullbone) through four cells. This lays that course on the HyperSea map: the chart's own line between the two places,
    /// Tollmoor as the port, and the four cells as the stops, the two between (<see cref="VoyageLines.RaceCellStop"/>,
    /// <see cref="VoyageLines.RaceCellChoice"/>) at a third and two thirds of the way, where the corridor stands them.
    /// </summary>
    public static class VoyageRaceCourse
    {
        /// <summary>Give <paramref name="offer"/> (a race job to <paramref name="to"/>) the race's course and stops. False,
        /// and the offer left as it was, when the start or the end is not on the chart.</summary>
        public static bool Fill(VoyageContent content, VoyageLines lines, VoyageBoard.Offer offer, string to)
        {
            var settings = VoyageToyDefinitionSO.Load();
            string from = settings ? settings.RaceStart : null;
            if (content == null || offer == null || string.IsNullOrEmpty(from) || string.IsNullOrEmpty(to)) return false;
            var start = content.Location(from);
            var end = content.Location(to);
            var sea = VoyageChart.For(content)?.Along(new[] { from, to });
            if (start == null || end == null || sea == null || sea.Points.Count < 2) return false;

            offer.Course.Clear();
            foreach (var p in sea.Points) offer.Course.Add(VoyageMapGraphic.MapPoint(p));
            offer.From = start.Name;
            offer.Place = end.Name;
            offer.Stops.Clear();
            offer.Stops.Add(new VoyageBoard.Stop
                { Name = lines?.RaceCellStop, Line = lines?.RaceCellStopLine, At = Along(offer.Course, 1f / 3f) });
            offer.Stops.Add(new VoyageBoard.Stop
                { Name = lines?.RaceCellChoice, Line = lines?.RaceCellChoiceLine, At = Along(offer.Course, 2f / 3f) });
            offer.Stops.Add(new VoyageBoard.Stop { Name = end.Name, Line = end.Blurb, At = VoyageMapGraphic.PlacePoint(end) });
            return true;
        }

        /// <summary>The point <paramref name="share"/> of the way along <paramref name="line"/>, by length.</summary>
        public static Vector2 Along(IReadOnlyList<Vector2> line, float share)
        {
            if (line == null || line.Count == 0) return Vector2.zero;
            if (line.Count == 1) return line[0];
            float total = 0f;
            for (int i = 1; i < line.Count; i++) total += Vector2.Distance(line[i - 1], line[i]);
            float want = Mathf.Clamp01(share) * total;
            for (int i = 1; i < line.Count; i++)
            {
                float d = Vector2.Distance(line[i - 1], line[i]);
                if (want <= d && d > 0f) return Vector2.Lerp(line[i - 1], line[i], want / d);
                want -= d;
            }
            return line[^1];
        }
    }
}
