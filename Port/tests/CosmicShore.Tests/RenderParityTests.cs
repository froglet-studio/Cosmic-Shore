using System;
using System.Collections.Generic;
using System.Linq;
using CosmicShore.Content;
using CosmicShore.Content.Shaders;
using CosmicShore.Engine;
using CosmicShore.Render;

namespace CosmicShore.Tests;

// Graphics parity with Unity's URP in the project's linear colour space: how a colour reaches
// the GPU, which property Material.color addresses, where a material's queue comes from, the
// bloom pyramid's depth and how the built-in shaders are identified. Each case is the original
// engine's documented behaviour; a wrong answer here renders a whole family of objects too dark,
// too bright or opaque.
public class RenderParityTests : IDisposable
{
    readonly Func<string, IReadOnlyList<KeyValuePair<string, object>>> _props = Shader.PropertyCatalog;
    readonly Func<string, IReadOnlyCollection<string>> _hdr = Shader.HdrColorCatalog;
    readonly Func<string, ShaderSourceInfo> _info = Shader.SourceInfoCatalog;

    public RenderParityTests()
    {
        // The built-in table needs no project: the package and editor shaders the tests use.
        var catalog = new ShaderPropertyCatalog(null);
        Shader.PropertyCatalog = catalog.For;
        Shader.HdrColorCatalog = catalog.HdrColors;
        Shader.SourceInfoCatalog = catalog.SourceInfo;
    }

    public void Dispose()
    {
        Shader.PropertyCatalog = _props;
        Shader.HdrColorCatalog = _hdr;
        Shader.SourceInfoCatalog = _info;
    }

    [Fact]
    public void GammaToLinear_FollowsTheSrgbCurve_AndPow22AboveOne()
    {
        Assert.Equal(0.21404114f, Mathf.GammaToLinearSpace(0.5f), 5);
        Assert.Equal(0.03f / 12.92f, Mathf.GammaToLinearSpace(0.03f), 6);   // the linear toe
        Assert.Equal(MathF.Pow(4f, 2.2f), Mathf.GammaToLinearSpace(4f), 3);   // the jet flares' _Color = 4
        foreach (var x in new[] { 0.02f, 0.2f, 0.5f, 0.9f, 2f, 4f })
            Assert.Equal(x, Mathf.LinearToGammaSpace(Mathf.GammaToLinearSpace(x)), 4);
    }

    [Fact]
    public void PlainColour_ReachesTheGpuLinearised_HdrColourAsStored()
    {
        var particles = new Material(Shader.Find("Particles/Standard Unlit"));
        particles.SetColor("_Color", new Color(4f, 4f, 4f, 1f));
        Assert.Equal(MathF.Pow(4f, 2.2f), particles.GetShaderColor(Shader.PropertyToID("_Color")).r, 2);
        Assert.Equal(4f, particles.GetColor("_Color").r, 4);   // GetColor gives back what was set

        // URP Lit's _EmissionColor is [HDR]: SetColor converts its sRGB argument, the GPU takes the stored value.
        var lit = new Material(Shader.Find("Universal Render Pipeline/Lit"));
        lit.SetColor("_EmissionColor", new Color(0.5f, 0.5f, 0.5f, 1f));
        Assert.Equal(0.21404114f, lit.GetShaderColor(Shader.PropertyToID("_EmissionColor")).r, 4);
        Assert.Equal(0.5f, lit.GetColor("_EmissionColor").r, 4);
        // SetVector is raw on either kind.
        lit.SetVector("_EmissionColor", new Vector4(0.5f, 0.5f, 0.5f, 1f));
        Assert.Equal(0.5f, lit.GetShaderColor(Shader.PropertyToID("_EmissionColor")).r, 4);
    }

    [Fact]
    public void PropertyBlock_SetColorLinearises_SetVectorDoesNot()
    {
        var block = new MaterialPropertyBlock();
        int id = Shader.PropertyToID("_BaseColor");
        block.SetColor(id, new Color(0.5f, 0.5f, 0.5f, 0.25f));
        Assert.True(block.TryGetShaderVector(id, out var v));
        Assert.Equal(0.21404114f, v.x, 4);
        Assert.Equal(0.25f, v.w, 4);
        // A vector slot goes up raw.
        int raw = Shader.PropertyToID("_RenderParityRawVector");
        block.SetVector(raw, new Vector4(0.5f, 0.5f, 0.5f, 0.25f));
        Assert.True(block.TryGetShaderVector(raw, out v));
        Assert.Equal(0.5f, v.x, 4);
        // One slot per name: SetVector on the slot SetColor made keeps treating it as a colour.
        block.SetVector(id, new Vector4(0.5f, 0.5f, 0.5f, 0.25f));
        Assert.True(block.TryGetShaderVector(id, out v));
        Assert.Equal(0.21404114f, v.x, 4);
    }

    [Fact]
    public void MaterialColor_AddressesTheShadersMainColour()
    {
        // URP's shaders tag _BaseColor [MainColor] and _BaseMap [MainTexture].
        var unlit = new Material(Shader.Find("Universal Render Pipeline/Unlit")) { color = new Color(0.2f, 0.4f, 0.6f, 1f) };
        Assert.Equal(new Color(0.2f, 0.4f, 0.6f, 1f), unlit.GetColor("_BaseColor"));
        Assert.Equal(new Color(0.2f, 0.4f, 0.6f, 1f), unlit.color);
        var tex = new Texture2D(1, 1);
        unlit.mainTexture = tex;
        Assert.Same(tex, unlit.GetTexture("_BaseMap"));

        // Without a [MainColor], _Color.
        var sprite = new Material(Shader.Find("Sprites/Default")) { color = Color.red };
        Assert.Equal(Color.red, sprite.GetColor("_Color"));
    }

    [Fact]
    public void RenderQueue_IsTheShadersUntilTheMaterialSetsOne()
    {
        var sprite = new Material(Shader.Find("Sprites/Default"));
        Assert.Equal(3000, sprite.renderQueue);          // Tags { "Queue"="Transparent" }
        Assert.False(sprite.HasCustomRenderQueue);
        sprite.renderQueue = 2450;
        Assert.Equal(2450, sprite.renderQueue);
        Assert.True(sprite.HasCustomRenderQueue);
        sprite.renderQueue = -1;                          // back to the shader's
        Assert.Equal(3000, sprite.renderQueue);
        Assert.Equal(3000, new Material(sprite).renderQueue);

        Assert.Equal(2000, new Material(Shader.Find("Universal Render Pipeline/Lit")).renderQueue);
        Assert.Equal(2000, new Material(Shader.Find("RenderParityTests/Unknown")).renderQueue);
    }

    [Fact]
    public void HandWrittenShader_MainColourAndQueueTag()
    {
        const string src = @"Shader ""Test/Q"" {
    Properties
    {
        [MainColor] _Tint (""Tint"", Color) = (1,1,1,1)
        [MainTexture] _Sheet (""Sheet"", 2D) = ""white"" {}
    }
    SubShader { Tags { ""RenderType""=""Transparent"" ""Queue"" = ""Transparent+2"" } Pass { } }
}";
        var info = new ShaderSourceInfo();
        ShaderPropertyCatalog.ParseShader(src, new List<string>(), info);
        Assert.Equal("_Tint", info.MainColor);
        Assert.Equal("_Sheet", info.MainTexture);
        Assert.Equal(3002, info.Queue);
        Assert.Equal(2449, ShaderPropertyCatalog.QueueValue("AlphaTest", "-1"));
        Assert.Equal(1000, ShaderPropertyCatalog.QueueValue("Background", ""));
    }

    [Theory]
    [InlineData(1920, 1080, 16, false, 8)]   // half: 960 x 540, floor(log2 960) - 1
    [InlineData(1920, 1080, 6, false, 6)]    // capped by Max Iterations
    [InlineData(1920, 1080, 16, true, 7)]    // quarter: 480 x 270
    [InlineData(64, 64, 16, false, 4)]
    [InlineData(4, 4, 16, false, 1)]         // never below one level
    public void BloomPyramid_DepthFollowsUrp(int w, int h, int maxIterations, bool quarter, int expected)
        => Assert.Equal(expected, PostSettings.BloomMipCount(w, h, maxIterations, quarter));

    [Fact]
    public void BuiltinShaders_AreIdentifiedByName()
    {
        Assert.Equal("Particles/Standard Unlit", MaterialImporter.ShaderNameFor(new ObjRef(211, AssetLoader.BuiltinExtraGuid, 0), null));
        Assert.Equal(SceneRenderer.BuiltinShader.StandardParticlesUnlit, SceneRenderer.BuiltinFor("Particles/Standard Unlit"));
        Assert.Equal(SceneRenderer.BuiltinShader.LegacyPremultiply, SceneRenderer.BuiltinFor(BuiltinMaterials.DefaultLine.shader.name));
        Assert.Equal(SceneRenderer.BuiltinShader.SpritesDefault, SceneRenderer.BuiltinFor("Sprites/Default"));
        Assert.Equal(SceneRenderer.BuiltinShader.UrpParticlesUnlit, SceneRenderer.BuiltinFor("Universal Render Pipeline/Particles/Unlit"));
        Assert.Equal(SceneRenderer.BuiltinShader.None, SceneRenderer.BuiltinFor("Shader Graphs/BlockGraph"));
    }

    // The vessel jet's flares (VesselJet.prefab > vfx_Projectile_02): the built-in
    // Particles/Standard Unlit at _Color 4 in Fade mode. URP 17.3 draws its untagged pass, so the
    // flare is the texture x 4^2.2 x the particle colour, alpha blended.
    [Fact]
    public void JetFlareMaterial_LoadsAsUnityHasIt()
    {
        if (ContentYamlTests.ProjectRoot == null) return;
        using var loop = new GameLoop("RenderParityTests");
        var runtime = new ContentRuntime(ContentYamlTests.ProjectRoot, new[] { typeof(GameObject).Assembly });
        var guid = runtime.Db.GuidOf("Assets/Effects Library/Froglet Stuff/Materials/Flare00_AB_2.mat");
        var mat = runtime.Assets.Load<Material>(new ObjRef(2100000, guid, 2));
        Assert.NotNull(mat);
        Assert.Equal("Particles/Standard Unlit", mat.shader.name);
        Assert.Equal(3000, mat.renderQueue);
        Assert.True(mat.IsKeywordEnabled("_ALPHABLEND_ON"));
        Assert.NotNull(mat.GetTexture("_MainTex"));
        Assert.Null(mat.GetTexture("_BaseMap"));          // the stale URP slot the flare must not read
        Assert.Equal(MathF.Pow(4f, 2.2f), mat.GetShaderColor(Shader.PropertyToID("_Color")).r, 2);
    }
    // GraphicsCuts swaps the live HyperSea sky for its baked panorama on the presets with bakedSky
    // (Very Low to Medium) and on the platform profiles that replace it; Unity draws that panorama,
    // so the sky pass must too. Any other skybox still leaves the camera's background colour.
    [Theory]
    [InlineData("CosmicShore/HyperSeaSkybox", true)]
    [InlineData("CosmicShore/StaticSkyPanorama", true)]
    [InlineData("Skybox/Procedural", false)]
    public void SkyPass_DrawsTheLiveSkyAndItsBakedPanorama(string shader, bool drawn)
    {
        Assert.Equal(drawn, SkyboxPass.CanDraw(new Material(Shader.Find(shader))));
        Assert.False(SkyboxPass.CanDraw(null));
    }
    // The translated UI shaders read the same properties their originals declare: a property renamed or
    // removed in a .shader would otherwise bind 0 here and draw nothing, silently.
    [Fact]
    public void TranslatedUiShaders_ReadOnlyPropertiesTheirOriginalsDeclare()
    {
        if (ContentYamlTests.ProjectRoot == null) return;
        var dir = System.IO.Path.Combine(ContentYamlTests.ProjectRoot, "Assets/_Graphics/Materials/Shaders/UI");
        var sources = System.IO.Directory.GetFiles(dir, "*.shader").Select(System.IO.File.ReadAllText).ToList();
        foreach (var def in UiCustomShaders.ByName.Values)
        {
            var source = sources.SingleOrDefault(s => System.Text.RegularExpressions.Regex.IsMatch(s, @"^Shader\s*""" + System.Text.RegularExpressions.Regex.Escape(def.Name) + "\"", System.Text.RegularExpressions.RegexOptions.Multiline));
            Assert.True(source != null, $"no .shader declares {def.Name}");
            foreach (var prop in def.Floats.Concat(def.Colors).Concat(def.Vectors).Concat(def.Textures))
                Assert.True(System.Text.RegularExpressions.Regex.IsMatch(source, @"\b" + prop + @"\s*\("), $"{def.Name}: {prop} is not a property of the original");
        }
        // The style-B menu's shaders in shipped prefabs are translated.
        foreach (var name in new[] { "CosmicShore/UI/SeaLines", "CosmicShore/UI/CardDrift", "CosmicShore/UI/ElementRim", "CosmicShore/UI/HullLit", "CosmicShore/UI/Presence", "CosmicShore/UI/Bond", "CosmicShore/UI/ArkPass", "CosmicShore/UI/SilhouetteHolo" })
            Assert.True(UiCustomShaders.ByName.ContainsKey(name), name);
    }

    [Fact]
    public void HandShaders_AreKeyedByTheGuidOfTheFileTheyName()
    {
        if (ContentYamlTests.ProjectRoot == null) return;
        foreach (var (guid, (glsl, path)) in HandShaders.ByGuid)
        {
            var meta = System.IO.Path.Combine(ContentYamlTests.ProjectRoot, path + ".meta");
            Assert.True(System.IO.File.Exists(meta), $"{glsl}: {path} is gone");
            Assert.Contains("guid: " + guid, System.IO.File.ReadAllText(meta));
            Assert.NotNull(HandShaders.Glsl(glsl));
        }
    }

    [Fact]
    public void HlslInclude_BecomesGlslAndNamesAMissingFile()
    {
        const string hlsl = "// a — comment\nstatic const float3 K = float3(1, 2, 3);\nfloat2 F(float4 v) { return lerp(frac(v.xy), saturate(v.zw), 0.5); } /* end */";
        var glsl = HandShaders.HlslToGlsl(hlsl);
        Assert.Equal("\nconst vec3 K = vec3(1, 2, 3);\nvec2 F(vec4 v) { return mix(fract(v.xy), sg_saturate(v.zw), 0.5); }  ", glsl);
        Assert.All(glsl, c => Assert.True(c < 128));
        HandShaders.ExpandIncludes("// @include \"Nowhere.hlsl\"\nvoid f(){}", System.IO.Path.GetTempPath(), out var missing);
        Assert.Equal("Nowhere.hlsl", missing);
    }

    [Fact]
    public void CollisionBurst_DrawsTheGamesOwnBurstMaths()
    {
        if (ContentYamlTests.ProjectRoot == null) return;
        const string path = "Assets/_Graphics/Materials/Graphs/PrismCollisionBurst.shader";
        var prog = HandShaders.For("8c81436bbcb64574939e277dfd351312", System.IO.Path.Combine(ContentYamlTests.ProjectRoot, path), path);
        Assert.NotNull(prog);
        Assert.Null(prog.Error);
        // The include is the game's file, translated: its fragment, roll and suction poses are all there.
        foreach (var fn in new[] { "PrismBurstFragmentPose", "PrismBurstRoll", "PrismBurstSuctionPose", "PrismBurstPose", "PrismBurstClipped" })
            Assert.Contains(" " + fn + "(", prog.Functions);
        Assert.Equal(0, prog.Cull);
        Assert.Equal(1, prog.ZWrite);
    }

    [Fact]
    public void InstancedArrays_BecomeEachInstancesOwnValue()
    {
        // PilotSightMarks: one RenderMeshInstanced with _MarkColor / _MarkRadius arrays; instance k reads element k.
        int color = Shader.PropertyToID("_MarkColor"), radius = Shader.PropertyToID("_MarkRadius"), floor = Shader.PropertyToID("_MinScreenRadius");
        var src = new MaterialPropertyBlock();
        src.SetVectorArray(color, new[] { new Vector4(1, 0, 0, 1), new Vector4(0, 0.5f, 0, 2) });
        src.SetFloatArray(radius, new[] { 3f, 7f });
        src.SetFloat(floor, 0.02f);
        Assert.True(src.HasInstanceArrays);
        var one = new MaterialPropertyBlock();
        one.CopyInstance(src, 1);
        Assert.Equal(new Vector4(0, 0.5f, 0, 2), one.GetVector(color));   // raw, as a vector array is uploaded
        Assert.Equal(7f, one.GetFloat(radius));
        Assert.Equal(0.02f, one.GetFloat(floor));
        one.CopyInstance(src, 0);
        Assert.Equal(3f, one.GetFloat(radius));
    }

    [Fact]
    public void RenderMeshInstanced_DrawsTheSliceStartInstanceNames_AndTheRendererSeesIt()
    {
        var mesh = new Mesh { name = "immediate-test" };
        var mats = new CosmicShore.Engine.Matrix4x4[4];
        for (int i = 0; i < 4; i++) mats[i] = CosmicShore.Engine.Matrix4x4.Translate(new Vector3(i, 0, 0));
        var block = new MaterialPropertyBlock();
        block.SetFloatArray("_MarkRadius", new[] { 5f });
        var rp = new RenderParams(new Material(Shader.Find("Universal Render Pipeline/Unlit"))) { matProps = block };
        bool was = Graphics.CaptureImmediateDraws;
        try
        {
            Graphics.CaptureImmediateDraws = true;
            Graphics.ImmediateDraw seen = null;
            for (int attempt = 0; attempt < 3 && seen == null; attempt++)   // another test may step the frame between
            {
                Graphics.RenderMeshInstanced(rp, mesh, 0, mats, 2, 1);
                block.SetFloatArray("_MarkRadius", new[] { 9f });        // a block reused after the call keeps the call's values
                var list = new List<Graphics.ImmediateDraw>();
                Graphics.CollectImmediateDraws(list);
                seen = list.LastOrDefault(d => d.Mesh == mesh);
                block.SetFloatArray("_MarkRadius", new[] { 5f });
            }
            Assert.NotNull(seen);
            Assert.Equal(2, seen.Count);
            Assert.Equal(1f, seen.Matrices[0].m03);
            Assert.Equal(2f, seen.Matrices[1].m03);
            Assert.Equal(5f, seen.Props.GetFloatArray(Shader.PropertyToID("_MarkRadius"))[0]);
            var rec = Graphics.InstancedSubmissions.LastOrDefault(r => r.mesh == mesh);
            if (rec.mesh != null) Assert.Equal(1f, rec.instanceData[0].m03);
        }
        finally { Graphics.CaptureImmediateDraws = was; }
    }
}
