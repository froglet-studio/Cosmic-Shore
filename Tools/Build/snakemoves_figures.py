#!/usr/bin/env python3
"""The four ways a snake moves, from above: in waves, sidewinding, folding up in a tunnel, and straight ahead."""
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




def no_legs(seed=0):
    """The four ways a snake gets along, seen from above, two above two, heads up: in waves, pushing off three stones; side
    on over sand, leaving a ladder of slanting bars that do not touch; in a narrow tunnel, folded tight behind and
    stretched out in front; and dead straight, like a train."""
    f = Figure()

    def snake(pts, w=8.0):
        P = [at(*p) for p in pts]
        L = [0.0]
        for a, b in zip(P, P[1:]):
            L.append(L[-1] + float(np.linalg.norm(b - a)))
        T, n = L[-1], round(L[-1] / 4.6)

        def on(s):
            k = 0
            while k < len(L) - 2 and s > L[k + 1]:
                k += 1
            return P[k] + (P[k + 1] - P[k]) * ((s - L[k]) / (L[k + 1] - L[k]))
        for i in range(n):
            a, b = on(T * i / n), on(T * (i + 1) / n)
            q = i / n                                                     # 0 at the tail
            f.plate((a + b) / 2, NEAR, W.unit(b - a), (w * min(1.0, 0.25 + 2.4 * q), 7.0, float(np.linalg.norm(b - a)) * 0.94), "snake")
        u = W.unit(P[-1] - P[-2])
        v = np.cross(NEAR, u)
        f.plate(P[-1] + u * 3, NEAR, u, (w * 1.35, 7.0, 6.0), "head")
        f.plate(P[-1] + u * 8.6, NEAR, u, (w * 0.95, 6.0, 4.6), "head")
        for s in (-1.0, 1.0):
            bar(f, P[-1] + u * 13, P[-1] + u * 19 + v * s * 3.4, 1.4, 2.0, "tongue", 4.0)
    # waves, with stones
    ox = -56.0
    snake([(ox + 21 * math.sin(TAU * 1.35 * q) * (0.6 + 0.4 * q), 8 + 82 * q) for q in [i / 26 for i in range(27)]])
    for q, s in ((0.185, 1), (0.555, -1), (0.925, 1)):
        orb(f, ox + s * -1 * (4.0 if q > .5 else 2.0), 8 + 82 * q, 0.0, 7.0, "stone")
    # sidewinder
    ox = 54.0
    snake([(ox - 36 + 74 * q - 15 * math.sin(TAU * 1.5 * q) * 0.45, 40 + 38 * q + 15 * math.sin(TAU * 1.5 * q)) for q in [k / 26 for k in range(27)]], 8.0)
    for k in range(3):
        x, y = ox - 20 + 15 * k, 22 - 10 * k
        bar(f, at(x - 14, y - 9), at(x + 18, y + 9), 3.4, 3.0, "track", 5.6)
    # the tunnel
    ox = -56.0
    for s in (-1.0, 1.0):
        bar(f, at(ox + s * 29, -112), at(ox + s * 29, -14), 6.0, 10.0, "wall", 6.0)
    fold = []
    for i in range(5):
        fold += [(ox + (-15 if i % 2 else 15), -104 + 10.6 * i), (ox + (15 if i % 2 else -15), -104 + 10.6 * i + 2.0)]
    snake(fold + [(ox + 6, -50), (ox, -42), (ox, -26)], 7.4)
    # straight
    ox = 56.0
    snake([(ox, -116), (ox, -76), (ox, -32)], 11.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoLegsFourWays": (no_legs, "The four ways a snake moves, from above: in waves, sidewinding, folding up in a tunnel, and straight ahead.", "It mislaid its legs and hasn't looked for them. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
