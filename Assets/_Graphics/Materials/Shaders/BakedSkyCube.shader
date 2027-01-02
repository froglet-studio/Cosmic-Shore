// The live HyperSea sky, drawn once into a cubemap (SkyCubeBake) and then read back with ONE texture sample per
// pixel. HyperSeaSkybox.shader runs about twenty octaves of noise and a 27-cell star search for every sky pixel of
// every frame, which a GPU built into the CPU cannot afford. The picture is the cell's own sky, in the worn colour
// set; only its slow drift and the stars' twinkle stand still. Docs/PLATFORM_UNIFICATION.md section 3.11.
Shader "CosmicShore/BakedSkyCube"
{
    Properties
    {
        [NoScaleOffset] _Cube ("Sky (drawn at runtime)", Cube) = "black" {}
    }

    SubShader
    {
        Tags
        {
            "Queue"="Background"
            "RenderType"="Background"
            "PreviewType"="Skybox"
            "RenderPipeline"="UniversalPipeline"
        }

        Cull Off
        ZWrite Off

        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0

            #include "UnityCG.cginc"

            samplerCUBE _Cube;

            struct appdata
            {
                float4 vertex : POSITION;
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float3 viewDir : TEXCOORD0;
            };

            v2f vert(appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.viewDir = v.vertex.xyz;
                return o;
            }

            half4 frag(v2f i) : SV_Target
            {
                return half4(texCUBE(_Cube, i.viewDir).rgb, 1.0);
            }
            ENDCG
        }
    }

    Fallback Off
}
