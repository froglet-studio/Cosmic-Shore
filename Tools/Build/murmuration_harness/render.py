#!/usr/bin/env python3
"""Draw the harness's recorded flights (run.sh --frames <dir>) as GIFs: one per rule, the SHIPPED core's motion at the
game's flock size (24), each bird a short streak along its velocity, a vessel (the striker) as a red diamond.

    bash Tools/Build/murmuration_harness/run.sh --frames /tmp/mframes
    python3 Tools/Build/murmuration_harness/render.py /tmp/mframes <out dir>

A picture of the MATH, not a capture of the game: bodies, lighting and the world are the editor's to judge.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

STYLE = {  # rule: (title, background, colour per key, every n-th frame)
    "spindle-swifts": ("Spindle Swifts - colour = birth vortex", (16, 22, 34), [(60, 210, 200), (250, 170, 60)]),
    "kite-tail": ("Kite Tail - head to tail by rank", (250, 240, 225), None),
    "hourglass-swarm": ("Hourglass Swarm - colour = side of the split", (18, 12, 24), [(250, 140, 60), (150, 90, 220)]),
    "flashburst-sardine": ("Flashburst - white while it flashes", (4, 12, 28), [(160, 190, 240), (255, 255, 255)]),
}


def kite_colour(t):
    a, b = (255, 90, 40), (40, 200, 170)
    return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))


def main(src, out):
    os.makedirs(out, exist_ok=True)
    size = 360
    for name, (title, bg, cols) in STYLE.items():
        path = os.path.join(src, name + ".json")
        if not os.path.exists(path):
            continue
        frames = json.load(open(path))["frames"]
        tail = [p for f in frames[-40:] for p in f["p"]]
        cx = sum(p[0] for p in tail) / len(tail); cy = sum(p[1] for p in tail) / len(tail); cz = sum(p[2] for p in tail) / len(tail)
        spread = sorted(max(abs(p[0] - cx), abs(p[1] - cy), abs(p[2] - cz)) for p in tail)[int(0.95 * len(tail)) - 1]
        scale = size * 0.4 / max(spread, 1e-3)
        imgs = []
        for i, f in enumerate(frames[::2]):
            pts = f["p"]
            mx = sum(p[0] for p in pts) / len(pts); my = sum(p[1] for p in pts) / len(pts); mz = sum(p[2] for p in pts) / len(pts)
            if name == "spindle-swifts":
                mx, my, mz = 0.0, 0.0, 0.0          # the vortices are fixed in the roost's frame
            ang = 0.25 if name == "spindle-swifts" else i * 0.012
            ca, sa = math.cos(ang), math.sin(ang)

            def proj(x, y, z):
                x, y, z = x - mx, y - my, z - mz
                x, z = ca * x + sa * z, -sa * x + ca * z
                return size / 2 + x * scale, size / 2 - y * scale, z

            im = Image.new("RGB", (size, size), bg)
            dr = ImageDraw.Draw(im)
            n = len(pts)
            order = sorted(range(n), key=lambda j: -proj(*pts[j][:3])[2])
            for j in order:
                p = pts[j]
                x0, y0, _ = proj(*p[:3])
                v = math.sqrt(p[3] ** 2 + p[4] ** 2 + p[5] ** 2) or 1.0
                x1, y1, _ = proj(p[0] - p[3] / v * 0.9, p[1] - p[4] / v * 0.9, p[2] - p[5] / v * 0.9)
                c = kite_colour(j / max(1, n - 1)) if cols is None else cols[max(0, p[6]) % len(cols)]
                dr.line([x1, y1, x0, y0], fill=c, width=3)
                dr.ellipse([x0 - 3, y0 - 3, x0 + 3, y0 + 3], fill=c)
            if "s" in f:
                sx, sy, _ = proj(*f["s"])
                dr.polygon([(sx, sy - 8), (sx + 8, sy), (sx, sy + 8), (sx - 8, sy)], fill=(230, 40, 40))
            dr.text((6, 6), title, fill=(60, 60, 60) if sum(bg) > 300 else (200, 200, 200))
            imgs.append(im.convert("P", palette=Image.ADAPTIVE, colors=48))
        imgs[0].save(os.path.join(out, name + ".gif"), save_all=True, append_images=imgs[1:], duration=60, loop=0, optimize=True)
        print("wrote", os.path.join(out, name + ".gif"), len(imgs), "frames")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
