// The round Ark's hull, lit the way the concept artifact draws it (https://claude.ai/artifact/DhVb8uuZekpv6yj1KRcuNM,
// its "game" look; Shombith, 2026-11-28: "why cant it look exactly like the artifact one with the black shader").
// The model carries what each face is in its vertex colour (Tools/Build/vessel_model/specs/ark_round.py): red is the
// kind (0 hull, 1 panel, 2 steel, 3 dark, 4 domain trim; red = kind / 4) and green the page's panel tone. Each kind
// is the page's fragment shader line for that material, term for term: a key light and a fill from fixed directions, a
// hemisphere ambient, a rim (f^4) and a specular. The body is black; only the trim carries the domain, which the Ark
// sets from the worn colour set (ArkModel: the domain's plain prism face and rim).
Shader "CosmicShore/Ark Round Hull"
{
    Properties
    {
        [Header(Hull)]
        _HullFace ("Hull face", Color) = (0,0,0,1)
        _HullRim ("Hull rim", Color) = (0,0,0,1)
        [Header(Panel)]
        _PanelFace ("Panel face", Color) = (0,0,0,1)
        _PanelRim ("Panel rim", Color) = (0,0,0,1)
        _PanelSheen ("Panel specular tint", Color) = (0,0,0,1)
        [Header(Steel)]
        _MetalFace ("Steel face", Color) = (0,0,0,1)
        _MetalRim ("Steel rim", Color) = (0,0,0,1)
        _MetalSheen ("Steel sheen (mixed half into the rim)", Color) = (0,0,0,1)
        _MetalEdge ("Steel edge tint", Color) = (0,0,0,1)
        [Header(Dark)]
        _DarkFace ("Dark face", Color) = (0,0,0,1)
        [Header(Domain trim (set by the Ark from the colour set))]
        [HDR] _TrimFace ("Trim face", Color) = (0,0,0,1)
        [HDR] _TrimRim ("Trim rim", Color) = (0,0,0,1)
        [Header(Light)]
        _KeyDir ("Key light direction (world)", Vector) = (0.45, 0.8, 0.55, 0)
        _FillDir ("Fill light direction (world)", Vector) = (-0.6, -0.3, -0.5, 0)
        _Brightness ("Brightness", Range(0, 4)) = 1
        [Header(No glow (the gameplay post bloom starts at 0.2 linear))]
        _GlowKnee ("Soft knee (linear)", Range(0, 1)) = 0.12
        _GlowCeiling ("Brightest the hull draws (linear), under the bloom threshold", Range(0.01, 4)) = 0.19
    }

    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
        // The camera-to-vessel occlusion corridor the prisms already obey (PrismOcclusionCorridor.cs publishes these
        // once a frame): where the hull stands between the chase camera and the pilot's vessel it dissolves, so a pilot
        // who turns round in the tube, with the camera swung outside its wall, still sees the vessel and the tube
        // (Shombith, 2026-11-28: "the camera occlusion thing made it impossible for me to turn around and see inside
        // the tube"). Both passes clip alike, so the depth prepass leaves the same hole.
        #include "Assets/_Graphics/Materials/Graphs/PrismOcclusionCorridor.hlsl"
        float4 _PrismOcclusionTarget;
        float4 _PrismOcclusionParams;

        void ClipToCorridor(float3 positionWS)
        {
            float alpha, clipThreshold;
            PrismOcclusionFade_float(positionWS, _PrismOcclusionTarget.xyz, _PrismOcclusionParams.xyz, 1.0, alpha, clipThreshold);
            clip(alpha - clipThreshold);
        }

        CBUFFER_START(UnityPerMaterial)
            half4 _HullFace, _HullRim, _PanelFace, _PanelRim, _PanelSheen;
            half4 _MetalFace, _MetalRim, _MetalSheen, _MetalEdge, _DarkFace;
            half4 _TrimFace, _TrimRim;
            float4 _KeyDir, _FillDir;
            half _Brightness, _GlowKnee, _GlowCeiling;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "ArkHull"
            Tags { "LightMode"="UniversalForward" }
            Cull Off
            ZWrite On

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                half4 color : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                half2 kindTone : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                VertexPositionInputs p = GetVertexPositionInputs(v.positionOS.xyz);
                o.positionCS = p.positionCS;
                o.positionWS = p.positionWS;
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.kindTone = half2(v.color.r * 4.0h, v.color.g);
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                ClipToCorridor(i.positionWS);
                float3 n = normalize(i.normalWS);
                float3 v = normalize(GetWorldSpaceViewDir(i.positionWS));
                if (dot(n, v) < 0.0) n = -n;                       // both faces, lit from the side you see
                float ndv = abs(dot(n, v)), f = 1.0 - ndv, f2 = f * f, f4 = f2 * f2;
                float3 K = normalize(_KeyDir.xyz), F = normalize(_FillDir.xyz);
                float lam = max(0.0, dot(n, K)), fil = max(0.0, dot(n, F));
                float light = 0.16 + 0.1 * n.y + 0.85 * lam + 0.25 * fil;
                float sp = pow(max(0.0, dot(n, normalize(K + v))), 36.0);
                int kind = (int)round(i.kindTone.x);
                half tone = i.kindTone.y;
                half3 col;
                if (kind == 0)       // hull
                    col = lerp(_HullFace.rgb, _HullRim.rgb, 0.2) * light * tone + _HullRim.rgb * (0.55 * f4 + 0.35 * sp);
                else if (kind == 1)  // panel
                    col = lerp(_PanelFace.rgb, _PanelRim.rgb, 0.3) * light * tone + _PanelRim.rgb * 0.5 * f4 + _PanelSheen.rgb * sp;
                else if (kind == 2)  // steel
                    col = lerp(_MetalRim.rgb, _MetalSheen.rgb, 0.5) * (0.12 + lam + 0.2 * fil) * tone + _MetalEdge.rgb * 0.4 * f4 + 0.4 * sp;
                else if (kind == 3)  // dark
                    col = _DarkFace.rgb * (0.5 + 0.4 * lam);
                else                 // domain trim
                    col = _TrimFace.rgb * (0.35 + 0.9 * lam + 0.25 * fil) * tone + _TrimRim.rgb * 0.9 * f4;
                col = max(col * _Brightness, 0.0);
                // The page writes its colour straight to the screen (three.js, no output encoding). This project renders
                // in linear space and encodes the output to sRGB, which would lift the page's near-blacks to grey, so
                // undo that encoding here and the screen shows the page's numbers.
            #if !defined(UNITY_COLORSPACE_GAMMA)
                col = SRGBToLinear(col);
            #endif
                // Nothing on the Ark glows but its trails: the gameplay profile blooms from 0.2 linear (GamePlay PostProcessing
                // Profile: threshold 0.2, intensity 2.5), which turned the page's bright rims and the domain trim to neon
                // (Shombith, 2026-11-28, inside the tube). Above the knee, brightness eases toward the ceiling, the hue kept.
                half peak = max(col.r, max(col.g, col.b));
                if (peak > _GlowKnee)
                {
                    half span = max(_GlowCeiling - _GlowKnee, 1e-3h);
                    half eased = _GlowKnee + span * (1.0h - exp(-(peak - _GlowKnee) / span));
                    col *= eased / peak;
                }
                return half4(col, 1.0h);
            }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode"="DepthOnly" }
            Cull Off
            ZWrite On
            ColorMask R

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing

            struct Attributes { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };

            Varyings vert(Attributes v)
            {
                Varyings o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.positionWS = TransformObjectToWorld(v.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                return o;
            }

            half frag(Varyings i) : SV_Target { ClipToCorridor(i.positionWS); return 0; }
            ENDHLSL
        }
    }
}
