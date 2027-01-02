#!/usr/bin/env python3
"""A mouse, a cat and a parasite."""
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


def smells_lovely():
    """A mouse that has lost its fear, walking up to a cat: at the right a cat sits side on facing left, tall upright ears, long curled tail round its feet, looking down; at the left a small mouse trots straight at it, nose lifted, tail up in the air; between and above them, in a round window, the reason: a cluster of new-moon shaped cells side by side, the parasite in the mouse's brain."""
    f = Figure()
    G = -84.0
    for m in range(18):
        f.plate(at(-93.0 + 11.0 * m, G - 5.0), NEAR, RIGHT, (8.0, 40.0, 10.4), "floor")
    X = 56.0                                                             # the cat, sitting
    for m, (w, dx) in enumerate(((50.0, 0.0), (52.0, 0.0), (51.0, 0.0), (48.0, -1.0), (44.0, -2.0), (39.0, -4.0), (34.0, -6.0), (30.0, -8.0), (27.0, -10.0), (25.0, -12.0), (24.0, -13.0))):
        f.plate(at(X + dx, G + 4.0 + 6.4 * m), NEAR, UP, (w, 0.62 * w, 6.0), "cat")
    for m, (w, dx) in enumerate(((24.0, -19.0), (33.0, -20.0), (36.0, -20.0), (35.0, -19.0), (31.0, -18.0), (24.0, -17.0))):
        f.plate(at(X + dx, G + 75.0 + 6.0 * m), NEAR, UP, (w, 26.0, 5.6), "cat")
    for dx in (-26.0, -8.0):
        for m, w in enumerate((11.0, 7.6, 4.0)):
            f.plate(at(X + dx, G + 111.0 + 5.6 * m), NEAR, UP, (w, 6.0, 5.2), "ear")
    f.plate(at(X - 27.0, G + 92.0, 16.0), NEAR, W.unit(at(1.0, 0.2)), (8.0, 6.0, 11.0), "eye")
    for m in range(3):
        f.plate(at(X - 47.0, G + 80.0 + 4.6 * m, 9.0), NEAR, W.unit(at(1.0, 0.24 - 0.24 * m)), (2.0, 2.0, 14.0), "whisker")
    for z in (-7.0, 8.0):                                                # its front legs
        chain(f, ((X - 23.0, G + 40.0, z), (X - 28.0, G + 16.0, z), (X - 28.0, G + 4.0, z), (X - 38.0, G + 3.0, z)), 9.0, 8.0, "paw", 9.0, step=6.4)
    chain(f, ((X + 26.0, G + 6.0, 10.0), (X + 40.0, G + 8.0, 18.0), (X + 36.0, G + 4.0, 27.0), (X + 10.0, G + 4.0, 29.0), (X - 12.0, G + 5.0, 28.0)), 8.0, 6.0, "tail", 8.0, step=6.4)
    for m, w in enumerate((8.0, 14.0, 18.0, 20.0, 20.0, 18.0, 16.0, 16.0, 13.0, 9.0, 5.0)):   # the mouse
        f.plate(at(-76.0 + 5.0 * m, G + 14.0 + (0.7 * max(0, m - 5) ** 1.3)), NEAR, W.unit(at(1.0, 0.06 * max(0, m - 4))), (w, 0.9 * w, 4.8), "mouse")
    for z in (5.0, -5.0):
        for m, w in enumerate((7.0, 12.0, 14.0, 12.0, 7.0)):
            f.plate(at(-44.0, G + 25.0 + 3.2 * m, z), NEAR, UP, (w, 3.0, 3.0), "round ear")
    f.plate(at(-34.0, G + 20.0, 8.0), NEAR, UP, (4.0, 3.0, 4.0), "eye")
    chain(f, ((-78.0, G + 14.0), (-88.0, G + 22.0), (-90.0, G + 38.0), (-82.0, G + 50.0)), 3.2, 2.4, "mouse tail", 3.2, step=5.6)
    for x, t in ((-68.0, -5.0), (-60.0, 5.0), (-46.0, -5.0), (-38.0, 5.0)):
        chain(f, ((x, G + 7.0, 5.0), (x + t, G + 1.0, 6.0)), 3.6, 3.2, "mouse leg", 3.6, step=4.0)
    C = (-40.0, 36.0)                                                    # the window
    for m in range(26):
        a = TAU * m / 26
        f.plate(at(C[0] + 40.0 * math.cos(a), C[1] + 40.0 * math.sin(a)), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (6.0, 10.0, 9.0), "ring")
    for x, y, t in ((-15.0, 12.0, 150.0), (3.0, 20.0, 150.0), (-6.0, -14.0, 215.0), (12.0, -9.0, 215.0)):
        for m in range(9):                                               # one new moon: fat in the middle, sharp at both ends
            a = math.radians(t + 19.0 * (m - 4))
            f.plate(at(C[0] + x + 13.0 * math.cos(a), C[1] + y + 13.0 * math.sin(a)), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (11.4 - 0.58 * (m - 4) ** 2, 8.0, 4.0), "crescent")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SmellsLovely": (smells_lovely, "A mouse walking up to a cat, and the parasite that sent it.", "The mouse has a new opinion about cats. It came from outside. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
