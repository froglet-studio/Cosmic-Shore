#!/usr/bin/env python3
"""Four stores under the ground, cut open: a bulb in layers, a solid corm in paper, a tuber with eyes and a creeping rhizome."""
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



def four_ways_to_save_up(seed=0):
    """Four underground stores cut in half, two over two: a bulb, all layers wrapped one inside another round a bud; a
    corm, solid, with a thin papery coat; a tuber, a solid lump with eyes and a shoot; and a rhizome, a thick jointed stem
    lying on its side with roots below and shoots above."""
    f = Figure()

    def shoot(x, y, h, w=6.0, part="shoot"):
        chain(f, ((x, y, 0), (x + 1, y + h, 0)), w, 0.5 * w, part, 5.0, step=5.0)
    # bulb
    ox, oy = -56.0, 44.0
    for k, part in ((1.0, "outer layer"), (0.76, "layer"), (0.52, "layer"), (0.29, "layer")):
        for s in (-1.0, 1.0):
            chain(f, [(ox + s * k * w, oy - 12 + (y + 12) * (0.55 + 0.45 * k) + 5 * (1 - k), 0) for w, y in ((7, -24), (26, -16), (33, 2), (27, 20), (13, 34), (6, 48))], 4.4, 3.4, part, 7.0, step=5.0)
    chain(f, ((ox, oy - 14, 0), (ox, oy + 5, 0)), 5.4, 3.4, "bud in the middle", 6.0, step=4.8)
    bar(f, at(ox - 13, oy - 30), at(ox + 13, oy - 30), 5.0, 9.0, "flat base", 5.4)
    for d in (-2, -1, 0, 1, 2):
        chain(f, ((ox + 5 * d, oy - 34, 0), (ox + 8 * d, oy - 48, 0)), 2.4, 1.8, "root", 2.4, step=4.8)
    # corm
    ox, oy = 56.0, 48.0
    shape(f, ((-27, -8), (-26, 6), (-15, 15), (0, 18), (15, 15), (26, 6), (27, -8), (15, -17), (-15, -17)), ox, oy, 1.0, "solid middle", 1.0, 3.7)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 14, oy - 25, 0), (ox + s * 33, oy - 14, 0), (ox + s * 35, oy + 6, 0), (ox + s * 20, oy + 24, 0), (ox + s * 6, oy + 32, 0)), 2.4, 2.0, "papery coat", 3.0, step=5.6)
        shoot(ox + s * 3.4, oy + 22, 24, 5.0)
        chain(f, ((ox + s * 7, oy - 26, 0), (ox + s * 11, oy - 42, 0)), 2.4, 1.8, "root", 2.4, step=4.8)
    # tuber
    ox, oy = -56.0, -66.0
    shape(f, ((-39, -6), (-37, 10), (-22, 20), (2, 21), (24, 19), (38, 9), (40, -7), (26, -19), (0, -22), (-24, -19)), ox, oy, 1.0, "solid lump", 1.0, 3.7, holes=((-24, 7, 4.4), (4, 11, 4.4), (-8, -9, 4.4), (22, -5, 4.4)))
    shoot(ox - 14, oy + 22, 17)
    shoot(ox + 20, oy + 22, 11)
    chain(f, ((ox - 40, oy - 2, 0), (ox - 49, oy + 6, 0)), 3.0, 2.4, "end of its cord", 3.0, step=4.8)
    # rhizome
    ox, oy = 56.0, -70.0
    for x0, x1, h in ((-44, -24, 9), (-23, -3, 10.5), (-2, 18, 11), (19, 38, 9)):
        shape(f, ((x0, -0.7 * h), (x0 + 3, h), (x1 - 3, h), (x1, 0.7 * h), (x1 - 2, -h), (x0 + 3, -h)), ox, oy, 1.0, "joint of the lying stem", 5.0, 2.9)
    for x in (-24, -3, 18):
        for d in (-3, 4):
            chain(f, ((ox + x + d, oy - 13, 0), (ox + x + 2 * d, oy - 30, 0)), 2.4, 1.8, "root", 2.4, step=4.8)
    shoot(ox - 14, oy + 13, 20)
    shoot(ox + 8, oy + 13, 34)
    for s in (-1.0, 1.0):
        chain(f, ((ox + 9, oy + 37, 0), (ox + 9 + s * 9, oy + 48, 0), (ox + 9 + s * 11, oy + 60, 0)), 6.4, 3.0, "blade", 3.4, step=5.2)
    chain(f, ((ox + 39, oy + 1, 0), (ox + 48, oy + 7, 0)), 7.0, 3.0, "growing tip", 6.0, step=4.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWaysToSaveUp": (four_ways_to_save_up, "Four stores under the ground, cut open: a bulb in layers, a solid corm in paper, a tuber with eyes and a creeping rhizome.", "For a rainless day. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
