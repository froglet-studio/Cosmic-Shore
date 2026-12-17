// Hand translation of Assets/_Graphics/Materials/Shaders/OmniDepthPrismShader.shader ("Custom/OmniDepthPrismShader"):
// the omni crystal's plates as prisms that travel up and down their column (CrystalDepthPrisms drives _DepthState per
// plate through a property block, with _DepthDriven 1), pushed out along the normal by _Spread world units and coloured
// by OmniCrystalFresnel's dark-facing, bright-at-the-rim fresnel, lit by a Charge strike. The ARRIVING pass is drawn:
// undriven (every crystal at rest, the mesh as authored) that is the whole shader. Driven, the LEAVING pass (the
// complementary dither of the prism that fades out) is not drawn: hand translations are one pass.
uniform vec4 _DepthState[60];   // per plate: (arriving u, its fade, leaving u, strike)

vec3 odpDepthPrismPosition(vec3 vertex, vec3 normal, vec3 centre, float u) {
  vec3 dir = normalize(centre);
  float rr = length(centre);
  float k = mix(_Reach, 1.0, u);
  vec3 local = vertex - centre;
  local += dir * (dot(local, dir) - _TopHeight * _ThicknessInward) * (_Thickness - 1.0);
  vec3 fn = normalize(normal);
  local += fn * _FaceSplit * _SplitUnit * (1.0 - u);
  float ls = k * mix(_PlateScaleStart, 1.0, u);
  return dir * rr * k + local * ls;
}

vec4 odpState(float plateIndex) {
  int i = clamp(int(plateIndex + 0.5), 0, 59);
  return _DepthState[i];
}
// @vertex
void sg_vertex(out vec3 p, out vec3 n, out vec3 t) {
  vec3 pos = sg_PosOS;
  if (_DepthDriven > 0.5) pos = odpDepthPrismPosition(sg_PosOS, sg_NrmOS, sg_Uv2.xyz, odpState(sg_Uv2.w).x);
  vec3 objectScale = vec3(length(sg_ObjectToWorld[0].xyz), length(sg_ObjectToWorld[1].xyz), length(sg_ObjectToWorld[2].xyz));
  p = pos + normalize(sg_NrmOS) * (_Spread.xyz / objectScale);
  n = sg_NrmOS; t = sg_TanOS.xyz;
}
// @fragment
SgSurface sg_surface() {
  SgSurface s = sg_defaultSurface();
  vec4 st = odpState(sg_Uv2.w);
  float alpha = _DepthDriven > 0.5 ? st.y : 1.0;
  float strike = _DepthDriven > 0.5 ? max(st.w, 0.0) : 0.0;
  float noise = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
  float threshold = noise * 0.998 + 0.001;
  if (alpha * clamp(_Opacity, 0.0, 1.0) - threshold < 0.0) discard;
  vec3 viewDir = normalize(sg_CamPos - sg_PosWS);
  float fresnel = (1.0 + dot(viewDir, normalize(sg_NrmWS))) / 2.0;
  vec4 color = mix(_BrightColor, _DarkColor, fresnel);
  s.BaseColor = color.rgb + _StrikeColor.rgb * strike;
  s.Alpha = color.a;
  return s;
}
