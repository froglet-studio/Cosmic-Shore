using CosmicShore.Engine;
using Silk.NET.OpenGL;
using Shader = CosmicShore.Engine.Shader;

namespace CosmicShore.Render
{
    /// <summary>
    /// The colour grade (Assets/_Graphics/Materials/Shaders/ColorGrade.cginc): when a colour set other than Photic is
    /// worn, the game's ColorGrade.cs hands every shader two 33^3 tables (<c>_CosmicGradeUI</c>, <c>_CosmicGradeWorld</c>)
    /// and switches <c>COSMIC_COLOR_GRADE</c> on; the graded shaders look each picture colour up in them. Here the
    /// keyword is a uniform (<c>uGradeOn</c>), so one program serves both states. The lookup is the include's, line for
    /// line: grey stays grey, the colour goes to sRGB with Unity's LinearToGammaSpace, through the table, and back with
    /// GammaToLinearSpace.
    /// </summary>
    public static class ColorGradeGlsl
    {
        public const string Keyword = "COSMIC_COLOR_GRADE";
        /// <summary>Texture units the two tables are bound on (clear of every pass's own units).</summary>
        public const int UiUnit = 6, WorldUnit = 7;

        static readonly int UiId = Shader.PropertyToID("_CosmicGradeUI");
        static readonly int WorldId = Shader.PropertyToID("_CosmicGradeWorld");
        static readonly int ScaleOffsetId = Shader.PropertyToID("_CosmicGradeScaleOffset");

        public const string Source = @"
uniform highp sampler3D _CosmicGradeUI;
uniform highp sampler3D _CosmicGradeWorld;
uniform vec4 _CosmicGradeScaleOffset;
uniform int uGradeOn;
vec3 cosmicGradeLookup(sampler3D grade, vec3 c){
  if (uGradeOn == 0) return c;
  float spread = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b));
  if (spread < 0.002) return c;
  vec3 s = clamp(c, 0.0, 1.0);
  s = max(1.055 * pow(s, vec3(0.416666667)) - 0.055, vec3(0.0));
  vec3 g = texture(grade, s * _CosmicGradeScaleOffset.x + _CosmicGradeScaleOffset.y).rgb;
  return g * (g * (g * 0.305306011 + 0.682171111) + 0.012522878);
}
vec3 COSMIC_GRADE_UI(vec3 c){ return cosmicGradeLookup(_CosmicGradeUI, c); }
vec3 COSMIC_GRADE_WORLD(vec3 c){ return cosmicGradeLookup(_CosmicGradeWorld, c); }
";

        /// <summary>True while the game has the grade on and both tables are set.</summary>
        public static bool IsOn =>
            Shader.IsKeywordEnabled(Keyword) && Shader.GetGlobalTexture(UiId) is Texture3D && Shader.GetGlobalTexture(WorldId) is Texture3D;

        /// <summary>
        /// Binds the tables (when on) and sets <paramref name="program"/>'s grade uniforms; the program must be in use.
        /// Leaves texture unit 0 active.
        /// </summary>
        public static void Bind(GL gl, GlProgram program, TextureCache textures)
        {
            bool on = IsOn;
            program.Set("uGradeOn", on ? 1 : 0);
            program.Set("_CosmicGradeUI", UiUnit);
            program.Set("_CosmicGradeWorld", WorldUnit);
            if (on)
            {
                var so = Shader.GetGlobalVector(ScaleOffsetId);
                program.Set("_CosmicGradeScaleOffset", so.x, so.y, so.z, so.w);
                gl.ActiveTexture(TextureUnit.Texture0 + UiUnit);
                gl.BindTexture(TextureTarget.Texture3D, textures.Get3D((Texture3D)Shader.GetGlobalTexture(UiId)));
                gl.ActiveTexture(TextureUnit.Texture0 + WorldUnit);
                gl.BindTexture(TextureTarget.Texture3D, textures.Get3D((Texture3D)Shader.GetGlobalTexture(WorldId)));
            }
            else
            {
                // A sampler3D must still see a 3D texture on its unit.
                uint empty = textures.Empty3D;
                gl.ActiveTexture(TextureUnit.Texture0 + UiUnit);
                gl.BindTexture(TextureTarget.Texture3D, empty);
                gl.ActiveTexture(TextureUnit.Texture0 + WorldUnit);
                gl.BindTexture(TextureTarget.Texture3D, empty);
            }
            gl.ActiveTexture(TextureUnit.Texture0);
        }
    }
}
