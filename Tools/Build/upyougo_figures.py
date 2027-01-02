#!/usr/bin/env python3
"""A bear and her cubs."""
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


def beast(f, x, y, ang, k, g, part, legs, z0=0.0, snout=3):
    """A bear side on: body along `ang` (degrees, tail to head), belly toward g (+1 or -1 of the frame's left-hand normal, turned)."""
    d = at(math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    n = at(-math.sin(math.radians(ang)), math.cos(math.radians(ang))) * g
    p = lambda a, b, c=0.0: at(x, y, z0 + c * k) + (d * a + n * b) * k
    for m, (h, b) in enumerate(((22.0, 0.0), (31.0, 1.0), (35.0, 1.0), (35.0, 1.0), (35.0, 1.6), (37.0, 3.0), (37.0, 4.0), (31.0, 5.0))):
        f.plate(p(-28.0 + 7.6 * m, b), NEAR, n, (7.2 * k, 28.0 * k, h * k), part)
    c0, s0 = math.cos(math.radians(48.0)), math.sin(math.radians(48.0))
    d1, n1 = d * c0 - n * s0, n * c0 + d * s0                            # the head bent forward, to look at the tree
    H = p(43.0, 6.0)
    h_ = lambda a, b, c=0.0: H + (d1 * a + n1 * b + NEAR * c) * k
    for m, h in enumerate((24.0, 31.0, 31.0, 26.0)):
        f.plate(h_(-8.0 + 6.8 * m, 8.0), NEAR, n1, (6.5 * k, 26.0 * k, h * k), part)
    for m in range(snout):
        f.plate(h_(18.4 + 5.6 * m, 0.0), NEAR, n1, (5.3 * k, 14.0 * k, (13.0 - 1.4 * m) * k), part)
    f.plate(h_(10.0, 13.0, 14.4), NEAR, n1, (6.0 * k, 3.0 * k, 6.0 * k), "eye")
    for c in (-9.0, 9.0):
        f.plate(h_(-3.0, 27.5, c), NEAR, n1, (11.0 * k, 5.0 * k, 10.0 * k), "ear")
    for a, b, w, c in legs:
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        m = max(1, round(L / 9.0))
        u = d * ((b[0] - a[0]) / L) + n * ((b[1] - a[1]) / L)
        for q in range(m):
            t = (q + 0.5) / m
            f.plate(p(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, c), NEAR, u, (w * k, 11.0 * k, L / m * k * 0.95), part)


def up_you_go():
    """A black bear sending her cubs up a tree: a tall pine trunk from bottom to top with a few broken stubs; at its foot at the left the mother stood on her hind legs with her front paws on the bark, looking up; above her two cubs, small and big-eared, climbing one over the other on the trunk's two sides, clasping it with all four paws; a bough with needles at the top."""
    f = Figure()
    T = 34.0
    for m in range(18):
        f.plate(at(T, -112.0 + 13.0 * m), NEAR, UP, (22.0 - 0.45 * m + (8.0 if m == 0 else 0.0), 22.0 - 0.45 * m, 12.4), "trunk")
    for g, y, L in ((1.0, 74.0, 4), (-1.0, 98.0, 3), (1.0, 106.0, 3), (1.0, -52.0, 2)):   # stubs of boughs
        u = W.unit(at(g, 0.5))
        for m in range(L):
            f.plate(at(T + 8.0 * g, y) + u * (5.0 + 8.0 * m), NEAR, u, (8.0 - 1.4 * m, 7.0, 7.6), "bough")
    beast(f, -27.0, -68.0, 76.0, 1.0, 1.0, "bear", (((-20.0, -14.0), (-46.0, -14.0), 15.0, 7.0), ((-22.0, -10.0), (-46.0, -4.0), 13.0, -8.0), ((14.0, -12.0), (18.0, -46.0), 13.0, 8.0), ((6.0, -12.0), (4.0, -46.0), 13.0, -7.0)))
    beast(f, 66.0, 2.0, 96.0, 0.62, -1.0, "cub", (((-22.0, -12.0), (-20.0, -30.0), 13.0, 8.0), ((14.0, -12.0), (16.0, -32.0), 12.0, 8.0), ((-16.0, -12.0), (-10.0, -30.0), 12.0, -8.0)), snout=3)
    beast(f, 3.0, 66.0, 84.0, 0.62, 1.0, "cub", (((-22.0, -12.0), (-20.0, -30.0), 13.0, 8.0), ((14.0, -12.0), (16.0, -32.0), 12.0, 8.0), ((-16.0, -12.0), (-10.0, -30.0), 12.0, -8.0)), snout=3)
    for m in range(8):
        f.plate(at(-70.0 + 20.0 * m, -120.0), UP, NEAR, (19.0, 5.0, 40.0), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "UpYouGo": (up_you_go, "A mother bear sending her two cubs up a tree.", "The way down is not mentioned until later. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
