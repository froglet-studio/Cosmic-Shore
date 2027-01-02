#!/usr/bin/env python3
"""How a grasshopper grows up in four steps, bigger each time, its wings only at the last."""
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




def too_big_for_its_boots(seed=0):
    """How a grasshopper grows up, in four steps that climb from left to right: the same animal each time, bigger at every
    step, its wings only stubs until the last, where they reach past its tail."""
    f = Figure()

    def hopper(ox, oy, k, wing):
        shape(f, ((-46, 2), (-44, 16), (-32, 18), (-24, 14), (0, 12), (30, 6), (38, 1), (30, -5), (-2, -9), (-26, -9), (-38, -10)), ox, oy, k, "grasshopper", 7.0, max(2.5, 3.5 * k), holes=((-38, 9, 3.4 / k if k < 0.8 else 3.6),) if k > 0.6 else ())
        a, m, e = at(ox + 2 * k, oy + 2 * k, 7 * k), at(ox + 26 * k, oy + 36 * k, 7 * k), at(ox + 44 * k, oy - 22 * k, 7 * k)
        bar(f, a, m, 8.4 * k, 6.0 * k, "great back leg", max(4.2, 5.6 * k))
        bar(f, m, e, 3.8 * k, 4.0 * k, "great back leg", max(4.2, 5.4 * k))
        bar(f, e, e + at(9 * k, 0), 3.4 * k, 3.4 * k, "foot", 4.4)
        for x, d in ((-28, -9), (-14, -4)):
            chain(f, ((ox + x * k, oy - 8 * k, 4 * k), (ox + (x + d) * k, oy - 14 * k, 4 * k), (ox + (x + 1.4 * d) * k, oy - 24 * k, 4 * k)), 3.2 * k, 2.6 * k, "front leg", 3 * k, step=4.6)
        for d in (2.35, 2.0):
            b = at(ox - 41 * k, oy + 17 * k)
            bar(f, b, b + at(math.cos(d), math.sin(d)) * 24 * k, max(1.6, 2.0 * k), 2.0, "feeler", 5.0)
        if wing:
            shape(f, ((-24, 14), (-18, 21), (10, 20), (wing, 13), (wing - 4, 9), (0, 11)), ox, oy, k, "wing", 3.0, max(2.5, 3.0 * k))
    hopper(-90, -86, 0.52, 0)
    hopper(-40, -66, 0.72, 0)
    hopper(24, -34, 0.94, 22)
    hopper(56, 40, 1.2, 58)
    for x0, x1, y in ((-118, -64, -101), (-70, -2, -86), (-14, 72, -58), (30, 122, 10)):
        bar(f, at(x0, y), at(x1, y), 3.4, 8.0, "step", 6.4)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TooBigForItsBoots": (too_big_for_its_boots, "How a grasshopper grows up in four steps, bigger each time, its wings only at the last.", "Wings are on back order. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
