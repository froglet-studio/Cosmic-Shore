#!/usr/bin/env python3
"""Penguins that would rather slide."""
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


def quicker_lying_down():
    """Penguins sliding: a long snow slope from the upper left down to the sea, one penguin standing at the top about to throw itself forward, two on their bellies going down one behind the other with flippers back and feet pushing, and at the foot the feet of a third going under in a splash."""
    f = Figure()
    A, B = at(-98.0, -2.0), at(48.0, -72.0)
    d = W.unit(B - A); up = np.cross(d, NEAR); L = float(np.linalg.norm(B - A))
    for i in range(18):                                                  # the slope
        f.plate(A + d * (L * (i + 0.5) / 18) - up * 4.0, up, d, (56.0, 8.0, L / 18 - 0.6), "snow")
    for i in range(3):                                                   # the ice under its edge
        f.plate(at(44.0 - 1.4 * i, -84.0 - 8.0 * i), NEAR, RIGHT, (7.4, 40.0, 14.0 - 1.2 * (i % 3)), "ice")
    def penguin(c, e, k, wing=0.0, nod=False):                                      # e: the way its head points; its belly is to the right of that
        s = np.cross(e, NEAR)                                            # its back
        for u, w, o in ((-24.0, 11.0, 0.0), (-18.0, 17.0, 0.0), (-12.0, 21.0, 0.0), (-6.0, 23.0, 0.0), (0.0, 23.0, 0.0), (6.0, 20.0, 0.4), (11.6, 14.0, 1.0)):
            f.plate(c + e * (u * k) + s * (o * k), NEAR, s, (5.5 * k, 15.0 * k, w * k), "body")
        for u, w, o in ((18.4, 14.0, 2.4), (23.0, 16.0, 2.8), (27.6, 12.0, 2.4)):
            f.plate(c + e * (u * k) + s * (o * k), NEAR, s, (4.4 * k, 11.0 * k, w * k), "head")
        if nod:                                                          # looking down the slope
            f.plate(c + e * (22.0 * k) - s * (11.0 * k), NEAR, W.unit(-s - e * 0.2), (3.6 * k, 4.0, 13.0 * k), "bill")
        else:
            f.plate(c + e * (35.0 * k) + s * (0.6 * k), NEAR, W.unit(e - s * 0.2), (3.6 * k, 4.0, 12.0 * k), "bill")
        f.plate(c + e * (24.0 * k) + s * (2.6 * k) + NEAR * (6.4 * k), NEAR, e, (3.0 * k, 3.0, 3.0 * k), "eye")
        v = W.unit(-e * math.cos(wing) + s * math.sin(wing))             # the flipper
        for m in range(3):
            f.plate(c + e * (8.0 * k) + v * ((5.0 + 7.6 * m) * k) + NEAR * (9.6 * k), NEAR, v, ((8.0 - 1.6 * m) * k, 3.0, 7.4 * k), "flipper")
        for g in (-1.0, 1.0):
            f.plate(c - e * (30.0 * k) - s * (3.0 * k) + NEAR * (5.0 * g * k), NEAR, W.unit(-e - s * 0.5), (4.0 * k, 4.0, 9.0 * k), "foot")
        f.plate(c - e * (28.6 * k) + s * (4.0 * k), NEAR, W.unit(-e + s * 0.3), (3.4 * k, 4.0, 8.0 * k), "tail")
    penguin(at(-76.0, 32.0), W.unit(at(0.24, 1.0)), 1.24, 0.9, True)
    penguin(A + d * 80.0 + up * 15.2, W.unit(d + up * 0.12), 1.06, 0.35)
    penguin(A + d * 157.0 + up * 15.2, W.unit(d + up * 0.12), 1.06, 0.9)
    for x in range(7):                                                   # the sea
        f.plate(at(56.0 + 7.4 * x, -102.0), UP, RIGHT, (50.0, 3.4, 7.0), "water")
    for g in (-1.0, 1.0):                                                # one has gone in: feet and tail, and the splash
        f.plate(at(82.0 + 4.0 * g, -84.0, 4.0 * g), NEAR, W.unit(at(0.3 * g, 1.0)), (5.0, 5.0, 15.0), "foot")
    f.plate(at(82.0, -93.0), NEAR, RIGHT, (10.0, 13.0, 17.0), "body")
    for a, q in ((-1.1, 15.0), (-0.75, 22.0), (-0.4, 17.0), (0.45, 18.0), (0.8, 22.0), (1.15, 14.0)):
        f.plate(at(82.0 + 23.0 * math.sin(a), -100.0 + 23.0 * math.cos(a)), NEAR, at(math.sin(a), math.cos(a)), (3.2, 3.4, q), "splash")
    for i, x in enumerate((-36.0, 26.0)):                                # snow thrown up behind them
        for g in range(3):
            c = A + d * (80.0 + 77.0 * i - 41.0 - 4.0 * g) + up * (5.0 + 5.0 * g)
            f.plate(c, NEAR, W.unit(-d + up * (0.5 + 0.3 * g)), (3.0, 3.4, 8.0), "powder")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "QuickerLyingDown": (quicker_lying_down, "Penguins sliding down a slope on their bellies, the first one already gone into the sea.", "Walking was never the good part. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
