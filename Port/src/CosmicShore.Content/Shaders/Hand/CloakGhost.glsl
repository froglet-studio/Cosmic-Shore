// Hand translation of Assets/_Graphics/Materials/Graphs/CloakGhost.shader ("CosmicShore/CloakGhost"): the Serpent's
// cloaked hull as its own pilot sees it. Additive (Blend One One, ZWrite Off, Cull Back, from the .shader): a rim
// whitening toward the silhouette, a faint fill, shimmer bands travelling nose to tail along the hull's forward axis
// in world units, and the flare the executor spikes at each material swap; everything times _Fade.
// @vertex
void sg_vertex(out vec3 p, out vec3 n, out vec3 t) { p = sg_PosOS; n = sg_NrmOS; t = sg_TanOS.xyz; }
// @fragment
SgSurface sg_surface() {
  SgSurface s = sg_defaultSurface();
  vec3 n = normalize(sg_NrmWS);
  vec3 v = normalize(sg_CamPos - sg_PosWS);
  float rim = pow(1.0 - clamp(abs(dot(n, v)), 0.0, 1.0), _RimPower);

  // Distance along the hull's own forward from its origin, in world units.
  vec3 originWS = (sg_ObjectToWorld * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
  vec3 forwardWS = normalize(mat3(sg_ObjectToWorld) * vec3(0.0, 0.0, 1.0));
  float along = dot(sg_PosWS - originWS, forwardWS);
  float spacing = max(_BandSpacing, 1e-3);
  float band = 0.5 + 0.5 * sin((along + sg_Time.x * _BandSpeed) / spacing * 6.2831853);
  float shimmer = mix(1.0 - _BandGain, 1.0, band);

  vec3 rimColour = mix(_GhostColor.rgb, vec3(1.0), _RimWhiten * rim);
  vec3 ghost = (rimColour * (rim * _RimGain) + _GhostColor.rgb * _Fill) * shimmer;
  vec3 flare = _GhostColor.rgb * _Flare * (0.3 + rim);
  s.BaseColor = (ghost + flare) * _Fade;
  s.Alpha = 1.0;
  return s;
}
