#!/usr/bin/env python3
"""Four that like the rain: a duck, a frog, a snail and an earthworm, each under a cloud."""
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




def lovely_weather(seed=0):
    """Rain, and four that like it, two above two, each under its own cloud and drops: a duck with its head up; a frog
    sitting with its throat puffed out; a snail stretched out and on its way; and a worm come up out of the ground."""
    f = Figure()

    def rain(ox, oy, xs):
        for x, y, r in ((-18, 0, 7.5), (-6, 5, 9.5), (8, 4, 9.0), (20, 0, 7.0)):
            orb(f, ox + x, oy + y, 0.0, r, "cloud", 7.0)
        for i, x in enumerate(xs):
            for j in range(2):
                y = oy - 15 - 14 * j - 5 * (i % 2)
                bar(f, at(ox + x + 1, y), at(ox + x - 1, y - 7), 2.0, 2.4, "rain", 4.6)
    # duck
    ox, oy = -58.0, 34.0
    shape(f, ((-34, 14), (-24, 4), (-10, 6), (6, 4), (16, 8), (22, 0), (20, -12), (6, -20), (-16, -18), (-28, -6)), ox, oy, 1.0, "duck", 11.0, 3.6)
    shape(f, ((6, 4), (16, 8), (20, 14), (27, 24), (22, 33), (12, 34), (4, 27), (6, 16)), ox, oy, 1.0, "head", 9.0, 3.0, holes=((16, 27, 2.2),))
    for d in (0.55, 0.2):
        bar(f, at(ox + 26, oy + 28), at(ox + 26 + 13 * math.cos(d), oy + 28 + 13 * math.sin(d)), 3.2, 5.0, "bill", 4.8)
    for x in (-8, 4):
        bar(f, at(ox + x, oy - 20), at(ox + x, oy - 28), 2.6, 3.0, "leg", 4.4)
        bar(f, at(ox + x - 1, oy - 29), at(ox + x + 10, oy - 29), 2.6, 6.0, "webbed foot", 5.0)
    rain(ox - 8, oy + 64, (-24, -12, 0, 12))
    # frog
    ox, oy = 58.0, 30.0
    shape(f, ((-32, -18), (-28, -2), (-12, 10), (2, 20), (8, 27), (16, 27), (20, 20), (30, 14), (28, 6), (14, 0), (14, -10), (4, -18)), ox, oy, 1.0, "frog", 11.0, 3.5, holes=((12, 21, 2.3),))
    n = 12
    shape(f, [(12 * math.cos(TAU * i / n), 11 * math.sin(TAU * i / n)) for i in range(n)], ox + 20, oy - 3, 1.0, "puffed throat", 16.0, 3.0)
    chain(f, ((ox - 28, oy - 6, 5), (ox - 8, oy - 1, 6), (ox - 26, oy - 21, 6), (ox - 8, oy - 24, 6)), 5.0, 3.6, "folded leg", 5.0, step=4.8)
    chain(f, ((ox + 10, oy - 12, 5), (ox + 8, oy - 24, 5), (ox + 19, oy - 25, 5)), 3.8, 3.0, "front leg", 4.0, step=4.8)
    rain(ox - 4, oy + 68, (-24, -12, 0, 12, 24))
    # snail
    ox, oy = -58.0, -92.0
    pts = []
    for i in range(27):
        a = 0.52 * i
        r = 3.0 + 1.38 * i * 0.6
        pts.append((ox - 4 + r * math.cos(a), oy + 19 + r * math.sin(a), 0))
    chain(f, pts, 3.4, 6.4, "shell", 8.0, step=4.6)
    shape(f, ((-46, -6), (-20, 0), (18, 0), (28, 6), (32, 18), (42, 20), (46, 12), (40, -2), (30, -7)), ox, oy - 2, 1.0, "snail", 8.0, 3.1)
    for d in (0.5, 1.1):
        o = at(ox + 40, oy + 18)
        u = at(math.cos(d), math.sin(d))
        bar(f, o, o + u * 14, 1.9, 2.2, "eye stalk", 4.6)
        f.plate(o + u * 16, NEAR, UP, (3.6, 3.6, 3.6), "eye")
    rain(ox + 2, oy + 72, (-26, -14, 14, 26))
    # worm
    ox, oy = 58.0, -92.0
    for r in range(2):
        bar(f, at(ox - 54, oy - 7 - 8 * r), at(ox + 54, oy - 7 - 8 * r), 6.4, 9.0, "wet ground", 6.6)
    wp = ((-36, -2), (-34, 3), (-27, 10), (-15, 9), (-7, 1), (4, 1), (13, 9), (24, 12), (34, 6), (46, 3))
    chain(f, [(ox + x, oy + y, 2) for x, y in wp], 7.6, 6.0, "worm", 7.6, step=4.4)
    f.plate(at(ox - 1, oy + 1.5, 3), NEAR, RIGHT, (11.0, 10.0, 9.0), "saddle")
    rain(ox + 4, oy + 72, (-24, -12, 0, 12, 24))
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LovelyWeather": (lovely_weather, "Four that like the rain: a duck, a frog, a snail and an earthworm, each under a cloud.", "Everybody else went indoors. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
