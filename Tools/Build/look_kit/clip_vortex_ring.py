#!/usr/bin/env python3
"""clip_vortex_ring.py - the Pistol's vortex ring side by side (today's tinted rim | R4's rim lit by what it bends), MP4.

    python3 Tools/Build/look_kit/clip_vortex_ring.py --out /tmp/vortex_ring_side_by_side.mp4
    python3 Tools/Build/look_kit/clip_vortex_ring.py --out /tmp/x.mp4 --stills /tmp/stills   # + a few PNG frames
    python3 Tools/Build/look_kit/clip_vortex_ring.py --out /tmp/x.mp4 --rim 0.6               # try another rim knob

The SHIPPED pixel maths runs here, not a re-implementation: VortexRingLens.hlsl as it is on origin/bleeding-edge
(today) and as it is in the working tree (R4) are each translated to C++ by verify_vortex_ring_lens.py's
hlsl_to_cpp and compiled with the shader fragment's composition around them (the three chroma samples, then today's
glow ADDED in the ring's 0x9fe8ff tint, or R4's edge sending on a share of the light behind it and of the
world just outside it, mirrored). The backdrop is the Perch Run card
(Assets/_Graphics/ARCADE/CardBackgrounds/PerchRun.png, the Goby's own arena rendered offline by /cardart), treated
as the scene copy the lens pass reads. The ring is the Pistol's: radius pVortexR 22 u, tube 0.16 of it, flying at
pVortexSpeed 120 u/s for pVortexLife 2.6 s, swirling at pVortexSpin 7 (GobyPistolConfigSO), faded by
VortexRingLens.LifeFade (0.25 s in, 0.5 s out). The ring's screen ellipse is fitted to 256 projected points of a
pinhole camera (VortexRingLens.ScreenRing does it exactly in the game).

NOT the game's renderer: no bloom (the game's bloom would brighten both rims a little), the backdrop is a still. Judge the rim's read here; judge the look in the editor.
"""
import argparse
import math
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, "Tools", "Shaders"))
import verify_vortex_ring_lens as V  # noqa: E402

HLSL_REL = "Assets/_Graphics/Materials/Graphs/VortexRingLens.hlsl"
BACKDROP = os.path.join(ROOT, "Assets/_Graphics/ARCADE/CardBackgrounds/PerchRun.png")
FPS = 15
W, H = 768, 510
# GobyPistolConfigSO / PistolBodyMath / VortexRingLens / Resources/VortexRingLens.mat
RING_R, TUBE_SHARE, SPEED, LIFE, SPIN = 22.0, 0.16, 120.0, 2.6, 7.0
SIGMA_PER_TUBE, BEND, CHROMA, SWIRL, SWIRL_RATE = 0.6, 0.55, 0.12, 0.3, 0.5
OLD_RIM = 0.07
OLD_TINT_SRGB = (0x9f / 255.0, 0xe8 / 255.0, 1.0)
FOV_DEG = 60.0

FRAG = r"""
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include "shim.h"
#include "lens.h"

// stdin: W H, then per frame: n rings, then per ring 20 floats (rc ra rz rl rt). Backdrop: linear RGB floats, argv[1].
// Writes linear RGB floats per frame to stdout.
static std::vector<float> img; static int Wd, Ht;
static float3 at(float2 uv) {
    float x = uv.x * Wd - 0.5f, y = (1.0f - uv.y) * Ht - 0.5f;
    int x0 = (int)floorf(x), y0 = (int)floorf(y); float fx = x - x0, fy = y - y0;
    auto px = [&](int i, int j) { i = i < 0 ? 0 : (i >= Wd ? Wd - 1 : i); j = j < 0 ? 0 : (j >= Ht ? Ht - 1 : j);
        const float* p = &img[(j * Wd + i) * 3]; return float3(p[0], p[1], p[2]); };
    float3 a = px(x0, y0) * (1 - fx) + px(x0 + 1, y0) * fx, b = px(x0, y0 + 1) * (1 - fx) + px(x0 + 1, y0 + 1) * fx;
    return a * (1 - fy) + b * fy;
}
int main(int argc, char** argv) {
    FILE* f = fopen(argv[1], "rb"); if (scanf("%d %d", &Wd, &Ht) != 2) return 1;
    img.resize(Wd * Ht * 3); if (fread(img.data(), 4, img.size(), f) != img.size()) return 1; fclose(f);
    float chroma = atof(argv[2]); float aspect = (float)Wd / Ht;
    std::vector<float> out(Wd * Ht * 3);
    int n;
    while (scanf("%d", &n) == 1) {
        std::vector<float4> R(n * 5);
        for (int i = 0; i < n * 5; i++) { float4& v = R[i]; if (scanf("%f %f %f %f", &v.x, &v.y, &v.z, &v.w) != 4) return 1; }
        for (int j = 0; j < Ht; j++) for (int i = 0; i < Wd; i++) {
            float2 uv((i + 0.5f) / Wd, 1.0f - (j + 0.5f) / Ht);
            float2 p((uv.x - 0.5f) * aspect, uv.y - 0.5f);
            float2 disp(0, 0); float3 acc(0, 0, 0);
            for (int k = 0; k < n; k++)
                VortexRingLensRing(p, 1e9f, R[k * 5], R[k * 5 + 1], R[k * 5 + 2], R[k * 5 + 3], R[k * 5 + 4], disp, acc);
            float3 col;
            if (VortexRingLensUntouched(disp, acc)) col = at(uv);
            else {
                float r = at(VortexRingLensSampleUV(p, disp * (1.0f + chroma), aspect)).x;
                float g = at(VortexRingLensSampleUV(p, disp, aspect)).y;
                float b = at(VortexRingLensSampleUV(p, disp * (1.0f - chroma), aspect)).z;
                col = float3(r, g, b);
#ifdef R4
                float share = VortexRingLensRimShare(acc);
                if (share > 0.0f) { float3 m = at(VortexRingLensSampleUV(p, VortexRingLensRimOffset(acc), aspect));
                    col += (col + m) * share; }
#else
                col += acc;
#endif
            }
            float* o = &out[(j * Wd + i) * 3]; o[0] = col.x; o[1] = col.y; o[2] = col.z;
        }
        fwrite(out.data(), 4, out.size(), stdout); fflush(stdout);
    }
    return 0;
}
"""


def srgb_to_linear(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def build(work, label, src, r4):
    d = os.path.join(work, label)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "shim.h"), "w").write(V.SHIM)
    open(os.path.join(d, "lens.h"), "w").write(V.hlsl_to_cpp(src))
    open(os.path.join(d, "main.cpp"), "w").write(FRAG)
    exe = os.path.join(d, "frag")
    cxx = shutil.which("clang++") or shutil.which("g++")
    cmd = [cxx, "-std=c++17", "-O2", "-o", exe, os.path.join(d, "main.cpp")] + (["-DR4"] if r4 else [])
    b = subprocess.run(cmd, capture_output=True, text=True)
    if b.returncode:
        sys.exit(f"{label}: the HLSL did not compile as C++:\n{b.stderr[-3000:]}")
    return exe


def life_fade(age, remaining, fade_in=0.25, fade_out=0.5):
    def ss(x):
        x = min(max(x, 0.0), 1.0)
        return x * x * (3 - 2 * x)
    return ss(age / fade_in) * ss(remaining / fade_out)


def ring_row(centre, axis, radius, tube, strength, phase, rim_knob, old):
    """A ring's five rows for a camera at the origin looking down +z (y up), focal in screen heights."""
    focal = 0.5 / math.tan(math.radians(FOV_DEG) / 2)
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    e1 = np.cross(axis, [0.0, 1.0, 0.0])
    if np.linalg.norm(e1) < 1e-4:
        e1 = np.cross(axis, [1.0, 0.0, 0.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(axis, e1)
    th = np.linspace(0, 2 * math.pi, 256, endpoint=False)
    pts = centre[None, :] + radius * (np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2)
    if pts[:, 2].min() < 1.0:
        return None
    sp = focal * pts[:, :2] / pts[:, 2:3]
    c = sp.mean(axis=0)
    cov = np.cov((sp - c).T)
    w, v = np.linalg.eigh(cov)
    major = v[:, 1]
    a, b = math.sqrt(2 * max(w[1], 0)), math.sqrt(2 * max(w[0], 0))
    # the nearest-point frame's angle tau: cos tau = x/a along the major axis, sin tau = y/b
    rel = sp - c
    ct = rel @ major / max(a, 1e-9)
    st = rel @ np.array([-major[1], major[0]]) / max(b, 1e-9)
    A = np.stack([np.ones_like(ct), ct, st], axis=1)
    coef, *_ = np.linalg.lstsq(A, 1.0 / pts[:, 2], rcond=None)
    sigma_screen = SIGMA_PER_TUBE * tube * focal       # sigma = rz.w * invZ
    near_inv = coef[0] + math.hypot(coef[1], coef[2])
    reach = 3.0 * sigma_screen * near_inv
    rim = (OLD_RIM if old else rim_knob) * strength
    tint = srgb_to_linear(OLD_TINT_SRGB) if old else (0.0, 0.0, 0.0)
    return [(c[0], c[1], a, b), (major[0], major[1], reach, 1.0), (coef[0], coef[1], coef[2], sigma_screen),
            (BEND * strength, rim, SWIRL, phase), (tint[0], tint[1], tint[2], 1.8 * tube)]


def render(exe, backdrop_path, frames, label):
    lines = [f"{W} {H}"]
    for rows in frames:
        lines.append(str(len(rows)))
        for ring in rows:
            for r in ring:
                lines.append(" ".join(f"{x:.9g}" for x in r))
    p = subprocess.run([exe, backdrop_path, str(CHROMA)], input="\n".join(lines).encode(), capture_output=True)
    if p.returncode:
        sys.exit(f"{label}: render failed")
    raw = np.frombuffer(p.stdout, dtype=np.float32).reshape(len(frames), H, W, 3)
    return raw


def compose(left, right, title, sub, t, speed, rim_knob):
    pad, top = 10, 54
    im = Image.new("RGB", (W * 2 + pad * 3, H + top + 26), (14, 16, 24))
    for k, panel in enumerate((left, right)):
        im.paste(Image.fromarray((linear_to_srgb(panel) * 255 + 0.5).astype(np.uint8)), (pad + k * (W + pad), top))
    d = ImageDraw.Draw(im)
    d.text((pad, 8), title, fill=(235, 235, 235))
    d.text((pad, 26), sub, fill=(170, 170, 170))
    d.text((pad, top + H + 6), f"TODAY: rim {OLD_RIM} in a fixed cyan tint, added", fill=(225, 200, 200))
    d.text((W + 2 * pad, top + H + 6), f"R4: rim {rim_knob}, the edge lit by the light it bends, no colour of its own",
           fill=(200, 225, 160))
    d.text((W * 2 + pad * 3 - 190, 8), f"t = {t:4.2f} s   {speed}", fill=(170, 170, 170))
    return im


def flight(t, start, direction):
    """The ring's centre and life at time t of its flight (pVortexSpeed along its axis)."""
    return start + direction * SPEED * t, life_fade(t, LIFE - t)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--stills", help="also write a few PNG frames here")
    ap.add_argument("--rim", type=float, default=0.8, help="R4's rim knob (Resources/VortexRingLens.mat _VRRim)")
    ap.add_argument("--old-ref", default="origin/bleeding-edge", help="the git ref whose HLSL is 'today'")
    a = ap.parse_args(argv)

    old_src = subprocess.run(["git", "-C", ROOT, "show", f"{a.old_ref}:{HLSL_REL}"], capture_output=True, text=True,
                             check=True).stdout
    new_src = open(os.path.join(ROOT, HLSL_REL), encoding="utf-8").read()
    if "VortexRingLensRimShare" in old_src:
        sys.exit(f"{a.old_ref} already has R4's rim: pass --old-ref <a commit before it>")
    work = tempfile.mkdtemp(prefix="vortexclip_")
    old_exe = build(work, "today", old_src, False)
    new_exe = build(work, "r4", new_src, True)

    bd = np.asarray(Image.open(BACKDROP).convert("RGB").resize((W, H), Image.LANCZOS), dtype=np.float64) / 255.0
    bd_path = os.path.join(work, "backdrop.f32")
    srgb_to_linear(bd).astype(np.float32).tofile(bd_path)

    # Pass 1 and 2: a ring fired across the view, three quarters on, at real speed then at 1/4.
    start = np.array([-95.0, -10.0, 150.0])
    direction = np.array([0.82, 0.12, 0.56])
    direction /= np.linalg.norm(direction)
    axis = direction
    # Pass 3: a ring held 70 u away, turning slowly from face-on to edge-on, to see the rim.
    passes = []
    for speed, label in ((1.0, "real speed"), (0.25, "1/4 speed")):
        frames, times = [], []
        for k in range(int(LIFE / speed * FPS) + 1):
            t = k * speed / FPS
            c, s = flight(t, start, direction)
            frames.append((t, c, axis, s))
        passes.append((f"The Pistol's vortex ring in flight ({label}), 22 u ring, 120 u/s, 2.6 s life",
                       "left: today's lens with its cyan rim added   right: R4, the same lens, its rim lit by what it bends",
                       label, frames))
    held = []
    for k in range(int(6.0 * FPS)):
        t = k / FPS
        ang = math.radians(10 + 70 * (0.5 - 0.5 * math.cos(math.pi * t / 6.0)))
        ax = np.array([math.sin(ang), 0.25, math.cos(ang)])
        held.append((t, np.array([0.0, 2.0, 75.0]), ax, 1.0))
    passes.append(("Held 75 u away, turning from face-on toward edge-on (the rim's read)",
                   "left: today   right: R4 (look where the tube's edge crosses the bright cells and the dark sky)",
                   "held", held))

    tmp = os.path.join(work, "frames")
    os.makedirs(tmp)
    n = 0
    stills = []
    for title, sub, label, frames in passes:
        old_rows, new_rows = [], []
        for t, c, ax, s in frames:
            phase = SWIRL_RATE * SPIN * t
            ro = ring_row(c, ax, RING_R, RING_R * TUBE_SHARE, s, phase, a.rim, True)
            rn = ring_row(c, ax, RING_R, RING_R * TUBE_SHARE, s, phase, a.rim, False)
            old_rows.append([ro] if ro and s > 0 else [])
            new_rows.append([rn] if rn and s > 0 else [])
        L = render(old_exe, bd_path, old_rows, "today")
        R = render(new_exe, bd_path, new_rows, "r4")
        for k, (t, *_rest) in enumerate(frames):
            frame = compose(L[k], R[k], title, sub, t, label, a.rim)
            frame.save(os.path.join(tmp, f"f{n:05d}.png"))
            if a.stills and ((label == "1/4 speed" and k == len(frames) // 3) or (label == "held" and k in (0, len(frames) - 1))):
                stills.append((f"{label.replace('/', '_').replace(' ', '_')}_{k}", frame))
            n += 1
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", a.out], check=True)
    if a.stills:
        os.makedirs(a.stills, exist_ok=True)
        for name, frame in stills:
            p = os.path.join(a.stills, f"vortex_ring_{name}.png")
            frame.save(p)
            print("wrote", p)
    shutil.rmtree(work)
    print(f"wrote {a.out}: {n} frames, {n / FPS:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
