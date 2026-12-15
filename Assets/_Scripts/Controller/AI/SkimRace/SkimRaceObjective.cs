using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>One thing the racing pilot flies at: a point, the radius the hull has to pass
    /// within, and an id that changes whenever it is a NEW thing to fly at.</summary>
    public struct SkimRaceTarget
    {
        public Vector3 Position;
        public float Radius;
        public int Id;
    }

    /// <summary>
    /// WHAT a <see cref="SkimRacePilot"/> races for - the only part of the pilot that knows which
    /// mode it is in. The driver itself only ever sees a course polyline, a target point with a
    /// radius, and a progress count; this answers those three from the mode's own live state.
    ///
    /// <list type="bullet">
    /// <item><b>Skim Race</b> (<see cref="CrystalTrackObjective"/>): the course is the waypoint
    /// track's ribbon, the target is this domain's crystal, progress is crystals.</item>
    /// <item><b>Regatta</b> (<see cref="RegattaRingObjective"/>): the course is this domain's rail,
    /// the target is the pilot's next ring, progress is gates threaded.</item>
    /// <item><b>Friction</b> (<see cref="CrystalTrackObjective"/>, as Skim Race): its Squirrel racers skim
    /// the mode's own waypoint ring for their domain's crystal under the Rhino hunters.</item>
    /// </list>
    ///
    /// One instance per pilot: an objective may hold per-pilot state (the crystal it is locked
    /// on to, a cached scene lookup). Read-only by contract, like the pilot: it observes the
    /// game and never writes it.
    /// </summary>
    public abstract class SkimRaceObjective
    {
        /// <summary>The objective for this match's mode, or null when no racing objective
        /// exists for it (the pilot is then not installed).</summary>
        public static SkimRaceObjective For(GameDataSO gameData)
        {
            if (gameData == null) return null;
            return gameData.GameMode switch
            {
                GameModes.SkimRace => new CrystalTrackObjective(gameData),
                GameModes.Regatta => new RegattaRingObjective(gameData),
                GameModes.Friction => new CrystalTrackObjective(gameData),
                _ => null,
            };
        }

        protected readonly GameDataSO GameData;

        protected SkimRaceObjective(GameDataSO gameData) => GameData = gameData;

        /// <summary>The pilot this objective races for, set by <see cref="SkimRacePilot.Bind"/>. Read by
        /// an objective that coordinates a TEAM of pilots (<see cref="CrystalTrackObjective"/> and
        /// <see cref="SkimRaceTeamPlan"/>); null when an objective is driven without a pilot.</summary>
        public SkimRacePilot Pilot { get; internal set; }

        /// <summary>The racing line, from what the game actually laid. False until it exists
        /// (tracks lay over several frames); the pilot retries.</summary>
        public abstract bool TryBuildCourse(IVesselStatus status, out SkimRaceCourse course);

        /// <summary>What to fly at right now. False is a normal transient state (between a
        /// pickup and its respawn, or the race is over); the pilot follows the course.</summary>
        public abstract bool TryGetTarget(IVesselStatus status, Vector3 position, out SkimRaceTarget target);

        /// <summary>This pilot's OWN count - a rise is "I just took one".</summary>
        public abstract int OwnProgress(IVesselStatus status);

        /// <summary>The count the race is scored on for this pilot (Skim Race: the domain's
        /// shared crystals).</summary>
        public abstract int SharedProgress(IVesselStatus status);

        /// <summary>How many are left before the race ends for this pilot.</summary>
        public abstract int Remaining(IVesselStatus status);

        /// <summary>Forget per-race state (a new race on the same pilot).</summary>
        public virtual void Reset() { }

        /// <summary>Whether a race played by hand in the editor records itself
        /// (<see cref="SkimRaceRaceRecorder"/>, which reads Skim Race's crystals).</summary>
        public virtual bool RecordsManualRaces => false;

        /// <summary>
        /// Whether a SUPER-SHIELDED prism is this pilot's own course - the racing line it skims -
        /// rather than mass it must keep clear of. Skim Race lays one super-shielded track, so every
        /// such prism is the course. A race that lays several (Regatta's three braided rails) says
        /// which one is this pilot's, and the others reach the mass guard as obstacles.
        /// </summary>
        public virtual bool IsCourseMass(IVesselStatus status, Prism prism) => true;

        /// <summary>
        /// Whether the driver may leave the line and fly straight at the target once its boost is
        /// banked (<see cref="SkimRaceAIConfigSO.DirectBoost"/>). Right on Skim Race, where the
        /// crystal sits beside the only track; wrong where the straight line crosses other mass.
        /// </summary>
        public virtual bool AllowsDirectFlight => true;
    }

    /// <summary>Skim Race: the domain's crystal along the waypoint track - the pilot's own Skim Race
    /// behaviour, split out of it: nearest crystal for a pilot alone on its domain, the team plan's
    /// crystal when two or more AI on one machine fly for one team (<see cref="SkimRaceTeamPlan"/>), and
    /// the pilot's own ring when it shares its domain any other way (<see cref="SkimRaceCoopShare"/>).</summary>
    public sealed class CrystalTrackObjective : SkimRaceObjective
    {
        Crystal _target;
        Crystal _radiusOf;
        float _radius;

        public CrystalTrackObjective(GameDataSO gameData) : base(gameData) { }

        // Skim Race only. The recorder files a hand-played race under BenchmarkResults/SkimRaceAI/manual_I<n>, next to
        // the Skim Race benchmark runs and timed against Skim Race's limits; a Friction race (its own ring, hunters
        // taking lives) filed there would read as a slow Skim Race AI.
        public override bool RecordsManualRaces => GameData != null && GameData.GameMode == GameModes.SkimRace;

        public override void Reset() => _target = null;

        public override bool TryBuildCourse(IVesselStatus status, out SkimRaceCourse course) =>
            SkimRaceCourseSource.TryBuildFromScene(out course);

        public override bool TryGetTarget(IVesselStatus status, Vector3 position, out SkimRaceTarget target)
        {
            // The authoritative active crystal for this domain. When other AI on THIS machine fly for the
            // same team, the team plan shares the crystals out so no two chase the same one
            // (SkimRaceTeamPlan). A pilot the plan has nothing for still shares its domain when the roster
            // says so - a teammate flown on another machine, or by a person - and then flies its own ring
            // and never its teammate's (SkimRaceCoopShare: one ring per spawn point, no turning back). A
            // pilot alone on its domain flies the nearest, as it always has.
            var planned = Pilot != null ? SkimRaceTeamPlan.TargetFor(Pilot, status.Domain) : null;
            if (planned != null) _target = planned;
            else
            {
                SkimRaceCoopShare.RankInDomain(GameData.Players, status.Player, out int rank, out int pilots);
                _target = SkimRaceCoopShare.Select(status.Domain, position, _target, rank, pilots);
            }
            target = default;
            if (_target == null) return false;
            target.Position = _target.transform.position;
            target.Radius = CaptureRadius(_target);
            target.Id = _target.GetInstanceID();
            return true;
        }

        public override int OwnProgress(IVesselStatus status)
        {
            var stats = status.Player?.RoundStats;
            return stats != null ? stats.CrystalsCollected : 0;
        }

        public override int SharedProgress(IVesselStatus status)
        {
            int sum = 0;
            var list = GameData.RoundStatsList;
            for (int i = 0; i < list.Count; i++)
                if (list[i] != null && list[i].Domain == status.Domain) sum += list[i].CrystalsCollected;
            return sum;
        }

        public override int Remaining(IVesselStatus status) =>
            Mathf.Max(0, GameData.CrystalTargetCount - SharedProgress(status));

        /// <summary>World radius of the crystal's pickup sphere — what the hull has to touch. For a
        /// race-ring crystal (<see cref="CrystalRaceRing"/>) it is the mouth the pilot must thread,
        /// at the same inner fraction Regatta's pilot aims for, so it flies through the ring rather
        /// than at its rim.</summary>
        float CaptureRadius(Crystal c)
        {
            if (c == _radiusOf) return _radius;
            _radiusOf = c;
            _radius = 0f;
            if (c != null && c.TryGetComponent(out CrystalRaceRing ring))
                _radius = ring.MouthRadius * RegattaRingObjective.CaptureFractionOfMouth;
            else if (c != null && c.TryGetComponent(out SphereCollider sc))
            {
                var s = sc.transform.lossyScale;
                _radius = sc.radius * MathfNoAlloc.Max(Mathf.Abs(s.x), Mathf.Abs(s.y), Mathf.Abs(s.z));
            }
            return _radius;
        }
    }
}
