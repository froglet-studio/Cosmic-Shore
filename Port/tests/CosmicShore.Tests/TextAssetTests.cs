using System.IO;
using System.Text;
using CosmicShore.Content;
using CosmicShore.Content.Yaml;
using CosmicShore.Engine;

namespace CosmicShore.Tests;

/// <summary>
/// TextAsset: the file's bytes unchanged, text decoded like Unity (BOM-aware, UTF-8 by default),
/// and Content loads one wherever a field references a .json/.txt/.bytes... file - the swarm
/// fauna's body plans are TextAssets.
/// </summary>
public class TextAssetTests
{
    [Fact]
    public void Text_HonoursByteOrderMarks_AndBytesStayExact()
    {
        var utf8Bom = new byte[] { 0xEF, 0xBB, 0xBF, (byte)'h', (byte)'i' };
        var asset = new TextAsset(utf8Bom);
        Assert.Equal("hi", asset.text);
        Assert.Equal(utf8Bom, asset.bytes);
        Assert.Equal(5, asset.dataSize);

        var utf16 = Encoding.Unicode.GetPreamble();
        var utf16Text = new TextAsset(Concat(utf16, Encoding.Unicode.GetBytes("é")));
        Assert.Equal("é", utf16Text.text);
        Assert.Equal("made in code", new TextAsset("made in code").text);
    }

    [Fact]
    public void TheExtensionsUnityImportsAsText()
    {
        foreach (var ext in new[] { ".txt", ".JSON", ".bytes", ".csv", ".xml", ".yaml", ".html", ".htm", ".fnt" })
            Assert.True(TextAsset.IsTextAssetExtension(ext), ext);
        foreach (var ext in new[] { ".cs", ".asset", ".png", ".md", "" })
            Assert.False(TextAsset.IsTextAssetExtension(ext), ext);
    }

    [Fact]
    public void AFieldReferencingAJsonFile_LoadsItAsATextAsset()
    {
        if (ContentYamlTests.ProjectRoot == null) return;
        using var loop = new GameLoop("TextAssetTests");
        var runtime = new ContentRuntime(ContentYamlTests.ProjectRoot, new[] { typeof(GameObject).Assembly });
        // SwarmFaunaConfig.asset: ChargePlan: {fileID: 4900000, guid: 07dfea02..., type: 3}
        var plan = runtime.Assets.Load<TextAsset>(new ObjRef(4900000, "07dfea02463d653b53c1d4c2e33d628c", 3));
        Assert.NotNull(plan);
        Assert.Equal("SwarmPlan_charge", plan.name);
        Assert.StartsWith("{", plan.text.TrimStart());
        Assert.Equal(new FileInfo(Path.Combine(ContentYamlTests.ProjectRoot, "Assets/_SO_Assets/Swarm Fauna/Plans/SwarmPlan_charge.json")).Length, plan.dataSize);
    }

    /// <summary>
    /// A script's Shader field loads the shader it names, as in Unity. Without a Shader importer every such field was
    /// null in Amoebius: the Ark's CONVERTER drew no room behind the combine (stillShader), room changes were cuts
    /// (passShader), and the swarm members lost their instanced shader.
    /// </summary>
    [Fact]
    public void AShaderField_LoadsTheShaderItNames()
    {
        if (ContentYamlTests.ProjectRoot == null) return;
        using var loop = new GameLoop("ShaderFieldTests");
        var runtime = new ContentRuntime(ContentYamlTests.ProjectRoot, new[] { typeof(GameObject).Assembly });
        // ArkBackdropConfig.asset stillShader: URP's own Unlit (a package shader, no file in the project).
        var unlit = runtime.Assets.Load<Shader>(new ObjRef(4800000, "650dd9526735d5b46b79224bc6e94025", 3));
        Assert.NotNull(unlit);
        Assert.Equal("Universal Render Pipeline/Unlit", unlit.name);
        // ArkBackdropConfig.asset passShader and SwarmFaunaConfig.asset MemberShader: project .shader files.
        Assert.Equal("CosmicShore/UI/ArkPass", runtime.Assets.Load<Shader>(new ObjRef(4800000, "6d5c7870a5e35568b99cba9ddb28b2e1", 3))?.name);
        Assert.Equal("CosmicShore/SwarmMemberInstanced", runtime.Assets.Load<Shader>(new ObjRef(4800000, "887013231f4a269178623abc40fc1a02", 3))?.name);
        // A reference that is not a shader (the Ark's converter still, a texture) stays null.
        Assert.Null(runtime.Assets.Load<Shader>(new ObjRef(2800000, "f571f728e213581b93925143bded2084", 3)));
    }

    static byte[] Concat(byte[] a, byte[] b) { var r = new byte[a.Length + b.Length]; a.CopyTo(r, 0); b.CopyTo(r, a.Length); return r; }
}
