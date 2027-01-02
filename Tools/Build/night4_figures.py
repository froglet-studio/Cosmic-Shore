#!/usr/bin/env python3
"""Four animals of the night: a bat, an owl, a hedgehog and a moth."""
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

def leave_the_light_off():
    """Four animals of the night, two over two: a bat from in front with its scalloped wings spread; an owl face on, on a bough;
    a hedgehog side on along the ground; and a moth seen from above with its four wings open."""
    f = Figure()
    # bat
    ox, oy = -52.0, 58.0
    for s in (-1, 1):
        shape(f, ((6, 8), (18, 20), (28, 26), (44, 14), (48, -8), (40, -2), (34, -14), (27, -3), (19, -13), (13, -3), (7, -8)), ox, oy, 1.0, "wing", 1.0, 3.7, flip=s)
        for tip in ((40, -2), (27, -3), (13, -3)):
            chain(f, ((ox + s * 28, oy + 25, 4), (ox + s * 0.5 * (28 + tip[0]), oy + 0.5 * (25 + tip[1]) + 1, 5), (ox + s * tip[0], oy + tip[1], 4)), 2.2, 1.4, "finger", 2.4, step=5.0)
        chain(f, ((ox + s * 6, oy + 27, 2), (ox + s * 9, oy + 34, 2), (ox + s * 11, oy + 40, 2)), 9.0, 3.6, "tall ear", 3.0, step=4.4)
    orb(f, ox, oy, 0, 9.5, "furry body", 5.0)
    orb(f, ox, oy + 19, 3, 9.0, "round face", 4.0)
    for s in (-1, 1):
        f.plate(at(ox + 4 * s, oy + 21, 14), NEAR, UP, (3.4, 3.4, 3.4), "eye")
    f.plate(at(ox, oy + 15, 15), NEAR, UP, (4.6, 4.0, 3.2), "snub nose")
    # owl
    ox, oy = 54.0, 52.0
    beast(f, ox, oy, ((-20, 12), (-24, -8), (-18, -30), (-6, -38), (6, -38), (18, -30), (24, -8), (20, 12)), "body")
    shape(f, ((-24, 14), (-27, 30), (-26, 44), (-16, 38), (0, 35), (16, 38), (26, 44), (27, 30), (24, 14), (12, 8), (-12, 8)), ox, oy, 1.0, "head with two tufts", 5.0, 3.6, holes=((-11, 24, 8.4), (11, 24, 8.4)))
    for x in (-11, 11):
        orb(f, ox + x, oy + 24, 5, 3.6, "round eye", 2.6)
        for k in range(12):
            q = TAU * k / 12
            f.plate(at(ox + x + 10 * math.cos(q), oy + 24 + 10 * math.sin(q), 9), NEAR, UP * math.cos(q) - RIGHT * math.sin(q), (2.4, 3.0, 4.6), "ring round the eye")
    chain(f, ((ox, oy + 19, 11), (ox, oy + 10, 12)), 5.0, 2.0, "beak", 4.0, step=4.4)
    for s in (-1, 1):
        chain(f, ((ox + s * 23, oy + 8, 4), (ox + s * 27, oy - 10, 4), (ox + s * 18, oy - 34, 4)), 5.0, 4.0, "folded wing", 5.0, step=5.0)
        for k in (-4, 0, 4):
            chain(f, ((ox + s * 9 + k, oy - 38, 6), (ox + s * 9 + k, oy - 47, 7)), 2.4, 2.0, "toe", 2.8, step=4.4)
    chain(f, ((ox - 42, oy - 48, 0), (ox, oy - 45, 0), (ox + 42, oy - 49, 0)), 8.0, 6.0, "bough", 7.0, step=6.0)
    # hedgehog
    ox, oy = -54.0, -84.0
    strip(f, ox, oy)
    legs(f, ox, oy, (-18, -10, 12, 20), 10, 4.6)
    beast(f, ox, oy, ((-26, 9), (-28, 22), (-18, 34), (0, 38), (15, 32), (24, 24), (40, 15), (40, 11), (26, 8), (0, 7)), "round back and pointed face", (25, 18), 3.6, 3.4)
    f.plate(at(ox + 42, oy + 13, 2), NEAR, UP, (5.0, 5.0, 5.0), "nose")
    for row, (grow, off) in enumerate(((0.0, 0.0), (0.55, 0.5))):
        for k in range(11 - 2 * row):
            q = math.radians(192 - 15.5 * (k + off))
            cx, cy = ox - 3, oy + 12
            r0, r1 = 25 * (1 - 0.3 * grow), 40 * (1 - 0.18 * grow)
            chain(f, ((cx + r0 * math.cos(q), cy + r0 * math.sin(q), 6 * grow), (cx + r1 * math.cos(q + 0.1), cy + r1 * math.sin(q + 0.1), 4 + 14 * grow)), 2.6, 1.2, "spine", 2.6, step=5.0)
    # moth
    ox, oy = 54.0, -66.0
    for s in (-1, 1):
        shape(f, ((3, 12), (20, 26), (42, 30), (40, 14), (28, 2), (4, 0)), ox, oy, 1.0, "fore wing", 1.0, 3.6, holes=((27, 17, 4.6),), flip=s)
        shape(f, ((4, -2), (26, -1), (32, -12), (24, -26), (11, -24), (4, -12)), ox, oy, 1.0, "hind wing", 1.0, 3.6, holes=((20, -12, 4.0),), flip=s)
        chain(f, ((ox + s * 3, oy + 20, 3), (ox + s * 8, oy + 31, 3), (ox + s * 17, oy + 39, 3)), 1.8, 1.4, "feeler", 2.0, step=4.4)
        for k in range(5):
            t = k / 4
            x, y = ox + s * (5 + 11 * t), oy + 25 + 13 * t
            for v in (-1, 1):
                f.plate(at(x + 2.6 * v * s, y - 2.6 * v, 3), NEAR, W.unit(RIGHT * s * v - UP * v * 0.8), (1.6, 2.0, 5.4 - 2.4 * t), "comb of the feeler")
    for k, r in enumerate((5.0, 7.0, 6.6, 5.6, 4.6)):
        orb(f, ox, oy + 19 - 9.5 * k, 3, r, "furry body", 3.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LeaveTheLightOff": (leave_the_light_off, "Four animals of the night: a bat, an owl, a hedgehog and a moth.", "They clock on when you clock off. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
