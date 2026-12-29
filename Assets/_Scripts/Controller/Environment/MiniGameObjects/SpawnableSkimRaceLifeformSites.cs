using System.Collections.Generic;
using UnityEngine;
using CosmicShore.Utility;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Skim Race's environment (SKIMRACE.md §5c and §5d): what each Skim Race cell config names. It does two things
    /// round the ribbon of its intensity.
    ///
    /// <para><b>Prepared ground.</b> It sows the planting sites <see cref="SkimRaceLifeformSites"/> computes. The cell
    /// hands those sites to its ordinary flora spawner (<see cref="Cell.TryTakePlantingSite(FloraSiteKind, out Vector3, out Vector3)"/>),
    /// so the plants are the cell's own, grown under the ecology law; this component never spawns a lifeform.
    /// At I1 and I2 it also asks the cell to keep its fauna out of a tube round the ribbon
    /// (<see cref="ICellFaunaCorridorSource"/>, steering and diet, never a wall); at I3 and I4 creatures may cross.</para>
    ///
    /// <para><b>Set pieces.</b> It lays the prism shapes <see cref="SkimRaceSetPieces"/> computes (arches, canopies,
    /// rib tunnels, vines, slaloms, fences, jaws, stepping stones, crystal clusters, jellyfish, fish schools, coral
    /// fans, shells) in Jade, Ruby and Gold. They are ordinary prism mass. What they add to the cell is told to its phase ladder
    /// (<see cref="ICellPhaseBaseline"/>), so the cell opens as calm as it did without them.</para>
    ///
    /// <para>The ribbon is read from <see cref="track"/>, the baked copy of the scene's waypoint track
    /// (<c>SkimRaceWaypointTrack.prefab</c>, the same copy <c>SkimRaceRuinsShippedTrackTests</c> reads), exactly as
    /// <see cref="SpawnableWaypointTrack"/> lays it. The track is laid at the cell's centre, so the ribbon's local
    /// space is the cell's.</para>
    ///
    /// <para>The intensity is the cell config's <c>EnvironmentIntensity</c> (one config per intensity, chosen by the
    /// scene's IntensityWise cell), passed in through <see cref="SpawnableBase.Spawn(int)"/>.</para>
    /// </summary>
    public class SpawnableSkimRaceLifeformSites : CellEnvironmentSpawnableBase, ICellFaunaCorridorSource, ICellPhaseBaseline
    {
        [Header("Skim Race ribbon")]
        [Tooltip("The baked copy of the Skim Race scene's waypoint track (SkimRaceWaypointTrack.prefab). " +
                 "Its ribbon at this intensity is where the sites are sown round. Unset = no sites.")]
        [SerializeField] SpawnableWaypointTrack track;

        [Tooltip("How far past the corridor wall a pushed-out fauna goal lands (FaunaCorridor.GoalStandoff).")]
        [Min(0f)] [SerializeField] float faunaCorridorStandoff = 50f;

        [Header("Set pieces")]
        [Tooltip("Lay the prism set pieces round the ribbon (SkimRaceSetPieces). Off = prepared ground only, as on " +
                 "2026-12-26. How many are laid follows Density above; where each stands does not.")]
        [SerializeField] bool laySetPieces = true;

        [Tooltip("Where the rings stand, per intensity: the scene CrystalManager's anchors, copied here by " +
                 "author_skimrace_cell_life_assets.py so the set pieces know which ring comes next. An intensity with " +
                 "no positions uses the track's crystal markers instead.")]
        [SerializeField] List<CrystalPositionSet> ringAnchors = new();

        /// <summary>Bump when the sowing or set piece math changes, so a cached build is not served.</summary>
        const int LayoutVersion = 4;

        readonly List<Vector3> _ribbon = new();
        readonly List<Vector3> _normals = new();
        readonly List<bool> _markers = new();
        readonly List<bool> _rings = new();
        readonly List<SkimRaceSetPiecePart> _setPieces = new();
        readonly List<RaceGate> _ruinGates = new();
        readonly List<SpearlineRuinPart> _ruinParts = new(), _ruinsStanding = new();
        readonly List<SpearlineRuinWheel> _ruinWheels = new();
        readonly List<bool> _ruinLaid = new();

        /// <summary>The intensity this environment sows for (the cell config's EnvironmentIntensity).</summary>
        public int Intensity => Mathf.Clamp(intensityLevel, 1, 4);

        /// <summary>How many sites the last build sowed (diagnostics and tests).</summary>
        public int SownSiteCount { get; private set; }

        /// <summary>The set piece prisms' laid volume (Σ |x·y·z|): what this environment adds to the measured phase
        /// ladder (<see cref="ICellPhaseBaseline"/>).</summary>
        public float PhaseBaselineVolume { get; private set; }

        /// <summary>How many set piece prisms the last build laid, for the ladder's count backstop.</summary>
        public int PhaseBaselinePrisms { get; private set; }

        public override bool PreparesPlantingSites => track != null;

        protected override int DefaultSeed => 1226;

        // Read off the track every build, in a few tens of milliseconds: nothing to bake.
        protected override bool BakesLayout => false;

        protected override int LayCapacity => 4096;

        protected override void BuildEnvironment()
        {
            SownSiteCount = 0;
            if (!ReadRibbon()) return;

            var sites = new List<FloraPlantingSite>(SkimRaceLifeformSites.ForIntensity(Intensity).SiteCount);
            SkimRaceLifeformSites.Sow(_ribbon, _normals, _markers, Vector3.zero, Intensity, _noiseSeed, sites);
            int before = _plantingSites?.Count ?? 0;
            foreach (var site in sites) Sow(site.Position, site.Up, site.Kind);
            SownSiteCount = (_plantingSites?.Count ?? 0) - before;

            LaySetPieces(sites);

            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                $"[SkimRace] Intensity {Intensity}: {SownSiteCount} planting sites and {PhaseBaselinePrisms} set piece " +
                $"prisms round a ribbon of {_ribbon.Count} blocks.");
        }

        /// <summary>The set pieces of this intensity, kept clear of the planting sites just sown and of the garden
        /// ruins the controller lays round the same ribbon (<see cref="SkimRaceRuins"/>, I4).</summary>
        void LaySetPieces(List<FloraPlantingSite> sites)
        {
            PhaseBaselineVolume = 0f;
            PhaseBaselinePrisms = 0;
            if (!laySetPieces || !prism) return;

            SkimRaceRuins.Lay(_ribbon, _markers, Vector3.zero, Intensity, _ruinGates, _ruinParts, _ruinWheels, _ruinLaid);
            _ruinsStanding.Clear();
            for (int i = 0; i < _ruinParts.Count; i++)
                if (_ruinLaid[i]) _ruinsStanding.Add(_ruinParts[i]);

            _setPieces.Clear();
            SkimRaceSetPieces.Lay(_ribbon, _normals, RingBlocks(), Vector3.zero, Intensity, _noiseSeed, sites, _ruinsStanding,
                                  _setPieces, density);
            foreach (var part in _setPieces)
            {
                int before = _cachedLays.Count;
                Emit(part.Position, Quaternion.LookRotation(part.Forward, part.Up), part.Scale, part.Domain, part.Kind);
                if (_cachedLays.Count == before) continue;   // inside the spawn clearance
                PhaseBaselineVolume += Mathf.Abs(part.Scale.x * part.Scale.y * part.Scale.z);
                PhaseBaselinePrisms++;
            }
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

        /// <summary>The ring anchors of <paramref name="intensity"/> (1-4); empty when the set pieces go by the track's
        /// crystal markers.</summary>
        public IReadOnlyList<Vector3> RingAnchorsAt(int intensity) =>
            intensity >= 1 && intensity <= ringAnchors.Count && ringAnchors[intensity - 1].positions is { } anchors
                ? anchors
                : System.Array.Empty<Vector3>();

        /// <summary>Which ribbon blocks the rings stand at. Call after <see cref="ReadRibbon"/>.</summary>
        List<bool> RingBlocks()
        {
            var anchors = RingAnchorsAt(Intensity);
            if (anchors.Count == 0) return _markers;
            SkimRaceSetPieces.RingBlocks(_ribbon, anchors, _rings);
            return _rings;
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
            System.HashCode.Combine(Intensity, LayoutVersion, track ? track.name : string.Empty, faunaCorridorStandoff, laySetPieces);
    }
}
