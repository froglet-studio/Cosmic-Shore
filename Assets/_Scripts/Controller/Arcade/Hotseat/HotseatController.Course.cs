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
        float _cactusScale;
        float _poppedAt = float.NegativeInfinity;
        Domains _lastTeam = Domains.Blue;      // the last team to have the nucleus; it stays while the nucleus is empty
        Transform _cactus;                     // marks the centre; look only, ships fly through it

        void OpenCourse()
        {
            _travelled = 0f;
            _travelling = false;
            _lastTeam = Domains.Blue;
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

        /// <summary>A white Cacti at the nucleus's centre: the spot everyone is fighting for. The game's own plant, grown from
        /// one seed into a single mesh: it has no blocks to hit, so ships fly through it.</summary>
        void ShowCactus()
        {
            if (!_cactus)
            {
                if (!settings.cactusPlant || !settings.cactusBlock || !settings.cactusStalk) return;
                var mesh = GrowCactus();
                _cactus = new GameObject("HotseatCactus", typeof(MeshFilter), typeof(MeshRenderer)).transform;
                _cactus.GetComponent<MeshFilter>().sharedMesh = mesh;
                var look = _cactus.GetComponent<MeshRenderer>();
                look.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                var block = new Material(settings.cactusBlockMaterial);
                block.SetColor("_BrightColor", Color.white * settings.cactusGlow);
                block.SetColor("_DarkColor", Color.white * settings.cactusFace);
                var stalk = new Material(settings.cactusStalk.GetComponent<Renderer>().sharedMaterial);
                stalk.SetColor("_BrightColor", Color.white * settings.cactusGlow);
                stalk.SetColor("_DullColor", Color.white * settings.cactusFace);
                look.sharedMaterials = new[] { block, stalk };
                var size = mesh.bounds.size;
                _cactusScale = settings.cactusSize / Mathf.Max(size.x, Mathf.Max(size.y, size.z));
            }
            _cactus.localScale = Vector3.one * (_cactusScale * HotseatRules.CactusSize(Time.time, Time.time - _poppedAt,
                settings.cactusBreath, settings.cactusBreathSeconds, settings.cactusPop, settings.cactusPopSeconds));
            _cactus.SetPositionAndRotation(arenaCell.NucleusCentre,
                Quaternion.Euler(0f, Time.time * settings.cactusTurnSpeed, 0f));
        }

        /// <summary>A different team has the nucleus: the plant pops.</summary>
        void PopCactus(Domains holder)
        {
            if (holder == Domains.Blue || holder == _lastTeam) return;
            _lastTeam = holder;
            _poppedAt = Time.time;
        }

        /// <summary>The plant as one mesh about its own middle: blocks, then stalks.</summary>
        Mesh GrowCactus()
        {
            var parts = new List<SpawnPoint>();
            settings.cactusPlant.TryPreviewGrowth(settings.cactusParts, settings.cactusSeed, parts);
            var stalk = settings.cactusStalk.transform;
            var stalkInBranch = Matrix4x4.TRS(stalk.localPosition, stalk.localRotation, stalk.localScale);
            var blocks = new List<CombineInstance>();
            var stalks = new List<CombineInstance>();
            foreach (var part in parts)
            {
                var at = Matrix4x4.TRS(part.Position, part.Rotation, part.Scale);
                // A leaf is a flat block; a branch is scaled evenly.
                if (!Mathf.Approximately(part.Scale.x, part.Scale.z)) blocks.Add(new CombineInstance { mesh = settings.cactusBlock, transform = at });
                else stalks.Add(new CombineInstance { mesh = settings.cactusStalk.sharedMesh, transform = at * stalkInBranch });
            }

            var blockMesh = Combined(blocks, true);
            var stalkMesh = Combined(stalks, true);
            var middle = Matrix4x4.Translate(-blockMesh.bounds.center);
            var plant = Combined(new List<CombineInstance>
            {
                new() { mesh = blockMesh, transform = middle },
                new() { mesh = stalkMesh, transform = middle },
            }, false);
            Destroy(blockMesh);
            Destroy(stalkMesh);
            return plant;
        }

        static Mesh Combined(List<CombineInstance> parts, bool asOne)
        {
            var mesh = new Mesh { indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            mesh.CombineMeshes(parts.ToArray(), asOne, true);
            return mesh;
        }

        void FellCactus()
        {
            if (!_cactus) return;
            Destroy(_cactus.GetComponent<MeshFilter>().sharedMesh);
            foreach (var material in _cactus.GetComponent<MeshRenderer>().sharedMaterials) Destroy(material);
            Destroy(_cactus.gameObject);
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
            FellCactus();
            foreach (var prism in _obstacles)
                if (prism && prism.ownerID == ObstacleOwnerId && !EnvironmentPrismPool.TryRelease(prism)) Destroy(prism.gameObject);
            _obstacles.Clear();
            _obstacleCentres.Clear();
            if (_obstacleRoot) Destroy(_obstacleRoot.gameObject);
            _obstacleRoot = null;
        }
    }
}
