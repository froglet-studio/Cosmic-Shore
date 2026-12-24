#if UNITY_EDITOR
using System.IO;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The soliton disk (Docs/BLACK_HOLE.md §5.6; Yash, 2026-12-19: no fixed accretion disk, "the prisms creating the
    /// disk"): a prism a black hole swallows is drawn as fragments winding round the hole and draining into it, on the
    /// consumption's own burst (<c>PrismBurstAccretionPose</c>). It fails silently in three ways: a config that puts the
    /// rim inside the inner edge draws nothing; a culling reach smaller than the shader's hides the disk at the screen's
    /// edge; and a suction that stops asking the hole for its disk falls back to the straight suction with no error.
    /// The maths itself is proved by <c>Tools/Shaders/verify_prism_collision_burst.py</c> (section D).
    /// </summary>
    public class BlackHoleSolitonDiskTests
    {
        const string HlslPath = "Assets/_Graphics/Materials/Graphs/PrismCollisionBurst.hlsl";
        const string ShaderPath = "Assets/_Graphics/Materials/Graphs/PrismCollisionBurst.shader";
        const string LodPath = "Assets/_Scripts/Utility/Effects/PrismInteractionLod.cs";
        const string ConfigAssetPath = "Assets/Resources/" + BlackHoleRegistry.ConfigResourcePath + ".asset";

        static BlackHoleConfigSO LoadConfig()
        {
            var config = AssetDatabase.LoadAssetAtPath<BlackHoleConfigSO>(ConfigAssetPath);
            return config != null ? config : ScriptableObject.CreateInstance<BlackHoleConfigSO>();
        }

        [Test]
        public void Config_ShipsADiskOutsideTheShadow()
        {
            var config = LoadConfig();
            float inner = config.DiskInnerHorizons, rim = config.DiskRimHorizons;
            Assert.Greater(inner, config.ShadowSize, "the disk's inner edge must sit outside the shadow: a fragment is gone before it.");
            Assert.AreEqual(config.TidalFadeHorizons.x, inner, 1e-4f, "the disk ends where a stretched prism is gone (liteTidalFade.x).");
            Assert.Greater(rim, inner * 1.1f, "the shipped rim must be outside the inner edge, or there is no disk.");
            Vector4 shape = config.DiskShape;
            Assert.That(shape.x, Is.InRange(0.25f, 4f), "turns");
            Assert.That(shape.y, Is.InRange(1f, 12f), "stretch: PrismBurstAccretionReach is proved for a stretch up to 12.");
            Assert.That(shape.z, Is.InRange(0f, 1f), "flatten");
            Assert.That(shape.w, Is.InRange(0f, 0.8f), "band");
        }

        [Test]
        public void Disk_DefaultIsNoDisk()
        {
            Assert.IsFalse(default(PrismCollisionBurst.AccretionDisk).Exists, "a suction with no disk must stay the ordinary suction.");
            Assert.IsFalse(new PrismCollisionBurst.AccretionDisk { Axis = Vector3.up }.Exists, "a zero rim is no disk.");
            Assert.IsTrue(new PrismCollisionBurst.AccretionDisk { Axis = Vector3.up, Rim = 9f, Inner = 2.7f }.Exists);
            Assert.IsFalse(BlackHoleWarp.TryGetDisk(null, out var none), "no sink, no disk.");
            Assert.IsFalse(none.Exists);
        }

        [Test]
        public void Reach_IsTheShadersSum()
        {
            string hlsl = File.ReadAllText(HlslPath);
            StringAssert.Contains("return max(sinkDistance, rim) + 5.5 * radius;", hlsl,
                "AccretionReach is the HLSL's PrismBurstAccretionReach: change both together.");
            Assert.AreEqual(9f + 5.5f * 2f, PrismCollisionBurst.AccretionReach(2f, 4f, 9f), 1e-5f, "inside the rim: the rim sets it");
            Assert.AreEqual(30f + 5.5f * 2f, PrismCollisionBurst.AccretionReach(2f, 30f, 9f), 1e-5f, "outside the rim: the distance sets it");
        }

        [Test]
        public void Suction_AsksTheHoleForItsDisk_AndTheShaderDrawsIt()
        {
            string lod = File.ReadAllText(LodPath);
            StringAssert.Contains("BlackHoleWarp.TryGetDisk(target, out var disk)", lod,
                "PrismInteractionLod.TrySuction must ask whether the sink is a black hole with a disk.");
            Assert.AreEqual(2, lod.Split(new[] { "disk: disk" }, System.StringSplitOptions.None).Length - 1,
                "both the detail suction and the level-0 suction carry the disk.");

            string shader = File.ReadAllText(ShaderPath);
            StringAssert.Contains("PrismBurstAccretionPose(", shader, "the suction program must draw a stamped disk.");
            StringAssert.Contains("PRISM_BURST_PROP(float4, _SlicePlane).yzw", shader, "the disk is read from the stamp's free channels.");
            int cbufferEnd = shader.IndexOf("CBUFFER_END", System.StringComparison.Ordinal);
            int shape = shader.IndexOf("float4 _PrismAccretionShape;", System.StringComparison.Ordinal);
            Assert.Greater(shape, cbufferEnd, "_PrismAccretionShape is a per-frame global: outside UnityPerMaterial, or the SRP batcher breaks.");
            StringAssert.Contains("void PrismBurstAccretionPose(", File.ReadAllText(HlslPath));
        }
    }
}
#endif
