#!/usr/bin/env python3
"""A snapping turtle."""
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


def free_worm():
    """An alligator snapping turtle fishing with its own tongue: side on on the bottom of a pond, a great rough shell with three rows of peaks, a thick saw-edged tail and clawed feet; its heavy head has a hooked beak and the jaws are propped wide open, and on the lower jaw stands a little worm that wriggles; a small fish comes nosing in from the left to look at it."""
    f = Figure()
    G = -64.0
    X = 34.0
    for a, lo, hi in ((-32.0, 10.0, 32.0), (-24.0, 8.0, 42.0), (-16.0, 7.0, 49.0), (-8.0, 7.0, 53.0), (0.0, 7.0, 54.0), (8.0, 7.0, 53.0), (16.0, 7.0, 49.0), (24.0, 8.0, 42.0), (32.0, 10.0, 32.0)):
        f.plate(at(X + a, G + (lo + hi) / 2), NEAR, UP, (7.4, 40.0, hi - lo), "shell")
    for a, b in ((-20.0, 50.0), (0.0, 59.0), (20.0, 51.0)):                # the peaks along the back
        for m, w in enumerate((11.0, 6.0)):
            f.plate(at(X + a, G + b + 5.4 * m), NEAR, UP, (w, 11.0 - 4.0 * m, 5.0), "peak")
    for a, b in ((-22.0, 30.0), (-4.0, 34.0), (14.0, 32.0)):               # and along the side
        f.plate(at(X + a, G + b, 23.0), NEAR, UP, (8.0, 5.0, 8.0), "peak")
    chain(f, ((X + 36.0, G + 16.0), (X + 48.0, G + 9.0), (X + 64.0, G + 5.0)), 10.0, 4.6, "tail", 9.0, step=7.0)
    for m in range(3):
        f.plate(at(X + 43.0 + 7.4 * m, G + 20.0 - 3.4 * m), NEAR, W.unit(at(0.3, 1.0)), (4.6, 4.0, 6.6), "tail")
    for x, z in ((-24.0, 14.0), (22.0, 14.0), (-18.0, -16.0), (28.0, -16.0)):
        f.plate(at(X + x, G + 4.0, z), NEAR, UP, (14.0, 13.0, 8.0), "foot")
        for d in (-1.0, 0.0, 1.0):
            f.plate(at(X + x - 9.0, G + 1.0, z + 4.4 * d), UP, RIGHT, (3.0, 3.0, 6.6), "claw")
    H = X - 38.0                                                         # the neck and the head, mouth open to the left
    for m, h in enumerate((21.0, 25.0, 31.0, 31.0)):
        f.plate(at(H - 6.6 * m, G + 25.0 + 1.0 * m), NEAR, UP, (6.3, 25.0, h), "head")
    u = W.unit(at(-1.0, 0.46))
    for m, w in enumerate((17.0, 16.0, 14.0, 12.0, 10.0)):
        f.plate(at(H - 21.0, G + 37.0) + u * (5.0 + 6.4 * m), NEAR, u, (w, 23.0 - 2.0 * m, 6.1), "jaw")
    f.plate(at(H - 52.0, G + 46.0), NEAR, W.unit(at(-0.25, -1.0)), (6.0, 8.0, 13.0), "beak")
    d = W.unit(at(-1.0, -0.22))
    for m, w in enumerate((10.0, 9.4, 8.6, 8.0)):
        f.plate(at(H - 21.0, G + 14.0) + d * (5.0 + 6.4 * m), NEAR, d, (w, 23.0 - 2.0 * m, 6.1), "jaw")
    f.plate(at(H - 48.0, G + 11.0), NEAR, W.unit(at(-0.2, 1.0)), (5.0, 7.0, 9.0), "beak")
    f.plate(at(H - 16.0, G + 37.0, 14.6), NEAR, UP, (5.6, 4.0, 5.6), "eye")
    chain(f, ((H - 40.0, G + 13.0), (H - 46.0, G + 19.0), (H - 38.0, G + 25.0), (H - 45.0, G + 31.0)), 5.0, 4.4, "worm", 5.0, step=4.6)
    F = at(-80.0, G + 26.0)                                              # the fish, facing right
    for m, h in enumerate((15.0, 6.0, 10.0, 15.0, 17.0, 14.0, 8.0)):
        f.plate(F + RIGHT * (5.0 * m - 15.0), NEAR, UP, (4.7, 8.0, h), "fish")
    f.plate(F + RIGHT * 10.0 + UP * 2.0 + NEAR * 5.0, NEAR, UP, (3.4, 3.0, 3.4), "eye")
    for m in range(10):
        f.plate(at(-100.0 + 22.0 * m, G - 5.0 - (m % 2)), UP, NEAR, (21.0, 5.0, 60.0), "mud")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FreeWorm": (free_worm, "An alligator snapping turtle luring a fish with the worm on its tongue.", "There is no such thing. The fish is about to be told. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
