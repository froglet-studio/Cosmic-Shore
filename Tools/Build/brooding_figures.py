#!/usr/bin/env python3
"""A hen with her chicks."""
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


def under_her_wing():
    """A hen with her chicks in the grass: the hen side on, a round heavy body, a tail of upright feathers, a comb of points on her head, a wattle under her beak and a wing let down like a tent, three round chicks standing about her."""
    f = Figure()
    G = -66.0
    ground(f, G, -96.0, 88.0)
    X, Y = 18.0, G + 4.0
    hen = ((-52, 76), (-43, 79), (-40, 85), (-32, 88), (-24, 84), (-21, 74), (-16, 62), (-2, 55), (16, 54), (28, 62), (38, 76), (50, 84), (54, 72), (50, 54), (44, 38), (34, 24), (18, 16), (0, 15), (-18, 20), (-30, 32), (-34, 46), (-34, 60), (-38, 68), (-43, 72))
    shape(f, hen, X, Y, 1.0, "hen", 15.0, 4.8, ((-34.0, 78.5, 2.8),), 1.0)
    for x, y, a in ((-41.0, 90.0, -0.5), (-34.0, 95.0, -0.15), (-26.0, 92.0, 0.3)):          # the comb
        f.plate(at(X + x, Y + y, 0.0), NEAR, W.unit(at(a, 1.0)), (5.4, 5.0, 8.6), "comb")
    f.plate(at(X - 40.0, Y + 63.0, 0.0), NEAR, UP, (5.4, 5.0, 9.0), "wattle")
    for i, (x, y, a) in enumerate(((46.0, 92.0, 0.5), (54.0, 88.0, 0.9), (59.0, 80.0, 1.5))):   # tail feathers
        u = W.unit(at(a, 1.0))
        f.plate(at(X + x, Y + y, 0.0) + u * 5.0, NEAR, u, (6.4, 4.0, 16.0), "tail")
    for g in (-1.0, 1.0):                                                                    # the wing let down
        for j in range(3):
            for i in range(6 - j):
                u = W.unit(at(0.42, -1.0, 0.18 * g))
                f.plate(at(X - 14.0 + 7.6 * i + 4.0 * j, Y + 48.0 - 11.0 * j, (19.6 + 1.6 * j) * g), NEAR * g, u, (7.0, 2.6, 11.4), "wing")
    for x in (-2.0, 12.0):
        bar(f, at(X + x, Y + 15.0, 7.0 if x < 0 else -7.0), at(X + x, Y + 1.0, 7.0 if x < 0 else -7.0), 4.2, 4.2, "leg", 6.4)
        for a in (-0.7, 0.0, 0.7):
            f.plate(at(X + x - 5.0, Y + 1.0, (7.0 if x < 0 else -7.0) + 5.0 * a), UP, W.unit(at(-1.0, 0.0, a)), (3.0, 2.6, 9.0), "toe")
    up = ((-15, 23), (-10, 26), (-7, 31), (0, 33), (6, 29), (7, 22), (12, 18), (17, 19), (15, 10), (8, 5), (-2, 5), (-7, 11), (-7, 18), (-10, 21))
    for x, z, s in ((-37.0, 0.0, 1.0), (-74.0, 0.0, 1.0), (66.0, 0.0, 1.0)):
        P = tuple((s * a, b) for a, b in (up if s > 0 else up[::-1]))
        shape(f, P, x, Y, 1.05, "chick", 7.0, 4.0, (), 1.0)
        for g in (-1.0, 1.0):                                                                # a full round cheek
            f.plate(at(x - 0.5 * s, Y + 26.5, 6.4 * g), NEAR * g, UP, (7.4, 2.6, 7.4), "cheek")
        for d in (-1.0, 5.0):
            bar(f, at(x + s * d, Y + 4.0, 3.0 * d - 6.0), at(x + s * d, Y - 1.0, 3.0 * d - 6.0), 4.0, 4.0, "foot", 6.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "UnderHerWing": (under_her_wing, "A hen in the grass, one wing let down like a tent, and three chicks about her.", "Room for one more, always. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
