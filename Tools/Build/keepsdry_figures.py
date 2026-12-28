#!/usr/bin/env python3
"""A grebe with passengers, two boxers, and an ape with a leaf."""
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


def seats_for_three():
    """A great crested grebe with its chicks aboard: the bird side on on still water, low in the stern, a slim upright neck, a dagger bill and a ruff and two horns of feathers on its head, and out of the feathers of its back three striped chicks sit in a row with their heads up; a short row of ripples behind."""
    f = Figure()
    Y = -64.0
    for i in range(15):
        f.plate(at(-91.0 + 13.0 * i, Y - 13.0 + 1.0 * math.sin(2.0 * i)), UP, RIGHT, (60.0, 7.0, 12.2), "water")
    prof = ((-56.0, 4.0, 13.0), (-49.0, -4.0, 17.0), (-42.0, -10.0, 20.0), (-35.0, -14.0, 22.0), (-28.0, -17.0, 23.0), (-21.0, -18.0, 23.0), (-14.0, -19.0, 23.0), (-7.0, -19.0, 23.0), (0.0, -19.0, 23.0), (7.0, -18.0, 23.0), (14.0, -17.0, 23.0), (21.0, -15.0, 22.0), (28.0, -12.0, 20.0), (35.0, -7.0, 17.0))
    for x, b, u in prof:
        b = max(b, -9.0)
        f.plate(at(x, Y + (b + u) / 2), NEAR, UP, (6.6, 34.0 - 0.012 * (x + 8.0) ** 2, u - b), "grebe")
    chain(f, ((33.0, Y + 14.0), (41.0, Y + 30.0), (39.0, Y + 52.0), (42.0, Y + 74.0)), 13.0, 9.0, "neck", 10.0, step=7.4)
    for dx, b, u in ((34.0, 72.0, 88.0), (40.0, 73.0, 92.0), (46.0, 75.0, 92.0), (52.0, 77.0, 90.0), (57.6, 79.0, 87.0)):
        f.plate(at(dx, Y + (b + u) / 2), NEAR, UP, (5.5, 14.0, u - b), "head")
    chain(f, ((60.0, Y + 83.0), (84.0, Y + 81.0)), 4.6, 2.4, "bill", 4.4)
    f.plate(at(51.0, Y + 85.6, 8.2), NEAR, UP, (4.0, 3.0, 4.0), "eye")
    for m, (a, r) in enumerate(((2.5, 15.0), (2.15, 15.0))):              # the two horns
        d = at(math.cos(a), math.sin(a))
        f.plate(at(37.0, Y + 91.0, 3.0 * (-1.0) ** m) + d * r * 0.62, NEAR, d, (5.0, 3.4, r), "horn")
    for a in (-2.7, -2.25, -1.8, -1.35):                                 # the ruff, below the cheek
        d = at(math.cos(a), math.sin(a))
        f.plate(at(41.0, Y + 78.0, 8.0) + d * 9.0, NEAR, d, (5.6, 3.4, 13.0), "ruff")
    for i in range(3):                                                   # the chicks, sat in her back
        x, z = -46.0 + 24.0 * i, 3.0 * (-1.0) ** i
        for dx, h, dy in ((-6.0, 10.0, 0.0), (0.0, 14.0, 2.0), (6.0, 24.0, 6.6), (12.0, 13.0, 12.6)):
            f.plate(at(x + dx, Y + 25.0 + dy + 3.0, z), NEAR, UP, (5.2, 14.0, h), "chick")
        f.plate(at(x + 18.4, Y + 39.6, z), NEAR, RIGHT, (3.4, 4.0, 7.4), "chick")
        f.plate(at(x + 11.0, Y + 43.6, z + 8.2), NEAR, UP, (3.2, 2.6, 3.2), "eye")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def seconds_out():
    """Two kangaroos boxing: stood face to face at full height, each leaning back on a thick tail, long hind feet flat on the ground, short arms out at each other's chests, ears up."""
    f = Figure()
    for i in range(15):
        f.plate(at(-91.0 + 13.0 * i, -104.0 + 0.8 * math.sin(2.0 * i)), UP, RIGHT, (46.0, 7.0, 12.2), "ground")
    for g, up in ((-1.0, 0.0), (1.0, 5.0)):                              # g the side it stands on, facing the middle
        def p(x, y, z=0.0):
            return at(g * x, y + up * (y + 100.0) / 160.0, z)
        for m, (x, y, w) in enumerate(((47.0, -58.0, 36.0), (45.0, -50.6, 38.0), (43.0, -43.2, 37.0), (41.0, -35.8, 34.0), (39.0, -28.4, 30.0), (37.4, -21.0, 27.0), (36.0, -13.6, 25.0), (35.0, -6.2, 24.0), (34.0, 1.2, 23.0), (33.4, 8.6, 21.0), (32.6, 16.0, 17.0), (31.6, 23.4, 13.0), (30.6, 30.8, 12.0))):
            f.plate(p(x, y), NEAR, UP, (w, 24.0 - 0.9 * m, 7.1), "roo")
        for dx, b, u in ((37.0, 37.0, 52.0), (31.0, 36.0, 54.0), (25.0, 36.0, 53.0), (19.0, 36.6, 49.0), (13.6, 37.0, 46.0)):
            f.plate(p(dx, (b + u) / 2), NEAR, UP, (5.6, 13.0, u - b), "head")
        f.plate(p(26.0, 47.6, 7.6), NEAR, UP, (3.6, 3.0, 3.6), "eye")
        for z, a in ((4.0, 0.12), (-4.0, 0.42)):
            d = at(g * math.sin(a), math.cos(a))
            f.plate(p(34.0, 54.0, z) + d * 9.0, NEAR, d, (8.4, 4.0, 16.0), "ear")
        for z, y0, y1 in ((9.0, 12.0, 16.0), (-7.0, 6.0, 0.0)):          # the arms, out at the other's chest
            chain(f, ((g * 26.0, y0 + up), (g * 16.0, y0 - 9.0 + up), (g * 5.0, y1 + up)), 6.0, 4.6, "arm", 5.0, z=z)
        for z in (13.0, -11.0):                                          # thigh, shank and the long foot
            chain(f, ((g * 46.0, -56.0), (g * 33.0, -70.0)), 17.0, 13.0, "leg", 9.0, z=z)
            chain(f, ((g * 34.0, -72.0), (g * 46.0, -94.0)), 9.0, 7.0, "leg", 7.0, z=z)
            f.plate(at(g * 34.0, -97.6, z), NEAR, RIGHT, (5.6, 8.0, 32.0), "foot")
        chain(f, ((g * 62.0, -62.0), (g * 74.0, -78.0), (g * 86.0, -93.0), (g * 102.0, -98.0)), 15.0, 6.0, "tail", 10.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def good_big_leaf():
    """An orangutan in the rain: sat hunched on a bough, looking at you, long shaggy arms, broad cheeks round a small face, one arm straight up holding a great leaf over its head like an umbrella, and rain coming down all round and running off the leaf's edges."""
    f = Figure()
    put = f.plate                                                        # the whole scene stands lower, so that the crystal hangs between head and leaf
    f.plate = lambda p, *rest: put(p - UP * 30.0, *rest)
    chain(f, ((-100.0, -78.0), (-30.0, -72.0), (40.0, -74.0), (100.0, -66.0)), 15.0, 12.0, "bough", 16.0, step=9.0)
    B = -18.0
    for m, (y, w) in enumerate(((-64.0, 44.0), (-56.6, 54.0), (-49.2, 58.0), (-41.8, 58.0), (-34.4, 54.0), (-27.0, 48.0), (-19.6, 40.0))):
        for g in (-0.5, 0.5):
            f.plate(at(B + g * w / 2, y), W.unit(NEAR + RIGHT * 0.22 * g), UP, (w / 2 * 0.98, 24.0, 7.1), "ape")
    for y, w in ((-10.0, 38.0), (-3.0, 44.0), (4.0, 45.0), (11.0, 40.0), (18.0, 28.0)):   # the head, wide in the cheeks
        for g in (-0.5, 0.5):
            f.plate(at(B + g * w / 2, y, 6.0), W.unit(NEAR + RIGHT * 0.16 * g), UP, (w / 2 * 0.98, 17.0, 6.7), "ape")
    for g in (-1.0, 1.0):
        f.plate(at(B + 6.6 * g, 9.0, 17.0), NEAR, UP, (6.4, 4.0, 6.4), "eye")
    f.plate(at(B, -4.6, 18.4), NEAR, RIGHT, (12.0, 9.0, 21.0), "muzzle")
    for g in (-1.0, 1.0):                                                # the feet, gripping the bough
        chain(f, ((B + 20.0 * g, -58.0), (B + 34.0 * g, -50.0), (B + 26.0 * g, -68.0)), 10.0, 7.0, "leg", 9.0, z=14.0)
    chain(f, ((B - 26.0, -20.0), (B - 42.0, -42.0), (B - 38.0, -66.0)), 12.0, 8.0, "arm", 10.0, z=9.0)
    chain(f, ((B + 24.0, -20.0), (B + 42.0, 2.0), (B + 40.0, 34.0), (B + 34.0, 58.0)), 11.0, 7.4, "arm", 9.0, z=4.0)
    for i in range(13):                                                  # the leaf, a shallow roof with a drooping tip each end
        q = (i - 6.0) / 6.0
        x = B + 14.0 + 62.0 * q
        y = 74.0 - 25.0 * q * q
        w = 46.0 * math.sqrt(max(0.05, 1.0 - 0.96 * q * q))
        u = W.unit(at(1.0, -50.0 * q / 62.0))
        n = W.unit(np.cross(NEAR, u))
        for g in (-1.0, 1.0):
            f.plate(at(x, y - 0.10 * w) + NEAR * (g * w * 0.27), W.unit(n + NEAR * 0.35 * g), W.unit(u), (w * 0.5, 3.4, 10.2), "leaf")
    chain(f, ((B + 34.0, 58.0), (B + 26.0, 70.0)), 4.0, 4.0, "stalk", 4.0, z=4.0)
    for k, (x, y) in enumerate(((-94.0, 92.0), (-82.0, 64.0), (-92.0, 34.0), (-78.0, 14.0), (-90.0, -12.0), (-80.0, -40.0), (84.0, 88.0), (94.0, 60.0), (76.0, 38.0), (90.0, 20.0), (74.0, -2.0), (88.0, -28.0), (62.0, -34.0), (-62.0, 100.0), (-28.0, 106.0), (10.0, 98.0), (46.0, 104.0))):
        f.plate(at(x, y, 6.0 * math.sin(2.1 * k)), NEAR, W.unit(at(-0.16, 1.0)), (2.8, 2.8, 13.0), "rain")
    del f.plate
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SeatsForThree": (seats_for_three, "A great crested grebe swimming with three chicks sat on its back.", "Boarding from the stern only. Each element is its own plant."),
    "SecondsOut": (seconds_out, "Two kangaroos boxing, each leaning back on its tail.", "The tail does most of the standing. Each element is its own plant."),
    "GoodBigLeaf": (good_big_leaf, "An orangutan on a bough in the rain, holding a great leaf over its head.", "It keeps the good ones. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
