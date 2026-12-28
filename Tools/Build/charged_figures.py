#!/usr/bin/env python3
"""An electric eel in its field, and a cow with four stomachs."""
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


def the_whole_river_knows():
    """An electric eel and what it makes, from above: a long thick eel lying in a gentle S with a blunt head, small eyes and a fin along its belly, and round it the lines of its field, each a wide bow of small beads that leaves the head and comes back to the tail, three to each side; two small fish caught in the bows lie belly up, stiff, with crossed eyes."""
    f = Figure()
    def mid(q):
        return -70.0 + 140.0 * q, -25.0 + 7.0 * math.sin(2.0 * math.pi * q)
    n = 24
    for i in range(n):                                                   # the eel, a tube of plates
        q = (i + 0.5) / n
        x, y = mid(q); x1, y1 = mid(q + 0.01)
        d = W.unit(at(x1 - x, y1 - y)); s = np.cross(d, NEAR)
        r = 9.6 * min(1.0, 0.30 + 1.25 * q) * (1.0 if i < n - 1 else 0.8)
        for k in range(6):
            a = 2.0 * math.pi * k / 6 + 0.5
            o = s * math.cos(a) + NEAR * math.sin(a)
            f.plate(at(x, y) + o * r, o, d, (r * 1.02, 3.0, 5.7), "eel")
    hx, hy = mid(1.0)
    head = ((-3, -11), (8, -11), (17, -8), (21, 0), (17, 8), (8, 11), (-3, 11))
    shape(f, head, hx + 4.0, hy, 1.0, "head", 7.0, 4.4, ((12.0, 5.6, 2.4), (12.0, -5.6, 2.4)), 1.0)
    for g in (-1.0, 1.0):                                                # the field, bow outside bow
        for j, (R, m) in enumerate(((40.0, 19), (72.0, 25), (100.0, 31)) if g > 0 else ((34.0, 19), (56.0, 23), (78.0, 27))):
            for i in range(m):
                b = math.pi * (i + 0.5) / m
                x = (72.0 + 8.0 * j) * math.cos(b) + 4.0
                y = -25.0 + g * (R * math.sin(b) ** 0.8 + 6.0)
                if any(abs(x - X) < 33.0 and abs(y - Y) < 11.0 for X, Y in ((22.0, 40.0), (-30.0, -78.0))):
                    continue                                             # the line breaks where a fish lies in it
                u = W.unit(at(-(72.0 + 8.0 * j) * math.sin(b), g * R * math.cos(b)))
                f.plate(at(x, y), NEAR, u, (3.4, 3.4, 5.4), "field")
    fish = ((-14, 2), (-23, 9), (-20, 0), (-23, -9), (-14, -2), (-8, -6), (2, -8), (10, -5), (15, 0), (10, 5), (2, 8), (-8, 6))
    for X, Y, g in ((22.0, 40.0, 1.0), (-26.0, -78.0, -1.0)):
        shape(f, fish, X, Y, 1.35, "fish", 4.0, 3.8, ((8.0, 1.0, 2.0),), g)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def twice_round():
    """How a cow eats her dinner twice: a cow side on, facing right, only her outline and her legs drawn, so that what is inside shows: a very large bag low behind her shoulder, a small round one before it with a net of comb cells, a third like a ball of leaves, a fourth like a long bent pear; one arrow goes down the throat to the big bag, one comes back up to the mouth."""
    f = Figure()
    cow = ((-84, 30), (-78, 38), (-40, 37), (0, 36), (28, 40), (42, 44), (52, 56), (62, 60), (74, 52), (92, 28), (94, 18), (86, 12), (74, 16), (62, 20), (56, 2), (50, -20), (48, -34), (48, -72), (34, -72), (32, -36), (0, -42), (-30, -42), (-50, -34), (-52, -72), (-66, -72), (-68, -30), (-78, -6), (-82, 16))
    P = tuple((x, y + 14.0) for x, y in cow)
    n = len(P)
    for i in range(n):                                                   # her outline, two thick
        a, b = P[i], P[(i + 1) % n]
        bar(f, at(*a), at(*b), 5.0, 8.0, "skin", 7.0)
    f.plate(at(72.0, 54.0, 0.0), NEAR, UP, (5.0, 8.0, 5.0), "eye")
    f.plate(at(86.0, 38.0, 0.0), NEAR, UP, (3.6, 8.0, 3.6), "eye")
    chain(f, ((61.0, 79.0, 0.0), (67.0, 86.0, 0.0), (76.0, 86.0, 0.0)), 4.6, 2.6, "horn", 4.0, 6.0)
    chain(f, ((50.0, 73.0, 0.0), (41.0, 76.0, 0.0), (32.0, 73.0, 0.0)), 6.4, 4.0, "ear", 5.0, 5.0)
    chain(f, ((-88.0, 44.0, 0.0), (-93.0, 20.0, 0.0), (-91.0, -10.0, 0.0)), 3.4, 3.4, "tail", 4.0, 7.0)
    f.plate(at(-91.0, -20.0, 0.0), NEAR, UP, (8.0, 5.0, 12.0), "tail")
    shape(f, ((-16, 0), (14, 0), (12, -8), (4, -13), (-8, -13), (-15, -8)), -32.0, -34.0, 1.0, "udder", 6.0, 4.4, (), 1.0)
    for x in (-39.0, -28.0):
        f.plate(at(x, -51.0, 0.0), NEAR, UP, (4.0, 5.0, 6.0), "udder")
    bag = ((-74, 24), (-60, 40), (-36, 43), (-14, 36), (-8, 18), (-14, -4), (-30, -14), (-54, -12), (-70, 2))
    shape(f, bag, -4.0, 4.0, 0.9, "rumen", 7.4, 4.6, (), 1.0)
    for i in range(10):                                                  # the net: a ring round six cells
        a = 2.0 * math.pi * i / 10
        f.plate(at(33.0 + 9.4 * math.cos(a), 30.0 + 9.4 * math.sin(a)), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (3.4, 6.0, 5.8), "net")
    for i in range(3):
        a = 2.0 * math.pi * i / 3
        bar(f, at(33.0, 30.0), at(33.0 + 7.4 * math.cos(a), 30.0 + 7.4 * math.sin(a)), 2.4, 5.0, "net", 7.0)
    for i in range(5):                                                   # the book: leaves side by side
        f.plate(at(22.0 + 4.0 * i, 6.5, 0.0), NEAR, UP, (2.6, 7.0, (10.0, 15.0, 17.0, 15.0, 10.0)[i]), "book")
    chain(f, ((-8.0, -17.0, 0.0), (12.0, -18.6, 0.0), (32.0, -10.0, 0.0)), 5.0, 9.0, "last", 7.0, 6.0)
    chain(f, ((79.0, 41.0, 0.0), (64.0, 44.0, 0.0), (54.0, 38.0, 0.0), (47.0, 33.0, 0.0)), 3.2, 3.2, "throat", 5.0, 6.0)
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TheWholeRiverKnows": (the_whole_river_knows, "An electric eel in the lines of its own field, and two fish it has stunned.", "It is felt before it is seen. Each element is its own plant."),
    "TwiceRound": (twice_round, "A cow with her four stomachs showing, and the way the grass goes round.", "Dinner, and then the same dinner. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
