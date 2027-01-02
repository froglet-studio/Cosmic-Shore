#!/usr/bin/env python3
"""A queen bee in the ring of workers that feed her."""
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


def everyone_faces_her():
    """A queen honeybee and her court, seen from above: in the middle one very large bee with a broad head, two short feelers, short wings laid back, a narrow waist and a long banded belly; all round her in a ring, every head turned inward, fourteen small worker bees, each with a banded belly and two wings, waiting to feed her."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.9 * p, n, a, tuple(0.9 * v for v in s), part)
    def bug(p, u, k, part):
        s = W.unit(np.cross(u, NEAR))
        f.plate(p + u * (k * 11.0), NEAR, u, (k * 8.4, k * 6.0, k * 5.0), part + " head")
        for m, w in enumerate((10.0, 12.4, 10.0)):
            f.plate(p + u * (k * (5.6 - 3.4 * m)), NEAR, u, (k * w, k * 7.0, k * 3.0), part + " chest")
        for m in range(5):
            w = (12.0, 14.6, 14.0, 11.0, 6.0)[m]
            f.plate(p - u * (k * (6.4 + 4.6 * m)), NEAR, u, (k * w, k * 7.0, k * 3.3), part + " belly")
        for g in (-1.0, 1.0):
            v = W.unit(-u + s * (0.72 * g))
            for m, w in enumerate((3.4, 5.4, 5.6)):
                f.plate(p + u * (k * 1.0) + s * (g * k * 5.0) + v * (k * (3.6 + 4.6 * m)) + NEAR * (k * 4.6), NEAR, v, (k * w, k * 1.6, k * 4.3), part + " wing")
    small = f.plate
    f.plate = lambda p, n, a, s, part: small(1.22 * p, n, a, tuple(1.22 * v for v in s), part)
    # the queen, her narrow waist at the crystal
    u = W.unit(at(-0.12, 1.0)); s = W.unit(np.cross(u, NEAR))
    for m, w in enumerate((17.0, 23.0, 24.0, 19.0)):                     # chest
        f.plate(u * (16.5 + 5.4 * m), NEAR, u, (w, 17.0, 5.0), "queen chest")
    for m, w in enumerate((21.0, 25.0, 21.0)):                           # a broad square head, eyes at its corners
        f.plate(u * (40.0 + 4.6 * m), NEAR, u, (w, 15.0, 4.2), "queen head")
    for m, w in enumerate((14.0, 24.0, 28.0, 28.0, 25.0, 19.0, 11.0)):   # belly: a band, a gap, a band
        f.plate(-u * (16.5 + 6.6 * m), NEAR, u, (w, 17.0, 4.6), "queen belly")
    for g in (-1.0, 1.0):
        f.plate(u * 55.0 + s * (g * 5.0), NEAR, W.unit(u - s * 0.4 * g), (4.6, 7.0, 7.0), "jaw")
        v = W.unit(-u + s * (0.95 * g))
        for m, w in enumerate((5.0, 8.0, 10.0, 11.0, 9.0, 5.0)):
            f.plate(u * 22.0 + s * (g * 13.0) + v * (5.6 * m) + NEAR * 6.0, NEAR, v, (w, 2.0, 5.2), "queen wing")
    f.plate = small
    n = 14
    for m in range(n):
        a = TAU * (m + 0.5) / n
        k = 1.2
        p = at(80.0 * math.cos(a), 94.0 * math.sin(a))
        bug(p, W.unit(-p), k, "bee")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EveryoneFacesHer": (everyone_faces_her, "A queen bee in the ring of workers that feed her.", "She has not been alone since the day she was crowned. Nobody has asked her about it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
