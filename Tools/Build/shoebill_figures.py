#!/usr/bin/env python3
"""A shoebill in a papyrus swamp with a lungfish across its bill."""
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


def stands_there_all_day(seed=0):
    """A shoebill in a swamp with a lungfish crosswise in its enormous bill: side on, long legs in shallow water, heavy
    hunched body, short neck, big head with a small tuft at the back, the bill as thick as the head and like a wooden
    shoe with a hooked tip; stems of papyrus with mop heads behind."""
    f = Figure()
    body = ((-58, -18), (-44, 0), (-28, 18), (-14, 32), (-6, 44), (-9, 56), (-16, 64), (-4, 62), (4, 68), (16, 69), (26, 64), (34, 61), (52, 57), (66, 49), (72, 38), (71, 27), (66, 32), (58, 31), (42, 33), (26, 38), (16, 38), (12, 28), (14, 12), (10, -4), (0, -16), (-16, -22), (-34, -20), (-48, -22))
    X, Y = -16.0, 24.0
    shape(f, body, X, Y, 1.0, "shoebill", 10.0, 3.9, holes=((17, 57, 5.6),))
    f.plate(at(X + 17.0, Y + 57.0, 5.0), NEAR, UP, (4.4, 4.4, 4.4), "eye")
    for j in range(4):
        chain(f, ((X - 8 - 3 * j, Y + 22 - 9 * j, 13), (X - 24 - 3 * j, Y + 6 - 8 * j, 13), (X - 50 + 4 * j, Y - 14 - 2 * j, 9)), 6.4, 4.0, "wing", 3.0, step=6.0)
    for pts in (((X - 10, Y - 20, 5), (X - 6, Y - 48, 6), (X - 8, Y - 78, 6)), ((X - 24, Y - 20, -5), (X - 30, Y - 48, -6), (X - 28, Y - 78, -6))):
        chain(f, pts, 6.0, 4.6, "leg", 5.0, step=5.4)
    fish = [(56 + X + 21.0 * math.sin(math.pi * (q - 0.5)), Y + 63.0 - 52.0 * abs(2.0 * q - 1.0) ** 1.7 + 6.0 * (q - 0.5), 14.0) for q in np.linspace(0, 1, 13)]
    chain(f, tuple((float(x), float(y), float(z)) for x, y, z in fish), 8.0, 4.4, "lungfish", 7.0, step=5.0)
    for m in range(27):
        f.plate(at(-98.0 + 7.5 * m, -58.0 + 2.0 * math.sin(0.9 * m)), UP, RIGHT, (60.0, 3.0, 6.9), "water")
    for x, h, lean in ((-86.0, 44.0, 4.0), (92.0, 44.0, -4.0)):
        chain(f, ((x, -56, -14), (x + lean, 0.5 * (h - 56), -14), (x + lean, h, -14)), 3.6, 3.0, "papyrus", 3.6, step=6.4)
        for i in range(11):
            a = math.pi * (0.02 + 0.96 * i / 10)
            p = at(x + lean, h, -14.0)
            d = at(math.cos(a), math.sin(a) * 0.9, 0.25 * (-1) ** i)
            bar(f, p + 3.0 * d, p + 20.0 * d, 2.0, 1.8, "papyrus head", 6.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StandsThereAllDay": (stands_there_all_day, "A shoebill in a papyrus swamp with a lungfish across its bill.", "It moved once today. That was enough. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
