using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using CosmicShore.Engine;

namespace CosmicShore.Content.Shaders
{
    /// <summary>
    /// The game's full-screen pass shaders (the lenses a ScriptableRenderPass draws with one
    /// <c>DrawProcedural(..., 3 vertices)</c>: StoatRipple, BlackHoleLens, VortexRingLens and the like), translated
    /// from their own HLSL as the engine loads them, pass by pass. The vertex stage is URP's full-screen triangle, so
    /// only the fragment function is translated: the pass's HLSLPROGRAM with its local <c>#include</c>s expanded, the
    /// vertex function and the Attributes / Varyings structs dropped, top-level declarations made uniforms, and the URP
    /// calls such a pass uses (GetNormalizedScreenSpaceUV, SampleSceneDepth, LinearEyeDepth, SAMPLE_TEXTURE2D[_LOD],
    /// LinearToSRGB / SRGBToLinear) supplied by a small prelude. A change to the game's shader reaches Amoebius with no
    /// new translation; a construct the prelude lacks fails to compile, which the shader check reports.
    /// </summary>
    public static class ScreenPassShaders
    {
        static readonly Regex s_program = new(@"HLSLPROGRAM(.*?)ENDHLSL", RegexOptions.Singleline);
        static readonly Regex s_include = new(@"HLSLINCLUDE(.*?)ENDHLSL", RegexOptions.Singleline);
        static readonly Regex s_passBlock = new(@"\bPass\s*\{", RegexOptions.Singleline);

        /// <summary>Pass <paramref name="passIndex"/> of the .shader at <paramref name="shaderPath"/>.</summary>
        public static ScreenPassProgram For(string shaderPath, int passIndex)
        {
            var result = new ScreenPassProgram();
            try
            {
                var text = File.ReadAllText(shaderPath);
                var passes = s_passBlock.Matches(StripComments(text));
                var clean = StripComments(text);
                if (passIndex < 0 || passIndex >= passes.Count) { result.Error = $"no pass {passIndex} ({passes.Count} passes)"; return result; }
                int start = passes[passIndex].Index, end = passIndex + 1 < passes.Count ? passes[passIndex + 1].Index : clean.Length;
                var passText = clean[start..end];
                ReadState(passText, result);
                var prog = s_program.Match(passText);
                if (!prog.Success) { result.Error = "the pass has no HLSLPROGRAM"; return result; }
                // SubShader-level HLSLINCLUDE blocks come before every pass's own program.
                var shared = new StringBuilder();
                foreach (Match inc in s_include.Matches(clean[..start])) shared.Append(inc.Groups[1].Value).Append('\n');
                var program = prog.Groups[1].Value;
                if (IsMeshPass(program)) { result.MeshPass = true; result.Error = "draws a mesh (a DrawMesh pass), not the full-screen triangle"; return result; }
                result.Fragment = Translate(shared + program, Path.GetDirectoryName(shaderPath), out var error);
                result.Error = error;
                if (error != null) result.Fragment = null;
            }
            catch (IOException e) { result.Error = e.Message; }
            return result;
        }

        /// <summary>True when the pass's vertex function does not place the full-screen triangle.</summary>
        static bool IsMeshPass(string program)
        {
            var vert = Regex.Match(program, @"#pragma\s+vertex\s+(\w+)");
            if (!vert.Success) return false;
            var body = FunctionText(program, vert.Groups[1].Value);
            return body != null && !body.Contains("GetFullScreenTriangleVertexPosition", StringComparison.Ordinal);
        }

        static string FunctionText(string s, string name)
        {
            var m = Regex.Match(s, $@"\b\w+\s+{name}\s*\([^)]*\)\s*\{{");
            if (!m.Success) return null;
            int depth = 0, i = m.Index + m.Length - 1;
            for (; i < s.Length; i++)
            {
                if (s[i] == '{') depth++;
                else if (s[i] == '}' && --depth == 0) break;
            }
            return s[m.Index..Math.Min(i + 1, s.Length)];
        }

        static string StripComments(string s)
        {
            s = Regex.Replace(s, @"/\*.*?\*/", " ", RegexOptions.Singleline);
            return Regex.Replace(s, @"//[^\n]*", "");
        }

        static void ReadState(string pass, ScreenPassProgram p)
        {
            var name = Regex.Match(pass, @"\bName\s+""([^""]*)""");
            if (name.Success) p.Name = name.Groups[1].Value;
            var blend = Regex.Match(pass, @"\bBlend\s+(\w+)(?:\s+(\w+))?");
            if (blend.Success && !blend.Groups[1].Value.Equals("Off", StringComparison.OrdinalIgnoreCase) && blend.Groups[2].Success)
            {
                p.BlendSrc = ShaderLabSource.BlendFactor(blend.Groups[1].Value);
                p.BlendDst = ShaderLabSource.BlendFactor(blend.Groups[2].Value);
            }
            var zwrite = Regex.Match(pass, @"\bZWrite\s+(\w+)");
            p.ZWrite = zwrite.Success && zwrite.Groups[1].Value.Equals("On", StringComparison.OrdinalIgnoreCase);
            var ztest = Regex.Match(pass, @"\bZTest\s+(\w+)");
            if (ztest.Success)
                p.ZTest = ztest.Groups[1].Value.ToLowerInvariant() switch
                {
                    "never" => 1, "less" => 2, "equal" => 3, "lequal" => 4, "greater" => 5, "notequal" => 6, "gequal" => 7, _ => 8,
                };
        }

        /// <summary>The fragment shader for one HLSLPROGRAM body; <paramref name="error"/> names what is missing.</summary>
        internal static string Translate(string program, string dir, out string error)
        {
            error = null;
            var frag = Regex.Match(program, @"#pragma\s+fragment\s+(\w+)");
            var vert = Regex.Match(program, @"#pragma\s+vertex\s+(\w+)");
            if (!frag.Success) { error = "no #pragma fragment"; return null; }
            string fragName = frag.Groups[1].Value;

            // Local includes, expanded in place (package includes are what the prelude stands in for).
            string missing = null;
            var body = Regex.Replace(program, @"^[ \t]*#include[ \t]+""([^""]+)""[^\n]*$", m =>
            {
                var file = m.Groups[1].Value;
                if (file.StartsWith("Packages/", StringComparison.Ordinal)) return "";
                var path = Path.Combine(dir ?? "", file);
                if (!File.Exists(path)) { missing ??= file; return ""; }
                return StripComments(File.ReadAllText(path));
            }, RegexOptions.Multiline);
            if (missing != null) { error = $"includes {missing}, which is not beside the shader"; return null; }
            body = Regex.Replace(body, @"^[ \t]*#pragma[^\n]*$", "", RegexOptions.Multiline);
            // The vertex stage's structs (any name: Varyings, WarpVaryings, ...) carry semantics GLSL has no place for.
            body = Regex.Replace(body, @"\bstruct\s+\w+\s*\{[^}]*:\s*SV_\w+[^}]*\}\s*;", "");
            if (vert.Success) body = RemoveFunction(body, vert.Groups[1].Value);

            // The fragment entry: (XVaryings input) : SV_Target  ->  a plain function the main calls.
            var entry = Regex.Match(body, $@"\b\w+\s+{fragName}\s*\(\s*\w+\s+(\w+)\s*\)\s*:\s*SV_Target");
            if (!entry.Success) { error = $"the fragment {fragName} is not (Varyings input) : SV_Target"; return null; }
            string param = entry.Groups[1].Value;
            body = body[..entry.Index] + $"vec4 {fragName}()" + body[(entry.Index + entry.Length)..];
            body = Regex.Replace(body, $@"\b{param}\.positionCS\b", "gl_FragCoord");
            body = Regex.Replace(body, @"^[ \t]*TEXTURE2D(?:_X)?\((\w+)\)\s*;", "uniform sampler2D $1;", RegexOptions.Multiline);
            body = Regex.Replace(body, @"^[ \t]*SAMPLER\(\w+\)\s*;", "", RegexOptions.Multiline);
            body = HandShaders.HlslToGlsl(body);
            // C casts: (int)x -> int(x).
            body = Casts(body);
            body = IntsBesideFloats(body);
            // [loop], [unroll], [branch]: HLSL attributes GLSL has no syntax for.
            body = Regex.Replace(body, @"^[ \t]*\[(loop|unroll(\(\d+\))?|branch|flatten|fastopt)\][ \t]*", "", RegexOptions.Multiline);
            // A static global is a plain global in GLSL.
            body = Regex.Replace(body, @"\bstatic\s+", "");
            // Top-level declarations (no initialiser, outside any function) are the pass's uniforms.
            body = Uniformise(body);

            var sb = new StringBuilder();
            sb.Append("#version 330 core\n").Append(Prelude).Append(body)
              .Append("\nout vec4 sg_Out;\nvoid main(){ sg_Out = ").Append(fragName).Append("(); }\n");
            return sb.ToString();
        }

        static readonly Regex s_cast = new(@"\((int|uint|float|vec[234]|ivec[234]|mat[234])\)\s*");

        /// <summary>C casts to constructor calls: (int)x, (int)round(x), (mat3)m[i], (float)(a + b).</summary>
        static string Casts(string s)
        {
            for (int guard = 0; guard < 1000; guard++)
            {
                var m = s_cast.Match(s);
                if (!m.Success) return s;
                int i = m.Index + m.Length, end = i;
                if (end < s.Length && s[end] == '(') end = Balanced(s, end);
                else
                {
                    while (end < s.Length && (char.IsLetterOrDigit(s[end]) || s[end] == '_' || s[end] == '.')) end++;
                    while (end < s.Length && (s[end] == '(' || s[end] == '['))
                        end = Balanced(s, end);
                    while (end < s.Length && (char.IsLetterOrDigit(s[end]) || s[end] == '_' || s[end] == '.')) end++;
                }
                s = s[..m.Index] + m.Groups[1].Value + "(" + s[i..end] + ")" + s[end..];
            }
            return s;
        }

        /// <summary>
        /// HLSL (and desktop GLSL) promote an int beside a float; GLSL ES does not. An int local next to a float
        /// literal or PI in a product or quotient (2.0 * PI / facets) is made float(facets).
        /// </summary>
        static string IntsBesideFloats(string s)
        {
            var floatNames = new HashSet<string>();
            foreach (Match d in Regex.Matches(s, @"\bfloat\s+(\w+)")) floatNames.Add(d.Groups[1].Value);
            foreach (Match d in Regex.Matches(s, @"\bint\s+(\w+)\s*="))
            {
                var name = d.Groups[1].Value;
                if (floatNames.Contains(name)) continue;
                var fl = string.Join("|", floatNames);
                if (fl.Length > 0)
                {
                    s = Regex.Replace(s, $@"(?<![\w.]){name}(\s*[-+*/]\s*)({fl})\b(?!\s*\()", $"float({name})$1$2");
                    s = Regex.Replace(s, $@"(?<![\w.])({fl})(\s*[-+*/]\s*){name}\b(?!\s*[\[(])", $"$1$2float({name})");
                }
                s = Regex.Replace(s, $@"(\d+\.\d*|\bPI)(\s*[*/]\s*){name}\b", $"$1$2float({name})");
                s = Regex.Replace(s, $@"\b{name}(\s*[*/]\s*)(\d+\.\d*|PI\b)", $"float({name})$1$2");
            }
            // A float over a bracketed integer sum of #define'd counts: L / (PATH - 1), saturate(x) * (PATH - 1).
            // The left operand decides: an int local, an int count or an int literal keeps the sum an int.
            var ints = new HashSet<string>();
            foreach (Match d in Regex.Matches(s, @"#define\s+(\w+)\s+\d+\s*$", RegexOptions.Multiline)) ints.Add(d.Groups[1].Value);
            foreach (Match d in Regex.Matches(s, @"\bint\s+(\w+)")) if (!floatNames.Contains(d.Groups[1].Value)) ints.Add(d.Groups[1].Value);
            if (ints.Count == 0) return s;
            return Regex.Replace(s, @"(\w+|\))(\s*[*/]\s*)\(([\w\s+\-*]+)\)", m =>
            {
                var left = m.Groups[1].Value;
                if (ints.Contains(left) || Regex.IsMatch(left, @"^\d+$")) return m.Value;
                if (left == ")" && !FloatCallBefore(s, m.Index)) return m.Value;
                var tokens = Regex.Matches(m.Groups[3].Value, @"\w+");
                bool allInt = tokens.Count > 0, anyCount = false;
                foreach (Match t in tokens)
                {
                    if (ints.Contains(t.Value)) anyCount = true;
                    else if (!Regex.IsMatch(t.Value, @"^\d+$")) allInt = false;
                }
                return allInt && anyCount ? $"{left}{m.Groups[2].Value}float({m.Groups[3].Value})" : m.Value;
            });
        }

        /// <summary>True when the bracket closing just before <paramref name="at"/> is a call of a float-valued builtin or cast.</summary>
        static bool FloatCallBefore(string s, int at)
        {
            int depth = 0;
            for (int i = at; i >= 0; i--)
            {
                if (s[i] == ')') depth++;
                else if (s[i] == '(' && --depth == 0)
                {
                    var name = Regex.Match(s[Math.Max(0, i - 40)..i], @"(\w+)\s*$");
                    return name.Success && Regex.IsMatch(name.Groups[1].Value,
                        @"^(sg_saturate|saturate|float|clamp|min|max|abs|length|dot|sqrt|sin|cos|pow|exp|log|floor|ceil|fract|mix|smoothstep|step)$");
                }
            }
            return false;
        }

        static int Balanced(string s, int open)
        {
            char o = s[open], c = o == '(' ? ')' : ']';
            int depth = 0;
            for (int i = open; i < s.Length; i++)
            {
                if (s[i] == o) depth++;
                else if (s[i] == c && --depth == 0) return i + 1;
            }
            return s.Length;
        }

        static string RemoveFunction(string s, string name)
        {
            var m = Regex.Match(s, $@"\b\w+\s+{name}\s*\([^)]*\)\s*\{{");
            if (!m.Success) return s;
            int depth = 0, i = m.Index + m.Length - 1;
            for (; i < s.Length; i++)
            {
                if (s[i] == '{') depth++;
                else if (s[i] == '}' && --depth == 0) break;
            }
            return s[..m.Index] + s[Math.Min(i + 1, s.Length)..];
        }

        static readonly Regex s_decl = new(@"^(\s*)(float|vec[234]|int|mat[234])(\s+_\w+\s*(\[[^\]]+\])?\s*;)", RegexOptions.Multiline);

        static string Uniformise(string s)
        {
            var sb = new StringBuilder();
            int depth = 0, last = 0;
            foreach (Match m in s_decl.Matches(s))
            {
                for (int i = last; i < m.Index; i++) { if (s[i] == '{') depth++; else if (s[i] == '}') depth--; }
                sb.Append(s, last, m.Index - last);
                sb.Append(depth == 0 ? m.Groups[1].Value + "uniform " + m.Groups[2].Value + m.Groups[3].Value : m.Value);
                last = m.Index + m.Length;
            }
            sb.Append(s, last, s.Length - last);
            return sb.ToString();
        }

        /// <summary>URP's ShaderLibrary, the part a full-screen pass calls. _ScreenParams and _ZBufferParams are set per draw.</summary>
        const string Prelude = @"
precision highp float;
uniform vec4 _ScreenParams;
uniform vec4 _ZBufferParams;
uniform vec4 _Time;
uniform sampler2D _CameraDepthTexture;
float sg_saturate(float x){ return clamp(x, 0.0, 1.0); }
vec2 sg_saturate(vec2 x){ return clamp(x, 0.0, 1.0); }
vec3 sg_saturate(vec3 x){ return clamp(x, 0.0, 1.0); }
vec4 sg_saturate(vec4 x){ return clamp(x, 0.0, 1.0); }
vec2 GetNormalizedScreenSpaceUV(vec4 positionCS){ return positionCS.xy / _ScreenParams.xy; }
vec2 GetNormalizedScreenSpaceUV(vec2 positionCS){ return positionCS / _ScreenParams.xy; }
float SampleSceneDepth(vec2 uv){ return texture(_CameraDepthTexture, uv).r; }
float LinearEyeDepth(float depth, vec4 zBufferParam){ return 1.0 / (zBufferParam.z * depth + zBufferParam.w); }
float Linear01Depth(float depth, vec4 zBufferParam){ return 1.0 / (zBufferParam.x * depth + zBufferParam.y); }
vec3 LinearToSRGB(vec3 c){ return mix(c * 12.92, 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c)); }
vec3 SRGBToLinear(vec3 c){ return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c)); }
#define mul(a, b) ((a) * (b))
#define PI 3.14159265358979323846
#define SAMPLE_TEXTURE2D_LOD(tex, smp, uv, lod) textureLod(tex, uv, float(lod))
#define SAMPLE_TEXTURE2D(tex, smp, uv) texture(tex, uv)
#define SAMPLE_TEXTURE2D_X(tex, smp, uv) texture(tex, uv)
#define SAMPLE_TEXTURE2D_X_LOD(tex, smp, uv, lod) textureLod(tex, uv, float(lod))
";
    }
}
