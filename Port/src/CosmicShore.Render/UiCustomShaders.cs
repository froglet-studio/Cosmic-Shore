using System.Collections.Generic;

namespace CosmicShore.Render
{
    /// <summary>
    /// Hand-written UI shaders a Graphic's material can name, translated to GLSL; every other
    /// Graphic draws with UI/Default. Each is the shader's fragment as a function of the mesh's
    /// uv0 (<c>vec4 uiShade(vec2 uv)</c>) plus the material properties it reads, bound per draw
    /// in the GPU's colour space. Every fragment also sees what a uGUI shader reads: the vertex
    /// colour (<c>vColor</c>, the material's <c>_Color</c> not yet applied), <c>_Time</c>,
    /// <c>_MainTex</c> (the graphic's texture) and its <c>_MainTex_TexelSize</c>, the position in
    /// canvas units (<c>uiCanvasPos()</c>, the original's worldPosition) and uv1 (<c>vUv1</c>, for
    /// meshes such as KitRimMesh that write it). The HUD's team-volume gauge and the style-B menu's
    /// shaders (Assets/_Graphics/Materials/Shaders/UI), ArkPass (the Ark's room transition) among them,
    /// are here.
    /// </summary>
    public static class UiCustomShaders
    {
        public sealed class Def
        {
            public string Name;
            public string[] Floats = System.Array.Empty<string>(), Colors = System.Array.Empty<string>();
            /// <summary>Vector properties, bound as they are stored (never colour-converted).</summary>
            public string[] Vectors = System.Array.Empty<string>();
            /// <summary>Further 2D textures the shader samples (bound on units 1 and up), each to black when unset.</summary>
            public string[] Textures = System.Array.Empty<string>();
            public string Glsl;
            /// <summary>The mesh's uv1 is read (<c>vUv1</c>).</summary>
            public bool UsesUv1;
            /// <summary>The original vertex stage's offset in canvas units at a time (null: none).</summary>
            public System.Func<CosmicShore.Engine.Material, float, System.Numerics.Vector2> VertexOffset;
        }

        // The shared tail of the style-B shaders: the vertex colour times the material's tint.
        const string Tinted = "vec4 uiTint(){ return vColor * _Color; }\n";

        public static readonly Dictionary<string, Def> ByName = new()
        {
            ["Custom/VolumeDisplayShader"] = new Def
            {
                // VolumeDisplayShader.shader (Assets/_Graphics/Materials/Shaders/UI), translated: a ring in
                // the leading team's colour with inner and outer glow, inside it three 120-degree arcs
                // whose depth is each team's volume (VolumeUI sets _Radius1..3), with glowing edges
                // and dividers. The Image's sprite and colour are not read.
                Name = "Custom/VolumeDisplayShader",
                Floats = new[]
                {
                    "_Radius1", "_Radius2", "_Radius3", "_BorderThickness", "_GapThickness", "_DividerThickness",
                    "_OuterGlowIntensity", "_OuterGlowDistance", "_InnerGlowIntensity", "_InnerGlowDistance",
                    "_ArcGlowDistance", "_ArcGlowIntensity",
                },
                Colors = new[] { "_Color1", "_Color2", "_Color3" },
                Glsl = @"
uniform vec4 _Color1, _Color2, _Color3;
uniform float _Radius1, _Radius2, _Radius3, _BorderThickness, _GapThickness, _DividerThickness;
uniform float _OuterGlowIntensity, _OuterGlowDistance, _InnerGlowIntensity, _InnerGlowDistance, _ArcGlowDistance, _ArcGlowIntensity;
float vdGlow(float d, float maxD){ return max(0.0, 1.0 - d / maxD); }
float vdRemap(float v, float g){ return v * (1.0 - 2.0 * g) + 0.7 * g; }
vec4 uiShade(vec2 uv){
  float r1 = vdRemap(_Radius1, _ArcGlowDistance), r2 = vdRemap(_Radius2, _ArcGlowDistance), r3 = vdRemap(_Radius3, _ArcGlowDistance);
  float scaleFactor = 1.0 / (1.0 + _OuterGlowDistance);
  vec2 c = vec2(1.0 - uv.x, uv.y) * 2.0 - 1.0;
  float angle = atan(c.y, c.x);
  if (angle < 0.0) angle += 6.28318530718;
  float dist = length(c);
  vec4 dominant = r1 >= r2 && r1 >= r3 ? _Color1 : r2 >= r1 && r2 >= r3 ? _Color2 : _Color3;
  float borderStart = scaleFactor - _BorderThickness, borderEnd = scaleFactor;
  if (dist > borderStart && dist <= borderEnd) return dominant;
  if (dist > borderEnd && dist <= borderEnd + _OuterGlowDistance * scaleFactor)
    return dominant * _OuterGlowIntensity * vdGlow(dist - borderEnd, _OuterGlowDistance);
  if (dist > borderStart - _InnerGlowDistance * scaleFactor && dist <= borderStart)
    return dominant * _InnerGlowIntensity * vdGlow(borderStart - dist, _InnerGlowDistance);
  if (dist > borderStart - _GapThickness * scaleFactor && dist <= borderStart) return vec4(0.0);
  float maxDist = borderStart - _GapThickness * scaleFactor;
  float inner = maxDist - _GapThickness * scaleFactor;
  const float third = 2.09439510239, twoThirds = 4.18879020478;
  float toDivider, toInner;
  vec4 segment;
  if (angle < third && dist <= inner && dist > maxDist - r1) { toDivider = min(angle, third - angle); toInner = dist - (maxDist - r1); segment = _Color1; }
  else if (angle < twoThirds && angle > third && dist <= inner && dist > maxDist - r2) { toDivider = min(angle - third, twoThirds - angle); toInner = dist - (maxDist - r2); segment = _Color2; }
  else if (angle > twoThirds && dist <= inner && dist > maxDist - r3) { toDivider = min(angle - twoThirds, 6.28318530718 - angle); toInner = dist - (maxDist - r3); segment = _Color3; }
  else return vec4(0.0);
  toDivider *= dist;
  float strength = max(max(_ArcGlowIntensity * vdGlow(maxDist - dist, _ArcGlowDistance), vdGlow(toInner, _ArcGlowDistance)),
                       vdGlow(toDivider, _DividerThickness / 2.0));
  return mix(segment, vec4(0.0), strength);
}
",
            },

            ["CosmicShore/UI/SeaLines"] = new Def
            {
                // SeaLines.shader + UISeaLines.cginc: thin wave lines in three depth layers sliding sideways
                // over a top-to-bottom wash, faded at the window's top and bottom. Canvas-space position.
                Name = "CosmicShore/UI/SeaLines",
                Floats = new[]
                {
                    "_Spacing", "_Loop", "_Amplitude", "_FarAlpha", "_FarWidth", "_FarSeconds", "_MidAlpha", "_MidWidth",
                    "_MidSeconds", "_NearAlpha", "_NearWidth", "_NearSeconds", "_FadeTop", "_FadeBottom",
                },
                Colors = new[] { "_LineColor", "_LineColorMid", "_LineColorEnd", "_WashTop", "_WashBottom", "_GlowColor" },
                Glsl = Tinted + @"
uniform vec4 _LineColor, _LineColorMid, _LineColorEnd, _WashTop, _WashBottom, _GlowColor;
uniform float _Spacing, _Loop, _Amplitude, _FarAlpha, _FarWidth, _FarSeconds, _MidAlpha, _MidWidth, _MidSeconds;
uniform float _NearAlpha, _NearWidth, _NearSeconds, _FadeTop, _FadeBottom;
const float SEA_TAU = 6.2831853;
float seaMod3(float x){ return x - 3.0 * floor(x / 3.0); }
float seaLine(vec2 p, float i, float spacing, float loop, float amplitude, float shift, float width){
  float k1 = SEA_TAU / loop, k2 = 3.0 * k1;
  float a1 = amplitude * (1.0 + 0.45 * seaMod3(i * 7.0));
  float a2 = amplitude * (0.45 + 0.22 * seaMod3(i * 5.0));
  float x = p.x + shift;
  float y = i * spacing + a1 * sin(k1 * x + i * 0.9) + a2 * sin(k2 * x + i * 1.7);
  float slope = a1 * k1 * cos(k1 * x + i * 0.9) + a2 * k2 * cos(k2 * x + i * 1.7);
  float d = abs(p.y - y) / sqrt(1.0 + slope * slope);
  return 1.0 - smoothstep(0.0, width, d);
}
float seaShift(float t, float seconds, float loop){ return seconds > 0.0 ? loop * fract(t / seconds) : 0.0; }
float seaLines(vec2 p, float t, float spacing, float loop, float amplitude, vec3 alphas, vec3 widths, vec3 seconds){
  float shiftFar = seaShift(t, seconds.x, loop), shiftMid = seaShift(t, seconds.y, loop), shiftNear = seaShift(t, seconds.z, loop);
  float nearest = floor(p.y / spacing + 0.5);
  float sum = 0.0;
  for (int k = -1; k <= 1; k++) {
    float i = nearest + float(k);
    float layer = seaMod3(i);
    float shift = layer < 0.5 ? shiftFar : (layer < 1.5 ? shiftMid : shiftNear);
    float width = layer < 0.5 ? widths.x : (layer < 1.5 ? widths.y : widths.z);
    float alpha = layer < 0.5 ? alphas.x : (layer < 1.5 ? alphas.y : alphas.z);
    sum += seaLine(p, i, spacing, loop, amplitude, shift, width) * alpha;
  }
  return clamp(sum, 0.0, 1.0);
}
float seaEdgeFade(float v, float fadeIn, float fadeOut){ return smoothstep(0.0, fadeIn, v) * (1.0 - smoothstep(1.0 - fadeOut, 1.0, v)); }
vec3 seaLineColour(float u, vec3 left, vec3 mid, vec3 right){ return u < 0.5 ? mix(left, mid, u * 2.0) : mix(mid, right, u * 2.0 - 1.0); }
vec4 seaWash(vec2 uv, vec4 top, vec4 bottom, vec4 glow){
  float t = smoothstep(0.0, 1.0, uv.y);
  vec4 w = vec4(mix(bottom.rgb, top.rgb, t), mix(bottom.a, top.a, t));
  vec2 d = (uv - vec2(0.5, 0.72)) * vec2(1.4, 1.8);
  float g = (1.0 - smoothstep(0.0, 1.0, length(d))) * glow.a;
  float a = w.a + g * (1.0 - w.a);
  vec3 rgb = (w.rgb * w.a * (1.0 - g) + glow.rgb * g) / max(a, 0.0001);
  return vec4(rgb, a);
}
vec4 seaOver(vec3 lineColour, float lineAlpha, vec4 wash){
  float a = lineAlpha + wash.a * (1.0 - lineAlpha);
  vec3 rgb = (lineColour * lineAlpha + wash.rgb * wash.a * (1.0 - lineAlpha)) / max(a, 0.0001);
  return vec4(rgb, a);
}
vec4 uiShade(vec2 uv){
  vec4 tint = uiTint();
  if (tint.a < 0.004) return vec4(0.0);
  vec4 wash = seaWash(uv, _WashTop, _WashBottom, _GlowColor);
  float fade = seaEdgeFade(uv.y, _FadeBottom, _FadeTop);
  float a = fade > 0.0
    ? seaLines(uiCanvasPos(), _Time.y, _Spacing, _Loop, _Amplitude, vec3(_FarAlpha, _MidAlpha, _NearAlpha),
               vec3(_FarWidth, _MidWidth, _NearWidth), vec3(_FarSeconds, _MidSeconds, _NearSeconds)) * fade
    : 0.0;
  vec3 lineColour = seaLineColour(uv.x, _LineColor.rgb, _LineColorMid.rgb, _LineColorEnd.rgb);
  vec4 c = seaOver(lineColour, a, wash);
  return vec4(c.rgb * tint.rgb, c.a * tint.a);
}
",
            },

            ["CosmicShore/UI/CardDrift"] = new Def
            {
                // CardDrift.shader + UICardDrift.cginc: the card picture drifts on a slow Lissajous path in canvas
                // units (the vertex stage, applied here on the CPU), clipped where it lands; the texel is UI/Default's.
                Name = "CosmicShore/UI/CardDrift",
                Glsl = Tinted + @"
vec4 uiShade(vec2 uv){ vec4 t = texture(_MainTex, uv); t.rgb = COSMIC_GRADE_UI(t.rgb); return t * uiTint(); }
",
                VertexOffset = (m, t) =>
                {
                    float seconds = m.GetFloat("_Seconds");
                    if (seconds <= 0f) return System.Numerics.Vector2.Zero;
                    const float tau = 6.2831853f;
                    static float Frac(float x) => x - System.MathF.Floor(x);
                    float phase = tau * Frac(t / seconds);
                    float slow = tau * Frac(t / (seconds * 1.37f));
                    return new System.Numerics.Vector2(System.MathF.Sin(phase) * m.GetFloat("_DriftX"), System.MathF.Sin(slow + 1.3f) * m.GetFloat("_DriftY"));
                },
            },

            ["CosmicShore/UI/ArkPass"] = new Def
            {
                // ArkPass.shader: the Ark's room transition. _Mode 0 shows the room left (_MainTex), 1 dissolves
                // to the room reached (_ToTex), 2 passes through by _Style: the membrane, the ripple from the tab
                // pressed (_Origin) or the caustic veil. Clip rect and alpha clip are uGUI's, done by the renderer.
                Name = "CosmicShore/UI/ArkPass",
                Floats = new[] { "_Pass", "_Mode", "_Dir", "_Clock", "_Aspect", "_FromOn", "_ToOn", "_Style",
                                 "_Width", "_Lens", "_Sheen", "_Crest", "_Split", "_Push", "_Drift", "_Dip", "_Caustics" },
                Vectors = new[] { "_Origin" },
                Textures = new[] { "_ToTex" },
                Glsl = Tinted + @"
uniform sampler2D _ToTex;
uniform vec4 _Origin;
uniform float _Pass, _Mode, _Dir, _Clock, _Aspect, _FromOn, _ToOn, _Style;
uniform float _Width, _Lens, _Sheen, _Crest, _Split, _Push, _Drift, _Dip, _Caustics;
const float ARK_PI = 3.14159265;
vec3 arkFrom(vec2 uv){ return texture(_MainTex, clamp(uv, 0.0, 1.0)).rgb * _FromOn; }
vec3 arkTo(vec2 uv){ return texture(_ToTex, clamp(uv, 0.0, 1.0)).rgb * _ToOn; }
float arkLuma(vec3 c){ return dot(c, vec3(0.299, 0.587, 0.114)); }
float arkCaustic(vec2 q, float t){
  float v = sin(q.x * 3.1 + t) + sin(q.y * 3.7 - t * 1.3) + sin((q.x + q.y) * 2.3 + t * 0.7) + sin(length(q - 1.0) * 4.0 - t);
  return pow(clamp(0.5 + 0.125 * v, 0.0, 1.0), 4.0);
}
vec3 arkHyperSeaPass(vec2 uv, float p, float t){
  float s = _Dir >= 0.0 ? 1.0 : -1.0;
  float x = s > 0.0 ? 1.0 - uv.x : uv.x;
  float yc = uv.y * 2.0 - 1.0;
  float bow = 0.14 * yc * yc;
  float wob = 0.022 * sin(uv.y * 8.0 + t * 2.6) + 0.012 * sin(uv.y * 21.0 - t * 4.3);
  float front = mix(-0.3, 1.3, p);
  float d = x - (front - bow + wob);
  float band = exp(-d * d / (_Width * _Width));
  float edge = exp(-d * d / (0.035 * 0.035));
  vec2 c = uv - 0.5;
  vec2 uo = 0.5 + c / (1.0 + _Push * p) + vec2(s * _Drift * p, 0.0);
  vec2 un = 0.5 + c / (1.0 + _Push * (1.0 - p)) - vec2(s * _Drift * (1.0 - p), 0.0);
  float lens = -d * band * _Lens;
  float rip = sin(d * 48.0 - t * 7.0 + uv.y * 6.0) * band;
  vec2 off = vec2(s * (lens + rip * 0.006), rip * 0.004 + 0.012 * band * yc);
  vec2 ds = vec2(s * (0.004 + 0.006 * abs(rip)) * band, 0.003 * rip) * _Split;
  vec3 o = vec3(arkFrom(uo + off + ds).r, arkFrom(uo + off).g, arkFrom(uo + off - ds).b);
  vec3 n = vec3(arkTo(un - off + ds).r, arkTo(un - off).g, arkTo(un - off - ds).b);
  float m = smoothstep(-0.03, 0.03, d);
  vec3 col = mix(n, o, m);
  float lum = arkLuma(col);
  col += (col * 0.8 + lum * 0.5) * band * _Sheen + (col + lum) * edge * _Crest;
  float behind = (1.0 - m) * exp(min(d, 0.0) * 5.0);
  col += col * arkCaustic(vec2(uv.x * _Aspect, uv.y) * 5.0, t * 1.4) * behind * _Caustics;
  col *= 1.0 - _Dip * sin(ARK_PI * p);
  return col;
}
vec3 arkRipple(vec2 uv, float p, float t){
  vec2 o = _Origin.xy;
  vec2 q = (uv - o) * vec2(_Aspect, 1.0);
  float r = length(q);
  vec2 dirv = r > 0.0 ? q / r : vec2(0.0);
  float d = r - p * 2.2;
  float band = exp(-d * d / (0.09 * 0.09));
  float edge = exp(-d * d / (0.025 * 0.025));
  float wave = sin(d * 55.0 - t * 8.0) * band;
  float trail = sin(d * 26.0 - t * 5.0) * exp(min(d, 0.0) * 3.5) * (1.0 - p) * step(d, 0.0);
  vec2 toUv = dirv / vec2(_Aspect, 1.0);
  vec2 off = toUv * (-d * band * _Lens * 0.9 + wave * 0.012 + trail * 0.008);
  vec2 ds = toUv * 0.006 * band * _Split;
  vec3 a = vec3(arkFrom(uv + off + ds).r, arkFrom(uv + off).g, arkFrom(uv + off - ds).b);
  vec2 un = o + (uv - o) / (1.0 + 0.08 * (1.0 - p));
  vec3 n = vec3(arkTo(un + off + ds).r, arkTo(un + off).g, arkTo(un + off - ds).b);
  float m = smoothstep(-0.02, 0.02, d);
  vec3 col = mix(n, a, m);
  float l = arkLuma(col);
  col += (col * 0.7 + l * 0.5) * band * (_Sheen * 0.9) + (col + l) * edge * (_Crest * 0.9);
  return col * (1.0 - _Dip * 0.8 * sin(ARK_PI * p));
}
vec3 arkCausticVeil(vec2 uv, float p, float t){
  vec2 q = vec2(uv.x * _Aspect, uv.y) * 5.0;
  float cpat = arkCaustic(q, t * 1.1);
  float slow = 0.5 + 0.5 * sin(uv.x * 3.0 + uv.y * 2.0 + t * 0.6);
  float v = 1.0 - (0.8 * sqrt(cpat) + 0.2 * slow);
  float m = smoothstep(p * 1.2 - 0.12, p * 1.2, v);
  const float e = 0.01;
  vec2 g = vec2(arkCaustic(q + vec2(e, 0.0), t * 1.1) - cpat, arkCaustic(q + vec2(0.0, e), t * 1.1) - cpat) / e;
  float k = sin(ARK_PI * p);
  vec2 off = g * 0.0025 * k;
  vec3 a = arkFrom(uv + off);
  vec3 n = arkTo(uv - off * 1.5);
  vec3 col = mix(n, a, m);
  float h = (m - 0.5) * 3.0;
  float rim = exp(-h * h);
  float l = arkLuma(col);
  col += (col + l * 0.6) * rim * (_Crest * 1.15) * k;
  col += col * cpat * (_Caustics * 0.55) * k;
  return col * (1.0 - _Dip * 0.7 * k);
}
vec4 uiShade(vec2 uv){
  vec3 rgb;
  if (_Mode < 0.5) rgb = arkFrom(uv);
  else if (_Mode < 1.5) rgb = mix(arkFrom(uv), arkTo(uv), _Pass);
  else if (_Style < 0.5) rgb = arkHyperSeaPass(uv, _Pass, _Clock);
  else if (_Style < 1.5) rgb = arkRipple(uv, _Pass, _Clock);
  else rgb = arkCausticVeil(uv, _Pass, _Clock);
  return vec4(rgb, 1.0) * uiTint();
}
",
            },

            ["CosmicShore/UI/ElementRim"] = new Def
            {
                // ElementRim.shader + UIElementRim.cginc: a comet of an element's light running round a panel's
                // border (or the four elements blended, turning), breathing; the place on the rect is KitRimMesh's uv1.
                Name = "CosmicShore/UI/ElementRim",
                UsesUv1 = true,
                Floats = new[] { "_Omni", "_Speed", "_Tail", "_BaseLevel", "_Linear", "_Breathe", "_BreatheSeconds" },
                Colors = new[] { "_ElementColor", "_ChargeColor", "_MassColor", "_SpaceColor", "_TimeColor" },
                Glsl = Tinted + @"
uniform vec4 _ElementColor, _ChargeColor, _MassColor, _SpaceColor, _TimeColor;
uniform float _Omni, _Speed, _Tail, _BaseLevel, _Linear, _Breathe, _BreatheSeconds;
vec3 rimOmniColour(float a, vec3 charge, vec3 mass, vec3 space, vec3 time){
  float k = fract(a) * 4.0;
  float i = floor(k);
  vec3 c0 = i < 1.0 ? charge : (i < 2.0 ? mass : (i < 3.0 ? space : time));
  vec3 c1 = i < 1.0 ? mass : (i < 2.0 ? space : (i < 3.0 ? time : charge));
  return mix(c0, c1, smoothstep(0.0, 1.0, fract(k)));
}
vec4 elementRim(vec2 rect01, vec2 size, float t){
  vec2 d = (rect01 - 0.5) * size;
  float angle = _Linear > 0.5 ? rect01.x : atan(d.y, d.x) * 0.15915494 + 0.5;
  float head = fract(t * _Speed);
  float behind = fract(head - angle);
  float comet = 1.0 - smoothstep(0.0, _Tail, behind);
  comet *= comet;
  vec3 colour = _Omni > 0.5 ? rimOmniColour(angle + t * _Speed * 0.35, _ChargeColor.rgb, _MassColor.rgb, _SpaceColor.rgb, _TimeColor.rgb) : _ElementColor.rgb;
  float level = _BaseLevel + comet;
  vec3 rgb = colour * level + vec3(1.0) * (comet * comet * comet * 0.55);
  return vec4(rgb, clamp(level, 0.0, 1.0));
}
vec4 uiShade(vec2 uv){
  vec4 tint = uiTint();
  if (tint.a < 0.004) return vec4(0.0);
  vec4 tex = texture(_MainTex, uv);
  vec4 rim = elementRim(vUv1.xy, vUv1.zw, _Time.y);
  float breathe = 1.0 - _Breathe * (0.5 + 0.5 * sin(_Time.y * 6.2831853 / max(_BreatheSeconds, 0.01)));
  return vec4(rim.rgb * breathe * tint.rgb, tex.a * clamp(rim.a * mix(1.0, breathe, 0.6), 0.0, 1.0) * tint.a);
}
",
            },

            ["CosmicShore/UI/HullLit"] = new Def
            {
                // HullLit.shader + UIHullLit.cginc: a near-black hull render lifted toward a cool grey (gain, then
                // lift) with a thin edge drawn from the sprite's own alpha, `_RimWidth` texels in.
                Name = "CosmicShore/UI/HullLit",
                Floats = new[] { "_Gain", "_RimWidth", "_RimIntensity" },
                Colors = new[] { "_Lift", "_RimColor" },
                Glsl = Tinted + @"
uniform vec4 _Lift, _RimColor;
uniform float _Gain, _RimWidth, _RimIntensity;
vec4 uiShade(vec2 uv){
  vec4 tex = texture(_MainTex, uv);
  tex.rgb = COSMIC_GRADE_UI(tex.rgb);
  vec2 t = _MainTex_TexelSize.xy * _RimWidth;
  float aN = min(min(texture(_MainTex, uv + vec2(0.0, t.y)).a, texture(_MainTex, uv - vec2(0.0, t.y)).a),
                 min(texture(_MainTex, uv + vec2(t.x, 0.0)).a, texture(_MainTex, uv - vec2(t.x, 0.0)).a));
  vec3 body = clamp(tex.rgb * _Gain + _Lift.rgb, 0.0, 1.0);
  float rim = clamp(tex.a - aN, 0.0, 1.0);
  vec3 rgb = clamp(body + _RimColor.rgb * (rim * _RimIntensity), 0.0, 1.0);
  return vec4(rgb, tex.a) * uiTint();
}
",
            },

            ["CosmicShore/UI/SilhouetteHolo"] = new Def
            {
                // SilhouetteHolo.shader: the vessel silhouette HUD icon - the sprite tinted toward the domain accent,
                // a pulsing inner rim from the sprite's own alpha, and a scanline shimmer; graded like the art.
                Name = "CosmicShore/UI/SilhouetteHolo",
                Floats = new[] { "_BodyMix", "_RimWidth", "_RimIntensity", "_PulseSpeed", "_PulseAmount", "_ScanTiling", "_ScanSpeed", "_ScanIntensity" },
                Colors = new[] { "_DomainColor", "_RimColor" },
                Glsl = Tinted + @"
uniform vec4 _DomainColor, _RimColor;
uniform float _BodyMix, _RimWidth, _RimIntensity, _PulseSpeed, _PulseAmount, _ScanTiling, _ScanSpeed, _ScanIntensity;
vec4 uiShade(vec2 uv){
  vec4 tex = texture(_MainTex, uv);
  tex.rgb = COSMIC_GRADE_UI(tex.rgb);
  float a = tex.a;
  vec2 t = _MainTex_TexelSize.xy * _RimWidth;
  float aN = min(min(texture(_MainTex, uv + vec2(0.0, t.y)).a, texture(_MainTex, uv - vec2(0.0, t.y)).a),
                 min(texture(_MainTex, uv + vec2(t.x, 0.0)).a, texture(_MainTex, uv - vec2(t.x, 0.0)).a));
  float rim = clamp(a - aN, 0.0, 1.0);
  float pulse = 1.0 + _PulseAmount * sin(_Time.y * _PulseSpeed);
  float scan = _ScanIntensity * (0.5 + 0.5 * sin((uv.y * _ScanTiling + _Time.y * _ScanSpeed) * 6.2831853));
  vec3 body = tex.rgb * mix(vec3(1.0), _DomainColor.rgb, _BodyMix);
  body += body * scan;
  return vec4(body + _RimColor.rgb * (rim * _RimIntensity * pulse), a) * uiTint();
}
",
            },

            ["CosmicShore/UI/Presence"] = new Def
            {
                // Presence.shader + UIPresence.cginc: the presence orb - a glow, the party's inner ring, the dashed
                // orbit with a dot per friend online, and a flowing bond to each party member's seat.
                Name = "CosmicShore/UI/Presence",
                Floats = new[]
                {
                    "_GlowAlpha", "_InnerRadius", "_InnerAlpha", "_OuterRadius", "_OuterAlpha", "_RingWidth", "_Soft", "_Dashes",
                    "_SpinSeconds", "_Online", "_DotSize", "_MemberRadius", "_BondWidth", "_BondPeriod", "_BondSpeed",
                },
                Colors = new[] { "_SpaceColor", "_Bond0", "_Bond1", "_Bond2" },
                Vectors = new[] { "_BondAngles" },
                Glsl = Tinted + PresenceLibrary + @"
uniform vec4 _SpaceColor, _Bond0, _Bond1, _Bond2, _BondAngles;
uniform float _GlowAlpha, _InnerRadius, _InnerAlpha, _OuterRadius, _OuterAlpha, _RingWidth, _Soft, _Dashes, _SpinSeconds;
uniform float _Online, _DotSize, _MemberRadius, _BondWidth, _BondPeriod, _BondSpeed;
vec4 uiShade(vec2 uv){
  vec4 tint = uiTint();
  if (tint.a < 0.004) return vec4(0.0);
  vec2 p = (uv - 0.5) * 2.0;
  float d = length(p);
  float t = _Time.y;
  vec3 space = _SpaceColor.rgb;
  float glow = 1.0 - smoothstep(0.0, 1.0, d);
  glow = glow * glow * _GlowAlpha;
  float inner = presenceRing(d, _InnerRadius, _RingWidth, _Soft) * _InnerAlpha;
  float orbit = presenceOrbit(p, t, _OuterRadius, _RingWidth, _Soft, _Dashes, _SpinSeconds) * _OuterAlpha;
  float dots = presenceDots(p, t, _OuterRadius, _DotSize, _Soft, _Online, _SpinSeconds, 0.08);
  vec3 rgb = space * (glow + inner + orbit) + (space * 1.3 + vec3(0.25)) * dots;
  float coverage = glow + inner + orbit + dots;
  vec3 deg = _BondAngles.xyz * 0.01745329;
  vec4 b0 = presenceBondTo(p, t, vec2(cos(deg.x), sin(deg.x)) * _MemberRadius, _Bond0, _BondWidth, _Soft, _BondPeriod, _BondSpeed);
  vec4 b1 = presenceBondTo(p, t, vec2(cos(deg.y), sin(deg.y)) * _MemberRadius, _Bond1, _BondWidth, _Soft, _BondPeriod, _BondSpeed);
  vec4 b2 = presenceBondTo(p, t, vec2(cos(deg.z), sin(deg.z)) * _MemberRadius, _Bond2, _BondWidth, _Soft, _BondPeriod, _BondSpeed);
  rgb += (b0.rgb + b1.rgb + b2.rgb) * 1.5;
  coverage += b0.a + b1.a + b2.a;
  return vec4((rgb / max(coverage, 0.0001)) * tint.rgb, clamp(coverage, 0.0, 1.0) * tint.a);
}
",
            },

            ["CosmicShore/UI/Bond"] = new Def
            {
                // Bond.shader: one party bond as its own mesh - a soft core with bright dashes flowing outward;
                // uv1 holds the place along and across the line (xy) and the line's size in canvas units (zw).
                Name = "CosmicShore/UI/Bond",
                UsesUv1 = true,
                Floats = new[] { "_Width", "_Soft", "_Period", "_Speed" },
                Glsl = Tinted + PresenceLibrary + @"
uniform float _Width, _Soft, _Period, _Speed;
vec4 uiShade(vec2 uv){
  vec4 tint = uiTint();
  if (tint.a < 0.004) return vec4(0.0);
  float along = vUv1.x * vUv1.z;
  float across = abs(vUv1.y - 0.5) * vUv1.w;
  float b = presenceBond(across, along, _Time.y, _Width, _Soft, _Period, _Speed);
  return vec4(tint.rgb * (1.0 + b * 0.35), clamp(b, 0.0, 1.0) * tint.a);
}
",
            },
        };

        // UIPresence.cginc, shared by the orb and the bond.
        const string PresenceLibrary = @"
const float PRESENCE_TAU = 6.2831853;
float presenceTurns(vec2 p){ return fract(atan(p.y, p.x) * 0.15915494 + 1.0); }
float presenceRing(float d, float r, float w, float soft){ return 1.0 - smoothstep(w, w + soft, abs(d - r)); }
float presenceOrbit(vec2 p, float t, float r, float w, float soft, float dashes, float spinSeconds){
  float a = fract(presenceTurns(p) - (spinSeconds > 0.0 ? t / spinSeconds : 0.0));
  float dash = step(fract(a * dashes), 0.5);
  return presenceRing(length(p), r, w, soft) * dash;
}
float presenceDots(vec2 p, float t, float r, float size, float soft, float count, float spinSeconds, float start){
  float n = floor(count + 0.5);
  if (n < 1.0 || size <= 0.0) return 0.0;
  float spin = (spinSeconds > 0.0 ? t / spinSeconds : 0.0) + start;
  float k = floor(fract(presenceTurns(p) - spin) * n + 0.5);
  float ang = (k / n + spin) * PRESENCE_TAU;
  vec2 c = vec2(cos(ang), sin(ang)) * r;
  return 1.0 - smoothstep(size, size + soft, length(p - c));
}
vec2 presenceSegment(vec2 p, vec2 a, vec2 b){
  vec2 ab = b - a;
  float h = clamp(dot(p - a, ab) / max(dot(ab, ab), 0.000001), 0.0, 1.0);
  return vec2(length(p - a - ab * h), h);
}
float presenceBond(float across, float along, float t, float width, float soft, float period, float speed){
  float f = fract((along - t * speed) / max(period, 0.0001));
  float dash = period > 0.0 ? smoothstep(0.0, 0.2, f) * (1.0 - smoothstep(0.5, 0.7, f)) : 1.0;
  float core = 1.0 - smoothstep(width, width + soft, across);
  float glow = (1.0 - smoothstep(0.0, width * 4.0 + soft, across)) * 0.3;
  return core * (0.4 + 0.6 * dash) + glow * dash;
}
vec4 presenceBondTo(vec2 p, float t, vec2 member, vec4 colour, float width, float soft, float period, float speed){
  vec2 s = presenceSegment(p, vec2(0.0), member);
  float b = presenceBond(s.x, s.y * length(member), t, width, soft, period, speed) * colour.a;
  return vec4(colour.rgb * b, b);
}
";

        /// <summary>The fragment stage for <paramref name="def"/> over the uGUI vertex stage's outputs (RectMask2D clip kept).</summary>
        public static string Fragment(Def def) => "#version 330 core\n"
            + "in vec2 vUv; in vec4 vColor; in vec4 vClip; in vec2 vPos; in vec4 vSdf; in vec4 vOutline; flat in float vMode;\n"
            + "out vec4 frag;\n"
            + "uniform vec4 _Time; uniform vec4 _Color; uniform sampler2D _MainTex; uniform vec4 _MainTex_TexelSize; uniform vec4 uCanvas;\n"
            + ColorGradeGlsl.Source
            + "vec2 uiCanvasPos(){ return (vPos - uCanvas.xy) * uCanvas.zw; }\n"
            + "#define vUv1 vSdf\n"
            + def.Glsl
            + "void main(){\n"
            + "  if (vPos.x < vClip.x || vPos.y < vClip.y || vPos.x > vClip.z || vPos.y > vClip.w) discard;\n"
            + "  frag = uiShade(vUv);\n"
            + "}\n";
    }
}
