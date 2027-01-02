#!/usr/bin/env python3
"""An orchid and the moth it foretold."""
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


def foretold():
    """Darwin's orchid and the moth it foretold: at the left an orchid flower side on, a star of pointed petals on a bent stalk with a thin hollow spur as long as an arm hanging straight down from it; at the right a big hawkmoth hovering, thick furry body, long narrow wings raised, its uncoiled tongue as long as the spur reaching into the flower's mouth, drops of nectar right at the bottom of the spur."""
    f = Figure()
    O = at(-46.0, 48.0)
    for q in range(6):                                                   # the star, tipped toward the moth
        a = TAU * q / 6 + 0.52
        A = W.unit(at(0.62, 0.0, 0.78))
        v = W.unit(UP * math.sin(a) + W.unit(np.cross(UP, A)) * math.cos(a) - A * 0.18)
        n = W.unit(np.cross(v, np.cross(A, v)))
        for m, w in enumerate((8.0, 12.0, 9.6, 5.0)):
            f.plate(O + v * (8.0 + 8.4 * m), n, v, (w, 2.6, 8.0), "petal")
    for m, w in enumerate((8.0, 13.0, 15.0)):                            # the lip, a pale shell
        f.plate(O + at(3.0 + 4.6 * m, -3.0 - 1.6 * m), W.unit(at(0.35, 1.0)), RIGHT, (w, 2.6, 4.4), "lip")
    chain(f, ((-50.0, 47.0), (-55.0, 38.0), (-54.0, 0.0), (-50.0, -50.0), (-52.0, -104.0)), 5.4, 4.2, "spur", 5.0, step=8.0)
    f.plate(at(-52.0, -108.0), NEAR, UP, (8.0, 8.0, 8.0), "nectar")
    chain(f, ((-52.0, 50.0), (-66.0, 58.0), (-78.0, 48.0), (-86.0, 20.0), (-90.0, -20.0)), 4.6, 6.0, "stalk", 4.6, step=8.0)
    for m in range(5):                                                   # one strap of a leaf
        f.plate(at(-88.0 + 1.0 * m, -28.0 - 13.0 * m), NEAR, W.unit(at(0.08, -1.0)), (13.0 - 1.6 * m, 4.0, 12.6), "leaf")
    d = W.unit(at(-1.0, 0.10))                                           # the moth faces the flower
    e = W.unit(np.cross(d, NEAR))
    if e[1] < 0:
        e = -e
    H = at(38.0, 50.0)
    for m, w in enumerate((9.0, 13.0, 14.0)):
        f.plate(H - d * 5.0 * m, NEAR, d, (w, w, 4.8), "head")
    f.plate(H - d * 3.0 + NEAR * 7.4 + e * 1.0, NEAR, d, (5.0, 2.4, 5.0), "eye")
    for m, w in enumerate((18.0, 20.0, 20.0, 18.0, 15.0, 13.0, 11.0, 8.6, 6.0, 3.4)):
        f.plate(H - d * (15.0 + 5.6 * m) - e * 0.10 * m * m, NEAR, d, (w, 0.9 * w, 5.4), "moth")
    for z in (3.0, -3.0):
        chain(f, [tuple((H + d * a + e * b)[:2]) for a, b in ((0.0, 6.0), (8.0, 15.0), (12.0, 25.0))], 2.8, 2.2, "feeler", 2.4, step=5.0, z=z)
    chain(f, ((34.0, 46.0), (12.0, 36.0), (-8.0, 34.0), (-26.0, 44.0), (-36.0, 47.0)), 2.6, 2.2, "tongue", 2.6, step=6.0)
    S = H - d * 20.0 + e * 6.0
    for near, a0, z in ((True, 1.15, 9.0), (False, 1.85, -9.0)):           # long narrow wings, lifted
        for m in range(3):                                               # fore wing: three long bands
            u = at(math.cos(a0 - 0.13 * m), math.sin(a0 - 0.13 * m))
            for q in range(5):
                r = 8.0 + 12.0 * (q + 0.5)
                f.plate(S + u * r + NEAR * z, NEAR, u, (min(0.125 * r, 7.4 - 1.6 * m * (q > 3)), 2.6, 11.4), "wing")
        for m in range(2):                                               # hind wing
            b = a0 - (0.48 + 0.2 * m)
            u = at(math.cos(b), math.sin(b))
            for q in range(3):
                r = 10.0 + 11.0 * (q + 0.5)
                f.plate(S - e * 3.0 + u * r + NEAR * z, NEAR, u, (min(0.19 * r, 7.0), 2.6, 10.4), "wing")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "Foretold": (foretold, "An orchid with a spur as long as an arm, and the hawkmoth whose tongue is just as long.", "Somebody saw the flower and said there must be a tongue that long. It took forty years to turn up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
