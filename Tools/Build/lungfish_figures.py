#!/usr/bin/env python3
"""A lungfish swimming in its lake, and curled up in the dry mud under it."""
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


def waiting_for_rain():
    """A lungfish waiting out the drought, in two pictures one over the other: above, the lake is full: waves along the top and the long eel-like fish swimming, its thread fins trailing; below, the lake is gone: the ground is dry and split into cracked plates, and deep in it, in a smooth bottle-shaped hole with a thin air shaft up to the surface, the same fish lies curled up double with its tail over its head."""
    f = Figure()
    # above: water and the fish
    for m in range(30):
        x = -88.0 + 176.0 * (m + 0.5) / 30
        y = lambda q: 80.0 + 3.4 * math.sin(q * TAU / 36.0)
        a, b = at(x - 2.9, y(x - 2.9)), at(x + 2.9, y(x + 2.9))
        f.plate(0.5 * (a + b), NEAR, W.unit(b - a), (4.6, 14.0, 5.5), "wave")
    def fish(pts, w, part):                                              # head first
        n = len(pts)
        for m in range(n - 1):
            a, b = at(*pts[m]), at(*pts[m + 1])
            d = b - a
            f.plate(0.5 * (a + b), NEAR, W.unit(d), (w[m], 12.0 if m < 0.7 * n else 6.0, float(np.linalg.norm(d)) * 0.95), part)
    L = [(-58.0 + 6.2 * m, 48.0 + 5.0 * math.sin(0.42 * m)) for m in range(20)]
    WD = (8.0, 13.0, 15.0, 16.0, 17.0, 18.0, 18.0, 18.0, 18.0, 18.0, 17.0, 17.0, 16.0, 15.0, 13.0, 11.0, 9.0, 7.0, 4.0)
    fish(L[3:], WD[3:], "fish")
    shape(f, ((-68, 46), (-64, 53), (-54, 59), (-41, 61), (-40, 44), (-52, 41), (-62, 42)), 0.0, 0.0, 1.0, "head", 12.0, 3.2, holes=((-54.0, 53.0, 2.6),))
    chain(f, ((-34.0, 43.0, 8.0), (-22.0, 33.0, 9.0), (-6.0, 25.0, 9.0)), 3.2, 2.0, "thread fin", 3.0, step=5.0)
    chain(f, ((22.0, 38.0, 8.0), (34.0, 31.0, 9.0), (50.0, 26.0, 9.0)), 3.2, 2.0, "thread fin", 3.0, step=5.0)
    # below: cracked dry ground
    for a, b in ((-88.0, -66.0), (-62.0, -38.0), (-34.0, -7.0), (7.0, 32.0), (36.0, 62.0), (66.0, 88.0)):
        for j, (y, t) in enumerate(((-9.0, 9.0),)):
            f.plate(at(0.5 * (a + b), y), UP, RIGHT, (14.0, t, b - a - 2.0 * j - 3.0 * j), "cracked plate")
    shape(f, ((-86, -18), (-8, -18), (-7, -34), (-16, -44), (-30, -54), (-34, -70), (-30, -88), (-14, -100), (14, -100), (30, -88), (34, -70), (30, -54), (16, -44), (7, -34), (8, -18), (86, -18), (80, -84), (56, -108), (0, -116), (-56, -108), (-80, -84)), 0.0, 0.0, 1.0, "mud", 13.0, 7.0)
    C = []                                                               # curled up double: a U of body, tail over the head
    for m in range(20):
        a = -0.15 * TAU + 1.05 * TAU * m / 19 
        r = 20.0 - 0.42 * m
        C.append((r * math.sin(a) * 0.95, -73.0 + r * math.cos(a) * 1.0))
    fish(C, tuple(0.66 * w for w in WD), "sleeping fish")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WaitingForRain": (waiting_for_rain, "A lungfish swimming in its lake, and curled up in the dry mud under it.", "The lake went away. It left a note on the door, breathed slowly, and did not worry. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
