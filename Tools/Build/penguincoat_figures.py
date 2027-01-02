#!/usr/bin/env python3
"""A penguin on the ice and a piece of its side cut through very large: stiff feathers like roof tiles, soft down, skin and a bank of fat."""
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



def four_coats_deep():
    """How a penguin keeps warm, in two parts: at the left the penguin upright, side on, facing right, a stout body, a small head with a short bill, a flipper hanging down, feet on the ice; at the right, in a round frame, a piece of its side cut through, very large, layer behind layer from the outside in: stiff short feathers that overlap like roof tiles, then a tangle of soft down with still air in it, then a thin line of skin, and then a thick bank of fat in plump round lumps; two thin lines lead from its breast to the frame."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * -2, *a, **k)
    ox, oy = -58, 0
    P = [(-4, 74), (8, 77), (18, 71), (22, 65), (36, 60), (22, 57), (19, 46), (25, 28), (29, 4), (28, -22), (20, -46), (10, -58), (-10, -58), (-26, -66), (-21, -48), (-25, -20), (-23, 8), (-15, 34), (-12, 54), (-10, 66)]
    rim(f, [(ox + x, oy + y) for x, y in P], "penguin", 5.4, 12.0, step=5.6)
    f.plate(at(ox + 9, oy + 65, 0), NEAR, UP, (4.4, 6.0, 4.4), "eye")
    rim(f, [(ox + x, oy + y) for x, y in ((-2, 32), (7, 26), (8, 2), (2, -26), (-4, -30), (-7, -6), (-7, 20))], "flipper", 4.0, 7.0, z=3, step=5.0)
    for x in (-6, 10):
        chain(f, ((ox + x, oy - 63, 0), (ox + x + 9, oy - 67, 0), (ox + x + 18, oy - 68, 0)), 5.0, 4.0, "foot", 8.0, step=4.8)
    chain(f, ((ox - 36, oy - 74, 0), (ox + 46, oy - 74, 0)), 5.0, 5.0, "ice", 13.0, step=5.6)
    cx, cy, R = 46, 4, 54
    ringof(f, cx, cy, R, "round frame", 4.6, 12.0, 6.2)
    chain(f, ((ox + 31, oy + 16, 3), (cx - 36, cy + 46, 3)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    chain(f, ((ox + 33, oy - 6, 3), (cx - 46, cy - 34, 3)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    inside = lambda x, y, m: math.hypot(x - cx, y - cy) < R - m
    # outside is up: roof-tile feathers
    for r in range(2):
        for i in range(11):
            x = cx - 46 + 9.4 * i + 4.7 * r
            y = cy + 30 - 9.0 * r
            if inside(x, y, 9):
                f.plate(at(x, y, 3 - 3 * r), NEAR, W.unit(RIGHT + UP * 0.42), (4.6, 10.0, 14.0), "stiff feather")
    # down
    for i in range(12):
        x = cx - 44 + 8 * i
        for q in range(2):
            y = cy + 9 - 9 * q
            if inside(x, y, 8):
                f.plate(at(x + 3 * q, y, 0), NEAR, W.unit(UP + RIGHT * (0.9 * (-1) ** (i + q))), (1.8, 4.0, 9.6), "soft down")
    # skin
    chain(f, [(cx + x, cy - 9.5, 0) for x in range(-47, 50, 6)], 3.4, 3.4, "skin", 11.0, step=5.4)
    for r in range(3):
        for i in range(-4, 5):
            x = cx + 12.4 * i + 6.2 * (r % 2)
            y = cy - 19 - 11.4 * r
            if inside(x, y, 9.5):
                ringof(f, x, y, 4.4, "fat", 3.6, 9.0, 3.8)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourCoatsDeep": (four_coats_deep, "A penguin on the ice and a piece of its side cut through very large: stiff feathers like roof tiles, soft down, skin and a bank of fat.", "The sea never touches it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
