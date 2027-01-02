#!/usr/bin/env python3
"""A bagworm caterpillar in the bag of twigs it built."""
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


def house_of_twigs(seed=0):
    """A bagworm caterpillar in its house of twigs: a long bag hung from a bough, thatched all over with short sticks laid
    lengthways in rows, and out of its top the striped caterpillar leaning across to chew the edge of a leaf."""
    f = Figure()
    chain(f, ((-84, 88), (-40, 93), (10, 90), (50, 95), (84, 92)), 11.0, 7.0, "bough", 8.0, step=6.0)
    # the bag: rows of sticks round a dark tube, each row over the one below
    bx = -38.0
    rows = 6
    for r in range(rows):
        top = -86.0 + 21.0 * r
        q = (r + 0.7) / rows
        rad = 9.0 + 19.0 * math.sin(math.pi * min(1.0, q * 0.86 + 0.06)) ** 0.8
        n = 9 if r % 2 else 8
        for m in range(n):
            a = math.pi * ((m + 0.5) / n - 0.5) * 1.0
            for g in (1.0, -1.0):
                x, z = rad * math.sin(a), g * rad * 0.8 * math.cos(a)
                long = 27.0 + 7.0 * ((3 * m + 5 * r) % 4) / 3.0
                lean = 0.2 * math.sin(a) + 0.2 * (((m * 7 + r * 3) % 5) - 2) / 2.0
                d = W.unit(at(lean, -1.0))
                nrm = at(math.sin(a), 0.0, g * math.cos(a))
                nrm = W.unit(nrm - d * float(nrm @ d))
                f.plate(at(bx + x, top + 10.0, z) + d * 0.0, nrm, d, (6.0, 4.4, long), "stick")
    for k in range(10):                                                   # the silk collar
        a = TAU * k / 10
        f.plate(at(bx + 11.0 * math.cos(a), 45.0, 9.0 * math.sin(a)), W.unit(at(math.cos(a), 0.0, math.sin(a))), UP, (6.4, 2.4, 9.0), "collar")
    chain(f, ((bx - 8.0, 48.0, 0.0), (bx - 14.0, 68.0, 0.0), (bx - 10.0, 87.0, 0.0)), 3.0, 3.0, "silk", 3.0)
    # the caterpillar, out as far as its middle: one stout tube, a dark line between its rings
    P = [(bx, 44.0), (bx + 1.0, 58.0), (bx + 8.0, 70.0), (bx + 20.0, 76.0), (bx + 32.0, 73.0), (bx + 42.0, 66.0)]
    T = []
    for k in range(5):
        for q in (0.0, 0.5):
            T.append((P[k][0] + (P[k + 1][0] - P[k][0]) * q, P[k][1] + (P[k + 1][1] - P[k][1]) * q))
    for k, (x, y) in enumerate(T):
        x1, y1 = T[max(0, k - 1)]
        x2, y2 = T[min(len(T) - 1, k + 1)]
        d = W.unit(at(x2 - x1, y2 - y1))
        s = W.unit(np.cross(d, NEAR))
        r = 11.6 if k % 2 else 10.4
        for a in range(11):
            t = TAU * a / 11
            o = s * math.cos(t) + NEAR * math.sin(t)
            f.plate(at(x, y) + o * r, o, d, (6.4, 2.8, 7.0), "caterpillar")
        if k in (5, 7, 9):                                                # three pairs of real legs, held out to the leaf
            for z in (5.0, -5.0):
                f.plate(at(x + 1.0, y - r - 6.0, z), NEAR, W.unit(at(0.3, -1.0)), (3.6, 3.4, 12.0), "leg")
    hx, hy = bx + 48.0, 60.0
    for g in (1.0, -1.0):
        for i in range(-3, 4):
            for j in range(-3, 4):
                x, y = 4.0 * i, 4.0 * j
                R = math.hypot(x, y)
                if R > 11.5 or math.hypot(x - 3.0, y - 3.0) < 3.6:
                    continue
                f.plate(at(hx + x, hy + y, g * 0.75 * math.sqrt(144.0 - R * R)), NEAR * g, UP, (3.8, 2.4, 3.8), "head")
    # the leaf it is eating, bites out of its near edge
    leaf = ((40, 84), (30, 72), (22, 62), (27, 56), (24, 50), (17, 47), (20, 40), (18, 33), (12, 28), (14, 12), (22, -8), (36, -30), (52, -54), (62, -34), (72, -10), (76, 14), (74, 38), (66, 60), (54, 76))
    shape(f, leaf, 0.0, 0.0, 1.0, "leaf", 3.0, 5.2)
    chain(f, ((44, 92, 6), (46, 60, 7), (49, 20, 7), (52, -46, 6)), 5.0, 2.6, "midrib", 3.0)
    for y, l in ((58, 20), (36, 24), (14, 22), (-8, 15)):
        for s in (-1.0, 1.0):
            if s < 0 and y > 30:
                continue
            chain(f, ((48 + 1.0 * s, y - 8, 7), (48 + l * s, y + 6, 6)), 2.6, 1.8, "vein", 2.4, step=5.0)
    # a second, finished leaf with holes behind
    shape(f, ((66, 86), (60, 66), (66, 44), (80, 28), (88, 50), (86, 72), (76, 86)), 0.0, 0.0, 1.0, "small leaf", 2.0, 5.2, holes=((75, 62, 6.0),))
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HouseOfTwigs": (house_of_twigs, "A bagworm caterpillar in the bag of twigs it built.", "It cuts every stick itself and never moves out. When it goes to supper, the house comes too. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
