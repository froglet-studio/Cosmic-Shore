#!/usr/bin/env python3
"""The skeleton of an elephant, tusks and all, with one great hole in its brow and no trunk."""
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




def where_the_nose_was(seed=0):
    """An elephant's skeleton, side on, facing right: a huge high skull with one big hole in the middle of its brow, two
    curved tusks, a short neck, a back of tall spines, a great cage of curved ribs, four legs straight as pillars with
    broad shoulder and hip bones, and a thin tail."""
    f = Figure()
    skull = ((40, 34), (40, 50), (47, 64), (58, 70), (69, 66), (75, 54), (77, 40), (82, 26), (76, 20), (66, 22), (60, 12), (50, 10), (44, 20))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 8.0, 3.8, holes=((68, 48, 6.6), (59, 33, 4.4)))
    chain(f, ((50, 9, 5), (60, 3, 5), (70, 6, 5), (68, 12, 5)), 6.0, 4.0, "jaw", 7.0, step=4.4)
    for z in (9.0, -7.0):
        chain(f, ((78, 20, z), (88, 4, z), (100, 0, z), (111, 8, z)), 6.0, 2.6, "tusk", 5.4, step=5.0)
    back = [(38.0, 40.0), (22.0, 47.0), (2.0, 51.0), (-20.0, 50.0), (-42.0, 43.0), (-60.0, 32.0)]
    P = []
    for (x0, y0), (x1, y1) in zip(back, back[1:]):
        for i in range(3):
            P.append((x0 + (x1 - x0) * i / 3.0, y0 + (y1 - y0) * i / 3.0))
    P.append(back[-1])
    for i, (x, y) in enumerate(P):                                        # the back and its spines
        f.plate(at(x, y), NEAR, UP, (5.6, 6.0, 6.0), "backbone")
        bar(f, at(x, y + 3.6), at(x - 2.4, y + 9.0 + 7.0 * math.sin(math.pi * min(1.0, i / 12.0 + 0.1))), 2.8, 3.4, "spine", 5.0)
    for i in range(11):                                                   # the ribs
        x, y = P[2 + i]
        L = 52.0 * math.sin(math.pi * (0.24 + 0.52 * i / 10.0))
        for z in (1.0, -1.0):
            chain(f, ((x, y - 4, 4 * z), (x - 5, y - 0.35 * L, 16 * z), (x - 5, y - 0.72 * L, 16 * z), (x + 1, y - L, 7 * z)), 3.0, 2.4, "rib", 3.0, step=5.4)
    blade = ((8, 47), (24, 45), (30, 30), (27, 12), (21, 10), (12, 26))
    hip = ((-64, 40), (-48, 46), (-36, 36), (-44, 22), (-52, 14), (-60, 18), (-70, 28))
    shape(f, blade, 0.0, -2.0, 1.0, "shoulder blade", 2.0, 3.8)
    shape(f, hip, 0.0, 0.0, 1.0, "hip", 2.0, 3.8)
    for x0, y0, z in ((25.0, 8.0, 14.0), (16.0, 8.0, -14.0), (-52.0, 14.0, 14.0), (-61.0, 14.0, -14.0)):
        k = -1.0 if x0 < 0 else 1.0
        mid = -28.0
        chain(f, ((x0, y0, z), (x0 - 4 * k, mid + 5, z)), 7.4, 6.4, "leg bone", 7.0, step=5.6)
        f.plate(at(x0 - 4 * k, mid, z), NEAR, UP, (9.4, 9.0, 6.0), "knee")
        chain(f, ((x0 - 4 * k, mid - 5, z), (x0 - 2 * k, -62, z)), 6.6, 6.0, "leg bone", 7.0, step=5.6)
        for g in (-1.0, 0.0, 1.0):
            bar(f, at(x0 - 2 * k + 3.0 * g, -64.0, z), at(x0 - 2 * k + 5.6 * g + 1.0, -75.0, z), 3.4, 5.0, "toes", 5.6)
    chain(f, ((-62, 30, 0), (-74, 18, 0), (-79, -4, 0), (-78, -26, 0)), 4.0, 2.0, "tail bones", 4.0, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WhereTheNoseWas": (where_the_nose_was, "The skeleton of an elephant, tusks and all, with one great hole in its brow and no trunk.", "People dug up that hole and told stories of one-eyed giants. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
