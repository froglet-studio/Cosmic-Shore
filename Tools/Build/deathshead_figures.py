#!/usr/bin/env python3
"""A death's-head hawkmoth on a honeycomb, helping itself."""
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


def let_himself_in(seed=0):
    """A death's-head hawkmoth robbing a hive: a wall of six-sided cells above, the big moth seen from behind on it with
    its wings half open, on its back a pale skull with two round eyes and a row of teeth, a banded tail, its short tongue
    in a cell; a bee on the comb at each side of it."""
    f = Figure()
    s = 11.4
    for j in range(5):
        for i in range(-5, 6):
            cx, cy = s * math.sqrt(3) * (i + 0.5 * (j % 2)), 38.0 + 1.5 * s * j
            if abs(cx) > 96 or (j == 0 and abs(cx) < 12):
                continue
            for k in range(6):
                a = math.radians(30 + 60 * k)
                if k >= 3 and not (j == 0 or (j == 1 and abs(cx) < 21 and k in (3, 4))):
                    if k == 3 and i == -5:
                        pass
                    else:
                        continue
                o = at(math.cos(a + math.radians(30)), math.sin(a + math.radians(30)))
                f.plate(at(cx, cy, -4.0) + o * (s * math.sqrt(3) / 2), o, W.unit(np.cross(o, NEAR)), (13.0, 3.0, s * 0.9), "comb")
            if (i * 3 + j * 5) % 4 == 1:
                f.plate(at(cx, cy, -8.0), NEAR, UP, (11.0, 3.0, 11.0), "honey")
    # the moth, a size smaller and lower, clear of the crystal
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.85 * p - UP * 37.0, n, a, tuple(0.85 * v for v in s), part)
    mx, my = 0.0, -26.0
    # the thorax: a domed oval with a skull left dark and bright on it
    skull = ((0, 42), (9, 40), (15, 33), (16, 24), (13, 16), (9, 12), (9, 4), (0, 2), (-9, 4), (-9, 12), (-13, 16), (-16, 24), (-15, 33), (-9, 40))
    shape(f, skull, mx, my - 6.0, 1.45, "skull", 3.0, 3.4, holes=((-7.4, 25, 8.6), (7.4, 25, 8.6), (0, 13.6, 4.4)))
    for m in range(-2, 3):
        f.plate(at(mx + 5.4 * m, my - 2.0, 4.0), NEAR, UP, (3.4, 4.0, 8.0), "teeth")
    for g in (-1.0, 1.0):
        fore = ((23, 34), (28, 30), (52, 10), (76, -22), (92, -52), (84, -56), (62, -48), (40, -34), (24, -14), (22, 6))
        hind = ((10, 0), (20, -18), (38, -36), (52, -47), (46, -60), (30, -64), (16, -54), (9, -34))
        shape(f, fore, mx, my, 1.0, "fore wing", 1.0, 5.0, flip=g)
        shape(f, hind, mx, my, 1.0, "hind wing", 1.0, 4.6, flip=g)
        for q in (0.35, 0.65):                                            # two wavy bands over the fore wing
            a, b = at(mx + g * (24 + 60 * q), my + 28 - 68 * q, 5.0), at(mx + g * (14 + 48 * q), my + 0 - 50 * q, 5.0)
            for m in range(5):
                f.plate(a + (b - a) * ((m + 0.5) / 5) + UP * (1.6 if m % 2 else -1.6), NEAR, W.unit(b - a), (3.6, 2.6, float(np.linalg.norm(b - a)) / 5 * 0.92), "band")
        chain(f, ((mx + g * 7, my + 60, 17), (mx + g * 20, my + 72, 15), (mx + g * 38, my + 80, 10)), 3.6, 2.6, "feeler", 3.0, step=4.4)
        for y, x2, y2 in ((40, 36, 66), (30, 48, 48)):
            chain(f, ((mx + g * 20, my + y, 4), (mx + g * x2, my + y2, 6)), 3.0, 2.4, "leg", 3.0, step=4.8)
    for y, w in ((57.0, 13.0), (62.0, 9.0)):                              # its head and tongue
        f.plate(at(mx, my + y, 17.0), NEAR, UP, (w, 6.0, 4.6), "moth head")
    chain(f, ((mx, my + 67, 17), (mx, my + 86, 16), (mx, my + 104, 2)), 3.0, 2.2, "tongue", 3.0, step=4.4)
    for i in range(10):                                                   # the tail, banded
        y = -14.0 - 5.6 * i
        w = 22.0 * math.sin(math.pi * (0.32 + 0.062 * i)) ** 0.9
        f.plate(at(mx, my + y, 6.0), NEAR, UP, (w if i % 2 else 0.86 * w, 13.0 if i % 2 else 9.0, 5.0), "tail")
    del f.plate
    for bx, by, t in ((-72.0, 64.0, 0.5), (68.0, 78.0, -0.7), (-60.0, 6.0, -0.4)):   # bees
        u, v = at(math.sin(t), math.cos(t)), at(math.cos(t), -math.sin(t))
        for l, w in ((11.0, 6.0), (6.0, 9.0), (1.0, 9.6), (-4.0, 9.0), (-9.0, 8.0), (-14.0, 5.0)):
            f.plate(at(bx, by, 10.0) + u * l, NEAR, u, (w, 7.0, 4.0), "bee")
        for g in (-1.0, 1.0):
            e = W.unit(v * g - u * 0.7)
            f.plate(at(bx, by, 12.0) + u * 4.0 + e * 11.0, NEAR, e, (5.6, 1.8, 13.0), "bee wing")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LetHimselfIn": (let_himself_in, "A death's-head hawkmoth on a honeycomb, helping itself.", "It smells like a bee and squeaks like a queen, and it has a skull on its back in case anybody asks. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
