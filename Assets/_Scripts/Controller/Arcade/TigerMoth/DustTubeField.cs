using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// <see cref="DustTubes"/> in the world, for the Tiger Moth's games that lay them (Tapestry's spools, Sirocco's
    /// flues). Every peer lays the same slabs round the cell's centre when the countdown ends (the intensity is synced
    /// by then). They are scenery with the game's own prism rules, laid the way Palisade's arena is: in
    /// <see cref="Domains.Blue"/>, the platform's no-team colour, so every team's dust blights them, nobody's standing
    /// volume counts them until they are stolen, and their colour is the worn colour set's own. Nothing grows back.
    /// Nothing here reads or writes a vessel.
    ///
    /// <para>It also answers an AI's one question, where to fly for a run (<see cref="TryRunTarget"/>): to a point
    /// well outside the nearer mouth on the axis, then down the axis and out of the far mouth. Steering only.</para>
    /// </summary>
    public sealed class DustTubeField
    {
        /// <summary>Where one AI is on its run: which tube, which way through, and which leg.</summary>
        sealed class Run
        {
            public int Tube;
            public bool FromA;       // true: in at mouth A, out at mouth B
            public int Leg;          // 0 to the line-up point, 1 down the axis and through the bore
            public float LegEnds;    // a leg not finished by then is given up
        }

        readonly string _ownerId;
        readonly List<DustTubePart> _parts = new();
        readonly List<DustTubeRun> _runs = new();
        readonly List<Prism> _prisms = new();
        readonly Dictionary<IPlayer, Run> _aiRuns = new();
        readonly Dictionary<IPlayer, int> _nextTube = new();
        Transform _root;
        Vector3 _centre;

        /// <param name="ownerId">The owner id the slabs carry. It must not be a roster name, so no pilot is
        /// credited with laying them.</param>
        public DustTubeField(string ownerId) => _ownerId = ownerId;

        public int TubeCount => _runs.Count;
        public int SlabCount => _prisms.Count;

        /// <summary>AI runs since the tubes were laid: turned down an axis, came out of the far mouth, and given up
        /// (never lined up, or out of time in the bore). For the match-end line; a person's runs are not counted.</summary>
        public int RunsStarted { get; private set; }
        public int RunsThrough { get; private set; }
        public int RunsGivenUp { get; private set; }

        /// <summary>
        /// What became of the slabs: still neutral, standing in a team's colour (stolen), and gone (destroyed).
        /// With <see cref="SlabCount"/> this is a field's yield for a match: gone is what scored in Sirocco, and held
        /// times the slab's volume is what was stolen in Tapestry.
        /// </summary>
        public void Census(out int neutral, out int held, out int gone)
        {
            neutral = held = gone = 0;
            for (int i = 0; i < _prisms.Count; i++)
            {
                var prism = _prisms[i];
                if (!prism || prism.destroyed || !prism.gameObject.activeInHierarchy) gone++;
                else if (prism.Domain == Domains.Blue) neutral++;
                else held++;
            }
        }

        /// <summary>The census and the AI's runs in a few words, for a mode's match-end line.</summary>
        public string Summary()
        {
            Census(out int neutral, out int held, out int gone);
            return $"{_runs.Count} tubes, {_prisms.Count} slabs: {neutral} neutral, {held} held by a team, {gone} gone; " +
                   $"AI runs {RunsStarted} started, {RunsThrough} through, {RunsGivenUp} given up";
        }

        /// <summary>Lay <paramref name="spec"/>'s tubes round <paramref name="centre"/> with <paramref name="prefab"/>.
        /// Peer-local and identical everywhere: the layout is a pure function of the spec.</summary>
        public void Lay(Prism prefab, in DustTubeSpec spec, Vector3 centre)
        {
            Clear();
            if (!prefab) return;

            DustTubes.Lay(spec, _parts, _runs);
            if (_parts.Count == 0) return;

            _centre = centre;
            _root = new GameObject(_ownerId).transform;
            _root.position = centre;
            var trail = new Trail();
            for (int i = 0; i < _parts.Count; i++)
            {
                var part = _parts[i];
                var rotation = Quaternion.LookRotation(part.Forward, part.Up);
                // Laid after the arena-ready gate has cleared, so it must not join the reveal watch.
                var prism = PrismTrailBuilder.LayOne(prefab,
                    new PrismLay(new SpawnPoint(part.Position, rotation, part.Scale), Domains.Blue, part.Kind),
                    _root, trail, _ownerId, admitAuthoredScale: true, watchForReveal: false);
                if (prism) prism.CompletesAsLiveRibbon = true;
                _prisms.Add(prism);
            }
        }

        public void Clear()
        {
            for (int i = 0; i < _prisms.Count; i++)
            {
                var prism = _prisms[i];
                // A slab a pilot stole, or one the pool has handed on since, is no longer ours to return.
                if (!prism || prism.ownerID != _ownerId) continue;
                if (!EnvironmentPrismPool.TryRelease(prism)) Object.Destroy(prism.gameObject);
            }
            _prisms.Clear();
            _parts.Clear();
            _runs.Clear();
            _aiRuns.Clear();
            _nextTube.Clear();
            RunsStarted = RunsThrough = RunsGivenUp = 0;
            if (_root) Object.Destroy(_root.gameObject);
            _root = null;
        }

        /// <summary>Slabs of <paramref name="tube"/> still standing that <paramref name="team"/>'s dust would blight:
        /// the neutral ones and the ones a rival holds.</summary>
        public int HostileStanding(int tube, Domains team)
        {
            int n = 0;
            for (int i = 0; i < _prisms.Count; i++)
            {
                if (_parts[i].Tube != tube) continue;
                var prism = _prisms[i];
                if (!prism || prism.destroyed || !prism.gameObject.activeInHierarchy) continue;
                if (prism.Domain != team) n++;
            }
            return n;
        }

        /// <summary>Forget <paramref name="pilot"/>'s run, so its next one starts from a fresh choice of tube.</summary>
        public void EndRun(IPlayer pilot) => _aiRuns.Remove(pilot);

        /// <summary>
        /// The point an AI flies for on a tube run. False when no tube has at least <paramref name="minStanding"/>
        /// slabs left for its team, and once (with <paramref name="finished"/> true) when it comes out of a bore, so
        /// the caller can count the run and decide what comes next. Pilot <paramref name="seat"/> starts at tube
        /// <c>seat % tubes</c>, so a team's bots spread over the stack.
        /// </summary>
        public bool TryRunTarget(IPlayer pilot, int seat, Vector3 position, Vector3 forward, Domains team,
            int minStanding, float arriveDistance, float legSeconds, out Vector3 target, out bool finished)
        {
            target = default;
            finished = false;
            if (_runs.Count == 0 || pilot == null) return false;

            if (!_aiRuns.TryGetValue(pilot, out var run))
            {
                // The tube after the one it last flew; its seat's tube the first time.
                int wanted = _nextTube.TryGetValue(pilot, out int next) ? next : seat;
                int first = ((wanted % _runs.Count) + _runs.Count) % _runs.Count;
                if (!TryPickTube(first, team, minStanding, out int tube)) return false;
                run = new Run { Tube = tube, LegEnds = Time.time + legSeconds };
                _nextTube[pilot] = tube + 1;
                var line = _runs[tube];
                run.FromA = (position - (line.StageA + _centre)).sqrMagnitude
                            <= (position - (line.StageB + _centre)).sqrMagnitude;
                _aiRuns[pilot] = run;
            }

            var tubeLine = _runs[run.Tube];
            Vector3 through = run.FromA ? tubeLine.Axis : -tubeLine.Axis;
            Vector3 nearMouth = (run.FromA ? tubeLine.MouthA : tubeLine.MouthB) + _centre;
            // Where the hull is along the run (0 at the near mouth, the tube's length at the far one) and how far
            // off the axis.
            float along = Vector3.Dot(position - nearMouth, through);
            float off = Vector3.Distance(position, nearMouth + through * along);

            if (run.Leg == 0)
            {
                Vector3 stage = nearMouth - through * DustTubes.StageOut;
                bool atStage = (position - stage).sqrMagnitude <= arriveDistance * arriveDistance;
                // Already coming down the axis toward the mouth: no need to go out and line up.
                bool linedUp = along < 0f
                               && off <= Mathf.Max(DustTubes.ConeMin, -along * DustTubes.ConeSlope)
                               && Vector3.Dot(forward, through) >= DustTubes.ConeHeading;
                if (!atStage && !linedUp)
                {
                    if (Time.time < run.LegEnds) { target = stage; return true; }
                    // Never lined up (a rival's paint in the way, or a wide turn): give this tube up.
                    RunsGivenUp++;
                    _aiRuns.Remove(pilot);
                    finished = true;
                    return false;
                }
                run.Leg = 1;
                run.LegEnds = Time.time + legSeconds;
                RunsStarted++;
            }

            // Out through the far mouth's plane, or out of time: the run is over.
            if (along > tubeLine.Length || Time.time >= run.LegEnds)
            {
                if (along > tubeLine.Length) RunsThrough++;
                else RunsGivenUp++;
                _aiRuns.Remove(pilot);
                finished = true;
                return false;
            }

            // A point on the axis ahead of the hull: it closes onto the axis before the mouth and holds it inside.
            target = nearMouth + through * (Mathf.Max(along, -DustTubes.StageOut) + DustTubes.Lookahead);
            return true;
        }

        bool TryPickTube(int first, Domains team, int minStanding, out int tube)
        {
            for (int step = 0; step < _runs.Count; step++)
            {
                tube = (first + step) % _runs.Count;
                if (HostileStanding(tube, team) >= minStanding) return true;
            }
            tube = -1;
            return false;
        }
    }
}
