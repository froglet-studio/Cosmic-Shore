#!/usr/bin/env python3
"""A bat at a cactus flower."""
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


def the_night_shift():
    """A saguaro cactus at night and the bat that serves it: a tall ribbed column with one arm bent up, crowned with open cup-shaped flowers; a long-nosed bat coming in from the right with both wings spread and its face going into the top flower; a crescent moon behind."""
    f = Figure()
    def column(x, lo, hi, r):
        n = max(1, round((hi - lo) / 20.0))
        for m in range(n):
            h = (hi - lo) / n
            y = lo + h * (m + 0.5)
            for q in range(9):                                           # deep pleats all round
                a = TAU * q / 9 + 0.17
                u = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(x, y) + u * r * 0.82, u, UP, (5.0, 0.62 * r, h * 0.97), "cactus")
    column(-44.0, -112.0, 34.0, 15.0)
    for m, (x, y) in enumerate(((-62.0, -44.0), (-72.0, -42.0), (-79.0, -34.0))):
        f.plate(at(x, y), NEAR, W.unit(at(-1.0, 0.2 + 0.7 * m)), (15.0, 15.0, 10.0), "cactus")
    column(-82.0, -28.0, 18.0, 10.0)
    def flower(x, y, lean, k):
        d = at(math.sin(lean), math.cos(lean))
        e = W.unit(np.cross(d, NEAR))
        for m in range(2):
            f.plate(at(x, y) + d * k * (4.0 + 6.0 * m), NEAR, d, ((6.0 + 3.0 * m) * k, (6.0 + 3.0 * m) * k, 5.6 * k), "tube")
        for q in range(8):
            a = TAU * q / 8
            o = e * math.cos(a) + NEAR * math.sin(a)
            v = W.unit(d * 0.7 + o)
            f.plate(at(x, y) + d * k * 14.0 + o * k * 4.0 + v * k * 6.0, W.unit(np.cross(v, np.cross(d, o))), v, (6.4 * k, 2.0, 12.0 * k), "petal")
    flower(-44.0, 34.0, 0.45, 1.15)
    flower(-58.0, 30.0, -0.75, 0.9)
    flower(-82.0, 19.0, -0.15, 0.85)
    H = at(-16.0, 62.0)                                                  # the bat, its nose in the flower
    d = W.unit(at(-0.84, -0.40))
    e = W.unit(np.cross(NEAR, d))
    if e[1] < 0:
        e = -e
    for m, w in enumerate((5.4, 8.4, 11.0, 11.6)):                        # snout to brow
        f.plate(H - d * 5.0 * (m - 0.5), NEAR, d, (w, w, 4.8), "head")
    for m, w in enumerate((13.0, 16.0, 17.0, 16.0, 13.0, 9.0)):
        f.plate(H - d * (22.0 + 6.0 * m), NEAR, d, (w, 0.9 * w, 5.8), "bat")
    f.plate(H - d * 8.0 + e * 1.6 + NEAR * 6.4, NEAR, d, (2.6, 2.2, 2.6), "eye")
    for z in (3.6, -3.6):
        f.plate(H - d * 15.0 + e * 11.0 + NEAR * z, NEAR, W.unit(e - 0.3 * d), (6.0, 2.6, 12.0), "ear")
    S = H - d * 27.0
    for a0, step, z in ((1.05, 0.40, -9.0), (0.42, -0.40, 9.0)):           # each wing: long finger bones, skin between, a scalloped edge
        for m in range(4):
            a = a0 + step * m
            L = (62.0, 70.0, 66.0, 54.0)[m]
            u = at(math.cos(a), math.sin(a))
            f.plate(S + u * (0.5 * L + 6.0) + NEAR * (z + 2.4), NEAR, u, (3.0, 3.6, L - 8.0), "finger")
            if m == 3:
                continue
            b = a + 0.5 * step
            v = at(math.cos(b), math.sin(b))
            R = 0.80 * L
            for q in range(4):
                r = 12.0 + (R - 12.0) * (q + 0.5) / 4
                f.plate(S + v * r + NEAR * z, NEAR, v, (2 * r * math.tan(0.2) * 0.9, 2.4, (R - 12.0) / 4 * 0.95), "wing")
    M = at(60.0, -40.0)                                                  # a thin moon
    for m in range(11):
        a = -1.45 + 2.9 * m / 10
        w = 3.0 + 11.0 * math.cos(a) ** 1.0
        f.plate(M + at(-26.0 * math.cos(a) + 0.5 * w * math.cos(a), 26.0 * math.sin(a)), NEAR, at(math.sin(a), math.cos(a)), (w, 5.0, 7.2), "moon")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TheNightShift": (the_night_shift, "A long-nosed bat with its face in the flower of a saguaro cactus, at night.", "The bees have gone home. Somebody still has to do it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
