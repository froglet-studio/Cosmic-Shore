#!/usr/bin/env python3
"""Four slabs with fossils in them: a trilobite, an ammonite, a fern and a shark's tooth."""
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




def pressed_and_kept(seed=0):
    """Four broken slabs of stone, two over two, only their rough edges drawn, each with a fossil lying in it: a trilobite with
    a half-moon head and three lobes of ribs, an ammonite coiled and ribbed, the leaf of a fern, and a great shark's tooth
    with a saw edge."""
    f = Figure()
    a = ((-40, 48), (6, 52), (38, 44), (42, 4), (36, -44), (-4, -50), (-38, -44), (-42, 2))
    b = ((-36, 44), (0, 50), (40, 48), (38, 8), (42, -44), (2, -48), (-40, -46), (-38, -4))
    for (cx, cy), side in (((-47, 57), a), ((47, 57), b), ((-47, -58), b), ((47, -58), a)):
        for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
            bar(f, at(cx + x0, cy + y0, -3), at(cx + x1, cy + y1, -3), 6.4, 9.0, "slab's edge", 7.0)
    # trilobite
    cx, cy = -47.0, 57.0
    shape(f, ((-24, 12), (-22, 22), (-12, 33), (0, 36), (12, 33), (22, 22), (24, 12), (12, 15), (-12, 15)), cx, cy, 1.0, "trilobite's head", 3.0, 3.3, holes=((12, 23, 3.0), (-12, 23, 3.0)))
    for i in range(9):
        y, w = 9.0 - 4.9 * i, 23.0 * math.sqrt(1 - (i / 10.0) ** 2)
        f.plate(at(cx, cy + y, 4), NEAR, RIGHT, (3.9, 5.0, 10.0 - 0.5 * i), "middle lobe")
        for s in (-1.0, 1.0):
            chain(f, ((cx + (7 - 0.3 * i) * s, cy + y, 1), (cx + w * 0.75 * s, cy + y - 1, 1), (cx + w * s, cy + y - 6, -2)), 3.6, 2.4, "side lobe", 3.4, step=5.6)
    shape(f, ((-11, 0), (11, 0), (7, -7), (0, -10), (-7, -7)), cx, cy - 34, 1.0, "tail shield", 1.0, 3.0)
    # ammonite
    cx, cy = 47.0, 57.0
    t, T = 0.9, 2.6 * TAU
    while t < T:
        r = 33.0 * math.exp(-0.155 * (T - t))
        w = 0.60 * r * (1 - math.exp(-0.155 * TAU)) * 1.45
        u = at(math.cos(t), math.sin(t))
        m = r - w / 2
        st = max(2.6, 0.17 * r)
        f.plate(at(cx, cy, 2) + u * m, NEAR, W.unit(u + at(-math.sin(t), math.cos(t)) * 0.25), (st * 0.78, 4.4, w * 0.88), "coil")
        t += st / max(2.0, m)
    # fern
    cx, cy = -47.0, -58.0
    chain(f, ((cx - 4, cy - 42, 2), (cx, cy - 6, 2), (cx + 6, cy + 42, 2)), 4.0, 2.0, "stem", 4.0, step=5.2)
    for i in range(10):
        y = -28.0 + 7.0 * i
        L = 30.0 * (1.0 - i / 11.0) ** 0.8
        x = cx + (0.06 * y)
        for s in (-1.0, 1.0):
            tip = at(x + s * (3 + L), cy + y + 0.40 * L)
            root = at(x + s * 3, cy + y)
            d = tip - root
            n = max(1, round(L / 5.0))
            e = W.unit(np.cross(W.unit(d), NEAR))
            for j in range(n):
                q = (j + 0.5) / n
                f.plate(root + d * q, NEAR, e, (4.0, 2.6, 6.4 * (1.05 - 0.75 * q)), "leaflet")
    # tooth
    cx, cy = 47.0, -58.0
    tooth = ((0, -40), (11, -20), (21, 6), (25, 14), (0, 9), (-25, 14), (-21, 6), (-11, -20))
    shape(f, tooth, cx, cy, 1.0, "tooth", 5.0, 3.6)
    shape(f, ((-27, 18), (0, 13), (27, 18), (30, 32), (20, 38), (6, 27), (-6, 27), (-20, 38), (-30, 32)), cx, cy, 1.0, "root", 6.0, 3.6)
    for (x0, y0), (x1, y1) in (((2, -40), (23, 8)), ((-2, -40), (-23, 8))):
        for i in range(8):
            q = (i + 0.5) / 8
            s = 1.0 if x1 > 0 else -1.0
            f.plate(at(cx + x0 + (x1 - x0) * q + 2.8 * s, cy + y0 + (y1 - y0) * q - 1), NEAR, at(1, 1), (3.6, 3.0, 3.6), "saw")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PressedAndKept": (pressed_and_kept, "Four slabs with fossils in them: a trilobite, an ammonite, a fern and a shark's tooth.", "The oldest post there is. It arrived. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
