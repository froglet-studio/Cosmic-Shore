#!/usr/bin/env python3
"""A kestrel."""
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


def hangs_on_the_wind():
    """A kestrel hunting: at the top the bird hanging still in the air, seen side on, body tilted, head bent straight down, wings lifted and beating, tail spread in a fan and pushed down; far below in the grass a small vole at the mouth of its hole; two dotted lines run down from the eye to it."""
    f = Figure()
    for i in range(13):
        f.plate(at(-84.0 + 14.0 * i, -106.0 + 1.4 * math.sin(1.9 * i)), NEAR, UP, (13.4, 50.0, 10.0), "ground")
    for i, (x, h, b) in enumerate(((-84.0, 26.0, 6.0), (-70.0, 20.0, -5.0), (-56.0, 30.0, 7.0), (-42.0, 22.0, -6.0), (-28.0, 26.0, -6.0), (42.0, 24.0, 6.0), (56.0, 30.0, -6.0), (68.0, 20.0, 7.0), (80.0, 28.0, 5.0))):
        chain(f, ((x, -101.0), (x + 0.3 * b, -101.0 + 0.6 * h), (x + b, -101.0 + h)), 4.6, 2.4, "grass", 3.0, step=8.0, z=12.0 * math.sin(2.0 * i))
    A = at(-24.0, 46.0)                                                  # the body, tail low at the left, shoulders high
    d = W.unit(at(1.0, 0.62))
    e = W.unit(np.cross(d, NEAR))
    for m, w in enumerate((11.0, 16.0, 20.0, 23.0, 24.0, 23.0, 19.0)):
        f.plate(A + d * 6.4 * m, NEAR, d, (w, 0.8 * w, 6.2), "kestrel")
    H = A + d * 50.0 + at(7.0, 0.0)                                     # the head, looking straight down
    for m, w in enumerate((16.0, 21.0, 22.0, 18.0)):
        f.plate(H + at(0.0, 9.0 - 5.6 * m), NEAR, UP, (w, 14.0, 5.4), "head")
    chain(f, ((float(H @ RIGHT) + 1.0, float(H @ UP) - 10.0), (float(H @ RIGHT) - 1.0, float(H @ UP) - 17.0), (float(H @ RIGHT) - 6.0, float(H @ UP) - 20.0)), 6.0, 3.0, "beak", 5.0, step=4.6)
    f.plate(H + at(3.0, 0.0, 8.0), NEAR, UP, (4.4, 3.0, 4.4), "eye")
    for m in range(5):                                                   # the tail, a fan
        a = -2.5 + 0.2 * (m - 2.0)
        u = at(math.cos(a), math.sin(a))
        for n in range(3):
            f.plate(A + at(1.0, 0.0) + u * (12.0 + 11.6 * (n + 0.5)), NEAR, u, (0.19 * (12.0 + 11.6 * (n + 0.5)), 3.0, 11.2), "tail")
    for z, lean, Ls in ((9.0, -0.75, (22.0, 34.0, 44.0, 54.0, 62.0, 56.0)), (-9.0, 0.25, (24.0, 36.0, 46.0, 54.0, 60.0, 50.0))):
        w = W.unit(at(lean, 1.0))                                        # both wings up
        g = W.unit(np.cross(w, NEAR))
        for m, L in enumerate(Ls):
            r = A + d * 30.0 + e * 11.0 + g * 6.6 * (m - 2.5) + NEAR * z
            n = 2 if L < 40.0 else 3
            for k in range(n):
                f.plate(r + w * (2.0 + L * (k + 0.5) / n), NEAR, w, (6.2, 3.0, L / n * 0.98), "wing")
    for x, z in ((-14.0, 5.0), (-7.0, -5.0)):                            # feet tucked
        f.plate(at(x, 36.0, z), NEAR, W.unit(at(0.5, -1.0)), (4.0, 4.0, 8.0), "foot")
    V = at(12.0, -98.0, 8.0)                                             # the vole
    for x, lo, hi in ((-18.0, 3.0, 15.0), (-12.4, 1.0, 22.0), (-6.8, 0.0, 26.0), (-1.2, 0.0, 27.0), (4.4, 0.0, 26.0), (10.0, 0.0, 23.0), (15.6, 2.0, 18.0), (21.2, 4.0, 12.0)):
        f.plate(V + at(x, (lo + hi) / 2), NEAR, UP, (5.4, 18.0, hi - lo), "vole")
    f.plate(V + at(8.0, 27.0), NEAR, UP, (7.0, 12.0, 7.0), "ear")
    f.plate(V + at(15.0, 13.0, 9.6), NEAR, UP, (3.4, 2.4, 3.4), "eye")
    chain(f, ((-10.0, -93.0), (-19.0, -93.0), (-26.0, -97.0)), 2.6, 2.2, "voletail", 2.6, step=5.0, z=8.0)
    for m in range(8):                                                   # where it is looking
        q = (m + 0.5) / 8
        a, b = H + at(6.0, -12.0), V + at(6.0, 26.0) - NEAR * 8.0
        f.plate(a + (b - a) * q, NEAR, b - a, (2.2, 2.2, 6.4), "look")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HangsOnTheWind": (hangs_on_the_wind, "A kestrel hanging still in the air with its head bent down, and a vole in the grass far below.", "Everything moves but its eyes. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
