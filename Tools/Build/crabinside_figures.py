#!/usr/bin/env python3
"""Inside a crab: a stomach with teeth behind the eyes, a comb of gill down each side and a square heart in the middle."""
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



def under_the_lid(seed=0):
    """What is inside a crab, seen from above with the lid of its shell off, head up: only the edge of the shell, two
    eyes on stalks, two big claws and four pairs of legs, and inside a grinding stomach behind the eyes, a feathery gill like
    a comb along each side, a square heart in the middle and a thin gut running back to the tail flap."""
    f = Figure()
    shell_edge = [(0, 44), (14, 46), (26, 42), (44, 40), (60, 28), (56, 8), (44, -12), (26, -28), (10, -32)]
    rim(f, shell_edge + [(-x, y) for x, y in reversed(shell_edge[1:])], "edge of the shell", 5.4, 9.0)
    for s in (-1.0, 1.0):
        chain(f, ((s * 13, 48, 0), (s * 15, 58, 0)), 4.0, 4.0, "eye stalk", 4.0, step=5.0)
        orb(f, s * 15.6, 64, 0, 5.4, "eye")
        chain(f, ((s * 54, 36, 0), (s * 74, 44, 0), (s * 78, 60, 0)), 9.0, 8.0, "arm", 8.0, step=5.6)
        shape(f, ((-13, 0), (-17, 14), (-15, 30), (-8, 42), (2, 48), (-3, 36), (-4, 27), (2, 24), (9, 31), (13, 41), (17, 28), (14, 10), (6, 0)), s * 74, 62, 1.0, "big claw", 6.0, 3.5, flip=s)
        for k, (y0, ex, ey, fx, fy) in enumerate(((16, 82, 20, 104, 0), (2, 78, 0, 99, -26), (-12, 68, -20, 84, -50), (-22, 50, -40, 60, -68))):
            chain(f, ((s * (58 - 7 * k), y0, 0), (s * ex, ey, 3), (s * fx, fy, 0)), 6.4, 3.0, "walking leg", 5.0, step=5.6)
        # gill: a curved stem with a comb of leaves
        for i in range(9):
            q = i / 8.0
            x, y = 41 - 17 * q + 9 * math.sin(math.pi * q), 28 - 44 * q
            f.plate(at(s * x, y), NEAR, UP + RIGHT * s * 0.25, (3.6, 5.0, 5.2), "gill's stem")
            for d in (-1.0, 1.0):
                u = W.unit(RIGHT * s * d + UP * (0.45 - 0.3 * q))
                f.plate(at(s * x, y) + u * 6.6, NEAR, u, (2.8, 6.0, 8.4), "leaf of the gill")
    shape(f, ((-13, -8), (-16, 3), (-10, 10), (10, 10), (16, 3), (13, -8), (5, -12), (-5, -12)), 0, 30, 1.0, "grinding stomach", 1.0, 3.0, holes=((-5, 1, 2.6), (5, 1, 2.6), (0, -6, 2.4)))
    shape(f, ((-11, -7), (-13, 3), (-6, 9), (6, 9), (13, 3), (11, -7)), 0, -17, 1.0, "square heart", 7.0, 3.0)
    chain(f, ((0, 14, 0), (0, -4, 0)), 3.6, 3.6, "thin gut", 3.6, step=5.0)
    chain(f, ((0, -36, 0), (0, -50, 0)), 13.0, 7.0, "tail flap", 5.0, step=5.6)
    lit(f, clear=7.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "UnderTheLid": (under_the_lid, "Inside a crab: a stomach with teeth behind the eyes, a comb of gill down each side and a square heart in the middle.", "It has no idea which way is forward either. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
