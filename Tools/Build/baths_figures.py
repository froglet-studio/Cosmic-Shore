#!/usr/bin/env python3
"""Four baths: a bird splashing in a puddle, a pig in mud, a cat licking its raised leg and a snow monkey in a hot spring."""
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




def bath_night(seed=0):
    """Four ways to get clean, two above two: a small bird splashing in a puddle; a pig sunk in mud to its middle; a cat sat
    with one hind leg straight up, licking it; and a monkey up to its chest in a hot spring with steam going up and snow on
    its head."""
    f = Figure()
    # bird
    ox, oy = -58.0, 50.0
    shape(f, ((-24, 8), (-10, 4), (0, 8), (10, 18), (20, 18), (26, 8), (20, -6), (4, -14), (-12, -10)), ox, oy, 1.0, "bird", 6.0, 3.6, holes=((17, 11, 2.3),))
    bar(f, at(ox + 28, oy + 10), at(ox + 38, oy + 8), 3.6, 4.0, "bill", 4.6)
    bar(f, at(ox - 24, oy + 6), at(ox - 42, oy + 18), 6.0, 4.0, "tail", 5.4)
    for d in (1.7, 2.05, 2.4):
        bar(f, at(ox + 2, oy + 9, 5), at(ox + 2, oy + 9, 5) + at(math.cos(d), math.sin(d)) * 28, 5.4, 3.0, "wing", 5.4)
    for k in range(11):
        for r in range(2):
            f.plate(at(ox - 46 + 9.2 * k + 4 * r, oy - 16 - 8 * r + 1.4 * (-1) ** k), NEAR, RIGHT, (3.0, 12.0, 8.0), "water")
    for s in (-1.0, 1.0):
        for d in (0.5, 0.85, 1.2):
            for r in (30, 40, 50):
                f.plate(at(ox + s * r * math.cos(d), oy - 14 + r * math.sin(d) * (1.0 if s > 0 or d < 1 else 0.7)), NEAR, at(s * math.cos(d), math.sin(d)), (2.6, 3.0, 4.6), "splash")
    # pig
    ox, oy = 56.0, 50.0
    shape(f, ((-36, -10), (-38, 6), (-28, 18), (-6, 22), (14, 18), (20, 4), (18, -10)), ox, oy, 1.0, "pig", 7.0, 3.8)
    shape(f, ((-10, -10), (-11, 6), (-2, 13), (8, 9), (18, 5), (19, -5), (8, -9)), ox + 25, oy + 8, 1.0, "pig's head", 11.0, 3.1, holes=((3, 4, 2.3),))
    bar(f, at(ox + 46, oy + 1, 8), at(ox + 46, oy + 14, 8), 4.4, 6.0, "snout", 4.6)
    for x in (18, 27):
        bar(f, at(ox + x, oy + 21, 9), at(ox + x + 3, oy + 31, 9), 5.6, 4.0, "ear", 4.8)
    chain(f, ((ox - 40, oy + 8, 0), (ox - 47, oy + 13, 0), (ox - 43, oy + 20, 0), (ox - 49, oy + 25, 0)), 2.6, 2.2, "curly tail", 3.0, step=4.0)
    for r in range(4):                                                    # the mud, up to its middle
        for k in range(13):
            x = -58 + 9.4 * k + 4.7 * (r % 2)
            y = -8 - 9.0 * r - (3.0 if abs(k - 6) > 4 and r == 0 else 0) + 2.4 * math.sin(1.7 * k + r)
            f.plate(at(ox + x, oy + y, 17 if r < 3 and -42 < x < 48 else 0), NEAR, UP, (8.8, 8.0, 8.4), "mud")
    # cat
    ox, oy = -58.0, -76.0
    shape(f, ((-26, -26), (-28, -8), (-20, 12), (-8, 22), (6, 18), (12, 2), (10, -26)), ox, oy, 1.0, "cat", 6.0, 3.8)
    shape(f, ((-4, -26), (14, -28), (28, -16), (36, 6), (39, 40), (40, 50), (31, 50), (30, 38), (26, 10), (16, -8), (0, -12)), ox, oy, 1.0, "hind leg", 13.0, 3.6)
    shape(f, ((-10, 4), (-10, 16), (-3, 9), (3, 9), (10, 16), (10, 4), (9, -6), (4, -10), (-4, -10), (-9, -6)), ox + 12, oy + 23, 1.05, "cat's face", 12.0, 3.0, holes=((-4.4, 1, 2.1), (4.4, 1, 2.1)))
    bar(f, at(ox + 21, oy + 17, 13), at(ox + 28, oy + 18, 11), 3.0, 2.4, "tongue", 4.0)
    chain(f, ((ox - 26, oy - 29, 3), (ox - 8, oy - 33, 6), (ox + 14, oy - 33, 6), (ox + 30, oy - 28, 4)), 5.0, 4.4, "tail", 5.0, step=5.2)
    # monkey
    ox, oy = 56.0, -74.0
    shape(f, ((-22, -20), (-22, -2), (-12, 10), (12, 10), (22, -2), (22, -20)), ox, oy, 1.0, "monkey", 7.0, 3.7)
    n = 16
    rim(f, [(ox + 16.5 * math.cos(TAU * i / n), oy + 27 + 17 * math.sin(TAU * i / n)) for i in range(n)], "monkey's fur", 5.4, 8.0)
    shape(f, ((-8, -9), (-10, 2), (-7, 8), (0, 5), (7, 8), (10, 2), (8, -9), (0, -12)), ox, oy + 27, 1.0, "monkey's face", 9.0, 2.9, holes=((-4, 2, 2.0), (4, 2, 2.0)))
    for s in (-1.0, 1.0):
        orb(f, ox + s * 21, oy + 27, 0.0, 3.8, "ear")
    chain(f, ((ox - 15, oy + 46, 2), (ox - 6, oy + 51, 2), (ox + 6, oy + 51, 2), (ox + 15, oy + 46, 2)), 5.6, 5.6, "snow on its head", 9.0, step=5.6)
    for k in range(12):
        for r in range(3):
            f.plate(at(ox - 54 + 9.4 * k + 4 * (r % 2), oy - 14 - 8 * r + 1.4 * (-1) ** k, 10 if abs(k - 5.5) < 3 else 0), NEAR, RIGHT, (3.0, 11.0, 8.2), "hot water")
    for s in (-1.0, 1.0):
        for x in (32, 46):
            chain(f, [(ox + s * x + 3.4 * math.sin(1.1 * i), oy - 6 + 6.4 * i, 0) for i in range(8)], 2.4, 1.8, "steam", 3.0, step=5.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BathNight": (bath_night, "Four baths: a bird splashing in a puddle, a pig in mud, a cat licking its raised leg and a snow monkey in a hot spring.", "The pig came out the cleanest. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
