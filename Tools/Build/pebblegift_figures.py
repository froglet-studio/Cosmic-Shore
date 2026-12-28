#!/usr/bin/env python3
"""A penguin bringing another a pebble."""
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


def the_nicest_one():
    """An Adelie penguin giving another a pebble: two penguins side on, face to face; the left one bends low with a round stone in its short beak, held out; the right one stands tall in a nest that is a ring of stones, its beak pointing down at the gift; each has a dark back and a pale front cut apart by a line, a ringed eye, a flipper held back and a stub of a tail; more stones lie about."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.88 * p + UP * 4.0, n, a, tuple(0.88 * v for v in s), part)
    stand = ((-14, -44), (-20, -26), (-21, -4), (-17, 16), (-12, 26), (-15, 34), (-13, 44), (-4, 50), (6, 48), (12, 40), (12, 30), (10, 22), (16, 6), (18, -14), (15, -32), (18, -44), (26, -50), (12, -50), (-10, -50))
    line = [(-3.0 - 0.10 * abs(y + 6.0), float(y), 2.8) for y in range(-38, 20, 4)]
    shape(f, stand, 46.0, 10.0, 1.0, "penguin", 8.0, 3.6, holes=((-3.5, 39.0, 4.6), *line))
    orb(f, 42.5, 49.0, 3.0, 1.9, "eye")
    for m, w in enumerate((7.0, 5.4, 3.4)):
        f.plate(at(29.0 - 4.4 * m, 44.0 - 3.4 * m), NEAR, W.unit(at(-1.0, -0.7)), (w, 8.0 - 2.0 * m, 5.2), "beak")
    f.plate(at(58.0, 14.0, 12.0), NEAR, W.unit(at(0.3, -1.0)), (8.0, 4.0, 36.0), "flipper")
    bow = ((-74, -44), (-76, -26), (-70, -4), (-58, 14), (-44, 24), (-34, 28), (-24, 26), (-16, 18), (-17, 9), (-26, 5), (-32, 0), (-36, -14), (-40, -32), (-44, -44), (-40, -50), (-70, -50), (-86, -48))
    line = [(-68.0 + 1.6 * m + 0.05 * m * m, -36.0 + 4.0 * m, 2.8) for m in range(11)]
    shape(f, bow, 0.0, 10.0, 1.0, "penguin", 8.0, 3.6, holes=((-26.0, 18.0, 4.6), *line))
    orb(f, -26.0, 28.0, 3.0, 1.9, "eye")
    for dy, s in ((2.0, 0.2), (-5.0, -0.1)):                             # beak open round the stone
        for m in range(2):
            f.plate(at(-14.0 + 4.6 * m, 21.0 + dy + s * 4.0 * m), NEAR, RIGHT, (3.6, 7.0, 4.4), "beak")
    f.plate(at(0.5, 19.5), NEAR, W.unit(at(0.4, 1.0)), (11.0, 11.0, 10.0), "pebble")
    f.plate(at(-64.0, 10.0, 12.0), NEAR, W.unit(at(-0.75, -1.0)), (8.0, 4.0, 34.0), "flipper")
    for m in range(14):                                                  # the nest, a ring of stones
        a = TAU * (m + 0.5) / 14
        k = 9.0 if m % 2 else 11.0
        f.plate(at(47.0 + 34.0 * math.cos(a), -47.0, 20.0 * math.sin(a)), NEAR, W.unit(at(math.cos(3.1 * m), 0.8)), (k, k, 0.86 * k), "stone")
    for x, z in ((-14.0, 8.0), (-28.0, 14.0), (0.0, -10.0)):
        f.plate(at(x, -50.0, z), NEAR, W.unit(at(0.5, 0.8)), (8.0, 8.0, 7.0), "stone")
    for m in range(14):
        x = -92.0 + 184.0 * (m + 0.5) / 14
        f.plate(at(x, -60.0), UP, RIGHT, (44.0, 6.0, 12.4), "ground")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TheNicestOne": (the_nicest_one, "A penguin bringing another a pebble.", "It looked at a great many. This was the nicest one. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
