using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The cell's CENSUS for the <c>diag</c> overlay (development players and the editor only): which phase the
    /// cell is in and how far it is from the next rung, and what its prisms are made of (vessel trail against
    /// flora and other world mass, fauna bodies). Step 1 of the cell density decision doc: measure where each
    /// biome settles before anything about the regulation changes. Read-only; nothing here steers the ecology.
    /// </summary>
    public partial class Cell
    {
        /// <summary>
        /// Live tracked prisms laid by a vessel (trail). The rest of <see cref="LiveBlockCount"/> is flora and
        /// other world mass. Fauna bodies are in neither: they feed <see cref="LiveVolume"/> only. A walk over every
        /// tracked prism, so a diagnostic read, never per frame.
        /// </summary>
        public int CountTrailBlocks()
        {
            int n = 0;
            foreach (var block in trackedBlocks.Keys)
                if (block && !block.IsEnvironmentOwned) n++;
            return n;
        }

        /// <summary>Writes this cell's census rows under <paramref name="section"/> of the <c>diag</c> overlay.</summary>
        public void PublishCensus(string section)
        {
#if UNITY_EDITOR || DEVELOPMENT_BUILD
            var t = ResolveThresholds();
            int live = LiveBlockCount, trail = CountTrailBlocks();
            float volume = LiveVolume, faunaVolume = Mathf.Max(0f, volume - LiveEnvironmentVolume);

            Publish(section, "Biome", cellConfigData ? cellConfigData.name : "no config");
            Publish(section, "Phase", $"{phase} (fauna aggression L{(int)AggressionLevel})");
            Publish(section, "Volume", $"{volume:N0} · Restless at {t.RestlessEnterVolume:N0} · Frenzy at {t.FrenzyEnterVolume:N0}");
            Publish(section, "Count backstop", t.FrenzyEnter > 0
                ? $"{live:N0} / {t.FrenzyEnter:N0} forces Frenzy"
                : $"{live:N0} (no backstop)");
            Publish(section, "Prisms by source", $"trail {trail:N0} · flora and world {live - trail:N0}");
            Publish(section, "Fauna", $"{liveFauna.Count:N0} alive · body volume {faunaVolume:N0}");
#endif
        }

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        static void Publish(string section, string label, string value) =>
            CosmicShore.Utility.PerformanceBenchmark.DiagnosticsHUD.SetStat(section, label, value);
#endif
    }
}
