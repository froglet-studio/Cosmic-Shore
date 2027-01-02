#!/usr/bin/env python3
"""A mountain goat on a ledge, and its hoof from below: two toes that spread, hard rims, soft pads."""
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


def rubber_soles():
    """Why a mountain goat does not fall: at the left the goat side on, facing right, on a ledge hardly longer than itself on a steep cliff, shaggy coat hanging in a skirt over its legs, a beard and two short black horns; at the lower right its hoof very large from below, two long toes spread apart in a V, each with a hard thin rim and a soft bulging pad inside, and two small dew claws behind."""
    f = Figure()
    # the cliff
    cliff = [(-100, 96), (-86, 92), (-80, 60), (-84, 34), (-76, 8), (-18, 6), (-16, -6), (-34, -14), (-38, -44), (-30, -70), (-36, -92), (-100, -92)]
    shape(f, cliff, 0, 0, 1.0, "cliff", 4.0, 6.4)
    ox, oy = -44.0, 8.0
    G = [(-26, 22), (-31, 36), (-27, 48), (-14, 53), (4, 56), (14, 60), (20, 70), (30, 74), (38, 68), (47, 58), (46, 52), (38, 51), (31, 52), (27, 40), (22, 26), (10, 19), (-8, 18)]
    beast(f, ox, oy, G, "goat", (33, 65), 3.0, 3.4, 1.0)
    for z, x in ((4, 24), (-4, 28)):
        chain(f, ((ox + x, oy + 72, z), (ox + x - 2, oy + 83, z), (ox + x - 8, oy + 91, z)), 3.6, 2.0, "horn", 3.4, step=3.8)
    chain(f, ((ox + 24, oy + 71, 5), (ox + 15, oy + 74, 7)), 4.0, 2.6, "ear", 3.0, step=3.6)
    for i in range(3):
        f.plate(at(ox + 34 + 3 * i, oy + 45 - 2 * (i % 2)), NEAR, UP, (2.6, 3.0, 9.0), "beard")
    for i in range(11):
        f.plate(at(ox - 26 + 4.7 * i, oy + 15 - 1.6 * (i % 2), 4), NEAR, UP, (4.0, 3.0, 9.0), "shaggy skirt")
    for x, z in ((-22, -5), (-14, 5), (12, 5), (19, -5)):
        chain(f, ((ox + x, oy + 12, z), (ox + x, oy + 1, z)), 6.0, 5.0, "leg", 5.0, step=4.4)
    chain(f, ((ox - 28, oy + 44, 0), (ox - 35, oy + 48, 0)), 4.4, 3.0, "short tail", 3.4, step=3.6)
    # the hoof from below
    cx, cy = 50.0, -30.0
    for s in (-1, 1):
        T = [(3, -34), (4, -8), (6, 16), (12, 40), (20, 50), (29, 47), (35, 34), (37, 10), (34, -14), (26, -32), (14, -38)]
        rim(f, [(cx + s * x, cy + y) for x, y in T], "hard rim of the hoof", 4.0, 9.0, step=4.8)
        for i in range(-10, 12):
            for j in range(0, 9):
                x, y = 4.0 * j + 2, 4.0 * i
                w = min(math.dist((x, y), q) for q in [(a[0] + (b[0] - a[0]) * e / 6, a[1] + (b[1] - a[1]) * e / 6) for a, b in zip(T, T[1:] + T[:1]) for e in range(6)])
                inside = sum(((a[1] > y) != (b[1] > y)) and x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(T, T[1:] + T[:1])) % 2
                if inside and w > 5.6:
                    f.plate(at(cx + s * x, cy + y, min(6.0, w - 4.0)), NEAR, UP, (3.7, 4.0, 3.7), "soft pad")
        shape(f, [(s * (15 + 7 * math.cos(TAU * i / 9)), -50 + 7 * math.sin(TAU * i / 9)) for i in range(9)], cx, cy, 1.0, "dew claw", 3.0, 3.4)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RubberSoles": (rubber_soles, "A mountain goat on a ledge, and its hoof from below: two toes that spread, hard rims, soft pads.", "The view is lovely, and it has never once looked. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
