#!/usr/bin/env python3
"""A star-nosed mole under water, breathing its own bubble back in."""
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


def smells_underwater():
    """A star-nosed mole hunting under water: a row of ripples along the top for the surface, and below it the mole side on and swimming, a stout velvety body, a thick ringed tail, no eye to be seen, two huge spade hands with long claws; and at its snout a great star of twenty-two fleshy fingers, with bubbles blown out of the nostrils toward a small worm."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.88 * p, n, a, tuple(0.88 * v for v in s), part)
    shape(f, ((-52, 4), (-48, 18), (-34, 28), (-14, 30), (8, 27), (24, 18), (36, 8), (36, -4), (24, -10), (8, -18), (-14, -24), (-36, -22), (-48, -12)), -14.0, -14.0, 1.0, "mole", 10.0, 4.3)
    chain(f, ((-68.0, -12.0), (-80.0, -8.0), (-92.0, 4.0), (-98.0, 18.0)), 8.0, 5.0, "tail", 7.0, step=4.6)
    # the star
    c = at(32.0, -13.0, 4.0)
    for m in range(22):
        a = TAU * (m + 0.5) / 22.0
        d = at(math.cos(a), math.sin(a))
        r = 17.0 + 5.0 * abs(math.cos(a))
        for n in range(3):
            f.plate(c + d * (8.0 + (r - 6.0) * (n + 0.5) / 3.0) + RIGHT * 3.0, NEAR, d, (3.2 - 0.4 * n, 4.0, (r - 6.0) / 3.0 + 0.4), "star")
    for y in (-4.2, 4.2):
        f.plate(c + UP * y + RIGHT * 3.0 + NEAR * 2.0, NEAR, UP, (5.0, 4.0, 4.0), "nostril")
    # the hands
    for x0, z, a0 in ((-6.0, 9.0, -1.15), (-40.0, 9.0, -1.75)):
        front = x0 > -20.0
        d = at(math.cos(a0), math.sin(a0))
        s = W.unit(np.cross(d, NEAR))
        p = at(x0, -36.0, z)
        k = 1.0 if front else 0.66
        for n, w in enumerate((10.0, 18.0, 22.0, 22.0)):
            f.plate(p + d * (4.4 * k * n), NEAR, d, (w * k, 6.0, 4.2 * k), "hand")
        for g in range(-2, 3):
            e = W.unit(d + s * 0.22 * g)
            for n in range(2):
                f.plate(p + d * (18.0 * k) + s * (4.7 * k * g) + e * (6.0 * k * n), NEAR, e, (3.4 * k - 0.6 * n, 4.0, 5.6 * k), "claw")
    # bubbles, and what they are blown at
    for x, y, r in ((66.0, -8.0, 5.0), (72.0, 8.0, 6.5), (66.0, 26.0, 7.5), (78.0, 40.0, 6.0)):
        for m in range(10):
            a = TAU * m / 10.0
            d = at(math.cos(a), math.sin(a))
            f.plate(at(x, y) + d * r, NEAR, W.unit(np.cross(d, NEAR)), (2.4, 4.0, TAU * r / 10.0 - 0.3), "bubble")
    chain(f, ((62.0, -36.0), (72.0, -30.0), (82.0, -38.0), (92.0, -32.0), (100.0, -40.0)), 5.0, 4.0, "worm", 5.0, step=4.4)
    for m in range(40):                                                  # the surface, seen from a little below
        x = -100.0 + 200.0 * (m + 0.5) / 40
        f.plate(at(x, 56.0 + 5.0 * math.sin(x * 0.2)), NEAR, W.unit(at(1.0, math.cos(x * 0.2))), (4.0, 22.0, 5.6), "surface")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SmellsUnderwater": (smells_underwater, "A star-nosed mole under water, breathing its own bubble back in.", "It breathes out a bubble, breathes it in again, and knows who is there. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
