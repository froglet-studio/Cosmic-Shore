// Hand translation of Assets/_Graphics/Materials/Graphs/PrismCollisionBurst.shader ("CosmicShore/PrismCollisionBurst"):
// the prism's destruction (the fragment cut), steal (the roll) and consumption (the suction). Every pose and every
// clip is the game's own PrismCollisionBurst.hlsl, included below and put into GLSL as the engine loads it
// (HandShaders.ExpandIncludes), so a change to the game's maths reaches Amoebius with no new translation. This
// file is the .shader's plumbing: BurstVert, BurstClip and the Unlit pass's BurstFrag, line for line.
//
// The game's materials compile ONE kind each (_BURST_FRAGMENT, _BURST_ROLL, _BURST_SUCTION); this is the lab's
// every-kind program, which branches on the stamped kind and so draws each kind exactly as its own variant does.
// The per-instance stamps (_SliceTiming, _SliceDrift, ...) are the render entity's overrides, bound per draw.
// @include "PrismCollisionBurst.hlsl"

// The platform clock every prism stamp is written against (PrismClock.cs). NEVER _Time.
uniform float _PrismClock;
// The soliton disk's shape (turns, stretch, flatten, band): BlackHoleWarp's per-frame global (Docs/BLACK_HOLE.md 5.6).
uniform vec4 _PrismAccretionShape;
// The occlusion corridor's globals (Docs/PRISM_ANIMATION.md section 4.7), obeyed through the DEBRIS entry point.
uniform vec4 _PrismOcclusionTarget;
uniform vec4 _PrismOcclusionParams;

#ifdef SG_FRAGMENT
in vec3 vBurstNoise;
flat in vec4 vBurstPhase;    // x progress, y curve, z kind, w piece
flat in vec4 vBurstInside;   // the colour the back faces wear
#else
out vec3 vBurstNoise;
flat out vec4 vBurstPhase;
flat out vec4 vBurstInside;
#endif

vec3 pcbToWorld(vec3 p) { return (sg_ObjectToWorld * vec4(p, 1.0)).xyz; }

void pcbFragment(PrismBurstFrame f, vec3 uOS, vec3 vOS, float age, vec4 timing, vec4 drift, out vec3 posWS, out vec3 nrmWS) {
  vec3 tri = sg_Uv2.xyz;
  vec3 centroidOS = sg_NrmOS * 0.5 + uOS * (tri.x - 0.5) + vOS * (tri.y - 0.5);
  PrismBurstFragmentShape shape;
  shape.burst = _FragmentMotion.x;
  shape.drift = _FragmentMotion.y;
  shape.lift = _FragmentMotion.z;
  shape.aim = _FragmentMotion.w;
  shape.sizeSpeed = _FragmentSize.x;
  shape.sizeSpin = _FragmentSize.y;
  shape.spinCap = _FragmentSize.z;
  shape.levelRef = _FragmentSize.w;
  shape.endSmall = _FragmentFade.x;
  shape.endBig = _FragmentFade.y;
  shape.shrink = _FragmentFade.z;
  shape.tau = _BurstShape.y;
  shape.speedGain = _FragmentFade.w;
  shape.speedRef = _FragmentNoise.w;
  shape.variety = _FragmentVariety;
  PrismBurstFragmentPose(f.rest, f.normal, pcbToWorld(centroidOS), f.faceCentre, length(f.triUV), centroidOS,
      tri.z, f.radius, age, timing.y, drift.w * age, drift.xyz, _ExplosionDials.x,
      vec4(_FragmentNoise.x, _FragmentNoise.y, timing.z, _FragmentNoise.z), shape, posWS, nrmWS);
}

void pcbSuction(PrismBurstFrame f, vec3 uOS, vec3 vOS, float age, vec4 timing, out vec3 posWS, out vec3 nrmWS) {
  vec3 tri = sg_Uv2.xyz;
  vec3 centroidOS = sg_NrmOS * 0.5 + uOS * (tri.x - 0.5) + vOS * (tri.y - 0.5);
  PrismBurstSuctionShape shape;
  shape.stagger = _SuctionMotion.x;
  shape.accel = _SuctionMotion.y;
  shape.lift = _SuctionMotion.z;
  shape.swirl = _SuctionMotion.w;
  shape.spin = _SuctionShape.x;
  shape.shrink = _SuctionShape.y;
  shape.faceLag = _SuctionShape.z;
  shape.sizeSpin = _FragmentSize.y;
  shape.spinCap = _FragmentSize.z;
  shape.levelRef = _FragmentSize.w;
  shape.variety = _FragmentVariety;
  // A black hole's meal is its accretion disk: the stamp carries the hole's spin axis x the rim radius.
  vec3 disk = _SlicePlane.yzw;
  float rim = length(disk);
  if (rim > 1e-4) {
    PrismBurstAccretionShape ring;
    ring.turns = _PrismAccretionShape.x;
    ring.stretch = _PrismAccretionShape.y;
    ring.flatten = _PrismAccretionShape.z;
    ring.band = _PrismAccretionShape.w;
    PrismBurstAccretionPose(f.rest, f.normal, pcbToWorld(centroidOS), f.centre, f.radius, age, timing.y,
        _SliceCentre.xyz, _SliceAxis.xyz, disk / rim, rim, _SliceAxis.w, timing.z, ring, posWS, nrmWS);
    return;
  }
  PrismBurstSuctionPose(f.rest, f.normal, pcbToWorld(centroidOS), f.centre, f.faceCentre, f.faceU, f.faceV,
      centroidOS, tri.z, f.radius, age, timing.y, _SliceCentre.xyz, _SliceAxis.xyz,
      vec4(_FragmentNoise.x, _FragmentNoise.y, timing.z, _SuctionShape.w), shape, posWS, nrmWS);
}
// @vertex
void sg_vertex(out vec3 p, out vec3 n, out vec3 t) {
  vec4 timing = _SliceTiming;
  vec4 drift = _SliceDrift;
  float curve = _SlicePlane.x;
  float age = max(_PrismClock - timing.x, 0.0);
  float kind = floor(timing.w + 0.5);
  // A roll leaves by being hidden behind its own prism; it only dissolves at the very end of its life.
  float progress = kind == PRISM_BURST_ROLL ? PrismBurstRollFade(age, timing.y) : PrismBurstProgress(age, timing.y, curve);

  // The vertex's frame, in WORLD space: rigid pieces stay rigid under the prism's non-uniform scale.
  mat3 model = mat3(sg_ObjectToWorld);
  vec3 uOS = sg_TanOS.xyz;
  vec3 vOS = cross(sg_NrmOS, uOS);
  PrismBurstFrame f;
  f.rest = pcbToWorld(sg_PosOS);
  f.normal = normalize(transpose(mat3(sg_WorldToObject)) * sg_NrmOS);
  f.centre = pcbToWorld(vec3(0.0));
  f.faceCentre = pcbToWorld(sg_NrmOS * 0.5);
  f.faceU = model * (uOS * 0.5);
  f.faceV = model * (vOS * 0.5);
  f.triUV = sg_Uv2.xy * 2.0 - vec2(1.0, 1.0);
  f.faceKey = sg_NrmOS * 3.7 + timing.z * 11.0;
  f.radius = length(model * vec3(0.5, 0.5, 0.5));
  vec3 halfX = model * vec3(0.5, 0.0, 0.0);
  vec3 halfY = model * vec3(0.0, 0.5, 0.0);
  vec3 halfZ = model * vec3(0.0, 0.0, 0.5);
  vec3 longAxis = halfX;
  if (dot(halfY, halfY) > dot(longAxis, longAxis)) longAxis = halfY;
  if (dot(halfZ, halfZ) > dot(longAxis, longAxis)) longAxis = halfZ;
  f.longAxis = longAxis;

  PrismBurstParams prm;
  prm.rings = _BurstPeel.x;
  prm.segments = _BurstPeel.y;
  prm.noise = _BurstPeel.z;
  prm.camera = _SliceAxis.xyz;
  prm.life = timing.y;
  prm.subdivision = _SliceAxis.w;
  prm.rollRadius = _BurstRoll.x;
  prm.rollGap = _BurstRoll.y;
  prm.age = age;
  prm.speed = drift.w;
  prm.seed = timing.z;
  prm.spread = _BurstShape.x;
  prm.tau = _BurstShape.y;
  prm.spin = _BurstShape.z;
  prm.bloomTurns = _BurstCurl.x;
  prm.unravelTurns = _BurstCurl.y;
  prm.strips = _BurstCurl.z;
  prm.cells = _BurstCurl.w;
  prm.progress = progress;

  vec3 posWS, nrmWS;
  float piece = 0.0;
  if (kind == PRISM_BURST_FRAGMENT) pcbFragment(f, uOS, vOS, age, timing, drift, posWS, nrmWS);
  else if (kind == PRISM_BURST_SUCTION) pcbSuction(f, uOS, vOS, age, timing, posWS, nrmWS);
  else if (kind == PRISM_BURST_ROLL) { PrismBurstRoll(f, prm, posWS, nrmWS); piece = PrismBurstHash(f.faceKey * 7.1 + prm.seed * 3.3); }
  else PrismBurstPose(timing.w, f, prm, posWS, nrmWS, piece);

  // The flight: the explosion's own, linear and undamped. A shed's and a suction's are zero.
  posWS += drift.xyz * age;

  vec3 scaledOS = model * sg_PosOS;
  vBurstNoise = scaledOS / max(_DissolveNoiseScale, 1e-3) + vec3(17.13, 31.71, 7.37) * timing.z;
  vBurstPhase = vec4(progress, curve, kind, piece);
  vBurstInside = _SlicePivot.w > 0.5 ? vec4(_SlicePivot.rgb, 1.0) : _BrightColor;

  // Back to the object space the pipeline expects; its normal matrix then gives nrmWS back exactly.
  p = (sg_WorldToObject * vec4(posWS, 1.0)).xyz;
  n = transpose(model) * nrmWS;
  t = sg_TanOS.xyz;
}
// @fragment
SgSurface sg_surface() {
  SgSurface s = sg_defaultSurface();
  // BurstClip: fragments and suctions leave by shrinking, every other kind erodes.
  float progress = vBurstPhase.x;
  float kind = vBurstPhase.z;
  if (kind != PRISM_BURST_FRAGMENT && kind != PRISM_BURST_SUCTION) {
    bool whole = kind == PRISM_BURST_GLITTER || kind == PRISM_BURST_FLAKE;
    float grain = whole ? 0.0 : _BurstShape.w;
    float value = PrismBurstDissolveValue(vBurstPhase.w, PrismBurstNoise(vBurstNoise), grain);
    if (PrismBurstClipped(value, progress)) discard;
  }
  float corridorAlpha, corridorThreshold;
  PrismOcclusionFadeDebris_float(sg_PosWS, _PrismOcclusionTarget.xyz, _PrismOcclusionParams.xyz, 1.0, corridorAlpha, corridorThreshold);
  if (corridorAlpha - corridorThreshold < 0.0) discard;

  // BurstFrag: the domain base brightening to the rim at grazing angles; the inside colour on the back faces.
  vec3 V = normalize(sg_CamPos - sg_PosWS);
  bool front = sg_FrontFace;
  vec3 N = normalize(front ? sg_NrmWS : -sg_NrmWS);
  float fres = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), _FresnelPower);
  vec3 color = mix(_DarkColor.rgb, _BrightColor.rgb, fres);
  if (!front) color = mix(color, vBurstInside.rgb * _InnerGlow, 0.6);
  s.BaseColor = color;
  s.Alpha = 1.0;
  return s;
}
