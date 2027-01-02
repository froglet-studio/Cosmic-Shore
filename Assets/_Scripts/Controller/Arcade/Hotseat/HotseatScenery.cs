using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>What Hotseat puts in its cell (HOTSEAT.md), shared by the match and the card's preview: the white Cacti at
    /// the nucleus's centre, and the course's obstacles.</summary>
    public sealed class HotseatScenery
    {
        public const string ObstacleOwnerId = "HotseatObstacle";

        readonly HotseatSettingsSO _settings;
        Material _cactusBlockLook, _cactusStalkLook;

        /// <summary>The Cacti that marks the centre; null when the settings name none. Look only, ships fly through it.</summary>
        public Transform Cactus { get; private set; }
        public Transform ObstacleRoot { get; private set; }
        public readonly List<Prism> Obstacles = new();

        public HotseatScenery(HotseatSettingsSO settings) => _settings = settings;

        /// <summary>The game's own plant, drawn part by part with its own meshes and materials, but with nothing to hit.</summary>
        public void PlantCactus(Transform parent = null)
        {
            if (Cactus || !_settings.cactusShape || !_settings.cactusStalk) return;
            Cactus = new GameObject("HotseatCactus").transform;
            Cactus.SetParent(parent, false);
            Cactus.localScale = Vector3.one * _settings.cactusScale;
            _cactusBlockLook = White(_settings.cactusBlockMaterial, "_DarkColor");
            _cactusStalkLook = White(_settings.cactusStalk.GetComponent<Renderer>().sharedMaterial, "_DullColor");
            foreach (var part in _settings.cactusShape.blocks) AddPart(Cactus, part, _settings.cactusBlock, _cactusBlockLook);
            foreach (var part in _settings.cactusShape.stalks) AddPart(Cactus, part, _settings.cactusStalk.sharedMesh, _cactusStalkLook);
        }

        /// <summary>Lays every obstacle of <paramref name="course"/> round <paramref name="origin"/>, as real prisms.</summary>
        public void LayObstacles(HotseatCourse course, Vector3 origin)
        {
            if (!_settings.obstaclePrefab) return;
            ObstacleRoot = new GameObject("HotseatObstacles").transform;
            ObstacleRoot.position = origin;
            var trail = new Trail();
            foreach (var block in course.Blocks)
                Obstacles.Add(PrismTrailBuilder.LayOne(_settings.obstaclePrefab,
                    new PrismLay(new SpawnPoint(block.Position, block.Rotation, block.Scale), Domains.Blue, _settings.obstacleKind),
                    ObstacleRoot, trail, ObstacleOwnerId, admitAuthoredScale: true));
        }

        public void Clear()
        {
            if (Cactus) Object.Destroy(Cactus.gameObject);
            if (_cactusBlockLook) Object.Destroy(_cactusBlockLook);
            if (_cactusStalkLook) Object.Destroy(_cactusStalkLook);
            Cactus = null;
            foreach (var prism in Obstacles)
                if (prism && prism.ownerID == ObstacleOwnerId && !EnvironmentPrismPool.TryRelease(prism)) Object.Destroy(prism.gameObject);
            Obstacles.Clear();
            if (ObstacleRoot) Object.Destroy(ObstacleRoot.gameObject);
            ObstacleRoot = null;
        }

        /// <summary>One mesh of a model: a picture of a part, with no collider.</summary>
        public static void AddPart(Transform parent, SpawnPoint at, Mesh mesh, Material look)
        {
            var part = new GameObject("Part", typeof(MeshFilter), typeof(MeshRenderer));
            part.transform.SetParent(parent, false);
            part.transform.SetLocalPositionAndRotation(at.Position, at.Rotation);
            part.transform.localScale = at.Scale;
            part.GetComponent<MeshFilter>().sharedMesh = mesh;
            var renderer = part.GetComponent<MeshRenderer>();
            renderer.sharedMaterial = look;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        Material White(Material plant, string face)
        {
            var white = new Material(plant);
            white.SetColor("_BrightColor", Color.white * _settings.cactusRim);
            white.SetColor(face, Color.white * _settings.cactusFace);
            return white;
        }
    }
}
