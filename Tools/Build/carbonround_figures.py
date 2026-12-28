#!/usr/bin/env python3
"""How carbon goes round: from the air into a tree, into a cow, back with her breath, down into coal and out of a volcano."""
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

def always_the_same_breath():
    """How carbon goes round: a cloud of small three-ball molecules in the air at the top; an arrow down into a leafy tree at the left; an arrow from the tree to a cow grazing in the middle and up from her breath back to the air;
    dead leaves going down into the ground, where a layer of black coal lies; and at the right a volcano breathing it out again."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * -36, *a, **k)
    strip(f, 6, -34, "ground", 150.0)
    # molecules
    for x, y, a in ((-20, 74, 10), (16, 82, -14), (48, 72, 20)):
        u = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
        c = at(x, y)
        orb(f, x, y, 0, 5.6, "carbon in the air", 3.4)
        for s in (-1, 1):
            p = c + u * s * 13
            orb(f, float(p @ RIGHT), float(p @ UP), 0, 4.6, "oxygen in the air", 3.2)
    # tree
    chain(f, ((-68, -31, 0), (-67, -10, 0), (-68, 8, 0)), 10.0, 7.0, "trunk", 9.0, step=5.6)
    for x, y, r in ((-68, 26, 15), (-83, 14, 10), (-53, 14, 10)):
        orb(f, x, y, 0, r, "crown of leaves", 4.4)
    # cow
    ox, oy = 4.0, -8.0
    beast(f, ox, oy, ((-28, -8), (-29, 10), (-20, 14), (10, 14), (18, 12), (27, 8), (34, -2), (38, -12), (31, -16), (24, -7), (18, -8), (12, -11), (-14, -12)), "cow", None, 2.0, 3.6, 5.0)
    for x, z in ((-23, 5), (-15, -5), (9, 5), (16, -5)):
        chain(f, ((ox + x, oy - 12, z), (ox + x, oy - 23, z)), 4.6, 4.0, "leg", 4.6, step=4.6)
    chain(f, ((ox - 30, oy + 9, 0), (ox - 35, oy - 2, 0), (ox - 34, oy - 12, 0)), 2.6, 3.4, "tail", 2.6, step=4.8)
    for s in (0, 1):
        chain(f, ((ox + 22 + 5 * s, oy + 12, 3 - 6 * s), (ox + 24 + 6 * s, oy + 19, 3 - 6 * s)), 3.4, 2.0, "horn", 3.0, step=4.0)
    f.plate(at(ox - 4, oy - 15, 0), NEAR, UP, (8.0, 6.0, 5.0), "udder")
    # volcano
    for j in range(9):
        y = -28 + 6.4 * j
        w = 8 + (24 - y) * 0.42
        n = max(2, round(2 * w / 6.6))
        for i in range(n):
            f.plate(at(76 - w + 2 * w * (i + 0.5) / n, y, 4 * math.sin(i + 2 * j)), NEAR, UP, (2 * w / n * 0.92, 8.0, 5.9), "volcano")
    for x, y, r in ((78, 34, 5), (72, 47, 7)):
        orb(f, x, y, 0, r, "smoke", 3.0)
    # coal below
    for j in range(2):
        for i in range(22):
            f.plate(at(-74 + 7 * i + 3.4 * j, -68 - 6.4 * j, 4 * math.sin(2.1 * i + j)), NEAR, W.unit(RIGHT + UP * 0.2 * math.sin(3 * i)), (5.6, 12.0, 6.2), "coal")
    def go(P, w=4.0):
        chain(f, [(x, y, 6) for x, y in P[:-1]], w, w, "arrow", 3.0, step=5.6)
        (x0, y0), (x1, y1) = P[-2:]
        arrow(f, (x0, y0, 6), (x1, y1, 6), w)
    go(((-36, 78), (-56, 72), (-68, 62), (-70, 48)))
    go(((-52, -4), (-42, 4), (-33, 1)))
    go(((44, -12), (52, 4), (50, 26), (42, 56)))
    go(((-52, -40), (-48, -48), (-44, -60)))
    lit(f, clear=11.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AlwaysTheSameBreath": (always_the_same_breath, "How carbon goes round: from the air into a tree, into a cow, back with her breath, down into coal and out of a volcano.", "The one you just breathed out has been a tree twice. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
