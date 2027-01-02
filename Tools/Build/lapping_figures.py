#!/usr/bin/env python3
"""A cat lapping, and how mistletoe gets from tree to tree."""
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


def backwards_spoon():
    """How a cat drinks, its head large and side on over still water: pointed ear, one round eye, whiskers, chin lifted, and the tongue curled back under itself with a column of water drawn up after it from rings on the pool; a paw at the edge."""
    f = Figure()
    H = at(-34.0, 40.0)
    f.plate(H + at(15.0, 8.0, 15.6), NEAR, UP, (11.0, 5.0, 12.0), "eye")
    f.plate(H + at(46.0, 0.0), NEAR, UP, (5.0, 9.0, 8.0), "nose")
    prof = ((-28.0, 10.0), (-33.0, 20.0), (-35.0, 27.0), (-36.0, 32.0), (-37.0, 35.0), (-37.0, 36.0), (-37.0, 36.0), (-37.0, 33.0), (-36.0, 26.0), (-35.0, 16.0), (-33.0, 9.0), (-30.0, 6.0), (-24.0, 4.0))      # the head, nape to nose
    for m, (b, u) in enumerate(prof):
        c = b + (u - b) * (0.42 + 0.2 * (m % 2)) if u - b > 45.0 else u
        for lo, hi in ((b, c), (c, u)):
            if hi - lo > 1.0:
                f.plate(H + at(-36.0 + 6.4 * m, (lo + hi) / 2), NEAR, UP, (5.9, 30.0 - 1.2 * max(0, m - 6), (hi - lo) * 0.98), "head")
    for x, z in ((-16.0, 9.0), (-2.0, -8.0)):                             # ears
        for m, h in enumerate((8.0, 17.0, 25.0, 13.0)):
            f.plate(H + at(x + 6.4 * (m - 1.5), 33.0 + h / 2, z), NEAR, UP, (6.2, 7.0, h), "ear")
    for a in (0.12, -0.1, -0.32):                                        # whiskers
        d = W.unit(at(math.cos(a), math.sin(a)))
        for m in range(4):
            f.plate(H + at(30.0, -14.0, 15.0) + d * (6.0 + 9.4 * m), NEAR, d, (1.9, 2.0, 9.0), "whisker")
    chain(f, ((-68.0, 28.0), (-90.0, 8.0), (-104.0, -24.0)), 44.0, 50.0, "neck", 26.0, 7.0)
    chain(f, ((-86.0, -24.0), (-70.0, -52.0), (-54.0, -70.0)), 20.0, 15.0, "paw", 16.0, 7.0, z=8.0)
    f.plate(at(-46.0, -72.0, 8.0), NEAR, RIGHT, (12.0, 20.0, 20.0), "paw")
    chain(f, ((2.0, 20.0), (13.0, 6.0), (17.0, -14.0), (13.0, -28.0), (3.0, -31.0), (-2.0, -23.0)), 9.0, 7.0, "tongue", 9.0, 5.4)
    for i in range(6):                                                   # the water it pulls up
        w = (7.0, 5.0, 4.4, 5.0, 8.0, 14.0)[i]
        f.plate(at(8.0, -38.6 - 6.4 * i), NEAR, RIGHT, (6.0, w, w), "water")
    for r, n in ((26.0, 14), (46.0, 22)):                                 # rings on the pool
        for m in range(n):
            a = TAU * m / n
            c = at(8.0 + r * math.cos(a), -78.0, 0.62 * r * math.sin(a))
            if float(c @ RIGHT) < -34.0:
                continue
            f.plate(c, UP, W.unit(at(-math.sin(a), 0.0, 0.62 * math.cos(a))), (5.0, 3.0, TAU * r / n * 0.8), "ring")
    for i in range(4):                                                   # the bank it leans from
        f.plate(at(-90.0 + 14.0 * i, -84.0), UP, RIGHT, (52.0, 9.0, 13.2), "bank")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def grows_where_it_was_wiped():
    """How mistletoe gets about, in three pictures on one bough: a thrush at the left with a berry in its bill, in the middle a seed stuck to the bark on its own sticky thread with one root bent into the wood, and at the right a great round ball of forked twigs with paired leaves and berries hanging from the same bough."""
    f = Figure()
    chain(f, ((-104.0, -8.0), (-60.0, -14.0), (-10.0, -20.0), (40.0, -16.0), (104.0, -2.0)), 17.0, 14.0, "bough", 16.0, 7.4)
    e = W.unit(at(0.8, 0.6)); s = np.cross(e, NEAR); o = at(-70.0, 20.0)      # the bird
    for x, c, h in ((-20.0, 0.0, 12.0), (-14.0, 0.0, 18.0), (-8.0, -1.0, 23.0), (-2.0, -1.4, 25.0), (4.0, -1.0, 24.0), (10.0, 0.6, 20.0), (16.0, 3.0, 16.0), (22.0, 4.0, 17.0), (28.0, 4.0, 14.0)):
        f.plate(o + e * x + s * c, NEAR, s, (5.7, 18.0, h), "bird")
    f.plate(o + e * 23.0 + s * 6.0 + NEAR * 11.0, NEAR, e, (4.2, 3.0, 4.2), "eye")
    f.plate(o + e * 36.0 + s * 3.0, NEAR, W.unit(e - s * 0.3), (4.0, 4.0, 11.0), "bill")
    orb(f, *[float((o + e * 45.0) @ q) for q in (RIGHT, UP, NEAR)], 4.6, "berry", 2.4)
    for m in range(4):
        f.plate(o - e * (26.0 + 6.6 * m) + s * 0.5, NEAR, e, (9.0, 5.0, 6.2), "tail")
        f.plate(o + e * (6.0 - 7.0 * m) + s * 1.0 + NEAR * 11.0, NEAR, e, (13.0 - 2.0 * m, 3.0, 6.6), "wing")
    for g in (-1.0, 1.0):
        chain(f, ((-68.0 + 5.0 * g, 6.0), (-67.0 + 5.0 * g, -4.0)), 3.4, 3.4, "leg", 3.4, z=5.0 * g)
    for m, w in enumerate((7.0, 12.0, 13.0, 9.0)):                       # the seed, stuck on, and its first root bent into the bark
        f.plate(at(-22.0 + 5.4 * (m - 1.5), -3.0, 6.0), NEAR, UP, (5.0, 12.0, w), "seed")
    chain(f, ((-11.0, -1.0), (-4.0, 4.0), (1.0, -2.0), (2.0, -9.0)), 3.6, 5.0, "seed", 4.0, 4.6, z=8.0)
    def fork(p, d, L, k):
        q = p + d * L
        bar(f, p, q, 3.0, 3.0, "twig", 6.0)
        if k == 0:
            r = W.unit(np.cross(d, NEAR))
            for g in (-1.0, 1.0):
                f.plate(q + W.unit(d + r * 0.8 * g) * 6.0, NEAR, W.unit(d + r * 0.8 * g), (5.6, 3.0, 12.0), "leaf")
            f.plate(q + d * 4.0 + NEAR * 3.0, NEAR, d, (4.6, 4.6, 4.6), "berry")
            return
        r = W.unit(np.cross(d, NEAR))
        for g in (-1.0, 1.0):
            fork(q, W.unit(d + r * 0.62 * g + NEAR * 0.2 * g), L * 0.9, k - 1)
    for a in (-1.35, -0.45, 0.45, 1.35):                                 # the ball, round the bough it feeds on
        fork(at(58.0, -12.0) + at(8.0 * math.sin(a), -9.0), W.unit(at(math.sin(a), -math.cos(a))), 14.0, 2)
        fork(at(58.0, -12.0) + at(8.0 * math.sin(a), 9.0), W.unit(at(math.sin(a), math.cos(a))), 14.0, 2)
    lit(f, clear=17.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BackwardsSpoon": (backwards_spoon, "A cat lapping: its tongue curled under and a column of water drawn up after it.", "Four laps a second and a dry chin. Each element is its own plant."),
    "GrowsWhereItWasWiped": (grows_where_it_was_wiped, "How mistletoe gets about: a thrush with a berry, a seed stuck to the bark, a ball of mistletoe on the bough.", "The sticky part is the whole plan. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
