#!/usr/bin/env python3
"""By degrees: a pond under ice, a flounder's eye, a web in four pictures."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def under_the_ice():
    """A pond in the middle of winter, cut open: a lid of ice with snow lying on it, a bare tree and a fir on the banks, and under the ice the water still open, two fish hanging in it, weed standing, bubbles stuck beneath the lid, and a frog asleep in a hollow in the mud."""
    f = Figure()

    def bed(x):                                                  # how deep the bowl goes
        return -62.0 + 78.0 * min(1.0, (abs(x) / 82.0) ** 2.6)
    n = 27
    for i in range(n):
        x = -96.0 + 192.0 * (i + 0.5) / n
        t = 24.0 if abs(x) > 77.0 else bed(x)
        m = max(2, round((t + 88.0) / 7.2))
        for j in range(m):
            y = -88.0 + (t + 88.0) * (j + 0.5) / m
            if math.hypot((x - 34.0) / 19.0, (y + 67.0) / 14.0) < 1.0:   # the frog's hollow
                continue
            f.plate(at(x, y), NEAR, RIGHT, ((t + 88.0) / m * 0.90, 5.0, 192.0 / n * 0.92), "mud")
        for g in range(3):
            if abs(x) > 77.0 or abs(x) < 45.0 and not 15.0 < x < 53.0:
                f.plate(at(x, t + 1.6, -8.0 - 7.4 * g), UP, RIGHT, (6.8, 2.6, 192.0 / n * 0.92), "bank")
    for i in range(20):                                          # the ice, thick and level
        x = -74.0 + 148.0 * (i + 0.5) / 20
        for j in range(2):
            f.plate(at(x, 25.0 + 5.0 * j), NEAR, RIGHT, (4.6, 5.0, 6.9), "ice")
        for g in range(3):
            f.plate(at(x, 32.4 + 2.2 * max(0.0, math.sin(0.7 * i)), -2.0 - 7.4 * g), UP, RIGHT, (6.8, 3.0 + 2.0 * max(0.0, math.sin(0.7 * i)), 6.9), "snow")

    def fish(cx, cy, k, s):
        body(f, [at(cx - s * 15.0 * k, cy), at(cx - s * 9.0 * k, cy), at(cx, cy), at(cx + s * 9.0 * k, cy), at(cx + s * 14.0 * k, cy)], [1.8, 5.4 * k, 7.6 * k, 5.4 * k, 2.2], [1.6, 3.0, 4.4, 3.4, 1.8], 8, 13, "fish", thick=2.2,
             skip=lambda p: math.hypot(float(p @ RIGHT) - cx - s * 8.4 * k, float(p @ UP) - cy - 1.6) < 3.9 and float(p @ NEAR) > 0.0)
        f.plate(at(cx + s * 8.4 * k, cy + 1.6, 4.4), NEAR, RIGHT, (2.4, 2.4, 2.4), "eye")
        for g in (-1.0, 0.0, 1.0):
            d = W.unit(at(-s, 0.75 * g))
            f.plate(at(cx - s * 17.0 * k, cy + 3.2 * g) + d * 5.0, NEAR, d, (3.6, 2.2, 9.0), "fin")
        bar(f, at(cx + s * 3.0, cy + 9.4 * k), at(cx - s * 6.0, cy + 11.4 * k), 3.0, 2.0, "fin", 9.0)
    fish(-34.0, -6.0, 1.1, 1.0)
    fish(26.0, -24.0, 0.9, -1.0)
    for x, h in ((-20.0, 26.0), (-10.0, 20.0), (62.0, 18.0)):     # weed
        b = bed(x) + 3.0
        for i in range(int(h // 6)):
            f.plate(at(x + 2.4 * math.sin(1.4 * i), b + 6.0 * (i + 0.5)), NEAR, W.unit(at(0.5 * math.cos(1.4 * i), 1.0)), (2.8, 2.2, 6.2), "weed")
    for x, r in ((-58.0, 3.0), (-48.0, 2.4), (8.0, 3.2), (18.0, 2.4), (52.0, 2.8)):   # bubbles under the lid
        for k in range(5):
            a = TAU * k / 5
            f.plate(at(x + r * math.cos(a), 17.0 + r * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (2.4, 2.2, r * 1.0), "bubble")
    cx, cy = 34.0, -69.0                                          # the frog, tucked in
    body(f, [at(cx - 12.0, cy - 5.0, 1.0), at(cx - 7.0, cy - 3.0, 1.0), at(cx, cy - 0.6, 1.0), at(cx + 7.0, cy + 1.0, 1.0), at(cx + 12.6, cy - 0.4, 1.0)], [2.6, 5.4, 6.6, 5.6, 2.6], [2.6, 5.4, 6.6, 6.0, 3.0], 6, 10, "frog", thick=2.0)
    f.plate(at(cx + 7.6, cy + 8.4, 2.0), NEAR, RIGHT, (4.0, 4.0, 4.4), "eye")
    bar(f, at(cx - 13.0, cy - 9.6, 5.0), at(cx + 2.0, cy - 10.0, 5.0), 3.0, 2.6, "leg", 9.0)
    bar(f, at(cx - 11.0, cy - 6.0, 8.0), at(cx - 1.0, cy - 1.4, 8.6), 3.8, 2.4, "leg", 9.0)
    bar(f, at(cx + 7.0, cy - 5.0, 6.0), at(cx + 11.0, cy - 10.0, 6.0), 2.6, 2.4, "leg", 9.0)
    # a bare tree and a fir
    for a, b, w in (((-88.0, 28.0), (-87.0, 56.0), 4.6), ((-87.0, 57.0), (-80.0, 82.0), 3.4), ((-87.0, 50.0), (-97.0, 74.0), 3.0), ((-84.0, 66.0), (-68.0, 82.0), 2.6), ((-80.0, 83.0), (-83.0, 100.0), 2.2), ((-80.0, 80.0), (-68.0, 98.0), 2.2), ((-95.0, 70.0), (-104.0, 86.0), 2.2), ((-93.0, 66.0), (-91.0, 92.0), 2.0), ((-74.0, 77.0), (-60.0, 76.0), 2.0)):
        bar(f, at(*a, -8.0), at(*b, -8.0), w, w, "tree", 7.4)
    for j in range(6):
        w = 17.0 - 2.7 * j
        for s in (-1.0, 1.0):
            for g in range(2 if w > 8.0 else 1):
                r = w * (g + 0.5) / (2 if w > 8.0 else 1)
                f.plate(at(86.0 + s * r, 41.0 + 8.4 * j - 0.62 * r, -8.0), W.unit(NEAR + UP * 0.3), W.unit(at(s, -0.62)), (5.0, 3.0, w / (2 if w > 8.0 else 1) * 1.08), "fir")
    bar(f, at(86.0, 26.0, -8.0), at(86.0, 33.0, -8.0), 4.0, 4.0, "fir", 9.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def eye_goes_over():
    """How a flounder comes to lie on its side, in three steps from the top down: a little fish swimming upright like any other with one eye to each side, then a bigger one leaning over with its far eye come up over the edge of its head, then a broad flat fish lying on the sand with both eyes on top and a frill of fins all round."""
    f = Figure()

    def fish(o, u, n, L, H, eyes, part, frill):
        """A flat oval, head along u, its broad side facing n."""
        n = W.unit(n - u * float(n @ u))
        v = W.unit(np.cross(n, u))
        v = v if float(v @ UP) > -0.2 else -v
        cols = max(5, round(2.0 * L / 5.6))
        for i in range(cols):
            q = -1.0 + 2.0 * (i + 0.5) / cols
            h = H * math.sqrt(max(0.06, 1.0 - q * q)) * (1.0 + 0.10 * q)
            m = max(1, round(2.0 * h / 5.8))
            for j in range(m):
                s = -h + 2.0 * h * (j + 0.5) / m
                p = o + u * L * q + v * s + n * (3.4 * (1.0 - (s / max(h, 1.0)) ** 2) * (1.0 - q * q))
                if any(math.hypot(L * q - ex, s - ey) < er * 1.42 for ex, ey, er in eyes):
                    continue
                f.plate(p, W.unit(n + v * 0.4 * s / max(h, 1.0)), u, (2.0 * h / m * 0.90, 3.0, 2.0 * L / cols * 0.92), part)
            if abs(q) < 0.86 and frill > 0.0:                    # the fringe, above and below
                for s in (-1.0, 1.0):
                    d = W.unit(v * s - u * 0.35)
                    f.plate(o + u * L * q + v * s * (h + 1.2) + d * frill * 0.55, n, d, (2.0 * L / cols * 0.62, 2.0, frill), "fin")
        for g in (-1.5, -0.5, 0.5, 1.5):                         # the tail, a fan
            d = W.unit(-u + v * 0.36 * g)
            w = 2.6 + L * 0.055
            f.plate(o - u * (L + 1.6) + v * g * (w + 0.5) + d * L * 0.20, n, d, (w, 2.4, L * 0.38), "tail")
        for ex, ey, er in eyes:
            c = o + u * ex + v * ey + n * 3.6
            f.plate(c, n, u, (er * 1.05, 4.0, er * 1.05), "eye")     # a bright bead in a dark socket
        return v
    u = W.unit(at(1.0, 0.05))
    fish(at(-42.0, 78.0), u, NEAR, 24.0, 13.0, [(13.0, 2.4, 4.6)], "fish", 6.0)
    fish(at(24.0, 38.0), W.unit(at(1.0, -0.12)), W.unit(NEAR + UP * 0.75), 34.0, 21.0, [(21.0, -1.0, 5.4), (15.0, 13.0, 5.4)], "fish", 8.0)
    fish(at(-2.0, -44.0), W.unit(at(1.0, 0.0, 0.10)), W.unit(NEAR * 0.62 + UP), 58.0, 38.0, [(41.0, -3.0, 6.6), (32.0, 15.0, 6.6)], "fish", 11.0)
    for i in range(23):                                          # the sand it lies on
        for g in range(3):
            x, z = -92.0 + 8.4 * i, 46.0 - 8.4 * g
            y = -56.0 - 0.60 * z - 6.0
            f.plate(at(x, y + 1.4 * math.sin(1.7 * i + g), z), W.unit(NEAR * 0.62 + UP), RIGHT, (7.4, 2.8, 7.6), "sand")
    for (x0, y0), (x1, y1) in (((-6.0, 68.0), (6.0, 58.0)), ((46.0, 12.0), (42.0, -4.0))):
        a, b = at(x0, y0, 4.0), at(x1, y1, 4.0)
        d = W.unit(b - a)
        s = W.unit(np.cross(NEAR, d))
        bar(f, a, b, 3.0, 2.6, "arrow", 6.0)
        for g in (-1.0, 1.0):
            v = W.unit(-d + s * 0.8 * g)
            f.plate(b + d * 4.6 + v * 5.4, NEAR, v, (3.0, 2.6, 8.4), "arrow")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def web_by_degrees():
    """How a garden spider makes its web, in four pictures, the same forked twig each time: one thread let out from arm to arm, then a second dropped from its middle to make a Y, then all the spokes with a rim to hold them, then the round upon round of sticky thread and the spider in the middle."""
    f = Figure()
    for k, (cx, cy) in enumerate(((-52.0, 50.0), (52.0, 50.0), (-52.0, -54.0), (52.0, -54.0))):
        # the fork: a foot, and two arms that curve up
        for s in (-1.0, 1.0):
            way = [(0.0, -40.0), (13.0, -35.0), (27.0, -25.0), (36.0, -9.0), (39.0, 9.0), (37.0, 27.0), (40.0, 42.0)]
            for (x0, y0), (x1, y1) in zip(way, way[1:]):
                bar(f, at(cx + s * x0, cy + y0), at(cx + s * x1, cy + y1), 4.6 - 0.05 * (y0 + 40.0) * 0.6, 4.4, "twig", 8.0)
        bar(f, at(cx, cy - 42.0), at(cx, cy - 50.0), 5.0, 5.0, "twig", 9.0)
        f.plate(at(cx + 44.0, cy + 30.0), W.unit(NEAR + UP * 0.4), W.unit(at(1.0, 0.8)), (4.4, 2.0, 8.0), "leaf")
        T = 1.7

        def rim(a):                                              # where a spoke at this angle meets the wood or the rim thread
            return 31.0 + 2.0 * math.cos(2.0 * a)
        if k == 0:
            for i in range(11):
                q = (i + 0.5) / 11
                f.plate(at(cx - 34.0 + 68.0 * q, cy + 26.0 - 6.0 * math.sin(math.pi * q)), NEAR, W.unit(at(1.0, -0.25 * math.cos(math.pi * q))), (T, T, 5.7), "thread")
        if k == 1:
            for b in ((-34.0, 27.0), (34.0, 27.0), (0.0, -34.0)):
                bar(f, at(cx, cy + 3.0), at(cx + b[0], cy + b[1]), T, T, "thread", 6.0)
        if k >= 2:
            N = 12
            for i in range(N):
                a = TAU * (i + 0.5) / N
                b = TAU * (i + 1.5) / N
                r0 = 7.0 if k == 3 else 2.0
                bar(f, at(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), at(cx + rim(a) * math.cos(a), cy + rim(a) * math.sin(a)), T, T, "thread", 8.0)
                rs = (rim(a),) if k == 2 else (12.0, 18.2, 24.4, rim(a))
                for r in rs:
                    p, q = at(cx + r * math.cos(a), cy + r * math.sin(a), 1.8), at(cx + r * math.cos(b), cy + r * math.sin(b), 1.8)
                    f.plate((p + q) * 0.5, NEAR, W.unit(q - p), (T, T, float(np.linalg.norm(q - p)) * 0.80), "thread")
        if k == 3:                                               # the spider, head down
            shell(f, at(cx, cy + 2.6, 4.0), UP, RIGHT, NEAR, 5.6, 4.4, 3.6, 3, 7, "spider", thick=2.0)
            f.plate(at(cx, cy - 5.0, 4.0), NEAR, UP, (4.6, 3.4, 4.6), "spider")
            for s in (-1.0, 1.0):
                for a in (0.95, 0.35, -0.45, -1.05):
                    d = at(s * math.cos(a), math.sin(a))
                    f.plate(at(cx + s * 2.6, cy - 3.4, 5.0) + d * 6.6, NEAR, d, (1.7, 1.7, 9.0), "leg")
        # the frame corners tie to the wood
        if k >= 2:
            for a in (0.75, math.pi - 0.75, -0.35, math.pi + 0.35):
                p = at(cx + rim(a) * math.cos(a), cy + rim(a) * math.sin(a))
                q = p + at(math.cos(a), math.sin(a)) * 6.4
                bar(f, p, q, T, T, "thread", 9.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "UnderTheIce": (under_the_ice, "A pond in midwinter cut open: snow on a lid of ice, a bare tree and a fir, two fish and weed in the open water, bubbles under the lid, a frog asleep in the mud", "The lid is what keeps it warm. Each element is its own plant."),
    "EyeGoesOver": (eye_goes_over, "How a flounder comes to lie on its side in three steps: upright with an eye to each side, leaning with one eye coming over, flat on the sand with both eyes on top", "It was born like everyone else, and one eye had other plans. Each element is its own plant."),
    "WebByDegrees": (web_by_degrees, "How a spider makes an orb web in four pictures: one thread across, a Y, the spokes and rim, the spiral with the spider in the middle", "It has never seen one finished, and gets it right in the dark. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
