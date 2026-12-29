#!/usr/bin/env python3
"""Prove the SHIPPED PrismDestructionSight.hlsl composes correctly — by compiling and running it.

The Dolphin's Echo Sight became visible to every player on 2026-08-19: your own cone still paints
in the pale cool cast, and every OTHER pilot's cone paints in their domain colour. That turned one
volume test into a priority rule over up to five sources, and three of its properties are the kind
that read as obviously true and are not:

  1. YOUR OWN SIGHT IS UNCHANGED. A prism your cone covers must be painted exactly as it was before
     peers existed — not "within a pixel", exactly, including when four rivals are aiming at the
     same prism. The first version of the rewrite ran every source (yours included) through one
     weighted average, which is algebraically identity-preserving for a single source and was NOT
     bit-identical: x/x*x rounds. This script caught that at 3,381 samples in 89,301.
  2. OVERLAPPING PEERS DO NOT BRIGHTEN. Four Dolphins is the roster of both Dolphin-only modes and
     their cones overlap constantly, so the peer channel blends HUE at the brightness of the
     strongest single contributor. Summing would blow the arena out to white exactly where the
     fight is thickest.
  3. THE IDLE PATH IS INERT. Nothing published anywhere must leave the graph's colour untouched.
  4. A GATED LIGHT REACHES ONE DOMAIN'S MASS. The explosion passthrough says "that blast went
     through here and SPARED this", which is only true of mass it declined to touch, so it gates
     its light to its own domain — while the two AIM producers must stay ungated, because their
     whole sentence is about mass their owner does not own. The gate's negative control is the
     same light with the gate cleared, which has to light everything again.

Static reading cannot settle any of the three, so this runs the real thing: it translates the
shipped HLSL into compilable C++ with the smallest possible edit set (strip the [loop] attribute,
turn .xyz/.rgb swizzles into accessors, make the out parameter a reference), compiles it with
clang++, and executes it against a transcription of the pre-change function. What is measured is
the shipped file, not a paraphrase of it — the /asset-surgery 4.5c contract.

Usage:  python3 Tools/Shaders/verify_prism_sight_composition.py [--keep]
Exit 0 on pass. Needs clang++; nothing else, and no Unity.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HLSL = os.path.join(ROOT, "Assets/_Graphics/Materials/Graphs/PrismDestructionSight.hlsl")

SHIM = r"""// Minimal HLSL->C++ shim so the SHIPPED PrismDestructionSight.hlsl can be compiled and executed
// by clang++ (/asset-surgery 4.5c). Only what the file actually uses.
#pragma once
#include <cmath>
#include <algorithm>

struct float3 {
    float x=0,y=0,z=0;
    float3(){}
    float3(float a):x(a),y(a),z(a){}
    float3(float a,float b,float c):x(a),y(b),z(c){}
    float3 v3() const { return *this; }
};
struct float4 {
    float x=0,y=0,z=0,w=0;
    float4(){}
    float4(float a,float b,float c,float d):x(a),y(b),z(c),w(d){}
    float3 v3() const { return float3(x,y,z); }
};
static inline float3 operator+(float3 a,float3 b){return float3(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline float3 operator-(float3 a,float3 b){return float3(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline float3 operator*(float3 a,float b){return float3(a.x*b,a.y*b,a.z*b);}
static inline float3 operator*(float a,float3 b){return b*a;}
static inline float3 operator*(float3 a,float3 b){return float3(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float3 operator/(float3 a,float b){return float3(a.x/b,a.y/b,a.z/b);}
static inline float3& operator+=(float3&a,float3 b){a=a+b;return a;}
static inline float dot(float3 a,float3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline float length(float3 a){return std::sqrt(dot(a,a));}
static inline float saturate(float v){return std::min(1.0f,std::max(0.0f,v));}
static inline float clamp(float v,float lo,float hi){return std::min(hi,std::max(lo,v));}
static inline float lerp(float a,float b,float t){return a+(b-a)*t;}
static inline float3 lerp(float3 a,float3 b,float t){return float3(lerp(a.x,b.x,t),lerp(a.y,b.y,t),lerp(a.z,b.z,t));}
using std::pow;
// HLSL is loose about mixing float and double literals (min(total, 1.0)); C++ is not.
static inline float min(float a, float b){return a<b?a:b;}
static inline float min(float a, double b){return a<(float)b?a:(float)b;}
static inline float max(float a, float b){return a>b?a:b;}
static inline float max(float a, double b){return a>(float)b?a:(float)b;}
static inline int   min(int a, int b){return a<b?a:b;}

// The object matrix the whole-prism sample point is read from. The harness drives it.
struct M4 { float _m00=1,_m01=0,_m02=0,_m03=0,_m10=0,_m11=1,_m12=0,_m13=0,_m20=0,_m21=0,_m22=1,_m23=0; };
// The path light's face test (abs, sqrt, smoothstep).
static inline float abs(float v){return std::fabs(v);}
using std::sqrt;
static inline float smoothstep(float a,float b,float x){float t=std::min(1.0f,std::max(0.0f,(x-a)/(b-a)));return t*t*(3.0f-2.0f*t);}
extern M4 g_objectToWorld;
static inline M4 GetObjectToWorldMatrix(){ return g_objectToWorld; }
"""

MAIN = r"""#include "shipped.h"
#include <cstdio>
#include <cstdlib>
#include <random>

M4 g_objectToWorld;

// ---- The function EXACTLY as it stood before the peer channel (git HEAD version), for the
//      identity proof: with no peer sight published the new file must compute the same bits.
static void Reference(float3 PositionWS, float3 Apex, float3 Axis, float3 Gape, float3 Params,
                      float Strength, float3 BaseColor, float3 &Color)
{
    Color = BaseColor;
    float Highlight = 0.0;
    float height = Params.x;
    if (height <= 0.0 || Strength <= 0.0) return;
    float3 samplePos = float3(GetObjectToWorldMatrix()._m03,
                              GetObjectToWorldMatrix()._m13,
                              GetObjectToWorldMatrix()._m23);
    float3 rel = samplePos - Apex;
    float s = dot(rel, Axis);
    if (s <= 0.0 || s > height) return;
    float3 radial = rel - Axis * s;
    float halfLength = Params.z * s;
    float along = dot(radial, Gape);
    float3 offAxis = radial - Gape * clamp(along, -halfLength, halfLength);
    float coreRadius = Params.y * s;
    if (coreRadius <= 0.0) return;
    float d = length(offAxis);
    if (d > coreRadius) return;
    float edge = saturate(d / coreRadius);
    float fill = lerp(PRISM_SIGHT_CORE_FILL, 1.0, pow(edge, PRISM_SIGHT_EDGE_POWER));
    Highlight = fill * Strength;
    Color = BaseColor + PRISM_SIGHT_COLOR * (Highlight * PRISM_SIGHT_GAIN);
}

static std::mt19937 rng(20260819);
static float rnd(float a, float b) { return a + (b-a) * (rng() / (float)rng.max()); }
static float3 rndDir() {
    for(;;){ float3 v(rnd(-1,1),rnd(-1,1),rnd(-1,1)); float l=length(v); if(l>0.1f) return v/l; }
}

int main()
{
    // ---------- 1. IDENTITY: no peer sight published => bit-identical to the old function ----------
    _PrismLitPeerCount = 0.0f;
    int checked = 0, lit = 0, mismatch = 0;
    for (int t = 0; t < 200000; ++t) {
        float3 apex(rnd(-500,500), rnd(-500,500), rnd(-500,500));
        float3 axis = rndDir(), gape = rndDir();
        gape = gape - axis * dot(gape, axis);
        float gl = length(gape); if (gl < 1e-3f) continue; gape = gape / gl;
        float3 params(rnd(-50, 2400), rnd(0.0f, 0.4f), rnd(0.0f, 0.4f));
        float strength = rnd(-0.1f, 1.0f);
        float3 base(rnd(0,1), rnd(0,1), rnd(0,1));
        g_objectToWorld._m03 = apex.x + rnd(-2500,2500);
        g_objectToWorld._m13 = apex.y + rnd(-2500,2500);
        g_objectToWorld._m23 = apex.z + rnd(-2500,2500);
        // bias half the samples to land inside the cone so the lit branch is actually exercised
        if (t % 2 == 0 && params.x > 0) {
            float s = rnd(0.01f, 1.0f) * params.x;
            float3 p = apex + axis * s + gape * (rnd(-1,1) * params.z * s);
            float3 perp(-axis.y, axis.x, axis.z * 0.0f);
            float pl = length(perp); if (pl > 1e-3f) p += (perp / pl) * (rnd(-1,1) * params.y * s);
            g_objectToWorld._m03 = p.x; g_objectToWorld._m13 = p.y; g_objectToWorld._m23 = p.z;
        }
        float3 a, b;
        PrismDestructionSight_float(float3(0,0,0), apex, axis, gape, params, strength, base, 0.0f, 0.0f, a);
        Reference(float3(0,0,0), apex, axis, gape, params, strength, base, b);
        ++checked;
        if (a.x != base.x || a.y != base.y || a.z != base.z) ++lit;
        if (a.x != b.x || a.y != b.y || a.z != b.z) {
            if (++mismatch <= 3)
                printf("  MISMATCH new(%.9g,%.9g,%.9g) ref(%.9g,%.9g,%.9g)\n", a.x,a.y,a.z, b.x,b.y,b.z);
        }
    }
    printf("1. local-only identity : %d samples, %d lit, %d mismatches -> %s\n",
           checked, lit, mismatch, mismatch == 0 ? "EXACT" : "FAIL");

    // ---------- 2. CLAMP: N overlapping sights never exceed one sight's brightness ----------
    // Every source aimed at the same point at full fill.
    float3 apex(0,0,0), axis(0,0,1), gape(0,1,0);
    float3 params(1000.0f, 0.5f, 0.5f);
    g_objectToWorld._m03 = 0; g_objectToWorld._m13 = 0; g_objectToWorld._m23 = 500; // dead centre
    float3 base(0.1f, 0.1f, 0.1f);

    float3 off0(-1,-1,-1); float3 noParams(-1,0,0);
    _PrismLitPeerCount = 1.0f;
    _PrismLitPeerApex[0] = float4(apex.x, apex.y, apex.z, params.x);
    _PrismLitPeerAxis[0] = float4(axis.x, axis.y, axis.z, params.y);
    _PrismLitPeerGape[0] = float4(gape.x, gape.y, gape.z, params.z);
    _PrismLitPeerTint[0] = float4(1.0f, 0.0f, 0.4f, 1.0f);
    float3 one; PrismDestructionSight_float(float3(0,0,0), off0, axis, gape, noParams, 0.0f, base, 0.0f, 0.0f, one);
    float onePeak = max(one.x - base.x, max(one.y - base.y, one.z - base.z));

    float worst = 0.0f;
    for (int n = 1; n <= 4; ++n) {
        _PrismLitPeerCount = (float)n;
        for (int i = 0; i < n; ++i) {
            _PrismLitPeerApex[i] = float4(apex.x, apex.y, apex.z, params.x);
            _PrismLitPeerAxis[i] = float4(axis.x, axis.y, axis.z, params.y);
            _PrismLitPeerGape[i] = float4(gape.x, gape.y, gape.z, params.z);
            _PrismLitPeerTint[i] = float4(1.0f, 0.0f, 0.4f, 1.0f);   // identical: count is the only variable
        }
        float3 c; PrismDestructionSight_float(float3(0,0,0), off0, axis, gape, noParams, 0.0f, base, 0.0f, 0.0f, c);
        float peak = max(c.x - base.x, max(c.y - base.y, c.z - base.z));
        worst = max(worst, peak);
        printf("   %d overlapping peers -> added (%.4f,%.4f,%.4f) peak %.4f\n", n, c.x-base.x, c.y-base.y, c.z-base.z, peak);
    }
    printf("2. peer overlap        : one peer peak %.4f, worst of 1-4 peers %.4f -> %s\n",
           onePeak, worst, worst <= onePeak + 1e-6f ? "BOUNDED (never brighter than one)" : "FAIL (blowout)");

    // ---------- 2b. OWN SIGHT IS EXCLUSIVE: rivals in the same volume cannot recolour it --------
    _PrismLitPeerCount = 4.0f;
    for (int i = 0; i < 4; ++i) {
        _PrismLitPeerApex[i] = float4(apex.x, apex.y, apex.z, params.x);
        _PrismLitPeerAxis[i] = float4(axis.x, axis.y, axis.z, params.y);
        _PrismLitPeerGape[i] = float4(gape.x, gape.y, gape.z, params.z);
        _PrismLitPeerTint[i] = float4(1.0f, 0.0f, 0.0f, 1.0f);
    }
    float3 mineCrowded, mineAlone, refAlone;
    PrismDestructionSight_float(float3(0,0,0), apex, axis, gape, params, 1.0f, base, 0.0f, 0.0f, mineCrowded);
    _PrismLitPeerCount = 0.0f;
    PrismDestructionSight_float(float3(0,0,0), apex, axis, gape, params, 1.0f, base, 0.0f, 0.0f, mineAlone);
    Reference(float3(0,0,0), apex, axis, gape, params, 1.0f, base, refAlone);
    bool exclusive = mineCrowded.x==mineAlone.x && mineCrowded.y==mineAlone.y && mineCrowded.z==mineAlone.z
                  && mineAlone.x==refAlone.x && mineAlone.y==refAlone.y && mineAlone.z==refAlone.z;
    printf("2b. own sight exclusive: mine+4 rivals (%.6f,%.6f,%.6f) vs mine alone (%.6f,%.6f,%.6f) -> %s\n",
           mineCrowded.x,mineCrowded.y,mineCrowded.z, mineAlone.x,mineAlone.y,mineAlone.z,
           exclusive ? "IDENTICAL (and equals pre-change)" : "FAIL");

    // ---------- 3. PEER-ONLY: a rival's sight lights mass with nobody holding locally ----------
    _PrismLitPeerCount = 1.0f;
    _PrismLitPeerApex[0] = float4(apex.x, apex.y, apex.z, params.x);
    _PrismLitPeerAxis[0] = float4(axis.x, axis.y, axis.z, params.y);
    _PrismLitPeerGape[0] = float4(gape.x, gape.y, gape.z, params.z);
    _PrismLitPeerTint[0] = float4(1.0f, 0.15f, 0.15f, 1.0f);   // a Ruby-ish signal colour
    float3 peerOnly; float3 off(-1,-1,-1);
    PrismDestructionSight_float(float3(0,0,0), off, axis, gape, float3(-1,0,0), 0.0f, base, 0.0f, 0.0f, peerOnly);
    printf("3. peer with no own    : added (%.4f,%.4f,%.4f) -> %s\n",
           peerOnly.x-base.x, peerOnly.y-base.y, peerOnly.z-base.z,
           (peerOnly.x - base.x) > (peerOnly.z - base.z) ? "TINTED BY DOMAIN" : "FAIL (no hue)");

    // ---------- 3b. TWO DOMAINS BLEND in hue but not in brightness ----------
    {
        _PrismLitPeerCount = 2.0f;
        for (int i = 0; i < 2; ++i) {
            _PrismLitPeerApex[i] = float4(apex.x, apex.y, apex.z, params.x);
            _PrismLitPeerAxis[i] = float4(axis.x, axis.y, axis.z, params.y);
            _PrismLitPeerGape[i] = float4(gape.x, gape.y, gape.z, params.z);
        }
        _PrismLitPeerTint[0] = float4(1.0f, 0.10f, 0.10f, 1.0f);   // a red-ish domain
        _PrismLitPeerTint[1] = float4(0.10f, 1.0f, 0.40f, 1.0f);   // a green-ish domain
        float3 both; PrismDestructionSight_float(float3(0,0,0), off, axis, gape, float3(-1,0,0), 0.0f, base, 0.0f, 0.0f, both);
        _PrismLitPeerCount = 1.0f;
        float3 redOnly; PrismDestructionSight_float(float3(0,0,0), off, axis, gape, float3(-1,0,0), 0.0f, base, 0.0f, 0.0f, redOnly);
        float peakBoth = max(both.x-base.x, max(both.y-base.y, both.z-base.z));
        float peakRed  = max(redOnly.x-base.x, max(redOnly.y-base.y, redOnly.z-base.z));
        bool blended = (both.y-base.y) > (redOnly.y-base.y) && (both.x-base.x) < (redOnly.x-base.x);
        printf("3b. two domains        : red (%.4f,%.4f,%.4f) + green -> (%.4f,%.4f,%.4f); peak %.4f vs %.4f -> %s\n",
               redOnly.x-base.x, redOnly.y-base.y, redOnly.z-base.z, both.x-base.x, both.y-base.y, both.z-base.z,
               peakBoth, peakRed,
               (blended && peakBoth <= peakRed + 1e-6f) ? "HUE BLENDS, BRIGHTNESS DOES NOT" : "FAIL");
    }

    // ---------- 3c. THE DOMAIN GATE: a gated light reaches one domain's mass and nothing else ----
    // Its negative control is the SAME light with the gate cleared, which must light all three.
    bool gateOk = true;
    {
        _PrismLitPeerCount = 1.0f;
        _PrismLitPeerApex[0] = float4(apex.x, apex.y, apex.z, params.x);
        _PrismLitPeerAxis[0] = float4(axis.x, axis.y, axis.z, params.y);
        _PrismLitPeerGape[0] = float4(gape.x, gape.y, gape.z, params.z);
        _PrismLitPeerTint[0] = float4(1.0f, 0.15f, 0.15f, 1.0f);

        const float RUBY = 2.0f, JADE = 1.0f, NONE = 0.0f;   // Domains; 0 has no member
        float3 c;
        // gate ON, restricted to Ruby
        _PrismLitPeerShape[0] = float4(PRISM_LIT_SHAPE_CONE, RUBY, 0.0f, 0.0f);
        PrismDestructionSight_float(float3(0,0,0), off, axis, gape, float3(-1,0,0), 0.0f, base, RUBY, 0.0f, c);
        bool ownLit = (c.x != base.x || c.y != base.y || c.z != base.z);
        PrismDestructionSight_float(float3(0,0,0), off, axis, gape, float3(-1,0,0), 0.0f, base, JADE, 0.0f, c);
        bool foreignLit = (c.x != base.x || c.y != base.y || c.z != base.z);
        PrismDestructionSight_float(float3(0,0,0), off, axis, gape, float3(-1,0,0), 0.0f, base, NONE, 0.0f, c);
        bool debrisLit = (c.x != base.x || c.y != base.y || c.z != base.z);

        // negative control: clear the gate and the very same light must reach all three
        _PrismLitPeerShape[0] = float4(PRISM_LIT_SHAPE_CONE, 0.0f, 0.0f, 0.0f);
        bool allLit = true;
        for (float dom : {RUBY, JADE, NONE}) {
            PrismDestructionSight_float(float3(0,0,0), off, axis, gape, float3(-1,0,0), 0.0f, base, dom, 0.0f, c);
            allLit = allLit && (c.x != base.x || c.y != base.y || c.z != base.z);
        }
        _PrismLitPeerShape[0] = float4(0.0f, 0.0f, 0.0f, 0.0f);

        gateOk = ownLit && !foreignLit && !debrisLit && allLit;
        printf("3c. domain gate        : gated -> own %s, foreign %s, debris %s; ungated all lit %s -> %s\n",
               ownLit ? "LIT" : "dark", foreignLit ? "LIT" : "dark", debrisLit ? "LIT" : "dark",
               allLit ? "yes" : "NO",
               gateOk ? "GATED TO ONE DOMAIN" : "FAIL");
    }

    // ---------- 4. FULLY IDLE: nothing published anywhere leaves the colour untouched ----------
    _PrismLitPeerCount = 0.0f;
    float3 idle; PrismDestructionSight_float(float3(0,0,0), off, axis, gape, float3(0,0,0), 0.0f, base, 0.0f, 0.0f, idle);
    printf("4. idle passthrough    : %s\n",
           (idle.x==base.x && idle.y==base.y && idle.z==base.z) ? "UNTOUCHED" : "FAIL");

    // ---------- 5. BLOCKERS: a super-shield inside YOUR cone reads as DANGER ----------
    // A crystal blast that reaches a super-shield ends there, so the own sight paints one in the
    // danger colour. Four properties, each with its negative control built in:
    //   a. inside the own cone, marked      -> red dominates, at every edge depth (flat fill)
    //   b. the same prism, unmarked          -> the ordinary pale cast (identity proven in 1.)
    //   c. marked but OUTSIDE the cone       -> untouched (the mark alone lights nothing)
    //   d. marked, inside a PEER cone only   -> the peer paint, identical to unmarked (own only)
    //   e. the published palette colour wins over the fallback #define
    bool blockOk = true;
    {
        _PrismLitPeerCount = 0.0f;
        _PrismSightBlockerColor = float4(0,0,0,0);          // unpublished -> fallback define
        float3 blueBase(0.05f, 0.25f, 0.75f);                 // a Jade-ish face: worst case for red
        int redWins = 0, tested = 0;
        for (int k = 1; k <= 20; ++k) {
            float depth = params.x * (k / 21.0f);
            float3 p = apex + axis * depth;                   // on the axis: deepest core
            float3 rimOff = gape * (params.z * depth);        // ...and out at the rim of the stadium
            for (int side = 0; side < 2; ++side) {
                float3 q = side == 0 ? p : p + rimOff;
                g_objectToWorld._m03 = q.x; g_objectToWorld._m13 = q.y; g_objectToWorld._m23 = q.z;
                float3 c; PrismDestructionSight_float(float3(0,0,0), apex, axis, gape, params, 1.0f, blueBase, 0.0f, 1.0f, c);
                ++tested;
                if (c.x > c.y * 2.0f && c.x > c.z * 1.5f && c.x > 0.5f) ++redWins;
            }
        }
        bool a = redWins == tested;

        g_objectToWorld._m03 = (apex + axis * (params.x * 0.5f)).x;
        g_objectToWorld._m13 = (apex + axis * (params.x * 0.5f)).y;
        g_objectToWorld._m23 = (apex + axis * (params.x * 0.5f)).z;
        float3 unmarked, ref;
        PrismDestructionSight_float(float3(0,0,0), apex, axis, gape, params, 1.0f, blueBase, 0.0f, 0.0f, unmarked);
        Reference(float3(0,0,0), apex, axis, gape, params, 1.0f, blueBase, ref);
        bool b = unmarked.x == ref.x && unmarked.y == ref.y && unmarked.z == ref.z && !(unmarked.x > unmarked.z);

        g_objectToWorld._m03 = off.x; g_objectToWorld._m13 = off.y; g_objectToWorld._m23 = off.z;
        float3 outside; PrismDestructionSight_float(float3(0,0,0), apex, axis, gape, params, 1.0f, blueBase, 0.0f, 1.0f, outside);
        bool c_ = outside.x == blueBase.x && outside.y == blueBase.y && outside.z == blueBase.z;

        // d: a peer cone over the prism, own sight off.
        float3 at = apex + axis * (params.x * 0.5f);
        g_objectToWorld._m03 = at.x; g_objectToWorld._m13 = at.y; g_objectToWorld._m23 = at.z;
        _PrismLitPeerApex[0]  = float4(apex.x, apex.y, apex.z, params.x);
        _PrismLitPeerAxis[0]  = float4(axis.x, axis.y, axis.z, params.y);
        _PrismLitPeerGape[0]  = float4(gape.x, gape.y, gape.z, params.z);
        _PrismLitPeerTint[0]  = float4(0.1f, 0.9f, 0.2f, 1.0f);
        _PrismLitPeerShape[0] = float4(0,0,0,0);
        _PrismLitPeerCount = 1.0f;
        float3 peerMarked, peerPlain;
        PrismDestructionSight_float(float3(0,0,0), apex, axis, gape, float3(-1,0,0), 0.0f, blueBase, 0.0f, 1.0f, peerMarked);
        PrismDestructionSight_float(float3(0,0,0), apex, axis, gape, float3(-1,0,0), 0.0f, blueBase, 0.0f, 0.0f, peerPlain);
        bool d = peerMarked.x == peerPlain.x && peerMarked.y == peerPlain.y && peerMarked.z == peerPlain.z
                 && !(peerPlain.x == blueBase.x && peerPlain.y == blueBase.y && peerPlain.z == blueBase.z);
        _PrismLitPeerCount = 0.0f;

        // e: a published colour (pure green, deliberately unlike the fallback) is what paints.
        _PrismSightBlockerColor = float4(0.0f, 1.0f, 0.0f, 1.0f);
        float3 published; PrismDestructionSight_float(float3(0,0,0), apex, axis, gape, params, 1.0f, blueBase, 0.0f, 1.0f, published);
        bool e = published.y > published.x * 3.0f;
        _PrismSightBlockerColor = float4(0,0,0,0);

        blockOk = a && b && c_ && d && e;
        printf("5. blockers            : red %d/%d, unmarked=%s, outside=%s, peer-only=%s, palette=%s -> %s\n",
               redWins, tested, b ? "pale cast" : "WRONG", c_ ? "untouched" : "LIT",
               d ? "no mark" : "MARKED", e ? "used" : "IGNORED",
               blockOk ? "DANGER ON BLOCKERS" : "FAIL");
    }

    // ---- 6. PILOT VISION (Docs/Pilots/CALLSIGNS.md): LB keeps one sight lit, suppresses the rest,
    //      and with LB released it is inert (test 4 already ran with every vision global at zero).
    bool visionOk = true;
    {
        _PrismLitPeerCount = 0.0f;
        const float3 base(0.20f, 0.55f, 0.80f);
        const float3 noParams(0, 0, 0);
        g_objectToWorld = M4{};
        auto run = [&](float domain, float superShielded) {
            float3 c; PrismDestructionSight_float(float3(0,0,0), float3(0,0,0), float3(0,0,1), float3(1,0,0),
                                                  noParams, 0.0f, base, domain, superShielded, c);
            return c;
        };
        auto lit = [&](float3 c) { return c.x > base.x && c.y > base.y && c.z > base.z; };
        auto quiet = [&](float3 c) { return dot(c, float3(1,1,1)) < dot(base, float3(1,1,1)) * 0.5f; };

        _PilotVisionStrength = 1.0f;
        _PilotVisionSight = 1.0f; _PilotVisionDomain = 2.0f;   // ENSIGN, Ruby's mass
        bool ensign = lit(run(2.0f, 0.0f)) && quiet(run(1.0f, 0.0f)) && quiet(run(0.0f, 0.0f));
        _PilotVisionSight = 9.0f;                               // CITADEL
        bool citadel = lit(run(1.0f, 1.0f)) && quiet(run(1.0f, 0.0f));
        _PilotVisionSight = 2.0f;                               // MANGER, a sphere at (0,0,50) r 10
        _PilotVisionVolume = float4(0, 0, 50, 10);
        g_objectToWorld._m23 = 45.0f; bool mangerIn = lit(run(1.0f, 0.0f));
        g_objectToWorld._m23 = 0.0f;  bool mangerOut = quiet(run(1.0f, 0.0f));
        _PilotVisionSight = 15.0f;                              // BANDIT: a sight of vessels, no prism is its
        bool targetSet = quiet(run(2.0f, 1.0f)) && quiet(run(1.0f, 0.0f));
        _PilotVisionSight = 9.0f; _PilotVisionStrength = 0.5f;  // half-way through the LB fade
        float3 half = run(1.0f, 0.0f);
        _PilotVisionStrength = 1.0f; float3 full = run(1.0f, 0.0f);
        bool fades = dot(half, float3(1,1,1)) < dot(base, float3(1,1,1)) && dot(half, float3(1,1,1)) > dot(full, float3(1,1,1));
        _PilotVisionStrength = 0.0f; _PilotVisionSight = 0.0f; _PilotVisionDomain = 0.0f;
        _PilotVisionVolume = float4(0,0,0,0);
        float3 off = run(2.0f, 1.0f);
        bool inert = off.x == base.x && off.y == base.y && off.z == base.z;

        visionOk = ensign && citadel && mangerIn && mangerOut && targetSet && fades && inert;
        printf("6. pilot vision        : ensign %s, citadel %s, manger %s/%s, target-set %s, fade %s, off %s -> %s\n",
               ensign ? "ok" : "WRONG", citadel ? "ok" : "WRONG", mangerIn ? "in" : "WRONG", mangerOut ? "out" : "WRONG",
               targetSet ? "all quiet" : "WRONG", fades ? "eases" : "POPS", inert ? "untouched" : "CHANGED",
               visionOk ? "SIGHT KEEPS ONE THING" : "FAIL");
    }

    // ---------- 7. PATH LIGHT: the face the path runs over lights, the far side never does,
    //                 and the chunk culling never changes the answer ----------
    bool pathOk = true;
    {
        // A rail prism at the origin, 3 x 3 x 6 along z (the trail's way), path 1.5 above its +y face.
        M4 box; box._m00 = 3; box._m11 = 3; box._m22 = 6;
        g_objectToWorld = box;
        int n = 9;
        for (int i = 0; i < n; ++i) _PrismPathPoints[i] = float4(0.0f, 3.0f, -12.0f + 3.0f * i, 1.0f);
        _PrismPathChunks[0] = float4(0.0f, 3.0f, 0.0f, 12.0f);
        _PrismPathParams = float4((float)n, 7.0f, 1.5f, 1.0f);
        float top = PrismPathFaceFill(float3(0.3f, 1.5f, 1.0f));     // on the +y face
        float bottom = PrismPathFaceFill(float3(0.3f, -1.5f, 1.0f)); // on the -y face
        float side = PrismPathFaceFill(float3(1.5f, 0.2f, 1.0f));    // on the +x face
        bool faces = top > 0.99f && bottom == 0.0f && side == 0.0f;

        // Off: a count under 2 lights nothing, and a zero strength leaves the colour untouched.
        _PrismPathParams = float4(1.0f, 7.0f, 1.5f, 1.0f);
        bool offCount = PrismPathFaceFill(float3(0.3f, 1.5f, 1.0f)) == 0.0f;
        _PrismPathParams = float4((float)n, 7.0f, 1.5f, 0.0f);
        float3 base(0.2f, 0.3f, 0.4f), c;
        PrismDestructionSight_float(float3(0.3f, 1.5f, 1.0f), float3(0,0,0), float3(0,0,1), float3(1,0,0),
                                    float3(0,0,0), 0.0f, base, 0.0f, 0.0f, c);
        bool offStrength = c.x == base.x && c.y == base.y && c.z == base.z;

        // Culling: random paths and random boxes, tight chunk spheres against chunks that cover
        // everything. Bit-identical, or the culling has dropped a face it should have lit.
        int cullDiff = 0, cullLit = 0;
        for (int t = 0; t < 4000; ++t) {
            int m = 2 + (int)rnd(0, PRISM_PATH_POINTS - 2.01f);
            float3 q(rnd(-20,20), rnd(-20,20), rnd(-20,20)), dir = rndDir();
            for (int i = 0; i < m; ++i) {
                dir = (dir + rndDir() * 0.4f); dir = dir / length(dir);
                q = q + dir * rnd(0.5f, 4.0f);
                _PrismPathPoints[i] = float4(q.x, q.y, q.z, rnd(0.2f, 1.0f));
            }
            M4 b; float3 X = rndDir(), Y0 = rndDir();
            float3 Y = Y0 - X * dot(Y0, X); Y = Y / length(Y);
            float3 Z(X.y*Y.z - X.z*Y.y, X.z*Y.x - X.x*Y.z, X.x*Y.y - X.y*Y.x);
            float sx = rnd(1,6), sy = rnd(1,6), sz = rnd(1,8);
            // near the path, so a fair share of the samples are lit (the culling must keep those)
            float3 o = _PrismPathPoints[(int)rnd(0, m - 0.01f)].v3() + rndDir() * rnd(0, 8);
            b._m00 = X.x*sx; b._m10 = X.y*sx; b._m20 = X.z*sx;
            b._m01 = Y.x*sy; b._m11 = Y.y*sy; b._m21 = Y.z*sy;
            b._m02 = Z.x*sz; b._m12 = Z.y*sz; b._m22 = Z.z*sz;
            b._m03 = o.x; b._m13 = o.y; b._m23 = o.z;
            g_objectToWorld = b;
            // a point on a random face
            int ax = (int)rnd(0, 2.99f); float sg = rnd(-1,1) >= 0 ? 0.5f : -0.5f;
            float u = rnd(-0.45f, 0.45f), v = rnd(-0.45f, 0.45f);
            float3 os = ax == 0 ? float3(sg, u, v) : ax == 1 ? float3(u, sg, v) : float3(u, v, sg);
            float3 ws = o + X * (os.x * sx) + Y * (os.y * sy) + Z * (os.z * sz);
            _PrismPathParams = float4((float)m, rnd(1, 8), rnd(0.2f, 2.0f), 1.0f);
            for (int c2 = 0; c2 < PRISM_PATH_CHUNKS; ++c2) _PrismPathChunks[c2] = float4(0, 0, 0, 1e6f);
            float wide = PrismPathFaceFill(ws);
            for (int c2 = 0; c2 * PRISM_PATH_CHUNK < m - 1; ++c2) {
                int a0 = c2 * PRISM_PATH_CHUNK, a1 = std::min(a0 + PRISM_PATH_CHUNK, m - 1);
                float3 ctr(0.0f); for (int i = a0; i <= a1; ++i) ctr = ctr + _PrismPathPoints[i].v3();
                ctr = ctr / (float)(a1 - a0 + 1);
                float rad = 0; for (int i = a0; i <= a1; ++i) rad = std::max(rad, length(_PrismPathPoints[i].v3() - ctr));
                _PrismPathChunks[c2] = float4(ctr.x, ctr.y, ctr.z, rad);
            }
            float tight = PrismPathFaceFill(ws);
            if (tight != wide) ++cullDiff;
            if (wide > 0.0f) ++cullLit;
        }
        _PrismPathParams = float4(0, 0, 0, 0);
        g_objectToWorld = M4();
        pathOk = faces && offCount && offStrength && cullDiff == 0 && cullLit > 400;
        printf("7. path light          : top face %.2f, far side %.2f, side %.2f, off %s/%s, culling %d differ in 4000 (%d lit) -> %s\n",
               top, bottom, side, offCount ? "dark" : "LIT", offStrength ? "untouched" : "CHANGED", cullDiff, cullLit,
               pathOk ? "LIGHTS THE FACE AHEAD" : "FAIL");
    }

    return (mismatch == 0 && gateOk && blockOk && visionOk && pathOk) ? 0 : 1;
}
"""


def translate(src):
    """The shipped HLSL, made compilable. Every edit here is mechanical and asserted."""
    out = src.replace("[loop]\n", "")
    assert out != src, "[loop] attribute not found - has the peer loop been removed?"
    out, n = re.subn(r"\.xyz\b", ".v3()", out)
    assert n >= 3, f"expected the peer loop's .xyz swizzles, found {n}"
    out, n = re.subn(r"\.rgb\b", ".v3()", out)
    assert n >= 1, "expected the peer tint's .rgb swizzle"
    out = re.sub(r"\b(tint)\.a\b", r"\1.w", out)
    assert "out float3 Color)" in out, "entry point signature changed"
    out = out.replace("out float3 Color)", "float3 &Color)")
    for name in ("_PrismLitPeerApex", "_PrismLitPeerAxis", "_PrismLitPeerGape",
                 "_PrismLitPeerTint", "_PrismLitPeerShape", "_PrismLitPeerCount",
                 "_PilotVisionStrength", "_PilotVisionSight", "_PilotVisionDomain", "_PilotVisionVolume"):
        assert name in out, f"{name} missing from the shipped HLSL"
    return out


def main():
    keep = "--keep" in sys.argv
    if not shutil.which("clang++"):
        print("clang++ not found - install it or run this where it is available", file=sys.stderr)
        return 2

    work = tempfile.mkdtemp(prefix="prism_sight_verify_")
    try:
        with open(os.path.join(work, "shim.h"), "w") as f:
            f.write(SHIM)
        with open(os.path.join(work, "shipped.h"), "w") as f:
            f.write('#include "shim.h"\n' + translate(open(HLSL).read()))
        with open(os.path.join(work, "main.cpp"), "w") as f:
            f.write(MAIN)

        binary = os.path.join(work, "verify")
        build = subprocess.run(["clang++", "-std=c++17", "-O2", "-Wall",
                                "-o", binary, os.path.join(work, "main.cpp")],
                               cwd=work, capture_output=True, text=True)
        if build.returncode != 0:
            print("COMPILE FAILED - the shipped HLSL does not build:\n" + build.stderr, file=sys.stderr)
            return 1

        run = subprocess.run([binary], capture_output=True, text=True)
        sys.stdout.write(run.stdout)
        if run.stderr:
            sys.stderr.write(run.stderr)
        if run.returncode != 0 or "FAIL" in run.stdout:
            print("\nFAILED", file=sys.stderr)
            return 1
        print("\nAll composition properties hold for the shipped file.")
        return 0
    finally:
        if keep:
            print("kept: " + work)
        else:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
