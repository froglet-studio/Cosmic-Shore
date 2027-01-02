#!/usr/bin/env python3
"""The skeleton of a bat, wings spread: an arm, a hooked thumb and four fingers as long as its body."""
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




def its_own_hand(seed=0):
    """A bat's skeleton with the wings spread, from in front: a small skull with two round eye holes and two pointed ears, a
    short backbone with a small basket of ribs, long thin arms, and at each wrist a hooked thumb and four enormously long
    fingers that spread like the ribs of an umbrella; small legs with hooked toes, and a short tail."""
    f = Figure()
    head = ((-9, 96), (-12, 88), (-11, 78), (-5, 70), (5, 70), (11, 78), (12, 88), (9, 96), (0, 98))
    shape(f, head, 0.0, -10.0, 1.0, "skull", 3.0, 3.6, holes=((-5.4, 86, 3.6), (5.4, 86, 3.6)))
    for s in (-1.0, 1.0):
        shape(f, ((5, 86), (12, 82), (20, 100), (17, 106)), 0.0, 0.0, 1.0, "ear", 0.0, 3.4, flip=s)
    for i in range(16):
        y = 56.0 - 6.0 * i
        if abs(y) > 8.0:
            f.plate(at(0.0, y, -3.0), NEAR, UP, (5.4 - 0.12 * i, 5.0, 4.8), "backbone")
    for i in range(6):                                                    # a basket of ribs
        y, w = 48.0 - 6.4 * i, 15.0 - 0.9 * abs(i - 2)
        for s in (-1.0, 1.0):
            chain(f, ((3 * s, y, -3), (w * s, y - 3, 3), (w * 0.8 * s, y - 8, 11), (3 * s, y - 9, 14)), 2.6, 2.2, "rib", 2.8, step=4.8)
    bar(f, at(0.0, 42.0, 14.0), at(0.0, 10.0, 12.0), 4.0, 4.0, "breastbone", 5.0)
    for s in (-1.0, 1.0):
        chain(f, ((3 * s, 56), (16 * s, 58)), 4.0, 4.0, "collarbone", 4.0)
        chain(f, ((16 * s, 58), (36 * s, 32)), 4.6, 4.2, "upper arm", 4.6, step=5.0)
        orb(f, 17.0 * s, 57.0, 0.0, 4.0, "shoulder")
        chain(f, ((36 * s, 32), (54 * s, 78)), 4.4, 3.6, "forearm", 4.4, step=5.0)
        orb(f, 36.0 * s, 32.0, 0.0, 3.6, "elbow")
        orb(f, 54.0 * s, 78.0, 0.0, 4.4, "wrist")
        chain(f, ((54 * s, 80), (52 * s, 92), (46 * s, 95)), 3.6, 2.4, "thumb", 3.6, step=4.2)
        for a, b, c, d in (((56, 78), (84, 92), (99, 80), None), ((56, 77), (88, 78), (104, 48), (102, 22)), ((55, 76), (82, 48), (88, 12), (80, -18)), ((54, 75), (66, 34), (62, -2), (50, -32))):
            P = [p for p in (a, b, c, d) if p]
            for (x0, y0), (x1, y1) in zip(P, P[1:]):
                chain(f, ((x0 * s, y0), (x1 * s, y1)), 3.4, 2.8, "finger", 3.4, step=5.2)
            for x, y in P[1:-1]:
                f.plate(at(x * s, y, 1.0), NEAR, UP, (5.0, 5.0, 5.0), "knuckle")
        chain(f, ((2 * s, -34), (9 * s, -38)), 4.0, 4.0, "hip", 4.0)
        chain(f, ((9 * s, -38), (22 * s, -54), (18 * s, -76)), 3.6, 3.0, "leg", 3.6, step=4.8)
        for g in (-1.0, 0.0, 1.0):
            bar(f, at(18 * s + g * 2.0, -78.0), at(18 * s + g * 5.0, -88.0), 2.0, 2.4, "toe", 5.0)
    chain(f, ((0, -40), (0, -72)), 3.0, 1.8, "tail", 3.0, step=4.6)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ItsOwnHand": (its_own_hand, "The skeleton of a bat, wings spread: an arm, a hooked thumb and four fingers as long as its body.", "It flies with the hand it might have held things with. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
