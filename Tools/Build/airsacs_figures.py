#!/usr/bin/env python3
"""How a bird breathes: a goose in flight drawn as an outline, with a small lung and bags of air all round it."""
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


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def one_way_air(seed=0):
    """How a bird breathes: a goose flying to the right, side on, drawn only as an edge with its wings up, and inside it a
    windpipe down the long neck to one small ribbed lung, and round that a row of thin bags of air, two before the lung
    and three behind it, all filled out to the edges of the body."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.82 * p + RIGHT * 9.0 + UP * 42.0, n, a, tuple(0.82 * v for v in s), part)
    edge = ((108, 34), (92, 42), (80, 44), (68, 36), (50, 28), (34, 24), (6, 28), (-30, 22), (-64, 8), (-76, 4), (-76, -10), (-64, -16), (-36, -30), (0, -36), (28, -26), (46, -2), (62, 14), (76, 26), (92, 30))
    rim(f, edge, "goose", 4.8, 8.0)
    f.plate(at(86, 36, 4), NEAR, UP, (3.4, 3.4, 3.4), "eye")
    chain(f, ((82, 33, 0), (68, 25, 0), (52, 13, 0), (36, 4, 0), (24, 4, 0)), 3.6, 3.6, "windpipe", 4.4, step=4.6)
    shape(f, ((-14, 0), (20, 2), (22, 14), (10, 20), (-12, 18)), 0.0, 0.0, 1.0, "lung", 4.0, 3.2)

    def bag(cx, cy, rx, ry, lean=0.0):
        n = max(9, round(TAU * math.sqrt((rx * rx + ry * ry) / 2) / 5.6))
        c, s = math.cos(lean), math.sin(lean)
        for i in range(n):
            a, b = TAU * i / n, TAU * (i + 1) / n
            p = [(rx * math.cos(t), ry * math.sin(t)) for t in (a, b)]
            q = [at(cx + c * x - s * y, cy + s * x + c * y) for x, y in p]
            f.plate((q[0] + q[1]) / 2, NEAR, W.unit(q[1] - q[0]), (2.6, 7.0, float(np.linalg.norm(q[1] - q[0])) * 0.9), "air bag")
        for k in (-0.4, 0.4):
            x0 = rx * k
            y0 = ry * math.sqrt(1 - k * k) * 0.72
            bar(f, at(cx + c * x0 + s * y0, cy + s * x0 - c * y0), at(cx + c * x0 - s * y0, cy + s * x0 + c * y0), 1.6, 3.0, "air bag's skin", 5.0)
    bag(42, -2, 8, 11, 0.5)
    bag(22, -15, 13, 9, 0.2)
    bag(-10, -20, 13, 10)
    bag(-34, -12, 12, 9, 0.2)
    bag(-52, 0, 20, 8, -0.05)
    for k in range(5):                                                   # the tail, a fan
        d = math.pi + 0.30 - 0.15 * k
        o = at(-78, 2.0 - 2.6 * (4 - k) + 2.0)
        bar(f, o, o + at(math.cos(d), math.sin(d)) * 28.0, 4.4, 3.4, "tail feather", 5.6)
    # the wings, up: a thick front edge and a row of long feathers hung from it
    for z, arm, n in ((8.0, ((24, 30), (30, 66), (16, 104)), 9), (-8.0, ((30, 32), (50, 62), (54, 96)), 6)):
        chain(f, arm, 5.4, 4.0, "wing", 5.0, step=5.6, z=z)
        (ax, ay), (bx, by), (cx, cy) = arm
        for i in range(n):
            q = (i + 0.6) / n
            x, y = (ax + (bx - ax) * 2 * q, ay + (by - ay) * 2 * q) if q < 0.5 else (bx + (cx - bx) * (2 * q - 1), by + (cy - by) * (2 * q - 1))
            d = math.pi + (0.10 - 0.62 * q)
            L = (34.0 + 12.0 * q) if z > 0 else 22.0
            bar(f, at(x - 4, y, z), at(x - 4 + L * math.cos(d), y + L * math.sin(d), z), 3.4, 2.4, "feather", 6.0)
    chain(f, ((-40, -31, 3), (-58, -37, 3), (-74, -36, 3)), 3.4, 2.8, "leg", 3.4, step=5.0)
    for d in (2.8, 3.14, 3.48):
        bar(f, at(-76, -36, 3), at(-76, -36, 3) + at(math.cos(d), math.sin(d)) * 13.0, 2.4, 2.4, "toe", 4.6)
    del f.plate
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MostlyBreath": (one_way_air, "How a bird breathes: a goose in flight drawn as an outline, with a small lung and bags of air all round it.", "Fresh air going in, and fresh air going out. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
