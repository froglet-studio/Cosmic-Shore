using System.Collections.Generic;
using CosmicShore.Data;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The travelling seat (HOTSEAT.md): the server picks one seed a match, and every peer builds the same
    /// <see cref="HotseatCourse"/> from it, lays its obstacles and carries the nucleus along it. Each peer flies the nucleus
    /// on its own clock; the server's distance, sent now and then, pulls a peer back that drifted.
    /// </summary>
    public partial class HotseatController
    {
        const string ObstacleOwnerId = "HotseatObstacle";
        const float TravelSendStep = 40f;      // units between two of the server's corrections
        const float TravelDriftLimit = 30f;    // a peer farther off than this snaps to the server's

        readonly NetworkVariable<int> n_CourseSeed = new(0);
        readonly NetworkVariable<float> n_Travelled = new(0f);

        readonly List<Prism> _obstacles = new();
        readonly Dictionary<Prism, Vector3> _obstacleCentres = new();   // world, for the AI to fly round
        Transform _obstacleRoot;
        HotseatCourse _course;
        float _travelled;
        bool _travelling;
        Transform _cactus;                     // marks the centre; look only, ships fly through it

        void OpenCourse()
        {
            _travelled = 0f;
            _travelling = false;
            n_CourseSeed.OnValueChanged += HandleCourseSeed;
            n_Travelled.OnValueChanged += HandleTravelled;
            if (IsServer)
            {
                n_Travelled.Value = 0f;
                n_CourseSeed.Value = Random.Range(1, int.MaxValue);
            }
            BuildCourse(n_CourseSeed.Value);
        }

        void HandleCourseSeed(int previous, int seed) => BuildCourse(seed);

        void HandleTravelled(float previous, float travelled)
        {
            if (!IsServer && Mathf.Abs(travelled - _travelled) > TravelDriftLimit) _travelled = travelled;
        }

        void BuildCourse(int seed)
        {
            if (seed == 0 || _course != null) return;
            _course = new HotseatCourse(seed, settings.pathReach, settings.obstacleCount, settings.obstacleNearPath,
                settings.obstacleScatter, settings.startClearRadius);
            if (!settings.obstaclePrefab) return;

            _obstacleRoot = new GameObject("HotseatObstacles").transform;
            _obstacleRoot.position = arenaCell.transform.position;
            var trail = new Trail();
            foreach (var block in _course.Blocks)
            {
                var prism = PrismTrailBuilder.LayOne(settings.obstaclePrefab,
                    new PrismLay(new SpawnPoint(block.Position, block.Rotation, block.Scale), Domains.Blue, settings.obstacleKind),
                    _obstacleRoot, trail, ObstacleOwnerId, admitAuthoredScale: true);
                _obstacles.Add(prism);
                _obstacleCentres[prism] = _obstacleRoot.position + block.Centre;
            }
        }

        /// <summary>The white cactus at the nucleus's centre: the spot everyone is fighting for. It turns, so it reads from
        /// every side.</summary>
        void ShowCactus()
        {
            if (!_cactus)
            {
                if (!settings.cactusMesh || !settings.cactusMaterial) return;
                var cactus = new GameObject("HotseatCactus", typeof(MeshFilter), typeof(MeshRenderer));
                cactus.GetComponent<MeshFilter>().sharedMesh = settings.cactusMesh;
                cactus.GetComponent<MeshRenderer>().sharedMaterial = settings.cactusMaterial;
                _cactus = cactus.transform;
                // The model is a thin shard: 2.5 times as deep gives it a round body.
                _cactus.localScale = new Vector3(1f, 1f, 2.5f) * (settings.cactusHeight / settings.cactusMesh.bounds.size.y);
            }
            _cactus.SetPositionAndRotation(arenaCell.NucleusCentre,
                Quaternion.Euler(0f, Time.time * settings.cactusTurnSpeed, 0f));
        }

        void TickCourse(float dt)
        {
            ShowCactus();
            if (_course == null || !_travelling) return;
            _travelled += NucleusSpeed * dt;
            arenaCell.MoveNucleus(NucleusCentreIn(0f));
            if (IsServer && Mathf.Abs(_travelled - n_Travelled.Value) >= TravelSendStep) n_Travelled.Value = _travelled;
        }

        /// <summary>Where the nucleus will be in <paramref name="seconds"/>, or was when that is negative.</summary>
        Vector3 NucleusCentreIn(float seconds) => _course == null
            ? arenaCell.NucleusCentre
            : arenaCell.transform.position + _course.PointAt(Mathf.Max(0f, _travelled + HotseatRules.DistanceIn(seconds, NucleusSpeed,
                settings.startSpeed, settings.topSpeed, settings.secondsToTopSpeed)));

        /// <summary>How the nucleus is moving right now, units a second.</summary>
        Vector3 NucleusVelocity => _travelling ? (NucleusCentreIn(0.25f) - NucleusCentreIn(0f)) * 4f : Vector3.zero;

        float NucleusSpeed =>
            HotseatRules.SpeedAfter(_travelled, settings.startSpeed, settings.topSpeed, settings.secondsToTopSpeed);

        void CloseCourse()
        {
            n_CourseSeed.OnValueChanged -= HandleCourseSeed;
            n_Travelled.OnValueChanged -= HandleTravelled;
            _travelling = false;
            _course = null;
            if (_cactus) Destroy(_cactus.gameObject);
            foreach (var prism in _obstacles)
                if (prism && prism.ownerID == ObstacleOwnerId && !EnvironmentPrismPool.TryRelease(prism)) Destroy(prism.gameObject);
            _obstacles.Clear();
            _obstacleCentres.Clear();
            if (_obstacleRoot) Destroy(_obstacleRoot.gameObject);
            _obstacleRoot = null;
        }
    }
}
