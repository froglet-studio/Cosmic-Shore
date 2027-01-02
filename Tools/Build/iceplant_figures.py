#!/usr/bin/env python3
"""An ice plant in flower, and the skin of its leaf very large: clear round bladders full of water on small brick cells."""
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




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")


def ringof(f, cx, cy, R, part, w=4.4, th=12.0, step=6.2):
    n = round(TAU * R / step)
    for i in range(n):
        a = TAU * i / n
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(cx, cy) + d * R, NEAR, np.cross(d, NEAR), (w, th, TAU * R / n * 0.93), part)



def glitters_with_water():
    """Why the ice plant glitters: above, the plant whole, a daisy flower of many thin petals over four fat leaves lying on the ground, every leaf studded with drops; below, in a round frame, the skin of one leaf very large and cut across: a row of great clear round bladders swollen with water standing on a wall of small brick cells."""
    f = Figure()
    for k in range(18):
        a = TAU * k / 18
        chain(f, ((13 * math.cos(a), 88 + 13 * math.sin(a), 0), (31 * math.cos(a), 88 + 31 * math.sin(a), 0)), 3.4, 3.4, "petal", 4.0, step=5.6)
    for r, k in ((9.5, 9), (4.0, 4)):
        for i in range(k):
            a = TAU * i / k
            f.plate(at(r * math.cos(a), 88 + r * math.sin(a), 0), NEAR, UP, (4.4, 7.0, 4.4), "heart of the flower")
    chain(f, ((0, 55, 0), (0, 44, 0), (0, 32, 0)), 5.4, 5.8, "stem", 6.0, step=5.4)
    for s in (-1, 1):
        for pts in ([(4, 32), (20, 46), (40, 52), (58, 46), (62, 38), (44, 34), (24, 30)], [(6, 26), (28, 28), (52, 28), (72, 22), (70, 14), (48, 14), (24, 16)]):
            rim(f, [(s * x, y) for x, y in pts], "fat leaf", 3.8, 8.0, step=5.2)
            mx = [(pts[1][0] + pts[6][0]) / 2, (pts[2][0] + pts[5][0]) / 2, (pts[3][0] + pts[4][0]) / 2 - 2]
            my = [(pts[1][1] + pts[6][1]) / 2, (pts[2][1] + pts[5][1]) / 2, (pts[3][1] + pts[4][1]) / 2]
            for x, y in zip(mx, my):
                f.plate(at(s * x, y, 1), NEAR, W.unit(RIGHT + UP), (4.6, 7.0, 4.6), "drop")
    cx, cy, R = 0, -66, 55
    ringof(f, cx, cy, R, "round frame", 4.4, 12.0, 6.2)
    chain(f, ((-52, 9, 0), (-47, -31, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    chain(f, ((52, 9, 0), (47, -31, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    for x, r in ((-31, 12.5), (0, 16.0), (31, 12.5)):
        ringof(f, x, -71 + r, r, "water bladder", 3.6, 9.0, 4.8)
        chain(f, ((x - r * 0.45, -71 + r * 1.1, 1), (x - r * 0.18, -71 + r * 1.5, 1)), 2.6, 2.2, "glint", 3.0, step=3.6)
    for j in range(4):
        y = -76.5 - 8.0 * j
        w = math.sqrt(max(0.0, 49 ** 2 - (y - cy) ** 2)) - 3
        n = int(2 * w / 11.5)
        for i in range(n + 1):
            x = -n * 11.5 / 2 + 11.5 * i + (0 if j % 2 else 2.8)
            if abs(x) < w - 2:
                f.plate(at(x, y, 0), NEAR, RIGHT, (6.2, 9.0, 9.8), "brick cell")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GlittersWithWater": (glitters_with_water, "An ice plant in flower, and the skin of its leaf very large: clear round bladders full of water on small brick cells.", "Dressed in what it means to drink. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
