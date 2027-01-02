#!/usr/bin/env python3
"""Two killer whales making a wave to wash a seal off the ice."""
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


def all_together_now():
    """Killer whales washing a seal off the ice: at the upper right a thick slab of sea ice is tipped up by a wave, and a fat seal with a round head and an eye is sliding down it toward the water; two killer whales, side on, one under the other, swim in step toward the slab, each with a tall straight back fin, a pale patch behind the eye and a pale saddle; over them the sea heaps up into one big wave that runs under the ice."""
    f = Figure()
    B = ((-58, 0), (-46, 10), (-30, 17), (-10, 20), (-7, 42), (0, 44), (4, 20), (20, 17), (36, 11), (46, 3), (48, -4), (40, -11), (22, -16), (15, -30), (4, -34), (4, -17), (-20, -15), (-42, -8), (-58, -4), (-72, -12), (-68, -1), (-74, 10))
    pale = lambda: ((31.0, 5.0, 4.2), (25.0, 6.4, 4.2), (-13.0, 8.0, 3.8), (-20.0, 6.0, 3.6))
    shape(f, B, -34.0, -22.0, 0.86, "whale", 7.0, 3.6, holes=pale())
    shape(f, B, -16.0, -76.0, 0.86, "whale", 7.0, 3.6, holes=pale())
    def sea(x):                                                          # one big wave, crest at x = -12
        return 26.0 + 27.0 * math.exp(-((x + 14.0) / 26.0) ** 2) - (9.0 if x > 40.0 else 0.0) * min(1.0, (x - 40.0) / 20.0)
    for m in range(32):
        x = -92.0 + 184.0 * (m + 0.5) / 32
        a, b = at(x - 3.1, sea(x - 3.1)), at(x + 3.1, sea(x + 3.1))
        f.plate(0.5 * (a + b), NEAR, W.unit(b - a), (6.0, 30.0, float(np.linalg.norm(b - a)) * 0.95), "sea")
    u = W.unit(at(1.0, -0.42)); n = W.unit(at(0.42, 1.0))
    c = at(44.0, 52.0)
    for m in range(9):                                                   # the slab, tipped away from the wave
        f.plate(c + u * (-40.0 + 10.0 * m), NEAR, n, (9.4, 40.0, 13.0 - (2.0 if m in (0, 8) else 0.0)), "ice")
    seal = ((-40, 2), (-48, 12), (-36, 12), (-24, 16), (-8, 24), (8, 26), (18, 26), (24, 32), (33, 33), (40, 27), (47, 24), (45, 18), (36, 16), (32, 10), (24, 4), (18, -4), (12, 2), (-10, 0))
    rot = lambda x, y: (float(np.dot(u, RIGHT)) * x + float(np.dot(n, RIGHT)) * y, float(np.dot(u, UP)) * x + float(np.dot(n, UP)) * y)
    o = c + n * 9.0 + u * 4.0
    shape(f, [rot(*q) for q in seal], float(np.dot(o, RIGHT)), float(np.dot(o, UP)), 0.92, "seal", 15.0, 3.6, holes=((*rot(34.5, 26.0), 2.8),))
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AllTogetherNow": (all_together_now, "Two killer whales making a wave to wash a seal off the ice.", "They have not touched the seal. They have only moved the floor. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
