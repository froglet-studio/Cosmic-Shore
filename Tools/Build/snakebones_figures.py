#!/usr/bin/env python3
"""The skeleton of a snake lying in its bends: a small skull and rib after rib after rib."""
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




def two_hundred_ribs(seed=0):
    """A snake's skeleton seen from above, lying in three wide bends: a small long skull with open jaws and two curved
    fangs, then bead after bead of backbone, each with a pair of ribs swept back, long in the middle of the body and
    short at the ends, and a bare tail tapering to nothing."""
    f = Figure()
    key = [(-34.0, 86.0), (6.0, 92.0), (50.0, 82.0), (64.0, 54.0), (40.0, 30.0), (-10.0, 22.0), (-56.0, 8.0), (-72.0, -22.0), (-48.0, -50.0), (0.0, -54.0), (44.0, -62.0), (62.0, -86.0), (44.0, -106.0), (14.0, -108.0)]
    P = [(-46.0, 80.0)] + key + [(0.0, -106.0)]
    line = []
    for i in range(1, len(P) - 2):
        a, b, c, d = (np.array(P[i + k]) for k in (-1, 0, 1, 2))
        for j in range(24):
            t = j / 24.0
            line.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    s, out, last = 0.0, [], line[0]
    for p in line:
        s += float(np.linalg.norm(p - last))
        if s >= 6.0 or p is line[0]:
            out.append(p)
            s = 0.0
        last = p
    N = len(out)
    for i in range(N - 1):
        d = (out[i + 1] - out[i]) / float(np.linalg.norm(out[i + 1] - out[i]))
        q = i / (N - 1.0)
        D, O = at(*d), at(-d[1], d[0])
        c = at(*out[i], 4.0)
        w = 6.4 * (1.0 - 0.55 * q)
        f.plate(c, NEAR, D, (w, 6.0, 5.0), "backbone")
        L = 17.0 * math.sin(math.pi * min(1.0, 0.16 + q * 0.94)) ** 0.7 if q < 0.86 else 0.0
        if L > 3.0:
            for g in (-1.0, 1.0):
                a = c + O * g * w * 0.5
                m = c + O * g * L * 0.72 - D * L * 0.22 - NEAR * 2.0
                e = c + O * g * L - D * L * 0.75 - NEAR * 9.0
                bar(f, a, m, 2.2, 2.8, "rib", 6.0)
                bar(f, m, e, 2.0, 2.4, "rib", 6.0)
    skull = ((14, 6), (10, 11), (-4, 11), (-18, 8), (-32, 5), (-40, 0), (-32, -5), (-18, -8), (-4, -11), (10, -11), (14, -6))
    shape(f, skull, -52.0, 84.0, 1.0, "skull", 3.0, 3.4, holes=((-12, 5.4, 3.2), (-12, -5.4, 3.2)))
    for g in (-1.0, 1.0):
        chain(f, ((-40, 84 + 13 * g, -4), (-62, 84 + 17 * g, -4), (-88, 84 + 9 * g, -4), (-100, 84 + 3 * g, -4)), 3.0, 2.4, "lower jaw", 3.0, step=5.0)
        chain(f, ((-86, 84 + 3 * g, 6), (-95, 84 + 7 * g, 8), (-99, 84 + 12 * g, 4)), 2.6, 1.6, "fang", 2.6, step=4.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoHundredRibs": (two_hundred_ribs, "The skeleton of a snake lying in its bends: a small skull and rib after rib after rib.", "It kept every bone that repeats and gave up all the others. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
