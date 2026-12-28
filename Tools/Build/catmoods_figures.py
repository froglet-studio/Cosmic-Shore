#!/usr/bin/env python3
"""Four cats and their moods: greeting with its tail up, frightened with its back humped, at ease as a loaf, and stalking flat to the ground."""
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




def four_cats(seed=0):
    """Four cats and what each is telling you, two above two: pleased to see you, walking with its tail straight up and
    hooked at the tip; frightened, back humped high, fur on end and tail like a bottle brush; at ease, sat down as a loaf
    with its tail round it; and hunting, flat to the ground with its hindquarters up and its tail out behind."""
    f = Figure()

    def face(ox, oy, k=1.0, flat=False):
        ears = ((-10, 4), (-15, 8), (-6, 9), (6, 9), (15, 8), (10, 4)) if flat else ((-10, 4), (-10, 16), (-3, 9), (3, 9), (10, 16), (10, 4))
        shape(f, ears + ((9, -6), (4, -10), (-4, -10), (-9, -6)), ox, oy, 1.14 * k, "face", 4.0, 2.9, holes=((-4.6, 1, 2.0), (4.6, 1, 2.0)))
        for s in (-1.0, 1.0):
            for q in (-0.12, 0.16):
                bar(f, at(ox + s * 9 * k, oy - 4), at(ox + s * 19 * k, oy - 4 - 10 * q), 1.0, 1.6, "whisker", 4.6)
    # pleased
    ox, oy = -58.0, 26.0
    shape(f, ((-26, 8), (-12, 11), (10, 10), (20, 14), (24, 4), (18, -6), (-22, -6), (-28, 0)), ox, oy, 1.0, "cat", 6.0, 3.8)
    for x, d in ((-24, -3), (-16, 3), (10, -3), (18, 4)):
        chain(f, ((ox + x, oy - 7, 0), (ox + x + d, oy - 28, 0)), 5.4, 4.4, "leg", 5.0, step=5.2)
    chain(f, ((ox - 26, oy + 12, 0), (ox - 28, oy + 34, 0), (ox - 26, oy + 54, 0), (ox - 18, oy + 62, 0), (ox - 12, oy + 56, 0)), 5.4, 4.4, "tail", 6.0, step=5.2)
    face(ox + 26, oy + 24)
    # frightened
    ox, oy = 60.0, 26.0
    hump = ((-24, -4), (-22, 14), (-12, 28), (0, 33), (12, 28), (20, 14), (22, 2), (12, 0), (4, 8), (-6, 8), (-14, -4))
    shape(f, hump, ox, oy, 1.0, "cat", 6.0, 3.8)
    for i in range(8):
        a = 2.75 - 0.32 * i
        p = at(ox - 1 + 25 * math.cos(a), oy + 10 + 25 * math.sin(a))
        bar(f, p, p + at(math.cos(a), math.sin(a)) * 9.0, 2.0, 2.4, "fur on end", 4.6)
    for x, d in ((-22, -1), (-15, 1), (14, -1), (21, 1)):
        chain(f, ((ox + x, oy - 4, 0), (ox + x + d, oy - 28, 0)), 4.6, 4.0, "leg", 5.0, step=5.2)
    chain(f, ((ox - 27, oy + 6, 0), (ox - 38, oy + 20, 0), (ox - 42, oy + 52, 0)), 7.0, 10.0, "tail", 8.0, step=6.4)
    for i in range(5):
        y = oy + 14 + 7.6 * i
        for s in (-1.0, 1.0):
            bar(f, at(ox - 40 + s * 6, y + 6), at(ox - 40 + s * 13, y + 9), 1.8, 2.4, "fur on end", 4.6)
    face(ox + 30, oy + 10, 0.92, True)
    # at ease
    ox, oy = -58.0, -66.0
    shape(f, ((-32, -14), (-37, -2), (-32, 10), (-16, 17), (6, 15), (22, 8), (30, -4), (30, -14)), ox, oy, 1.0, "cat", 6.0, 3.8)
    face(ox + 27, oy + 25)
    chain(f, ((ox - 34, oy - 18, 5), (ox - 10, oy - 21, 7), (ox + 14, oy - 20, 7), (ox + 28, oy - 14, 5)), 5.0, 4.4, "tail", 5.0, step=5.2)
    # hunting
    ox, oy = 58.0, -68.0
    shape(f, ((-26, -10), (-28, 6), (-20, 15), (-8, 12), (6, 2), (22, 0), (24, -10)), ox, oy, 1.0, "cat", 6.0, 3.8)
    face(ox + 30, oy + 6, 0.92, True)
    bar(f, at(ox + 20, oy - 14), at(ox + 42, oy - 14), 4.4, 5.0, "leg", 5.0)
    bar(f, at(ox - 28, oy - 14), at(ox - 10, oy - 14), 5.0, 5.0, "leg", 5.0)
    chain(f, ((ox - 30, oy - 2, 0), (ox - 40, oy + 2, 0), (ox - 46, oy + 14, 0), (ox - 42, oy + 24, 0)), 4.6, 4.0, "tail", 5.0, step=5.0)
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourMoodsOneCat": (four_cats, "Four cats and their moods: greeting with its tail up, frightened with its back humped, at ease as a loaf, and stalking flat to the ground.", "Only one of them would like to be picked up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
