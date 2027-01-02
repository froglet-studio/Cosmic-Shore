#!/usr/bin/env python3
"""A wood after a fire, and a mouthful of young."""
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


def opens_after_the_fire():
    """What a fire does for a pine wood, in two pictures one over the other: above, flames standing among burnt bare trunks and two big cones with their scales sprung open, letting seeds down; below, the same black trunks with a crowd of small bright young pines come up between them."""
    f = Figure()
    def ground(y):
        for i in range(14):
            f.plate(at(-84.0 + 13.0 * i, y - 6.0 + 1.4 * math.sin(1.9 * i)), NEAR, UP, (12.4, 40.0, 13.0), "ground")
    def burnt(x, y, h, z=-8.0):
        chain(f, ((x, y), (x + 2.0, y + h * 0.5), (x, y + h)), 8.0, 4.6, "trunk", 7.0, z=z)
        for g, q in ((-1.0, 0.55), (1.0, 0.72), (-1.0, 0.86)):
            chain(f, ((x + 2.0 * g, y + h * q), (x + 11.0 * g, y + h * q + 5.0)), 3.2, 2.4, "trunk", 3.2, z=z)
    ground(20.0)
    for x, h in ((-74.0, 74.0), (-24.0, 60.0), (74.0, 76.0)):
        burnt(x, 21.0, h)
    def flame(x, y, h, z=8.0):
        for g, k in ((0.0, 1.0), (-1.0, 0.62), (1.0, 0.7)):
            m = max(2, round(h * k / 7.0))
            for i in range(m):
                q = (i + 0.5) / m
                w = 9.0 * k * math.sin(math.pi * min(0.96, 0.25 + 0.72 * q))
                f.plate(at(x + 7.0 * g + 3.0 * math.sin(3.4 * q + g), y + h * k * q, z + 3.0 * g), NEAR, W.unit(at(0.45 * math.cos(3.4 * q + g), 1.0)), (max(2.6, w), 4.0, h * k / m * 0.96), "flame")
    for x, h in ((-52.0, 40.0), (-4.0, 30.0), (50.0, 42.0), (92.0, 30.0)):
        flame(x, 22.0, h)
    C = at(24.0, 78.0, 6.0)                                               # one great cone sprung open on its twig, its seeds coming down
    chain(f, ((74.0, 88.0), (48.0, 104.0), (26.0, 106.0)), 5.0, 4.0, "twig", 5.0)
    for j in range(7):                                                   # row under row of scales, each standing out from the core
        y = 19.0 - 6.8 * j
        r = (7.0, 12.0, 15.0, 16.0, 14.0, 11.0, 6.0)[j]
        f.plate(C + at(0.0, y), NEAR, RIGHT, (6.2, 14.0, r * 1.15), "core")
        for g in (-1.0, 1.0):
            d = W.unit(at(g, -0.42))
            f.plate(C + at(g * r * 0.95, y - 1.5), W.unit(np.cross(NEAR, d)), d, (13.0, 3.8, r * 0.72), "scale")
        for g in (-0.5, 0.5):
            f.plate(C + at(g * r * 0.9 * (1.0 if j % 2 else 0.6), y - 1.0, 11.0), W.unit(NEAR + UP * 0.9), RIGHT, (7.0, 3.0, r * 0.42), "scale")
    for x, y, a in ((8.0, 44.0, 0.5), (34.0, 40.0, -0.5)):
        d = at(math.sin(a), math.cos(a))
        f.plate(at(x, y, 10.0), NEAR, d, (4.0, 3.4, 5.0), "seed")
        f.plate(at(x, y, 10.0) + d * 8.0, NEAR, d, (5.6, 2.0, 10.0), "seed")
    ground(-92.0)
    for x, h in ((-74.0, 74.0), (-24.0, 58.0), (74.0, 76.0)):
        burnt(x, -91.0, h)
    for i, (x, h) in enumerate(((-90.0, 22.0), (-54.0, 34.0), (-40.0, 24.0), (-6.0, 32.0), (12.0, 42.0), (32.0, 28.0), (50.0, 38.0), (90.0, 26.0))):
        n = max(3, round(h / 6.6))
        chain(f, ((x, -91.0), (x, -86.0)), 3.4, 3.4, "young", 3.4, z=8.0)
        for m in range(n):
            q = (m + 0.5) / n
            f.plate(at(x, -86.0 + h * q, 8.0), NEAR, RIGHT, (h / n * 0.9, 8.0, h * 0.62 * (1.08 - q)), "young")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def back_in_everybody():
    """A cichlid calling her young back into her mouth: the big deep-bodied fish side on with a high spined back fin, her mouth stretched wide open to the right, and a crowd of tiny fish streaming into it from the right, the first already inside."""
    f = Figure()
    X, Y = -34.0, -36.0
    prof = ((-40.0, 9.0), (-33.6, 14.0), (-27.0, 22.0), (-20.6, 29.0), (-14.0, 35.0), (-7.6, 39.0), (-1.0, 41.0), (5.6, 41.0), (12.0, 39.0), (18.6, 36.0), (25.0, 32.0))
    for x, h in prof:
        f.plate(at(X + x, Y), NEAR, UP, (6.1, 8.0 + 0.44 * h, h * 1.24), "fish")
    for m, (a, b, u, v) in enumerate(((31.6, 0, 9.0, 18.0), (38.0, 0, 9.0, 16.0), (44.4, 0, 10.0, 15.4))):   # upper jaw, lower jaw, the gape between
        f.plate(at(X + a, Y + (u + v) / 2 + 1.4 * m), NEAR, UP, (6.1, 20.0, v - u + 3.0), "jaw")
        f.plate(at(X + a, Y - (u + v) / 2 - 1.4 * m), NEAR, UP, (6.1, 20.0, v - u + 3.0), "jaw")
    f.plate(at(X + 27.0, Y + 11.0, 13.0), NEAR, UP, (8.0, 3.4, 8.0), "eye")
    for m in range(5):                                                   # gill cover, a curved bar
        a = -0.8 + 0.4 * m
        f.plate(at(X + 11.0 + 5.0 * math.cos(a), Y + 15.0 * math.sin(a), 14.6), NEAR, W.unit(at(-0.5 * math.sin(a), 1.0)), (3.0, 3.0, 6.6), "gill")
    for i in range(9):                                                   # the back fin
        x = -26.0 + 6.0 * i
        f.plate(at(X + x, Y + 0.62 * (30.0 + 11.0 * math.sin(math.pi * (i + 1.0) / 10.0)) + 8.0), NEAR, W.unit(at(-0.35, 1.0)), (4.4, 3.4, 15.0 - 0.6 * abs(i - 3)), "fin")
    for i in range(4):
        f.plate(at(X - 26.0 + 6.0 * i, Y - 22.0 - 2.6 * i), NEAR, W.unit(at(-0.5, -1.0)), (4.4, 3.4, 13.0), "fin")
    for a in (-0.7, -0.35, 0.0, 0.35, 0.7):                              # the tail
        d = at(-math.cos(a), math.sin(a))
        f.plate(at(X - 42.0, Y) + d * 14.0, NEAR, d, (5.0, 3.4, 20.0), "tail")
    for i in range(3):
        f.plate(at(X + 4.0 - 5.0 * i, Y - 6.0 - 2.4 * i, 15.0), NEAR, W.unit(at(-1.0, -0.4)), (9.0 - i, 3.0, 6.0), "fin")
    k = 0
    for c, rows in ((3.0, 1), (17.0, 1), (32.0, 3), (50.0, 4), (64.0, 5), (78.0, 4), (91.0, 3)):       # the young, noses to her
        for r in range(rows):
            k += 1
            x = c + 4.0 * ((r * 2 + rows) % 3 - 1)
            y = Y + (r - (rows - 1) / 2.0) * (13.4 + 0.10 * c) + 2.0 * math.sin(2.0 * k)
            z = 7.0 * math.sin(2.3 * k)
            d = W.unit(at(-1.0, -(y - Y) / 70.0))
            f.plate(at(x, y, z), NEAR, d, (5.6, 4.6, 8.4), "fry")
            f.plate(at(x, y, z) - d * 7.0, NEAR, d, (4.6, 2.4, 4.0), "fry")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OpensAfterTheFire": (opens_after_the_fire, "A pine wood on fire with a cone sprung open, and the same burnt trunks with young pines between them.", "Some doors only open that way. Each element is its own plant."),
    "BackInEverybody": (back_in_everybody, "A cichlid with her mouth wide open and her young streaming back into it.", "Nobody is late twice. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
