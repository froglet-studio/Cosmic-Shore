#!/usr/bin/env python3
"""Bees in their winter ball, and why a leaf falls."""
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


def takes_turns_outside():
    """How honeybees sit out the winter: a hollow tree cut open in the snow, combs of six-sided cells hanging from the roof of the hollow, and under them the whole swarm drawn up into one round ball about the crystal, heads in and striped tails out, two rings of them; snow lies on the broken top and on the ground, and big flakes come down outside."""
    f = Figure()
    for g in (-1.0, 1.0):                                                # the trunk's two walls
        chain(f, ((66.0 * g, -92.0, -4.0), (57.0 * g, -60.0, -4.0), (54.0 * g, 0.0, -4.0), (56.0 * g, 50.0, -4.0), (46.0 * g, 78.0, -4.0)), 15.0, 12.0, "bark", 24.0, 8.0)
        for y in (-60.0, -38.0, -14.0, 12.0, 36.0, 58.0):                # deep bark
            f.plate(at(66.0 * g, y, 0.0), NEAR, W.unit(at(0.2 * g, 1.0)), (4.6, 20.0, 15.0), "bark")
    for i in range(10):                                                  # its top, and the snow on it
        x = -40.0 + 9.0 * i
        f.plate(at(x, 80.0 + 4.0 * (i % 2), -4.0), UP, RIGHT, (24.0, 9.0, 8.4), "top")
        f.plate(at(x, 90.0 + 3.0 * (i % 2), -2.0), UP, RIGHT, (26.0, 5.0, 8.6), "snow")
    for i in range(21):
        f.plate(at(-95.0 + 9.4 * i, -97.0, 0.0), UP, RIGHT, (30.0, 5.0, 8.8), "snow")
    for c, (X, n) in enumerate(((-28.0, 3), (0.0, 4), (28.0, 3))):       # three combs, edge to you a little
        for r in range(n):
            for s in range(2):
                x = X - 5.0 + 10.0 * s + (5.0 if r % 2 else 0.0) - 2.5
                y = 68.0 - 8.7 * r
                for k in range(6):
                    a = math.pi / 6 + math.pi * k / 3
                    f.plate(at(x + 4.7 * math.cos(a - math.pi / 6), y + 4.7 * math.sin(a - math.pi / 6), 2.0), NEAR, W.unit(at(-math.sin(a - math.pi / 6), math.cos(a - math.pi / 6))), (1.9, 7.0, 4.8), "comb")
    def bee(c, a, k):                                                    # head toward the middle
        u = at(math.cos(a), math.sin(a)); s = np.cross(u, NEAR)
        f.plate(c - u * 6.4 * k, NEAR, u, (4.6 * k, 4.6, 3.4 * k), "head")
        f.plate(c - u * 2.0 * k, NEAR, u, (6.0 * k, 5.6, 4.6 * k), "chest")
        for i, w in enumerate((6.6, 6.6, 4.4)):
            f.plate(c + u * (2.6 + 3.5 * i) * k, NEAR, u, (w * k, 5.6, 2.6 * k), "stripe")
        for g in (-1.0, 1.0):
            f.plate(c + u * 2.4 * k + s * (5.0 * g * k) + NEAR * 3.6, NEAR, W.unit(u + s * (0.5 * g)), (2.8 * k, 1.8, 8.4 * k), "wing")
    for i in range(9):
        a = 2.0 * math.pi * i / 9 + 0.2
        bee(at(23.0 * math.cos(a), -12.0 + 23.0 * math.sin(a) + 6.0, 3.0), a, 0.86)
    for i in range(13):
        a = 2.0 * math.pi * i / 13
        bee(at(40.5 * math.cos(a), -6.0 + 40.5 * math.sin(a), 0.0), a, 0.94)
    for x, y in ((-90.0, 60.0), (-84.0, 8.0), (-92.0, -44.0), (88.0, 42.0), (92.0, -12.0), (84.0, -58.0), (84.0, 86.0)):
        for k in range(6):                                               # flakes
            a = math.pi * k / 3 + 0.5
            f.plate(at(x + 5.6 * math.cos(a), y + 5.6 * math.sin(a)), NEAR, at(math.cos(a), math.sin(a)), (2.4, 3.0, 6.4), "flake")
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def shuts_the_door():
    """Why leaves fall, in three pictures from left to right, one twig and one leaf stalk drawn large in each: in summer the green leaf is joined, with pipes running through from twig to stalk; in autumn a wall of small bricks has grown across the foot of the stalk and stops the pipes; then the leaf is off and sinking, a neat scar on the twig and a fat bud above it waiting for spring."""
    f = Figure()
    blade = ((0, 0), (10, 7), (20, 12), (24, 21), (32, 15), (43, 18), (46, 9), (56, 6), (66, 0), (56, -6), (46, -9), (43, -18), (32, -15), (24, -21), (20, -12), (10, -7))
    def leaf(X, Y, a, k):
        c, s = math.cos(a), math.sin(a)
        ribs = tuple((q * c, q * s, 2.0) for q in range(8, 60, 4))       # its middle rib, cut through
        shape(f, tuple((x * c - y * s, x * s + y * c) for x, y in blade), X, Y, k, "leaf", 3.0, 3.9, ribs, 1.0)
    for n, X in enumerate((-70.0, -4.0, 62.0)):
        for g in (-1.0, 1.0):                                            # the twig, cut open: two rinds
            chain(f, ((X - 14.0 + 8.0 * g, -96.0, 0.0), (X - 14.0 + 8.0 * g, -30.0, 0.0), (X - 14.0 + 6.0 * g, 26.0, 0.0)), 5.0, 4.0, "twig", 14.0, 6.6)
        chain(f, ((X - 14.0, -94.0, 0.0), (X - 14.0, -57.0, 0.0)), 4.0, 4.0, "pipe", 6.0, 6.0)
        k = 1.35 if n == 2 else 1.0                                      # the bud over the joint: three scales
        for x, y, w in ((-3.0, -17.0, 7.0), (0.0, -10.0, 8.6), (3.4, -3.0, 5.4)):
            f.plate(at(X + x * k, -14.0 + (y + 12.0) * k), NEAR, W.unit(at(0.42, 1.0)), (w * k, 9.0, 6.4 * k), "bud")
        if n < 2:                                                        # the stalk and the pipe in it
            for g in (-1.0, 1.0):
                chain(f, ((X - 4.0 + 3.0 * g, -50.0 - 7.0 * g, 0.0), (X + 10.0 + 4.0 * g, -37.0 - 6.0 * g, 0.0), (X + 23.0 + 5.0 * g, -14.0, 0.0), (X + 26.0 + 3.0 * g, 12.0, 0.0)), 4.0, 3.4, "stalk", 11.0, 6.0)
            if n == 0:
                chain(f, ((X - 14.0, -56.0, 0.0), (X - 3.0, -49.0, 0.0), (X + 10.0, -37.0, 0.0), (X + 23.0, -14.0, 0.0), (X + 26.0, 10.0, 0.0)), 3.6, 3.2, "pipe", 6.0, 6.0)
            else:
                chain(f, ((X + 10.0, -37.0, 0.0), (X + 23.0, -14.0, 0.0), (X + 26.0, 10.0, 0.0)), 3.6, 3.2, "pipe", 6.0, 6.0)
                d = W.unit(at(1.0, 0.85)); s = W.unit(at(-0.85, 1.0))
                for i in range(4):                                       # the wall across it, two bricks deep
                    for j in range(2):
                        f.plate(at(X - 0.5, -47.0) + d * (4.6 * j) + s * (4.9 * (i - 1.5) + 1.6 * j), NEAR, d, (4.5, 16.0, 4.2), "wall")
            leaf(X + 26.0, 15.0, 1.42, 0.98)
        else:
            for i in range(3):                                           # the scar
                f.plate(at(X - 3.0, -57.0 + 6.0 * i), RIGHT, UP, (13.0, 3.4, 5.6), "scar")
            leaf(X + 30.0, -34.0, -1.95, 0.92)
            chain(f, ((X + 31.0, -31.0, 0.0), (X + 36.0, -18.0, 0.0), (X + 34.0, -4.0, 0.0)), 3.6, 5.6, "stalk", 6.0, 5.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TakesTurnsOutside": (takes_turns_outside, "Honeybees in winter, drawn up in a ball under their combs in a hollow tree.", "The cold ones are let in. Each element is its own plant."),
    "ShutsTheDoor": (shuts_the_door, "Why a leaf falls: the stalk joined, the wall across it, and the leaf gone from beside its bud.", "It was let go, kindly and on time. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
