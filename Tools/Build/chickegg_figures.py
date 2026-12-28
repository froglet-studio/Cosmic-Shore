#!/usr/bin/env python3
"""What is inside a hen's egg: a curled chick with a cord to its yolk, vessels, and an air room at the blunt end."""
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




def three_weeks_to_go(seed=0):
    """What is inside a hen's egg on its way to a chick: a great egg standing on its blunt end's side, its shell a thick edge
    with a skin inside it, an empty air room under the blunt end at the top; a chick curled up in it with a big head, one
    dark eye, a beak, a small wing and two folded feet, tied by a cord to a round yolk with vessels branching over it."""
    f = Figure()

    def egg(k, n=44):
        return [(k * 72 * math.sin(t) * (1.0 + 0.12 * math.cos(t)), k * 94 * math.cos(t)) for t in [TAU * i / n for i in range(n)]]
    rim(f, egg(1.0), "shell", 6.0, 12.0)
    rim(f, egg(0.86), "skin of the egg", 2.4, 6.0, step=6.4)
    chain(f, ((-52, 54, 1), (-26, 47, 1), (0, 45, 1), (26, 47, 1), (52, 54, 1)), 3.0, 3.0, "floor of the air room", 7.0, step=6.0)
    # the chick: a comma of a body with the head bent to the breast
    shape(f, ((-40, 14), (-32, 32), (-14, 39), (4, 34), (12, 20), (8, 8), (-6, 4), (-18, 6), (-22, -6), (-14, -20), (0, -28), (-4, -40), (-24, -40), (-42, -24), (-46, -4)), 0.0, 0.0, 1.0, "chick", 7.0, 3.9, holes=((-8, 23, 5.0),))
    f.plate(at(-8, 23, 3), NEAR, UP, (3.4, 3.4, 3.4), "eye")
    chain(f, ((13, 16, 2), (20, 10, 2)), 6.4, 3.0, "beak", 5.0, step=4.2)
    chain(f, ((-32, -4, 10), (-26, -16, 11), (-14, -22, 10)), 7.0, 4.0, "wing", 4.0, step=4.8)
    for k in (0, 1):
        chain(f, ((-2 + 4 * k, -36 - 4 * k, 2), (10 + 4 * k, -28 - 7 * k, 2), (18 + 3 * k, -34 - 9 * k, 2)), 3.4, 2.6, "foot", 4.0, step=4.6)
    # yolk
    orb(f, 34, -14, 0.0, 16.0, "yolk", 3.0)
    chain(f, ((-10, -14, 4), (4, -10, 6), (18, -12, 6)), 3.0, 3.0, "cord", 4.0, step=4.6)
    for d in (1.9, 1.1, 0.4, -0.6, -1.5):
        u, v = at(math.cos(d), math.sin(d)), at(-math.sin(d), math.cos(d))
        o = at(34, -14)
        bar(f, o + u * 19, o + u * (31 if d != 1.9 else 44), 1.8, 2.6, "vessel", 4.8)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThreeWeeksToGo": (three_weeks_to_go, "What is inside a hen's egg: a curled chick with a cord to its yolk, vessels, and an air room at the blunt end.", "Its first breath is already packed. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
