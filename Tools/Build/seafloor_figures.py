#!/usr/bin/env python3
"""The sea floor being made at a ridge, and moving off to both sides."""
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




def new_ground(seed=0):
    """Where the sea floor is made: a slab of ocean floor in slices, split along the middle by a ridge with a notch in
    it; from below hot rock comes up in a broad stream, and turns off to both sides under the slab; above, two heavy
    arrows pointing apart; the slices get thicker and lie lower the further they are from the ridge."""
    f = Figure()
    for s in (-1.0, 1.0):
        for k in range(9):                                                # the floor, slice by slice
            x = s * (13.0 + 10.4 * k)
            top = 26.0 - 7.0 * math.sqrt(k)
            deep = 7.0 + 3.0 * k
            n = max(1, round(deep / 6.0))
            for i in range(n):
                f.plate(at(x, top - deep * (i + 0.5) / n, 34.0), NEAR, UP, (9.4, 3.4, deep / n * 0.92), "floor's edge")
            for j in range(9):
                f.plate(at(x, top + 1.6, 30.0 - 8.4 * j), UP, NEAR, (9.4, 3.0, 7.8), "sea floor")
        for j in range(9):                                                # the lip of the ridge
            f.plate(at(s * 8.4, 30.0, 30.0 - 8.4 * j), W.unit(UP * 0.8 - RIGHT * 0.6 * s), NEAR, (8.0, 3.4, 7.8), "ridge")
        for r in range(4):                                                # the hot rock, up and away to the side
            q = 5.0 * r
            pts = [(s * (4.4 + q), -92.0, 34.0), (s * (4.4 + q), -30.0 - 1.6 * q, 34.0), (s * (12.0 + 1.3 * q), -14.0 - 1.9 * q, 34.0), (s * (30.0 + q), -17.0 - 2.2 * q, 34.0), (s * 92.0, -30.0 - 2.0 * q, 34.0)]
            if r in (0, 3):
                chain(f, pts, 4.4, 4.4, "hot rock", 3.4, step=7.6)
        for y in (-74.0, -48.0):                                          # two chevrons pointing up in the stream
            f.plate(at(s * 10.4, y, 34.0), NEAR, W.unit(UP - RIGHT * s), (3.6, 3.4, 9.6), "rising")
        for x0, x1, y0, y1, w, h in ((22.0, 66.0, 62.0, 62.0, 9.0, 24.0), (58.0, 76.0, -44.5, -47.5, 4.4, 9.0)):
            z = 0.0 if w > 6 else 36.0
            chain(f, ((s * x0, y0, z), (s * x1, y1, z)), w, w, "arrow", 4.0, step=6.4)
            for k in range(3):                                            # its head, in columns that shrink to the point
                x = x1 + (k + 0.5) * h / 3.0
                f.plate(at(s * x, y1 - 0.12 * (x - x1) * (w < 6), z), NEAR, UP, (h / 3.0 * 0.92, 4.0, h * (1.2 - 0.36 * k)), "arrowhead")
    for j in range(6):                                                    # lava standing in the notch
        f.plate(at(0.0, 18.0 + 2.0 * (j % 2), 30.0 - 12.0 * j), UP, NEAR, (6.0, 4.0, 10.6), "lava")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NewGround": (new_ground, "The sea floor being made at a ridge, and moving off to both sides.", "As fast as a fingernail grows, and it has moved the continents. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
