// Hand translation of Assets/_Graphics/Materials/Graphs/SoftSpark.shader ("CosmicShore/SoftSpark"): an additive
// spark sprite (Blend One One, ZWrite Off, Cull Off), a soft glow and a whitened gaussian core across the quad's
// uv, tinted and weighted by the vertex colour.
// @vertex
void sg_vertex(out vec3 p, out vec3 n, out vec3 t) { p = sg_PosOS; n = sg_NrmOS; t = sg_TanOS.xyz; }
// @fragment
SgSurface sg_surface() {
  SgSurface s = sg_defaultSurface();
  vec2 uv = sg_Uv0.xy * 2.0 - 1.0;
  float d = clamp(length(uv), 0.0, 1.0);
  float glow = pow(clamp(1.0 - d, 0.0, 1.0), max(_Falloff, 0.01));
  float k = d / max(_CoreSize, 1e-3);
  float core = exp(-k * k);
  vec3 tint = sg_Color.rgb;
  s.BaseColor = (tint * glow + mix(tint, vec3(1.0), 0.8) * core) * sg_Color.a * max(_Intensity, 0.0);
  s.Alpha = 0.0;
  return s;
}
