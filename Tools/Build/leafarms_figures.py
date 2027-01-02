#!/usr/bin/env python3
"""Four leaves that defend themselves: spiny holly, sticky hairs, an acacia with ants in its thorns, and a milkweed running with milk."""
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

def rather_not_be_eaten():
    """Four leaves and how each keeps from being eaten, two over two: a holly leaf with a spine at every point; a leaf toothed all round, hairs with sticky drops standing off it; an acacia twig
    with two fat hollow thorns, a doorway in each, and three ants on guard; and a milkweed leaf bitten at one corner with drops of milk running out and a caterpillar hanging back from it."""
    f = Figure()
    def leaf(P, ox, oy, part, holes=()):
        shape(f, P, ox, oy, 1.0, part, 2.0, 3.6, holes=holes)
        rim(f, [(a + ox, b + oy) for a, b in P], "edge of the " + part, 3.2, 5.0, step=4.6)
    # holly
    ox, oy = -50.0, 48.0
    H = []
    pts = 5
    for s in (1, -1):
        rng = range(pts) if s == 1 else range(pts - 1, -1, -1)
        for i in rng:
            y = -30 + 60 * (i + 0.5) / pts
            w = 17 * math.sin(math.pi * (i + 0.5) / pts) ** 0.6
            seq = [(s * w * 0.66, y - 5.5), (s * (w + 8), y + 2)]
            H += seq if s == 1 else seq[::-1]
        H.append((0, 40 * s))
    leaf(H, ox, oy, "holly leaf")
    for i in range(pts):
        y = -30 + 60 * (i + 0.5) / pts
        w = 17 * math.sin(math.pi * (i + 0.5) / pts) ** 0.6
        for s in (-1, 1):
            f.plate(at(ox + s * (w + 13), oy + y + 4), NEAR, W.unit(RIGHT * s + UP * 0.4), (1.8, 2.4, 9.0), "spine")
    chain(f, ((ox, oy - 40, 0), (ox + 2, oy - 50, 0)), 4.0, 3.6, "stalk", 3.6, step=4.4)
    # nettle
    ox, oy = 50.0, 48.0
    Q = []
    m = 9
    for s in (1, -1):
        rng = range(m) if s == 1 else range(m - 1, -1, -1)
        for i in rng:
            t = (i + 0.5) / m
            y = -32 + 66 * t
            w = 25 * math.sin(math.pi * min(1, t * 0.86 + 0.12)) ** 0.9
            seq = [(s * w, y), (s * w * 0.82, y + 4)]
            Q += seq if s == 1 else seq[::-1]
        Q.append((0, 42) if s == 1 else (0, -36))
    leaf(Q, ox, oy, "hairy leaf")
    for i in range(7):
        y = -26 + 9.0 * i
        w = 24 * math.sin(math.pi * min(1, (y + 32) / 66 * 0.86 + 0.12)) ** 0.9
        for s in (-1, 1):
            f.plate(at(ox + s * (w + 8), oy + y), NEAR, W.unit(RIGHT * s + UP * 0.7), (1.4, 2.2, 10.0), "sticky hair")
            orb(f, ox + s * (w + 12), oy + y + 3.4, 0, 1.6, "drop at the tip", 1.8)
    chain(f, ((ox, oy - 36, 0), (ox - 2, oy - 48, 0)), 4.0, 3.6, "stalk", 3.6, step=4.4)
    # acacia thorns with ants
    ox, oy = -50.0, -52.0
    chain(f, ((ox - 40, oy - 12, 0), (ox, oy - 14, 0), (ox + 38, oy - 10, 0)), 7.0, 6.0, "twig", 6.0, step=5.2)
    for s in (-1, 1):
        P = [(s * 1.0, -9), (s * 10, -8), (s * 19, 3), (s * 25, 19), (s * 27, 36), (s * 17, 22), (s * 8, 11), (s * 1.0, 7)]
        leaf(P if s == 1 else P[::-1], ox, oy, "hollow thorn", holes=((s * 11, 1, 3.4),))
    def ant(x, y, d):
        for k, r in ((-6.4, 3.8), (0.0, 2.2), (5.0, 2.8)):
            orb(f, x + d * k, y, 4, r, "ant on guard", 2.4)
        for k in (-1, 0, 1):
            for e in (-1, 1):
                f.plate(at(x + 3.0 * k, y + 5.0 * e, 3), NEAR, W.unit(UP * e + RIGHT * 0.5 * k), (1.2, 1.8, 6.0), "leg of the ant")
        for e in (-1, 1):
            f.plate(at(x + d * 10, y + 2.4 * e, 4), NEAR, W.unit(RIGHT * d + UP * 0.6 * e), (1.0, 1.6, 5.0), "feeler")
    ant(ox - 30, oy - 26, 1)
    ant(ox + 8, oy - 28, 1)
    ant(ox + 36, oy + 4, -1)
    # milkweed
    ox, oy = 50.0, -52.0
    M = [(0, 38), (10, 28), (17, 12), (18, -4), (13, -20), (4, -32), (-4, -32), (-13, -20), (-18, -4), (-10, -2), (-6, 5), (-10, 11), (-16, 13), (-10, 28)]
    leaf(M, ox, oy, "milkweed leaf")
    chain(f, ((ox, oy - 32, 0), (ox + 2, oy - 44, 0)), 4.0, 3.6, "stalk", 3.6, step=4.4)
    for x, y, r in ((-15, -10, 3.4), (-22, -20, 4.0), (-24, -33, 4.6)):
        orb(f, ox + x, oy + y, 4, r, "drop of milk", 2.6)
    for k in range(6):
        orb(f, ox - 40 + 0.4 * k, oy + 26 - 6.0 * k, 0, 4.4 - 0.2 * abs(k - 2), "caterpillar", 2.8)
        f.plate(at(ox - 33, oy + 26 - 6.0 * k), NEAR, RIGHT, (1.4, 2.0, 4.4), "leg")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RatherNotBeEaten": (rather_not_be_eaten, "Four leaves that defend themselves: spiny holly, sticky hairs, an acacia with ants in its thorns, and a milkweed running with milk.", "None of them can run. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
