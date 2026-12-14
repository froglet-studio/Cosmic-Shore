// Hand translation of Assets/_Graphics/Materials/Shaders/ThresherBallFresnelShader.shader ("CosmicShore/ThresherBallFresnel"):
// the Thresher's ball, unlit, its body colour brightening to the rim colour at grazing angles. The DepthOnly pass
// writes the same depth the main pass does, so it needs no translation of its own.
// @vertex
void sg_vertex(out vec3 p, out vec3 n, out vec3 t) { p = sg_PosOS; n = sg_NrmOS; t = sg_TanOS.xyz; }
// @fragment
SgSurface sg_surface() {
  SgSurface s = sg_defaultSurface();
  vec3 n = normalize(sg_NrmWS);
  vec3 v = normalize(sg_CamPos - sg_PosWS);
  float rim = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), max(_FresnelPower, 0.01));
  s.BaseColor = mix(_DarkColor.rgb, _BrightColor.rgb, rim);
  s.Alpha = 1.0;
  return s;
}
