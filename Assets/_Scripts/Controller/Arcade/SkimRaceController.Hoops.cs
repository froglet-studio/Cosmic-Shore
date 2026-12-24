using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Stands Skim Race's rings on the track's skim line (<see cref="SkimRaceHoops"/>; SKIMRACE.md, "Rings on the skim
    /// line"). <see cref="CrystalManager"/>, on this same GameObject, asks on the server each time a crystal spawns
    /// against an anchor, and the position replicates as it always has. Nothing here reads or writes a vessel.
    /// </summary>
    public partial class SkimRaceController : ICrystalAnchorPlacement
    {
        [Header("Rings on the skim line")]
        [Tooltip("On: every ring stands where skimming the track threads it, harder to line up at each intensity. " +
                 "Off: the older placement, a random point on the Crystal Manager's Anchor Jitter Radius shell. " +
                 "Read by the host each time a ring is placed, so the two can be compared in one editor session.")]
        [SerializeField] bool ringsOnSkimLine = true;

        SkimRaceHoops.Ribbon _ringTrack;
        int _ringTrackIntensity = -1;
        bool _ringTrackMissingReported;

        /// <inheritdoc/>
        public bool TryPlaceAroundAnchor(Vector3 anchor, int intensity, Crystal crystalPrefab, out Vector3 position)
        {
            position = anchor;
            if (!ringsOnSkimLine || !crystalPrefab || !crystalPrefab.TryGetComponent(out CrystalRaceRing ring))
                return false;
            if (!TryGetRingTrack(intensity, out var track)) return false;

            position = SkimRaceHoops.Place(track, anchor, intensity, ring.MouthRadiusAt(intensity),
                Random.value, Random.value).Centre;
            return true;
        }

        /// <summary>The authored track of <paramref name="intensity"/>, sampled once. It is read from the waypoints and
        /// not from the laid prisms, because the first rings are placed before the track is laid.</summary>
        bool TryGetRingTrack(int intensity, out SkimRaceHoops.Ribbon track)
        {
            if (_ringTrackIntensity != intensity)
            {
                _ringTrackIntensity = intensity;
                _ringTrack = ruinTrack && ruinTrack.TryGetAuthoredTrack(intensity, out var points, out var ups, out bool spline)
                    ? SkimRaceHoops.Ribbon.Build(points, ups, spline)
                    : null;
            }

            track = _ringTrack;
            if (track is { Count: > 0 }) return true;

            if (!_ringTrackMissingReported)
            {
                _ringTrackMissingReported = true;
                CSDebug.LogWarning("[SkimRaceController] Rings fall back to the random shell: ruinTrack is not " +
                                   $"assigned or has no waypoints for intensity {intensity}.");
            }
            return false;
        }
    }
}
