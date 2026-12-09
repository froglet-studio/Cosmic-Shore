#!/usr/bin/env python3
"""clip_trail.py - the Swordfish's blade tracers side by side (today's hairline ribbons | R2's volumes), offline, MP4.

    python3 Tools/Build/look_kit/clip_trail.py --out /tmp/swordfish_blade_trail_side_by_side.mp4
    python3 Tools/Build/look_kit/clip_trail.py --out /tmp/x.mp4 --stills /tmp/stills     # + a few PNG frames

One swipe (90 deg of yaw in swipeOutSeconds 0.18, eased, then the 0.3 s return, SwordfishShieldSwipeConfig) seen from
the 70 u chase camera, played at real speed and at quarter speed, at rest (the config's white-hot blade) and energized
(the danger red), the two panels in lockstep:

  left   TODAY: the five authored TrailRenderers, 0.5 u camera-facing ribbons in the blade colour, alpha 1 -> 0 and
         width 1 -> 0 over 0.15 s (the ribbon is drawn flat: Custom/ViewAngleBasedColorBlendHDR with both colours set to
         the blade's, so every pixel is the one colour).
  right  R2: the same five emitters, the same seats, the same 0.15 s and taper, drawn as VolumeTrails: a square diamond
         1.2 u across, opaque, in the facing two-tone (CosmicShore/VolumeTrail, body 0.18 of the face), tapering to a
         point (specs/swordfish_blade_trail.json; geometry from effect.py's mirror of VolumeTrailGeometry.cs).

The blade and hull are stand-ins (an octagonal prism, a box); NOT the game's renderer or the game's code. Judge the
streak's read, scale and motion here; judge the look in the editor.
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
sys.path.insert(0, HERE)
import effect as E  # noqa: E402
import sheet as S  # noqa: E402
import clip as C  # noqa: E402

FPS = 15
SIM_FPS = 60
SPEC = E.load_spec("swordfish_blade_trail")
SEC = SPEC["section"]
LIFE = SPEC["motion"]["life_seconds"]

BLADE_LEN = 60.0          # the blade at rest (tracer seats in Swordfish.prefab span ~60 u)
BLADE_THICK = 10.0        # RHINO_ENERGY_SWORD.md section 4: "the blade is ~10 units thick"
HILT = np.array([0.0, 4.0, 6.0])
ELEVATION = math.radians(28)
OUT_S, RETURN_S, HOLD_S = 0.18, 0.30, 0.25
YAW_FROM, YAW_TO = -55.0, 55.0
OLD_WIDTH = 0.5           # the authored widthMultiplier
COUNT = 5

WHITE = np.array([1.0, 1.0, 1.0])            # restingBladeColor x visibility 1.2, clipped by the tonemapper
RED = np.array([1.0, 0.05, 0.05])            # energizedColor (SO_ColorSet.Danger), clipped
HULL_B, HULL_D = C.HULL_B, C.HULL_D


def yaw_at(t):
    if t < OUT_S:
        u = t / OUT_S
        e = u * u * (3 - 2 * u)
        return YAW_FROM + (YAW_TO - YAW_FROM) * e
    t -= OUT_S
    if t < RETURN_S:
        u = t / RETURN_S
        e = u * u * (3 - 2 * u)
        return YAW_TO + (YAW_FROM - YAW_TO) * e
    return YAW_FROM


def blade_axis(t):
    a = math.radians(yaw_at(t))
    return np.array([math.sin(a) * math.cos(ELEVATION), math.sin(ELEVATION), math.cos(a) * math.cos(ELEVATION)])


def seats():
    """SwordfishSwordFXController.SeatTracers: one span, inset at each end by half the head width; tip first."""
    hw = SEC["head_width_units"]
    return [1.0 - i / (COUNT - 1) for i in range(COUNT)], hw


def emitter_path(k):
    ts, hw = seats()
    inset = 0.5 * hw / BLADE_LEN
    u = inset + (1 - 2 * inset) * ts[k]

    def path(t):
        ax = blade_axis(t)
        return HILT + ax * (u * BLADE_LEN), ax
    return path


def prism(a, b, radius, sides=8):
    """An n-sided prism from a to b (the blade's stand-in), capped, wound outward."""
    d = (b - a) / np.linalg.norm(b - a)
    r = np.cross(d, [0.0, 1.0, 0.0])
    r = r / np.linalg.norm(r) if np.linalg.norm(r) > 1e-6 else np.array([1.0, 0.0, 0.0])
    u = np.cross(r, d)
    ring = [radius * (math.cos(2 * math.pi * i / sides) * r + math.sin(2 * math.pi * i / sides) * u) for i in range(sides)]
    tris = []
    for i in range(sides):
        p0, p1 = ring[i], ring[(i + 1) % sides]
        tris += [(a + p0, a + p1, b + p1), (a + p0, b + p1, b + p0), (a, a + p1, a + p0), (b, b + p0, b + p1)]
    soup = np.array(tris)
    centre = 0.5 * (a + b)
    n = np.cross(soup[:, 1] - soup[:, 0], soup[:, 2] - soup[:, 0])
    inward = np.einsum("ij,ij->i", n, soup.mean(axis=1) - centre) < 0
    soup[inward] = soup[inward][:, ::-1]
    return soup


def box(c, size):
    sx, sy, sz = np.asarray(size) / 2
    v = np.array([[x, y, z] for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]) + c
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    tris = []
    for a, b, cc, d in faces:
        tris += [(v[a], v[b], v[cc]), (v[a], v[cc], v[d])]
    soup = np.array(tris)
    n = np.cross(soup[:, 1] - soup[:, 0], soup[:, 2] - soup[:, 0])
    inward = np.einsum("ij,ij->i", n, soup.mean(axis=1) - c) < 0
    soup[inward] = soup[inward][:, ::-1]
    return soup


def ribbon_items(eye, colour, t):
    """Today: each streak a camera-facing ribbon, per segment its own alpha (dithered here)."""
    items = []
    for k in range(COUNT):
        pts, _, _ = E.sample_trail(SPEC, emitter_path(k), t, SIM_FPS, built=False)
        if len(pts) < 2:
            continue
        # ages: the TrailRenderer's width and alpha both run 1 -> 0 over the life; reconstruct from the volume widths
        _, _, widths = E.sample_trail(SPEC, emitter_path(k), t, SIM_FPS, built=False)
        f = widths / SEC["head_width_units"]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            tan = b - a
            if np.linalg.norm(tan) < 1e-6:
                continue
            side = []
            for p, fw in ((a, f[i]), (b, f[i + 1])):
                w = np.cross(tan, eye - p)
                w = w / max(np.linalg.norm(w), 1e-9) * 0.5 * OLD_WIDTH * fw
                side.append((p + w, p - w))
            (a0, a1), (b0, b1) = side
            quad = np.array([(a0, a1, b1), (a0, b1, b0)])
            items.append((quad, colour, colour, float(0.5 * (f[i] + f[i + 1])), True))
    return items


def volume_items(colour, t):
    items = []
    for k in range(COUNT):
        soup = E.sample_trail(SPEC, emitter_path(k), t, SIM_FPS)
        if len(soup):
            items.append((soup, colour, colour * 0.18, 1.0, False))
    return items


def scene_items(eye, colour, t, volume):
    ax = blade_axis(t)
    items = [(box(np.array([0.0, 0.0, 0.0]), (8, 5, 22)), HULL_B, HULL_D, 1.0, False),
             (prism(HILT, HILT + ax * BLADE_LEN, BLADE_THICK / 2), colour, colour * 0.35, 1.0, False)]
    items += volume_items(colour, t) if volume else ribbon_items(eye, colour, t)
    return items


def compose(left, right, title, sub, t, speed):
    pad, top = 10, 54
    im = Image.new("RGB", (C.W * 2 + pad * 3, C.H + top + 26), (14, 16, 24))
    im.paste(S.to_image(left), (pad, top))
    im.paste(S.to_image(right), (C.W + 2 * pad, top))
    d = ImageDraw.Draw(im)
    d.text((pad, 8), title, fill=(235, 235, 235))
    d.text((pad, 26), sub, fill=(170, 170, 170))
    d.text((pad, top + C.H + 6), "TODAY: five 0.5 u ribbons", fill=(225, 200, 200))
    d.text((C.W + 2 * pad, top + C.H + 6), "R2: five faceted volumes", fill=(200, 225, 160))
    d.text((C.W * 2 + pad * 3 - 210, top + C.H + 6), f"t = {t:4.2f} s   {speed}", fill=(170, 170, 170))
    return im


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--stills", help="also write a few PNG frames here")
    a = ap.parse_args(argv)
    eye = np.array([0.0, 18.0, -70.0])          # the Rhino's 70 u chase camera with its 18 u look lift
    cam = C.WideCamera(eye, (0.0, 22.0, 40.0), frame_h=1080)
    cam.focal = (1080 / 2) / math.tan(math.radians(60) / 2) * (C.H / 1080) * 1.6
    tmp = tempfile.mkdtemp(prefix="trailclip_")
    n = 0
    length = OUT_S + RETURN_S + HOLD_S
    stills = []
    tip = HILT + blade_axis(0.12) * BLADE_LEN
    close_eye = tip + np.array([-14.0, 16.0, -22.0])
    close = C.WideCamera(close_eye, tip + np.array([-16.0, -2.0, -6.0]), frame_h=1080)
    close.focal = cam.focal
    passes = [(cam, eye, WHITE, "at rest (white-hot)", "from the 70 u chase camera", ((1.0, "real speed"), (0.25, "1/4 speed"))),
              (cam, eye, RED, "energized (danger red)", "from the 70 u chase camera", ((1.0, "real speed"), (0.25, "1/4 speed"))),
              (close, close_eye, WHITE, "at rest", "CLOSE-UP, ~30 u from the tip (to see the facets)", ((0.25, "1/4 speed"),))]
    for cam, eye, colour, state, where, speeds in passes:
        title = f"The Swordfish's blade tracers in one swipe, {state}, {where}"
        sub = ("left: today's hairline ribbons (flat, alpha-faded)   right: the same five streaks as square-diamond "
               "volumes, 1.2 u, facing two-tone, tapering out")
        for speed, label in speeds:
            for _ in range(4):
                img = C.render_panel(cam, scene_items(eye, colour, 0.0, False))
                compose(img, img, title, sub, 0.0, label).save(os.path.join(tmp, f"f{n:05d}.png"))
                n += 1
            for k in range(int(length / speed * FPS)):
                t = k * speed / FPS
                l = C.render_panel(cam, scene_items(eye, colour, t, False))
                r = C.render_panel(cam, scene_items(eye, colour, t, True))
                frame = compose(l, r, title, sub, t, label)
                frame.save(os.path.join(tmp, f"f{n:05d}.png"))
                if speed < 1 and a.stills and abs(t - 0.12) < 0.5 * speed / FPS + 1e-9:
                    stills.append((("close" if cam is close else state.split()[0]), frame))
                n += 1
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", a.out], check=True)
    shutil.rmtree(tmp)
    if a.stills:
        os.makedirs(a.stills, exist_ok=True)
        for state, frame in stills:
            p = os.path.join(a.stills, f"swordfish_trail_{state}.png")
            frame.save(p)
            print("wrote", p)
    print(f"wrote {a.out}: {n} frames, {n / FPS:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
