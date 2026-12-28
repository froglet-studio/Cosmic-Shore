using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The sky drawn once into a cubemap (<see cref="SkyCubeBake"/>): every direction must land on the texel the GPU reads
    /// it back from, or the sky is mirrored or turned a face. Also the assets it needs, and who gets it.
    /// </summary>
    public class SkyCubeBakeTests
    {
        const string MaterialPath = "Assets/Resources/" + SkyCubeBake.ResourcePath + ".mat";

        /// <summary>
        /// The Direct3D cubemap lookup: which face a direction reads and where on it, (0,0) being the first texel of the
        /// first row (Direct3D 11.3 specification 7.18.11, "Coordinates for cubes"; OpenGL's table 8.19 is the same).
        /// </summary>
        static void Lookup(Vector3 d, out int face, out Vector2 uv)
        {
            var a = new Vector3(Mathf.Abs(d.x), Mathf.Abs(d.y), Mathf.Abs(d.z));
            float sc, tc, ma;
            if (a.x >= a.y && a.x >= a.z)
            {
                ma = a.x; face = d.x > 0f ? 0 : 1;
                sc = d.x > 0f ? -d.z : d.z; tc = -d.y;
            }
            else if (a.y >= a.z)
            {
                ma = a.y; face = d.y > 0f ? 2 : 3;
                sc = d.x; tc = d.y > 0f ? d.z : -d.z;
            }
            else
            {
                ma = a.z; face = d.z > 0f ? 4 : 5;
                sc = d.z > 0f ? d.x : -d.x; tc = -d.y;
            }
            uv = new Vector2((sc / ma + 1f) * 0.5f, (tc / ma + 1f) * 0.5f);
        }

        [Test]
        public void EveryDirection_IsDrawnOnTheTexelItIsReadFrom([Values(true, false)] bool uvStartsAtTop)
        {
            for (int i = 0; i < 400; i++)
            {
                // A golden-angle spiral: even over the sphere, and never exactly on a cube edge.
                float y = 1f - 2f * (i + 0.5f) / 400f, r = Mathf.Sqrt(1f - y * y), turn = i * 2.399963f;
                var direction = new Vector3(r * Mathf.Cos(turn), y, r * Mathf.Sin(turn));
                Lookup(direction, out int face, out var read);

                var clip = SkyCubeBake.FaceMatrix(face, uvStartsAtTop) * new Vector4(direction.x, direction.y, direction.z, 1f);
                Assert.Greater(clip.w, 0f, $"{direction} is behind face {(CubemapFace)face}");
                var ndc = new Vector2(clip.x, clip.y) / clip.w;
                Assert.That(clip.z / clip.w, Is.InRange(0f, 1f), "inside the clip volume");

                // Clip +y is the first row where textures start at the top, the last where they do not.
                var drawn = new Vector2((ndc.x + 1f) * 0.5f, uvStartsAtTop ? (1f - ndc.y) * 0.5f : (ndc.y + 1f) * 0.5f);
                Assert.AreEqual(read.x, drawn.x, 1e-4f, $"column of {direction} on {(CubemapFace)face}");
                Assert.AreEqual(read.y, drawn.y, 1e-4f, $"row of {direction} on {(CubemapFace)face}");
            }
        }

        [Test]
        public void Material_LoadsFromResources_WithItsShaderAndCube()
        {
            var material = Resources.Load<Material>(SkyCubeBake.ResourcePath);
            Assert.IsNotNull(material, $"{MaterialPath} is missing");
            Assert.AreEqual("CosmicShore/BakedSkyCube", material.shader.name);
            Assert.IsTrue(material.HasProperty("_Cube"));
        }

        [Test]
        public void EveryCellSky_UsesTheShaderTheBakeKnows()
        {
            var sky = AssetDatabase.LoadAssetAtPath<Material>("Assets/_Graphics/Skyboxes/CellParts/Sky Murk.mat");
            Assert.IsNotNull(sky, "Skim Race's sky is missing");
            Assert.AreEqual(SkyCubeBake.LiveShaderName, sky.shader.name);
        }

        [Test]
        public void ShippedPresets_DrawTheSkyOnceUpToHigh_AndNeverOnTheTopTwo()
        {
            var asset = Resources.Load<QualityPresetCutsSO>(QualityPresetCutsSO.ResourcePath);
            for (var preset = QualityPresetSetting.VeryLow; preset <= QualityPresetSetting.Ultra; preset++)
                Assert.AreEqual(preset <= QualityPresetSetting.High, asset.For(preset).DrawSkyOnceOnBuiltInGpu, preset.ToString());
        }

        [Test]
        public void AGraphicsCard_NeverDrawsTheSkyOnce_UnlessAsked()
        {
            var before = GraphicsCuts.SkyOnceOverride;
            var preset = GraphicsCuts.Preset;
            try
            {
                GraphicsCuts.SkyOnceOverride = null;
                GraphicsCuts.SetPreset(QualityPresetSetting.High);
                Assert.AreEqual(GraphicsCuts.BuiltInGpu, GraphicsCuts.DrawsSkyOnce);
                GraphicsCuts.SkyOnceOverride = !GraphicsCuts.BuiltInGpu;
                Assert.AreEqual(!GraphicsCuts.BuiltInGpu, GraphicsCuts.DrawsSkyOnce);
            }
            finally
            {
                GraphicsCuts.SkyOnceOverride = before;
                if (preset.HasValue) GraphicsCuts.SetPreset(preset.Value);
            }
        }
    }
}
