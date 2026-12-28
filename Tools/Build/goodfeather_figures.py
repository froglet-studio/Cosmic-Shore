#!/usr/bin/env python3
"""A bird that fishes with bait."""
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


def body(f, pts, part, w=6.4, deep=0.8, thick=20.0):
    """A solid side view: upright strips (x, bottom, top)."""
    for x, lo, hi in pts:
        h = hi - lo
        n = 2 if h > 46.0 else 1
        for k in range(n):
            f.plate(at(x, lo + h * (k + 0.5) / n), NEAR, UP, (w, min(thick, max(5.0, deep * h)), h / n * 0.985), part)


def bait():
    """How a green heron fishes with bait, in two pictures one over the other: above, the hunched bird on the bank drops a feather on the water; below, a fish comes up to it and the neck shoots out to full length and takes the fish."""
    f = Figure()
    for y0, strike in ((34.0, False), (-74.0, True)):
        for i, h in enumerate((44.0, 40.0, 36.0, 32.0, 24.0)):           # the bank, a stepped block at the left
            f.plate(at(-88.0 + 13.0 * i, y0 - 26.0 + h / 2), NEAR, UP, (12.4, 40.0, h), "bank")
        for i in range(5 if not strike else 0):                          # and its foot, down in the water
            f.plate(at(-88.0 + 13.0 * i, y0 - 36.0), NEAR, UP, (12.4, 40.0, 19.0), "bank")
        for i in range(9):                                               # the top of the water, one thin wavy line
            f.plate(at(-19.0 + 13.0 * i, y0 + 0.0 + 1.6 * math.sin(1.4 * i)), UP, RIGHT, (36.0, 2.6, 12.4), "water")
        L = y0 + 18.0                                                    # where the bird stands
        for x in (-62.0, -52.0):
            chain(f, ((x, L), (x - 3.0, L + 9.0), (x + 2.0, L + 17.0)), 3.4, 3.4, "leg", 3.4, step=8.0, z=5.0 if x < -55 else -5.0)
            f.plate(at(x + 3.0, L - 0.6, 5.0 if x < -55 else -5.0), UP, RIGHT, (6.0, 2.6, 12.0), "foot")
        if not strike:
            body(f, ((-88.0, L + 16.0, L + 21.0), (-81.6, L + 15.0, L + 26.0), (-75.2, L + 14.0, L + 31.0), (-68.8, L + 13.0, L + 36.0), (-62.4, L + 13.0, L + 41.0), (-56.0, L + 14.0, L + 45.0), (-49.6, L + 17.0, L + 48.0), (-43.2, L + 23.0, L + 50.0), (-36.8, L + 29.0, L + 50.0), (-30.4, L + 33.0, L + 47.0)), "bird")
            tip = (4.0, L + 28.0)
            chain(f, ((-27.0, L + 41.0), tip), 7.0, 3.0, "bill", 5.0, step=8.0)
            f.plate(at(-33.0, L + 43.0, 9.4), NEAR, UP, (4.0, 3.0, 4.0), "eye")
            chain(f, ((-40.0, L + 51.0), (-52.0, L + 54.0)), 3.4, 2.4, "crest", 3.0, step=6.0)
            F = at(15.0, y0 + 13.0, 2.0)                                 # the feather, on its way down
        else:
            body(f, ((-88.0, L + 20.0, L + 25.0), (-81.6, L + 18.0, L + 29.0), (-75.2, L + 16.0, L + 32.0), (-68.8, L + 14.0, L + 34.0), (-62.4, L + 13.0, L + 34.0), (-56.0, L + 13.0, L + 33.0), (-49.6, L + 13.0, L + 31.0), (-43.2, L + 14.0, L + 28.0)), "bird")
            chain(f, ((-39.0, L + 20.0), (-20.0, L + 14.0), (-2.0, L + 9.0)), 10.0, 7.0, "neck", 8.0, step=8.0)
            body(f, ((3.0, L + 0.0, L + 12.0), (9.0, L - 3.0, L + 10.0), (15.0, L - 5.0, L + 6.0)), "bird", w=5.8)
            f.plate(at(9.0, L + 5.0, 8.4), NEAR, UP, (3.6, 3.0, 3.6), "eye")
            chain(f, ((19.0, L + 5.0), (36.0, L + 4.0)), 4.4, 3.0, "bill", 4.0, step=7.0)
            chain(f, ((17.0, L - 3.0), (33.0, L - 11.0)), 4.0, 3.0, "bill", 4.0, step=7.0)
            F = at(4.0, y0 + 4.6, 14.0)                                  # the feather, afloat
        d = W.unit(at(1.0, 0.5 if not strike else 0.06))
        e = W.unit(np.cross(d, NEAR))
        for m in range(3):                                               # its bare quill, then the vane, wide and then a point
            f.plate(F + d * (4.6 * (m - 4.2)), NEAR, d, (1.8, 1.8, 4.4), "feather")
        for m in range(7):
            w = (6.0, 9.0, 9.6, 9.0, 7.6, 5.4, 2.6)[m]
            for g in (-1.0, 1.0):
                f.plate(F + d * (4.2 * (m - 0.7)) + e * g * w * 0.42, NEAR, W.unit(e * g + d * 0.7), (3.6, 1.8, w * 0.95), "feather")
        X, Y = (51.0, y0 + 15.0) if strike else (56.0, y0 - 20.0)
        for m, h in enumerate((7.0, 13.0, 17.0, 17.0, 13.0, 8.0)):       # a fish, its head to the left
            f.plate(at(X - 18.0 + 6.0 * m, Y), NEAR, UP, (5.7, 0.6 * h, h), "fish")
        for g in (-1.0, 1.0):
            f.plate(at(X + 20.0, Y + 5.0 * g), NEAR, W.unit(at(1.0, 0.9 * g)), (5.0, 3.0, 12.0), "tail")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThrowsAwayAFeather": (bait, "A green heron fishing with bait: a feather dropped on the water above, the fish taken below.", "Patience, and one good feather. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
