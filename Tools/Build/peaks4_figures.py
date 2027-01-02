#!/usr/bin/env python3
"""Four from the high mountains: an ibex, a condor, a marmot on watch and a yak."""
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


def short_of_breath(seed=0):
    """Four animals of the high mountains, two over two: an ibex on a point of rock with great ridged horns swept back; a condor
    with bare head and collar, wings held wide; a marmot upright on its rock keeping watch; and a yak with hair to the ground."""
    f = Figure()
    # ibex
    ox, oy = -56.0, 20.0
    shape(f, ((-30, -6), (-20, 4), (-6, 8), (14, 7), (24, 0), (32, -8)), ox, oy, 1.0, "crag", 0.0, 4.4)
    for k, (x0, x1) in enumerate(((-20, -6), (-13, 0), (12, 6), (17, 12))):
        chain(f, ((ox + x0, oy + 32, 6 if k % 2 else -6), (ox + 0.5 * (x0 + x1) - 2, oy + 20, 6 if k % 2 else -6), (ox + x1, oy + 9, 4 if k % 2 else -4)), 5.0, 3.6, "leg", 4.0, step=4.8)
    beast(f, ox, oy, ((-27, 34), (-27, 46), (-16, 52), (4, 51), (13, 58), (18, 68), (26, 70), (34, 62), (39, 55), (36, 51), (28, 54), (24, 44), (18, 34), (4, 30), (-14, 31)), "stocky body", (27, 64), 3.8, 3.4)
    for z in (4, -4):
        pts = [(ox + 2 + 17 * math.cos(a), oy + 69 + 20 * math.sin(a), z) for a in [0.15 + 2.7 * i / 10 for i in range(11)]]
        chain(f, pts, 7.0, 3.0, "ridged horn swept back", 4.4, step=4.0)
    chain(f, ((ox + 34, oy + 51, 2), (ox + 32, oy + 41, 2)), 4.0, 2.4, "beard", 3.0, step=4.0)
    # condor
    ox, oy = 56.0, 62.0
    beast(f, ox, oy, ((-9, 12), (-12, -4), (-9, -20), (0, -30), (9, -20), (12, -4), (9, 12)), "body")
    for i in range(7):
        a = math.pi * (0.06 + 0.88 * i / 6)
        f.plate(at(ox + 12 * math.cos(a), oy + 13 + 5 * math.sin(a), 6), NEAR, UP, (5.0, 4.0, 5.0), "white collar")
    orb(f, ox + 2, oy + 27, 4, 6.4, "bare head", 4.0)
    chain(f, ((ox + 8, oy + 27, 6), (ox + 16, oy + 25, 6), (ox + 17, oy + 20, 6)), 4.4, 2.6, "hooked beak", 3.6, step=4.0)
    for s in (-1, 1):
        chain(f, ((ox + 10 * s, oy + 8, 2), (ox + 28 * s, oy + 15, 2), (ox + 46 * s, oy + 14, 2)), 7.0, 5.0, "arm of the wing", 5.0, step=5.0)
        for i in range(9):
            t = i / 8
            x = 13 + 33 * t
            a = math.radians(-88 + 74 * t * t)
            l = 27.0 + 5.0 * t
            chain(f, ((ox + s * x, oy + 10, 0), (ox + s * (x + l * math.cos(a)), oy + 10 + l * math.sin(a), 0)), 4.4, 3.0, "long feather", 2.8, step=5.0)
    # marmot
    ox, oy = -56.0, -78.0
    shape(f, ((-32, -5), (-24, 7), (-6, 12), (14, 11), (28, 5), (34, -5)), ox, oy, 1.0, "rock", 0.0, 4.4)
    beast(f, ox, oy, ((-16, 13), (-20, 28), (-15, 44), (-9, 54), (-9, 66), (-2, 74), (9, 74), (17, 69), (20, 63), (18, 57), (9, 54), (13, 42), (15, 26), (11, 12)), "fat upright body", (6, 64), 4.0, 3.5)
    orb(f, ox - 3, oy + 73, 4, 3.4, "small ear", 3.0)
    chain(f, ((ox + 6, oy + 46, 6), (ox + 16, oy + 39, 9), (ox + 19, oy + 43, 9)), 4.4, 3.0, "paw held to the chest", 3.4, step=4.4)
    f.plate(at(ox + 21, oy + 65, 3), NEAR, UP, (4.0, 5.0, 4.0), "nose")
    chain(f, ((ox - 16, oy + 17, -2), (ox - 28, oy + 14, -2), (ox - 38, oy + 17, -2)), 6.4, 4.0, "bushy tail", 4.4, step=4.8)
    # yak
    ox, oy = 52.0, -80.0
    strip(f, ox, oy)
    shape(f, ((-34, 24), (-36, 38), (-28, 47), (-8, 48), (8, 58), (20, 56), (28, 46), (26, 28), (8, 22), (-16, 21)), ox, oy, 1.0, "humped body", 0.0, 3.8)
    for i in range(13):
        x = -33 + 5.0 * i
        chain(f, ((ox + x, oy + 26, 5), (ox + x - 1, oy + 15, 6), (ox + x, oy + 6 + 2 * (i % 2), 5)), 3.4, 2.4, "hair to the ground", 3.0, step=4.6)
    beast(f, ox, oy, ((22, 46), (28, 50), (38, 46), (46, 30), (46, 21), (38, 19), (32, 26), (24, 32)), "low shaggy head", (36, 38), 4.0, 3.3, 5.0)
    for u, z in ((0, 8), (7, -4)):
        chain(f, ((ox + 29 + u, oy + 49, z), (ox + 37 + u, oy + 55, z), (ox + 38 + u, oy + 65, z), (ox + 33 + u, oy + 71, z)), 5.0, 2.6, "curved horn", 3.6, step=4.0)
    for i in range(3):
        chain(f, ((ox - 35 - 2 * i, oy + 38, 0), (ox - 41 - 3 * i, oy + 22, 0), (ox - 40 - 4 * i, oy + 9, 0)), 3.4, 3.0, "horse's tail", 3.0, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ShortOfBreath": (short_of_breath, "Four from the high mountains: an ibex, a condor, a marmot on watch and a yak.", "Only the visitor is. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
