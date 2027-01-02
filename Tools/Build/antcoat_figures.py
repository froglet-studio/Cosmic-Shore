#!/usr/bin/env python3
"""An assassin bug in a coat of ants."""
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


def wears_its_lunch():
    """An assassin bug that wears the ants it has eaten: the bug side on, walking to the left on six long bent legs, a small head with a big eye, two elbowed feelers and a curved stabbing beak folded under it; piled on its back, as high again as the bug, a heap of empty ants, each three beads and bent legs; in front of it one live ant with its feelers up."""
    f = Figure()
    G = -72.0
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.94 * p - UP * 3.0, n, a, tuple(0.94 * v for v in s), part)
    for m in range(19):
        f.plate(at(-99.0 + 11.0 * m, G - 7.0 + 1.5 * math.sin(1.3 * m)), NEAR, RIGHT, (10.0, 34.0, 10.4), "ground")
    def ant(x, y, z, turn, k, part, stood=False):
        c, s_ = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        q = lambda a, b, e=0.0: at(x + k * (c * a - s_ * b), y + k * (s_ * a + c * b), z + k * e)
        for a, ws in ((-15.0, (9.0, 13.0, 9.0)), (0.0, (8.0, 9.0)), (14.0, (9.0, 15.0, 15.0, 9.0))):
            for m, w in enumerate(ws):
                f.plate(q(a + 4.6 * (m - 0.5 * (len(ws) - 1)), 0.0), NEAR, W.unit(q(1.0, 0.0) - q(0.0, 0.0)), (k * w, k * w, k * 4.4), part)
        for a in (-4.0, 1.0, 6.0):
            d = (a - 1.0) * 1.9
            for (x0, y0), (x1, y1) in (((a, -4.0), (a + d, -11.0)), ((a + d, -11.0), (a + 1.5 * d, -21.0))):
                u = q(x1, y1) - q(x0, y0)
                f.plate(q((x0 + x1) / 2, (y0 + y1) / 2, 4.0), NEAR, W.unit(u), (k * 2.8, k * 2.8, float(np.linalg.norm(u)) * 0.95), "ant leg")
        for (x0, y0), (x1, y1) in (((-18.0, 5.0), (-23.0, 14.0)), ((-23.0, 14.0), (-34.0, 13.0))):
            u = q(x1, y1) - q(x0, y0)
            f.plate(q((x0 + x1) / 2, (y0 + y1) / 2, 2.0), NEAR, W.unit(u), (k * 2.8, k * 2.8, float(np.linalg.norm(u)) * 0.95), "ant leg")
    ant(-76.0, G + 20.0, 0.0, 180.0 - 180.0, 0.9, "live ant")
    B = -26.0                                                            # the bug, nose to the left
    for m, w in enumerate((10.0, 14.0, 17.0, 20.0, 23.0, 25.0, 25.0, 23.0, 19.0, 13.0)):
        f.plate(at(-14.0 + 7.4 * m, B + 0.3 * m), NEAR, W.unit(at(1.0, 0.04)), (w, w, 7.0), "bug")
    for m, w in enumerate((8.0, 11.0, 11.0)):
        f.plate(at(-35.0 + 6.0 * m, B - 1.0), NEAR, RIGHT, (w, w, 5.8), "head")
    f.plate(at(-29.0, B + 4.0, 7.0), NEAR, UP, (7.0, 7.0, 7.0), "eye")
    chain(f, ((-37.0, B - 3.0), (-43.0, B - 9.0), (-36.0, B - 15.0), (-24.0, B - 12.0)), 4.4, 3.0, "beak", 4.4, step=5.0)
    chain(f, ((-34.0, B + 6.0), (-40.0, B + 20.0), (-54.0, B + 26.0), (-66.0, B + 20.0)), 3.2, 2.8, "feeler", 3.2, step=6.0)
    for a, b, c in ((-10.0, -26.0, -38.0), (4.0, 0.0, -10.0), (22.0, 34.0, 28.0), (36.0, 60.0, 72.0)):
        chain(f, ((a, B - 10.0, 9.0), (b, B - 8.0 + 0.2 * abs(b), 14.0), (c, G + 1.0, 14.0)), 4.4, 3.4, "leg", 4.4, step=6.4)
    for x, y, z, t in ((0.0, 24.0, 0.0, 8.0), (46.0, -2.0, 0.0, 168.0), (62.0, 20.0, 0.0, 75.0), (-8.0, 44.0, 0.0, 25.0), (32.0, 18.0, 0.0, -20.0), (34.0, 37.0, 0.0, 15.0), (52.0, 48.0, 0.0, 160.0), (18.0, 57.0, 0.0, 170.0)):
        ant(x, y, z, t, 0.86, "dead ant")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WearsItsLunch": (wears_its_lunch, "An assassin bug with a coat of eaten ants on its back.", "It smells of ants and looks like ants. Dinner lets it straight in. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
