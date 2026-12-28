#!/usr/bin/env python3
"""Four fruits cut across: an orange, an apple with a star in it, a star fruit and a sweet pepper."""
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



def how_many_rooms(seed=0):
    """Four fruits cut across, two over two: an orange with its ten wedges; an apple with the five-pointed star of its core
    and a pip in each point; a star fruit; and a sweet pepper with three lobes, thin walls between and seeds in the middle."""
    f = Figure()
    # orange
    ox, oy = -56.0, 54.0
    for i in range(38):
        a = TAU * i / 38
        f.plate(at(ox + 45 * math.cos(a), oy + 45 * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (6.0, 8.0, 7.0), "peel")
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        c, s = math.cos(a), math.sin(a)
        P = ((8, 0), (20, -4.4), (33, -8.2), (38, -5), (39, 0), (38, 5), (33, 8.2), (20, 4.4))
        shape(f, [(p * c - q * s, p * s + q * c) for p, q in P], ox, oy, 1.0, "wedge", 2.0, 3.4)
    # apple
    ox, oy = 56.0, 54.0
    pr = [((43 + 0.8 * math.cos(5 * (a - math.pi / 2))) * math.cos(a), (43 + 0.8 * math.cos(5 * (a - math.pi / 2))) * math.sin(a)) for a in [TAU * i / 40 for i in range(40)]]
    rim(f, [(ox + x, oy + y) for x, y in pr], "skin", 5.4, 8.0, step=6.4)
    star = []
    for i in range(10):
        a = math.pi / 2 + TAU * i / 10
        r = 30 if i % 2 == 0 else 14
        star.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    rim(f, star, "wall of the core", 3.4, 6.0, step=5.0)
    for i in range(5):
        a = math.pi / 2 + TAU * i / 5
        f.plate(at(ox + 16 * math.cos(a), oy + 16 * math.sin(a), 6), NEAR, at(math.cos(a), math.sin(a)), (4.6, 4.0, 9.0), "pip")
    for i in range(20):
        a = TAU * (i + 0.5) / 20
        f.plate(at(ox + 34 * math.cos(a), oy + 34 * math.sin(a), -1), NEAR, at(math.cos(a), math.sin(a)), (2.0, 3.0, 3.4), "fleck in the flesh")
    # star fruit
    ox, oy = -56.0, -58.0
    P = []
    for i in range(5):
        a = math.pi / 2 + TAU * i / 5
        for da, r in ((-0.628, 23), (-0.13, 41), (0.13, 41)):
            P.append((r * math.cos(a + da), r * math.sin(a + da)))
    shape(f, P, ox, oy, 1.0, "five-winged slice", 2.0, 3.7, holes=tuple((15 * math.cos(math.pi / 2 + TAU * i / 5), 15 * math.sin(math.pi / 2 + TAU * i / 5), 5.4) for i in range(5)))
    for i in range(5):
        a = math.pi / 2 + TAU * i / 5
        f.plate(at(ox + 15 * math.cos(a), oy + 15 * math.sin(a), 3), NEAR, at(math.cos(a), math.sin(a)), (3.4, 4.0, 6.0), "seed")
    # pepper
    ox, oy = 56.0, -58.0
    R = lambda a: 38 + 7 * abs(math.cos(1.5 * (a - math.pi / 2))) - 4
    rim(f, [(ox + R(a) * math.cos(a), oy + R(a) * math.sin(a)) for a in [TAU * i / 45 for i in range(45)]], "wall of the pepper", 7.0, 9.0, step=6.4)
    for i in range(3):
        a = math.pi / 2 + math.pi / 3 + TAU * i / 3
        c, s = math.cos(a), math.sin(a)
        chain(f, ((ox + 31 * c, oy + 31 * s, 0), (ox + 15 * c, oy + 15 * s, 0)), 3.4, 3.4, "thin wall between rooms", 6.0, step=5.0)
        for b, r in ((-0.62, 14), (-0.25, 20), (0.25, 20), (0.62, 14), (-0.45, 23), (0.45, 23)):
            f.plate(at(ox + r * math.cos(a + b), oy + r * math.sin(a + b), 2), NEAR, at(math.cos(a), math.sin(a)), (4.0, 3.4, 4.4), "seed")
    orb(f, ox, oy, 0, 9.0, "seed cushion", 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HowManyRooms": (how_many_rooms, "Four fruits cut across: an orange, an apple with a star in it, a star fruit and a sweet pepper.", "Somebody in every one. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
