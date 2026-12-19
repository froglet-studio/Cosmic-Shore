using System;
using System.Collections.Generic;
using System.Numerics;
using CosmicShore.Engine;
using CosmicShore.Engine.UI;
using Silk.NET.OpenGL;
using EngineVector3 = CosmicShore.Engine.Vector3;
using EngineColor = CosmicShore.Engine.Color;
using Rect = CosmicShore.Engine.Rect;
using Vector4 = System.Numerics.Vector4;
using Shader = CosmicShore.Engine.Shader;
using Material = CosmicShore.Engine.Material;
using PrimitiveType = Silk.NET.OpenGL.PrimitiveType;

namespace CosmicShore.Render
{
    /// <summary>
    /// One glyph/quad batch a text system hands the UI renderer: vertices in the text
    /// component's LOCAL rect space, plus the atlas they sample. Mode 1 = SDF (R8 atlas),
    /// mode 0 = ordinary RGBA texture.
    /// </summary>
    public sealed class UiTextGeometry
    {
        public readonly List<UiTextVertex> Vertices = new();
        public readonly List<int> Indices = new();
        public uint AtlasHandle;
        public bool Sdf = true;
    }

    public struct UiTextVertex
    {
        public float X, Y;          // local rect space (canvas units)
        public float U, V;          // atlas uv (v = 0 bottom)
        public EngineColor Color;   // gamma-space authored color (converted to linear by the renderer)
        /// <summary>SDF params: x = sharpness scale (screen px per SDF unit, pre-scaled by canvas), y = face dilate (0..1 of spread),
        /// z = outline width (0..1 of spread), w = softness.</summary>
        public System.Numerics.Vector4 Sdf;
        public EngineColor Outline;
    }

    /// <summary>Supplies text geometry for TMP/legacy text components (pluggable: the TMP layout system registers here).</summary>
    public interface IUiTextProvider
    {
        /// <summary>Fills <paramref name="geometry"/> for <paramref name="text"/>; false when it cannot draw it.</summary>
        bool Build(Component text, UiTextGeometry geometry);
    }

    /// <summary>
    /// Draws the engine's live uGUI tree the way Unity's canvas renderer does in a
    /// linear-color-space URP project: hierarchy order = draw order within a canvas,
    /// root/override canvases sorted by sortingOrder, CanvasGroup alpha multiplied down,
    /// RectMask2D clip rects (intersected, per vertex, so they never break a batch),
    /// Mask components through the stencil buffer (nested masks increment depth), vertex
    /// colors authored in gamma converted to linear, textures sampled as sRGB → linear,
    /// blending in linear space. Screen-space canvases only here; world-space canvases
    /// are drawn by the 3D pass.
    /// </summary>
    public sealed class UguiRenderer : IDisposable
    {
        const string Vert = @"#version 330 core
layout(location=0) in vec2 aPos;
layout(location=1) in vec2 aUv;
layout(location=2) in vec4 aColor;
layout(location=3) in vec4 aClip;
layout(location=4) in vec4 aSdf;
layout(location=5) in vec4 aOutline;
layout(location=6) in float aMode;
uniform vec2 uScreen;
out vec2 vUv; out vec4 vColor; out vec4 vClip; out vec2 vPos; out vec4 vSdf; out vec4 vOutline; flat out float vMode;
void main(){
  vec2 ndc = aPos / uScreen * 2.0 - 1.0;
  gl_Position = vec4(ndc, 0.0, 1.0);
  vUv = aUv; vColor = aColor; vClip = aClip; vPos = aPos; vSdf = aSdf; vOutline = aOutline; vMode = aMode;
}";

        const string Frag = @"#version 330 core
in vec2 vUv; in vec4 vColor; in vec4 vClip; in vec2 vPos; in vec4 vSdf; in vec4 vOutline; flat in float vMode;
uniform sampler2D uTex;
out vec4 frag;
" + ColorGradeGlsl.Source + @"
void main(){
  // RectMask2D: hard clip against the (screen-pixel) clip rect.
  if (vPos.x < vClip.x || vPos.y < vClip.y || vPos.x > vClip.z || vPos.y > vClip.w) discard;
  if (vMode < 0.5) {
    frag = texture(uTex, vUv) * vColor;
  } else if (vMode > 1.5) {
    // CosmicShore/UI/GradedDefault: UI/Default with the texel through the worn set's colour grade.
    vec4 t = texture(uTex, vUv);
    t.rgb = COSMIC_GRADE_UI(t.rgb);
    frag = t * vColor;
  } else {
    // TextMeshPro SDF: distance d in [0,1], 0.5 = glyph edge; vSdf.x converts SDF units to screen pixels.
    float d = texture(uTex, vUv).r;
    float scale = max(vSdf.x, 0.0001);
    float bias = 0.5 - vSdf.y * 0.5;                 // face dilate grows the glyph
    float outline = vSdf.z * 0.5;
    float faceA = clamp((d - bias) * scale + 0.5, 0.0, 1.0);
    vec4 face = vColor * faceA;
    if (outline > 0.0) {
      float outA = clamp((d - (bias - outline)) * scale + 0.5, 0.0, 1.0);
      vec4 o = vec4(vOutline.rgb, vOutline.a * vColor.a) * outA;
      // face over outline (both premultiplied-by-coverage)
      vec4 f = vec4(face.rgb * faceA, face.a);
      frag = vec4(f.rgb + o.rgb * o.a * (1.0 - f.a), f.a + o.a * (1.0 - f.a));
      frag.rgb = frag.a > 0.0 ? frag.rgb / frag.a : vec3(0.0);
    } else {
      frag = vec4(vColor.rgb, vColor.a * faceA);
    }
  }
  if (frag.a <= 0.0) discard;
}";

        const int Floats = 2 + 2 + 4 + 4 + 4 + 4 + 1; // 21

        readonly GL _gl;
        readonly GlProgram _program;
        readonly uint _vao, _vbo, _ebo;
        readonly TextureCache _textures;
        readonly List<float> _verts = new(1 << 16);
        readonly List<uint> _idx = new(1 << 16);
        uint _batchTexture;
        int _stencilDepth;
        float _screenW, _screenH;
        readonly UIMesh _mesh = new();
        readonly VertexHelper _vh = new();
        readonly UiTextGeometry _text = new();

        public IUiTextProvider Text { get; set; }

        /// <summary>TextMeshPro pass (layout + SDF shading); null = TMP draws nothing.</summary>
        public TmpTextRenderer Tmp { get; set; }

        /// <summary>Draw calls issued in the last frame (diagnostics).</summary>
        public int DrawCalls { get; private set; }
        public int GraphicsDrawn { get; private set; }

        public unsafe UguiRenderer(GL gl, TextureCache textures)
        {
            _gl = gl;
            _textures = textures;
            _program = new GlProgram(gl, Vert, Frag, "ugui");
            _vao = gl.GenVertexArray();
            _vbo = gl.GenBuffer();
            _ebo = gl.GenBuffer();
            gl.BindVertexArray(_vao);
            gl.BindBuffer(BufferTargetARB.ArrayBuffer, _vbo);
            gl.BindBuffer(BufferTargetARB.ElementArrayBuffer, _ebo);
            int stride = Floats * sizeof(float);
            int[] sizes = { 2, 2, 4, 4, 4, 4, 1 };
            int off = 0;
            for (uint i = 0; i < sizes.Length; i++)
            {
                gl.EnableVertexAttribArray(i);
                gl.VertexAttribPointer(i, sizes[i], VertexAttribPointerType.Float, false, (uint)stride, (void*)(off * sizeof(float)));
                off += sizes[i];
            }
            gl.BindVertexArray(0);
        }

        // ── Frame ────────────────────────────────────────────────────────────

        /// <summary>Renders every active screen-space canvas into the currently bound framebuffer.</summary>
        readonly List<Canvas> _canvases = new();

        public void Render(int screenWidth, int screenHeight)
        {
            _screenW = screenWidth;
            _screenH = screenHeight;
            DrawCalls = 0;
            GraphicsDrawn = 0;
            Tmp?.BeginFrame();
            _textTicks = _graphicTicks = _popTicks = _pushTicks = _flushTicks = _customTicks = 0; _nodes = 0;

            LiveComponents<Canvas>.CollectActive(_canvases);
            var canvases = _canvases;
            var layers = new List<(Canvas c, int order, long seq)>();
            long seq = 0;
            foreach (var c in canvases)
            {
                seq++;
                if (!c.isActiveAndEnabled || !c.gameObject.activeInHierarchy) continue;
                if (c.renderMode == RenderMode.WorldSpace) continue;
                if (c.isRootCanvas || c.overrideSorting)
                    layers.Add((c, c.sortingOrder, HierarchyOrder(c.transform)));
            }
            layers.Sort((a, b) => a.order != b.order ? a.order.CompareTo(b.order) : a.seq.CompareTo(b.seq));

            _gl.Disable(EnableCap.DepthTest);
            _gl.Disable(EnableCap.CullFace);
            _gl.Enable(EnableCap.Blend);
            _gl.BlendFuncSeparate(BlendingFactor.SrcAlpha, BlendingFactor.OneMinusSrcAlpha, BlendingFactor.One, BlendingFactor.OneMinusSrcAlpha);
            _gl.Enable(EnableCap.StencilTest);
            _gl.ClearStencil(0);
            _gl.Clear(ClearBufferMask.StencilBufferBit);
            _gl.StencilMask(0xFF);
            _stencilDepth = 0;
            ApplyStencilTest();

            _program.Use();
            _program.Set("uScreen", _screenW, _screenH);
            _program.Set("uTex", 0);
            ColorGradeGlsl.Bind(_gl, _program, _textures);
            _gl.ActiveTexture(TextureUnit.Texture0);

            foreach (var (canvas, _, _) in layers)
            {
                var clip = new Vector4(-1e9f, -1e9f, 1e9f, 1e9f);
                float alpha = InheritedGroupAlpha(canvas.transform.parent);
                Walk(canvas.transform, alpha, clip, isLayerRoot: true);
                Flush();
            }

            _gl.Disable(EnableCap.StencilTest);
            RenderCpuSplit.AddSub(RenderCpuSplit.UiText, _textTicks);
            RenderCpuSplit.AddSub(RenderCpuSplit.UiGraphics, _graphicTicks);
            RenderCpuSplit.AddSub(RenderCpuSplit.UiPopulate, _popTicks);
            RenderCpuSplit.AddSub(RenderCpuSplit.UiPush, _pushTicks);
            RenderCpuSplit.AddSub(RenderCpuSplit.UiFlush, _flushTicks);
            RenderCpuSplit.AddSub(RenderCpuSplit.UiCustom, _customTicks);
            RenderCpuSplit.AddCount(RenderCpuSplit.UiNodes, _nodes);
            RenderCpuSplit.AddCount(RenderCpuSplit.UiGraphicsDrawn, GraphicsDrawn);
            RenderCpuSplit.AddCount(RenderCpuSplit.UiDraws, DrawCalls);
        }

        long _textTicks, _graphicTicks, _popTicks, _pushTicks, _flushTicks, _customTicks;
        int _nodes;

        // Stable key for "hierarchy order" between canvases in different roots.
        static long HierarchyOrder(Transform t)
        {
            var path = new List<int>();
            for (var n = t; n != null; n = n.parent)
            {
                int idx = 0;
                if (n.parent != null)
                    for (int i = 0; i < n.parent.childCount; i++) if (n.parent.GetChild(i) == n) { idx = i; break; }
                path.Add(idx);
            }
            long key = 0;
            for (int i = path.Count - 1; i >= 0 && i >= path.Count - 6; i--) key = key * 1024 + Math.Min(path[i], 1023);
            return key;
        }

        static float InheritedGroupAlpha(Transform parent)
        {
            float a = 1f;
            for (var n = parent; n != null; n = n.parent)
            {
                var g = n.gameObject.GetComponent<CanvasGroup>();
                if (g != null && g.isActiveAndEnabled)
                {
                    a *= g.alpha;
                    if (g.ignoreParentGroups) break;
                }
            }
            return a;
        }

        void Walk(Transform node, float alpha, Vector4 clip, bool isLayerRoot)
        {
            var go = node.gameObject;
            if (!go.activeInHierarchy) return;
            _nodes++;
            if (!isLayerRoot)
            {
                var c = go.GetComponent<Canvas>();
                if (c != null && c.isActiveAndEnabled && c.overrideSorting) return; // drawn in its own sort layer
            }

            var group = go.GetComponent<CanvasGroup>();
            if (group != null && group.isActiveAndEnabled)
                alpha = group.ignoreParentGroups ? group.alpha : alpha * group.alpha;
            if (alpha <= 0.0005f) return;

            var rectMask = go.GetComponent<RectMask2D>();
            if (rectMask != null && rectMask.isActiveAndEnabled && node is RectTransform rmrt)
                clip = Intersect(clip, ScreenRect(rmrt, rectMask.padding));

            var mask = go.GetComponent<Mask>();
            Graphic maskGraphic = null;
            if (mask != null && mask.isActiveAndEnabled)
            {
                maskGraphic = go.GetComponent<Graphic>();
                if (maskGraphic != null && maskGraphic.isActiveAndEnabled)
                {
                    // Push: draw the mask shape, incrementing stencil where the parent mask passes.
                    Flush();
                    _gl.StencilFunc(StencilFunction.Equal, _stencilDepth, 0xFF);
                    _gl.StencilOp(StencilOp.Keep, StencilOp.Keep, StencilOp.Incr);
                    if (!mask.showMaskGraphic) _gl.ColorMask(false, false, false, false);
                    DrawGraphic(maskGraphic, alpha, clip, forceVisible: !mask.showMaskGraphic);
                    Flush();
                    _gl.ColorMask(true, true, true, true);
                    _stencilDepth++;
                    ApplyStencilTest();
                }
                else maskGraphic = null;
            }

            if (maskGraphic == null)
            {
                foreach (var g in go.GetComponents<Graphic>())
                    if (g.isActiveAndEnabled) DrawGraphic(g, alpha, clip, false);
                foreach (var t in go.GetComponents<TMP_Text>())
                    if (t is Behaviour { isActiveAndEnabled: true } && (object)t is not Graphic) DrawText(t, alpha, clip);
            }
            else
            {
                foreach (var t in go.GetComponents<TMP_Text>())
                    if (t is Behaviour { isActiveAndEnabled: true } && (object)t is not Graphic) DrawText(t, alpha, clip);
            }

            for (int i = 0; i < node.childCount; i++)
                Walk(node.GetChild(i), alpha, clip, false);

            if (maskGraphic != null)
            {
                // Pop: decrement where the mask wrote.
                Flush();
                _gl.StencilFunc(StencilFunction.Equal, _stencilDepth, 0xFF);
                _gl.StencilOp(StencilOp.Keep, StencilOp.Keep, StencilOp.Decr);
                _gl.ColorMask(false, false, false, false);
                DrawGraphic(maskGraphic, alpha, clip, forceVisible: true);
                Flush();
                _gl.ColorMask(true, true, true, true);
                _stencilDepth--;
                ApplyStencilTest();
            }
        }

        void ApplyStencilTest()
        {
            _gl.StencilFunc(StencilFunction.Equal, _stencilDepth, 0xFF);
            _gl.StencilOp(StencilOp.Keep, StencilOp.Keep, StencilOp.Keep);
        }

        static Vector4 Intersect(Vector4 a, Vector4 b)
            => new(MathF.Max(a.X, b.X), MathF.Max(a.Y, b.Y), MathF.Min(a.Z, b.Z), MathF.Min(a.W, b.W));

        static readonly EngineVector3[] s_corners = new EngineVector3[4];

        static Vector4 ScreenRect(RectTransform rt, CosmicShore.Engine.Vector4 padding)
        {
            rt.GetWorldCorners(s_corners);
            float minX = MathF.Min(MathF.Min(s_corners[0].x, s_corners[1].x), MathF.Min(s_corners[2].x, s_corners[3].x));
            float maxX = MathF.Max(MathF.Max(s_corners[0].x, s_corners[1].x), MathF.Max(s_corners[2].x, s_corners[3].x));
            float minY = MathF.Min(MathF.Min(s_corners[0].y, s_corners[1].y), MathF.Min(s_corners[2].y, s_corners[3].y));
            float maxY = MathF.Max(MathF.Max(s_corners[0].y, s_corners[1].y), MathF.Max(s_corners[2].y, s_corners[3].y));
            float scale = rt.lossyScale.x;
            return new Vector4(minX + padding.x * scale, minY + padding.y * scale, maxX - padding.z * scale, maxY - padding.w * scale);
        }

        // ── Graphics ─────────────────────────────────────────────────────────

        void DrawGraphic(Graphic g, float alpha, Vector4 clip, bool forceVisible)
        {
            long t0 = System.Diagnostics.Stopwatch.GetTimestamp();
            long text0 = _textTicks;
            DrawGraphicTimed(g, alpha, clip, forceVisible);
            _graphicTicks += System.Diagnostics.Stopwatch.GetTimestamp() - t0 - (_textTicks - text0);
        }

        void DrawGraphicTimed(Graphic g, float alpha, Vector4 clip, bool forceVisible)
        {
            var color = g.color;
            // The CanvasRenderer colour (Selectable tints, CrossFadeColor/CrossFadeAlpha) is a
            // multiplier over the graphic's vertices. Read it without adding a component.
            var crColor = g.TryGetComponent<CanvasRenderer>(out var cr) ? cr.GetColor() : EngineColor.white;
            alpha *= crColor.a;
            float a = color.a * alpha;
            if (a <= 0.0005f && !forceVisible) return;
            var rt = g.rectTransform;

            long tp0 = System.Diagnostics.Stopwatch.GetTimestamp();
            _mesh.Clear();
            uint tex;
            if (Graphic.BuildsOwnMesh(g.GetType()))
            {
                // A Graphic subclass that builds its own geometry (a generated trapezoid, ring,
                // petal...) — including Image/RawImage subclasses that replace the base quad —
                // draws exactly what its OnPopulateMesh (+ any IMeshModifiers) emits, as uGUI does.
                _vh.Clear();
                g.PopulateMeshForRendering(_vh);
                var verts = _vh.Vertices;
                for (int i = 0; i < verts.Count; i++) _mesh.vertices.Add(verts[i]);
                var inds = _vh.Indices;
                for (int i = 0; i < inds.Count; i++) _mesh.indices.Add(inds[i]);
                CosmicShore.Engine.Texture t = g switch
                {
                    RawImage ri => ri.texture,
                    Image im => im.overrideSprite?.texture,
                    _ => g.mainTexture,
                };
                tex = t != null && !ReferenceEquals(t, Texture2D.whiteTexture) ? _textures.Get(t) : _textures.White;
            }
            else switch (g)
            {
                case Image image:
                    ImageMesh.Populate(_mesh, image);
                    tex = image.overrideSprite?.texture != null ? _textures.Get(image.overrideSprite.texture) : _textures.White;
                    break;
                case RawImage raw:
                {
                    var r = rt.rect;
                    var uv = raw.uvRect;
                    _mesh.AddQuad(new CosmicShore.Engine.Vector2(r.xMin, r.yMin), new CosmicShore.Engine.Vector2(r.xMax, r.yMax), color,
                        new CosmicShore.Engine.Vector2(uv.xMin, uv.yMin), new CosmicShore.Engine.Vector2(uv.xMax, uv.yMax));
                    tex = raw.texture != null ? _textures.Get(raw.texture) : _textures.White;
                    break;
                }
                case Text legacy:
                    DrawText(legacy, alpha, clip);
                    return;
                default:
                    if ((object)g is TMP_Text) { DrawText(g, alpha, clip); return; }
                    return; // unknown graphic types draw nothing (like a Graphic with no OnPopulateMesh)
            }
            _popTicks += System.Diagnostics.Stopwatch.GetTimestamp() - tp0;
            if (_mesh.vertices.Count == 0) return;
            GraphicsDrawn++;
            long tq0 = System.Diagnostics.Stopwatch.GetTimestamp();
            long fl0 = _flushTicks;

            // A material whose shader is a translated UI shader draws on its own (UiCustomShaders).
            var custom = g.materialForRendering is { shader: { } sh } m && UiCustomShaders.ByName.TryGetValue(sh.name, out var def) ? def : null;
            if (custom != null) Flush();
            else if (tex != _batchTexture) { Flush(); _batchTexture = tex; }
            uint baseIndex = (uint)(_verts.Count / Floats);
            var toWorld = rt.PointToWorld;
            // A translated UI shader's vertex stage: an offset in canvas units (CardDrift), moved before
            // the clip so the mask stays still, and uv1 carried in the (unused) SDF slot.
            var root = custom != null ? g.canvas?.rootCanvas : null;
            float rootScale = root != null ? root.transform.lossyScale.x : 1f;
            var offset = custom?.VertexOffset != null ? custom.VertexOffset(g.materialForRendering, Time.timeSinceLevelLoad) * rootScale : default;
            bool uv1 = custom is { UsesUv1: true };
            // The game's ColorGrade makes CosmicShore/UI/GradedDefault every material-less Graphic's default.
            float mode = custom == null && g.materialForRendering is { shader: { } gs } && gs.name == GradedDefaultShader ? 2f : 0f;
            // The vertices go into the batch through a span over space reserved once, and a vertex whose colour
            // is the one before it (nearly all of a graphic's) reuses that colour's linear value: the same numbers
            // as a conversion and 21 appends per vertex.
            var meshVerts = System.Runtime.InteropServices.CollectionsMarshal.AsSpan(_mesh.vertices);
            int at = _verts.Count;
            System.Runtime.InteropServices.CollectionsMarshal.SetCount(_verts, at + meshVerts.Length * Floats);
            var dst = System.Runtime.InteropServices.CollectionsMarshal.AsSpan(_verts).Slice(at);
            EngineColor lastColor = default; Vector4 lastLinear = default; bool haveLast = false;
            for (int vi = 0, o = 0; vi < meshVerts.Length; vi++, o += Floats)
            {
                ref readonly var v = ref meshVerts[vi];
                var p = toWorld.Apply(v.position);
                EngineColor vc = v.color;
                vc = new EngineColor(vc.r * crColor.r, vc.g * crColor.g, vc.b * crColor.b, vc.a);
                if (!haveLast || vc.r != lastColor.r || vc.g != lastColor.g || vc.b != lastColor.b || vc.a != lastColor.a)
                {
                    lastLinear = ColorSpace.Linear(vc);
                    lastColor = vc; haveLast = true;
                }
                var lc = lastLinear;
                lc.W *= alpha;
                dst[o] = p.x + offset.X; dst[o + 1] = p.y + offset.Y; dst[o + 2] = v.uv0.x; dst[o + 3] = v.uv0.y;
                dst[o + 4] = lc.X; dst[o + 5] = lc.Y; dst[o + 6] = lc.Z; dst[o + 7] = lc.W;
                dst[o + 8] = clip.X; dst[o + 9] = clip.Y; dst[o + 10] = clip.Z; dst[o + 11] = clip.W;
                if (uv1) { dst[o + 12] = v.uv1.x; dst[o + 13] = v.uv1.y; dst[o + 14] = v.uv1.z; dst[o + 15] = v.uv1.w; }
                else { dst[o + 12] = 0f; dst[o + 13] = 0f; dst[o + 14] = 0f; dst[o + 15] = 0f; }
                dst[o + 16] = 0f; dst[o + 17] = 0f; dst[o + 18] = 0f; dst[o + 19] = 0f;
                dst[o + 20] = mode;
            }
            foreach (var i in _mesh.indices) _idx.Add(baseIndex + (uint)i);
            _pushTicks += System.Diagnostics.Stopwatch.GetTimestamp() - tq0 - (_flushTicks - fl0);
            if (custom != null)
            {
                long tc0 = System.Diagnostics.Stopwatch.GetTimestamp();
                long fl1 = _flushTicks;
                FlushCustom(custom, g, tex, root);
                _customTicks += System.Diagnostics.Stopwatch.GetTimestamp() - tc0 - (_flushTicks - fl1);
            }
        }

        const string GradedDefaultShader = "CosmicShore/UI/GradedDefault";
        readonly Dictionary<string, GlProgram> _customPrograms = new();

        /// <summary>Links the default uGUI program (UI/Default, GradedDefault, TMP's SDF) as desktop GLSL or ES: null when it links.</summary>
        public static string TryLinkDefault(GL gl, bool es)
        {
            bool previous = GlCaps.ForceEsTranslation;
            GlCaps.ForceEsTranslation = es;
            try { using var p = new GlProgram(gl, Vert, Frag, "ugui" + (es ? ".es" : "")); return null; }
            catch (Exception e) { return e.Message.Trim(); }
            finally { GlCaps.ForceEsTranslation = previous; }
        }

        /// <summary>Links a translated UI shader on <paramref name="gl"/> (as GLSL ES 3.00 when <paramref name="es"/>): null when it links, else the driver's message.</summary>
        public static string TryLinkCustom(GL gl, UiCustomShaders.Def def, bool es)
        {
            bool previous = GlCaps.ForceEsTranslation;
            GlCaps.ForceEsTranslation = es;
            try
            {
                using var p = new GlProgram(gl, Vert, UiCustomShaders.Fragment(def), "ugui-" + def.Name.Replace('/', '-') + (es ? ".es" : ""));
                return null;
            }
            catch (Exception e) { return e.Message.Trim(); }
            finally { GlCaps.ForceEsTranslation = previous; }
        }

        /// <summary>Draws the pending vertices with a translated UI shader, the material's values bound, then restores the uGUI program.</summary>
        void FlushCustom(UiCustomShaders.Def def, Graphic graphic, uint texture, Canvas root)
        {
            var material = graphic.materialForRendering;
            if (!_customPrograms.TryGetValue(def.Name, out var program))
                _customPrograms[def.Name] = program = new GlProgram(_gl, Vert, UiCustomShaders.Fragment(def), "ugui-" + def.Name.Replace('/', '-'));
            program.Use();
            program.Set("uScreen", _screenW, _screenH);
            // Unity's _Time (t/20, t, 2t, 3t), t the time since the scene loaded.
            float t = Time.timeSinceLevelLoad;
            program.Set("_Time", t / 20f, t, 2f * t, 3f * t);
            // Canvas space (the shader's worldPosition): the root canvas's local units, origin at its pivot.
            var rootPos = root != null ? root.transform.position : default;
            float rootScale = root != null ? root.transform.lossyScale.x : 1f;
            float inv = rootScale != 0f ? 1f / rootScale : 1f;
            program.Set("uCanvas", rootPos.x, rootPos.y, inv, inv);
            var tint = material.GetShaderColor(Shader.PropertyToID("_Color"));
            program.Set("_Color", tint.r, tint.g, tint.b, tint.a);
            var mainTex = graphic.mainTexture;
            int tw = mainTex != null ? Math.Max(mainTex.width, 1) : 1, th = mainTex != null ? Math.Max(mainTex.height, 1) : 1;
            program.Set("_MainTex_TexelSize", 1f / tw, 1f / th, tw, th);
            program.Set("_MainTex", 0);
            ColorGradeGlsl.Bind(_gl, program, _textures);
            _batchTexture = texture;   // Flush binds it
            foreach (var n in def.Floats) program.Set(n, material.GetFloat(n));
            foreach (var n in def.Vectors)
            {
                var v = material.GetVector(n);
                program.Set(n, v.x, v.y, v.z, v.w);
            }
            foreach (var n in def.Colors)
            {
                // The GPU's value: a plain colour property linearised (ColorSpaceRules).
                var c = material.GetShaderColor(Shader.PropertyToID(n));
                program.Set(n, c.r, c.g, c.b, c.a);
            }
            for (int i = 0; i < def.Textures.Length; i++)
            {
                var extra = material.GetTexture(def.Textures[i]);
                _gl.ActiveTexture(TextureUnit.Texture1 + i);
                _gl.BindTexture(TextureTarget.Texture2D, extra != null ? _textures.Get(extra) : _textures.Solid(0, 0, 0, 255));
                program.Set(def.Textures[i], 1 + i);
            }
            _gl.ActiveTexture(TextureUnit.Texture0);
            Flush();
            _program.Use();
            _batchTexture = 0;
        }

        void DrawText(Component text, float alpha, Vector4 clip)
        {
            long t0 = System.Diagnostics.Stopwatch.GetTimestamp();
            DrawTextTimed(text, alpha, clip);
            _textTicks += System.Diagnostics.Stopwatch.GetTimestamp() - t0;
        }

        void DrawTextTimed(Component text, float alpha, Vector4 clip)
        {
            if (Tmp != null && (text is TMP_Text || text is Text))
            {
                Flush();
                if (text is TMP_Text tmp) Tmp.Draw(tmp, alpha, clip, _screenW, _screenH);
                else Tmp.Draw(LegacyTextProxy.For((Text)text), (RectTransform)text.transform, alpha, clip, _screenW, _screenH);
                // Back to the uGUI program + state.
                _program.Use();
                _program.Set("uScreen", _screenW, _screenH);
                _program.Set("uTex", 0);
                _gl.ActiveTexture(TextureUnit.Texture0);
                _batchTexture = 0;
                GraphicsDrawn++;
                return;
            }
            if (Text == null) return;
            _text.Vertices.Clear();
            _text.Indices.Clear();
            if (!Text.Build(text, _text) || _text.Vertices.Count == 0) return;
            GraphicsDrawn++;
            if (_text.AtlasHandle != _batchTexture) { Flush(); _batchTexture = _text.AtlasHandle; }
            uint baseIndex = (uint)(_verts.Count / Floats);
            var tf = text.transform;
            float canvasScale = tf.lossyScale.x;
            var toWorld = tf.PointToWorld;
            foreach (var v in _text.Vertices)
            {
                var p = toWorld.Apply(new EngineVector3(v.X, v.Y, 0f));
                var lc = ColorSpace.Linear(v.Color);
                lc.W *= alpha;
                var sdf = v.Sdf;
                sdf.X *= canvasScale;
                var oc = ColorSpace.Linear(v.Outline);
                Push(p.x, p.y, v.U, v.V, lc, clip, sdf, oc, _text.Sdf ? 1f : 0f);
            }
            foreach (var i in _text.Indices) _idx.Add(baseIndex + (uint)i);
        }

        void Push(float x, float y, float u, float v, Vector4 color, Vector4 clip, Vector4 sdf, Vector4 outline, float mode)
        {
            _verts.Add(x); _verts.Add(y); _verts.Add(u); _verts.Add(v);
            _verts.Add(color.X); _verts.Add(color.Y); _verts.Add(color.Z); _verts.Add(color.W);
            _verts.Add(clip.X); _verts.Add(clip.Y); _verts.Add(clip.Z); _verts.Add(clip.W);
            _verts.Add(sdf.X); _verts.Add(sdf.Y); _verts.Add(sdf.Z); _verts.Add(sdf.W);
            _verts.Add(outline.X); _verts.Add(outline.Y); _verts.Add(outline.Z); _verts.Add(outline.W);
            _verts.Add(mode);
        }

        unsafe void Flush()
        {
            if (_idx.Count == 0) { _verts.Clear(); return; }
            long tf0 = System.Diagnostics.Stopwatch.GetTimestamp();
            _gl.BindVertexArray(_vao);
            _gl.BindBuffer(BufferTargetARB.ArrayBuffer, _vbo);
            var va = System.Runtime.InteropServices.CollectionsMarshal.AsSpan(_verts);
            fixed (float* p = va)
                _gl.BufferData(BufferTargetARB.ArrayBuffer, (nuint)(va.Length * sizeof(float)), p, BufferUsageARB.StreamDraw);
            _gl.BindBuffer(BufferTargetARB.ElementArrayBuffer, _ebo);
            var ia = System.Runtime.InteropServices.CollectionsMarshal.AsSpan(_idx);
            fixed (uint* p = ia)
                _gl.BufferData(BufferTargetARB.ElementArrayBuffer, (nuint)(ia.Length * sizeof(uint)), p, BufferUsageARB.StreamDraw);
            _gl.BindTexture(TextureTarget.Texture2D, _batchTexture == 0 ? _textures.White : _batchTexture);
            _gl.DrawElements(PrimitiveType.Triangles, (uint)ia.Length, DrawElementsType.UnsignedInt, null);
            DrawCalls++;
            _verts.Clear();
            _idx.Clear();
            _flushTicks += System.Diagnostics.Stopwatch.GetTimestamp() - tf0;
        }

        public void Dispose()
        {
            _program.Dispose();
            foreach (var p in _customPrograms.Values) p.Dispose();
            _gl.DeleteVertexArray(_vao);
            _gl.DeleteBuffer(_vbo);
            _gl.DeleteBuffer(_ebo);
        }
    }
}
