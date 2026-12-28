#!/usr/bin/env python3
"""A fig cut open: its flowers face inward, and one small wasp is let in to visit them."""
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


def garden_inside():
    """A fig cut open with its wasps: the fig a hanging pear on a short stalk, its wall one thick band, lined all round the inside with small stalked flowers pointing to the hollow middle, a narrow door at the bottom; one little wasp in the hollow among the flowers, and one outside squeezing up head first into the door, its wings left behind beside it; a big lobed leaf at the side."""
    f = Figure()
    def rim(a, k):                                                        # a is 0 at the bottom, going round
        x, y = math.sin(a), -math.cos(a)
        squeeze = 1.0 - 0.42 * max(0.0, y) ** 1.6
        return k * 60.0 * x * squeeze, k * (58.0 * y + (12.0 * max(0.0, y) ** 3)) - 4.0
    n = 58
    for lay, k in enumerate((1.0, 0.915)):
        for m in range(n):
            a = 0.12 + (TAU - 0.24) * (m + 0.5) / n
            x0, y0 = rim(a - 0.05, k)
            x1, y1 = rim(a + 0.05, k)
            d = W.unit(at(x1 - x0, y1 - y0))
            f.plate(at(0.5 * (x0 + x1), 0.5 * (y0 + y1)), NEAR, d, (5.0, 26.0 - 6.0 * lay, 6.0 * k), "fig wall")
    for m in range(30):                                                   # flowers all round the inside
        a = 0.3 + (TAU - 0.6) * (m + 0.5) / 30
        x, y = rim(a, 0.85)
        d = W.unit(at(-x, -4.0 - y))
        for q in range(3):
            f.plate(at(x, y) + d * (1.0 + 4.0 * q), NEAR, d, (2.4, 3.0, 3.7), "flower stalk")
        f.plate(at(x, y) + d * (14.0 if m % 2 else 12.6), NEAR, d, (6.4, 6.4, 5.4), "flower")
    chain(f, ((0.0, 70.0), (3.0, 84.0), (-4.0, 100.0)), 9.0, 7.0, "stalk", 9.0, step=4.8)
    chain(f, ((-70.0, 104.0), (-4.0, 102.0), (72.0, 108.0)), 9.0, 7.0, "twig", 9.0, step=5.6)
    def wasp(x, y, a, k, winged):
        u = at(math.cos(a), math.sin(a))
        s = W.unit(np.cross(u, NEAR))
        p = at(x, y, 3.0)
        for l, w, t in ((13.0, 6.4, 4.2), (17.5, 5.0, 4.4), (7.6, 7.0, 4.8), (3.0, 7.6, 4.6), (-2.0, 3.0, 4.6), (-6.6, 6.4, 4.4), (-11.0, 7.4, 4.4), (-15.4, 6.0, 4.4), (-19.6, 3.4, 4.0)):
            f.plate(p + u * (k * l), NEAR, u, (k * w, k * w, k * t), "wasp")
        for g in (-1.0, 1.0):
            for l in (0.4, 1.0):
                e = W.unit(u * l + s * g)
                for q in range(2):
                    f.plate(p + u * (18.0 * k) + e * (k * (4.0 + 4.0 * q)), NEAR, e, (1.8 * k, 2.4, 3.8 * k), "wasp feeler")
            for b, q in ((9.0, 0.5), (5.0, -0.2), (2.0, -0.9)):
                e = W.unit(u * q + s * g)
                for r in range(3):
                    f.plate(p + u * (b * k) + e * (k * (5.6 + 3.8 * r)), NEAR, e, (2.0 * k, 2.6, 3.6 * k), "wasp leg")
            if winged:
                e = W.unit(-u * 1.0 + s * g * 0.75)
                for r, w in enumerate((3.4, 6.0, 7.6, 7.4, 5.0)):
                    f.plate(p + u * (4.0 * k) + e * (k * (6.0 + 4.4 * r)) + NEAR * 4.0, NEAR, e, (w * k, 2.0, 4.2 * k), "wasp wing")
    wasp(0.0, 20.0, 0.0, 0.85, False)
    wasp(0.0, -84.0, 0.5 * math.pi, 1.1, False)
    for g, a in ((-1.0, 0.5), (1.0, -0.35)):                               # wings that came off at the door
        e = W.unit(at(g * math.cos(a), math.sin(a) - 0.5))
        for r, w in enumerate((3.4, 6.4, 8.4, 8.0, 5.0)):
            f.plate(at(g * 32.0, -76.0) + e * (4.6 * r), NEAR, e, (w, 2.4, 4.4), "lost wing")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GardenInside": (garden_inside, "A fig cut open: its flowers face inward, and one small wasp is let in to visit them.", "It keeps its flowers indoors. The door is so narrow that the guest leaves her wings on the step. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
