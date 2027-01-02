#!/usr/bin/env python3
"""Four ways to eat: a pelican with a pouch, a snake round an egg, a butterfly through a straw and a whale with a sieve."""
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




def nobody_uses_a_fork(seed=0):
    """Four ways to eat, two above two: a pelican's pouch full of fish; a snake with its jaws right round an egg; a
    butterfly with its long tongue down a flower; and a great whale, mouth open, sieving a cloud of krill through
    its fringe."""
    f = Figure()
    # pelican
    ox, oy = -58.0, 50.0
    shape(f, ((-34, 0), (-28, 12), (-10, 14), (4, 8), (6, -4), (-8, -14), (-26, -10)), ox - 8, oy - 8, 1.0, "pelican", 7.0, 3.6)
    chain(f, ((ox - 6, oy + 2, 0), (ox + 2, oy + 16, 0), (ox - 6, oy + 28, 0), (ox - 2, oy + 38, 0)), 6.4, 5.4, "neck", 6.0, step=5.0)
    shape(f, ((-8, -5), (-8, 5), (0, 8), (8, 4), (8, -5)), ox + 2, oy + 40, 1.0, "head", 7.0, 2.8, holes=((2, 1, 2.1),))
    chain(f, ((ox + 11, oy + 41, 0), (ox + 32, oy + 38, 0), (ox + 54, oy + 34, 0)), 4.4, 3.4, "long bill", 6.0, step=5.6)
    rim(f, [(ox + x, oy + y) for x, y in ((8, 34), (10, 20), (20, 8), (34, 8), (46, 18), (54, 30))], "pouch", 4.0, 8.0, closed=False, step=5.2)
    for x, y in ((26, 26), (36, 19), (22, 16)):
        shape(f, ((7, 0), (1, 3.4), (-5, 1), (-9, 4), (-9, -4), (-5, -1), (1, -3.4)), ox + x, oy + y, 1.0, "fish", 5.0, 2.4)
    for x in (-18, -10):
        bar(f, at(ox + x, oy - 23), at(ox + x, oy - 34), 3.6, 4.0, "leg", 4.8)
        bar(f, at(ox + x - 3, oy - 36), at(ox + x + 9, oy - 36), 2.8, 7.0, "webbed foot", 4.8)
    bar(f, at(ox - 42, oy - 9), at(ox - 51, oy - 13), 6.0, 4.0, "tail", 4.8)
    # snake and egg
    ox, oy = 58.0, 50.0
    n = 18
    shape(f, [(17 * math.cos(TAU * i / n), 21 * math.sin(TAU * i / n)) for i in range(n)], ox + 26, oy + 8, 1.0, "egg", 9.0, 3.6)
    for s in (-1.0, 1.0):
        chain(f, ((ox + 0, oy + 8 + 5 * s, 4), (ox + 8, oy + 8 + 22 * s, 4), (ox + 20, oy + 8 + 28 * s, 4)), 6.0, 4.6, "jaw stretched round it", 8.0, step=4.8)
    orb(f, ox + 5, oy + 31, 4.0, 4.4, "eye")
    chain(f, ((ox - 2, oy + 8, 0), (ox - 14, oy + 10, 0), (ox - 26, oy + 18, 0), (ox - 38, oy + 12, 0), (ox - 44, oy - 2, 0), (ox - 36, oy - 16, 0), (ox - 18, oy - 20, 0), (ox - 2, oy - 26, 0), (ox + 14, oy - 34, 0), (ox + 32, oy - 32, 0), (ox + 46, oy - 24, 0)), 9.0, 3.4, "snake", 9.0, step=5.4)
    # butterfly
    ox, oy = -68.0, -74.0
    shape(f, ((2, 6), (-8, 28), (-28, 40), (-38, 32), (-30, 12), (-10, 2)), ox + 4, oy + 6, 1.0, "wing", 3.0, 3.6)
    shape(f, ((0, 0), (-18, 2), (-34, -8), (-30, -20), (-14, -18)), ox + 4, oy + 6, 1.0, "wing", 3.0, 3.5)
    chain(f, ((ox - 14, oy - 14, 5), (ox + 2, oy + 6, 5), (ox + 12, oy + 16, 5)), 4.0, 5.0, "butterfly", 5.0, step=4.8)
    orb(f, ox + 16, oy + 21, 5.0, 4.4, "head")
    for d in (1.0, 1.45):
        chain(f, ((ox + 18, oy + 25, 5), (ox + 18 + 18 * math.cos(d), oy + 25 + 18 * math.sin(d), 5)), 1.8, 2.8, "feeler", 2.2, step=5.0)
    chain(f, ((ox + 20, oy + 19, 4), (ox + 30, oy + 18, 3), (ox + 38, oy + 8, 1), (ox + 39, oy - 10, 0)), 2.2, 1.9, "long tongue", 2.4, step=4.8)
    for x0, x1 in ((-4, -15), (4, 15)):
        chain(f, ((ox + 39 + x0, oy - 26, 0), (ox + 39 + x0 * 1.6, oy - 8, 0), (ox + 39 + x1, oy + 4, 0)), 4.4, 5.0, "deep flower", 6.0, step=5.0)
    chain(f, ((ox + 39, oy - 29, 0), (ox + 38, oy - 46, 0)), 3.6, 3.6, "stem", 4.0, step=5.2)
    bar(f, at(ox + 37, oy - 40), at(ox + 24, oy - 32), 5.0, 2.8, "leaf", 5.0)
    for x, y in ((2, -2), (8, 4), (-2, -8)):
        bar(f, at(ox + x + 3, oy + y + 2, 6), at(ox + x + 18, oy + y - 6, 5), 1.8, 2.0, "leg", 4.8)
    # whale
    ox, oy = 66.0, -72.0
    shape(f, ((-54, 10), (-44, 4), (-26, 14), (-4, 22), (20, 24), (40, 18), (46, 12), (24, 12), (4, 4), (-2, -4), (8, -14), (26, -22), (40, -20), (34, -30), (10, -32), (-12, -24), (-30, -8), (-46, -2)), ox - 2, oy, 1.0, "whale", 9.0, 3.8, holes=((-4, 11, 2.6),))
    for k in range(6):
        x = 6 + 6.0 * k
        bar(f, at(ox + x, oy + 9 + 0.3 * k), at(ox + x + 1, oy - 4 + 0.8 * k), 2.0, 5.0, "fringe", 4.8)
    for s in (-1.0, 1.0):
        bar(f, at(ox - 55, oy + 6), at(ox - 64, oy + 6 + s * 12), 6.0, 4.0, "tail fluke", 4.8)
    rng = np.random.default_rng(5)
    for i in range(15):
        x, y = ox + 34 + 9.0 * (i % 4) + rng.uniform(-2, 2), oy - 12 + 8.0 * (i // 4) + rng.uniform(-2, 2)
        a = rng.uniform(-0.5, 0.5)
        f.plate(at(x, y), NEAR, at(math.cos(a), math.sin(a)), (2.2, 2.6, 5.0), "krill")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyUsesAFork": (nobody_uses_a_fork, "Four ways to eat: a pelican with a pouch, a snake round an egg, a butterfly through a straw and a whale with a sieve.", "The washing up is nothing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
