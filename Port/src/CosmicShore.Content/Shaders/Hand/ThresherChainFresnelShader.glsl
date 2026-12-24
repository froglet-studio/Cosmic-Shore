// Hand translation of Assets/_Graphics/Materials/Shaders/ThresherChainFresnelShader.shader ("CosmicShore/ThresherChainFresnel"):
// the Thresher's chain, a flat ribbon shaded as if it were a tube: uv.y runs across the ribbon, and the fresnel of a
// round cross-section at that point mixes the body colour toward the rim colour. Unlit, Cull Off.
// @vertex
void sg_vertex(out vec3 p, out vec3 n, out vec3 t) { p = sg_PosOS; n = sg_NrmOS; t = sg_TanOS.xyz; }
// @fragment
SgSurface sg_surface() {
  SgSurface s = sg_defaultSurface();
  float x = clamp(abs(sg_Uv0.y * 2.0 - 1.0), 0.0, 1.0);
  float nDotV = sqrt(clamp(1.0 - x * x, 0.0, 1.0));
  float rim = pow(1.0 - nDotV, max(_FresnelPower, 0.01));
  s.BaseColor = mix(_DarkColor.rgb, _BrightColor.rgb, rim);
  s.Alpha = 1.0;
  return s;
}
