#!/usr/bin/env python3
"""An orchid mantis."""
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


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def chain(f, pts, w0, w1, part, thick=4.0, step=5.6, z=0.0):
    """A limb along a line of points, thinning from w0 to w1."""
    P = [at(p[0], p[1], p[2] if len(p) > 2 else z) for p in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    T, n = sum(L), max(1, round(sum(L) / step))
    for i in range(n):
        s, k = T * (i + 0.5) / n, 0
        while k < len(L) - 1 and s > L[k]:
            s -= L[k]
            k += 1
        d = W.unit(P[k + 1] - P[k])
        q = (i + 0.5) / n
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n * 0.92), part)


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def puffs(f, cx, cy, cz, r, part, size=7.4):
    k = int(6 + 0.103 * r * r)
    for i in range(k):
        z = 1.0 - (2.0 * i + 1.0) / k
        q = 2.39996 * i
        o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
        f.plate(at(cx, cy, cz) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.3)), (size, 3.4, size), part)


def same_dress():
    """An orchid mantis beside the orchid it dresses as, on one arching stem: at the left a moth orchid flower face on, three narrow sepals, two broad round petals and a small lip; at the right, on the same stem, a mantis from in front in the same outline: its four walking legs each carry a broad petal and are spread like the flower's, and where the top sepal would be stands a long neck with a three-cornered head, two pointed eyes, feelers and a pair of folded grasping arms; a small bee flies in between them from above."""
    f = Figure()
    chain(f, ((-86.0, -112.0), (-74.0, -80.0), (-46.0, -58.0), (0.0, -50.0), (46.0, -56.0), (84.0, -76.0)), 7.0, 5.0, "stem", 7.0, step=9.0, z=-16.0)
    def petal(o, ang, ws, r0, step, part, z=0.0):
        u = at(math.cos(math.radians(ang)), math.sin(math.radians(ang)))
        for m, w in enumerate(ws):
            f.plate(o + u * (r0 + step * m) + NEAR * z, NEAR, u, (w, 4.0, step * 0.94), part)
    O = at(-50.0, 2.0)                                                   # the flower
    for a in (90.0, 214.0, 326.0):
        petal(O, a, (9.0, 15.0, 17.0, 16.0, 11.0, 5.0), 13.0, 6.6, "sepal", -4.0)
    for a in (12.0, 168.0):
        petal(O, a, (12.0, 25.0, 34.0, 37.0, 34.0, 24.0), 11.0, 6.0, "petal")
    for m, w in enumerate((9.0, 15.0, 13.0, 7.0)):
        f.plate(O + UP * (3.0 - 6.0 * m) + NEAR * (6.0 + 2.0 * m), NEAR, UP, (w, 6.0, 5.6), "lip")
    M = at(50.0, 2.0)                                                    # the mantis
    for a in (16.0, 164.0, 218.0, 322.0):
        u = at(math.cos(math.radians(a)), math.sin(math.radians(a)))
        s = W.unit(np.cross(u, NEAR))
        for m in range(6):
            f.plate(M + u * (12.0 + 7.0 * m), NEAR, u, (4.6, 6.0, 6.6), "leg")
        for m, w in enumerate((10.0, 15.0, 15.0, 9.0)):                  # the petal on the thigh
            for g in (-1.0, 1.0):
                f.plate(M + u * (18.0 + 6.4 * m) + s * g * (2.8 + 0.5 * w), NEAR, u, (w, 3.4, 6.0), "lobe")
        chain(f, ((float((M + u * 51.0) @ RIGHT), float((M + u * 51.0) @ UP)), (float((M + u * 58.0) @ RIGHT), float((M + u * 58.0) @ UP) - 13.0)), 3.4, 3.0, "leg", 3.4, step=6.6)
    for m, w in enumerate((8.0, 14.0, 18.0, 18.0, 13.0, 9.0, 8.0, 8.0, 8.0)):    # the belly, and the long neck above it
        f.plate(M + UP * (6.0 * m - 21.0) + NEAR * 5.0, NEAR, UP, (w, 9.0, 5.6), "mantis")
    for m, w in enumerate((8.0, 16.0, 24.0, 26.0)):                      # head: three corners, point down
        f.plate(M + UP * (33.0 + 4.6 * m) + NEAR * 6.0, NEAR, UP, (w, 10.0, 4.3), "head")
    for g in (-1.0, 1.0):
        f.plate(M + UP * 51.0 + RIGHT * 19.5 * g + NEAR * 6.0, NEAR, W.unit(at(0.45 * g, 1.0)), (8.0, 9.0, 14.0), "eye")
        for m in range(4):
            f.plate(M + UP * (54.0 + 6.0 * m) + RIGHT * (4.0 + 2.0 * m) * g + NEAR * 6.0, NEAR, W.unit(at(0.33 * g, 1.0)), (2.6, 2.6, 5.8), "feeler")
        q = lambda a, b: M + RIGHT * a * g + UP * b + NEAR * 14.0
        for p0, p1, w in ((q(6.0, 24.0), q(24.0, 34.0), 5.6), (q(24.0, 34.0), q(30.0, 50.0), 4.6)):
            for m in range(3):
                f.plate(p0 + (p1 - p0) * (m + 0.5) / 3, NEAR, W.unit(p1 - p0), (w, w, 6.0), "arm")
    B = at(-8.0, 84.0)                                                    # the bee
    for m, w in enumerate((9.0, 13.0, 9.0, 15.0, 11.0, 13.0, 8.0)):
        f.plate(B + RIGHT * (5.0 * m - 15.0) + UP * (1.2 * m), NEAR, RIGHT, (w, 0.9 * w, 4.4), "bee")
    for d in (-0.4, 0.9):
        u = W.unit(at(d, 1.0))
        for m, w in enumerate((5.0, 9.0, 10.0, 6.0)):
            f.plate(B + RIGHT * -3.0 + UP * 7.0 + u * (3.0 + 5.4 * m), NEAR, u, (w, 2.4, 5.0), "wing")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SameDress": (same_dress, "An orchid mantis on a stem beside the orchid it copies.", "One of them gives nectar. The other gives no refunds. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
