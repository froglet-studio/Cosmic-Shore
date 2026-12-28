#!/usr/bin/env python3
"""A cat's claw put away and let out, and a shark's spare teeth."""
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


def kept_sharp():
    """How a cat puts its claws away, in two pictures one over the other, one toe each, side on: above, the last bone folded back on top of the one before it, the hooked claw up out of the way under a fold of fur, the round pad flat on the ground; below, the cord under the toe pulled tight, the last bone swung down and forward and the claw out, hooked into the ground."""
    f = Figure()
    def toe(X, Y, out):
        bone1 = ((-86, 14), (-78, 21), (-68, 18), (-52, 15), (-38, 18), (-30, 13), (-30, 3), (-38, -1), (-52, 3), (-68, 4), (-80, 2))
        bone2 = ((-26, 13), (-18, 17), (-8, 12), (6, 9), (16, 12), (24, 6), (22, -5), (13, -7), (4, -2), (-10, 1), (-22, 0))
        shape(f, bone1, X, Y, 1.0, "bone", 5.0, 4.2, (), 1.0)
        shape(f, bone2, X, Y, 1.0, "bone", 5.0, 4.2, (), 1.0)
        # the last bone and its claw, about its own joint
        claw = ((-6, -7), (-8, 4), (0, 10), (12, 12), (26, 11), (40, 5), (50, -5), (56, -19), (47, -11), (36, -5), (24, -2), (12, -4), (4, -9))
        a = -0.16 if out else 0.98
        cx, cy = (33.0, 1.0) if out else (27.0, 12.0)
        c, s = math.cos(a), math.sin(a)
        shape(f, tuple((x * c - y * s, x * s + y * c) for x, y in claw), X + cx, Y + cy, 0.92, "claw", 5.0, 3.8, (), 1.0)
        # pad
        pad = ((-20, -13), (-4, -11), (12, -13), (22, -20), (22, -29), (10, -34), (-10, -34), (-22, -29), (-26, -20))
        shape(f, pad, X - (6.0 if out else 0.0), Y, 1.0, "pad", 6.0, 4.4, (), 1.0)
        # the cord underneath
        if out:
            chain(f, ((X - 88.0, Y - 8.0, 0.0), (X - 40.0, Y - 8.0, 0.0), (X + 10.0, Y - 10.0, 6.0), (X + 30.0, Y - 12.0, 4.0)), 3.4, 3.4, "cord", 4.0, 7.0)
        else:
            chain(f, ((X - 88.0, Y - 8.0, 0.0), (X - 60.0, Y - 12.0, 0.0), (X - 40.0, Y - 7.0, 0.0), (X - 10.0, Y - 9.0, 5.0), (X + 20.0, Y - 9.0, 5.0), (X + 30.0, Y + 2.0, 4.0)), 3.4, 3.4, "cord", 4.0, 7.0)
        # fur over the toe, open below the tip
        top = ((-92, 32), (-60, 33), (-30, 32), (0, 30), (26, 27), (38, 19)) if out else ((-92, 32), (-60, 33), (-30, 33), (0, 40), (12, 56), (28, 72), (52, 74), (68, 60))
        for i, (p, q) in enumerate(zip(top, top[1:])):
            bar(f, at(X + p[0], Y + p[1]), at(X + q[0], Y + q[1]), 3.4, 14.0, "fur", 7.0)
        for i in range(20):
            f.plate(at(X - 88.0 + 9.0 * i, Y - 39.0, 0.0), UP, RIGHT, (24.0, 4.0, 8.4), "ground")
    toe(4.0, 52.0, False)
    toe(4.0, -64.0, True)
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def never_runs_out():
    """Why a shark is never short of a tooth: its lower jaw cut through and seen side on, large: a thick curved jaw of gristle, and over it in one row from inside to the edge five teeth, the first a small bud lying flat deep inside, each next one larger and more upright, the front one tall, three-cornered and saw-edged, standing on the edge; past it a sixth falling away outside, and an arrow over them showing the way they move."""
    f = Figure()
    jaw = ((-84, -20), (-70, -4), (-40, 4), (-8, 6), (24, 6), (46, 0), (58, -14), (56, -26), (42, -36), (16, -42), (-24, -42), (-60, -38), (-82, -30))
    shape(f, jaw, 0.0, -66.0, 1.0, "jaw", 9.0, 5.0, (), 1.0)
    def tooth(x, y, a, k):
        c, s = math.cos(a), math.sin(a)
        n = max(3, round(9 * k))
        H = 62.0 * k
        for i in range(n):
            q = (i + 0.5) / n
            w = 38.0 * k * (1.0 - q) ** 0.85 + 2.0
            m = 3 if w > 20.0 else 2 if w > 9.0 else 1
            for j in range(m):
                u = ((j + 0.5) / m - 0.5) * w + 7.0 * k * q * q
                f.plate(at(x + u * c - H * q * s, y + u * s + H * q * c, 0.0), NEAR, at(-s, c), (w / m * 0.95, 7.0, H / n * 0.95), "tooth")
            if k > 0.55 and i < n - 1:                                   # the saw along both edges
                for g in (-1.0, 1.0):
                    u = g * (0.5 * w + 1.8) + 7.0 * k * q * q
                    f.plate(at(x + u * c - H * q * s, y + u * s + H * q * c, 0.0), NEAR, at(-s, c), (2.6, 4.0, 3.0), "saw")
    tooth(-77.0, -76.0, 1.40, 0.34)
    tooth(-55.0, -59.0, 1.02, 0.50)
    tooth(-26.0, -53.0, 0.62, 0.66)
    tooth(10.0, -51.0, 0.24, 0.74)
    tooth(46.0, -56.0, -0.10, 1.22)
    tooth(84.0, -84.0, -2.4, 0.80)
    P = ((-84.0, -36.0), (-66.0, -10.0), (-40.0, 8.0), (-10.0, 20.0))
    for a, b in zip(P, P[1:]):
        bar(f, at(*a), at(*b), 4.6, 4.0, "way", 8.0)
    arrow(f, at(-10.0, 20.0), at(18.0, 27.0), 4.6, "way")
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "KeptSharp": (kept_sharp, "A cat's toe twice: the claw folded away, and the claw let out.", "The softest step in the wood. Each element is its own plant."),
    "NeverRunsOut": (never_runs_out, "A shark's jaw cut through, with the next teeth lying in wait behind the front one.", "Lose one, there is another coming. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
