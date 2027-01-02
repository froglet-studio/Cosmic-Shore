#!/usr/bin/env python3
"""A fly on a ceiling, and a seedling that leans to the light."""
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


def floor_enough():
    """How a fly stands on a ceiling: a strip of ceiling across the top, a house fly hanging under it side on and upside down, big round eye, thorax, striped tail end, one clear wing, six legs reaching up to hold on; and below it one foot of hers drawn very large, the last leg joints coming up from below, two hooked claws spread, and between them two round pads covered in rows of little hairs."""
    f = Figure()
    for i in range(20):                                                  # the ceiling
        f.plate(at(-86.0 + 9.0 * i, 104.0, 0.0), UP, RIGHT, (30.0, 6.0, 8.4), "ceiling")
    X, Y = -4.0, 66.0
    shape(f, tuple((14.0 * math.cos(2 * math.pi * k / 12), 14.0 * math.sin(2 * math.pi * k / 12)) for k in range(12)), X, Y, 1.0, "thorax", 7.0, 4.4, (), 1.0)
    shape(f, tuple((10.0 * math.cos(2 * math.pi * k / 12), 11.0 * math.sin(2 * math.pi * k / 12)) for k in range(12)), X + 27.0, Y - 1.0, 1.0, "eye", 6.0, 3.6, (), 1.0)
    chain(f, ((X + 36.0, Y + 6.0, 0.0), (X + 40.0, Y + 14.0, 0.0), (X + 38.0, Y + 22.0, 0.0)), 3.6, 5.0, "tongue", 3.6, 6.0)
    for i in range(6):                                                   # the striped tail end
        h = (16.0, 22.0, 24.0, 22.0, 17.0, 9.0)[i]
        f.plate(at(X - 19.0 - 6.2 * i, Y - 0.6 * i, 0.0), NEAR, UP, (4.6, 14.0, h), "tail")
    wing = ((4, -8), (-10, -14), (-34, -21), (-58, -22), (-66, -18), (-58, -12), (-36, -9), (-14, -7))
    P = tuple((X + x, Y + y - 6.0) for x, y in wing)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        bar(f, at(a[0], a[1], 6.0), at(b[0], b[1], 6.0), 2.6, 3.0, "wing", 6.0)
    chain(f, ((X - 4.0, Y - 17.0, 6.0), (X - 34.0, Y - 21.0, 6.0), (X - 58.0, Y - 23.0, 6.0)), 1.8, 1.8, "wing", 2.4, 6.0)
    for j, (r, k, e) in enumerate(((8.0, 24.0, 36.0), (0.0, -3.0, 3.0), (-8.0, -30.0, -40.0))):
        for g in (-1.0, 1.0):
            chain(f, ((X + r, Y + 11.0, 4.0 * g), (X + k, Y + 21.0, 10.0 * g), (X + e, Y + 33.6, 10.0 * g)), 3.4, 2.4, "leg", 3.0, 6.0)
    fx, fy = 0.0, -64.0                                                  # the foot, large
    for i, (y, w) in enumerate(((-46.0, 15.0), (-31.0, 17.0), (-16.0, 21.0))):
        f.plate(at(fx, fy + y, 0.0), NEAR, UP, (w, 12.0, 13.0), "joint")
        for g in (-1.0, 1.0):
            bar(f, at(fx + g * 0.5 * w, fy + y + 2.0), at(fx + g * (0.5 * w + 8.0), fy + y + 9.0), 1.9, 2.4, "bristle", 9.0)
    for g in (-1.0, 1.0):
        chain(f, ((fx + 9.0 * g, fy - 6.0, 0.0), (fx + 30.0 * g, fy + 4.0, 0.0), (fx + 47.0 * g, fy + 20.0, 0.0), (fx + 49.0 * g, fy + 35.0, 0.0), (fx + 41.0 * g, fy + 45.0, 0.0)), 8.0, 3.0, "claw", 7.0, 6.0)
        pad = tuple((13.0 * math.cos(2 * math.pi * k / 12), 17.0 * math.sin(2 * math.pi * k / 12)) for k in range(12))
        shape(f, pad, fx + 15.0 * g, fy + 16.0, 1.0, "pad", 5.0, 4.6, (), 1.0)
        for i in range(5):                                               # hairs, each with a flat end
            x = fx + 15.0 * g + 5.4 * (i - 2)
            y = fy + 31.0 - 1.2 * (i - 2) ** 2
            f.plate(at(x, y + 5.0, 4.0), NEAR, UP, (1.8, 2.4, 6.0), "hair")
            f.plate(at(x, y + 9.4, 4.0), NEAR, UP, (4.0, 4.0, 2.0), "hair")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def bends_to_it():
    """Why a seedling leans to the window, in two pictures: at the left a seedling standing straight with the sun straight above it, its two seed leaves level; at the right the same seedling bent over like a cane toward a sun low at the side, and the cells down its bent part shown as blocks, short on the sunny side and long on the dark side; each has a small root in a strip of ground."""
    f = Figure()
    def sun_(x, y, r):
        shape(f, tuple((r * math.cos(2 * math.pi * k / 14), r * math.sin(2 * math.pi * k / 14)) for k in range(14)), x, y, 1.0, "sun", 6.0, 4.4, (), 1.0)
        for k in range(12):
            a = 2 * math.pi * k / 12
            u = at(math.cos(a), math.sin(a))
            bar(f, at(x, y) + u * (r + 5.0), at(x, y) + u * (r + 12.0), 2.8, 3.0, "ray", 8.0)
    def ground_(x0, x1):
        for i in range(int((x1 - x0) / 9.0)):
            f.plate(at(x0 + 9.0 * i + 4.5, -62.0, 0.0), UP, RIGHT, (26.0, 5.0, 8.4), "ground")
    def leaf(p, a, k=1.0):
        d = at(math.cos(a), math.sin(a)); s = np.cross(d, NEAR)
        for i in range(5):
            w = (6.0, 12.0, 14.0, 11.0, 5.0)[i] * k
            f.plate(p + d * (3.0 + 6.8 * i), NEAR, d, (w, 3.4, 6.4), "leaf")
    def seedling(X, bend):
        pts = []
        m = 11
        R = 44.0
        x, y = X, -58.0
        for i in range(m + 1):
            q = i / m
            a = 0.0 if not bend else 1.25 * max(0.0, (q - 0.35) / 0.65)
            pts.append((x, y, a))
            x += 9.6 * math.sin(a); y += 9.6 * math.cos(a)
        for i in range(m):                                               # two files of cells
            x0, y0, a = pts[i]
            d = at(math.sin(a), math.cos(a)); s = at(math.cos(a), -math.sin(a))
            c = at(x0, y0) + d * 4.8
            curved = bend and i >= 4
            f.plate(c - s * 3.7, NEAR, d, (6.6, 7.0, 11.0 if curved else 9.0), "stem")
            f.plate(c + s * 3.7, NEAR, d, (6.6, 7.0, 6.2 if curved else 9.0), "stem")
        x, y, a = pts[-1]
        for g in (-1.0, 1.0):
            leaf(at(x, y), 0.5 * math.pi - a + g * 1.25, 1.3)
        chain(f, ((X, -67.0, 0.0), (X + 2.0, -82.0, 0.0), (X - 2.0, -98.0, 0.0)), 5.0, 2.4, "root", 4.0, 6.0)
        for g in (-1.0, 1.0):
            chain(f, ((X + 2.0 * g, -74.0, 0.0), (X + 12.0 * g, -82.0, 0.0), (X + 17.0 * g, -92.0, 0.0)), 2.8, 1.8, "root", 2.6, 6.0)
    ground_(-94.0, -30.0)
    ground_(-10.0, 90.0)
    seedling(-62.0, False)
    sun_(-62.0, 92.0, 11.0)
    seedling(16.0, True)
    sun_(84.0, 62.0, 13.0)
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FloorEnough": (floor_enough, "A house fly under a ceiling, and one of her feet drawn very large.", "Up is a matter of opinion. Each element is its own plant."),
    "BendsToIt": (bends_to_it, "A seedling under a sun overhead, and the same seedling leaning to a low one.", "It grows fastest where it is dark. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
