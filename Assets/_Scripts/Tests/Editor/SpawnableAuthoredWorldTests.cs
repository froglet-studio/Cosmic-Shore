using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Every cell made by the cell kit loads in Unity: its layout reads, stands outside the nucleus and
    /// inside the membrane, prepares planting ground, and favours no team.
    /// </summary>
    public class SpawnableAuthoredWorldTests
    {
        const float NucleusRadius = 392f;
        const float MembraneRadius = 1200f;
        const float TeamVolumeTolerance = 0.02f;

        static IEnumerable<string> Worlds()
        {
            foreach (var guid in AssetDatabase.FindAssets("SpawnableAuthored t:Prefab", new[] { "Assets/_Prefabs/Spawnables" }))
                yield return AssetDatabase.GUIDToAssetPath(guid);
        }

        [Test]
        public void EveryAuthoredWorldLoads([ValueSource(nameof(Worlds))] string path)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            Assert.IsTrue(prefab.TryGetComponent(out SpawnableAuthoredWorld world), $"{path} has no SpawnableAuthoredWorld");

            world.GetTrailData();
            var volume = new Dictionary<Domains, float>();
            Assert.That(world.CachedLays, Is.Not.Empty, "the layout did not read");
            Assert.That(world.PlantingSites, Is.Not.Empty, "the world prepares no planting ground");
            foreach (var lay in world.CachedLays)
            {
                float r = lay.Point.Position.magnitude;
                Assert.That(r, Is.InRange(NucleusRadius, MembraneRadius));
                var s = lay.Point.Scale;
                volume.TryGetValue(lay.Domain, out float v);
                volume[lay.Domain] = v + s.x * s.y * s.z;
            }
            float jade = volume[Domains.Jade];
            Assert.That(volume[Domains.Ruby], Is.EqualTo(jade).Within(jade * TeamVolumeTolerance));
            Assert.That(volume[Domains.Gold], Is.EqualTo(jade).Within(jade * TeamVolumeTolerance));
            world.ReleaseGeneratedData();
        }

        [Test]
        public void NoListedWorldIsHeldInMemoryByTheMenu()
        {
            var held = new List<string>();
            foreach (var path in AssetDatabase.GetDependencies("Assets/Resources/WorldLibrary.asset", true))
                if (path.StartsWith("Assets/_SO_Assets/Cell Configs/") && path.EndsWith(".bytes"))
                    held.Add(path);
            Assert.That(held, Is.Empty, "a listed world references its layout: python3 Tools/Build/cell_kit/cell.py list moves it");
        }

        [Test]
        public void AMissingLayoutDoesNotRead() =>
            Assert.IsFalse(SpawnableAuthoredWorld.TryRead(null, out _, out _));
    }
}
