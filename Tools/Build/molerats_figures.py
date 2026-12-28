#!/usr/bin/env python3
"""Two naked mole-rats digging a tunnel, one behind the other, and the soil flying out of the hill."""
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


def teeth_first(seed=0):
    """Naked mole-rats digging, the ground cut open: a long tunnel from the left to the blind end at the right; three of
    them in it nose to tail, sausage bodies with folds, tiny eyes, stub legs, thin tails, two great front teeth
    outside the lips; the first gnaws the wall, the ones behind kick the soil back; at the left the shaft up to the
    top, where the last one's hind feet throw the soil out in a plume from a little hill."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.88 * p + RIGHT * 6.0 + UP * 4.0, n, a, tuple(0.88 * v for v in s), part)
    rat = ((-34, -4), (-32, 6), (-22, 13), (-6, 15), (10, 14), (22, 14), (32, 10), (38, 4), (39, -2), (35, -7), (28, -9), (22, -11), (6, -12), (-14, -13), (-28, -11))
    def one(X, Y, k):
        shape(f, rat, X, Y, k, "mole-rat", 13.0, 3.7, holes=((26, 5, 3.6),))
        for g in (-1.0, 1.0):                                             # the teeth, top and bottom
            chain(f, ((X + 40 * k, Y - 1 * k + 3.4 * g, 0), (X + 48 * k, Y - 1 * k + 7.4 * g, 0), (X + 57 * k, Y - 1 * k + 5.4 * g, 0), (X + 61 * k, Y - 1 * k + 1.8 * g, 0)), 4.4, 3.0, "teeth", 9.0, step=4.0)
        for x in (18.0, -20.0):
            for z in (6.0, -6.0):
                bar(f, at(X + x * k, Y - 11 * k, z), at(X + (x + 3) * k, Y - 18 * k, 1.3 * z), 4.4, 4.0, "foot", 5.0)
        chain(f, ((X - 34 * k, Y - 5 * k, 0), (X - 46 * k, Y - 9 * k, 0)), 3.0, 1.8, "tail", 3.0, step=4.6)
    one(42.0, -22.0, 0.92)
    one(-52.0, -22.0, 0.92)
    for i in range(27):                                                   # the ground, cut, open where the tunnel is
        x = -98.0 + 7.8 * i
        for j in range(14):
            y = 38.0 - 8.0 * j
            tunnel = -46.0 < y < 1.0 and x < 97.0 - 0.02 * (y + 22.0) ** 2 and x > -92.0
            shaft = -90.0 < x < -72.0 and y > -40.0
            if tunnel or shaft:
                continue
            f.plate(at(x, y, 0.0), NEAR, RIGHT, (7.2, 22.0, 7.0), "ground")
    rng = np.random.default_rng(9)
    for g in (-1.0, 1.0):                                                 # the little hill, and the soil flying out of it
        for j in range(3):
            f.plate(at(-81.0 + g * (12.0 + 6.0 * j), 50.0 - 5.0 * j), NEAR, W.unit(at(1.0, -0.8 * g)), (8.0, 18.0, 7.0), "hill")
    for i in range(34):
        q = float(rng.uniform(0.1, 1.0))
        a = 1.15 + 0.42 * float(rng.normal())
        f.plate(at(-81.0 + 46.0 * q * math.cos(a) + 6.0 * q, 50.0 + 44.0 * q * math.sin(a), 6.0 * float(rng.normal())), NEAR, at(math.cos(3.0 * i), math.sin(3.0 * i)), (4.0, 4.0, 4.0), "flying soil")
    for i in range(12):
        f.plate(at(-1.0 - 1.0 * i + 4.0 * float(rng.normal()), -36.0 + 5.0 * abs(float(rng.normal())), 4.0 * float(rng.normal())), NEAR, at(math.cos(3.0 * i), math.sin(3.0 * i)), (4.0, 4.0, 4.0), "loose soil")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TeethFirst": (teeth_first, "Two naked mole-rats digging a tunnel, one behind the other, and the soil flying out of the hill.", "Nobody sees much down here, and nobody has asked to. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
