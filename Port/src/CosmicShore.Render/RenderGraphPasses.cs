using System;
using System.Collections.Generic;
using CosmicShore.Engine;
using CosmicShore.Engine.Rendering;
using CosmicShore.Engine.Rendering.RenderGraphModule;
using Silk.NET.OpenGL;
using Shader = CosmicShore.Engine.Shader;
using Texture = CosmicShore.Engine.Texture;

namespace CosmicShore.Render
{
    /// <summary>
    /// The game's script-injected URP passes (ScriptableRenderPass), run after the camera's transparents: the lenses
    /// and ripples that copy the scene and bend it back with one full-screen triangle (StoatRipple, BlackHoleLens,
    /// VortexRingLens, SolitonTunnelLens, SilencePerimeter). Each queued pass records into a <see cref="RenderGraph"/>;
    /// its raster passes then run here in order: the colour attachment is bound (the camera's scene target, or a
    /// render-graph texture backed by a pooled GL texture), the render function's commands are replayed - a copy
    /// (Blitter.BlitTexture), a full-screen DrawProcedural through the game's own pass shader (ScreenPassShaders), a
    /// global - and the textures the pass publishes become globals. The camera depth is copied to a texture once, as
    /// <c>_CameraDepthTexture</c>, when a pass runs. A DrawMesh into the camera joins the next frame's scene draws. Not drawn yet: DrawRendererList inside a pass, Blit
    /// through a material, and passes queued after post-processing (each named once in the log).
    /// </summary>
    public sealed unsafe class RenderGraphPasses : IDisposable
    {
        const string Vert = "#version 330 core\nvoid main(){ vec2 uv = vec2(float((gl_VertexID << 1) & 2), float(gl_VertexID & 2)); gl_Position = vec4(uv * 2.0 - 1.0, 0.0, 1.0); }\n";

        sealed class Target
        {
            public uint Fbo, Color;
            public int W, H;
            public bool Used;
        }

        sealed class Program
        {
            public GlProgram Gl;
            public ScreenPassProgram Pass;
            public readonly List<(string Name, int Id, int Loc, UniformType Type, int Size, int Unit)> Uniforms = new();
        }

        readonly GL _gl;
        readonly TextureCache _textures;
        readonly uint _vao;
        readonly List<Target> _pool = new();
        readonly Dictionary<RenderTexture, Target> _bound = new();
        readonly Dictionary<(Shader, int), Program> _programs = new();
        readonly HashSet<string> _warned = new();
        RenderTexture _cameraColor, _cameraDepth;
        uint _depthFbo, _depthTex;
        int _depthW, _depthH;
        static readonly int IdCameraDepth = Shader.PropertyToID("_CameraDepthTexture");
        readonly RasterCommandBuffer _cmd = new();
        readonly float[] _scratch = new float[16 * 64];

        /// <summary>Passes run (diagnostics and tests): raster passes executed in the last frame.</summary>
        public int RasterPassesRun { get; private set; }

        public RenderGraphPasses(GL gl, TextureCache textures)
        {
            _gl = gl;
            _textures = textures;
            _vao = gl.GenVertexArray();
        }

        /// <summary>A pass shader linked as desktop GLSL or GLSL ES (the shader check).</summary>
        public static string TryLink(GL gl, string fragment, bool es)
        {
            bool previous = GlCaps.ForceEsTranslation;
            GlCaps.ForceEsTranslation = es;
            try { using var p = new GlProgram(gl, Vert, fragment, "screen-pass" + (es ? ".es" : "")); return null; }
            catch (Exception e) { return e.Message.Trim(); }
            finally { GlCaps.ForceEsTranslation = previous; }
        }

        /// <summary>Empties the camera's pass queue (before its beginCameraRendering, as URP starts each camera clean).</summary>
        public static void BeginCamera(Camera camera) => camera?.GetUniversalAdditionalCameraData()?.scriptableRenderer.ClearQueuedPasses();

        /// <summary>Runs the passes queued on <paramref name="camera"/>'s renderer into <paramref name="scene"/>.</summary>
        public void Run(Camera camera, FrameTarget scene)
        {
            RasterPassesRun = 0;
            var renderer = camera?.GetUniversalAdditionalCameraData()?.scriptableRenderer;
            if (renderer == null || renderer.QueuedPasses.Count == 0) return;
            var queue = new List<ScriptableRenderPass>(renderer.QueuedPasses);
            renderer.ClearQueuedPasses();
            // URP orders by event, enqueue order within one event.
            var ordered = new List<(ScriptableRenderPass Pass, int Index)>();
            for (int i = 0; i < queue.Count; i++) if (!ordered.Exists(o => ReferenceEquals(o.Pass, queue[i]))) ordered.Add((queue[i], i));
            ordered.Sort((a, b) => a.Pass.renderPassEvent != b.Pass.renderPassEvent ? a.Pass.renderPassEvent.CompareTo(b.Pass.renderPassEvent) : a.Index.CompareTo(b.Index));

            EnsureCameraTextures(scene);
            CopyDepth(scene);
            foreach (var (pass, _) in ordered)
            {
                if (pass.renderPassEvent >= RenderPassEvent.AfterRenderingPostProcessing)
                {
                    WarnOnce($"[render] {pass.GetType().Name} runs after post-processing ({pass.renderPassEvent}); Amoebius runs injected passes only before it, so it is not drawn");
                    continue;
                }
                var graph = new RenderGraph(pass.GetType().Name);
                var (colour, depth) = graph.ImportCamera(_cameraColor, _cameraDepth);
                using var frame = new ContextContainer();
                var res = frame.Create<UniversalResourceData>();
                res.activeColorTexture = res.cameraColor = colour;
                res.activeDepthTexture = res.cameraDepth = res.cameraDepthTexture = depth;
                frame.Create<UniversalCameraData>().camera = camera;
                frame.Create<UniversalRenderingData>();
                frame.Create<UniversalLightData>();
                try { pass.RecordRenderGraph(graph, frame); }
                catch (Exception e) { Debug.LogException(e); continue; }
                if (s_trace) TraceOnce($"[trace-passes] {pass.GetType().Name} ({pass.renderPassEvent}) recorded {graph.Passes.Count} raster pass(es)");
                foreach (var rp in graph.Passes) Execute(rp, scene, camera);
            }
            foreach (var t in _pool) t.Used = false;
            foreach (var rt in _bound.Keys) _textures.Transient.Remove(rt);
            _bound.Clear();
            scene.Bind();
            _gl.UseProgram(0);
            _gl.BindVertexArray(0);
            _gl.Disable(EnableCap.Blend);
            _gl.Enable(EnableCap.DepthTest);
            _gl.DepthFunc(DepthFunction.Lequal);
            _gl.DepthMask(true);
            _gl.ActiveTexture(TextureUnit.Texture0);
        }

        void EnsureCameraTextures(FrameTarget scene)
        {
            if (_cameraColor == null || _cameraColor.width != scene.Width || _cameraColor.height != scene.Height)
            {
                _cameraColor = new RenderTexture(scene.Width, scene.Height, 0) { name = "_CameraColor" };
                _cameraDepth = new RenderTexture(scene.Width, scene.Height, 24) { name = "_CameraDepthTexture" };
            }
        }

        /// <summary>The scene's depth into a texture, read by a pass as _CameraDepthTexture (URP's depth copy).</summary>
        void CopyDepth(FrameTarget scene)
        {
            if (_depthFbo == 0 || _depthW != scene.Width || _depthH != scene.Height)
            {
                if (_depthFbo != 0) { _gl.DeleteFramebuffer(_depthFbo); _gl.DeleteTexture(_depthTex); }
                _depthW = scene.Width; _depthH = scene.Height;
                _depthTex = _gl.GenTexture();
                _gl.BindTexture(TextureTarget.Texture2D, _depthTex);
                _gl.TexImage2D(TextureTarget.Texture2D, 0, InternalFormat.Depth24Stencil8, (uint)_depthW, (uint)_depthH, 0, PixelFormat.DepthStencil, PixelType.UnsignedInt248, null);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureMinFilter, (int)TextureMinFilter.Nearest);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureMagFilter, (int)TextureMagFilter.Nearest);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureWrapS, (int)GLEnum.ClampToEdge);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureWrapT, (int)GLEnum.ClampToEdge);
                _depthFbo = _gl.GenFramebuffer();
                _gl.BindFramebuffer(FramebufferTarget.Framebuffer, _depthFbo);
                _gl.FramebufferTexture2D(FramebufferTarget.Framebuffer, FramebufferAttachment.DepthStencilAttachment, TextureTarget.Texture2D, _depthTex, 0);
                // Depth only: no colour buffer to draw or read. OpenGL 3.3 calls a framebuffer incomplete when its draw
                // buffer names an attachment with no image, and a blit into an incomplete framebuffer copies nothing.
                var none = GLEnum.None;
                _gl.DrawBuffers(1, in none);
                _gl.ReadBuffer(GLEnum.None);
            }
            _gl.BindFramebuffer(FramebufferTarget.ReadFramebuffer, scene.DrawFbo);
            _gl.BindFramebuffer(FramebufferTarget.DrawFramebuffer, _depthFbo);
            _gl.BlitFramebuffer(0, 0, scene.Width, scene.Height, 0, 0, _depthW, _depthH, ClearBufferMask.DepthBufferBit, BlitFramebufferFilter.Nearest);
            _textures.Transient[_cameraDepth] = _depthTex;
            Shader.SetGlobalTexture(IdCameraDepth, _cameraDepth);
        }

        Target TargetFor(RenderTexture rt)
        {
            if (rt == null) return null;
            if (_bound.TryGetValue(rt, out var t)) return t;
            t = _pool.Find(p => !p.Used && p.W == rt.width && p.H == rt.height);
            if (t == null)
            {
                t = new Target { W = rt.width, H = rt.height, Color = _gl.GenTexture() };
                _gl.BindTexture(TextureTarget.Texture2D, t.Color);
                _gl.TexImage2D(TextureTarget.Texture2D, 0, InternalFormat.Rgba16f, (uint)t.W, (uint)t.H, 0, PixelFormat.Rgba, PixelType.HalfFloat, null);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureMinFilter, (int)TextureMinFilter.Linear);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureMagFilter, (int)TextureMagFilter.Linear);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureWrapS, (int)GLEnum.ClampToEdge);
                _gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureWrapT, (int)GLEnum.ClampToEdge);
                t.Fbo = _gl.GenFramebuffer();
                _gl.BindFramebuffer(FramebufferTarget.Framebuffer, t.Fbo);
                _gl.FramebufferTexture2D(FramebufferTarget.Framebuffer, FramebufferAttachment.ColorAttachment0, TextureTarget.Texture2D, t.Color, 0);
                _pool.Add(t);
            }
            t.Used = true;
            _bound[rt] = t;
            _textures.Transient[rt] = t.Color;
            return t;
        }

        /// <summary>CS_PORT_TRACE_PASSES=1 prints, once each, which injected passes record and what they draw.</summary>
        static readonly bool s_trace = Environment.GetEnvironmentVariable("CS_PORT_TRACE_PASSES") == "1";
        readonly HashSet<string> _traced = new();
        void TraceOnce(string line) { if (_traced.Add(line)) Console.WriteLine(line); }

        void Execute(RenderGraph.RecordedPass pass, FrameTarget scene, Camera camera)
        {
            var colourRt = RenderGraph.TextureOf(pass.Color);
            bool toCamera = colourRt == null || ReferenceEquals(colourRt, _cameraColor);
            Target target = toCamera ? null : TargetFor(colourRt);
            int w = toCamera ? scene.Width : target.W, h = toCamera ? scene.Height : target.H;
            void BindTarget()
            {
                _gl.BindFramebuffer(FramebufferTarget.Framebuffer, toCamera ? scene.DrawFbo : target.Fbo);
                _gl.Viewport(0, 0, (uint)w, (uint)h);
            }
            _cmd.Clear();
            try { pass.Execute(_cmd); }
            catch (Exception e) { Debug.LogException(e); return; }
            RasterPassesRun++;
            foreach (var c in _cmd.Commands)
            {
                switch (c)
                {
                    case RenderCommand.Blit b when b.Material == null:
                        Copy(b.Source.texture as RenderTexture, scene, toCamera ? scene.DrawFbo : target.Fbo, w, h);
                        break;
                    case RenderCommand.DrawProcedural d:
                        BindTarget();
                        DrawProcedural(d, w, h, camera);
                        break;
                    case RenderCommand.SetGlobal g:
                        SetGlobal(g);
                        break;
                    case RenderCommand.DrawMesh m when toCamera && m.Mesh != null && m.Material != null:
                        if (s_trace) TraceOnce($"[trace-passes] {pass.Name}: DrawMesh '{m.Mesh.name}' with '{m.Material.shader?.name}'");
                        // A world mesh drawn by a pass (the Stoat's swing reticle). It is handed to the scene's own
                        // immediate draws, so it goes through the material's translation with the scene's depth:
                        // drawn with the next frame's transparents (the game rebuilds the mesh before then), which
                        // is before the lenses and not after them as in Unity.
                        Graphics.RenderMeshNextFrame(new RenderParams(m.Material) { camera = camera, matProps = m.Properties },
                                            m.Mesh, m.SubmeshIndex, m.Matrix);
                        break;
                    default:
                        WarnOnce($"[render] {pass.Name}: {c.GetType().Name} inside an injected pass is not drawn in Amoebius yet");
                        break;
                }
            }
            foreach (var (tex, id) in pass.GlobalsAfter) Shader.SetGlobalTexture(id, RenderGraph.TextureOf(tex));
        }

        /// <summary>A full-target copy: the camera's colour (resolved) or a graph texture, into the bound target.</summary>
        void Copy(RenderTexture source, FrameTarget scene, uint destFbo, int w, int h)
        {
            uint readFbo; int sw, sh;
            if (source == null || ReferenceEquals(source, _cameraColor))
            {
                scene.Resolve();
                readFbo = scene.Fbo; sw = scene.Width; sh = scene.Height;
            }
            else if (_bound.TryGetValue(source, out var t)) { readFbo = t.Fbo; sw = t.W; sh = t.H; }
            else { WarnOnce("[render] an injected pass copies from a texture Amoebius does not hold"); return; }
            _gl.BindFramebuffer(FramebufferTarget.ReadFramebuffer, readFbo);
            _gl.BindFramebuffer(FramebufferTarget.DrawFramebuffer, destFbo);
            _gl.BlitFramebuffer(0, 0, sw, sh, 0, 0, w, h, ClearBufferMask.ColorBufferBit, BlitFramebufferFilter.Linear);
        }

        static void SetGlobal(RenderCommand.SetGlobal g)
        {
            switch (g.Value)
            {
                case float f: Shader.SetGlobalFloat(g.NameID, f); break;
                case Vector4 v: Shader.SetGlobalVector(g.NameID, v); break;
                case Color c: Shader.SetGlobalColor(g.NameID, c); break;
                case Matrix4x4 m: Shader.SetGlobalMatrix(g.NameID, m); break;
                case RenderTargetIdentifier r: Shader.SetGlobalTexture(g.NameID, r.texture); break;
            }
        }

        Program ProgramFor(Material m, int pass)
        {
            var key = (m.shader, Math.Max(pass, 0));
            if (_programs.TryGetValue(key, out var p)) return p;
            p = new Program { Pass = Shader.ScreenPassCompiler?.Invoke(m.shader, key.Item2) };
            if (p.Pass?.Fragment == null) WarnOnce($"[render] {m.shader?.name} pass {key.Item2}: {p.Pass?.Error ?? "no translation"}");
            else
            {
                try
                {
                    p.Gl = new GlProgram(_gl, Vert, p.Pass.Fragment, "screen-pass " + m.shader.name);
                    Introspect(p);
                }
                catch (Exception e) { WarnOnce($"[render] {m.shader.name} pass {key.Item2}: {e.Message.Trim()}"); p.Gl = null; }
            }
            _programs[key] = p;
            return p;
        }

        void Introspect(Program p)
        {
            _gl.GetProgram(p.Gl.Handle, ProgramPropertyARB.ActiveUniforms, out int count);
            int unit = 0;
            for (uint i = 0; i < count; i++)
            {
                string raw = _gl.GetActiveUniform(p.Gl.Handle, i, out int size, out UniformType type);
                string name = raw.EndsWith("[0]", StringComparison.Ordinal) ? raw[..^3] : raw;
                int loc = _gl.GetUniformLocation(p.Gl.Handle, raw);
                if (loc < 0) continue;
                p.Uniforms.Add((name, Shader.PropertyToID(name), loc, type, size, type == UniformType.Sampler2D ? unit++ : -1));
            }
        }

        void DrawProcedural(RenderCommand.DrawProcedural d, int w, int h, Camera camera)
        {
            if (d.Material == null) return;
            var p = ProgramFor(d.Material, d.ShaderPass);
            if (p.Gl == null) return;
            p.Gl.Use();
            var m = d.Material;
            var block = d.Properties;
            float near = camera.nearClipPlane, far = camera.farClipPlane;
            foreach (var u in p.Uniforms)
            {
                switch (u.Name)
                {
                    case "_ScreenParams": _gl.Uniform4(u.Loc, w, h, 1f + 1f / w, 1f + 1f / h); continue;
                    case "_ZBufferParams":
                    {
                        // OpenGL's depth (not reversed): x = 1 - far/near, y = far/near, z = x/far, w = y/far.
                        float x = 1f - far / near, y = far / near;
                        _gl.Uniform4(u.Loc, x, y, x / far, y / far);
                        continue;
                    }
                    case "_Time": _gl.Uniform4(u.Loc, Time.time / 20f, Time.time, Time.time * 2f, Time.time * 3f); continue;
                }
                switch (u.Type)
                {
                    case UniformType.Sampler2D:
                    {
                        var t = block?.GetTexture(u.Id) ?? m.GetTexture(u.Id) ?? Shader.GetGlobalTexture(u.Id);
                        _gl.ActiveTexture(TextureUnit.Texture0 + u.Unit);
                        _gl.BindTexture(TextureTarget.Texture2D, t != null ? _textures.Get(t) : _textures.Solid(0, 0, 0, 255));
                        _gl.Uniform1(u.Loc, u.Unit);
                        break;
                    }
                    case UniformType.Float:
                    case UniformType.Int:
                        _gl.Uniform1(u.Loc, block != null && block.HasFloat(u.Id) ? block.GetFloat(u.Id)
                                          : m.HasStoredProperty(u.Id) ? m.GetFloat(u.Id)
                                          : Shader.GlobalFloats.TryGetValue(u.Id, out var gf) ? gf : m.GetFloat(u.Id));
                        break;
                    case UniformType.FloatVec4 when u.Size > 1:
                    {
                        var arr = block?.GetVectorArray(u.Id) ?? m.GetVectorArray(u.Id) ?? Shader.GetGlobalVectorArray(u.Id);
                        int n = Math.Min(u.Size, _scratch.Length / 4);
                        Array.Clear(_scratch, 0, n * 4);
                        if (arr != null)
                            for (int i = 0; i < arr.Length && i < n; i++)
                            { _scratch[i * 4] = arr[i].x; _scratch[i * 4 + 1] = arr[i].y; _scratch[i * 4 + 2] = arr[i].z; _scratch[i * 4 + 3] = arr[i].w; }
                        fixed (float* ptr = _scratch) _gl.Uniform4(u.Loc, (uint)n, ptr);
                        break;
                    }
                    case UniformType.FloatMat4:
                    {
                        // Unity's matrix is row-major by index; GLSL takes columns (mul(M, v) == M * v).
                        var arr = block?.GetMatrixArray(u.Id);
                        int n = Math.Min(u.Size, _scratch.Length / 16);
                        Array.Clear(_scratch, 0, n * 16);
                        for (int i = 0; i < n; i++)
                        {
                            Matrix4x4 mx = arr != null ? (i < arr.Length ? arr[i] : Matrix4x4.zero)
                                         : i > 0 ? Matrix4x4.zero
                                         : block != null && block.HasMatrix(u.Id) ? block.GetMatrix(u.Id)
                                         : m.HasStoredProperty(u.Id) ? m.GetMatrix(u.Id) : Shader.GetGlobalMatrix(u.Id);
                            for (int c = 0; c < 4; c++) for (int r = 0; r < 4; r++) _scratch[i * 16 + c * 4 + r] = mx[r, c];
                        }
                        fixed (float* ptr = _scratch) _gl.UniformMatrix4(u.Loc, (uint)n, false, ptr);
                        break;
                    }
                    case UniformType.FloatVec4:
                    {
                        Vector4 v = block != null && block.TryGetShaderVector(u.Id, out var bv) ? bv
                                  : m.HasStoredProperty(u.Id) ? m.GetShaderVector(u.Id)
                                  : Shader.GlobalVectors.TryGetValue(u.Id, out var gv) ? gv : m.GetShaderVector(u.Id);
                        _gl.Uniform4(u.Loc, v.x, v.y, v.z, v.w);
                        break;
                    }
                }
            }
            var pass = p.Pass;
            _gl.Disable(EnableCap.CullFace);
            _gl.Disable(EnableCap.StencilTest);
            _gl.DepthMask(pass.ZWrite);
            if (pass.ZTest == 8 || pass.ZTest == 0) _gl.Disable(EnableCap.DepthTest);
            else { _gl.Enable(EnableCap.DepthTest); _gl.DepthFunc(pass.ZTest switch { 2 => DepthFunction.Less, 3 => DepthFunction.Equal, 5 => DepthFunction.Greater, 7 => DepthFunction.Gequal, _ => DepthFunction.Lequal }); }
            if (pass.BlendSrc < 0) _gl.Disable(EnableCap.Blend);
            else { _gl.Enable(EnableCap.Blend); _gl.BlendFunc(Factor(pass.BlendSrc), Factor(pass.BlendDst)); }
            _gl.BindVertexArray(_vao);
            _gl.DrawArraysInstanced(Silk.NET.OpenGL.PrimitiveType.Triangles, 0, (uint)Math.Max(3, d.VertexCount), (uint)Math.Max(1, d.InstanceCount));
            _gl.ActiveTexture(TextureUnit.Texture0);
        }

        static BlendingFactor Factor(int unity) => unity switch
        {
            0 => BlendingFactor.Zero, 1 => BlendingFactor.One, 2 => BlendingFactor.DstColor, 3 => BlendingFactor.SrcColor,
            4 => BlendingFactor.OneMinusDstColor, 5 => BlendingFactor.SrcAlpha, 6 => BlendingFactor.OneMinusSrcColor,
            7 => BlendingFactor.DstAlpha, 8 => BlendingFactor.OneMinusDstAlpha, 9 => BlendingFactor.SrcAlphaSaturate,
            _ => BlendingFactor.OneMinusSrcAlpha,
        };

        void WarnOnce(string message)
        {
            if (_warned.Add(message)) Debug.LogWarning(message);
        }

        public void Dispose()
        {
            foreach (var t in _pool) { _gl.DeleteFramebuffer(t.Fbo); _gl.DeleteTexture(t.Color); }
            _pool.Clear();
            foreach (var p in _programs.Values) p.Gl?.Dispose();
            _programs.Clear();
            if (_depthFbo != 0) { _gl.DeleteFramebuffer(_depthFbo); _gl.DeleteTexture(_depthTex); }
            _gl.DeleteVertexArray(_vao);
        }
    }
}
