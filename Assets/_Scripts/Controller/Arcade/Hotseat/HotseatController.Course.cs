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
        const string ObstacleOwnerId = HotseatScenery.ObstacleOwnerId;
        const float TravelSendStep = 40f;      // units between two of the server's corrections
        const float TravelDriftLimit = 30f;    // a peer farther off than this snaps to the server's

        readonly NetworkVariable<int> n_CourseSeed = new(0);
        readonly NetworkVariable<float> n_Travelled = new(0f);

        readonly Dictionary<Prism, Vector3> _obstacleCentres = new();   // world, for the AI to fly round
        HotseatScenery _scenery;
        HotseatCourse _course;
        float _travelled;
        bool _travelling;

        void OpenCourse()
        {
            _travelled = 0f;
            _travelling = false;
            _scenery = new HotseatScenery(settings);
            _scenery.PlantCactus();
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
            _scenery.LayObstacles(_course, arenaCell.transform.position);
            for (int i = 0; i < _scenery.Obstacles.Count; i++)
                _obstacleCentres[_scenery.Obstacles[i]] = arenaCell.transform.position + _course.Blocks[i].Centre;
        }

        void TickCourse(float dt)
        {
            if (_scenery?.Cactus) _scenery.Cactus.position = arenaCell.NucleusCentre;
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
            _scenery?.Clear();
            _scenery = null;
            _obstacleCentres.Clear();
        }
    }
}
