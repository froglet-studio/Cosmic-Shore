// BlackHoleLensLite.shader — the black hole as the player SEES it, at the Mobile look's price (Docs/BLACK_HOLE.md §5.5,
// HoleLook.LensLite, Yash 2026-12-13: "a real black hole look ... the background around the hole warped and bent").
//
// THE LOOK is the Vessel Studio's lens (Docs/Studios/StoatFlightStudio.html `lensMat`, BlackHoleLens.hlsl), the look the
// Stoat's first hole had (a19fcfb7dad): a black hole is invisible; what shows is its SHADOW (pure black at kShadow × r_s,
// 2.6, the photon-capture radius), a thin warm PHOTON RING hugging it, and everything BEHIND it bent toward it, so what
// sits straight behind becomes an Einstein ring. A white hole bends the same way and glows white-hot in its core.
//
// THE TRICKS that make it cheap (the studio pass costs a full-screen copy after transparents, the depth texture and
// ~420 instructions on every pixel of the screen):
//   1. ONE QUAD PER HOLE, sized in the vertex stage to the lens's angular reach on screen. Pixels outside every hole's
//      reach never run. Unity culls a quad whose reach sphere is off screen (RenderParams.worldBounds).
//   2. URP's OPAQUE COPY (_CameraOpaqueTexture, half resolution, bilinear) is the scene it bends: no extra copy pass. It is
//      switched on per camera only while a hole is in that camera's view (BlackHoleLensLite.ColorSupport).
//   3. IN FRONT IS NEVER BENT (Yash, 2026-12-19). The quad sits at the hole's centre depth with ZTest LEqual, so a
//      vessel or prism in front of the hole is drawn over the lens by the ordinary depth buffer. The DEPTH TEXTURE
//      (switched on per camera with the opaque copy) does the rest: the bend grows from zero at the hole's depth to
//      whole a third of the reach behind it, so a prism crossing the quad's plane shows no cut line; and a bent ray
//      that lands on something in front of the hole is drawn back (half the bend, then none), so no warped ghost of
//      a front prism appears. One depth read per lensed pixel, up to two more where a ray lands on the foreground.
//   4. ANALYTIC: the shadow, the Einstein bend θ_E² / θ and the photon ring are closed forms; no ray march.
//   5. SPACE-TIME WARP ON PASSING: inside a hole's lens reach the quad becomes full screen. The bend is worked out in
//      VIEW-RAY space (the ray is turned toward the hole by the bend angle), so it stays right when the hole is beside
//      or behind the camera: flying through a hole bends the whole view, and the shadow and ring give way (near fade)
//      before they could black the screen out.
//   6. A pixel whose bend is under a pixel blends back to what the camera drew, so the half-resolution copy never shows
//      a seam at the lens's edge.
//
// Per-hole numbers are WORLD terms (camera-independent), set once a frame as globals by BlackHoleLensLite.cs; every
// camera (game, Scene view) works its own angles out here. Each quad loops over every hole in the bank, so two
// overlapping lenses (the Stoat's twin holes) compute the same pixel the same way whichever quad draws it, and only one
// quad draws it: the nearest one whose hole reaches that pixel (the others discard it), so the blend lays it down once.
Shader "CosmicShore/BlackHoleLensLite"
{
    Properties
    {
        _BHLiteIndex ("Hole index in the bank (set per draw)", Float) = 0
        _BHLiteSolo ("This quad is the only one drawn for its camera (set per draw)", Float) = 0
    }

    SubShader
    {
        // Transparent-1: after URP's opaque copy, before every transparent, so a transparent behind the hole is drawn
        // over it (unbent) rather than lost.
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Transparent" "Queue" = "Transparent-1" "IgnoreProjector" = "True" }

        Pass
        {
            Name "BlackHoleLensLite"
            Tags { "LightMode" = "UniversalForward" }
            ZWrite Off
            ZTest LEqual
            Cull Off
            Blend SrcAlpha OneMinusSrcAlpha

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex BlackHoleLensLiteVert
            #pragma fragment BlackHoleLensLiteFrag

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"

            #define BH_LITE_MAX_HOLES 4

            CBUFFER_START(UnityPerMaterial)
                float _BHLiteIndex;
                float _BHLiteSolo;
            CBUFFER_END

            // The bank (globals, BlackHoleLensLite.Publish): the nearest BH_LITE_MAX_HOLES horizon holes.
            float4 _BHLiteHole[BH_LITE_MAX_HOLES];   // xyz world centre, w eased horizon r_s (× weight × amplitude)
            float4 _BHLiteKind[BH_LITE_MAX_HOLES];   // x kind (1 black, 2 white), y lens strength, z -, w -
            float4 _BHLiteTint[BH_LITE_MAX_HOLES];   // rgb the owner's domain colour, a how far (0 = black shadow)
            float4 _BHLiteLook;    // x kShadow, y kCore, z photon ring glow, w ring width (× shadow)
            float4 _BHLiteLook2;   // x lens fade start (× reach), y white core brightness, z white core sky mix, w reach (× r_s)
            float4 _BHLiteLook3;   // x near fade start, y near fade end (camera distance ÷ shadow radius), z Einstein cap (rad), w hole count
            float4 _BHLiteRingColour;   // the worn colour set's photon ring (BlackHoleGlow.RingColour, retraced)
            float4 _BHLiteCoreColour;   // the worn colour set's white core (BlackHoleGlow.WhiteCoreColour, retraced)

            struct Attributes
            {
                float4 positionOS : POSITION;   // a unit quad corner: xy in {-1, 1}
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 rayWS : TEXCOORD0;       // this pixel's view ray (world, unnormalised; linear across the quad)
            };

            // cos of the lens's angular reach R = 2·atan(x), x = ½·reach·r_s / D: exactly reach·r_s / D far away, π as D → 0.
            float LensCosReach(float reachWorld, float D)
            {
                float x = 0.5 * reachWorld / max(D, 1e-4);
                return (1.0 - x * x) / (1.0 + x * x);
            }

            Varyings BlackHoleLensLiteVert(Attributes input)
            {
                Varyings o = (Varyings)0;
                int k = (int)_BHLiteIndex;
                float4 hole = _BHLiteHole[k];
                float3 toHole = hole.xyz - _WorldSpaceCameraPos;
                float D = max(length(toHole), 1e-4);
                float3 forward = -UNITY_MATRIX_V[2].xyz;
                float depth = dot(toHole, forward);
                float reachWorld = _BHLiteLook2.w * hole.w;
                float nearClip = _ProjectionParams.y;
                float invPx = 1.0 / UNITY_MATRIX_P[0][0];   // tan(half fov x)
                float invPy = 1.0 / UNITY_MATRIX_P[1][1];   // tan(half fov y), signed as the projection flips y

                float4 holeCS = TransformWorldToHClip(hole.xyz);
                float2 ndc;
                float4 positionCS;
                bool inFront = depth > 2.0 * nearClip;
                if (D < reachWorld || !inFront)
                {
                    // the camera is inside the lens's reach (the space-time warp) or the hole is beside / behind it: full screen
                    float cosR = LensCosReach(reachWorld, D);
                    float diag = sqrt(invPx * invPx + invPy * invPy);
                    float cosEdge = rsqrt(1.0 + diag * diag);                     // cos of the screen corner's angle off axis
                    float cosOff = depth / D;                                     // cos of the hole's angle off axis
                    // reach R + the corner angle must cover the angle to the hole, else nothing on screen is bent
                    float offAngle = acos(clamp(cosOff, -1.0, 1.0));
                    float visible = D < reachWorld ? 1.0 : step(offAngle, acos(clamp(cosR, -1.0, 1.0)) + acos(cosEdge));
                    ndc = input.positionOS.xy;
                    float z = inFront ? holeCS.z / holeCS.w : UNITY_NEAR_CLIP_VALUE;
                    positionCS = float4(ndc * visible, z, 1.0);
                }
                else
                {
                    // a quad round the hole's centre, at its depth (the depth test keeps the foreground unbent), sized to
                    // the reach cone on screen: tan R × the off-axis stretch 1 / cos² of the hole's angle, with a margin
                    float cosR = LensCosReach(reachWorld, D);
                    float tanR = sqrt(max(0.0, 1.0 - cosR * cosR)) / max(cosR, 0.2);
                    float stretch = (D * D) / max(depth * depth, 1e-4);
                    float2 half_ = tanR * min(stretch, 4.0) * 1.25 / abs(float2(invPx, invPy));
                    float2 centre = holeCS.xy / holeCS.w;
                    ndc = centre + input.positionOS.xy * half_;
                    positionCS = float4(ndc * holeCS.w, holeCS.z, holeCS.w);
                }
                o.positionCS = positionCS;
                // the corner's view ray from its NDC (linear across the quad; every corner shares one w)
                float3 rayVS = float3(ndc.x * invPx, ndc.y * invPy, -1.0);
                o.rayWS = mul(rayVS, (float3x3)UNITY_MATRIX_V);
                return o;
            }

            // Where a world direction from the camera lands on the screen (the unbent ray lands on this pixel's own uv).
            float2 DirectionToScreen(float3 dirWS)
            {
                float4 clip = mul(UNITY_MATRIX_VP, float4(_WorldSpaceCameraPos + dirWS, 1.0));
                clip.w = max(clip.w, 0.05);   // a ray bent behind the camera lands far off screen, then is mirrored back
                // URP's ComputeScreenPos convention, the one its own opaque-texture samplers use
                return (clip.xy * float2(1.0, _ProjectionParams.x)) / clip.w * 0.5 + 0.5;
            }

            // The mirrored screen uv a direction lands on, and the eye depth of what the camera drew there.
            float2 MirroredScreen(float3 dirWS)
            {
                float2 uv = DirectionToScreen(dirWS);
                return 1.0 - abs(1.0 - 2.0 * frac(uv * 0.5));                 // a ray bent off screen shows it mirrored
            }

            float EyeDepthAt(float2 uv)
            {
                return LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams);
            }

            half4 BlackHoleLensLiteFrag(Varyings input) : SV_Target
            {
                float3 v = normalize(input.rayWS);
                float3 bent = v;
                float3 forward = -UNITY_MATRIX_V[2].xyz;
                float2 uv0 = MirroredScreen(v);                               // this pixel's own uv, in the sampler's convention
                float eye = EyeDepthAt(uv0);                                  // how far away what this pixel shows is
                float frontLimit = 1e9;                                       // the nearest bending hole's depth plane
                float pxPerRad = _ScreenParams.y * 0.5 * abs(UNITY_MATRIX_P[1][1]);

                float bend = 0.0, shadow = 0.0, core = 0.0, coreGlow = 0.0;
                float3 glow = 0.0, shadowColour = 0.0, coreColour = _BHLiteCoreColour.rgb;
                int count = (int)_BHLiteLook3.w;
                // Where two holes' quads overlap, every quad would work out the same pixel and the blend would lay it down
                // twice (too strong wherever the lens is partly see-through). One quad owns each pixel: the nearest quad
                // whose hole reaches it, which passes the depth test wherever a farther one does.
                int owner = -1;
                float ownerDepth = 1e9;

                for (int k = 0; k < BH_LITE_MAX_HOLES; k++)
                {
                    if (k >= count) break;
                    float4 hole = _BHLiteHole[k];
                    float3 toHole = hole.xyz - _WorldSpaceCameraPos;
                    float D = max(length(toHole), 1e-4);
                    float3 u = toHole / D;
                    float rs = hole.w;
                    float cosT = clamp(dot(v, u), -1.0, 1.0);
                    float reachWorld = _BHLiteLook2.w * rs;
                    float cosR = LensCosReach(reachWorld, D);
                    if (cosT <= cosR) continue;                               // outside this hole's reach: nothing to do

                    // Core's FastACos / FastASin: ~1e-4 rad off, a tenth of a pixel, at a fraction of the cost
                    float th = FastACos(cosT);
                    float R = FastACos(cosR);
                    float fade = 1.0 - smoothstep(_BHLiteLook2.x * R, R, th);
                    bool black = _BHLiteKind[k].x < 1.5;
                    float size = black ? _BHLiteLook.x : _BHLiteLook.y;
                    float sh = FastASin(min(0.999, size * rs / D));           // the shadow's (core's) angular radius
                    float vis = smoothstep(_BHLiteLook3.x, _BHLiteLook3.y, D / max(size * rs, 1e-4));
                    // What is in front of the hole is not bent or shadowed; the bend grows with the depth behind it.
                    float holeDepth = dot(toHole, forward);
                    // the depth the vertex stage draws this hole's quad at: its centre, or the near plane (full screen)
                    float quadDepth = (D >= reachWorld && holeDepth > 2.0 * _ProjectionParams.y) ? holeDepth : 0.0;
                    if (quadDepth < ownerDepth) { ownerDepth = quadDepth; owner = k; }
                    float behind = 1.0;
                    if (holeDepth > 0.0)
                    {
                        behind = smoothstep(0.0, reachWorld / 3.0, eye - holeDepth);
                        vis *= saturate((eye - holeDepth) / max(rs, 1e-3) + 0.5);
                        frontLimit = min(frontLimit, holeDepth);
                    }
                    float e = min(_BHLiteLook3.z, sqrt(2.0 * rs / D));
                    float alpha = e * e * _BHLiteKind[k].y / max(th, sh) * fade * behind;

                    // turn the ray toward the hole by the bend angle (exact on the sphere: right beside / behind the camera)
                    float3 t = u - bent * dot(u, bent);
                    float tl = length(t);
                    float sa, ca;
                    sincos(alpha, sa, ca);
                    if (tl > 1e-5) bent = bent * ca + (t / tl) * sa;
                    bend += alpha;

                    if (black)
                    {
                        float edge = saturate((sh - th) * pxPerRad + 0.5) * vis;   // a one-pixel soft edge
                        if (edge > shadow)
                        {
                            shadow = edge;
                            shadowColour = _BHLiteTint[k].rgb * saturate(_BHLiteTint[k].a);
                        }
                        float x = (th - sh * 1.03) / (max(_BHLiteLook.w, 0.005) * sh);
                        glow += _BHLiteRingColour.rgb * _BHLiteLook.z * exp(-x * x) * vis;
                    }
                    else if (th < sh)
                    {
                        float c = th / sh;
                        float g = _BHLiteLook2.y * (1.0 - c) * (1.0 - c) * vis;
                        core = max(core, vis);
                        if (g > coreGlow)
                        {
                            coreGlow = g;
                            coreColour = lerp(_BHLiteCoreColour.rgb, _BHLiteTint[k].rgb, saturate(_BHLiteTint[k].a));
                        }
                    }
                }

                // a bend under a pixel blends back to what the camera drew: no seam from the half-resolution copy
                float a = saturate(bend * pxPerRad * 0.7);
                a = max(a, max(shadow, core));
                a = max(a, saturate(dot(glow, float3(0.3, 0.5, 0.2)) * 6.0));
                clip(a - 0.004);
                if (_BHLiteSolo < 0.5 && owner != (int)_BHLiteIndex) discard;

                // A bent ray never picks up what is in front of the hole (it would draw a warped ghost of it): where it
                // lands on the foreground, try half the bend, then leave the pixel unbent.
                float2 uv = MirroredScreen(bent);
                if (bend > 0.0 && EyeDepthAt(uv) < frontLimit)
                {
                    uv = MirroredScreen(normalize(v + bent));
                    if (EyeDepthAt(uv) < frontLimit) uv = uv0;
                }
                float3 col = SampleSceneColor(uv);
                col = col * lerp(1.0, _BHLiteLook2.z, core) + coreColour * coreGlow;
                col += glow;
                col = lerp(col, shadowColour, shadow);
                return half4((half3)col, (half)a);
            }
            ENDHLSL
        }
    }
    Fallback Off
}
