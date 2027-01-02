#!/usr/bin/env python3
"""How a dolphin sleeps: one half of its brain rests while the other keeps an eye open and remembers to breathe."""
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


def half_of_it_is_awake():
    """How a dolphin sleeps, in two pictures: above, a dolphin side on, facing right, floating just under the top of the sea with its back fin out of it, one eye wide open; below, its brain very large, seen from above, drawn as two halves side by side with a gap between them, the left one filled with folds and rays of small tiles going out from it, awake, the right one only an empty edge, asleep; two thin lines join the head to the brain."""
    f = Figure()
    for i in range(34):
        x = -99 + 6.0 * i
        if -26 < x < -2:
            continue
        f.plate(at(x, 72 + 1.8 * math.sin(i * 0.9)), NEAR, RIGHT, (4.2, 15.0, 5.8), "top of the sea")
    B = [(92, 38), (92, 43), (80, 45), (70, 47), (64, 55), (50, 62), (28, 66), (4, 68), (-10, 76), (-24, 86), (-22, 74), (-24, 66), (-44, 58), (-64, 49), (-78, 45), (-94, 56), (-90, 42), (-96, 28), (-78, 38), (-60, 38), (-34, 35), (-6, 33), (20, 32), (44, 33), (62, 35), (74, 38)]
    beast(f, 0, 0, B, "dolphin", (56, 49), 4.4, 3.8, 1.0)
    chain(f, ((26, 36, 7), (18, 26, 8), (6, 20, 8)), 11.0, 5.0, "flipper", 4.0, step=4.6)
    cx, cy = 4.0, -46.0

    def half(s):
        return [(cx + s * x, cy + y) for x, y in ((4, 34), (14, 39), (28, 37), (39, 28), (45, 13), (45, -5), (39, -21), (27, -32), (14, -35), (4, -30))]
    for s in (-1, 1):
        rim(f, half(s), "edge of the half awake" if s < 0 else "edge of the half asleep", 4.8, 8.0, step=5.2)
    for k in range(5):
        y = 25 - 12.6 * k
        w = [26, 33, 34, 31, 21][k]
        P = [(cx - 9 - (w - 2) * i / 14, cy + y + 2.6 * math.sin(TAU * i / 7 + k), 2) for i in range(15)]
        chain(f, P, 6.6, 6.6, "fold of the half awake", 7.0, step=4.0)
    for i in range(9):
        a = math.radians(108 + 18 * i)
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        p = at(cx - 24 + 29 * math.cos(a), cy + 2 + 42 * math.sin(a))
        f.plate(p + d * 7, NEAR, d, (3.4, 3.6, 10.0), "ray")
    chain(f, ((cx - 4, cy - 34, 0), (cx, cy - 50, 0)), 7.0, 5.0, "stalk of the brain", 7.0, step=4.6)
    chain(f, ((cx + 4, cy - 34, 0), (cx, cy - 50, 0)), 7.0, 5.0, "stalk of the brain", 7.0, step=4.6)
    for a, b in (((52, 30), (cx + 44, cy + 32)), ((40, 28), (cx + 12, cy + 46))):
        chain(f, ((*a, 0), (*b, 0)), 1.7, 1.7, "line to the large one", 2.2, step=6.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HalfOfItIsAwake": (half_of_it_is_awake, "How a dolphin sleeps: one half of its brain rests while the other keeps an eye open and remembers to breathe.", "Ask the left half. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
