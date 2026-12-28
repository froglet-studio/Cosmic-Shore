#!/usr/bin/env python3
"""What is inside a honeybee, drawn in her outline: brain, wing muscles, nectar bag, stomach and sting."""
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




def two_stomachs(seed=0):
    """What is inside a honeybee: the bee side on, facing right, drawn only as an edge with wings, legs and feelers, and in
    her a small brain, the thick wing muscles in the chest, a thin pipe through the waist to a round bag full of nectar,
    a looped stomach of her own behind it, and at the end the sting with its bag of venom."""
    f = Figure()
    rim(f, ((94, 8), (88, 26), (72, 34), (58, 26), (56, 8), (62, -10), (78, -14), (90, -4)), "head", 4.6, 7.0)
    rim(f, ((52, 14), (42, 36), (18, 42), (-4, 32), (-10, 14), (-4, -4), (18, -12), (42, -8)), "chest", 4.6, 7.0)
    rim(f, ((-14, 14), (-26, 34), (-50, 36), (-76, 22), (-96, -4), (-104, -28), (-84, -34), (-56, -32), (-30, -22), (-16, -4)), "belly", 4.6, 7.0)
    f.plate(at(83, 14, 5), NEAR, at(0.2, 1), (9.0, 5.0, 17.0), "eye")
    orb(f, 68, 16, 0, 6.4, "brain")
    chain(f, ((84, 30, 3), (92, 44, 4), (108, 46, 4)), 3.4, 2.6, "feeler", 3.0, step=5.0)
    chain(f, ((76, -16, 0), (74, -34, 0)), 4.0, 2.0, "tongue", 3.4, step=5.0)
    for i in range(5):                                                    # flight muscle
        x = 2 + 8.4 * i
        chain(f, ((x, 32 - 0.012 * (x - 18) ** 2 * 1.2, 0), (x + 3, 6, 0)), 5.4, 5.4, "wing muscle", 6.0, step=5.0)
    chain(f, ((60, 0, 4), (30, -3, 4), (0, 2, 4), (-14, 4, 4), (-24, 6, 3)), 2.8, 2.8, "food pipe", 3.2, step=5.0)
    orb(f, -36, 8, 0, 14.0, "nectar bag")
    chain(f, ((-52, 6, 0), (-62, 16, 0), (-72, 8, 0), (-64, -4, 0), (-54, -14, 0), (-66, -20, 0), (-80, -14, 0), (-88, -20, 0)), 6.0, 3.6, "own stomach", 5.0, step=4.8)
    chain(f, ((-98, -34, 0), (-114, -44, 0)), 4.0, 1.6, "sting", 3.0, step=4.8)
    # wings, only their edges and a few veins
    for pts, z in ((((16, 46), (-4, 74), (-40, 96), (-72, 98), (-78, 86), (-52, 66), (-16, 50)), 6.0), (((2, 42), (-28, 56), (-62, 62), (-74, 54), (-60, 44), (-26, 40)), -6.0)):
        rim(f, pts, "wing", 3.0, 2.4, z)
    for a, b in (((8, 50), (-66, 92)), ((-10, 62), (-46, 72)), ((-4, 44), (-62, 54))):
        bar(f, at(*a, 4), at(*b, 4), 1.7, 1.8, "vein", 5.8)
    for x0, x1, x2, x3, y3 in ((40, 52, 50, 62, -72), (22, 26, 20, 30, -78), (4, -12, -22, -10, -80)):
        for z in (6.0, -6.0):
            d = -5.0 if z < 0 else 0.0
            chain(f, ((x0 + d, -14, z), (x1 + d, -36, 1.6 * z), (x2 + d, -56, 1.6 * z), (x3 + d, y3, 1.8 * z)), 4.6, 2.4, "leg", 3.6, step=5.0)
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneStomachForTheOthers": (two_stomachs, "What is inside a honeybee, drawn in her outline: brain, wing muscles, nectar bag, stomach and sting.", "Two bags for food. The bigger one is not hers. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
