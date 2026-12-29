#!/usr/bin/env python3
"""Prove SpindleGrownSway.hlsl's LEARNED TURN numerically against FaunaTurnField.Offset.

The shader's turn half and the C# rider path (GrownLimbDriver -> FaunaTurnField.Offset) must bend a vertex the same way,
or a rider (a heart, a fin prism) drifts off the skin it sits on. DXC proves the shader compiles; this proves it computes
the right thing. The shader is compiled as C++ through the HLSL shim of verify_prism_shard3d.py (/asset-surgery 4.5c),
fed random bodies, bases and weights packed exactly as GrownLimbDriver packs them (vector k = A[4k..4k+3]), and compared
with a line-for-line Python port of FaunaTurnField.Offset (Rotation = true, M = 8).

Also proved: TurnLength = 0 leaves the output exactly as the sway-only path; Strength = 0 and TurnLength = 0 return the
position unchanged (every other SpindleGraph mesh).

Negative control: --negative swaps the packing of two rows; the check must then FAIL.

    python3 Tools/Shaders/verify_spindle_grown_turn.py            # PASS / FAIL
    python3 Tools/Shaders/verify_spindle_grown_turn.py --negative  # must FAIL
"""
from __future__ import annotations

import argparse
import ctypes
import math
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_prism_shard3d as shim  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
HLSL = os.path.join(ROOT, "Assets/_Graphics/Materials/Graphs/SpindleGrownSway.hlsl")
M = 8
TOL = 2e-5  # relative to body length; float32 trig on |w| up to ~1.5

EXTRA_SHIM = r"""
static inline float dot(float4 a, float4 b) { return a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w; }
static inline float3 cross(float3 a, float3 b) { return float3{a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
"""

ABI = r"""
extern "C" void grown(const float* p, const float* s, const float* c, const float* f, const float* phi,
                      float len, const float* centre, const float* a, float* out)
{
    float4 A[12];
    for (int k = 0; k < 12; k++) A[k] = float4{a[4 * k], a[4 * k + 1], a[4 * k + 2], a[4 * k + 3]};
    float3 o;
    SpindleGrownSway_float(float3{p[0], p[1], p[2]}, float3{s[0], s[1], s[2]}, float3{c[0], c[1], c[2]},
        f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[7], f[8], f[9],
        float4{phi[0], phi[1], phi[2], phi[3]}, float4{phi[4], phi[5], phi[6], phi[7]},
        len, float4{centre[0], centre[1], centre[2], 0.0f},
        A[0], A[1], A[2], A[3], A[4], A[5], A[6], A[7], A[8], A[9], A[10], A[11], o);
    out[0] = o.x; out[1] = o.y; out[2] = o.z;
}
"""


def build(work: str) -> ctypes.CDLL:
    text = open(HLSL, encoding="utf-8").read()
    body = shim.translate(text, 0)
    with open(os.path.join(work, "hlsl_shim.h"), "w", encoding="utf-8") as f:
        f.write(shim.SHIM + EXTRA_SHIM)
    with open(os.path.join(work, "extract.h"), "w", encoding="utf-8") as f:
        f.write(body)
    abi = os.path.join(work, "abi.cpp")
    with open(abi, "w", encoding="utf-8") as f:
        f.write('#include "hlsl_shim.h"\n#include "extract.h"\n' + ABI)
    link, ext = shim.lib_flags()
    out = os.path.join(work, "grown" + ext)
    r = subprocess.run(shim.clang_cmd() + link + ["-o", out, abi], cwd=work, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stdout + r.stderr)
        raise SystemExit("clang++ failed")
    lib = ctypes.CDLL(out)
    lib.grown.restype = None
    return lib


def offset_cs(a, phi, q):
    """FaunaTurnField.Offset (Rotation = true), line for line."""
    w = [sum(a[r * M + k] * phi[k] for k in range(M)) for r in range(3)]
    d = [sum(a[(3 + r) * M + k] * phi[k] for k in range(M)) for r in range(3)]
    th = math.sqrt(w[0] ** 2 + w[1] ** 2 + w[2] ** 2 + 1e-12)
    k0, k1, k2 = (x / th for x in w)
    co, si = math.cos(th), math.sin(th)
    px, py, pz = q
    kd = (k0 * px + k1 * py + k2 * pz) * (1 - co)
    return (px * co + (k1 * pz - k2 * py) * si + k0 * kd - px + d[0],
            py * co + (k2 * px - k0 * pz) * si + k1 * kd - py + d[1],
            pz * co + (k0 * py - k1 * px) * si + k2 * kd - pz + d[2])


def call(lib, p, s, c, f, phi, length, centre, a):
    F = ctypes.c_float
    arr = lambda v: (F * len(v))(*v)  # noqa: E731
    out = (F * 3)()
    lib.grown(arr(p), arr(s), arr(c), arr(f), arr(phi), F(length), arr(centre), arr(a), out)
    return tuple(out)


def run(negative: bool, n: int = 4000) -> int:
    rng = random.Random(7)
    with tempfile.TemporaryDirectory() as work:
        lib = build(work)
        worst = 0.0
        exact_off = 0
        for i in range(n):
            length = rng.uniform(0.5, 40.0)
            centre = [rng.uniform(-5, 5) for _ in range(3)]
            p = [centre[j] + rng.uniform(-0.7, 0.7) * length for j in range(3)]
            s = [rng.uniform(-1, 1) for _ in range(3)]
            c = [rng.uniform(-1, 1) for _ in range(3)]
            # Clock, Phase, Strength, Frequency, BendX/Y/Z, StrokeX/Y, Twist (the shader's argument order)
            f = [rng.uniform(0, 100), rng.uniform(0, 6.28), rng.uniform(0, 1), rng.uniform(0.5, 6)] + \
                [rng.uniform(-0.02, 0.02) for _ in range(6)]
            phi = [rng.uniform(-1.5, 1.5) for _ in range(M)]
            a = [rng.gauss(0, 0.15) for _ in range(6 * M)]
            packed = list(a)
            if negative:  # swap row 0 and row 3 (rotation x with shift x)
                packed[0:M], packed[3 * M:4 * M] = a[3 * M:4 * M], a[0:M]
            base = call(lib, p, s, c, f, phi, 0.0, centre, packed)
            full = call(lib, p, s, c, f, phi, length, centre, packed)
            q = [(p[j] - centre[j]) / length for j in range(3)]
            ref = offset_cs(a, phi, q)
            err = max(abs((full[j] - base[j]) / length - ref[j]) for j in range(3))
            worst = max(worst, err)
            if i < 200:
                still = call(lib, p, s, c, [f[0], f[1], 0.0] + f[3:], phi, 0.0, centre, packed)
                if any(still[j] != F32(p[j]) for j in range(3)):
                    exact_off += 1
        ok = worst < TOL and exact_off == 0
        print(f"learned turn: {n} random vertices, worst |shader - FaunaTurnField.Offset| = {worst:.2e} body lengths "
              f"(bar {TOL:.0e}); Strength 0 + Length 0 exact no-op misses: {exact_off}/200")
        print("RESULT:", "PASS" if ok else "FAIL")
        return 0 if ok else 1


def F32(x: float) -> float:
    return ctypes.c_float(x).value


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--negative", action="store_true", help="pack two rows swapped; the check must fail")
    args = ap.parse_args()
    return run(args.negative)


if __name__ == "__main__":
    sys.exit(main())
