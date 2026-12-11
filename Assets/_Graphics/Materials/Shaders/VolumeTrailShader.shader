// VolumeTrailShader.shader — a streak drawn as a volume (VolumeTrail.cs, world-look R2).
//
// THE LOOK. The fleet's facing two-tone (.claude/skills/world-look/references/LOOK_LANGUAGE.md, "lit"
// CONFIRMED by Garrett 2026-12-09): a facet square to the camera wears the full colour, a facet seen
// edge-on falls to the dark body, rgb = _Color * lerp(_BodyShade, 1, facing ^ _FacePower). The streak
// is a lozenge of four flat facets (VolumeTrailGeometry.cs), so from any view two facets face the lens
// at different angles and the seam between them is drawn: a dark body and a bright face on one streak.
// _BodyShade 0.18 is the switch ring's dark body (Docs/SPINDLE_LOD.md: the face reads ~5.5x its body).
//
// THE COLOUR is the owner's, not this material's: the Swordfish drives _Color through a
// MaterialPropertyBlock from the blade's live state (white-hot, danger red when energized, the impact
// flash). RGB above 1 feeds bloom, as on the blade itself. Nothing here is keyed by element (rule 7).
//
// RENDER STATE. Opaque, ZWrite On, Cull Back: the volume is closed (a head cap, a tail that tapers to
// a point), so it writes depth like every prism and never needs the transparent queue. Unlit (no scene
// light); a DepthOnly pass. Vertices arrive in world space (Graphics.RenderMesh with identity).
//
// COST. ~8 ALU in the fragment, no texture fetch. SRP-batcher compatible.

Shader "CosmicShore/VolumeTrail"
{
    Properties
    {
        [HDR] _Color ("Colour (square-on face)", Color) = (1, 1, 1, 1)
        _BodyShade ("Body Shade (edge-on, share of the colour)", Range(0, 1)) = 0.18
        _FacePower ("Face Power", Range(0.25, 4)) = 1
    }

    SubShader
    {
        Tags
        {
            "RenderType"     = "Opaque"
            "Queue"          = "Geometry"
            "RenderPipeline" = "UniversalPipeline"
            "UniversalMaterialType" = "Unlit"
            "IgnoreProjector"= "True"
        }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        CBUFFER_START(UnityPerMaterial)
            float4 _Color;
            float  _BodyShade;
            float  _FacePower;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "VolumeTrail"
            Tags { "LightMode" = "UniversalForward" }

            ZWrite On
            ZTest LEqual
            Cull Back

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 normalWS   : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
            };

            Varyings vert (Attributes input)
            {
                Varyings output;
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                return output;
            }

            half4 frag (Varyings input) : SV_Target
            {
                float3 n = normalize(input.normalWS);
                float3 v = normalize(GetWorldSpaceViewDir(input.positionWS));
                float facing = pow(saturate(abs(dot(n, v))), max(_FacePower, 0.01));
                return half4(_Color.rgb * lerp(_BodyShade, 1.0, facing), 1.0);
            }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }

            ZWrite On
            ColorMask R
            Cull Back

            HLSLPROGRAM
            #pragma vertex depthVert
            #pragma fragment depthFrag
            #pragma target 3.0

            struct DepthAttributes
            {
                float4 positionOS : POSITION;
            };

            struct DepthVaryings
            {
                float4 positionCS : SV_POSITION;
            };

            DepthVaryings depthVert (DepthAttributes input)
            {
                DepthVaryings output;
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                return output;
            }

            half depthFrag (DepthVaryings input) : SV_Target
            {
                return input.positionCS.z;
            }
            ENDHLSL
        }
    }

    FallBack Off
}
