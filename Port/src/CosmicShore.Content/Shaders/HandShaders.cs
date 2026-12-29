using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using CosmicShore.Engine;

namespace CosmicShore.Content.Shaders
{
    /// <summary>
    /// Hand translations of the project's hand-written <c>.shader</c> files (C2): GLSL for the
    /// shader's maths only, against the same symbol contract as the Shader Graph compiler
    /// (<c>sg_vertex</c> / <c>sg_surface</c>, the <c>sg_*</c> built-ins), so the renderer draws them
    /// through the compiled-graph path. Everything else comes from the <c>.shader</c> itself
    /// (<see cref="ShaderLabSource"/>): a uniform per property, texture defaults, Blend / ZWrite /
    /// Cull, the queue, lit or not. Keyed by the shader asset's guid; each translation names the
    /// file it was written against, and a translation file is <c>Hand/NAME.glsl</c>, split into the
    /// shared part, <c>// @vertex</c> and <c>// @fragment</c>.
    /// </summary>
    public static class HandShaders
    {
        /// <summary>guid → (embedded translation, the asset it was written against).</summary>
        public static readonly IReadOnlyDictionary<string, (string Glsl, string Path)> ByGuid = new Dictionary<string, (string, string)>(StringComparer.Ordinal)
        {
            ["b55e562cd5045859607550ce7ba8267f"] = ("OmniShepardFresnelShader", "Assets/_Graphics/Materials/Shaders/OmniShepardFresnelShader.shader"),
            ["db3a7d241b308d845a0133c22554acad"] = ("SpreadFresnelShader", "Assets/_Graphics/Materials/Shaders/SpreadFresnelShader.shader"),
            ["554d96e9b67505208a3fbf0acb165350"] = ("OmniCrystalFresnelShader", "Assets/_Graphics/Materials/Shaders/OmniCrystalFresnelShader.shader"),
            ["20424d64830139e4d856f9eff8565409"] = ("TrailViewerShader", "Assets/_Graphics/Materials/Shaders/TrailViewerShader.shader"),
            ["3ed4773a603820f42915cc01f4dd4f76"] = ("TriangleFresnelShader", "Assets/_Graphics/Materials/Shaders/TriangleFresnelShader.shader"),
            ["8efe19062b480f445801d12c6fca1ded"] = ("JetShader", "Assets/_Scripts/Game/Vessel/Animation/JetShader.shader"),
            ["e66cc995d379448caf38b18d87140dde"] = ("ForcefieldCrackleCapsule", "Assets/_Graphics/Materials/Graphs/ForcefieldCrackleCapsule.shader"),
            ["c451cf0afd834429a6f4e6652dad5b50"] = ("ProjectileChargeField", "Assets/_Graphics/Materials/Graphs/ProjectileChargeField.shader"),
            ["3c26ca90a8014ba2894f6d3007b6fdae"] = ("ChargeCrystal", "Assets/_Graphics/Materials/Graphs/ChargeCrystal.shader"),
            ["1b0aa366a170fb99b7d63b228298811a"] = ("Wormhole", "Assets/_Graphics/Materials/Graphs/Wormhole.shader"),
            ["0979e966bf522ddf32cac152d0784867"] = ("CrystalChargeArcsShader", "Assets/_Graphics/Materials/Shaders/CrystalChargeArcsShader.shader"),
            ["37b2f57f9f40086be2bfd7f1092aa88c"] = ("OmniDepthPrismShader", "Assets/_Graphics/Materials/Shaders/OmniDepthPrismShader.shader"),
            ["8c81436bbcb64574939e277dfd351312"] = ("PrismCollisionBurst", "Assets/_Graphics/Materials/Graphs/PrismCollisionBurst.shader"),
            ["3d37f897d98a45149820ed07d0873542"] = ("CloakGhost", "Assets/_Graphics/Materials/Graphs/CloakGhost.shader"),
            ["7d96c7ee56024c89a1b91d83a532305b"] = ("ThresherBallFresnelShader", "Assets/_Graphics/Materials/Shaders/ThresherBallFresnelShader.shader"),
            ["8766118338f04352bbc3c42846d6e586"] = ("ThresherChainFresnelShader", "Assets/_Graphics/Materials/Shaders/ThresherChainFresnelShader.shader"),
            ["dd64da08d275420c881c546e12e14a12"] = ("SoftSpark", "Assets/_Graphics/Materials/Graphs/SoftSpark.shader"),
            ["6c2b9d4a1e7f43b58a03c6e5d2f7b891"] = ("EchoSightHalo", "Assets/_Graphics/Materials/Graphs/EchoSightHalo.shader"),
            ["93028aac81a047388d157b961c06d0f2"] = ("BallTrail", "Assets/_Graphics/Materials/Graphs/BallTrail.shader"),
            ["3121a1594e0345e98955ada658ac739a"] = ("PilotSightMark", "Assets/_Graphics/Materials/Graphs/PilotSightMark.shader"),
            ["9f901d0966764ba6a644c2776e1e13ac"] = ("BlackHoleLensLite", "Assets/_Graphics/Materials/Graphs/BlackHoleLensLite.shader"),
            ["42b04c020ab1437095829fac235ba9ba"] = ("StoatSwingReticle", "Assets/_Graphics/Materials/Graphs/StoatSwingReticle.shader"),
        };

        /// <summary>What a translation knowingly leaves out, by translation name (shown as the program's approximations).</summary>
        static readonly Dictionary<string, string> s_approximations = new(StringComparer.Ordinal)
        {
            ["OmniDepthPrismShader"] = "LeavingPrism pass not drawn: while CrystalDepthPrisms drives a plate, the prism fading out (the arriving prism's complementary dither) is missing; at rest the shader is exact",
            ["StoatSwingReticle"] = "The facets are shaded by a fixed key light and a flat ambient, not the scene's main light and ambient",
            ["BlackHoleLensLite"] = "The opaque copy it bends is full resolution (URP's is half) and already holds the sky; FastACos / FastASin are the exact functions",
            ["Wormhole"] = "Panorama: the partner's six-face capture is a texture array Amoebius does not have (copyTextureSupport None, so the game never readies one); the void colour stands in",
        };

        public static bool Has(string guid) => guid != null && ByGuid.ContainsKey(guid);

        /// <summary>The embedded GLSL of a translation, or null.</summary>
        public static string Glsl(string name)
        {
            using var s = typeof(HandShaders).Assembly.GetManifestResourceStream("CosmicShore.Content.Shaders.Hand." + name + ".glsl");
            if (s == null) return null;
            using var r = new StreamReader(s);
            return r.ReadToEnd();
        }

        /// <summary>
        /// The program for the hand-written shader at <paramref name="shaderPath"/> (guid
        /// <paramref name="guid"/>), or null when there is no translation or no source to read.
        /// </summary>
        public static ShaderGraphProgram For(string guid, string shaderPath, string projectRelative)
        {
            if (!ByGuid.TryGetValue(guid ?? "", out var entry) || shaderPath == null || !File.Exists(shaderPath)) return null;
            var lab = ShaderLabSource.Parse(File.ReadAllText(shaderPath));
            var prog = new ShaderGraphProgram { Guid = guid, AssetPath = projectRelative, Name = lab.Name };
            var glsl = Glsl(entry.Glsl);
            if (glsl == null) { prog.Error = $"Hand/{entry.Glsl}.glsl is not embedded"; return prog; }
            glsl = ExpandIncludes(glsl, Path.GetDirectoryName(shaderPath), out var missing);
            if (missing != null) { prog.Error = $"Hand/{entry.Glsl}.glsl includes {missing}, which is not beside {projectRelative}"; return prog; }
            int v = glsl.IndexOf("// @vertex", StringComparison.Ordinal), f = glsl.IndexOf("// @fragment", StringComparison.Ordinal);
            if (v < 0 || f < v) { prog.Error = $"Hand/{entry.Glsl}.glsl needs a // @vertex and a // @fragment section"; return prog; }
            prog.Functions = glsl[..v];
            prog.Vertex = glsl[v..f];
            prog.Fragment = glsl[f..];
            prog.Uniforms = Uniforms(lab, prog);
            ApplyState(lab, prog);
            if (glsl.Contains("sampler2D _CameraOpaqueTexture", StringComparison.Ordinal)
                || glsl.Contains("sampler2D _CameraDepthTexture", StringComparison.Ordinal))
                lock (CosmicShore.Engine.Graphics.SceneCopyShaders) CosmicShore.Engine.Graphics.SceneCopyShaders.Add(lab.Name);
            if (s_approximations.TryGetValue(entry.Glsl, out var approx)) prog.Approximations.Add(approx);
            return prog;
        }

        static readonly System.Text.RegularExpressions.Regex s_include =
            new(@"^[ \t]*//[ \t]*@include[ \t]+""([^""]+)""[^\n]*$", System.Text.RegularExpressions.RegexOptions.Multiline);

        /// <summary>
        /// Replaces each <c>// @include "File.hlsl"</c> line with that file, read from beside the shader (the
        /// <c>.shader</c>'s own <c>#include</c>) and put into GLSL by <see cref="HlslToGlsl"/>. The game's own maths
        /// is then drawn as the game ships it, and a change to it reaches Amoebius with no new translation.
        /// </summary>
        internal static string ExpandIncludes(string glsl, string dir, out string missing)
        {
            string miss = null;
            var result = s_include.Replace(glsl, m =>
            {
                var file = dir == null ? null : Path.Combine(dir, m.Groups[1].Value);
                if (file == null || !File.Exists(file)) { miss ??= m.Groups[1].Value; return ""; }
                return "// ---- " + m.Groups[1].Value + " (translated from HLSL) ----\n" + HlslToGlsl(File.ReadAllText(file)) + "\n// ---- end of " + m.Groups[1].Value + " ----";
            });
            missing = miss;
            return result;
        }

        /// <summary>
        /// The textual HLSL to GLSL a self-contained maths include needs: its types, its intrinsics and
        /// <c>static const</c>. It covers what the project's hand-written includes use (no matrices built
        /// by rows, no <c>mul</c>); anything else fails to compile, which the shader check reports.
        /// </summary>
        internal static string HlslToGlsl(string hlsl)
        {
            // Comments go first: GLSL sources must be ASCII, and the game's are prose.
            var s = System.Text.RegularExpressions.Regex.Replace(hlsl, @"/\*.*?\*/", " ", System.Text.RegularExpressions.RegexOptions.Singleline);
            s = System.Text.RegularExpressions.Regex.Replace(s, @"//[^\n]*", "");
            s = ShaderGraphCompiler.Stage.HlslToGlsl(s);
            foreach (var (a, b) in new[]
            {
                ("bool4", "bvec4"), ("bool3", "bvec3"), ("bool2", "bvec2"),
                ("lerp", "mix"), ("frac", "fract"), ("saturate", "sg_saturate"), ("rsqrt", "inversesqrt"),
                ("atan2", "atan"), ("ddx", "dFdx"), ("ddy", "dFdy"),
            })
                s = System.Text.RegularExpressions.Regex.Replace(s, $@"\b{a}\b", b);
            return System.Text.RegularExpressions.Regex.Replace(s, @"\bstatic\s+const\b", "const");
        }

        /// <summary>A uniform per property, named as the property (so materials bind by name), with _ST for textures.</summary>
        static string Uniforms(ShaderLabSource lab, ShaderGraphProgram prog)
        {
            var sb = new StringBuilder();
            foreach (var p in lab.Properties)
            {
                switch (p.Type)
                {
                    case "Color":
                    case "Vector":
                        sb.Append("uniform vec4 ").Append(p.Name).Append(";\n");
                        break;
                    case "Float":
                    case "Range":
                    case "Int":
                    case "Integer":
                        sb.Append("uniform float ").Append(p.Name).Append(";\n");
                        break;
                    case "2D":
                        sb.Append("uniform sampler2D ").Append(p.Name).Append(";\n");
                        sb.Append("uniform vec4 ").Append(p.Name).Append("_ST;\n");
                        prog.PropertyUniforms[p.Name + "_ST"] = p.Name + "_ST";
                        // = "white" {}  → white; ShaderLab's defaults are white, black, gray/grey, bump, red.
                        var d = p.Default.Trim().Trim('{', '}', ' ').Trim('"').ToLowerInvariant();
                        int q = d.IndexOf('"');
                        if (q >= 0) d = d[..q];
                        prog.TextureDefaults[p.Name] = d switch { "black" => "black", "gray" or "grey" => "grey", "bump" => "bump", _ => "white" };
                        break;
                }
                prog.PropertyUniforms.TryAdd(p.Name, p.Name);
            }
            return sb.ToString();
        }

        static void ApplyState(ShaderLabSource lab, ShaderGraphProgram prog)
        {
            prog.Lit = lab.SurfaceLit;
            string src = lab.BlendSrc, dst = lab.BlendDst;
            if (src == null && lab.SurfaceAlpha) (src, dst) = ("SrcAlpha", "OneMinusSrcAlpha");
            // State handed to a property is each material's to decide; the shader's default stands in for one that says nothing.
            prog.BlendSrcProperty = lab.StateProperty(src, out int srcDefault);
            prog.BlendDstProperty = lab.StateProperty(dst, out int dstDefault);
            prog.ZWriteProperty = lab.StateProperty(lab.ZWrite, out int zwriteDefault);
            prog.CullProperty = lab.StateProperty(lab.Cull, out int cullDefault);
            int s = src == null ? -1 : prog.BlendSrcProperty != null ? srcDefault : ShaderLabSource.BlendFactor(src);
            int d = dst == null ? -1 : prog.BlendDstProperty != null ? dstDefault : ShaderLabSource.BlendFactor(dst);
            if (src != null && (s < 0 || d < 0)) prog.Approximations.Add($"Blend {src} {dst}: an unknown blend draws as SrcAlpha OneMinusSrcAlpha");
            bool blends = src != null && !(s == 1 && d == 0);
            prog.Transparent = blends;
            prog.BlendSrc = s >= 0 ? s : blends ? 5 : -1;
            prog.BlendDst = d >= 0 ? d : blends ? 10 : -1;
            prog.AlphaMode = (prog.BlendSrc, prog.BlendDst) switch { (1, 10) => 1, (5, 1) or (1, 1) => 2, (2, 0) => 3, _ => 0 };
            prog.ZWrite = prog.ZWriteProperty != null ? zwriteDefault : lab.ZWrite switch { "On" => 1, "Off" => 0, _ => -1 };
            prog.Cull = prog.CullProperty != null ? cullDefault : lab.Cull switch { "Off" => 0, "Front" => 1, _ => 2 };
            prog.ZTest = lab.ZTest switch
            {
                "Never" => 1, "Less" => 2, "Equal" => 3, "Greater" => 5, "NotEqual" => 6, "GEqual" => 7, "Always" or "Off" => 8, _ => 4,
            };
            prog.Queue = lab.Queue;
            prog.OffsetFactor = lab.OffsetFactor;
            prog.OffsetUnits = lab.OffsetUnits;
            foreach (var (what, value, property) in new[] { ("ZWrite", lab.ZWrite, prog.ZWriteProperty), ("Cull", lab.Cull, prog.CullProperty) })
                if (property == null && value != null && value.StartsWith("[", StringComparison.Ordinal))
                    prog.Approximations.Add($"{what} {value}: no such number property, so it draws as the default");
        }
    }
}
