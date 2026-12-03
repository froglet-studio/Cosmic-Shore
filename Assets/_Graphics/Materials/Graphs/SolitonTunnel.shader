// SolitonTunnel.shader - THE Soliton look: a wormhole shown by BENT SPACE ALONE, drawn in ONE full-screen pass by
// SolitonTunnelLensPass.cs after the transparents, from its copy of the camera colour (_MeerkatSceneColor). Every formed
// Soliton Tunnel (_MWTubeShape.y 0) and every channel of a Soliton Network (_MWTubeShape.y 1), made by a vessel or placed:
//   - WALL BEND (from outside; the contour lens, 53b34e076 / 435ce058c): each pixel's ray is marched through a thin shell
//     on every nearby tube's wall, graded to zero at the shell's edges, and pulled along the tube there; the shell's
//     gradient refracts it a little (LENS) and the bend breathes slowly along the tube (WOBBLE). A faint clear RIM, GLINT
//     and GLOW lie on the wall along the tube; they fade out toward each opening (MW_LIP_CLEAR), so no light circles a mouth.
//   - MOUTH LENS (from outside): each live mouth (_MWWell*) bends the scene round it like a gravitational lens - the image
//     at angle th from the mouth's centre shows the scene at th - thE^2 / th. Inside thE it shows the place round its
//     tube's OTHER mouth (FAR VIEW, the same scene copy), the rim dark as a sphere's limb. No ring of light: the bending
//     is what says a tunnel is there (Yash, 2026-12-03: "don't keep those glowy rings in the opening. Rather, the
//     distortion itself should be an indication that there is a tunnel").
//   - THE THROAT (riding, _MWThroat*, _MWRing*, _MWHull; Yash, 2026-12-03, after flying the first try: "It's too
//     distorted inside the tunnel, we can make it more transparent ... like an underwater aquarium tunnel, just a
//     refraction of tunnel's glass surface (can be little more jelly like)"): a camera inside a tube looks out through
//     CLEAR GLASS. Each pixel finds where it meets the tube's wall (a loop over 16 rings of the wall, no march) and sees
//     the world just behind that place, shifted a little by the glass: hardly at all where the wall faces you, more where
//     you look along it (the far wall), with slow jelly ripples standing in the tube so they stream past, a slight
//     twist, and the glass's tint and a little dimming growing with how thick the glass looks there. The way out is the
//     world, as it is. The riders in the tube are kept as they are. One read of the scene copy per pixel. An eye diving
//     at a mouth is eased into this view before it crosses (the approach). Leaving throws one ripple out from the
//     centre (the POP).
//   - its DOMAIN TINT (_MWTubeTint): a faint wash through the wall. No fog.
// Comfort's Distortion intensity and every speed cap are folded in on the C# side. A vessel in front of a tube or a mouth
// is not bent. History and how to restore each earlier look: Docs/Shaders/WORMHOLE_SHADERS.md (the grid wall of
// 2026-11-22, the Einstein ring / forming flare and the wound universe: sections 19 and 20).
Shader "CosmicShore/SolitonTunnel"
{
    Properties
    {
        // The light off the wall (the glint), the sRGB encoding of the studio's (1, 0.98, 0.95): Unity reads a Color
        // into linear, so the shader sees the studio's numbers, and the world colour trace repaints it from the worn
        // colour set (Garrett, 2026-11-10, LOCKED: every colour comes from the colour set).
        _MWGlintColour ("Glint", Color) = (1, 0.9911565, 0.977691562, 1)
    }

    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Transparent" "Queue" = "Transparent+50" "IgnoreProjector" = "True" }

        Pass
        {
            Name "SolitonTunnel"
            Tags { "LightMode" = "SolitonTunnel" }
            ZWrite Off
            ZTest Always
            Cull Off
            Blend Off

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex MeerkatLensVert
            #pragma fragment MeerkatLensFrag
            // lens worker stand-in: march-free wall bend (SolitonTunnelStandin.hlsl), on while not riding a tube
            #pragma multi_compile_local _ _MW_STANDIN

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"

            #define MEERKAT_LENS_MAX_TUBES 4
            #define MEERKAT_LENS_PATH 25
            #define MEERKAT_FIELD_STEPS 256
            #define MW_PI 3.14159265
            #define MW_GRAZE 0.9      // a grazing crossing bends nearly as much as a square one (the Tube Lens Lab's 0.9)
            // A tube the eye is inside past MW_RIDE_SKIP draws no wall from outside (the throat draws it); the march-free
            // wall cannot draw a tube from inside at all, so there any insideness skips it.
            #if defined(_MW_STANDIN)
            #define MW_RIDE_SKIP 0.0
            #else
            #define MW_RIDE_SKIP 0.5
            #endif
            #define MW_RINGS 16
            // RIDING (the glass tube): where you look along the wall its glass is thickest; there it keeps this share of the
            // world's light (the rest is lost over _MWThroat.x)
            #define MW_DEEP 0.75
            // ...and the glass's own tint shows this much where the wall faces you, rising to all of it along the wall
            #define MW_TINT_NEAR 0.3
            // the wall's rim and glint (from outside) fade out over this share of the tube at each opening
            #define MW_LIP_CLEAR 0.18
            #define MW_HULLS 4
            #define MW_FAR_FIELD 0.45   // how wide a field of the far side a mouth shows (screen heights at its rim)

            // x the camera's aspect, y how far the eye is inside a tube (0..1), z that tube's steady centre (screen heights),
            // w tubes in the bank
            float4 _MWView;

            // Per tube (SolitonTunnelLensPass.ContourTubesFor): world to its own frame (the way in at the origin, its first
            // heading +z, its bend toward +x), its shape (L, kind: 0 tunnel / 1 network channel, eye inside 0..1, throat), its live window
            // (s0, s1, fade, mouth), a bounding sphere (world centre, radius), and its centreline as MEERKAT_LENS_PATH points
            // at even steps of s: a tunnel's (x across, z ahead, s, how far it has turned), a channel's (x, y, z, radius) with its
            // carried normal in _MWTubeNorm; and its domain tint (rgb, a strength).
            float4x4 _MWTubeW2L[MEERKAT_LENS_MAX_TUBES];
            float4 _MWTubeShape[MEERKAT_LENS_MAX_TUBES];
            float4 _MWTubeWin[MEERKAT_LENS_MAX_TUBES];
            float4 _MWTubeBound[MEERKAT_LENS_MAX_TUBES];
            float4 _MWTubePath[MEERKAT_LENS_MAX_TUBES * MEERKAT_LENS_PATH];
            float4 _MWTubeNorm[MEERKAT_LENS_MAX_TUBES * MEERKAT_LENS_PATH];
            float4 _MWTubeTint[MEERKAT_LENS_MAX_TUBES];
            // The look per kind (tunnel 0..4, network 5..9; SolitonTunnelLensPass.PackLook):
            //   +0 bend (rad per crossing), lens, wall inside, wall outside (x local radius)
            //   +1 wobble, wobble waves, wobble phase, -
            //   +2 rim, rim tightness, glint, glow
            //   +3 -
            //   +4 inside bend, inside wobble, steady centre, -
            float4 _MWLook[10];
            float4 _MWCamPos;   // xyz the eye, w tan(fov / 2)
            float4 _MWCamR;
            float4 _MWCamU;
            float4 _MWCamF;
            float4 _MWLightDir;   // xyz toward the main light, w its strength (0: no glint)
            float4 _MWGlintColour;   // the glint's colour (the material's)

            // The mouths (SolitonTunnelLensPass.ScreenWells): C (x, y screen heights from the centre, y up; z depth; w the
            // mouth's world radius, the foreground margin), P (x Einstein angle thE in screen heights, y lens strength,
            // z unused, w throat shadow).
            #define MEERKAT_LENS_MAX_WELLS 8
            float4 _MWWellC[MEERKAT_LENS_MAX_WELLS];
            float4 _MWWellP[MEERKAT_LENS_MAX_WELLS];
            // x mouths in the bank, z the throat's wave phase (y, w unused)
            float4 _MWHole;
            // F per mouth: xy its tube's OTHER mouth on screen (screen heights), z how much of the far side it shows (0: none)
            float4 _MWWellF[MEERKAT_LENS_MAX_WELLS];
            // Riding (SolitonTunnelLensPass.Throat): x the distance over which the glass looks thick (u), y the length of
            // one jelly ripple along the tube (u), z the glass's film of tint, w how far into the tube's view the eye is
            // (0..1: 1 inside; rising on the dive at a mouth);
            // 2: x the glass's refraction (x the ring's radius, where you look along the wall), y unused, z the exit
            // pop's strength now, w its radius now;
            // 3: x the ripples' depth, y the glass's twist at its middle (rad, signed by the way you ride), z 1 when the
            // tube's end ahead is a mouth, w the camera's focal length (screen heights); Tint: the ridden tube's.
            float4 _MWThroat;
            float4 _MWThroat2;
            float4 _MWThroat3;
            float4 _MWThroatTint;
            // The ridden tube's wall as rings ahead of the eye, nearest first, the last at the tube's end: C xy the ring's
            // centre on screen, z its radius (screen heights); S x how far along the tube it is (u), y how far ahead of
            // the eye (u).
            float4 _MWRingC[MW_RINGS];
            float4 _MWRingS[MW_RINGS];
            // The riders in the ridden tube: xy on screen, z the radius of the disc kept in sight, w its depth (0: none).
            float4 _MWHull[MW_HULLS];

            TEXTURE2D(_MeerkatSceneColor);

            struct Attributes { uint vertexID : SV_VertexID; };
            struct Varyings { float4 positionCS : SV_POSITION; };

            // ---- the tube's wall ----
            struct MWTQ { float d; float u; float phi; float r; float drds; float scale; float3 n; float3 T; };

            // The wall of tube i near world point pw: signed distance (- inside, + outside; past a live mouth, the distance to
            // its lip), the way along its live window u, the angle round it, its radius and slope, and its frame (local).
            // A network channel (Shape.y 1): a 3D polyline at even steps of s, each point (x, y, z, radius) in its own frame.
            MWTQ MWChannel(int i, float3 p, float L, float s0, float s1)
            {
                MWTQ q;
                int base0 = i * MEERKAT_LENS_PATH;
                float seg = L / (MEERKAT_LENS_PATH - 1);
                float best = 1e30, s = 0.0;
                for (int j = 0; j < MEERKAT_LENS_PATH - 1; j++)
                {
                    float4 pa = _MWTubePath[base0 + j], pb = _MWTubePath[base0 + j + 1];
                    float3 ab = pb.xyz - pa.xyz;
                    float ll = max(dot(ab, ab), 1e-6), t = dot(p - pa.xyz, ab) / ll;
                    float tc = saturate(t);
                    float3 cc = pa.xyz + ab * tc;
                    float dd = dot(p - cc, p - cc);
                    if (dd < best)
                    {
                        best = dd;
                        float tu = (j == 0 && t < 0.0) || (j == MEERKAT_LENS_PATH - 2 && t > 1.0) ? t : tc;
                        s = (j + tu) * seg;
                    }
                }
                float sc = clamp(s, s0, s1), fj = saturate(sc / L) * (MEERKAT_LENS_PATH - 1);
                int jj = min((int)fj, MEERKAT_LENS_PATH - 2);
                float tj = fj - jj;
                float4 qa = _MWTubePath[base0 + jj], qb = _MWTubePath[base0 + jj + 1];
                float3 c = lerp(qa.xyz, qb.xyz, tj), dT = qb.xyz - qa.xyz;
                float3 T = dot(dT, dT) > 1e-10 ? normalize(dT) : float3(0.0, 0.0, 1.0);
                float3 N = lerp(_MWTubeNorm[base0 + jj].xyz, _MWTubeNorm[base0 + jj + 1].xyz, tj);
                N = N - dot(N, T) * T;
                N = dot(N, N) > 1e-10 ? normalize(N) : normalize(cross(T, abs(T.y) < 0.9 ? float3(0.0, 1.0, 0.0) : float3(1.0, 0.0, 0.0)));
                float3 Bn = cross(T, N);
                float span = max(1e-3, s1 - s0);
                q.r = lerp(qa.w, qb.w, tj);
                q.drds = (qb.w - qa.w) / max(seg, 1e-3);
                q.u = (sc - s0) / span;
                float3 vv = p - c; float h = dot(vv, T); float3 vr = vv - h * T; float rho = length(vr);
                q.n = rho > 1e-5 ? vr / rho : N;
                q.d = (s >= s0 && s <= s1) ? rho - q.r : length(float2(h, rho - q.r));
                q.T = T;
                q.phi = atan2(dot(q.n, Bn), dot(q.n, N));
                q.scale = 1.0;   // the polyline carries no bend radius: the inside of a bend is not shortened
                return q;
            }

            MWTQ MWTube(int i, float3 pw)
            {
                MWTQ q;
                float3 p = mul(_MWTubeW2L[i], float4(pw, 1.0)).xyz;
                float L = max(_MWTubeShape[i].x, 1e-3);
                float b0 = _MWTubeShape[i].w, m0 = _MWTubeWin[i].w;
                float s0 = _MWTubeWin[i].x, s1 = _MWTubeWin[i].y;
                if (_MWTubeShape[i].y > 0.5) return MWChannel(i, p, L, s0, s1);
                // round 22: the nearest point on the centreline (the arc's polyline, in the x-z plane); past the way in or out,
                // s runs on along the end's heading
                int base0 = i * MEERKAT_LENS_PATH;
                float best = 1e30, s = 0.0;
                for (int j = 0; j < MEERKAT_LENS_PATH - 1; j++)
                {
                    float4 pa = _MWTubePath[base0 + j], pb = _MWTubePath[base0 + j + 1];
                    float3 a3 = float3(pa.x, 0.0, pa.y), ab = float3(pb.x - pa.x, 0.0, pb.y - pa.y);
                    float ll = max(dot(ab, ab), 1e-6), t = dot(p - a3, ab) / ll;
                    float tc = saturate(t);
                    float3 cc = a3 + ab * tc;
                    float dd = dot(p - cc, p - cc);
                    if (dd < best)
                    {
                        best = dd;
                        float tu = (j == 0 && t < 0.0) || (j == MEERKAT_LENS_PATH - 2 && t > 1.0) ? t : tc;
                        s = lerp(pa.z, pb.z, tu);
                    }
                }
                // the point at s clamped to the live window, its heading and how sharply it turns there
                float sc = clamp(s, s0, s1), fj = saturate(sc / L) * (MEERKAT_LENS_PATH - 1);
                int jj = min((int)fj, MEERKAT_LENS_PATH - 2);
                float tj = fj - jj;
                float4 qa = _MWTubePath[base0 + jj], qb = _MWTubePath[base0 + jj + 1];
                float dTurn = qb.w - qa.w, ac = qa.w + dTurn * tj;
                float invR = dTurn / max(qb.z - qa.z, 1e-3);   // the turn per unit length (1 / radius)
                // between two points the centreline is a circle's arc from the first's heading to the second's (the chord
                // alone would cut inside the curve)
                float3 c = abs(dTurn) > 1e-5
                    ? float3(qa.x + (cos(qa.w) - cos(ac)) / invR, 0.0, qa.y + (sin(ac) - sin(qa.w)) / invR)
                    : float3(lerp(qa.x, qb.x, tj), 0.0, lerp(qa.y, qb.y, tj));
                float3 T = float3(sin(ac), 0.0, cos(ac)), N = float3(cos(ac), 0.0, -sin(ac));
                // SolitonTunnelShapeMath.Radius: a hyperboloid over the live window, narrower while the window is short
                float span = max(1e-3, s1 - s0), k = min(1.0, span / L), b = b0 * k, M = max(b, m0 * k), w = 2.0 * (sc - s0) / span - 1.0;
                q.r = sqrt(b * b + (M * M - b * b) * w * w);
                q.drds = (M * M - b * b) * w * 2.0 / (span * max(q.r, 1e-4));
                q.u = (sc - s0) / span;
                float3 vv = p - c; float h = dot(vv, T); float3 vr = vv - h * T; float rho = length(vr);
                q.n = rho > 1e-5 ? vr / rho : N;
                q.d = (s >= s0 && s <= s1) ? rho - q.r : length(float2(h, rho - q.r));
                q.T = T;
                float cn = dot(q.n, N);
                q.phi = atan2(q.n.y, cn);
                q.scale = 1.0 - q.r * cn * invR;   // the inside of a bend is shorter than the outside
                return q;
            }

            float3 MWToWorld(int i, float3 v) { return mul(v, (float3x3)_MWTubeW2L[i]); }
            int MWKind(int i) { return _MWTubeShape[i].y > 0.5 ? 5 : 0; }
            // the shell's fall-off, quintic (1 at the wall, 0 at its edges), and its slope
            float MWProf(float t) { t = saturate(t); return t * t * t * (t * (6.0 * t - 15.0) + 10.0); }
            float MWProfD(float t) { t = saturate(t); float a = t * (1.0 - t); return 30.0 * a * a; }
            // the jelly breathing: slow swells running along the tube, a little uneven round it (never below 0)
            float MWWobble(MWTQ q, float4 l1, float amount)
            {
                return 1.0 + amount * sin(2.0 * MW_PI * (q.u * l1.y - l1.z) + 0.6 * sin(2.0 * q.phi));
            }
            // the field on the wall (local): along the tube, tilted by the flare and the bend
            float3 MWFieldDir(MWTQ q) { return normalize(q.T * q.scale + q.drds * q.n); }

            // The screen offset the tubes give this pixel (p: screen heights from the centre, y up), zero when its ray meets no
            // shell or an opaque thing stands in front of the first shell it meets.
            // The layer: what the bent ray met on its way through the shells: x how much shell (graded), y the rim (the same,
            // weighted by how much it grazed), z the glint, w how much of it was a network; u its way along (weighted), phi
            // round; tint the domain tint met (rgb x strength, a strength; weighted the same).
            struct MWLayer { float4 a; float u; float phi; float4 tint; };
            static MWLayer g_mwLayer;

            float2 MWContour(float2 p, float sceneZ)
            {
                g_mwLayer.a = float4(0.0, 0.0, 0.0, 0.0); g_mwLayer.u = 0.0; g_mwLayer.phi = 0.0;
                g_mwLayer.tint = float4(0.0, 0.0, 0.0, 0.0);
                int n = (int)_MWView.w;
                float3 camF = _MWCamF.xyz, ro = _MWCamPos.xyz;
                float th2 = 2.0 * _MWCamPos.w;
                float3 rd = normalize(camF + _MWCamR.xyz * (p.x * th2) + _MWCamU.xyz * (p.y * th2));
                float tStart = 1e20;
                for (int i = 0; i < MEERKAT_LENS_MAX_TUBES; i++)
                {
                    if (i >= n) break;
                    if (_MWTubeShape[i].z > MW_RIDE_SKIP) continue;   // the tube you ride: the throat draws it
                    float3 oc = ro - _MWTubeBound[i].xyz;
                    float b = dot(oc, rd), cc = dot(oc, oc) - _MWTubeBound[i].w * _MWTubeBound[i].w, disc = b * b - cc;
                    if (disc < 0.0 || (cc > 0.0 && b > 0.0)) continue;
                    tStart = min(tStart, max(0.0, -b - sqrt(disc)));
                }
                if (tStart > 1e19) return float2(0.0, 0.0);
                float3 pos = ro + rd * tStart, dir = rd;
                float travel = tStart, entry = -1.0;
                [loop]
                for (int it = 0; it < MEERKAT_FIELD_STEPS; it++)
                {
                    float stp = 1e20;
                    float3 dd = float3(0.0, 0.0, 0.0);
                    bool inShell = false;
                    float4 la = float4(0.0, 0.0, 0.0, 0.0), lt = float4(0.0, 0.0, 0.0, 0.0); float lu = 0.0, lphi = 0.0;
                    for (int j = 0; j < MEERKAT_LENS_MAX_TUBES; j++)
                    {
                        if (j >= n) break;
                        if (_MWTubeShape[j].z > MW_RIDE_SKIP) continue;
                        MWTQ q = MWTube(j, pos);
                        int k = MWKind(j);
                        float4 l0 = _MWLook[k], l1 = _MWLook[k + 1], l4 = _MWLook[k + 4];
                        float th = (q.d > 0.0 ? l0.w : l0.z) * q.r, ad = abs(q.d), hmin = max(max(0.02, 0.008 * q.r), 0.2 * th);
                        if (ad < th)
                        {
                            inShell = true;
                            float eye = _MWTubeShape[j].z;   // riding this tube: its calmer inside numbers
                            float bendK = lerp(1.0, l4.x, eye), wob = l1.x * lerp(1.0, l4.y, eye);
                            float3 nW = MWToWorld(j, q.n);
                            float across = max(abs(dot(dir, nW)), 0.12);   // grazing: the field barely changes along the wall
                            float sj = clamp(th / (7.0 * across), 0.02, max(th * 1.2, 0.02));
                            if (wob > 0.0) sj = min(sj, (_MWTubeWin[j].y - _MWTubeWin[j].x) / max(l1.y, 0.5) / 16.0);
                            stp = min(stp, sj);
                            float t = 1.0 - ad / th;
                            float shape = MWWobble(q, l1, wob) * _MWTubeWin[j].z;
                            float wgt = MWProf(t) * shape;
                            float graze = lerp(1.0, across, MW_GRAZE) * bendK;
                            // bend: pull the ray along the tube
                            float3 F = MWToWorld(j, MWFieldDir(q));
                            dd += (F - dot(F, dir) * dir) * (l0.x / max(0.5 * (l0.z + l0.w) * q.r, 1e-3) * graze * wgt);
                            // lens: the shell's own gradient (its slope across the wall, along the normal)
                            float3 g = nW * (-MWProfD(t) * sign(q.d) / th * shape);
                            dd += l0.y * graze * (g - dot(g, dir) * dir);
                            // the layer
                            float lw = wgt / max(th, 1e-3);
                            float gr = 1.0 - abs(dot(dir, nW));
                            float3 hv = normalize(_MWLightDir.xyz - dir);
                            float network = k > 0 ? 1.0 : 0.0;
                            float4 l2 = _MWLook[k + 2];
                            float lip = smoothstep(0.0, MW_LIP_CLEAR, min(q.u, 1.0 - q.u));   // no light round an opening
                            la += lw * float4(1.0, pow(max(gr, 0.0), l2.y) * lip, pow(saturate(abs(dot(nW, hv))), 48.0) * lip, network);
                            lu += lw * q.u; lphi += lw * q.phi;
                            float4 tt = _MWTubeTint[j];
                            lt += lw * float4(tt.rgb * tt.a, tt.a);
                        }
                        else stp = min(stp, max((ad - th) * 0.85, hmin));
                    }
                    if (inShell)
                    {
                        if (entry < 0.0) entry = travel * dot(rd, camF);
                        dir = normalize(dir + dd * stp);
                        if (travel * dot(rd, camF) < sceneZ)   // the layer behind an opaque thing is hidden by it
                        {
                            g_mwLayer.a += la * stp; g_mwLayer.u += lu * stp; g_mwLayer.phi += lphi * stp; g_mwLayer.tint += lt * stp;
                        }
                    }
                    pos += dir * stp; travel += stp;
                    bool done = true;   // outside every tube's bounds, heading away from each
                    for (int m = 0; m < MEERKAT_LENS_MAX_TUBES; m++)
                    {
                        if (m >= n) break;
                        if (_MWTubeShape[m].z > MW_RIDE_SKIP) continue;
                        float3 rel = pos - _MWTubeBound[m].xyz;
                        if (dot(rel, rel) <= _MWTubeBound[m].w * _MWTubeBound[m].w || dot(rel, dir) <= 0.0) done = false;
                    }
                    if (done) break;
                }
                if (entry < 0.0 || sceneZ < entry - 0.5)   // no shell met, or something opaque in front of it
                {
                    g_mwLayer.a = float4(0.0, 0.0, 0.0, 0.0);
                    g_mwLayer.tint = float4(0.0, 0.0, 0.0, 0.0);
                    return float2(0.0, 0.0);
                }
                float fz = max(dot(dir, camF), 1e-3);
                float2 landed = float2(dot(dir, _MWCamR.xyz), dot(dir, _MWCamU.xyz)) / (fz * th2);
                float2 off = landed - p;
                float len = length(off);
                return len > 2.0 ? off * (2.0 / len) : off;
            }

            #if defined(_MW_STANDIN)
            #include "SolitonTunnelStandin.hlsl"
            #endif

            float3 MWScene(float2 s, float aspect)
            {
                float2 suv = s / float2(aspect, 1.0) + 0.5;
                suv = 1.0 - abs(1.0 - abs(suv));
                return SAMPLE_TEXTURE2D_LOD(_MeerkatSceneColor, sampler_LinearClamp, suv, 0).rgb;
            }

            // The mouths: a point-mass lens round each (the scene at th - thE^2 / th, softened at the centre, fading out by
            // 3 thE) and the throat's shadow. No light is added: the bending alone shows the mouth. FAR VIEW: inside thE the
            // mouth shows the place round its tube's other mouth - far.xy where to sample the scene copy (the far mouth's
            // place on screen, plus this pixel's place in the disk squared out to a wide field: the middle magnified, the
            // far side's whole sky crowding the rim, as a wormhole's does), far.z how much, far.w its shade (the rim dark,
            // a sphere's limb).
            float2 MWWells(float2 p, float sceneZ, inout float shadow, inout float4 far)
            {
                float2 disp = float2(0.0, 0.0);
                int n = (int)_MWHole.x;
                for (int i = 0; i < MEERKAT_LENS_MAX_WELLS; i++)
                {
                    if (i >= n) break;
                    float4 c = _MWWellC[i], w = _MWWellP[i];
                    if (sceneZ < c.z - c.w) continue;   // something in front of the mouth is not bent
                    float2 d = p - c.xy;
                    float r = length(d), te = max(w.x, 1e-5);
                    float x = r / (3.0 * te);
                    if (x >= 1.0) continue;
                    float m = (1.0 - x * x); m *= m;
                    float2 dir = d / max(r, 1e-6);
                    float soft = 0.15 * te;
                    disp -= dir * (w.y * te * te * r / (r * r + soft * soft)) * m;
                    float4 fv = _MWWellF[i];
                    shadow = max(shadow, w.w * (1.0 - saturate(fv.z)) * (1.0 - smoothstep(0.15 * te, 0.6 * te, r)));
                    if (fv.z > 0.0 && r < te)
                    {
                        float u = r / te;
                        float amount = fv.z * (1.0 - smoothstep(0.82, 1.0, u));
                        if (amount > far.z)
                            far = float4(fv.xy + dir * (u * u * MW_FAR_FIELD), amount, 1.0 - w.w * u * u * u);
                    }
                }
                return disp;
            }

            // Leaving a tube: one ripple thrown out from the middle of the screen (space closing behind you).
            float2 MWPop(float2 p)
            {
                if (_MWThroat2.z <= 0.0) return float2(0.0, 0.0);
                float r = length(p), k = (r - _MWThroat2.w) / 0.12;
                return p / max(r, 1e-4) * (-_MWThroat2.z * exp(-k * k));
            }

            // RIDING: what a camera inside a tube sees - the world through clear glass (an aquarium tunnel).
            // The wall is given as MW_RINGS rings ahead of the eye (_MWRingC / _MWRingS), each a circle on screen; they
            // shrink with distance and slide sideways where the tube bends. This pixel's ray meets the wall between the last
            // ring it is inside and the first it is outside: lam (0 at the eye, 1 at the tube's end), s along the tube, d
            // ahead and the ring's radius on screen r. A pixel inside every ring looks straight out of the tube's end.
            //   - graze: how much the eye looks ALONG the wall there rather than through it (0 facing it, 1 along it),
            //     from the ring's apparent size: 1 / sqrt(1 + (r / focal)^2).
            //   - the wall shows the scene copy just behind that place, pushed out from the ring's centre by the glass,
            //     (_MWThroat2.x) x r x graze^2, rippled by the jelly (waves _MWThroat.y u long, _MWThroat3.x deep, standing
            //     in the tube so they stream past; each brightens and dims the glass a little, as a lens does) and turned a
            //     little round the tube (_MWThroat3.y). Thicker-looking glass dims (MW_DEEP over _MWThroat.x) and tints.
            //   - the way out: the world as it is, its rim drawn out a touch by the glass's edge.
            //   - riders: a scene pixel inside a rider's disc AND within its sphere's depths is that rider (or its cargo
            //     beside it): it is shown as it is. Where the glass would read inside a rider's disc it reads the world
            //     unbent instead (a rider is inside the glass, so it is never refracted).
            float3 MWInside(float2 p, float sceneZ, float aspect)
            {
                float gPrev = length(p - _MWRingC[0].xy) - _MWRingC[0].z;
                int hit = MW_RINGS;
                float t = 0.0;
                for (int k = 1; k < MW_RINGS; k++)
                {
                    float g = length(p - _MWRingC[k].xy) - _MWRingC[k].z;
                    if (hit == MW_RINGS)
                    {
                        if (g > 0.0) { hit = k; t = gPrev < 0.0 ? saturate(gPrev / (gPrev - g)) : 0.0; }
                        else gPrev = g;
                    }
                }
                float refr = _MWThroat2.x;
                float2 E = _MWRingC[MW_RINGS - 1].xy;
                float Re = max(_MWRingC[MW_RINGS - 1].z, 1e-4);
                float2 src;
                float shade = 1.0, film = 0.0, wall = 0.0;
                if (hit == MW_RINGS && _MWThroat3.z > 0.5)
                {
                    // out of the tube's end: the world as it is, its rim drawn out a touch by the glass's edge
                    float2 v = p - E;
                    float x = saturate(length(v) / Re); x *= x;
                    src = E + v * (1.0 + refr * x * x);
                }
                else
                {
                    int k1 = min(hit, MW_RINGS - 1);
                    float tt = hit == MW_RINGS ? 1.0 : t;
                    float4 A = _MWRingS[k1 - 1], B = _MWRingS[k1];
                    float2 c = lerp(_MWRingC[k1 - 1].xy, _MWRingC[k1].xy, tt);
                    float r = lerp(_MWRingC[k1 - 1].z, _MWRingC[k1].z, tt);
                    float2 q = p - c;
                    float rho = length(q);
                    float lam = (k1 - 1 + tt) / (MW_RINGS - 1);
                    float s = lerp(A.x, B.x, tt), d = lerp(A.y, B.y, tt);
                    float rf = r / max(_MWThroat3.w, 1e-3);
                    float graze = rsqrt(1.0 + rf * rf);
                    // the jelly: still in the tube, calmer with distance (far ones would shimmer) and toward the way out
                    float len = max(_MWThroat.y, 4.0);
                    float ph = 2.0 * MW_PI * (s / len - _MWHole.z);
                    float amp = _MWThroat3.x * (1.0 - lam) / (1.0 + d * d / (9.0 * len * len));
                    // the twist: none at the eye, none at the way out, most half way
                    float tw = _MWThroat3.y * sin(MW_PI * lam);
                    float cs = cos(tw), sn = sin(tw);
                    float2 e = rho > 1e-5 ? q / rho : float2(1.0, 0.0);
                    e = float2(e.x * cs - e.y * sn, e.x * sn + e.y * cs);
                    src = c + e * (rho + r * (refr * graze * graze + amp * sin(ph)));
                    // a rider is inside the glass, not behind it: round a rider the world is read unbent, so no
                    // copy of its hull is refracted and nothing is dragged toward it
                    for (int j = 0; j < MW_HULLS; j++)
                    {
                        float4 Hj = _MWHull[j];
                        if (Hj.w > 0.0 && length(src - Hj.xy) < Hj.z) src = p;
                    }
                    // the glass's tint and dimming give way to the clear way out over the tube's last stretch
                    float edge = 1.0 - smoothstep(0.8, 1.0, lam);
                    float thick = (1.0 - exp(-d / max(_MWThroat.x, 1.0))) * graze * edge;
                    shade = lerp(1.0, MW_DEEP, thick) * (1.0 + 2.0 * amp * cos(ph));
                    film = _MWThroat.z * thick * (1.0 + 3.0 * amp * cos(ph));
                    wall = lerp(MW_TINT_NEAR, 1.0, graze) * edge;
                }
                float3 col = MWScene(src, aspect) * shade;
                // the glass's tint, as a wall gives it from outside, and its film
                float3 tint = _MWThroatTint.rgb;
                col = lerp(col, col * lerp(float3(1.0, 1.0, 1.0), tint * 1.25, 0.6) + tint * 0.03, saturate(_MWThroatTint.a) * wall);
                col += tint * film;
                float rider = 0.0;
                for (int h = 0; h < MW_HULLS; h++)
                {
                    float4 H = _MWHull[h];
                    if (H.w <= 0.0) continue;
                    float reach = H.z * H.w / max(_MWThroat3.w, 1e-3);   // the sphere's radius (u)
                    rider = max(rider, (1.0 - smoothstep(0.85 * H.z, H.z, length(p - H.xy))) * step(abs(sceneZ - H.w), reach));
                }
                if (rider > 0.0) col = lerp(col, MWScene(p, aspect), rider);
                return col;
            }

            // The bent scene (one sample), darkened in a throat, washed by the domain tint through the wall, then the wall's
            // own faint light along the tube (rim, glint, glow; none round an opening).
            half4 MWShade(float2 p, float2 disp, float aspect, float shadow, float4 far)
            {
                float4 L = g_mwLayer.a;
                float od = L.x;
                if (dot(disp, disp) < 1e-12 && od < 1e-4 && shadow <= 0.0 && far.z <= 0.0 && _MWThroat.w <= 0.0) discard;
                // partly inside a tube (crossing its wall): the middle of the screen stays still (comfort)
                if (_MWView.y > 0.0 && _MWView.z > 0.0)
                    disp *= lerp(1.0, smoothstep(0.4 * _MWView.z, _MWView.z, length(p)), _MWView.y);
                float3 col = float3(0.0, 0.0, 0.0);
                if (far.z < 0.999) col = MWScene(p + disp, aspect) * (1.0 - shadow);
                if (far.z > 0.0)   // a mouth's far view: the place round its other mouth
                {
                    float3 fc = MWScene(far.xy, aspect) * far.w;
                    col = far.z >= 0.999 ? fc : lerp(col, fc, far.z);
                }
                if (od < 1e-4) return half4(col, 1.0);
                float layer = 1.0 - exp(-od);
                float net = saturate(L.w / od);              // the share of it that was a network channel (its own numbers)
                float rim = 1.0 - exp(-L.y), glint = 1.0 - exp(-L.z);
                float4 l2 = lerp(_MWLook[2], _MWLook[7], net);
                // the domain tint: its colour (strength-weighted) and how strongly it was met
                float tintK = saturate(g_mwLayer.tint.a / od);
                float3 tintC = g_mwLayer.tint.a > 1e-5 ? g_mwLayer.tint.rgb / g_mwLayer.tint.a : float3(1.0, 1.0, 1.0);
                col = lerp(col, col * lerp(float3(1.0, 1.0, 1.0), tintC * 1.25, 0.6) + tintC * 0.03, tintK * layer);
                float3 film = lerp(float3(1.0, 1.0, 1.0), tintC, tintK);
                col += film * (l2.w * layer + l2.x * rim);                             // the wall's glow and rim
                col += _MWLightDir.w * l2.z * glint * _MWGlintColour.rgb;             // the light off the wall
                return half4(col, 1.0);
            }

            Varyings MeerkatLensVert(Attributes input)
            {
                Varyings output;
                output.positionCS = GetFullScreenTriangleVertexPosition(input.vertexID);
                return output;
            }

            half4 MeerkatLensFrag(Varyings input) : SV_Target
            {
                if (_MWView.w < 0.5) discard;   // no tube in the bank: the pixel keeps what the camera drew
                float2 uv = GetNormalizedScreenSpaceUV(input.positionCS);
                float aspect = _MWView.x;
                float2 p = (uv - 0.5) * float2(aspect, 1.0);
                float sceneZ = LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams);
                // riding: the world through the tube's clear glass; fully inside, nothing else is worked out
                float ride = _MWThroat.w;
                float3 inside = float3(0.0, 0.0, 0.0);
                if (ride > 0.0) inside = MWInside(p, sceneZ, aspect);
                if (ride >= 0.999) return half4(inside, 1.0);
                #if defined(_MW_STANDIN)
                float2 disp = MWContourStandin(p, sceneZ);
                #else
                float2 disp = MWContour(p, sceneZ);
                #endif
                float shadow = 0.0;
                float4 far = float4(0.0, 0.0, 0.0, 1.0);
                disp += MWWells(p, sceneZ, shadow, far);
                disp += MWPop(p);
                half4 outside = MWShade(p, disp, aspect, shadow, far);
                return half4(lerp(outside.rgb, inside, ride), 1.0);   // diving at a mouth, or just out of one: one eases into the other
            }
            ENDHLSL
        }
    }
    FallBack Off
}
