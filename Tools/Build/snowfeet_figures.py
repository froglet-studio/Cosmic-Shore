#!/usr/bin/env python3
"""Who sinks in the snow: a lynx and a snowshoe hare stand on top on wide feet, and a deer goes in to its belly."""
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


def wears_its_own_snowshoes():
    """Who sinks in the snow: a deep bank of snow cut open right across, and three animals side on, facing right; a lynx at the left with tufted ears, a short tail and great round paws, standing on top; a snowshoe hare in the middle on long wide hind feet, standing on top; and at the right a roe deer on thin legs with small sharp hooves, sunk in down to its belly, its legs in four narrow holes; a few flakes falling."""
    f = Figure()
    top, bot = -28.0, -92.0
    holes = (46, 56, 78, 88)
    s = 6.2
    for i in range(-15, 16):
        for j in range(11):
            x, y = i * s, top - 3 - j * s + 1.4 * math.sin(i * 0.5)
            if y > -80 and any(abs(x - h) < 4.6 for h in holes):
                continue
            f.plate(at(x, y), NEAR, UP, (s * 0.94, 10.0, s * (0.94 if j else 0.7)), "snow")
    # lynx
    ox, oy = -57, top
    L = [(-27, 28), (-30, 40), (-24, 47), (-8, 48), (8, 48), (14, 55), (15, 63), (17, 74), (21, 65), (27, 65), (31, 73), (32, 62), (38, 54), (37, 48), (30, 44), (26, 38), (24, 28), (14, 24), (-6, 25), (-16, 23)]
    beast(f, ox, oy, L, "lynx", (30, 56), 2.8, 3.2, 1.0)
    for x, y in ((17, 77), (31.5, 76)):
        f.plate(at(ox + x, oy + y), NEAR, UP, (2.0, 2.4, 6.0), "tuft of the ear")
    chain(f, ((ox - 28, oy + 43, 0), (ox - 37, oy + 45, 0)), 6.0, 5.0, "short tail", 4.0, step=4.0)
    for x, z in ((-24, 6), (-14, -6), (12, -6), (21, 6)):
        chain(f, ((ox + x, oy + 28, z), (ox + x, oy + 9, z)), 7.0, 6.0, "leg of the lynx", 5.0, step=4.6)
        for u, h in ((-4.4, 6.0), (-0.6, 8.6), (3.2, 8.2), (7.0, 5.4)):
            f.plate(at(ox + x + u, oy + 0.6 + h / 2, z * 1.3), NEAR, UP, (3.6, 11.0, h), "great round paw")
    # hare
    ox, oy = 11, top
    H = [(-20, 9), (-23, 18), (-18, 27), (-6, 31), (5, 29), (9, 35), (15, 39), (22, 36), (25, 30), (20, 26), (15, 21), (14, 10), (4, 7), (-8, 7)]
    beast(f, ox, oy, H, "snowshoe hare", (18, 32.5), 2.6, 3.0, 1.0)
    for a, z in ((112, 0), (94, 4)):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        chain(f, ((ox + 13, oy + 38, z), (ox + 13 + 11 * d[0], oy + 38 + 11 * d[1], z), (ox + 13 + 24 * d[0], oy + 38 + 24 * d[1], z)), 5.4, 3.4, "ear", 3.6, step=4.2)
    chain(f, ((ox - 18, oy + 6, 6), (ox - 4, oy + 3, 6), (ox + 8, oy + 3, 6)), 5.0, 7.0, "long wide hind foot", 8.0, step=4.0)
    chain(f, ((ox + 13, oy + 12, 4), (ox + 16, oy + 3, 5)), 4.4, 4.4, "forefoot", 4.0, step=4.0)
    f.plate(at(ox - 23, oy + 15), NEAR, UP, (5.4, 5.0, 5.4), "tail")
    # roe deer, sunk in
    ox, oy = 65, top
    D = [(-25, 4), (-27, 16), (-22, 25), (-6, 27), (10, 27), (14, 38), (16, 50), (20, 56), (28, 53), (34, 46), (30, 43), (25, 43), (25, 32), (27, 16), (24, 5), (10, 2), (-10, 2)]
    beast(f, ox, oy, D, "roe deer", (22, 51), 2.6, 3.0, 1.0)
    chain(f, ((ox + 17, oy + 55, 0), (ox + 10, oy + 62, 0), (ox + 6, oy + 68, 0)), 5.4, 3.0, "ear", 3.4, step=4.0)
    for q in ((19, 57, 16, 70, 20, 80), (22, 57, 25, 70, 31, 79)):
        chain(f, ((ox + q[0], oy + q[1], 2), (ox + q[2], oy + q[3], 2), (ox + q[4], oy + q[5], 2)), 2.6, 1.8, "antler", 3.0, step=4.4)
    for h in holes:
        chain(f, ((h, top + 4, 2), (h, -74, 2)), 4.4, 2.8, "thin leg", 4.0, step=5.0)
        f.plate(at(h + 0.6, -77.5, 2), NEAR, UP, (4.0, 4.4, 3.6), "small hoof")
    for x, y in ((-14, 62), (4, 78), (34, 66), (-6, 36)):
        for k in range(6):
            a = math.radians(30 + 60 * k)
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(x, y) + d * 4.6, NEAR, d, (1.8, 2.4, 7.0), "snowflake")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WearsItsOwnSnowshoes": (wears_its_own_snowshoes, "Who sinks in the snow: a lynx and a snowshoe hare stand on top on wide feet, and a deer goes in to its belly.", "The hare and the lynx had the same idea. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
