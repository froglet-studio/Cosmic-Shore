// Hand translation of Assets/_Graphics/Materials/Graphs/StoatSwingReticle.shader ("CosmicShore/StoatSwingReticle"):
// the Stoat's swing reticle, thin faceted tubes and arrowheads built in world space each frame and drawn as one
// mesh (Blend One OneMinusSrcAlpha, ZWrite Off, Cull Back). The colour and the fade are the vertex colour; the
// facets are shaded so the tubes read as volumes, with _Glow of the colour left unlit on top.
// The shader lights the facets with the scene's main light and ambient (GetMainLight, SampleSH); this contract
// has neither, so a fixed key light and a flat ambient stand in.
// @vertex
void sg_vertex(out vec3 p, out vec3 n, out vec3 t) { p = sg_PosOS; n = sg_NrmOS; t = sg_TanOS.xyz; }
// @fragment
SgSurface sg_surface() {
  SgSurface s = sg_defaultSurface();
  vec3 n = normalize(sg_NrmWS);
  float lambert = clamp(dot(n, normalize(vec3(0.35, 0.8, -0.45))), 0.0, 1.0);
  vec3 lit = sg_Color.rgb * (0.35 + 0.9 * lambert);
  vec3 rgb = mix(lit, sg_Color.rgb, clamp(_Glow, 0.0, 1.0));
  float a = clamp(sg_Color.a, 0.0, 1.0);
  s.BaseColor = rgb * a;
  s.Alpha = a;
  return s;
}
