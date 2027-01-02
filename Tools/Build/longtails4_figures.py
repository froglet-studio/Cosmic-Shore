#!/usr/bin/env python3
"""Four birds with more tail than bird: a quetzal, a magpie, a pheasant and a peacock with its train down."""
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



def long_story_behind(seed=0):
    """Four birds with tails longer than themselves, each on its own perch, two over two: a quetzal with two streamers
    hanging down; a magpie side on with a long wedge of a tail; a pheasant walking with a long barred tail behind; and a
    peacock, crest up, its train of eyed feathers laid out on the ground."""
    f = Figure()

    def head_body(ox, oy, s=1.0, crest=False):
        shape(f, [(s * x, y) for x, y in ((-20, -8), (-14, 6), (-2, 14), (6, 18), (10, 26), (18, 29), (25, 25), (27, 19), (22, 14), (18, 2), (8, -9), (-6, -13))], ox, oy, 1.0, "body and round head", 1.0, 3.3, holes=((s * 18, 21, 4.4),))
        f.plate(at(ox + s * 18, oy + 21, 3), NEAR, UP, (3.2, 4.0, 3.2), "eye")
        chain(f, ((ox + s * 26, oy + 21, 0), (ox + s * 34, oy + 18, 0)), 5.0, 2.4, "bill", 4.0, step=4.4)

    def feather(P, w0, w1, part, z=0.0):
        chain(f, [p + (z,) for p in P], w0, w1, part, 2.6, step=5.2)
    # quetzal, upright on a branch
    ox, oy = -52.0, 66.0
    chain(f, ((ox - 38, oy - 20, -6), (ox, oy - 17, -6), (ox + 38, oy - 20, -6)), 6.0, 5.0, "branch", 6.0, step=6.4)
    shape(f, ((-13, -14), (-14, 4), (-8, 18), (-8, 28), (0, 34), (9, 31), (13, 24), (11, 10), (10, -4), (3, -14)), ox, oy, 1.0, "upright bird", 2.0, 3.3, holes=((4, 25, 4.2),))
    f.plate(at(ox + 4, oy + 25, 4), NEAR, UP, (3.2, 4.0, 3.2), "eye")
    chain(f, ((ox + 13, oy + 25, 0), (ox + 19, oy + 23, 0)), 4.4, 2.4, "short bill", 4.0, step=4.4)
    for i in range(4):
        chain(f, ((ox - 4 + 3.6 * i, oy + 32, 2), (ox - 5 + 5.0 * i, oy + 40, 2)), 2.6, 1.6, "crest", 2.4, step=4.4)
    feather(((ox - 7, oy - 13), (ox - 11, oy - 40), (ox - 21, oy - 66), (ox - 36, oy - 84)), 5.4, 3.0, "tail streamer", 3.0)
    feather(((ox - 1, oy - 13), (ox - 1, oy - 44), (ox - 6, oy - 74), (ox - 17, oy - 97)), 5.4, 3.0, "tail streamer", 3.0)
    # magpie
    ox, oy = 62.0, 48.0
    head_body(ox, oy)
    for x in (-3, 5):
        chain(f, ((ox + x, oy - 11, 2), (ox + x + 2, oy - 24, 2)), 2.6, 2.4, "leg", 2.6, step=5.0)
    chain(f, ((ox - 24, oy - 27, 0), (ox + 32, oy - 25, 0)), 5.0, 5.0, "top of a wall", 9.0, step=7.0)
    for k, L in ((0, 48), (1, 42), (2, 33), (-1, 42)):
        feather(((ox - 18, oy - 4 + 2.6 * k), (ox - 18 - 0.92 * L, oy - 4 + 3.8 * k - 0.36 * L)), 3.6, 3.0, "long tail in steps", 1.0 * k)
    # pheasant
    ox, oy = -40.0, -72.0
    chain(f, ((ox - 60, oy - 30, 0), (ox - 10, oy - 28, 0), (ox + 38, oy - 30, 0)), 5.0, 5.0, "ground", 10.0, step=7.0)
    shape(f, ((-24, -2), (-18, 9), (-2, 14), (10, 14), (17, 24), (18, 33), (25, 37), (32, 33), (32, 27), (27, 23), (24, 8), (15, -7), (0, -12), (-16, -9)), ox, oy, 1.0, "plump body, neck and head", 1.0, 3.3, holes=((25, 30, 4.0),))
    f.plate(at(ox + 25, oy + 30, 3), NEAR, UP, (3.0, 4.0, 3.0), "eye")
    chain(f, ((ox + 32, oy + 29, 0), (ox + 38, oy + 26, 0)), 4.6, 2.4, "bill", 4.0, step=4.4)
    chain(f, ((ox + 19, oy + 35, 2), (ox + 13, oy + 40, 2)), 3.0, 2.0, "ear tuft", 2.4, step=4.4)
    for x0, x1 in ((-2, -10), (8, 15)):
        chain(f, ((ox + x0, oy - 10, 2), (ox + 0.5 * (x0 + x1) + 1, oy - 18, 2), (ox + x1, oy - 26, 2)), 3.6, 2.8, "striding leg", 3.0, step=4.8)
    for i in range(15):
        x, y = ox - 25 - 4.4 * i, oy + 3 + 1.5 * i + 0.05 * i * i
        f.plate(at(x, y), NEAR, at(-0.35, 1.0), (3.0, 3.4, 13.0 - 0.75 * i), "bar of the tail")
    chain(f, ((ox - 22, oy + 2, -2), (ox - 55, oy + 13, -2), (ox - 90, oy + 33, -2)), 3.6, 1.8, "long tail", 2.6, step=5.2)
    # peacock, head to the right, train to the left
    ox, oy = 76.0, -34.0
    chain(f, ((ox - 62, oy - 54, 0), (ox + 24, oy - 52, 0)), 5.0, 5.0, "ground", 10.0, step=7.0)
    shape(f, ((-19, -24), (-18, -10), (-6, -3), (4, 6), (7, 22), (7, 32), (14, 37), (21, 33), (21, 27), (17, 22), (16, 4), (10, -16), (-2, -28)), ox, oy, 1.0, "body and long neck", 1.0, 3.3, holes=((14, 30, 4.0),))
    f.plate(at(ox + 14, oy + 30, 3), NEAR, UP, (3.0, 4.0, 3.0), "eye")
    chain(f, ((ox + 21, oy + 30, 0), (ox + 27, oy + 28, 0)), 4.0, 2.2, "bill", 4.0, step=4.4)
    for k in (-1, 0, 1):
        chain(f, ((ox + 13 + 1.5 * k, oy + 36, 2), (ox + 13 + 5.0 * k, oy + 47, 2)), 1.8, 1.4, "crest", 2.0, step=4.4)
        f.plate(at(ox + 13 + 5.4 * k, oy + 49.5, 2), NEAR, UP, (4.0, 3.0, 4.0), "tip of the crest")
    for x0, x1 in ((-4, -7), (4, 8)):
        chain(f, ((ox + x0, oy - 26, 2), (ox + x1, oy - 49, 2)), 3.0, 2.6, "leg", 3.0, step=5.0)
    for i in range(7):
        a = math.radians(196 + 5.0 * i)
        L = 62 - 1.5 * abs(i - 3)
        x0, y0 = ox - 13, oy - 9 - 1.8 * i
        chain(f, ((x0, y0, 1.4 * i), (x0 + 0.86 * L * math.cos(a), y0 + 0.86 * L * math.sin(a), 1.4 * i)), 2.0, 2.0, "feather of the train", 2.2, step=5.4)
        for q in ((0.55, 0.97) if i % 2 == 0 else (0.76,)):
            x, y = x0 + q * L * math.cos(a), y0 + q * L * math.sin(a)
            f.plate(at(x, y, 4 + 1.4 * i), NEAR, at(math.cos(a), math.sin(a)), (6.4, 3.0, 7.4), "eye of a feather")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LongStoryBehind": (long_story_behind, "Four birds with more tail than bird: a quetzal, a magpie, a pheasant and a peacock with its train down.", "Doors are a trouble. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
