// Hand translation of Assets/_Graphics/Materials/Graphs/PilotSightMark.shader ("CosmicShore/PilotSightMark"): the
// pilot sight's mark, EchoSightHalo instanced. PilotSightMarks draws every mark in one Graphics.RenderMeshInstanced
// call with per-instance _MarkColor / _MarkRadius arrays; Amoebius draws each instance on its own with the arrays'
// element as the scalar (MaterialPropertyBlock.CopyInstance), which is what UNITY_ACCESS_INSTANCED_PROP reads.
// The two instanced properties are not in the Properties block, so they are declared here.
uniform vec4 _MarkColor;
uniform float _MarkRadius;
#ifdef SG_FRAGMENT
in vec2 vMarkDisc;
#else
out vec2 vMarkDisc;
#endif
// @vertex
void sg_vertex(out vec3 p, out vec3 n, out vec3 t) {
  vec2 corner = sg_PosOS.xy * 2.0;
  vec3 centreWS = (sg_ObjectToWorld * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
  vec4 centreCS = sg_ViewProj * vec4(centreWS, 1.0);
  float w = max(abs(centreCS.w), 1e-4);
  float worldNdc = _MarkRadius * sg_Proj[1][1] / w;
  float r = max(worldNdc, _MinScreenRadius);
  vec2 offset = vec2(r * (sg_ScreenParams.y / sg_ScreenParams.x), r);
  centreCS.xy += corner * offset * centreCS.w;
  vec4 ws = inverse(sg_ViewProj) * centreCS;
  p = (sg_WorldToObject * vec4(ws.xyz / ws.w, 1.0)).xyz;
  n = sg_NrmOS; t = sg_TanOS.xyz;
  vMarkDisc = corner;
}
// @fragment
SgSurface sg_surface() {
  SgSurface s = sg_defaultSurface();
  float d = clamp(length(vMarkDisc), 0.0, 1.0);
  float glow = pow(clamp(1.0 - d, 0.0, 1.0), max(_GlowFalloff, 0.01));
  float k = (d - _RingPos) / max(_RingWidth, 0.001);
  float ring = exp(-k * k);
  float amount = (glow + ring * _RingGain) * max(_MarkColor.a, 0.0);
  s.BaseColor = _MarkColor.rgb * amount;
  s.Alpha = 0.0;
  return s;
}
