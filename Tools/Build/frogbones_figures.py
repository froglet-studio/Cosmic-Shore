#!/usr/bin/env python3
"""The skeleton of a frog, crouched, from above: a skull that is mostly eyes, no ribs, and legs folded ready."""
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




def folded_to_go(seed=0):
    """A frog's skeleton from above, crouched: a broad flat skull that is mostly two great round holes, a short backbone
    of nine beads with stubs to the sides and no ribs, two long hip bones running back like a wishbone, folded back legs
    longer than all the rest with very long feet, and short bent front legs with four fingers."""
    f = Figure()
    skull = ((0, 100), (14, 96), (28, 84), (36, 66), (38, 52), (26, 50), (10, 48), (-10, 48), (-26, 50), (-38, 52), (-36, 66), (-28, 84), (-14, 96))
    shape(f, skull, 0.0, 4.0, 1.0, "skull", 1.0, 3.5, holes=((17, 71, 10.6), (-17, 71, 10.6), (5, 92, 2.4), (-5, 92, 2.4)))
    for i in range(8):
        y = 45.0 - 7.4 * i
        if abs(y) < 7.0:
            continue
        f.plate(at(0.0, y, 0.0), NEAR, UP, (8.4, 7.0, 6.0), "backbone")
        L = (10, 17, 18, 16, 13, 12, 12, 14)[i]
        for s in (-1.0, 1.0):
            bar(f, at(4.6 * s, y), at(L * s, y + (1.5 if i > 3 else -1.0)), 3.4, 3.4, "side stub", 5.0)
    chain(f, ((0, -14), (0, -58)), 5.0, 3.0, "rod", 5.0, step=5.0)
    for s in (-1.0, 1.0):
        chain(f, ((16 * s, -8), (15 * s, -30), (8 * s, -52), (4 * s, -64)), 4.6, 5.4, "hip bone", 5.0, step=5.0)
        orb(f, 7.0 * s, -64.0, 0.0, 6.0, "hip joint")
        chain(f, ((12 * s, -64), (38 * s, -46), (66 * s, -22)), 5.4, 4.8, "thigh", 5.4, step=5.4)
        orb(f, 68.0 * s, -19.0, 0.0, 5.0, "knee")
        chain(f, ((66 * s, -26), (48 * s, -50), (30 * s, -78)), 5.2, 4.8, "shin", 5.2, step=5.4)
        for g in (-2.4, 2.4):
            chain(f, (((30 + g) * s, -82 - g), ((56 + g) * s, -92 - g)), 3.0, 3.0, "ankle", 3.4, step=5.0)
        for tip in ((104, -52), (112, -72), (112, -92), (98, -108), (78, -112)):
            chain(f, ((60 * s, -94), ((60 + 0.55 * (tip[0] - 60)) * s, -94 + 0.55 * (tip[1] + 94)), (tip[0] * s, tip[1])), 3.0, 2.2, "toe", 3.0, step=5.0)
        shape(f, ((20, 40), (28, 44), (30, 24), (22, 22)), 0.0, 0.0, 1.0, "shoulder", 0.0, 3.6, flip=s)
        chain(f, ((28 * s, 34), (50 * s, 22)), 5.0, 4.4, "arm", 5.0, step=5.0)
        chain(f, ((51 * s, 24), (60 * s, 46)), 4.6, 4.2, "forearm", 4.6, step=5.0)
        for tip in ((44, 60), (56, 70), (70, 68), (78, 56)):
            chain(f, ((61 * s, 49), (tip[0] * s, tip[1])), 2.8, 2.0, "finger", 2.8, step=4.8)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FoldedToGo": (folded_to_go, "The skeleton of a frog, crouched, from above: a skull that is mostly eyes, no ribs, and legs folded ready.", "Everything it did not need for the jump, it left off. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
