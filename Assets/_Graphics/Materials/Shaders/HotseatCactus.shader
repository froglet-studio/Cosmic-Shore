// The white cactus at the centre of Hotseat's nucleus (HOTSEAT.md). White in every colour set. The arena has no lights, so
// the facets are shaded by a light of this shader's own, and the cactus reads as a solid thing and not a cut-out.
Shader "CosmicShore/HotseatCactus"
{
    Properties
    {
        _Lit ("Brightness of a lit facet", Range(0, 2)) = 0.6
        _Shade ("Brightness of a shaded facet", Range(0, 1)) = 0.08
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Opaque" "Queue" = "Geometry" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half _Lit;
                half _Shade;
            CBUFFER_END

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 normalWS : TEXCOORD0;
            };

            Varyings Vert(float4 positionOS : POSITION, float3 normalOS : NORMAL)
            {
                Varyings o;
                o.positionCS = TransformObjectToHClip(positionOS.xyz);
                o.normalWS = TransformObjectToWorldNormal(normalOS);
                return o;
            }

            half4 Frag(Varyings i) : SV_Target
            {
                // From above and to one side; wrapped, so no facet goes flat black.
                half facing = dot(normalize(i.normalWS), normalize(float3(0.5, 0.6, -0.6))) * 0.5h + 0.5h;
                return half4(lerp(_Shade, _Lit, facing * facing).xxx, 1);
            }
            ENDHLSL
        }
    }
}
