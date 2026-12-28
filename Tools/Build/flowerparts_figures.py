#!/usr/bin/env python3
"""A flower taken apart, top to bottom: pistil, stamens, petals, sepals and stalk."""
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




def some_assembly_required(seed=0):
    """A flower taken apart and laid out from top to bottom as a book would draw it: the pistil, a round base with a neck
    and a sticky knob; the ring of stamens with their heads of pollen; the ring of petals; the green star of sepals;
    and the stalk."""
    f = Figure()
    sq = -0.42
    # pistil
    shape(f, ((-7, 78), (-11, 86), (-8, 95), (-3, 100), (3, 100), (8, 95), (11, 86), (7, 78)), 0, 0, 1.0, "seed box", 9.0, 3.0)
    bar(f, at(0, 101), at(0, 117), 4.0, 4.0, "neck", 5.4)
    for s in (-1.0, 0.0, 1.0):
        orb(f, 5.4 * s, 121 + (1.6 if s == 0 else 0), 0.0, 3.8, "sticky knob")
    # stamens
    n = 8
    for k in range(n):
        a = TAU * (k + 0.5) / n
        c = at(15 * math.cos(a), 42 - 9 * math.sin(a), 15 * math.sin(a))
        e = at(25 * math.cos(a), 64 - 13 * math.sin(a), 25 * math.sin(a))
        bar(f, c, e, 2.2, 2.2, "thread of a stamen", 5.0)
        f.plate(e + UP * 4, NEAR, at(1, 0.25), (5.0, 5.0, 9.4), "head of pollen")
    # petals
    for k in range(5):
        a = math.pi / 2 + TAU * k / 5
        u = at(math.cos(a), sq * math.sin(a), math.sin(a))
        u = u / np.linalg.norm(u)
        v = at(-math.sin(a), sq * math.cos(a), math.cos(a))
        v = v / np.linalg.norm(v)
        nn = np.cross(v, u)
        c = at(0, 2)
        for r, w in ((14, 9), (22, 17), (31, 25), (40, 29), (49, 27), (57, 17)):
            m = max(1, int(round(w / 8.0)))
            for q in range(m):
                f.plate(c + u * r + v * ((q + 0.5) / m - 0.5) * w * 1.1, nn, u, (w * 1.05 / m, 3.0, 8.0), "petal")
    # sepals
    for k in range(5):
        a = -math.pi / 2 + TAU * k / 5
        u = at(math.cos(a), sq * math.sin(a), math.sin(a))
        u = u / np.linalg.norm(u)
        c = at(0, -62)
        for r, w in ((8, 11), (15, 10.4), (22, 8), (29, 5), (35, 2.4)):
            f.plate(c + u * r, np.cross(np.cross(u, UP), u), u, (w, 3.0, 6.4), "sepal")
    # stalk
    shape(f, ((-14, -92), (-8, -101), (8, -101), (14, -92)), 0, 0, 1.0, "top of the stalk", 8.0, 2.8)
    chain(f, ((0, -104, 0), (1, -118, 0), (4, -132, 0)), 5.4, 5.0, "stalk", 5.0, step=6.0)
    # guide line of dots
    for y in (72, 30, -34, -46, -82):
        f.plate(at(0, y), NEAR, UP, (2.0, 2.0, 5.0), "dotted line")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SomeAssemblyRequired": (some_assembly_required, "A flower taken apart, top to bottom: pistil, stamens, petals, sepals and stalk.", "There is always one piece left over. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
