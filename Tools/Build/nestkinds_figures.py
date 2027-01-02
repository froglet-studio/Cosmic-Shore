#!/usr/bin/env python3
"""Four nests made with a beak: a weaver's hanging bag, an ovenbird's clay oven, a cup in a fork and an eagle's heap of sticks."""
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




def four_nests(seed=0):
    """Four nests made with a beak, two above two: a weaver bird under its long-necked woven bag hung from a bough; an
    ovenbird's round clay oven on a post with a doorway in its side; a cup in a fork with three chicks gaping; and an
    eagle standing on its heap of sticks at the top of a dead tree."""
    f = Figure()
    # weaver
    ox, oy = -58.0, 56.0
    chain(f, ((ox - 48, oy + 42, 0), (ox - 10, oy + 48, 0), (ox + 40, oy + 44, 0)), 6.0, 5.0, "bough", 7.0, step=6.0)
    out = ((-4, 40), (-9, 30), (-24, 18), (-30, 0), (-24, -16), (-10, -20), (-2, -8), (4, -8), (5, -34), (18, -34), (18, -4), (14, 14), (4, 28), (3, 40))
    rim(f, [(ox + x, oy + y) for x, y in out], "woven wall", 4.4, 9.0, step=5.2)
    for k in range(7):
        for j in range(5):
            x, y = -22 + 7.4 * j + 3.6 * (k % 2), -14 + 6.6 * k
            inside = (x + 6) ** 2 / 20 ** 2 + (y - 2) ** 2 / 18 ** 2 < 1
            if inside:
                a = 0.75 if (j + k) % 2 else -0.75
                f.plate(at(ox + x, oy + y), NEAR, at(math.cos(a), math.sin(a)), (2.6, 4.0, 8.4), "weave")
    bx, by = ox + 34, oy - 32
    shape(f, ((-12, -8), (-10, 4), (0, 12), (10, 14), (16, 8), (14, 0), (4, -8)), bx, by, 1.0, "weaver bird", 5.0, 3.0, holes=((9, 8, 2.2),))
    bar(f, at(bx + 16, by + 9), at(bx + 24, by + 13), 3.4, 3.0, "bill", 4.4)
    bar(f, at(bx - 11, by - 4), at(bx - 24, by - 14), 5.0, 3.0, "tail", 5.0)
    for d in (2.2, 2.6):
        bar(f, at(bx - 2, by + 6, 3), at(bx - 2, by + 6, 3) + at(math.cos(d), math.sin(d)) * 20, 4.8, 2.6, "wing", 5.0)
    # ovenbird
    ox, oy = 60.0, 52.0
    bar(f, at(ox, oy - 24), at(ox, oy - 48), 10.0, 10.0, "post", 7.0)
    for r in range(9):                                                   # clay dome, its doorway left dark
        y = -14 + 6.4 * r
        w = 37 * math.sqrt(max(0.0, 1 - (max(0.0, y + 4) / 47) ** 2))
        m = max(2, round(2 * w / 8.4))
        for i in range(m):
            x = -w + 2 * w * (i + 0.5) / m
            if (y < 14 and -2 < x < 25) or (14 <= y < 25 and (x - 11.5) ** 2 + (y - 14) ** 2 < 13.5 ** 2):
                continue
            f.plate(at(ox + x, oy + y, 9 * (1 - (x / 40) ** 2) if abs(x) < 40 else 0), NEAR, RIGHT, (5.4, 9.0, 2 * w / m - 0.9), "clay")
    bar(f, at(ox - 40, oy - 20), at(ox + 40, oy - 20), 5.0, 14.0, "clay floor", 7.0)
    bx, by = ox + 10, oy - 6
    shape(f, ((-7, -10), (-9, 0), (-4, 10), (4, 13), (10, 9), (9, 0), (6, -10)), bx, by, 1.0, "ovenbird", 5.0, 2.9, holes=((4, 7, 2.2),))
    bar(f, at(bx + 10, by + 8, 3), at(bx + 20, by + 7, 3), 3.0, 3.0, "bill", 4.6)
    # cup
    ox, oy = -58.0, -78.0
    chain(f, ((ox - 2, oy - 36, 0), (ox, oy - 18, 0)), 8.0, 7.0, "branch", 7.0, step=6.0)
    for s in (-1.0, 1.0):
        chain(f, ((ox, oy - 18, 0), (ox + s * 24, oy - 6, 0), (ox + s * 40, oy + 20, 0), (ox + s * 44, oy + 42, 0)), 6.4, 4.0, "branch", 6.0, step=5.8)
    for k in range(4):
        w = 13 + 5.0 * k
        m = 5 + k
        for i in range(m):
            x = -w + 2 * w * (i + 0.5) / m
            f.plate(at(ox + x, oy - 10 + 6.2 * k, 7), NEAR, at(1, 0.22 * (-1) ** (i + k)), (4.6, 7.0, 2 * w / m + 1.0), "cup of grass")
    for k, x in enumerate((-17, 0, 17)):
        n = 9
        y = 24 + (4 if k == 1 else 0)
        orb(f, ox + x, oy + y - 6, 0.0, 6.0, "chick")
        for d in (0.95, 2.19):
            bar(f, at(ox + x, oy + y), at(ox + x, oy + y) + at(math.cos(d), math.sin(d)) * 15, 4.0, 5.0, "open beak", 4.8)
    # eagle
    ox, oy = 58.0, -78.0
    chain(f, ((ox - 2, oy - 40, 0), (ox, oy - 14, 0)), 11.0, 10.0, "dead tree", 9.0, step=6.4)
    bar(f, at(ox + 3, oy - 30), at(ox + 30, oy - 20), 4.4, 5.0, "dead branch", 5.6)
    rng = np.random.default_rng(4)
    for k in range(5):
        w = 24 + 5.0 * k
        m = 4 + k // 2
        for i in range(m):
            x = -w + 2 * w * (i + 0.5) / m
            a = rng.uniform(-0.4, 0.4)
            u = at(math.cos(a), math.sin(a))
            c = at(ox + x, oy - 14 + 5.6 * k, 5 * (-1) ** (i + k))
            bar(f, c - u * (w / m + 4), c + u * (w / m + 4), 3.6, 4.4, "stick", 6.4)
    bx, by = ox - 4, oy + 38
    shape(f, ((-12, -20), (-15, 0), (-10, 14), (0, 22), (10, 18), (12, 2), (6, -20)), bx, by, 1.0, "eagle", 7.0, 3.6)
    shape(f, ((-9, -6), (-9, 5), (-1, 10), (8, 7), (17, 2), (17, -8), (12, -3), (4, -7)), bx + 5, by + 28, 1.0, "eagle's head", 6.0, 2.9, holes=((2, 3, 2.2),))
    for z in (6.0, -4.0):
        chain(f, ((bx - 10, by + 14, z), (bx - 20, by - 2, z), (bx - 26, by - 22, z)), 7.0, 4.4, "folded wing", 3.0, step=5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoHandsNeeded": (four_nests, "Four nests made with a beak: a weaver's hanging bag, an ovenbird's clay oven, a cup in a fork and an eagle's heap of sticks.", "Every one of these builders has two feet and one tool. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
