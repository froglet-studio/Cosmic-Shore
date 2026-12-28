#!/usr/bin/env python3
"""Four birds of prey by their heads: a bald eagle, a falcon, a vulture and a harpy eagle."""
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

def four_ways_to_frown():
    """Four birds of prey by their heads, side on, two over two: a bald eagle with a heavy brow and a great hook; a falcon with a dark
    stripe under its eye and a short beak; a vulture with a bare wrinkled neck in a ruff; and a harpy eagle with a double crest standing up."""
    f = Figure()
    def beak(ox, oy, k, deep=6.0):
        beast(f, ox, oy, [(k * x, k * y) for x, y in ((0, 9), (10, 10), (20, 5), (24, -4), (22, -15), (17, -6), (8, -7), (0, -8))], "hooked beak", None, 4.4, 3.2, deep)
    # bald eagle
    ox, oy = -58.0, 52.0
    beast(f, ox, oy, ((-20, -32), (-24, -8), (-22, 14), (-12, 27), (4, 30), (16, 25), (22, 16), (22, -3), (14, -10), (12, -20), (18, -33)), "white head and neck", (8, 11), 5.4)
    chain(f, ((ox - 2, oy + 20, 7), (ox + 9, oy + 19, 8), (ox + 20, oy + 14, 7)), 5.0, 5.0, "heavy brow", 5.0, step=4.8)
    beak(ox + 24, oy + 6, 1.15)
    # falcon
    ox, oy = 50.0, 52.0
    beast(f, ox, oy, ((-22, -30), (-25, -6), (-20, 14), (-8, 24), (6, 24), (17, 15), (20, 3), (14, -8), (14, -20), (20, -31)), "round head", (5, 8), 6.0)
    for k in range(12):
        q = TAU * k / 12
        f.plate(at(ox + 5 + 8 * math.cos(q), oy + 8 + 8 * math.sin(q), 6), NEAR, UP * math.cos(q) - RIGHT * math.sin(q), (2.2, 3.0, 3.8), "ring round the eye")
    beast(f, ox + 21, oy + 5, [(0.7 * x, 0.8 * y) for x, y in ((0, 9), (8, 9), (17, 3), (19, -5), (17, -14), (12, -7), (0, -8))], "short beak", None, 4.4, 3.0, 5.0)
    shape(f, ((-3, 0), (4, 1), (8, -7), (6, -19), (0, -21), (-2, -10)), ox + 4, oy - 1, 1.0, "dark moustache", 9.0, 3.2)
    # vulture
    ox, oy = -58.0, -50.0
    beast(f, ox, oy, ((-12, 14), (-10, 26), (2, 32), (14, 29), (20, 21), (18, 13), (8, 9)), "bald head", (9, 21), 3.6, 3.2)
    chain(f, ((ox - 4, oy + 12, 0), (ox - 13, oy - 2, 0), (ox - 12, oy - 18, 0), (ox - 4, oy - 30, 0)), 11.0, 13.0, "bare neck", 9.0, step=5.0)
    beast(f, ox + 20, oy + 19, [(0.95 * x, 0.8 * y) for x, y in ((0, 9), (13, 9), (23, 4), (27, -5), (25, -15), (19, -7), (8, -7), (0, -8))], "long hooked beak", None, 4.4, 3.0, 5.0)
    for k in range(13):
        q = math.radians(160 + 17 * k)
        a = at(ox - 2 + 13 * math.cos(q), oy - 31 + 5 * math.sin(q), 9 * math.sin(-q))
        x, y, z = float(a @ RIGHT), float(a @ UP), float(a @ NEAR)
        chain(f, ((x, y, z), (x + 17 * math.cos(q), y + 5 + 5 * math.sin(q), z + 5 * math.sin(-q)), (x + 26 * math.cos(q), y - 5 + 6 * math.sin(q), z + 7 * math.sin(-q))), 5.4, 2.4, "ruff", 3.0, step=5.0)
    # harpy
    ox, oy = 50.0, -52.0
    beast(f, ox, oy, ((-20, -28), (-24, -6), (-20, 14), (-8, 23), (8, 22), (18, 14), (20, 0), (13, -9), (13, -18), (19, -29)), "grey head", (6, 7), 5.0)
    for x, y, q, L in ((-19, 14, 150, 24), (-15, 20, 130, 30), (-9, 25, 113, 32), (-2, 26, 98, 28), (5, 25, 84, 20)):
        a = math.radians(q)
        chain(f, ((ox + x, oy + y, 0), (ox + x + 0.5 * L * math.cos(a) , oy + y + 0.5 * L * math.sin(a), 0), (ox + x + L * math.cos(a + 0.15), oy + y + L * math.sin(a + 0.15), 0)), 6.4, 3.4, "crest", 3.0, step=5.0)
    beak(ox + 22, oy + 2, 1.1)
    for k in range(6):
        x = -22 + 8.4 * k
        chain(f, ((ox + x, oy - 32, 2), (ox + x, oy - 39, 3)), 7.4, 6.4, "dark collar", 4.0, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWaysToFrown": (four_ways_to_frown, "Four birds of prey by their heads: a bald eagle, a falcon, a vulture and a harpy eagle.", "They are not angry. That is just where the eyebrow is. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
