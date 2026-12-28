#!/usr/bin/env python3
"""Four long noses: an elephant's, a tapir's, an anteater's with its tongue out and a swordfish."""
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




def nothing_to_sneeze_at(seed=0):
    """Four long noses, two above two: an elephant's trunk, curled at its tip; a tapir's, short and hanging; an
    anteater's tube of a face with its tongue far out; and a swordfish and its sword."""
    f = Figure()
    # elephant
    ox, oy = -62.0, 48.0
    shape(f, ((-26, -14), (-28, 12), (-14, 32), (4, 35), (17, 26), (20, 8), (14, -10), (0, -18)), ox, oy, 1.0, "elephant", 1.0, 3.5, holes=((9, 13, 4.2),))
    shape(f, ((-14, -24), (-34, -26), (-46, -4), (-42, 18), (-24, 26), (-14, 14), (-19, -4)), ox - 5, oy + 6, 1.0, "great ear", 2.0, 3.6)
    shape(f, ((16, 18), (28, 6), (32, -12), (36, -24), (46, -28), (50, -20), (57, -22), (54, -36), (42, -40), (28, -34), (20, -18), (14, -4)), ox, oy, 1.0, "trunk", 1.0, 3.2)
    chain(f, ((ox + 10, oy - 12, 5), (ox + 22, oy - 20, 6), (ox + 40, oy - 12, 7)), 5.0, 3.0, "tusk", 4.0, step=4.8)
    # tapir
    ox, oy = 56.0, 48.0
    shape(f, ((-40, -24), (-42, 6), (-30, 22), (-10, 27), (8, 20), (24, 13), (38, 6), (46, -6), (46, -24), (41, -32), (34, -28), (35, -14), (28, -7), (14, -14), (-6, -18), (-14, -28)), ox, oy, 1.0, "tapir", 1.0, 3.5, holes=((5, 9, 4.4),))
    bar(f, at(ox + 12, oy - 10, 5), at(ox + 25, oy - 6, 5), 2.0, 2.4, "mouth", 4.8)
    n = 9
    rim(f, [(ox - 18 + 7.4 * math.cos(TAU * i / n), oy + 32 + 7.4 * math.sin(TAU * i / n)) for i in range(n)], "round ear with a rim", 4.0, 4.0, step=4.8)
    for k in range(4):
        bar(f, at(ox - 27 - 4.6 * k, oy + 24 - 6 * k), at(ox - 33 - 4.6 * k, oy + 30 - 6 * k), 4.6, 3.4, "low mane", 4.8)
    # anteater
    ox, oy = -60.0, -62.0
    shape(f, ((-46, -20), (-46, 6), (-32, 17), (-12, 15), (10, 6), (34, -4), (47, -11), (44, -17), (28, -16), (4, -14), (-16, -18), (-26, -26)), ox, oy, 1.0, "anteater", 1.0, 3.3, holes=((-10, 4, 4.2),))
    orb(f, ox - 27, oy + 20, 0.0, 4.0, "small ear")
    chain(f, ((ox + 47, oy - 15, 0), (ox + 56, oy - 24, 0), (ox + 54, oy - 35, 0), (ox + 44, oy - 40, 0)), 2.4, 2.2, "long tongue", 3.0, step=4.6)
    for x, y in ((30, -40), (35, -45), (24, -45), (41, -47), (16, -41)):
        f.plate(at(ox + x, oy + y), NEAR, RIGHT, (3.6, 4.0, 4.6), "ant")
    # swordfish
    ox, oy = 57.0, -56.0
    shape(f, ((-44, -2), (-34, 8), (-14, 14), (6, 11), (18, 3), (18, -4), (6, -11), (-14, -13), (-34, -9)), ox, oy, 1.0, "swordfish", 1.0, 3.3, holes=((6, 3, 3.6),))
    chain(f, ((ox + 19, oy, 0), (ox + 40, oy - 1, 0), (ox + 66, oy - 3, 0)), 5.0, 2.4, "sword", 4.0, step=5.2)
    shape(f, ((-12, 0), (-14, 18), (-20, 27), (-4, 16), (4, 0)), ox + 0, oy + 13, 1.0, "tall back fin", 1.0, 2.9)
    for s in (-1.0, 1.0):
        chain(f, ((ox - 43, oy - 1, 0), (ox - 50, oy + 9 * s, 0), (ox - 59, oy + 22 * s, 0)), 6.0, 3.6, "tail like a new moon", 3.6, step=4.8)
    chain(f, ((ox + 0, oy - 10, 5), (ox - 8, oy - 24, 6)), 5.0, 3.4, "fin", 3.4, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NothingToSneezeAt": (nothing_to_sneeze_at, "Four long noses: an elephant's, a tapir's, an anteater's with its tongue out and a swordfish.", "Bless you, in advance. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
