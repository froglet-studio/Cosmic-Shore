#!/usr/bin/env python3
"""Four marsupials: a kangaroo with a joey looking out, a koala on its tree, a wombat and a numbat."""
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


def room_in_front(seed=0):
    """Four marsupials side on, two over two: a kangaroo with a joey's head looking out of her pouch; a koala holding a trunk; a
    wombat, a square barrel on short legs; and a numbat with a banded back and a tail like a bottle brush."""
    f = Figure()
    # kangaroo
    ox, oy = -54.0, 8.0
    strip(f, ox, oy)
    beast(f, ox, oy, ((-18, 20), (-20, 36), (-10, 52), (0, 64), (5, 78), (8, 88), (16, 91), (27, 84), (28, 79), (17, 77), (15, 62), (16, 46), (14, 30), (2, 18)), "upright body and small head", (15, 84), 3.8, 3.4)
    for x, z in ((7, 2), (15, 6)):
        chain(f, ((ox + x, oy + 89, z), (ox + x - 3, oy + 98, z), (ox + x - 3, oy + 107, z)), 5.6, 3.6, "tall ear", 3.0, step=4.4)
    chain(f, ((ox - 12, oy + 30, 7), (ox + 2, oy + 24, 8), (ox - 8, oy + 10, 8), (ox - 2, oy + 5, 8), (ox + 16, oy + 5, 8)), 10.0, 5.0, "great hind leg", 6.0, step=5.0)
    chain(f, ((ox - 17, oy + 25, 0), (ox - 32, oy + 10, 0), (ox - 48, oy + 6, 0)), 9.0, 4.0, "heavy tail", 6.0, step=5.2)
    chain(f, ((ox + 12, oy + 58, 5), (ox + 22, oy + 50, 7), (ox + 27, oy + 54, 7)), 4.4, 3.0, "small arm", 3.4, step=4.6)
    beast(f, ox + 23, oy + 38, ((-7, -9), (-7, 2), (0, 7), (9, 3), (12, -3), (4, -5), (2, -9)), "joey looking out", (2, 1), 2.8, 2.6, 9.0)
    for x in (-2, 3):
        chain(f, ((ox + 23 + x, oy + 44, 10), (ox + 22 + x, oy + 52, 10)), 3.4, 2.0, "joey's ear", 2.4, step=4.2)
    chain(f, ((ox + 11, oy + 22, 9), (ox + 22, oy + 25, 11), (ox + 30, oy + 33, 9)), 4.0, 4.0, "edge of the pouch", 4.0, step=4.6)
    # koala
    ox, oy = 56.0, 58.0
    chain(f, ((ox + 23, oy - 50, 0), (ox + 21, oy, 0), (ox + 24, oy + 48, 0)), 10.0, 8.0, "gum tree", 8.0, step=6.4)
    chain(f, ((ox + 22, oy + 30, 0), (ox + 38, oy + 42, 0)), 5.0, 3.4, "bough", 4.0, step=5.2)
    beast(f, ox, oy, ((-21, -28), (-24, -10), (-18, 6), (0, 10), (12, 0), (14, -20), (6, -33), (-10, -34)), "round body")
    shape(f, ((-19, -9), (-20, 7), (-10, 17), (8, 17), (17, 7), (16, -9), (6, -16), (-9, -16)), ox - 3, oy + 21, 1.0, "wide face", 7.0, 3.4, holes=((-10, 5, 4.6), (7, 5, 4.6), (-1.5, -3, 7.4)))
    for x in (-13, 4):
        f.plate(at(ox + x, oy + 26, 9), NEAR, UP, (3.4, 4.0, 3.4), "eye")
    f.plate(at(ox - 4.5, oy + 18, 11), NEAR, UP, (6.6, 4.0, 9.6), "big flat nose")
    for x, y in ((-23, 39), (15, 39)):
        orb(f, ox + x, oy + y, 4, 8.0, "round fluffy ear", 4.0)
    for y0, y1 in ((-2, 6), (-24, -28)):
        chain(f, ((ox + 6, oy + y0, 8), (ox + 17, oy + 0.5 * (y0 + y1) + 1, 10), (ox + 28, oy + y1, 8)), 7.0, 5.4, "arm round the tree", 5.0, step=4.8)
    # wombat
    ox, oy = -56.0, -76.0
    strip(f, ox, oy)
    legs(f, ox, oy, (-26, -18, 8, 16), 13, 8.0)
    beast(f, ox, oy, ((-34, 14), (-36, 30), (-28, 42), (-6, 46), (14, 45), (27, 42), (36, 32), (37, 22), (30, 15), (12, 12), (-14, 11)), "barrel of a body and blunt face", (27, 32), 4.4, 3.8)
    chain(f, ((ox + 17, oy + 44, 3), (ox + 18, oy + 52, 3)), 6.0, 4.0, "small round ear", 3.4, step=4.2)
    f.plate(at(ox + 37, oy + 27, 2), NEAR, UP, (5.0, 6.0, 7.0), "broad nose")
    # numbat
    ox, oy = 56.0, -78.0
    strip(f, ox, oy)
    legs(f, ox, oy, (-16, -10, 10, 16), 14, 4.4)
    shape(f, ((8, 14), (6, 31), (18, 32), (20, 22)), ox, oy, 1.0, "shoulders", 0.0, 3.2)
    for i in range(6):
        x = -22 + 5.2 * i
        chain(f, ((ox + x, oy + 31, 0), (ox + x + 1, oy + 22, 3), (ox + x, oy + 14, 0)), 3.0, 3.0, "pale band", 3.0, step=4.6)
    beast(f, ox, oy, ((18, 24), (18, 34), (26, 40), (34, 36), (48, 29), (47, 25), (34, 25), (26, 22)), "pointed face", (28, 32), 3.4, 2.9, 3.0)
    chain(f, ((ox + 24, oy + 38, 4), (ox + 24, oy + 47, 4)), 4.4, 2.6, "ear", 2.8, step=4.2)
    for i in range(13):
        t = i / 12
        x, y = ox - 24 - 28 * t, oy + 25 + 12 * t
        h = 7.0 + 5.0 * math.sin(math.pi * t)
        for v in (-1.0, 1.0):
            chain(f, ((x, y, 0), (x - 5, y + h * v, 0)), 1.6, 1.0, "bristle of the tail", 2.2, step=4.6)
    chain(f, ((ox - 22, oy + 24, 0), (ox - 54, oy + 38, 0)), 4.0, 3.0, "tail", 3.4, step=5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RoomInFront": (room_in_front, "Four marsupials: a kangaroo with a joey looking out, a koala on its tree, a wombat and a numbat.", "One of them forgot the pocket, and does not like it mentioned. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
