using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using CosmicShore.Content.Shaders;
using CosmicShore.Engine;
using CosmicShore.Engine.Rendering;
using CosmicShore.Engine.Rendering.RenderGraphModule;

namespace CosmicShore.Tests;

// The game's own URP passes (StoatRipple, BlackHoleLens, VortexRingLens, SolitonTunnel, SilencePerimeter,
// ...) declare their work through RecordRenderGraph. Amoebius records what they declare and replays it;
// these cases hold the recording and the translation of the passes' full-screen shaders.
public class InjectedRenderPassTests
{
    sealed class Data { public TextureHandle Source; public int Ran; }

    [Fact]
    public void RasterPass_RecordsItsTargets_GlobalsAfter_AndRunsItsRenderFunc()
    {
        var graph = new RenderGraph();
        var color = new RenderTexture(64, 32, 0);
        var depth = new RenderTexture(64, 32, 24);
        var (cam, camDepth) = graph.ImportCamera(color, depth);
        var temp = graph.CreateTexture(new TextureDesc(32, 16) { name = "_Half" });
        int globalId = Shader.PropertyToID("_InjectedTestGlobal");
        Data seen = null;
        using (var b = graph.AddRasterRenderPass<Data>("Copy to half", out var data))
        {
            data.Source = cam;
            b.UseTexture(cam);
            b.SetRenderAttachment(temp, 0);
            b.SetRenderAttachmentDepth(camDepth);
            b.SetGlobalTextureAfterPass(temp, globalId);
            b.SetRenderFunc<Data>((d, ctx) => { d.Ran++; seen = d; ctx.cmd.DrawProcedural(Matrix4x4.identity, null, 0, MeshTopology.Triangles, 3, 1); });
        }

        var pass = Assert.Single(graph.Passes);
        Assert.Equal("Copy to half", pass.Name);
        Assert.Same(color, RenderGraph.TextureOf(cam));
        var half = RenderGraph.TextureOf(pass.Color);
        Assert.NotNull(half);
        Assert.Equal(32, half.width);
        Assert.Equal(16, half.height);
        Assert.Same(depth, RenderGraph.TextureOf(pass.Depth));
        Assert.Equal(globalId, Assert.Single(pass.GlobalsAfter).PropertyId);

        var cmd = new RasterCommandBuffer();
        pass.Execute(cmd);
        Assert.Equal(1, seen?.Ran);
        Assert.IsType<RenderCommand.DrawProcedural>(Assert.Single(cmd.Commands));
    }

    [Fact]
    public void EveryFullScreenPassShader_TranslatesToGlsl_OrIsNamedAMeshPass()
    {
        if (ContentYamlTests.ProjectRoot == null) return;
        var files = Directory.EnumerateFiles(Path.Combine(ContentYamlTests.ProjectRoot, "Assets"), "*.shader", SearchOption.AllDirectories)
            .Where(f => File.ReadAllText(f).Contains("GetFullScreenTriangleVertexPosition")).ToList();
        Assert.NotEmpty(files);
        int translated = 0;
        foreach (var file in files)
        {
            int passes = Regex.Matches(File.ReadAllText(file), @"\bPass\s*\{").Count;
            for (int i = 0; i < passes; i++)
            {
                var p = ScreenPassShaders.For(file, i);
                if (p.MeshPass) continue;
                Assert.True(p.Error == null, $"{Path.GetFileName(file)} pass {i}: {p.Error}");
                Assert.Contains("void main()", p.Fragment);
                Assert.DoesNotContain("SV_", p.Fragment);
                Assert.DoesNotContain("[loop]", p.Fragment);
                translated++;
            }
        }
        Assert.True(translated >= 7, $"only {translated} full-screen passes translated");
    }

    [Fact]
    public void Translation_TurnsCastsStaticsAndIntCountsIntoGlsl()
    {
        const string program = @"
            #pragma vertex Vert
            #pragma fragment Frag
            #define STEPS 25
            struct WarpAttributes { uint vertexID : SV_VertexID; };
            struct WarpVaryings { float4 positionCS : SV_POSITION; };
            float4x4 _M[4];
            static float g_last;
            WarpVaryings Vert(WarpAttributes input) { WarpVaryings o; o.positionCS = GetFullScreenTriangleVertexPosition(input.vertexID); return o; }
            half4 Frag(WarpVaryings v) : SV_Target
            {
                int facets = (int)round(_M[0][0].x);
                float L = 2.0;
                float seg = 2.0 * PI / facets;
                float step = L / (STEPS - 1);
                float3 r = mul(float3(1, 0, 0), (float3x3)_M[1]);
                return half4(GetNormalizedScreenSpaceUV(v.positionCS), seg * step, r.x);
            }";
        var glsl = ScreenPassShaders.Translate(program, null, out var error);
        Assert.Null(error);
        Assert.Contains("vec4 Frag()", glsl);
        Assert.Contains("int(round(_M[0][0].x))", glsl);
        Assert.Contains("PI / float(facets)", glsl);
        Assert.Contains("L / float(STEPS - 1)", glsl);
        Assert.Contains("mat3(_M[1])", glsl);
        Assert.Contains("GetNormalizedScreenSpaceUV(gl_FragCoord)", glsl);
        Assert.Contains("uniform mat4 _M[4];", glsl);
        Assert.DoesNotContain("static", glsl);
        Assert.DoesNotContain("WarpVaryings", glsl);
    }
}
