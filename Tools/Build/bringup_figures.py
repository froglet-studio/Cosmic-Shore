#!/usr/bin/env python3
"""Mothers with their young: a duck and a mare."""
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


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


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


def outline(spine, left, right):
    """A closed outline round a spine drawn from the top down, so far out to its left and so far to its right."""
    P = np.array(spine, float)
    a, b = [], []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = np.array([d[1], -d[0]])                                      # left of the way down
        a.append(tuple(P[i] + n * left[i]))
        b.append(tuple(P[i] - n * right[i]))
    return tuple(a + b[::-1])


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def ball(f, x, y, r, part, thick=3.0):
    shell(f, at(x, y), UP, RIGHT, NEAR, r, r, r, max(4, round(r / 1.9)), max(7, round(r * 1.05)), part, thick=thick)


def ray(f, a, b, part="light", w=2.4, gap=9.0):
    """A dashed line from a to b."""
    a, b = at(*a), at(*b)
    d = b - a
    L = float(np.linalg.norm(d))
    n = max(1, round(L / gap))
    for i in range(n):
        f.plate(a + d * (i + 0.5) / n, NEAR, W.unit(d), (w, 2.4, L / n * 0.72), part)


def ground(f, y, x0, x1, rows=3, part="ground"):
    n = int((x1 - x0) / 8.4)
    for i in range(n):
        for g in range(rows):
            f.plate(at(x0 + (x1 - x0) * (i + 0.5) / n, y + 0.9 * math.sin(1.1 * i + g), 14.0 - 14.0 * g), UP, RIGHT, (13.2, 3.4, (x1 - x0) / n * 0.95), part)


def all_in_a_row():
    """A mallard duck leading her ducklings over a pond: the duck in front at the left, flat bill, round head and a tail that turns up, and behind her in one line four small round ducklings, each with a bill of its own."""
    f = Figure()
    Y = -34.0
    for i in range(23):
        for g in range(4):
            f.plate(at(-94.0 + 188.0 * (i + 0.5) / 23, Y + 1.6 * math.sin(0.9 * i + 1.4 * g), 24.0 - 16.0 * g), W.unit(at(-0.16 * math.cos(0.9 * i + 1.4 * g), 1.0)), RIGHT, (14.8, 3.2, 7.8), "water")
    duck = ((-40, 38), (-30, 41), (-27, 47), (-19, 52), (-10, 50), (-5, 43), (-6, 34), (-9, 27), (-4, 23), (8, 23), (22, 20), (34, 17), (45, 23), (41, 9), (32, 1), (14, -2), (-10, -2), (-19, 3), (-22, 13), (-20, 24), (-22, 32), (-31, 35), (-40, 34))
    shape(f, duck, -50.0, Y + 4.0, 1.0, "duck", 15.0, 4.8, ((-18.0, 43.0, 2.8),), 1.0)
    for g in (-1.0, 1.0):                                                # a folded wing, feathers in three rows
        for j, (n, y) in enumerate(((4, 17.0), (4, 11.5), (3, 6.0))):
            for i in range(n):
                f.plate(at(-50.0 - 6.0 + 9.4 * i + 3.0 * j, Y + 4.0 + y, 19.4 * g), W.unit(NEAR * g + UP * 0.25), W.unit(at(1.0, 0.1)), (5.4, 2.6, 9.2), "wing")
    for i in range(4):
        x = 16.0 + 26.0 * i
        k = 1.06
        s = Y + 4.0
        chick = ((-13, 14), (-8, 16), (-6, 20), (0, 22), (5, 19), (5, 13), (4, 10), (10, 10), (14, 11), (12, 3), (7, -1), (-3, -1), (-7, 3), (-6, 9), (-8, 12), (-13, 12))
        shape(f, chick, x, s + 1.2 * math.sin(1.7 * i), k, "duckling", 7.0, 4.0, (), 1.0)
        for g in (-1.0, 1.0):                                            # a full round cheek
            f.plate(at(x - 0.4, s + 17.0 + 1.2 * math.sin(1.7 * i), 6.4 * g), NEAR * g, UP, (7.0, 2.6, 7.0), "cheek")
    for x in (-73.0,):
        for q in (-1.0, 1.0):
            bar(f, at(x, Y + 3.0, 0.0), at(x + 14.0, Y + 3.0, 20.0 * q), 3.0, 3.0, "bow", 7.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def an_hour_old():
    """A mare and her new foal in the grass, nose to nose: the mare at the right side on, her neck let down, mane and long tail; the foal at the left all legs, spread wide to stay up, a short brush of a tail, reaching its nose up to hers."""
    f = Figure()
    G = -98.0
    ground(f, G, -98.0, 112.0)
    X = 43.0
    mare = ((-65, 46), (-65, 55), (-54, 68), (-46, 79), (-43, 88), (-38, 80), (-26, 78), (-13, 75), (2, 70), (20, 69), (38, 72), (50, 66), (55, 54), (52, 41), (40, 38), (22, 35), (4, 35), (-10, 39), (-18, 48), (-27, 57), (-36, 61), (-46, 52), (-56, 43))
    shape(f, mare, X, G + 6.0, 1.0, "mare", 14.0, 4.8, ((-47.5, 68.0, 2.8),), 1.0)
    for x0, x1, x2, z in ((-6.0, -8.0, -7.0, 9.0), (0.0, 4.0, 2.0, -9.0), (47.0, 53.0, 49.0, 9.0), (41.0, 43.0, 39.0, -9.0)):
        chain(f, ((X + x0, G + 46.0, z), (X + x1, G + 25.0, z), (X + x2, G + 6.0, z)), 7.0, 3.6, "leg", 5.4, 6.6)
        f.plate(at(X + x2 - 2.0, G + 4.0, z), UP, RIGHT, (6.4, 3.4, 8.0), "hoof")
    for i in range(6):                                                   # the mane, hanging this side
        q = at(X - 34.0 + 6.2 * i, G + 85.0 - 0.6 * i, 16.4)
        u = W.unit(at(0.15, -1.0, 0.25))
        f.plate(q + u * 7.0, NEAR, u, (5.4, 2.6, 13.0), "mane")
    chain(f, ((X + 55.0, G + 68.0, 0.0), (X + 64.0, G + 60.0, 0.0), (X + 68.0, G + 42.0, 0.0), (X + 66.0, G + 22.0, 0.0)), 6.0, 10.0, "tail", 7.0, 6.4)
    F = -65.0
    foal = ((-23, 44), (-20, 50), (-8, 51), (4, 51), (12, 56), (17, 65), (19, 70), (24, 67), (31, 62), (37, 57), (35, 51), (28, 52), (22, 51), (18, 44), (12, 37), (0, 35), (-14, 35), (-22, 37))
    shape(f, foal, F, G + 2.0, 1.0, "foal", 9.0, 4.4, ((23.0, 60.5, 2.2),), 1.0)
    for x0, x1, x2, z in ((9.0, 15.0, 20.0, 5.0), (6.0, 5.0, 8.0, -5.0), (-17.0, -25.0, -28.0, 5.0), (-13.0, -15.0, -16.0, -5.0)):
        chain(f, ((F + x0, G + 38.0, z), (F + x1, G + 20.0, 1.4 * z), (F + x2, G + 4.0, 2.0 * z)), 5.0, 3.6, "leg", 4.4, 6.0)
    chain(f, ((F - 22.0, G + 50.0, 0.0), (F - 27.0, G + 46.0, 0.0), (F - 28.0, G + 36.0, 0.0)), 4.0, 6.0, "tail", 3.4, 5.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AllInARow": (all_in_a_row, "A duck leading four ducklings over a pond in one line.", "Nobody has ever been lost from the middle. Each element is its own plant."),
    "AnHourOld": (an_hour_old, "A mare in the grass nose to nose with her new foal, which is all legs.", "Standing by breakfast, running by lunch. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
