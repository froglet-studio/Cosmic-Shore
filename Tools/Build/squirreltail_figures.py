#!/usr/bin/env python3
"""What a squirrel does with its tail: a parasol in the sun, a blanket asleep, a balance on a branch and a parachute in a fall."""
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




def parasol_blanket_rudder(seed=0):
    """What a squirrel does with its tail, four pictures, two above two: sat in the sun with it held over its back as a
    parasol; curled asleep with it wrapped round as a blanket; running along a thin branch with it out behind to balance;
    and falling through the air with legs and tail spread, as a parachute."""
    f = Figure()

    def brush(pts, w0, w1):
        """A fluffy tail: a spine and hairs both ways."""
        P = [at(*p) for p in pts]
        L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
        n = max(4, round(sum(L) / 5.4))
        for i in range(n):
            s, k = sum(L) * (i + 0.5) / n, 0
            while k < len(L) - 1 and s > L[k]:
                s -= L[k]
                k += 1
            d = W.unit(P[k + 1] - P[k])
            v = np.cross(NEAR, d)
            o = P[k] + d * s
            q = (i + 0.5) / n
            w = (w0 + (w1 - w0) * q) * math.sin(math.pi * (0.22 + 0.62 * q))
            f.plate(o, NEAR, d, (4.0, 7.0, 5.0), "tail")
            for g in (-1.0, 1.0):
                bar(f, o + v * g * 3, o + v * g * w + d * w * 0.45, 3.4, 4.0, "tail hair", 5.0)

    def head(ox, oy, flip=1.0):
        shape(f, ((-9, -6), (-10, 5), (-4, 10), (4, 8), (12, 1), (14, -4), (5, -8)), ox, oy, 1.0, "head", 5.0, 3.0, holes=((2.5, 2, 2.2),), flip=flip)
        bar(f, at(ox - flip * 5, oy + 11), at(ox - flip * 7, oy + 20), 4.0, 3.4, "ear", 4.4)
    # parasol
    ox, oy = -52.0, 34.0
    shape(f, ((-18, -14), (-20, 2), (-10, 18), (2, 26), (12, 22), (14, 6), (10, -10), (2, -16)), ox, oy, 1.0, "squirrel", 6.0, 3.7)
    head(ox + 12, oy + 34)
    chain(f, ((ox + 14, oy + 14, 3), (ox + 22, oy + 12, 3), (ox + 24, oy + 18, 3)), 3.4, 2.8, "arm", 3.0, step=4.2)
    bar(f, at(ox + 2, oy - 20), at(ox + 20, oy - 21), 4.4, 5.0, "foot", 5.0)
    brush(((ox - 21, oy - 10, 0), (ox - 36, oy + 6, 0), (ox - 36, oy + 34, 0), (ox - 22, oy + 58, 0), (ox + 4, oy + 66, 0), (ox + 24, oy + 58, 0)), 15.0, 14.0)
    orb(f, ox + 50, oy + 72, 0.0, 6.0, "sun")
    for k in range(8):
        u = at(math.cos(TAU * k / 8), math.sin(TAU * k / 8))
        bar(f, at(ox + 50, oy + 72) + u * 9.5, at(ox + 50, oy + 72) + u * 15, 2.0, 2.4, "sun's ray", 4.4)
    # blanket
    ox, oy = 54.0, 50.0
    n = 18
    shape(f, [(24 * math.cos(TAU * i / n), 19 * math.sin(TAU * i / n)) for i in range(n)], ox, oy, 1.0, "squirrel", 7.0, 3.8)
    shape(f, ((-9, -6), (-10, 5), (-4, 10), (4, 8), (12, 1), (14, -4), (5, -8)), ox + 22, oy - 8, 1.0, "head", 13.0, 3.0)
    bar(f, at(ox + 18, oy + 4, 9), at(ox + 15, oy + 12, 9), 4.0, 3.4, "ear", 4.4)
    brush(((ox - 30, oy + 10, 6), (ox - 33, oy - 8, 8), (ox - 20, oy - 25, 10), (ox + 4, oy - 30, 10), (ox + 28, oy - 24, 10), (ox + 40, oy - 10, 8)), 11.0, 12.0)
    # rudder
    ox, oy = -44.0, -78.0
    bar(f, at(ox - 54, oy - 20), at(ox + 54, oy - 16), 4.0, 5.0, "branch", 6.0)
    shape(f, ((-24, -4), (-20, 8), (0, 10), (18, 10), (26, 2), (16, -5), (-8, -6)), ox, oy + 4, 1.0, "squirrel", 6.0, 3.7)
    head(ox + 32, oy + 14)
    for x, d in ((-20, -9), (-12, 5), (12, -4), (20, 11)):
        chain(f, ((ox + x, oy - 2, 0), (ox + x + d, oy - 14, 0)), 3.8, 3.0, "leg", 4.0, step=4.6)
    brush(((ox - 26, oy + 6, 0), (ox - 42, oy + 12, 0), (ox - 62, oy + 10, 0)), 13.0, 12.0)
    # parachute: seen from below
    ox, oy = 60.0, -70.0
    shape(f, ((-10, -20), (-12, 0), (-8, 16), (8, 16), (12, 0), (10, -20), (0, -25)), ox, oy, 1.0, "squirrel", 6.0, 3.7)
    shape(f, ((-9, -5), (-8, 6), (0, 11), (8, 6), (9, -5), (0, -8)), ox, oy + 25, 1.0, "head", 5.0, 3.0)
    for s in (-1.0, 1.0):
        bar(f, at(ox + s * 7, oy + 33), at(ox + s * 9, oy + 41), 3.6, 3.2, "ear", 4.4)
        chain(f, ((ox + s * 12, oy + 12, 0), (ox + s * 25, oy + 18, 0), (ox + s * 34, oy + 28, 0)), 4.6, 3.4, "leg", 4.0, step=4.8)
        chain(f, ((ox + s * 12, oy - 16, 0), (ox + s * 25, oy - 20, 0), (ox + s * 32, oy - 31, 0)), 4.6, 3.4, "leg", 4.0, step=4.8)
        for e in (-0.5, 0.0, 0.5):
            bar(f, at(ox + s * 35, oy + 29), at(ox + s * (35 + 8 * math.cos(0.9 + e)), oy + 29 + 8 * math.sin(0.9 + e)), 1.8, 2.4, "toe", 4.0)
            bar(f, at(ox + s * 33, oy - 32), at(ox + s * (33 + 8 * math.cos(1.1 + e)), oy - 32 - 8 * math.sin(1.1 + e)), 1.8, 2.4, "toe", 4.0)
    brush(((ox, oy - 27, 0), (ox + 1, oy - 40, 0), (ox - 1, oy - 58, 0)), 15.0, 15.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ParasolBlanketRudder": (parasol_blanket_rudder, "What a squirrel does with its tail: a parasol in the sun, a blanket asleep, a balance on a branch and a parachute in a fall.", "It has never once lost it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
