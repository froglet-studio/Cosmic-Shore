#!/usr/bin/env python3
"""How a river sorts its stones from mountain to sea: boulders, round stones, gravel, sand and mud."""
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

def drops_the_heavy_ones_first():
    """How a river sorts its stones, one long cut from the mountains at the left to the sea at the right: a steep bed with two peaks behind it and great boulders lying in it, then a gentler bed with fist-sized round stones, then a flat one with
    gravel, then sand, and at last fine flat layers of mud under the sea; over all of it the river's surface, thin and steep at first and then level with waves, and a fish in the sea."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * 7 - UP * 8, *a, **k)
    def bed(x):
        t = min(1.0, max(0.0, (x + 96) / 192))
        return 44 - 88 * (1 - (1 - t) ** 2.1)
    def slope(x):
        return math.atan((bed(x + 1) - bed(x - 1)) / 2)
    for i in range(36):
        x = -90 + 5.2 * i
        d = slope(x)
        f.plate(at(x, bed(x) - 6), NEAR, RIGHT * math.cos(d) + UP * math.sin(d), (5.4, 16.0, 5.6), "bed of the river")
    for i in range(19):
        x = -86 + 9.7 * i
        d = slope(x)
        h = (27 if x < -30 else 20 if x < 30 else 27)
        f.plate(at(x, bed(x) + h + 1.4 * math.sin(i * 2.0)), NEAR, RIGHT * math.cos(d) + UP * math.sin(d), (2.4, 10.0, 8.6), "surface of the river")
    # boulders, stones, gravel, sand, mud
    for x, r in ((-82, 11.0), (-62, 9.6), (-47, 8.4)):
        orb(f, x, bed(x) + r - 1, 0, r, "boulder", 4.0)
    for i, x in enumerate((-37, -27, -17.5, -9)):
        orb(f, x, bed(x) + 4.4, 0, 5.4 - 0.4 * i, "round stone", 3.2)
    for i in range(9):
        x = -1 + 4.2 * i
        for k in range(2 if i % 2 else 1):
            f.plate(at(x, bed(x) + 1.4 + 4.2 * k), W.unit(NEAR + UP * 0.3), W.unit(RIGHT + UP * 0.4 * math.sin(i * 2)), (3.8, 4.4, 3.8), "gravel")
    for i in range(14):
        x = 38 + 2.6 * i
        for k in range(3):
            f.plate(at(x + 1.2 * (k % 2), bed(x) - 0.6 + 2.3 * k), NEAR, RIGHT, (1.7, 3.4, 1.7), "sand")
    for k in range(3):
        for i in range(4):
            f.plate(at(78 + 6.4 * i, bed(88) - 1 + 2.6 * k), NEAR, RIGHT, (1.4, 8.0, 5.8), "mud")
    # peaks behind the spring
    for px, h, w in ((-74, 74, 27), (-44, 52, 22)):
        P = [(px - w, 48), (px, 48 + h), (px + w, 48 - w * 0.35)]
        rim(f, P, "peak", 4.0, 5.0, z=-14.0, step=5.2, closed=False)
        rim(f, [(px - w * 0.34, 48 + h * 0.66), (px - 3, 48 + h * 0.58), (px + 3, 48 + h * 0.68), (px + w * 0.36, 48 + h * 0.56)], "snow line", 3.0, 4.0, z=-13.0, step=4.4, closed=False)
    F = [(-14, 0), (-25, 9), (-22, 0), (-25, -8), (-14, -2), (-4, -7), (8, -6), (16, 0), (8, 6), (-4, 7)]
    shape(f, F, 76, -25, 1.0, "fish", 3.0, 3.0, holes=((9, 1.5, 1.7),))
    arrow(f, (-8, 34, 0), (44, 14, 0), 4.4)
    lit(f, clear=9.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DropsTheHeavyOnesFirst": (drops_the_heavy_ones_first, "How a river sorts its stones from mountain to sea: boulders, round stones, gravel, sand and mud.", "It carries everything, just not all the way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
