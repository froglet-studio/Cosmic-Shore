using CosmicShore.Gameplay;
using CosmicShore.Utility;
using UnityEngine;
using UnityEngine.Rendering;

namespace CosmicShore.Core
{
    /// <summary>
    /// Draws the procedural sky ONCE into a cubemap and hands back a one-sample material that shows it, for a GPU built
    /// into the CPU (<see cref="GraphicsCuts.DrawsSkyOnce"/>). <c>HyperSeaSkybox.shader</c> is the most expensive pixel in
    /// the game: AMD's own shader compiler puts it at about 5,500 instructions, and the sky covers most of the screen. On
    /// Bidipta's Ryzen 5 7530U it is what holds Skim Race at 30 fps (<c>Docs/Reports/SKIM_RACE_LOW_END_2026-12-27.md</c>).
    ///
    /// <para><b>Same picture.</b> The bake runs the sky's own material, so a cell keeps its own sky and the worn colour
    /// set. What stops is motion: the slow nebula drift and the stars' twinkle. Nothing in the world is removed.</para>
    ///
    /// <para><b>How.</b> One face a frame for six frames, with the live sky on screen until the last is done, then
    /// <see cref="PlatformRenderApplier.ApplySkybox"/> swaps it in. The material's CRC says when the sky changed (a
    /// colour set worn, another cell), and the sky is drawn again. A failed bake keeps the live sky.</para>
    /// </summary>
    public static class SkyCubeBake
    {
        /// <summary>Resources path of the one-sample material.</summary>
        public const string ResourcePath = "PlatformSkyboxes/BakedSkyCube";

        /// <summary>The only shader worth baking; any other sky is drawn as authored.</summary>
        public const string LiveShaderName = "CosmicShore/HyperSeaSkybox";

        /// <summary>Texels along a face edge: 512 per unit of view tangent, about what 1080p gives a 90 degree lens.</summary>
        public const int FaceSize = 1024;

        public const int FaceCount = 6;

        /// <summary>Frames a sky must hold still before it is drawn, so one that keeps changing costs no bake.</summary>
        const int SettleFrames = 10;

        static readonly int s_cubeId = Shader.PropertyToID("_Cube");
        static readonly int s_viewProjection = Shader.PropertyToID("unity_MatrixVP");
        static readonly int s_suppressCells = Shader.PropertyToID("_SkyCellOverlaySuppress");

        static Material s_material;
        static Mesh s_mesh;
        static Runner s_runner;

        // What is on show, and what is being drawn.
        static RenderTexture s_shown, s_drawing;
        static Material s_shownSource, s_drawingSource;
        static int s_shownCrc, s_drawingCrc;
        static int s_nextFace;   // below 0: frames left to wait for the sky to hold still
        static bool s_broken;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            s_material = null;
            s_mesh = null;
            s_runner = null;
            s_shown = s_drawing = null;
            s_shownSource = s_drawingSource = null;
            s_shownCrc = s_drawingCrc = 0;
            s_nextFace = 0;
            s_broken = false;
        }

        /// <summary>True while the sky on screen is the once-drawn one.</summary>
        public static bool IsShown(Material sky) => sky && sky == s_material;

        /// <summary>
        /// The sky to draw for <paramref name="live"/>: its cubemap when that is ready, otherwise <paramref name="live"/>
        /// itself, with a bake started. Pass <paramref name="settled"/> false for a sky that changes every frame (a
        /// corridor's blend): it is always drawn live.
        /// </summary>
        public static Material Resolve(Material live, bool settled)
        {
            if (s_broken || !settled || !GraphicsCuts.DrawsSkyOnce || TwoDCameraSky.Any || !CanBake(live)) return live;

            int crc = live.ComputeCRC();
            if (s_shown && s_shown.IsCreated() && s_shownSource == live && s_shownCrc == crc) return s_material;
            if (!s_drawing || s_drawingSource != live || s_drawingCrc != crc) Begin(live, crc);
            return live;
        }

        // Amoebius (OpenGL, its own sky pass) answers no here, and keeps the sky it draws.
        static bool CanBake(Material sky) => SystemInfo.supportsAsyncGPUReadback && sky && sky.shader && sky.shader.name == LiveShaderName;

        static void Begin(Material live, int crc)
        {
            if (!s_material)
            {
                var authored = Resources.Load<Material>(ResourcePath);
                if (!authored || !authored.shader || !authored.shader.isSupported)
                {
                    GiveUp($"Resources/{ResourcePath}.mat is missing or its shader is not supported here");
                    return;
                }
                // A copy: the cubemap must never be written into the asset.
                s_material = new Material(authored) { name = "Sky drawn once", hideFlags = HideFlags.DontSave };
            }

            ReleaseDrawing();
            var format = SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.RGB111110Float)
                ? RenderTextureFormat.RGB111110Float
                : RenderTextureFormat.DefaultHDR;
            s_drawing = new RenderTexture(FaceSize, FaceSize, 0, format, RenderTextureReadWrite.Linear)
            {
                name = "SkyCube",
                dimension = TextureDimension.Cube,
                useMipMap = true,
                autoGenerateMips = false,
                filterMode = FilterMode.Trilinear,
                wrapMode = TextureWrapMode.Clamp,
                hideFlags = HideFlags.DontSave,
            };
            if (!s_drawing.Create())
            {
                GiveUp("the cubemap could not be created");
                return;
            }

            s_drawingSource = live;
            s_drawingCrc = crc;
            s_nextFace = -SettleFrames;
            if (!s_runner)
            {
                var go = new GameObject("[SkyCubeBake]") { hideFlags = HideFlags.DontSave };
                Object.DontDestroyOnLoad(go);
                s_runner = go.AddComponent<Runner>();
            }
        }

        static void Tick()
        {
            if (s_drawing)
            {
                if (!s_drawingSource || !s_drawing.IsCreated() || s_drawingSource.ComputeCRC() != s_drawingCrc)
                {
                    ReleaseDrawing();
                    PlatformRenderApplier.ApplySkybox();   // asks again, for the sky as it is now
                    return;
                }
                if (s_nextFace < 0)
                {
                    s_nextFace++;
                    return;
                }
                if (!IsCompiled(s_drawingSource) || !IsCompiled(s_material)) return;
                Draw(s_drawingSource, s_drawing, s_nextFace);
                if (++s_nextFace < FaceCount) return;
                s_drawing.GenerateMips();
                // A driver that drew nothing must never replace the sky.
                if (HasLight(s_drawing)) Show();
                else GiveUp("the cubemap came out black");
                return;
            }

            // A sky repainted in place, a lost texture or a 2D camera coming or going has no event of its own.
            if (Time.frameCount % 30 == 0) PlatformRenderApplier.ApplySkybox();
        }

        /// <summary>In the editor a shader is compiled the first time it is drawn, and a placeholder colour is drawn until
        /// then: wait, or the cubemap keeps the placeholder. A player has its shaders compiled.</summary>
        static bool IsCompiled(Material material)
        {
#if UNITY_EDITOR
            if (UnityEditor.ShaderUtil.IsPassCompiled(material, 0)) return true;
            UnityEditor.ShaderUtil.CompilePass(material, 0);
            return false;
#else
            return true;
#endif
        }

        /// <summary>Draws <paramref name="sky"/> as <paramref name="face"/> sees it, into that face of a cubemap or into a
        /// flat texture.</summary>
        static void Draw(Material sky, RenderTexture target, int face)
        {
            if (!s_mesh) s_mesh = BuildMesh();
            var cmd = new CommandBuffer { name = "SkyCubeBake" };
            cmd.SetRenderTarget(new RenderTargetIdentifier(target), 0,
                target.dimension == TextureDimension.Cube ? (CubemapFace)face : CubemapFace.Unknown);
            // The matrix the sky's vertex stage multiplies by, written as it is and after the target, the way URP's
            // RenderingUtils does: SetViewProjectionMatrices would add a y flip of Unity's own.
            cmd.SetGlobalMatrix(s_viewProjection, FaceMatrix(face, RowsStartAtTop));
            cmd.SetGlobalFloat(s_suppressCells, 0f);
            cmd.DrawMesh(s_mesh, Matrix4x4.identity, sky, face, 0);
            Graphics.ExecuteCommandBuffer(cmd);
            cmd.Release();
        }

        static bool RowsStartAtTop => SystemInfo.graphicsDeviceType is not
            (GraphicsDeviceType.OpenGLCore or GraphicsDeviceType.OpenGLES3);

        /// <summary>
        /// Shows one face of the cubemap to a small texture and reads it: even an empty sky has its deep colour in it. The
        /// cubemap itself is not read, because its packed format cannot be on every GPU.
        /// </summary>
        static bool HasLight(RenderTexture cube)
        {
            const int edge = 8;
            s_material.SetTexture(s_cubeId, cube);
            var probe = new RenderTexture(edge, edge, 0, RenderTextureFormat.ARGBHalf, RenderTextureReadWrite.Linear);
            var texture = new Texture2D(edge, edge, TextureFormat.RGBAHalf, false, true);
            probe.Create();
            Draw(s_material, probe, 0);

            var previous = RenderTexture.active;
            RenderTexture.active = probe;
            texture.ReadPixels(new Rect(0, 0, edge, edge), 0, 0, false);
            RenderTexture.active = previous;
            bool any = false;
            foreach (var texel in texture.GetPixels()) any |= texel.r + texel.g + texel.b > 0f;

            Release(probe);
            Object.Destroy(texture);
            if (!any) s_material.SetTexture(s_cubeId, s_shown);
            return any;
        }

        static void Show()
        {
            var old = s_shown;
            s_shown = s_drawing;
            s_shownSource = s_drawingSource;
            s_shownCrc = s_drawingCrc;
            s_drawing = null;
            s_drawingSource = null;
            PlatformRenderApplier.ApplySkybox();
            Release(old);
        }

        static void GiveUp(string why)
        {
            s_broken = true;
            ReleaseDrawing();
            CSDebug.LogWarning($"[SkyCubeBake] {why}: the sky stays live, which is slow on this GPU.");
            PlatformRenderApplier.ApplySkybox();
        }

        static void ReleaseDrawing()
        {
            Release(s_drawing);
            s_drawing = null;
            s_drawingSource = null;
        }

        static void Release(RenderTexture texture)
        {
            if (!texture) return;
            texture.Release();
            Object.Destroy(texture);
        }

        #region Geometry (pure, tested in SkyCubeBakeTests)

        /// <summary>A face's axes as the graphics APIs lay a cubemap out: along its columns, up its rows, and outward.</summary>
        public static void FaceAxes(int face, out Vector3 right, out Vector3 up, out Vector3 forward)
        {
            switch ((CubemapFace)face)
            {
                case CubemapFace.PositiveX: right = Vector3.back; up = Vector3.up; forward = Vector3.right; break;
                case CubemapFace.NegativeX: right = Vector3.forward; up = Vector3.up; forward = Vector3.left; break;
                case CubemapFace.PositiveY: right = Vector3.right; up = Vector3.back; forward = Vector3.up; break;
                case CubemapFace.NegativeY: right = Vector3.right; up = Vector3.forward; forward = Vector3.down; break;
                case CubemapFace.PositiveZ: right = Vector3.right; up = Vector3.up; forward = Vector3.forward; break;
                default: right = Vector3.left; up = Vector3.up; forward = Vector3.back; break;
            }
        }

        /// <summary>
        /// Direction to clip space for one 90 degree face. A cubemap's first row is its <c>up</c> edge on every API;
        /// clip y = +1 lands on the first row where textures start at the top (Direct3D, Vulkan, Metal) and on the last
        /// where they do not (OpenGL), hence <paramref name="uvStartsAtTop"/>.
        /// </summary>
        public static Matrix4x4 FaceMatrix(int face, bool uvStartsAtTop)
        {
            FaceAxes(face, out var right, out var up, out var forward);
            var m = Matrix4x4.zero;
            m.SetRow(0, right);
            m.SetRow(1, uvStartsAtTop ? up : -up);
            m.SetRow(2, forward * 0.5f);   // any depth inside the clip volume; the sky writes and tests none
            m.SetRow(3, forward);
            return m;
        }

        /// <summary>A unit cube seen from inside, one submesh a face: its vertices are the directions the sky reads.</summary>
        static Mesh BuildMesh()
        {
            var vertices = new Vector3[FaceCount * 4];
            var mesh = new Mesh { name = "SkyCubeBake", hideFlags = HideFlags.DontSave };
            for (int face = 0; face < FaceCount; face++)
            {
                FaceAxes(face, out var right, out var up, out var forward);
                vertices[face * 4] = forward - right - up;
                vertices[face * 4 + 1] = forward - right + up;
                vertices[face * 4 + 2] = forward + right + up;
                vertices[face * 4 + 3] = forward + right - up;
            }
            mesh.vertices = vertices;
            mesh.subMeshCount = FaceCount;
            for (int face = 0; face < FaceCount; face++)
            {
                int v = face * 4;
                mesh.SetTriangles(new[] { v, v + 1, v + 2, v, v + 2, v + 3 }, face);
            }
            return mesh;
        }

        #endregion

        sealed class Runner : MonoBehaviour
        {
            void Update() => Tick();

            void OnDestroy()
            {
                if (s_runner != this) return;
                s_runner = null;
                ReleaseDrawing();
                Release(s_shown);
                s_shown = null;
                s_shownSource = null;
                if (s_material) Destroy(s_material);
                if (s_mesh) Destroy(s_mesh);
            }
        }
    }
}
