#!/usr/bin/env python3
"""A cookiecutter shark and a tuna."""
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


def takes_a_plug():
    """A cookiecutter shark and what it leaves behind: above, a big tuna side on with two perfectly round holes punched in its flank; below, much smaller in life but drawn large, a cigar-shaped shark with a huge round eye, small fins set far back, and a wide mouth with a row of tall saw teeth along the lower jaw; between them the round plug of flesh it has just cut, shaped like a biscuit."""
    f = Figure()
    side = ((-88.0, 4.0), (-72.0, 14.0), (-48.0, 24.0), (-18.0, 29.0), (14.0, 26.0), (42.0, 15.0), (64.0, 5.0), (86.0, 32.0), (79.0, 1.0), (86.0, -30.0), (64.0, -4.0), (42.0, -12.0), (14.0, -23.0), (-18.0, -26.0), (-48.0, -20.0), (-72.0, -9.0))
    shape(f, side, 0.0, 66.0, 1.0, "tuna", 5.0, 5.8, holes=((-20.0, 4.0, 12.0), (20.0, 2.0, 12.0), (-70.0, 6.0, 5.0)))
    for x in (-20.0, 20.0):                                              # a rim round each bite
        for m in range(14):
            a = TAU * m / 14
            f.plate(at(x + 12.6 * math.cos(a), 66.0 + (4.0 if x < 0 else 2.0) + 12.6 * math.sin(a), 13.0), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (3.0, 4.0, 5.2), "bite")
    for x, s, L in ((-4.0, 1.0, 20.0), (10.0, -1.0, 18.0)):              # tuna's sickle fins
        for m in range(4):
            f.plate(at(x + 5.0 * m, 66.0 + s * (30.0 - 0.0 * m + L / 4 * m) - (0.0 if s > 0 else -2.0)), NEAR, W.unit(at(0.8, s)), (9.0 - 2.0 * m, 4.0, L / 4 * 1.2), "fin")
    for m in range(5):
        f.plate(at(40.0 + 5.6 * m, 84.0 - 2.6 * m), NEAR, W.unit(at(0.7, 1.0)), (3.0, 3.0, 5.0), "finlet")
        f.plate(at(40.0 + 5.6 * m, 50.0 + 2.4 * m), NEAR, W.unit(at(0.7, -1.0)), (3.0, 3.0, 5.0), "finlet")
    Y = -58.0                                                            # the shark, nose left
    for m, w in enumerate((14.0, 22.0, 27.0, 30.0, 32.0, 33.0, 33.0, 33.0, 32.0, 31.0, 30.0, 28.0, 25.0, 22.0, 18.0, 14.0, 11.0)):
        x = -72.0 + 8.0 * m
        if 1 <= m <= 4:                                                  # the mouth: the lower half stands off
            f.plate(at(x, Y + 0.24 * w), NEAR, RIGHT, (0.56 * w, 0.9 * w, 7.6), "shark")
        else:
            f.plate(at(x, Y), NEAR, RIGHT, (w, 0.9 * w, 7.6), "shark")
    for m in range(5):
        f.plate(at(-66.0 + 7.6 * m, Y - 21.0 + 0.5 * m), NEAR, W.unit(at(1.0, 0.06)), (6.0, 26.0, 7.2), "jaw")
        f.plate(at(-66.0 + 7.6 * m, Y - 12.4 + 0.5 * m, 10.0), NEAR, UP, (5.6, 4.0, 10.0), "saw tooth")
    for m, w in enumerate((8.0, 13.0, 13.0, 8.0)):
        f.plate(at(-54.0, Y + 6.0 + 3.6 * m - 2.0, 17.0), NEAR, UP, (w, 5.0, 3.4), "eye")
    for m in range(5):                                                   # gill slits
        f.plate(at(-26.0 + 5.0 * m, Y + 1.0, 17.0), NEAR, UP, (2.0, 2.4, 11.0), "gill")
    for x in (34.0, 48.0):
        for m in range(3):
            f.plate(at(x + 3.4 * m, Y + 17.0 + 4.4 * m - 0.16 * (x - 34.0)), NEAR, W.unit(at(0.6, 1.0)), (9.0 - 2.4 * m, 4.0, 5.0), "fin")
    for s in (-1.0, 1.0):
        for m in range(5):
            f.plate(at(65.0 + 3.6 * m, Y + s * (4.0 + 5.0 * m)), NEAR, W.unit(at(0.6, s)), (12.0 - 1.4 * m, 4.0, 5.8), "shark tail")
    for m, w in enumerate((17.0, 21.0, 22.0)):                           # the plug
        f.plate(at(-24.0, -8.0 - 4.4 * m), NEAR, UP, (w, w, 4.0), "plug")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TakesAPlug": (takes_a_plug, "A cookiecutter shark and the round bites it took from a tuna.", "One neat round mouthful, and gone. The tuna is annoyed, mostly. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
