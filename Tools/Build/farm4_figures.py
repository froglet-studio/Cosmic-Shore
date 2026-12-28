#!/usr/bin/env python3
"""Four from the farm: a cow, a pig, a sheep and a cockerel."""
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


def up_before_the_sun(seed=0):
    """Four farm animals side on, all facing right, two over two on strips of grass: a cow with horns and an udder; a pig with
    a curly tail and a snout; a sheep in a round fleece on thin legs; and a cockerel with its comb and curved tail."""
    f = Figure()
    # cow
    ox, oy = -56.0, 20.0
    strip(f, ox, oy, "grass")
    legs(f, ox, oy, (-28, -21, 8, 15), 26, 6.4)
    beast(f, ox, oy, ((-34, 26), (-35, 48), (-28, 53), (10, 53), (22, 60), (30, 63), (38, 58), (48, 46), (47, 39), (38, 37), (30, 38), (22, 32), (14, 25), (-16, 24)), "square body and long face", (33, 54))
    for u, z in ((24, 6), (31, -3)):
        chain(f, ((ox + u, oy + 61, z), (ox + u - 2, oy + 67, z), (ox + u + 2, oy + 73, z)), 4.8, 3.0, "horn", 3.6, step=3.4)
    chain(f, ((ox + 23, oy + 60, 5), (ox + 14, oy + 60, 6)), 5.0, 3.0, "ear", 3.0, step=4.4)
    orb(f, ox - 7, oy + 19, 4, 7.4, "udder", 4.0)
    chain(f, ((ox - 35, oy + 50, 0), (ox - 41, oy + 36, 0), (ox - 40, oy + 20, 0)), 2.6, 2.6, "tail", 2.6, step=5.0)
    f.plate(at(ox - 40, oy + 14, 0), NEAR, UP, (5.4, 4.0, 7.0), "tuft of the tail")
    # pig
    ox, oy = 56.0, 26.0
    strip(f, ox, oy, "grass")
    legs(f, ox, oy, (-22, -15, 8, 15), 16, 6.4)
    beast(f, ox, oy, ((-30, 18), (-33, 32), (-24, 45), (-4, 49), (14, 45), (26, 41), (35, 33), (42, 32), (42, 22), (34, 21), (24, 17), (6, 13), (-16, 13)), "round fat body and snout", (28, 33))
    chain(f, ((ox + 19, oy + 43, 4), (ox + 24, oy + 52, 5), (ox + 29, oy + 47, 6)), 6.4, 3.6, "flopped ear", 3.0, step=4.4)
    f.plate(at(ox + 43, oy + 27, 0), RIGHT, UP, (9.0, 3.0, 12.0), "flat snout")
    chain(f, [(ox - 33 - 1.5 * i + 4.4 * math.sin(1.15 * i), oy + 36 + 4.4 * math.cos(1.15 * i), 0) for i in range(9)], 2.4, 2.0, "curly tail", 2.4, step=4.0)
    # sheep
    ox, oy = -56.0, -82.0
    strip(f, ox, oy, "grass")
    legs(f, ox, oy, (-20, -13, 6, 13), 20, 4.4)
    fleece = [((31 + 2.6 * math.cos(9 * a)) * math.cos(a) - 4, 36 + (18 + 2.6 * math.cos(9 * a)) * math.sin(a)) for a in [TAU * i / 36 for i in range(36)]]
    shape(f, fleece, ox, oy, 1.0, "round fleece", 1.0, 3.7)
    beast(f, ox, oy, ((22, 44), (24, 56), (32, 58), (41, 48), (45, 39), (40, 35), (32, 39)), "narrow dark face", (32, 50), 3.8, 3.0, 7.0)
    chain(f, ((ox + 24, oy + 55, 9), (ox + 15, oy + 51, 11)), 5.0, 3.0, "ear", 3.0, step=4.4)
    # cockerel
    ox, oy = 54.0, -78.0
    strip(f, ox, oy, "grass")
    beast(f, ox, oy, ((-20, 30), (-16, 40), (-4, 38), (6, 44), (11, 58), (14, 66), (22, 67), (26, 60), (24, 46), (22, 32), (12, 21), (-4, 18), (-14, 22)), "proud breast", (19, 60), 4.0, 3.3)
    for x, h in ((11, 8), (16, 10), (21, 8)):
        chain(f, ((ox + x, oy + 66, 2), (ox + x + 1, oy + 66 + h, 2)), 5.0, 3.0, "comb", 3.4, step=4.2)
    chain(f, ((ox + 26, oy + 60, 2), (ox + 33, oy + 57, 2)), 5.0, 2.4, "beak", 4.0, step=4.2)
    chain(f, ((ox + 24, oy + 54, 4), (ox + 25, oy + 46, 5)), 4.0, 5.0, "wattle", 3.4, step=4.4)
    for i in range(6):
        k = i / 5
        chain(f, ((ox - 16, oy + 34 - 1.6 * i, 1.4 * i), (ox - 24 - 6 * k, oy + 54 - 15 * k, 1.4 * i), (ox - 34 - 7 * k, oy + 58 - 20 * k, 1.4 * i), (ox - 42 - 5 * k, oy + 48 - 22 * k, 1.4 * i)), 4.4, 3.0, "sickle feather of the tail", 2.8, step=5.0)
    for x, z in ((0, 4), (8, -4)):
        chain(f, ((ox + x, oy + 19, z), (ox + x + 1, oy + 5, z)), 3.4, 3.0, "leg", 3.0, step=4.8)
        chain(f, ((ox + x, oy + 4, z), (ox + x + 9, oy + 4, z)), 2.6, 2.0, "toes", 2.6, step=4.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "UpBeforeTheSun": (up_before_the_sun, "Four from the farm: a cow, a pig, a sheep and a cockerel.", "One of them is why the rest are awake. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
