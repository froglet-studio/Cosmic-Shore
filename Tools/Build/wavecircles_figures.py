#!/usr/bin/env python3
"""What the water does under a wave: every drop goes round in a circle, big at the top and smaller the deeper it is."""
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

def goes_nowhere_all_day():
    """What the water does under a wave: three waves of the sea along the top; under each place a round track with one drop on it and an arrow along it, big circles at the surface and smaller and smaller ones below,
    in columns, till deep down they do not move at all; a gull sits on the water, going round and round and never along; the sea bed is far below."""
    f = Figure()
    X = 86.0
    lam = 58.0
    A = 9.0
    n = 38
    for i in range(n + 1):
        x = -X + 2 * X * i / n
        y = 52 + A * math.cos(TAU * x / lam)
        d = math.atan(-A * TAU / lam * math.sin(TAU * x / lam))
        f.plate(at(x, y), NEAR, RIGHT * math.cos(d) + UP * math.sin(d), (6.0, 14.0, 5.6), "surface of the sea")
    for c in range(7):
        x = -75 + 25.0 * c
        ph = math.pi / 2 - TAU * x / lam
        for y, r in ((27, 9.6), (2, 7.2), (-18, 4.6), (-33, 0.0)):
            if r == 0:
                f.plate(at(x, y), NEAR, UP, (4.0, 4.0, 4.0), "drop that stays")
                continue
            m = max(8, round(TAU * r / 4.6))
            for i in range(m):
                q = TAU * i / m
                if i % 4 == 3 and r > 5:
                    continue
                f.plate(at(x + r * math.cos(q), y + r * math.sin(q)), NEAR, UP * math.cos(q) - RIGHT * math.sin(q), (2.0, 3.0, TAU * r / m * 0.8), "round track")
            f.plate(at(x + r * math.cos(ph), y + r * math.sin(ph), 2), NEAR, W.unit(UP + RIGHT), (5.4 * (0.6 + r / 26), 5.0, 5.4 * (0.6 + r / 26)), "drop of water")
    for i in range(24):
        x = -X + 2 * X * i / 23
        f.plate(at(x, -52 + 2.4 * math.sin(i * 1.3)), NEAR, RIGHT, (6.0, 14.0, 7.6), "sea bed")
    # gull sitting on the crest in the middle
    gx, gy = 0.0, 68.0
    shape(f, [(-17, 6), (-26, 12), (-14, 11), (-2, 12), (6, 14), (9, 23), (15, 25), (19, 21), (18, 15), (15, 5), (8, -2), (-6, -4), (-14, 0)], gx, gy, 1.0, "gull", 4.0, 3.4, holes=((14, 20, 2.0),))
    chain(f, ((gx + 19, gy + 20, 0), (gx + 27, gy + 18, 0)), 3.4, 2.0, "bill", 3.4, step=4.0)
    arrow(f, (40, 84, 0), (78, 84, 0), 4.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GoesNowhereAllDay": (goes_nowhere_all_day, "What the water does under a wave: every drop goes round in a circle, big at the top and smaller the deeper it is.", "The wave gets to the beach. The water never does. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
