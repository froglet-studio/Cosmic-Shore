#!/usr/bin/env python3
"""A capybara sitting on the bank with one bird on its head and another on its back."""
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


def room_for_everyone(seed=0):
    """A capybara with passengers: a great barrel of a rodent sitting side on on the bank like a dog, straight in front,
    deep square muzzle, small round ears, no tail; a bird on its head, another on its back, a third looking up at it."""
    f = Figure()
    X, Y = 32.0, -14.0
    capy = ((-66, 26), (-69, 42), (-64, 55), (-48, 63), (-28, 66), (-16, 60), (-7, 48), (12, 38), (34, 20), (50, -4), (57, -32), (53, -55), (36, -62), (8, -62), (0, -44), (-6, -62), (-28, -63), (-32, -57), (-21, -51), (-22, -28), (-25, -6), (-25, 8), (-32, 18), (-50, 22))
    shape(f, capy, X, Y, 1.0, "capybara", 9.0, 4.0, holes=((-37, 51, 5.4), (-60, 45, 3.0)))
    f.plate(at(X - 37.0, Y + 51.0, 5.0), NEAR, UP, (3.6, 3.6, 3.6), "eye")
    bar(f, at(X - 66.0, Y + 33.0, 7.0), at(X - 50.0, Y + 31.0, 11.0), 2.6, 3.0, "mouth", 5.0)
    for z in (8.0, -8.0):
        for a in (0.4, 1.2, 2.0):
            f.plate(at(X - 21.0 + 4.4 * math.cos(a), Y + 65.0 + 6.0 * math.sin(a), z), NEAR, at(math.cos(a), math.sin(a)), (5.0, 3.6, 6.4), "ear")
    chain(f, ((X + 38, Y - 26, 13), (X + 16, Y - 34, 17), (X + 24, Y - 54, 17), (X + 4, Y - 60, 18)), 19.0, 8.0, "hind leg", 6.0, step=4.8)
    for g in (-1.0, 0.0, 1.0):
        f.plate(at(X - 34.0, Y - 61.0, 6.0 + 4.6 * g), UP, W.unit(at(-1.0, 0.0, 0.3 * g)), (3.6, 4.0, 11.0), "toe")
        f.plate(at(X - 2.0, Y - 62.0, 18.0 + 4.6 * g), UP, W.unit(at(-1.0, 0.0, 0.3 * g)), (3.6, 4.0, 11.0), "toe")
    finch = ((-22, 8), (-13, 14), (-5, 16), (4, 12), (12, 5), (22, 0), (38, -4), (37, -9), (22, -8), (8, -14), (-3, -13), (-10, -6), (-13, 3))
    for x, y, k, g in ((-43.0, 83.0, 0.8, 1.0), (27.0, 47.0, 0.9, -1.0), (-104.0, -46.0, 0.9, -1.0)):
        shape(f, finch, X + x, Y + y, k, "bird", 5.0, 3.2, ((-7.0, 8.4, 2.8),), g)
        for q in (-3.0, 4.0):
            f.plate(at(X + x + g * q, Y + y - 15.0 * k, 3.0), NEAR, UP, (2.6, 2.8, 9.0 * k), "bird leg")
    for m in range(27):
        f.plate(at(-96.0 + 7.4 * m, Y - 67.0 + 1.4 * math.sin(1.7 * m)), UP, RIGHT, (58.0, 5.0, 6.8), "bank")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RoomForEveryone": (room_for_everyone, "A capybara sitting on the bank with one bird on its head and another on its back.", "Nobody knows why they all like it so much. It does not seem to mind. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
