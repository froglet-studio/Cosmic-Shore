#!/usr/bin/env python3
"""A seed carried by a thrush, and penguins in a storm."""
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


def paid_in_berries():
    """How a berry bush travels, in three pictures from left to right: a thrush on a twig with a berry in its bill and more hanging by it; the bird in the air with the seeds showing in its belly; then the seed on the ground in a dropping, and out of it a seedling with two leaves and a root."""
    f = Figure()
    def thrush(X, Y, k, flying):
        # its side in upright strips: where, from, to
        strips = ((-20, -5, 1), (-15.4, -8, 4), (-10.8, -10, 6), (-6.2, -11, 8), (-1.6, -11, 10), (3, -10.5, 11.4), (7.6, -9, 13), (12.2, -6, 15.4), (16.8, 1, 15), (21, 4, 12))
        for n, (x, a, b) in enumerate(strips):
            cuts = [(a, b)]
            if flying and n in (2, 4):                                   # windows with the seeds in them
                cuts = [(a, -6.6), (1.0, b)]
            if n == 8:                                                   # and one for the eye
                cuts = [(a, 7.0), (10.6, b)]
            for a, b in cuts:
                f.plate(at(X + x * k, Y + 0.5 * (a + b) * k), NEAR, UP, (4.3 * k, 9.0, (b - a) * k), "bird")
            if flying and n in (2, 4):
                f.plate(at(X + x * k, Y - 2.8 * k, 1.0), W.unit(at(0.3, 0.2, 1.0)), W.unit(at(1.0, 1.0)), (3.2 * k, 5.0, 3.2 * k), "seed")
        f.plate(at(X + 27.0 * k, Y + 8.6 * k), NEAR, W.unit(at(1.0, -0.12)), (3.2 * k, 4.0, 8.4 * k), "bill")
        for g in (-1.0, 1.0):
            f.plate(at(X - 31.0 * k, Y - (3.4 + 2.2 * g) * k), NEAR, W.unit(at(-1.0, -0.10 - 0.10 * g)), (4.0 * k, 4.0, 19.0 * k), "tail")
        if flying:
            for i in range(8):                                           # one wing up and back, a fan from the shoulder
                a = 1.75 + 0.115 * i; q = (15.0, 20.0, 24.0, 26.0, 25.0, 22.0, 18.0, 13.0)[i]
                d = at(math.cos(a), math.sin(a)); r = at(X + (6.0 - 2.6 * i) * k, Y + 7.0 * k - 0.9 * i, -4.0)
                f.plate(r + d * (0.5 * q * k * 1.5), NEAR, d, (5.0 * k, 3.4, q * 1.5 * k), "wing")
        else:
            for i in range(4):                                           # folded, along its side
                f.plate(at(X + (0.0 - 5.0 * i) * k, Y + (2.0 - 1.6 * i) * k, 6.0), NEAR, W.unit(at(-1.0, -0.36)), ((6.0 - i) * k, 3.0, 13.0 * k), "wing")
    chain(f, ((-90.0, 8.0, 0.0), (-68.0, 3.0, 0.0), (-44.0, 6.0, 0.0), (-24.0, 16.0, 0.0)), 5.0, 3.0, "twig", 6.0, 6.0)
    thrush(-62.0, 21.0, 0.92, False)
    for x in (-76.0, -69.0):
        f.plate(at(x, 5.0), NEAR, UP, (2.2, 4.0, 8.0), "leg")
    orb(f, -30.4, 28.6, 0.0, 4.4, "berry", 6.0)
    for x, y in ((-46.0, -8.0), (-37.0, -5.0), (-28.0, 0.0), (-41.0, -17.0), (-32.0, -14.0)):
        chain(f, ((x + 1.0, 8.0, 0.0), (x, y + 6.0, 0.0)), 1.8, 1.8, "stem", 3.0, 5.0)
        orb(f, x, y, 0.0, 4.6, "berry", 6.0)
    for x, y, a in ((-18.0, 25.0, 0.9), (-13.0, 15.0, 0.1)):
        f.plate(at(x, y), NEAR, at(math.cos(a), math.sin(a)), (8.0, 3.0, 14.0), "leaf")
    thrush(16.0, 46.0, 1.15, True)
    for i in range(15):                                                  # the ground
        f.plate(at(-2.0 + 7.0 * i, -48.0), UP, RIGHT, (24.0, 6.0, 6.6), "soil")
    for x, y, q in ((28.0, -40.0, 6.0), (36.0, -39.0, 7.0), (43.0, -41.0, 5.0)):      # what it left
        orb(f, x, y, 0.0, q, "dropping", 6.0)
    for x, y in ((31.0, 10.0), (32.0, -6.0), (33.0, -20.0)):             # falling
        orb(f, x, y, 0.0, 2.6, "seed", 5.0)
    chain(f, ((74.0, -44.0, 0.0), (75.0, -24.0, 0.0), (73.0, -4.0, 0.0)), 4.6, 3.4, "shoot", 6.0, 6.0)
    for g in (-1.0, 1.0):
        for i in range(4):
            f.plate(at(73.0 + g * (5.0 + 5.4 * i), 0.0 + 4.6 * i - 0.5 * i * i), NEAR, W.unit(at(g, 0.55 - 0.16 * i)), ((6.0, 11.0, 11.0, 6.0)[i], 3.4, 6.0), "leaf")
    chain(f, ((74.0, -54.0, 0.0), (72.0, -72.0, 0.0), (75.0, -92.0, 0.0)), 4.0, 2.4, "root", 5.0, 6.0)
    for g in (-1.0, 1.0):
        chain(f, ((73.0, -64.0, 0.0), (73.0 + 9.0 * g, -72.0, 0.0), (73.0 + 14.0 * g, -82.0, 0.0)), 2.6, 1.8, "root", 3.0, 6.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def turn_in_the_middle():
    """Emperor penguins sitting out a storm in a huddle, nine birds side on in two close rows on the ice, all facing one way with their backs to the wind and their heads bowed on their chests, and snow driving over them in long level streaks."""
    f = Figure()
    # one bird side on, facing right, head bowed: where along it, how wide, how high, how tall
    bird = ((0.0, 13.0, -25.0, 6.0), (-0.6, 18.0, -18.0, 7.0), (-0.6, 20.0, -10.6, 7.0), (0.0, 19.0, -3.2, 7.0), (1.0, 16.0, 4.0, 6.6), (2.0, 11.0, 10.4, 5.6), (3.4, 7.4, 15.6, 4.4))
    for r, y in enumerate((-46.0, 42.0)):                                # rows: the near one lowest and largest
        n = (4, 5)[r]; q = (1.72, 1.22)[r]; z = 14.0 - 30.0 * r
        for i in range(n):
            x = (i - (n - 1) / 2.0) * 21.6 * q
            for dx, w, dy, h in bird:
                f.plate(at(x + dx * q, y + dy * q, z), NEAR, UP, (w * q, 12.0 * q, (h + 0.4) * q), "back")
            for m in range(3):                                           # the flipper, laid along its side
                f.plate(at(x + (-1.0 - 1.2 * m) * q, y + (3.0 - 7.4 * m) * q, z + 8.0 * q), NEAR, W.unit(at(-0.16, -1.0)), ((6.4 - 1.3 * m) * q, 3.0, 7.0 * q), "flipper")
            f.plate(at(x + 5.6 * q, y + 21.4 * q, z), NEAR, W.unit(at(1.0, -0.15)), (7.4 * q, 8.0 * q, 9.6 * q), "head")
            f.plate(at(x + 14.0 * q, y + 18.4 * q, z), NEAR, W.unit(at(1.0, -0.62)), (2.2 * q, 3.4, 8.6 * q), "bill")
            f.plate(at(x - 9.4 * q, y - 27.0 * q, z), NEAR, W.unit(at(-1.0, -0.5)), (3.4 * q, 6.0, 7.0 * q), "tail")
            f.plate(at(x + 7.0 * q, y - 29.0 * q, z), NEAR, RIGHT, (3.0 * q, 8.0, 8.0 * q), "foot")
    for i in range(20):
        f.plate(at(-90.0 + 9.4 * i, -97.0, 0.0), UP, RIGHT, (60.0, 5.0, 8.8), "ice")
    for i, (x, y) in enumerate(((-92.0, 62.0), (-60.0, 88.0), (-24.0, 96.0), (8.0, 86.0), (44.0, 96.0), (72.0, 82.0), (-94.0, 30.0), (74.0, 12.0), (-30.0, 80.0))):
        for j in range(3):
            f.plate(at(x + 9.0 * j, y - 1.6 * j), NEAR, W.unit(at(1.0, -0.18)), (2.6, 3.0, 7.6 - j), "wind")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PaidInBerries": (paid_in_berries, "A thrush eating berries, flying off with the seeds inside it, and the seedling that comes up where they fell.", "It was never a gift. Each element is its own plant."),
    "YourTurnInTheMiddle": (turn_in_the_middle, "Emperor penguins huddled in a storm, heads down, snow driving over them.", "Nobody stays outside for long. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
