// JetPlumeShader.shader - one engine's trail: one clean see-through beam with streaks flying down it (JetPlume.cs).
//
// THE LOOK is the fleet's long tail (VesselTail): a flat, crisp-edged line in the vessel's own colours, opening as it
// goes back. ONE beam, because the hull has one engine; densest down its middle, so it never reads as two.
//
// THE MOTION is all in the vertex stage, from ONE number: _Flow in [0, 1), the share of a nozzle-to-tail trip done,
// accumulated in C# so a change of speed never jumps the streaks. Each leaves small, grows, spreads and thins out.
//
// MESH (JetPlume.Build). The beam, a strip: POSITION.x is -1..1 across, y is 0..1 nozzle to tail, UV0.w = 0. Then the
// streaks, a strip each: POSITION.x is -1..1 along, y is -1 or 1 across, UV0 = (birth phase, angle, share of the radius, size).
// Both lie along their path and turn about it to face the camera, as a trail does. COST. One draw, no texture.

Shader "CosmicShore/JetPlume"
{
    Properties
    {
        [Header(LENGTH. Read by JetPlume)]
        _TrailSeconds ("Trail length (seconds of flight)", Range(0.05, 1)) = 0.3
        _MaxLength ("Longest it can get, on a boost", Range(5, 300)) = 300
        _IdleLength ("Length when stopped", Range(0.1, 20)) = 2
        _CatchUpSeconds ("Seconds to shoot out and reel in", Range(0.05, 1.5)) = 0.3

        [Header(SHAPE. Read by JetPlume)]
        _NozzleRadius ("Width at the thruster", Range(0.02, 2)) = 0.2
        _EndRadius ("Width at the end", Range(0.1, 10)) = 2.4
        _BendSeconds ("Swing in turns", Range(0.01, 1)) = 0.3
        _OwnPilotTilt ("Tilt down on your own screen (degrees)", Range(0, 80)) = 40

        [Header(ON A BOOST)]
        _BoostGather ("Pull the streaks into one beam", Range(0, 1)) = 0.7
        _BoostSwing ("Swing in turns, compared with normal speed", Range(0, 1)) = 0.35

        [Header(GLOW)]
        _Beam ("Glow strength, middle", Range(0, 1)) = 0.34
        _BeamEdge ("Glow strength, edges", Range(0, 1)) = 0.16
        _BeamStart ("Glow starts this far from the ship", Range(0.1, 30)) = 9
        _FadeStart ("Where the end starts to fade", Range(0, 0.45)) = 0.15

        [Header(HOT POINT AT THE THRUSTER)]
        _Core ("Hot point strength", Range(0, 1)) = 0.95
        _CoreLength ("Hot point length", Range(0.1, 20)) = 3

        [Header(STREAKS)]
        _Streak ("Streak strength", Range(0, 1)) = 0.9
        _StreakAmount ("How many streaks (1 is all)", Range(0, 1)) = 1
        _StreakLength ("Streak length", Range(0.05, 1)) = 0.6
        _StreakWidth ("Streak width", Range(0.01, 0.5)) = 0.075
        _StreakSpeed ("Streak speed", Range(0, 4)) = 1

        // Written by JetPlume every frame; the colours are the vessel's, from the colour set.
        [HideInInspector] [HDR] _HeadColor ("Colour at the engine", Color) = (1, 1, 1, 1)
        [HideInInspector] [HDR] _TailColor ("Colour at the tail", Color) = (1, 1, 1, 1)
        [HideInInspector] _Flow ("Flow", Float) = 0
        [HideInInspector] _Shape ("Length, nozzle radius, end radius, boost 0 to 1", Vector) = (30, 0.35, 3.6, 0)
        [HideInInspector] _Bend ("Bend at the tail", Vector) = (0, 0, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "JetPlume"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            #define TAU 6.2831853

            CBUFFER_START(UnityPerMaterial)
                float4 _HeadColor, _TailColor, _Shape, _Bend;
                float _Beam, _BeamEdge, _BeamStart, _FadeStart, _Core, _CoreLength, _Streak, _StreakAmount, _StreakLength, _StreakWidth, _BoostGather, _Flow;
                float _TrailSeconds, _MaxLength, _IdleLength, _CatchUpSeconds, _NozzleRadius, _EndRadius, _BendSeconds, _OwnPilotTilt, _StreakSpeed, _BoostSwing; // JetPlume.cs reads these
            CBUFFER_END

            struct Attributes { float4 positionOS : POSITION; float4 seed : TEXCOORD0; };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 uv : TEXCOORD0; // along, across (times the half width, or a tapering quad bends), 1 = streak / 0 = beam
                half4 color : TEXCOORD1;
                float3 fade : TEXCOORD2; // how far down the trail, where a streak is gone, half width
            };

            float3 Path(float2 radial, float down)
            {
                return float3(radial * lerp(_Shape.y, _Shape.z, down) + _Bend.xy * down * abs(down), -_Shape.x * down);
            }

            Varyings vert(Attributes v)
            {
                bool streak = v.seed.w > 0.0;
                float down = v.positionOS.y, across = v.positionOS.x, halfWidth = lerp(_Shape.y, _Shape.z, down);
                float2 radial = 0;
                float alpha = 1.0, reach = 1.0;
                Varyings o;
                o.uv = float3(down, across, 0);

                if (streak)
                {
                    float age = frac(v.seed.x + _Flow), angle = TAU * v.seed.y;
                    float halfLength = _StreakLength * 0.5 * v.seed.w * lerp(0.45, 1.0, age);
                    // Each comes OUT of the nozzle (the part still inside is not drawn), so the start is as full as the rest.
                    down = lerp(-halfLength, 1.0, age) - v.positionOS.x * halfLength;
                    across = v.positionOS.y;
                    halfWidth = lerp(_Shape.y * 0.6, _Shape.z * _StreakWidth, down);
                    halfWidth = max(halfWidth, 0.01) * v.seed.w;
                    // A long trail shows few streaks at once: left at its edges they read as two threads, so a boost gathers them.
                    radial = float2(cos(angle), sin(angle)) * v.seed.z * (1.0 - _BoostGather * _Shape.w);
                    alpha = _Streak * (1.0 - smoothstep(0.6, 1.0, age)) * step(frac(v.seed.x * 91.7), _StreakAmount);
                    // The outer streaks die out first, each at its own distance: the tail closes to a soft point.
                    reach = lerp(1.0, 0.5, v.seed.z) * lerp(0.85, 1.0, frac(v.seed.y * 7.0));
                    o.uv = float3(v.positionOS.xy, 1);
                }

                float3 p = Path(radial, down);
                float3 along = normalize(Path(radial, down + 0.01) - Path(radial, down - 0.01));
                float3 side = cross(along, TransformWorldToObject(GetCameraPositionWS()) - p);
                p += side / max(length(side), 1e-4) * (across * halfWidth);

                o.positionCS = TransformObjectToHClip(p);
                o.color.rgb = streak ? _HeadColor.rgb : lerp(_HeadColor.rgb, _TailColor.rgb, down);
                o.color.a = alpha;
                o.uv.y = across * halfWidth;
                o.fade = float3(down, reach, halfWidth);
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                float x = i.uv.x, off = abs(i.uv.y) / max(i.fade.z, 1e-4);
                float alpha;
                if (i.uv.z > 0.5)
                {
                    // A streak is a line that narrows to a point at both ends, soft across.
                    float width = max(1.0 - x * x, 1e-3);
                    alpha = smoothstep(1.0, 0.1, off / width) * smoothstep(1.0, 0.0, abs(x));
                    alpha *= (1.0 - smoothstep(i.fade.y * _FadeStart * 2.0, i.fade.y, i.fade.x)) * smoothstep(0.0, 1.5, i.fade.x * _Shape.x);
                }
                else
                {
                    // The beam is a glow the streaks fly in, never a sheet: soft across, faint at the ship, gone at the tail.
                    alpha = lerp(_Beam, _BeamEdge, off) * smoothstep(1.0, 0.25, off);
                    float gone = 1.0 - smoothstep(_FadeStart, 1.0, x + 0.3 * off * off * x), away = x * _Shape.x;
                    alpha *= smoothstep(0.0, min(_BeamStart, _Shape.x * 0.35), away) * gone;
                    // The hot core at the thruster, in world units: a boost stretches the trail, not the engine.
                    float hot = _Core * exp(-away / _CoreLength) * smoothstep(0.0, 0.5, away) * gone * gone;
                    alpha = max(alpha, hot * smoothstep(1.0, 0.0, off));
                }
                return half4(i.color.rgb, saturate(alpha * i.color.a));
            }
            ENDHLSL
        }
    }

    FallBack Off
}
