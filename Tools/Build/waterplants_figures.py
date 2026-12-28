#!/usr/bin/env python3
"""Four plants that live in water: a water lily, bulrushes, a floating water hyacinth and pondweed."""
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

def wet_feet():
    """Four plants that live in water, two over two, the water cut open with its surface as a line of tiles: a water lily, its pads and a flower on top and long stalks down to the mud; bulrushes, stiff
    blades and brown clubs standing out of the shallows; a water hyacinth afloat on swollen bladders with its feathery roots hanging free; and pondweed, all under the water,
    leaves to both sides of a bending stem rooted among stones."""
    f = Figure()
    def water(ox, y, w):
        n = round(w / 7.0)
        for i in range(n):
            f.plate(at(ox - w / 2 + w * (i + 0.5) / n, y + 1.3 * math.sin(1.3 * i)), NEAR, RIGHT, (2.6, 14.0, 5.6), "top of the water")
    # water lily
    ox, oy = -56.0, 52.0
    water(ox, oy + 14, 94)
    strip(f, ox, oy - 38, "mud", 84.0)
    for x, w, z in ((-32, 24, 5), (26, 28, 5), (38, 14, -8)):
        for k in range(3):
            f.plate(at(ox + x + (k - 1) * w / 3, oy + 18 + (2.4 if k != 1 else 0), z), UP, RIGHT, (15.0, 3.0, w / 3 * 0.92), "floating pad")
        chain(f, ((ox + x, oy + 11, z), (ox + 0.75 * x, oy - 12, z), (ox + 0.3 * x, oy - 33, 0)), 2.6, 2.4, "stalk under water", 2.6, step=6.0)
    x, y = ox - 5, oy + 20
    chain(f, ((x, y - 2, 0), (x + 3, oy - 10, 0), (ox + 1, oy - 33, 0)), 3.0, 2.6, "stalk of the flower", 3.0, step=6.0)
    for L, w, zz, aa in ((25, 6.4, -4, range(10, 171, 32)), (19, 6.0, 3, range(26, 160, 32)), (12, 5.0, 8, range(58, 130, 32))):
        for a in aa:
            q = math.radians(a)
            chain(f, ((x + 3 * math.cos(q), y + 2 + 3 * math.sin(q), zz), (x + 0.6 * L * math.cos(q), y + 2 + 0.6 * L * math.sin(q), zz + 1), (x + L * math.cos(q), y + 2 + 1.05 * L * math.sin(q), zz)), w, 2.0, "white petal", 3.0, step=5.6)
    # bulrush
    ox, oy = 56.0, 52.0
    water(ox, oy - 16, 84)
    strip(f, ox, oy - 38, "mud", 76.0)
    for x, h, lean, z in ((-22, 72, -5, 4), (-3, 82, 1, 0), (16, 76, 5, 4)):
        chain(f, ((ox + x, oy - 34, z), (ox + x + lean, oy - 34 + h, z)), 2.4, 2.2, "stem", 2.6, step=6.0)
        xx, yy = ox + x + lean, oy - 34 + h
        for j in range(4):
            for i in range(5):
                q = TAU * (i + 0.5 * (j % 2)) / 5
                o = RIGHT * math.cos(q) + NEAR * math.sin(q)
                f.plate(at(xx, yy - 3 - 5.2 * j, z) + o * 3.4, o, UP, (4.0, 3.0, 4.8), "brown club")
        chain(f, ((xx, yy, z), (xx + 0.1 * lean, yy + 11, z)), 1.8, 1.4, "spike on the club", 1.8, step=5.0)
    for x, h, b, z in ((-34, 56, -12, -5), (-28, 66, -8, 6), (-12, 60, 7, -6), (7, 62, -7, 6), (25, 64, 8, -5), (33, 54, 13, 5)):
        chain(f, ((ox + x, oy - 34, z), (ox + x + 0.25 * b, oy - 34 + 0.6 * h, z), (ox + x + b, oy - 34 + h, z)), 4.4, 1.6, "stiff blade", 2.0, step=6.0)
    # water hyacinth
    ox, oy = -56.0, -56.0
    water(ox - 30, oy + 6, 34)
    water(ox + 32, oy + 6, 34)
    for x, lean, h, z in ((-20, -11, 20, 4), (-10, -4, 26, -4), (11, 5, 26, -4), (21, 12, 20, 4)):
        orb(f, ox + 0.75 * x, oy + 8, z, 6.0, "swollen bladder", 3.4)
        chain(f, ((ox + 0.8 * x, oy + 14, z), (ox + x + 0.6 * lean, oy + h - 1, z)), 3.0, 2.6, "leaf stalk", 3.0, step=5.0)
        c = at(ox + x + lean, oy + h + 6, z)
        for a in range(0, 360, 60):
            e = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
            f.plate(c + e * 4.8, NEAR, e, (5.4, 2.6, 7.0), "round leaf")
    chain(f, ((ox, oy + 6, 5), (ox, oy + 24, 5)), 3.4, 3.0, "flower spike", 3.4, step=5.0)
    for j in range(4):
        for s in (-1, 1):
            f.plate(at(ox + s * (5.8 - 0.9 * j), oy + 25 + 5.6 * j, 6), NEAR, W.unit(RIGHT * s + UP * 0.7), (4.6, 3.6, 6.0), "purple flower")
    f.plate(at(ox, oy + 47, 6), NEAR, UP, (5.0, 3.6, 5.0), "purple flower")
    for i in range(9):
        x = -16 + 4 * i
        L = 34 - 0.09 * x * x + 3 * (i % 2)
        z = 4 if i % 2 else -4
        P = [(ox + 0.6 * x, oy + 1, z), (ox + x, oy - 0.5 * L, z), (ox + 1.15 * x, oy - L, z)]
        chain(f, P, 2.4, 1.6, "hanging root", 2.4, step=5.0)
        for k in (0.35, 0.55, 0.75):
            f.plate(at(ox + x * (0.8 + 0.4 * k), oy - k * L, z), NEAR, W.unit(RIGHT + UP * 0.5), (1.2, 1.2, 5.0), "root hair")
    # pondweed
    ox, oy = 56.0, -56.0
    water(ox, oy + 42, 60)
    for x, w, h in ((-10, 13, 8), (0, 14, 13), (10, 13, 7)):
        f.plate(at(ox + x, oy - 44 + h / 2), NEAR, UP, (w, 18.0, h), "stone")
    for a in (-60, -30, 0, 30, 60):
        q = math.radians(a)
        chain(f, ((ox, oy - 28, 0), (ox + 13 * math.sin(q), oy - 30 - 4 * math.cos(q), 3)), 2.6, 2.0, "root", 2.6, step=4.6)
    S = [(ox, oy - 28), (ox + 5, oy - 8), (ox - 3, oy + 12), (ox + 2, oy + 30), (ox + 14, oy + 38)]
    chain(f, [(x, y, 0) for x, y in S], 3.0, 2.6, "long stem", 3.0, step=5.6)
    Sx, Sy = [p[0] for p in S], [p[1] for p in S]
    for j in range(8):
        y = oy - 21 + 7.4 * j
        x = float(np.interp(y, Sy, Sx))
        s = 1 if j % 2 else -1
        chain(f, ((x + s * 3.6, y + 2, 2), (x + s * 20, y + 8, 2), (x + s * 32, y + 6, 2)), 6.4, 2.4, "soft leaf", 2.0, step=5.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WetFeet": (wet_feet, "Four plants that live in water: a water lily, bulrushes, a floating water hyacinth and pondweed.", "You need not water them. You need not remember to. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
