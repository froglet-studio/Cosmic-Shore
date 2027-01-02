#!/usr/bin/env python3
"""An opossum's litter, and a platypus at home."""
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


def everybody_on():
    """A mother opossum out walking with her whole litter on her back: side on, a long pointed white face with round bare ears, short legs, a long bare tail curling up behind, and four small ones riding in a row along her spine, tails wound in her fur, one hanging on to the root of her tail."""
    f = Figure()
    B = -62.0
    prof = ((-52.0, -6.0, 6.0), (-45.0, -13.0, 12.0), (-38.0, -18.0, 17.0), (-31.0, -21.0, 20.0), (-24.0, -22.0, 21.0), (-17.0, -22.0, 21.0), (-10.0, -21.0, 20.0), (-3.0, -20.0, 19.0), (4.0, -18.0, 17.0), (11.0, -17.0, 16.0), (18.0, -14.0, 15.0), (25.0, -12.0, 15.0), (32.0, -12.0, 15.0), (39.0, -12.0, 12.0), (46.0, -12.0, 6.0), (53.0, -12.0, 1.0), (60.0, -11.0, -3.0))
    for x, b, u in prof:
        f.plate(at(x, B + (b + u) / 2), NEAR, UP, (6.4, 28.0 if x < 30.0 else 20.0 - 0.4 * (x - 30.0), u - b), "mother")
    f.plate(at(64.6, B - 6.0), NEAR, UP, (4.4, 6.0, 5.0), "nose")
    for z in (8.0, -6.0):
        f.plate(at(28.0, B + 21.0, z), NEAR, UP, (11.0, 4.0, 12.0), "ear")
    f.plate(at(42.0, B + 3.0, 10.4), NEAR, UP, (5.0, 3.0, 5.0), "eye")
    for a in (0.15, -0.12):
        f.plate(at(58.0, B - 7.0, 9.0) + at(math.cos(a), math.sin(a)) * 8.0, NEAR, at(math.cos(a), math.sin(a)), (1.8, 2.0, 16.0), "whisker")
    for x, fx, z in ((-38.0, -46.0, 13.0), (-34.0, -26.0, -11.0), (12.0, 20.0, 13.0), (8.0, 2.0, -11.0)):
        chain(f, ((x, B - 16.0), ((x + fx) / 2 - 3.0, B - 29.0), (fx, B - 41.0)), 10.0, 6.4, "leg", 9.0, z=z)
        f.plate(at(fx + 3.0, B - 43.6, z), NEAR, RIGHT, (4.6, 9.0, 12.0), "leg")
    chain(f, ((-55.0, B + 1.0), (-68.0, B + 5.0), (-78.0, B + 16.0), (-80.0, B + 30.0), (-73.0, B + 41.0), (-62.0, B + 40.0)), 8.0, 4.6, "tail", 6.6)
    for i in range(4):                                                   # the young, a gap between each, noses forward
        x = -36.0 + 19.6 * i
        y = B + (19.0, 23.0, 21.0, 19.0)[i]
        z = 3.0 * (-1.0) ** i
        for dx, dy, h in ((-6.0, 3.0, 9.0), (-0.6, 5.0, 14.0)):
            f.plate(at(x + dx, y + dy, z), NEAR, UP, (5.2, 14.0, h), "young")
        for dx, dy, h in ((4.6, 9.0, 18.0), (9.6, 12.4, 6.0)):          # its head, held up, and its nose
            f.plate(at(x + dx, y + dy, z), NEAR, UP, (4.8, 12.0, h), "young")
        f.plate(at(x + 2.6, y + 20.6, z + 3.0), NEAR, UP, (6.0, 3.0, 6.0), "earlet")
        f.plate(at(x + 5.4, y + 15.4, z + 8.0), NEAR, UP, (2.8, 2.6, 2.8), "eyelet")
    for i in range(15):
        f.plate(at(-88.0 + 12.6 * i, B - 49.5 + 1.0 * math.sin(2.0 * i)), UP, RIGHT, (46.0, 8.0, 11.8), "ground")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def back_in_the_bank():
    """A platypus at home, the river bank cut open: water and reeds at the left, a tunnel rising from it to a wide low room, and in the room the platypus side on, flat bill, webbed feet and a broad flat tail, lying round two eggs on a bed of leaves; grass on top of the bank."""
    f = Figure()
    L = at(4.0, -25.0)                                                    # the platypus, nose to the left, on the floor of its room
    prof = ((-22.0, 3.0, 11.0), (-16.0, 1.6, 15.0), (-10.0, 1.0, 17.6), (-4.0, 0.0, 19.0), (2.0, 0.0, 25.0), (8.0, 0.0, 26.0), (14.0, 0.0, 26.0), (20.0, 0.0, 25.0), (26.0, 0.0, 23.0), (32.0, 0.0, 20.0), (38.0, 1.0, 16.0))
    for x, b, u in prof:
        f.plate(L + at(x + 16.0, (b + u) / 2), NEAR, UP, (5.7, 24.0, (u - b) * 1.06), "platypus")
    for m, w in enumerate((5.6, 4.4, 4.0, 4.0)):                            # the bill, flat, held clear of the floor
        f.plate(L + at(-13.0 - 6.4 * m, 6.4 - 0.4 * m), NEAR, UP, (6.0, 21.0 + 2.0 * m, w), "bill")
    f.plate(L + at(1.0, 11.4, 14.0), NEAR, UP, (6.4, 4.0, 6.4), "eye")
    for m, (w, h) in enumerate(((22.0, 9.0), (28.0, 7.6), (28.0, 6.6), (20.0, 5.6))):   # the tail
        f.plate(L + at(60.4 + 7.0 * m, 7.0 - 0.6 * m), NEAR, UP, (6.6, w, h), "tail")
    for x in (10.0, 46.0):                                               # webbed feet
        for g in (-0.5, 0.0, 0.5):
            f.plate(L + at(x, 2.0, 15.0) + at(-math.cos(g), 0.6 * math.sin(g), 0.4) * 6.0, W.unit(UP + NEAR * 0.7), W.unit(at(-math.cos(g), 0.6 * math.sin(g))), (3.6, 3.0, 11.0), "foot")
    for x in (24.0, 34.0):                                               # the eggs, against its belly
        f.plate(L + at(x, 5.0, 19.0), NEAR, UP, (8.4, 9.0, 11.0), "egg")
    for i in range(18):                                                  # the bed of leaves under it
        x = -16.0 + 5.6 * i
        f.plate(L + at(x, -5.0 - 2.0 * (i % 2), 5.0 * math.sin(2.1 * i)), W.unit(UP + NEAR * 0.5), W.unit(at(1.0, 0.45 * (-1.0) ** i)), (15.0, 2.8, 11.0), "leaf")
    for i in range(16):                                                  # the bank round it
        x = -54.0 + 9.6 * i
        q = (x + 54.0) / 144.0
        lo = -58.0 + 21.0 * min(1.0, max(0.0, (x + 54.0) / 26.0))
        hi = (-38.0 + 60.0 * math.sin(math.pi * min(0.5, max(0.0, (x + 46.0) / 74.0)))) if x < 60.0 else 22.0 - (x - 60.0) ** 2 / 14.0
        top = 62.0 - (24.0 if i == 0 else 9.0 if i == 1 else 0.0) + 2.0 * math.sin(1.4 * i)
        if hi - lo < 9.0:
            hi = lo = (hi + lo) / 2
        for u, v in ((-88.0, lo), (hi, top)):
            if v - u > 4.0:
                f.plate(at(x, (u + v) / 2, -4.0), NEAR, UP, (9.1, 46.0 - 4.0 * (i % 2), v - u), "bank")
        for g in (-1.0, 1.0):
            f.plate(at(x + 2.0 * g, top + 7.0, 6.0 * g), NEAR, W.unit(at(0.3 * g * math.sin(i + 1.0), 1.0)), (2.8, 3.0, 13.0), "grass")
    for i in range(4):                                                   # the river
        f.plate(at(-95.0 + 10.4 * i, -62.0), NEAR, UP, (9.9, 44.0, 52.0 - 1.6 * (i % 2)), "water")
    for x, h in ((-92.0, 38.0), (-83.0, 52.0), (-73.0, 32.0)):
        chain(f, ((x, -34.0), (x + 2.0, -34.0 + h)), 3.0, 2.6, "reed", 3.0)
        f.plate(at(x + 2.4, -27.0 + h), NEAR, UP, (5.0, 5.0, 14.0), "reed")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EverybodyOn": (everybody_on, "A mother opossum walking with her whole litter riding on her back.", "She counts them by weight. Each element is its own plant."),
    "BackInTheBank": (back_in_the_bank, "A platypus in its burrow, the river bank cut open: a tunnel up from the water, a round room, two eggs.", "Nobody believed the eggs either. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
