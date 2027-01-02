#!/usr/bin/env python3
"""A cleaner fish and its copy."""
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


def trusted_doctor():
    """A cleaner fish and the fish that copies it, one picture over the other: above, a big fish side on holds still with its mouth open while a little long striped fish with a small neat mouth picks at its lip; below, the same big fish turned away in a hurry with a ragged bite out of its tail, and behind the tail the same little striped fish, but with an open underslung mouth, two long fangs and the torn piece between them."""
    f = Figure()
    def big(ox, oy, g, bitten):
        W_ = (16.0, 25.0, 34.0, 41.0, 46.0, 49.0, 50.0, 49.0, 46.0, 41.0, 35.0, 28.0, 21.0, 15.0, 12.0)
        for m, w in enumerate(W_):                                       # upright strips, nose first
            if m < 2:                                                    # the open mouth
                for s in (-1.0, 1.0):
                    f.plate(at(ox + g * 6.4 * m, oy + s * (6.0 + 0.25 * w)), NEAR, RIGHT, (0.36 * w, 12.0, 6.0), "fish")
                continue
            f.plate(at(ox + g * 6.4 * m, oy), NEAR, RIGHT, (w, 0.42 * w + 5.0, 6.0), "fish")
        f.plate(at(ox + g * 20.0, oy + 9.0, 15.0), NEAR, UP, (9.0, 8.0, 9.0), "eye")
        for m, h in enumerate((9.0, 15.0, 18.0, 17.0, 14.0, 11.0, 8.0)):  # back fin, belly fin
            f.plate(at(ox + g * (32.0 + 6.4 * m), oy + 26.0 - 0.45 * max(0.0, m - 2.0) ** 1.8 + 0.5 * h), NEAR, W.unit(at(0.4 * g, 1.0)), (5.6, 4.0, h), "fin")
        for m, h in enumerate((12.0, 15.0, 11.0)):
            f.plate(at(ox + g * (54.0 + 6.4 * m), oy - 25.0 + 3.0 * m - 0.5 * h), NEAR, W.unit(at(0.5 * g, -1.0)), (5.6, 4.0, h), "fin")
        T = ox + g * 96.0
        for m, h in enumerate((16.0, 24.0, 34.0, 44.0)):                 # the tail, fanned
            for s in (-1.0, 1.0):
                if bitten and s > 0.0 and m > 1:
                    continue
                f.plate(at(T + g * 6.0 * m, oy + s * 0.27 * h), NEAR, RIGHT, (0.46 * h, 4.0, 5.6), "tail")
        if bitten:                                                       # what is left of it
            f.plate(at(T + g * 12.0, oy + 3.6), NEAR, RIGHT, (6.0, 4.0, 5.6), "tail")
    def small(ox, oy, g, fangs):                                         # nose at (ox, oy), body away along g
        for m, w in enumerate((8.0, 13.0, 17.0, 19.0, 20.0, 20.0, 19.0, 17.0, 14.0, 10.0)):
            f.plate(at(ox + g * (6.0 * m + 3.0), oy), NEAR, RIGHT, (w, 9.0, 5.7), "cleaner")
        for m in range(8):                                               # the stripe from nose to tail
            f.plate(at(ox + g * (6.0 * m + 15.0), oy + 1.0, 7.6), NEAR, RIGHT, (4.6, 3.0, 5.7), "stripe")
        for m, h in enumerate((13.0, 19.0, 25.0)):
            f.plate(at(ox + g * (63.0 + 5.6 * m), oy), NEAR, RIGHT, (h, 3.4, 5.2), "cleaner")
        for m in range(6):                                               # a long low fin along its back
            f.plate(at(ox + g * (22.0 + 6.0 * m), oy + 13.6 - 0.5 * m), NEAR, W.unit(at(0.5 * g, 1.0)), (4.6, 3.0, 7.0), "low fin")
        if fangs:
            for m in range(3):                                           # a dropped lower jaw and two fangs
                f.plate(at(ox + g * (14.0 - 6.4 * m), oy - 13.0 - 3.0 * m), NEAR, W.unit(at(-g, -0.45)), (5.6, 8.0, 6.2), "jaw")
            f.plate(at(ox + g * 0.5, oy - 8.6), NEAR, UP, (3.2, 3.2, 8.4), "fang")
            f.plate(at(ox + g * 7.0, oy - 10.0), NEAR, UP, (3.0, 3.0, 5.0), "fang")
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.86 * p + RIGHT * 7.0, n, a, tuple(0.86 * v for v in s), part)
    big(-24.0, 60.0, 1.0, False)
    small(-31.0, 72.0, -1.0, False)
    big(-104.0, -58.0, 1.0, True)
    small(18.0, -34.0, 1.0, True)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TrustedDoctor": (trusted_doctor, "A cleaner fish at work, and the fanged fish that copies it with a piece of tail.", "The doctor will see you now. So will somebody who bought the same coat. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
