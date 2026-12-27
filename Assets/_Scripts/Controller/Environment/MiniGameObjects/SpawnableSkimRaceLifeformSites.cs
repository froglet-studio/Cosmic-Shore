using System.Collections.Generic;
using UnityEngine;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Skim Race's prepared ground (SKIMRACE.md §5c): the environment each Skim Race cell config names, which lays
    /// NO prism and sows the planting sites <see cref="SkimRaceLifeformSites"/> computes round the ribbon of its
    /// intensity. The cell hands those sites to its ordinary flora spawner (<see cref="Cell.TryTakePlantingSite(FloraSiteKind, out Vector3, out Vector3)"/>),
    /// so the plants are the cell's own, grown under the ecology law; this component never spawns a lifeform.
    /// At I1 and I2 it also asks the cell to keep its fauna out of a tube round the ribbon
    /// (<see cref="ICellFaunaCorridorSource"/>, steering and diet, never a wall); at I3 and I4 creatures may cross.
    ///
    /// <para>The ribbon is read from <see cref="track"/>, the baked copy of the scene's waypoint track
    /// (<c>SkimRaceWaypointTrack.prefab</c>, the same copy <c>SkimRaceRuinsShippedTrackTests</c> reads), exactly as
    /// <see cref="SpawnableWaypointTrack"/> lays it. The track is laid at the cell's centre, so the ribbon's local
    /// space is the cell's.</para>
    ///
    /// <para>The intensity is the cell config's <c>EnvironmentIntensity</c> (one config per intensity, chosen by the
    /// scene's IntensityWise cell), passed in through <see cref="SpawnableBase.Spawn(int)"/>.</para>
    /// </summary>
    public class SpawnableSkimRaceLifeformSites : CellEnvironmentSpawnableBase, ICellFaunaCorridorSource
    {
        [Header("Skim Race ribbon")]
        [Tooltip("The baked copy of the Skim Race scene's waypoint track (SkimRaceWaypointTrack.prefab). " +
                 "Its ribbon at this intensity is where the sites are sown round. Unset = no sites.")]
        [SerializeField] SpawnableWaypointTrack track;

        [Tooltip("How far past the corridor wall a pushed-out fauna goal lands (FaunaCorridor.GoalStandoff).")]
        [Min(0f)] [SerializeField] float faunaCorridorStandoff = 50f;

        /// <summary>Bump when the sowing math changes, so a cached build is not served.</summary>
        const int LayoutVersion = 1;

        readonly List<Vector3> _ribbon = new();
        readonly List<Vector3> _normals = new();
        readonly List<bool> _markers = new();

        /// <summary>The intensity this environment sows for (the cell config's EnvironmentIntensity).</summary>
        public int Intensity => Mathf.Clamp(intensityLevel, 1, 4);

        /// <summary>How many sites the last build sowed (diagnostics and tests).</summary>
        public int SownSiteCount { get; private set; }

        public override bool PreparesPlantingSites => track != null;

        protected override int DefaultSeed => 1226;

        // The output is planting sites alone, read off the track every build: nothing to bake.
        protected override bool BakesLayout => false;

        protected override int LayCapacity => 0;

        protected override void BuildEnvironment()
        {
            SownSiteCount = 0;
            if (!ReadRibbon()) return;

            var sites = new List<FloraPlantingSite>(SkimRaceLifeformSites.ForIntensity(Intensity).SiteCount);
            SkimRaceLifeformSites.Sow(_ribbon, _normals, _markers, Vector3.zero, Intensity, _noiseSeed, sites);
            int before = _plantingSites?.Count ?? 0;
            foreach (var site in sites) Sow(site.Position, site.Up, site.Kind);
            SownSiteCount = (_plantingSites?.Count ?? 0) - before;

            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[SkimRace] Lifeform sites at intensity {Intensity}: {SownSiteCount} sown round a ribbon of {_ribbon.Count} blocks.");
        }

        /// <summary>The fauna corridor round the ribbon, on the rungs that author one. Pure off the track, so it
        /// needs no build.</summary>
        public bool TryGetFaunaCorridor(List<Vector3> pathLocal, out float radius, out bool closed, out float goalStandoff)
        {
            pathLocal?.Clear();
            radius = SkimRaceLifeformSites.ForIntensity(Intensity).FaunaCorridor;
            closed = true;
            goalStandoff = faunaCorridorStandoff;
            if (pathLocal == null || radius <= 0f || !ReadRibbon()) return false;
            SkimRaceLifeformSites.CorridorPath(_ribbon, pathLocal);
            return pathLocal.Count > 2;
        }

        bool ReadRibbon()
        {
            _ribbon.Clear();
            _normals.Clear();
            _markers.Clear();
            if (!track) return false;
            foreach (var block in track.GetPreviewBlocks(Intensity))
            {
                _ribbon.Add(block.Position);
                _normals.Add(block.Rotation * Vector3.up);
                _markers.Add(block.IsMarker);
            }
            return _ribbon.Count > 2;
        }

        protected override int BuildParameterHash() =>
            System.HashCode.Combine(Intensity, LayoutVersion, track ? track.name : string.Empty, faunaCorridorStandoff);
    }
}
