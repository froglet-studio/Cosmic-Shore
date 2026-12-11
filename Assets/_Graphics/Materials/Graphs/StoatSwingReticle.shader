// StoatSwingReticle.shader - the Stoat's swing reticle (StoatSwingReticle.cs, Yash 2026-12-03): thin faceted tubes and
// arrowheads built on the CPU each frame in WORLD space, drawn as ONE mesh with an identity matrix by StoatSwingReticlePass
// (after the black-hole lens, so the lens never bends or doubles it). The colour and the fade are the vertex colour (the
// pilot's domain signal colour from the worn colour set, never a colour of this file); the facets are lit by the scene's
// main light and ambient, so the tubes read as volumes (the LOCKED "nothing in the world looks flat" rule), with _Glow of
// the colour added on top so a faint line still reads against deep space.
//
// The pass's LightMode is its own, so no URP draw ever picks this material up: only StoatSwingReticlePass draws it.
Shader "CosmicShore/StoatSwingReticle"
{
    Properties
    {
        _Glow ("Glow (share of the colour that is not lit)", Range(0, 1)) = 0.5
    }

    SubShader
    {
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Transparent"
            "Queue" = "Transparent"
            "IgnoreProjector" = "True"
        }

        Pass
        {
            Name "StoatSwingReticle"
            Tags { "LightMode" = "StoatSwingReticle" }

            ZWrite Off
            ZTest LEqual
            Cull Back
            Blend One OneMinusSrcAlpha

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex StoatSwingReticleVert
            #pragma fragment StoatSwingReticleFrag

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half _Glow;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 color : COLOR;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 normalWS : TEXCOORD0;
                half4 color : COLOR;
            };

            Varyings StoatSwingReticleVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.color = (half4)input.color;
                return output;
            }

            half4 StoatSwingReticleFrag(Varyings input) : SV_Target
            {
                half3 n = normalize((half3)input.normalWS);
                Light main = GetMainLight();
                half lambert = saturate(dot(n, (half3)main.direction));
                half3 lit = input.color.rgb * (SampleSH(n) + main.color * lambert);
                half3 rgb = lerp(lit, input.color.rgb, saturate(_Glow));
                half a = saturate(input.color.a);
                return half4(rgb * a, a);
            }
            ENDHLSL
        }
    }
}
