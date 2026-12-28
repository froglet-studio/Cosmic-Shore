#!/usr/bin/env python3
"""Four ways to hunt: a crocodile waits, a cheetah runs, a spider sets a trap and an anglerfish holds out a light."""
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




def ways_to_dinner(seed=0):
    """Four ways to hunt, two above two: wait, a crocodile's eyes and snout just out of the water before a gazelle that
    bends to drink; run, a cheetah stretched out behind a leaping gazelle; set a trap, a spider at the middle of a round web
    with a fly in it; and hold out a lure, an anglerfish with a light hung in front of its teeth and a little fish coming."""
    f = Figure()

    def gazelle(ox, oy, k, drink):
        body = ((-18, -4), (-20, 6), (-10, 9), (10, 8), (17, 4), (14, -5), (-6, -4))
        shape(f, body, ox, oy, k, "gazelle", 5.0, 3.0)
        if drink:
            chain(f, ((ox - 17 * k, oy + 3 * k, 0), (ox - 26 * k, oy - 8 * k, 0), (ox - 31 * k, oy - 18 * k, 0)), 5.0, 4.4, "neck", 5.0, step=4.4)
            bar(f, at(ox - 32 * k, oy - 19 * k), at(ox - 38 * k, oy - 27 * k), 5.0, 5.0, "head", 4.4)
            chain(f, ((ox - 28 * k, oy - 16 * k, 2), (ox - 18 * k, oy - 16 * k, 2), (ox - 12 * k, oy - 21 * k, 2)), 2.4, 1.8, "horn", 2.6, step=4.4)
            L = ((-15, -4), (-9, 1), (9, 0), (15, 3))
            for x, d in L:
                chain(f, ((ox + x * k, oy - 5 * k, 0), (ox + (x + d) * k, oy - 28 * k, 0)), 2.8, 2.4, "leg", 3.0, step=4.8)
        else:
            chain(f, ((ox + 16 * k, oy + 5 * k, 0), (ox + 24 * k, oy + 18 * k, 0)), 5.0, 4.4, "neck", 5.0, step=4.4)
            bar(f, at(ox + 23 * k, oy + 20 * k), at(ox + 33 * k, oy + 17 * k), 5.0, 5.0, "head", 4.4)
            chain(f, ((ox + 23 * k, oy + 23 * k, 2), (ox + 19 * k, oy + 32 * k, 2), (ox + 23 * k, oy + 40 * k, 2)), 2.4, 1.8, "horn", 2.6, step=4.4)
            for p in (((14, -5), (24, -8), (18, -15)), ((10, -5), (18, -13), (11, -18)), ((-16, -4), (-28, -10), (-38, -20)), ((-12, -5), (-22, -14), (-32, -25))):
                chain(f, [(ox + x * k, oy + y * k, 0) for x, y in p], 2.8, 2.2, "leg", 3.0, step=4.6)
    # wait
    ox, oy = -62.0, 52.0
    gazelle(ox + 38, oy + 20, 1.15, True)
    bar(f, at(ox + 6, oy - 16), at(ox + 62, oy - 16), 5.0, 9.0, "bank", 6.4)
    bar(f, at(ox + 10, oy - 24), at(ox + 62, oy - 24), 6.4, 9.0, "bank", 6.4)
    shape(f, ((-62, -16), (-56, -9), (-44, -6), (-34, -4), (-28, -8), (-8, -11), (-6, -16)), ox - 4, oy, 1.0, "crocodile", 8.0, 3.4)
    bar(f, at(ox - 34, oy - 3), at(ox - 34, oy + 5), 7.0, 8.0, "crocodile's eye", 4.6)
    bar(f, at(ox - 13, oy - 9), at(ox - 13, oy - 3), 5.0, 6.0, "nostril", 4.4)
    for k in range(3):
        bar(f, at(ox - 60 + 7 * k, oy - 8 + 1.5 * k), at(ox - 62 + 7 * k, oy + 1 + 1.5 * k), 4.0, 4.0, "crocodile's ridge", 4.6)
    for r in range(2):
        for k in range(7):
            f.plate(at(ox - 66 + 9.4 * k + 4 * r, oy - 24 - 8 * r + 1.2 * (-1) ** k), NEAR, RIGHT, (3.0, 11.0, 8.2), "water")
    # run
    ox, oy = 66.0, 84.0
    x0 = ox - 26
    shape(f, ((-24, 0), (-22, 10), (-8, 12), (8, 8), (20, 10), (24, 4), (16, -3), (0, 0), (-14, -4)), x0, oy, 1.0, "cheetah", 5.0, 3.2)
    shape(f, ((-7, -5), (-7, 5), (-2, 9), (6, 5), (9, -1), (5, -6)), x0 + 30, oy + 10, 1.0, "cheetah's head", 5.0, 2.8)
    for p in (((18, -2), (30, -6), (44, -10)), ((13, -3), (25, -11), (38, -17)), ((-19, -3), (-32, -8), (-46, -16)), ((-15, -5), (-26, -14), (-40, -23))):
        chain(f, [(x0 + x, oy + y, 0) for x, y in p], 4.0, 3.0, "cheetah's leg", 4.0, step=4.8)
    chain(f, ((x0 - 24, oy + 8, 0), (x0 - 38, oy + 13, 0), (x0 - 52, oy + 8, 0)), 3.6, 3.4, "cheetah's tail", 4.0, step=5.0)
    gazelle(ox + 40, oy + 8, 0.88, False)
    # trap
    ox, oy = -58.0, -66.0
    for i in range(10):
        a = TAU * i / 10 + 0.12
        u = at(math.cos(a), math.sin(a))
        bar(f, at(ox, oy) + u * 9, at(ox, oy) + u * 50, 1.6, 2.0, "thread", 5.8)
        b = a + TAU / 10
        for r in (18, 28, 38, 48):
            bar(f, at(ox + r * math.cos(a), oy + r * math.sin(a)), at(ox + r * math.cos(b), oy + r * math.sin(b)), 1.8, 2.0, "thread", 6.0)
    orb(f, ox, oy - 3, 6.0, 7.4, "spider")
    orb(f, ox, oy + 7, 6.0, 4.4, "spider's head")
    for s in (-1.0, 1.0):
        for d in (1.15, 0.45, -0.35, -1.05):
            chain(f, ((ox + s * 5, oy + 3, 8), (ox + s * (5 + 11 * math.cos(d)), oy + 3 + 14 * math.sin(d), 11), (ox + s * (5 + 17 * math.cos(d)), oy + 1 + 23 * math.sin(d), 6)), 2.4, 1.8, "spider's leg", 2.6, step=4.6)
    a, b = ox + 27, oy + 22
    bar(f, at(a - 6, b - 4, 5), at(a + 7, b + 5, 5), 7.0, 7.0, "fly", 4.8)
    for s in (-1.0, 1.0):
        d = math.atan2(9, 13) + math.pi + s * 0.85
        bar(f, at(a, b, 7), at(a + 14 * math.cos(d), b + 14 * math.sin(d), 7), 5.4, 2.4, "fly's wing", 4.8)
    # lure
    ox, oy = 56.0, -70.0
    shape(f, ((-40, 14), (-30, 0), (-42, -16), (-26, -10), (-8, -28), (12, -30), (24, -22), (8, -12), (2, -2), (10, 8), (22, 14), (10, 26), (-10, 26), (-26, 12)), ox - 4, oy, 1.0, "anglerfish", 8.0, 3.7, holes=((4, 17, 3.0),))
    for i in range(4):
        x = ox + 4 + 4.8 * i
        bar(f, at(x, oy + 7 + 1.6 * i, 3), at(x + 1, oy - 1 + 1.6 * i, 3), 2.0, 3.0, "tooth", 4.4)
        bar(f, at(x, oy - 13 - 2.0 * i, 3), at(x + 1, oy - 5 - 2.0 * i, 3), 2.0, 3.0, "tooth", 4.4)
    chain(f, ((ox - 4, oy + 28, 0), (ox + 6, oy + 44, 0), (ox + 24, oy + 46, 0), (ox + 32, oy + 34, 0)), 2.6, 2.2, "rod", 3.0, step=4.8)
    orb(f, ox + 33, oy + 26, 0.0, 5.0, "light")
    shape(f, ((10, 5), (-2, 7), (-11, 0), (-2, -6), (10, -5), (17, -9), (17, 9)), ox + 50, oy + 8, 0.9, "little fish", 3.0, 2.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWaysToDinner": (ways_to_dinner, "Four ways to hunt: a crocodile waits, a cheetah runs, a spider sets a trap and an anglerfish holds out a light.", "Dinner has its own views. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
