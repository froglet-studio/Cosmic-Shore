#if UNITY_EDITOR
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;

namespace CosmicShore.Tests
{
    /// <summary>
    /// The LensLite look of horizon holes (Docs/BLACK_HOLE.md §5.5; Yash, 2026-12-13: "a real black hole look ... the
    /// background around the hole warped and bent", "keeping performance the same"). It fails silently in three ways: a lost
    /// material puts every hole back on the glow; a shader that grows a second pass, a depth read or a full-screen copy
    /// quietly brings back the Studio lens's cost; and a bend formula that folds the view or a near fade that never lets go
    /// turns flying through a hole into a black or scrambled screen. These pin all three.
    /// </summary>
    public class BlackHoleLensLiteTests
    {
        const string ShaderPath = "Assets/_Graphics/Materials/Graphs/BlackHoleLensLite.shader";
        const string ConfigAssetPath = "Assets/Resources/" + BlackHoleRegistry.ConfigResourcePath + ".asset";

        static BlackHoleConfigSO LoadConfig()
        {
            var config = AssetDatabase.LoadAssetAtPath<BlackHoleConfigSO>(ConfigAssetPath);
            return config != null ? config : ScriptableObject.CreateInstance<BlackHoleConfigSO>();
        }

        [Test]
        public void Config_ShipsTheLensLiteLookWithoutSpaceWarp()
        {
            var config = LoadConfig();
            Assert.AreEqual(HoleLook.LensLite, config.Look, "the shipped BlackHoleConfig must draw horizon holes with the lens lite.");
            Assert.IsFalse(config.SpaceWarp, "LensLite must not switch on the Studio lens's full-screen pass, copies, hull stretch or waves.");
            Assert.AreEqual(2, (int)HoleLook.LensLite, "HoleLook is serialized: its values never move.");
            Vector2 fade = config.LiteNearFade;
            Assert.Greater(fade.y, fade.x, "the near fade must have a width.");
        }

        [Test]
        public void Config_TheHoleIsBlackAndPrismsThinAwayBeforeTheShadow()
        {
            var config = LoadConfig();
            Assert.Greater(config.LiteRingGlow, 0f, "with nothing behind it and no prism near it, a hole with no ring cannot be found (Yash, 2026-12-19).");
            Assert.LessOrEqual(config.LiteRingGlow, 0.3f, "the ring stays faint: no light source is near the hole, so no bright disk or halo.");
            Assert.IsTrue(config.PrismTides, "LensLite draws prisms stretched by the tide.");
            Vector2 thin = config.TidalFadeHorizons;
            Assert.Greater(thin.x, config.ShadowSize, "a prism must be gone OUTSIDE the shadow, or a needle sits on it.");
            Assert.Greater(thin.y, thin.x, "the thinning-away must have a width, or prisms pop.");
            Assert.Less(thin.y, config.WarpReachMultiplier, "the thinning-away must sit inside the stretch's reach.");
        }

        [Test]
        public void Lens_MaterialShaderShipTogetherAndCompile()
        {
            Assert.IsTrue(File.Exists(ShaderPath), $"{ShaderPath} is missing.");
            var material = AssetDatabase.LoadAssetAtPath<Material>("Assets/Resources/" + BlackHoleLensLite.MaterialResourcePath + ".mat");
            Assert.IsNotNull(material, "Assets/Resources/BlackHoleLensLite.mat is missing: every hole falls back to the glow.");
            Assert.IsNotNull(material.shader, "BlackHoleLensLite.mat has no shader.");
            Assert.AreEqual("CosmicShore/BlackHoleLensLite", material.shader.name, "BlackHoleLensLite.mat points at the wrong shader.");
            var errors = ShaderUtil.GetShaderMessages(material.shader)
                .Where(m => m.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error)
                .Select(m => $"{m.message} ({m.file}:{m.line}, {m.platform})")
                .ToArray();
            Assert.IsFalse(ShaderUtil.ShaderHasError(material.shader),
                "CosmicShore/BlackHoleLensLite does not compile:\n" + string.Join("\n", errors));
        }

        /// <summary>The price: one forward pass, URP's opaque copy only, no depth texture, the bank the C# fills.</summary>
        [Test]
        public void Lens_IsOneForwardPassOnTheOpaqueCopyAndTheDepthTexture()
        {
            string shader = Regex.Replace(File.ReadAllText(ShaderPath), @"//[^\n]*", "");
            Assert.AreEqual(1, Regex.Matches(shader, @"\bPass\s*\{").Count, "the lens must stay ONE pass.");
            StringAssert.Contains("\"LightMode\" = \"UniversalForward\"", shader);
            StringAssert.Contains("ZTest LEqual", shader, "the depth test is what keeps the foreground unbent.");
            StringAssert.Contains("ZWrite Off", shader);
            StringAssert.Contains("#pragma target 3.0", shader, "the lens must run on GLES 3.0.");
            StringAssert.Contains("DeclareOpaqueTexture.hlsl", shader, "the lens bends URP's opaque copy, not a copy of its own.");
            StringAssert.Contains("DeclareDepthTexture.hlsl", shader,
                "the depth texture is what keeps a prism in front of the hole unbent and unghosted (Yash, 2026-12-19).");
            StringAssert.DoesNotContain("GrabPass", shader, "the lens must not take a copy of its own.");
            StringAssert.Contains($"#define BH_LITE_MAX_HOLES {BlackHoleLensLite.MaxHoles}", shader,
                "the shader's bank and BlackHoleLensLite.MaxHoles must agree.");
        }

        [Test]
        public void Bend_IsTheStudioLensAndNeverFoldsTheView()
        {
            var config = LoadConfig();
            float rs = 0.8f;   // the Stoat's swing hole (StoatSlingConfig.swingHorizon)
            foreach (float d in new[] { 400f, 100f, 40f, 15f, 6f, 2f, 0.5f })
            {
                float worst = 0f;
                for (int i = 0; i <= 400; i++)
                {
                    float theta = i * Mathf.PI / 400f;
                    float bend = BlackHoleLensLite.Bend(theta, rs, d, config.LensStrength, config.ShadowSize,
                        config.LensRadiusMultiplier, config.LensFadeStart);
                    Assert.GreaterOrEqual(bend, 0f);
                    worst = Mathf.Max(worst, bend);
                }
                // the bend peaks at the shadow's edge: about 2 / kShadow rad (0.77 for 2.6) far away, under a radian with the
                // camera inside the hole (the Einstein cap over a shadow of nearly a right angle): a strong warp, never a fold
                Assert.Less(worst, 1f, $"at {d} u the bend folds the view.");
            }

            // far away it is the weak-field Einstein bend θ_E² / θ, as the studio draws it
            float far = 1000f, at = 0.004f;
            float expected = 2f * rs / far / at;
            Assert.AreEqual(expected, BlackHoleLensLite.Bend(at, rs, far, 1f, config.ShadowSize, config.LensRadiusMultiplier, 0.95f),
                expected * 0.02f);

            // nothing past the reach is touched
            float reach = BlackHoleLensLite.AngularReach(config.LensRadiusMultiplier * rs, 100f);
            Assert.AreEqual(0f, BlackHoleLensLite.Bend(reach * 1.01f, rs, 100f, 1f, config.ShadowSize, config.LensRadiusMultiplier,
                config.LensFadeStart));
        }

        [Test]
        public void Reach_CoversTheWholeViewOnlyInsideTheLens()
        {
            float reach = 24f;
            Assert.AreEqual(reach / 1000f, BlackHoleLensLite.AngularReach(reach, 1000f), 1e-5f, "far away: reach / D, the studio's.");
            Assert.AreEqual(Mathf.PI / 2f, BlackHoleLensLite.AngularReach(reach, reach * 0.5f), 1e-4f);
            Assert.Greater(BlackHoleLensLite.AngularReach(reach, 0.01f), 3.1f, "at the centre the whole view bends.");
        }

        [Test]
        public void NearFade_LetsTheShadowGoBeforeItFillsTheScreen()
        {
            var fade = new Vector2(1.2f, 3f);
            float shadow = 2.08f;
            Assert.AreEqual(1f, BlackHoleLensLite.NearVisibility(10f * shadow, shadow, fade), 1e-5f);
            Assert.AreEqual(0f, BlackHoleLensLite.NearVisibility(1.1f * shadow, shadow, fade), 1e-5f,
                "a camera this close would see a black screen.");
            float prev = 0f;
            for (float k = 1f; k < 4f; k += 0.1f)
            {
                float v = BlackHoleLensLite.NearVisibility(k * shadow, shadow, fade);
                Assert.GreaterOrEqual(v, prev - 1e-6f, "the near fade must rise smoothly with distance.");
                prev = v;
            }
        }

        [Test]
        public void DepthClaims_TheFirstToLetGoNeverUndoesTheOther()
        {
            var go = new GameObject("DepthClaimsTestCamera", typeof(Camera));
            try
            {
                var cam = go.GetComponent<Camera>();
                var data = go.AddComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
                data.requiresDepthOption = UnityEngine.Rendering.Universal.CameraOverrideOption.Off;

                // a vortex ring goes live, then the camera comes into a LensLite hole's reach
                BlackHoleLens.DepthClaims.Claim(cam, data);
                BlackHoleLens.DepthClaims.Claim(cam, data);
                // the ring ends while the Lite lens still draws: depth must stay on under it
                BlackHoleLens.DepthClaims.Release(cam);
                Assert.AreEqual(UnityEngine.Rendering.Universal.CameraOverrideOption.On, data.requiresDepthOption,
                    "a lens letting go switched the depth texture off under another live lens.");
                // the Lite lens lets go: the camera's own setting comes back, not the ring's On
                BlackHoleLens.DepthClaims.Release(cam);
                Assert.AreEqual(UnityEngine.Rendering.Universal.CameraOverrideOption.Off, data.requiresDepthOption,
                    "the last lens to let go must restore the camera's own setting.");
                // a stray release (nothing held) touches nothing
                BlackHoleLens.DepthClaims.Release(cam);
                Assert.AreEqual(UnityEngine.Rendering.Universal.CameraOverrideOption.Off, data.requiresDepthOption);
            }
            finally
            {
                BlackHoleLens.DepthClaims.ResetOnLoad();
                Object.DestroyImmediate(go);
            }
        }
    }
}
#endif
