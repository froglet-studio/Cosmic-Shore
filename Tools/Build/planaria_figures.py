#!/usr/bin/env python3
"""A flatworm cut in three, and the three whole worms that grow."""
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
    """How a flatworm mends, read from the top: a whole worm seen from above, with an arrow-shaped head and two eyes; under it the same worm cut in three, a head, a middle and a tail lying apart; an arrow down on each side; and at the bottom three whole worms, each with its own head and two eyes, and in each the old piece still thicker than the new."""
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


def three_for_one():
    """How a flatworm mends: above, one whole worm seen from above, a flat arrow-shaped head with two eyes looking inward and a long soft body, with two straight cuts through it; an arrow down; below, three whole worms side by side, each smaller, each with its own arrow head and two eyes, and in each the piece it grew from can still be seen, darker and thicker: a head piece, a middle and a tail."""
    f = Figure()
    def worm(cx, cy, u, k, solid, keep=(0, 19)):
        s = W.unit(np.cross(u, NEAR))
        c = at(cx, cy)
        if keep != (0, 19):                                              # a piece stands where its middle would be
            c = c - u * (k * 6.2 * (9.5 - 0.5 * (keep[0] + keep[1])))
        W_ = (6.0, 12.0, 17.0, 27.0, 20.0, 16.0, 17.0, 18.0, 19.0, 19.0, 19.0, 18.0, 17.0, 16.0, 14.0, 12.0, 9.0, 6.0, 3.0)
        n = len(W_)
        for m, w in enumerate(W_):
            if m < 4 or not keep[0] <= m < keep[1]:
                continue
            thick = 11.0 if solid[0] <= m < solid[1] else 3.0
            p = c + u * (k * 6.2 * (n / 2 - m)) + s * (k * 1.8 * math.sin(0.55 * m))
            ww = w if thick > 5.0 else 0.8 * w
            f.plate(p, NEAR, u, (k * ww, k * thick, k * 5.7), "worm")
        if keep[0] > 0:
            return
        top = c + u * (k * 6.2 * (n / 2 - 4) + k * 3.2) + s * (k * 1.8 * math.sin(2.2))
        head = ((-10.0, 0.0), (-19.0, 7.0), (-11.0, 14.0), (-5.0, 27.0), (0.0, 31.0), (5.0, 27.0), (11.0, 14.0), (19.0, 7.0), (10.0, 0.0))
        rot = lambda x, y: (x * float(np.dot(s, RIGHT)) + y * float(np.dot(u, RIGHT)), x * float(np.dot(s, UP)) + y * float(np.dot(u, UP)))
        shape(f, [rot(*q) for q in head], float(np.dot(top, RIGHT)), float(np.dot(top, UP)), k, "head", 11.0 * k if solid[0] == 0 else 4.0, (3.4 if k > 1.0 else 2.5), holes=tuple((*rot(g * 4.9, 12.5), 3.3 if k > 1.0 else 2.5) for g in (-1.0, 1.0)))
    worm(0.0, 88.0, -RIGHT, 1.0, (0, 19))
    worm(-54.0, 44.0, -RIGHT, 0.9, (0, 7), keep=(0, 6))
    worm(0.0, 44.0, -RIGHT, 0.9, (0, 19), keep=(6, 13))
    worm(50.0, 44.0, -RIGHT, 0.9, (0, 19), keep=(13, 19))
    for x in (-33.0, 33.0):
        arrow(f, (x, 26.0), (x, 6.0), 6.0)
    worm(-38.0, -62.0, UP, 0.8, (0, 7))
    worm(0.0, -62.0, UP, 0.8, (6, 13))
    worm(38.0, -62.0, UP, 0.8, (12, 19))
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThreeForOne": (three_for_one, "A flatworm cut in three, and the three whole worms that grow.", "Cut it to be rid of it. Now there are three, and all of them remember you. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
