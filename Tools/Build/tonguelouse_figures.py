#!/usr/bin/env python3
"""A fish with its mouth open, and in the place of its tongue a louse looking out."""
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




def pays_no_rent(seed=0):
    """A fish with a louse for a tongue: the fish's great head side on, facing left, its mouth wide open with small
    teeth in both jaws, a round eye, a gill cover; and in the mouth, where the tongue should be, a pale louse in seven
    rings, looking out, two dark eyes and hooked legs down both sides."""
    f = Figure()
    head = ((-80, 40), (-60, 52), (-34, 64), (-4, 72), (30, 74), (62, 68), (84, 56), (84, -58), (58, -68), (26, -72), (-8, -70), (-40, -62),
            (-62, -52), (-72, -42), (-52, -36), (-30, -28), (-12, -18), (-4, -4), (-6, 8), (-18, 18), (-40, 26), (-62, 32))
    shape(f, head, 8.0, 4.0, 1.0, "fish", 13.0, 4.7, holes=((-10, 44, 11.0),) + tuple((44 - 9.0 * math.cos(a), 46 * math.sin(a), 6.4) for a in np.linspace(-1.25, 1.25, 17)))
    f.plate(at(-2.0, 48.0, 8.0), NEAR, UP, (9.0, 5.0, 9.0), "eye")
    for i in range(6):                                                    # its teeth
        q = i / 5.0
        f.plate(at(-60.0 + 44.0 * q, 32.0 - 9.0 * q, 5.0), NEAR, UP, (3.6, 4.0, 9.0), "tooth")
        f.plate(at(-56.0 + 36.0 * q, -29.0 + 13.0 * q, 5.0), NEAR, UP, (3.6, 4.0, 9.0), "tooth")
    a = 0.12                                                              # the louse, on the floor of the mouth
    d, o = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
    c = at(-34.0, 5.0, 14.0)
    for i in range(8):
        w = (13.0, 19.0, 22.0, 23.0, 22.0, 20.0, 16.0, 11.0)[i]
        p = c + d * (6.4 * (i - 3.5))
        for j in range(3):
            g = (j - 1) / 1.0
            f.plate(p + o * g * w * 0.33 + NEAR * (6.0 - 4.0 * abs(g)), W.unit(NEAR + o * 0.5 * g), o, (5.4, 4.0, w * 0.33 * 0.92), "louse")
        if 0 < i < 7:
            for s in (-1.0, 1.0):
                bar(f, p + o * s * w * 0.5 + NEAR * 3.0, p + o * s * (w * 0.5 + 6.0) - d * 3.0 + NEAR * 3.0, 2.4, 2.4, "louse leg", 3.6)
    for s in (-1.0, 1.0):
        f.plate(c - d * 27.0 + o * 4.0 * s + NEAR * 6.0, NEAR, UP, (4.4, 5.0, 4.4), "louse eye")
        bar(f, c - d * 28.0 + o * 3.0 * s + NEAR * 4.0, c - d * 38.0 + o * 9.0 * s + NEAR * 4.0, 2.0, 2.0, "feeler", 4.0)
    fin = ((0, 0), (26, 10), (32, -2), (24, -16), (4, -10))
    shape(f, fin, 66.0, -14.0, 1.0, "fin", 3.0, 4.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PaysNoRent": (pays_no_rent, "A fish with its mouth open, and in the place of its tongue a louse looking out.", "It ate the tongue and took the job. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
