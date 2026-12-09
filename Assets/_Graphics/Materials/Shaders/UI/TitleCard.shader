// The title card's frame and ground (Docs/MENU_REDESIGN_B.md 268.7-268.11; the finished card is Rev 182 A on Rev 185 B
// "Depth"). One quad behind the card's art and words, drawn by TitleCardView on a RawImage with its own material
// instance. Outside the card: the family's halo (the theme). The band: Rev 183 D's material band in the rarity's rim
// colour, Legendary's hot corners in the tip colour. Inside: the Depth ground (caustic light and drifting motes) on the
// rarity's face colour, and the rarity's effect on the face pigment - Rare frost feathers, Epic ice dendrites and
// cracks, Legendary fire veins and embers - kept off the text zone by a scrim. Every colour is a material property the
// view fills from the worn colour set (TitleCardColors); none is written here. UGUI-compatible (UI/Default structure).
Shader "CosmicShore/UI/TitleCard"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)

        [Header(Colours from the colour set)]
        _Rim ("Rarity rim", Color) = (1,1,1,1)
        _Face ("Rarity face", Color) = (0,0,0,1)
        _Tip ("Legendary tip", Color) = (1,1,1,1)
        _Glow ("Family halo", Color) = (1,1,1,1)

        [Header(Card)]
        _Rarity ("Rarity (0 Common .. 3 Legendary)", Range(0, 3)) = 0
        _Size ("Quad size in canvas units (xy), halo margin (z), corner cut (w)", Vector) = (400, 648, 24, 18)
        _Band ("Band width (canvas units)", Float) = 6
        _TextTop ("Top of the text zone (0 bottom .. 1 top)", Range(0, 1)) = 0.42
        _Motion ("Motion (0 still .. 1)", Range(0, 1)) = 1
        _Seed ("Seed", Float) = 0

        _StencilComp ("Stencil Comparison", Float) = 8
        _Stencil ("Stencil ID", Float) = 0
        _StencilOp ("Stencil Operation", Float) = 0
        _StencilWriteMask ("Stencil Write Mask", Float) = 255
        _StencilReadMask ("Stencil Read Mask", Float) = 255
        _ColorMask ("Color Mask", Float) = 15
        [Toggle(UNITY_UI_ALPHACLIP)] _UseUIAlphaClip ("Use Alpha Clip", Float) = 0
    }

    SubShader
    {
        Tags
        {
            "Queue"="Transparent"
            "IgnoreProjector"="True"
            "RenderType"="Transparent"
            "PreviewType"="Plane"
            "CanUseSpriteAtlas"="True"
        }

        Stencil
        {
            Ref [_Stencil]
            Comp [_StencilComp]
            Pass [_StencilOp]
            ReadMask [_StencilReadMask]
            WriteMask [_StencilWriteMask]
        }

        Cull Off
        Lighting Off
        ZWrite Off
        ZTest [unity_GUIZTestMode]
        Blend SrcAlpha OneMinusSrcAlpha
        ColorMask [_ColorMask]

        Pass
        {
            Name "Default"
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0

            #include "UnityCG.cginc"
            #include "UnityUI.cginc"

            #pragma multi_compile_local _ UNITY_UI_CLIP_RECT
            #pragma multi_compile_local _ UNITY_UI_ALPHACLIP

            struct appdata_t
            {
                float4 vertex   : POSITION;
                float4 color    : COLOR;
                float2 texcoord : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 vertex        : SV_POSITION;
                fixed4 color         : COLOR;
                float2 texcoord      : TEXCOORD0;
                float4 worldPosition : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float4 _MainTex_ST;
            fixed4 _Color;
            float4 _ClipRect;
            float4 _Rim, _Face, _Tip, _Glow;
            float _Rarity, _Band, _TextTop, _Motion, _Seed;
            float4 _Size;

            v2f vert(appdata_t v)
            {
                v2f OUT;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);
                OUT.worldPosition = v.vertex;
                OUT.vertex = UnityObjectToClipPos(OUT.worldPosition);
                OUT.texcoord = TRANSFORM_TEX(v.texcoord, _MainTex);
                OUT.color = v.color * _Color;
                return OUT;
            }

            float hash21(float2 p)
            {
                p = frac(p * float2(123.34, 456.21));
                p += dot(p, p + 45.32);
                return frac(p.x * p.y);
            }

            float noise(float2 p)
            {
                float2 i = floor(p), f = frac(p);
                float2 u = f * f * (3.0 - 2.0 * f);
                return lerp(lerp(hash21(i), hash21(i + float2(1, 0)), u.x),
                            lerp(hash21(i + float2(0, 1)), hash21(i + float2(1, 1)), u.x), u.y);
            }

            float fbm(float2 p)
            {
                float v = 0.0, a = 0.5;
                for (int o = 0; o < 4; o++) { v += a * noise(p); p = p * 2.03 + 17.1; a *= 0.5; }
                return v;
            }

            // Distance to the edge of a box with cut corners (negative inside), in canvas units.
            float cutBox(float2 p, float2 half, float cut)
            {
                float2 q = abs(p) - half;
                float box = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
                float corner = (q.x + q.y + cut) * 0.70710678;
                return max(box, corner);
            }

            // Voronoi edge distance: small along the cell walls (the ice's cracks).
            float voronoiEdge(float2 p)
            {
                float2 i = floor(p), f = frac(p);
                float d1 = 8.0, d2 = 8.0;
                for (int y = -1; y <= 1; y++)
                for (int x = -1; x <= 1; x++)
                {
                    float2 g = float2(x, y);
                    float2 o = float2(hash21(i + g), hash21(i + g + 31.7));
                    float d = length(g + o - f);
                    if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d;
                }
                return d2 - d1;
            }

            fixed4 frag(v2f IN) : SV_Target
            {
                if (IN.color.a < 0.004) return float4(0.0, 0.0, 0.0, 0.0);

                float t = _Time.y * _Motion;
                float2 size = _Size.xy;
                float margin = _Size.z;
                float cut = _Size.w;
                float2 p = (IN.texcoord - 0.5) * size;                 // canvas units, centre origin
                float2 half = size * 0.5 - margin;                     // the card inside the halo margin
                float d = cutBox(p, half, cut);
                float2 cardUV = (p + half) / (2.0 * half);             // 0..1 over the card
                int rarity = (int)round(_Rarity);

                // Outside: the family halo, fading over the margin.
                if (d > 0.0)
                {
                    float halo = exp(-d / max(margin * 0.45, 1.0));
                    float lick = rarity == 3 ? fbm(float2(atan2(p.y, p.x) * 3.0, d * 0.05 - t * 1.3) + _Seed) : 0.5;
                    fixed4 h = _Glow;
                    h.a *= halo * (0.38 + 0.4 * lick) * saturate(margin);
                    h *= IN.color;
                    #ifdef UNITY_UI_CLIP_RECT
                    h.a *= UnityGet2DClipping(IN.worldPosition.xy, _ClipRect);
                    #endif
                    #ifdef UNITY_UI_ALPHACLIP
                    clip(h.a - 0.001);
                    #endif
                    return h;
                }

                float inside = -d;                                     // canvas units from the edge, inward

                // The Depth ground: the face colour, lighter up top, caustic light and motes.
                float3 col = _Face.rgb * lerp(0.75, 1.35, cardUV.y);
                float2 cp = cardUV * float2(size.x / size.y, 1.0) * 5.0;
                float c1 = noise(cp + float2(t * 0.11, t * 0.07));
                float c2 = noise(cp * 1.7 - float2(t * 0.09, -t * 0.05) + 9.0);
                float caustic = pow(saturate(1.0 - abs(c1 - c2) * 3.2), 6.0) * smoothstep(0.15, 0.95, cardUV.y);
                col += _Rim.rgb * caustic * 0.22;
                float2 mp = cardUV * float2(size.x / size.y, 1.0) * 14.0 + float2(0.0, -t * 0.25);
                float2 cell = floor(mp);
                float2 mo = float2(hash21(cell + _Seed), hash21(cell + 7.3 + _Seed));
                float mote = smoothstep(0.09, 0.0, length(frac(mp) - mo)) * step(0.72, hash21(cell + 3.1));
                col += _Rim.rgb * mote * 0.35;
                col += _Rim.rgb * hash21(p + frac(t)) * 0.025;         // grain

                // The rarity's effect on the face pigment, from the edges in.
                float edge = saturate(1.0 - inside / (min(half.x, half.y) * 0.55));
                if (rarity == 1)                                       // Rare: frost feathers
                {
                    float f = fbm(cardUV * float2(9.0, 14.0) + _Seed);
                    float feather = smoothstep(0.55, 0.95, f + edge * 0.7);
                    col = lerp(col, _Rim.rgb * 1.25, feather * 0.42);
                }
                else if (rarity == 2)                                  // Epic: ice dendrites and cracks
                {
                    float v = voronoiEdge(cardUV * float2(6.0, 9.0) + _Seed);
                    float crack = smoothstep(0.06, 0.0, v) * smoothstep(0.1, 0.9, edge + 0.25);
                    float rime = smoothstep(0.5, 1.0, fbm(cardUV * 22.0 + _Seed) + edge * 0.6);
                    col = lerp(col, _Rim.rgb * 1.4, saturate(crack * 0.75 + rime * 0.3));
                }
                else if (rarity == 3)                                  // Legendary: fire veins and embers
                {
                    float2 fp = cardUV * float2(7.0, 5.0) + float2(0.0, -t * 0.6) + _Seed;
                    float vein = pow(saturate(1.0 - abs(fbm(fp) - 0.5) * 9.0), 3.0);
                    float heat = smoothstep(0.0, 1.0, edge + (1.0 - cardUV.y) * 0.35);
                    col = lerp(col, lerp(_Rim.rgb, _Tip.rgb, vein * 0.5) * 1.3, vein * heat * 0.7);
                    float2 ep = cardUV * float2(size.x / size.y, 1.0) * 18.0 + float2(sin(t + cardUV.y * 6.0) * 0.3, -t * 1.6);
                    float2 ec = floor(ep);
                    float ember = smoothstep(0.08, 0.0, length(frac(ep) - float2(hash21(ec), hash21(ec + 5.1))))
                                  * step(0.86, hash21(ec + 2.7)) * (1.0 - cardUV.y);
                    col += _Tip.rgb * ember;
                }

                // The scrim keeps the effect off the words.
                float scrim = smoothstep(_TextTop + 0.04, _TextTop - 0.08, cardUV.y);
                col = lerp(col, _Face.rgb * 0.55, scrim * 0.6);

                // The band: Rev 183 D's material band in the rim colour, brighter on its outer line.
                float band = 1.0 - smoothstep(_Band - 1.0, _Band + 0.5, inside);
                float outer = 1.0 - smoothstep(0.0, 1.5, inside);
                float sheen = 0.75 + 0.25 * sin((cardUV.x + cardUV.y) * 9.0 + t * 0.8);
                float3 bandCol = _Rim.rgb * sheen;
                if (rarity == 3)                                       // Legendary's corners burn gold
                {
                    float2 k = abs(cardUV - 0.5) * 2.0;
                    float corner = smoothstep(0.7, 1.0, min(k.x, k.y));
                    bandCol = lerp(bandCol, _Tip.rgb, corner * (0.6 + 0.4 * noise(p * 0.08 + t)));
                }
                float lines = rarity >= 2 ? (1.0 - smoothstep(0.0, 1.0, abs(inside - _Band - 3.0))) * 0.6 : 0.0;  // Epic+: an inner line
                col = lerp(col, bandCol, saturate(band * 0.9 + outer * 0.3));
                col += _Rim.rgb * lines;

                fixed4 color = fixed4(col, 1.0) * IN.color;
                color.a *= saturate(inside + 0.5);                     // a soft outer edge

                #ifdef UNITY_UI_CLIP_RECT
                color.a *= UnityGet2DClipping(IN.worldPosition.xy, _ClipRect);
                #endif
                #ifdef UNITY_UI_ALPHACLIP
                clip(color.a - 0.001);
                #endif
                return color;
            }
            ENDCG
        }
    }
}
