#!/usr/bin/env python3
"""A living stone cut open: light through the window of its flat top, down to the green lining under the ground."""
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


def skylight_in_the_sand():
    """A living stone cut open to show its window: two fat leaves shaped like a split pebble, sunk in dry ground so that only their flat tops show among real pebbles, a daisy-like flower standing out of the slit between them; the leaves are drawn as an edge, empty and clear inside, with light falling from the sun through the spotted flat top as slanting dashed lines down to a green lining of small tiles along the bottom, under the ground; a thin root below."""
    f = Figure()
    for s in (-1, 1):
        L = [(4, 10), (12, 20), (34, 24), (54, 18), (60, 4), (56, -22), (42, -46), (20, -60), (4, -64), (4, -30)]
        rim(f, [(s * x, y) for x, y in L], "leaf cut open", 4.8, 10.0, step=5.4)
        # the green lining, just inside the bottom and sides
        for r, k in enumerate((0.86, 0.72)):
            Q = [(30 + (x - 30) * k, -18 + (y + 18) * k) for x, y in ((57, -4), (56, -22), (42, -46), (20, -60), (4, -62), (4, -40))]
            n = 17 - 3 * r
            seg = [math.dist(Q[i], Q[i + 1]) for i in range(5)]
            for i in range(n):
                u = sum(seg) * i / (n - 1); j = 0
                while j < 4 and u > seg[j]:
                    u -= seg[j]; j += 1
                t = min(1.0, u / seg[j])
                x, y = Q[j][0] + (Q[j + 1][0] - Q[j][0]) * t, Q[j][1] + (Q[j + 1][1] - Q[j][1]) * t
                f.plate(at(s * x, y), NEAR, W.unit(UP + RIGHT * 0.9 * (i % 2 * 2 - 1)), (4.0, 7.0, 4.0), "green lining")
        for i in range(4):
            f.plate(at(s * (17 + 10 * i), 29 - 0.4 * abs(i - 1.5) ** 2, 2), NEAR, RIGHT, (2.6, 5.0, 4.0), "spot on the window")
    for x0 in (-46, -32, -18, 20, 34, 48):
        for j in range(5):
            x, y = x0 - 1.7 * j, 13 - 11 * j
            f.plate(at(x, y, 3), NEAR, W.unit(RIGHT * -0.16 - UP), (1.8, 2.4, 6.0), "light")
    # flower
    chain(f, ((0, 6, 0), (0, 40, 0)), 4.0, 4.0, "stalk", 4.0, step=5.0)
    for i in range(16):
        a = TAU * i / 16
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        for r in (10.5, 17.0):
            f.plate(at(0, 58, 4) + d * r, NEAR, d, (3.4, 2.6, 6.0), "petal")
    for i in range(6):
        a = TAU * i / 6
        f.plate(at(4 * math.cos(a), 58 + 4 * math.sin(a), 5), NEAR, UP, (3.4, 3.4, 3.4), "flower's eye")
    # sun
    for i in range(12):
        a = TAU * i / 12
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(62, 78) + d * 10, NEAR, np.cross(d, NEAR), (3.2, 4.0, 5.0), "sun")
        f.plate(at(62, 78) + d * 18, NEAR, d, (2.6, 3.0, 6.4), "sun")
    # ground: surface and grains, pebbles standing on it
    for s in (-1, 1):
        for i in range(8):
            f.plate(at(s * (67 + 5.8 * i), 2 + math.sin(i)), NEAR, RIGHT, (4.6, 22.0, 5.6), "ground")
        for r in range(6):
            for i in range(5 + r):
                x = 108 - 10.5 * i - 3 * (r % 2)
                f.plate(at(s * x, -9 - 10 * r, 2 * math.sin(3 * i + r)), NEAR, W.unit(UP + RIGHT * math.sin(i + r)), (2.6, 3.0, 2.6), "dry earth")
        shape(f, [(74, 6), (71, 13), (76, 20), (88, 22), (98, 17), (100, 9), (94, 6)] if s > 0 else [(-74, 6), (-71, 12), (-78, 18), (-92, 19), (-99, 12), (-97, 6)], 0, 0, 1.0, "pebble", 6.0, 4.2)
    chain(f, ((0, -66, 0), (2, -78, 0), (-2, -92, 0)), 4.0, 2.0, "root", 3.0, step=5.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SkylightInTheSand": (skylight_in_the_sand, "A living stone cut open: light through the window of its flat top, down to the green lining under the ground.", "Bury the house, keep the roof. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
