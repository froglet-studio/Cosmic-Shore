#!/usr/bin/env python3
"""The tip of a root cut lengthways and enlarged: rows of cells, a core of pipes, root hairs, and a cap over the end."""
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


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def digs_with_its_hat(seed=0):
    """The end of a root cut down its length and very much enlarged: long rows of block-shaped cells, tall at the top and
    smaller and smaller toward the tip, a core of pipes up the middle, fine hairs one cell long standing out from both sides
    high up, and over the very end a loose cap of cells, some of them rubbing off into the soil."""
    f = Figure()

    def half(y):                                                          # half the width of the root at a height
        return 34.0 if y > -52 else 34.0 * math.sqrt(max(0.0, 1.0 - ((-52 - y) / 34.0) ** 2))
    y = 112.0
    row = 0
    while y > -84:
        h = 25.0 if y > 60 else 25.0 - 17.5 * min(1.0, (60 - y) / 110.0)
        c = y - h / 2
        w = half(c - h * 0.3)
        for s in (-1.0, 1.0):
            for k, (a, b) in enumerate(((10.0, 21.5), (22.5, 34.0))):
                a, b = a * w / 34.0, b * w / 34.0
                if b - a < 3.5:
                    continue
                rim(f, ((s * a, y - 0.8), (s * b, y - 0.8), (s * b, y - h + 0.8), (s * a, y - h + 0.8)), "cell", 2.4, 8.0, step=7.0)
                if h < 20:
                    f.plate(at(s * (a + b) / 2, c, 1), NEAR, UP, (3.2, 4.0, 3.2), "nucleus")
        if y > 34:                                                        # root hairs
            for s in (-1.0, 1.0):
                for g in (0.28, 0.72):
                    yy = y - h * g
                    L = 48.0 - 16.0 * abs(math.sin(2.1 * row + 3 * g))
                    chain(f, ((s * 36, yy, 0), (s * (36 + L * 0.5), yy - 3 + 5 * math.sin(row + g), 3), (s * (36 + L), yy - 10 * g, 5)), 3.6, 1.8, "root hair", 3.0, step=5.6)
        y -= h
        row += 1
    for x in (-5.6, 0.0, 5.6):                                            # the pipes
        chain(f, ((x, 112, 2), (x, 16, 2)), 3.0, 3.0, "pipe", 5.0, step=6.4)
    for i in range(4):                                                    # rings that keep a pipe open
        pass
    for r, n0, z in ((42.0, 11, 0.0), (51.0, 13, 0.0)):                   # the cap
        for i in range(n0):
            a = math.pi * (1.0 + (i + 0.5) / n0)
            u = at(math.cos(a), 0.95 * math.sin(a))
            f.plate(at(0, -56) + u * r, NEAR, W.unit(np.cross(u, NEAR)), (6.4, 7.0, math.pi * r / n0 * 0.86), "root cap")
    for x, yy in ((-56, -70), (-44, -96), (30, -110), (58, -84), (6, -118)):
        orb(f, x, yy, 0, 3.8, "cell rubbed off")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PushesWithItsHat": (digs_with_its_hat, "The tip of a root cut lengthways and enlarged: rows of cells, a core of pipes, root hairs, and a cap over the end.", "It wears its hat out and grows another. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
