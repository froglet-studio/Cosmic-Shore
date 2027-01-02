#!/usr/bin/env python3
"""A wolf and a bison in the snow: as long as the bison stands and looks, the wolf waits."""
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


def stand_your_ground():
    """A wolf and a bison in the snow, side on: at the left a great bull bison facing right, high hump, low head with short horns turned up and a beard, standing square with snow over its hooves; at the right one wolf crouched low facing it, ears back, its tail low; deep snow under them both and snow falling."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * -12.0 + UP * 14.0, *a, **k)
    top = -58.0
    for i in range(33):
        x = -88 + 5.9 * i
        for j in range(3):
            f.plate(at(x, top - 3 - 5.8 * j + 2.0 * math.sin(i * 0.35)), NEAR, UP, (5.5, 16.0, 5.4), "snow")
    ox, oy, s = -46.0, top, 0.78
    B = [(-46, 44), (-50, 58), (-45, 70), (-28, 78), (-10, 92), (4, 104), (18, 106), (28, 98), (33, 86), (40, 82), (50, 78), (58, 68), (65, 54), (69, 42), (66, 31), (55, 28), (45, 31), (34, 27), (22, 29), (8, 30), (-12, 35), (-32, 38)]
    beast(f, ox, oy, [(x * s, y * s) for x, y in B], "bison", (50 * s, 58 * s), 4.0, 3.8, 1.0)
    leaf = f.plate
    f.plate = lambda c, *a, **k: leaf(at(ox, oy) + (c - at(ox, oy)) * s, *a, **k)
    for x, y, z, u in ((40, 74, 9, 0), (52, 74, -5, 4)):
        chain(f, ((ox + x, oy + y, z), (ox + x + 8, oy + y + 4, z + 3), (ox + x + 10, oy + y + 14, z + 2)), 6.0, 2.4, "horn", 5.0, step=4.0)
    for x, z, h in ((-40, 6, 40), (-28, -6, 38), (10, -6, 34), (22, 6, 34)):
        chain(f, ((ox + x, oy + h, z), (ox + x - 2, oy + h * 0.5, z), (ox + x, oy + 4, z)), 11.0 if x < 0 else 9.0, 6.0, "leg of the bison", 7.0, step=5.0)
    chain(f, ((ox - 48, oy + 66, 0), (ox - 57, oy + 58, 0), (ox - 56, oy + 40, 0)), 3.4, 3.0, "tail", 3.4, step=5.0)
    f.plate(at(ox - 56, oy + 34), NEAR, UP, (6.0, 4.0, 9.0), "tuft of the tail")
    for i in range(5):
        f.plate(at(ox + 27 + 5 * i, oy + 21 - 1.5 * (2 - abs(i - 2)), 3), NEAR, UP, (4.0, 3.0, 11.0 + 2 * (2 - abs(i - 2))), "shaggy front")

    f.plate = leaf

    def wolf(x0, y0, k, flip):
        W1 = [(46, 34), (44, 41), (34, 47), (30, 58), (22, 49), (12, 43), (-8, 41), (-30, 42), (-38, 36), (-38, 26), (-28, 24), (-10, 22), (8, 20), (20, 24), (28, 29), (38, 29)]
        beast(f, x0, y0, [(flip * x * k, y * k) for x, y in W1], "wolf", (flip * 32 * k, 40 * k), 2.8, 3.0, 1.0)
        chain(f, ((x0 + flip * 30 * k, y0 + 27 * k, 0), (x0 + flip * 42 * k, y0 + 23 * k, 0)), 3.6, 2.6, "lower jaw", 3.4, step=3.6)
        for x, z, u in ((-33, 5, -5), (-25, -5, 4), (12, -5, 9), (19, 5, 3)):
            chain(f, ((x0 + flip * x * k, y0 + 25 * k, z), (x0 + flip * (x + u) * k, y0 + 13 * k, z), (x0 + flip * (x + u + 2) * k, y0 + 1, z)), 5.0 * k + 1, 3.4, "leg of the wolf", 4.0, step=4.0)
        chain(f, ((x0 - flip * 37 * k, y0 + 36 * k, 0), (x0 - flip * 50 * k, y0 + 27 * k, 0), (x0 - flip * 58 * k, y0 + 20 * k, 0)), 5.0, 6.4, "brush", 4.4, step=4.4)
    wolf(62, top, 0.92, -1)
    for i in range(40):
        x, y = -88 + (i * 61.8 + 23 * math.sin(i * 2.3)) % 188, (i * 37.0 + 19 * math.sin(i * 1.7)) % 104
        if (-108 < x < 8 and y < 48) or y < 6 or (x > 20 and y < 12) or abs(x - 12) + abs(y + 14) < 24:
            continue
        f.plate(at(x, y, 6 - 12 * (i % 2)), NEAR, W.unit(UP + RIGHT), (4.2, 2.4, 4.2), "falling snow")
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StandYourGround": (stand_your_ground, "A wolf and a bison in the snow: as long as the bison stands and looks, the wolf waits.", "Whoever runs first loses. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
