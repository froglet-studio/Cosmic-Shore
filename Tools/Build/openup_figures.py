#!/usr/bin/env python3
"""An eel at the dentist, and a bird that is not there."""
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


def says_ah():
    """A cleaner shrimp at work in a moray eel's mouth: the eel's big head comes out of a hole in the reef at the left, side on, jaws stretched wide and full of needle teeth, and a small shrimp with very long white feelers stands on its lower lip picking at the teeth."""
    f = Figure()
    put = f.plate                                                        # the whole scene stands 26 to the left, so that the crystal hangs in the open mouth
    f.plate = lambda p, *rest: put(p - RIGHT * 26.0, *rest)
    for i in range(2, 9):                                                # the reef, with a hole for the eel
        x = -92.0 + 9.6 * i
        top = 80.0 - 2.4 * i + 5.0 * math.sin(2.2 * i)
        for u, v in ((27.0 + 0.8 * i, 53.0), (53.6, top)):
            f.plate(at(x, (u + v) / 2, -4.0), NEAR, UP, (9.0, 42.0, v - u), "reef")
        low = -92.0 + 3.0 * math.sin(1.7 * i)
        for u, v in ((low, -67.6), (-67.0, -43.0 - 0.6 * i)):
            f.plate(at(x, (u + v) / 2, -4.0), NEAR, UP, (9.0, 42.0, v - u), "reef")
    for i in range(2, 9):                                                # the neck, thick, coming out to the right
        x = -84.0 + 8.0 * i
        for g in (-1.0, 1.0):
            f.plate(at(x, -8.0 + 0.8 * i + 15.6 * g), NEAR, UP, (7.6, 34.0, 30.8), "eel")
    for i in range(4):                                                   # the back of the head
        f.plate(at(-13.0 + 7.4 * i, 1.0 + 0.8 * i), NEAR, UP, (7.0, 34.0, 62.0 - 2.0 * i), "eel")
    for i in range(8):                                                   # upper jaw going up, lower jaw going down
        x = 17.0 + 7.6 * i
        u = 24.0 + 3.6 * i
        h = 21.0 - 1.4 * i
        f.plate(at(x, u + h / 2), NEAR, UP, (7.2, 26.0 - i, h), "jaw")
        v = -20.0 - 3.8 * i
        h = 17.0 - 1.0 * i
        f.plate(at(x, v - h / 2), NEAR, UP, (7.2, 26.0 - i, h), "jaw")
        if i > 0 and i % 2:
            f.plate(at(x + 1.0, u - 5.6, 7.0), NEAR, UP, (3.6, 3.4, 11.0), "tooth")
            if i != 5:
                f.plate(at(x + 1.0, v + 5.4, 7.0), NEAR, UP, (3.6, 3.4, 10.0), "tooth")
    f.plate(at(28.0, 41.0, 15.0), NEAR, UP, (8.4, 4.0, 8.4), "eye")
    for i in range(3):
        f.plate(at(-10.0, 0.0, 18.6) + at(0.0, 6.4 * (i - 1)), NEAR, UP, (5.4, 3.0, 5.0), "gill")
    S = at(54.0, -26.0, 3.0)                                             # the shrimp, standing on the lower jaw, facing in
    for m, (x, y, h, a) in enumerate(((-9.0, 8.0, 9.0, 0.2), (-2.6, 9.6, 11.0, 0.1), (3.8, 10.4, 11.0, -0.05), (10.0, 9.4, 10.0, -0.25), (15.6, 6.0, 8.6, -0.7), (18.6, 0.8, 7.0, -1.2))):
        f.plate(S + at(x, y), NEAR, W.unit(at(math.sin(-a), math.cos(a))), (5.8, 9.0, h), "shrimp")
    for g in (-0.5, 0.0, 0.5):
        d = at(math.sin(0.5 + g), -math.cos(0.5 + g))
        f.plate(S + at(21.0, -4.0) + d * 5.0, NEAR, d, (3.6, 3.0, 9.0), "fan")
    for x in (-6.0, 0.0, 6.0):
        chain(f, ((54.0 + x, -21.0), (54.0 + x - 4.0, -30.0)), 2.6, 2.2, "shank", 2.6, z=8.0)
    chain(f, ((44.0, -14.0), (36.0, -6.0), (31.0, 6.0)), 3.0, 2.6, "arm", 3.0, z=6.0)
    for pts in (((45.0, -14.0), (58.0, 4.0), (78.0, 14.0), (102.0, 16.0)), ((46.0, -15.0), (64.0, -2.0), (84.0, 0.0), (104.0, -8.0))):
        chain(f, pts, 2.4, 2.0, "feeler", 2.4, z=6.0)
    del f.plate                                                          # the plain way of placing again: a changed one can't be handed to another process
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def just_another_reed():
    """A bittern hiding: a stand of tall upright reeds with drooping leaves and thick brown heads, and among them a stout striped bird stretched as tall and thin as it will go, bill pointed straight at the sky, eyes looking round under its chin."""
    f = Figure()
    for i in range(12):                                                  # the water
        f.plate(at(-88.0 + 16.0 * i, -104.0 + 1.0 * (i % 2)), UP, RIGHT, (50.0, 6.0, 15.0), "water")
    for x, top, z, head in ((-88.0, 58.0, 0.0, 1), (-70.0, 88.0, -9.0, 1), (-52.0, 52.0, 6.0, 0), (-37.0, 96.0, -8.0, 1), (-19.0, 40.0, -10.0, 0), (66.0, 92.0, -8.0, 1), (80.0, 60.0, 5.0, 0), (94.0, 80.0, -4.0, 1)):
        chain(f, ((x, -101.0), (x + 1.6 * math.sin(x), top)), 4.2, 3.4, "reed", 4.2, step=13.0, z=z)
        if head:
            f.plate(at(x + 1.6 * math.sin(x), top + 8.0, z), NEAR, UP, (8.4, 8.4, 22.0), "reedhead")
        g = 1.0 if x < 26.0 else -1.0
        chain(f, ((x, -54.0), (x - g * 9.0, -22.0), (x - g * 13.0, 0.0), (x - g * 22.0, -8.0)), 5.0, 3.0, "leaf", 2.8, step=9.0, z=z + 5.0)
    prof = ((-66.0, 9.0), (-59.0, 15.0), (-52.0, 20.0), (-45.0, 23.0), (-38.0, 24.0), (-31.0, 24.0), (-24.0, 22.0), (-17.0, 19.6), (-10.0, 17.4), (-3.0, 15.6), (4.0, 14.4), (11.0, 13.6), (18.0, 13.0), (25.0, 13.0), (32.0, 13.6), (39.0, 13.0), (46.0, 10.0))
    for m, (y, w) in enumerate(prof):                                    # three stripes down its front, a dark gap between each
        for g in (-1.0, 0.0, 1.0):
            f.plate(at(26.0 + g * w * 0.68, y, 6.0 - 5.0 * abs(g)), W.unit(NEAR + RIGHT * 0.5 * g), UP, (w * 0.6, 11.0, 6.7), "bittern")
    for m in range(5):                                                   # the bill, at the sky
        f.plate(at(26.0, 54.0 + 7.4 * m, 5.0), NEAR, UP, (6.4 - 0.9 * m, 5.6, 7.0), "bill")
    for g in (-1.0, 1.0):
        f.plate(at(26.0 + 16.0 * g, 43.0, 6.0), NEAR, UP, (8.0, 8.0, 8.0), "eye")
        chain(f, ((26.0 + 6.0 * g, -69.0), (26.0 + 8.0 * g, -84.0), (26.0 + 7.0 * g, -100.0)), 4.4, 4.0, "leg", 4.4, z=3.0)
        for a in (-0.6, 0.2):
            f.plate(at(26.0 + 7.0 * g, -100.0, 6.0) + W.unit(at(math.sin(a + 0.3 * g), 0.0, math.cos(a))) * 7.0, UP, W.unit(at(math.sin(a + 0.3 * g), 0.0, math.cos(a))), (3.0, 3.0, 13.0), "toe")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SaysAh": (says_ah, "A cleaner shrimp working in the wide open mouth of a moray eel.", "The bravest dentist in the sea. Each element is its own plant."),
    "JustAnotherReed": (just_another_reed, "A bittern hiding among reeds with its bill straight up.", "When the wind blows, it sways too. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
