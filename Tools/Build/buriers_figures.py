#!/usr/bin/env python3
"""Two burying beetles sinking a dead mouse into the ground."""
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


def gravediggers():
    """Two burying beetles at work, the ground cut open: a dead mouse with a round ear, a pointed nose, its eye shut and a long tail lies on its belly in a hollow that is sinking into the soil, only its back still above the ground; at each end stands a big beetle on six bent legs, its wing cases crossed by two dark bands, its head down and its clubbed feelers on the mouse."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.76 * p + RIGHT * 3.0 + UP * 9.0, n, a, tuple(0.76 * v for v in s), part)
    shape(f, ((-46, -36), (-36, -26), (-28, -20), (-27, -10), (-20, -5), (-13, -9), (-12, -17), (0, -12), (16, -11), (30, -17), (39, -29), (38, -42), (28, -47), (18, -44), (6, -48), (-6, -44), (-16, -48), (-26, -43), (-40, -42)), 0.0, 0.0, 1.12, "mouse", 20.0, 4.4, holes=((-20.0, -12.0, 4.2), (-32.0, -31.0, 3.2)))
    chain(f, ((43.0, -44.0), (50.0, -34.0), (47.0, -20.0), (38.0, -4.0), (44.0, 8.0), (56.0, 10.0)), 4.6, 2.8, "tail", 4.4, step=5.0)
    shape(f, ((-108, -16), (-62, -16), (-58, -34), (-48, -52), (-30, -61), (30, -61), (48, -52), (58, -34), (62, -16), (108, -16), (104, -56), (64, -78), (0, -86), (-64, -78), (-104, -56)), 0.0, 0.0, 1.0, "soil", 13.0, 7.0)
    for g in (-1.0, 1.0):
        c = at(g * 80.0, 8.0)
        r = RIGHT * g                                                    # away from the mouse
        for m, h in enumerate((13.0, 18.0, 21.0, 22.0, 21.0, 18.0, 12.0)):
            if m in (1, 4):                                              # a dark band: a gap between a thin top and a thin foot
                f.plate(c + r * (5.2 * m - 12.0) + UP * (0.5 * h - 2.0), NEAR, UP, (4.8, 16.0, 3.4), "beetle")
                f.plate(c + r * (5.2 * m - 12.0) - UP * (0.5 * h - 2.0), NEAR, UP, (4.8, 16.0, 3.4), "beetle")
            else:
                f.plate(c + r * (5.2 * m - 12.0), NEAR, UP, (4.8, 16.0, h), "beetle")
        f.plate(c - r * 18.0 - UP * 1.0, NEAR, UP, (6.0, 14.0, 14.0), "beetle neck")
        f.plate(c - r * 25.0 - UP * 4.0, NEAR, UP, (6.4, 10.0, 10.0), "beetle head")
        f.plate(c - r * 30.6 - UP * 8.0, NEAR, W.unit(-r - UP), (3.0, 6.0, 7.0), "beetle jaw")
        for z in (-4.0, 4.0):
            chain(f, ((g * 53.0, 10.0, z), (g * 46.0, 18.0, z)), 2.6, 2.4, "feeler", 2.6, step=4.6)
            f.plate(at(g * 42.5, 21.0, z), NEAR, W.unit(at(-g, 0.7)), (6.0, 5.0, 6.0), "feeler")
        for x0, x1, x2 in ((-16.0, -24.0, -27.0), (-5.0, -4.0, -8.0), (8.0, 17.0, 23.0)):
            for z in (-9.0, 9.0):
                chain(f, ((g * (80.0 + x0), 0.0, z), (g * (80.0 + x1), -3.0, z), (g * (80.0 + x2), -13.0, z)), 3.6, 3.0, "beetle leg", 3.4, step=4.8)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "Gravediggers": (gravediggers, "Two burying beetles sinking a dead mouse into the ground.", "They ask nothing for the funeral. They have a family coming, and it will be hungry. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
