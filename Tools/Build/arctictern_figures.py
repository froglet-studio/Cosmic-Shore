#!/usr/bin/env python3
"""An arctic tern and its year: from the ice at the top of the world to the ice at the bottom and back."""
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




def two_summers_a_year(seed=0):
    """The year of an arctic tern: a round globe with a cap of ice at the top and another at the bottom, and round it
    one long looping line of tiles from cap to cap and back, bent like an S; on the line, big, the bird itself, side
    on, slim pointed wings up, a dark cap, a sharp bill and two long tail streamers."""
    f = Figure()
    R = 62.0
    n = 15
    for i in range(1, n):                                                 # the globe: only its parallels and its caps
        t = math.pi * i / n
        r, y = R * math.sin(t), R * math.cos(t)
        cap = i <= 3 or i >= n - 3
        if not cap and i % 2:
            continue
        m = max(8, round(TAU * r / 7.0))
        for j in range(m):
            p = TAU * (j + 0.5 * (i % 2)) / m
            o = at(math.sin(t) * math.cos(p), math.cos(t), math.sin(t) * math.sin(p))
            f.plate(o * R, o, at(-math.sin(p), 0.0, math.cos(p)), ((11.6 if cap else 3.4), 3.0, TAU * r / m * 0.92), "ice" if cap else "globe")
    for j in range(10):
        p = TAU * j / 10
        for i in range(12):
            t = math.pi * (0.24 + 0.52 * (i + 0.5) / 12)
            o = at(math.sin(t) * math.cos(p), math.cos(t), math.sin(t) * math.sin(p))
            f.plate(o * R, o, at(math.cos(t) * math.cos(p), -math.sin(t), math.cos(t) * math.sin(p)), (3.2, 2.6, 7.4), "globe")
    def way(q, s):                                                        # down one side, back up the other, crossing
        t = math.pi * (0.10 + 0.80 * q)
        p = math.pi * 0.5 + s * 0.62 * math.sin(TAU * q) - 0.30 * s
        return at(math.sin(t) * math.cos(p), math.cos(t), math.sin(t) * math.sin(p)) * (R + 9.0)
    for s in (-1.0, 1.0):
        for i in range(26):
            a, b = way(i / 26.0, s), way((i + 1) / 26.0, s)
            c = (a + b) / 2
            f.plate(c, W.unit(c), W.unit(b - a), (6.4, 4.4, float(np.linalg.norm(b - a)) * 0.92), "way")
        for q in (0.3, 0.72):                                             # arrowheads
            a, b = way(q, s), way(q + 0.02 * s, s)
            e = W.unit(b - a)
            u = W.unit(np.cross(e, W.unit(a)))
            for g in (-1.0, 1.0):
                f.plate(a + e * 2.0 + u * 5.4 * g + W.unit(a) * 3.0, W.unit(a), W.unit(e - u * g), (4.6, 4.0, 13.0), "arrowhead")
    X, Y = 40.0, 86.0
    bird = ((-30, -2), (-20, 5), (-6, 8), (10, 9), (20, 11), (28, 8), (31, 4), (24, 1), (12, -4), (-6, -7), (-20, -6))
    shape(f, bird, X, Y, 1.0, "tern", 6.0, 3.6, holes=((23, 6, 3.4),))
    f.plate(at(X + 23.0, Y + 6.0, 5.0), NEAR, UP, (2.6, 3.4, 2.6), "eye")
    bar(f, at(X + 31.0, Y + 5.0), at(X + 44.0, Y + 1.0), 3.0, 3.0, "bill", 4.4)
    shape(f, ((8, 6), (4, 20), (-6, 36), (-26, 54), (-20, 34), (-12, 18), (-8, 6)), X, Y, 1.0, "wing", 1.5, 3.8)
    shape(f, ((10, 6), (16, 20), (14, 38), (2, 60), (4, 38), (0, 20), (-4, 6)), X + 4.0, Y, 1.0, "far wing", 1.5, 3.8)
    for s in (-1.0, 1.0):
        chain(f, ((X - 28, Y - 2, 0), (X - 48, Y - 2 + 6 * s, 0), (X - 74, Y + 2 + 12 * s, 0)), 4.4, 1.6, "streamer", 2.4, step=5.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoSummersAYear": (two_summers_a_year, "An arctic tern and its year: from the ice at the top of the world to the ice at the bottom and back.", "Sees more daylight than anything alive. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
