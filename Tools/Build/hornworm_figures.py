#!/usr/bin/env python3
"""A hornworm and its wasps."""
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


def full_of_guests():
    """A hornworm carrying the cocoons of the wasps that ate it from inside: a fat ringed caterpillar hangs along the underside of a leaning stem, head at the left, a curved horn at its tail end, stout paired feet gripping the stem; its back, turned down, is set all over with little upright egg-shaped cocoons like grains of rice; one small wasp with long feelers has just come out of one and stands off below."""
    f = Figure()
    v = W.unit(at(1.0, 0.1))
    n_ = W.unit(at(0.1, -1.0))                                           # down from the stem
    o = at(0.0, 58.0)
    for m in range(21):
        f.plate(o + v * (9.4 * (m - 10)), NEAR, v, (9.0, 9.0, 9.0), "stem")
    for x, s in ((-58.0, 1.0), (30.0, 1.0)):                             # two leaves above
        u = W.unit(at(0.6, 1.0))
        for m, w in enumerate((5.0, 13.0, 20.0, 23.0, 22.0, 17.0, 10.0, 4.0)):
            f.plate(o + v * x - n_ * 8.0 + u * (6.4 * m), NEAR, u, (w, 4.0, 6.0), "leaf")
    for m in range(13):                                                  # the caterpillar, ring by ring
        q = (m - 6.0) / 7.0
        w = 31.0 * (1.0 - 0.34 * abs(q) ** 3)
        c = o + v * (11.0 * (m - 6)) + n_ * (14.0 + 0.5 * w)
        f.plate(c, NEAR, v, (w, 0.86 * w, 6.6), "worm")
        f.plate(c + v * 5.4, NEAR, v, (w - 6.0, 0.86 * w - 6.0, 3.2), "seam")
        if m in (1, 2, 3, 6, 7, 8, 9, 12):                               # feet up to the stem
            f.plate(o + v * (11.0 * (m - 6)) + n_ * 9.6, NEAR, n_, (6.0, 10.0, 7.6), "foot")
        f.plate(c + NEAR * (0.43 * w + 2.0), NEAR, UP, (4.4, 3.0, 4.4), "spot")
    for m, w in enumerate((23.0, 17.0)):
        f.plate(o + v * (-77.0 - 6.0 * m) + n_ * 27.0, NEAR, v, (w, 0.86 * w, 5.8), "head")
    H = o + v * 75.0 + n_ * 26.0                                         # the horn on its tail
    for m in range(4):
        f.plate(H + v * (5.0 * m) + n_ * (0.8 * m * m), NEAR, W.unit(v + n_ * 0.32 * m), (7.0 - 1.4 * m, 7.0 - 1.4 * m, 5.6), "horn")
    for j, z in enumerate((-11.0, 0.0, 11.0)):                           # the cocoons
        for m in range(12):
            x = -58.0 + 10.4 * m + 3.4 * (j - 1)
            if j == 2 and m == 5:
                continue
            c = o + v * x + n_ * (52.0 - 0.012 * z * z - 3.0 * abs(x / 70.0) ** 3) + NEAR * z
            for e, w in ((0.0, 5.6), (5.0, 6.4), (10.0, 4.4)):
                f.plate(c + n_ * e, NEAR, n_, (w, w, 4.7), "cocoon")
    X = at(16.0, -46.0)                                                  # the wasp
    for m, w in enumerate((8.0, 7.0, 0.0, 9.0, 11.0, 9.0, 3.0, 8.0, 11.0, 10.0, 7.0, 4.0)):
        if w:
            f.plate(X + RIGHT * (4.8 * m - 26.0) + UP * (-0.05 * (m - 5) ** 2), NEAR, RIGHT, (w, w, 4.5), "wasp")
    for a, L in ((0.75, 40.0), (0.35, 30.0)):
        u = W.unit(at(1.0, a))
        for m in range(5):
            f.plate(X + UP * 6.0 - RIGHT * 6.0 + u * (6.0 + L / 5 * m) + NEAR * (3.0 if a > 0.5 else -3.0), NEAR, u, (6.0 + 2.6 * m if m < 4 else 9.0, 2.6, L / 5 * 0.94), "wing")
    for dx, dy in ((-24.0, 12.0), (-28.0, 4.0)):
        x0, y0 = float(X @ RIGHT) - 28.0, float(X @ UP)
        chain(f, ((x0, y0), (x0 + 0.4 * dx, y0 + dy), (x0 + dx, y0 + 1.4 * dy)), 2.6, 2.2, "feeler", 2.6, step=5.4)
    for a, b in ((-10.0, -16.0), (-4.0, -2.0), (3.0, 14.0)):
        x0, y0 = float(X @ RIGHT), float(X @ UP)
        chain(f, ((x0 + a, y0 - 5.0), (x0 + b, y0 - 11.0), (x0 + 1.4 * b, y0 - 22.0)), 2.6, 2.2, "wasp leg", 2.6, step=5.0, z=5.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FullOfGuests": (full_of_guests, "A hornworm set all over with wasp cocoons.", "They moved in as eggs and ate at home. Now they are moving out. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
