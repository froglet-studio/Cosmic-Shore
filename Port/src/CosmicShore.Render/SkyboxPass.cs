using System;
using CosmicShore.Engine;
using Silk.NET.OpenGL;
using EMatrix = CosmicShore.Engine.Matrix4x4;
using Shader = CosmicShore.Engine.Shader;

namespace CosmicShore.Render
{
    /// <summary>
    /// Draws <see cref="RenderSettings.skybox"/> behind everything for a camera that clears
    /// to Skybox. The project's live skybox, CosmicShore/HyperSeaSkybox, runs its own
    /// procedural shader (translated). Its baked stand-in, CosmicShore/StaticSkyPanorama (the
    /// equirectangular panorama GraphicsCuts swaps in on the presets with bakedSky, Very Low to
    /// Medium, and on the platform profiles that replace the sky), is one texture sample per pixel
    /// with the shader's own mapping. Any other skybox leaves the camera's background colour.
    /// </summary>
    public sealed class SkyboxPass : IDisposable
    {
        const string Vert = @"#version 330 core
out vec2 vNdc;
void main(){
  vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2) * 2.0 - 1.0;
  vNdc = p;
  gl_Position = vec4(p, 1.0, 1.0);
}";

        // Colours go up as the GPU receives them (Material.GetShaderColor): the plain ones
        // linearised, the [HDR] ones as stored. Vectors are never converted.
        static readonly string[] VectorProps = { "_GalacticNormal", "_CoreDirection", "_AndromedaDirection", "_SisterDirection", "_ShaftDirection", "_HaloDirection", "_RockDirection", "_CanvasDirection", "_DrapeDirection", "_SeaDirection", "_CloudDirection", "_WheelDirection", "_StandDirection", "_PipeDirection", "_GlobeDirection", "_GlobeLight", "_GlobePole" };
        static readonly string[] ColorProps =
        {
            "_DeepColor", "_AmbientColor", "_GalacticColor", "_GalacticEmission", "_NebulaColor1", "_NebulaColor2",
            "_NebulaColor3", "_CoreColor", "_CoreHaloColor", "_AndromedaDiskColor", "_AndromedaNucleusColor",
            "_CellOverlayColor", "_AtmosphereColor",
        };
        static readonly string[] FloatProps =
        {
            "_AmbientStrength", "_GalacticBrightness", "_GalacticWidth", "_GalacticNoiseScale", "_GalacticNoiseStrength",
            "_StarDensity", "_StarBrightness", "_StarBaseProb", "_StarGalacticBoost", "_StarConcentration", "_TwinkleSpeed",
            "_NebulaStrength", "_NebulaScale", "_DustStrength", "_DustScale", "_CoreBrightness", "_CoreSize", "_CoreHaloSize",
            "_AndromedaBrightness", "_AndromedaSize", "_CellOverlayStrength", "_CellOverlayScale", "_CellEdgeSharpness",
            "_AtmosphereStrength", "_AtmosphereHeight", "_AtmosphereFalloff", "_DriftSpeed",
            "_CurtainStrength", "_CurtainScale", "_CurtainHeight", "_SisterStrength", "_SisterCount", "_SisterSize", "_SisterSeed", "_SisterVeins",
            "_ShaftStrength", "_ShaftScale", "_ShaftFalloff", "_CurrentStrength", "_CurrentScale", "_CurrentLines", "_CurrentWidth",
            "_RidgeStrength", "_RidgeHeight", "_RidgeRise", "_RidgeScale", "_RidgeMirror", "_HaloStrength", "_HaloCount", "_HaloSize", "_HaloWidth",
            "_TrunkStrength", "_TrunkCount", "_TrunkWidth", "_TrunkSeed", "_RockStrength", "_RockCount", "_RockOpen", "_RockSeed",
            "_TownStrength", "_TownCount", "_TownRise", "_TownHeight", "_TownRoof", "_TownLit", "_TownSeed",
            "_CanvasStrength", "_CanvasCount", "_CanvasReach", "_DrapeStrength", "_DrapeCount", "_DrapeOpen",
            "_ShelfStrength", "_ShelfCount", "_ShelfRise", "_ShelfTop", "_ShelfJars", "_ShelfSeed", "_ArchStrength", "_ArchCount", "_ArchRise", "_ArchTiers", "_ArchHeight", "_ArchMirror",
            "_SeaStrength", "_SeaHeight", "_SeaRise", "_SeaScale", "_SeaGlint",
            "_GlobeStrength", "_GlobeSize", "_GlobeBands", "_GlobeStone", "_GlobeWarm", "_GlobeRing", "_GlobeCrown",
            "_PaneStrength", "_PaneCount", "_PaneRise", "_PaneHeight", "_PaneWidth", "_PaneTall", "_PaneTiers", "_PaneShape", "_PaneBars", "_PanePaper", "_PaneCloth", "_PaneRoof",
            "_PipeStrength", "_PipeRings", "_PipeStaves", "_PipeBond", "_PipeTwist", "_PipeRibs", "_PipeRough", "_PipeSeams", "_PipeLong", "_PipeWarm", "_PipeWater",
            "_StandStrength", "_StandHeight", "_StandKind", "_StandCount", "_StandTall", "_StandFar", "_StandEven", "_StandFull", "_StandGlow", "_StandWarm", "_StandGround", "_StandLamps", "_StandSeed",
            "_PageStrength", "_PageHeight", "_PageKind", "_PageCount", "_PageTall", "_PageWarm", "_PageSeed",
            "_CloudStrength", "_CloudHeight", "_CloudRise", "_CloudScale", "_CloudGlow", "_WheelStrength", "_WheelCount", "_WheelSize", "_WheelFace", "_WheelSeed", "_GrassStrength", "_GrassCount",
            "_GrassRise", "_GrassHeight", "_GrassLean", "_GrassBloom", "_GrassSeed",
        };

        // StaticSkyPanorama.shader's fragment: the direction to the panorama's uv exactly as
        // Tools/Build/bake_static_skybox.py inverts it, sampled at level 0 (the texture has no mips).
        // A worn colour set other than Photic grades it (COSMIC_GRADE_WORLD, ColorGradeGlsl).
        const string PanoramaFrag = @"#version 330 core
in vec2 vNdc;
uniform mat4 uInvViewProj;
uniform sampler2D _MainTex;
out vec4 frag;
" + ColorGradeGlsl.Source + @"
void main(){
  vec4 p = uInvViewProj * vec4(vNdc, 1.0, 1.0);
  vec3 d = normalize(p.xyz / p.w);
  vec2 uv = vec2(0.5 - atan(d.z, d.x) * (0.5 / 3.14159265359),
                 1.0 - acos(clamp(d.y, -1.0, 1.0)) / 3.14159265359);
  frag = textureLod(_MainTex, uv, 0.0);
  frag.rgb = COSMIC_GRADE_WORLD(frag.rgb);
}";

        /// <summary>Links the baked sky's program as desktop GLSL or ES: null when it links (the shader check).</summary>
        public static string TryLinkPanorama(GL gl, bool es)
        {
            bool previous = GlCaps.ForceEsTranslation;
            GlCaps.ForceEsTranslation = es;
            try { using var p = new GlProgram(gl, Vert, PanoramaFrag, "static-sky-panorama" + (es ? ".es" : "")); return null; }
            catch (Exception e) { return e.Message.Trim(); }
            finally { GlCaps.ForceEsTranslation = previous; }
        }

        public const string HyperSeaShaderName = "CosmicShore/HyperSeaSkybox";
        public const string PanoramaShaderName = "CosmicShore/StaticSkyPanorama";

        readonly GL _gl;
        readonly TextureCache _textures;
        readonly GlProgram _hyperSea;
        readonly GlProgram _panorama;
        readonly uint _vao;

        /// <param name="textures">Resolves the baked panorama's texture; without it only the live sky draws.</param>
        public SkyboxPass(GL gl, TextureCache textures = null)
        {
            _gl = gl;
            _textures = textures;
            _hyperSea = new GlProgram(gl, Vert, HyperSeaSkyboxGlsl.Fragment, "hypersea-skybox");
            if (textures != null) _panorama = new GlProgram(gl, Vert, PanoramaFrag, "static-sky-panorama");
            _vao = gl.GenVertexArray();
        }

        /// <summary>True when it drew; false leaves the camera's background colour showing.</summary>
        public bool Draw(Camera camera)
        {
            var sky = RenderSettings.skybox;
            if (camera.clearFlags != CameraClearFlags.Skybox || !CanDraw(sky)) return false;
            if (IsPanorama(sky) && _panorama == null) return false;

            // Rotation-only view so the sky sits at infinity.
            var view = camera.worldToCameraMatrix;
            view.m03 = view.m13 = view.m23 = 0f;
            var inv = (camera.projectionMatrix * view).inverse;
            DrawSky(sky, SceneRenderer.ToNumerics(inv));
            return true;
        }

        /// <summary>True when <see cref="RenderSettings.skybox"/> is a skybox this pass can draw.</summary>
        public static bool CanDraw(Material sky) => sky != null && sky.shader?.name is HyperSeaShaderName or PanoramaShaderName;

        /// <summary>
        /// Draws the skybox over the bound target with <paramref name="ndcToDirection"/> taking each
        /// pixel's NDC (x, y, 1, 1) to its world direction (a camera's inverse rotation-projection, or
        /// a cubemap face's mapping: EnvironmentLighting).
        /// </summary>
        public void DrawSky(Material sky, System.Numerics.Matrix4x4 ndcToDirection)
        {
            if (IsPanorama(sky))
            {
                if (_panorama == null) return;
                _panorama.Use();
                _panorama.Set("uInvViewProj", ndcToDirection);
                _panorama.Set("_MainTex", 0);
                ColorGradeGlsl.Bind(_gl, _panorama, _textures);
                _gl.ActiveTexture(TextureUnit.Texture0);
                var tex = sky.GetTexture("_MainTex");
                _gl.BindTexture(TextureTarget.Texture2D, tex != null ? _textures.Get(tex) : _textures.Solid(0, 0, 0, 255));
                DrawFullScreen();
                return;
            }

            _hyperSea.Use();
            _hyperSea.Set("uInvViewProj", ndcToDirection);
            _hyperSea.Set("uTime", Time.time);
            foreach (var n in ColorProps)
            {
                var c = sky.GetShaderColor(Shader.PropertyToID(n));
                _hyperSea.Set(n, c.r, c.g, c.b, c.a);
            }
            foreach (var n in VectorProps)
            {
                var v = sky.GetVector(n);
                _hyperSea.Set(n, v.x, v.y, v.z, v.w);
            }
            foreach (var n in FloatProps)
                _hyperSea.Set(n, sky.GetFloat(n));
            DrawFullScreen();
        }

        static bool IsPanorama(Material sky) => sky.shader?.name == PanoramaShaderName;

        void DrawFullScreen()
        {
            _gl.Disable(EnableCap.DepthTest);
            _gl.DepthMask(false);
            _gl.Disable(EnableCap.Blend);
            _gl.Disable(EnableCap.CullFace);
            _gl.BindVertexArray(_vao);
            _gl.DrawArrays(Silk.NET.OpenGL.PrimitiveType.Triangles, 0, 3);
            _gl.DepthMask(true);
        }

        public void Dispose()
        {
            _hyperSea.Dispose();
            _panorama?.Dispose();
            _gl.DeleteVertexArray(_vao);
        }
    }
}
