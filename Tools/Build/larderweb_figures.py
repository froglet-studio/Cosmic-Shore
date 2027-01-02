#!/usr/bin/env python3
"""A spider and its parcel."""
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


def saved_for_later():
    """A garden spider wrapping its catch: an orb web's spokes and rings fill the picture's back; in the middle a big spider, head down, with eight legs; below it, held in its lowest legs, a fly rolled in broad bands of silk, its big-eyed head and two wings still sticking out."""
    f = Figure()
    C = at(0.0, 0.0, -14.0)
    N = 12
    dirs = [at(math.cos(TAU * (q + 0.5) / N), math.sin(TAU * (q + 0.5) / N)) for q in range(N)]
    for q, u in enumerate(dirs):
        for m in range(8):
            f.plate(C + u * (18.0 + 11.6 * m), NEAR, u, (2.6, 2.6, 11.2), "spoke")
        v = dirs[(q + 1) % N]
        for r in (36.0, 58.0, 80.0, 101.0):
            a, b = C + u * r, C + v * r
            n = max(1, round(float(np.linalg.norm(b - a)) / 14.0))
            for m in range(n):
                f.plate(a + (b - a) * (m + 0.5) / n, NEAR, W.unit(b - a), (2.6, 2.6, float(np.linalg.norm(b - a)) / n * 0.93), "ring")
    for m, w in enumerate((14.0, 26.0, 33.0, 36.0, 34.0, 25.0, 13.0)):    # the round belly, then the head part below it
        f.plate(at(0.0, 68.0 - 6.4 * m, 4.0), NEAR, UP, (w, 22.0, 6.0), "spider")
    for m, w in enumerate((15.0, 20.0, 15.0)):
        f.plate(at(0.0, 23.0 - 5.0 * m, 8.0), NEAR, UP, (w, 13.0, 4.8), "spider")
    for g in (-1.0, 1.0):
        for pts in (((9.0, 23.0), (32.0, 48.0), (54.0, 84.0)), ((9.0, 20.0), (42.0, 32.0), (76.0, 36.0)), ((9.0, 16.0), (40.0, 8.0), (62.0, -20.0)), ((8.0, 12.0), (30.0, 0.0), (24.0, -26.0))):
            chain(f, [(g * a, b) for a, b in pts], 6.6, 4.0, "leg", 6.0, step=8.0, z=8.0)
    for m, w in enumerate((14.0, 20.0, 24.0, 25.0, 24.0, 21.0)):          # the parcel
        f.plate(at(-22.0 + 7.4 * m, -34.0 + 1.5 * (m % 2), 8.0), NEAR, W.unit(at(1.0, 0.12)), (w, 0.9 * w, 6.6), "silk")
    f.plate(at(24.0, -32.0, 8.0), NEAR, UP, (9.0, 17.0, 19.0), "fly")
    for b in (-6.0, 6.0):
        f.plate(at(32.0, -31.0 + b, 9.0), NEAR, UP, (9.0, 13.0, 10.0), "flyeye")
    for a, b in ((0.35, -1.0), (-0.5, -1.0)):
        u = W.unit(at(a, b))
        for m, w in enumerate((8.0, 12.0, 11.0, 6.0)):
            f.plate(at(4.0, -44.0, 4.0) + u * (4.0 + 7.0 * m), NEAR, u, (w, 2.6, 6.6), "wing")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SavedForLater": (saved_for_later, "A garden spider in its web, wrapping a fly in silk.", "It comes with its own cupboard and its own string. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
