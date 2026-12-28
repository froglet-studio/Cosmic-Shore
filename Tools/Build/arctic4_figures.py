#!/usr/bin/env python3
"""Four from the far north: a walrus, a reindeer, a narwhal and a polar bear."""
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


def white_most_of_the_year(seed=0):
    """Four animals of the far north side on, two over two: a walrus with two long tusks and whiskers; a
    reindeer with great antlers; a narwhal with its long twisted tusk; and a polar bear with its high rump and long neck."""
    f = Figure()
    # walrus
    ox, oy = -56.0, 22.0
    strip(f, ox, oy, "ice")
    beast(f, ox, oy, ((-46, 6), (-38, 15), (-20, 26), (-2, 40), (6, 52), (16, 58), (28, 55), (34, 44), (32, 34), (22, 28), (20, 14), (14, 6), (-16, 5)), "great body and blunt head", (20, 49), 4.2, 3.7)
    for x, z in ((23, 8), (31, 6)):
        chain(f, ((ox + x, oy + 35, z), (ox + x + 1, oy + 22, z), (ox + x - 1, oy + 9, z)), 5.0, 2.4, "long tusk", 4.0, step=4.4)
    for i in range(4):
        chain(f, ((ox + 33, oy + 43 - 3 * i, 6), (ox + 44, oy + 45 - 5 * i, 8)), 2.0, 1.4, "whisker", 2.0, step=4.2)
    chain(f, ((ox + 6, oy + 18, 9), (ox + 2, oy + 9, 11), (ox + 14, oy + 6, 12)), 8.0, 5.0, "front flipper", 4.0, step=4.6)
    for s in (-1.0, 1.0):
        chain(f, ((ox - 44, oy + 8, 3 * s), (ox - 56, oy + 9 + 5 * s, 4 * s)), 6.0, 4.0, "hind flipper", 3.4, step=4.6)
    # reindeer
    ox, oy = 52.0, 6.0
    strip(f, ox, oy, "ice")
    legs(f, ox, oy, (-26, -20, 4, 10), 30, 4.6)
    beast(f, ox, oy, ((-32, 32), (-32, 48), (-22, 53), (2, 52), (12, 60), (17, 72), (24, 75), (31, 68), (41, 60), (39, 54), (29, 56), (24, 48), (18, 34), (4, 29), (-14, 29)), "body and long nose", (26, 67), 3.6, 3.3)
    for s, z in ((0, 5), (5, -5)):
        x0, y0 = ox + 18 + s, oy + 75
        chain(f, ((x0, y0, z), (x0 - 10, y0 + 12, z), (x0 - 13, y0 + 26, z), (x0 - 4, y0 + 40, z)), 4.0, 2.8, "beam of the antler", 3.4, step=4.8)
        for u, v, p, q in ((-3, 4, 14, 10), (-12, 16, -25, 23), (-12, 28, -23, 38), (-9, 33, 2, 31)):
            chain(f, ((x0 + u, y0 + v, z), (x0 + p, y0 + q, z)), 3.0, 2.2, "tine of the antler", 3.0, step=4.4)
    chain(f, ((ox + 17, oy + 68, 4), (ox + 9, oy + 67, 6)), 4.4, 2.6, "ear", 2.8, step=4.2)
    for i in range(3):
        chain(f, ((ox + 13 + 3 * i, oy + 48 + 3 * i, 3), (ox + 16 + 3 * i, oy + 38 + 4 * i, 3)), 3.0, 2.0, "white mane under the neck", 2.8, step=4.2)
    # narwhal
    ox, oy = -58.0, -72.0
    beast(f, ox, oy, ((-46, 24), (-34, 28), (-18, 34), (4, 35), (22, 31), (30, 24), (31, 16), (22, 9), (4, 5), (-16, 10), (-34, 20)), "blunt headed whale", (21, 21), 4.2, 3.6)
    for s in (-1.0, 1.0):
        chain(f, ((ox - 45, oy + 24, 3 * s), (ox - 54, oy + 27 + 9 * s, 4 * s), (ox - 58, oy + 27 + 15 * s, 4 * s)), 8.0, 3.6, "tail fluke", 3.4, step=4.6)
    chain(f, ((ox + 8, oy + 9, 8), (ox + 1, oy - 3, 10), (ox - 5, oy - 7, 10)), 7.0, 4.0, "flipper", 3.4, step=4.4)
    for i in range(10):
        x = ox + 33 + 4.4 * i
        f.plate(at(x, oy + 23 + 1.5 * i, 0), NEAR, RIGHT + UP * (1.0 if i % 2 else -0.4), (5.6 - 0.36 * i, 3.4, 4.4), "twisted tusk")
    # polar bear
    ox, oy = 54.0, -84.0
    strip(f, ox, oy, "ice")
    legs(f, ox, oy, (-28, -18, 6, 16), 22, 9.0)
    beast(f, ox, oy, ((-36, 22), (-37, 38), (-28, 50), (-10, 53), (6, 49), (18, 50), (28, 54), (38, 50), (50, 41), (50, 35), (38, 33), (28, 35), (20, 26), (4, 21), (-16, 20)), "high rump and long neck", (34, 45), 3.8, 3.5)
    orb(f, ox + 25, oy + 55, 3, 3.6, "small round ear", 3.0)
    f.plate(at(ox + 51, oy + 39, 1), NEAR, UP, (4.0, 5.0, 4.0), "nose")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WhiteMostOfTheYear": (white_most_of_the_year, "Four from the far north: a walrus, a reindeer, a narwhal and a polar bear.", "One of them wears the snow, and one wears a tooth. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
