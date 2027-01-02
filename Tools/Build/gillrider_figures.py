#!/usr/bin/env python3
"""A fish with its gill cover lifted, and a piece of its gill very large with tiny young mussels clamped to it."""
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


def ringof(f, cx, cy, R, part, w=4.4, th=12.0, step=6.2):
    n = round(TAU * R / step)
    for i in range(n):
        a = TAU * i / n
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(cx, cy) + d * R, NEAR, np.cross(d, NEAR), (w, th, TAU * R / n * 0.93), part)



def takes_a_bus_upstream():
    """How a river mussel's young get about: above, a fish side on, facing left, its gill cover lifted to show the red comb of its gills; below, in a round frame, a piece of the comb very large, three long gill blades side by side fringed with short folds, and two tiny two-shelled mussels each clamped on a blade like a clothes peg."""
    f = Figure()
    ox, oy = 4, 62
    T = [(-94, 2), (-82, 15), (-60, 25), (-30, 30), (4, 28), (38, 16), (62, 8), (82, 24), (94, 28), (86, 0), (94, -26), (82, -22), (62, -5), (38, -14), (4, -25), (-30, -28), (-60, -22), (-82, -11)]
    rim(f, [(ox + x, oy + y) for x, y in T], "fish", 5.0, 11.0, step=5.6)
    ringof(f, ox - 72, oy + 6, 4.4, "eye", 3.0, 7.0, 3.6)
    f.plate(at(ox - 72, oy + 6, 0), NEAR, UP, (2.8, 4.0, 2.8), "eye")
    chain(f, ((ox - 90, oy - 3, 0), (ox - 78, oy - 5, 0)), 2.6, 2.6, "mouth", 6.0, step=4.6)
    chain(f, ((ox - 56, oy + 15, 0), (ox - 60, oy + 1, 0), (ox - 54, oy - 13, 0)), 3.4, 3.4, "gill cover", 8.0, step=4.8)
    for i in range(6):
        y = 13 - 5.0 * i
        chain(f, ((ox - 51, oy + y, 0), (ox - 36 + 2.0 * math.sin(math.pi * i / 5), oy + y - 1.5, 0)), 2.8, 2.4, "gill", 6.0, step=4.8)
    chain(f, ((ox - 22, oy + 35, 0), (ox - 6, oy + 44, 0), (ox + 14, oy + 40, 0), (ox + 26, oy + 26, 0)), 3.4, 3.0, "back fin", 4.0, step=5.2)
    chain(f, ((ox - 6, oy + 2, 2), (ox + 8, oy - 6, 2), (ox + 14, oy + 5, 2), (ox - 4, oy + 5, 2)), 3.0, 3.0, "side fin", 4.0, step=4.8)
    cx, cy, R = 0, -58, 54
    ringof(f, cx, cy, R, "round frame", 4.4, 12.0, 6.2)
    chain(f, ((ox - 50, 40, 0), (-44, -20, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    chain(f, ((ox - 36, 40, 0), (-14, -3, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    for i, x in enumerate((-31, 0, 31)):
        h = math.sqrt(47 ** 2 - x * x)
        chain(f, ((x, cy + h - 1, 0), (x, cy - h + 1, 0)), 3.4, 3.4, "gill blade", 7.0, step=5.0)
        n = int(2 * h / 9)
        for j in range(n):
            y = cy + h - 5 - 9 * j
            if any(abs(x - a) < 2 and abs(y - b) < 19 for a, b in ((-31, -48), (31, -70), (0, -100))):
                continue
            for s in (-1, 1):
                f.plate(at(x + s * 6.0, y, 0), NEAR, RIGHT, (2.2, 5.0, 7.0), "fold of the gill")
    for x, y in ((-29, -48), (31, -70)):
        for s in (-1, 1):
            P = [(s * 2.6, 13), (s * 9, 12), (s * 15, 4), (s * 15.5, -5), (s * 9, -12), (s * 2.2, -13), (s * 5.5, -5), (s * 5.5, 5)]
            shape(f, P, x, y, 1.0, "young mussel's shell", 2.0, 4.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TakesABusUpstream": (takes_a_bus_upstream, "A fish with its gill cover lifted, and a piece of its gill very large with tiny young mussels clamped to it.", "Cannot swim a stroke, moves house by fish. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
