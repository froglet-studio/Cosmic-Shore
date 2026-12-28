#!/usr/bin/env python3
"""A river from the snow to the sea, as on a map: mountains, two streams that join, wide bends with a cut-off lake, and a delta."""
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


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")

def never_goes_back():
    """A river from its beginning to its end, drawn as on a map from the top down: three mountains with snow on their tops, two streams that run together, wide
    bends across a plain with a cut-off lake beside them and a few trees, and at the foot a fan of small channels running out into the waves of the sea."""
    f = Figure()
    for ox, oy, k in ((-52.0, 64.0, 0.95), (4.0, 70.0, 1.2), (56.0, 62.0, 0.9)):
        shape(f, ((-28, 0), (-17, 19), (-9, 16), (-2, 22), (5, 15), (13, 21), (28, 0)), ox, oy, k, "mountain", 5.0, 4.4)
        shape(f, ((-14, 25), (0, 45), (11, 27), (5, 20), (-2, 27), (-9, 21)), ox, oy, k, "snow", 7.0, 3.6)
    def smooth(pts):
        out = []
        for k in range(len(pts) - 1):
            a, b, c, d = (np.array(pts[min(len(pts) - 1, max(0, k + v))], float) for v in (-1, 0, 1, 2))
            for u in np.arange(0, 1, 0.2):
                out.append(tuple(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
        return out + [tuple(pts[-1])]
    chain(f, smooth([(-26, 62), (-20, 52), (-8, 45), (1, 36)]), 3.6, 5.0, "stream", 3.4, step=5.2)
    chain(f, smooth([(34, 62), (28, 51), (16, 46), (5, 36)]), 3.6, 5.0, "stream", 3.4, step=5.2)
    chain(f, smooth([(3, 32), (8, 22), (30, 18), (40, 6), (28, -6), (4, -8), (-18, -14), (-28, -28), (-14, -40), (4, -44), (10, -56)]), 6.4, 12.0, "river", 4.0, step=5.4)
    chain(f, [(-32 + 14 * math.cos(math.radians(q)), 14 + 11 * math.sin(math.radians(q)), 0) for q in range(-30, 231, 20)], 6.0, 6.0, "cut-off lake", 4.0, step=5.2)
    for x, y in ((62, 8), (72, -4), (58, -18), (-62, -8), (-56, -30), (38, -34), (-70, 22)):
        f.plate(at(x, y), NEAR, UP, (3.0, 3.0, 7.0), "tree")
        orb(f, x, y + 9, 0, 5.6, "tree", 3.0)
    for a in (205, 232, 258, 284, 310, 336):
        q = math.radians(a)
        L = 34 / max(0.62, abs(math.sin(q)))
        chain(f, ((10 + 9 * math.cos(q), -60 + 7 * math.sin(q), 0), (10 + 0.55 * L * math.cos(q), -60 + 0.55 * L * math.sin(q), 0), (10 + L * math.cos(q + 0.08), -60 + L * math.sin(q + 0.08), 0)), 6.0, 3.6, "channel of the delta", 3.6, step=5.2)
    for j, y in enumerate((-101, -112, -123)):
        n = 21
        for i in range(n):
            x = -80 + 8.0 * i
            z = 1.35 * i + 1.4 * j
            f.plate(at(x, y + 2.6 * math.sin(z)), NEAR, W.unit(RIGHT + UP * 0.45 * math.cos(z)), (4.0, 4.0, 7.6), "waves of the sea")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NeverGoesBack": (never_goes_back, "A river from the snow to the sea, as on a map: mountains, two streams that join, wide bends with a cut-off lake, and a delta.", "It takes the long way, and is late for nothing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
