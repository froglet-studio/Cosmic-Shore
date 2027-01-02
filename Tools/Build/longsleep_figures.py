#!/usr/bin/env python3
"""A whale with her calf, and a dormouse asleep for the winter."""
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


def never_far_from_her():
    """A humpback whale and her calf under the waves: the mother long and heavy, side on, a flat knobbed head with a deep pleated throat, one very long white flipper hanging down and forward, a small fin far back and wide flukes, and the calf the same in small, close above her back, with the waves over them both."""
    f = Figure()
    for i in range(24):                                                  # the top of the sea
        for g in range(3):
            q = 0.8 * i + 1.2 * g
            f.plate(at(-94.0 + 188.0 * (i + 0.5) / 24, 74.0 + 3.0 * math.sin(q), 16.0 - 16.0 * g), W.unit(at(-0.3 * math.cos(q), 1.0)), RIGHT, (15.0, 3.2, 7.6), "wave")
    big = ((-80, 2), (-76, 10), (-62, 15), (-44, 19), (-20, 22), (6, 22), (24, 21), (32, 28), (38, 20), (56, 12), (72, 5), (84, 2), (84, -5), (70, -6), (50, -10), (28, -17), (4, -23), (-20, -27), (-42, -27), (-60, -22), (-73, -12))
    def whale(X, Y, k, half, step, wide):
        P = tuple(big)
        shape(f, P, X, Y, k, "whale", half, step, (), 1.0)
        for g in (-1.0, 1.0):
            hold = at(X - 34.0 * k, Y - 12.0 * k, half * g)
            pts = (hold, hold + at(7.0 * k, -19.0 * k, 9.0 * k * g), hold + at(20.0 * k, -38.0 * k, 15.0 * k * g), hold + at(40.0 * k, -52.0 * k, 17.0 * k * g))
            chain(f, tuple(tuple(p) for p in pts), 14.0 * wide, 7.0 * wide, "flipper", 4.0, 6.4)
        for g in (-1.0, 1.0):                                            # flukes lie flat, seen a little from above
            for j in range(4):
                f.plate(at(X + (86.0 + 3.6 * j) * k, Y + (-1.0 + 1.6 * j) * k, (5.0 + 8.4 * j) * k * g), W.unit(at(-0.35, 1.0, 0.5)), W.unit(at(0.35, 0.0, 1.0 * g)), ((20.0 - 3.4 * j) * k + 1.0, 3.2, 8.4 * k + 0.6), "fluke")
        for j in range(3):                                               # pleats of the throat, on the side to you
            for g in (-1.0, 1.0):
                bar(f, at(X + (-68.0 + 4.0 * j) * k, Y + (-6.0 - 6.4 * j) * k, (half + 3.4) * g), at(X + (-24.0 + 6.0 * j) * k, Y + (-11.0 - 5.0 * j) * k, (half + 3.4) * g), 2.0, 2.0, "pleat", 9.0)
        for i in range(4):                                               # the knobs on the head
            f.plate(at(X + (-74.0 + 9.0 * i) * k, Y + (14.0 + 2.4 * i) * k, 0.0), W.unit(at(-0.25, 1.0)), RIGHT, (4.4, 3.6, 3.6), "knob")
    whale(-2.0, -38.0, 1.0, 14.0, 5.2, 1.0)
    whale(20.0, 28.0, 0.46, 8.0, 4.6, 0.62)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def until_the_nuts_are_ripe():
    """A dormouse asleep for the winter: a ball of woven grass and leaves cut open, and in the hollow the dormouse curled round, chin on its belly, ear flat, eye shut, its thick furry tail wrapped up over its face; bare twigs above with snow on them."""
    f = Figure()
    cx, cy = 0.0, -8.0
    for j, (r, n) in enumerate(((66.0, 44), (74.0, 49))):     # the nest: strands round and round
        for i in range(n):
            a = 2.0 * math.pi * (i + 0.5 * j) / n
            o = at(math.cos(a), math.sin(a))
            d = W.unit(np.cross(NEAR, o) + o * (0.28 if (i + j) % 3 == 0 else -0.1))
            f.plate(at(cx, cy, 4.0 * ((i + j) % 3 - 1)) + o * r, np.cross(d, NEAR), d, (15.0, 4.6, 8.4), "nest")
    def ring(a, r):
        return (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    outer = [ring(a, 45.0) for a in range(148, -76, -14)]                # the back, from the nape over to the rump
    inner = [ring(a, 17.0) for a in (-76, -40, -4, 32, 68, 104, 148)]
    shape(f, tuple(outer + inner), 0.0, 0.0, 1.0, "fur", 12.0, 4.8, (), 1.0)
    head = ((-38, 24), (-45, 14), (-46, 0), (-41, -13), (-31, -22), (-18, -29), (-7, -32), (-4, -28), (-9, -21), (-15, -11), (-18, 2), (-19, 15), (-27, 24))
    shape(f, tuple((cx + x, cy + y) for x, y in head), 0.0, 0.0, 1.0, "head", 15.0, 4.2, ((-25.5, -8.0, 3.0),), 1.0)
    for g in (-1.0, 1.0):
        for i in range(8):                                               # the ear, a round standing off the head
            a = 2.0 * math.pi * i / 8
            f.plate(at(cx - 33.0 + 7.0 * math.cos(a), cy + 12.0 + 7.0 * math.sin(a), 21.0 * g), NEAR * g, at(-math.sin(a), math.cos(a)), (4.0, 3.0, 5.2), "ear")
        bar(f, at(cx - 29.0, cy - 9.4, 17.4 * g), at(cx - 22.0, cy - 6.6, 17.4 * g), 2.0, 2.2, "lid", 7.0)
    for i in range(13):                                                  # the tail, thick with fur, under the chin and up the cheek
        a = -84.0 - 10.6 * i
        x, y = ring(a, 52.0)
        u = W.unit(at(math.cos(math.radians(a - 62.0)), math.sin(math.radians(a - 62.0))))
        v = W.unit(at(math.cos(math.radians(a - 118.0)), math.sin(math.radians(a - 118.0))))
        for g in (-1.0, 1.0):
            f.plate(at(x, y, 5.0 * g), NEAR * g, u if g > 0 else v, (6.0, 7.0, 15.0), "tail")
    for (x0, y0), (x1, y1) in (((-70.0, 80.0), (74.0, 72.0)), ((-34.0, 78.0), (-66.0, 97.0)), ((22.0, 75.0), (50.0, 92.0)), ((50.0, 92.0), (78.0, 97.0))):
        bar(f, at(x0, y0), at(x1, y1), 5.0, 5.0, "twig", 7.4)
    for x, y, w in ((-14.0, 81.6, 16.0), (56.0, 77.6, 14.0), (60.0, 98.0, 12.0)):
        for i in range(3):
            f.plate(at(x + (i - 1) * w * 0.55, y + 1.6 * (i == 1), 0.0), UP, RIGHT, (9.0, 5.0, w * 0.52), "snow")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NeverFarFromHer": (never_far_from_her, "A humpback whale under the waves with her calf close above her back.", "Half the world to swim, side by side. Each element is its own plant."),
    "UntilTheNutsAreRipe": (until_the_nuts_are_ripe, "A dormouse asleep for the winter, curled in a cut-open ball of woven grass with its tail over its face.", "Do not wake before the hazels do. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
