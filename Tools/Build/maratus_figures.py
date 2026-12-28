#!/usr/bin/env python3
"""A peacock spider dancing with its fan up."""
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


def look_at_me():
    """A peacock spider dancing, seen from in front: a small furry spider with four round eyes in a row, the middle two very large, stands on a leaf on short bent legs; behind it, raised like a fan, is the bright flap of its belly, a wide rounded shield with a stripe down the middle, curved bands on both sides and a fringe round the edge; and it holds one long leg straight up on each side of the fan, with a pale tuft at the tip."""
    f = Figure()
    # the fan: outline, stripe, and eye-shaped cells left dark between bright bands
    pts = [(46.0 * math.cos(math.pi * m / 16.0), 30.0 + 56.0 * math.sin(math.pi * m / 16.0)) for m in range(17)] + [(-34.0, 14.0), (-16.0, 6.0), (16.0, 6.0), (34.0, 14.0)]
    holes = []
    for g in (-1.0, 1.0):
        for r, n in ((17.0, 5), (31.0, 9)):
            for m in range(n):
                a = math.pi * (0.04 + 0.36 * m / (n - 1))
                holes.append((g * r * math.cos(a) * 1.0, 30.0 + 1.25 * r * math.sin(a), 3.3))
    shape(f, pts, 0.0, 0.0, 1.0, "fan", 5.0, 3.8, holes=tuple(holes))
    for m in range(25):                                                  # the fringe
        a = math.pi * (0.02 + 0.96 * m / 24)
        o = at(math.cos(a), math.sin(a))
        f.plate(at(52.0 * math.cos(a), 30.0 + 63.0 * math.sin(a)), NEAR, o, (2.6, 3.0, 8.0), "fringe")
    # the head
    shape(f, ((-27, -40), (-31, -28), (-29, -16), (-20, -10), (20, -10), (29, -16), (31, -28), (27, -40), (14, -47), (-14, -47)), 0.0, 0.0, 1.0, "face", 9.0, 3.2, holes=((-9.8, -28.0, 8.4), (9.8, -28.0, 8.4), (-23.5, -23.0, 3.6), (23.5, -23.0, 3.6)))
    for x, y, r in ((-9.8, -28.0, 5.2), (9.8, -28.0, 5.2)):
        for m in range(8):
            a = TAU * (m + 0.5) / 8
            f.plate(at(x + r * math.cos(a), y + r * math.sin(a), 3.0), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (3.0, 5.0, 4.0), "eye")
    for g in (-1.0, 1.0):
        for m in range(4):                                               # the palps, hanging like a moustache
            f.plate(at(g * (5.0 + 1.6 * m), -51.0 - 4.4 * m, 12.0), NEAR, UP, (6.4, 6.0, 4.0), "palp")
        chain(f, ((g * 30.0, -26.0), (g * 58.0, -8.0), (g * 68.0, 30.0), (g * 70.0, 74.0)), 6.0, 4.0, "raised leg", 6.0, step=6.0)
        for m, w in enumerate((8.0, 10.0, 8.0)):
            f.plate(at(g * 70.4, 79.0 + 4.6 * m), NEAR, UP, (w, 8.0, 4.2), "tuft")
        for x1, y1, x2, z in ((46.0, -26.0, 50.0, 8.0), (56.0, -30.0, 68.0, 0.0), (62.0, -36.0, 84.0, -8.0)):
            chain(f, ((g * 28.0, -36.0, z), (g * x1, y1, z), (g * x2, -70.0, z)), 6.0, 4.4, "leg", 6.0, step=5.6)
    for m in range(20):                                                  # the leaf it stands on
        x = -95.0 + 190.0 * (m + 0.5) / 20
        w = 44.0 * math.sqrt(max(0.05, 1.0 - (x / 100.0) ** 2))
        f.plate(at(x, -77.0 - 0.0006 * x * x), UP, RIGHT, (w, 4.5, 9.0), "leaf")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LookAtMe": (look_at_me, "A peacock spider dancing with its fan up.", "Four millimetres long, and it has hired an orchestra. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
