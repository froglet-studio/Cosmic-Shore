// Hand translation of Assets/_Graphics/Materials/Graphs/BallTrail.shader ("CosmicShore/BallTrail"): the ball's
// trail ribbon, additive (Blend One One, ZWrite Off, Cull Off). The trail's age is 1 - vertex alpha and uv.y runs
// across it: a halo, a hot core narrowing toward the tail, three braided filaments spinning along it, and packets of
// light flowing down it, all fading toward the tail.
float btHash11(float p) {
  p = fract(p * 0.1031);
  p *= p + 33.33;
  p *= p + p;
  return fract(p);
}
float btValueNoise(float x) {
  float i = floor(x);
  float f = fract(x);
  float u = f * f * (3.0 - 2.0 * f);
  return mix(btHash11(i), btHash11(i + 1.0), u);
}
float btGauss(float x, float width) {
  float t = x / max(width, 1e-3);
  return exp(-t * t);
}
// @vertex
void sg_vertex(out vec3 p, out vec3 n, out vec3 t) { p = sg_PosOS; n = sg_NrmOS; t = sg_TanOS.xyz; }
// @fragment
SgSurface sg_surface() {
  SgSurface o = sg_defaultSurface();
  float age = clamp(1.0 - sg_Color.a, 0.0, 1.0);
  float s = clamp(sg_Uv0.y * 2.0 - 1.0, -1.0, 1.0);
  float t = sg_Time.x;
  float fade = pow(clamp(1.0 - age, 0.0, 1.0), max(_FadePower, 0.01));
  float head = exp(-age * age * 60.0);
  float halo = pow(clamp(1.0 - s * s, 0.0, 1.0), 2.0) * (0.55 + 0.45 * head);
  float core = btGauss(s, mix(_CoreWidth, _CoreWidth * 0.3, age));
  float spread = mix(0.18, 0.62, clamp(_Speed01, 0.0, 1.0)) * smoothstep(0.0, 0.45, age);
  float phase = age * _BraidTwists * 6.2831853 - t * _BraidSpin;
  float fw = mix(_BraidWidth, _BraidWidth * 1.8, age);
  float braid = 0.0;
  for (int i = 0; i < 3; i++) {
    float c = spread * sin(phase + float(i) * 2.0943951);
    float front = 0.55 + 0.45 * cos(phase + float(i) * 2.0943951);
    braid += btGauss(s - c, fw) * front;
  }
  float nz = btValueNoise(age * _PacketDensity - t * _PacketSpeed);
  float packets = 0.6 + 1.1 * nz * nz * nz;
  vec3 hue = _Color.rgb;
  vec3 hot = mix(hue, vec3(1.0), 0.8);
  vec3 rgb = hue * (halo * _HaloGain) + mix(hue, hot, 0.35) * (braid * _BraidGain * packets)
           + hot * (core * _CoreGain * (0.75 + 0.25 * packets));
  o.BaseColor = rgb * fade * max(_Intensity, 0.0);
  o.Alpha = 0.0;
  return o;
}
