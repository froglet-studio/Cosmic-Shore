#!/usr/bin/env python3
"""A grasshopper mouse up on its hind legs, howling at the moon over a scorpion it has caught."""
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




def small_wolf(seed=0):
    """A grasshopper mouse howling over a scorpion at night: the mouse stands up on its hind legs, side on, nose straight up
    at a full moon, mouth open, round ears laid back, a short thick tail behind it; under one front paw lies a scorpion with
    both claws spread and its tail curled over, and two bent strokes of sound leave the mouth."""
    f = Figure()
    body = ((-34, -84), (-44, -62), (-40, -34), (-26, -6), (-18, 14), (-16, 26), (-2, 30), (10, 18), (13, 2), (16, -22), (14, -50), (4, -78), (-8, -88))
    shape(f, body, -14.0, 0.0, 1.0, "mouse", 9.0, 4.0)
    head = ((-18, 22), (-22, 36), (-15, 50), (-7, 60), (3, 74), (7, 73), (5, 58), (8, 52), (17, 66), (20, 62), (14, 44), (8, 28))
    shape(f, head, -14.0, 0.0, 1.0, "head", 6.0, 3.3, holes=((-7, 46, 3.6),))
    f.plate(at(-9, 76, 0), NEAR, UP, (5.4, 5.4, 4.6), "nose")
    for z, x in ((9.0, 0.0), (-8.0, 7.0)):
        shape(f, ((0, 0), (-8, -4), (-17, 0), (-20, 10), (-12, 16), (-2, 12)), -34.0 + x, 36.0, 1.0, "ear", z, 3.4)
    for k in (-1.0, 0.0, 1.0):
        bar(f, at(-14 + 2 * k, 60, 8), at(-36 + 6 * k, 74 + 5 * k, 14), 1.4, 1.6, "whisker", 5.6)
    chain(f, ((-52, -80, 0), (-68, -90, 0), (-86, -86, 0)), 8.0, 4.0, "tail", 6.0, step=5.2)
    for z, dx in ((12.0, 0.0), (-10.0, 8.0)):
        chain(f, ((-20 + dx, -58, z), (-10 + dx, -78, z), (-30 + dx, -92, z)), 11.0, 7.0, "hind leg", 8.0, step=5.4)
        chain(f, ((-32 + dx, -97, z), (-10 + dx, -98, z)), 6.0, 5.0, "hind foot", 5.0, step=5.2)
    chain(f, ((0, -14, 12), (12, -34, 12), (30, -44, 12), (40, -62, 10)), 8.0, 5.0, "arm", 6.0, step=5.2)
    chain(f, ((2, 8, -8), (20, 4, -8), (30, 14, -8)), 7.0, 4.6, "arm", 6.0, step=5.2)
    for k in (-1.0, 0.0, 1.0):
        bar(f, at(41 + 2 * k, -64, 10 + 3 * k), at(44 + 4 * k, -72, 10 + 4 * k), 2.4, 2.8, "finger", 4.8)
        bar(f, at(31, 15, -8 + 2 * k), at(38, 20 + 3 * k, -8 + 3 * k), 2.4, 2.8, "finger", 4.8)
    # the scorpion under the paw
    chain(f, ((36, -82, 0), (62, -80, 0)), 11.0, 12.0, "scorpion's body", 8.0, step=5.0)
    chain(f, ((32, -82, 0), (20, -74, 0), (18, -58, 0), (28, -46, 0)), 6.4, 5.0, "scorpion's tail", 5.4, step=5.6)
    chain(f, ((30, -42, 0), (38, -44, 0), (41, -51, 0)), 5.4, 2.0, "sting", 4.0, step=4.4)
    for z in (-9.0, 9.0):
        chain(f, ((64, -79, z / 2), (74, -78 + z * 0.6, z), (82, -78 + 1.1 * z, z)), 4.0, 4.4, "scorpion's arm", 4.0, step=4.8)
        y = -78 + 1.1 * z
        for g in (-1.0, 1.0):
            chain(f, ((83, y, z), (88, y + 5 * g, z), (98, y + 2.4 * g, z)), 5.0, 2.4, "claw", 4.0, step=4.6)
        for k in range(4):
            bar(f, at(40 + 7 * k, -84, z / 2), at(36 + 9 * k, -97, 2 * z), 2.2, 2.6, "scorpion's leg", 4.8)
    # ground and moon
    chain(f, ((-88, -104, 0), (0, -106, 0), (98, -103, 0)), 7.0, 7.0, "ground", 16.0, step=6.4)
    m = [(20 * math.cos(TAU * k / 16), 20 * math.sin(TAU * k / 16)) for k in range(16)]
    shape(f, m, 58.0, 84.0, 1.0, "moon", 3.0, 3.6, holes=((-6, 5, 2.6), (6, -7, 2.6)))
    for r in (12.0, 21.0):                                                # the howl
        c = np.array([2.0, 76.0])
        pts = [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)), 0) for a in range(20, 101, 16)]
        chain(f, pts, 2.6, 2.6, "howl", 3.0, step=4.8)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SmallWolf": (small_wolf, "A grasshopper mouse up on its hind legs, howling at the moon over a scorpion it has caught.", "Four inches of wolf. The scorpion laughed at first. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
