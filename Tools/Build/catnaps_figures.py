#!/usr/bin/env python3
"""A cat's day, four ways to sleep: curled up, sat like a loaf, on its back and draped along a bough."""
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




def busy_day(seed=0):
    """A cat's busy day, four ways it sleeps, two above two: curled in a ring with its tail over its nose; sat like a loaf
    with its feet tucked in and its eyes shut; flat on its back with four paws in the air; and draped along a bough with
    its legs hanging down."""
    f = Figure()

    def face(x, y, k=1.0, z=0.0, up=1.0, part="cat's face"):
        shape(f, [(a, up * b) for a, b in ((-12, 4), (-14, 18), (-6, 11), (6, 11), (14, 18), (12, 4), (8, -7), (0, -10), (-8, -7))], x, y, k, part, 12.0, 2.9)
        for s in (-1.0, 1.0):                                            # eyes shut: a dark line is a gap, so a raised one
            chain(f, ((x + s * 8 * k, y + up * 2.6 * k, z + 9), (x + s * 5 * k, y + up * 0.6 * k, z + 9), (x + s * 2.4 * k, y + up * 2.4 * k, z + 9)), 1.6, 1.6, "shut eye", 2.0, step=3.6)
            for d in (0.18, -0.12):
                bar(f, at(x + s * 9 * k, y - up * 3 * k, z + 6), at(x + s * 9 * k, y - up * 3 * k, z + 6) + at(s * math.cos(d), math.sin(d)) * 14, 1.2, 1.4, "whisker", 5.0)
    # curled in a ring
    ox, oy = -58.0, 50.0
    n = 22
    for i in range(n):
        a = 0.55 + (TAU - 0.75) * i / (n - 1)
        w = 23.0 * math.sin(math.pi * min(1.0, (i + 3.0) / (n + 1.0))) ** 0.55
        r = 25.0
        u = at(math.cos(a), 0.86 * math.sin(a))
        bar(f, at(ox, oy) + u * (r - 0.5 * w), at(ox, oy) + u * (r + 0.5 * w), 7.6, 10.0, "curled cat", 5.6)
    face(ox + 18, oy + 10, 0.95, 8.0)
    chain(f, ((ox + 26, oy - 20, 7), (ox + 38, oy - 10, 8), (ox + 40, oy + 0, 9)), 5.6, 4.4, "tail over the nose", 5.0, step=4.8)
    # loaf
    ox, oy = 58.0, 46.0
    shape(f, ((-30, -16), (-33, 2), (-26, 15), (-8, 20), (14, 18), (24, 8), (26, -16)), ox - 4, oy, 1.0, "loaf of a cat", 12.0, 3.8)
    face(ox + 18, oy + 21, 1.05, 4.0)
    for x in (8, 18):
        bar(f, at(ox + x - 3, oy - 14, 8), at(ox + x + 5, oy - 14, 8), 4.4, 5.0, "tucked paw", 4.8)
    chain(f, ((ox - 36, oy - 12, 4), (ox - 24, oy - 18, 8), (ox - 4, oy - 19, 9)), 5.0, 4.0, "tail", 4.6, step=4.8)
    # on its back
    ox, oy = -58.0, -78.0
    shape(f, ((-34, -10), (-30, 4), (-12, 12), (10, 11), (24, 4), (26, -10), (8, -16), (-18, -16)), ox - 2, oy, 1.0, "cat on its back", 11.0, 3.6)
    face(ox + 34, oy + 2, 0.95, 4.0, up=-1.0)
    for x, dx, dy in ((-22, -9, 25), (-13, 5, 27), (10, -5, 24), (18, 9, 23)):
        chain(f, ((ox + x, oy + 6, 3), (ox + x + dx, oy + 6 + 0.6 * dy, 4), (ox + x + 0.6 * dx, oy + 6 + dy, 5)), 5.4, 4.4, "leg in the air", 5.0, step=4.8)
        f.plate(at(ox + x + 0.6 * dx + 1, oy + 8 + dy, 5), NEAR, RIGHT, (4.4, 5.4, 7.0), "paw")
    chain(f, ((ox - 34, oy - 10, 0), (ox - 48, oy - 14, 0), (ox - 58, oy - 6, 0)), 5.0, 3.6, "tail", 4.4, step=4.8)
    # on a bough
    ox, oy = 58.0, -72.0
    for x, y, d in ((-48, -4, 2.3), (50, 5, 0.9), (56, 5, -0.5)):
        bar(f, at(ox + x, oy + y), at(ox + x + 17 * math.cos(d), oy + y + 17 * math.sin(d)), 3.0, 3.0, "side twig", 5.0)
    chain(f, ((ox - 62, oy - 6, 0), (ox, oy - 4, 0), (ox + 62, oy + 6, 0)), 7.0, 4.6, "bough", 8.0, step=7.0)
    shape(f, ((-36, 1), (-34, 12), (-18, 18), (8, 16), (20, 10), (22, 1)), ox - 4, oy + 1, 1.0, "cat on a bough", 11.0, 3.5)
    face(ox + 30, oy + 11, 0.95, 8.0)
    for x, L in ((-30, 20), (-20, 31), (8, 30), (17, 19)):
        chain(f, ((ox + x, oy + 4, 8), (ox + x + 5, oy - 0.55 * L, 9), (ox + x + 1, oy - L, 9)), 5.0, 4.2, "hanging leg", 5.0, step=4.8)
        orb(f, ox + x, oy - L - 2, 9.0, 3.0, "limp paw")
    chain(f, ((ox - 40, oy + 5, 6), (ox - 46, oy - 12, 7), (ox - 42, oy - 30, 7), (ox - 34, oy - 38, 7)), 4.6, 3.6, "hanging tail", 4.4, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BusyDay": (busy_day, "A cat's day, four ways to sleep: curled up, sat like a loaf, on its back and draped along a bough.", "Do not wake it. It has a long evening of this. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
