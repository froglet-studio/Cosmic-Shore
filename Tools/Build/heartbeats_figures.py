#!/usr/bin/env python3
"""Elephants: how slowly their hearts beat, and how they send word."""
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


def elephant(f, x, y, k, z=0.0, g=1.0, ears=True, part="elephant"):
    """An elephant side on, facing right (g = 1) or left, its feet at y: a high rounded back, four pillar legs with light between, a big ear, a trunk to the ground and a tusk."""
    def p(a, b, c=0.0):
        return at(x + g * k * a, y + k * b, z + k * c)
    for a, lo, hi in ((-28.0, 22.0, 40.0), (-23.0, 19.0, 45.0), (-18.0, 18.0, 48.0), (-13.0, 18.0, 49.0), (-8.0, 18.0, 49.0), (-3.0, 18.0, 48.0), (2.0, 18.0, 47.0), (7.0, 19.0, 46.0), (12.0, 22.0, 46.0)):
        f.plate(p(a, (lo + hi) / 2), NEAR, UP, (4.9 * k, 26.0 * k, (hi - lo) * k), part)
    for a, c in ((-24.0, 7.0), (-15.0, -8.0), (1.0, -8.0), (9.5, 7.0)):
        for m in range(2):
            f.plate(p(a, 4.7 + 9.2 * m, c), NEAR, UP, (7.0 * k, 8.0 * k, 9.0 * k), "leg")
    for a, lo, hi in ((17.0, 28.0, 52.0), (22.0, 28.0, 53.0), (27.0, 29.0, 51.0), (31.5, 31.0, 46.0)):
        f.plate(p(a, (lo + hi) / 2), NEAR, UP, (4.7 * k, 17.0 * k, (hi - lo) * k), "head")
    if ears:
        for m, (a, lo, hi) in enumerate(((8.0, 28.0, 48.0), (13.0, 25.0, 51.0), (18.0, 30.0, 51.0))):
            f.plate(p(a, (lo + hi) / 2, 15.0 - 1.5 * m), NEAR, UP, (4.7 * k, 2.6 * k, (hi - lo) * k), "ear")
    f.plate(p(26.0, 43.0, 9.6), NEAR, UP, (3.0 * k, 2.2 * k, 3.0 * k), "eye")
    chain(f, [tuple(p(a, b)[:2]) for a, b in ((32.0, 41.0), (36.5, 33.0), (37.5, 25.0), (37.5, 14.0), (39.5, 4.0), (43.0, 2.0))], 7.0 * k, 3.4 * k, "trunk", 6.0 * k, step=5.0 * k, z=z)
    chain(f, [tuple(p(a, b)[:2]) for a, b in ((33.0, 29.0), (40.0, 25.0), (48.0, 28.0))], 3.2 * k, 1.8 * k, "tusk", 3.2 * k, step=5.0 * k, z=z + 7.0 * k)
    chain(f, [tuple(p(a, b)[:2]) for a, b in ((-31.0, 40.0), (-34.0, 30.0), (-34.0, 20.0))], 2.4 * k, 2.4 * k, "tail", 2.4 * k, step=5.0 * k, z=z)


def a_billion_each():
    """An elephant's heartbeat and a mouse's, one over the other: a big elephant side on, and before it a line that beats twice, with long flat rests; under it a small mouse, and before it a line of the same length that beats ten times without a rest."""
    f = Figure()
    elephant(f, -48.0, 22.0, 1.28)
    M = (-42.0, -72.0)                                                   # the mouse, small and round
    for a, lo, hi in ((-14.0, 0.0, 9.0), (-10.0, -1.0, 13.0), (-6.0, -1.0, 15.0), (-2.0, -1.0, 15.0), (2.0, 0.0, 14.0), (6.0, 1.0, 13.0), (10.0, 2.0, 11.0), (14.0, 3.0, 8.0)):
        f.plate(at(M[0] + a, M[1] + (lo + hi) / 2), NEAR, UP, (3.8, 0.8 * (hi - lo) + 2.0, hi - lo), "mouse")
    for z, a in ((5.0, 2.0), (-5.0, 5.0)):
        for m, h in enumerate((7.0, 9.4, 7.0)):
            f.plate(at(M[0] + a + 3.1 * (m - 1), M[1] + 17.5, z), NEAR, UP, (3.0, 2.2, h), "ear")
    f.plate(at(M[0] + 9.0, M[1] + 8.4, 6.6), NEAR, UP, (2.2, 2.0, 2.2), "eye")
    for a in (-9.0, 5.0):
        f.plate(at(M[0] + a, M[1] - 2.0, 3.0), NEAR, RIGHT, (2.4, 4.0, 7.0), "foot")
    chain(f, ((M[0] - 16.0, M[1] + 3.0), (M[0] - 28.0, M[1] - 1.0), (M[0] - 42.0, M[1] + 4.0), (M[0] - 50.0, M[1] + 12.0)), 2.4, 1.4, "tail", 2.4, step=5.0)
    def trace(x0, x1, y, beats, h, wide):
        """A line that is flat between beats and leaps at each one."""
        pitch = (x1 - x0) / beats
        at_x = x0
        for m in range(beats):
            c = x0 + pitch * (m + 0.5)
            if c - wide - at_x > 1.0:
                chain(f, ((at_x, y), (c - wide, y)), 3.4, 3.4, "beat", 5.0, step=6.0)
            chain(f, ((c - wide, y), (c - 0.35 * wide, y + h)), 3.0, 3.0, "beat", 5.0, step=9.0)
            chain(f, ((c - 0.35 * wide, y + h), (c + 0.35 * wide, y - 0.5 * h)), 3.0, 3.0, "beat", 5.0, step=9.0)
            chain(f, ((c + 0.35 * wide, y - 0.5 * h), (c + wide, y)), 3.0, 3.0, "beat", 5.0, step=9.0)
            at_x = c + wide
        if x1 - at_x > 1.0:
            chain(f, ((at_x, y), (x1, y)), 3.4, 3.4, "beat", 5.0, step=6.0)
    trace(-92.0, 92.0, -14.0, 2, 26.0, 9.0)
    trace(-92.0, 92.0, -103.0, 12, 15.0, 7.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def news_by_foot():
    """How far-off elephants keep in touch: a block of ground cut open with an elephant at each end facing the other, the left one with a front foot stamped down and rings spreading from it through the earth, the right one standing with its trunk laid on the ground, listening."""
    f = Figure()
    for i in range(16):
        x = -90.0 + 12.0 * i
        f.plate(at(x, -21.0 + 1.4 * math.sin(1.3 * i)), NEAR, UP, (11.4, 44.0, 9.0), "ground")
    elephant(f, -56.0, -14.0, 0.98)
    elephant(f, 56.0, -14.0, 0.98, g=-1.0)
    for r in (20.0, 37.0, 54.0, 71.0, 88.0, 105.0):
        n = max(5, round(r * 2.0 / 11.0))
        for m in range(n):
            a = -0.02 - 1.62 * (m + 0.5) / n
            p = at(-48.0 + r * math.cos(a), -27.0 + r * math.sin(a))
            if abs(p[0]) < 94.0:
                f.plate(p, NEAR, at(-math.sin(a), math.cos(a)), (3.4, 9.0, 1.62 * r / n * 0.86), "wave")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ABillionEach": (a_billion_each, "An elephant over a slow heartbeat and a mouse over a fast one.", "Everybody gets about a billion. What differs is the hurry. Each element is its own plant."),
    "NewsByFoot": (news_by_foot, "Two elephants far apart, one stamping and one listening through the ground.", "The news came in through the feet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
