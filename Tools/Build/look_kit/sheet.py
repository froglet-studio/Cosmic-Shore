#!/usr/bin/env python3
"""sheet.py - the look sheet for a spec: today's effect beside the redraw, at the game's distance, offline
(.claude/skills/world-look/SKILL.md section 3 step 4).

    python3 Tools/Build/look_kit/sheet.py crystal_capture --out /tmp/crystal_capture_sheet.png

NOT the game's renderer. A small numpy rasteriser draws each facet in the fleet's facing two-tone (lerp(body, face,
facing), the confirmed meaning of "lit"), fades through screen-door dither like the crystal shaders, and frames each
tile as a crop of a 1080 p frame from the chase camera (60 degree FOV), so a pixel on the tile is a pixel in play.
It judges geometry, facets, scale and motion; bloom, HDR and the real shaders are the editor's to judge
(/unity-look when it runs). Colours are illustrative (the Dusk set's CTA pair).
"""
import argparse
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import effect as E  # noqa: E402

FRAME_H = 1080
FOV = math.radians(60)
TILE = 300
BG = np.array([0.035, 0.045, 0.08])
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0
BRIGHT = np.array([0.591, 0.92, 0.174])   # DuskColorSetSO BrightCTA
DULL = np.array([0.321, 0.5, 0.095])      # DuskColorSetSO DarkCTA


class Camera:
    def __init__(self, eye, target, tile=TILE, frame_h=FRAME_H):
        self.eye = np.asarray(eye, float)
        f = np.asarray(target, float) - self.eye
        self.f = f / np.linalg.norm(f)
        self.r = np.cross(self.f, [0, 1, 0])
        self.r /= np.linalg.norm(self.r)
        self.u = np.cross(self.r, self.f)
        self.focal = (frame_h / 2) / math.tan(FOV / 2)
        self.tile = tile

    def project(self, p):
        d = p - self.eye
        z = d @ self.f
        x = d @ self.r
        y = d @ self.u
        return np.stack([self.tile / 2 + self.focal * x / z, self.tile / 2 - self.focal * y / z, z], axis=-1)


def render(cam, items, tile=TILE):
    """items: list of (soup (T,3,3), bright rgb, dull rgb, opacity, double_sided)."""
    img = np.tile(BG, (tile, tile, 1))
    zbuf = np.full((tile, tile), np.inf)
    bayer = np.tile(BAYER, (tile // 4 + 1, tile // 4 + 1))[:tile, :tile]
    for soup, bright, dull, opacity, double in items:
        if opacity <= 0 or len(soup) == 0:
            continue
        n = E.face_normals(soup)
        centre = soup.mean(axis=1)
        view = cam.eye - centre
        view /= np.linalg.norm(view, axis=1, keepdims=True)
        facing = np.einsum("ij,ij->i", n, view)
        scr = cam.project(soup.reshape(-1, 3)).reshape(-1, 3, 3)
        for t in range(len(soup)):
            fa = facing[t]
            if fa <= 0 and not double:
                continue
            col = dull + (bright - dull) * min(1.0, abs(fa))
            p = scr[t]
            if (p[:, 2] <= 0.1).any():
                continue
            x0, x1 = int(max(0, math.floor(p[:, 0].min()))), int(min(tile - 1, math.ceil(p[:, 0].max())))
            y0, y1 = int(max(0, math.floor(p[:, 1].min()))), int(min(tile - 1, math.ceil(p[:, 1].max())))
            if x1 < x0 or y1 < y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = p
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
            w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
            w2 = 1 - w0 - w1
            inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            z = w0 * az + w1 * bz + w2 * cz
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            keep = inside & (z < sub) & (bayer[y0:y1 + 1, x0:x1 + 1] < opacity)
            sub[keep] = z[keep]
            img[y0:y1 + 1, x0:x1 + 1][keep] = np.clip(col, 0, 1)
    return img


def to_image(arr):
    return Image.fromarray((np.clip(arr, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8))


# --------------------------------------------------------------------------------------------------------------------
# The crystal and today's husk (read from the shipped FBX models)
# --------------------------------------------------------------------------------------------------------------------

def fbx_soup(path, radius):
    import author_omni_crystal_triangles as A
    v, faces = A._load(path)
    v = np.array(v, float)
    v -= v.mean(axis=0)
    v *= radius / np.abs(v).max()
    tris = []
    for f in faces:
        for i in range(1, len(f) - 1):
            tris.append((v[f[0]], v[f[i]], v[f[i + 1]]))
    return E._outward(np.array(tris))


def crystal_sheet(spec_name, out):
    spec = E.load_spec(spec_name)
    r = 3.0                                   # a mid-size crystal, inside the spec's 1.5-6 u
    eye = (0.0, 4.0, -spec["distances"]["chase"])   # behind and a little above the vessel, which flies +Z
    target = (0.0, 0.0, 6.0)
    cam = Camera(eye, target)
    crystal = fbx_soup("Assets/_Models/MassCrystalExport1_10-16-25.fbx", r)
    husk = fbx_soup("Assets/_Models/masscrystal.fbx", r)   # MassDandruff: 60 separate flat triangles

    # the capture beat's absorb point rides the hull; the burst is left in the world
    def at(soup, offset, scale=1.0):
        return soup * scale + np.asarray(offset)

    rows = []
    # TODAY: flare x3 on both tones, then the dandruff shell drifting along the course, fading by distance.
    speed = 30.0
    rate = 0.07 * speed                       # Impact.cs: distance += 0.07 / positionScale * dt * velocity
    today = []
    for label, flare, scale in (("snatch x1.5, flare x3", 3.0, 1.5), ("suction x0.55, flare x3", 3.0, 0.55)):
        today.append((label, render(cam, [(at(crystal, (0, 0, 2)), BRIGHT * flare, DULL * flare, 1.0, False)])))
    t_life = 3.0 / rate
    for t in (0.15, 0.45, t_life * 0.75):
        dist = rate * t
        # transform.position += distance every frame: the shell runs off along the course, accelerating
        travel = sum(rate * k / 60.0 for k in range(int(t * 60)))
        op = max(0.0, 1 - dist / 3.0)
        today.append((f"husk {t:.2f} s (opacity {op:.2f})",
                      render(cam, [(at(husk, (0, 0, 2 + travel + dist)), BRIGHT, DULL, op, True)])))
    rows.append((f"TODAY  - flare x3, then the dandruff husk (60 flat triangles) lives {t_life:.1f} s at speed {speed:.0f}"
                 f" ({3.0 / (0.07 * 10):.1f} s at 10, {3.0 / (0.07 * 3.46):.0f} s when slow)", today))

    # REDRAW: contrast flare, then the shard burst for each element at one moment, and the Mass burst over its life
    fl = spec["flare"]
    redraw = []
    for label, scale in (("snatch x1.5, face x%.1f body x%.2f" % (fl["face_gain"], fl["body_gain"]), 1.5),
                         ("suction x0.55, same flare", 0.55)):
        redraw.append((label, render(cam, [(at(crystal, (0, 0, 2), scale), BRIGHT * fl["face_gain"],
                                            DULL * fl["body_gain"], 1.0, False)])))
    life = spec["motion"]["life_seconds"]
    for u in (0.2, 0.5, 0.85):
        items = [(s + np.array([0, 0, 2.0]), BRIGHT, DULL, op, False) for s, op in E.pose(spec, "Mass", u, r)]
        redraw.append((f"burst {u * life:.2f} s of {life:.2f} s", render(cam, items)))
    rows.append((f"REDRAW - contrast flare, then 10 prism-cut shards strung into the wake, gone at {life:.2f} s", redraw))

    elems = []
    for el in ("Mass", "Charge", "Time", "Space", "Omni"):
        items = [(s + np.array([0, 0, 2.0]), BRIGHT, DULL, op, False) for s, op in E.pose(spec, el, 0.45, r)]
        elems.append((f"{el} ({spec['shards']['shape_by_element'][el]})", render(cam, items)))
    rows.append(("Each element is a SHAPE (the omni crystal's plates), never a colour - at 0.16 s", elems))

    phone = []
    small = Camera(eye, target, tile=int(TILE * 0.7), frame_h=int(FRAME_H * 0.7))
    for el, u in (("Mass", 0.3), ("Charge", 0.5)):
        items = [(s + np.array([0, 0, 2.0]), BRIGHT, DULL, op, False) for s, op in E.pose(spec, el, u, r)]
        img = to_image(render(small, items, tile=int(TILE * 0.7))).resize((TILE, TILE), Image.NEAREST)
        phone.append((f"phone: {el} at 70 % render scale", np.asarray(img) / 255.0))
    items = [(s + np.array([0, 0, 2.0]), BRIGHT, DULL, op, False) for s, op in E.pose(spec, "Mass", 0.3, 1.5)]
    phone.append(("smallest crystal (1.5 u)", render(cam, items)))
    far_cam = Camera((0, 4, -1000), target)
    items = [(s + np.array([0, 0, 2.0]), BRIGHT, DULL, op, False) for s, op in E.pose(spec, "Mass", 0.3, 6.0)]
    phone.append(("far view, 1,000 u (largest crystal)", render(far_cam, items)))
    rows.append(("Phone tier and distances", phone))

    pad, head, lab = 12, 30, 18
    cols = max(len(r[1]) for r in rows)
    W = pad + cols * (TILE + pad)
    H = 50 + sum(head + TILE + lab + pad for _ in rows)
    sheet = Image.new("RGB", (W, H), (14, 16, 24))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 14), f"Crystal capture R1 look sheet - offline facing two-tone, tiles are crops of a 1080p frame "
                      f"from the chase camera ({spec['distances']['chase']} u, 60 deg); crystal radius {r} u", fill=(230, 230, 230))
    y = 50
    for title, tiles in rows:
        d.text((pad, y + 8), title, fill=(200, 220, 160) if title.startswith("REDRAW") else (220, 200, 200))
        y += head
        for i, (label, arr) in enumerate(tiles):
            x = pad + i * (TILE + pad)
            sheet.paste(to_image(arr) if not isinstance(arr, Image.Image) else arr, (x, y))
            d.text((x, y + TILE + 3), label, fill=(190, 190, 190))
        y += TILE + lab + pad
    sheet.save(out)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.spec != "crystal_capture":
        ap.error("only the crystal capture has a sheet so far")
    print("wrote", crystal_sheet(a.spec, a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
