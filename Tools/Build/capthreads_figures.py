#!/usr/bin/env python3
"""How much of a mushroom is under the ground: one small cap above, a great web of threads below, tied to a tree's roots."""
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

def tip_of_the_mushroom():
    """How much of a mushroom is under the ground, the soil cut open: one small mushroom with its cap and gills and a younger one still shut, above a line of grass; below it, many times wider, a great web of fine threads forking and
    forking again in every direction, meeting the roots of a small tree at the right, whose finger-ends they wrap in sleeves."""
    f = Figure()
    gy = 34.0
    for i in range(36):
        x = -90 + 5.2 * i
        f.plate(at(x, gy + 0.8 * math.sin(i)), NEAR, RIGHT, (4.6, 12.0, 5.2), "ground")
        if i % 3 == 0 and not -46 < x < 0 and abs(x - 66) > 8:
            f.plate(at(x, gy + 7), NEAR, W.unit(UP + RIGHT * 0.3 * math.sin(i)), (1.6, 2.0, 8.6), "grass")
    # mushroom
    mx = -22.0
    chain(f, ((mx, gy + 4, 0), (mx + 0.6, gy + 18, 0), (mx, gy + 32, 0)), 7.0, 6.0, "stem", 7.0, step=4.8)
    C = [(-23, 0), (-21, 9), (-13, 17), (0, 21), (13, 17), (21, 9), (23, 0)]
    shape(f, C, mx, gy + 32, 1.0, "cap", 8.0, 3.8)
    rim(f, [(x + mx, y + gy + 32) for x, y in C], "edge of the cap", 4.0, 10.0, step=5.0, closed=False)
    for k in range(9):
        f.plate(at(mx - 18 + 4.5 * k, gy + 28.6), NEAR, W.unit(UP + RIGHT * 0.06 * (k - 4)), (1.5, 6.0, 5.2), "gill")
    chain(f, ((mx - 30, gy + 4, 0), (mx - 30, gy + 14, 0)), 5.4, 5.0, "stem of the young one", 5.4, step=4.6)
    orb(f, mx - 30, gy + 19, 0, 6.0, "young one still shut", 3.4)
    # web of threads
    import random
    rnd = random.Random(7)
    tips = []
    def grow(x, y, a, L, w, d):
        P = [(x, y, 0)]
        n = 3
        for k in range(n):
            a += rnd.uniform(-0.22, 0.22)
            x += L / n * math.cos(a)
            y += L / n * math.sin(a)
            if y > gy - 9:
                a = -abs(a) if math.cos(a) > 0 else -math.pi + abs(math.pi - abs(a))
                y = gy - 9
            P.append((x, y, 5 * math.sin(d + k)))
        if abs(x) > 92 or y < -84:
            return
        chain(f, P, w, max(1.5, w * 0.85), "thread", 2.6, step=4.6)
        if d == 0:
            return
        for s in (-1, 1):
            grow(x, y, a + s * rnd.uniform(0.28, 0.5), L * 0.84, max(1.5, w * 0.82), d - 1)
    for a in (-2.95, -2.45, -1.95, -1.45, -0.95, -0.42):
        grow(mx, gy - 6, a, 29, 3.4, 3)
    # tree and its roots
    tx = 66.0
    chain(f, ((tx, gy + 8, 0), (tx - 0.4, gy + 24, 0), (tx, gy + 42, 0)), 9.0, 7.0, "trunk", 8.0, step=5.2)
    for x, y, r in ((0, 58, 15), (-15, 46, 10), (15, 47, 10)):
        orb(f, tx + x, gy + y, 0, r, "crown", 4.2)
    for P in (((0, -4), (-8, -18), (-20, -28), (-32, -34)), ((0, -4), (1, -24), (-6, -44), (-12, -58)), ((0, -4), (9, -20), (18, -34), (20, -50))):
        chain(f, [(tx + x, gy + y, 3) for x, y in P], 6.4, 3.4, "root", 5.0, step=5.0)
        ex, ey = P[-1]
        px, py = P[-2]
        d = math.atan2(ey - py, ex - px)
        for k in range(3):
            for s in (-1, 1):
                f.plate(at(tx + ex - 4.4 * k * math.cos(d) - s * 4.2 * math.sin(d), gy + ey - 4.4 * k * math.sin(d) + s * 4.2 * math.cos(d), 4), NEAR, RIGHT * math.cos(d) + UP * math.sin(d), (1.8, 5.0, 3.8), "sleeve of threads")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TipOfTheMushroom": (tip_of_the_mushroom, "How much of a mushroom is under the ground: one small cap above, a great web of threads below, tied to a tree's roots.", "What you picked was only the apple. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
