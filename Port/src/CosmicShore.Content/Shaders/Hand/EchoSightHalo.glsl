// Hand translation of Assets/_Graphics/Materials/Graphs/EchoSightHalo.shader ("CosmicShore/EchoSightHalo"): a
// camera-facing halo around a sighted vessel, built in clip space from the object's centre (its world radius, but
// never smaller than _MinScreenRadius of the screen), additive and drawn over everything (ZTest Always). The
// pipeline wants an object-space position, so the clip-space corner is carried back through the inverse
// view-projection and the inverse model matrix; the round trip lands on the same clip position.
#ifdef SG_FRAGMENT
in vec2 vHaloDisc;
#else
out vec2 vHaloDisc;
#endif
// @vertex
void sg_vertex(out vec3 p, out vec3 n, out vec3 t) {
  vec2 corner = sg_PosOS.xy * 2.0;
  vec3 centreWS = (sg_ObjectToWorld * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
  vec4 centreCS = sg_ViewProj * vec4(centreWS, 1.0);
  float w = max(abs(centreCS.w), 1e-4);
  float worldNdc = _Radius * sg_Proj[1][1] / w;
  float r = max(worldNdc, _MinScreenRadius);
  vec2 offset = vec2(r * (sg_ScreenParams.y / sg_ScreenParams.x), r);
  centreCS.xy += corner * offset * centreCS.w;
  vec4 ws = inverse(sg_ViewProj) * centreCS;
  p = (sg_WorldToObject * vec4(ws.xyz / ws.w, 1.0)).xyz;
  n = sg_NrmOS; t = sg_TanOS.xyz;
  vHaloDisc = corner;
}
// @fragment
SgSurface sg_surface() {
  SgSurface s = sg_defaultSurface();
  float d = clamp(length(vHaloDisc), 0.0, 1.0);
  float glow = pow(clamp(1.0 - d, 0.0, 1.0), max(_GlowFalloff, 0.01));
  float k = (d - _RingPos) / max(_RingWidth, 0.001);
  float ring = exp(-k * k);
  float amount = (glow + ring * _RingGain) * max(_Intensity, 0.0);
  s.BaseColor = _HaloColor.rgb * amount;
  s.Alpha = 0.0;
  return s;
}
