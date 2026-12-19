using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The crystal capture's shard burst (world-look round R1, 2026-12-09): the burst replaced the
    /// flat husk on every element crystal, and the fusion's mate spark is layered on every hull
    /// fusion. These guard the look language's rules the gate measured offline (verify.py) on the
    /// assets the game actually loads: nothing pops, nothing outlasts its payoff, and every husk
    /// prefab still carries the Impact its pool and Crystal.Explode reach for.
    /// </summary>
    public class CrystalShardBurstTests
    {
        const string CaptureConfig = "Assets/_SO_Assets/LookKit/CrystalCaptureShardBurst.asset";
        const string SparkConfig = "Assets/_SO_Assets/LookKit/CrystalFusionMateSpark.asset";

        static readonly string[] Husks =
        {
            "Assets/_Prefabs/Environment/MassDandruff.prefab",
            "Assets/_Prefabs/Environment/CrystalChargeDandruff.prefab",
            "Assets/_Prefabs/Environment/SpaceDandruff.prefab",
            "Assets/_Prefabs/Environment/CrystalTimeDandruff.prefab",
            "Assets/_Prefabs/LookKit/CrystalShardBurstOmni.prefab",
        };

        static CrystalShardBurstConfigSO Load(string path)
        {
            var config = AssetDatabase.LoadAssetAtPath<CrystalShardBurstConfigSO>(path);
            Assert.IsNotNull(config, $"{path} is missing - run Tools/Build/look_kit/wire_crystal_capture.py");
            return config;
        }

        [TestCase(CaptureConfig)]
        [TestCase(SparkConfig)]
        public void Burst_BloomsInAndDissolvesOut_NeverPops(string path)
        {
            var config = Load(path);
            Assert.Greater(config.ShardCount, 0);
            for (int i = 0; i < config.ShardCount; i++)
            {
                config.Pose(i, 0f, out _, out _, out float birthScale, out _);
                config.Pose(i, 1f, out _, out _, out _, out float deathOpacity);
                Assert.AreEqual(0f, birthScale, 1e-5f, $"shard {i} pops in");
                Assert.AreEqual(0f, deathOpacity, 1e-5f, $"shard {i} pops out");
            }
        }

        [Test]
        public void CaptureBurst_NeverOutlastsThePickupBeat()
        {
            // LOOK_LANGUAGE rule 13: the shipped pickup beat (0.44 s) is the yardstick.
            var capture = ScriptableObject.CreateInstance<CrystalCaptureConfigSO>();
            try { Assert.LessOrEqual(Load(CaptureConfig).LifeSeconds, capture.TotalDuration + 1e-4f); }
            finally { Object.DestroyImmediate(capture); }
        }

        [Test]
        public void MateSpark_IsGoneBeforeTheMateEnds()
        {
            var fusion = Resources.Load<CrystalHullFusionConfigSO>(CrystalHullFusionConfigSO.ResourcePath);
            Assert.IsNotNull(fusion);
            Assert.IsNotNull(fusion.MateSpark, "the fusion config names no mate spark");
            Assert.Less(fusion.MateBodyGain, 1f, "the mate is a contrast flare: the body darkens");
            foreach (var entry in fusion.Entries)
                Assert.LessOrEqual(Load(SparkConfig).LifeSeconds, entry.mateSeconds * entry.Scale + 1e-4f,
                    $"{entry.vessel}/{entry.element}: the spark outlasts the mate");
        }

        [Test]
        public void Burst_MovesTheShardsOutOfOnePlane()
        {
            // Rule 1: a burst whose shards all travel one way is a streak, not a volume.
            var config = Load(CaptureConfig);
            var min = Vector3.positiveInfinity;
            var max = Vector3.negativeInfinity;
            for (int i = 0; i < config.ShardCount; i++)
            {
                config.Pose(i, 0.6f, out var offset, out _, out _, out _);
                min = Vector3.Min(min, offset);
                max = Vector3.Max(max, offset);
            }
            var extent = max - min;
            float thinnest = Mathf.Min(extent.x, Mathf.Min(extent.y, extent.z));
            Assert.Greater(thinnest, 0.2f, "the burst lies in a plane");
        }

        [TestCaseSource(nameof(Husks))]
        public void HuskPrefab_IsAPooledShardBurst(string path)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            Assert.IsNotNull(prefab, path);
            Assert.IsTrue(prefab.TryGetComponent(out Impact _), $"{path}: no Impact - the pool and Crystal.Explode reach for it");
            Assert.IsTrue(prefab.TryGetComponent(out CrystalShardBurst burst), $"{path}: no CrystalShardBurst");
            Assert.IsNotNull(burst.Config, $"{path}: the burst names no config");
            Assert.AreEqual(burst.Config.ShardCount, burst.RendererCount, $"{path}: one renderer per shard");
            Assert.IsFalse(prefab.TryGetComponent(out Renderer _), $"{path}: the flat husk renderer is still on the root");
        }
    }
}
