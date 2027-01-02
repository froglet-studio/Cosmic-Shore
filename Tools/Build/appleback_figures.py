#!/usr/bin/env python3
"""How a fallen apple goes back into the ground: whole, spotted with mould, sunken under toadstools, and a seedling in its place."""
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

def back_to_the_start():
    """How a fallen apple goes back into the ground, in four pictures, two over two, each on its own strip of soil: a whole apple with its stalk and leaf; the apple with round patches of mould on it and a fly above; the apple
    sunken and wrinkled, small toadstools standing on it and a worm half out of it; and a seedling with two leaves standing in what is left, its root going down."""
    f = Figure()
    base = f.plate
    lift = [0.0]
    f.plate = lambda c, *a, **k: base(c + UP * lift[0], *a, **k)
    xs = (-48.0, 48.0, -48.0, 48.0)
    for up in (42.0, -48.0):
        lift[0] = up
        for x0 in (-48, 48):
            for i in range(13):
                f.plate(at(x0 - 36 + 6.0 * i, -27 + 0.8 * math.sin(i)), NEAR, RIGHT, (6.0, 14.0, 5.6), "soil")
    lift[0] = 42.0
    A = [(0, 17), (5, 21), (13, 22), (20, 17), (23, 8), (22, -4), (17, -15), (9, -21), (3, -20), (0, -18), (-3, -20), (-9, -21), (-17, -15), (-22, -4), (-23, 8), (-20, 17), (-13, 22), (-5, 21)]
    y0 = -2.0
    def stalk(x, y, leaf=True):
        chain(f, ((x, y + 15, 2), (x + 1, y + 23, 2), (x + 4, y + 31, 2)), 3.6, 3.0, "stalk", 3.4, step=4.4)
        if leaf:
            beast(f, x + 14, y + 29, [(-10, -3), (-4, 4), (4, 6), (12, 3), (6, -2), (-3, -4)], "leaf", None, 2.0, 3.2, 1.5)
    x = xs[0]
    shape(f, A, x, y0, 1.0, "apple", 5.0, 3.8)
    rim(f, [(a + x, b + y0) for a, b in A], "edge of the apple", 3.6, 8.0, step=4.8)
    stalk(x, y0)
    x = xs[1]
    spots = ((-9, 6, 5.4), (9, -3, 6.4), (-6, -11, 3.8))
    shape(f, A, x, y0, 1.0, "apple", 1.0, 3.4, holes=spots)
    rim(f, [(a + x, b + y0) for a, b in A], "edge of the apple", 3.6, 8.0, step=4.8)
    stalk(x, y0, False)
    for sx, sy, r in spots:
        for k in range(6):
            a = TAU * k / 6
            f.plate(at(x + sx + 0.45 * r * math.cos(a), y0 + sy + 0.45 * r * math.sin(a), 3), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (1.4, 3.0, 2.6), "fur of mould")
    fx, fy = x + 20, y0 + 36
    beast(f, fx, fy, [(-8, 0), (-4, 4), (4, 4), (9, 1), (4, -3), (-4, -3)], "fly", None, 2.0, 3.0, 1.5)
    for s in (0, 1):
        f.plate(at(fx - 4 - 2 * s, fy + 8 + s), NEAR, W.unit(UP + RIGHT * (-0.9 + 0.7 * s)), (3.6, 2.4, 10.0), "wing of the fly")
    for k in range(3):
        f.plate(at(fx - 3 + 3 * k, fy - 6), NEAR, W.unit(UP + RIGHT * 0.3 * (k - 1)), (1.4, 2.0, 5.0), "leg of the fly")
    lift[0] = -48.0
    x = xs[2]
    B = [(-3, 2), (4, 6), (13, 5), (21, -1), (24, -10), (19, -18), (6, -21), (-8, -21), (-20, -18), (-24, -9), (-19, 0), (-10, 5)]
    shape(f, B, x, y0, 1.0, "sunken apple", 4.0, 3.8)
    rim(f, [(a + x, b + y0) for a, b in B], "edge of the apple", 3.6, 8.0, step=4.8)
    for sx, h in ((-14, 13), (-4, 20), (6, 12)):
        chain(f, ((x + sx, y0 + 5, 3), (x + sx, y0 + 5 + h, 3)), 2.4, 2.4, "stem of a toadstool", 2.6, step=4.0)
        for k in range(5):
            a = math.pi * (k + 0.5) / 5
            f.plate(at(x + sx + 5.4 * math.cos(a), y0 + 6 + h + 4 * math.sin(a), 3), NEAR, UP * math.cos(a) - RIGHT * math.sin(a), (3.2, 6.0, 4.0), "cap")
    chain(f, ((x + 17, y0 - 3, 4), (x + 24, y0 + 4, 4), (x + 30, y0 + 2, 4), (x + 33, y0 + 9, 4)), 4.0, 3.0, "worm", 4.0, step=3.6)
    x = xs[3]
    for k in range(9):
        a = math.pi * (0.08 + 0.84 * k / 8)
        if k in (3, 4, 5):
            continue
        f.plate(at(x + 21 * math.cos(a), y0 - 21 + 9 * math.sin(a), 2), NEAR, UP * math.cos(a) - RIGHT * math.sin(a), (3.0, 6.0, 5.0), "what is left of it")
    chain(f, ((x, -26, 0), (x + 1, -4, 0), (x, 18, 0)), 3.8, 3.2, "stem of the seedling", 3.6, step=4.8)
    for s in (-1, 1):
        beast(f, x + s * 13, 24, [(-s * 13, -7), (-s * 5, 3), (s * 5, 7), (s * 14, 5), (s * 9, -3), (-s * 2, -7)], "leaf of the seedling", None, 2.2, 3.4, 1.5)
        chain(f, ((x, -36, 2), (x + 7 * s, -44, 2), (x + 11 * s, -52, 2)), 2.4, 1.6, "side root", 2.6, step=4.4)
    chain(f, ((x, -30, 2), (x - 1, -44, 2), (x + 1, -58, 2)), 3.4, 2.0, "root", 3.0, step=4.6)
    lift[0] = 0.0
    lit(f, clear=9.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BackToTheStart": (back_to_the_start, "How a fallen apple goes back into the ground: whole, spotted with mould, sunken under toadstools, and a seedling in its place.", "Everybody had some, and there is still one left. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
