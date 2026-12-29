// Hand translation of Assets/_Graphics/Materials/Graphs/BlackHoleLensLite.shader ("CosmicShore/BlackHoleLensLite"):
// the Stoat's black hole as the player sees it (Docs/BLACK_HOLE.md 5.5). One quad per hole, placed in the vertex
// stage: sized to the lens's reach on screen at the hole's depth, or full screen while the camera is inside the reach.
// Drawn: the bend of the scene behind the hole (the Einstein bend of the view ray, read from the opaque copy), the
// shadow (kShadow x r_s, one-pixel soft edge, the owner's tint), the photon ring, a white hole's core, the near fade,
// and the depth rules (what is in front of a hole is neither bent nor shadowed; a bent ray never lands on the
// foreground). The copies are the renderer's (SceneRenderer.CopySceneForTransparents): full resolution.
// The bank is global (BlackHoleLensLite.DrawHoles); the Properties block declares only _BHLiteIndex.
uniform vec4 _BHLiteHole[4];   // xyz world centre, w eased horizon r_s
uniform vec4 _BHLiteKind[4];   // x kind (1 black, 2 white), y lens strength
uniform vec4 _BHLiteTint[4];   // rgb the owner's domain colour, a how far
uniform vec4 _BHLiteLook;      // x kShadow, y kCore, z photon ring glow, w ring width (x shadow)
uniform vec4 _BHLiteLook2;     // x lens fade start, y white core brightness, z white core sky mix, w reach (x r_s)
uniform vec4 _BHLiteLook3;     // x near fade start, y near fade end, z Einstein cap, w hole count
uniform vec4 _BHLiteRingColour;
uniform vec4 _BHLiteCoreColour;
uniform sampler2D _CameraOpaqueTexture;
uniform sampler2D _CameraDepthTexture;
#ifdef SG_FRAGMENT
in vec3 vBHRay;
#else
out vec3 vBHRay;
#endif
float bhLensCosReach(float reachWorld, float D) {
  float x = 0.5 * reachWorld / max(D, 1e-4);
  return (1.0 - x * x) / (1.0 + x * x);
}
// @vertex
void sg_vertex(out vec3 p, out vec3 n, out vec3 t) {
  int k = int(_BHLiteIndex);
  vec4 hole = _BHLiteHole[k];
  vec3 toHole = hole.xyz - sg_CamPos;
  float D = max(length(toHole), 1e-4);
  vec3 forward = normalize(sg_CamDir);
  float depth = dot(toHole, forward);
  float reachWorld = _BHLiteLook2.w * hole.w;
  float nearClip = sg_ProjectionParams.y;
  float invPx = 1.0 / sg_Proj[0][0];
  float invPy = 1.0 / sg_Proj[1][1];
  vec4 holeCS = sg_ViewProj * vec4(hole.xyz, 1.0);
  vec2 corner = sg_PosOS.xy;
  vec2 ndc;
  vec4 positionCS;
  bool inFront = depth > 2.0 * nearClip;
  float cosR = bhLensCosReach(reachWorld, D);
  if (D < reachWorld || !inFront) {
    float diag = sqrt(invPx * invPx + invPy * invPy);
    float cosEdge = inversesqrt(1.0 + diag * diag);
    float offAngle = acos(clamp(depth / D, -1.0, 1.0));
    float visible = D < reachWorld ? 1.0 : step(offAngle, acos(clamp(cosR, -1.0, 1.0)) + acos(cosEdge));
    ndc = corner;
    float z = inFront ? holeCS.z / holeCS.w : -0.999;
    positionCS = vec4(ndc * visible, z, 1.0);
  } else {
    float tanR = sqrt(max(0.0, 1.0 - cosR * cosR)) / max(cosR, 0.2);
    float stretch = (D * D) / max(depth * depth, 1e-4);
    vec2 half_ = tanR * min(stretch, 4.0) * 1.25 / abs(vec2(invPx, invPy));
    vec2 centre = holeCS.xy / holeCS.w;
    ndc = centre + corner * half_;
    positionCS = vec4(ndc * holeCS.w, holeCS.z, holeCS.w);
  }
  // the pipeline wants an object-space position: carry the clip corner back (EchoSightHalo's round trip)
  vec4 ws = inverse(sg_ViewProj) * positionCS;
  p = (sg_WorldToObject * vec4(ws.xyz / ws.w, 1.0)).xyz;
  n = sg_NrmOS; t = sg_TanOS.xyz;
  vec3 rayVS = vec3(ndc.x * invPx, ndc.y * invPy, -1.0);
  vBHRay = mat3(sg_InvView) * rayVS;
}
// @fragment
vec2 bhMirroredScreen(vec3 dirWS) {
  vec4 clip = sg_ViewProj * vec4(sg_CamPos + dirWS, 1.0);
  clip.w = max(clip.w, 0.05);
  vec2 uv = clip.xy / clip.w * 0.5 + 0.5;
  return 1.0 - abs(1.0 - 2.0 * fract(uv * 0.5));
}
float bhEyeDepthAt(vec2 uv) {
  float d = texture(_CameraDepthTexture, uv).r * 2.0 - 1.0;
  float n = sg_ProjectionParams.y, f = sg_ProjectionParams.z;
  return 2.0 * n * f / max(f + n - d * (f - n), 1e-6);
}
SgSurface sg_surface() {
  SgSurface s = sg_defaultSurface();
  vec3 v = normalize(vBHRay);
  vec3 bent = v;
  vec3 forward = normalize(sg_CamDir);
  vec2 uv0 = bhMirroredScreen(v);
  float eye = bhEyeDepthAt(uv0);
  float frontLimit = 1e9;
  float pxPerRad = sg_ScreenParams.y * 0.5 * abs(sg_Proj[1][1]);
  float bend = 0.0, shadow = 0.0, core = 0.0, coreGlow = 0.0;
  vec3 glow = vec3(0.0), shadowColour = vec3(0.0), coreColour = _BHLiteCoreColour.rgb;
  int count = int(_BHLiteLook3.w);
  // One quad owns each pixel where lenses overlap: the nearest quad whose hole reaches it (the others discard).
  int owner = -1;
  float ownerDepth = 1e9;
  for (int k = 0; k < 4; k++) {
    if (k >= count) break;
    vec4 hole = _BHLiteHole[k];
    vec3 toHole = hole.xyz - sg_CamPos;
    float D = max(length(toHole), 1e-4);
    vec3 u = toHole / D;
    float rs = hole.w;
    float cosT = clamp(dot(v, u), -1.0, 1.0);
    float reachWorld = _BHLiteLook2.w * rs;
    float cosR = bhLensCosReach(reachWorld, D);
    if (cosT <= cosR) continue;
    float th = acos(cosT);
    float R = acos(clamp(cosR, -1.0, 1.0));
    float fade = 1.0 - smoothstep(_BHLiteLook2.x * R, R, th);
    bool black = _BHLiteKind[k].x < 1.5;
    float size = black ? _BHLiteLook.x : _BHLiteLook.y;
    float sh = asin(min(0.999, size * rs / D));
    float vis = smoothstep(_BHLiteLook3.x, _BHLiteLook3.y, D / max(size * rs, 1e-4));
    float holeDepth = dot(toHole, forward);
    float quadDepth = (D >= reachWorld && holeDepth > 2.0 * sg_ProjectionParams.y) ? holeDepth : 0.0;
    if (quadDepth < ownerDepth) { ownerDepth = quadDepth; owner = k; }
    float behind = 1.0;
    if (holeDepth > 0.0) {
      behind = smoothstep(0.0, reachWorld / 3.0, eye - holeDepth);
      vis *= clamp((eye - holeDepth) / max(rs, 1e-3) + 0.5, 0.0, 1.0);
      frontLimit = min(frontLimit, holeDepth);
    }
    float e = min(_BHLiteLook3.z, sqrt(2.0 * rs / D));
    float alpha = e * e * _BHLiteKind[k].y / max(max(th, sh), 1e-5) * fade * behind;
    vec3 t = u - bent * dot(u, bent);
    float tl = length(t);
    if (tl > 1e-5) bent = bent * cos(alpha) + (t / tl) * sin(alpha);
    bend += alpha;
    if (black) {
      float edge = clamp((sh - th) * pxPerRad + 0.5, 0.0, 1.0) * vis;
      if (edge > shadow) {
        shadow = edge;
        shadowColour = _BHLiteTint[k].rgb * clamp(_BHLiteTint[k].a, 0.0, 1.0);
      }
      float x = (th - sh * 1.03) / (max(_BHLiteLook.w, 0.005) * sh);
      glow += _BHLiteRingColour.rgb * _BHLiteLook.z * exp(-x * x) * vis;
    } else if (th < sh) {
      float c = th / sh;
      float g = _BHLiteLook2.y * (1.0 - c) * (1.0 - c) * vis;
      core = max(core, vis);
      if (g > coreGlow) {
        coreGlow = g;
        coreColour = mix(_BHLiteCoreColour.rgb, _BHLiteTint[k].rgb, clamp(_BHLiteTint[k].a, 0.0, 1.0));
      }
    }
  }
  float a = clamp(bend * pxPerRad * 0.7, 0.0, 1.0);
  a = max(a, max(shadow, core));
  a = max(a, clamp(dot(glow, vec3(0.3, 0.5, 0.2)) * 6.0, 0.0, 1.0));
  if (a - 0.004 < 0.0) discard;
  if (_BHLiteSolo < 0.5 && owner != int(_BHLiteIndex)) discard;
  vec2 uv = bhMirroredScreen(bent);
  if (bend > 0.0 && bhEyeDepthAt(uv) < frontLimit) {
    uv = bhMirroredScreen(normalize(v + bent));
    if (bhEyeDepthAt(uv) < frontLimit) uv = uv0;
  }
  vec3 col = texture(_CameraOpaqueTexture, uv).rgb;
  col = col * mix(1.0, _BHLiteLook2.z, core) + coreColour * coreGlow;
  col += glow;
  col = mix(col, shadowColour, shadow);
  s.BaseColor = col;
  s.Alpha = a;
  return s;
}
