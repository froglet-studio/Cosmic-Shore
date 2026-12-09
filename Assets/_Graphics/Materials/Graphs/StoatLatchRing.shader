// StoatLatchRing.shader - the Stoat's neck-latch lock ring (StoatLatchRing.cs, Yash 2026-12-10): one faceted tube ring in
// the world round the prey the left trigger would jump to. The same lit-facet look as the swing reticle
// (StoatSwingReticle.shader): the colour and the fade are the vertex colour (the pilot's domain signal colour, or the
// danger signal colour for a rival, from the worn colour set, never a colour of this file); the facets are lit by the
// scene's main light and ambient, so the tube reads as a volume (the LOCKED "nothing in the world looks flat" rule), with
// _Glow of the colour added on top so it still reads against deep space.
//
// Unlike the reticle, this is drawn by an ordinary MeshRenderer in URP's transparent pass (LightMode UniversalForward),
// so it needs no render pass of its own. It is therefore drawn BEFORE the black-hole lens and can be bent by it.
Shader "CosmicShore/StoatLatchRing"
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
            Name "StoatLatchRing"
            Tags { "LightMode" = "UniversalForward" }

            ZWrite Off
            ZTest LEqual
            Cull Back
            Blend One OneMinusSrcAlpha

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex StoatLatchRingVert
            #pragma fragment StoatLatchRingFrag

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

            Varyings StoatLatchRingVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.color = (half4)input.color;
                return output;
            }

            half4 StoatLatchRingFrag(Varyings input) : SV_Target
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
