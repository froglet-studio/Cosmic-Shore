#!/usr/bin/env python3
"""A tendril that feels for a stick, finds it and winds round."""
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


def finds_a_hold():
    """How a pea climbs, in three pictures from left to right, a leafy stem and an upright stick in each: first the thin tendril held straight out from the stem tip, feeling the air, the stick out of reach; then its end just bent round the stick in a hook; then wound round the stick four times, the slack between drawn up into a spring and the stem pulled in close."""
    f = Figure()
    def coil(p, q, turns, r, w, part, m):
        """A spring from p to q."""
        d = W.unit(q - p); a = W.unit(np.cross(d, NEAR)) ; b = np.cross(d, a)
        c = [p + (q - p) * (i / m) + (a * math.cos(2 * math.pi * turns * i / m) + b * math.sin(2 * math.pi * turns * i / m)) * r for i in range(m + 1)]
        for u, v in zip(c, c[1:]):
            f.plate(0.5 * (u + v), W.unit(0.5 * (u + v) - (p + q) * 0.5 - d * float(np.dot(0.5 * (u + v) - (p + q) * 0.5, d))), W.unit(v - u), (w, 3.0, float(np.linalg.norm(v - u)) * 0.95), part)
    def leaf(p, a, k):
        d = at(math.cos(a), math.sin(a)); s = np.cross(d, NEAR)
        for i in range(5):
            f.plate(p + d * k * (3.0 + 5.6 * i), NEAR, d, ((7.0, 13.0, 15.0, 11.0, 5.0)[i] * k, 3.4, 5.2 * k), "leaf")
    for i in range(22):
        f.plate(at(-98.0 + 9.4 * i, -84.0, 0.0), UP, RIGHT, (24.0, 5.0, 8.8), "ground")
    for X, stage, lean in ((-78.0, 0, 0.0), (-16.0, 1, 2.0), (48.0, 2, 8.0)):
        S = X + (40.0, 33.0, 31.0)[stage]
        n = 16
        for i in range(n):                                               # the stick
            f.plate(at(S, -78.0 + 11.4 * i, 0.0), NEAR, UP, (5.4, 5.4, 10.8), "stick")
        top = (-4.0, 6.0, 18.0)[stage]
        chain(f, ((X, -80.0, 0.0), (X - 3.0, -58.0, 0.0), (X + 2.0, -28.0, 0.0), (X + lean * 0.3, top, 0.0)), 5.6, 3.6, "stem", 4.6, 7.0)
        for y, a in ((-62.0, 2.7), (-46.0, 0.45), (-28.0, 2.6)):
            leaf(at(X - 1.0, y, 3.0), a, 0.80 if a < 1.0 else 0.92)
        leaf(at(X + lean * 0.3, top, 3.0), 2.2, 0.9)
        p = at(X + lean * 0.3, top, 0.0)
        if stage == 0:                                                   # feeling the air
            chain(f, ((X, top, 0.0), (X + 6.0, top + 20.0, 0.0), (X + 15.0, top + 38.0, 0.0), (X + 23.0, top + 48.0, 0.0), (X + 28.0, top + 46.0, 0.0)), 4.6, 3.4, "tendril", 4.0, 6.0)
        elif stage == 1:                                                 # one bend round it
            chain(f, ((X + 0.6, top, 0.0), (X + 6.0, top + 22.0, 0.0), (S - 11.0, top + 40.0, 6.0), (S - 2.0, top + 44.0, 10.0), (S + 9.0, top + 45.0, 6.0), (S + 11.0, top + 46.0, -4.0), (S + 2.0, top + 48.0, -10.0)), 4.6, 3.6, "tendril", 4.0, 5.0)
        else:                                                            # wound, and the slack drawn up
            coil(at(S, top + 26.0), at(S, top + 66.0), 4.0, 9.6, 4.6, "tendril", 44)
            coil(p + at(0.0, 4.0), at(S - 9.0, top + 28.0), 4.0, 5.6, 3.2, "tendril", 32)
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FindsAHold": (finds_a_hold, "A pea's tendril feeling the air, touching a stick, and wound tight round it.", "It holds on first and pulls itself up after. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
