#!/usr/bin/env python3
"""An electric ray from above and the fish it stuns, and the stacks of flat cells in its sides very large in a round frame."""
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



def living_battery():
    """How an electric ray stuns a fish: above, the ray seen from over it, a round flat disc of a body with two small eyes, two back fins and a paddle of a tail, and in each half of the disc a kidney-shaped patch packed with small round columns; below, in a round frame, three of those columns very large and side by side, each a tall stack of thin flat cells like coins, and at the right a small fish with bent bolts between it and the ray."""
    f = Figure()
    X, Y = -14, 54
    rim(f, [(X + 40 * math.cos(TAU * q / 22), Y + 36 * math.sin(TAU * q / 22)) for q in range(22)], "disc of the ray", 4.4, 8.0, step=5.2)
    for s in (-1, 1):
        f.plate(at(X + 6 * s, Y + 23, 3), NEAR, UP, (4.0, 4.0, 4.0), "eye")
        K = [(12, 22), (24, 20), (31, 8), (31, -6), (24, -16), (15, -14), (17, 2)]
        rim(f, [(X + s * a, Y + b) for a, b in K], "shock organ", 2.6, 5.0, step=4.4)
        for a, b in ((20, 14), (26, 9), (22, 5), (27, 0), (22, -4), (25, -10), (19, -10)):
            f.plate(at(X + s * a, Y + b, 2), NEAR, UP, (3.6, 4.0, 3.6), "column")
    chain(f, ((X, Y + 12, 2), (X, Y - 30, 2)), 3.0, 3.0, "back", 4.0, step=5.0)
    # the tail lies to the left so the frame below stays clear
    chain(f, ((X - 34, Y - 20, 0), (X - 48, Y - 30, 0), (X - 58, Y - 42, 0)), 8.0, 5.0, "tail", 6.0, step=4.8)
    rim(f, [(X - 58, Y - 42), (X - 74, Y - 44), (X - 78, Y - 58), (X - 64, Y - 60)], "tail paddle", 3.4, 5.0, step=4.6)
    # the fish it stuns
    F = [(-16, 0), (-8, 6), (4, 6), (11, 1.5), (18, 8), (18, -8), (11, -1.5), (4, -6), (-8, -6)]
    rim(f, [(76 + a, 58 + b) for a, b in F], "fish", 3.0, 5.0, step=4.2)
    f.plate(at(68, 60, 2), NEAR, UP, (2.8, 3.0, 2.8), "eye")
    for dy in (-12, 12):
        chain(f, ((32, 58 + dy, 0), (39, 62 + dy, 0), (39, 55 + dy, 0), (46, 60 + dy, 0), (46, 53 + dy, 0), (54, 57 + dy, 0)), 2.4, 2.4, "bolt", 3.4, step=3.8)
    # columns
    cx, cy = 14, -48
    ringof(f, cx, cy, 52, "round frame")
    chain(f, ((X + 26, Y - 18, 5), (cx + 30, cy + 46, 5)), 1.6, 1.6, "line of the closer look", 2.0, step=5.0)
    chain(f, ((X + 18, Y - 18, 5), (cx - 32, cy + 44, 5)), 1.6, 1.6, "line of the closer look", 2.0, step=5.0)
    for k in (-1, 0, 1):
        n = 13 if k == 0 else 10
        for i in range(n):
            y = cy + (i - (n - 1) / 2) * 6.0
            f.plate(at(cx + 27 * k, y, 0), UP, RIGHT, (12.0, 3.4, 20.0), "flat cell in the stack")
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LivingBattery": (living_battery, "An electric ray from above and the fish it stuns, and the stacks of flat cells in its sides very large in a round frame.", "Each cell gives almost nothing. It has half a million. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
