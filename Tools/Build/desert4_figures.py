#!/usr/bin/env python3
"""Four from the desert: a camel, a scorpion, a jerboa and a rattlesnake."""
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



def never_heard_of_rain(seed=0):
    """Four animals of the desert side on, two over two, each on a strip of sand: a camel with one hump; a scorpion with its
    sting over its back; a jerboa up on two long hind legs with a tufted tail; and a rattlesnake in a coil with its
    head up and its rattle."""
    f = Figure()

    def sand(ox, y):
        chain(f, ((ox - 44, y - 1, 0), (ox, y + 1, 0), (ox + 44, y - 1, 0)), 5.0, 5.0, "sand", 10.0, step=7.0)
    # camel
    ox, oy = -58.0, 14.0
    sand(ox, oy)
    for k, x in enumerate((-26, -19, 6, 13)):
        z = 6 if k % 2 else -6
        chain(f, ((ox + x, oy + 40, z), (ox + x + 1, oy + 22, z), (ox + x, oy + 5, z)), 6.4, 4.0, "long leg", 5.0, step=5.2)
    shape(f, ((-31, 40), (-32, 52), (-22, 59), (-14, 72), (-5, 77), (4, 70), (10, 58), (19, 52), (27, 54), (30, 68), (31, 80), (38, 86), (47, 83), (54, 77), (51, 72), (42, 72), (39, 56), (32, 44), (18, 38), (0, 40), (-18, 36)), ox, oy, 1.0, "one hump and a bent neck", 1.0, 3.7, holes=((40, 79, 4.4),))
    f.plate(at(ox + 40, oy + 79, 3), NEAR, UP, (3.2, 4.0, 3.2), "eye")
    chain(f, ((ox + 33, oy + 83, 0), (ox + 29, oy + 86, 0)), 3.4, 2.4, "ear", 3.0, step=4.4)
    chain(f, ((ox - 32, oy + 52, 0), (ox - 38, oy + 40, 0), (ox - 37, oy + 28, 0)), 3.0, 4.0, "tail", 3.0, step=5.0)
    # scorpion
    ox, oy = 56.0, 26.0
    sand(ox, oy)
    shape(f, ((-24, 10), (-20, 19), (0, 22), (18, 20), (24, 14), (18, 9), (-10, 8)), ox, oy, 1.0, "flat ringed body", 5.0, 3.4)
    P = [(-24, 15), (-34, 23), (-36, 36), (-28, 47), (-15, 51), (-4, 47)]
    chain(f, [(ox + x, oy + y, 0) for x, y in P], 8.4, 6.0, "tail in beads", 6.0, step=6.4)
    chain(f, ((ox - 1, oy + 45, 0), (ox + 6, oy + 38, 0), (ox + 6, oy + 28, 0)), 9.0, 2.0, "sting", 5.0, step=4.4)
    for x in (-14, -5, 4, 13):
        chain(f, ((ox + x, oy + 11, 5), (ox + x - 5, oy + 15, 9), (ox + x - 9, oy + 4, 11)), 3.2, 2.2, "leg", 2.8, step=5.0)
    chain(f, ((ox + 22, oy + 15, 3), (ox + 32, oy + 24, 4)), 4.4, 5.0, "arm", 4.4, step=4.8)
    shape(f, ((-5, -4), (-5, 5), (2, 8), (17, 6), (9, 2), (8, 0), (17, -3), (6, -6)), ox + 36, oy + 27, 1.0, "claw", 4.0, 2.8)
    chain(f, ((ox + 22, oy + 12, 8), (ox + 32, oy + 11, 10), (ox + 40, oy + 9, 10)), 4.4, 5.4, "other arm", 4.4, step=4.8)
    for s in (-1.0, 1.0):
        chain(f, ((ox + 42, oy + 9 + 3 * s, 10), (ox + 52, oy + 10 + 4 * s, 10)), 3.6, 2.0, "other claw", 3.0, step=4.4)
    # jerboa
    ox, oy = -54.0, -96.0
    sand(ox, oy)
    shape(f, ((-15, 24), (-17, 38), (-8, 50), (4, 56), (10, 64), (22, 64), (32, 57), (30, 53), (20, 50), (15, 40), (10, 28), (-2, 21)), ox, oy, 1.0, "small round body", 1.0, 3.4, holes=((19, 58, 4.6),))
    f.plate(at(ox + 19, oy + 58, 3), NEAR, UP, (3.6, 4.0, 3.6), "eye")
    for x, z in ((6, -3), (14, 3)):
        shape(f, ((-3.6, 0), (-6, 12), (-4, 25), (1, 29), (5, 22), (4, 8), (3, 0)), ox + x, oy + 63, 1.0, "very long ear", 2.0 + z, 2.9)
    for x, z in ((-6, 5), (2, -5)):
        chain(f, ((ox + x, oy + 28, z), (ox + x + 12, oy + 22, z), (ox + x - 7, oy + 11, z), (ox + x + 1, oy + 5, z), (ox + x + 14, oy + 5, z)), 6.0, 3.6, "long hind leg", 4.0, step=4.8)
    chain(f, ((ox + 13, oy + 42, 4), (ox + 20, oy + 37, 5)), 3.0, 2.0, "tiny hand", 2.6, step=4.4)
    chain(f, ((ox - 15, oy + 27, 0), (ox - 28, oy + 14, 0), (ox - 42, oy + 18, 0), (ox - 50, oy + 34, 0)), 2.8, 2.4, "long thin tail", 2.8, step=5.0)
    for d in (-0.5, 0.0, 0.5):
        a = math.radians(114) + d
        chain(f, ((ox - 50, oy + 34, 0), (ox - 50 + 12 * math.cos(a), oy + 34 + 12 * math.sin(a), 0)), 4.6, 2.6, "tuft", 3.0, step=4.6)
    # rattlesnake
    ox, oy = 56.0, -92.0
    sand(ox, oy)
    for y, a, w in ((8, 33, 9.0), (17, 27, 8.4), (25, 19, 7.4)):
        for i in range(round(TAU * a / 6.6)):
            q = TAU * i / round(TAU * a / 6.6)
            f.plate(at(ox + a * math.cos(q), oy + y, 0.6 * a * math.sin(q)), RIGHT * math.cos(q) + NEAR * math.sin(q) * 1.4, UP, (6.0, 5.0, w), "coil")
    chain(f, ((ox + 6, oy + 28, 6), (ox - 4, oy + 42, 6), (ox + 4, oy + 55, 6), (ox + 16, oy + 60, 6)), 7.4, 6.0, "neck drawn back", 6.0, step=4.8)
    shape(f, ((-7, -6), (-7, 6), (4, 7), (15, 2), (15, -2), (4, -6)), ox + 23, oy + 62, 1.0, "head like an arrow", 7.0, 3.0)
    for s in (-1.0, 1.0):
        chain(f, ((ox + 38, oy + 62, 7), (ox + 44, oy + 62 + 3 * s, 7)), 1.6, 1.4, "tongue", 1.8, step=4.4)
    chain(f, ((ox - 30, oy + 12, 6), (ox - 38, oy + 26, 6)), 5.0, 4.0, "tail", 4.0, step=4.8)
    for i in range(5):
        f.plate(at(ox - 40 - 1.4 * i, oy + 31 + 4.8 * i, 6), NEAR, at(-0.3, 1.0), (8.4 - 0.9 * i, 5.0, 4.0), "bead of the rattle")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NeverHeardOfRain": (never_heard_of_rain, "Four from the desert: a camel, a scorpion, a jerboa and a rattlesnake.", "Two of them have never had a drink. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
