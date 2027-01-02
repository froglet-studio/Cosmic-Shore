#!/usr/bin/env python3
"""What is inside an octopus, drawn in its outline: three hearts, gills, ink, a ring of a brain and a nerve down every arm."""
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




def nine_minds(seed=0):
    """What is inside an octopus: the octopus from in front, drawn only as an edge, a tall round bag above two eyes and eight
    curling arms; in the bag three hearts, a big one in the middle and a small one beside each feathery gill, the ink sac
    with its pipe, a ring of a brain between the eyes with the food pipe going through its hole, a cord of nerve down every
    arm, and the beak where the arms meet."""
    f = Figure()
    rim(f, ((-22, 14), (-36, 30), (-46, 56), (-42, 84), (-24, 104), (0, 110), (24, 104), (42, 84), (46, 56), (36, 30), (22, 14)), "bag", 5.0, 8.0, closed=False)
    for s in (-1.0, 1.0):
        rim(f, ((24 * s, 12), (36 * s, 16), (40 * s, 5), (34 * s, -6), (24 * s, -4)), "eye", 4.0, 6.0)
        f.plate(at(32 * s, 5, 4), NEAR, UP, (10.0, 4.0, 3.6), "pupil")
        rim(f, ((22 * s, -6), (28 * s, -16)), "head", 4.4, 7.0, closed=False)
        for a in range(5):                                                # a gill like a fern
            y = 50 + 7 * a
            for d in (-1.0, 1.0):
                bar(f, at(30 * s, y), at((30 + 7 * d) * s, y + 5), 2.2, 2.6, "gill", 4.6)
        chain(f, ((30 * s, 46, 0), (30 * s, 84, 0)), 2.6, 2.2, "gill", 3.0, step=5.0)
        orb(f, 24 * s, 39, 0, 5.4, "gill heart")
        chain(f, ((18 * s, 42, 0), (10 * s, 50, 0)), 2.6, 2.6, "blood pipe", 3.0, step=4.4)
    orb(f, 0, 54, 0, 9.4, "great heart")
    shape(f, ((-9, 0), (9, 0), (12, 12), (4, 20), (-4, 20), (-12, 12)), 0.0, 74.0, 1.0, "ink sac", 4.0, 3.4)
    chain(f, ((13, 80, 6), (17, 62, 8), (15, 40, 10), (12, 24, 10)), 2.6, 2.4, "ink pipe", 3.0, step=5.0)
    n = 14                                                                # the brain, a ring
    for i in range(n):
        a = TAU * i / n
        u = at(math.cos(a), 0.75 * math.sin(a))
        f.plate(at(0, 4, 0) + u * 14.0, NEAR, W.unit(u), (5.4, 6.0, 6.4), "brain")
    for s in (-1.0, 1.0):                                                 # the beak
        shape(f, ((0.8, -20), (9, -22), (9, -32), (0.8, -40)), 0.0, 0.0, 1.0, "beak", 3.0, 2.8, flip=s)
    arms = (((8, -40), (14, -66), (12, -92), (22, -110), (32, -104)), ((16, -34), (32, -58), (38, -86), (54, -98), (62, -86)),
            ((24, -26), (50, -42), (66, -64), (86, -64), (86, -48)), ((28, -16), (56, -18), (80, -28), (96, -14), (88, 2)))
    for s in (-1.0, 1.0):
        for k, pts in enumerate(arms):
            P = [np.array(p, float) for p in pts]
            for g, w0 in ((-1.0, 7.0), (1.0, 7.0)):
                line = []
                for i, p in enumerate(P):
                    d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
                    d = d / np.linalg.norm(d)
                    off = np.array([-d[1], d[0]]) * g * w0 * (1.0 - 0.72 * i / (len(P) - 1))
                    line.append((s * (p[0] + off[0]), p[1] + off[1], 0))
                chain(f, line, 3.0, 2.0, "arm's edge", 5.0, step=5.6)
            chain(f, [(s * p[0], p[1], 0) for p in P[:4]], 2.2, 1.6, "nerve", 2.4, step=6.4)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThreeHeartsNineMinds": (nine_minds, "What is inside an octopus, drawn in its outline: three hearts, gills, ink, a ring of a brain and a nerve down every arm.", "Three hearts, and it still cannot swim far without a rest. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
