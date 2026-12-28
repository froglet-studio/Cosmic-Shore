#!/usr/bin/env python3
"""A crocus through its year with the ground cut open: the corm asleep, the shoot, the flower and the new corm."""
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

def asleep_most_of_the_year():
    """A crocus through its year, the ground cut open, in four pictures from left to right: in autumn a round corm asleep with short roots; in late winter a sharp shoot pushing up through the ground beside the melting snow;
    in spring the open cup of the flower among grass-thin leaves; and in summer the leaves lying down, a new corm sitting on top of the shrivelled old one."""
    f = Figure()
    X = (-78.0, -28.0, 26.0, 80.0)
    g = 0.0
    n = 30
    for i in range(n):
        x = -104 + 208 * (i + 0.5) / n
        if min(abs(x - X[1]), abs(x - X[2])) > 4.0:
            f.plate(at(x, g), NEAR, RIGHT, (4.0, 22.0, 6.4), "the ground")
    def corm(x, y, r, part="corm", squash=0.8):
        for j in range(5):
            v = -0.8 + 1.6 * j / 4
            w = r * math.sqrt(1 - v * v * 0.8)
            m = max(3, round(2 * w / 5.4))
            for i in range(m):
                u = -w + 2 * w * (i + 0.5) / m
                b = math.sqrt(max(0.0, 1 - (u / r) ** 2 - (v * 0.8) ** 2))
                f.plate(at(x + u, y + v * r * squash, 9 * b), W.unit(NEAR + RIGHT * u / r * 0.8 + UP * v * 0.6), UP, (2 * w / m * 0.9, 3.4, 2 * r * squash / 5 * 0.86), part)
    def roots(x, y, L, k=5):
        for i in range(k):
            a = -1 + 2 * i / (k - 1)
            chain(f, ((x + 7 * a, y, 0), (x + 10 * a, y - L * 0.5, 0), (x + 13 * a, y - L, 0)), 2.4, 1.6, "root", 2.4, step=5.0)
    # asleep
    corm(X[0], -40, 15)
    chain(f, ((X[0], -27, 0), (X[0], -18, 0)), 5.0, 2.4, "bud", 4.6, step=4.4)
    roots(X[0], -53, 9)
    # shoot
    corm(X[1], -40, 15)
    roots(X[1], -53, 24)
    chain(f, ((X[1], -27, 0), (X[1], 4, 0), (X[1], 20, 0), (X[1], 33, 0)), 8.0, 2.4, "shoot", 7.0, step=5.0)
    for s in (-1, 1):
        chain(f, ((X[1] + s * 10, 5, 0), (X[1] + s * 17, 9, 0), (X[1] + s * 25, 5, 0)), 8.0, 5.0, "melting snow", 9.0, step=4.6)
    # flower
    corm(X[2], -40, 15)
    roots(X[2], -53, 26)
    chain(f, ((X[2], -27, 0), (X[2], 4, 0), (X[2], 30, 0)), 5.0, 5.0, "tube of the flower", 5.0, step=5.0)
    for s, w1, w2, z in ((-1, 10, 17, 4), (0, 0, 0, 7), (1, 10, 17, 4), (-1, 15, 27, -3), (1, 15, 27, -3)):
        chain(f, ((X[2] + s * 3, 33, z * 0.5), (X[2] + s * w1, 45, z), (X[2] + s * w2, 62, z), (X[2] + s * w2 * 0.96, 78 if s else 72, z)), 9.0 if abs(s) else 13.0, 5.0, "petal", 3.0, step=5.2)
    for s in (-1, 0, 1):
        chain(f, ((X[2] + s * 2, 74, -2), (X[2] + s * 7, 88, -2)), 2.8, 4.0, "stigma", 2.6, step=4.6)
    for s, a, b in ((-1, 14, 40), (1, 14, 40), (-1, 24, 26), (1, 24, 26)):
        chain(f, ((X[2] + s * 4, -24, -4), (X[2] + s * 6, 4, -4), (X[2] + s * a, b, -4), (X[2] + s * (a + 6), b - 4, -4)), 3.2, 2.0, "grass-thin leaf", 2.4, step=5.4)
    # summer
    corm(X[3], -32, 14, "new corm")
    corm(X[3], -52, 9, "old corm, shrivelled", 0.5)
    chain(f, ((X[3], -20, 0), (X[3], 4, 0)), 4.0, 3.4, "stalk", 3.6, step=5.0)
    for s in (-1, 1):
        for h, L in ((14, 20), (24, 14)):
            chain(f, ((X[3], 5, 2 * s), (X[3] + s * 7, h, 2 * s), (X[3] + s * (L * 0.8), h * 0.7, 2 * s), (X[3] + s * (L + 6), 5, 2 * s)), 3.4, 2.0, "leaf lying down", 2.4, step=5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AsleepMostOfTheYear": (asleep_most_of_the_year, "A crocus through its year with the ground cut open: the corm asleep, the shoot, the flower and the new corm.", "Three weeks of flower, forty-nine of planning. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
