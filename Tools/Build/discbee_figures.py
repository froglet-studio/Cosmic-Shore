#!/usr/bin/env python3
"""A leaf-cutter bee, the rose leaves she cuts and the nest she makes of them."""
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


def neat_little_discs(seed=0):
    """A leaf-cutter bee at work: above, a spray of rose leaves with toothed edges, neat round pieces missing from their
    rims, and the bee flying off with one rolled under her; below, a hollow stem cut open to show her row of cells, each
    wrapped in leaf like a thimble with a grub in it."""
    f = Figure()
    chain(f, ((-86, 74), (-40, 70), (8, 74), (40, 84)), 5.0, 4.0, "stalk", 5.0, step=6.0)
    def leaf(cx, cy, turn, k, bites):
        c, s = math.cos(turn), math.sin(turn)
        rim = []
        n = 22
        for i in range(n):                                                # an oval with a point, saw-toothed
            a = TAU * i / n + math.pi / 2
            r = 1.0 + (0.05 if i % 2 else -0.03)
            x, y = 15.0 * math.cos(a) * r, 22.0 * math.sin(a) * r + (5.0 if i == 0 else 0.0)
            rim.append([x, y])
        out = []
        for x, y in rim:                                                  # round bites taken out of the edge
            for bx, by, br in bites:
                d = math.hypot(x - bx, y - by)
                if d < br:
                    x, y = bx + (x - bx) * br / max(d, 0.1), by + (y - by) * br / max(d, 0.1)
                    if math.hypot(x / 15.0, y / 22.0) > 1.0:              # keep the bite inside the leaf
                        u = math.hypot(bx, by)
                        x, y = bx - bx / u * br, by - by / u * br
            out.append((c * x - s * y, s * x + c * y))
        P = []
        for q in out:
            if not P or math.hypot(q[0] - P[-1][0], q[1] - P[-1][1]) > 1.0:
                P.append(q)
        shape(f, P, cx, cy, k, "rose leaf", 1.0, 4.4, holes=tuple((c * bx - s * by, s * bx + c * by, br * k) for bx, by, br in bites))
        chain(f, ((cx + k * s * 26, cy - k * c * 26, 5), (cx - k * s * 18, cy + k * c * 18, 5)), 3.0, 1.8, "midrib", 2.6, step=5.0)
    leaf(-62.0, 96.0, 0.3, 0.95, ((14, 8, 8.0),))
    leaf(-66.0, 48.0, 2.9, 0.95, ((-14, 2, 8.0),))
    leaf(-20.0, 98.0, 0.05, 1.0, ((15, 2, 8.6), (-13, 12, 7.0)))
    leaf(-24.0, 44.0, 3.2, 1.0, ((15, -4, 8.6), (-15, 6, 8.6)))
    leaf(56.0, 98.0, -1.0, 1.05, ((14, 6, 8.6),))
    # the bee, flying down to the right with a disc rolled lengthways beneath her
    bx, by = 48.0, 34.0
    body = ((-28, 0), (-27, 8), (-20, 12), (-14, 9), (-8, 14), (2, 14), (8, 9), (16, 13), (28, 11), (36, 3), (38, -4), (28, -9), (14, -9), (7, -3), (0, -9), (-10, -7), (-15, -3), (-22, -6))
    shape(f, body, bx, by, 0.95, "bee", 8.0, 3.8, holes=((-21, 4, 3.8),))
    for x in (17.0, 24.0, 31.0):                                          # stripes standing off the tail
        f.plate(at(bx + 0.95 * x, by + 1.0, 12.0), NEAR, UP, (2.6, 3.0, 17.0 - 0.25 * (x - 17) ** 1.2), "stripe")
    for z, k in ((8.0, 1.0), (-8.0, 0.92)):
        for (lx, ly, w, a) in ((30.0, 0.0, 7.0, 1.05), (22.0, 0.0, 5.0, 0.55)):
            e = W.unit(at(math.cos(a), math.sin(a)))
            h = W.unit(np.cross(e, NEAR))
            for m in range(6):
                q = (m + 0.5) / 6
                f.plate(at(bx - 1.0, by + 12.0, z) + e * (k * lx * q), NEAR, e, (w * (0.7 + 0.9 * q), 1.8, k * lx / 6 * 0.92), "wing")
    for z in (3.0, -3.0):
        chain(f, ((bx - 24, by + 8, z), (bx - 32, by + 15, z), (bx - 41, by + 9, 2 * z)), 2.2, 1.8, "feeler", 2.2, step=4.0)
    for x, x2 in ((-10, -14), (-2, 0), (6, 10)):
        for z in (6.0, -6.0):
            chain(f, ((bx + x, by - 6, z), (bx + x2, by - 14, z)), 2.4, 2.2, "leg", 2.4, step=4.2)
    for k in range(9):                                                    # the rolled piece: a tube
        a = TAU * k / 9
        o = UP * math.cos(a) + NEAR * math.sin(a)
        for m in range(4):
            f.plate(at(bx - 14.0 + 9.0 * m, by - 21.5) + o * 6.0, o, RIGHT, (4.2, 2.2, 8.4), "leaf roll")
    # the hollow stem, laid on its side and cut open, five thimbles in a row, mouths to the right
    y0 = -62.0
    for g in (-1.0, 1.0):
        for m in range(25):
            x = -88.0 + 7.3 * m
            f.plate(at(x, y0 + g * 31.0, -3.0), UP, RIGHT, (30.0, 9.0, 6.9), "stem wall")
    for m in range(4):
        x0 = -70.0 + 38.0 * m
        for k in range(12):
            x = 3.0 * k
            for g in (-1.0, 1.0):
                if k % 2 == 0:
                    f.plate(at(x0 + x, y0 + g * (19.0 + 0.06 * x), 2.0), W.unit(at(0, g)), W.unit(at(1.0, 0.14 * g * (1 if k % 4 else -1))), (17.0, 3.0, 6.4), "leaf cell")
        for i in range(5):                                                # the round end, and the lid of discs
            a = math.radians(-60 + 30 * i)
            f.plate(at(x0 - 4.0 * math.cos(a) - 1.0, y0 + 18.0 * math.sin(a), 2.0), NEAR, W.unit(at(0.5 * math.sin(a), 1.0)), (4.0, 15.0, 8.4), "leaf cell")
        c = at(x0 + 15.0, y0, 3.0)                                        # a grub, bent like a bean
        for i in range(7):
            a = math.radians(210 - 40 * i)
            f.plate(c + at(9.0 * math.cos(a), 9.0 * math.sin(a) - 2.0), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (9.0 - 0.8 * abs(i - 2), 9.0, 5.6), "grub")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NeatLittleDiscs": (neat_little_discs, "A leaf-cutter bee, the rose leaves she cuts and the nest she makes of them.", "She cuts a neat round out of a rose leaf, rolls it up and flies it home, and papers a nursery with it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
